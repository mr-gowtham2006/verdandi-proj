# Artifact — From Alarms to Origins

This directory is the upload ready package for a Zenodo DOI. It contains the
paper source, the vector figures and the scripts that regenerate Tables I--II and Figs. 2--4.

## What to upload

Upload the **repository snapshot** (tag `paper-v1.0.0`) plus the generated
artifacts below. The tag is the release snapshot cited by the paper. Do **not** upload the 1.05 GB battery shards if the record size
is a concern; the generator reproduces them.

```
paper/                     LaTeX source, figures, scripts, references.bib
paper_workspace/experiments/   headline_verification.json, separability.json,
                               deep_checks.json, separability_oof.npz
paper_workspace/audit_numbers.md, audit_citations.md, reviewer2.md, copyedit.md
artifacts/stage2-oof.npz + .sha256   (git-tracked baseline, 6.5 MB)
```

Optional (large): `artifacts/m0b_mass_*.parquet` (1.05 GB), `artifacts/oof_identity.parquet`
(26 MB), `artifacts/onsets.parquet` (116 KB), `artifacts/window_cache/` (163 MB).

## Reproduce

```bash
# full chain, ~30 min, CPU only
python3 scripts/gen_mass_battery.py --n-per-cell 300 --n-clean 600 --seed 0
python3 scripts/cache_windows.py
python3 scripts/oof_identity_cached.py
python3 scripts/build_onsets_sharded.py
python3 scripts/eval_station_features.py
python3 scripts/eval_leakage_robustness.py

# paper numbers and figures
PYTHONPATH=. python3 paper/figures_src/verify_headline.py
PYTHONPATH=. python3 paper/figures_src/separability_probe.py
PYTHONPATH=. python3 paper/figures_src/baselines_and_ci.py
PYTHONPATH=. python3 paper/figures_src/make_figures.py
cd paper && make
```

## Zenodo

1. Create a new upload; choose **Software**.
2. Upload the repository archive + the optional large artifacts.
3. Paste `zenodo.json` as metadata.
4. Publish; add the DOI to the paper's data-availability sentence.
5. Tag the repository `paper-v1.0.0` and add the DOI to `CITATION.cff`.

No DOI is minted here because that requires the authors' Zenodo account.
