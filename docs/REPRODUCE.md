# REPRODUCE — regenerate every number in `docs/RESULTS_LEDGER.md`

Artifacts are **gitignored**, so a fresh clone has no data. Everything
below rebuilds from code. Total ≈ 30–40 min on one CPU laptop.

Run from the repo root. `PYTHONPATH=.` is required for `src.*` imports.

---

## 0. Environment

```bash
python3 -c "import pandas, numpy, sklearn, lightgbm; print('deps ok')"
```

If missing, use the container instead (see `docs/LOCAL_DOCKER.md`):

```bash
docker compose build api web && docker compose up -d
docker exec verdandi-api-1 pip install -q pytest httpx
```

---

## 1. Battery (≈9 min)

```bash
PYTHONPATH=. python3 scripts/gen_mass_battery.py \
  --n-per-cell 300 --n-clean 600 --seed 0
```

Produces `artifacts/m0b_mass_00..11.parquet` (4200 fault + 600 clean).
Includes the per-station accounting channels
(`lost_by_machine_*`, `reject_by_machine_*`, `defect_by_machine_*`).

**Sanity:** 12 shards, ~80 MB each.

---

## 2. Window cache (≈3 min)

```bash
PYTHONPATH=. python3 scripts/cache_windows.py
```

Produces `artifacts/window_cache/` (96000 windows, w=128 stride 8).
**Sanity:** log ends `done: invariant+identity, n=96000`.

---

## 3. Teacher OOF (≈5 min)

```bash
PYTHONPATH=. python3 scripts/oof_identity_cached.py
```

Produces `artifacts/oof_identity.parquet` (96000 rows).

---

## 4. Onsets (≈10 min)

```bash
PYTHONPATH=. python3 scripts/build_onsets_sharded.py
```

Produces `artifacts/onsets.parquet`.
**Sanity:** ~30,954 rows, 12 shards processed.

> Use the sharded builder, not `scripts/build_onsets.py` — the latter
> concatenates all shards and OOMs on a 30 GB machine.

---

## 5. Baseline reproduction (≈1 min) — **check this first**

```bash
PYTHONPATH=. python3 scripts/eval_stacked.py
```

**Expected:** `stacked episode top1=0.461`, `votable-only top1=0.667`,
`stage-1 majority-vote top1=0.654`, `saved artifacts/stage2-oof.npz`.

If these do not match, **stop** — everything downstream is meaningless.

This regenerates `artifacts/stage2-oof.npz`, whose committed lineage hash
is `0ce964a6dcebb84a42bb18b263c85e62aea4f885d7b285a48930c19c47bdf8bf`.
A fresh regeneration may differ in hash while reproducing the numbers; do
not overwrite the pinned artifact without noting it.

---

## 6. Feature ablations (≈2 min each)

```bash
PYTHONPATH=. python3 scripts/eval_ranker_causal.py    # onset-derived causal arms
PYTHONPATH=. python3 scripts/build_signal_features.py # ≈90 s, 124800 rows
PYTHONPATH=. python3 scripts/eval_ranker_signal.py    # raw-signal arms
```

**Expected:** every arm within ±0.002 of 0.4579.

---

## 7. Per-station accounting (≈1 min each)

```bash
PYTHONPATH=. python3 scripts/eval_station_features.py
```

**Expected:** baseline 0.4595 → with station 0.6638; delta +0.2043.

---

## 8. Leakage robustness (≈2.5 min)

```bash
PYTHONPATH=. python3 scripts/eval_leakage_robustness.py
```

**Expected:** exact 0.6638 / attrib50 0.5607 / attrib25 0.4760 /
line 0.5169 / binary 0.6636.

---

## 9. Decomposition (≈15 s)

```bash
PYTHONPATH=. python3 scripts/eval_decomposition.py
```

Possibility-layer arm only. Note: the stage-2 candidate set is dense, so
the retrieval/reranking split must be computed on the possibility layer.

---

## 10. Verification gates

```bash
python3 -m pytest tests/ -q -n auto
cd frontend && npx tsc --noEmit && npx vitest run
```

**Expected:** 836 backend passed / 3 skipped; frontend tsc clean, 252/252.

---

## Known environment caveats

| Issue | Effect |
|---|---|
| `artifacts/frozen_oof.parquet` has no generator in-repo | `eval_stacked` runs with sentinel features OFF; the three headline numbers still reproduce |
| `artifacts/stage2-rank.txt` absent | `tests/test_stage2.py`, `test_train_tabular.py` need it; skip or build it |
| Battery is gitignored | fresh clone must run step 1 before any eval |
| Determinism | all scripts are seed-pinned; a rerun should be bit-identical |

---

## If something does not reproduce

1. Check step 5 first — it is the canary.
2. Confirm `artifacts/m0b_mass_*.parquet` are all present (12 shards).
3. Confirm the onboarding data has the accounting columns:
   `python3 -c "import pandas as pd; print([c for c in pd.read_parquet('artifacts/m0b_mass_00.parquet').columns if 'by_machine' in c][:3])"`
4. Do not adjust a number to match a doc. Update the doc and record why
   in `RESULTS_LEDGER` under a "superseded" entry.
