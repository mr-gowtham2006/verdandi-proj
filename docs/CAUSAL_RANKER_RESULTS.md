# Causal-feature ranker ablation — results

MEASURED 2026-12-01. Regenerated battery + OOF chain (see below), 3-fold
episode-grouped LambdaRank, seed 0, n=4200 episodes.

## Chain regeneration (precondition)

The original artifacts were absent from this checkout, so the chain was
rebuilt: `gen_mass_battery.py` (4200 fault + 600 clean, seed 0) →
`cache_windows.py` (96000 windows) → `oof_identity_cached.py` (96000 rows)
→ `build_onsets_sharded.py` (30954 onsets) → `eval_stacked.py`.

The regenerated baseline **reproduces the documented numbers**:

| Metric | Documented | Regenerated |
|---|---|---|
| stacked episode top-1 | 0.458 | **0.461** |
| votable-only top-1 | 0.667 | **0.667** |
| stage-1 majority-vote | 0.654 | **0.654** |
| pooled OOF top-1 (ablation baseline) | 0.458 | **0.4579** |

Sentinel features were OFF in this rebuild (`frozen_oof.parquet` has no
generator in-repo); the three headline numbers still reproduce, so the
chain is sound.

## Ablation (4 arms, identical CV/splits)

| Arm | features | top-1 | MRR |
|---|---|---|---|
| A baseline | 36 | 0.4579 | 0.5665 |
| B +causal (7 propagation feats) | 43 | **0.4579** | 0.5665 |
| C no identity one-hot | 10 | **0.4595** | 0.5673 |
| D causal, no identity | 17 | 0.4595 | 0.5661 |

### Per family

| Family | A baseline | C no-identity |
|---|---|---|
| breakdown | 0.865 | **0.887** |
| bias | 0.588 | 0.588 |
| spike | 0.577 | 0.578 |
| drift | 0.567 | 0.562 |
| delay | 0.320 | 0.323 |
| quality | 0.153 | 0.140 |
| loss | 0.135 | 0.138 |

## Findings

1. **Onset-derived causal features add exactly nothing** (0.4579 → 0.4579).
   This is a feature-design failure, not a refutation: the 7 propagation
   features were computed from the *onset set*, which is the same source
   the existing 4 direction features already summarise. They are
   near-duplicates, so no new information enters the ranker.
2. **The 26 one-hot identity columns are worth nothing.** Dropping them
   changes top-1 by +0.0016 (noise) and *improves* breakdown 0.865 → 0.887.
   The ranker was not memorising machine priors — the tev default-choice
   pathology does not replicate here.
3. **The ranker already matches its teacher.** Stage-2 votable 0.667 vs
   teacher 0.654. Improvement now requires features the teacher does not
   have, not a better model over the same posteriors.
4. **Pooled 0.458 is robust.** Two plausible structural interventions
   (causal direction, identity removal) both move it by <0.002.

## What this rules out

- Onset/neighbourhood-derived "causal" feature engineering.
- Identity-prior removal as a lever.
- Any re-tuning of the existing feature set — 3 variants now land within
  ±0.002 (this run, V1, V2).

## What remains (not yet tested)

Raw-signal lagged features — per-machine deviation time series with
pairwise lagged predictive gain / transfer entropy — computed from
`obs_*` at tick resolution rather than from onset summaries. This is the
only untested causal lever, and the only one that could inject
information the teacher lacks. Cost: a per-episode 26×26 lagged
correlation pass over 4800 episodes.

## Verdict on the bar

Proposed bar was pooled ≥0.55. **Not met** (0.4595 best). No ship; the
scoped status stands. The negative result is itself citable: pooled
top-1 is insensitive to propagation-direction features and to machine
identity, which bounds what "better ranking" can mean on this feature set.

---

# Addendum — raw-signal features and per-family models

Added after the first ablation, same battery/CV/splits.

## Raw-signal lagged features (the untested lever)

`src/signal_features.py` + `artifacts/signal-features.parquet`
(124800 rows = 4800 episodes x 26 machines). Features: peak positive-lag
correlation of a machine's normalised deviation against every other
machine's (does it *lead*), the mirror statistic (is it *led*), their
difference, peak lag, and deviation magnitude. No labels, no onsets.

| Arm | features | top-1 | MRR |
|---|---|---|---|
| A baseline | 36 | 0.4579 | 0.5665 |
| E baseline + signal | 43 | **0.4579** | 0.5664 |
| F signal, no identity | 17 | 0.4593 | 0.5663 |

Signal features do not move the pooled ranker either. Combined with the
earlier onset-feature result, **pooled stage-2 top-1 is insensitive to
every derived feature we have tried** (3 families, 6 arms, all ±0.002).

## Raw signal carries family-specific information

Trained on direction + signal only (11 features, **no teacher
posteriors**): pooled 0.2455 — much worse overall, **but breakdown 0.923**,
above the 0.865 teacher-based baseline. Some families are better read from
the raw signal than from the teacher's posterior.

## Per-family models — the one real gain

One LambdaRank per family, combined feature set (17: aggregates +
direction + signal), same 3-fold episode-grouped CV:

| | pooled single model | per-family | delta |
|---|---|---|---|
| **top-1** | 0.4593 | **0.4955** | **+0.0362** |
| 95% CI (paired bootstrap, 4000) | — | — | **[+0.0267, +0.0457]** |
| episodes improved / worsened | — | 292 / 140 | — |

### Per-family accuracy

| Family | baseline (pooled model) | per-family model |
|---|---|---|
| breakdown | 0.883 | **0.980** |
| delay | 0.320 | **0.440** |
| spike | 0.577 | 0.590 |
| bias | 0.592 | 0.588 |
| drift | 0.562 | 0.562 |
| quality | 0.138 | 0.155 |
| loss | 0.143 | 0.153 |

Family-conditioned ranking beats pooled ranking by +3.6pp with a CI
excluding zero, driven by breakdown (+0.10) and delay (+0.12). This
validates family-level specialisation — the "levels" idea — at the model
level rather than as a taxonomy.

## Revised verdict

Bar ≥0.55 still **not met** (0.4955), but this is the first measured
improvement over 0.458 in the whole effort. Next lever is per-family
feature selection (breakdown/family-specific arms) and per-family
abstention, since loss (0.153) and quality (0.155) remain unrankable and
should not be served as if they were.

