"""Does per-station material accounting help loss/quality ranking?

Compares the stage-2 feature set with and without the new
lost_by_machine_* / reject_by_machine_* columns, same CV/splits.
Reports pooled and per-family, plus a paired bootstrap on the delta.
"""

from __future__ import annotations

import glob
import json

import numpy as np
import pandas as pd

from scripts.eval_stacked import _direction_feats, _lambdarank_cv
from src.twin import _MACHINE_ORDER


def load_station_counts(machines):
    """ep -> machine -> (lost, reject), deduped per episode."""
    parts = []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = (["episode_id"]
                + [f"lost_by_machine_{m}" for m in machines]
                + [f"reject_by_machine_{m}" for m in machines]
                + [f"defect_by_machine_{m}" for m in machines])
        d = pd.read_parquet(p, columns=cols).drop_duplicates("episode_id")
        parts.append(d)
    t = pd.concat(parts, ignore_index=True)
    out = {}
    for _, r in t.iterrows():
        ep = int(r["episode_id"])
        out[ep] = {
            m: (int(r[f"lost_by_machine_{m}"]), int(r[f"reject_by_machine_{m}"]),
                int(r[f"defect_by_machine_{m}"]))
            for m in machines
        }
    return out


def build(oof, onsets, machines, station, use_station: bool):
    pcols = {m: f"proba_{m}" for m in machines}
    rows, y, groups, fam = [], [], [], []
    for ep, g in oof.groupby("ep"):
        truth = g[g["y"] == 1]
        if truth.empty:
            continue
        root = str(truth["root"].mode().iloc[0])
        if root == "none":
            continue
        family = str(truth["fam"].mode().iloc[0])
        df_ = _direction_feats(onsets, int(ep), machines)
        st = station.get(int(ep), {})
        sh, mx = {}, {}
        for m in machines:
            s = g[pcols[m]].to_numpy(float)
            sh[m] = float(s.mean())
            mx[m] = float(s.max())
        order = sorted(machines, key=lambda m: -sh[m])
        rank = {m: i + 1 for i, m in enumerate(order)}
        vals = np.array([sh[m] for m in machines])
        mu, sd = vals.mean(), max(vals.std(), 1e-9)
        top1 = vals.max()
        srt = np.sort(vals)
        top2 = srt[-2] if len(srt) > 1 else 0.0
        ep_lost = np.array([st.get(m, (0, 0, 0))[0] for m in machines], dtype=float)
        ep_rej = np.array([st.get(m, (0, 0, 0))[1] for m in machines], dtype=float)
        ep_def = np.array([st.get(m, (0, 0, 0))[2] for m in machines], dtype=float)
        for m in machines:
            row = [sh[m], mx[m], float(rank[m]), (sh[m] - mu) / sd,
                   top1 - sh[m],
                   top2 - sh[m] if sh[m] < top1 else top1 - top2]
            row += list(df_[m])
            if use_station:
                lo, rj, dfct = st.get(m, (0, 0, 0))
                row += [float(lo), float(rj), float(dfct),
                        float(lo) / max(1.0, ep_lost.sum()),
                        float(rj) / max(1.0, ep_rej.sum()),
                        float(dfct) / max(1.0, ep_def.sum())]
            rows.append(row)
            y.append(1 if m == root else 0)
            groups.append(int(ep))
            fam.append(family)
    return np.array(rows), np.array(y), np.array(groups), np.array(fam)


def evaluate(pred, groups, y, fam):
    hits, n = 0, 0
    per = {}
    hits_by_ep = {}
    for ep in np.unique(groups):
        mk = groups == ep
        hit = int(y[mk][int(np.argmax(pred[mk]))] == 1)
        hits += hit
        n += 1
        hits_by_ep[int(ep)] = hit
        f = str(fam[mk][0])
        d = per.setdefault(f, [0, 0])
        d[0] += hit
        d[1] += 1
    return hits / n, {k: v[0] / v[1] for k, v in sorted(per.items())}, hits_by_ep


def main():
    machines = list(_MACHINE_ORDER)
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    station = load_station_counts(machines)
    print(f"station counts for {len(station)} episodes", flush=True)

    res = {}
    for tag, use in (("baseline", False), ("with_station", True)):
        X, y, groups, fam = build(oof, onsets, machines, station, use)
        pred = _lambdarank_cv(X, y, groups, fam, 0,
                              {"truncation_level": 5, "num_leaves": 7,
                               "min_data_in_leaf": 20})
        acc, per, by_ep = evaluate(pred, groups, y, fam)
        res[tag] = {"acc": acc, "per": per, "by_ep": by_ep, "n_feat": X.shape[1]}
        print(f"{tag:14s} feats={X.shape[1]:3d} pooled={acc:.4f}", flush=True)
        print("   " + "  ".join(f"{k}={v:.3f}" for k, v in per.items()), flush=True)

    eps = sorted(res["baseline"]["by_ep"])
    a = np.array([res["baseline"]["by_ep"][e] for e in eps])
    b = np.array([res["with_station"]["by_ep"][e] for e in eps])
    d = b - a
    rng = np.random.default_rng(0)
    bs = [rng.choice(d, size=len(d), replace=True).mean() for _ in range(4000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"\ndelta {d.mean():+.4f}  95% CI [{lo:+.4f}, {hi:+.4f}]  "
          f"improved {(d == 1).sum()} worsened {(d == -1).sum()}")
    out = {"baseline": res["baseline"]["acc"],
           "with_station": res["with_station"]["acc"],
           "delta": round(float(d.mean()), 4),
           "ci": [round(float(lo), 4), round(float(hi), 4)],
           "per_family_baseline": res["baseline"]["per"],
           "per_family_with_station": res["with_station"]["per"]}
    with open("artifacts/station-ablation.json", "w") as f:
        json.dump(out, f, indent=1)
    print("wrote artifacts/station-ablation.json")


if __name__ == "__main__":
    main()
