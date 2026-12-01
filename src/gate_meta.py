"""Evidence-regime meta-gate (research: gate-reopening D2/struct4).

Correctness predictor over serve-time evidence-structure features, not
score sharpness: the T-scaled top1-top2 margin barely separates right
from wrong on served rank_nodes (best slice acc 0.232), while the
evidence regime (DOWN anchor, DOWN count, evidence count, STARVED
load) reaches selective 0.74 @ coverage 0.11 on held-5 machines.

Fail-closed mirror of src/calibration_artifact.py: missing/unreadable
artifact raises; verdict != SERVE pins tau=+inf.
"""

from __future__ import annotations

import math
import os
import warnings

FEATURES = ("anchor_down", "n_down", "nev", "n_starved")

_DEFAULT_PATH = "artifacts/gate-meta.json"


def meta_features(kept: list[dict], anchor: str, nev: int) -> dict:
    """Serve-time evidence-structure features (no truth, no scores)."""
    down = sum(1 for r in kept if r.get("own_state") == "DOWN")
    starved = sum(1 for r in kept if r.get("own_state") == "STARVED")
    anchor_down = int(
        any(r.get("machine") == anchor and r.get("own_state") == "DOWN" for r in kept)
    )
    return {"anchor_down": anchor_down, "n_down": down, "nev": int(nev),
            "n_starved": starved}


def _sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


def meta_conf(feats: dict, gate: dict) -> tuple[float, float]:
    """(conf, raw): standardized logistic score, then Platt P(correct)."""
    z = float(gate["intercept"])
    for k in FEATURES:
        mu = float(gate["mu"][k])
        sd = float(gate["sd"][k]) or 1.0
        z += float(gate["weights"][k]) * ((float(feats[k]) - mu) / sd)
    from src.confidence import platt_predict

    raw = _sigmoid(z)
    return float(platt_predict(raw, float(gate["a"]), float(gate["b"]))), raw


def load_meta_gate(path: str = _DEFAULT_PATH) -> dict:
    """Load {weights, intercept, mu, sd, a, b, tau, ...} fail-closed.

    verdict != SERVE pins tau=+inf (gate stays closed regardless of the
    recorded tau). Opt-in escape hatch mirrors calibration_artifact:
    META_GATE_FAIL_OPEN=1 restores an always-open stub for hermetic tests.
    """
    try:
        import json

        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        gate = {
            "weights": {k: float(raw["weights"][k]) for k in FEATURES},
            "intercept": float(raw["intercept"]),
            "mu": {k: float(raw["mu"][k]) for k in FEATURES},
            "sd": {k: float(raw["sd"][k]) for k in FEATURES},
            "a": float(raw["a"]),
            "b": float(raw["b"]),
            "tau": float(raw["tau"]),
            "risk_target": float(raw.get("risk_target", 0.3)),
            "verdict": str(raw.get("verdict", "RE-PICK-or-RE-SCOPE")),
            "verify": raw.get("verify", {}),
        }
        for k in FEATURES:
            for section in ("weights", "mu", "sd"):
                if not math.isfinite(gate[section][k]):
                    raise ValueError(f"non-finite {section}[{k}]")
        for k in ("a", "b", "intercept"):
            if not math.isfinite(gate[k]):
                raise ValueError(f"non-finite {k}")
        if not (math.isfinite(gate["tau"]) or gate["tau"] == float("inf")):
            raise ValueError("tau must be finite or +inf (closed gate)")
        for k in FEATURES:
            if not gate["sd"][k] > 0:
                raise ValueError(f"non-positive sd[{k}]")
        if gate["verdict"] != "SERVE":
            gate["tau"] = float("inf")
        return gate
    except FileNotFoundError:
        if os.environ.get("META_GATE_FAIL_OPEN") != "1":
            raise
    except (OSError, ValueError, KeyError, TypeError) as exc:
        if os.environ.get("META_GATE_FAIL_OPEN") != "1":
            raise ValueError(f"meta-gate artifact unreadable ({path}): {exc}")
    warnings.warn(f"meta-gate artifact unreadable ({path}); FAIL_OPEN gate open")
    return {"weights": dict.fromkeys(FEATURES, 0.0), "intercept": 0.0,
            "mu": dict.fromkeys(FEATURES, 0.0),
            "sd": dict.fromkeys(FEATURES, 1.0),
            "a": 0.0, "b": 0.0, "tau": float("-inf"), "risk_target": 0.3,
            "verdict": "FAIL-OPEN"}
