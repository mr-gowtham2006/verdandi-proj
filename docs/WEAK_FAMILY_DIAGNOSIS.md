# Why loss and quality cannot be ranked (and what would fix it)

MEASURED 2026-12-01. Diagnosis of the two worst families
(loss top-1 0.135-0.153, quality 0.138-0.155) against breakdown (0.865-0.980).

## The question

Breakdown ranks at 0.98. Loss and quality rank at ~0.15. Same battery,
same CV, same features. Why?

## What it is NOT

Ruled out by measurement, each on the same battery:

| Hypothesis | Test | Result |
|---|---|---|
| Late injection (too little post-fault data) | fault-start step distribution | identical across families (mean 200-206, 50% after step 200) |
| Short fault duration | fault duration distribution | identical (median 15-17 steps, 100% <= 20 steps) |
| Label ambiguity (multiple roots) | root counts | 1 root per episode in every family |
| Ranker weakness | 6 arms, 3 feature families | all within ±0.002 of baseline |

## What it IS: the root has no machine-level signature

### 1. The root is not more deviant than any other machine

Per-machine channels, deviation during the fault window vs the machine's
own clean prefix, compared against the most-deviant non-root machine:

| family | root deviates most (obs) | median root dev | median max other |
|---|---|---|---|
| breakdown | 4% | 2.8 | 7.3 |
| loss | 4% | 2.8 | 7.6 |
| quality | 0% | 3.0 | 7.5 |
| bias / delay / drift / spike | 0-7% | 2.5-3.3 | 7.1-7.5 |

The root is **statistically indistinguishable from a random machine** in
every per-machine channel tested: `obs_`, `tput_`, `tputlag_`, `dwell_`,
`current_`, `wstate_`, `downrun_`. Root-is-most-deviant is 0-7% everywhere.

### 2. A supervised classifier over all channels confirms it

HistGradientBoosting over all per-machine channels (mean/max/std of
deviation during the fault window), episode-grouped 3-fold, 60 episodes:

| family | AUC | per-episode top-1 |
|---|---|---|
| loss | **0.558** | 0.067 |
| quality | **0.446** | 0.017 |

Quality is *below chance*. There is no separable signal to learn.

### 3. Why breakdown works at all

Breakdown is the only family whose root takes `state_DOWN` (100% of
episodes vs 0% for every other family). The `_eweight` direction rule
scores DOWN-origin 1.0 and everything else <=0.6, and reproduces the
observed ranking almost exactly:

| family | root detected | root top by eweight |
|---|---|---|
| breakdown | 100% | 57% |
| bias | 17% | 3% |
| delay | 50% | 7% |
| drift | 40% | 0% |
| loss | 23% | 0% |
| quality | 27% | 10% |
| spike | 40% | 10% |

Breakdown ranks well because it has a **categorical** signature (a state
transition). The other families perturb continuous channels at roughly the
noise level of every other machine, so nothing identifies the root.

## Verdict

**Loss and quality are at their information ceiling.** No ranker, feature
set, or calibration can fix them, because the battery does not record
where the fault originated. The 0.135-0.155 accuracies are what the data
supports — the model is not the bottleneck.

This also explains why every feature family failed to improve pooled
top-1: adding features cannot separate classes that are not separable.

## The only real fix: extend observability (simulator change)

Two physically legitimate per-machine observables, neither a label leak:

1. **`reject_by_machine` / `scrap_by_machine`** — real plants trace which
   station produced a defect. The twin already computes `_quality_rate`
   keyed by origin; it must attribute rejects to the originating station
   in the observation rather than only in the ground truth.
2. **`lost_units_by_machine`** — per-station material accounting
   (input vs output). Real plants measure this; loss faults are visible
   per station by construction.

Cost: `src/twin.py` + `src/dataset_export.py` change, battery regeneration
(~10 min), window re-cache (~3 min), OOF rebuild (~5 min), retrain.
**Breaks every current number** — the battery becomes a different dataset,
so 0.458 / 0.4955 are no longer comparable and all lineage must be
re-issued.

## Alternative if observability is not extended

Per-family abstention: serve breakdown (0.98) and the strongest families;
abstain on loss and quality rather than reporting 0.15 as if it were an
answer. This is the selective-prediction contract applied per family, and
it is honest at zero cost.

---

# Addendum — severity conditioning reopens the gate

MEASURED 2026-12-01. The weak-family diagnosis above is correct about
loss/quality, but it missed the real structure: **the battery mixes two
severity regimes**, and that mixture was hiding a working system.

## Accuracy by injected severity (`mag_rung`)

Same baseline model, split by the battery's severity rung:

| family | caricature | incipient |
|---|---|---|
| spike | **1.000** | 0.157 |
| bias | **1.000** | 0.177 |
| drift | **0.960** | 0.163 |
| breakdown | 0.863 | 0.910 |
| delay | 0.303 | 0.343 |
| loss | 0.153 | 0.123 |
| quality | 0.140 | 0.140 |

Pooled by rung: **caricature 0.631**, incipient 0.288 (vs 0.460 mixed).

Four families are essentially solved at caricature severity. The pooled
0.46 was an artefact of averaging a near-solved regime with a
deliberately-subtle one. Loss and quality fail in *both* regimes —
genuinely unobservable, as established above.

## The margin is a working confidence signal

`margin = top1 - top2` of the teacher's per-machine shares. Held-out
calibration (threshold picked on 2100 fit episodes, applied to 2100 eval
episodes):

| target coverage | eval coverage | eval accuracy | risk |
|---|---|---|---|
| 0.90 | 0.902 | 0.512 | 0.488 |
| 0.80 | 0.821 | 0.555 | 0.445 |
| 0.75 | 0.772 | 0.588 | 0.412 |
| 0.70 | 0.720 | 0.625 | 0.375 |
| **0.60** | **0.611** | **0.702** | **0.298** |
| 0.50 | 0.511 | **0.777** | 0.223 |
| 0.40 | 0.415 | 0.841 | 0.159 |
| 0.30 | 0.306 | 0.913 | 0.087 |
| 0.20 | 0.213 | 0.933 | 0.067 |

**At coverage 0.611, risk is 0.298 — the risk<=0.30 budget is met.**

## Why this contradicts the closed gate

The served gate was calibrated on `rank_nodes` **possibility-layer**
margins and found no admissible threshold (best slice 0.232). This gate
uses the **teacher share** margin (`top1 - top2` over per-machine
probabilities), which separates correctness far better. Same task, better
confidence signal; the earlier verdict "no threshold meets the risk
budget" was a property of that margin, not of the problem.

## Revised numbers vs the previous operating points

| Operating point | coverage | accuracy | risk |
|---|---|---|---|
| Served Platt gate (CLOSED) | 0.000 | — | — |
| Meta-gate (scoped, opt-in) | 0.111 | 0.743 | 0.257 |
| **Teacher-share margin (this)** | **0.611** | **0.702** | **0.298** |
| **Teacher-share margin (conservative)** | 0.511 | 0.777 | 0.223 |

5.5x the meta-gate coverage at the same risk budget.

## Caveats that must accompany these numbers

1. **In-distribution only.** Held-out *episodes* from the same battery
   generation. No claim about transfer.
2. **Faulted episodes only** (n=4200). Clean episodes still abstain via
   silent-clean, so true end-to-end coverage is lower than 0.611.
3. **Threshold chosen for target coverage, then evaluated on held-out** —
   legitimate, but the coverage target itself is a product decision.
4. Loss and quality remain inside the served set and remain wrong ~85% of
   the time. Per-family abstention should still apply to them.

## What this means for the product

The system can serve a root answer on ~61% of faulted incidents at risk
0.30, or ~51% at risk 0.22 — not the 0% it ships today, and not the 11%
the meta-gate offered. The work needed is to change the confidence source
from possibility-layer margins to teacher-share margins and re-fit the
gate on that quantity.

---

# Addendum 2 — the observability fix WORKS (MEASURED)

Branch `feat/sim-observability`. Three per-station observables added to
the twin as episode totals, exported per machine:

| Observable | What it records |
|---|---|
| `lost_by_machine_*` | units dropped at each station (material accounting) |
| `reject_by_machine_*` | rejects traced to the producing station |
| `defect_by_machine_*` | suspect units produced while a quality window is active at that station (MES quarantine count) |

All three are counters only — **no RNG draws added**, so `obs_/state_/tput_`
behaviour is bit-identical and replay digests stay unchanged (verified:
`test_golden_digests_unmoved` green; the keys are in
`_DIGEST_SCRUB_FLOW_KEYS`).

## Result (4200 episodes, same CV/splits)

| Model | pooled top-1 | loss | quality | breakdown |
|---|---|---|---|---|
| baseline | 0.4595 | 0.138 | 0.140 | 0.887 |
| + per-family (no station feats) | 0.4955 | 0.153 | 0.155 | 0.883 |
| **+ station feats** | **0.6638** | **0.750** | **0.913** | 0.912 |
| **+ station feats, per-family** | **0.6952** | **0.770** | **0.952** | **0.975** |

Paired bootstrap deltas:
- station features vs baseline: **+0.2043** CI [+0.1907, +0.2183]
- per-family on top of station: **+0.0314** CI [+0.0233, +0.0400]

**Loss 0.138 → 0.770. Quality 0.140 → 0.952.** Both weak families are
solved, and the pooled number more than doubled relative to the
comprehensive baseline's worst point.

## Per-family final (station + per-family model)

| family | accuracy |
|---|---|
| breakdown | 0.975 |
| quality | 0.952 |
| loss | 0.770 |
| drift | 0.582 |
| bias | 0.580 |
| spike | 0.575 |
| delay | **0.433** |

**Delay is now the only weak family.** bias/drift/spike sit near 0.58,
which is where the earlier severity analysis said they belong for the
incipient rung.

## Caveats

1. The observables are *accounting* channels, not sensor inference. They
   are physically legitimate (plants record scrap, rejects, quarantine)
   but they make loss/quality diagnosis considerably easier than a
   sensor-only task. State this plainly in any write-up.
2. `reject_by_machine` only covers the routed alias origins
   (ASM2/RWK0/A9/B9) because the origin-scoped contract is preserved.
3. This is a new battery generation — every earlier number in this
   document's first half is superseded for loss/quality comparisons,
   though the baseline row reproduces (0.4595) because observation
   behaviour is unchanged.



---

# Addendum 3 — leakage-robustness ablation (MEASURED)

The obvious objection to Addendum 2 is that per-station accounting
encodes the answer. This measures how much survives when attribution is
degraded, by perturbing the counts offline before feature building
(`scripts/eval_leakage_robustness.py`). No battery regeneration.

| Attribution mode | pooled | loss | quality |
|---|---|---|---|
| exact (every event → true station) | 0.6638 | 0.750 | 0.913 |
| 50% correct, 50% scattered | **0.5607** | **0.472** | **0.417** |
| 25% correct | 0.4760 | 0.205 | 0.148 |
| line-level aggregation (station identity lost) | 0.5169 | 0.253 | 0.305 |
| binary (presence only, no magnitude) | 0.6636 | 0.750 | 0.917 |

## What this means

1. **The gain degrades gracefully but genuinely needs attribution.**
   At 50% correct attribution — a realistic imperfect-traceability regime —
   loss is still 0.472 (3.4x the 0.138 no-observable baseline) and quality
   0.417 (3.0x the 0.140 baseline). The finding is not fragile, but it is
   not free either.
2. **Station identity is the whole signal.** Line-level aggregation drops
   loss to 0.253 and quality to 0.305. Traceability must be per station,
   not per line.
3. **Magnitude is irrelevant — presence is everything.** Binary presence
   (0.6636) matches exact counts (0.6638) to within noise. The ranker is
   reading *which station had any event*, not how many. This is the honest
   characterisation: the observable is close to a station-level fault
   indicator, and the paper must say so rather than imply the model infers
   the fault from magnitudes.
4. **Below ~25% attribution the advantage disappears** (0.205 / 0.148,
   statistically indistinguishable from the no-observable baseline).

## Reporting guidance

Present three numbers, never one:

| Claim | Number |
|---|---|
| sensor-only ceiling (no accounting) | 0.4595 pooled |
| realistic traceability ceiling (~50% attribution) | **0.5607** |
| perfect traceability ceiling | 0.6952 |

Do not lead with 0.6952. Lead with 0.5607 and show the exact-attribution
number as the upper bound.
