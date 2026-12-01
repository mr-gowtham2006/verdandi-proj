# RESULTS LEDGER — single source of every measured number

Purpose: an agent writing the paper must never have to reconcile five docs.
Every number here is MEASURED (or labelled otherwise) with its lineage.
If a number is not in this table, it is not citable.

Last updated: 2026-12-01 (station-accounting wave).

Legend: **M** = MEASURED, **D** = DERIVED, **A** = ASSUMED.
Never present D as M. Never soften a bar without reclassifying.

---

## 1. Detection (firing)

| Metric | Value | n | Lineage |
|---|---|---|---|
| Frozen sentinel retrieval | **0.800** | 4200 fault / 600 clean | `DIAGNOSIS_QUALITY.md` §1; `docs/SHIP_STATUS.md` |
| Clean-fire rate | 0.032 | 600 clean | same |
| Tighter threshold (0.65) alt point | 0.759 @ 0.017 | 4200/600 | `DIAGNOSIS_QUALITY.md:11` |
| SWAT-2015 segment hit | **35/35** | 35 segments / 946719 ticks | SWAT transfer eval |
| SWAT pointwise F1 | 0.113 (vs twin 0.725) | — | recall transfers, operating point does not |
| SWAT clean-fire | 1.00 (vs twin 0.032) | — | same |

**Claim supported:** detection transfers across plants; calibration does not.

---

## 2. Ranking (the decider)

### Baseline

| Metric | Value | n | Lineage |
|---|---|---|---|
| Stage-2 pooled top-1 (full OOF) | **0.4579** | 4200 | `artifacts/stage2-oof.npz` sha256 `0ce964a6…bdf8bf` |
| Stage-2 pooled top-1 (eval half) | 0.4548 | 2100 | `artifacts/ranker-calibration.json` |
| Stage-2 votable-only top-1 | 0.667 | 2712 | `docs/SHIP_STATUS.md` |
| Stage-1 teacher (majority vote) | 0.654 | 2712 | same |
| Pooled MRR | 0.566 | 4200 | `scripts/eval_stacked.py` |
| End-to-end pooled (sentinel + stage-2) | 0.432–0.436 | 4200 | `SHIP_STATUS.md` — **different pipeline** from stage-2 OOF |

**Do not conflate** stage-2 OOF (0.458) with end-to-end (0.434): sentinel
gating changes the population.

### Per-family (baseline, no accounting features)

| Family | Baseline | +per-family models | +station features | +both |
|---|---|---|---|---|
| breakdown | 0.887 | 0.883 | 0.912 | **0.975** |
| quality | 0.140 | 0.155 | 0.913 | **0.952** |
| loss | 0.138 | 0.153 | 0.750 | **0.770** |
| drift | 0.562 | 0.562 | 0.572 | 0.582 |
| bias | 0.588 | 0.588 | 0.585 | 0.580 |
| spike | 0.578 | 0.590 | 0.580 | 0.575 |
| delay | 0.323 | 0.320 | 0.335 | **0.433** |
| **pooled** | **0.4595** | **0.4955** | **0.6638** | **0.6952** |

Lineage: `docs/CAUSAL_RANKER_RESULTS.md`, `docs/WEAK_FAMILY_DIAGNOSIS.md`,
`scripts/eval_ranker_causal.py`, `scripts/eval_station_features.py`.

### Deltas (paired bootstrap, 4000 resamples, n=4200 episodes)

| Comparison | Delta | 95% CI |
|---|---|---|
| per-family models over baseline | +0.0362 | [+0.0267, +0.0457] |
| station features over baseline | +0.2043 | [+0.1907, +0.2183] |
| per-family on top of station | +0.0314 | [+0.0233, +0.0400] |

---

## 3. Negative results (the struck ledger, measured)

| Hypothesis | Result | Lineage |
|---|---|---|
| Onset-derived causal features help | **0.4579 → 0.4579** (zero) | `CAUSAL_RANKER_RESULTS.md` |
| Raw-signal lagged features help | **0.4579 → 0.4579** (zero) | same |
| Machine one-hot identity is load-bearing | dropping 26 cols: +0.0016 (noise); breakdown 0.865→0.887 | same |
| Widening evidence window helps accuracy | 0.06 → 0.06 with 3.7× candidates | `DECOMPOSITION_RESULTS.md` |
| Rerank variants (V1/V2) | 0.667 / 0.665 vs bar 0.70 | `SHIP_STATUS.md` |
| tev as decider | 0.113 machine (6/53) vs 0.671 teacher | `DIAGNOSIS_QUALITY.md` |
| Sensor attribution stack | 0.033–0.067 vs bar 0.4 | same |
| Family specialists v1/v2/v3 | 0.000–0.062 chance level | same |
| Teleport PPR on paths | Δ +0.000 | same |
| Conformal sets | recall 0.23–0.34 | same |

---

## 4. Why weak families were weak (diagnosis)

| Family | Root deviates most often | AUC (all channels) | Verdict |
|---|---|---|---|
| loss | 4% | **0.558** | no machine-level signal |
| quality | 0% | **0.446** (below chance) | no machine-level signal |
| breakdown | 4% | — | works via `state_DOWN`, not deviation |

Root-is-most-deviant 0–7% in every channel tested: `obs_`, `tput_`,
`tputlag_`, `dwell_`, `current_`, `wstate_`, `downrun_`.

**Claim supported:** the failure was observability, not modelling.

---

## 5. Observability fix and its robustness

Three per-station accounting channels: `lost_by_machine`,
`reject_by_machine`, `defect_by_machine`. Counters only, no RNG draws,
replay digests unchanged.

### Leakage-robustness ablation — **cite these, not the perfect number**

| Attribution regime | pooled | loss | quality |
|---|---|---|---|
| sensor-only baseline | 0.4595 | 0.138 | 0.140 |
| **50% correct (realistic)** | **0.5607** | **0.472** | **0.417** |
| 25% correct | 0.4760 | 0.205 | 0.148 |
| line-level aggregation | 0.5169 | 0.253 | 0.305 |
| binary presence only | 0.6636 | 0.750 | 0.917 |
| perfect attribution (upper bound) | 0.6952 | 0.770 | 0.952 |

**Critical honest finding:** binary presence (0.6636) ≈ exact counts
(0.6638). The ranker reads *which station had any event*, not magnitude.
The observable is a station-level fault indicator, not magnitude inference.

**Paper rule:** lead with 0.5607; show 0.6952 as the upper bound.

---

## 6. Severity conditioning

| Rung | Pooled top-1 |
|---|---|
| caricature | **0.631** |
| incipient | 0.288 |

Per family (caricature / incipient): spike 1.000/0.157, bias 1.000/0.177,
drift 0.960/0.163, breakdown 0.863/0.910, delay 0.303/0.343,
loss 0.153/0.123, quality 0.140/0.140.

**Claim supported:** pooled numbers mix a near-solved regime with a
deliberately subtle one; benchmark severity composition drives headline
results.

---

## 7. Selective prediction / gate

| Operating point | Coverage | Accuracy | Risk |
|---|---|---|---|
| Served Platt gate (possibility margins) | **0.000** | — | — |
| Meta-gate (scoped, opt-in) | 0.111 | 0.743 | 0.257 |
| Teacher-share margin, target 0.60 | **0.611** | 0.702 | **0.298** ✅ |
| Teacher-share margin, target 0.50 | 0.511 | 0.777 | 0.223 |

Held-out calibrated: threshold from 2100 fit episodes, applied to 2100
eval episodes. Faulted episodes only (n=4200); clean abstain separately.

**Claim supported:** the earlier "no threshold meets the risk budget"
verdict was a property of the possibility-margin, not of the problem.

---

## 8. Abstention composition (measured under withdrawn teacher gate)

Abstain mix: single-node 233 / silent-clean 72 / low-confidence-calibrated
87 (n=400). Single-node attrition dominates and was never modelled — the
old DERIVED 0.214 coverage estimate is STRUCK for this reason.

---

## 9. Superseded / void — never cite as capability

| Number | Why |
|---|---|
| 0.963 detector v1 | leak-contaminated |
| 0.020 / 0.016 / 0.625 selective E2E | withdrawn teacher gate τ=0.739 |
| 0.214 derived coverage | ignored single-node attrition |
| identity 0.606, stacked 0.608/0.610, dense retrieval 1.000 | leak-contaminated |
| "retrieval is solved, 0 failures" | tautology — candidate set was all 26 machines |

---

## 10. Hardware / runtime

CPU-only. Battery generation 4800 episodes ≈ 9 min. Window cache ≈ 3 min.
Teacher OOF ≈ 5 min. Onsets ≈ 10 min. Ranker CV ≈ 1 min per arm.
Full chain ≈ 30 min on one laptop.
