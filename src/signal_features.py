"""Raw-signal lagged features.

Unlike the onset-derived features (which duplicated the existing direction
features and gained nothing), these read the per-tick `obs_*` deviation
series directly: for each candidate machine, how strongly does its
deviation *lead* other machines' deviations, and how strongly is it led.

Lead/lag is computed as a correlation at positive lags:
    C_k[c, x] = corr( dev_c[t], dev_x[t+k] ),  k in 1..max_lag
A root should lead its downstream effects (high positive-lag correlation)
and not be led by them. A downstream symptom shows the reverse.

Pure numpy per episode; no labels, no onsets, no graph — only the signal.
"""

from __future__ import annotations

import numpy as np


def deviation_matrix(g, obs_cols: list[str], nominal: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """(n_machines, n_ticks) normalized |deviation| from nominal, clipped."""
    raw = g[obs_cols].to_numpy(dtype=float)  # (ticks, machines)
    dev = np.abs(raw - nominal.reshape(1, -1)) / np.maximum(sigma.reshape(1, -1), 1e-9)
    return np.clip(dev, 0.0, 20.0).T


def _lag_corr(D: np.ndarray, k: int) -> np.ndarray:
    """Correlation of D[:, :-k] with D[:, k:], per machine pair.

    Returns (n_machines, n_machines) where [c, x] = corr(dev_c[t], dev_x[t+k])
    i.e. row c leads column x by k ticks.
    """
    a = D[:, :-k]
    b = D[:, k:]
    a = a - a.mean(axis=1, keepdims=True)
    b = b - b.mean(axis=1, keepdims=True)
    na = np.linalg.norm(a, axis=1)
    nb = np.linalg.norm(b, axis=1)
    denom = np.outer(np.maximum(na, 1e-9), np.maximum(nb, 1e-9))
    return (a @ b.T) / denom


def signal_features(
    D: np.ndarray,
    machines: list[str],
    max_lag: int = 6,
    top_k: int = 4,
) -> dict[str, tuple[float, ...]]:
    """Per-machine lead/lag features.

    Returns machine -> 7-tuple
        0 out_lead_max   max over x of peak positive-lag corr
        1 out_lead_mean  mean of the top-k positive-lag peak corr
        2 in_lead_max    max over x of peak negative-lag corr
        3 in_lead_mean   mean of the top-k negative-lag peak corr
        4 lead_minus_lag out_lead_mean - in_lead_mean
        5 peak_lag       argmax positive lag, normalized to [0,1]
        6 dev_magnitude  mean normalized deviation of this machine
    """
    n = len(machines)
    # forward[k-1] = corr matrix with c leading x by k
    forward = np.stack([_lag_corr(D, k) for k in range(1, max_lag + 1)])  # (L, n, n)

    # zero self-pairs (a machine cannot lead itself)
    for k in range(forward.shape[0]):
        np.fill_diagonal(forward[k], 0.0)

    peak_fwd = forward.max(axis=0)          # (n, n) c -> x
    peak_lag = forward.argmax(axis=0) + 1   # (n, n)

    out: dict[str, tuple[float, ...]] = {}
    k = min(top_k, max(1, n - 1))
    for i, m in enumerate(machines):
        fwd_row = np.delete(peak_fwd[i], i)
        fwd_sorted = np.sort(fwd_row)[::-1][:k]
        out_max = float(fwd_sorted[0]) if len(fwd_sorted) else 0.0
        out_mean = float(fwd_sorted.mean()) if len(fwd_sorted) else 0.0

        # in-lead: how strongly x leads c == peak_fwd[x, i]
        bwd_row = np.delete(peak_fwd[:, i], i)
        bwd_sorted = np.sort(bwd_row)[::-1][:k]
        in_max = float(bwd_sorted[0]) if len(bwd_sorted) else 0.0
        in_mean = float(bwd_sorted.mean()) if len(bwd_sorted) else 0.0

        j = int(np.argmax(np.delete(peak_fwd[i], i))) if n > 1 else 0
        pl = int(peak_lag[i][j]) if n > 1 else 0
        out[m] = (
            out_max, out_mean, in_max, in_mean,
            out_mean - in_mean,
            float(pl) / float(max_lag),
            float(D[i].mean()),
        )
    return out
