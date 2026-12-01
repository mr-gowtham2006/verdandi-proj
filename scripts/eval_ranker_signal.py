"""Raw-signal lagged feature arms (the untested causal lever).

Arms, identical CV/splits to eval_ranker_causal:
  A baseline            36 features (current production set)
  E baseline+signal     43
  F signal, no identity 17

Signal features come from artifacts/signal-features.parquet (per-episode
deviation lead/lag, no labels, no onsets).
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from scripts.eval_stacked import _direction_feats, _lambdarank_cv
from src.twin import _MACHINE_ORDER


def build(oof, onsets, sig, machines, use_signal: bool, use_identity: bool):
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
        sfeat = None
        if use_signal:
            sub = sig[sig["ep"] == ep]
            sfeat = {r["machine"]: (r["s0"], r["s1"], r["s2"], r["s3"],
                                    r["s4"], r["s5"], r["s6"])
                     for _, r in sub.iterrows()}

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
            if sfeat is not None:
                extra += list(sfeat.get(m, (0.0,) * 7))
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
        hit = int(y[mk][int(np.argmax(s))] == 1)
        hits += hit
        n += 1
        order = np.argsort(-s)
        rank = int(np.where(order == int(np.where(y[mk] == 1)[0][0]))[0][0]) + 1
        rrs.append(1.0 / rank)
        f = str(fam[mk][0])
        d = per_fam.setdefault(f, [0, 0])
        d[0] += hit
        d[1] += 1
    return {
        "arm": tag, "n": n, "n_features": int(X.shape[1]),
        "top1": round(hits / n, 4), "mrr": round(float(np.mean(rrs)), 4),
        "per_family": {f: {"n": v[1], "acc": round(v[0] / v[1], 4)}
                       for f, v in sorted(per_fam.items())},
    }


def main() -> None:
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    sig = pd.read_parquet("artifacts/signal-features.parquet")
    machines = list(_MACHINE_ORDER)

    arms = [
        ("A_baseline", False, True),
        ("E_baseline_plus_signal", True, True),
        ("F_signal_no_identity", True, False),
    ]
    out = []
    for name, use_sig, use_id in arms:
        X, y, groups, fam = build(oof, onsets, sig, machines, use_sig, use_id)
        r = evaluate(name, X, y, groups, fam)
        out.append(r)
        print(f"{name:24s} feats={r['n_features']:3d} top1={r['top1']:.4f} mrr={r['mrr']:.4f}",
              flush=True)
        print("   " + "  ".join(f"{f}={v['acc']:.3f}" for f, v in r["per_family"].items()),
              flush=True)

    with open("artifacts/signal-ablation.json", "w") as f:
        json.dump(out, f, indent=1)
    print("\nwrote artifacts/signal-ablation.json")


if __name__ == "__main__":
    main()
