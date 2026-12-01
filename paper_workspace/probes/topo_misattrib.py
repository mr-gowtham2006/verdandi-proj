#!/usr/bin/env python3
"""Probe 3 — topology-aware misattribution.

Uniform scattering spreads a mis-scan over all 26 machines. Real mis-scans
land on confusable stations: immediate upstream/downstream neighbours and
other machines in the same line/cell. This re-runs the 50% attribution
condition with that confusion model, plus a worst-case variant where every
mis-scan goes to a neighbour.

Writes paper_workspace/probes/topo_misattrib.json.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from scripts.eval_stacked import _lambdarank_cv  # noqa: E402
from scripts.eval_station_features import evaluate  # noqa: E402
from scripts.eval_leakage_robustness import build, load_counts  # noqa: E402
from src.twin import (  # noqa: E402
    _DOWNSTREAM_MACHINES, _MACHINE_ORDER, _UPSTREAM_MACHINES)

M = list(_MACHINE_ORDER)
OUT = pathlib.Path("paper_workspace/probes")
GROUPS = {
    "line-A": ["A0", "A1", "A2", "A7", "A8", "A9"],
    "line-B": ["B0", "B1", "B2", "B7P", "B7S", "B8", "B9"],
    "line-C": ["C0", "C1", "C2", "C6", "C7"],
    "cell": ["ASM0", "ASM1", "INSP0", "ASM2", "RWK0"],
    "packaging": ["PKG0", "PKG1", "PKG2"],
}
GROUP_OF = {m: g for g, ms in GROUPS.items() for m in ms}


def neighbours(m):
    out = set(_UPSTREAM_MACHINES.get(m, [])) | set(_DOWNSTREAM_MACHINES.get(m, []))
    return [x for x in out if x in M]


def perturb(station, neighbour_only: bool, rng):
    new_all = {}
    for ep, per_m in station.items():
        new = {m: [0, 0, 0] for m in M}
        for m, triple in per_m.items():
            for k, v in enumerate(triple):
                kept = round(v * 0.5)
                new[m][k] += kept
                for _ in range(v - kept):
                    nb = neighbours(m)
                    if nb and (neighbour_only or rng.random() < 0.6):
                        tgt = nb[int(rng.integers(0, len(nb)))]
                    else:
                        peers = [x for x in GROUPS[GROUP_OF[m]] if x != m]
                        tgt = peers[int(rng.integers(0, len(peers)))] if peers else m
                    new[tgt][k] += 1
        new_all[ep] = {m: tuple(new[m]) for m in M}
    return new_all


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    on = pd.read_parquet("artifacts/onsets.parquet")
    base = load_counts(M)
    out = {}
    for tag, neighbour_only in (("topo50", False), ("topo_worst", True)):
        rng = np.random.default_rng(0)
        st = perturb(base, neighbour_only, rng)
        X, y, g, f = build(oof, on, M, st)
        pred = _lambdarank_cv(X, y, g, f, 0,
                              {"truncation_level": 5, "num_leaves": 7,
                               "min_data_in_leaf": 20})
        acc, per, _ = evaluate(pred, g, y, f)
        out[tag] = {"pooled": round(acc, 4),
                    "per": {k: round(v, 4) for k, v in per.items()}}
        print(tag, out[tag], flush=True)
    (OUT / "topo_misattrib.json").write_text(json.dumps(out, indent=1))
    print("wrote", OUT / "topo_misattrib.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
