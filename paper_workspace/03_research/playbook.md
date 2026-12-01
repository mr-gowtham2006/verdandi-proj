# Playbook — how this paper will be written

Synthesis of the ten research notes in this directory, the claims ledger, and
the repo evidence. Decisions, not options. Where a note contradicts another,
the resolution is stated.

---

## 1. What kind of paper this is

**An empirical measurement study with a system artifact.** Not a new algorithm,
not a framework paper, not a benchmark paper. The unit of contribution is a
finding with an `n` and a lineage. This decides everything below: no method name
in the title, no "we propose", no SOTA table as the centrepiece.

**Venue.** IEEE conference, ICPHM/ETFA-class, 6 pages including references,
IEEEtran `conference`, single-blind, archival. PHM 2027 is the backup if the
deadline is missed. (Reason: PHM/ICPHM review criteria explicitly accept
simulation validation; TII/JMS would desk-reject for lack of plant data.)

**Title.** Three candidates, none containing "framework" or "digital twin
framework":
1. *Observability Is the Ceiling: What Actually Limits Factory Fault Diagnosis*
2. *The Plant Does Not Record Where the Defect Came From*
3. *Diagnosis Fails Before the Model Does: A Measured Decomposition*

---

## 2. The argument, in one paragraph

Detection on a 26-machine factory twin is solved (0.800 retrieval, 0.032
clean-fire). Diagnosis is not: a 26-way ranker reaches 0.4595 pooled top-1.
The failure is not model capacity — six feature arms move it by ≤0.002, machine
identity is worth +0.0016, and two fault families leave no machine-level
signature in any recorded channel (AUC 0.558 and 0.446). It is observability:
the plant does not record which station produced the scrap, reject or defect.
Adding three counter-only per-station accounting channels lifts pooled top-1 to
0.6638 under perfect traceability and to **0.5607 under a realistic 50%-correct
attribution regime**; the two dead families move from 0.138/0.140 to
0.472/0.417. The gain needs *station* identity (line-level: 0.5169) and does not
need magnitude (binary presence: 0.6636 ≈ exact 0.6638).

---

## 3. Structure and budget (6 pages, 105 column-inches)

| § | Content | col-in | Visuals |
|---|---|---|---|
| Abstract | 5 moves: stakes → gap → design with n → 3 findings → consequence | 4.0 | — |
| I Intro | alarm≠cause; diagnosis evaluated as a modelling problem; 3 contributions; what we do not claim | 10 | — |
| II Related work | 4 short clusters + one positioning table | 7 | Table I |
| III Testbed | twin, 7 families, severity rungs, detection, ranking, metric definitions, CV, seeds | 16 | Fig. 1 (pipeline) |
| IV Why diagnosis fails | per-family spread; separability by channel; six killed arms | 18 | Fig. 2 (bars), Fig. 3 (AUC) |
| V The fix and its robustness | three counters; exact; 50/25/line/binary; binary≈exact; per-family table | 20 | Fig. 4 (ladder), Table II |
| VI Threats to validity | six items, one mitigation each | 5 | — |
| VII Discussion & conclusion | what to instrument; ceiling; 0.5607 | 5 | — |
| References | 25–30 entries | 9 | — |
| **Total** | | **≈104** | 4 fig + 2 tab |

**Order decision:** threats to validity *before* the conclusion and after
results (Faubel/Berglund pattern), not buried in the conclusion. Related work
stays short because at 6 pages the intro carries the gap.

**Contribution list (3, not 5):**
- C1: a measured decomposition showing the constraint is observability, not capacity;
- C2: a realistic-traceability evaluation of per-station accounting (0.4595 → 0.5607), with the two dead families as the mechanism;
- C3: the leakage-robustness ladder, including the admission that binary presence ≈ exact counts and that line-level traceability destroys the gain.

Each contribution sentence ends with a number and a section pointer.

---

## 4. Numbers policy (non-negotiable)

- Lead with **0.5607**. 0.6952 appears once, labelled "perfect-traceability upper bound".
- Baseline is **0.4595** (no-identity ablation arm, same harness as the station and
  attribution arms). Footnote 0.4579 as the stage-2 OOF arm; never conflate.
- Unit of `n` is the **episode** (4200 fault / 600 clean). Never write n=109,200.
- Every result gets a 95% **episode-bootstrap** CI where one exists; no mean±SD
  substitution. Single-seed results say "seed 0"; the second seed is reported as
  a stability check, not as an error bar.
- Three decimal places for accuracies, four for AUC, one for percentages only
  when the denominator is explicit.
- Label every table row **MEASURED / DERIVED / UPPER BOUND**. Keep the labels in
  the caption, not the prose.
- The 50%-attribution per-family row is complete (all 7 families are in
  `leakage-robustness.json`); the positioning note that "others not measured"
  is stale — correct it.

---

## 5. Tables and figures

| ID | Purpose | Source | Type | Width |
|---|---|---|---|---|
| Fig. 1 | pipeline and where observability enters | `architecture.md` §7 | TikZ block diagram | double |
| Fig. 2 | per-family baseline bars (motivation) | `station-ablation.json` | bar, sorted, 1/26 chance line | single |
| Fig. 3 | root-vs-other AUC by channel family | `separability.json` | grouped bars, chance line | single |
| Fig. 4 | accuracy vs attribution quality (defence) | `leakage-robustness.json` | line + markers, exact/50/25/line/binary | single |
| Table I | positioning: task, data, metric, number, fair? | curated | small table* | double |
| Table II | per-family: sensor / 50% / perfect | ledger + JSON | booktabs, bold best | single |

Rules: bold the claimed column only; upper-bound row separated by a rule and
hatched in Fig. 4; no error bars where no CI exists (do not invent); captions
self-contained (what, n, seed, metric).

---

## 6. Statistics and baselines

- Report the paired bootstrap CI for the station delta (+0.2043
  [+0.1907, +0.2183]) and compute one for the realistic delta (+0.1012).
- **Add the trivial baseline suite** (E5): random 0.0385, most-deviant,
  last-alarm/anchor, most-down, family-prior, teacher-only. Without it, 0.4595
  has no reference class and a reviewer will say so.
- AUC is separability, never "accuracy". Below-chance AUC at n=600 is reported
  as "not distinguishable from chance", not as a paradox.
- The gate is reported as *sensor-only, held-out 2100/2100, target coverage
  0.60*; it is not end-to-end coverage and not 50%-attribution.

---

## 7. Positioning and SOTA

- Use the propagation-aware RCA benchmark (mean top@1 0.21, best 0.37) as the
  **only** quantitative external anchor, and say in the same sentence that the
  domain differs.
- Never compare to microservice retrieval (98–100%): the candidate set is
  trivial there.
- TEP (~0.90) classifies fault *type*, not culprit machine; say so if cited.
- The 99.4% LLM-agent result may appear only as "a different task and a
  different benchmark"; it is not a defeat and not a baseline. Verify its
  benchmark before the sentence is written.
- The SWAT result is a **dissociation**: recall transfers (35/35), calibration
  does not (F1 0.113 vs 0.725; clean-fire 1.00 vs 0.032). Report per-tick FAR
  0.956. Do not call it a transfer success.

---

## 8. Integrity and originality

- Draft every sentence from the evidence, never from `RELATED_WORK.md`'s
  compressed abstract cells. Those cells are a reading list, not prose.
- Cite the source for every specific claim; quote only when the wording matters,
  with quotation marks and a page/§.
- Self-reuse: our numbers and tables are ours, but any text reused from the
  repo docs or the old draft is rewritten and disclosed if the venue asks.
- AI assistance: disclose in Acknowledgments (system, sections, level) if the
  venue requires; a human verifies every citation and number.
- Run an institutional similarity check if available; fix single-source blocks
  ≥5% first, then related work, then methods boilerplate.
- Never cite a paper whose full text we have not opened. `references.bib` is
  built only from verified entries.

---

## 9. LaTeX and build

- `\documentclass[conference]{IEEEtran}`; `\IEEEoverridecommandlockouts`.
- Preamble: `amsmath,amssymb,graphicx,booktabs,multirow,siunitx,xcolor,microtype,hyperref` (last), `balance` only on the final page.
- Bibliography: `IEEEtran.bst` with BibTeX; DOI/URL in `note` (IEEEtran.bst ignores
  `doi`/`url` fields).
- Build: `latexmk -pdf -interaction=nonstopmode`; `pdffonts` must show every font
  embedded, no Type 3; page size Letter; no `geometry`, no font changes.
- Anonymise only if the chosen venue is double-blind (ICMLA/DeepTest); ICPHM/ETFA
  and PHM are single-blind.

---

## 10. The five things that will get this rejected, and the answer

1. **"It is a simulator."** Concede in the first paragraph; frame as a controlled
   testbed that isolates observability, not as a plant deployment; add the SWAT
   dissociation as external evidence about *calibration*, not diagnosis.
2. **"The accounting channels are the label."** Concede exactly: binary presence
   ≈ exact counts; the observable is a station-level indicator. The contribution
   is that this indicator was missing, and the 25%/line-level results bound it.
3. **"No baseline."** Add E5.
4. **"Single seed."** Add seed 1; report both.
5. **"Delay is unexplained."** Add the mechanism paragraph (E7): delay propagates
   as an arrival shift; the anchor is downstream and direction features cannot
   separate root from same-path upstream machines.

---

## 11. Reference strategy

- 25–30 citations, all from `references.bib` (verified entries only).
- Four clusters, 5–7 each: (i) RCA benchmarks and evaluation critique;
  (ii) industrial RCA / fault propagation; (iii) observability, traceability and
  material accounting; (iv) selective prediction (one paragraph, future work).
- Digital-twin and causal-discovery citations appear only where they do real
  work: twin validity, and "our causal features added zero, which is a
  weak-implementation result, not a refutation".
- No citation without a DOI/URL that was opened; no secondary-listing metadata.

---

## 12. Open decisions for Checkpoint 3

1. Math density: one metric-definition block + the bootstrap procedure, or prose only.
2. Whether to include a short algorithm box for the attribution-degradation protocol.
3. Artifact/data-availability statement: repo + Zenodo DOI, or "available on request".
4. Positioning temperature: how directly to name the 99.4% result as a different task.
