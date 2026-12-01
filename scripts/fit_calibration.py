"""Fit Task-7 calibration artifact on SERVED rank_nodes margins (PRISSUE-61).

Per confirmed fault episode, replicates the diagnose_incident serve path
exactly (cached diagnose_multi_origin onsets + detector confirm trigger +
radius-2 neighborhood + heuristic _eweight + rank_nodes + upstream path
root) and records the T-scaled rank_nodes margin with the served-decision
label (upstream path root == truth root). Platt (a, b) is fit on
non-held served margins; tau is picked at risk<=0.3 on the same fit
population. If no threshold meets the budget, the shipped tau is +inf
(gate closed) — a budget-violating fallback tau is never shipped.

Reads artifacts/onsets.parquet + artifacts/frozen_oof.parquet +
artifacts/oof_identity.parquet (truth roots only). Never imports
src/calibrate (twin acquisition) or detector code. Writes
artifacts/calibration.json {T, a, b, tau, ...}.
"""

import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from src import config
from src.calibration_artifact import scaled_margin
from src.confidence import pick_threshold, platt_fit, platt_predict
from src.diagnose import confirm_trigger
from src.possibility import neighborhood, rank_nodes, upstream_paths
from src.twin import _DOWNSTREAM_MACHINES

HELD5 = ("ASM1", "ASM2", "B7P", "B9", "C6")
T_FROZEN = 2.58  # carried from the 11-11 teacher fit; scaling only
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


def collect_served() -> tuple[np.ndarray, np.ndarray, np.ndarray, dict]:
    """Served (margin, served_correct, is_held) per confirmed fault episode.

    served_correct = (upstream path root == truth root): the correctness
    of the decision the gate actually releases.
    """
    from src.twin import _MACHINE_ORDER  # noqa: F401 (lineage pin, unused)

    ons = pd.read_parquet("artifacts/onsets.parquet")
    oof = pd.read_parquet("artifacts/oof_identity.parquet")
    frz = pd.read_parquet("artifacts/frozen_oof.parquet")
    truth = oof[oof["y"] == 1].groupby("ep")["root"].agg(
        lambda s: s.mode().iloc[0]).to_dict()
    og = {ep: g for ep, g in ons.groupby("ep")}
    edges = {k: list(v) for k, v in _DOWNSTREAM_MACHINES.items()}
    margins, correct, held, skipped = [], [], [], 0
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
        margin, _ = scaled_margin(probs, T_FROZEN)
        proot = upstream_paths(ev, edges, anchor)[0][0][0]
        margins.append(margin)
        correct.append(1 if proot == str(truth[ep]) else 0)
        held.append(1 if str(truth[ep]) in HELD5 else 0)
    info = {"n_served": len(margins), "n_skipped": skipped,
            "confirm_thr": CONFIRM_THR, "back": BACK}
    return (np.array(margins), np.array(correct, dtype=int),
            np.array(held, dtype=int), info)


def main() -> dict:
    margins, correct, held, info = collect_served()
    tr = held == 0
    a, b = platt_fit(margins[tr], correct[tr])
    tau_fit = pick_threshold(platt_predict(margins[tr], a, b), correct[tr],
                             RISK_TARGET)
    conf_tr = platt_predict(margins[tr], a, b)
    train_risk = float(1 - correct[tr][conf_tr >= tau_fit].mean()) \
        if (conf_tr >= tau_fit).sum() else 1.0
    # Fail-closed: a fallback tau that violates the budget on its own fit
    # population is never shipped; the gate stays closed instead.
    best_acc = max(
        (float(correct[tr][margins[tr] >= q].mean())
         for q in np.quantile(margins[tr], np.linspace(0, 1, 51))
         if (margins[tr] >= q).sum() >= 20),
        default=0.0)
    gate_closed = bool(train_risk > RISK_TARGET or best_acc < 1 - RISK_TARGET)
    tau = float("inf") if gate_closed else float(tau_fit)
    # VERIFY transfer: shipped tau on exclude-held held-5 served episodes.
    conf_h = platt_predict(margins[held == 1], a, b)
    corr_h = correct[held == 1]
    cov_m = conf_h >= tau
    transfer = {
        "slice": "exclude-held held-5 served episodes (rank_nodes margins)",
        "n": int((held == 1).sum()),
        "tau_applied": tau,
        "coverage": float(cov_m.mean()) if len(corr_h) else 0.0,
        "risk": float(1 - corr_h[cov_m].mean()) if cov_m.sum() else 1.0,
        "n_covered": int(cov_m.sum()),
        "budget": RISK_TARGET,
    }
    transfer["verdict"] = ("SERVE" if transfer["risk"] <= RISK_TARGET
                           else "RE-PICK-or-RE-SCOPE")
    artifact = {
        "T": T_FROZEN,
        "a": float(a),
        "b": float(b),
        "tau": tau,
        "risk_target": RISK_TARGET,
        "coverage": transfer["coverage"],
        "verdict": transfer["verdict"],
        "margin_def": "top1-top2 of T-scaled SERVED rank_nodes possibility "
                      "probs via p^(1/T) renormalization "
                      "(src.calibration_artifact.scaled_margin); fit on "
                      "confirmed fault episodes through the serve-time "
                      "evidence path; label = upstream path root == truth",
        "fit": {
            "n": int(tr.sum()),
            "held": "ASM1/ASM2/B7P/B9/C6",
            "population": "detector-confirmed (2-of-3 @0.6) fault episodes "
                          "with non-empty serve evidence",
            "served_forced_top1_fit": float(correct[tr].mean()),
            "served_forced_top1_held": float(corr_h.mean()) if len(corr_h) else 0.0,
            "tau_best_effort": float(tau_fit),
            "tau_best_effort_train_risk": train_risk,
            "tau_best_effort_train_coverage": float((conf_tr >= tau_fit).mean()),
            "best_slice_acc_train": best_acc,
            "gate_closed": gate_closed,
            "inputs": {
                "onsets": "artifacts/onsets.parquet",
                "frozen_oof": "artifacts/frozen_oof.parquet",
                "oof_identity": "artifacts/oof_identity.parquet",
            },
            "sha256": {
                "onsets": _sha("artifacts/onsets.parquet"),
                "frozen_oof": _sha("artifacts/frozen_oof.parquet"),
                "oof_identity": _sha("artifacts/oof_identity.parquet"),
            },
            "skipped": info["n_skipped"],
        },
        "lineage_11_11": {
            "T": 2.58,
            "tau": 0.739,
            "coverage": 0.337,
            "risk": 0.300,
            "n": 8945,
            "source": "docs/DIAGNOSIS_QUALITY.md transfer row "
                      "(teacher windows); SUPERSEDED — teacher margins do "
                      "not transfer to the served rank_nodes space",
        },
        "verify": transfer,
        "scope_note": "Platt is monotone in margin (a>0) when shippable. "
                      "No served operating point meets risk<=0.3 on the "
                      "current battery, so the gate ships CLOSED (tau=+inf): "
                      "every multi-node incident abstains via the existing "
                      "low-confidence-calibrated card. Re-scope (stronger "
                      "served ranker evidence) or re-pick only with fresh "
                      "exclude-held evidence. Never serve the ranker "
                      "tau=0.187 here (different space, Task 75).",
        "code_version": config.CODE_VERSION,
    }
    with open("artifacts/calibration.json", "w", encoding="utf-8") as f:
        json.dump(artifact, f, indent=2)
    print(f"T={T_FROZEN} a={a:.4f} b={b:.4f} tau_best_effort={tau_fit:.4f} "
          f"train_risk={train_risk:.3f} best_slice_acc={best_acc:.3f} "
          f"-> shipped tau={tau}")
    print(f"VERIFY transfer: coverage={transfer['coverage']:.3f} "
          f"risk={transfer['risk']:.3f} (n={transfer['n']}) -> "
          f"{transfer['verdict']}")
    print("saved artifacts/calibration.json")
    return artifact


if __name__ == "__main__":
    main()
