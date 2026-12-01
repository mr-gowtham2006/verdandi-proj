#!/usr/bin/env python3
"""Attribution-curve sensitivity: corruption draws and the 75% point.

The headline 50% arm uses one seeded scatter draw. This script repeats the draw
(4 seeds) and adds the 75% point, so the paper can report a range instead of a
single realisation. Writes artifacts/attribution-curve.json.
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from scripts.eval_leakage_robustness import load_counts, perturb
from scripts.eval_stacked import _lambdarank_cv
from scripts.eval_stale_features import M, build, load_stale
from scripts.eval_station_features import evaluate

PARAMS = {"truncation_level": 5, "num_leaves": 7, "min_data_in_leaf": 20}
OUT = pathlib.Path("artifacts/attribution-curve.json")


def main() -> int:
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    stale = load_stale()
    base = load_counts(M)
    out = {}
    for c, seeds in ((50, range(4)), (75, range(1))):
        rows = []
        for s in seeds:
            station = perturb(base, M, f"attrib{c}", np.random.default_rng(s))
            X, y, g, f = build(oof, onsets, station, stale, True, True)
            pred = _lambdarank_cv(X, y, g, f, 0, PARAMS)
            acc, per, _ = evaluate(pred, g, y, f)
            rows.append(
                {
                    "draw": s,
                    "pooled": round(acc, 4),
                    "per": {k: round(v, 4) for k, v in per.items()},
                }
            )
            print(c, s, rows[-1], flush=True)
        vals = [r["pooled"] for r in rows]
        out[f"attrib{c}"] = {
            "draws": rows,
            "min": min(vals),
            "max": max(vals),
            "mean": round(float(np.mean(vals)), 4),
        }
        OUT.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
