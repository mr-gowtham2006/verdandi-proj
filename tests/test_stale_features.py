"""Stuck-sensor statistics used by the stale-hold arm."""

import numpy as np

from scripts.eval_stale_features import stale_stats


def test_no_staleness():
    frac, run, flag = stale_stats(np.arange(10, dtype=float))
    assert frac == 0.0
    assert run == 0.0
    assert flag == 0.0


def test_constant_channel_is_fully_stale():
    frac, run, flag = stale_stats(np.ones(10))
    assert frac == 1.0
    assert run == 9.0
    assert flag == 1.0


def test_longest_run_not_total_fraction():
    # four equal, one change, four equal
    frac, run, flag = stale_stats(np.array([1, 1, 1, 1, 2, 2, 2, 2, 2]))
    assert frac == 7 / 8
    assert run == 4.0
    assert flag == 1.0
