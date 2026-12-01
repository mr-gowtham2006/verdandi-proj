# Paper build

Title: *From Alarms to Origins: Detection, Traceback, and the Traceability
Ceiling in a Factory Twin*.

## Build

```bash
cd paper
make            # latexmk -pdf, IEEEtran conference
make check      # page count, page size, embedded fonts
```

TeX Live 2026 (TinyTeX) is installed at `~/.TinyTeX`; the required packages are
`ieeetran`, `booktabs`, `siunitx`, `microtype`, `flushend`, `courier`, `pgf`,
`sttools`, `caption`, `subcaption`, `multirow`.

## Regenerate the data figures

```bash
cd ..            # repository root
PYTHONPATH=. python3 paper/figures_src/make_figures.py
```

Inputs (all committed or reproduced by the scripts below):

| Figure | Source |
|---|---|
| `fig2_per_family.pdf` | `artifacts/station-ablation.json` |
| `fig3_separability.pdf` | `paper_workspace/experiments/separability.json` |
| `fig4_ladder.pdf` | `artifacts/leakage-robustness.json`, `paper_workspace/experiments/headline_verification.json` |
| Fig. 1 (pipeline) | inline TikZ in `sections/testbed.tex` |

## Regenerate the paper's numbers

```bash
PYTHONPATH=. python3 paper/figures_src/verify_headline.py
PYTHONPATH=. python3 paper/figures_src/separability_probe.py
PYTHONPATH=. python3 paper/figures_src/baselines_and_ci.py
```

These write to `paper_workspace/experiments/`. They read the battery shards and
the out-of-fold artifacts; they do not regenerate the battery.

## Layout

- `main.tex` — preamble, title, author block, section inputs, bibliography.
- `sections/` — one file per section; abstract is `sections/abstract.tex`.
- `figures/` — vector PDFs only; no raster except the optional UI screenshots
  in `../paper_workspace/screens/` (not used in the paper).
- `references.bib` — 40 verified entries; IEEEtran.bst.
