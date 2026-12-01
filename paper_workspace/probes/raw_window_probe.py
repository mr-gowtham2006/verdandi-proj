#!/usr/bin/env python3
"""Probe 1 — raw-window 26-way separability.

Question: without the 24 deviation summaries, without a clean prefix, and
without the injected fault interval, can a classifier separate the root
machine from the other 25 using the raw post-calibration window?

Features per machine: 180 ticks x 8 channels, each channel z-scored inside
the window (removes static machine offsets, keeps temporal shape). Loss and
quality use all 180 ticks (1440 features); the five control families use
3-tick bins (480 features) for speed.

Episode-grouped 3-fold CV; AUC over 26 candidates; top-1 per episode.
Writes paper_workspace/probes/raw_window.json.
"""
from __future__ import annotations

import glob
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from src.twin import _MACHINE_ORDER  # noqa: E402

M = list(_MACHINE_ORDER)
CH = ("obs", "tput", "tputlag", "dwell", "current", "wstate", "downrun", "state")
OUT = pathlib.Path("paper_workspace/probes")
FAMILIES = ("loss", "quality", "breakdown", "bias", "drift", "spike", "delay")
FULL = {"loss", "quality"}


def load_family(fam: str, bins: int):
    Xs, ys, gs = [], [], []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        names = pq.ParquetFile(p).schema_arrow.names
        cols = ["episode_id", "family", "root_id", "step"]
        cols += [f"{c}_{m}" for c in CH for m in M]
        d = pq.read_table(p, columns=[c for c in cols if c in names]).to_pandas()
        d = d[d["family"] == fam]
        for ep, g in d.groupby("episode_id", sort=True):
            root = str(g["root_id"].mode().iloc[0])
            if root == "none":
                continue
            g = g.sort_values("step")
            g = g[g["step"] >= 120]  # post-calibration window (180 ticks)
            if len(g) < 180:
                continue
            g = g.iloc[:180]
            W = np.empty((180, len(M), len(CH)), dtype=np.float32)
            for j, c in enumerate(CH):
                if c == "state":
                    block = (g[[f"state_{m}" for m in M]].astype(str)
                             .to_numpy() == "DOWN").astype(float)
                else:
                    block = g[[f"{c}_{m}" for m in M]].to_numpy(float)
                W[:, :, j] = block
            if bins < 180:
                f = 180 // bins
                W = W[: bins * f].reshape(bins, f, len(M), len(CH)).mean(axis=1)
            mu = W.mean(axis=0, keepdims=True)
            sd = W.std(axis=0, keepdims=True) + 1e-6
            Z = (W - mu) / sd
            X = Z.transpose(1, 0, 2).reshape(len(M), -1)
            Xs.append(X)
            ys.append(np.array([1 if m == root else 0 for m in M]))
            gs.append(np.full(len(M), int(ep)))
    return (np.vstack(Xs), np.concatenate(ys), np.concatenate(gs))


def evaluate(X, y, g, seed=0):
    oof = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=3).split(X, y, g):
        clf = HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.08, max_leaf_nodes=15,
            early_stopping=False, random_state=seed)
        clf.fit(X[tr], y[tr])
        oof[te] = clf.predict_proba(X[te])[:, 1]
    auc = float(roc_auc_score(y, oof))
    hits = n = 0
    for ep in np.unique(g):
        m = g == ep
        hits += int(y[m][int(np.argmax(oof[m]))] == 1)
        n += 1
    return auc, hits / n, oof


def bootstrap_auc(y, oof, g, reps=500, seed=0):
    eps = np.unique(g)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(reps):
        pick = rng.choice(eps, size=len(eps), replace=True)
        idx = np.concatenate([np.where(g == e)[0] for e in pick])
        vals.append(roc_auc_score(y[idx], oof[idx]))
    return [round(float(np.percentile(vals, 2.5)), 4),
            round(float(np.percentile(vals, 97.5)), 4)]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    out = {"note": "window 120-300, z-scored per channel within window; no clean prefix, no fault interval",
           "families": {}}
    for fam in FAMILIES:
        t0 = time.time()
        bins = 180 if fam in FULL else 60
        X, y, g = load_family(fam, bins)
        auc, top1, oof = evaluate(X, y, g)
        out["families"][fam] = {
            "n_episodes": int(len(np.unique(g))),
            "n_features": int(X.shape[1]),
            "auc": round(auc, 4),
            "auc_ci": bootstrap_auc(y, oof, g),
            "top1": round(top1, 4),
            "seconds": round(time.time() - t0, 1),
        }
        print(fam, out["families"][fam], flush=True)
        (OUT / "raw_window.json").write_text(json.dumps(out, indent=1))
    print("wrote", OUT / "raw_window.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
