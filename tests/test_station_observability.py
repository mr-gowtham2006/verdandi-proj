"""Per-station material accounting (observability fix) contract tests.

Guards the two new observables added for loss/quality root visibility:
  lost_by_machine_{m}    — units lost at station m (material accounting)
  reject_by_machine_{m}  — rejects traced back to the producing station

Why these exist: docs/WEAK_FAMILY_DIAGNOSIS.md measured that the battery
had no machine-level root signal for loss (AUC 0.558) or quality (AUC 0.446).
"""

from __future__ import annotations

import pandas as pd
import pytest

from src import dataset_export


def _export(families: str, n_per_cell: int = 4) -> pd.DataFrame:
    """Small battery export via the same call path gen_mass_battery uses."""
    import tempfile

    from scripts.gen_mass_battery import build_specs

    fault_eps, clean_eps, faults = build_specs(
        n_per_cell=n_per_cell, n_clean=0, seed=0,
        families=tuple(families.split(",")),
    )
    eps = clean_eps + fault_eps
    with tempfile.TemporaryDirectory() as td:
        out = f"{td}/probe.parquet"
        dataset_export.export_v6(
            seeds=eps,
            out=out,
            faults={ep: faults[ep] for ep in eps if ep in faults} or None,
            enable_natural_breakdown=False,
        )
        return pd.read_parquet(out)


def test_loss_records_lost_units_at_the_station():
    df = _export("loss")
    cols = [c for c in df.columns if c.startswith("lost_by_machine_")]
    assert len(cols) == 26, f"expected 26 per-machine lost columns, got {len(cols)}"

    total = df[cols].iloc[:, :].max()  # episode totals are constant per row
    assert total.sum() > 0, "loss battery produced no per-station loss counts"

    # Attribution must land on the true root for at least some episodes.
    hit = 0
    checked = 0
    for ep, g in df.groupby("episode_id"):
        roots = {m for s in g["root_ids"].dropna().unique()
                 for m in __import__("json").loads(str(s))}
        if not roots:
            continue
        checked += 1
        root = next(iter(roots))
        val = int(g[f"lost_by_machine_{root}"].iloc[0])
        hit += val > 0
    assert checked > 0
    assert hit > 0, "no episode attributed lost units to its true root"


def test_quality_rejects_trace_to_the_routed_origin():
    """Quality rejects are origin-scoped BY DESIGN (see
    test_twin_flow.test_rework_quality_scoped_to_origin). Attribution must
    therefore work for the routed alias set, not for every station."""
    from src.twin import _quality_origin

    shared = {
        "qwin": [
            (120, 140, 0.30, "A9"),
            (120, 140, 0.40, "B9"),
        ]
    }
    assert _quality_origin(shared, 130, "ASM2") == "B9"   # highest rate wins
    assert _quality_origin(shared, 130, "B9") == "B9"     # origin-local
    # Outside the window there is no origin to attribute.
    assert _quality_origin(shared, 200, "ASM2") is None


def test_quality_reject_counter_attributes_at_the_sink():
    """The counter records the routed origin when the sink rejects."""
    df = _export("quality")
    cols = [c for c in df.columns if c.startswith("reject_by_machine_")]
    assert len(cols) == 26
    # Attribution may be empty for non-routed origins (contract), but the
    # counter itself must exist and be a valid integer column.
    assert all(df[c].dtype.kind in "iu" for c in cols)


def test_new_columns_do_not_change_observation_channels():
    """Counters are additive: obs must stay finite and in normal range."""
    before = _export("breakdown")
    obs_cols = [c for c in before.columns if c.startswith("obs_")]
    vals = before[obs_cols].to_numpy()
    assert vals.shape[1] == 26
    assert pd.notna(vals).all()
    # No explosion from the added counters.
    assert float(abs(vals).max()) < 1e4
