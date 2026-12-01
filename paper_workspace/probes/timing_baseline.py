#!/usr/bin/env python3
"""Move B — a simple timing baseline for the delay family.

For each delay episode and machine, find the strongest change point in the
post-calibration window on dwell, throughput, lagged throughput and
observation. Rank by (a) the strongest change, (b) the earliest strong change,
and (c) the strongest change discounted by its lateness.

This is a deployable heuristic: it uses only the 180-tick window, no injected
fault interval and no clean prefix. Compare with the 0.323 onset ranker and the
0.875 per-family raw-window model.
"""
from __future__ import annotations

import glob
import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from src.twin import _MACHINE_ORDER  # noqa: E402

M = list(_MACHINE_ORDER)
CH = ("dwell", "tput", "tputlag", "obs")
OUT = pathlib.Path("paper_workspace/probes")


def episode_scores(g: pd.DataFrame):
    W = np.empty((180, len(M), len(CH)), dtype=np.float32)
    for c, ch in enumerate(CH):
        W[:, :, c] = g[[f"{ch}_{m}" for m in M]].to_numpy(float)
    # per-channel standard deviation; guard constant channels
    sd = W.std(axis=0) + 1e-6
    best = np.zeros((len(M), len(CH)), dtype=np.float32)
    best_k = np.full((len(M), len(CH)), 90, dtype=np.int32)
    for k in range(20, 161):
        diff = np.abs(W[:k].mean(axis=0) - W[k:].mean(axis=0)) / sd
        upd = diff > best
        best[upd] = diff[upd]
        best_k[upd] = k
    score = best.max(axis=1)
    cp = np.take_along_axis(best_k, best.argmax(axis=1)[:, None], axis=1)[:, 0]
    return score, cp


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = ["episode_id", "family", "root_id", "step"]
        cols += [f"{c}_{m}" for c in CH for m in M]
        d = pq.read_table(p, columns=[c for c in cols if c in pq.ParquetFile(p).schema_arrow.names]).to_pandas()
        d = d[d["family"] == "delay"]
        for ep, g in d.groupby("episode_id", sort=True):
            root = str(g["root_id"].mode().iloc[0])
            if root == "none":
                continue
            g = g.sort_values("step")
            g = g[g["step"] >= 120].iloc[:180]
            if len(g) < 180:
                continue
            score, cp = episode_scores(g)
            rows.append({"ep": int(ep), "root": root, "score": score, "cp": cp})
    n = len(rows)
    hits = {"max_score": 0, "earliest_strong": 0, "discounted": 0}
    for r in rows:
        s, cp, root = r["score"], r["cp"], r["root"]
        pred = M[int(np.argmax(s))]
        hits["max_score"] += int(pred == root)
        thr = np.quantile(s, 0.75)
        cand = np.where(s >= thr)[0]
        early = cand[np.argmin(cp[cand])] if len(cand) else int(np.argmax(s))
        hits["earliest_strong"] += int(M[early] == root)
        disc = s / (1.0 + cp / 180.0)
        hits["discounted"] += int(M[int(np.argmax(disc))] == root)
    out = {"n_episodes": n,
           "top1": {k: round(v / n, 4) for k, v in hits.items()},
           "note": "max-t change point on dwell/tput/tputlag/obs, 180-tick window"}
    (OUT / "timing_baseline.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
