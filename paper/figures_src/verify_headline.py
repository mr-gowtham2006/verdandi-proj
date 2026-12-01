#!/usr/bin/env python3
"""Verify the headline triad and persist the numbers the paper cites.

Runs (all from existing artifacts, no battery regeneration):
  E1  perfamily + station  -> 0.6952 upper bound and all 7 family values
  E3a severity split       -> caricature / incipient, n per rung
  E3b selective gate       -> coverage / accuracy / risk at target 0.60
  E4  second CV seed       -> baseline and station arms at seed 1

Writes one JSON into paper_workspace/experiments/.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from scripts.eval_stacked import _lambdarank_cv
from scripts.eval_station_features import build, evaluate, load_station_counts
from src.twin import _MACHINE_ORDER

M = list(_MACHINE_ORDER)
OUT = pathlib.Path("paper_workspace/experiments")


def perfamily(X, y, g, f, seed):
    pred = np.zeros(len(y))
    for fam in sorted(set(f)):
        mk = f == fam
        pred[mk] = _lambdarank_cv(X[mk], y[mk], g[mk], f[mk], seed,
                                  {"truncation_level": 5, "num_leaves": 7,
                                   "min_data_in_leaf": 20})
    return pred


def gate(oof, z):
    """Teacher-share margin gate, 2100 fit / 2100 eval, target coverage 0.60."""
    cols = [c for c in oof.columns if c.startswith("proba_")]
    mach = [c[6:] for c in cols if c[6:] != "none"]
    rows = []
    for ep, df in oof.groupby("ep"):
        pos = df[df.y == 1]
        if pos.empty or str(pos.root.mode().iloc[0]) == "none":
            continue
        shares = df[cols].mean().to_numpy()
        v = np.array([shares[[c[6:] for c in cols].index(m)] for m in mach])
        o = np.argsort(-v)
        mk = z["groups"] == ep
        hit = int(z["y"][mk][int(np.argmax(z["oof_pred"][mk]))] == 1)
        rows.append((int(ep), float(v[o[0]] - v[o[1]]), hit))
    d = pd.DataFrame(rows, columns=["ep", "margin", "hit"])
    idx = np.random.default_rng(0).permutation(len(d))
    fit, ev = d.iloc[idx[:2100]], d.iloc[idx[2100:]]
    q = np.quantile(fit.margin, 0.40)
    sel = ev[ev.margin >= q]
    return {"coverage": round(len(sel) / len(ev), 4),
            "accuracy": round(float(sel.hit.mean()), 4),
            "risk": round(1 - float(sel.hit.mean()), 4),
            "n_fit": 2100, "n_eval": 2100}


def severity(z, mag):
    rows = []
    for ep in np.unique(z["groups"]):
        mk = z["groups"] == ep
        o = np.argmax(z["oof_pred"][mk])
        rows.append((int(ep), int(z["y"][mk][o] == 1)))
    d = pd.DataFrame(rows, columns=["ep", "hit"])
    d["mag"] = d.ep.map(mag)
    d["rung"] = np.where(d.mag >= 3.0, "caricature",
                         np.where(d.mag > 0, "incipient", "clean"))
    return {k: {"n": int(v), "top1": round(float(g.hit.mean()), 4)}
            for k, v, g in ((k, len(g), g) for k, g in d.groupby("rung"))}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    on = pd.read_parquet("artifacts/onsets.parquet")
    st = load_station_counts(M)
    z = dict(np.load("artifacts/stage2-oof.npz", allow_pickle=True))
    out: dict = {}

    X0, y0, g0, f0 = build(oof, on, M, st, False)
    X1, y1, g1, f1 = build(oof, on, M, st, True)
    for tag, X, y, g, f, seed in (("baseline_s0", X0, y0, g0, f0, 0),
                                  ("station_s0", X1, y1, g1, f1, 0),
                                  ("baseline_s1", X0, y0, g0, f0, 1),
                                  ("station_s1", X1, y1, g1, f1, 1)):
        acc, per, _ = evaluate(_lambdarank_cv(
            X, y, g, f, seed, {"truncation_level": 5, "num_leaves": 7,
                               "min_data_in_leaf": 20}), g, y, f)
        out[tag] = {"pooled": round(acc, 4),
                    "per_family": {k: round(v, 4) for k, v in per.items()}}
        print(tag, out[tag]["pooled"], flush=True)

    pred = perfamily(X1, y1, g1, f1, 0)
    acc, per, _ = evaluate(pred, g1, y1, f1)
    out["station_perfamily_s0"] = {"pooled": round(acc, 4),
                                   "per_family": {k: round(v, 4) for k, v in per.items()}}
    print("station_perfamily_s0", out["station_perfamily_s0"], flush=True)

    mags = []
    for p in sorted(__import__("glob").glob("artifacts/m0b_mass_*.parquet")):
        t = pd.read_parquet(p, columns=["episode_id", "mag_sigma"])
        mags.append(t.groupby("episode_id")["mag_sigma"].max())
    out["severity"] = severity(z, pd.concat(mags))
    out["gate_sensor_only"] = gate(oof, z)
    (OUT / "headline_verification.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
