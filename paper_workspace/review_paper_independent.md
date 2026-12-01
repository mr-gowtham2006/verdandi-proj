# Independent Review — "From Alarms to Origins: Detection, Traceback, and the Traceability Ceiling in a Factory Twin"

Reviewer: independent (no access to repository, authors, or internal notes).
Basis: `paper/main.pdf` (`pdftotext -layout`), cross-checked against `paper/sections/*.tex` for exact wording.
Target: ICPHM/ETFA-class, 8 pages.

---

## 1. Summary

The paper builds a 26-machine SimPy discrete-event twin of a coupled production line, injects seven fault families at two severity rungs over 4,200 fault and 600 clean episodes, and freezes a detection stage so that only the traceback stage (which machine caused the episode) is measured. It reports that the modelling stack (teacher vote → 26-way LambdaRank) reaches 0.4595 pooled top-1, only 0.092 above a one-line "most deviant machine" heuristic, and that per-family separability analysis sorts the seven families into four regimes: categorical (breakdown), amplitude (bias/drift/spike), timing (delay), and absent (loss/quality). It then adds three per-station accounting counters (units lost, rejects traced to the producing station, defect suspects) that the twin computed internally but never exported, and reports that these raise pooled top-1 to 0.6638 under perfect attribution, 0.5607 under a "50% correct attribution" corruption, and that binary presence of the counters matches exact counts — which the authors read as evidence that the ceiling is observability, not modelling.

---

## 2. Strengths

- **The decomposition is genuinely controlled.** Detection, teacher, candidate set, folds, metric and label are held fixed while only the ranker's features or the plant's recorded observables change (§III-E). Very few RCA papers isolate "records" as an experimental variable; TwinFlow, SWaT and Tennessee Eastman all leave the recorded variable set fixed, and the paper correctly identifies this gap in §II-C/§II-D. That framing is the paper's real contribution.
- **The four-regime account (§IV-D, Table II) is a useful organising idea** and it is measured, not asserted: separability with the injected interval (upper bound), separability without it, most-deviant rate, and deployed top-1 are reported for all seven families. The observation that delay is separable at AUC 0.981 yet the root is the most deviant machine in 6% of episodes (median rank 13th, exactly chance) is a sharp and non-obvious distinction between "how far" and "when".
- **Unusual honesty about negative and self-undermining results.** The paper reports that binary presence equals exact counts (0.6636 vs 0.6638), that line-level aggregation destroys the gain (0.5169), that the gain is gone at 25% attribution (0.4760), that the accounting observable is "close to a station-level fault indicator", that the causal-feature result is implementation-bounded, and that delay is unsolved. Most submissions in this space would have buried all five.
- **Reproducibility posture is better than the norm:** commit hash, a 30-minute single-CPU full chain, seeded injection, episode-grouped and family-stratified folds, paired bootstrap, and a pinned-digest regression test for the "counters change no physics" claim. The claim that the counters add no random draws and leave replay digests unchanged is exactly the right way to make that argument.

---

## 3. Weaknesses

### W1. §IV-B, §VIII — "the model is not the lever" is refuted by the paper's own delay result, and the arithmetic reverses the headline.

§IV-D reports that "A per-family raw-window model reaches top-1 0.875 for delay (0.865 with 60 bins), so the signal is exploitable when the model sees the full response shape." That is a modelling change, on the same telemetry, with no new records. Pooling the Table II sensor-only column with delay at 0.875 instead of 0.323 gives **(0.887+0.588+0.562+0.578+0.875+0.138+0.140)/7 = 0.538**. Pooling the 50%-attribution column with the same substitution gives **0.636**. The paper's headline data-engineering gain is 0.5607 and its own measured, already-implemented modelling fix alone reaches 0.538 — i.e. 97% of the accounting gain, with no new column — and 0.636 when combined.

The conclusion states flatly: *"The ceiling was not the model. It was the column the plant never wrote."* The abstract states *"Machine identity, causal features and wider candidate sets fail to move the ceiling."* Both are global claims drawn from evidence that is family-conditional (six feature-group ablations over one teacher-share representation). For 1 of 7 families the ceiling demonstrably **is** the model, and that family is 14% of the battery. Why the paper does not simply run the family-conditional pipeline it has already half-built (classify family → family-specific ranker) is the single largest omission in the submission, and it is cheap: the 0.875 number exists.

### W2. §V-C — the "50% correct attribution" operator preserves the argmax, so the ladder measures dilution, not mis-attribution.

"we keep half of each station's events at the true station and scatter the other half uniformly over the 26 machines". Under this operator the true station retains 0.5 + 0.5/26 ≈ 0.519 of its own events plus scatter, while any other station receives ≈ 0.019. **The ordering of stations by event count is unchanged in expectation.** A one-line "argmax of accounting counts" rule would therefore recover the root under this corruption almost perfectly. This is consistent with the paper's own finding that binary presence equals exact counts, and it is exactly why the "realistic" regime is not realistic: it dilutes magnitude and never flips the identity.

A genuinely realistic mis-attribution model must let a wrong station out-count the root (a scanner with a systematic bias, confusion between part families that look alike, a station that over-reports on rework). The neighbour-scattering variant (0.557) and neighbour-only worst case (0.541) also preserve the argmax, so they are not the adversarial case either. The degradation ladder's x-axis is "fraction of events retained at the true station", not "traceability quality", and the two are not interchangeable. As written, 0.5607 is the accuracy of a near-tautological feature under a benign corruption, presented as a realistic operating point.

### W3. §V-A, §V-D — the accounting counters are close to direct observations of the injection, i.e. label leakage under a corruption operator.

The paper concedes "The observable is therefore close to a station-level fault indicator, not an inference from magnitudes", which is creditable, but it does not follow the concession to its conclusion. §III-A defines the quality family as "quality raises the origin's reject rate", and §V-A defines the defect counter as "the number of suspect units produced while a quality window is active at that station". The counter is the fault mechanism, observed. Similarly the loss family "drops sensor samples and condemns held parts" and the `lost` counter is "the number of units dropped at that station". The jump from AUC 0.547 → 0.994 for quality is therefore not evidence that traceability fixes diagnosis; it is evidence that observing the fault mechanism at station granularity localises the fault, which is close to definitional.

In a real plant, scrap is confounded: several stations produce scrap for unrelated reasons, the culprit is frequently not the largest scrap producer, and quality outcomes arrive late and incomplete. Nothing in the paper tests that condition. The experiment needed is a battery in which scrap is generated by an independent process at non-root stations — if the gain survives, the claim is real; if it collapses, the paper is measuring its own injection.

### W4. §III-C, §III-E — stage-2 is never conditioned on retrieval, and the end-to-end number is an undefined range.

"It is not end-to-end. An end-to-end run that composes the detector with the ranker scores 0.432–0.436 pooled top-1." All 4,200 fault episodes are scored at stage 2, including the ~840 (20%) that the frozen detector never retrieves. So the headline 0.4595 and 0.5607 are measured partly on episodes the deployed system would never surface, and no conditioning on retrieval is reported. That is a live confound: if retrieved episodes are systematically easier (as the 0.436/0.4595 ≈ 0.95 ratio against a 0.800 retrieval rate implies), stage-2 numbers overstate deployed accuracy, and if they are harder, the paper understates detection's cost.

Worse, the composition rule for 0.432–0.436 is never stated: is an abstained episode counted as wrong? Which arm varies to produce the two endpoints? A two-endpoint range with no named cause is not a result, and it appears in the abstract.

### W5. §V-C — the reported confidence interval excludes the replication's own effect size.

Seed 0: 0.5607 − 0.4595 = **+0.1012**, 95% CI [0.0900, 0.1124].
Seed 1: 0.5488 − 0.4645 = **+0.0843**.
0.0843 < 0.0900, the lower bound of the stated interval. The interval therefore cannot be a valid interval for the effect: it excludes the paper's own second draw. "The effect replicates" is true of sign only; the magnitude moved outside the reported uncertainty, which is the one thing a CI is supposed to prevent.

The replication paragraph is also internally inconsistent. It reports "0.5488 at 50%; loss/quality move 0.150/0.140 to 0.772/0.893." In seed 0, the 50% values are 0.472/0.417 and the *perfect-attribution* values are 0.750/0.913. 0.772/0.893 match the perfect-attribution regime, not the 50% regime that the sentence is about. Either the sentence reports the wrong row or the numbers are wrong; a reader cannot tell which, and the per-family 50% replication — the thing the paper most needs to show — is not actually given.

### W6. §VI — the selective gate does not compose with the paper's own headline, and its coverage is not end-to-end.

Three problems. (a) "It is calibrated on the deployed ranker, not on the 50%-attribution model, and we do not claim that the same threshold transfers." So the operational number (0.70 at 0.61 coverage) is never evaluated on the model the paper actually advocates (0.5607), and gate + accounting is explicitly not run: "we do not combine them here." That combination is the obvious and cheap experiment and it is left undone. (b) Coverage 0.611 is over faulted episodes only; true end-to-end coverage is 0.611 × 0.800 ≈ 0.489, which is never stated even though §VI says "true end-to-end coverage is lower". (c) "accuracy of 0.697–0.702" is a range whose endpoints are attributed to "the feature arm and the split realisation" without saying which value belongs to which — untraceable numbers.

### W7. Table I — the baseline set is thin and one of its members is oracle-timed.

- **No first-onset heuristic.** The paper includes "Last alarm" (0.096) but not "first alarm", which is the standard process-industry heuristic and, under propagation, the one that has any chance of pointing at the origin. Last-alarm is a strawman: it is structurally biased toward downstream victims, which is the exact phenomenon the introduction describes. Its 0.096 is suspiciously close to random for a plausible heuristic, and the omission looks motivated.
- **No learned baseline of a different class.** No 1D-CNN/TCN over windows, no autoencoder residual ranker, no Granger/TE *ranker* (transfer entropy appears only as features, where it changed the result by exactly zero), and no message-passing GNN over the material-flow graph — which the paper admits is "a missing comparison" but is the standard method in this literature and the reason readers will doubt the ablation sweep.
- **The "one-line heuristic" is oracle-timed.** The most-deviant baseline (0.368) "use[s] the injected fault window" and normalises against a clean prefix. So "only 0.092 above a one-line heuristic" compares a deployable pipeline to a non-deployable oracle. §VII concedes this ("the 0.368 most-deviant baseline is therefore optimistic") but the abstract and §VIII still use 0.092 as the headline framing of model parity.

### W8. §IV-B — "six ablation arms" are six feature-group removals, not a model search; the paragraph mixes undefined metrics.

Every one of the six arms varies the same teacher-share/direction/onset/identity representation. That is evidence that *this feature set* is saturated, not that models do not help — a category error given the delay result (W1). The paragraph then becomes unreadable: "Two rerank variants reached 0.667 and 0.665 votable top-1 against a 0.70 bar" introduces an undefined metric ("votable top-1") and an unexplained threshold (0.70) that appear nowhere else; and "path features and conformal sets also failed (0.000–0.062; ∆ = 0.000; recall 0.23–0.34)" is three different quantities from three different scales in one parenthesis with no table. A reader cannot verify any of it.

### W9. §VII, §VIII — the "three-test observability audit" is n=1 and two of its three tests give the wrong answer on the paper's own data.

Test 1: "train a classifier to separate the root from the other candidates on the telemetry; if the AUC is at chance, no ranker will fix it." The paper's own loss/quality raw-window AUCs (0.497, 0.484) come from one 180×8 z-scored window with one classifier; that is a statement about a probe, not about all rankers, and the paper has no experiment that varies the probe for those families. Conversely delay has AUC 0.981 and a deployed ranker at 0.323, so AUC does not predict the ranker ceiling in either direction.
Test 2: "count how often the root is the most deviant machine; if it is at chance, the deviation features are not evidence." Delay sits at 0.06 most-deviant — the audit would have told a plant to stop on delay, which the paper then shows is fully solvable (0.875).
So the audit, offered as the paper's practical deliverable ("The audit takes hours and decides whether to buy a model or a sensor"), would have produced two false negatives on the data used to derive it. It is also never validated on a second topology, a second sensor set, or any plant. Presenting an unvalidated n=1 heuristic as a decision procedure is overreach; it should be demoted to a hypothesis.

### W10. §VII — the only real-data experiment is a failure, and it is buried in threats-to-validity.

"The December 2015 SWaT release [30] fired on all 35 reconstructed attack segments (median latency 0 s) but at point-wise F1 0.113 (precision 0.060, recall 0.999) and a clean-fire rate of 1.000 against 0.032. Recall transfers; calibration does not." A detector with clean-fire 1.000 and precision 0.060 is not a detector; it fires on everything. Yet the abstract's first empirical claim is "Detection is not the bottleneck". Detection is *frozen as an assumption* for the entire paper, and the single external contact point shows that assumption failing on real data. The honest inference is not "recall transfers" but "the detection stage does not transfer, so the paper has no validated component on real data". This belongs in the abstract's limitations, not in a closing threats paragraph.

### W11. §III-A, Table II — per-family precision exceeds the sampling resolution, and there are no per-family intervals.

300 episodes per family per rung gives n=600 per family; the binomial 95% CI is roughly ±0.028 at p≈0.14 and ±0.040 at p≈0.42. Table II reports per-family top-1 to three decimals with no intervals at all, so readers will over-read differences that are pure noise: bias 0.588 vs 0.585, spike 0.578 → 0.575 (a *decrease* under accounting), drift 0.562 → 0.572, delay 0.352 vs 0.335. Even the headline family pair, loss 0.472 vs quality 0.417, is ~1.4σ apart and is reported as "3.4× and 3.0×" without acknowledging overlap. There are 14 family×rung cells and no multiplicity control. Per-machine sampling is ~11.5 episodes per machine per family-rung, which cannot support any per-machine statement, yet the text makes several.

### W12. Abstract, §IV-C, Figures 2–4 — "at chance" overstates a statistically significant deviation, and the figures are not readable.

The abstract says loss/quality separability is "0.568 and 0.547, at chance (0.497 and 0.484 for raw windows)". 0.568 with CI [0.543, 0.591] excludes 0.5: it is significantly *above* chance. The paper's own gloss ("The intervals sit just above 0.5, which is what a classifier fitting noise looks like") is a defensible interpretation, but the abstract's "at chance" is a stronger factual claim than the data supports, and it is load-bearing for the central absence-of-signal argument. The honest phrasing is "0.57, far below usable". Separately: Fig. 2 and Fig. 3 x-axis labels are rotated into illegibility ("los s / lity / ay / ft / e / bia / s / n / ow / akd / bre"); Fig. 3's plotted values (0.92, 0.87, 0.87, 0.88, 0.88, 0.99, 1.00) do not match the values quoted in the text (0.818, 0.874, 0.878, 0.981, 1.000) and the discrepancy is unexplained; and Fig. 4's caption states "Blue keeps station identity; grey loses it" while the 25%-attribution bar (0.476), which keeps identity, is coloured as identity-lost.

---

## 4. Scores

| Dimension | Score (1–10) | One sentence |
|---|---|---|
| Novelty | **4** | Treating attribution coverage as an ablatable experimental variable is a real and under-served idea, but the executed manipulation reduces to "add the label as a feature", and the audit that would have been the novel deliverable is never validated. |
| Technical soundness | **4** | The pipeline is carefully held fixed and the arithmetic checks out, but the central model-vs-records inference is contradicted by the paper's own delay and per-family numbers, the corruption operator preserves the argmax, and the reported CI excludes the replicated effect. |
| Empirical rigour | **4** | 4,200 seeded episodes with episode-grouped folds and paired bootstraps is better discipline than most work here, yet there is one simulator, one topology, two draws, no per-family intervals, no family-conditional baseline, and no conditioning of stage 2 on retrieval. |
| Clarity | **5** | The prose is disciplined and the four-regime story is easy to follow, but undefined metrics ("votable top-1", the 0.70 bar), unexplained ranges (0.432–0.436, 0.697–0.702), and an unreadable ablation paragraph undercut it. |
| Significance | **4** | The "records, not models" message is worth making and the degradation ladder is a useful artefact, but as delivered the demonstration is n=1 and simulated, and the framing overreaches past what the experiments support. |
| Reproducibility | **6** | Commit hash, 30-minute CPU chain, seeds, deterministic LightGBM and digest-pinned physics tests are strong, held back only by absent per-episode artefacts in the paper and no environment/container specification. |
| Positioning | **5** | Related work is current and the gap versus TwinFlow/SWaT/TEP is correctly identified, but the closest benchmark is cited rather than used, and the baseline set is weaker than the literature the paper positions against. |
| Presentation | **4** | Broken figure axes, a caption whose colour key is wrong, a table with no intervals, and an abstract leading with numbers the body partially retracts. |
| **Overall** | **4.5 / 10** | |

---

## 5. The five hardest questions, and the evidence that would answer each

**Q1. Run the family-conditional pipeline you already half-built — classify the family, then apply the per-family ranker, including the raw-window model that reaches 0.875 on delay — on the sensor-only battery. What is pooled top-1, and with what interval?**
Evidence: a single pooled number with a paired bootstrap CI, plus the family-classification confusion matrix showing the gain survives imperfect family labels. My prediction from Table II is ≈0.53 sensor-only and ≈0.63 at 50% attribution, which would make "the ceiling was observability" untenable as stated. Nothing short of this number settles W1.

**Q2. Under an attribution operator that can make a non-root station out-count the root, does 0.5607 survive?**
Evidence: a corruption model with a confusion matrix keyed to part similarity or a station-level scanner bias, tuned so that in at least 20–30% of episodes the argmax of accounting counts is *not* the root; report the ladder under it. If the gain collapses there, the paper's realistic regime is shown to be optimistic by far more than the stated 0.004–0.020, and the headline must change.

**Q3. Are the counters an observation of the fault or a re-statement of the injection?**
Evidence: a battery in which scrap/reject/quarantine events are generated by an independent, confounded process at several non-root stations, uncorrelated with the injected fault. Report (a) the accounting gain under confounded scrap, and (b) the correlation between the root's counter magnitude and the injected severity. If (a) collapses, the contribution is "observing the mechanism localises the fault", which is true and nearly vacuous.

**Q4. What is stage-2 top-1 on the 3,360 episodes the detector actually retrieves, and what exactly is the end-to-end composition rule behind 0.432–0.436?**
Evidence: top-1 conditioned on retrieval with a CI, the retrieved-vs-missed accuracy split (are missed episodes easier or harder?), and one fully specified end-to-end number stating whether an abstained episode counts as wrong and which arm produces each endpoint of the range.

**Q5. Does the three-test audit predict out of sample, on a structurally different plant?**
Evidence: a second twin with a different topology, a different sensor set, and at least one family whose root is not the maximum of any accounting counter; report whether the audit's three tests correctly predict which families a ranker can solve, and the between-draw distribution of the 50%-attribution delta over ≥5 battery draws (seed 1's 0.0843 already falls outside the seed-0 CI, so the current interval is demonstrably too narrow).

---

## 6. Verdict

**Borderline** (leaning weak reject as currently framed).

The paper does something valuable and unusual: it isolates "what the plant records" as an experimental variable, reports a large battery of seeded episodes with disciplined folds and bootstraps, and is candid about the results that undermine its own story — binary presence equals exact counts, line-level aggregation destroys the gain, the counters are close to a fault indicator, delay is unsolved. Those are the marks of a paper worth reading, and the four-regime account of *why* traceback fails is a real contribution that I would cite.

But the central claim does not survive the paper's own numbers. The conclusion asserts "The ceiling was not the model. It was the column the plant never wrote", while §IV-D reports that a per-family raw-window model — a modelling change, on the same telemetry — reaches 0.875 on delay where the deployed ranker reaches 0.323. Pooling that single measured result into the Table II columns gives 0.538 sensor-only and 0.636 at 50% attribution, i.e. the available modelling fix is worth roughly as much as the entire data-engineering intervention, and the two compose. The "50% correct attribution" regime, meanwhile, scatters events uniformly, which leaves the true station with a 27× count advantage over any other station: the operator dilutes magnitude and never flips identity, so it cannot discriminate between a ranker that reads station identity and one that reads the label. And the reported CI [0.0900, 0.1124] excludes the replication's own effect (0.0843), so the uncertainty as stated is not the uncertainty of the claim.

None of these defects requires new infrastructure to fix — the delay model is already built, the family-conditional arm is a loop over existing code, the corruption operator is a parameter change, and the replication inconsistency is an editing error. That is why I stop at borderline rather than reject: this is a paper that could be repaired in one revision cycle, and the repair would be informative either way. But if the family-conditional arm reproduces ≈0.63 at 50% attribution, the thesis "the ceiling was observability, the fix was data engineering" is false as a general statement, and the paper must be reframed as a decomposition — *both* records and modelling were binding, and the paper can say which was binding for which family — rather than as a verdict. I would accept a reframed version that reports the family-conditional arm, an argmax-flipping attribution operator, per-family intervals, and a demoted (or second-topology-validated) audit. I would not accept the current framing, whose headline sentence is contradicted one section earlier.

---

## 7. Three revisions, ranked by value

**R1 (decisive). Make the family-conditional pipeline a first-class, deployable arm and reframe the contribution as a per-family decomposition.**
Add one row/column to Table II for "family-classifier → per-family ranker", including the raw-window delay model already measured at 0.875, and report pooled top-1 for sensor-only, +accounting at 50%, and +accounting at perfect attribution. This converts the paper from a claim that modelling is exhausted (false) into a claim that *which* lever binds is family-dependent (true, interesting, and defensible). It also repairs the abstract, §IV-B and §VIII in one move, because the honest headline becomes something like "records fixed two families; modelling fixed a third; the rest were already solved", which is a better paper than the current one.

**R2 (decisive). Replace or supplement the uniform-scatter operator with one that can flip the argmax, and say plainly what the current ladder measures.**
Add an attribution model with systematic bias — part-similarity confusion, a station that over-reports, or a rework-path confusion keyed to the topology — tuned so the root is not the count-argmax in a stated fraction of episodes. Report the ladder under it. In the same edit, state in §V-C that uniform scattering preserves station rank, so 0.5607 is an upper bound on realistic traceability rather than a realistic operating point. This is the difference between a number that means something to a plant and a number that means something to a reviewer.

**R3 (necessary). Fix the inferential and presentational furniture so the numbers can be checked.**
Specifically: per-family CIs in Table II (n=600 ⇒ ±0.03, which will retire several 3-dp comparisons); ≥5 battery draws with the between-draw spread of the 50%-attribution delta, replacing the CI that currently excludes its own replication; a corrected replication paragraph that reports the 50% per-family values it claims; a defined end-to-end composition rule and a single end-to-end number; stage-2 conditioned on retrieval; definitions for "votable top-1" and the 0.70 bar; readable figure axes and a corrected Fig. 4 colour key; and either a second-topology validation of the audit or its demotion from "the practical lesson" to a stated hypothesis. This is unglamorous but it is what lets a reader trust R1 and R2 when they land.
