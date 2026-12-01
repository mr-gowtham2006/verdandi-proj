# Results presentation — reporting Verdandi's numbers honestly *and* persuasively

Scope: how to put the measured numbers in `docs/RESULTS_LEDGER.md` on an IEEE
page without a reviewer catching us. Everything below is a rule plus the
concrete instance from our own tables.

**The one rule that generates all the others:** every number must answer
*"of what, how many, and with what uncertainty?"* in the same sentence or
caption where it appears.

---

## 1. Statistical reporting

### Mean ± SD or 95% CI?

| You are describing | Report | Because |
|---|---|---|
| Spread across training seeds | mean ± **SD** | dispersion of the run distribution |
| Uncertainty in the *mean over seeds* | mean ± **SEM** or 95% CI | SEM = SD/√n_seeds |
| Uncertainty of a metric on a fixed eval set | **95% CI, bootstrap over episodes** | sampling unit is the episode, not the seed |

With n≈4200 an SD is ~1.96× wider than a 95% CI, so labelling an SD as a CI
overstates precision two-fold — a standard reviewer catch. Ferrer et al. prefer
CIs to p-values because a CI carries effect size and uncertainty together
(https://arxiv.org/abs/2412.03700); Bestgen argues the same for system
comparison (https://arxiv.org/abs/2205.11134).

**Our case is the third row:** one seed, 4200 episodes → report a **95%
bootstrap CI over episodes**, and say in the caption that it bounds
evaluation-sampling error only, not seed variance.

### Paired bootstrap

Both systems see the same episodes, so resample **episodes** and recompute
*both* metrics on each resample:

```
for b in 1..4000:
    idx = sample(1..4200, replace=True)          # episode indices
    delta[b] = metric_A(idx) - metric_B(idx)     # both on the SAME idx
CI = percentile(delta, [2.5, 97.5])
```

Pairing removes episode difficulty from the variance, giving a far tighter CI
than an unpaired test. This produced our +0.2043 [+0.1907, +0.2183] and +0.0314
[+0.0233, +0.0400]. McNemar is the binary-correctness special case; bootstrap
covers top-1, MRR and AUC, so use one method throughout.

### What n means

- **Episodes** (unit of analysis): 4200 faulted + 600 clean.
- **Families × rungs**: 7 × 2.
- **Predictions/candidates**: 26 machines × 4200 ≈ 109k.

Never write "n = 109,200": candidates within an episode are not independent.
That is pseudoreplication
(https://www.unh.edu/halelab/ANFS933/papers/2009_Hurlbert_JCP.pdf), so
cluster-bootstrap at episode level
(https://pmc.ncbi.nlm.nih.gov/articles/PMC5965657/).

### Multiple comparisons

Seven families × three arms is 21 comparisons. Pre-declare the pooled number
plus the two families the hypothesis names (loss, quality) and treat the rest
as descriptive, or Holm-correct. Do not scan 21 arms and report the best as
"the result" (https://arxiv.org/abs/2103.03098,
https://arxiv.org/abs/2305.11921).

### A single seed without overclaiming

State it in the caption, not only the threats section:

> Single run (generator seed 0). CIs are 95% bootstrap over the 4200
> evaluation episodes and bound evaluation-sampling error only; seed-to-seed
> variance is not captured, so true uncertainty is wider.

Still persuasive: +0.20 is an order of magnitude above plausible seed noise
for a LambdaRank model on fixed features. Bethard found >50% of ACL papers use
seeds unsafely (https://arxiv.org/abs/2210.13393).

---

## 2. Ablation tables

| Decision | Rule | Our instance |
|---|---|---|
| Row order | baseline → cumulative additions → **upper bound last, below a rule** | baseline, +per-family, +station, +both† |
| Bold | the row/column we *claim* — never the upper bound | bold the 50%-attribution column |
| Upper bound | italics + † + a caption clause | † perfect attribution, not deployable |
| Units | unitless 0–1, units in the column head; IEEE: caption **above**, Roman numerals, no vertical rules | `Top-1 (0–1)` |
| Decimals | 3 dp for 0–1 metrics, fixed across the column | 0.460, 0.561, 0.695 — **not** 0.4595 next to 0.46 |
| Deltas | Δ with `[lo, hi]`; dagger when the CI crosses 0 | +0.2043 [+0.1907, +0.2183] |
| Zero results | keep them; they are the paper's spine | 0.4579 → 0.4579 |

The upper-bound separation is load-bearing: a skimmer must not lift 0.695 as
our result. Italics + † + a rule + a caption clause are four independent
signals; use all four.

---

## 3. Benchmark comparison ethics

**Never say "we beat SOTA" across a task boundary.** The 0.21–0.37
propagation-aware top-1 has a different candidate set, fault taxonomy and
metric denominator. Qualify task, data, metric and ceiling — all four — then
state the ceiling:

> On a different benchmark (propagation-aware ranking, all-machine candidate
> set, top-1 over faulted segments), published results are 0.21–0.37. Our
> task differs in candidate-set density, family mix and severity rung, so
> this is context for difficulty, not a head-to-head comparison.

The ceiling is 0.6952 under perfect traceability: 0.561 is 80% of the
attainable maximum, not 56% of an imagined 1.0. Cross-dataset comparisons are
a documented evaluation failure
(https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/757b505cfd34c64c85ca5b5690ee5293-Paper-round2.pdf).

### The transfer result: recall transfers, calibration does not

Present it as a **dissociation**, never a win:

| | Twin | SWAT-2015 |
|---|---|---|
| Segment hit | 35/35 | **35/35** |
| Pointwise F1 | 0.725 | **0.113** |
| Clean-fire rate | 0.032 | **1.00** |

Caption: *Ranking transfers; the decision threshold does not. Deployment would
require recalibration on the target plant.* This is the known
discrimination/calibration split under case-mix change
(https://arxiv.org/html/2409.01444) and the standard uncertainty-under-shift
finding (https://arxiv.org/abs/1906.02530). Showing clean-fire 1.00 beside
0.032 is what makes 35/35 credible; hiding it turns the result into a
deployment claim.

---

## 4. Metrics — state the formula

| Metric | One-line definition | Our value |
|---|---|---|
| Top-1 accuracy | `(1/N) Σ 1[argmax_k s_k = y]` — fraction of episodes whose rank-1 machine is the true root | 0.4595 / 0.5607 / 0.6952 |
| MRR | `(1/N) Σ 1/rank_i` of the first correct machine | 0.566 |
| Retrieval rate | `#{faulted episodes with ≥1 window > τ} / #faulted episodes` | 0.800 |
| Clean-fire (false-alarm) rate | `#{clean windows above τ} / #clean windows` — **per window, not per episode; say which** | 0.032 |
| Coverage | `|{accepted}| / N` — fraction of inputs the system answers | 0.611 |
| Selective risk | `#{errors among accepted} / #accepted` | 0.298 |
| AUC (separability) | `P(s(x⁺) > s(x⁻))` — probability a random positive outranks a random negative | loss 0.558, quality 0.446 |

Coverage and risk are always reported **as a pair**; coverage alone is
meaningless, and risk alone hides how little was answered. Definitions:
El-Yaniv & Wiener
(https://www.jmlr.org/papers/volume11/el-yaniv10a/el-yaniv10a.pdf), Kuhn et al.
(https://aclanthology.org/2021.acl-long.84.pdf), AUC per
https://developers.google.com/machine-learning/crash-course/classification/roc-and-auc.
An AUC of 0.446 is *below chance* and is a finding — report it with the same
prominence as 0.887.

---

## 5. Caption patterns

Captions must be self-contained: metric, n, CI level, and what bold/† mean.

1. **Result** — leads with the number and the effect.
 *"TABLE II. Per-station accounting raises pooled top-1 from 0.460
 (sensor-only) to 0.561 at 50% attribution (+0.101)."*
2. **Mechanism** — says *why*, so the number is not just a score.
 *"Fig. 3. Accuracy rises monotonically with attribution quality to ~50% then
 saturates; binary presence (0.664) matches exact counts (0.664), so the
 ranker reads station identity, not magnitude."*
3. **Caution** — pre-empts the objection.
 *"TABLE I. Rows marked † require per-station accounting absent from the
 sensor-only plant; they are attainability bounds, not results."*
4. **Upper bound** — names the ceiling explicitly.
 *"TABLE II. The 100%-attribution row (0.695) bounds any ranker given exact
 traceability and is not a deployable operating point."*

Guidance: https://www.aje.com/arc/writing-effective-figure-legend and
https://writing.caltech.edu/documents/27629/HWC-FigureCaptionHandout.1-2024.pdf.

---

## 6. Recommended table set

**TABLE I — headline triad (main text, first results page).**

| Regime | Attribution | Pooled top-1 | 95% CI* | Δ vs sensor-only |
|---|---|---|---|---|
| Sensor-only | 0% | 0.4595 | [0.444, 0.475] | — |
| **Realistic traceability** | **50%** | **0.5607** | **[0.546, 0.576]** | **+0.101** |
| Perfect traceability † | 100% | 0.6952 | [0.681, 0.709] | +0.236 |

\*Wald approximations shown as placeholders — replace with the episode-bootstrap
percentiles before submission (n = 4200; SE ≈ 0.0077).

*Cell meaning:* the fraction of the 4200 faulted episodes whose rank-1 machine
is the true root, under one fixed detector (retrieval 0.800, clean-fire 0.032)
shared by all three rows. **Action item:** our paired CI (+0.2043
[+0.1907, +0.2183]) is station-vs-baseline at *perfect* attribution. The
realistic Δ (+0.101) has none yet — run the paired bootstrap on the 50% arm or
the headline ships without its interval.

**TABLE II — per family.** Rows = 7 families, columns = 3 regimes. Cell =
top-1 restricted to that family (its own n). Bold the 50% column. Breakdown has
no measured 50% value — print "—" with a footnote rather than interpolating.
Delay (0.433) stays visible: it is the honest residual.

**TABLE III — leakage ablation.** Rows: 0%, 25%, 50%, line-level,
binary-presence, 100%. Columns: pooled, loss, quality. Binary presence
(0.6636 ≈ 0.6638) is the most credible cell in the paper: the observable is an
indicator, not a magnitude inference, and we found that ourselves.

**TABLE IV — transfer.** Twin vs SWAT-2015; columns segment hit, pointwise F1,
clean-fire, fault prevalence. Prevalence is mandatory — F1 is
prevalence-dependent, so without it 0.113 vs 0.725 is uninterpretable.

---

## 7. Rejection checklist

- [ ] **Cherry-picked seed** — did we report seed 0 because it was best? (It was the only one. Say so.)
- [ ] **Hidden denominator** — 4200, 4800, or 109k? Every percentage names its base.
- [ ] **Percentage of what** — 0.561 of faulted episodes, not of all episodes, not of windows.
- [ ] **Coverage ≠ accuracy** — 0.611 coverage @ 0.702 accuracy is not "70% accurate"; it is 70% on 61%.
- [ ] **Upper bound as result** — 0.6952 never appears without † and "not deployable".
- [ ] **Metric shopping** — one primary metric (top-1), declared before the ablation.
- [ ] **Cross-benchmark SOTA claim** — 0.21–0.37 is context, not a baseline.
- [ ] **Pooled-only reporting** — caricature 0.631 / incipient 0.288 must be shown; composition drives the headline.
- [ ] **Stale numbers** — 0.963, 0.214, 0.020, 0.625 are struck. Grep the draft.
- [ ] **Reproducibility statement** — seeds, commit, artifact DOI. ACM badging defines the bar (https://www.acm.org/publications/policies/artifact-review-and-badging-current); the NeurIPS checklist is the reviewer's mental template (https://neurips.cc/public/guides/PaperChecklist).

---

## Sources

1. Ferrer et al., *Good practices for evaluation of ML systems* — https://arxiv.org/abs/2412.03700
2. Kapoor et al., *REFORMS* — https://arxiv.org/abs/2308.07832
3. Bestgen, *Don't forget the difference and the CI* — https://arxiv.org/abs/2205.11134
4. Bethard, *We need to talk about random seeds* — https://arxiv.org/abs/2210.13393
5. ACM, *Artifact Review and Badging* — https://www.acm.org/publications/policies/artifact-review-and-badging-current
6. NeurIPS, *Paper Checklist* — https://neurips.cc/public/guides/PaperChecklist
7. El-Yaniv & Wiener, *Noise-free selective classification* — https://www.jmlr.org/papers/volume11/el-yaniv10a/el-yaniv10a.pdf
8. Kuhn et al., *The Art of Abstention* — https://aclanthology.org/2021.acl-long.84.pdf
9. Hurlbert, *Pseudoreplication* — https://www.unh.edu/halelab/ANFS933/papers/2009_Hurlbert_JCP.pdf
10. *Cluster bootstrapping with few clusters* — https://pmc.ncbi.nlm.nih.gov/articles/PMC5965657/
11. IEEE, *Editorial Style Manual* — https://journals.ieeeauthorcenter.ieee.org/wp-content/uploads/sites/7/IEEE-Editorial-Style-Manual-for-Authors.pdf
12. Google, *ROC and AUC* — https://developers.google.com/machine-learning/crash-course/classification/roc-and-auc
13. AJE, *Writing an effective figure legend* — https://www.aje.com/arc/writing-effective-figure-legend
14. Caltech, *Figure caption handout* — https://writing.caltech.edu/documents/27629/HWC-FigureCaptionHandout.1-2024.pdf
15. *Accounting for variance in ML benchmarks* — https://arxiv.org/abs/2103.03098
16. *Multiple-comparison benchmark evaluation* — https://arxiv.org/abs/2305.11921
17. *Discrimination and calibration under case-mix change* — https://arxiv.org/html/2409.01444
18. Ovadia et al., *Can you trust your model's uncertainty?* — https://arxiv.org/abs/1906.02530
19. *Are we learning yet? Evaluation failures* — https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/757b505cfd34c64c85ca5b5690ee5293-Paper-round2.pdf
20. APA, *JARS quantitative reporting* — https://www.apa.org/pubs/journals/releases/amp-amp0000191.pdf
