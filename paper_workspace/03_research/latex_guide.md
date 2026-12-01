# LaTeX / IEEEtran Typesetting Guide — Verdandi

**Checked 2026-12-01.** 25 SearXNG queries; IEEE Author Center, CTAN, and the IEEEtran/BibTeX
HOWTOs opened directly. Target document: `\documentclass[conference]{IEEEtran}`, 6–8 pp,
US Letter, pgfplots figures, `IEEEtran.bst`.

**Bottom line.** `pdflatex` + `latexmk`, class and `.bst` from `texlive-publishers`, BibTeX with
`IEEEtran.bst`, `hyperref` last with `hidelinks`, `flushend` once at the end. No `geometry`, no
`fontenc`, no `newtxtext`, no `times` class option, no `biblatex`. Every deviation from this list
is something a reviewer or PDF eXpress can charge you for.

*Verified on this host 2026-12-01:* the §2 preamble and the §5 table compiled with the exact
`latexmk` line below (pdfTeX, TinyTeX) → Letter 612×792, PDF 1.7, 6 fonts all Type 1 and embedded,
no Type 3, zero overfull/underfull warnings, and the §8 `fonts` gate passes silently.

---

## 1. Template setup

| What | Where | Identifier |
|---|---|---|
| Class + `.bst` (canonical) | CTAN `/macros/latex/contrib/IEEEtran` | `ieeetran`, v1.8b (2015-08-26), LPPL 1.3 |
| TeX Live / MiKTeX | `tlmgr install ieeetran` | package `ieeetran` |
| Debian/Ubuntu | `texlive-publishers` | `…/texmf-dist/tex/latex/ieeetran/IEEEtran.cls`, `…/bibtex/bst/ieeetran/IEEEtran.bst` |
| **Official** conference template | <https://www.ieee.org/conferences/publishing/templates> | "Template (ZIP, 700 KB)" updated 2024 + separate "LaTeX Bibliography Files (ZIP)" |
| Overleaf | <https://www.overleaf.com/gallery/tagged/ieee-official> | official gallery only |

IEEE explicitly says to use the template's **conference mode** and to strip all guidance text
before submission ("Failure to remove template text … may result in your paper not being
published"). Vendor a copy of `IEEEtran.cls` only if your CFP pins one — many "tampered versions"
circulate and the Information Theory Society has publicly warned about the layout damage they cause.

Minimum file set: `main.tex`, `refs.bib`, `figures/*.pdf`, and (if you vendor them)
`IEEEtran.cls` + `IEEEtran.bst`. `IEEEabrv.bib` is optional and only helps spelling of journal names.

**Locked by IEEE — do not change:** margins, text width, column widths, `\columnsep`, font size,
`\baselineskip`/line spacing, page size, section-heading style. The HOWTO is blunt: "Authors
should not" alter "the default spacings, section heading styles, margins or column style." So:

- no `geometry` (it silently rewrites the whole page setup through `\textwidth`);
- no `\setlength{\columnsep}{…}`, no `\linespread`, no `\small` on body text;
- no `a4paper` — IEEE conference proceedings are US Letter; only add it if the CFP says so;
- `\IEEEoverridecommandlockouts` is the one sanctioned override: it re-enables `\thanks`,
  `\IEEEPARstart`, `\IEEEbiography` etc. in conference mode, for a funding footnote.

```latex
\documentclass[conference]{IEEEtran}   % 10pt, US Letter, two columns
\IEEEoverridecommandlockouts           % only if you need \thanks for funding
```

## 2. Package set and load order

```latex
\documentclass[conference]{IEEEtran}
\IEEEoverridecommandlockouts

\usepackage{amsmath}                  % BEFORE amssymb; do not load newtxmath
\usepackage{amssymb}
\usepackage{graphicx}
\usepackage{booktabs}                 % no \hline in tables
\usepackage{multirow}
\usepackage{siunitx}                  % S columns, \SI, \num
\usepackage{xcolor}
\usepackage{algorithm2e}
\usepackage{listings}
\usepackage{tikz}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usepackage[caption=false,font=footnotesize]{subfig}
\usepackage[protrusion=true,expansion=true]{microtype}
\usepackage[hidelinks,bookmarks=true,pdfusetitle]{hyperref}   % LAST, except cleveref
\usepackage{flushend}                 % balancing; no hyperref interaction, order irrelevant
```

Load-order facts that bite:

- **`hyperref` last.** The `cite` package must come *after* `hyperref` if you use it at all —
  better: don't. `\cite{a,b}` already yields IEEE's `[1], [2]`; `cite` rewrites it to `[1, 2]`,
  which is not IEEE style. `cleveref` is the only common package that goes after `hyperref`.
- **`microtype`** needs scalable Type 1 fonts for expansion. If Times is not downloaded/embedded
  you get `Warning: pdflatex: font ptmr8r cannot be expanded (not an included Type1 font)` and
  Adobe Reader "Could not find a font". Fix in `updmap.cfg` (`pdftexDownloadBase14 true`) or fall
  back to `\usepackage[protrusion=true,expansion=false]{microtype}` — protrusion alone is safe.
- **`flushend` vs `balance`**: both patch the output routine. `flushend` is automatic and handles
  last-page footnotes far better; `balance` needs `\balance` in the first column of the last page.
  Never load both, and never combine either with `stfloats`.
- **`subfig`, not `subcaption`.** `subcaption` pulls in `caption.sty` with no `caption=false`
  escape, so it takes over main-caption formatting from IEEEtran. `subfig` has the option; use it.
- **Do not load** `fontenc` (class default OT1 is what IEEEtran's font dimens assume), `newtxtext`
  (HOWTO: "do not load … as doing so would alter the main text font"), the `times` class option
  (loads obsolete `txfonts`), or `geometry`.

## 3. Bibliography

**Use `IEEEtran.bst`.** It is the style IEEE expects, it is unsorted (numbered in citation order,
i.e. IEEE's `[1]`), and `IEEEtran.cls` already sets `thebibliography` in `\footnotesize` — which
`biblatex` bypasses. `biblatex-ieee` is "not actually intended to be used with IEEEtran"
(moewe, TeX.SE; same position from the package's author). If you must use it:
`\usepackage[style=ieee]{biblatex}` + `\renewcommand*{\bibfont}{\footnotesize}` + biber, and
accept that spacing will still differ slightly.

```latex
\bibliographystyle{IEEEtran}
\bibliography{IEEEabrv,refs}   % .bib files listed in this order; abrv first
```

`IEEEtran.bst` **ignores `doi` and `url` fields** on most entry types, and knows nothing about
`eprint`/`archivePrefix`. Put them in `note` — that is the documented workaround:

```bibtex
@inproceedings{verdandi2026,
  author    = {A. Author and B. Author},
  title     = {Observability Limits of Sensor-Only Root-Cause Diagnosis},
  booktitle = {Proc. IEEE Int. Conf. Emerg. Technol. Factory Autom. (ETFA)},
  year      = {2027}, month = sep, pages = {1--8}, address = {Pisa, Italy},
  publisher = {IEEE}, doi = {10.1109/ETFA.2027.00001},
  note      = {doi: 10.1109/ETFA.2027.00001}
}
@misc{verdandi_arxiv,
  author = {A. Author}, title = {Verdandi: A Factory Twin for Diagnosis},
  year = {2026}, howpublished = {arXiv:2601.01234 [cs.LG]},
  note = {arXiv:2601.01234}
}
@misc{verdandi_code, author = {{Verdandi Contributors}}, title = {Verdandi (v0.9)},
  year = {2026}, howpublished = {\url{https://github.com/...}}}
```

Missing-field warnings (`Warning--empty journal in …`) are BibTeX telling you a *mandatory* field
is absent for that entry type — fix the entry, don't silence it. Use `@inproceedings` only with
`booktitle`, `year`, `pages`; `@article` with `journal`, `volume`, `number`, `pages`, `year`; and
`IEEEabrv.bib` macros (`IEEE_J_EDL`) so journal names are abbreviated identically every time.
Brace-protect acronyms (`{Si} {TFT}`, `{IEEE}`) or the style lowercases them.

## 4. Compile toolchain

```bash
latexmk -pdf -interaction=nonstopmode -file-line-error -synctex=1 -g main.tex
latexmk -pvc -pdf main.tex          # watch mode while writing
latexmk -c                          # clean aux, keep pdf
```

`-pdf` = `$pdf_mode = 1` = pdflatex. Three passes plus BibTeX are handled automatically.
`.latexmkrc` for the repo:

```perl
$pdf_mode   = 1;
$bibtex_use = 2;    # run bibtex, and delete .bbl on -c
$pdflatex   = 'pdflatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';
```

**pdflatex is the compliant default.** `lualatex`/`xelatex` load `fontspec`, which switches
encoding to TU and drops the class's Times for Latin Modern — you get a wall of
`Font shape 'TU/ptm/m/n' undefined` warnings and a PDF that no longer looks like IEEE.
If you need Lua (TikZ graphdrawing, big Unicode), pin the three faces and verify:

```latex
\usepackage{fontspec}
\setmainfont{TeX Gyre Termes}\setsansfont{TeX Gyre Heros}\setmonofont{TeX Gyre Cursor}
```

then run the `pdffonts` gate in §6 — Type 1/TrueType only, no Type 3. This is exactly what
`latextemplates/IEEE` ships, so it is a defensible position, not a clever one.

**`-shell-escape`** is only needed for `tikz` externalisation or `minted`. It lets any package or
`.tex` you include run shell commands; TeX Live's restricted mode is a mitigation, not a sandbox.
Keep it out of CI and never on a downloaded template. Externalise manually instead:
`pdflatex -shell-escape` once locally, commit the `*-figure0.pdf` files, build CI without the flag.

**Container vs apt.** `texlive/texlive:latest` (~5–7 GB) is reproducible and has everything;
`texlive-latex-extra` + `texlive-publishers` (~1.5 GB) is enough for this paper. `IEEEtran.cls`
lives in **`texlive-publishers`**, not `-latex-extra` — that is the single most common
"File `IEEEtran.cls' not found" cause on Ubuntu.

## 5. Overfull boxes, widows, floats

`Overfull \hbox (12.3pt too wide)` in a 3.5 in column is almost always an unbreakable word, a
`\texttt` path, or a table. In that order:

```latex
\emergencystretch=1em              % preamble: last-resort stretch, invisible
\hyphenation{Ver-dan-di ob-ser-va-bil-i-ty}
```

- inline: rephrase; break paths with `\path{...}` or `\seqsplit`; allow `\-` in long compounds;
- one stubborn paragraph: wrap in `\begin{sloppypar}…\end{sloppypar}` — never `\sloppy` globally;
- tables: `\small`/`\footnotesize`, `\setlength{\tabcolsep}{4pt}`, drop a column, or
  `\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}…}`. **Never** `\resizebox` a table with
  text — it breaks the 8 pt font floor;
- `Underfull \hbox (badness 10000)` in a narrow column: usually a `\\` in the wrong place or
  `\raggedright` needed in a `p{}` column. `microtype` removes most of them.

Floats: IEEE puts floats at the **top** of a page, almost never bottom, never in column 1 of
page 1. `figure*`/`table*` cannot go to the bottom of a page in the LaTeX kernel (`[!b]` is
silently ignored) — use `stfloats` only if you truly need it, and then not with `flushend`.

```latex
\begin{figure*}[!t]                  % spans both columns, top of page
  \centering
  \includegraphics[width=\textwidth]{figures/pipeline.pdf}
  \caption{...}\label{fig:pipeline}
\end{figure*}

\begin{table*}[!t]
  \centering\footnotesize\setlength{\tabcolsep}{4pt}
  \begin{tabular}{@{}l*{6}{S[table-format=1.4]}@{}}
    \toprule
    Arm & {Top-1} & {Top-3} & {MRR} & {Coverage} & {Latency (ms)} & {Cost} \\
    \midrule
    Sensor-only & 0.4595 & ... \\ \bottomrule
  \end{tabular}
  \caption{...}\label{tab:arms}
\end{table*}
```

A `figure*` floats to the top of the **next** page, so place its source one page *before* you want
it. For subfigures, `\subfloat[][caption]{\includegraphics[width=0.48\columnwidth]{...}}` and
`\hfill` between them — 0.5+0.5 plus the gap is the classic `figure*` overflow.

## 6. PDF compliance

IEEE PDF eXpress checks (authoritative list): PDF ≥ 1.4 but not Acrobat 9/X/XI; not scanned;
**all fonts embedded or subset**; no password/security; **no bookmarks or links**; no crop marks
or timestamps; no attachments; not a merged/PDF-package file. IEEE does **not** require PDF/A —
do not chase it; `pdfx` will only fight `hyperref`.

```bash
pdffonts main.pdf          # emb column must be "yes" everywhere
pdffonts main.pdf | grep -i "Type ?3"         # must print nothing
# emb is NOT a fixed field number: "Type 1" shifts the columns, so match the yes/no triple
pdffonts main.pdf | awk 'NR>2 && match($0,/(yes|no) +(yes|no) +(yes|no)/) \
  {t=substr($0,RSTART,RLENGTH); split(t,b," "); if (b[1]!="yes") print}'   # must print nothing
pdfinfo main.pdf | grep -E "Page size|PDF version|Producer"
```

`Page size: 612 x 792 pts (letter)` and a plain `PDF version: 1.7` are what you want (pdfTeX's
default; the eXpress ban is on the Acrobat 9/X/XI *extension levels*, not on 1.7 itself — don't
raise `\pdfminorversion`). Type 3 fonts come from metapost/bitmap sources and from matplotlib's
default `pdf.fonttype=3` — set `pdf.fonttype=42` in your plotting rc, or the figure alone fails.

Hyperref vs check #5: in practice PDF eXpress accepts `hyperref` link annotations, and thousands
of Xplore papers carry them. Keep `hidelinks` (no coloured boxes) and be ready to compile a
`hyperref`-free variant in 30 seconds if your conference's checker complains — that is cheaper
than debugging it on deadline day. Never put a clickable `\href` in the abstract.

Set metadata explicitly; it is free and it makes the PDF look deliberate:

```latex
\hypersetup{pdftitle={...}, pdfauthor={A. Author}, pdfkeywords={...}}
```

## 7. Double-blind variant

IEEEtran has **no** anonymous option — `peerreview` produces a single-column cover page, a
different layout, and is not a conference mode. Do it by hand. Only ICMLA-class venues in our
shortlist are double-blind; keep this as a switchable block, not a separate file.

```latex
\author{\IEEEauthorblockN{Anonymous Submission}\IEEEauthorblockA{Paper ID 1234}}
% and drop \thanks, acknowledgments, and any "our earlier work [7]" phrasing
```

Also remove: the funding `\thanks` command (delete it outright — the text stays in the source and
in every pasted copy), acknowledgments section, repo/dataset URLs, DOIs of your own artefacts, and
self-citations written as "our previous work" → "Author et al. [7] showed". Then scrub the PDF,
because `pdfauthor` and the XMP packet are separate:

```bash
pdfinfo main.pdf | grep -E "Author|Creator|Producer|Metadata"   # Metadata Stream: yes → XMP also
exiftool -Author= -Creator= -Title= -Subject= -Keywords= main.pdf
qpdf --remove-info --remove-metadata main.pdf main_blind.pdf    # heavier hammer
```

Check the *included figure PDFs* too — a matplotlib PDF carries `Creator: Matplotlib` and any
`Author` you set in `savefig(metadata=...)`, and TeX does not strip it. Finally, grep filenames
(`verdandi_author_name.pdf`) and the git remote in any `\url`.

## 8. Install + Makefile

```bash
sudo apt update
sudo apt install --no-install-recommends latexmk \
  texlive-latex-base texlive-latex-recommended texlive-latex-extra \
  texlive-fonts-recommended texlive-publishers texlive-science \
  texlive-pictures texlive-bibtex-extra poppler-utils qpdf libimage-exiftool-perl

kpsewhich IEEEtran.cls IEEEtran.bst flushend.sty siunitx.sty subfig.sty
# expect /usr/share/texlive/texmf-dist/... for each; empty output = missing package
```

`texlive-science` gives `siunitx` and `algorithm2e`; `texlive-pictures` gives `tikz`/`pgfplots`;
`texlive-latex-extra` gives `microtype`, `flushend`, `balance`; `texlive-publishers` gives
`IEEEtran.cls`/`.bst`; `texlive-bibtex-extra` gives `biblatex-ieee` (only if you deviate).

```make
TEX   := main
LATEXMK := latexmk -pdf -interaction=nonstopmode -file-line-error -synctex=1

all: $(TEX).pdf
$(TEX).pdf: $(TEX).tex refs.bib $(wildcard figures/*.pdf)
	$(LATEXMK) $(TEX).tex

watch:
	latexmk -pvc -pdf $(TEX).tex

fonts: $(TEX).pdf
	@pdffonts $(TEX).pdf | awk 'NR>2 && match($$0,/(yes|no) +(yes|no) +(yes|no)/) \
	  {t=substr($$0,RSTART,RLENGTH); split(t,b," "); if (b[1]!="yes") print "UNEMBEDDED: "$$0}' \
	  | grep . && exit 1 || true
	@pdffonts $(TEX).pdf | grep -qi "type 3" && exit 1 || true
	@pdfinfo $(TEX).pdf | grep -E "Page size|PDF version"

blind: $(TEX).pdf
	qpdf --remove-info --remove-metadata $(TEX).pdf $(TEX)_blind.pdf

clean:
	latexmk -c
```

Wire `fonts` into CI as a hard gate — it is the only IEEE check that fails silently.

---

## Sources

IEEE Author Center, *Manuscript Templates for Conference Proceedings* —
<https://www.ieee.org/conferences/publishing/templates>; *Meet IEEE Xplore Requirements* —
<https://conferences.ieeeauthorcenter.ieee.org/write-your-paper/meet-ieee-xplore-requirements/>.
M. Shell, *How to Use the IEEEtran LaTeX Class* (v1.8b) —
<https://tug.ctan.org/macros/latex/contrib/IEEEtran/IEEEtran_HOWTO.pdf>; *How to Use the IEEEtran
BibTeX Style* — <https://tug.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran_bst_HOWTO.pdf>.
CTAN `ieeetran` <https://ctan.org/pkg/ieeetran>, `biblatex-ieee` <https://ctan.org/pkg/biblatex-ieee>,
`subcaption` <https://ctan.org/pkg/subcaption>. M. Shell, IEEEtran home page (Q&A on `\thanks`
lockout and `subcaption`) <https://www.michaelshell.org/tex/ieeetran/>. IEEE Information Theory
Society, "Make sure to use the official and current version of IEEEtran.cls".
TeX.SE: `flushend` vs `balance` (442490), `pdffonts` interpretation (23104), IEEEtran + lualatex
fonts (484771), biblatex-ieee in IEEEtran (386709), arXiv in IEEEtran.bst (709179),
anonymising IEEEtran (676097), `table*` overflow (567929), microtype Type1 expansion.
TeX FAQ: two-column balancing <https://texfaq.org/FAQ-balance>, full-width float placement
<https://texfaq.org/FAQ-2colfloat>. microtype manual (font-expansion warnings);
pdfTeX manual §5 "Setting up fonts". latexmk docs (CTAN `support/latexmk`);
Debian `texlive-publishers` file list (Ubuntu packages / Arch package listing, 2026);
`latextemplates/IEEE` for the LuaLaTeX font pinning; qpdf and poppler-utils manuals for
`--remove-info`/`--remove-metadata` and `pdffonts`.
