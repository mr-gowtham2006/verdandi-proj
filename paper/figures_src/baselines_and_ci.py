#!/usr/bin/env python3
"""Baselines, realistic-delta CI, and the delay mechanism (E5/E6/E7).

E5  trivial baselines on the same 4200 episodes: random, most-deviant,
    most-down, last-alarm, family prior, teacher-only.
E6  paired episode bootstrap for the 50%-attribution delta (0.5607 vs 0.4595).
E7  delay diagnostics: is the root separable but mis-ranked?

Reads only existing artifacts. Writes paper_workspace/experiments/deep_checks.json.
"""
from __future__ import annotations

import glob
import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from scripts.eval_stacked import _lambdarank_cv  # noqa: E402
from scripts.eval_station_features import build as build_sensor, evaluate  # noqa: E402
from scripts.eval_leakage_robustness import (  # noqa: E402
    build as build_leak, load_counts, perturb)
from src.twin import _MACHINE_ORDER  # noqa: E402

M = list(_MACHINE_ORDER)
OUT = pathlib.Path("paper_workspace/experiments")


def episode_heuristics():
    """One row per faulted episode: root, family, deviation/down/anchor picks."""
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    latest = {}
    for ep, g in onsets.groupby("ep"):
        if len(g):
            latest[int(ep)] = str(g.sort_values("onset").iloc[-1]["machine"])
    rows = []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = (["episode_id", "fault_mask", "root_id", "family"]
                + [f"obs_{m}" for m in M] + [f"state_{m}" for m in M])
        d = pq.read_table(p, columns=cols).to_pandas()
        for ep, g in d.groupby("episode_id", sort=True):
            root = str(g["root_id"].mode().iloc[0])
            if root == "none":
                continue
            fm = g["fault_mask"].to_numpy(int)
            if not fm.any():
                continue
            t0 = int(np.argmax(fm))
            pre = np.arange(len(g)) < t0
            win = fm == 1
            dev = np.zeros(len(M))
            down = np.zeros(len(M))
            for k, m in enumerate(M):
                v = g[f"obs_{m}"].to_numpy(float)
                mu = float(np.nanmean(v[pre]))
                sd = float(np.nanstd(v[pre])) + 1e-6
                dev[k] = abs(float(np.mean((v[win] - mu) / sd)))
                s = g[f"state_{m}"].astype(str).to_numpy()
                down[k] = float(np.mean(s[win] == "DOWN"))
            rows.append({"ep": int(ep), "family": str(g["family"].mode().iloc[0]),
                         "root": root, "most_dev": M[int(np.argmax(dev))],
                         "most_down": M[int(np.argmax(down))],
                         "last_alarm": latest.get(int(ep), "none"),
                         "dev_rank": int(np.argsort(-dev).tolist().index(M.index(root))) + 1})
    return pd.DataFrame(rows)


def family_prior(df):
    """Leave-one-fold-out family prior (3 episode folds)."""
    eps = df.ep.to_numpy()
    folds = np.array_split(np.random.default_rng(0).permutation(eps), 3)
    pred = {}
    for k in range(3):
        train = df[~df.ep.isin(folds[k])]
        prior = train.groupby("family").root.agg(lambda s: s.value_counts().idxmax())
        glob = train.root.value_counts().idxmax()
        for _, r in df[df.ep.isin(folds[k])].iterrows():
            pred[int(r.ep)] = prior.get(r.family, glob)
    return df.ep.map(pred)


def teacher_pick():
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    cols = [f"proba_{m}" for m in M]
    rows = []
    for ep, g in oof.groupby("ep"):
        t = g[g.y == 1]
        if t.empty or str(t.root.mode().iloc[0]) == "none":
            continue
        rows.append((int(ep), M[int(np.argmax(g[cols].mean().to_numpy()))]))
    return dict(rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    df = episode_heuristics()
    teach = teacher_pick()
    df["teacher"] = df.ep.map(teach)
    df["family_prior"] = family_prior(df)
    out = {"baselines": {"n_episodes": int(len(df)),
                         "random": round(1 / len(M), 4)}}
    for c in ("most_dev", "most_down", "last_alarm", "family_prior", "teacher"):
        out["baselines"][c] = round(float((df[c] == df.root).mean()), 4)
    out["delay"] = {
        "n": int((df.family == "delay").sum()),
        "most_deviant_hit": round(float((df[df.family == "delay"].most_dev
                                         == df[df.family == "delay"].root).mean()), 4),
        "median_dev_rank": int(df[df.family == "delay"].dev_rank.median()),
        "last_alarm_hit": round(float((df[df.family == "delay"].last_alarm
                                       == df[df.family == "delay"].root).mean()), 4),
    }

    # E6: paired episode bootstrap, baseline vs 50% attribution.
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    on = pd.read_parquet("artifacts/onsets.parquet")
    counts = load_counts(M)
    Xb, yb, gb, fb = build_sensor(oof, on, M, counts, False)
    pb = _lambdarank_cv(Xb, yb, gb, fb, 0,
                        {"truncation_level": 5, "num_leaves": 7, "min_data_in_leaf": 20})
    station = perturb(counts, M, "attrib50", np.random.default_rng(0))
    X5, y5, g5, f5 = build_leak(oof, on, M, station)
    p5 = _lambdarank_cv(X5, y5, g5, f5, 0,
                        {"truncation_level": 5, "num_leaves": 7, "min_data_in_leaf": 20})
    hb = {int(ep): int(yb[gb == ep][int(np.argmax(pb[gb == ep]))] == 1) for ep in np.unique(gb)}
    h5 = {int(ep): int(y5[g5 == ep][int(np.argmax(p5[g5 == ep]))] == 1) for ep in np.unique(g5)}
    eps = sorted(set(hb) & set(h5))
    d = np.array([h5[e] - hb[e] for e in eps])
    rng = np.random.default_rng(0)
    bs = [rng.choice(d, size=len(d), replace=True).mean() for _ in range(4000)]
    out["realistic_delta"] = {
        "baseline": round(float(np.mean([hb[e] for e in eps])), 4),
        "attrib50": round(float(np.mean([h5[e] for e in eps])), 4),
        "delta": round(float(d.mean()), 4),
        "ci95": [round(float(np.percentile(bs, 2.5)), 4),
                 round(float(np.percentile(bs, 97.5)), 4)],
        "n_episodes": len(eps),
        "improved": int((d == 1).sum()), "worsened": int((d == -1).sum()),
    }
    (OUT / "deep_checks.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
