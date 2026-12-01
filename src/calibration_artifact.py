"""Calibration artifact loader + serve-time confidence (Task 7, PRISSUE-61).

Margin convention (byte-identical fit/serve): margin = top1-top2 of
T-scaled candidate probs. Scaling is done as p^(1/T) renormalization,
exactly equal to softmax(z/T) given p = softmax(z), without touching
rank_nodes. For any T > 0 this preserves argmax (kill-bar principle).

The served (a, b, tau) are fit on SERVED rank_nodes possibility margins
(same diagnose_incident evidence path as production, not teacher windows).
Platt is monotone in margin (a > 0) when the gate is shippable; a CLOSED
gate (tau=+inf, no served operating point meets risk<=budget) is recorded
explicitly and enforced by the loader (verdict != SERVE -> closed).
"""

from __future__ import annotations

import os
import warnings

_DEFAULT_PATH = "artifacts/calibration.json"


def load_calibrator(path: str = _DEFAULT_PATH) -> dict:
    """Load {T, a, b, tau, risk_target} from a JSON artifact.

    Fail-closed: missing/unreadable file or bad schema raises (never serve
    on an unknown gate). Opt-in escape hatch for hermetic tests only:
    CALIBRATION_FAIL_OPEN=1 restores the identity fallback (T=1.0, gate
    open via tau=-inf) with a warning.
    """
    try:
        import json
        import math

        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        cal = {
            "T": float(raw["T"]),
            "a": float(raw["a"]),
            "b": float(raw["b"]),
            "tau": float(raw["tau"]),
            "risk_target": float(raw.get("risk_target", 0.3)),
        }
        for k in ("T", "a", "b"):
            if not math.isfinite(cal[k]):
                raise ValueError(f"non-finite {k}")
        if not (math.isfinite(cal["tau"]) or cal["tau"] == float("inf")):
            raise ValueError("tau must be finite or +inf (closed gate)")
        if str(raw.get("verdict", "SERVE")) != "SERVE":
            # Evidence says the gate does not meet budget: stay closed
            # regardless of the recorded tau.
            cal["tau"] = float("inf")
        return cal
    except FileNotFoundError:
        if os.environ.get("CALIBRATION_FAIL_OPEN") != "1":
            raise
    except (OSError, ValueError, KeyError, TypeError) as exc:
        if os.environ.get("CALIBRATION_FAIL_OPEN") != "1":
            raise ValueError(f"calibrator artifact unreadable ({path}): {exc}")
    warnings.warn(f"calibrator artifact unreadable ({path}); FAIL_OPEN gate open")
    return {"T": 1.0, "a": 0.0, "b": 0.0, "tau": float("-inf"),
            "risk_target": 0.3}


def scaled_margin(probs: dict, T: float) -> tuple[float, object]:
    """(margin, top_key) of T-scaled probs; order-identical to unscaled."""
    if not probs:
        return 0.0, None
    tot_raw = sum(float(v) for v in probs.values())
    if not tot_raw > 0:
        return 0.0, next(iter(probs))
    T = max(float(T), 1e-12)
    w = {k: float(v) ** (1.0 / T) for k, v in probs.items()}
    tot = sum(w.values()) or 1.0
    s = sorted(w.items(), key=lambda kv: -kv[1])
    top1, top2 = s[0][1] / tot, (s[1][1] / tot if len(s) > 1 else 0.0)
    return float(top1 - top2), s[0][0]


def calibrated_conf(probs: dict, T: float, a: float, b: float) -> tuple[float, float]:
    """(conf, margin): Platt P(correct) on the T-scaled top1-top2 margin."""
    from src.confidence import platt_predict

    margin, _ = scaled_margin(probs, T)
    conf = float(platt_predict(margin, a, b))
    return conf, margin
