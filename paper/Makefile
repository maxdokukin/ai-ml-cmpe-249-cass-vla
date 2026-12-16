# make          builds main.pdf with tectonic (fetches TeX packages on the first run)
# make latexmk  builds main.pdf with latexmk + bibtex (TeX Live, Overleaf)
# make tables   regenerates paper/tables/*.tex from the JSON result files (needs the repo .venv)
# make tables-voi  regenerates Contribution 2's tables, macros and one-column figures (needs out/voi_eval, out/vlm_yesno)
TECTONIC ?= tectonic
PY ?= ../.venv/bin/python

main.pdf: main.tex refs.bib sections/*.tex tables/*.tex figures/architecture.tex
	$(TECTONIC) main.tex

latexmk:
	latexmk -pdf -interaction=nonstopmode main.tex

tables:
	$(PY) gen_tables.py

tables-voi:
	$(PY) gen_voi.py

clean:
	rm -f main.pdf main.aux main.bbl main.blg main.log main.out main.fls main.fdb_latexmk

.PHONY: latexmk tables tables-voi clean
