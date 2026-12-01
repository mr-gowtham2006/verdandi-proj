"""Serve-time diagnosis for finished episodes (frontend pipeline contract).

One-shot chain over the cached episode record: record -> frames ->
serve trigger (earliest machine onset >= 100, no GT) -> measured scores ->
diagnose_incident (fail-closed calibration + opt-in meta-gate) ->
packet/decision/card/dossier. Template decision only (deterministic,
offline); identical inputs yield identical outputs, cached per episode.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

MIN_TRIGGER_STEP = 100
WINDOW = 40

SCOPE_DECIDED = "ship"
SCOPE_FOR_ABSTAIN = {
    "low-confidence-calibrated": "abstain_low_conf",
    "silent-clean": "abstain_sensor",
    "low-recall": "abstain_paths",
    "single-node": "abstain_paths",
    "tev-abstain": "abstain_tev",
}

# Serve-safe copies of scripts/report_incident.py helpers. The bridge image
# has no /app/scripts, so serving code must not import it; these are kept
# byte-behavior-identical to the eval originals by the shared test suite.
# Canonical source: scripts/report_incident.py (measure_scores, build_flow,
# template_decision, _verify_verbatim, SCOPE_*).


def measure_scores(g: pd.DataFrame, obs_cols: list[str], diag: list[dict],
                   trigger: int, window: int = WINDOW) -> dict[str, float]:
    """Per-machine detection strength: max |prefix-z| over [trigger, +window)."""
    from src.diagnose import _znorm

    scores: dict[str, float] = {}
    for r in diag:
        col = f"obs_{r['machine']}"
        if col not in g.columns or "step" not in g.columns:
            scores[r["machine"]] = 0.0
            continue
        v = g[col].to_numpy(dtype=float)
        z = np.abs(_znorm(v))
        steps = g["step"].to_numpy()
        sel = (steps >= trigger) & (steps < trigger + window)
        scores[r["machine"]] = float(z[sel].max()) if sel.any() else 0.0
    return scores


def build_flow(g: pd.DataFrame, diag: list[dict], trigger: int) -> dict:
    """Deterministic flow annotation: post-trigger window stats per machine."""
    flow: dict = {"trigger": int(trigger), "n_trace": len(diag)}
    for r in diag:
        col = f"obs_{r['machine']}"
        m = r["machine"]
        if col in g.columns and "step" in g.columns:
            steps = g["step"].to_numpy()
            seg = g[(steps >= trigger) & (steps < trigger + 8)][col].to_numpy(dtype=float)
            flow[m] = {
                "mean": round(float(seg.mean()), 6) if len(seg) else None,
                "n": int(len(seg)),
            }
        else:
            flow[m] = {"mean": None, "n": 0}
    return flow


def template_decision(packet: dict) -> dict:
    """Offline template decision: every number verbatim-copied from the packet."""
    decided = packet.get("verdict") != "abstain" and packet.get("root") is not None
    top1 = (packet.get("confidence") or {}).get("top1")
    if not decided:
        return {
            "spec": "template-v1",
            "packet_id": packet.get("id"),
            "machine": None,
            "machine_prob": None,
            "fault_family": packet.get("fault_family"),
            "family_prob": None,
            "severity": None,
            "severity_prob": None,
            "verdict": "abstain",
        }
    return {
        "spec": "template-v1",
        "packet_id": packet.get("id"),
        "machine": packet.get("root"),
        "machine_prob": top1,
        "fault_family": packet.get("fault_family"),
        "family_prob": top1,
        "severity": "SEV3",
        "severity_prob": top1,
        "verdict": "decided",
    }


def verify_verbatim(packet: dict, decision: dict, card: dict, dossier: dict) -> None:
    """Fail loud on any invented number: card/dossier must copy, never compute."""
    if card.get("verdict") == "decided":
        assert card["confidence"] == (packet.get("confidence") or {}).get("top1"), \
            "card confidence must verbatim-copy packet confidence top1"
        assert card["machine_prob"] == decision.get("machine_prob"), \
            "card machine_prob must verbatim-copy the decision"
    assert dossier.get("paths") == packet.get("paths"), \
        "dossier paths must verbatim-copy packet paths"
    assert dossier.get("confidence") == packet.get("confidence"), \
        "dossier confidence must verbatim-copy packet confidence"


def record_to_frame(record: dict[str, Any]) -> tuple[pd.DataFrame, list[str]]:
    """Record arrays -> step-indexed frame with obs_/state_ columns."""
    from services.sim_bridge.schema import _machines
    from src.twin import MACHINE_INDEX

    order = _machines(record)
    idx = MACHINE_INDEX
    n = int(record["T"])
    data: dict[str, Any] = {"episode_id": [1] * n, "step": list(range(n))}
    obs_cols = []
    for m in order:
        col = f"obs_{m}"
        obs_cols.append(col)
        data[col] = [float(v) for v in record["obs"][idx[m]]]
        states = [str(v) for v in record["states"][idx[m]]]
        data[f"state_{m}"] = states
        tput = np.asarray(record["throughput"][idx[m]], dtype=float)
        data[f"tput_{m}"] = tput
        data[f"current_{m}"] = [float(v) for v in record["currents"][idx[m]]]
        data[f"tputlag_{m}"] = np.concatenate(([0.0], tput[:-1]))
        down = (np.asarray(states) == "DOWN").astype(float)
        run = 0.0
        downrun = np.empty(len(down), dtype=float)
        for i, v in enumerate(down):
            run = run + 1.0 if v else 0.0
            downrun[i] = run
        data[f"downrun_{m}"] = downrun
        dwell = np.empty(len(states), dtype=float)
        run, prev = 0.0, None
        for i, v in enumerate(states):
            run = run + 1.0 if v == prev else 1.0
            dwell[i] = run
            prev = v
        data[f"dwell_{m}"] = dwell
    return pd.DataFrame(data), obs_cols


def serve_trigger(g: pd.DataFrame, obs_cols: list[str]) -> int | None:
    """Earliest machine onset at/after MIN_TRIGGER_STEP (no GT involved).

    Mirrors the eval trigger role (first fault tick) with a measured
    residual/state onset instead of the ground-truth mask.
    """
    from src.diagnose import episode_nominal, machine_onset, robust_sigma

    nominal = episode_nominal(g, obs_cols)
    sigma = robust_sigma(g, obs_cols)
    best: int | None = None
    for j, c in enumerate(obs_cols):
        try:
            tick, _kind = machine_onset(g, c, float(nominal[j]), float(sigma[j]))
        except Exception:  # noqa: BLE001 - one bad channel never kills the scan
            continue
        if tick >= MIN_TRIGGER_STEP and (best is None or tick < best):
            best = int(tick)
    return best


def diagnose_record(record: dict[str, Any], seed: int = 0) -> dict[str, Any]:
    """Full chain for one cached record. Pure function of the record."""
    from src.diagnose import diagnose_from_trigger, diagnose_incident
    from src.packet import emit_packet
    from src.reporter import build_card, build_dossier
    from src.twin import _DOWNSTREAM_MACHINES

    g, obs_cols = record_to_frame(record)
    edges = {k: list(v) for k, v in _DOWNSTREAM_MACHINES.items()}
    trigger = serve_trigger(g, obs_cols)

    try:
        from src.calibration_artifact import load_calibrator

        cal = dict(load_calibrator())
        cal_source = "real"
    except Exception:  # noqa: BLE001 - fail-closed: no gate without artifact
        return {
            "trigger": trigger,
            "report": {"root": None, "abstain": "gate-unavailable"},
            "packet": None, "decision": None, "card": None,
            "dossier": None, "calibrator_source": "missing",
            "meta_gate": False, "scores_source": "none",
        }
    try:
        from src.gate_meta import load_meta_gate

        meta = dict(load_meta_gate())
        meta_on = True
    except Exception:  # noqa: BLE001 - meta-gate is opt-in; margin path decides
        meta, meta_on = None, False

    if trigger is None:
        kept: list[dict] = []
        scores = None
        report = {"root": None, "abstain": "silent-clean"}
    else:
        kept = diagnose_from_trigger(g, obs_cols, trigger, back=16)
        scores = measure_scores(g, obs_cols, kept, trigger)
        report = diagnose_incident(
            g, obs_cols, trigger, edges, seed=seed,
            fault_family="unknown", scores=scores, calibrator=cal,
            **({"meta_gate": meta} if meta_on else {}),
        )
    reason = report.get("abstain")
    paths = [(list(p), float(v)) for p, v in (report.get("paths") or [])]
    confidence = dict(report.get("confidence") or {})
    flow = build_flow(g, kept, trigger) if trigger is not None else {}
    top = kept[0] if kept else None
    sensor_verdict = top["coord_class"] if top else "abstain"

    if reason is None:
        packet = emit_packet(
            kept, trigger=trigger, sensor_verdict=sensor_verdict,
            fault_family="unknown", ep=seed, paths=paths,
            confidence=confidence, flow=flow)
    else:
        packet = emit_packet(
            [], trigger=trigger, sensor_verdict=sensor_verdict,
            fault_family="unknown", ep=seed, paths=paths,
            confidence=confidence, flow=flow)
    decision = template_decision(packet)
    card = build_card(packet, decision)
    dossier = build_dossier(packet, decision)
    verify_verbatim(packet, decision, card, dossier)

    covered = reason is None
    return {
        "trigger": trigger,
        "report": {"root": report.get("root"), "abstain": reason,
                   "paths": report.get("paths"),
                   "confidence": confidence},
        "packet": packet, "decision": decision, "card": card,
        "dossier": dossier,
        "calibrator_source": cal_source, "meta_gate": meta_on,
        "scores_source": "measured-z" if scores else "heuristic-eweight",
    }
