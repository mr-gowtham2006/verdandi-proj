# PAPER POSITIONING — what we claim, what we compare against, and how

Purpose: fix the paper's argument before drafting, so no section drifts.
Numbers live in `docs/RESULTS_LEDGER.md`; citations in
`docs/RELATED_WORK.md`.

---

## The thesis (one sentence)

> On a 26-machine factory twin, the limiting factor for root-cause
> diagnosis was not model capacity but whether the plant recorded **where**
> scrap, rejects and defects originated.

Everything in the paper must support or qualify that sentence. Anything
that does not is cut.

---

## What we are NOT claiming

State these early; reviewers assume the worst otherwise.

1. **Not a new algorithm.** Six feature arms moved pooled top-1 by ≤0.002.
   The contribution is measurement and observability, not modelling.
2. **Not SOTA diagnosis.** Our perfect-traceability 0.6952 is an upper
   bound. The honest number is 0.5607.
3. **Not causal discovery works.** Our onset- and signal-derived causal
   features added zero. That is a weak-implementation result, not a
   refutation of the field (`RELATED_WORK` §F).
4. **Not deployable on a real plant.** Twin-only data.
5. **Not benchmark-independent.** In-distribution held-out episodes only.

---

## The three numbers, and which one leads

| Claim | Number | Use |
|---|---|---|
| sensor-only ceiling | 0.4595 | the floor; motivates the paper |
| **realistic traceability (50% attribution)** | **0.5607** | **LEAD WITH THIS** |
| perfect traceability | 0.6952 | upper bound; one sentence, clearly labelled |

Never open with 0.6952. A reviewer who catches you leading with the
upper bound will distrust every other number.

---

## SOTA comparison — with fairness grading

Grade each comparison A–D. Only grade A/B belongs in the main text.

| Benchmark / result | Their number | Ours | Grade | Why |
|---|---|---|---|---|
| Propagation-aware RCA benchmark (ACM PACMSE 2025), 11 SOTA models | mean top@1 0.21, best 0.37 | **0.5607** | **A** | Same task shape (localise the culprit in a monitored system), deliberately hard benchmark. Different domain — say so. |
| Industrial CPS statistical baseline (DecompRCA 2026) | true cause mis-ranked 79–100% | wrong 44% | **A** | Same-direction finding; corroborates our thesis independently |
| Microservice retrieval (DecompRCA) | 98–100% | — | D | Their retrieval is trivial; ours is a 26-way decision. Do not compare. |
| TEP / Braatz fault diagnosis | ~0.90 accuracy | — | C | Classifies known fault *type*, not culprit machine. Different task. |
| LLM agent on simulated modular production (IEEE Access 2026) | 99.4% root cause | 0.5607 | **C — verify first** | 10 configs of a modular system; likely far easier. **Read the full text before it appears anywhere in our paper.** |
| Chain of Physics (arXiv 2611.14263) | 68.8 | 56.1 | B | Different benchmark, similar ambition; cite as the LLM-grounded alternative |
| OGPAL FMEA graph learning (arXiv 2510.15428) | 0.705/0.657 | 0.5607 | B | Manufacturing, FMEA-document-driven — a different information source |
| Semiconductor root-cause MRR (FSP) | MRR 0.842 | 0.566 | C | Real fab data, 412 variables — richer observability than ours |
| Medical-device abstention (arXiv 2610.09057) | 10% abstention → 48% error cut | 0.611 cov @ 0.298 | C | Different task; their trade-off is better |

### The one-line answer to "why not 99%?"

> We evaluated on a task where the best published model reaches 37%. A
> 99% figure elsewhere reflects an easier benchmark or richer data, not a
> better method — and we verify which before comparing.

Have their benchmark details ready. Do not assert it without checking.

---

## The decisive experiment we have not run

**Run our pipeline head-to-head on the propagation-aware RCA benchmark**
(ACM PACMSE 2025, public dataset per `RELATED_WORK` §B).

- If we land near 0.56 there: the thesis is externally validated, and the
  paper becomes strong.
- If we collapse: our observability finding is twin-specific, and the
  paper must say so.

This is the single highest-value addition. Everything else is writing.
Cost: unknown until the dataset format is inspected; budget a day.

---

## Where we are strong (lead with these)

1. **A mechanism, not a correlation.** AUC 0.558 / 0.446 (below chance)
   → 0.472 / 0.417. Before/after with a cause.
2. **The leakage ablation.** Accuracy vs attribution quality, with the
   uncomfortable finding stated: binary presence == exact counts.
3. **Unusually complete falsification.** Six arms, ±0.002, every dead
   hypothesis recorded.
4. **A transfer result with a mechanism.** Recall transfers (35/35),
   calibration does not (F1 0.113 vs 0.725; clean-fire 1.00 vs 0.032).

## Where we are weak (state proactively)

1. Twin-only.
2. Accounting observables are near-indicators, not inference.
3. Single seed on most numbers.
4. Delay family unresolved (0.433).
5. The gate figure (0.611 @ 0.298) is still perfect-attribution — an open
   item, not a settled result.

---

## Target and structure

- **Venue class:** workshop (PHM / industrial-ML / software-engineering-ML
  workshop). Rated 7.5/10 as a workshop paper.
- **Length:** 6–8 pages. Section plan in `docs/PAPER_OUTLINE.md`.
- **Figures (minimum viable):**
  1. per-family bar chart, baseline — the motivation figure
  2. AUC by channel — the diagnosis figure
  3. accuracy vs attribution quality — the defence figure (main text)

---

## Pre-drafting checklist

- [ ] Full text of the 99.4% LLM-agent paper read; fairness grade assigned
- [ ] Head-to-head feasibility on the propagation-aware benchmark assessed
- [ ] Second seed on the headline triad
- [ ] Gate re-calibrated at 50% attribution
- [ ] Every citation re-verified (`RELATED_WORK` checklist)
- [ ] Delay limitation written, not omitted
