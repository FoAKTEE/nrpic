main.pdf: main.tex sections/*.tex ../note/refs.bib
	@if command -v latexmk >/dev/null; then BIBINPUTS=../note: latexmk -pdf -interaction=nonstopmode main.tex; \
	else pdflatex -interaction=nonstopmode main && BIBINPUTS=../note: bibtex main && pdflatex -interaction=nonstopmode main && pdflatex -interaction=nonstopmode main; fi
clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.fls *.fdb_latexmk mainNotes.bib
