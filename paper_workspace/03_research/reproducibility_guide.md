# Reproducibility & Artifact Plan — Verdandi

Scope: the paper as drafted in `research-paper/Verdandi_IEEE_Research_Paper.tex`
(simulation-based digital twin, 26-machine topology, LightGBM LambdaRank,
4,200 fault + 600 clean episodes, 96,000 OOF windows). Grounded in
`paper_workspace/01_understanding/repro.md` (audited at HEAD `1d6ade5`).

---

## 1. Current standards, and what a reviewer actually checks

**ACM Artifact Review and Badging v1.1** defines three independent badges.
*Artifacts Available* needs only a DOI on a "publicly accessible archival
repository" with a permanence plan; personal web pages are unacceptable and the
artifact need not be complete
([acm.org](https://www.acm.org/publications/policies/artifact-review-and-badging-current)).
*Evaluated – Functional* requires it to be "documented, consistent, complete,
exercisable" with evidence of validation; *Reusable* adds documentation good
enough to "facilitate reuse and repurposing". A DOI alone earns only the first
badge — the only one our current tree could claim.

**ML Reproducibility Checklist v2.0** (Pineau, NeurIPS/PMLR) is what reviewers
tick in practice: dataset statistics and splits, a link to "a downloadable
version of the dataset or simulation environment", dependency specification,
training and evaluation code, pre-trained models, and — most often failed —
"README file includes table of results accompanied by precise command to run to
produce those results", plus hyper-parameter ranges, the exact number of runs,
variation, runtime, and computing infrastructure
([checklist PDF](https://cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf)).

**IEEE** has no hard mandate: authors are "encouraged to share their data,
code, and other research outputs"
([IEEE Open Science statement](https://www.ieee.org/publications/index/ieee-statement-of-support-open-science)),
with Code Ocean integration and a reproducibility-badge pilot at IEEE Access
([IEEE Author Center](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/research-reproducibility/),
[Access pilot](https://ieeeaccess.ieee.org/authors/reproducibility/)). AESS
Transactions asks for all files needed to recreate results plus a README
([AESS author info](https://ieee-aess.org/publications/transactions-aes/author-information)).

**What an AE reviewer does in the first ten minutes:** reads a claims table
(claim → figure/table → command → expected output → tolerance), runs the
one-command path, checks the artifact stayed self-contained. POPL asks for
"a series of commands that generate evaluation data, and then a claim-by-claim
list of how to check that the evaluation data is similar to the claims",
including the file each command writes
([POPL 2027 AE](https://popl27.sigplan.org/track/POPL-2027-artifact-evaluation)).
CODECHECK is the floor: "was the code reproducible once for someone else?" —
output count and existence are checked, contents left to the reader
([CODECHECK](https://codecheck.org.uk/guide/community-workflow-author.html)).
Committees report that a missing claim-to-command map, not missing novelty, is
the dominant failure mode ([ACM EA study](https://doi.org/10.1145/3696630.3728623)).

---

## 2. What to publish for this paper

| Item | Concrete decision for Verdandi |
|---|---|
| Code | Git tag `v1.0-paper`, Software Heritage archived (SWHID, now ISO/IEC 18670 — [SWHID](https://www.softwareheritage.org/software-hash-identifier-swhid/)) |
| Simulator | `simpy==4.1.2` pinned; record the kernel/twin schema hash (`docs/` has versioned twin schemas) |
| Data | Ship **both**: `m0b_mass_*.parquet` (1.05 GB, zip → fits Zenodo's 50 GB/100-file record limit — [Zenodo FAQ](https://support.zenodo.org/help/en-gb/1-upload-deposit/80-what-are-the-size-limitations-of-zenodo)) **and** `gen_mass_battery.py --n-per-cell 300 --n-clean 600 --seed 0` with the RNG seed list |
| Model | Ship `stage2-oof.npz` (already git-tracked, sha256 `0ce964a6…bdf8bf`) + OOF predictions `oof_identity.parquet`; do **not** ship the boosted trees as the primary evidence — OOF preds are smaller and sufficient |
| Commands | One `make reproduce` or `run.sh`, plus per-claim commands |
| Environment | `uv.lock` (or `conda-lock.yml`) + `python3.12`; **`lightgbm` must be added to a requirements file** |
| Runtime/hardware | 8-core CPU, 16 GB RAM, ~1.4 GB disk, ~35 min full chain; no GPU |
| Hashes | sha256 for every artifact the README quotes (`stage2-oof.npz`, each parquet, both JSONs) |

Note the trap: `gen_mass_battery.py` defaults to `--n-per-cell 100`. Omitting
the flag yields a 1,400-episode battery and different numbers. State the flag in
the README and make the script warn when `n != 4200`.

`uv.lock` pins exact versions "including the dependencies your dependencies
pulled in, with a checksum" ([uv docs](https://docs.astral.sh/uv/concepts/projects/sync/));
`conda-lock` is equivalent for a conda base
([conda-lock](https://aaltoscicomp.github.io/python-for-scicomp/dependencies/)).
Pin `pandas`/`scikit-learn` at installed versions or state the audit's drift
(pandas 3.0.6 vs 2.2.3, sklearn 1.9.1 vs 1.5.0) in writing.

---

## 3. `README_REPRODUCE.md` structure

Order by reviewer cost, not by pipeline order.

1. **Header block** — artifact version/DOI, git commit + SWHID, licence,
   contact, date, "last verified by <name> on <hardware>".
2. **One-command path** (~2 s, zero dependencies): the sha256 + argmax check on
   the tracked `stage2-oof.npz`, which reproduces 0.4579 with `numpy` alone.
   This is the "kick-the-tires" answer and should be line 1.
3. **Claim table** — the core artifact, and the thing reviewers grade against:
   `paper claim | table/figure | command | expected value | tolerance | runtime`.
   Five rows: detector F1 0.846/0.807, retrieval 0.800, top-1 0.667 votable,
   top-1 0.461 pooled, gate closed (zero coverage).
4. **Step-by-step path** — numbered, each step: command, input artifact, output
   file, expected log line, wall-clock. Explicit `PYTHONPATH=.` (or better, a
   `pyproject.toml` so it stops being tribal knowledge).
5. **Environment** — exact `uv sync --locked`, Python version, CPU/RAM/disk,
   "no GPU, no network required".
6. **Expected numbers with tolerance** — 4 dp plus "±0.0000 (deterministic)" or
   "±0.002 across seeds". Never a bare number without a tolerance column.
7. **Troubleshooting** — the failures we already know: missing `lightgbm`;
   `stage2-rank.txt` / `battery.csv` absent so `test_stage2.py` and
   `check_gates.py` error (environment gap, not defect); `eval_stacked.py`
   *overwrites* the tracked npz (copy first); the other onsets builder OOMs —
   use the sharded one.
8. **Known limitations** — link to §5/§6 of this plan.

---

## 4. Data and software citation, licence

- **Deposit** code+data as one Zenodo record, `resourceTypeGeneral: Software`,
  `relatedIdentifier` back to the paper DOI, ORCID per creator, `version` set
  ([DataCite software guide](https://support.datacite.org/docs/software-citation-and-reuse)).
- **Cite your own artifact in the references**, not a footnote: FORCE11 says
  software belongs "in the metadata of the citing work … not … separated", with
  persistent, version-specific identification
  ([FORCE11](https://force11.org/info/software-citation-principles-published-2016)).
- **Licence**: code Apache-2.0 (patent grant, no ambiguity for industrial
  readers), data CC-BY-4.0. MIT is fine and shorter; avoid NC terms on code
  ([permissive comparison](https://research-data-management.github.io/research-software-licensing/choose_a_license/03_permissive/)).
- **Dependencies**: SimPy by version+URL (4.1.2, MIT,
  [PyPI](https://pypi.org/project/simpy/)); NumPy via Harris et al., *Nature*
  585:357–362, DOI 10.1038/s41586-020-2649-2
  ([numpy.org](https://numpy.org/citing-numpy/)); LightGBM via Ke et al., NIPS
  2017, 3149–3157 ([ACM DL](https://dl.acm.org/doi/10.5555/3294996.3295074)).
  One consolidated paragraph, not twelve reference entries.

---

## 5. Honest reproducibility statements — three templates

**A. Single-seed, CPU-only, simulated data, model shipped as predictions.**
> All results come from one synthetic corpus generated with seed 0
> (`gen_mass_battery.py --n-per-cell 300 --n-clean 600 --seed 0`; 4,200 fault,
> 600 clean episodes) on a single 8-core CPU host; no GPU was used. We report a
> single training run per configuration with the ranker seed fixed at 0 and
> `deterministic=True`; we do not report seed variance, so differences below
> ~0.002 top-1 should not be treated as meaningful. The generator, seeds,
> out-of-fold predictions, and every command are archived at [DOI]; boosted-tree
> binaries are not shipped because the OOF predictions are the object the paper's
> numbers are computed from. All results are internal validation on simulated
> data and do not establish performance on a physical plant.

**B. Artifact-first, with explicit non-reproducible items.**
> The artifact at [DOI] reproduces the pooled detector and pooled ranker results
> end-to-end in ~35 min on CPU. Two reported figures are *not* regenerable from
> the archived tree: the per-family + station combination (0.6952) has no
> committed runner, and the sentinel-agreement feature variant lacks a frozen
> OOF file. We therefore label these as single-measurement observations rather
> than reproducible results. The station-accounting ablation (0.4595 → 0.6638)
> and the attribution ablation (0.6638/0.5607/0.4760/0.5169) are fully
> regenerable from the archived battery.

**C. Short form, for a 4-page workshop limit.**
> Code, simulator seeds, the 4,200-episode battery, and OOF predictions are at
> [DOI] (Apache-2.0 / CC-BY-4.0). One command reproduces the pooled top-1
> baseline from a git-tracked `.npz` in seconds; the full chain takes ~35 min on
> 8 CPU cores. Results are single-seed and simulation-only; no hardware or
> field data was used, and no seed-variance study was run.

---

## 6. Threats to reproducibility, specific to this project

1. **Frozen OOF without a generator.** `oof_identity.parquet` feeds every
   diagnosis number, but nothing regenerates it; `frozen_oof.parquet` is absent
   entirely, so sentinel features silently fall back to OFF. A reviewer cannot
   tell "variant off" from "artifact missing".
2. **Ad-hoc per-family combination.** 0.6952 and 0.4955 exist only in a commit
   message and `docs/`; `eval_station_features.py` fits one pooled model. The
   most attackable claim in the paper.
3. **Battery regeneration changes all numbers.** Only `stage2-oof.npz` survives
   a fresh clone; the 1.05 GB battery is gitignored, so a full chain is ~27 min
   of regeneration and any simulator edit shifts every downstream figure.
4. **Ranker CV seed.** `_episode_folds` uses `StratifiedGroupKFold` on md5 family
   ids — good — but one seed makes the 0.6638 figure a point estimate of
   unmeasured sensitivity.
5. **0.4595 vs 0.4579 conflation.** Two feature matrices, 0.0016 apart, both
   called "sensor-only". Do not present them as one measurement.
6. **Undeclared ranker dependency** — `lightgbm` is in no requirements file.
7. **Environment drift** (pandas 3.0.6 vs 2.2.3, Python 3.14 vs CI 3.12) while
   the paper implies bit-identical reruns.
8. **Synthetic-only validity** — no external cohort; simulation cannot bound
   field performance ([synthetic-data guidance](https://arxiv.org/abs/2504.18544)).
9. **Single seed, no variance reporting** — criticized since
   [Bouthillier et al.](https://arxiv.org/abs/2103.03098) and
   [Picard](https://arxiv.org/abs/2210.13393).

---

## 7. Minimal artifact checklist (10 items, pre-submission)

1. [ ] `lightgbm` (and `pytest`) added to a pinned requirements file; `uv.lock` committed.
2. [ ] Per-family runner committed, or 0.6952/0.4955 relabelled as non-reproducible.
3. [ ] Battery `m0b_mass_00..11.parquet` zipped and uploaded (≤50 GB, ≤100 files).
4. [ ] `oof_identity.parquet`, `onsets.parquet`, `stage2-oof.npz` uploaded with sha256.
5. [ ] Generator script archived with explicit `--n-per-cell 300 --n-clean 600 --seed 0`.
6. [ ] `README_REPRODUCE.md` claim table: 5 rows, command + expected value + tolerance.
7. [ ] One-command path runs on a clean machine in <2 min with no battery.
8. [ ] Full chain timed on recorded hardware; runtime and disk stated.
9. [ ] Zenodo DOI reserved, Apache-2.0 + CC-BY-4.0, ORCIDs and paper DOI linked; SWHID archived.
10. [ ] Reproducibility statement (template A/B/C) + threats list pasted into the paper's limitations.

---

**Sources:** ACM badging v1.1; ML Reproducibility Checklist v2.0; IEEE Author
Center + Access pilot; POPL/ISSTA AE guidance; CODECHECK; ctuning AE review
guide; Zenodo FAQ; DataCite software guidance; FORCE11 principles; Software
Heritage SWHID; uv/conda-lock docs; NumPy and LightGBM citation pages. All URLs
inline above.
