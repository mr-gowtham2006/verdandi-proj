"""Leakage-robustness ablation for the accounting observables.

The paper's central claim is that per-station accounting (scrap / reject /
quarantine) is what makes loss and quality diagnosable. A reviewer's
objection is that this encodes the answer.

This tests how much of the gain survives realistic degradation of that
observable, without regenerating the battery (perturbation is applied to
the per-episode counts before feature building):

  exact       current: every event attributed to its true station
  attrib50    50% of events attributed correctly, 50% scattered at random
  attrib25    same, 25% correct (poor traceability)
  line        counts aggregated to 5 line groups (station identity lost)
  binary      present/absent only, no magnitude

If accuracy holds up under attrib50 the finding is robust to imperfect
traceability, which is what real MES data looks like.
"""

from __future__ import annotations

import glob
import json

import numpy as np
import pandas as pd

from scripts.eval_stacked import _direction_feats, _lambdarank_cv
from scripts.eval_station_features import evaluate
from src.twin import _MACHINE_ORDER

LINE_A = ["A0", "A1", "A2", "A7", "A8", "A9"]
LINE_B = ["B0", "B1", "B2", "B7P", "B7S", "B8", "B9"]
LINE_C = ["C0", "C1", "C2", "C6", "C7"]
ASSEMBLY = ["ASM0", "ASM1", "INSP0", "ASM2", "RWK0"]
PACKAGING = ["PKG0", "PKG1", "PKG2"]
GROUPS = {"line-A": LINE_A, "line-B": LINE_B, "line-C": LINE_C,
          "cell": ASSEMBLY, "packaging": PACKAGING}


def load_counts(machines):
    parts = []
    for p in sorted(glob.glob("artifacts/m0b_mass_*.parquet")):
        cols = (["episode_id"]
                + [f"lost_by_machine_{m}" for m in machines]
                + [f"reject_by_machine_{m}" for m in machines]
                + [f"defect_by_machine_{m}" for m in machines])
        parts.append(pd.read_parquet(p, columns=cols).drop_duplicates("episode_id"))
    t = pd.concat(parts, ignore_index=True)
    out = {}
    for _, r in t.iterrows():
        ep = int(r["episode_id"])
        out[ep] = {
            m: (int(r[f"lost_by_machine_{m}"]),
                int(r[f"reject_by_machine_{m}"]),
                int(r[f"defect_by_machine_{m}"]))
            for m in machines
        }
    return out


def perturb(station, machines, mode, rng):
    """Return a new ep -> machine -> (lost, reject, defect) mapping."""
    out = {}
    for ep, per_m in station.items():
        if mode == "exact":
            out[ep] = dict(per_m)
            continue
        if mode == "binary":
            out[ep] = {m: tuple(1 if v > 0 else 0 for v in triple)
                       for m, triple in per_m.items()}
            continue
        if mode.startswith("attrib"):
            keep = float(mode.replace("attrib", "")) / 100.0
            new = {m: [0, 0, 0] for m in machines}
            for m, triple in per_m.items():
                for k, v in enumerate(triple):
                    kept = round(v * keep)
                    new[m][k] += kept
                    for _ in range(v - kept):
                        tgt = machines[int(rng.integers(0, len(machines)))]
                        new[tgt][k] += 1
            out[ep] = {m: tuple(new[m]) for m in machines}
            continue
        if mode == "line":
            # Aggregate to groups, then hand every machine in a group its
            # group total -- station identity inside a line is destroyed.
            new = {}
            for members in GROUPS.values():
                tot = [0, 0, 0]
                for m in members:
                    triple = per_m.get(m, (0, 0, 0))
                    for k in range(3):
                        tot[k] += triple[k]
                for m in members:
                    new[m] = tuple(tot)
            for m in machines:
                new.setdefault(m, (0, 0, 0))
            out[ep] = new
            continue
        raise ValueError(mode)
    return out


def build(oof, onsets, machines, station):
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
        tot = np.array([sum(st.get(m, (0, 0, 0))[k] for m in machines)
                        for k in range(3)], dtype=float)
        for m in machines:
            lo, rj, dfct = st.get(m, (0, 0, 0))
            row = [sh[m], mx[m], float(rank[m]), (sh[m] - mu) / sd,
                   top1 - sh[m],
                   top2 - sh[m] if sh[m] < top1 else top1 - top2]
            row += list(df_[m])
            row += [float(lo), float(rj), float(dfct),
                    float(lo) / max(1.0, tot[0]),
                    float(rj) / max(1.0, tot[1]),
                    float(dfct) / max(1.0, tot[2])]
            rows.append(row)
            y.append(1 if m == root else 0)
            groups.append(int(ep))
            fam.append(family)
    return np.array(rows), np.array(y), np.array(groups), np.array(fam)


def main():
    machines = list(_MACHINE_ORDER)
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    onsets = pd.read_parquet("artifacts/onsets.parquet")
    base = load_counts(machines)
    print(f"{len(base)} episodes", flush=True)

    results = {}
    for mode in ("exact", "attrib50", "attrib25", "line", "binary"):
        rng = np.random.default_rng(0)
        station = perturb(base, machines, mode, rng)
        X, y, groups, fam = build(oof, onsets, machines, station)
        pred = _lambdarank_cv(X, y, groups, fam, 0,
                              {"truncation_level": 5, "num_leaves": 7,
                               "min_data_in_leaf": 20})
        acc, per, _ = evaluate(pred, groups, y, fam)
        results[mode] = {"pooled": acc, "per": per}
        print(f"{mode:9s} pooled={acc:.4f}  loss={per.get('loss', 0):.3f} "
              f"quality={per.get('quality', 0):.3f}", flush=True)

    with open("artifacts/leakage-robustness.json", "w") as f:
        json.dump(results, f, indent=1)
    print("\nwrote artifacts/leakage-robustness.json")


if __name__ == "__main__":
    main()
