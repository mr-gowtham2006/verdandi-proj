# Writing guide — a measurement paper (Verdandi)

Contribution is *measurement and falsification*, not an algorithm. Anchors: sensor-only **0.4595**, realistic
**0.5607**, bound **0.6952**. **Never lead with 0.6952** — it is oracle information. Peyton Jones's rule
underlies everything here: state the contribution, then forward-reference its evidence [1].

## 1. Abstract — five sentences

| # | Function |
|---|---|
| 1 | What the field assumes |
| 2 | What we measured, on what, at what scale (design + N + the frozen layer) |
| 3 | The honest headline: 0.5607 with its comparison, 0.6952 as a bound |
| 4 | The mechanism, not the number again |
| 5 | What it changes; what we do not claim |

IEEE wants the abstract self-contained and uninflated [2]; Nature's summary spends two of five sentences on
what the result *changes* [3].

**A — conservative (workshop).** Fault diagnosis in cellular manufacturing is evaluated as a modelling
problem, and capacity is assumed to be the binding constraint. We measured where a two-stage pipeline loses
accuracy on a 26-station twin: 4,200 fault episodes over seven families and 600 clean episodes, detection
frozen at 0.800 retrieval and 0.032 clean-fire. Sensor channels alone give 0.4595 pooled top-1 root-cause
accuracy; recording which station produced each scrap, reject and defect for half of episodes gives 0.5607,
and full recording bounds the task at 0.6952. The gain is information, not modelling: six feature-family arms
move pooled accuracy by at most 0.002, and the failing families fail because no channel separates root from
victim (AUC 0.558 and 0.446). We report a ceiling for this testbed, not a new algorithm, and cannot conclude
that it binds production plants.

**B — balanced (default).** Pipelines are benchmarked as if the model were the constraint, yet the plant
decides what any model can see. We decompose that dependence on a 26-station twin with detection frozen,
measuring root-cause accuracy at four levels of recorded origin. Sensor channels alone give 0.4595 pooled
top-1; half-recorded origin gives 0.5607, and full recording bounds the task at 0.6952. Model-side work does
not move this: six feature-family arms sit within ±0.002, and the failing families fail because the root is
the most deviant station in at most 7% of episodes on any channel. The constraint is observability, so the
contribution is a measurement and a falsification — for this twin, not yet a line.

**C — assertive (evaluation-practice venue).** Diagnosis benchmarks report accuracy against a fixed
observation set, leaving the plant's recording practice an unmeasured confound. Holding detection and ranker
fixed and varying only what the plant records, we measure 0.4595 pooled top-1 with sensor channels, 0.5607 at
half-recorded origin, and 0.6952 as the complete-recording bound. Every model-side arm lands within ±0.002 of
baseline, and the root is rarely the most deviant station, so the gap is neither a modelling gap nor
recoverable from better features on the same channels. Observability caps diagnosis before capacity does, so
comparisons that fix the observation set and free the model measure the wrong axis. We claim this for a
controlled twin; transfer to a line is future work.

## 2. Introduction arc

| ¶ | Function | Ends with |
|---|---|---|
| 1 | Problem: the cascade makes the alarm wrong | Why is the root invisible? |
| 2 | Why existing work misses it | The unmeasured variable: what the plant recorded |
| 3 | What we measured | The three-level design and the scale |
| 4 | Three contributions | One evidence pointer each |
| 5 | What we do not claim | The scope sentence that also bounds ¶4 |

The "do not claim" paragraph is how a measurement paper survives novelty review. Name: no new algorithm, no
real-plant evidence, no dismissal of causal structure.

**Opening 1 — scene.** An operator sees one machine stopped and eleven alarms. The stopped machine is usually
the victim; the failure began upstream, and the record of where was never kept because scrap was counted at the
end of the line.

**Opening 2 — measurement gap.** Two papers reporting 0.72 and 0.81 on the same benchmark may differ mainly in
what their plants recorded. Benchmarks fix the observation set, so the variable that decides whether the task is
solvable is held constant and never reported.

## 3. Contribution statements

Measurement work sounds incremental only when written with algorithm verbs.

| Use | Avoid |
|---|---|
| measure, decompose, bound, localise, falsify, separate, quantify, establish | propose a novel framework, leverage, significantly improve, outperform, introduce, state-of-the-art |

Pattern: **claim + quantity + bound + pointer.** Each must be refutable [1].

> **C1** Pooled top-1 rises from 0.4595 to 0.5607 at half-recorded origin (+0.1012) and to 0.6952 under
> complete recording (§V-B, Fig. 3). *Refuted by a shuffled-station control scoring as high.*
> **C2** Six feature-family arms change pooled top-1 by at most 0.002, and onset-derived causal features by
> exactly 0.000 (§V-A, Table 3). *Refuted by one arm gaining 0.01.*
> **C3** On the failing families the root is the most deviant station in 0–7% of episodes, and a classifier
> over all channels reaches AUC 0.558 and 0.446 (§V-C, Fig. 2). *Refuted by a channel that separates them.*

## 4. Voice, tense, hedging

Active for anything we chose ("we froze the detector"); passive only when the actor is irrelevant ("episodes
were seeded from 40,000"). Present for standing claims and figures ("Figure 3 shows"); past for what we ran
("the ranker scored 0.4595"). Mixed tense within a paragraph marks an unedited draft.

| Evidence | Verb |
|---|---|
| A number in our table | "we observe", "we measure" |
| Same direction at both severity rungs, or across seeds | "we find" |
| A mechanism consistent with the numbers | "this is consistent with", "this suggests" |
| Anything outside the twin | "we cannot conclude", "we do not claim" |

One hedge per claim; "may possibly suggest" reads as having no result. Hedge strength should track the
evidence, not the author's nerves — hedges negotiate acceptance of a claim [4]. The objection "hedging
everywhere — what do you actually claim?" is answered with three falsifiable claims, not fewer hedges.

## 5. Terminology

Define once in Setup, then never vary; expand acronyms at first use in the abstract *and* again in the body
[2]. One word per object, even at the cost of repetition.

| Object | Canonical | Never |
|---|---|---|
| The 26 physical units | **station** | machine, node, cell (except "cellular" for topology) |
| Injected cause | **fault family** / fault | defect, failure, anomaly |
| Detector output | **anomaly**, **alarm**, **episode** | fault |
| Recorded origin | **attribution**, **attribution level** (0/25/50/100%) | traceability, provenance, localisation |
| Ground truth vs output | **origin station** vs **root cause** | prediction, hit rate |
| The two channels | **reject**, **defect** — distinct, never swapped | scrap (prose only), loss |
| Metric | **AUC** | accuracy, performance |

Four decimals for accuracies and AUCs, two for deltas, one rule for every CI bound; mixed precision in a column
reads as a copy error [5].

## 6. Limitations that build trust

Six items, 60–90 words each: (1) claim at risk — name it; (2) mechanism — why the design creates the risk;
(3) direction — which way it moves the number; (4) magnitude — our own sensitivity check; (5) remedy;
(6) residue — what holds in the worst case.

> C1 depends on station-level attribution being recorded. Our twin generates those records from the flow
> dictionary, so the label cannot be wrong the way a real MES label can. Real records would be noisier, which
> lowers 0.5607, not raises it. At 25% recorded origin the advantage shrinks to +0.0165 (0.4760, §V-D), so
> 0.5607 is an upper bound on the realistic benefit. A plant trial with audited scrap records would close
> this. The model-side null result survives regardless: no channel set improves with a better ranker.

**A limitation changes what the reader should believe and carries a number and a direction. An excuse
explains why the authors were inconvenienced** ("due to time constraints we could not…"). Test: delete the
sentence — does belief change? Tichy's rule, that threats are acceptable only if named *and reflected in
conclusions*, is that test [6]; USC adds the form (describe, justify, assess impact) [7]. Make it a numbered
section: simulator-only, oracle bound, single configuration, seed variance, label quality, metric choice.

## 7. Failed hypotheses

Never "we also tried X, which did not work." Five parts: (1) the hypothesis as it was held, plus the strongest
implementation of it; (2) the intervention, reproducibly; (3) the delta with interval and denominator; (4) the
mechanism that makes zero expected; (5) what the zero rules out — and what it does not.

> Onset-derived causal features were our strongest prior: if the root causes its neighbours' alarms, timing
> should identify it (as in [refs]). We added lagged and transfer-entropy features over the same windows and
> retrained; pooled top-1 changed by 0.000 (95% CI [−0.002, +0.002]). The candidate set is already all 26
> stations, so causal structure has no set to shrink and no signal the deviation channels lack. This rules out
> causal features *given these channels*; it does not rule out causal discovery, which we tested in a weaker
> form than [refs].

Part 5 is what stops a reviewer reading "causal features add nothing" as a field-level dismissal.

## 8. Editing checklist

**Paragraphs.** 1 One idea each; if the topic sentence cannot cover every sentence, split. 2 Topic sentence
first, in the reader's words. 3 150 words maximum; three sentences minimum outside lists. 4 Every ¶ in §I–§V
ends pointing at a number, figure, or section. 5 Delete any paragraph whose removal loses nothing.

**Sentences.** 6 No nominalisations where a verb exists ("we measured", not "measurement was performed").
7 Subject within the first eight words. 8 No "very", "quite", "fairly", "rather", "somewhat". 9 No
anthropomorphism — a ranker does not *want*, *believe*, or *decide*; ask what the system does, then say that
[8]. 10 One hedge per claim.

**Numbers.** 11 Four decimals for accuracies and AUCs, two for deltas, consistent intervals. 12 Every
percentage carries its denominator. 13 Lead every table with the honest level; mark bounds "upper bound".
14 Never show 0.6952 before 0.5607 — abstract, intro, results, or caption. 15 Name the baseline beside every
score (random = 0.038 over 26 candidates).

**Claims.** 16 Every abstract number appears in a table. 17 Every contribution forward-references evidence.
18 Every "improves" carries a delta and an interval. 19 Every limitation carries a direction and a residue.
20 Read the abstract alone — if it implies a new algorithm, rewrite sentence 5.

## 9. Five rewrites

| Weak | Revised |
|---|---|
| The model achieves good performance. | The ranker reaches 0.4595 pooled top-1 over 26 candidate stations, against 0.038 for random selection (§V-B). |
| We propose a novel framework for fault diagnosis. | We measure where a fixed pipeline loses accuracy as the plant records more per part. |
| Performance improved significantly with the additional channels. | Station-level accounting lifts pooled top-1 from 0.4595 to 0.5607 at half-recorded origin (+0.1012); at full recording 0.6638 (+0.2043, 95% CI [+0.191, +0.218]). |
| The model may possibly be limited by data quality due to the fact that features are noisy. | The ceiling is information, not capacity: on the failing families the root is the most deviant station in 0–7% of episodes, so no feature on these channels separates it. |
| Causal features were not helpful. | Onset-derived causal features change pooled top-1 by 0.000 (CI [−0.002, +0.002]); the candidate set is already all 26 stations. This tests a weaker implementation than [refs] and does not dismiss causal discovery. |

## Sources

[1] S. Peyton Jones, *How to Write a Great Research Paper* — https://simon.peytonjones.org/great-research-paper/
[2] IEEE Author Center, *Structure Your Article* — https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-the-text-of-your-article/structure-your-article/
[3] Nature, *Summary paragraph* — https://www.nature.com/documents/nature-summary-paragraph.pdf; *Formatting guide* — https://www.nature.com/nature/for-authors/formatting-guide
[4] K. Hyland, "Boosting, hedging and the negotiation of academic knowledge," *TEXT* 18(3), 1998 — https://doi.org/10.1515/text.1.1998.18.3.349; GMU Writing Center, *Hedges* — https://writingcenter.gmu.edu/writing-resources/research-based-writing/hedges-softening-claims-in-academic-writing
[5] NIST, *Writing with SI Units* — https://www.nist.gov/pml/owm/writing-si-metric-system-units; NREL, *numbers* — https://www.nrel.gov/comm-standards/editorial/numbers.html
[6] ACM SIGSOFT *Empirical Standards* — https://www2.sigsoft.org/EmpiricalStandards/; C. Wohlin et al., *Empirical Research Methods in SE* — https://www.wohlin.eu/esernet03-1.pdf; Feldt & Magazinius, *Validity Threats in ESE* — https://www.cse.chalmers.se/~feldt/publications/feldt_2010_validity_threats_in_ese_initial_survey.pdf
[7] USC Libraries, *Limitations of the Study* — https://libguides.usc.edu/writingguide/limitations
[8] *How to edit anthropomorphic language about AI*, *Nature Reviews Physics*, 2023 — https://www.nature.com/articles/s42254-023-00584-1
[9] J. Widom, *Tips for Writing Technical Papers* — https://cs.stanford.edu/people/widom/paper-writing.html; UNC Writing Center, *Scientific Reports* — https://writingcenter.unc.edu/tips-and-tools/scientific-reports/; Purdue OWL, *Avoid Common Pitfalls* — https://owl.purdue.edu/owl/general_writing/academic_writing/conciseness/avoid_common_pitfalls.html; U. Toronto, *Paragraphs* — https://advice.writing.utoronto.ca/planning/paragraphs/
[10] H. Glasman-Deal, *Science Research Writing*, 2nd ed., Imperial College Press
[11] Greenland et al., *Eur. J. Epidemiol.*, 2016 — https://pmc.ncbi.nlm.nih.gov/articles/PMC4877414/; *The importance of no evidence*, *Nature Human Behaviour*, 2019 — https://www.nature.com/articles/s41562-019-0569-7
