"""Delay specialist contract: served features, model load, safe fallback."""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from src.delay_head import BINS, CHANNELS, build_features, predict
from src.twin import _MACHINE_ORDER


def _frame(n: int = 300) -> pd.DataFrame:
    data: dict[str, list] = {"step": list(range(n))}
    rng = np.random.default_rng(0)
    for m in _MACHINE_ORDER:
        data[f"obs_{m}"] = rng.normal(50, 2, n).tolist()
        data[f"tput_{m}"] = rng.integers(0, 2, n).astype(float).tolist()
        data[f"current_{m}"] = rng.normal(5, 1, n).tolist()
        data[f"state_{m}"] = ["RUN"] * n
        data[f"tputlag_{m}"] = [0.0] + data[f"tput_{m}"][:-1]
        data[f"dwell_{m}"] = list(range(1, n + 1))
        data[f"downrun_{m}"] = [0.0] * n
    return pd.DataFrame(data)


def test_features_shape_and_channels() -> None:
    X = build_features(_frame())
    assert X is not None
    assert X.shape == (len(_MACHINE_ORDER), len(CHANNELS) * BINS)
    assert np.isfinite(X).all()


def test_missing_model_is_safe() -> None:
    assert (
        predict(_frame(), path=pathlib.Path("/tmp/no-such-delay-model.joblib")) is None
    )


def test_model_predicts_a_machine() -> None:
    p = pathlib.Path("models/delay_head.joblib")
    if not p.exists():
        return
    out = predict(_frame())
    assert out is not None
    assert out["root"] in _MACHINE_ORDER
    assert 0.0 <= out["proba"] <= 1.0
    assert out["bins"] == BINS
