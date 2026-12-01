#!/usr/bin/env python3
"""Stale + genealogy at 50% attribution (the realistic combined arm)."""

import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from scripts.eval_leakage_robustness import load_counts, perturb
from scripts.eval_stacked import _lambdarank_cv
from scripts.eval_stale_features import M, build, load_stale
from scripts.eval_station_features import evaluate

oof = pd.read_parquet("artifacts/oof_identity.parquet")
onsets = pd.read_parquet("artifacts/onsets.parquet")
stale = load_stale()
base = load_counts(M)
station = perturb(base, M, "attrib50", np.random.default_rng(0))
X, y, g, f = build(oof, onsets, station, stale, True, True)
pred = _lambdarank_cv(
    X, y, g, f, 0, {"truncation_level": 5, "num_leaves": 7, "min_data_in_leaf": 20}
)
acc, per, _ = evaluate(pred, g, y, f)
out = {
    "both50": {
        "pooled": round(acc, 4),
        "n_features": int(X.shape[1]),
        "per": {k: round(v, 4) for k, v in per.items()},
    }
}
print(json.dumps(out, indent=1))
with open("artifacts/stale-50.json", "w") as fh:
    json.dump(out, fh, indent=1)
