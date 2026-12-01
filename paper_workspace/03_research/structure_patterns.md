# Structure of Accepted 6–8 Page IEEE Conference Papers (Industrial AI / PHM / Manufacturing ML / SE-for-ML)

Scope: 10 accepted papers inspected full-text (ETFA, CASE, ICMLA, ICST, PHME; 2023–2026) + 4 official guideline pages. All numbers are measured from the PDFs (per-section word shares, headings, figure/table/reference counts).

Page-limit ground truth: ETFA 6–8 pp (https://2024.ieee-etfa.org/paper-submission/), INDIN 6 pp + 2 (https://indin2024.ieee-ies.org/initialsubmissioninfo.html), ICMLA 6 pp + 2 paid, hard max 8 (https://www.icmla-conference.org/icmla24/registration.html), ICPHM max 8 (http://www.ieeereliability.com/PHM2024/authorresources.html).

---

## 1. Inspected papers

| # | Paper (author-year) | Venue, pages | Section order | Space (share of body words) | Abstract shape | Contributions | Limitations own section? | Fig / Tab / Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | Faubel & Schmid 2024 (https://arxiv.org/abs/2407.09107) | ETFA 2024, 8 | Intro → RelWork → Methods (RQ, participants, collection, analysis, **Threats to Validity**) → Findings & Discussion → Challenges → Discussion → Conclusion | Intro 4.0, RW 9.7, Meth 25.1, Findings 31.6, Chall 23.1, Disc 3.6, Concl 2.9 | practice-need → lack of evidence → "multiple case study on three companies" → 4 RQs → implication | none; RQs do the work | **Yes**, §III-E nested in Methods, 4 categories (Yin/Runeson) | 1 / 4 / ~33 |
| 2 | Hakanen et al. 2024 (https://cris.vtt.fi/ws/portalfiles/portal/106198172/Hakanen_et_al_final_030924.pdf) | ETFA 2024, 7 | Intro (+framework teaser) → Theoretical Background → Methodology → Results → Conclusions (A. contributions, B. limitations) | Intro 11.8, BG 18.2, Meth 11.4, Res 37.8, Concl 20.7 (incl. limits) | object ambiguity → coordination gap → framework → case study → central activities | prose inside Concl A | **Yes**, §V-B inside Conclusion | 2 / 2 / 17 |
| 3 | Ren et al. 2024 (https://arxiv.org/abs/2404.05976) | CASE 2024, 10 | Intro → concept → architecture → implementation → field experiment → Conclusion | Intro 15.6, Ovw 7.6, Arch 15.6, Impl 14.6, Exp 11.7, Concl 2.4 | ML productivity → unmet system need → "proposes AdaptIoT" (3 parts) → field demo → "reliable performance" | narrative, 4 implied | No (system paper) | 11 / 5 / 38 |
| 4 | Moore & Sawyer 2024 (https://eprints.whiterose.ac.uk/id/eprint/213611/) | CASE 2024, 9 | Intro → Review → Equipment → Method (wear test) → Analysis → Results & Discussion → Conclusions | Intro 7.9, RW 18.2, Equip 5.4, Meth 25.0, Anal 28.0, Res 10.0, Concl 5.5 | EHM value → "significant lack of historical datasets" → AWT + retrofitted sensors → 3 model families → dataset released | none | No; nulls stated in Results | 5 / 3 / 19 |
| 5 | Noot et al. 2024 (https://papers.phmsociety.org/index.php/phme/article/download/3974/2442) | PHME 2024, 10 | Intro → Related work → Experimental evaluation → Conclusion | Intro 19.2, RW 18.6, Eval 47.5, Concl 6.2 | maintenance cost → censoring gap ("few articles") → two methods → C-MAPSS, "no loss" → robustness gain | 2 numbered in Intro ("firstly… secondly…") | No; limits scattered | 6 / 9 / ~25 |
| 6 | Prasad et al. 2024 (https://arxiv.org/abs/2408.02181) | ICMLA 2024, pp. 1720–1727 | Intro → Literature review → Methodology → Problem formulation → Experiments → Results → Deployment → Conclusion | Intro 11.3, Lit 11.5, Meth 26.2, Prob 18.2, Exp 8.9, Res 13.8, Depl 7.5 | domain challenge → complexity/imbalance → "introduces AssemAI" → 3 contributions → dataset + model result | **numbered 1)2)3)** | No | 7 / 3 / 48 |
| 7 | Berglund et al. 2023 (https://research.chalmers.se/publication/536373) | ICST 2023, pp. 410–421 | Intro → Background → Related work → Methodology → Results & Discussion → **Threats to Validity** → Conclusion | Intro 9.0, BG 5.5, RW 4.0, Meth 22.7, Res 28.0, TtV 3.8, Concl 2.6 | safety-critical stakes → ML breaks test-maintenance assumptions → exploratory case study → "14 factors, five ML-specific" → process implication | quantified findings, no list | **Yes**, §VI standalone, after results | 2 / 6 / 40 |
| 8 | Cella et al. 2024 (https://arxiv.org/abs/2410.14298) | ETFA 2024, 6 | Intro → Related works → Approach (sim+optimizer, BO) → Case study → Conclusions | Intro 22.9, RW 16.2, Appr 36.5, Case 16.4, Concl 8.0 | paradigm claim → sub-optimal designs → BO-on-digital-twin → "preliminary results" hedged → adaptability | one paragraph, 1 item | No ("preliminary results" hedges) | 5 / 0 / 29 |
| 9 | Beuster et al. 2024 (https://arxiv.org/abs/2407.15177) | ETFA 2024, 6 | Intro (related embedded) → protocols → Testbed architecture → Measurements → Conclusion and outlook | Intro 10.6, Links 22.3, Testbed 32.7, Meas 24.3, Concl 10.1 | trend → safety need → "we present a testbed" → latency + worst case → suitability verdict | none | No; bound in Conclusion | 3 / 1 / 13 |
| 10 | Zimelewicz et al. 2024 (https://arxiv.org/abs/2402.05333) | SWQD 2024, 20 (contrast) | [Context][Goal][Method][Results][Conclusion] labelled abstract → Intro → Background → Method → Results → Threats → Conclusion | long format | labelled moves, not prose | — | Yes | 13 / 1 / ~60 |

**Read-off.** Empirical papers (1, 2, 7): 28–38 % findings, 11–25 % method, 4–10 % related work, limitations have a named home. System/method papers (3, 5, 6, 8, 9): 26–47 % method/evaluation, limitations absent or inside Conclusion. The 6-page papers (8, 9) list no contributions — at six pages the intro *is* the list.

---

## 2. Consensus 6–8 page skeleton, in column-inches

Calibration: ~520 words per 3.4″×9.2″ column ⇒ one page = 18.4 column-inches (col-in). Six pages ≈ 110 col-in, eight ≈ 147, minus 5 for title/authors. A single-column figure ≈ 3.5 col-in, a double-column one ≈ 4.5.

| Section | 6 pp (col-in) | 8 pp (col-in) | Notes from evidence |
|---|---|---|---|
| Abstract | 4.0 (180–220 w) | 4.0 | 5 moves, no citations |
| Index terms | 0.7 | 0.7 | 4–6 terms (4/10 papers) |
| I Introduction | 10 | 13 | ends in 3 numbered contributions or 3 RQs |
| II Related work | 6 (or merged) | 11 | 4–10 % of body; one table per cluster |
| III Problem / setup | 5 | 7 | data, site, system, or formal statement |
| IV Method | 18 | 24 | metrics defined here, never later |
| V Experiments | 10 | 13 | protocol + baselines + hyperparameters |
| VI Results | 20 | 30 | number tables before figures |
| VII Discussion / Limitations | 6 | 9 | what the numbers do not cover |
| VIII Threats to validity | 4 | 6 | construct / internal / external / reliability, 1 sentence each |
| IX Conclusion | 3 | 4 | ≤ 2 numbers, no new claims |
| References | 8 (≈25–30) | 12 (≈35–45) | 13–48 observed |
| Figures + tables | 15 (4–5 fig, 2 tab) | 20 (6–7 fig, 3–4 tab) | 6-page: 3–5 fig, 0–1 tab |
| **Total** | **≈105** | **≈144** | |

Rule of thumb: **one table per claim of superiority, one figure per claim of shape.** AssemAI (8 pp, 7 fig + 3 tab) spends ~40 % of its area on visuals — affordable only with a thin method section.

---

## 3. Five abstract templates (function slots, not phrasing)

Each ≈ 200 words; brackets are functions with word budgets.

**T1 — Testbed / measurement (after Beuster 2024).** [Trend that forces the problem, 30] → [Regulatory or safety requirement that makes it hard, 35] → [What was built, named in one clause, 30] → [The measured quantity and its worst case, 35] → [Verdict on suitability + what the number does *not* cover, 30].

**T2 — Dataset-scarcity null result (after Moore & Sawyer 2024).** [Why the capability matters industrially, 25] → [The blocking gap named as a resource, "lack of historical datasets", 30] → [The instrument built to create the resource, 35] → [What the models achieved **and** what could not be attempted, 45] → [Transfer condition for the released data, 25].

**T3 — Method adaptation with parity claim (after Noot 2024).** [Cost/rationale of the maintenance decision, 30] → [Statistical complication the literature ignores, "few articles", 30] → [Two adaptations, enumerated, 40] → [Benchmark + explicit "no loss" + secondary gain, 40] → [Where it matters in deployment, 20].

**T4 — Empirical practice study (after Faubel & Schmid 2024 / Hakanen 2024).** [Industrial importance of the practice, 25] → ["there is currently a lack of information/evidence on…", 30] → [design with n and sector: "multiple case study in three large companies", 30] → [named artifacts: RQs, factor count, framework, 40] → [what practitioners should change, 25].

**T5 — System + field demonstration (after Ren 2024).** [Benefit already established, 25] → [Why existing systems cannot host it, 35] → ["This paper proposes <name>, comprised of A, B, C", 45] → [Field setting + one reliability statement, 35] → [Deployment scope: who can adopt it, 25].

**Checklist before submitting any template:** headline number in sentence 4, not 5; gap sentence contains *lack / limited / few / none*; no adjective ("robust", "novel") without a measurement in the same sentence; last sentence is a consequence, not a summary.

---

## 4. Three credible framings of a negative or limiting result

1. **Null stated as a result, capability re-scoped.** Moore & Sawyer 2024: "No catastrophic failure resulted from the AWT, so it was not possible to set up a RUL or time to failure prediction model" — the null gets its own Results sentence, then what *was* achieved (RMSE 30.74 h, 98.52 % detection) and the transfer condition. Report the null before the reviewer asks.
2. **Parity as the finding, benefit on another axis.** Noot 2024: "no loss in the absence of censoring" while the contribution is robustness *under* censoring. An equality headline only works when metric, baselines, and dataset (C-MAPSS) are explicit.
3. **Bound the claim to the instrument, keep the number.** Beuster 2024 keeps SFRT = 150 ms and attaches the residual to the testbed ("opportunities for improvement", virtual PLC as future work), so the limit cannot be read as a hedge.

Anti-pattern absent from every accepted paper here: a Conclusion that introduces a limitation never mentioned in Results.

---

## 5. Rejection triggers visible in how these papers are framed

| Trigger | Signature in a bad draft | What the accepted papers do instead |
|---|---|---|
| Overclaiming | "outperforms state of the art" on one dataset, one seed | AssemAI: 3 named baselines, mean ± std over runs |
| Missing baselines | only "our model vs. no model" | Noot: DAST + RNN + published RUL results on C-MAPSS |
| Undefined metric | "98.52 % accurate", no denominator, no CI | Berglund: counts ("14 factors, five ML-specific") |
| Contribution inflation | 5 bullets where 2 are setup steps | 3 numbered items (AssemAI), 2 ("firstly/secondly", Noot), or none + RQs |
| No threats section in an empirical paper | single case → general claim | Faubel: 4 validity categories, each with a mitigation |
| Related work as bibliography | 40 citations, no grouping, no gap | Cella: 16 % of body, ends on the gap; Beuster: merged into Intro at 6 pp |
| Findings as figure captions | "see Fig. 5" | Moore: every figure restated as a number in text |
| Unbounded generality | "manufacturers should adopt X" | Hakanen: "in the studied cases" |

---

## 6. Recommended structure for our paper (observability thesis, empirical, no new algorithm)

Claim discipline: we contribute an *instrument plus evidence*, so no method name in the title, no "we propose a framework that improves…". The unit of contribution is a finding with an n.

| § | Content | col-in (8 pp) |
|---|---|---|
| Abstract | T4: stakes → observability evidence gap → design with n → 3 findings + checklist → what to instrument | 4.0 |
| I Introduction | silent degradation invisible to code-level telemetry → why monitoring literature misses it → 3 numbered RQs | 12 |
| II Background & Related Work | 2 paragraphs + **one comparison table** of prior empirical studies (venue, n, phenomenon, instrument) | 9 |
| III Study Design | site/model selection, observed signals/artifacts, instrument, coding, analysis | 22 |
| IV Threats to Validity | **before findings** (pattern: Faubel §III-E); 4 categories, one mitigation each | 5 |
| V Findings | RQ1, RQ2, RQ3 — each opens with the count, then the evidence | 30 |
| VI Discussion | what observability must cover that tooling does not; 5-item checklist | 9 |
| VII Limitations & Future Work | separate from threats: sample, time window, checklist generality | 4 |
| VIII Conclusion | 2 numbers max | 3.5 |
| References | 30–35, ≥ 8 from 2023+ | 10 |
| Figures/tables | 1 observability diagram, 1 evidence table per RQ, 1 checklist | 16 |

Two choices carry it: (a) threats before findings — a paper with no algorithm is attacked on inference, so answer first; (b) the related-work table buys ~5 col-in and shows coverage at a glance.

---

Skipped: no DSAA/ML4SE paper reached full text in budget, so the SE-for-ML evidence rests on ICST 2023 and SWQD 2024. The col-in calibration (520 w/column) comes from these PDFs; a wider-column template shifts the budget ~8 %.
