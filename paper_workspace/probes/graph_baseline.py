#!/usr/bin/env python3
"""Probe 2 — topology-aware heuristic baseline.

No learning. For each episode, anchor on the latest onset; score every
machine by (hop distance to the anchor along downstream edges, earliest
onset). The root should be upstream and earlier than its victims. This is
the graph-aware baseline a GNN would have to beat.

Writes paper_workspace/probes/graph_baseline.json.
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from src.twin import _DOWNSTREAM_MACHINES, _MACHINE_ORDER  # noqa: E402

M = list(_MACHINE_ORDER)
OUT = pathlib.Path("paper_workspace/probes")


def dist_to(m, target, max_depth=6):
    """Shortest downstream path m -> target."""
    if m == target:
        return 0
    q = collections.deque([(m, 0)])
    seen = {m}
    while q:
        cur, d = q.popleft()
        if d >= max_depth:
            continue
        for nxt in _DOWNSTREAM_MACHINES.get(cur, []):
            if nxt == target:
                return d + 1
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, d + 1))
    return None


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    on = pd.read_parquet("artifacts/onsets.parquet")
    rows = []
    for ep, g in on.groupby("ep"):
        if g.empty:
            continue
        first = g.groupby("machine")["onset"].min().to_dict()
        anchor = str(g.sort_values("onset").iloc[-1]["machine"])
        best = None
        for m in M:
            d = dist_to(m, anchor)
            if d is None:
                continue
            # Prefer an upstream machine (d >= 1) with the earliest onset;
            # the anchor is the fallback, not the default.
            key = (0, first.get(m, 10_000), d) if m != anchor else (1, 10_000, 0)
            if best is None or key < best[0]:
                best = (key, m)
        rows.append((int(ep), anchor, best[1] if best else "none"))
    d = pd.DataFrame(rows, columns=["ep", "anchor", "pred"])
    # labels from the mass battery manifest
    truth = {}
    for p in sorted(pathlib.Path("artifacts").glob("m0b_mass_*.parquet")):
        t = pd.read_parquet(p, columns=["episode_id", "root_id", "family"])
        t = t.drop_duplicates("episode_id")
        for _, r in t.iterrows():
            truth[int(r["episode_id"])] = (str(r["root_id"]), str(r["family"]))
    d["root"] = d.ep.map(lambda e: truth.get(e, ("none", "none"))[0])
    d["family"] = d.ep.map(lambda e: truth.get(e, ("none", "none"))[1])
    d = d[d.root != "none"]
    out = {"n_episodes": int(len(d)), "top1": round(float((d.pred == d.root).mean()), 4),
           "per_family": {f: round(float((g.pred == g.root).mean()), 4)
                          for f, g in d.groupby("family")}}
    (OUT / "graph_baseline.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
