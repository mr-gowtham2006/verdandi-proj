# Closest competitors

Selection rule: a work belongs here if a reviewer could reasonably say "this paper already does that". Five works qualify; each is compared on task, data, metric and headline number, with an explicit statement of where the comparison is *not* fair.

Our reference point throughout: 26-machine discrete-event twin (SimPy, T=300, 7 fault families), frozen detector (retrieval 0.800, clean-fire 0.032), culprit-ranking pooled top-1 **0.4595** sensor-only → **0.5607** at 50% traceability → **0.6952** at perfect traceability; two families provably unlearnable from sensors (AUC 0.558, 0.446).

---

## Comparison table

| # | Work | Task | Data | Metric | Headline number | Fair comparison? |
|---|------|------|------|-------|-----------------|------------------|
| 1 | Muhammad et al., NeurIPS 2026 D&B — *Where RCA Fails: A Retrieval-Reranking Decomposition* | Root-cause ranking, decomposed into retrieval vs reranking | 4 audited benchmarks → 6 suites (industrial CPS + microservices) | top@k (k=1,3,5), Avg@5 | Industrial CPS: statistical baseline **mis-ranks the true cause 79–100%** of the time; graph methods never clearly beat it; their two-stage retriever+LLM reranker gains **up to +12 points top@1** on all six suites | **Yes on framing, no on intervention.** Same decomposition, same metric family. But their lever is a better *reranker over the same observations*; ours is *more observation channels*. They report no per-family separability analysis, so they cannot say which failures are unfixable. |
| 2 | Hranisavljevic et al., DX 2026 — *HSU TwinFlow* | Fault detection **and** diagnosis (component-set localisation) benchmark generation | Emulate3D digital twin of a production facility, several hundred components, scenario-driven fault injection; ships material-flow graph + component hierarchy | Localization balanced accuracy; Localization F1 over predicted component sets | Abstract reports only "initial benchmark results" for two methods per task; no single headline number | **Closest instrument, different experiment.** They build the twin to *give* methods material-flow context; we *ablate* material accounting and report score vs traceability coverage. Their label is a component set, ours is a single culprit with a top-1 rank. |
| 3 | Westermann, Gehlhoff & Fay, IEEE Access 2026 — *Contextualizing Timed Automata via Knowledge Graphs* | Root-cause diagnosis of anomaly syndromes | **Simulated modular production system benchmark, ten configurations of increasing complexity** (own words) | Accuracy of root-cause identification, split by fault kind | **99.4%** correct root cause for **localized** faults; **76.5%** for **propagating** faults; 99.5%/100% state-description accuracy | **Not directly comparable.** Their 99.4% is a localized-fault figure on a modular plant with a knowledge-graph oracle over the plant model (AutomationML + ISO 17359). We have no plant-model oracle and rank over 26 machines with two sensor-invisible families. Their 76.5% propagating-fault number is the only honest point of contact with our pooled 0.5607/0.6952. |
| 4 | Idé & Miyaguchi, arXiv 2025 — *Cross-Process Defect Attribution using Potential Loss Analysis* (+ Miyaguchi et al. 2025, partial trajectory regression) | Attribute observed defect density to upstream process steps | Real wafer history (NY CREATES fab; variable-length routes, rework) | Attribution/prediction quality on defect density; no standard top-1 culprit metric reported | No comparable headline scalar; contribution is the attribution framework (Bellman reduction) validated on real fab data | **Same lever, different machinery.** They use a learned value function over partial routes; we use a hand-specified conservation ledger (lost/rejected/defect per station) with no learning. Their data has no controlled ablation, so "how much is the accounting worth" is unanswerable there; that is exactly what our three-way comparison measures. |
| 5 | Pham, Ha & Zhang, ASE 2024 — *RCA for Microservice Systems based on Causal Inference: How Far Are We?* | Systematic evaluation of causal-inference RCA vs non-causal baselines | Microservice benchmarks | Accuracy of root-cause localisation vs baselines | Causal-inference advantage is far smaller than claimed and frequently vanishes under realistic noise / incomplete metrics | **Compatible conclusion, different mechanism.** They debunk estimators; we show the failure is informational (per-family AUC at chance) and that the fix is a data channel, not a better estimator. Their setting has per-service metrics that make retrieval near-trivial (see #1, 98–100%), ours does not. |

---

## 1. Muhammad et al. (2026) — the framing competitor

This is the paper we must cite first and distinguish from most carefully, because it establishes the same decomposition we use: top@k hides whether the true cause was never retrieved or was retrieved and mis-ranked. Their audit of industrial CPS benchmarks is the strongest external evidence for our premise — a plain statistical baseline mis-ranks the true cause 79–100% of the time, i.e. top-1 of at most 0.21, and graph-based methods with learned causal structure do not clearly beat it.

Our differentiation must be stated as a difference in *intervention*, not in *framing*:

- They hold the observation set fixed and improve the reranker (multi-signal retriever + LLM reranker, up to +12 points top@1). We hold the detector **and** the ranker fixed and change what is measured.
- Their result cannot distinguish "the reranker is weak" from "the information is absent". Ours can: two of seven families have sensor-only AUC 0.558 and 0.446, so no reranker over those channels can work, and adding accounting channels lifts the same ranker to 0.5607/0.6952.
- They report no traceability-coverage sweep; our 0.4595 → 0.5607 (50%) → 0.6952 (100%) curve is the deployable artefact a plant engineer needs.

Risk: a reviewer may read our contribution as "an ablation of their pipeline". The defence is that our ablation is over *data channels* and includes a provable impossibility result, which their six-suite comparison does not contain.

## 2. Hranisavljevic et al. (2026) — the instrument competitor

TwinFlow is the closest thing in the literature to our experimental apparatus: a digital twin of a cyber-physical production system generating labelled detection and diagnosis data from designed fault scenarios, with a material-flow graph and component hierarchy shipped as first-class dataset content, and diagnosis scored by localization balanced accuracy and localization F1 over component sets.

Where we differ:

- TwinFlow exists so that methods *can consume* material-flow context. We treat material accounting as the treatment variable and measure its marginal value, including the case where only 50% of material movements are traceable.
- Their ground-truth label is a set of affected components (multiple faults per scenario, component-level); ours is a single culprit machine with a rank, which is what makes top-1 and risk–coverage curves meaningful.
- Our twin is deliberately small and frozen (26 machines, T=300) so that a per-family separability analysis is tractable; theirs is realistic and evolving, which is the opposite trade.

Risk: "why not evaluate on TwinFlow?" — because TwinFlow does not expose a traceability-coverage knob, and no public twin does. That gap is worth one sentence in the paper as future work.

## 3. Westermann et al. (2026) — the number everyone will quote

The 99.4% figure is real and specific, and the paper must characterise it exactly as the authors do:

- Benchmark: **a simulated modular production system benchmark across ten configurations of increasing complexity** — not a public dataset, not a real plant.
- What is scored: correct root cause for **localized** faults = 99.4%; for **propagating** faults = 76.5%.
- What makes it work: a knowledge graph built from an AutomationML plant model (plus SOSA/SSN, ISO 17359 and a timed-automata ontology) that supplies the physical semantics the learned automaton lacks; the LLM agents query it over SPARQL/MCP, needing no task-specific training data or fault-signature library.

Our differentiation: they add a *plant-model oracle* as the extra information source; we add *three coarse accounting scalars per station*. Their approach requires a curated plant model per line; ours requires a material ledger that most MES installations already keep. And their propagating-fault number (76.5%) is the fair reference for our 0.5607/0.6952, not their 99.4%.

Risk: if the paper cites "99.4%" without the localized/propagating split and the simulated-modular-plant qualifier, it misrepresents the source. Do not.

## 4. Idé & Miyaguchi (2025) — the accounting competitor

Potential Loss Analysis attributes high wafer defect density to upstream processes by comparing best-achievable outcomes over partial processing trajectories, reduced to a Bellman equation, and solves density prediction and per-process attribution jointly on real fab data. It is the strongest existing evidence that *flow-level accounting*, not sensor modelling, is what localises defects in a real factory.

Where we differ: their accounting unit is a learned value function over routes; ours is a fixed conservation ledger with no learning, and our contribution is the measurement of what that ledger is worth (0.4595 → 0.5607 → 0.6952) and of where it stops helping (the two sensor-invisible families remain hard even at perfect traceability — the ceiling moves but does not vanish).

Risk: a reviewer may say "accounting signals for defect attribution are known since 2017 (Nakata et al.) and formalised in 2025 (Idé)". Correct — concede it and pivot to the ablation and the impossibility result, which are new.

## 5. Pham et al. (2024) — the debunking competitor

Their systematic evaluation finds causal-inference RCA's advantage over non-causal baselines is much smaller than literature claims and often disappears under realistic noise and incomplete metrics. That is our Group-E premise stated for microservices.

Where we differ: they explain the gap by estimator fragility; we explain it by information absence, and then show a constructive fix. Our negative result is sharper than theirs — causal features added exactly zero in our twin — and our positive result is not a better estimator but an extra channel.

Risk: reviewers may ask why we do not simply apply their strongest causal baseline. Answer: we did (causal features added zero), and the twin lets us say why.

---

## Deliberately not in this table

- **Roy et al. (2024, FSE)** — LLM agents for cloud RCA vs a strong baseline; relevant to Group G but the setting (per-service metrics) makes retrieval trivial and the task is incident triage, not plant-level ranking.
- **Liu & Paparrizos (2024, TSB-AD)** and **Kim et al. (2022, AAAI)** — evaluation-protocol competitors, not task competitors; they would appear in a "related evaluation critique" paragraph, not here.
- **Nakata et al. (2017, IEEE TSM)** — a deployed yield-monitoring system; closest industrial practice, but it reports a system rather than a controlled comparison, so there is no number to put in the table.
- **Van der Aalst-style process-mining diagnosis (Vitale et al. 2025)** — same instrument class (simulation + interpretable model) but the output is a Petri-net diagnoser, not a ranking.
