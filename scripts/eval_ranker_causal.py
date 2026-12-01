"""Causal-feature ranker ablation.

Four arms on the same regenerated battery + OOF, same 3-fold
episode-grouped LambdaRank CV (scripts/eval_stacked.py core):

  A baseline      current features (vote aggregates + direction + 26 one-hot)
  B +causal       A plus 7 propagation features (src/causal_features.py)
  C -identity     A minus the 26 one-hot machine columns
  D +causal-id    B minus one-hot (causal only)

Why C matters: 26 one-hot columns let a ranker memorise machine priors,
which is how the tev voter collapsed to B7S on 49/53. If identity is
carrying the accuracy, the ranker is reporting priors, not evidence.

Usage: python scripts/eval_ranker_causal.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from scripts.eval_stacked import _direction_feats, _lambdarank_cv
from src.causal_features import causal_features
from src.twin import _DOWNSTREAM_MACHINES, _MACHINE_ORDER


def build_arm(oof, onsets, machines, use_causal: bool, use_identity: bool):
    edges = {k: list(v) for k, v in _DOWNSTREAM_MACHINES.items()}
    by_ep = {ep: g for ep, g in onsets.groupby("ep")} if onsets is not None else {}
    pcols = {m: f"proba_{m}" for m in machines}
    rows, y, groups, fam = [], [], [], []

    for ep, g in oof.groupby("ep"):
        truth = g[g["y"] == 1]
        if truth.empty:
            continue
        troot = str(truth["root"].mode().iloc[0])
        if troot == "none":
            continue
        family = str(truth["fam"].mode().iloc[0])
        dfeat = _direction_feats(onsets, ep, machines)

        # episode-level causal context
        if use_causal:
            og = by_ep.get(ep)
            if og is not None and len(og):
                o_dict = {r["machine"]: int(r["onset"]) for _, r in og.iterrows()}
                s_dict = {r["machine"]: str(r["own_state"]) for _, r in og.iterrows()}
            else:
                o_dict, s_dict = {}, {}
            cfeat = causal_features(machines, edges, o_dict, s_dict)
        else:
            cfeat = None

        shares, mx = {}, {}
        for m in machines:
            s = g[pcols[m]].to_numpy(float)
            shares[m] = float(s.mean())
            mx[m] = float(s.max())
        order = sorted(machines, key=lambda m: -shares[m])
        rank = {m: i + 1 for i, m in enumerate(order)}
        vals = np.array([shares[m] for m in machines])
        mu, sd = vals.mean(), max(vals.std(), 1e-9)
        top1 = vals.max()
        srt = np.sort(vals)
        top2 = srt[-2] if len(srt) > 1 else 0.0

        for m in machines:
            extra = list(dfeat[m])
            if cfeat is not None:
                extra += list(cfeat[m])
            row = [shares[m], mx[m], float(rank[m]), (shares[m] - mu) / sd,
                   top1 - shares[m],
                   top2 - shares[m] if shares[m] < top1 else top1 - top2]
            row += extra
            if use_identity:
                row += [1.0 if m == x else 0.0 for x in machines]
            rows.append(row)
            y.append(1 if m == troot else 0)
            groups.append(ep)
            fam.append(family)
    return np.array(rows), np.array(y), np.array(groups), np.array(fam)


def evaluate(tag, X, y, groups, fam, seed=0):
    pred = _lambdarank_cv(X, y, groups, fam, seed,
                          {"truncation_level": 5, "num_leaves": 7, "min_data_in_leaf": 20})
    hits, n, rrs = 0, 0, []
    per_fam = {}
    for ep in np.unique(groups):
        mk = groups == ep
        s = pred[mk]
        best = int(np.argmax(s))
        hit = int(y[mk][best] == 1)
        hits += hit
        n += 1
        order = np.argsort(-s)
        truth_pos = int(np.where(y[mk] == 1)[0][0])
        rank = int(np.where(order == truth_pos)[0][0]) + 1
        rrs.append(1.0 / rank)
        f = str(fam[mk][0])
        d = per_fam.setdefault(f, [0, 0])
        d[0] += hit
        d[1] += 1
    out = {
        "arm": tag, "n": n, "n_features": int(X.shape[1]),
        "top1": round(hits / n, 4), "mrr": round(float(np.mean(rrs)), 4),
        "per_family": {f: {"n": v[1], "acc": round(v[0] / v[1], 4)}
                       for f, v in sorted(per_fam.items())},
    }
    return out, pred


def main():
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    machines = list(_MACHINE_ORDER)

    arms = [
        ("A_baseline", False, True),
        ("B_causal", True, True),
        ("C_no_identity", False, False),
        ("D_causal_no_identity", True, False),
    ]

    results = []
    for name, causal, ident in arms:
        X, y, groups, fam = build_arm(oof, onsets, machines, causal, ident)
        res, _ = evaluate(name, X, y, groups, fam)
        results.append(res)
        print(f"{name:22s} feats={res['n_features']:3d} top1={res['top1']:.4f} "
              f"mrr={res['mrr']:.4f}", flush=True)
        print("   " + "  ".join(f"{f}={v['acc']:.3f}" for f, v in res["per_family"].items()),
              flush=True)

    import json
    with open("artifacts/causal-ablation.json", "w") as f:
        json.dump(results, f, indent=1)
    print("\nwrote artifacts/causal-ablation.json")


if __name__ == "__main__":
    main()
