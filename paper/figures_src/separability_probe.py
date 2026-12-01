#!/usr/bin/env python3
"""Per-machine separability probe (paper Fig. 2/3 + Table II).

For every faulted episode and every machine, build a deviation feature
vector against that machine's own clean prefix, then ask a supervised
classifier whether the root machine is separable from the other 25.

The fault window is the injected interval (oracle timing). This is a
*separability upper bound* — "is the answer in the data at all?" — not a
deployable score. The deployed ranker uses detected onsets instead.

Outputs JSON + an OOF npz; never writes into the repository's artifacts/.
"""
from __future__ import annotations

import argparse
import glob
import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from src.twin import _MACHINE_ORDER  # noqa: E402

MACHINES = list(_MACHINE_ORDER)
SENSOR_CHANNELS = ("obs", "tput", "tputlag", "dwell", "current", "wstate",
                   "downrun", "state")
ACCOUNTING = ("lost_by_machine", "reject_by_machine", "defect_by_machine")


def feats_for_episode(df: pd.DataFrame):
    """Return (26, n_ch*3) sensor deviations, (26,3) accounting, (26,n_ch) means."""
    fm = df["fault_mask"].to_numpy(int)
    win = fm == 1
    if not win.any():
        return None, None, None
    t0 = int(np.argmax(win))
    t = np.arange(len(df))
    pre = (t >= 15) & (t < t0)
    if pre.sum() < 20:
        pre = t < t0
    if pre.sum() < 10:
        return None, None, None
    blocks, means = [], []
    for ch in SENSOR_CHANNELS:
        per_m = []
        for m in MACHINES:
            c = f"{ch}_{m}"
            if c not in df.columns:
                per_m.append([0.0, 0.0, 0.0])
                continue
            if ch == "state":
                v = (df[c].astype(str).to_numpy() == "DOWN").astype(float)
            else:
                v = df[c].to_numpy(float)
            base = v[pre]
            mu, sd = float(np.nanmean(base)), float(np.nanstd(base)) + 1e-6
            z = (v[win] - mu) / sd
            per_m.append([z.mean(), np.abs(z).max(), z.std()])
        per_m = np.array(per_m)  # (26, 3)
        blocks.append(per_m)
        means.append(per_m[:, 0])
    X = np.stack(blocks, axis=1).reshape(len(MACHINES), -1)  # (26, ch*3)
    D = np.stack(means, axis=1)  # (26, ch)
    acc = []
    for ch in ACCOUNTING:
        if f"{ch}_{MACHINES[0]}" in df.columns:
            acc.append([float(df[f"{ch}_{m}"].iloc[0]) for m in MACHINES])
    return X, (np.array(acc).T if acc else np.zeros((len(MACHINES), 0))), D


def build(shards):
    Xs, As, Ds, ys, gs, fs = [], [], [], [], [], []
    for p in shards:
        names = pq.ParquetFile(p).schema_arrow.names
        cols = ["episode_id", "fault_mask", "root_id", "family"]
        cols += [f"{ch}_{m}" for ch in SENSOR_CHANNELS for m in MACHINES]
        cols += [f"{ch}_{m}" for ch in ACCOUNTING for m in MACHINES]
        d = pq.read_table(p, columns=[c for c in cols if c in names]).to_pandas()
        for ep, g in d.groupby("episode_id", sort=True):
            root = str(g["root_id"].mode().iloc[0])
            if root == "none":
                continue
            X, A, D = feats_for_episode(g)
            if X is None:
                continue
            Xs.append(X)
            As.append(A)
            Ds.append(D)
            ys.append(np.array([1 if m == root else 0 for m in MACHINES]))
            gs.append(np.full(len(MACHINES), int(ep)))
            fs.append(np.full(len(MACHINES), str(g["family"].mode().iloc[0])))
    return (np.vstack(Xs), np.vstack(As), np.stack(Ds),
            np.concatenate(ys), np.concatenate(gs), np.concatenate(fs))


def evaluate(X, y, groups, seed=0):
    oof = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=3).split(X, y, groups):
        clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.08,
                                             max_leaf_nodes=15, random_state=seed)
        clf.fit(X[tr], y[tr])
        oof[te] = clf.predict_proba(X[te])[:, 1]
    auc = float(roc_auc_score(y, oof))
    hits = n = 0
    for ep in np.unique(groups):
        m = groups == ep
        hits += int(y[m][int(np.argmax(oof[m]))] == 1)
        n += 1
    return auc, hits / n, oof


def bootstrap_auc(y, oof, groups, reps=1000, seed=0):
    eps = np.unique(groups)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(reps):
        pick = rng.choice(eps, size=len(eps), replace=True)
        idx = np.concatenate([np.where(groups == e)[0] for e in pick])
        vals.append(roc_auc_score(y[idx], oof[idx]))
    return [round(float(np.percentile(vals, 2.5)), 4),
            round(float(np.percentile(vals, 97.5)), 4)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="paper_workspace/experiments/separability.json")
    ap.add_argument("--oof", default="paper_workspace/experiments/separability_oof.npz")
    a = ap.parse_args()
    shards = sorted(glob.glob("artifacts/m0b_mass_*.parquet"))
    X, A, D, y, g, f = build(shards)
    print(f"rows={len(y)} episodes={len(np.unique(g))} sensor_feats={X.shape[1]}", flush=True)
    Xa = np.hstack([X, A])
    out = {"n_rows": int(len(y)), "n_episodes": int(len(np.unique(g))),
           "note": "window = injected fault interval (oracle timing); separability upper bound",
           "channels": list(SENSOR_CHANNELS), "per_family": {}}
    eps_all = np.unique(g)
    fam_ep = {ep: str(f[g == ep][0]) for ep in eps_all}
    y_ep = y.reshape(-1, len(MACHINES))
    for fam in sorted(set(f)):
        mk = f == fam
        auc_s, top_s, oof_s = evaluate(X[mk], y[mk], g[mk])
        auc_a, top_a, oof_a = evaluate(Xa[mk], y[mk], g[mk])
        eps = np.unique(g[mk])
        idx = [i for i, ep in enumerate(eps_all) if fam_ep[ep] == fam]
        rates = {}
        for j, ch in enumerate(SENSOR_CHANNELS):
            rates[ch] = round(float(np.mean(
                [np.argmax(D[i, :, j]) == np.argmax(y_ep[i]) for i in idx])), 4)
        out["per_family"][fam] = {
            "n_episodes": int(len(eps)),
            "auc_sensor": round(auc_s, 4),
            "auc_sensor_ci": bootstrap_auc(y[mk], oof_s, g[mk]),
            "top1_sensor": round(top_s, 4),
            "auc_sensor_plus_accounting": round(auc_a, 4),
            "auc_sensor_plus_accounting_ci": bootstrap_auc(y[mk], oof_a, g[mk]),
            "top1_sensor_plus_accounting": round(top_a, 4),
            "root_most_deviant_rate": rates,
        }
        print(fam, out["per_family"][fam], flush=True)
    auc_s, top_s, oof_s = evaluate(X, y, g)
    auc_a, top_a, oof_a = evaluate(Xa, y, g)
    out["pooled"] = {"auc_sensor": round(auc_s, 4), "top1_sensor": round(top_s, 4),
                     "auc_sensor_plus_accounting": round(auc_a, 4),
                     "top1_sensor_plus_accounting": round(top_a, 4)}
    print("pooled", out["pooled"], flush=True)
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(a.out).write_text(json.dumps(out, indent=1))
    np.savez_compressed(a.oof, y=y, groups=g, fam=f, sensor=oof_s, accounting=oof_a)
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
