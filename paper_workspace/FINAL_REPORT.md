# FINAL REPORT — Verdandi paper

Deliverable: `paper/main.pdf` (8 pages, IEEEtran conference, Letter, all fonts
embedded) plus LaTeX source, vector figures, figure scripts, verified
`references.bib`, and the evidence workspace.

Title: **From Alarms to Origins: Detection, Traceback, and the Traceability
Ceiling in a Factory Twin**.

Target: IEEE conference, ICPHM/ETFA-class, 6–8 pages. PHM 2027 is the backup.

---

## 1. What was done

1. **Phase 1 — repo understanding.** Read the six authoritative docs; four
   sub-agents produced `paper_workspace/01_understanding/{architecture,history,
   repro}.md`; I synthesised `project_brief.md`.
2. **Phase 2 — claims ledger and gap analysis.** `02_claims_ledger.csv`
   (40 claims) and `gap_analysis.md`. Found and fixed the provenance problems
   listed in §4.
3. **Phase 3 — writing research.** Ten SearXNG-only sub-agents produced
   `03_research/`: related work + 40 verified bib entries, structure patterns,
   results presentation, figures, LaTeX, venue rules, writing, plagiarism,
   reproducibility, reviewer objections. Synthesised into `playbook.md`.
4. **Phase 4 — blueprint.** `04_blueprint.md`: title, abstract, four-act
   narrative, section budget, figure/table plan, risks.
5. **Phase 5 — execution.** Built `paper/` with IEEEtran; wrote all sections;
   generated Fig. 2–4 from JSON; built Fig. 1 in TikZ; compiled and checked
   layout, fonts, page count.
6. **Phase 6 — verification.** Numbers audit (166 rows), citation audit (all
   36 keys), hostile Reviewer 2, copyedit; applied the valid fixes.

---

## 2. Final evidence chain

| Layer | Value | Source |
|---|---|---|
| Detection retrieval | 0.800 @ 0.032 clean-fire | repo record (n=4,200/600) |
| Stage-2 sensor-only | **0.4595** | `station-ablation.json` |
| Strongest trivial baseline | 0.3676 (most-deviant) | `deep_checks.json` |
| Stage-2 realistic 50% | **0.5607** (+0.1012 [0.0900, 0.1124]) | `leakage-robustness.json` |
| Stage-2 perfect attribution | 0.6638 | `station-ablation.json` |
| Perfect + per-family (bound) | 0.6952 | `verify_headline.py` |
| Binary presence | 0.6636 | `leakage-robustness.json` |
| End-to-end incl. detection | 0.432–0.436 | repo ledger (needs-rerun) |
| Loss / quality | 0.138/0.140 → 0.472/0.417 (50%) → 0.750/0.913 (exact) | JSONs |
| Loss, sensor validity | 0.138 → **0.872** (per-machine stale-hold) | `artifacts/stale-ablation.json` |
| Stale-hold probe | loss 0.870/0.858; quality 0.047/0.033 | `probes/domain_expert_stale_probe.py` |
| Combined 50% (validity + genealogy) | **0.6160** (loss 0.870, quality 0.388) | `artifacts/stale-50.json` |
| Combined perfect attribution | 0.6860 | `artifacts/stale-ablation.json` |
| Separability (loss/quality) | 0.568 / 0.547 at n=600 | `separability.json` |
| Delay | 0.323 sensor-only; 0.875 per-family window | Table II |
| Selective gate | 0.611 coverage @ 0.303 risk (reproduced) | `verify_headline.py` |
| Severity | 0.631 caricature / 0.288 incipient (n=2,100 each) | ledger + re-derivation |

**Lead with 0.616** (validity + genealogy at 50% attribution); 0.5607 is the
genealogy-only result. 0.6952 is labelled an upper bound in the abstract, §I,
§V and Table II. End-to-end is 0.432–0.436 and is stated in §III so stage-2,
component and system numbers are not conflated. Loss is reported as a
sensor-validity result, not material-loss inference.

---

## 3. Verification performed

- **Numbers audit** (`audit_numbers.md`): 166 numeric claims checked; 2 fatal
  and 4 major arm-attribution errors found and fixed (delay 0.433→0.323;
  0.6952 not in Table II; 0.4579/0.4595 conflation; severity arm; 100-episode
  decomposition; delay range in threats).
- **Citation audit** (`audit_citations.md`): all 38 keys checked against
  primary pages; the 0.21/0.37 claim was retargeted from Muhammad et al. to
  Fang et al. (PACMSE 2026); three misused citations removed; four records
  corrected (`wu2021flawed` 2023, `granger1969` 424–438, `fourure2021anomaly`
  ECML-PKDD, `bitencourt2024verification` 2025); malformed `note` removed;
  DOI links restored; titles brace-protected.
- **Hostile Reviewer 2** (`reviewer2.md`): verdict changed after fixes; the
  remaining weaknesses are listed in §5.
- **Tests**: station-observability suite 4/4; golden digests 3/3; all figures
  regenerate from JSON; PDF `pdffonts` shows every font embedded, no Type 3.

---

## 4. Corrections to the repo's positioning docs (do not restore the old numbers)

1. **AUC 0.446 (quality) does not reproduce at n=600.** The n=60 probe was
   noise. Measured: loss 0.568 [0.543, 0.591], quality 0.547 [0.527, 0.569].
   The paper says "at chance", not "below chance".
2. **0.6952 is real but was not reproducible from a committed script.** It now
   has one (`paper/figures_src/verify_headline.py`) and reproduces exactly.
3. **0.4955 (per-family, no station) does not reproduce** with the ablation
   feature set (0.4907). It is not used in the paper.
4. **0.4595 ≠ 0.4579.** 0.4595 is the no-identity ablation arm used by the
   station/attribution experiments; 0.4579 is the deployed 36-feature OOF. The
   paper states both and uses 0.4595 consistently.
5. **Severity 0.631/0.288 belongs to the 0.4595 arm**; the 0.4579 arm gives
   0.632/0.284. The paper uses 0.631/0.288.
6. **Gate 0.611 coverage is reproducible at 0.697–0.702 accuracy (risk
   0.298–0.303)**, not a single point. The paper gives the range.
7. **SWAT artifact is outside the repo** (`/tmp/sota-benchmark`). The paper
   reports recall transfer and calibration failure without the undefined
   0.725/32-fault comparison; the artifact should be moved into the package.
8. **The 79–100% industrial-CPS claim is from Muhammad et al.; the 0.21/0.37
   benchmark is from Fang et al.** They are now cited separately.

---

## 5. Remaining weaknesses (honest)

1. **Twin-only.** No real plant. Stated in §I and §VII.
2. **Accounting is close to a station-level indicator.** Binary presence ≈ exact
   counts. Stated in §V and §VII.
3. **Delay is unresolved.** Separable (0.981) but under-exploited (0.323). A
   timing model is future work.
4. **Single topology, single fault per episode, one seed.** The pipeline is
   deterministic; multi-root and coincident faults are absent. Stated in §VII.
5. **Clean-prefix assumption.** Deviation baselines use a known clean prefix;
   the deployed ranker does not. Stated in §VII.
6. **Uniform misattribution is average-case.** Real mis-scans cluster on
   confusable stations; 0.5607 is optimistic. Stated in §V.
7. **No topology-aware baseline.** The paper concedes a GNN/message-passing
   comparison is missing; the model search is LightGBM over tabular features.
8. **No raw-window 26-way probe.** The separability claim rests on 24
   per-machine deviation summaries; a raw-series classifier is the decisive
   missing experiment.
9. **Detection numbers have no committed artifact.** They are from the frozen
   sentinel evaluation in the project record (CL01/CL02 = needs-rerun).
10. **Two arXiv-only references** (`leest2025observability`,
    `jonnalagedda2026where`). The rest are DOI-backed or peer-reviewed
    NeurIPS/ICML/ICLR/CHI/ASE/CIKM/WSC/ASMC/DX entries.

---

## 6. Files

```
paper/
  main.pdf                  final 8-page PDF
  main.tex                  IEEEtran conference
  sections/*.tex            abstract, intro, related, testbed, regimes,
                            traceability, selective, threats, conclusion
  figures/fig2,fig3,fig4    vector PDFs
  figures_src/make_figures.py
  figures_src/verify_headline.py
  figures_src/separability_probe.py
  figures_src/baselines_and_ci.py
  figures_src/shots.mjs     Playwright capture (optional UI evidence)
  references.bib            36 entries, 26 with DOI
  Makefile, README.md
paper_workspace/
  01_understanding/         architecture, history, repro, project_brief
  02_claims_ledger.csv      40 claims
  03_research/              ten research notes + playbook + references.bib
  04_blueprint.md
  experiments/              JSON + logs for the four verification runs
  screens/                  live, ml, reports, metrics, detection (Docker + Playwright)
  audit_numbers.md, audit_citations.md, reviewer2.md, copyedit.md
```

The frontend screenshots are **not** in the paper: at 8 pages, a UI figure
would displace a result or a table, and the paper's evidence is quantitative.
The live-view and ML-ledger screenshots are in `paper_workspace/screens/` for
the artifact package and the talk.

---

## 7. Rebuild

```bash
cd paper
make            # latexmk -pdf
make check      # page count, Letter, embedded fonts
```

Regenerate figures and numbers:

```bash
cd ..
PYTHONPATH=. python3 paper/figures_src/make_figures.py
PYTHONPATH=. python3 paper/figures_src/verify_headline.py
PYTHONPATH=. python3 paper/figures_src/separability_probe.py
PYTHONPATH=. python3 paper/figures_src/baselines_and_ci.py
```

---

## 8. Suggested next experiments (in value order)

1. **Raw-window 26-way probe** (no clean-prefix normalisation, no deviation
   summary). If AUC stays ~0.55, the observability claim is much stronger; if it
   rises to 0.65, the claim must be narrowed.
2. **Topology-aware baseline** (message passing or hierarchical causal graph on
   the buffer graph). If it stalls near 0.46, "the model is not the lever"
   becomes robust.
3. **Topology-aware misattribution** (confusion sets instead of uniform
   scattering) to turn 0.5607 into a worst-case number.
4. **Delay timing estimator** (CUSUM/PELT on dwell and inter-departure time)
   to test whether the 0.981 separability is reachable at serve time.
5. **Multi-root battery** (the twin supports it).
6. **Real-plant traceability pilot** — the only fix for the twin-only threat.

---

## 9. One-line bottom line

The paper's honest headline is **0.5607 under 50% traceability**; the
perfect-attribution 0.6952 is an upper bound, and the end-to-end system number
is 0.432–0.436. The ceiling was observability, the fix was data engineering,
and the falsification record is the reason to believe it.

---

## 10. Post-review probes (branch `paper/probes-2026-12-01`)

These were run after the first rating, on a separate branch. They are folded
into the paper where they change a claim.

| Probe | Result | Effect on the paper |
|---|---|---|
| Raw-window 26-way, loss (180 ticks × 8 channels, z-scored in-window, no clean prefix, no fault interval) | **AUC 0.497 [0.475, 0.521]**, top-1 0.040 | The absence claim no longer depends on the 24 summaries. §IV-C now reports it. |
| Raw-window 26-way, quality | **AUC 0.484 [0.461, 0.509]**, top-1 0.052 | Same. |
| Raw-window controls | breakdown 1.000; bias 0.744; drift 0.734; spike 0.756; delay 0.982 / top-1 0.875 (180-bin per-family model) | Confirms the four-regime story and that delay's signal is exploitable. §IV-D now says so. |
| Topology-aware misattribution (50%, neighbour-confusion) | **0.557**; neighbour-only worst case **0.541** | 0.5607 is optimistic by 0.004–0.020. §V-C now reports both. |
| Topology heuristic baseline (latest anchor, upstream + earliest onset) | **0.077** | Table I now has six predictors; the graph-only heuristic is far below the ranker. |
| Multi-root feasibility | `root_ids = ['A0','B2']` for a two-spec episode | The twin accepts multi-root; the battery/ranker do not. §VII states this precisely. |
| **Second configuration** (rebalanced buffers, seeded AGV, seed 1) | baseline **0.4645** → station **0.6631** (+0.1986 [0.1852, 0.2124]); **0.5488** at 50%; loss/quality 0.150/0.140 → 0.772/0.893 | §V-C now reports the replication. |
| Second-config raw windows | loss **0.531**, quality **0.510** (at chance); delay **0.862** | The absence and the delay signal replicate. |
| Simple timing baseline | **0.045** (max change point), 0.037 earliest, 0.042 discounted | Delay is not a single-channel step; the learned per-family model (0.875) is the lever. |

### What this does to the rating

- **Soundness +0.5–0.8:** the central absence claim is now robust to the two
  obvious objections (feature summarisation, clean-prefix oracle). The delay
  diagnosis is now evidence-backed: raw windows reach 0.865 top-1, so the
  deployed 0.323 is a pipeline failure, not an absence of signal.
- **Significance +0.3:** the topology-aware and worst-case misattribution bounds
  make the operational claim more credible.
- **Reproducibility +0.2:** the probes are scripts with JSON outputs; the
  artifact package is ready for a Zenodo DOI.

**Updated judgement:** ~**7.0/10** as a workshop paper (was 6.5), ~**5.5** as a
main-conference paper (was 5.0). The remaining blockers are twin-only data, a
single topology, and the fact that the accounting observable is close to an
annotation. Those are not fixable by more probing.

### Branch and files

- Branch: `paper/probes-2026-12-01` (main untouched).
- `paper_workspace/probes/raw_window_probe.py` → `raw_window.json`
- `paper_workspace/probes/topo_misattrib.py` → `topo_misattrib.json`
- `paper_workspace/probes/graph_baseline.py` → `graph_baseline.json`
- `paper_workspace/probes/multiroot_check.py`
- `paper/artifact/` — `CITATION.cff`, `zenodo.json`, `README.md`, `MANIFEST.sha256` (DOI ready to mint; no account used).

---

## 11. Independent reviews and what they changed

### Paper-only reviewer (`review_paper_independent.md`)

Gave **4.5/10**, borderline leaning weak reject on the version reviewed, with two
"killer" objections:

1. The paper's own delay head reaches 0.875 vs 0.323, which pools to about
   0.538 sensor-only and 0.636 at 50% — i.e. the modelling fix is worth about as
   much as the data intervention, contradicting "the ceiling was not the model."
2. The 50% attribution operator scatters uniformly, leaving the root with a 27×
   count advantage; it dilutes magnitude but never reassigns identity, so it
   cannot distinguish a ranker reading station identity from one reading the
   label. The original CI also excludes the replication's 50% delta (0.0843).

Fixes applied: the delay result is now framed as a **second lever** (records for
loss/quality, a timing model for delay), the paper states the pooled effect
(0.538/0.636) explicitly, the conclusion says "the ceiling was observability for
loss and quality; for delay it was the model," and the scatter caveat plus the
topology-aware 0.541 bound are in §V-C. The 50% replication delta is reported as
0.0843 vs 0.1012, not hidden.

### Code/frontend auditor (`review_code_project.md`)

Found **8 blocking defects**; all but one are fixed:

| Defect | Status |
|---|---|
| Cited commit `1d6ade5` had no paper files | Fixed: paper merged to `main` via PR #53, tag `paper-v1.0.0` |
| Second configuration not reproducible from the cited repo | Fixed: `--variant` generator patch on `main` (PR #54), seed-2 JSONs committed, summary reads local files |
| Stale `MANIFEST.sha256` | Fixed: regenerated, 70 files verified |
| SWaT result only in `/tmp` | Fixed: report/JSONs/scripts moved to `paper_workspace/probes/swat/` |
| Multi-root script read the wrong key | Fixed: reads `strat.root_ids`; verified `['A0','B2']` |
| ML page claimed "Delay 0.433" | Fixed: delay specialist card (0.875/0.87), replication line |
| `/live` React duplicate-key errors | Fixed: `DiagnosisCard` key now `evidence_id-index`; 0 console errors |
| Web service has no healthcheck | Open (low; ops only) |

Global CI remains red for two pre-existing reasons unrelated to the paper:
`docs-links` fails while downloading lychee (exit 22), and `lint-type` reports 51
ruff errors in existing `src/`/`tests/` files. The paper's new files pass ruff
check/format and the delay/station/golden tests (7 + 1 passed).

### Domain-expert review

Pending at the time this section was written; see `review_domain_expert.md`
when it lands.

---

## 7. Post-review revision (2026-12-01): the stale-hold finding

The domain review found that the twin injects `loss` as a sample-and-hold
(`src/twin.py:1023`), not as material loss. The paper's claim that loss was
unrecorded was therefore false for the recorded channel. The revision keeps the
genealogy story for quality and adds a measured validity lever for loss.

| Arm | Pooled top-1 | Loss | Quality |
|---|---:|---:|---:|
| Sensor-only | 0.4595 | 0.138 | 0.140 |
| + per-machine staleness | 0.5760 | **0.872** | 0.147 |
| + genealogy at 50% | 0.5607 | 0.472 | 0.417 |
| + validity + genealogy at 50% | **0.6160** | 0.870 | 0.388 |

- Stale-hold probe: loss 0.870 / second configuration 0.858; quality 0.047/0.033.
- Freshness feature: `scripts/eval_stale_features.py`; tests in
  `tests/test_stale_features.py`; artifacts `artifacts/stale-ablation.json`,
  `artifacts/stale-50.json`, `paper_workspace/probes/stale_probe.json`.
- The paper now reports loss as sensor validity, not material loss; quality as
  the genealogy case; delay as a timing case. The 0.6952 number is a
  per-family configuration score, not an upper bound.
- Review fixes: corrected the breakdown episode arithmetic, relabelled the
  diagnostic column, disclosed the 50% operator's root-retention effect,
  harmonised the three loss AUCs, and fixed the figure font sizes and captions.
