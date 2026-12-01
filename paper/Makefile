LATEXMK := latexmk -pdf -interaction=nonstopmode -halt-on-error

.PHONY: all clean figures check

all: main.pdf

main.pdf: main.tex sections/*.tex references.bib $(wildcard figures/*.pdf)
	$(LATEXMK) main.tex

figures:
	cd .. && PYTHONPATH=. python3 paper/figures_src/make_figures.py

check: main.pdf
	pdffonts main.pdf
	pdfinfo main.pdf | grep -E "Pages|Page size"
	@pdffonts main.pdf | tail -n +3 | grep -E " no " && exit 1 || true

clean:
	latexmk -C
	rm -f main.bbl main.blg
