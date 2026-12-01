"""Retrieval-vs-reranking decomposition of diagnosis failures.

Borrowed framing: DecompRCA (2026) splits top@k error into retrieval
failure (true cause never a candidate) and reranking failure (candidate,
ranked too low). top@1 conflates them.

Here: retrieval set = neighborhood(anchor, changed, edges, radius=2)
(the same set that feeds rank_nodes in production), ranking = rank_nodes
probs, top-1 = upstream_paths head.

Also runs an expanded-retrieval arm (radius=None == all reachable
machines in the candidate pool) to price the radius-2 window.

Usage: python scripts/eval_decomposition.py [--n-eps N] [--out PATH]
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
import numpy as np
import pandas as pd

from src.diagnose import diagnose_multi_origin
from src.possibility import neighborhood, rank_nodes, upstream_paths
from src.twin import _DOWNSTREAM_MACHINES

RADIUS = 2
BACK = 16


def _eweight(r: dict) -> float:
    if r["onset_kind"] == "state" and r["own_state"] == "DOWN":
        return 1.0
    if r["own_state"] == "STARVED" and r["onset_kind"] != "counter":
        return 0.1
    if r["onset_kind"] in ("state", "counter", "oracle"):
        return 0.6
    return 0.3


def _reachable(start: str, edges: dict[str, list[str]]) -> set[str]:
    rev = defaultdict(list)
    for u, vs in edges.items():
        for v in vs:
            rev[v].append(u)
    adj = defaultdict(set)
    for u, vs in edges.items():
        for v in vs:
            adj[u].add(v)
            adj[v].add(u)
    seen, frontier = {start}, [start]
    while frontier:
        nxt = []
        for u in frontier:
            for v in adj.get(u, ()):
                if v not in seen:
                    seen.add(v)
                    nxt.append(v)
        frontier = nxt
    return seen


def classify(truth: str, retrieval: set[str], ranked: list[str]) -> str:
    if truth not in retrieval:
        return "retrieval_failure"
    if ranked and ranked[0] == truth:
        return "correct"
    return "rerank_failure"


def rank_of(truth: str, ranked: list[str]) -> int | None:
    return ranked.index(truth) + 1 if truth in ranked else None


def main() -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-eps", type=int, default=0, help="0 = all")
    ap.add_argument("--out", default="artifacts/decomposition.json")
    args = ap.parse_args()

    df = pd.read_parquet("artifacts/dataset_v6.parquet")
    obs_cols = [c for c in df.columns if c.startswith("obs_")]
    edges = {k: list(v) for k, v in _DOWNSTREAM_MACHINES.items()}

    faulted = []
    for ep, g in df.groupby("episode_id"):
        fam = g.loc[g["fault_family"] != "none", "fault_family"]
        roots = {m for s in g["root_ids"].dropna().unique()
                 for m in json.loads(str(s))}
        if len(fam) and roots:
            faulted.append((ep, fam.iloc[0], sorted(roots)))
    faulted.sort()
    if args.n_eps:
        faulted = faulted[: args.n_eps]

    rows = []
    for ep, fam, roots in faulted:
        g = df[df["episode_id"] == ep].sort_values("step").reset_index(drop=True)
        entries = diagnose_multi_origin(g, obs_cols)
        if not entries:
            rows.append({"episode": ep, "family": fam, "roots": roots,
                         "stage": "no_onsets", "n_retrieved": 0})
            continue
        trigger = min(r["onset"] for r in entries if r["onset"] >= 0)
        kept = [r for r in entries if r["onset"] >= trigger - BACK]
        if not kept:
            rows.append({"episode": ep, "family": fam, "roots": roots,
                         "stage": "no_kept", "n_retrieved": 0})
            continue
        changed = {r["machine"] for r in kept}
        anchor = max(kept, key=lambda r: r["onset"])["machine"]
        truth = roots[0]

        rec = {"episode": ep, "family": fam, "roots": roots,
               "anchor": anchor, "n_kept": len(kept)}

        for arm, retr in (
            ("r2", neighborhood(anchor, changed, edges, radius=RADIUS)),
            ("full", _reachable(anchor, edges)),
        ):
            ev = {r["machine"]: {"onset": int(r["onset"]), "score": _eweight(r)}
                  for r in kept if r["machine"] in retr}
            if not ev:
                rec[f"{arm}_stage"] = "empty_evidence"
                continue
            probs = rank_nodes(ev, edges, trigger=anchor)
            if isinstance(probs, tuple):
                probs = probs[0]
            ordered = [m for m in sorted(probs, key=lambda k: -probs[k])]
            path = upstream_paths(ev, edges, anchor)[0][0]
            rec[f"{arm}_n_retrieved"] = len(retr)
            rec[f"{arm}_truth_retrieved"] = truth in retr
            rec[f"{arm}_stage"] = classify(truth, retr, [path[0]])
            rec[f"{arm}_rank"] = rank_of(truth, ordered)
            rec[f"{arm}_top1"] = path[0]
        rows.append(rec)

    # aggregate
    def agg(arm: str) -> dict:
        sel = [r for r in rows if f"{arm}_stage" in r]
        n = len(sel)
        if not n:
            return {"n": 0}
        stages = defaultdict(int)
        for r in sel:
            stages[r[f"{arm}_stage"]] += 1
        ranks = [r[f"{arm}_rank"] for r in sel if r.get(f"{arm}_rank")]
        within5 = sum(1 for x in ranks if x <= 5)
        return {
            "n": n,
            "correct": stages["correct"],
            "accuracy": round(stages["correct"] / n, 4),
            "retrieval_failure": stages["retrieval_failure"],
            "rerank_failure": stages["rerank_failure"],
            "truth_retrieved_rate": round(
                (n - stages["retrieval_failure"]) / n, 4),
            "within_top5": within5,
            "mean_rank_when_retrieved": (
                round(float(np.mean([x for x in ranks if x])), 2) if ranks else None),
            "mean_n_retrieved": round(
                float(np.mean([r[f"{arm}_n_retrieved"] for r in sel])), 1),
        }

    out = {
        "source": "artifacts/dataset_v6.parquet",
        "n_faulted_episodes": len(faulted),
        "radius": RADIUS,
        "arms": {"radius2": agg("r2"), "full_reach": agg("full")},
        "per_family": {},
        "rows": rows,
    }
    fams = defaultdict(list)
    for r in rows:
        fams[r["family"]].append(r)
    for fam, rs in sorted(fams.items()):
        n = len(rs)
        c2 = sum(1 for r in rs if r.get("r2_stage") == "correct")
        rf2 = sum(1 for r in rs if r.get("r2_stage") == "retrieval_failure")
        cfull = sum(1 for r in rs if r.get("full_stage") == "correct")
        out["per_family"][fam] = {
            "n": n, "r2_correct": c2, "r2_retrieval_fail": rf2,
            "full_correct": cfull,
            "r2_acc": round(c2 / n, 4) if n else None,
            "full_acc": round(cfull / n, 4) if n else None,
        }

    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
    print(f"\nwrote {args.out} ({len(rows)} episodes)")
    return out


if __name__ == "__main__":
    main()
