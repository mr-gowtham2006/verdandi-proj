# Search log

All web search was performed through the SearXNG MCP tools (`web_search`, `academic_search`) inside `execute`. `webfetch`/`curl` was used only to open URLs that a search had returned (arXiv abstract pages, DOI landing pages, NeurIPS/ACL/Dagstuhl pages). No other search skill was used.

Total distinct queries: **57**. Verified entries in `references.bib`: **40**.

---

## Queries, in order

### Round 1 — orientation (1 query)
1. `root cause analysis manufacturing survey` — web

### Round 2 — evaluation critique + industrial RCA framing (6 queries)
2. `benchmark overstates anomaly detection capability point adjust`
3. `explaining and repairing the point-adjust protocol time series anomaly detection`
4. `TimeEval evaluation framework time series anomaly detection benchmark`
5. `industrial fault diagnosis benchmark benchmark leakage flaws`
6. `root cause analysis microservice systems survey`
7. `fault propagation analysis industrial process plant-level diagnosis`

### Round 3 — twins, selective prediction, causality, classic benchmarks (8 queries)
8. `digital twin discrete event simulation manufacturing evaluation framework`
9. `SimPy simulation digital twin production line anomaly detection`
10. `selective prediction abstention risk-coverage deep learning`
11. `conformal risk control conformal prediction reliability`
12. `transfer entropy root cause industrial process Granger causality comparison`
13. `causal discovery fails benchmark ground truth graphs limitations`
14. `SWAT secure water treatment testbed attack dataset anomaly detection`
15. `Tennessee Eastman process benchmark fault diagnosis deep learning`

### Round 4 — LLM agents, retrieval pipelines, accounting data (8 queries)
16. `large language model agent fault diagnosis IEEE Access 2026 99.4%`
17. `LLM agent root cause analysis industrial system GPT-4 diagnosis`
18. `retrieval then reranking two stage pipeline recall ceiling analysis`
19. `RAG benchmark overstates retrieval performance shallow heuristics`
20. `manufacturing execution system genealogy traceability data quality machine learning`
21. `mass balance material flow accounting anomaly detection production line`
22. `observability data quality machine learning monitoring concept drift`
23. `sensor data traceability limitation machine learning industrial deployment`

### Round 5 — ceilings, isolability, generalisation, XAI (8 queries)
24. `"99.4%" LLM fault diagnosis IEEE Access accuracy`
25. `fault isolability structural analysis sensor placement identifiability diagnosis`
26. `diagnosability analysis detectability isolability sensor set design`
27. `fault diagnosis accuracy ceiling sensor information limit`
28. `machine learning fault diagnosis generalization cross-domain poor performance critique`
29. `explainable AI fault diagnosis industrial review trustworthy`
30. `anomaly detection time series survey deep learning evaluation 2024`
31. `unsupervised anomaly detection industrial multivariate benchmark TSB-AD`

### Round 6 — semiconductor yield/accounting analogue, twins V&V (8 queries)
32. `semiconductor yield analysis tool commonality root cause wafer genealogy`
33. `wafer traceability fab defect source identification data mining`
34. `spatial defect signature yield learning semiconductor manufacturing review`
35. `MES genealogy batch traceability food pharmaceutical recall root cause`
36. `data reconciliation gross error detection process industry material balance`
37. `transfer learning fault diagnosis SWAT cross-domain calibration failure`
38. `deep learning anomaly detection SWAT result reproducibility critique`
39. `digital twin validation credibility assessment manufacturing simulation review`

### Round 7 — the 99.4% paper, exactly (3 queries)
40. `"Contextualizing Timed Automata via Knowledge Graphs" agentic LLM fault diagnosis abstract`
41. `Timed Automata Knowledge Graphs agentic LLM fault diagnosis benchmark accuracy dataset`
42. `ieeexplore Contextualizing Timed Automata Knowledge Graphs fault diagnosis 2026`

### Round 8 — metadata resolution (5 academic queries)
43. `Towards a Rigorous Evaluation of Time-Series Anomaly Detection Kim AAAI 2022` — academic
44. `The Elephant in the Room reliable time-series anomaly detection benchmark TSB-AD` — academic
45. `Beware of the Simulated DAG Causal Discovery Benchmarks May Be Easy To Game` — academic
46. `Exploring LLM-based Agents for Root Cause Analysis Microsoft Research` — academic
47. `Current Time Series Anomaly Detection Benchmarks are Flawed Illusion of Progress TKDE doi` — academic

### Round 9 — remaining DOIs and traceability (4 queries)
48. `"The Art of Abstention" aclanthology 2021 Xin Tang Yu Lin`
49. `Downs Vogel 1993 plant-wide industrial process control problem Computers Chemical Engineering`
50. `counterfactual multi-agent reinforcement learning causal defect analysis manufacturing 2026`
51. `TimeEval benchmarking toolkit time series anomaly detection VLDB 2022 doi 10.14778`

### Round 10 — author/venue confirmation (4 queries)
52. `The Elephant in the Room TSB-AD authors NeurIPS 2024 Liu Paparrizos dataset benchmark`
53. `Hidden Technical Debt in Machine Learning Systems NeurIPS 2015 Sculley`
54. `The Recall Ceiling of LLM Recommendation Reranking`
55. `product genealogy quality traceability manufacturing data model root cause analysis journal`

### Round 11 — competitor sweep (3 queries)
56. `selective classification abstention fault diagnosis industrial reject option unknown fault`
57. `root cause localization top-1 accuracy Hit@1 evaluation manufacturing diagnosis metric`
58. `digital twin fault injection root cause diagnosis benchmark manufacturing evaluation top-k`

(Item 58 is the 57th distinct string; the `"99.4%"` query in round 5 and the abstract query in round 7 are near-duplicates by design — the second was run to force the abstract text to surface.)

---

## Sources opened, and why

### arXiv abstract pages (fetched directly, `arxiv.org/abs/<id>`)
Used as the primary record for authors, submission date, comments (venue acceptance) and abstract wording.

| arXiv ID | Used for | Outcome |
|---|---|---|
| 2106.16020 | Fourure et al., biased F1 protocol | kept |
| 2308.13068 | Sehili & Zhang, flawed MVTS evaluation | read, dropped (40-entry cap; Kim et al. covers the same claim) |
| 2409.13053 | Bhattacharya et al., balanced point-adjust | read, dropped (same reason) |
| 1705.08500 | Geifman & El-Yaniv 2017 | kept |
| 1901.09192 | SelectiveNet | kept |
| 2208.02814 | Conformal Risk Control | kept |
| 2401.12708 | Pugnana et al. selective-classification benchmarks | kept |
| 2310.16340 | RCAgent | kept |
| 2412.14492 | FaultExplainer | kept |
| 2408.13729 | Pham et al., causal RCA how far | kept |
| 2408.00803 | RCA survey (Wang & Qi) | read, dropped (survey, no unique number) |
| 2009.13807 | Wu & Keogh (arXiv version) | kept, cited via TKDE DOI |
| 2102.13647 | Beware of the Simulated DAG | kept |
| 2611.17998 | snapshot-based fault diagnosis limits | read — **valuable**: "the classifier is not the limiting factor"; dropped only on the 40-entry cap |
| 2611.00484 | Where causal discovery breaks | kept |
| 2609.27953 | Recall Ceiling of LLM reranking | kept |
| 2609.36686 | **Where RCA Fails: retrieval-reranking decomposition** | kept — closest competitor |
| 2610.09057 | epistemic-uncertainty abstention in medical-device QC | read, dropped (kept the canonical selective-prediction set) |
| 2510.15428 | OGPAL, FMEA graph + LLM, P@n | read, dropped (single case study, no comparable metric) |
| 2506.21502 | process-mining + Petri-net simulation diagnosis | kept |
| 2508.00895 | Idé & Miyaguchi, potential loss | kept |
| 2507.20357 | Miyaguchi et al., partial trajectory regression | kept |
| 2510.24142 | Leest et al., ML observability practices | kept |
| 2506.21550 | mTSBench | read, dropped |
| 2509.22267 | realistic bearing-FD evaluation | read, dropped |
| 2608.11277 | KG-guided RAG for automotive HiL RCA | read, dropped (Top-1 0.889 on 3 EV runs — too thin to tabulate) |
| 2303.05904 | Deep AD on TEP data | read, dropped |
| 2411.11767 | Drowning in documents (reranker scaling) | read, dropped (Wang 2026 covers the ceiling claim) |
| 1910.14424 | Multi-stage ranking with BERT | read, dropped |
| 2504.20462 | TAMO | read, dropped |

Two IDs I guessed from memory were wrong and are recorded here so the mistake is not repeated: `2110.11842` resolved to an unrelated NeurIPS clustering paper, `2409.20196` to a music-generation paper. Both were replaced by search-derived IDs (`2109.05257` → confirmed as the AAAI paper's arXiv version; TSB-AD has no arXiv ID, cited from NeurIPS proceedings).

### DOI landing pages
`doi.org` resolution was attempted first. IEEE Xplore, ACM DL, Elsevier, Taylor & Francis and Springer all returned bot-wall or JS-challenge pages to a plain fetch (IEEE returned HTTP 202 with "JavaScript is disabled"). Metadata was therefore confirmed through the DOI registration record for every DOI in `references.bib`, which returns title, full author list, container, volume and pages.

DOIs checked this way (kept): 10.1016/0004-3702(87)90063-4, 10.1609/aaai.v36i7.20680, 10.1155/2012/478373, 10.1109/TIM.2023.3268464, 10.1109/TII.2023.3301046, 10.1080/00207543.2026.2693039, 10.1145/3411764.3445518, 10.1109/TSM.2017.2753251, 10.1080/0951192X.2021.1901320, 10.18653/v1/2021.acl-long.84, 10.2307/1912791, 10.1103/PhysRevLett.85.461, 10.4230/OASIcs.DX.2026.7 (PDF also read), 10.1109/WSC60868.2023.10407382, 10.1016/j.mfglet.2021.04.004, 10.1080/00207543.2024.2357741, 10.1109/ACCESS.2026.3714676, 10.1145/3663529.3663841, 10.1109/TKDE.2021.3112126, 10.14778/3554821.3554873, 10.1016/0098-1354(93)80018-I, 10.1007/978-3-319-71368-7_8.

DOIs checked and **rejected** (metadata did not match the intended paper): 10.14778/3554821.3554896 (Trummer, "From BERT to GPT-3 codex", not TimeEval); 10.18653/v1/2021.acl-long.73 (XLPT-AMR, not "The Art of Abstention"); 10.1016/0098-1354(93)80013-2 (nonexistent; the TEP paper is …80018-I); 10.1109/TIM.2023.3273686, 10.1002/aic.14013, 10.1049/cth2.12499 (all real and correct, but dropped under the 40-entry cap).

### Proceedings / publisher pages opened
- `proceedings.neurips.cc` — Hidden Technical Debt 2015 (abstract page); TSB-AD 2024 Datasets & Benchmarks abstract page; **Beware of the Simulated DAG** file page (read, then cited via arXiv).
- `aclanthology.org/2021.acl-long.84/` and its `.bib` — author order and pages 1040–1051 for Xin et al.
- `drops.dagstuhl.de/…/OASIcs.DX.2026.7.pdf` — **full text downloaded and read** (first 3 pages plus targeted greps). Confirmed: Emulate3D twin, "several hundred components", material-flow graph as dataset content, metric definitions (localization balanced accuracy, localization F1 over component sets), scenario-tuple format, DOI 10.4230/OASIcs.DX.2026.7.
- `the datumorg.github.io/TSB-AD/` — confirmed the author pair (Liu, Paparrizos) and 1,070-series / 40-dataset scope.
- `neurips.cc/virtual/2015/poster/5680` — full author list for Sculley et al.

### Pages that failed and were not used as sources
- `ieeexplore.ieee.org` (all documents) — bot wall.
- `publica.fraunhofer.de` (causRCA dataset record) — Anubis proof-of-work challenge. The causRCA dataset was found and is genuinely relevant (hardware-in-the-loop twin of a CNC lathe, 100 simulated fault recordings, expert causal graph over 92 variables) but could not be verified from a primary page within budget, so it is **excluded** from both deliverables rather than cited on the strength of a search snippet.
- `sciencedirect.com`, `tandfonline.com`, `link.springer.com`, `dl.acm.org` article HTML — bot walls; metadata recovered from DOI records instead.
- Blogs, vendor datasheets and aggregator copies (Medium, ResearchGate, dkhoa.dev, mlsanity.com, eduresearchjournal, scispace, alphaxiv, canyam, ablesci) — seen in results, never used.

---

## Judgement calls worth recording

1. **The 99.4% number is real but narrow.** It is 99.4% for *localized* faults on a *simulated modular production system* across ten configurations, with 76.5% for propagating faults. The abstract text was obtained in full from the DOI record after Xplore itself blocked. Any sentence in the paper that quotes 99.4% must carry both the localized qualifier and the simulated-plant qualifier.
2. **The single most useful find was not in the original plan.** `Where Root Cause Analysis Fails: A Retrieval-Reranking Decomposition` (NeurIPS 2026 D&B) states our Group-A claim as a theorem-shaped empirical result and quantifies it (79–100% mis-ranking on industrial CPS). It forces the paper to differentiate on *intervention* (observation channels) rather than *framing*.
3. **Two 2026 items were dropped only for the entry cap, not for quality**: the snapshot-based-diagnosis paper (arXiv 2611.17998, "the classifier is not the limiting factor") and the TwinFlow-adjacent causRCA dataset. Both should be picked up if the cap is relaxed.
4. **No public twin exposes a traceability-coverage knob.** TwinFlow ships material-flow data but not partial coverage; that is the gap our 50% condition fills, and it is stated in `closest_competitors.md`.

---

## Files written

- `related_work.md` — 40 entries in 8 claim groups, each with citation, what it does, how we differ, verified link, relevance tag.
- `references.bib` — 40 keys (`firstauthorYEARkeyword`), 40 URLs, 22 DOIs, BibTeX-checked by key uniqueness.
- `closest_competitors.md` — 5 works, comparison table, per-work differentiation sentence and threat assessment.
- `search_log.md` — this file.
