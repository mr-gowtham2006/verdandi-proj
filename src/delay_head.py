"""Delay specialist: a per-family 26-way window model.

The delay family is the one the family-agnostic ranker under-exploits: the
signal is in the multivariate response shape, not in a single onset or a
deviation magnitude. This module builds the served 7-channel window, loads the
trained model, and returns a ranked root for the delay family.

Served channels are exactly those the bridge can reconstruct from a finished
episode record: observation, throughput, lagged throughput, dwell, current,
down-run length and the DOWN indicator. No clean prefix and no injected fault
interval are used.
"""

from __future__ import annotations

import pathlib
from typing import Any

import numpy as np

CHANNELS = ("obs", "tput", "tputlag", "dwell", "current", "downrun", "state")
BINS = 60
WINDOW = 180
DEFAULT_PATH = pathlib.Path("models/delay_head.joblib")


def _downrun(states: np.ndarray) -> np.ndarray:
    down = (states == "DOWN").astype(int)
    # consecutive count of DOWN; resets on any non-DOWN
    out = np.zeros(len(down), dtype=float)
    run = 0
    for i, v in enumerate(down):
        run = run + 1 if v else 0
        out[i] = run
    return out


def _dwell(states: np.ndarray) -> np.ndarray:
    out = np.zeros(len(states), dtype=float)
    run = 0
    prev = None
    for i, v in enumerate(states):
        run = run + 1 if v == prev else 1
        out[i] = run
        prev = v
    return out


def build_features(frame: Any) -> np.ndarray | None:
    """(26, 7*60) z-scored window features, or None if the window is short."""
    if "step" not in frame.columns:
        return None
    g = frame[frame["step"] >= 120].iloc[:WINDOW]
    if len(g) < WINDOW:
        return None
    from src.twin import _MACHINE_ORDER

    machines = [m for m in _MACHINE_ORDER if f"obs_{m}" in frame.columns]
    if not machines:
        return None
    W = np.empty((WINDOW, len(machines), len(CHANNELS)), dtype=np.float32)
    for j, ch in enumerate(CHANNELS):
        for i, m in enumerate(machines):
            col = f"{ch}_{m}"
            if ch == "state":
                v = (g[f"state_{m}"].astype(str).to_numpy() == "DOWN").astype(float)
            elif col in g.columns:
                v = g[col].to_numpy(float)
            elif ch == "tputlag" and f"tput_{m}" in g.columns:
                v = g[f"tput_{m}"].shift(1).fillna(0).to_numpy(float)
            elif ch == "downrun" and f"state_{m}" in g.columns:
                v = _downrun(g[f"state_{m}"].astype(str).to_numpy())
            elif ch == "dwell" and f"state_{m}" in g.columns:
                v = _dwell(g[f"state_{m}"].astype(str).to_numpy())
            else:
                return None
            W[:, i, j] = v
    f = WINDOW // BINS
    W = W[: BINS * f].reshape(BINS, f, len(machines), len(CHANNELS)).mean(axis=1)
    mu = W.mean(axis=0, keepdims=True)
    sd = W.std(axis=0, keepdims=True) + 1e-6
    Z = (W - mu) / sd
    return Z.transpose(1, 0, 2).reshape(len(machines), -1)


def load(path: pathlib.Path | str | None = None) -> dict:
    import joblib  # type: ignore[import-untyped]

    p = pathlib.Path(path) if path is not None else DEFAULT_PATH
    return dict(joblib.load(p))


def predict(frame: Any, path: pathlib.Path | str | None = None) -> dict | None:
    """Return {root, proba, margin} for the delay head, or None if unavailable."""
    try:
        bundle = load(path)
    except FileNotFoundError:
        return None
    X = build_features(frame)
    if X is None:
        return None
    model = bundle["model"]
    machines = bundle["machines"]
    proba = model.predict_proba(X)[:, 1]
    order = np.argsort(-proba)
    return {
        "root": machines[int(order[0])],
        "proba": float(proba[int(order[0])]),
        "margin": float(proba[int(order[0])] - proba[int(order[1])])
        if len(order) > 1
        else 0.0,
        "channels": bundle.get("channels", CHANNELS),
        "bins": bundle.get("bins", BINS),
    }
