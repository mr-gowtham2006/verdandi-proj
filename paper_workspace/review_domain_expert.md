# Domain review (PHM / industrial AI)

**Manuscript:** *From Alarms to Origins: Detection, Traceback, and the Traceability Ceiling in a Factory Twin*
**Snapshot:** `paper/main.pdf`, md5 `fccd0c71b04cd475b8ba9cd6699924e2`, 8 pp., built 2026-12-01 18:35 IST; `paper/sections/*.tex`.
**Reviewed as:** a PHM reviewer, not a copyeditor. I re-ran the paper's probes and wrote one new probe.
**One-line verdict:** the measurement discipline is better than the venue median and the attribution ladder is real, but the abstract's central claim is falsified on the authors' own data by a feature that a PHM reviewer would have specified from memory.

---

## 0. The finding that governs everything else

I re-derived the two "absent" families from the raw battery instead of from the paper's 24-summary feature space, and added the oldest statistics in sensor validation: **the fraction of consecutive samples that are unchanged** (stuck / frozen sensor, "stale-hold run"). It uses one recorded channel, no clean prefix, no injected fault interval, no labels, and no fitted model. Argmax over 26 machines:

| Probe (seed 0, 600 loss episodes) | Pooled top-1 |
|---|---|
| Paper's deployed ranker, loss family | **0.138** |
| Paper's separability AUC (24 summaries, oracle window) | 0.568 |
| **`stale(m) = frac_t[obs_m(t) == obs_m(t-1)]`, t ≥ 120, argmax** | **0.870** |

Reproduce: `PYTHONPATH=. python3 paper_workspace/probes/domain_expert_stale_probe.py` (script written to `paper_workspace/probes/`; ~40 s, 600 episodes). The same statistic is at chance for quality (0.047), so it is a specific signature, not a family-agnostic artifact.

Why it exists: `src/twin.py:1023` injects the loss fault as `val = obs_row[t-1]  # drop: stale-hold`. The fault *does* leave a station-level trace — it destroys the channel — and the paper's 24 summaries (mean/max/std per channel) are, by construction, blind to it. The raw-window probe does not rescue this either: a GBDT over 1440 independent flattened bins cannot construct a run-length interaction from 600 episodes. So the 0.497 "raw window" AUC is a statement about that estimator, not about the information content of the window.

Two sentences this directly contradicts:

> "There is no machine-level signature in the telemetry to rank." (`regimes.tex`, *Absent*)
> "No ranker, feature set or calibration we tested recovers a distinction the telemetry does not contain." (`introduction.tex`)

The second is true as hedged ("we tested"). The first is false. And the abstract's "Loss and quality are not hard to model; they are unrecorded" is, for loss, exactly backwards: it is recorded, and it is trivially modellable once you keep a per-machine feature.

**The repo already knew this and then lost it.** `src/window_dataset.py:16` records a 2026-11-09 "LEAKAGE CORRECTION": `stale_hold_run` and `reject_flag_count` were *banned* from the feature path as "proven GT-anchored (clean rows exactly constant)". The ban was justified — `src/dataset_export.py:583` computes `row["stale_hold_run"] = int(stale_counts[root_idx])`, i.e. indexed by the ground-truth root. The correct repair is not to delete the statistic but to compute it *per machine* (26 columns, as above, no GT index). That repair was never made, and the paper inherited "absent" from an over-correction. This is the single most important thing to fix, and it is a one-day change.

**Second-order consequence for the counter story.** Because the feature exists, the loss half of the "traceability ceiling" is not about traceability at all. Net effect on the headline, using the paper's own per-family weighting (7 families, 600 each):

`pooled ≈ 0.4595 + (0.870 − 0.138)/7 = 0.564`

That is +0.105 from **one training-free feature built from channels the plant already exports**, against +0.1012 for the three accounting counters at 50% attribution. The paper's central comparison — "the entire modelling stack buys 0.092, the records buy 0.101" — currently has a third arm at +0.105 that requires no MES work at all.

**Third: the accounting observable has a hole the paper reports as a physical ceiling.** `lost_by_machine` is incremented in only two places (`src/twin.py:1025`, `:1149`), both in the generic line process. `_asm_mid_process` (ASM0/ASM1/ASM2/RWK0) and `_insp0_process` do not increment it. Measured availability:

| counter | root nonzero | mean firing stations |
|---|---|---|
| `lost` (loss family) | **0.710** | 0.71 |
| `reject` (quality family) | **0.033** | 0.03 |
| `defect` (quality family) | 0.907 | 0.99 |

The zero-`lost` episodes are exactly ASM1 (30), ASM2 (29), ASM0 (26), RWK0 (20) plus late onsets. So "perfect attribution" for loss is silently missing ~18% of episodes because of an exporter gap, and the reported loss ceiling 0.750 decomposes as `0.71×1.000 + 0.29×0.138 = 0.750` — the counter is a perfect indicator when present and absent when not. Also: of the "three counters", `reject` fires on 3.3% of quality episodes and carries almost no information. The paper's "three per-station accounting counters" is really one counter, one near-empty column, and one inert column.

These three facts change the answers to Q1–Q5. I give them below on their merits.

---

## 1. Is the thesis defensible? Does the paper separate the two levers?

**The separation is the strongest part of the paper; the scope of the thesis is not.**

Evidence that the levers are genuinely independent, and it is good evidence: adding the counters moves loss/quality by 3.0–3.4× and moves delay by 0.012 (`0.323 → 0.335/0.352`); the delay head moves delay only. That 2×2 — records help the record-starved families and not the timing family, a timing model helps the timing family and not the others — is measured in both directions. A reviewer should credit this. It is more than most RCA papers do.

What is not earned:

1. **"Capacity" was never tested.** Six arms inside one LightGBM over 36 tabular columns plus a per-family LightGBM on flattened bins. No sequence model, no message passing, no state-space model. The paper says so honestly in §VII ("a learned message-passing model remains a missing comparison") but the abstract and conclusion still say "not model capacity." The defensible form is "not any model class we tried, over these features." For a PHM audience, "we did not try a TCN on the 180×8 window" is a visible omission — that is the default tool for signature analysis.
2. **Loss is misdiagnosed** (§0). Two families were claimed absent; one is not.
3. **Delay's lever is not "the model", it is the representation plus oracle family routing.** `delay_model.py` trains on the 600 delay episodes only. The 0.875 is a *family-conditioned* specialist; the pooled 0.538 lift assumes you already know which 600 episodes are delay. The paper never states that routing assumption, on the same page as contribution 3 promising bounds are labelled. Fold in a real family classifier and the honest pooled gain is smaller; the repo has `src/family_head.py`, so this is measurable today.
4. **The delay head is not deployable in the form shown.** 1440 features, 600 episodes, 26 classes, no confidence interval on 0.875, evaluated retrospectively over the whole post-calibration window. That is a signature-analysis demonstration, not a timing estimator. The gap the paper should name is "summary statistics destroy arrival order," which is a *feature* claim, not a model claim.

**Verdict on Q1:** the two-lever decomposition is now defensible and is the paper's best structural idea. The sentence "for loss and quality, the ceiling was observability" is defensible for **quality only**. For loss the ceiling was the feature set. The thesis should be restated as: *one family was absent from the telemetry (quality, because quality is observed at a single inspection point, not at the producing station); one was present as a sensor-validity signature the ranker could not express (loss); one was present only in arrival order (delay).* That version is both true and more interesting, because it names three different industrial fixes instead of one.

## 2. Is the four-regime taxonomy a contribution?

As written: **a description of the authors' own injection mechanism.** The mapping is circular — the twin injects `obs + Δ` (amplitude), `DOWN` (categorical), `+cycle steps` (timing), `sample drop` (absent). Of course the regime matches the injection. A taxonomy whose cells are defined by how the generator perturbs a variable is a property of the generator, and one of its four cells is empirically wrong (§0).

What would make it a contribution — three things, in order of value:

1. **Replace the four labels with a three-level identifiability ladder that is measurable and useful:** (i) *present in the signal* → oracle-window AUC; (ii) *present in the deployed feature set* → most-deviant rate and ablation deltas; (iii) *recoverable without oracle timing* → deployed top-1. The interesting content is the *gap between levels*, and the paper already computes every rung. Delay is (i) high, (ii) chance, (iii) low. Loss is (i) chance *under the authors' summaries*, (ii) chance, (iii) chance — and would be (i) high with a staleness feature, which is the point: the ladder tells you *which* lever to pull and the current label does not. That is a genuine methodological contribution and it costs no new experiments.
2. **Make the regime assignment operational at serve time.** The current first test ("train a classifier to separate the root from the others on the telemetry") uses the injected fault interval (`regimes.tex`: "the result is an upper bound on separability given perfect timing, not a deployable score"). So the audit the paper offers a plant ("We close with an audit a plant can run") has a first step a plant literally cannot run. Either give a deployable proxy (rolling-window separability against a robust baseline, no clean prefix) or demote the test to "offline, after you have labelled history."
3. **Show it transfers.** One generator, one topology, seven families, one parameter per family. A taxonomy that does not survive a second generator is a naming convention.

## 3. Is the second-configuration replication enough?

**No — it is a sensitivity check, not a replication.** It varies nuisance parameters inside the same instrument: same 26 machines, same graph, same cycle times, same seven families, same injection code, same metric, same ranker. "Rebalanced BUFs + seed 1" answers "is the effect knife-edge on one buffer configuration?" It does not answer any external-validity question, and the section heading *Replication* plus "The effect replicates" will read to a PHM reviewer as a claim about robustness the experiment does not support. Rename it "sensitivity to buffer allocation"; it is still worth keeping.

Also: the paper reports the seed-2 accounting numbers but **omits the seed-2 raw-window probe**, which is in its own ledger (CL49) and which *undercuts* its thesis: loss AUC `0.531 [0.509, 0.555]` in config 2, a CI that excludes 0.5. That is the paper's own evidence that the loss signal is detectable once you leave the summary feature space — reported nowhere in the text. Selective reporting of a negative-for-the-thesis result is the one thing I would not expect from this manuscript; fix it before a reviewer finds it.

**Minimum external-validity evidence a PHM reviewer would demand**, cheapest first:

1. A **second topology** that changes the graph shape, not the buffers: serial line (no rework loop), a different fan-in, a plant with *two* inspection points. The twin already supports variants (`src/config.py:413` variant gate).
2. A **real dataset with station-level quality labels.** There is an obvious candidate the paper does not mention: the Bosch Production Line Performance data (station/line columns, per-part reject labels, ~1.8M parts). The paper's central claim is "quality is unidentifiable at station level without genealogy" — that is *directly testable* on real data, and it is the claim that would survive without the twin. This single experiment would do more for the paper than three more seeds.
3. **Nuisance realism:** background scrap at non-root stations, multi-root episodes (the twin supports it; the battery does not), onset-unknown normalisation.
4. **A competing method** on the same folds (one GNN, one sequence model).

Seeds are the least valuable of these. Three seeds of one generator is still one graph.

## 4. Is the 50% attribution model credible?

It is a **uniform memoryless symmetric noise channel over a zero-background observable**, and the paper's own framing ("the headline is an upper bound on a synthetic corruption") is right. Ranked by how much each idealisation matters:

1. **Zero background (largest).** `lost`/`defect` are exactly zero at every non-root station in every episode, including all 600 clean episodes (I checked: mean firing stations = 0.00 for clean, bias, drift, spike, breakdown, delay). So the observable is not a disambiguation task, it is "find the only non-zero cell in a 26×3 matrix." The paper half-admits this via binary-presence == exact (0.6636 vs 0.6638) and calls it "close to a station-level fault indicator"; the code is stronger than the admission: it *is* one, with zero false positives. Add 1–5% background scrap and the experiment becomes about attribution instead of lookup.
2. **No latency.** Counters are episode totals, constant across steps (`src/dataset_export.py:660`). In a plant, the reject is confirmed at end-of-line inspection and often after rework — tens of minutes later. The paper's 0.5607 is therefore a *retrospective-within-episode* number and should be labelled as such. This is the first question an industrial audience asks ("when do I know?"), and it is unanswered.
3. **One error model for three observables of very different reliability.** "Lost units are known from material conservation" — a conservation count does not need a scan at all, so corrupting it at 50% is unrealistic; `defect`/`reject` attribution is the unreliable one. Per-counter error models (e.g. lost ≈ 2%, reject ≈ 20%, defect ≈ 40%) would raise the loss arm and lower the quality arm and give a much better plant-facing result.
4. **Rejects move, they never disappear.** `perturb()` keeps every event and only reassigns it. Real scans are *missing* (no record), which the authors' model never represents. With zero background, missingness is actually benign (the root keeps some non-zero count), which is itself a symptom of idealisation #1.
5. **Topology-aware version is included — credit it, but it does not fix identity.** 0.557/0.541 vs 0.5607 is a 0.4–2.0 pp correction. Real mis-scans correlate within a batch/shift/part type and are systematic per station (one station's scanner is bad all month). A per-station bias term (some stations over-, some under-report) is the missing axis that changes the *ranker's* behaviour rather than just the counts.

**The headline is still an upper bound on a synthetic corruption, but the fix is not a better number — it is a curve.** The paper has `exact / 50 / 25` plus line-level and binary. It should report the **crossover point**: the attribution coverage at which the accounting advantage over the sensor-only ranker vanishes. From the three points in hand it is between 25% and 50%; my estimate from the ladder shape is ~30–33%. That number — "genealogy coverage below ~1/3 buys nothing" — is the industrially actionable statement, and it is one sentence away from data they already have. Leading with "50%" instead of the crossover is choosing the less informative of the two available summaries.

## 5. Accounting observable: legitimate record or label leak?

**Legitimate in kind, leak-shaped in this implementation.** Both halves need saying.

In kind: station-level scrap, reject and quarantine counts are ordinary MES/quality records; the paper's citations ([20], [21], [23]) are the right ones. Every plant that does yield analysis has some version of this. The paper is right that the omission from the twin was a schema choice.

In this implementation, four properties make it a label pointer rather than a measurement:

- **Root-only by construction.** `_loss_at(fx, t)` and `_quality_rate(shared, t, name)` are non-zero only at the faulted machine, so the counter is a deterministic function of the label plus an RNG draw.
- **Zero background** (all families except loss/quality: 0.00 firing stations; clean episodes: 0.00).
- **No nuisance causes** — real defect counts have causes other than the injected fault (setup, material lot, operator, upstream supplier), which is exactly what makes yield attribution hard.
- **Root-anchored feature ancestry** — the same statistic was previously banned as GT-anchored (`src/window_dataset.py:16`), which is evidence the authors themselves consider this family of feature borderline.

**How to frame it for an industrial audience.** Stop calling it "traceability" and call it what it is: **station-level genealogy**. Then the claim becomes precise and defensible:

> The plant records quality at the inspection point (ASM2), where every upstream origin looks identical; localising a quality fault therefore requires genealogy at the *producing* station. Given genealogy at coverage c, traceback improves by Δ(c); below c*≈1/3 it does not.

That is a real manufacturing-systems statement (born-on vs inspected-at traceability), it explains why `reject` at the sink is useless (fires on 3.3%) while `defect` at the origin is decisive (fires on 90.7%), and it maps onto the twin's own routing rule in `_quality_rate` (only ASM2/RWK0/A9/B9 route rejects). The paper is one paragraph away from this framing and should take it. Then add the three missing measurements — counter precision at non-root stations, per-counter error models, latency — and the leak objection largely dissolves because the claim becomes about **coverage and latency of a real record**, not about a perfect flag.

## 6. Benchmark vs diagnosis: should the paper be repositioned?

**Yes, reposition — but not yet as a benchmark paper. As an instrument + protocol paper with the diagnosis result as its first use.**

Why the benchmark angle is the stronger long-run contribution: the durable artifact is the *protocol* (coverage × error model × family × regime), and the paper's best sentence is already the benchmark pitch — "a benchmark without attribution coverage cannot separate method from data." Nothing in the current literature varies this axis (they cite TwinFlow and note it has no such variable). That is a real gap.

Why it cannot be sold as a benchmark yet: a benchmark paper is judged on (a) competitor methods, (b) adoption friction, (c) release. This has zero non-LightGBM methods on the harness, no DOI, no versioned release, and its own numbers are marked `needs-rerun` in the authors' ledger for detection. Submitting "we built a benchmark" with no baselines from others invites the obvious rejection.

**Concrete recommendation.** Keep the 8-page conference paper, retitle around the protocol, and restructure in this order:

1. **§1 The protocol** (1 page): attribution coverage `c`, per-counter error model, family × regime, single/multi-root, and the metric definition with `n`. This is the contribution; lead with it.
2. **§2 The instrument** (1 page): twin, spec table (machines, cycle times, buffers, fault parameters) so a third party can rebuild it.
3. **§3 Results as a case study** (2.5 pages): the ladder, the crossover `c*`, the binary==counts result (best single result in the paper — keep it prominent), and the corrected regime ladder from Q2.
4. **§4 The audit** (0.5 page): three tests, with the first one made deployable.
5. Release: tagged repo + DOI + battery shards + OOF predictions + the 6 trivial baselines as a `run_benchmark.py`. Defer the "benchmark" branding to the journal/ NeurIPS D&B version, which needs Bosch + at least three external methods.

If the authors want the diagnosis paper instead, then the contribution has to be the corrected regime ladder and the *quality-genealogy* result, and the twin needs the external anchor. There is no version of this paper where "0.5607 by adding counters" is the headline without the coverage/latency/background work.

## 7. Venue fit and missing evidence

**Fit:** ICPHM — good (diagnosis, PHM framing, industrial). ETFA — good, arguably better fit for the MES/traceability message and more tolerant of a simulation study. PHM Society conference — good. Main conference (NeurIPS/KDD/ICML) — no: one synthetic graph, no competing methods, no real data. The paper's current framing ("ceiling", "missing column", "audit a plant can run") is an ICPHM/ETFA framing and should stay there.

**Missing evidence, ranked by value per unit of work:**

| # | Missing | Why it decides the review | Cost |
|---|---|---|---|
| 1 | Per-machine staleness/frozen-signal feature; rebuild the loss verdict | Falsifies a headline claim and a taxonomy cell (§0). Also the first thing a PHM reviewer will try. | 1 day |
| 2 | Counter precision at non-root stations + background scrap + per-counter error models + latency | Converts "the answer key pays" into "a real record at coverage c pays Δ(c)" | 2–3 days |
| 3 | Second topology (different shape) or one real dataset (Bosch line) | The only thing that makes "ceiling" a claim about plants | 1 week |
| 4 | One non-GBDT baseline on the same folds (sequence model and/or GNN) | Makes "not capacity" a statement about model classes | 2–3 days |
| 5 | Crossover curve + coverage-matched comparison with the §VI gate | Answers "why buy MES records instead of abstaining?" — currently unaddressed, and §VI's 0.70-at-0.61-coverage beats their own intervention | 1 day |
| 6 | Multi-root battery | The case where traceback actually matters industrially | 3–5 days |
| 7 | Detector calibration on real data (SWaT fires on 100% of clean windows) | "Detection is not the bottleneck" is currently twin-only, and the one external check says the detector is unusable | 3 days |

Item 5 deserves emphasis: §VI reports a margin gate at 0.611 coverage and 0.70 accuracy on the deployed ranker. That is **higher accuracy than the paper's own headline intervention** (0.5607 at full coverage) and costs no MES work. The paper mentions the gate "not because it changes the observability argument" and never prices the two against each other. A reviewer will read that as the authors not having done the cost comparison for their own recommendation. One table fixes it: accuracy at matched coverage, cost per intervention, and the resulting recommendation.

## 8. Scores

| Axis | Score | Basis |
|---|---|---|
| **Novelty** | **4** | Traceability coverage as an experimental axis is new and useful. The lesson itself (records > model work) is established in the data-centric literature; the regime taxonomy is descriptive and one cell is wrong. |
| **Technical soundness** | **4** | Fold discipline, paired bootstrap, frozen detector and honest bound-labelling are above venue norm. Against: the non-identifiability inference rests on one feature family and is falsified for loss; a root-anchored staleness feature was banned and its per-machine replacement never built; the counters are root-only with zero background; delay's 0.875 is family-conditioned and oracle-routed; the seed-2 raw-window result that hurts the thesis is omitted. |
| **Industrial relevance** | **5** | The genealogy message is real and an MES engineer can act on it; the audit is concrete. Capped by simulation-only, no latency, no background scrap, no cost model. |
| **Significance** | **3** | One instrument, one topology, one team's generator, no external methods. The result is unlikely to change practice without a real-data anchor. |
| **Clarity** | **7** | Well organised, unusually honest, numbers labelled. Costs: Table II dense, Fig. 2 category labels collide, three different delay numbers (0.323 / 0.433 / 0.875) in three sections without a single reconciliation table. |
| **Reproducibility** | **6** | Scripts + OOF artifacts + deterministic pipeline are genuinely good. Costs: no tag/DOI in the paper, SWaT artifacts live outside the repo, and two load-bearing detection numbers are `needs-rerun` in the authors' own ledger. |

**Overall: 5.0 / 10.** Borderline.
**Verdict:** *Reject at a main conference. Accept-with-major-revision at ICPHM/ETFA* — the revision being: fix the loss verdict, replace the 50% headline with the coverage curve, add the non-root/background/latency measurements, and label the delay head's routing assumption. The instrument, the ladder and the binary==counts result are worth publishing; the thesis as stated is not yet earned, and it is one day of work away from being either earned or correctly scoped.

## 9. Three next things, in order

**1. Build the per-machine sensor-validity features and re-litigate the loss verdict (1 day).**
Add, per machine per channel: stale-hold fraction, longest unchanged run, NaN/missing count, and sample-age. Re-run the sensor-only ranker, the separability probe and the ladder. Expected effect: **loss 0.138 → ~0.85, pooled 0.46 → ~0.56 with no new records** — which removes the strongest evidence for the thesis and simultaneously makes the paper honest. Also run it on the seed-2 battery; the 0.531 raw-window CI already predicts it will hold. This is not a risk to the paper; it is the difference between a wrong claim and a correct, sharper one (quality-only absent regime + "the ranker could not express a sensor-validity signature" as a separate, more credible finding).

**2. Replace "50% attribution" with a coverage curve under per-counter error models and latency (2–3 days).**
Per-counter corruption (lost ≈ 2%, defect ≈ 40%), background scrap at non-root stations, an "event missing" outcome, and three latency tiers (available at fault tick / at end-of-line / after rework confirmation). Report the crossover `c*` where the advantage over 0.4595 vanishes, and report accuracy at matched coverage against the §VI gate. Expected effect: **headline drops a few points but becomes defensible**, and the paper gains its first genuinely plant-facing number. It also pre-empts the two objections that will otherwise dominate the review (leak, and "abstention is cheaper").

**3. Second graph + one competitor model on the same folds (1 week).**
A topologically different variant (serial line, no rework, or two inspection points) and one sequence or message-passing baseline trained on the identical folds. Expected effect: either the 0.46/0.56 story survives and the paper's claim becomes about plants rather than about this twin — a large upgrade — or it does not, and the paper becomes the (still publishable) honest negative result plus protocol. Both outcomes are better than the current single-graph claim, and this is the experiment that distinguishes "ceiling" from "our instrument."

Optional, cheap, high leverage: fold the family classifier's error into the delay head's 0.538 so the only remaining "for delay the ceiling is the model" sentence is a measured number, not an oracle-routed one.

---

### Appendix — probe used

`paper_workspace/probes/domain_expert_stale_probe.py`. Core statistic:

```python
o = episode[["obs_" + m for m in MACHINES]].to_numpy()   # t >= 120, all 8 channels available
stale = (np.diff(o, axis=0) == 0).mean(axis=0)           # per machine, no labels
predict = MACHINES[np.argmax(stale)]
```

Output (seed 0): loss `strict_top1=0.870`, `root_achieves_max=1.000`, `top1_given_counter=1.000`, `top1_without_counter=0.552`, `counter_availability=0.710`; quality `strict_top1=0.047`. Counter availability table as in §0. Runtime ≈ 40 s on one CPU.

*Scope: I read `paper/main.pdf`, `sections/*.tex`, `src/twin.py`, `src/dataset_export.py`, `src/window_dataset.py`, `artifacts/leakage-robustness.json`, `artifacts/station-ablation.json`, and the probe scripts and JSON in `paper_workspace/probes/`. I did not audit the teacher/LambdaRank internals, the detection battery, or the citation list.*
