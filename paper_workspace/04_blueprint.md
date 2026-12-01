# Blueprint — the paper as an argument, not a report

Status: draft for Checkpoint 4. Evidence is final except for figure rendering.
All numbers trace to `02_claims_ledger.csv` and `paper_workspace/experiments/`.

---

## 1. Title (locked unless objected)

**From Alarms to Origins: Detection, Traceback, and the Traceability Ceiling in a Factory Twin**  ← locked

It names the whole system, not one part:
- **From Alarms to Origins** — the hook and the system's job.
- **Detection, Traceback** — both layers, in order.
- **Traceability** — the contribution and the fix.
- **Factory Digital Twin** — the instrument, and why simulation is legitimate.

Alternatives (keep on file):
1. *From Alarms to Origins: Detection, Traceback, and Traceability in a Factory Digital Twin* — replaces the finding with the instrument; slightly more system-oriented.
2. *A Factory Twin for Root-Cause Diagnosis: Detection Is Not the Bottleneck, Traceability Is* — most direct contrast.
3. *Where Alarms Come From: A Digital-Twin Study of Detection, Traceback, and Traceability* — most narrative.

**Running takeaway:** *observability is a modelling decision.* The portable artifact is a three-test **observability audit**.

---

## 2. Abstract (draft, 195 words)

> On a coupled factory line the machine that alarms is usually a victim: one
> breakdown starves downstream stations and blocks the line upstream. We built a
> 26-machine digital twin to separate detection from traceback. Detection is not
> the bottleneck — a frozen sentinel retrieves 0.800 of faulted episodes at a
> 0.032 clean-fire rate over 4,200 fault and 600 clean episodes. Traceback is: a
> 26-way ranker reaches 0.4595 pooled top-1, only 9 points above a one-line
> "most-deviant machine" heuristic, and six feature-engineering arms move it by
> at most 0.002. The reason is what the plant records. We find four signature
> regimes: categorical state (breakdown, 1.00 separability), amplitude (bias,
> drift, spike, 0.82–0.88), timing (delay, 0.98), and no machine-level signature
> at all (loss 0.57, quality 0.55 — at chance). Adding three per-station
> accounting counters raises pooled top-1 to 0.5607 under realistic 50%-correct
> attribution (+0.1012, 95% CI [0.0900, 0.1124]) and lifts the two dead families
> from 0.138/0.140 to 0.472/0.417. A degradation ladder shows the gain needs
> station identity, not magnitude: binary presence matches exact counts (0.6636
> vs 0.6638). We close with an observability audit a plant can run before
> investing in diagnosis models.

---

## 3. The narrative spine (four acts)

| Act | Question | Content | Beat |
|---|---|---|---|
| I. The chorus | Why is factory diagnosis hard? | A root fans out into starvation, blockage, rework; the alarm is a symptom. Twin as a controlled crime scene. Detection frozen. | Tension: the operator sees everything except the cause. |
| II. The plateau | Why can't a better model fix it? | 0.4595; only +9.2 over "most deviant"; six arms ≤0.002. Then the four-regime diagnostic: categorical / amplitude / timing / absent. | Turn: the answer is not hidden uniformly — it is present in some channels, absent in others. |
| III. The missing column | What changes when the plant records origin? | Three counters; digests unchanged; 0.6638 exact; 0.5607 at 50%; 0.472/0.417 for the dead families; line-level fails; binary ≈ exact. | Relief + honesty: the fix works, and it is smaller than it looks. |
| IV. The audit | What should a plant do? | Three tests; delay as a ranking limit; transfer dissociation; threats; conclusion. | Resolution: measure the data before tuning the model. |

---

## 4. The four signature regimes (the paper's intellectual core)

| Regime | Families | Root-most-deviant | Oracle-window AUC | Deployed top-1 | What it means |
|---|---|---|---|---|---|
| Categorical state | breakdown | `state`/`downrun` 1.00 | 1.000 | 0.887 | a discrete transition is the signature |
| Amplitude | bias, drift, spike | `obs` 0.54–0.62 | 0.82–0.88 | 0.58–0.59 | the root's own sensor moves, but so do its neighbours |
| Timing | delay | `obs` 0.06 | 0.981 | 0.433 | separable given the fault interval, but the deployed onset/timing path fails |
| Absent | loss, quality | `obs` 0.04–0.06 | 0.55–0.57 | 0.14 | no machine-level signature exists |

This table explains every family and replaces the old blanket "root is
most-deviant 0–7% in every channel" claim, which the n=600 probe does not
support (bias/drift/spike are 54–62% in `obs`). It also isolates delay honestly:
a ranking/timing failure, not an observability failure. The paper's contribution
is the *absent* regime and what it takes to move it.

---

## 5. Section plan with beats and evidence

**§I Introduction (10 col-in).**
- ¶1 scene: one breakdown, many alarms; the screen shows victims.
- ¶2 the two problems; detection is not the bottleneck (0.800 / 0.032).
- ¶3 the plateau: 0.4595; +9.2 over the strongest trivial heuristic; six arms ≤0.002.
- ¶4 the turn: four signature regimes, two of them absent (AUC 0.55–0.57).
- ¶5 contributions (3) + "what we do not claim" (one sentence).

**§II Related work (7 col-in) + Table I.**
Four clusters, ending on the gap: benchmarks overstate capability; RCA methods
assume the cause is observable; traceability is treated as plumbing; selective
prediction is orthogonal. Table I: task, data, metric, number, fair? for five
reference points.

**§III Testbed and pipeline (16 col-in) + Fig. 1.**
Twin (26 machines, 7 families, T=300, 4200+600, CPU-only); fault mechanisms;
detection (frozen, 2-of-3); teacher/ranker; metric definitions in one display;
CV; seeds. State the baseline arm explicitly (0.4595) and the deterministic
pipeline (seed 1 reproduces seed 0 exactly; variance is episode sampling).

**§IV Why traceback fails (18 col-in) + Fig. 2 + Fig. 3 + Table II.**
Per-family bars (the spread is the finding). The baseline table: random 0.039,
family prior 0.042, last alarm 0.096, most-down 0.179, most-deviant 0.368,
ranker 0.4595. The four-regime table and separability by channel. The absent
regime is the paper's centre.

**§V The missing column (20 col-in) + Fig. 4 + Table III.**
What the three counters record; no RNG, digests identical; 0.4595 → 0.6638 exact
→ 0.5607 at 50% (+0.1012 [0.0900, 0.1124]); per-family at sensor/50%/perfect;
the degradation ladder (25%, line, binary); the binary≈exact admission; the 25%
threshold where the advantage disappears.

**§VI Selective prediction (4 col-in, no figure).**
Coverage 0.611 at risk 0.303 on the sensor-only ranker (2100/2100 held-out);
state that it is not end-to-end and not 50%-attribution. A margin gate turns a
0.46 ranker into a 0.70 answer on 61% of faulted episodes.

**§VII Threats to validity (5 col-in).**
Twin-only; accounting ≈ station indicator; deterministic single-configuration
(seed check); delay 0.433 is a ranking limit; causal features are a weak
implementation, not a refutation; in-distribution only.

**§VIII Discussion and conclusion (5 col-in).**
The observability audit (3 tests); what to instrument; the one-sentence
conclusion: "the ceiling was observability, the fix was data engineering, and
the honest number is 0.5607."

---

## 6. Signature moments (stage these, do not bury them)

1. **The plateau.** "The entire modelling stack buys +9.2 points over picking
   the most deviant machine; three counters buy +10.1."
2. **The absent regime.** AUC 0.55 for loss and quality — at chance, not below.
   Say it plainly; a classifier with no signal fits noise.
3. **The confession.** Binary presence 0.6636 ≈ exact counts 0.6638. Put it in
   results, not limitations. It buys credibility.
4. **The exception.** Delay: separable (0.98) but under-exploited (0.43). Explain
   the timing mechanism; do not hide it.

---

## 7. What to cut (the information-dump list)

- The 182-row battery, window-GBM history, frontend, LLM phrasing → gone.
- The retrieval/reranking decomposition → one clause (dense 26-way candidate set).
- SWAT → one paragraph in Threats/Discussion: recall transfers (35/35),
  calibration does not (F1 0.113; clean-fire 1.00 vs 0.032; per-tick FAR 0.956).
- Severity → one paragraph in §IV (it explains the 0.4595).
- The gate → half a column (§VI), not a full section.

---

## 8. Figures and tables

| ID | Purpose | Data | Form | Width |
|---|---|---|---|---|
| Fig. 1 | pipeline + where observability enters | architecture §7 | TikZ | double |
| Fig. 2 | per-family baseline (motivation) | `station-ablation.json` | sorted bars + 1/26 line | single |
| Fig. 3 | separability by channel/regime (diagnosis) | `separability.json` | grouped bars + chance line | single |
| Fig. 4 | accuracy vs attribution quality (defence) | `leakage-robustness.json` | line, exact/50/25/line/binary | single |
| Table I | positioning, with fairness grades | curated | compact table* | double |
| Table II | baselines + four regimes | `deep_checks.json`, `separability.json` | booktabs | single |
| Table III | per-family sensor / 50% / perfect | ledger + JSON | booktabs | single |

All vector PDF, Okabe–Ito, 8 pt, single-column 3.5 in. Bold the claimed column
only; the 0.6952 row is separated by a rule and labelled **upper bound**.
No error bars where no CI exists.

---

## 9. How the headline numbers appear

- **Abstract:** 0.800/0.032, 0.4595, +9.2, 0.5607 (+0.1012 CI), 0.472/0.417,
  0.6636/0.6638. The regime AUCs 1.00/0.82–0.88/0.98/0.55.
- **Intro:** 0.4595 → 0.5607 once, as the promise.
- **Results:** the full ladder, 0.6952 labelled bound, 0.433 delay.
- **Conclusion:** 0.5607 only.

Relative framing: "+22% relative over sensor-only at realistic traceability"
(0.5607/0.4595), always beside the absolute +0.1012.

---

## 10. Anticipated objections and planned responses

| Objection | Location | Response |
|---|---|---|
| Simulator only | ¶1, §VII | Concede; controlled decomposition, not deployment; SWAT dissociation as external calibration evidence |
| Accounting = label | §V, §VII | Concede exactly; binary≈exact; the contribution is that the indicator was missing; 25%/line bound it |
| Ranker barely beats a heuristic | §IV | **Report it**: +9.2 vs +10.1 is the thesis, not a weakness |
| Single seed | §III/§VII | Deterministic pipeline; seed 1 reproduces exactly; episode bootstrap for sampling variance |
| Delay unexplained | §IV/§VIII | Four-regime table + timing mechanism |
| Below chance is impossible | §IV | We no longer claim it: 0.55 with CI, "at chance" |
| Why not 99%? | §II/Discussion | Hard benchmark's best is 0.37; those numbers are a different task with richer data |

---

## 11. Risks

1. The 0.55 AUC is less arresting than "below chance"; the hook must be the
   *absence* of the column, not a statistical paradox.
2. The most-deviant baseline at 0.368 compresses the ranker's apparent value;
   the paper must own it and pivot to the data lever.
3. Six pages with 4 figures + 3 tables is tight; Fig. 1 and Table I are the
   first to cut.
4. Delay's 0.98 separability may invite "then why not use that classifier?" —
   answer: oracle fault timing is unavailable at serve time; the probe is an
   upper bound on separability, not a deployable score.
