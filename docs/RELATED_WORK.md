# RELATED WORK — citations and what each one supports

Purpose: the paper's related-work section and every comparison claim.
Grouped by the claim it backs, not alphabetically.

**Provenance warning:** these were gathered by search and read at
**abstract level only** unless noted. Verify numbers against the full text
before quoting any specific figure. URLs are as returned by the search
tool; re-resolve before submission.

---

## A. Diagnosis failure decomposes into retrieval vs reranking

| Ref | Claim it supports | Key abstract detail |
|---|---|---|
| *Where Root Cause Analysis Fails: A Retrieval–Reranking Decomposition* (2026) — arXiv **2609.36686** | top@k conflates two failure modes; the decomposition is the contribution | statistical baseline mis-ranks the true cause **79–100%** on industrial CPS; graph methods never clearly beat it; microservice retrieval is "nearly solved (98–100%)" |
| *Does Graph Structure Earn Its Place in Microservice RCA?* (2026) — arXiv **2609.27069** | graph structure often adds nothing | in-distribution Avg@5 0.488, AC@5 0.997 from a predictor that cannot see the incident; the best learned arm's margin is 0.379, not 0.730 |
| *What a Pooled Leaderboard Does Not Say* (2026) — arXiv **2606.29159** | pooled scores hide which system they hold on and how they were produced | audit of 3 benchmark families, 16 methods, 11 subsystems |

**Our use:** our candidate set is dense (all 26 machines), so the
decomposition had to be applied to the *possibility layer* to be
meaningful. That caveat is itself a contribution — see
`docs/DECOMPOSITION_RESULTS.md`.

---

## B. Benchmarks overstate diagnosis capability

| Ref | Claim | Detail |
|---|---|---|
| *Rethinking the Evaluation of Microservice RCA with a Fault Propagation-Aware Benchmark* — ACM PACMSE, doi **10.1145/3797100** (arXiv 2510.04711) | public benchmarks are too simple; results inflate | 11 SOTA models on a harder benchmark: mean top@1 **0.21**, best **0.37**; simple rule-based methods match SOTA on the easy ones |
| *RCAEval* — ACM Web 2025, doi **10.1145/3701716.3715290** | reproducible RCA benchmark with 15 baselines | coarse- and fine-grained evaluation |

**Our use:** our 0.5607 realistic / 0.6952 perfect sits above their
0.21/0.37 on a comparable task — the strongest external anchor we have.
Also supports our severity finding: benchmark composition drives headline
numbers.

---

## C. Hierarchy: levels help interpretation, not necessarily accuracy

| Ref | Claim | Detail |
|---|---|---|
| *A Comparison of Flat and Hierarchical Structures in Aircraft Engine Fault Classification* — GT2024-129597 | hierarchical structure alone gives no overall advantage | same features/data, only structure differs; "does not have advantages against the flat classification algorithm" |
| *HD-IDA: a hierarchical and decoupled intelligent diagnostic architecture* — doi **10.1088/1361-6501/ae5406** | naive cascades propagate localization error; decoupling is the fix | explicitly contrasts with cascade classifiers |
| *Hierarchical Deep RNN for Fault Detection and Diagnosis* — arXiv **2012.03861** | incipient faults grouped with normal at level 1 get misclassified downstream | directly predicts our incipient-rung collapse |
| *Hierarchical monitoring of industrial processes: detection, fault grade, diagnosis* — AIChE J 2017, doi **10.1002/aic.15662** | levels as graded response (harmless/mild/severe), different method per level | supported a *taxonomy* reading over a *gate cascade* |
| *Hierarchical Deep LSTM for FDD for a Chemical Process* — doi **10.3390/pr10122557** | splits faults into easy/hard groups with different treatment | supports severity conditioning |
| *Hierarchical Modeling for Low-Resolution and Ambiguous Thermal Fault Classification* — E3S 2026 | anomaly → family routing → subtype, method per level | worked example of the pattern |

**Our use:** we adopted the hierarchy as *reporting/conditioning*, not as
a gating cascade, on this evidence — and it paid off: severity split is
caricature 0.631 vs incipient 0.288.

---

## D. Selective prediction and risk control

| Ref | Claim | Detail |
|---|---|---|
| *Selective Conformal Risk Control* (SCRC) — arXiv **2512.12844** | distribution-free risk guarantee on the accepted subset | two-stage: select confident, then conformal risk control |
| *SelectiveNet* — PMLR v97 **geifman19a** | canonical coverage/risk definitions | coverage = P(not rejected); risk = error on accepted |
| *Agnostic Selective Classification* — NeurIPS 2011 | abstention can preserve best-in-class performance | theoretical framing |
| *What Does It Take to Build a Performant Selective Classifier?* — NeurIPS 2025 | the selective-classification gap, finite-sample decomposition | formalises why gates underperform |
| *Fixed-Sequence Confidence-Interval Calibration for Finite-Sample Selective Risk Control* — doi **10.3390/stats9050109** | sequential threshold certification | describes the certification our margin gate lacks |

**Our use:** our teacher-share margin gate (0.611 coverage @ risk 0.298)
is empirical, not guaranteed. SCRC is the principled upgrade and should be
cited as future work — or implemented before submission.

---

## E. Abstention as accountability (closest prior architecture)

| Ref | Claim | Detail |
|---|---|---|
| *Verifiable abstention makes AI leak diagnosis accountable in urban water distribution networks* — arXiv **2608.18836** | abstention as a *contract* with a defined condition, evaluated across the whole risk-coverage curve | "the contract dominates a plain existence-threshold baseline across the whole risk-coverage curve" |
| *Epistemic Uncertainty-Aware Defect Detection for Quality Control in Medical Device Manufacturing* — arXiv **2610.09057** | abstention buys large error reductions | 10% abstention → **48%** error reduction; ~70% coverage → near-perfect accuracy on retained |

**Our use:** the water-leak paper is the closest architectural sibling.
Their contract framing is what our closed gate lacked.

---

## F. Causal discovery for root cause (the lever we tested and it failed)

| Ref | Claim | Detail |
|---|---|---|
| *Lag-Specific Transfer Entropy for Root Cause Diagnosis and Delay Estimation in Industrial Sensor Networks* — Sensors 25(13):3980, doi **10.3390/s25133980** | lag-specific TE identifies the first-deviating instrument | historical sensor logs |
| *Hidden-State Process Profiling for Disturbance Diagnosis in Semiconductor Manufacturing* — FSP | causal graph + counterfactual reconstruction localises root cause | MRR **0.842** on 2,240 engineer-confirmed segments |
| *Root-KGD* — arXiv **2406.13664** | knowledge-graph + industrial data RCA | TEP benchmark |
| *Root cause diagnosis of industrial process faults using LSTM-GAT based on GVAR* — doi **10.1016/j.ast.2025.111434** | causal graph from normal operation | unsupervised |
| *Graph autoencoder with causal relationship inference* — Adv. Eng. Informatics, doi **10.1016/j.aei.2026.104408** | dual-view decoder | 4 benchmark processes |

**Our use — important:** we implemented transfer-entropy-style lagged
features from raw signal and they added **exactly zero** (0.4579 →
0.4579). This must be reported honestly: either our implementation is
weaker than theirs, or the observable regime here differs. Do not claim
causal discovery "doesn't work" — claim *our onset- and signal-derived
causal features did not help on this battery*, and cite these as the
stronger implementations that remain untested at full strength.

---

## G. LLM as explainer (the phrasing-only decision)

| Ref | Claim | Detail |
|---|---|---|
| *VERITYGATE: A Four-Gate Schema-Level Faithfulness Framework* — ACL 2026 **groundlm-1.5** | fluent explanations frequently fail to follow structured evidence | at r=0: **80.3%** (GPT-4o-mini) and 47.9% (Sonnet) of claims fail schema checks; one repair pass lifts 19.7% → 28.0% |
| *Precise Information Control in Long-Form Generation* — arXiv **2506.06589** | SOTA models hallucinate against user-provided input in **>70%** of generations | PIC-Bench |
| *Walk the Talk? Measuring the Faithfulness of LLM Explanations* — arXiv **2504.14150** | rigorous definition + estimation of explanation faithfulness | concept-perturbation method |
| *Chain of Physics* — arXiv **2611.14263** | grounded LLM diagnosis beats raw prompting | Claude Opus 4.7: direct 51.98, RAG 50.61, CoP **68.80** |
| Gemini API structured outputs — blog.google (2025) | `responseSchema` yields structurally valid JSON | JSON Schema + implicit property ordering |

**Our use:** justifies template-only cards plus a verifier, and justifies
phrasing-only if an LLM is ever added. VERITYGATE's gate taxonomy
(evidence IDs, entities, numbers, claim types) is the design to copy.

---

## H. What strong LLM-agent diagnosis achieves (the bar we are measured against)

| Ref | Claim | Detail |
|---|---|---|
| *Contextualizing Timed Automata via Knowledge Graphs for Agentic LLM-Based Fault Diagnosis* — IEEE Access 2026, doi **10.1109/access.2026.3714676** | 99.5% state descriptions, **99.4%** correct root cause on a simulated modular production system | no task-specific training, no fault-signature library |
| *Chain of Physics* — arXiv **2611.14263** | CoP 68.8 on its benchmark | see G |
| *Fault Cause Identification through Ontology-Guided FMEA Graph Learning with LLMs* — arXiv **2510.15428** | RAG 0.450, RGCN 0.559, OGPAL 0.705/0.657 | manufacturing scenario averages |

**Our use:** these are the numbers a reviewer will put beside ours. The
99.4% result is on a simulated modular production system — comparable in
spirit. Either argue their benchmark is easier (verify it) or position our
contribution as methodology, not SOTA-chasing.

---

## I. Tennessee Eastman lineage (for context)

| Ref | Detail |
|---|---|
| *Diagnosis of multiple and unknown faults using the causal map and multivariate statistics* (MIT Braatz group) | TEP; overall misclassification 0.26, dropping to 0.096 excluding unobservable faults 3/9/15 |
| *Cognitive fault diagnosis in TEP using learning in the model space* (CCE'14) | 20 preprogrammed faults, 15 known / 5 unknown |
| *Root-cause Analysis for Time-series Anomalies via Spatiotemporal Graphical Modeling* — arXiv **1805.12296** | node inference rankings on TEP |

**Caution:** TEP results classify *which known fault*, not which machine
caused it. Not comparable to our task. Say so if cited.

---

## Citation hygiene checklist before submission

- [ ] Every number in this file re-verified against full text
- [ ] Every URL re-resolved (search results decay)
- [ ] Publication venue/year confirmed from the publisher page, not the snippet
- [ ] Our claims mapped to exactly one citation each in `docs/PAPER_OUTLINE.md`
- [ ] No citation used to support a claim its abstract does not support
