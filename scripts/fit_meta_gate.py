"""Fit the evidence-regime meta-gate (research D2/struct4) on SERVED records.

Per confirmed fault episode, replicates the diagnose_incident serve path
exactly (same detector confirm trigger + back-gate + radius-2 neighborhood
+ _eweight + rank_nodes + upstream path root label as
scripts/fit_calibration.py) and records 4 serve-time evidence-structure
features (src/gate_meta.meta_features). Fits standardized logistic
regression + Platt on non-held episodes, picks tau at risk<=0.3 on the
fit population, verifies once on held-5 machines.

Writes artifacts/gate-meta.json {weights, intercept, mu, sd, a, b, tau,
...}. Verdict SERVE only if the held-5 operating point meets the bar
(coverage>=0.10, risk<=0.30, Wilson lower selective acc>=0.60);
otherwise tau=+inf (closed).
"""

import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from src.confidence import pick_threshold, platt_fit, platt_predict
from src.diagnose import confirm_trigger
from src.gate_meta import FEATURES
from src.possibility import neighborhood, rank_nodes, upstream_paths
from src.twin import _DOWNSTREAM_MACHINES

HELD5 = ("ASM1", "ASM2", "B7P", "B9", "C6")
RISK_TARGET = 0.3
CONFIRM_THR = 0.6  # deployed retrieval operating point (2-of-3 confirm)
BACK = 16  # diagnose_incident default onset back-gate (ticks)


def _eweight(onset_kind: str, own_state: str) -> float:
    """Serve-time heuristic evidence score (mirrors diagnose_incident)."""
    if onset_kind == "state" and own_state == "DOWN":
        return 1.0
    if own_state == "STARVED" and onset_kind != "counter":
        return 0.1
    if onset_kind in ("state", "counter", "oracle"):
        return 0.6
    return 0.3


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def collect_struct() -> tuple[pd.DataFrame, dict]:
    """Served struct4 feature records per confirmed fault episode."""
    ons = pd.read_parquet("artifacts/onsets.parquet")
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    frz = pd.read_parquet("artifacts/frozen_oof.parquet")
    truth = oof[oof["y"] == 1].groupby("ep")["root"].agg(
        lambda s: s.mode().iloc[0]).to_dict()
    og = {ep: g for ep, g in ons.groupby("ep")}
    edges = {k: list(v) for k, v in _DOWNSTREAM_MACHINES.items()}
    rows, skipped = [], 0
    for ep, g in frz.groupby("ep"):
        if ep not in truth:
            continue
        gs = g.sort_values("start")
        trig = confirm_trigger(gs["p"].to_numpy(), gs["start"].to_numpy(),
                               CONFIRM_THR, m=2, n=3)
        if trig is None or ep not in og:
            skipped += 1
            continue
        kept = [r for r in og[ep].to_dict("records") if r["onset"] >= trig - BACK]
        if not kept:
            skipped += 1
            continue
        anchor = max(kept, key=lambda r: r["onset"])["machine"]
        changed = {r["machine"] for r in kept}
        nb = neighborhood(anchor, changed, edges, radius=2)
        ev = {r["machine"]: {"onset": int(r["onset"]),
                             "score": _eweight(r["onset_kind"], r["own_state"])}
              for r in kept if r["machine"] in nb}
        if not ev:
            skipped += 1
            continue
        probs = rank_nodes(ev, edges, trigger=anchor)
        if isinstance(probs, tuple):
            probs = probs[0]
        proot = upstream_paths(ev, edges, anchor)[0][0][0]
        down = sum(1 for r in kept if r["own_state"] == "DOWN")
        starved = sum(1 for r in kept if r["own_state"] == "STARVED")
        anchor_down = int(any(r["machine"] == anchor and r["own_state"] == "DOWN"
                              for r in kept))
        rows.append({"ep": ep, "anchor_down": anchor_down, "n_down": down,
                     "nev": len(ev), "n_starved": starved,
                     "correct": int(proot == str(truth[ep])),
                     "held": int(str(truth[ep]) in HELD5)})
    df = pd.DataFrame(rows)
    return df, {"n_served": len(df), "n_skipped": skipped}


def _wilson_lower(k: int, n: int, z: float = 1.96) -> float:
    if n == 0:
        return 0.0
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - m) / den)


def main() -> dict:
    from sklearn.linear_model import LogisticRegression

    df, info = collect_struct()
    feats = list(FEATURES)
    tr = (df.held == 0).to_numpy()
    va = (df.held == 1).to_numpy()
    Xtr = df[feats].to_numpy(dtype=float)[tr]
    ytr = df.correct.to_numpy()[tr]
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    clf = LogisticRegression(max_iter=5000, C=1.0).fit((Xtr - mu) / sd, ytr)
    s_tr = clf.predict_proba((Xtr - mu) / sd)[:, 1]
    a, b = platt_fit(s_tr, ytr)
    tau = pick_threshold(platt_predict(s_tr, a, b), ytr, RISK_TARGET)
    Xva = df[feats].to_numpy(dtype=float)[va]
    yva = df.correct.to_numpy()[va]
    s_va = clf.predict_proba((Xva - mu) / sd)[:, 1]
    sel = platt_predict(s_va, a, b) >= tau
    k = int(sel.sum())
    cov = k / len(yva)
    acc = float(yva[sel].mean()) if k else 0.0
    lo = _wilson_lower(int(yva[sel].sum()) if k else 0, k)
    bar = cov >= 0.10 and (1 - acc) <= 0.30 and lo >= 0.60
    art = {
        "weights": {f: float(c) for f, c in zip(feats, clf.coef_[0])},
        "intercept": float(clf.intercept_[0]),
        "mu": {f: float(v) for f, v in zip(feats, mu)},
        "sd": {f: float(v) for f, v in zip(feats, sd)},
        "a": float(a), "b": float(b),
        "tau": float(tau) if bar else float("inf"),
        "risk_target": RISK_TARGET,
        "coverage": cov if bar else 0.0,
        "verdict": "SERVE" if bar else "RE-PICK-or-RE-SCOPE",
        "fit": {"n": int(tr.sum()), "served_forced_top1": float(ytr.mean()),
                "inputs": {"onsets": "artifacts/onsets.parquet",
                           "frozen_oof": "artifacts/frozen_oof.parquet",
                           "oof_identity": "artifacts/oof_identity.parquet"},
                "sha256": {"onsets": _sha("artifacts/onsets.parquet"),
                           "frozen_oof": _sha("artifacts/frozen_oof.parquet"),
                           "oof_identity": _sha("artifacts/oof_identity.parquet")},
                "skipped": info["n_skipped"]},
        "verify": {"slice": "exclude-held held-5 served episodes",
                   "n": int(va.sum()), "coverage": cov, "accuracy": acc,
                   "accuracy_low_ci": lo, "n_covered": k,
                   "base_rate": float(yva.mean()), "budget": RISK_TARGET},
        "scope_note": "Evidence-regime correctness gate (struct4): standardized "
                      "logreg on {anchor_down, n_down, nev, n_starved} + Platt. "
                      "Rank/order untouched (gate-only, never re-rank). Opt-in only: "
                      "diagnose_incident(meta_gate=...) — default path unchanged.",
    }
    with open("artifacts/gate-meta.json", "w", encoding="utf-8") as f:
        json.dump(art, f, indent=2)
    print(f"fit n={tr.sum()} verify n={va.sum()}: "
          f"cov={cov:.3f} acc={acc:.3f} lowCI={lo:.3f} (k={k}) "
          f"-> {'SERVE' if bar else 'RE-PICK-or-RE-SCOPE'}")
    print("saved artifacts/gate-meta.json")
    return art


if __name__ == "__main__":
    main()
