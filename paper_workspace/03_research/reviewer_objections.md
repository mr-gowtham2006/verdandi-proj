# Reviewer Objections Dossier — Verdandi (simulation-twin detection + diagnosis)

Scope: the version reporting sensor-only top-1 **0.4595**, two families at **AUC 0.558 / 0.446**, three station-accounting channels lifting pooled top-1 to **0.5607 @ 50 % traceability** and **0.6952 @ 100 %**, binary presence ≡ exact counts, causal features adding **zero**, gate **0.611 coverage @ risk 0.298**, delay family **0.433**, SWAT transfer **recall 35/35 but F1 0.113 vs 0.725**.

Length: ~1,370 words of prose plus the mandated 20-row objection table (~950 words) — the table is the bulk of the length.

Section labels used below: §I Intro, §II Related Work, §III Twin, §IV Method, §V Results (V-A detection, V-B diagnosis/channels, V-C gate, V-D transfer), §VI Discussion, §VII Limitations.

---

## 1. What the venues actually score

| Venue family | Scored criteria (verbatim/near) | Consequence for us |
|---|---|---|
| ICSE (SE, empirical) [1] | **Soundness, significance, novelty, verifiability & transparency, presentation**; scores are 4/3/2/1 "identify the champion" | Verifiability is our strength (seeded, hashed, replay digests). Novelty is our weakest axis and must be re-aimed. |
| NeurIPS / ML [2][3] | Originality, **Quality** ("are the authors honest about strengths *and* weaknesses"), Clarity (reproducibility from text), **Significance**, plus a mandatory **Limitations** question and checklist | Our negative results are an asset *if* framed as findings, not apologies. The checklist question "did you discuss limitations" is already answered. |
| PHM Society [4] | Content, significance, **technical validity**, innovation, writing style, accuracy, clarity, simplicity, readability; technical papers must be "sufficient for others to replicate" | Explicit criterion "technical validity" punishes simulator-only validation less than ML venues do — this is our best-fit venue. |
| IEEE IES / TII [5] | Novelty established "by a critical evaluation of the most recent articles"; results "properly validated by analytical/**simulations**/prototyping"; industrial applicability ("TII does not accept informatics papers per se") | Simulation-only validation is *permitted* here, but industrial relevance is mandatory — the twin must be argued as a deployment-relevant testbed, not a toy. |
| DMLR / benchmark tracks [6] | Sound construction, appropriate evaluation design, documented intended use | If we pivot to "benchmark" framing, these are the exact questions we must pre-answer. |

Dataset-paper guidance names our trap exactly: a benchmark must state **which evaluative claims it supports and under what assumptions** [6]. The station-accounting channels are an assumption until bounded.

---

## 2. Documented rejection reasons (so we aim at the real ones)

A 2026 community survey of empirical-SE reviewers ranks the causes [7]: **insufficient methodological rigour / internal validity (101 mentions)**, then **unclear contribution or motivation (76)**, **insufficient novelty or positioning (67)**, construct validity (45), insufficient evaluation of a design contribution (38), improper statistics (37), replicability (27), external validity (21). EMSE desk-reject taxonomy adds "too little empirical basis", "too little analysis/insight", "not situated in related work" [8]. Tichy's guidance for empirical reviewers: threats to validity are acceptable **only if named and reflected in the conclusions** [9].

Three domain-specific killers apply directly:

- **Single-dataset validation.** CWRU is criticised because "the same physical bearings exist in both training and testing sets" with only ~12–105 distinct signals [11], inflating published DL results [12]. C-MAPSS has the same problem plus incomparable reported results [13].
- **Simulator-only validation does not transfer.** An NSF-funded study trained on simulated building data and tested on real: it "is not generalized to be applied for real building data", with 11 of 16 faults below 0.5 accuracy/sensitivity [14]; a RESS paper found synthetic-trained models "as good as making a naive guess" for the real system [15].
- **Strawman baselines** are a leading "this will not reproduce" signal [10], and SOTA phrasing contradicted by the paper's own table is the commonest machine-review objection pattern [21].

So objections 1, 2, 8 and 11 are the ones that decide the outcome; the rest are recoverable.

---

## 3. Twenty anticipated objections

| # | Sev | Reviewer's likely wording | Evidence we have | Strategy | Where |
|---|---|---|---|---|---|
| 1 | **fatal (if unreframed)** | "Every number comes from the authors' own simulator. This is a demo, not evidence about factories." | 26-machine twin, 9,600 episodes, T=300, seeded, deterministic replay digests + SHA-256 [§III]; SWAT external probe [§V-D]; explicit no-real-data statement [§VII] | **Reframe**: claim is not "works on factories" but "a controlled testbed that separates detection from attribution, plus the first evidence that accounting channels dominate sensor-only attribution." Retitle away from "framework". | Abstract, §I contributions, §VII item 5 |
| 2 | **major→fatal** | "Your 0.46→0.70 lift is oracle information. Buffer/WIP state tells you *which station*, so this is label leakage dressed as traceability." | 0.4595 → 0.5607 (50 %) → 0.6952 (100 %); presence ≡ counts | **Concede the name.** Report as an *upper bound under oracle channel availability*; add a traceability-degradation curve + **shuffled-station control** to prove the lift is channel information, not identity leak. | §V-B, new Fig., §VI |
| 3 | major | "Binary presence equals exact counts. So your three channels collapse to one bit — why report three?" | identical scores for presence vs counts | **Reframe as a finding**: channel information saturates at presence; counts add nothing. Report single-channel ablation, drop the redundant two from the headline. | §V-B |
| 4 | major | "Risk 0.298 against a 0.30 target is not a pass. What is the confidence interval? You have selected the operating point on the same data." | 0.611 coverage @ 0.298 | **Fix**: bootstrap CI, report **AUGRC** instead of a single working point [16], hold out machines for threshold selection. | §V-C |
| 5 | major | "0.4595 top-1 over 26 candidates — what does a trivial baseline get? Nearest-to-alarm? Most-frequent-origin?" | none reported | **Fix (cheap, mandatory)**: random (0.038), most-frequent origin, topology-distance-to-anchor, and alarm-machine-identity baselines. Without these the number is uninterpretable. | §V-B table |
| 6 | major | "AUC 0.558 and 0.446 are not 'unlearnable', they are your features being wrong — and 0.446 is below chance, which means a label bug." | per-family AUCs, delay family 0.433 | **Concede partly**: rename to "not separable from the recorded channel set"; add duplicate-input disagreement test as a Bayes-error proxy; probe the <0.5 AUC explicitly as an anomaly rather than hiding it. | §V-B, §VI |
| 7 | major | "Causal features added zero. So the causal/topology story is decoration." | ablation = 0 | **Concede + relocate**: topology earns its keep in **candidate generation (retrieval)**, not ranking. Say that in one sentence and stop claiming causality. | §V-B, §VI ¶1 |
| 8 | major | "SWAT F1 0.113 versus a 0.725 baseline is a 6× loss. Why is this in the paper?" | recall 35/35, F1 0.113 vs 0.725 | **Reframe**: the binary fault/no-fault boundary transfers perfectly; class discrimination does not. Report threshold-matched and per-class; present as a warning about simulator-only F1s. | §V-D |
| 9 | major | "One seed, one simulator configuration, no variance. Effect sizes here are inside noise." | seed-pinned rerun only for stage-2 | **Fix**: ≥5 seeds + 95 % CI; note the 2–2.5 % seed spread documented for model comparisons [17]. | §V, §VII |
| 10 | major | "Methodologically this is GBM + BFS + LambdaRank. Where is the novelty?" | positioning table; negative results; channel-result | **Reframe**: contribution is measurement + falsification, not architecture. Three crisp claims in §I; delete "framework" language. | §I, §II-D |
| 11 | major | "No statistical baselines: PCA contribution plots, Granger causality, plain per-station thresholds." | none | **Fix**: one reconstruction-based contribution baseline [Alcala/Qin]; concede the rest as future work. | §II-B, §V-B |
| 12 | major | "Window-F1 is not a deployment metric. Give me alarms per machine-hour and time-to-detect." | episode-hit, clean-fire | **Fix**: add TTD distribution and false alarms per machine-hour at the locked point. | §V-A |
| 13 | minor | "You tune thresholds per family and then quote the tuned number." | 0.846 tuned vs 0.807 global (gap 0.039) | **Concede**, already disclosed; lead every table with the global threshold and put tuned in a footnote. | §V-A |
| 14 | minor | "128-tick windows with 300-tick episodes overlap heavily; GroupKFold by episode is necessary but not sufficient." | GroupKFold, fold-fitted normalisation | **Fix**: report a purged/embargoed split as a sensitivity check. | §IV-D |
| 15 | minor | "Delay at 0.433 is the only genuinely hard family and you hand-wave it." | delay family result | **Expand**: delay faults have no local signature — diagnosis needs propagation-time evidence. Turn into the paper's motivating example. | §V-B, §VI |
| 16 | minor | "26 machines here, 32 in your docs. Which is it?" | historical docs conflict | **Fix**: one normative topology + schema version in the artifact. | §III, §VII item 6 |
| 17 | minor | "The artifact says the gate is closed at zero coverage; you report 0.611. Contradiction?" | two artifacts, different score spaces | **Clarify**: fit space vs served space, frozen model, disjoint groups. | §V-C |
| 18 | minor | "No citable artifact; the repo has no tests for the ML path." | replay digests, unit/browser tests | **Fix**: Zenodo DOI + ACM badge-style artifact appendix [18]. | §III-B, supplement |
| 19 | minor | "Hedging everywhere — 'may', 'suggests'. What do you actually claim?" | heavy qualification | **Fix**: keep honesty, but state 3 falsifiable claims verbatim in §I. | §I, §VIII |
| 20 | minor | "'Digital twin' is a misnomer without a bidirectional physical link." | literature agrees: "a DT is more than simulation" [19] | **Concede**: rename to "simulation-based experimental twin / benchmark environment". One sentence, no argument. | Title, §II-A |

---

## 4. The five hardest questions, with honest answers

**Q1. "What is the falsifiable claim?"**
That station-accounting channels, not sensor waveforms, carry the diagnosis signal, and that the channel lift is monotone in traceability. If the lift vanished under a shuffled-station control, the claim dies. Say that out loud — it is the strongest sentence available to us.

**Q2. "Why is 0.6952 not leakage?"**
At 100 % traceability it *is* near-oracle, which is why we headline 0.5607 at 50 %. What is unshown is that the lift tracks *channel availability* rather than *station identity*; the permutation control is the missing evidence, and it should be run before submission, not promised in rebuttal.

**Q3. "What does 0.4595 buy over 'look at the machine that alarmed'?"**
Probably nothing at sensor-only. Nearest-to-alarm is likely a strong baseline we do not have. Most exposed number in the paper; the fix is a baseline table, not rhetoric.

**Q4. "SWAT: you lose 6× on F1. Why is that a result?"**
Because the components separate cleanly: 35/35 recall means the fault/no-fault boundary transfers, F1 0.113 means class discrimination does not. That is a real caution about simulator-only F1 claims, and more useful than another inflated in-domain number [14][15].

**Q5. "AUC 0.446 is below chance. Did you check your labels?"**
We cannot fully explain it. Below-chance AUC usually means label/feature mismatch, or a signature living in an excluded channel. Report it rather than tune it away; if unresolvable, name it as an anomaly in §VI — reviewers forgive a named anomaly, not a buried one [9].

---

## 5. Rebuttal templates

**(a) Concede + clarify (oracle channels).** We agree that station-accounting channels are not free information, and we should have labelled them as such. They are not sensor observations available at inference time; they are an upper bound on what becomes available as traceability improves, which is why the paper headlines 0.5607 at 50 % traceability rather than 0.6952 at 100 %. R2's reading — that the gap measures traceability, not method quality — is the reading we intend. We have renamed the quantity "oracle-channel upper bound", added the traceability curve as Fig. 4, and removed the 100 % point from the abstract.

**(b) Correcting a misreading (novelty / "just a GBM").** We should have been clearer that the classifier is deliberately unremarkable. The contribution is not the model; it is the demonstration that detection is solved in this environment while attribution is not, and that the residual is a *channel-information* problem rather than a model-capacity problem. Three ablations support this: causal features add zero, exact counts add nothing over binary presence, and two families are not separable from the recorded channels at all. We have rewritten §I to state these three claims and dropped the word "framework" from the title.

**(c) Add evidence (gate + baselines).** The gate result was reported as a single working point, which invites exactly the objection raised. We now report a risk–coverage curve with bootstrap CIs over 1,000 resamples and AUGRC alongside the 0.611 @ 0.298 operating point. On the same battery we add four baselines — random, most-frequent origin, nearest-to-alarm, and topology-distance-to-anchor — and report the sensor-only system against them, since without them 0.4595 is not interpretable. Where we still lose to a baseline, we say so.

---

## 6. Pre-mortem

**Most likely single reason for rejection:** a reviewer concludes that the headline diagnosis improvement is an artifact of oracle traceability inside a self-authored simulator, so the paper reports the behaviour of its own benchmark rather than anything about factories — and the SWAT result (F1 0.113 vs 0.725) is cited as proof that the pipeline does not travel. This is one objection, not five: it combines "no real data" [14][15] with "leakage" and it is fatal because no amount of rewriting fixes it.

**The one experiment that prevents it:** a **traceability-degradation sweep with a matched permutation control** — drop station-accounting channels at 0/25/50/75/100 % availability using a stated, mechanism-based dropout rule, and run an otherwise identical arm in which station identities are permuted but presence patterns are preserved. If top-1 rises monotonically with traceability *and* collapses under permutation, the lift is channel information and the paper becomes a measurement contribution (objection 1 → contribution, objection 2 → answered, objection 3 → explained). If it does not, the paper should be withdrawn and re-scoped rather than submitted. Everything else in §3 is recoverable in revision; this one is not.

---

## Sources

1. ICSE 2022 Review Process and Guidelines — https://conf.researchr.org/getImage/icse-2022/orig/ICSE+2022+Review+Process+and+Guidelines-2.pdf
2. NeurIPS 2024 Reviewer Guidelines — https://neurips.cc/Conferences/2024/ReviewerGuidelines
3. NeurIPS Paper Checklist — https://neurips.cc/public/guides/PaperChecklist
4. PHM 2026 Submission Instructions & assessment criteria — https://phm2026.phmsociety.org/submission-instructions/
5. IEEE IES Periodicals Editorial Policy, §7.2 Review Criteria — https://www.ieee-ies.org/images/files/publications/guidelines/IES_Periodicals_Policy_Guidelines.pdf
6. Data-centric ML Research (DMLR) Reviewer Guidelines — https://data.mlr.press/reviewer-guidelines.html
7. The State of Peer Review in Empirical Software Engineering (ACM SIGSOFT SEN-ESE) — https://dl.acm.org/doi/pdf/10.1145/3820786.3820789
8. R. Feldt, *Publishing in the EMSE Journal* (desk-reject taxonomy) — http://smidig.org/wp-content/uploads/2021/05/feldt_20210506_NTNU_webinar_publishing_in_EMSE_journal.pdf
9. W. Tichy, *Hints for Reviewing Empirical Work in Software Engineering* — https://selab.netlab.uky.edu/homepage/papers/tichy-overview.pdf
10. Nine ways a paper tells you it won't reproduce — https://www.researchinformation.info/analysis-opinion/nine-ways-a-paper-tells-you-it-wont-reproduce-before-anyone-tries/
11. Hendriks et al., *Towards better benchmarking using the CWRU bearing fault dataset*, MSSP 169 (2022) — https://ui.adsabs.harvard.edu/abs/2022MSSP..16908732H/abstract
12. Matania et al., *SLR of deep learning for vibration-based fault diagnosis: limitations and challenges* — https://community.jmp.com/kvoqx44227/attachments/kvoqx44227/discussions/103945/7/Matania%20et%20al%20Lit%20Review%202024.pdf
13. Saxena et al., *Performance Benchmarking and Analysis of Prognostic Methods for CMAPSS*, IJPHM (2014) — https://papers.phmsociety.org/index.php/ijphm/article/view/2236
14. *Real vs. simulated: can simulated datasets build fault detection for energy efficiency?* (NSF PAR) — https://par.nsf.gov/servlets/purl/10377234
15. *Uncertainty-aware deep learning for monitoring and fault diagnosis from synthetic data*, RESS (2024) — https://doi.org/10.1016/j.ress.2024.110386
16. *Overcoming Common Flaws in the Evaluation of Selective Classification Systems* (AUGRC), NeurIPS 2024 — https://proceedings.nips.cc/paper_files/paper/2024/hash/047c84ec50bd8ea29349b996fc64af4b-Abstract-Conference.html
17. *On Reporting Robust and Trustworthy Conclusions from Model Comparison Studies* — https://dl.acm.org/doi/fullHtml/10.1145/3589806.3600044
18. ACM Artifact Review and Badging — https://www.acm.org/publications/policies/artifact-review-and-badging-current/
19. *Foundational Research Gaps and Future Directions for Digital Twins*, National Academies — https://www.ncbi.nlm.nih.gov/sites/books/NBK605499/
20. Kang et al., *A Dataset of Peer Reviews (PeerRead)*, NAACL 2018 — https://aclanthology.org/N18-1149/
21. Pith machine-review objection corpus (SOTA-claim vs own-table example) — https://pith.science/paper/2509.07159
22. How to write a NeurIPS/ICML rebuttal that changes scores — https://researchcraft.dev/guides/how-to-write-a-neurips-icml-rebuttal
23. Journal of Manufacturing Systems, Guide for Authors (diagnosis/prognosis declared out of scope) — https://www.sciencedirect.com/journal/journal-of-manufacturing-systems/publish/guide-for-authors
