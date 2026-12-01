# Project brief — Verdandi

Synthesis of `architecture.md`, `history.md`, `results_inventory.md`, `repro.md`,
plus my own read-only verification runs on 2026-12-01 (HEAD `1d6ade5`).

---

## One-paragraph summary

Verdandi is a 26-machine discrete-event factory twin (SimPy, CPU-only, T=300,
7 fault families) built to study the two halves of factory analytics separately:
**detection** (did something happen?) and **diagnosis** (which machine caused
it?). Detection is solved on this benchmark by a frozen sentinel: 0.800 episode
retrieval at 0.032 clean-fire (n=4200 fault / 600 clean). Diagnosis is not: a
two-stage pipeline (teacher vote → 26-way LambdaRank) reaches 0.4595 pooled
top-1. The paper's finding is that the diagnosis ceiling is **observability**,
not model capacity. Two fault families carry no machine-level signature in any
recorded sensor channel (supervised AUC 0.558 for loss, 0.446 for quality —
below chance), and six feature-engineering arms move pooled top-1 by ≤0.002.
Adding three per-station accounting channels (units lost, rejects, defect
suspects per station) lifts pooled top-1 to 0.6638 under perfect traceability
and to **0.5607 under a realistic 50%-correct attribution regime**. The honest
headline is 0.5607; 0.6952 (perfect traceability + per-family models) is an
upper bound.

---

## Problem

In a coupled plant, the machine that alarms is usually a victim. A breakdown
starves downstream stations and blocks upstream buffers; a quality fault
surfaces at final inspection; a delay cascades as arrival shifts. Operators
therefore need a ranked *cause*, not another alarm. The technical task is
26-way episode-level localisation under a dense candidate set (`top@1`), with a
selective option to abstain.

## Gap in existing work

Three gaps, each supported by cited work (see `docs/RELATED_WORK.md`):

1. **Evaluation.** RCA benchmarks are usually easy or leak the answer through
   topology; a propagation-aware benchmark puts 11 SOTA models at mean top@1
   0.21 (best 0.37). Numbers of 98–100% come from retrieval tasks where the
   candidate set is trivial.
2. **Attribution of failure.** Papers report a low top@k without decomposing
   it into retrieval vs reranking, and almost never test whether the *data*
   contains the answer.
3. **Observability as a variable.** Traceability (MES genealogy, scrap/reject
   accounting) is treated as a data-cleaning chore, not as the experimental
   variable that sets the diagnosis ceiling.

## Our approach

A controlled decomposition on a simulator where ground truth is free:

- Fix detection (frozen sentinel), so only diagnosis is under test.
- Measure the sensor-only ceiling with a dense 26-way candidate set.
- Diagnose *why* it fails: per-machine deviation statistics, root-is-most-
  deviant rates, and per-family supervised separability (AUC).
- Change one thing — the recorded observable — by adding three counter-only
  per-station accounting channels. Prove the twin's behaviour is unchanged
  (replay digests bit-identical, zero RNG draws).
- Degrade attribution deliberately (100% → 50% → 25% → line-level → binary
  presence) to measure how much of the gain survives imperfect traceability.
- Report the killed hypotheses with their kill numbers.

## Claimed contributions (draft)

| # | Contribution | Evidence |
|---|---|---|
| C1 | A measured decomposition showing the diagnosis ceiling is observability, not model capacity, on a 26-machine twin. | `RESULTS_LEDGER` §4–5; AUC 0.558/0.446; six arms ≤0.002 |
| C2 | A per-station accounting observable that lifts realistic-traceability top-1 from 0.4595 to 0.5607, with the gain concentrated in the two provably unlearnable families (0.138→0.472, 0.140→0.417). | `leakage-robustness.json`; `eval_leakage_robustness.py` |
| C3 | A leakage-robustness protocol for traceability claims, including the negative result that binary presence ≈ exact counts (0.6636 vs 0.6638), so the observable is a station indicator, not magnitude inference. | same |
| C4 | A complete falsification record: six feature arms, causal discovery features, identity one-hots, wider evidence windows, rerankers, specialist models, path propagation — all measured and struck. | `SHIP_STATUS` §2; `RESULTS_LEDGER` §3 |
| C5 | A transfer probe: detection recall transfers to SWAT-2015 (35/35 segments) but calibration does not (F1 0.113 vs 0.725; clean-fire 1.00 vs 0.032). | `RESULTS_LEDGER` §1 |

## Evidence available for each contribution

- **C1**: sensor-only 0.4595 (n=4200; `station-ablation.json`); AUC 0.558 (loss)
  / 0.446 (quality) from a 60-episode-per-family probe; root-is-most-deviant
  0–7% across seven channel families; six-arm ablation 0.4579→0.4579 with 36/43
  features. **Weak point: the AUC probe is n=60 per family.**
- **C2**: `leakage-robustness.json` has all five regimes; paired bootstrap
  +0.2043 [+0.1907, +0.2183] for exact station features; +0.0314
  [+0.0233, +0.0400] for per-family models on top. **The per-family+station
  arm (0.6952) has no committed generator — see conflicts.**
- **C3**: `attrib50` 0.5607, `attrib25` 0.4760, `line` 0.5169, `binary` 0.6636,
  `exact` 0.6638; all from one script, one seed, 4000 bootstrap resamples.
- **C4**: `SHIP_STATUS` struck ledger (10 items) and `CAUSAL_RANKER_RESULTS`
  four arms; every kill has a measured number.
- **C5**: `RESULTS_LEDGER` §1 only. **No artifact located yet — verify before
  citing.**

## Evidence MISSING for each contribution

| Missing | Consequence | Fix |
|---|---|---|
| AUC/separability computed on the full 600/family battery | C1's central number rests on n=60; a reviewer will call it underpowered | Re-run the per-machine separability probe on 4200 episodes (cheap, artifacts exist) |
| Committed per-family + station runner | 0.6952 and 0.4955 are not reproducible from a fresh clone | Add a small runner; re-measure; relabel if it does not reproduce |
| Second seed on the headline triad | Single-seed risk on 0.4595/0.5607/0.6952 | Re-run the three arms with seed 1 (~4 min) |
| SWAT transfer artifact | C5 currently cites a ledger row only | Locate the eval log/JSON or drop C5 to a discussion sentence |
| Gate at 50% attribution | The 0.611@0.298 gate is measured on the sensor-only ranker, not under realistic traceability | Either state that plainly or re-measure at 50% attribution |
| Real-plant validation | Twin-only | Cannot fix; must be a threats-to-validity item |

## Provenance conflicts found (must be resolved before drafting)

1. **0.6952 / 0.4955 are not reproducible.** No script in any branch combines
   station features with per-family models. My run of a per-family variant on
   the ablation feature set gives 0.4907 (breakdown 0.975, delay 0.433), not
   0.4955. The ledger labels 0.6952 MEASURED; it is at best a single ad-hoc run.
   *Action: write a committed runner and re-measure, or label it "single-run
   upper bound, not regenerable".*
2. **0.611 @ 0.298 gate is reproducible to within 0.005.** With per-machine mean
   teacher probability shares, a 2100/2100 split, and target coverage 0.60, I
   get coverage 0.611, accuracy 0.697, risk 0.303 (ledger: 0.702 / 0.298). The
   coverage matches exactly; the accuracy difference is ~6 episodes. Cite as
   "0.611 coverage at 0.30 risk (0.697–0.702 accuracy across arms)".
3. **0.4595 ≠ 0.4579.** 0.4579 is the stage-2 OOF artifact (36 features, with
   identity); 0.4595 is the no-identity ablation arm used by the station and
   leakage experiments. Never present them as the same measurement. The paper
   should use **0.4595** as the sensor-only baseline (same harness as the
   station/attribution arms) and footnote 0.4579 as the stage-2 OOF.
4. **Severity split is real but from the mass battery, not the 182-row battery.**
   I re-derived it from the 4200-episode battery: caricature 0.632 (n=2100),
   incipient 0.284 (n=2100); per-family matches the ledger within 0.02. The
   ledger's 0.631/0.288 is the 0.4595 arm. Report n=2100 per rung.
5. **The per-family models add +0.0314 on top of station features** — but this
   delta is a composition of two separate runs, not a paired bootstrap of the
   combined arm. Verify or downgrade.

## Project domain

Industrial AI / prognostics and health management (PHM); manufacturing fault
diagnosis; simulation-based evaluation; selective prediction. Best fit:
a PHM or industrial-ML workshop/conference (6–8 pages), not a mainstream ML
venue. The paper is empirical and methodological, not algorithmic.

---

## What I believe the paper's core story is

> We tried to improve a factory root-cause ranker and failed six times. The
> reason was not the model: two fault families left no trace anywhere in the
> recorded data. When we changed what the plant records — three per-station
> counters — the families became diagnosable (0.138/0.140 → 0.472/0.417 under
> realistic 50% traceability). The lesson is that traceability is a first-class
> experimental variable, and that a diagnosis benchmark without it measures
> the data, not the method.

The paper's spine is therefore: **solve detection, show diagnosis fails, prove
the failure is informational, fix the information, degrade it honestly, and
state the ceiling.** The negative results are not an appendix; they are the
control group.
