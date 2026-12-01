#!/usr/bin/env python3
"""Train and persist the delay specialist (served 7-channel window model)."""

from __future__ import annotations

import glob
import json
import pathlib
import sys

import joblib
import numpy as np
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from src.delay_head import BINS, CHANNELS, WINDOW, build_features
from src.twin import _MACHINE_ORDER

M = list(_MACHINE_ORDER)
OUT = pathlib.Path("models/delay_head.joblib")


def main() -> int:
    Xs, ys, gs = [], [], []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = ["episode_id", "family", "root_id", "step"]
        cols += [f"{c}_{m}" for c in CHANNELS for m in M]
        d = pq.read_table(
            p, columns=[c for c in cols if c in pq.ParquetFile(p).schema_arrow.names]
        ).to_pandas()
        d = d[d["family"] == "delay"]
        for ep, g in d.groupby("episode_id", sort=True):
            root = str(g["root_id"].mode().iloc[0])
            if root == "none":
                continue
            X = build_features(g)
            if X is None:
                continue
            Xs.append(X)
            ys.append(np.array([1 if m == root else 0 for m in M]))
            gs.append(np.full(len(M), int(ep)))
    X = np.vstack(Xs)
    y = np.concatenate(ys)
    g = np.concatenate(gs)
    oof = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=3).split(X, y, g):
        clf = HistGradientBoostingClassifier(
            max_iter=150,
            learning_rate=0.08,
            max_leaf_nodes=15,
            early_stopping=False,
            random_state=0,
        )
        clf.fit(X[tr], y[tr])
        oof[te] = clf.predict_proba(X[te])[:, 1]
    auc = float(roc_auc_score(y, oof))
    hits = n = 0
    for ep in np.unique(g):
        m = g == ep
        hits += int(y[m][int(np.argmax(oof[m]))] == 1)
        n += 1
    top1 = hits / n
    model = HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.08,
        max_leaf_nodes=15,
        early_stopping=False,
        random_state=0,
    ).fit(X, y)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "machines": M,
            "channels": CHANNELS,
            "bins": BINS,
            "window": WINDOW,
            "auc": auc,
            "top1": top1,
            "n_episodes": len(np.unique(g)),
        },
        OUT,
    )
    meta = {
        "path": str(OUT),
        "auc": round(auc, 4),
        "top1": round(top1, 4),
        "n_episodes": len(np.unique(g)),
        "n_features": int(X.shape[1]),
        "channels": list(CHANNELS),
        "bins": BINS,
    }
    pathlib.Path("models/delay_head.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
