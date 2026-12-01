"""Evidence-regime meta-gate tests (research: gate-reopening D2/struct4).

TDD: these fail until src/gate_meta.py + diagnose wiring land.
Hermetic, CPU-only. sklearn is already a prod dep (HistGBM).
"""

import json

import numpy as np
import pandas as pd
import pytest


def _kept_down_anchor():
    return [
        {"machine": "A0", "onset": 180, "onset_kind": "state", "own_state": "DOWN"},
        {"machine": "B7", "onset": 190, "onset_kind": "state", "own_state": "STARVED"},
    ]


def test_meta_features_down_anchor():
    from src.gate_meta import meta_features

    f = meta_features(_kept_down_anchor(), anchor="A0", nev=2)
    assert f == {"anchor_down": 1, "n_down": 1, "nev": 2, "n_starved": 1}


def test_meta_features_quiet_episode():
    from src.gate_meta import meta_features

    kept = [
        {"machine": "C6", "onset": 200, "onset_kind": "counter", "own_state": "RUN"},
    ]
    f = meta_features(kept, anchor="C6", nev=1)
    assert f == {"anchor_down": 0, "n_down": 0, "nev": 1, "n_starved": 0}


def test_meta_gate_artifact_roundtrip(tmp_path):
    from src.gate_meta import load_meta_gate

    art = {
        "weights": {"anchor_down": 0.7, "n_down": 0.5, "nev": 0.2, "n_starved": -0.5},
        "intercept": -1.7,
        "mu": {"anchor_down": 0.0, "n_down": 0.1, "nev": 2.4, "n_starved": 2.0},
        "sd": {"anchor_down": 0.1, "n_down": 0.3, "nev": 1.0, "n_starved": 1.5},
        "a": 6.8,
        "b": -2.9,
        "tau": 0.42,
        "risk_target": 0.3,
        "verdict": "SERVE",
    }
    p = tmp_path / "gate-meta.json"
    p.write_text(json.dumps(art), encoding="utf-8")
    gate = load_meta_gate(str(p))
    assert gate["tau"] == pytest.approx(0.42)
    assert gate["weights"]["n_down"] == pytest.approx(0.5)


def test_meta_gate_missing_raises_fail_closed(tmp_path):
    from src.gate_meta import load_meta_gate

    with pytest.raises(FileNotFoundError):
        load_meta_gate(str(tmp_path / "absent.json"))


def test_meta_gate_nonserve_verdict_stays_closed(tmp_path):
    from src.gate_meta import load_meta_gate

    art = {
        "weights": {"anchor_down": 0.7, "n_down": 0.5, "nev": 0.2, "n_starved": -0.5},
        "intercept": -1.7,
        "mu": {"anchor_down": 0.0, "n_down": 0.1, "nev": 2.4, "n_starved": 2.0},
        "sd": {"anchor_down": 0.1, "n_down": 0.3, "nev": 1.0, "n_starved": 1.5},
        "a": 6.8,
        "b": -2.9,
        "tau": 0.42,
        "risk_target": 0.3,
        "verdict": "RE-PICK-or-RE-SCOPE",
    }
    p = tmp_path / "gate-meta.json"
    p.write_text(json.dumps(art), encoding="utf-8")
    gate = load_meta_gate(str(p))
    assert gate["tau"] == float("inf")


def test_meta_conf_monotone_in_evidence():
    from src.gate_meta import load_meta_gate, meta_conf

    gate = load_meta_gate("artifacts/gate-meta.json")
    lo, _ = meta_conf({"anchor_down": 0, "n_down": 0, "nev": 1, "n_starved": 3}, gate)
    hi, _ = meta_conf({"anchor_down": 1, "n_down": 2, "nev": 4, "n_starved": 0}, gate)
    assert hi > lo


def test_shipped_artifact_meets_bar():
    from src.gate_meta import load_meta_gate

    gate = load_meta_gate("artifacts/gate-meta.json")
    assert gate["verdict"] == "SERVE"
    v = gate["verify"]
    assert v["coverage"] >= 0.10
    assert 1 - v["accuracy"] <= 0.30
    assert v["accuracy_low_ci"] >= 0.60


def _incident_df():
    n = 300
    rng = np.random.default_rng(1)
    return pd.DataFrame(
        {
            "episode_id": [1] * n,
            "step": list(range(n)),
            "obs_A0": np.concatenate([rng.normal(0, 1, 160), rng.normal(0, 1, 140) + 6.0]),
            "obs_B0": np.concatenate([rng.normal(0, 1, 200), rng.normal(0, 1, 100) + 6.0]),
            "state_A0": ["RUN"] * 160 + ["DOWN"] * 140,
            "state_B0": ["RUN"] * 200 + ["STARVED"] * 100,
        }
    )


_EDGES = {"A0": ["B0"], "B0": []}
_COLS = ["obs_A0", "obs_B0"]
_CLOSED = {"T": 2.58, "a": 0.267, "b": -1.74, "tau": float("inf"), "risk_target": 0.3}


def _meta_stub(tau):
    return {
        "weights": {"anchor_down": 0.7, "n_down": 0.5, "nev": 0.2, "n_starved": -0.5},
        "intercept": -1.7,
        "mu": {"anchor_down": 0.0, "n_down": 0.1, "nev": 2.4, "n_starved": 2.0},
        "sd": {"anchor_down": 0.1, "n_down": 0.3, "nev": 1.0, "n_starved": 1.5},
        "a": 6.8,
        "b": -2.9,
        "tau": tau,
        "risk_target": 0.3,
        "verdict": "SERVE",
    }


def test_diagnose_meta_opt_in_releases_when_open():
    from src.diagnose import diagnose_incident

    rep = diagnose_incident(
        _incident_df(), _COLS, 190, _EDGES, calibrator=_CLOSED, meta_gate=_meta_stub(float("-inf")),
    )
    assert rep.get("abstain") != "low-confidence-calibrated"
    assert rep["root"] is not None


def test_diagnose_meta_closed_stays_closed():
    from src.diagnose import diagnose_incident

    rep = diagnose_incident(
        _incident_df(), _COLS, 190, _EDGES, calibrator=_CLOSED, meta_gate=_meta_stub(float("inf")),
    )
    assert rep.get("abstain") == "low-confidence-calibrated"


def test_diagnose_default_path_unchanged_without_opt_in():
    from src.diagnose import diagnose_incident

    rep = diagnose_incident(_incident_df(), _COLS, 190, _EDGES, calibrator=_CLOSED)
    assert rep.get("abstain") == "low-confidence-calibrated"
