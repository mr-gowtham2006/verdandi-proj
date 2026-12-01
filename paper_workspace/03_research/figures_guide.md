# Figures & Visualization Guide — Verdandi (IEEE two-column)

Compiled 2026-12-01 for the five figures in `docs/PAPER_OUTLINE.md`. Every number
below is from the primary source or was measured on this host; commands shown.

---

## 1. IEEE hard requirements

| Constraint | Value |
|---|---|
| Accepted vector | PS, EPS, PDF |
| Accepted raster | PNG, TIFF (JPG only for author photos; GIF/BMP/VSD rejected) |
| Colour / greyscale raster | **> 300 dpi** |
| Black-and-white line art | **> 600 dpi**, 1 bit/pixel |
| Single-column width | **3.5 in = 88.9 mm = 21 picas** |
| Double-column width | **7.16 in = 182 mm = 43 picas** |
| Font at final size | IEEE prose says 9–10 pt; the binding floor in production checklists (TPEL, Standards) is **8 pt**, 6 pt absolute floor for in-figure captions |
| Fonts | embed **or** convert all text to outlines |
| Recommended faces | Times New Roman, Helvetica, Arial, Cambria, Symbol |

Sources: IEEE Author Center *File Formatting* / *Resolution and Size*; PELS TPEL
checklist; `mentor.ieee.org` stylegraph.pdf.

**Trap 1 — `bbox_inches='tight'` resizes the figure.** Measured here: a 3.5 in
figure saved that way gave a **247.4 pt = 3.436 in** page, so
`\includegraphics[width=\columnwidth]` silently rescales 1.019× (8 pt → 8.15 pt).
Upward is harmless; the same mechanism downward — from any label overhang — pushes
text under the 8 pt floor, invisibly. Fix: page exactly 3.5 in (§3), no rescale.

**Trap 2 — matplotlib's default `pdf.fonttype=3` emits Type 3 fonts**, which fail
IEEE checks with "fonts not embedded" (matplotlib rcParams; phyletica.org).

IEEE also asks you to verify the figure reads from a **greyscale printout**, and to
add line style, marker shape, or fill pattern as redundant encoding
(*Create Graphics → Making Line Graphs More Accessible*).

---

## 2. Palette

**Categorical — Okabe–Ito** (`jfly.uni-koeln.de/color/`; Wilke's `colorblindr`):

```
blue #0072B2   orange #E69F00   bluish green #009E73   sky blue #56B4E9
vermillion #D55E00   reddish purple #CC79A7   yellow #F0E442   black #000000
```

Order for ≤4 series: `#0072B2`, `#E69F00`, `#009E73`, `#CC79A7`.

**Sequential — ColorBrewer Blues, 5 classes** (`colorbrewer2.org`):

```
#EFF3FF  #BDD7E7  #6BAED6  #3182BD  #08519C
```

**Grey values I measured** (WCAG relative luminance → 0–255 grey):

| colour | grey | | colour | grey |
|---|---|---|---|---|
| `#0072B2` | **39** | | `#D55E00` | **57** |
| `#009E73` | **66** | | `#CC79A7` | **75** |
| `#56B4E9` | **103** | | `#F0E442` | **190** |
| `#E69F00` | **106** | | Blues 5-step | 21 → 229 |

**The pair that fails greyscale is orange (106) vs sky blue (103) — 3/255.** They
are adjacent in both the Okabe–Ito table and the matplotlib cycle, so this is the
pairing that will bite: give one a dashed stroke and a hollow marker. Blues is
monotone in luminance, so it survives by construction. WCAG 2.1 SC 1.4.11 wants
**3:1** for graphical objects, SC 1.4.3 **4.5:1** for text.

Rule for every multi-series figure: **colour + marker + line style** — `o` solid,
`s` dashed, `^` dash-dot, `D` dotted — and an in-axes legend.

---

## 3. Verified matplotlib recipe

Executed on this host: page exactly **252 × 172.8 pt = 3.5 × 2.4 in**,
`LiberationSerif … CID TrueType, emb=yes sub=yes`.

```python
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

IEEE = {
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "Nimbus Roman", "Times New Roman", "Times"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "in", "ytick.direction": "in",
    "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.minor.visible": True, "ytick.minor.visible": True,
    "xtick.minor.size": 1.6, "ytick.minor.size": 1.6,
    "lines.linewidth": 1.2, "lines.markersize": 4,
    "legend.frameon": False, "legend.handlelength": 1.6,
    "grid.color": "#D9D9D9", "grid.linewidth": 0.4,
    "savefig.bbox": None, "savefig.pad_inches": 0.0,   # page == figsize exactly
    "pdf.fonttype": 42, "ps.fonttype": 42,
}
mpl.rcParams.update(IEEE)

COL = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]
W1, W2 = 3.5, 7.16                      # IEEE column widths, inches

fig, ax = plt.subplots(figsize=(W1, 2.4), layout="constrained")
ax.plot([0, 1], [0, 1], color=COL[0], marker="o", label="series")
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.legend()
fig.savefig("fig1.pdf")                  # paper
fig.savefig("fig1.png", dpi=600)         # pre-check / line art
```

* `layout="constrained"` **with** `savefig.bbox=None` is the only combination that
  yields an exact page size. Never call `fig.tight_layout()` after enabling
  constrained layout — it turns it off (matplotlib docs).
* `Liberation Serif` is metric-compatible with Times New Roman and TrueType, so
  `fonttype=42` gives clean `CID TrueType`. `Nimbus Roman` (also installed) is
  OpenType/CFF → `CID Type 0C`, and `pdffonts` prints a harmless "Mismatch
  between font type and embedded font file". Both pass IEEE.
* **seaborn:** `sns.set_theme(style="ticks", rc=IEEE)`, then
  `sns.color_palette(COL)`. Do **not** call `sns.set_context("paper")` — seaborn
  scales fonts by **0.8** there (`scaling = dict(paper=.8, …)`, `seaborn/rcmod.py`),
  so 8 pt becomes 6.4 pt, under the floor.

---

## 4. The five figures

**(a) Fig. 1 — per-family baseline (motivation).** Horizontal bars, families
sorted **ascending by baseline**, x 0–1. Words on y beat rotated ticks at 3.5 in.
Data (`RESULTS_LEDGER` §2): loss .138, quality .140, delay .323, drift .562,
spike .578, bias .588, breakdown .887; pooled **.4595**. Two series only —
`sensor-only` (`#56B4E9`, hatch `///`) and `+station` (`#0072B2`). A third series
at 0.22-unit bar height leaves ~2 pt per bar at print size: push "+both" (.6952)
to a table. Dashed line at .4595 labelled once at the right edge
(`pooled, no accounting`), not in the legend. Y-label carries *n*:
`Pooled top-1 root-cause accuracy (n = 4200 episodes)`. **Not:** vertical bars
with 45°-rotated names; one colour per family (family is already on the axis —
that is dead ink); per-family error bars, since `+0.2043 [+0.1907, +0.2183]` is a
*pooled* paired bootstrap.

**(b) Fig. 2 — separability by channel (the diagnostic).** Two panels,
`figsize=(W1, 2.6)`, `gridspec_kw={"width_ratios": [1.35, 1]}`. Left: horizontal
bars of `% of episodes where the root is the most-deviant machine` for
`obs_ tput_ tputlag_ dwell_ current_ wstate_ downrun_` (0–7%), plus a solid
vertical line at **3.85%** labelled `chance = 1/26`. Without that line "4%" reads
as signal. Right: dot plot of AUC — loss **0.558**, quality **0.446** — with a
line at 0.5 labelled `chance`, and `xlim=(0.4, 0.7)`; at 0–1 both dots collapse
onto the axis and the below-chance point vanishes. Annotate quality `below chance`
in 7 pt italic, 0.02 to the right. **Not:** one combined axis (percent vs AUC is a
unit error); a colour ramp over channels; bars for two AUCs — with n=2 a dot plot
is honest.

**(c) Fig. 3 — accuracy vs attribution quality (the acceptance figure).** Step
plot, `drawstyle="steps-post"`, x = attribution fidelity (%), y = pooled top-1.
Nodes: 0 → **.4595**, 25 → **.4760**, 50 → **.5607**, 100 → **.6638**, plus the
line-level variant **.5169**. Hatched band (`fill_between`, `#009E73`,
`alpha=0.12`, `hatch=".."`) from .6952 to 1.0, labelled
`upper bound: per-family + station (0.695)` at its right end. Shade x∈[50,100]
pale grey, label `realistic regime`. Arrow across 50→100 marked `+0.103`; the
0→100 delta as `+0.2043 [+0.1907, +0.2183]` near the top. .6636 (binary) and
.6638 (exact) coincide — plot **one** point, annotate `binary 0.6636 ≈ exact
0.6638`; two dots 0.0002 apart look like a rendering bug. **Not:** a spline
through four points (implies untested intermediate levels); error bars where only
the pooled CI exists.

**(d) Fig. 4 — system / data-flow.** Single column, reading **top→bottom**, max 3
hierarchy levels, box labels 8 pt, arrow labels 7 pt. Chain: `battery → window
cache → OOF ranker → station counters → incident report`, with the `twin` feeding
the counters. No shadows, gradients, or 3-D; orthogonal arrows only; no title
inside the graphic.

**(e) Fig. 5 — risk–coverage.** x = coverage, y = **selective accuracy**, not
risk: accuracy upward keeps "higher is better" everywhere and avoids the
inverted-axis confusion risk curves inherit (risk rises left-to-right and reads as
"worse with more coverage"). Sort by gate score descending, cumulative accuracy.
Verified point **coverage 0.111 @ accuracy 0.743** (risk 0.257, Wilson lower CI
0.633, k=74): hollow circle + arrow, plus a vertical bracket over the observed
coverage range **0.045–0.153**, annotated `coverage varies by population`.
Reference line at the answer-everything base rate; AURC in the caption, not as a
filled area. **Not:** extrapolating past the largest observed coverage; a ±1 SE
band when one fit sits behind the curve.

---

## 5. Diagram tooling

| Tool | Use when | Avoid when |
|---|---|---|
| **TikZ/PGF** | boxes + arrows + math; text inherits the paper font; many revisions | organic layout with curved connectors and crossings |
| **draw.io** | fast block/UML diagrams, no math | any equation — it rasterises math into embedded images, so a vector PDF contains 600-dpi bitmaps |
| **Inkscape** | traced shapes, touch-ups to an exported PDF | you want 8 pt text automatically — Inkscape text does not rescale with the page |

* **TikZ:** `\pgfplotsset{compat=1.18}`; `every node/.style={font=\footnotesize,
  draw, rounded corners=1.5pt, inner sep=2.5pt}` (≈8 pt on IEEEtran's 10 pt base).
  Never `scale=0.8` a `tikzpicture`: TikZ does not scale node text (PGF manual
  §17.7, "Scaling text is evil"), so boxes shrink and text collides. Use
  `width=`/`height=`.
* **draw.io:** *File → Page Setup* → custom **89 × 61 mm**, font **8 pt**; export
  PDF with *Page view* **unchecked**, else you ship A4 whitespace and let LaTeX
  shrink the diagram.
* **Inkscape:** *Save a Copy → PDF* with **Embed fonts** (keeps text selectable, so
  `pdftotext` proves nothing was rasterised). *Convert texts to paths* only when a
  font may not be embedded — IEEE accepts outlines, you lose searchability. Keep
  the `.svg`: the Inkscape manual warns never to save as PDF only.

---

## 6. Final QA — run these, don't eyeball

```bash
pdffonts fig1.pdf                    # every row: emb=yes sub=yes, type != Type 3
pdfinfo fig1.pdf | grep "Page size"  # must be 252 x 172.8 pts (3.5 x 2.4 in)
pdftotext fig1.pdf - | wc -w         # > 0 → real text, not outlined/raster
pdftoppm -r 600 -png fig1.pdf chk    # inspect at 100%
convert fig1.pdf -colorspace Gray fig1_gray.png
```

- [ ] All fonts `emb=yes sub=yes`; zero Type 3.
- [ ] Page size exactly 3.5 or 7.16 in, and `\includegraphics` width ÷ page width
      = 1.00 (no silent rescale).
- [ ] `pdftotext` returns the axis labels ⇒ no rasterised or outlined text.
- [ ] At 100% zoom the smallest in-figure text is ≥ 8 pt and legible unzoomed.
- [ ] Greyscale: every series still distinguishable (orange 106 vs sky blue 103 is
      the one to check); markers and line styles carry the difference.
- [ ] CVD: `rcParams["figure.hooks"] = ["mplcvd:setup"]` (needs `colorspacious`)
      or `daltonize` for deuteranopia/protanopia.
- [ ] No chartjunk: no 3-D, shadows, gradients, legend box, or in-image title.
- [ ] Every plotted number traces to a `RESULTS_LEDGER` row or committed script.
- [ ] Caption self-contained: what is plotted, *n*, what the reference line means,
      and the metric's direction.
- [ ] Sibling figures agree on font, tick length, 0.8 pt axis weight, palette order.

---

## Sources

IEEE Author Center — *File Formatting*, *Resolution and Size*, *Create Graphics*
(CVD + greyscale); PELS TPEL checklist (8 pt floor); *Proceedings of the IEEE*
figure guidelines. matplotlib — *rcParams*, *Introduction to Figures*
(`bbox_inches`), *Tight/Constrained layout*, *Fonts* (Type 42 vs Type 3),
*Choosing Colormaps*, *mplcvd*. SciencePlots `ieee.mplstyle` (3.3 × 2.5 in, 600 dpi,
Times 8 pt, colour+dash cycle); tueplots `bundles.icml2022` (same 8/8/6/6 pt
ladder). Okabe & Ito, *Color Universal Design*; Wilke `colorblindr`; Brewer,
`colorbrewer2.org`; Nuñez, Anderton & Renslow, *PLOS ONE* 13(8):e0199239 (cividis).
W3C WCAG 2.1 SC 1.4.3, 1.4.11. PGF/TikZ manual §17.7; pgfplots *Scaling Options*.
Inkscape manual *Exporting a PDF*; draw.io *Export to PDF*. El-Yaniv & Wiener
2010; Geifman & El-Yaniv 2017 (risk–coverage).
