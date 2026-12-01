# PAPER OUTLINE — claims mapped to evidence

Purpose: an agent can draft the paper from this file plus
`docs/RESULTS_LEDGER.md` and `docs/RELATED_WORK.md` without reading the
codebase. Every claim has exactly one evidence anchor.

Working title: **Observability is the ceiling: what actually limits
factory fault diagnosis** (alternative: *Diagnosis fails before the model
does — a measured decomposition*).

Target: workshop paper. Rated 7.5/10 in `docs/archive/` reviews.

---

## The one-sentence contribution

On a 26-machine factory twin, the limiting factor for root-cause
diagnosis was not the model but whether the plant recorded **where**
scrap, rejects and defects originated; adding three per-station
accounting channels took the two provably unlearnable fault families from
0.138/0.140 to 0.472/0.417 under realistic traceability.

---

## Section plan

### 1. Introduction

| Claim | Evidence |
|---|---|
| Diagnosis pipelines are usually evaluated as if model capacity is the constraint | Related work §A, §F |
| We show the constraint is often observability | §5 below; `RESULTS_LEDGER` §4–5 |
| Headline: sensor-only 0.4595 → realistic traceability 0.5607 → perfect 0.6952 | `RESULTS_LEDGER` §5 |

Anti-goal to state up front: **we are not claiming a new algorithm.**

### 2. Setup

| Claim | Evidence |
|---|---|
| 26-machine discrete-event twin, 7 fault families, T=300, 4200 fault + 600 clean episodes, CPU-only | `docs/SIM_SPEC.md`, `RESULTS_LEDGER` §10 |
| Two difficulty rungs per family (caricature / incipient) | `RESULTS_LEDGER` §6 |
| Detection: frozen sentinel 0.800 retrieval @ 0.032 clean-fire | `RESULTS_LEDGER` §1 |

### 3. Where the pipeline actually fails

| Claim | Evidence |
|---|---|
| Pooled top-1 0.4579; votable 0.667; teacher 0.654 — the ranker matches its teacher | `RESULTS_LEDGER` §2 |
| Per-family spread is enormous: breakdown 0.887 vs loss 0.138 | `RESULTS_LEDGER` §2 |
| Six feature-family arms all within ±0.002 | `RESULTS_LEDGER` §3 |
| Machine identity one-hot worth +0.0016 | `RESULTS_LEDGER` §3 |
| Reference points: propagation-aware benchmark SOTA 0.21–0.37 | Related work §B |

**Figure 1:** per-family bar chart, baseline only. This is the paper's
motivation figure — the spread *is* the finding.

### 4. The negative results (short section, high value)

| Claim | Evidence |
|---|---|
| Onset-derived causal features: zero gain | `RESULTS_LEDGER` §3 |
| Raw-signal lagged/transfer-entropy features: zero gain | `RESULTS_LEDGER` §3 |
| Widening the evidence window: 0.06 → 0.06 with 3.7× candidates | `RESULTS_LEDGER` §3 |
| Why: the candidate set is already dense (all 26 machines) | `DECOMPOSITION_RESULTS.md` |

**Explicitly cite Related work §F as the stronger implementations of the
idea we tested weakly.** Do not claim causal discovery is dead.

### 5. The diagnosis: no machine-level signature exists

| Claim | Evidence |
|---|---|
| Root is most-deviant in only 0–7% of episodes, in every channel | `RESULTS_LEDGER` §4 |
| Supervised classifier over all channels: loss AUC 0.558, quality 0.446 (below chance) | `RESULTS_LEDGER` §4 |
| Breakdown works only because its root takes `state_DOWN` (100% vs 0%) | `RESULTS_LEDGER` §4 |

**Figure 2:** AUC by channel, or root-vs-other deviation distributions.
This is the paper's central diagnostic figure.

### 6. The fix: per-station accounting

| Claim | Evidence |
|---|---|
| Three counters (lost / reject / defect per station), no RNG, digests unchanged | `RESULTS_LEDGER` §5, `WEAK_FAMILY_DIAGNOSIS.md` addendum 2 |
| 0.4595 → 0.6638 pooled (+0.2043, CI [+0.191,+0.218]) | `RESULTS_LEDGER` §2 |
| Per-family models add +0.0314 on top | `RESULTS_LEDGER` §2 |
| Loss 0.138 → 0.750, quality 0.140 → 0.913 (perfect attribution) | `RESULTS_LEDGER` §5 |

### 7. Robustness — the leakage question, answered

| Claim | Evidence |
|---|---|
| 50% attribution: 0.5607 (loss 0.472, quality 0.417) | `RESULTS_LEDGER` §5 |
| 25% attribution: 0.4760 — advantage gone | same |
| Line-level aggregation: 0.5169 — station identity is essential | same |
| Binary presence == exact counts (0.6636 vs 0.6638) — magnitude is irrelevant | same |

**Figure 3:** accuracy vs attribution quality. **This is the figure that
gets the paper accepted or rejected.** Put it in the main text, not the
appendix.

### 8. Selective prediction

| Claim | Evidence |
|---|---|
| Possibility-margin gate closed: no threshold meets risk ≤ 0.3 | `RESULTS_LEDGER` §7 |
| Teacher-share margin opens 0.611 coverage @ risk 0.298 (held-out) | same |
| The earlier verdict was margin-specific, not problem-specific | same |
| Cite SCRC as the guaranteed alternative | Related work §D |

### 9. Severity conditioning

| Claim | Evidence |
|---|---|
| Caricature 0.631 vs incipient 0.288 pooled | `RESULTS_LEDGER` §6 |
| Pooled numbers mix a near-solved regime with a subtle one | same |
| Cite benchmark-composition critiques | Related work §B, §C |

### 10. Threats to validity (must be a real section, not a paragraph)

1. **Twin-only.** No real plant data exists. Every claim is simulated.
2. **Accounting observables are close to fault indicators.** Binary
   presence equals exact counts. State this plainly; it is the honest
   characterisation and pre-empts the main rejection.
3. **Single seed** on most eval numbers (seed 0). Second seed owed.
4. **Delay family unresolved** (0.433) — do not omit; explain.
5. **Causal-feature result is weak-implementation evidence**, not a
   refutation of causal discovery.
6. **In-distribution only.** Held-out episodes, same generator.

### 11. Conclusion

Restate: the ceiling was observability, not capacity; the fix was data
engineering, not modelling; the honest number is 0.5607, not 0.6952.

---

## Writing rules inherited from the project

- Every number labelled MEASURED / DERIVED / ASSUMED with lineage.
- Never soften a bar without reclassifying.
- Present the realistic number first; upper bounds second.
- Report what was killed. The struck ledger is a feature of the paper.
- No claim without a number or a citation.

---

## Pre-submission checklist

- [ ] Every figure regenerated from the scripts named in `RESULTS_LEDGER`
- [ ] Every citation verified against full text (`RELATED_WORK` checklist)
- [ ] Second seed run on the headline triad
- [ ] Delay family explained or the limitation stated explicitly
- [ ] Gate re-calibrated at 50% attribution (open item — the 0.611 figure
      is still perfect-attribution)
- [ ] Threats-to-validity section complete (all six items above)
