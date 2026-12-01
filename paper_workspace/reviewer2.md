# Reviewer 2 — ICPHM/ETFA-class (8 pages)

**Paper:** *From Alarms to Origins: Detection, Traceback, and the Traceability Ceiling in a Factory Twin*
**Snapshot reviewed:** `paper/main.pdf`, md5 `612de9b341fee715a2ad6f122337b161`, 8 pages, built 2026-12-01 16:31:04 +0530; sources `paper/sections/*.tex` (hashes in `/tmp/opencode/r2-snapshot/HASHES.txt`). Note: the working tree changed twice while I was reading it; all line references below are to this snapshot.
**Recommendation:** Reject in current form (weak reject). The measurement work is better than the paper's framing deserves, and the framing is what a reviewer will judge.

---

## 1. Structured review

### Summary

The paper builds a 26-machine SimPy discrete-event factory twin, injects seven single-origin fault families at two severities, freezes a detector, and measures how far a 26-way LambdaRank traceback pipeline gets — reaching 0.4595 pooled top-1, only 0.092 above a single-channel "most deviant machine" heuristic that is even given oracle fault-window timing. Using an oracle-window separability probe, the authors argue that the two weakest families (loss, quality) have no machine-level signature (AUC 0.568/0.547), and they attribute the ceiling to a missing per-station accounting record rather than to modelling. Adding three per-station counters lifts pooled top-1 to 0.6638 under perfect attribution and 0.5607 under a simulated 50% attribution regime, with a degradation ladder showing the gain tracks station identity rather than event magnitude.

### Strengths

- **The attribution ladder is a real contribution and is reported the right way round.** Varying the fraction of correctly attributed traceability events (§V.C–D, Fig. 4) and leading with the degraded condition (0.5607) rather than the perfect one is exactly the honesty the literature usually lacks. The line-level (0.5169) and binary-presence (0.6636 vs 0.6638) controls are the two experiments that make the claim falsifiable, and they are the parts of this paper that would survive review intact.
- **Measurement hygiene is above venue norm.** Episode-grouped, family-stratified folds; one frozen detector and one candidate set across all conditions; paired episode bootstrap with 4,000 resamples; paired counts (525 improve / 100 worsen, which does close: 425/4200 = 0.1012). Table II's per-family column means reconcile exactly with the reported pooled values (sensor: 3.216/7 = 0.4594; 50%: 3.926/7 = 0.5609; exact: 4.647/7 = 0.6639), and I checked all of them.
- **Unusually explicit about the limits of its own claims.** §VII (threats.tex:4–43), the "we do not claim a new algorithm" paragraph (introduction.tex:89–95), and the SWaT paragraph (threats.tex:36–43) admitting per-tick FAR 0.956 are the kind of disclosures most submissions bury. The four-regime taxonomy (§IV.D) is a genuinely useful organising device for a practitioner.

### Weaknesses

1. **The central claim outruns the measurement, and the paper's own next result contradicts it.**
   abstract.tex:9–10: "families that fail are not hard to model; they are unobserved"; introduction.tex:40–41: "for some faults the answer is not in the data"; conclusion.tex:9–10: "No model can recover a distinction the data does not contain." The evidence is one probe: 24 per-machine deviation summaries (mean/max/std over eight channel families, regimes.tex:68–74), normalised against each machine's own *known-clean* prefix, fed to one HGB classifier. An AUC of 0.568 establishes that *that summary* carries no signal for loss — not that the recorded series is non-identifiable. Then §V shows the same two families at 0.750/0.913, i.e. the information *was* in the plant, in reject/scrap records. The literal claim ("not in the data") is refuted by the paper's own fix. Why it matters: this is the sentence reviewers will quote when rejecting, and it is the paper's stated thesis.

2. **The primary metric has no stated denominator, and the honest end-to-end number is not 0.4595.**
   testbed.tex:34–36 says detection is frozen and "every diagnosis number below uses the same scored episode population", but testbed.tex:48 defines pooled top-1 as "the fraction of faulted episodes whose highest-scoring candidate is the root" over 4,200 episodes — which is arithmetically impossible given 0.800 retrieval (over all 4,200 it cannot exceed 0.80, and would be ≈0.37). The authors' own `docs/RESULTS_LEDGER.md` §2 warns: "End-to-end pooled (sentinel + stage-2) 0.432–0.436 … **Do not conflate** … sentinel gating changes the population." The paper reports the stage-2 number and never says which population it is on. Why it matters: 0.5607 is the headline and it is a diagnosis-only number presented as a system number; the system number is ~0.43–0.49. Also, the phrase "detection is not the bottleneck" then rests on a 20% attrition the reader cannot see priced in.

3. **Delay: the mechanism is asserted, not measured, and the intro quotes an upper-bound arm as the deployed result.**
   regimes.tex:118–121: "This is a ranking and timing failure, not an observability failure." The evidence is that deviation features do not rank the root first and that AUC is 0.981 *with* the injected interval. But the interval is observable from the per-tick `dwell`/throughput series that §III.B says the exporter records; no change-point, CUSUM, or cross-correlation-lag estimator is tried, and nothing decomposes *which* of the 24 features carries the 0.981. "The interval is not available at serve time" (traceability.tex:115–116) is therefore not established — the interval is unestimated, which is a different statement.
   Separately: introduction.tex:47–49 says the deployed ranker "reaches only 0.433", while regimes.tex:120, traceability.tex:112 and Table II all say 0.323/0.335/0.352. Per the authors' ledger (CL28, CL15) 0.433 is the *station-features + per-family-models, perfect-attribution* arm — i.e. a slice of the 0.6952 upper bound. So the one sentence where delay is introduced mislabels a bound as a deployed number, on the same page as contribution 3 promising "we label it as such."

4. **The model search is too narrow to support "the model is not the lever".** regimes.tex:53–63 lists the ablations: causal onsets, transfer entropy, identity one-hots, window widening, two rerank variants, family specialists, path propagation, conformal sets. Every one of these is a feature/loss variant *inside* LightGBM over 36 tabular columns. The twin's propagation graph is known exactly (FIFO structure, AGV contention, rework loop, testbed.tex:5–9), and the related work the paper itself cites ([10], [11]) learns precisely that graph. No topology-aware model (GNN / message passing over the buffer graph, or the hierarchical causal graph of [10]) is anywhere in the search. Why it matters: "six feature families and rerankers failed" does not generalise to "modelling cannot help", yet the abstract, §I and §VIII all generalise. This is the cheapest experiment that would either kill or confirm the thesis, and it is missing.

5. **The intervention is close to an oracle label, and the misattribution model is not modelled on how mis-scans actually fail.**
   §V.A (traceability.tex:5–24) concedes the twin *knew* the origin and merely did not export it; §VII concedes "the observable is close to a station-level fault indicator" and binary presence matches counts. So the contribution is "a per-station fault annotation, available at serve time, improves diagnosis" — defensible, but it needs the argument made rather than conceded. The 50% regime (traceability.tex:39–41) scatters misattributions *uniformly over all 26 machines*; real scan errors concentrate on BoL-identical parts, adjacent rework/assembly nodes, and manual entries — i.e. precisely the confusable stations. A uniform scatter measures the average damage, not the worst case, and the ladder would look very different under topology-aware confusion. Why it matters: the 0.5607 headline is the output of the easiest possible corruption model.

6. **§VI undercuts the headline and is not reconciled with it.** selective.tex:8–12: a teacher-share margin gate on the *sensor-only* model achieves 0.697–0.702 accuracy at 0.611 coverage. That is higher per-answered-episode accuracy than the exact-attribution result (0.664) and far higher than the 50%-attribution headline (0.561, full coverage). Abstention is therefore a cheaper lever than the traceability column, and needs no MES work. The paper says it reports the gate "not because it changes the observability argument" (selective.tex:21–22) but never confronts that its own §VI is a competing, cheaper intervention. Why it matters: a reviewer will read §VI as evidence the authors have not priced their own intervention against the trivial alternative.

7. **The negative-results paragraph is unreviewable and internally contradictory.**
   regimes.tex:57–61: "Widening the evidence window to 3.7 times as many candidates left accuracy at 0.06." Candidates are machines and there are 26, fixed; "accuracy at 0.06" is not a pooled top-1 change (the ledger's "0.06 → 0.06" is a *sensor-attribution stack* number, a different experiment). Then: "Family specialists, path propagation and conformal sets fare worse: 0.000–0.062, Δ+0.000, and set recall 0.23–0.34" — three different metrics in one clause, no arm names, no n. And family specialists are declared dead here while §V.B (traceability.tex:31–32) uses per-family models as one of the two legs required to reach 0.6952. Why it matters: eight negative results, which are contribution 1, are compressed into three unparseable lines and one of them contradicts §V.

8. **Two different baselines are used, and the headline one is an ablation arm.**
   regimes.tex:55 fixes the pre-ablation ranker at 0.4579 (onset features, 0.4579→0.4579); dropping identity gives +0.0016, i.e. 0.4595. Every headline number then uses 0.4595 as "the sensor-only ranker" (abstract.tex:8, introduction.tex:33/60, conclusion.tex:13, Table I) and regimes.tex:26 calls 0.460 "the full ranker". The authors' ledger is explicit: CL04 stage-2 OOF = 0.4579; CL03 0.4595 = "no-identity ablation arm". So the paper's baseline is the arm with the *higher* number, chosen within a difference the paper itself calls noise (0.0016), and this is never stated. Why it matters: every delta in the paper (+0.092, +0.1012, +0.2043) is computed against a configuration that is not the deployed system, and the text cannot be reproduced from the artifact without discovering this.

9. **Single topology, single seed, single fault at a time — and every feature assumes a known-clean prefix.**
   All 4,200 fault episodes have exactly one origin, injected after tick 120 of 300, with 120 clean calibration ticks (testbed.tex:10–12). Deviation features and the separability probe are computed "relative to that machine's own clean prefix" (regimes.tex:69–70). At serve time no one knows which 120 ticks were clean. Multi-root and coincident faults — the case where traceback actually matters — are absent from the battery. §VII mentions not varying topology/cycle times but never mentions the clean-prefix assumption at all. Why it matters: it is the largest unstated distributional assumption in the paper, and it inflates the "most deviant machine" baseline (0.368) that carries the 0.092 argument.

10. **Reproducibility is claimed by pointer only.** testbed.tex:100–101 points at a GitHub URL with no version, tag, license, or DOI; no LightGBM/teacher hyperparameters; no train/test episode counts for the ranker; no compute or runtime (the ledger has "full chain ≈ 30 min on one laptop", which would strengthen the audit claim and is not in the paper). In the authors' own claims ledger, CL01/CL02 (0.800 retrieval, 0.032 clean-fire — the two numbers the whole framing rests on) are marked **needs-rerun**, and CL30–CL32 (all SWaT numbers in §VII) are sourced from `/tmp/sota-benchmark/`, outside the repository. Why it matters: for an artefact-oriented track, the numbers a reader most needs to trust are the two marked unverified.

### Verdict

**Reject in current form.** The empirical core — the attribution ladder, the binary-presence-equals-counts result, the four-regime taxonomy, the oracle-timing-handed baseline — is publishable and, unusually, honest. The framing is not: the abstract converts "our 24 deviation features do not separate loss" into "the answer is not in the data", and the intervention that fixes it is an annotation, not an insight. Fix weaknesses 1, 2, 3 and 4 (§4 below says how) and this becomes a clear accept; fix 1–3 only and it is a borderline accept for a workshop-length version.

---

## 2. Scores

| Axis | Score | One sentence |
|---|---|---|
| Novelty | **3** | Treating traceability coverage as an ablation axis is a genuine if small addition; the underlying lesson (records beat features) is well established in the data-centric literature and the paper does not overclaim it as new. |
| Technical soundness | **2** | Fold discipline, paired bootstrapping and the frozen-detector design are solid, but the non-identifiability inference rests on one feature summarisation, the delay mechanism is asserted rather than measured, the primary metric's denominator is undefined, and one upper-bound arm is quoted as deployed. |
| Clarity | **4** | Well organised, honestly signposted, and the prose is better than the venue median; the two unreviewable negative-results sentences and the two-baseline muddle cost a point. |
| Significance | **3** | The pre-investment audit is concrete enough for an MES engineer to run, but the twin is not released as a versioned benchmark, so the community-level contribution stays small. |
| Reproducibility | **3** | Repo, scripts, OOF predictions and a deterministic pipeline are provided, but no version pin, no hyperparameters, and the two load-bearing detection numbers are marked needs-rerun in the authors' own ledger. |

---

## 3. Five hardest questions, and the evidence that would answer each

**Q1. What is the denominator of every top-1 number: all 4,200 fault episodes, or the ~3,360 retrieved ones? Give the end-to-end (sentinel + ranker) top-1 for all three conditions.**
*Evidence:* one table with `n` per condition per family, plus `P(retrieval) × P(correct | retrieved)` decomposed, so the reader can reconstruct 0.4595 / 0.5607 / 0.6638 and the corresponding end-to-end figures. If the ledger's 0.432–0.436 is correct, that number belongs in the abstract.

**Q2. Which configuration is "the sensor-only ranker", 0.4579 or 0.4595 — and why is the headline baseline the identity-dropped ablation rather than the deployed model?**
*Evidence:* a single definitional table mapping every reported number to an artefact field (arm name, feature set, fold, n), and all deltas recomputed against the deployed arm. If the answer is "the difference is 1.6 episodes per 1,000 and within noise", say so in the caption and use one arm everywhere.

**Q3. Does any model find loss/quality in the *recorded* channels without your 24-feature deviation summary and without a known-clean prefix?**
*Evidence:* a 26-way classifier trained end-to-end on the raw per-machine multivariate windows (180 ticks × 8 channels) with no clean-prefix normalisation, plus a sequence model or a direct mutual-information estimate, under the same episode-grouped folds. Report AUC with the same 95% bootstrap interval. If it stays at ~0.55 the "not in the telemetry" claim stands and the paper gets much stronger; if it moves to 0.65, claim 1 collapses and must be rewritten.

**Q4. For the delay family, which of the 24 features carries the 0.981, and what does a deployable timing estimator achieve without the injected interval?**
*Evidence:* per-feature AUC for delay (showing whether dwell/throughput/lagged-throughput carry it individually), and top-1 of a per-machine change-point detector (CUSUM or PELT on dwell and on inter-departure time) that estimates onset and rise time from the series alone, evaluated as a ranker in the same folds. If a CUSUM beats 0.323, "timing failure, not observability failure" is refuted by the authors' own baseline.

**Q5. Are `lost`/`reject`/`defect` computed from the twin's ground-truth origin? Which of them could a plant produce without per-unit genealogy, and what happens to the ladder under topology-aware (rather than uniform) misattribution?**
*Evidence:* the counter-generation code path with the ground-truth reference made explicit; a second attribution regime where mis-scans are drawn from a confusion set (BoL-identical parts, adjacent rework/assembly nodes) rather than uniformly over 26 machines; and the resulting pooled top-1. This is the difference between "the data work pays" and "the answer key pays".

---

## 4. Eight most likely rejection reasons, ordered by probability

1. **"The answer is not in the data" is not what was measured (prob. highest).**
   *Revision:* run the Q3 experiment (26-way classifier on raw per-machine series, no clean-prefix normalisation, no deviation summarisation; report AUC + CI). In parallel, restrict every instance of "the data" / "unobserved" to "the recorded sensor channels" or "the telemetry we exported" — abstract.tex:9–10, introduction.tex:40–41, conclusion.tex:9–10 — and add one paragraph arguing why a reject/scrap record is available at serve time while a sensor invariant is not.

2. **The instrument is the authors' own, unreleased, and the benchmark it cites is not used.** HSU TwinFlow [29] is named as "the closest benchmark" (related.tex:65–69) and never run; the twin has no spec table, no parameter list, no DOI, no version.
   *Revision:* run the pipeline (or at least the detector + separability probe) on TwinFlow, **or** add a table of the twin's topology/cycle-time/buffer/fault-parameter values that a third party could re-implement, and release a tagged, DOI'd artefact. The SWaT evaluation already exists in the ledger — move it in-repo and cite it as the external check.

3. **The primary metric is undefined and there are two baselines.** (weaknesses 2 and 8)
   *Revision:* one definitional paragraph + one table; recompute all deltas against the deployed arm; report end-to-end.

4. **Delay is diagnosed by assertion, and the intro mislabels a bound.** (weakness 3)
   *Revision:* the Q4 per-feature decomposition and CUSUM baseline; fix introduction.tex:47–49 to 0.323 and say which arm each delay number belongs to; add the +both column to Table II so 0.6952 (and delay's 0.433) is visible and labelled in-place.

5. **"The model is not the lever" is true only of one model class.** (weakness 4)
   *Revision:* one topology-aware baseline — message passing / GNN over the 26-machine buffer graph, or the hierarchical causal graph of [10] — trained on the same folds. If it also stalls near 0.46, the claim becomes robust and the paper becomes substantially stronger.

6. **§VI shows a cheaper lever than the paper's headline and the paper does not confront it.** (weakness 6)
   *Revision:* either drop §VI (it is the least load-bearing section and costs a page), or add a coverage-matched comparison: accuracy of the gate at 0.61 coverage vs accuracy of the 50%-attribution model at 0.61 coverage, and state plainly which intervention a plant should buy first.

7. **Contribution 1's eight negative results are unreadable and one contradicts §V.** (weakness 7)
   *Revision:* one table: arm, what changed, metric, n, delta, CI — for all eight arms; and one sentence reconciling "family specialists 0.000–0.062" with "+0.0314 from per-family models on top of accounting" (traceability.tex:31–32).

8. **No coincident faults, guaranteed clean prefix, single topology, single seed.** (weakness 9)
   *Revision:* add (a) a multi-root battery — the twin supports it; state the episode count and the origin-pair distribution; (b) an onset-unknown condition where normalisation uses a rolling/robust baseline instead of the true clean prefix; (c) 3 topologies × 3 seeds with the 95% interval computed *across configurations*, not across episodes. Any one of these closes the objection; all three make it a different paper.

---

## 5. Internal-consistency check

**Does the abstract match the results?** Mostly yes on numbers, no on claims. Every figure quoted in the abstract (0.800/0.032, 0.4595, 0.092, 0.5607, +0.1012 CI [0.0900, 0.1124], 0.138/0.140 → 0.472/0.417, 0.6636/0.6638) matches Table II and §V. Two problems. (i) The abstract omits the 0.6952 upper bound entirely, so its "binary presence matches exact counts (0.6636 vs 0.6638)" juxtaposition is the only place a reader sees 0.66, with no statement that this is the perfect-attribution regime — the bound is labelled in the body and unlabelled in the abstract, which is the wrong way round. (ii) "six feature-engineering arms move it by at most 0.002" is not verifiable from the text: the arms in regimes.tex:53–61 report three *different* metrics (pooled top-1, votable top-1, set recall), and two of the six have no delta at all. Also a grammatical error at abstract.tex:13 ("counters … raise" → "raises").

**Are the intro claims supported?** Three of them are not. (i) "eleven state-of-the-art models average 0.21 top-1 and the best reaches 0.37 [1]" (introduction.tex:18–19) carries the entire positioning argument and rests on a single 2026 preprint that no reviewer can check; if [1] is wrong, the motivation evaporates. (ii) "Detection is not the bottleneck" (introduction.tex:30) is a claim about one threshold (0.6, unjustified — the ledger's alternative 0.65 → 0.759@0.017 is not discussed) on one self-built simulator, while 20% of fault episodes never reach the diagnoser. (iii) "the answer is not in the data" — weakness 1. Contribution 1's arithmetic *is* right (0.0915, 0.1012, 0.2043).

**Is the delay family handled honestly?** In §IV.D and §V.E, yes — it is stated as unresolved, not folded into the observability claim, and its errors are not hidden (regimes.tex:115–121, traceability.tex:109–117, threats.tex:24–28). Two failures. The intro quotes 0.433 (the per-family, perfect-attribution arm) as the deployed ranker's score, so the honesty is not uniform across the paper. And "this is a ranking and timing failure, not an observability failure" is a mechanism claim with no experiment behind it (Q4). §VII's "0.335–0.352" also silently excludes 0.433, so the paper contains three different statements about what delay scores.

**Is the upper bound labelled?** Yes in four places (Fig. 3 caption, Table II caption, intro contribution 3, §V.B "we report it as a bound, not as the result"; Fig. 4's dotted line). No in one place, and it is the first place a reader meets delay: introduction.tex:47–49. Also Table II never shows the +both column, so 0.6952 cannot be reconstructed from the paper alone — the reader must trust an arithmetic they cannot see (it does check out: the ledger's +both values sum to 4.867/7 = 0.6953).

**Is the baseline comparison fair?** On information, it is *conservative*, and the paper should say so louder: "most observation deviation" and "most down-time" are given the injected fault window (Table I caption), i.e. oracle timing, while the ranker must estimate onsets. So 0.092 is an upper bound on what the modelling stack is worth — a fact that strengthens the paper's argument and is stated only in a table caption. On coverage of the baseline family, it is thin: the only deviation baseline is single-channel (observation), and no dwell-deviation or cycle-time-change-point heuristic is tested, which is exactly the baseline that would test the delay story. On tuning, both sides look untuned, which is fine for a null result.

**Arithmetic I checked and that holds:** Table II columns reconcile with pooled (0.4594 / 0.5609 / 0.6639); the severity paragraph reconciles with Table II (loss (0.153+0.123)/2 = 0.138; quality 0.140; delay (0.303+0.343)/2 = 0.323; drift (0.960+0.163)/2 = 0.562; pooled (0.631+0.288)/2 = 0.4595); 525−100 = 425 = 0.1012 × 4200; 26 machines = 6+7+5+3+4+1; 300 episodes × 7 families × 2 rungs = 4,200. The numbers that do *not* close are the two baselines (0.4579 vs 0.4595) and the denominator question, both of which are definitional rather than arithmetic.

---

## 6. Meta-review

This is the rare submission whose data collection is more trustworthy than its thesis. The authors built a controlled instrument, held the detector and candidate set fixed, measured an honest degradation ladder, and then voluntarily published the result that guts their own intervention ("binary presence matches exact counts; the observable is close to a station-level fault indicator"). That is the behaviour we ask for and rarely get, and the ladder plus the four-regime taxonomy is a contribution an industrial audience can use on Monday. But the paper draws a much larger conclusion than the experiment supports, and it draws it in the three places reviewers actually read: the abstract's "they are unobserved", the introduction's "the answer is not in the data", and the conclusion's "no model can recover a distinction the data does not contain". What was measured is that 24 per-machine deviation summaries, normalised against a clean prefix the plant will never know it had, do not separate loss from other machines — while the very next section shows that the plant *does* hold the answer, in its scrap and reject records. The paper's headline intervention is therefore not "better modelling" versus "better recording" but "an annotation we had but did not export" versus "the telemetry", and the second comparison is not the one the title promises. Add to that a primary metric with no stated denominator (the authors' own ledger says the end-to-end number is 0.434, not 0.4595, and explicitly warns against conflating them), a baseline that is an ablation arm rather than the deployed model, an upper-bound delay number quoted as deployed in the introduction, and eight negative results compressed into three unparseable lines that contradict §V — and a reviewer has to conclude the paper is not yet internally closed. The causal and topology-aware modelling search is also confined to feature engineering inside one LightGBM, so "the model is not the lever" is true of LightGBM-on-36-columns and unknown for the graph-structured methods the paper itself cites. None of these is fatal in principle; four of them (raw-window non-identifiability probe, one definition of the metric and the baseline, a deployable timing estimator for delay, one graph-aware baseline) would convert this into the paper the title promises, and the authors clearly have the artefacts to do it — their own results ledger already contains most of what the revision needs. As it stands: a good instrument, an honest ladder, and a thesis that has been stated more strongly than it has been earned.

---

*Reviewer 2. Read-only review; no changes made to the paper. Build reviewed: md5 `612de9b341fee715a2ad6f122337b161` (8 pp., 16:31:04 +0530) — the tree was being edited concurrently, so re-check line numbers against the final build.*
