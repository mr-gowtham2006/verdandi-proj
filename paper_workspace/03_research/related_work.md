# Related Work — verified bibliography

Paper: *Observability, not model capacity, was the ceiling* — a 26-machine discrete-event factory twin (SimPy, T=300, 7 fault families) in which a frozen detector is solved (retrieval 0.800, clean-fire 0.032) but culprit ranking is not; three per-station accounting channels lift pooled top-1 from 0.4595 (sensors only) to 0.5607 (50% traceable) and 0.6952 (perfect traceability).

40 entries, grouped by the claim each one supports. Every entry was opened at the URL listed in **Verified** and, where a DOI exists, its metadata was cross-checked against the DOI registration record (Crossref). Nothing here is cited from a secondary listing alone.

Relevance tags: **core** (the paper must engage with it), **supporting** (supplies evidence for a sub-claim), **contrast** (a result we argue against or must be distinguished from).

---

## Group A — Diagnosis decomposes into retrieval and reranking; top-k benchmarks hide which stage failed

### A1. de Kleer & Williams (1987) — the generate-and-test shape of diagnosis
**Citation.** Johan de Kleer and Brian C. Williams. "Diagnosing multiple faults." *Artificial Intelligence* 32(1):97–130, 1987. DOI 10.1016/0004-3702(87)90063-4.
**What it does.** Introduces the GDE architecture: a candidate generator enumerates minimal conflict-derived fault hypotheses, and a separate discrimination engine ranks/eliminates them by predicting measurements. Two stages with two different failure modes, in 1987.
**How ours differs.** We do not build a model-based candidate generator; we measure empirically that in a 26-machine twin the generator stage (retrieval) is already solved at 0.800 while the discrimination stage (ranking with sensor evidence only) plateaus at 0.4595.
**Verified.** https://doi.org/10.1016/0004-3702(87)90063-4 (publisher DOI landing page, Elsevier; metadata confirmed via DOI registration record).
**Relevance:** core.

### A2. Muhammad et al. (2026) — the retrieval/reranking decomposition, and where RCA fails
**Citation.** Hada Melino Muhammad, Luan Pham, Laure Barrière, Sachin Shetty, Leonardo Pulga, Flora D. Salim. "Where Root Cause Analysis Fails: A Retrieval-Reranking Decomposition." *NeurIPS 2026, Evaluations & Datasets Track*. arXiv:2609.36686.
**What it does.** Shows top@k conflates retrieval failure (true cause never in the candidate set) with reranking failure (present but ranked low), audits four benchmarks, and finds that on industrial CPS benchmarks a plain statistical baseline mis-ranks the true cause 79–100% of the time while graph-based methods never clearly beat it; on microservice benchmarks retrieval is nearly solved (98–100%). A two-stage multi-signal retriever + LLM reranker gains up to +12 points top@1 across six suites with no causal graph.
**How ours differs.** Same decomposition, different lever: instead of adding an LLM reranker over the same observations, we add three accounting channels upstream so the reranker has information the sensor stream does not carry, and we report the traceability level explicitly (0.4595 / 0.5607 / 0.6952).
**Verified.** https://arxiv.org/abs/2609.36686 (arXiv abstract page).
**Relevance:** core.

### A3. Wang (2026) — reranking cannot exceed the candidate set
**Citation.** Zhaohui Wang. "The Recall Ceiling of LLM Recommendation Reranking." arXiv:2609.27953, 2026.
**What it does.** Proves a ceiling theorem for any discounted top-k metric: expected reranked value is bounded by the oracle reranker over the retrieved candidate set, and shows empirically that in measured retrieval regimes (R@100 of 2–19%) gains must come from retrieval, not reranker sophistication.
**How ours differs.** Our retrieval stage is already at 0.800, so the ceiling theorem predicts the loss sits in ranking; we then test whether the ceiling can be raised by changing the observation set rather than the ranker.
**Verified.** https://arxiv.org/abs/2609.27953 (arXiv abstract page).
**Relevance:** supporting.

### A4. Kim et al. (2022) — published top-k numbers can be an artefact of the protocol
**Citation.** Siwon Kim, Kukjin Choi, Hyun-Soo Choi, Byunghan Lee, Sungroh Yoon. "Towards a Rigorous Evaluation of Time-Series Anomaly Detection." *Proceedings of the AAAI Conference on Artificial Intelligence* 36(7):7194–7201, 2022. DOI 10.1609/aaai.v36i7.20680.
**What it does.** Demonstrates that point adjustment (labelling an entire anomaly segment correct after one detected point) inflates F1 by construction, and proposes a volume-under-the-PR-curve protocol instead; under the corrected protocol the ranking of published detectors changes substantially.
**How ours differs.** We keep point-level, per-machine top-1 as the metric but make the *information set* the manipulated variable, so that a changed score can be attributed to observability rather than to a scoring convention.
**Verified.** https://doi.org/10.1609/aaai.v36i7.20680 (AAAI proceedings DOI; metadata confirmed via DOI registration record).
**Relevance:** core.

---

## Group B — Industrial root-cause analysis, fault propagation, plant-level diagnosis

### B1. Yang & Xiao (2012) — the plant-level framing this paper inherits
**Citation.** Fan Yang and Deyun Xiao. "Progress in Root Cause and Fault Propagation Analysis of Large-Scale Industrial Processes." *Journal of Control Science and Engineering* 2012:478373, 1–10. DOI 10.1155/2012/478373.
**What it does.** Surveys the three classical routes to plant-level RCA — signed directed graphs / qualitative transfer, Bayesian and causal networks, and data-driven causality tests — and argues that propagation structure, not the isolated fault, is what makes large-scale diagnosis hard.
**How ours differs.** We take the propagation structure as given by a simulator we control, and test the orthogonal question of whether the *measurement set*, not the propagation model, is the binding constraint.
**Verified.** https://doi.org/10.1155/2012/478373 (Wiley/Hindawi DOI landing page; metadata confirmed via DOI registration record).
**Relevance:** core.

### B2. Dong, Cao & Peng (2023) — hierarchical causal graphs for propagation paths
**Citation.** Jie Dong, Keren Cao, Kaixiang Peng. "Hierarchical Causal Graph-Based Fault Root Cause Diagnosis and Propagation Path Identification for Complex Industrial Process Monitoring." *IEEE Transactions on Instrumentation and Measurement* 72:1–11, 2023. DOI 10.1109/TIM.2023.3268464.
**What it does.** Builds a hierarchical causal graph over process variables to both localise a root cause and enumerate the propagation path, evaluated on a process benchmark.
**How ours differs.** Our contribution is upstream of the graph: we show that when the fault family leaves no signature in the measured channels, a better graph localises nothing, and that adding accounting channels changes the achievable score without changing the graph learner.
**Verified.** https://doi.org/10.1109/TIM.2023.3268464 (IEEE Xplore DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### B3. Jiang et al. (2024) — distributed direct causality at plant scale
**Citation.** Qingchao Jiang, Wenjing Wang, Shutian Chen, Chunjian Pan, Weimin Zhong. "Hierarchical Fault Root Cause Identification in Plant-Wide Processes Using Distributed Direct Causality Analysis." *IEEE Transactions on Industrial Informatics* 20:3232–3241, 2024. DOI 10.1109/TII.2023.3301046.
**What it does.** Decomposes plant-wide causal analysis into distributed sub-blocks to make direct-causality tests tractable on large variable sets, then assembles a hierarchical root-cause ranking.
**How ours differs.** At 26 machines our variable set is small enough that tractability is not the issue; the failure we report is an information failure, which scalability work does not address.
**Verified.** https://doi.org/10.1109/TII.2023.3301046 (IEEE Xplore DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### B4. Srivastava et al. (2026) — counterfactual attribution of defects in manufacturing
**Citation.** Sudhanshu Srivastava, Faisal Aqlan, Pratik J. Parikh, Md. Noor-E-Alam. "Counterfactual multi-agent reinforcement learning for causal defect analysis in manufacturing environments." *International Journal of Production Research* 64:10558–10579, 2026. DOI 10.1080/00207543.2026.2693039.
**What it does.** Treats defect attribution as a counterfactual credit-assignment problem across interacting production agents and learns it with multi-agent RL, reporting which stations and interactions generate defects.
**How ours differs.** We add no learning machinery: our three accounting channels are hand-specified conservation quantities, and our result is that this crude accounting beats a richer learned causal feature set (which added exactly zero).
**Verified.** https://doi.org/10.1080/00207543.2026.2693039 (Taylor & Francis DOI landing page; metadata confirmed via DOI registration record).
**Relevance:** contrast.

---

## Group C — Observability, traceability, material accounting, MES/genealogy data, data quality

### C1. Sambasivan et al. (2021) — data work, not model work, dominates failures
**Citation.** Nithya Sambasivan, Shivani Kapania, Hannah Highfill, Diana Akrong, Praveen Paritosh, Lora M. Aroyo. "'Everyone wants to do the model work, not the data work': Data Cascades in High-Stakes AI." *CHI 2021*, 1–15. DOI 10.1145/3411764.3445518.
**What it does.** Interviews practitioners across high-stakes AI deployments and documents "data cascades": upstream data defects that compound silently and surface as model failure long after training, dominating model-quality interventions.
**How ours differs.** We turn the qualitative cascade claim into a controlled, quantitative ceiling measurement by removing one data channel class at a time in a simulator where ground truth is known.
**Verified.** https://doi.org/10.1145/3411764.3445518 (ACM DL DOI; metadata confirmed via DOI registration record).
**Relevance:** core.

### C2. Sculley et al. (2015) — data dependencies cost more than the model
**Citation.** D. Sculley, Gary Holt, Daniel Golovin, Eugene Davydov, Todd Phillips, Dietmar Ebner, Vinay Chaudhary, Michael Young, Jean-François Crespo, Dan Dennison. "Hidden Technical Debt in Machine Learning Systems." *Advances in Neural Information Processing Systems 28 (NeurIPS 2015)*.
**What it does.** Argues from production systems that the model is a small fraction of an ML system and that undeclared data dependencies, feedback loops and pipeline glue dominate maintenance cost and failure modes.
**How ours differs.** We give the claim a measurable form in a diagnostic setting: the "glue" is a per-station material account, and adding it moves the metric more than any change to the detector or ranker.
**Verified.** https://proceedings.neurips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html (NeurIPS proceedings abstract page).
**Relevance:** core.

### C3. Idé & Miyaguchi (2025) — potential-loss accounting to attribute defects to process steps
**Citation.** Tsuyoshi Idé and Kohei Miyaguchi. "Cross-Process Defect Attribution using Potential Loss Analysis." arXiv:2508.00895, 2025.
**What it does.** Attributes high wafer defect density to upstream processes by comparing the best achievable outcome over partial processing trajectories, reducing that comparison to a Bellman equation and solving defect-density prediction and per-process attribution jointly on real fab history data.
**How ours differs.** Their accounting unit is the processing route with a learned value function; ours is a coarse conservation ledger (lost / rejected / defective per station) with no learning, and we measure how the benefit degrades as ledger coverage falls to 50%.
**Verified.** https://arxiv.org/abs/2508.00895 (arXiv abstract page).
**Relevance:** core (closest accounting-signal analogue).

### C4. Miyaguchi et al. (2025) — trajectory-aware attribution under variable routes
**Citation.** Kohei Miyaguchi, Masao Joko, Rebekah Sheraw, Tsuyoshi Idé. "Wafer Defect Root Cause Analysis with Partial Trajectory Regression." arXiv:2507.20357, 2025.
**What it does.** Introduces partial trajectory regression with proc2vec/route2vec representations so that variable-length, rework-containing process routes can be regressed against defect density, then attributes a detected defect to specific upstream processes; validated on real wafer history from NY CREATES.
**How ours differs.** Route variability is not a confounder in our twin (routes are fixed), which isolates the pure information effect that their representation learning has to disentangle from route structure.
**Verified.** https://arxiv.org/abs/2507.20357 (arXiv abstract page).
**Relevance:** supporting.

### C5. Nakata et al. (2017) — the yield-monitoring system that already had the accounting data
**Citation.** Kouta Nakata, Ryohei Orihara, Yoshiaki Mizuoka, Kentaro Takagi. "A Comprehensive Big-Data-Based Monitoring System for Yield Enhancement in Semiconductor Manufacturing." *IEEE Transactions on Semiconductor Manufacturing* 30:339–344, 2017. DOI 10.1109/TSM.2017.2753251.
**What it does.** Describes an deployed system that fuses equipment sensor traces with lot/wafer history and inspection outcomes to monitor yield and narrow defect sources in a real fab.
**How ours differs.** They report the system, not an ablation of the information channels; we quantify what each channel class is worth by removing it.
**Verified.** https://doi.org/10.1109/TSM.2017.2753251 (IEEE Xplore DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### C6. Kuhn & Franke (2021) — traceability as a graph data model
**Citation.** Marlene Kuhn and Jörg Franke. "Data continuity and traceability in complex manufacturing systems: a graph-based modeling approach." *International Journal of Computer Integrated Manufacturing* 34:549–566, 2021. DOI 10.1080/0951192X.2021.1901320.
**What it does.** Specifies a graph-based traceability model and architecture that links products, processes and resources so that backward (root-cause) and forward (recall) traversals are supported in customised, complex manufacturing.
**How ours differs.** We do not model traceability structure; we treat traceability as a scalar coverage rate (50% vs 100%) and report the metric as a function of it.
**Verified.** https://doi.org/10.1080/0951192X.2021.1901320 (Taylor & Francis DOI landing page; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### C7. Leest et al. (2025) — what practitioners actually record, and where the gaps are
**Citation.** Joran Leest, Ilias Gerostathopoulos, Patricia Lago, Claudia Raibulet. "Monitoring and Observability of Machine Learning Systems: Current Practices and Gaps." arXiv:2510.24142, 2025.
**What it does.** Seven focus-group sessions across domains: catalogues what information teams systematically capture about ML systems and their environment, how they use it to validate and diagnose, and where current observability practice leaves them blind; notes that production ML fails silently rather than crashing.
**How ours differs.** We supply the controlled experiment their gap analysis implies but cannot run in the field: a system where the missing observability is injected on purpose and its cost measured.
**Verified.** https://arxiv.org/abs/2510.24142 (arXiv abstract page).
**Relevance:** core.

---

## Group D — Selective prediction, abstention, conformal risk control

### D1. Geifman & El-Yaniv (2017) — risk-controlled rejection for deep nets
**Citation.** Yonatan Geifman and Ran El-Yaniv. "Selective Classification for Deep Neural Networks." *Advances in Neural Information Processing Systems 30 (NeurIPS 2017)*. arXiv:1705.08500.
**What it does.** Gives a method to turn a trained network into a selective classifier that rejects at test time to hit a user-specified risk with high probability, reporting risk–coverage curves on CIFAR and ImageNet.
**How ours differs.** We apply the same risk–coverage framing to culprit ranking rather than classification, and report a single operating point (0.611 coverage at 0.298 risk) so the abstention rate is comparable to the always-answer baseline.
**Verified.** https://arxiv.org/abs/1705.08500 (arXiv abstract page).
**Relevance:** core.

### D2. Geifman & El-Yaniv (2019) — training the reject option jointly
**Citation.** Yonatan Geifman and Ran El-Yaniv. "SelectiveNet: A Deep Neural Network with an Integrated Reject Option." *ICML 2019*. arXiv:1901.09192.
**What it does.** Trains prediction and rejection end-to-end instead of thresholding a post-hoc confidence score, improving the risk–coverage trade-off across classification and regression benchmarks.
**How ours differs.** Our detector is deliberately frozen and not retrained, so abstention must come from the ranking stage; this is the design we argue is realistic when the detector is already deployed.
**Verified.** https://arxiv.org/abs/1901.09192 (arXiv abstract page; comments field states "Accepted to ICML 2019").
**Relevance:** supporting.

### D3. Angelopoulos et al. (2024) — distribution-free control of any monotone risk
**Citation.** Anastasios N. Angelopoulos, Stephen Bates, Adam Fisch, Lihua Lei, Tal Schuster. "Conformal Risk Control." *ICLR 2024*. arXiv:2208.02814.
**What it does.** Extends split conformal prediction to bound the expectation of any monotone loss (false-negative rate, graph distance, token F1), tight up to O(1/n), with extensions to distribution shift and quantile risk.
**How ours differs.** We report empirical risk–coverage rather than a distribution-free guarantee; the twin's stationarity makes exchangeability plausible but we do not claim a finite-sample bound.
**Verified.** https://arxiv.org/abs/2208.02814 (arXiv abstract page).
**Relevance:** supporting.

### D4. Xin et al. (2021) — abstention as a first-class objective in NLP
**Citation.** Ji Xin, Raphael Tang, Yaoliang Yu, Jimmy Lin. "The Art of Abstention: Selective Prediction and Error Regularization for Natural Language Processing." *ACL-IJCNLP 2021*, 1040–1051. DOI 10.18653/v1/2021.acl-long.84.
**What it does.** Shows that a simple error-based regulariser makes confidence-based abstention work well for pretrained language models, and that selective prediction is a practical deployment tool rather than a theoretical nicety.
**How ours differs.** Our selective layer operates on a structured candidate set (machines) with a retrieval-stage confidence, not on a flat label distribution.
**Verified.** https://doi.org/10.18653/v1/2021.acl-long.84 (ACL Anthology DOI; bib key page also checked at https://aclanthology.org/2021.acl-long.84/).
**Relevance:** supporting.

### D5. Pugnana et al. (2024) — what selective classification actually delivers
**Citation.** Andrea Pugnana, Lorenzo Perini, Jesse Davis, Salvatore Ruggieri. "Deep Neural Network Benchmarks for Selective Classification." *Journal of Data-centric Machine Learning Research* 1(17):1–58, 2024. arXiv:2401.12708.
**What it does.** A large, controlled benchmark of selective-classification methods across datasets and architectures, showing that reported gains are often small once the selection mechanism, calibration and evaluation protocol are held fixed.
**How ours differs.** Our point (0.611 coverage at 0.298 risk) is reported against a fixed non-selective baseline on one task, and we explicitly do not claim a new selection method.
**Verified.** https://arxiv.org/abs/2401.12708 (arXiv abstract page; journal reference stated in comments).
**Relevance:** supporting.

---

## Group E — Causal discovery, transfer entropy, Granger: powerful in principle, fragile in practice

### E1. Granger (1969) — the founding predictability-based test
**Citation.** C. W. J. Granger. "Investigating Causal Relations by Econometric Models and Cross-spectral Methods." *Econometrica* 37:424, 1969. DOI 10.2307/1912791.
**What it does.** Defines causality in terms of incremental predictability under a lagged linear model, with cross-spectral formulations; the ancestor of nearly every data-driven RCA test used in process industries.
**How ours differs.** We do not test for Granger causality; we show that for two of our seven fault families the relevant signal is absent from the measured channels, so no predictability test over those channels can separate them (AUC 0.558 and 0.446).
**Verified.** https://doi.org/10.2307/1912791 (JSTOR DOI; metadata confirmed via DOI registration record).
**Relevance:** core.

### E2. Schreiber (2000) — transfer entropy
**Citation.** Thomas Schreiber. "Measuring Information Transfer." *Physical Review Letters* 85(2):461–464, 2000. DOI 10.1103/PhysRevLett.85.461.
**What it does.** Introduces transfer entropy, a model-free, directional, information-theoretic measure of influence between time series that captures non-linear coupling Granger's linear test misses.
**How ours differs.** We use an information-theoretic quantity (per-family AUC) to establish an upper bound on what any directional measure can recover from our sensor set, rather than to infer direction.
**Verified.** https://doi.org/10.1103/PhysRevLett.85.461 (APS DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### E3. Reisach, Seiler & Weichwald (2021) — simulated-DAG benchmarks are gameable
**Citation.** Alexander G. Reisach, Christof Seiler, Sebastian Weichwald. "Beware of the Simulated DAG! Causal Discovery Benchmarks May Be Easy to Game." *NeurIPS 2021*. arXiv:2102.13647.
**What it does.** Shows that generically sampled additive-noise DAGs have marginal variance increasing along causal order, defines varsortability, and demonstrates that the apparent superiority of continuous structure learners on such data can be matched by a trivial variance-sorting baseline.
**How ours differs.** Our ground truth comes from a simulator too, and we therefore report the isolation ceiling and the two unlearnable families explicitly rather than claiming the twin is a realistic causal-discovery benchmark.
**Verified.** https://arxiv.org/abs/2102.13647 (arXiv abstract page; NeurIPS 2021 proceedings page also located).
**Relevance:** core (methodological caution we adopt).

### E4. Pham, Ha & Zhang (2024) — causal-inference RCA, how far it actually gets
**Citation.** Luan Pham, Huong Ha, Hongyu Zhang. "Root Cause Analysis for Microservice System based on Causal Inference: How Far Are We?" *ASE 2024*. arXiv:2408.13729.
**What it does.** Systematically evaluates causal-inference RCA methods against non-causal baselines on microservice benchmarks and finds their advantage is far smaller than claimed, frequently vanishing under realistic noise and incomplete metrics.
**How ours differs.** We localise the failure mode analytically (per-family separability) and then show the fix is an extra data channel, not a better causal estimator — consistent with their finding but mechanistically explained.
**Verified.** https://arxiv.org/abs/2408.13729 (arXiv abstract page; comments field states ASE'24 acceptance).
**Relevance:** core.

### E5. Jonnalagedda et al. (2026) — measuring which causal assumption actually breaks
**Citation.** Padmaja Jonnalagedda, Avinash Baidya, Ruocheng Guo, Kamalika Das. "Where Causal Discovery Breaks on Real Data: Measuring the Assumptions One Property at a Time." arXiv:2611.00484, 2026.
**What it does.** Instead of attributing failure to vague assumption violations, measures observable data properties one at a time on a real panel (2,901 firms, 31 quarters) and identifies which measurable requirements discovery methods actually need.
**How ours differs.** Our diagnostic of failure is much simpler and stronger: a per-family AUC near chance on the sensor-only features, which requires no assumption auditing to interpret.
**Verified.** https://arxiv.org/abs/2611.00484 (arXiv abstract page).
**Relevance:** supporting.

---

## Group F — Digital twins and simulation-based evaluation for manufacturing

### F1. Hranisavljevic et al. (2026) — TwinFlow: a living digital-twin diagnosis benchmark
**Citation.** Nemanja Hranisavljevic, Alexander Diedrich, Lukas Moddemann, Domenic Schaeffer, Frank Marek, Ingo Pill, Oliver Niggemann. "HSU TwinFlow: A Living Benchmark for Evaluating Anomaly Detection and Diagnosis Methods in Cyber-Physical Production Systems Using Digital-Twin-Generated Data." *DX 2026 (37th Int. Conf. on Principles of Diagnosis and Resilient Systems)*, OASIcs vol. 148, 7:1–7:14. DOI 10.4230/OASIcs.DX.2026.7.
**What it does.** Generates labelled detection and diagnosis data from an Emulate3D twin of a production facility with several hundred components, driven by high-level fault scenarios, and ships contextual data including product configuration and a material-flow graph; evaluates two methods per task with localization balanced accuracy and localization F1 over component sets.
**How ours differs.** Their benchmark supplies the material-flow graph as *context for methods to consume*; we instead treat material accounting as a *measurement channel to be ablated*, and report the score as a function of traceability coverage.
**Verified.** https://doi.org/10.4230/OASIcs.DX.2026.7 (full PDF read at drops.dagstuhl.de; abstract, metric definitions and component count confirmed in text).
**Relevance:** core (closest evaluation-setting competitor).

### F2. Friederich & Lazarova-Molnar (2023) — validating data-driven DES models of production systems
**Citation.** Jonas Friederich and Sanja Lazarova-Molnar. "A Framework for Validating Data-Driven Discrete-Event Simulation Models of Cyber-Physical Production Systems." *2023 Winter Simulation Conference (WSC)*, 2860–2871. DOI 10.1109/WSC60868.2023.10407382.
**What it does.** Proposes a structured validation procedure for DES models that are fitted from operational data of cyber-physical production systems, addressing the gap that such models are used for decisions but rarely validated.
**How ours differs.** Our twin is generative rather than fitted, so its validity rests on the fault-family design; we state this as a limitation instead of claiming data-driven fidelity.
**Verified.** https://doi.org/10.1109/WSC60868.2023.10407382 (IEEE Xplore DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### F3. Reed, Löfstrand & Andrews (2021) — the modelling cycle for simulation twins
**Citation.** Sean Reed, Magnus Löfstrand, John Andrews. "Modelling cycle for simulation digital twins." *Manufacturing Letters* 28:54–58, 2021. DOI 10.1016/j.mfglet.2021.04.004.
**What it does.** Sets out the iterative modelling cycle (specify, build, validate, use, update) required for a simulation model to qualify as a digital twin rather than a one-off study model.
**How ours differs.** We use the twin as a fixed experimental instrument and deliberately freeze it, so that changes in the diagnostic score can only come from the observation set.
**Verified.** https://doi.org/10.1016/j.mfglet.2021.04.004 (Elsevier DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### F4. Bitencourt, Wooley & Harris (2024) — V&V of digital twins, systematic review
**Citation.** Julia Bitencourt, Ana Wooley, Gregory Harris. "Verification and validation of digital twins: a systematic literature review for manufacturing applications." *International Journal of Production Research* 63:342–370, 2024. DOI 10.1080/00207543.2024.2357741.
**What it does.** Reviews how manufacturing digital twins are verified and validated, and finds that most published twins report neither a validation method nor quantified credibility.
**How ours differs.** We do not claim twin credibility in their sense; we claim only internal validity for a controlled ablation, and we report the SWAT-2015 transfer where calibration fails as evidence of exactly this credibility gap.
**Verified.** https://doi.org/10.1080/00207543.2024.2357741 (Taylor & Francis DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### F5. Vitale et al. (2025) — simulate the faulty behaviour, then diagnose on it
**Citation.** Francesco Vitale, Nicola Dall'Ora, Sebastiano Gaiardelli, Enrico Fraccaroli, Nicola Mazzocca, Franco Fummi. "Process mining-driven modeling and simulation to enhance fault diagnosis in cyber-physical systems." arXiv:2506.21502, 2025.
**What it does.** Characterises system states from low-level sensor data, mines interpretable stochastic Petri nets, simulates them under faulty conditions, and diagnoses on the resulting model; applied to the Robotic Arm Dataset from a scale-replica assembly line.
**How ours differs.** They use simulation to *build an interpretable diagnoser*; we use simulation to *manufacture the ground truth* for a ranking task and to hold the diagnoser fixed while varying observability.
**Verified.** https://arxiv.org/abs/2506.21502 (arXiv abstract page).
**Relevance:** supporting.

---

## Group G — LLM-agent diagnosis

### G1. Westermann, Gehlhoff & Fay (2026) — the 99.4% claim, in context
**Citation.** Tom Westermann, Felix Gehlhoff, Alexander Fay. "Contextualizing Timed Automata via Knowledge Graphs for Agentic LLM-Based Fault Diagnosis." *IEEE Access* 14:110216–110233, 2026. DOI 10.1109/ACCESS.2026.3714676.
**What it does.** Grounds a timed automaton learned from fault-free data in a knowledge graph built from an AutomationML plant model (SOSA/SSN, ISO 17359, a timed-automata ontology), then runs a two-stage LLM-agent pipeline over SPARQL/MCP to describe states and diagnose syndromes. **Benchmark, as stated in the abstract:** a *simulated modular production system benchmark across ten configurations of increasing complexity*. Reported results: state descriptions 99.5% on states seen in fault-free operation and 100% on anomaly-induced states; **syndrome diagnosis 99.4% for localized faults, 76.5% for propagating faults**.
**How ours differs.** Their 99.4% is a localized-fault figure on a simulated modular plant and drops to 76.5% when faults propagate — the same regime where our sensor-only ranker collapses (0.4595 pooled, with two of seven families at chance); we report the pooled number and the per-family ceiling rather than the best-case subset.
**Verified.** https://doi.org/10.1109/ACCESS.2026.3714676 (IEEE Access DOI; abstract text read in full via the DOI landing-page record; bibliographic metadata confirmed via DOI registration record: vol. 14, pp. 110216–110233, 2026).
**Relevance:** contrast (must be characterised exactly, not as a general 99.4% diagnosis claim).

### G2. Roy et al. (2024) — do LLM agents beat a well-tuned baseline?
**Citation.** Devjeet Roy, Xuchao Zhang, Rashi Bhave, Chetan Bansal, Pedro Las-Casas, Rodrigo Fonseca, Saravan Rajmohan. "Exploring LLM-Based Agents for Root Cause Analysis." *FSE 2024 Companion*, 208–219. DOI 10.1145/3663529.3663841.
**What it does.** Builds ReAct-style LLM agents for cloud incident RCA and compares them against a strong non-agentic baseline, concluding that agentic scaffolding alone does not reliably beat a well-designed single-shot pipeline and that gains depend on tool and context design.
**How ours differs.** Our paper removes the LLM entirely: the ranking gain comes from an extra structured data channel, which is a cheaper and more auditable intervention than tool orchestration.
**Verified.** https://doi.org/10.1145/3663529.3663841 (ACM DL DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### G3. Wang et al. (2024) — RCAgent
**Citation.** Zefan Wang, Zichuan Liu, Yingying Zhang, Aoxiao Zhong, Jihong Wang, Fengbin Yin, Lunting Fan, Lingfei Wu, Qingsong Wen. "RCAgent: Cloud Root Cause Analysis by Autonomous Agents with Tool-Augmented Large Language Models." *CIKM 2024*. arXiv:2310.16340.
**What it does.** A tool-augmented autonomous agent on an internally deployed model that performs free-form data collection and analysis for cloud RCA, with self-consistency over action trajectories and context management; beats ReAct on root-cause prediction, solution and evidence.
**How ours differs.** Cloud RCA has per-service metrics that make retrieval nearly trivial (as A2 shows); our setting is a factory where the analogous per-station signal does not exist unless it is instrumented.
**Verified.** https://arxiv.org/abs/2310.16340 (arXiv abstract page; comments field states CIKM 2024 acceptance).
**Relevance:** contrast.

### G4. Khan et al. (2024) — FaultExplainer on TEP
**Citation.** Abdullah Khan, Rahul Nahar, Hao Chen, Gonzalo E. Constante Flores, Can Li. "FaultExplainer: Leveraging Large Language Models for Interpretable Fault Detection and Diagnosis." arXiv:2412.14492, 2024.
**What it does.** Combines PCA-based detection and top-contributing-variable identification with an LLM interface on the Tennessee Eastman process, and evaluates LLM reasoning with and without historical root causes supplied, to mimic unseen faults.
**How ours differs.** They test whether an LLM can explain a fixed variable-contribution signal; we test whether the signal set itself is sufficient, which is the prior question.
**Verified.** https://arxiv.org/abs/2412.14492 (arXiv abstract page).
**Relevance:** supporting.

---

## Group H — Anomaly-detection benchmarks and evaluation critique

### H1. Wu & Keogh (2021) — flawed benchmarks, illusion of progress
**Citation.** Renjie Wu and Eamonn Keogh. "Current Time Series Anomaly Detection Benchmarks are Flawed and are Creating the Illusion of Progress." *IEEE Transactions on Knowledge and Data Engineering*, 2021. DOI 10.1109/TKDE.2021.3112126.
**What it does.** Audits the standard TSAD benchmark corpora and shows many contain trivially detectable anomalies, mislabelled regions and duplicated series, so that reported improvements do not reflect capability.
**How ours differs.** Rather than repairing public benchmarks, we build a twin with known ground truth and then report the *ceiling implied by the measurements*, including families that no method can separate.
**Verified.** https://doi.org/10.1109/TKDE.2021.3112126 (IEEE Xplore DOI; metadata confirmed via DOI registration record).
**Relevance:** core.

### H2. Liu & Paparrizos (2024) — TSB-AD
**Citation.** Qinghua Liu and John Paparrizos. "The Elephant in the Room: Towards A Reliable Time-Series Anomaly Detection Benchmark." *NeurIPS 2024 Datasets and Benchmarks Track*.
**What it does.** Builds a curated benchmark of 1,070 high-quality series from 40 datasets with a tuning/evaluation split, standardised protocols and a VUS-family metric, after documenting label noise and leakage in prior collections.
**How ours differs.** We contribute no benchmark corpus; we contribute a controlled ablation of the observation channels inside one simulator, which is complementary to corpus hygiene.
**Verified.** https://proceedings.neurips.cc/paper_files/paper/2024/hash/c3f3c690b7a99fba16d0efd35cb83b2c-Abstract-Datasets_and_Benchmarks_Track.html (NeurIPS proceedings abstract page; author list confirmed there and in the PDF).
**Relevance:** supporting.

### H3. Wenig, Schmidl & Papenbrock (2022) — TimeEval
**Citation.** Phillip Wenig, Sebastian Schmidl, Thorsten Papenbrock. "TimeEval: A Benchmarking Toolkit for Time Series Anomaly Detection Algorithms." *Proceedings of the VLDB Endowment* 15:3678–3681, 2022. DOI 10.14778/3554821.3554873.
**What it does.** A reproducible evaluation harness that runs many detectors over many datasets with consistent preprocessing, scoring and resource accounting, so that comparisons are not silently confounded by pipeline differences.
**How ours differs.** TimeEval holds the data fixed and varies algorithms; we hold the algorithm fixed and vary the data channels.
**Verified.** https://doi.org/10.14778/3554821.3554873 (PVLDB DOI; metadata confirmed via DOI registration record).
**Relevance:** supporting.

### H4. Downs & Vogel (1993) — the Tennessee Eastman benchmark
**Citation.** J. J. Downs and E. F. Vogel. "A plant-wide industrial process control problem." *Computers & Chemical Engineering* 17(3):245–255, 1993. DOI 10.1016/0098-1354(93)80018-I.
**What it does.** Defines the plant-wide TEP challenge with 41 measured variables, 12 manipulated variables and 21 programmed faults, which became the default evaluation bed for process fault detection and diagnosis.
**How ours differs.** TEP faults are defined by how they perturb the *measured* variables, so separability is largely built in; our twin includes two fault families that leave no measured trace, which is what produces the ceiling we report.
**Verified.** https://doi.org/10.1016/0098-1354(93)80018-I (Elsevier DOI; metadata confirmed via DOI registration record).
**Relevance:** contrast.

### H5. Goh et al. (2017) — SWaT
**Citation.** Jonathan Goh, Sridhar Adepu, Khurum Nazir Junejo, Aditya Mathur. "A Dataset to Support Research in the Design of Secure Water Treatment Systems." *Critical Information Infrastructures Security (CRITIS 2016)*, LNCS 10242:88–99, Springer, 2017. DOI 10.1007/978-3-319-71368-7_8.
**What it does.** Releases the Secure Water Treatment testbed dataset: 11 days of normal operation and 4 days with 36 staged attacks, with a documented physical process and sensor/actuator set.
**How ours differs.** We use SWaT-2015 only as an out-of-distribution transfer check (35/35 recall, calibration fails), and argue that its attack-driven label structure is why calibration does not transfer, not that our method generalises.
**Verified.** https://doi.org/10.1007/978-3-319-71368-7_8 (Springer DOI; metadata confirmed via DOI registration record).
**Relevance:** core.

### H6. Fourure et al. (2021) — F1 and AUPR are movable by the protocol
**Citation.** Damien Fourure, Muhammad Usama Javaid, Nicolas Posocco, Simon Tihon. "Anomaly Detection: How to Artificially Increase your F1-Score with a Biased Evaluation Protocol." arXiv:2106.16020, 2021.
**What it does.** Shows that F1 and AUPR are highly sensitive to contamination rate, so that changing the train/test split alone can raise published scores, and recommends contamination-independent reporting.
**How ours differs.** We fix contamination and the split and vary only which channels exist, which removes this degree of freedom from the comparison.
**Verified.** https://arxiv.org/abs/2106.16020 (arXiv abstract page).
**Relevance:** supporting.

---

## Notes on coverage

- No entry in this list was verified only through a secondary aggregator. For the 22 entries carrying a DOI, the check was the DOI registration record plus the publisher/DOI landing page; for the remaining 18 (arXiv, NeurIPS and Dagstuhl items) it was the primary abstract or proceedings page, and for TwinFlow the full PDF.
- Deliberately **excluded**: vendor documentation (MES/production-accounting datasheets), Medium/blog summaries of point-adjust, ResearchGate copies, and any 2026 item whose venue could not be confirmed from a primary page.
- The paper's own numbers (0.800 retrieval, 0.032 clean-fire, 0.4595 / 0.5607 / 0.6952 top-1, AUC 0.558 and 0.446, 0.611 coverage @ 0.298 risk, 35/35 SWaT recall) are results, not citations; nothing above should be read as an external source for them.
