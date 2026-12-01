#!/usr/bin/env python3
"""Stale-hold feature arm: does a per-machine validity feature recover loss?

Adds three per-machine features computed from the recorded observation only
(no labels, no clean prefix, no fault interval):

    stale_frac   fraction of consecutive obs samples that are unchanged
    stale_maxrun longest run of unchanged samples
    stale_bin    1 if stale_frac > 0.5

Arms: base, +stale, +station, +stale+station (exact attribution). Writes
artifacts/stale-ablation.json.
"""

from __future__ import annotations

import glob
import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from scripts.eval_stacked import _direction_feats, _lambdarank_cv
from scripts.eval_station_features import evaluate, load_station_counts
from src.twin import _MACHINE_ORDER

M = list(_MACHINE_ORDER)


def stale_stats(o) -> tuple[float, float, float]:
    """Stuck-sensor statistics: unchanged fraction, longest run, binary flag."""
    eq = np.diff(np.asarray(o, float)) == 0
    frac = float(eq.mean()) if len(eq) else 0.0
    best = run = 0
    for v in eq:
        run = run + 1 if v else 0
        best = max(best, run)
    return frac, float(best), 1.0 if frac > 0.5 else 0.0


def load_stale():
    out = {}
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = ["episode_id", "step"] + [f"obs_{m}" for m in M]
        d = pq.read_table(p, columns=cols).to_pandas()
        d = d[d["step"] >= 120]
        for ep, g in d.groupby("episode_id", sort=True):
            per = {}
            for m in M:
                per[m] = stale_stats(g[f"obs_{m}"].to_numpy(float))
            out[int(ep)] = per
    return out


def build(oof, onsets, station, stale, use_stale, use_station):
    pcols = {m: f"proba_{m}" for m in M}
    rows, y, groups, fam = [], [], [], []
    for ep, g in oof.groupby("ep"):
        truth = g[g["y"] == 1]
        if truth.empty:
            continue
        root = str(truth["root"].mode().iloc[0])
        if root == "none":
            continue
        family = str(truth["fam"].mode().iloc[0])
        df_ = _direction_feats(onsets, int(ep), M)
        st = station.get(int(ep), {})
        sh, mx = {}, {}
        for m in M:
            s = g[pcols[m]].to_numpy(float)
            sh[m] = float(s.mean())
            mx[m] = float(s.max())
        order = sorted(M, key=lambda m: -sh[m])
        rank = {m: i + 1 for i, m in enumerate(order)}
        vals = np.array([sh[m] for m in M])
        mu, sd = vals.mean(), max(vals.std(), 1e-9)
        top1 = vals.max()
        top2 = np.sort(vals)[-2] if len(M) > 1 else 0.0
        for m in M:
            row = [
                sh[m],
                mx[m],
                float(rank[m]),
                (sh[m] - mu) / sd,
                top1 - sh[m],
                top2 - sh[m] if sh[m] < top1 else top1 - top2,
            ]
            row += list(df_[m])
            if use_stale:
                row += list(stale.get(int(ep), {}).get(m, (0.0, 0.0, 0.0)))
            if use_station:
                lo, rj, dfct = st.get(m, (0, 0, 0))
                row += [float(lo), float(rj), float(dfct)]
            rows.append(row)
            y.append(1 if m == root else 0)
            groups.append(int(ep))
            fam.append(family)
    return np.array(rows), np.array(y), np.array(groups), np.array(fam)


def main() -> int:
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    station = load_station_counts(M)
    stale = load_stale()
    print(f"stale for {len(stale)} episodes", flush=True)
    out = {}
    for tag, us, ust in (
        ("base", False, False),
        ("stale", True, False),
        ("station", False, True),
        ("both", True, True),
    ):
        X, y, g, f = build(oof, onsets, station, stale, us, ust)
        pred = _lambdarank_cv(
            X,
            y,
            g,
            f,
            0,
            {"truncation_level": 5, "num_leaves": 7, "min_data_in_leaf": 20},
        )
        acc, per, _ = evaluate(pred, g, y, f)
        out[tag] = {
            "pooled": round(acc, 4),
            "n_features": int(X.shape[1]),
            "per": {k: round(v, 4) for k, v in per.items()},
        }
        print(tag, out[tag], flush=True)
        pathlib.Path("artifacts/stale-ablation.json").write_text(
            json.dumps(out, indent=1)
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
