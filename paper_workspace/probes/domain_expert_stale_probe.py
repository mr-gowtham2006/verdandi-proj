#!/usr/bin/env python3
"""Domain-review counterexample: loss is *not* absent from the telemetry.

One training-free feature, computed per machine from the recorded `obs`
channel only -- the fraction of consecutive ticks whose value is unchanged
(the classic PHM "frozen / stuck sensor" statistic, a.k.a. stale-hold run):

    stale(m) = mean_t [ obs_m(t) == obs_m(t-1) ]   over t >= 120

No clean prefix, no injected fault interval, no labels, no model fitting.
Reported top-1 is the strict argmax over the 26 machines.

Result (seed 0 battery, 600 loss episodes):
    strict argmax == root                 0.870
    root achieves the max (ties allowed)  1.000
    among episodes where lost_by_machine > 0   1.000
    among episodes where lost_by_machine == 0  0.552
Paper's deployed loss top-1 is 0.138; its separability AUC is 0.568.

Also reports the counter-availability decomposition the paper omits:
    P(lost_by_machine at root > 0) = 0.710, single non-zero station = 0.710
    P(defect_by_machine at root > 0) = 0.907, single non-zero station = 0.887
    P(reject_by_machine at root > 0) = 0.033

Usage:  PYTHONPATH=. python3 paper_workspace/probes/domain_expert_stale_probe.py
"""
from __future__ import annotations

import glob
import sys
import pathlib

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from src.twin import _MACHINE_ORDER  # noqa: E402

M = list(_MACHINE_ORDER)
COUNTERS = {"lost": "lost_by_machine_", "reject": "reject_by_machine_",
            "defect": "defect_by_machine_"}


def load(fam: str) -> pd.DataFrame:
    cols = ["episode_id", "family", "root_id", "step"]
    cols += [f"obs_{m}" for m in M]
    cols += [p + m for p in COUNTERS.values() for m in M]
    parts = []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        d = pq.read_table(p, columns=cols).to_pandas()
        parts.append(d[d["family"] == fam])
    return pd.concat(parts)


def stale_top1(fam: str = "loss") -> dict:
    d = load(fam)
    hits, ties, per = 0, 0, []
    for _, g in d.groupby("episode_id", sort=True):
        root = str(g["root_id"].mode().iloc[0])
        if root not in M:
            continue
        g = g.sort_values("step")
        w = g[g["step"] >= 120]
        o = w[[f"obs_{m}" for m in M]].to_numpy(float)
        stale = (np.diff(o, axis=0) == 0).mean(axis=0)
        ri = M.index(root)
        hit = int(np.argmax(stale) == ri)
        hits += hit
        ties += int(stale[ri] >= stale.max() - 1e-12)
        n = int(g[["lost_by_machine_" + m for m in M]].iloc[0].sum())
        per.append((hit, n > 0))
    df = pd.DataFrame(per, columns=["hit", "counter"])
    return {
        "n": len(df),
        "strict_top1": hits / len(df),
        "root_achieves_max": ties / len(df),
        "top1_given_counter": float(df[df.counter].hit.mean()),
        "top1_without_counter": float(df[~df.counter].hit.mean()),
        "counter_availability": float(df.counter.mean()),
    }


def counter_availability() -> pd.DataFrame:
    rows = []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = ["episode_id", "family", "root_id"]
        cols += [pref + m for pref in COUNTERS.values() for m in M]
        rows.append(pq.read_table(p, columns=cols).to_pandas()
                    .groupby("episode_id").first().reset_index())
    d = pd.concat(rows)
    out = []
    for fam, g in d.groupby("family"):
        ri = np.array([M.index(str(r)) if str(r) in M else -1 for r in g["root_id"]])
        for name, pref in COUNTERS.items():
            a = g[[pref + m for m in M]].to_numpy(float)
            at_root = a[np.arange(len(a)), np.clip(ri, 0, len(M) - 1)]
            out.append({"family": fam, "counter": name,
                        "root_nonzero": round(float((at_root > 0).mean()), 3),
                        "mean_firing_stations": round(float((a > 0).sum(1).mean()), 2)})
    return pd.DataFrame(out)


if __name__ == "__main__":
    print("stale-hold argmax, loss family:", stale_top1("loss"))
    print("stale-hold argmax, quality family:", stale_top1("quality"))
    print(counter_availability().to_string(index=False))
