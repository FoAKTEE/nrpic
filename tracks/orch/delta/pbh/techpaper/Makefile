main.pdf: main.tex sections/*.tex ../note/refs.bib
	@if command -v latexmk >/dev/null; then latexmk -pdf -interaction=nonstopmode main.tex; \
	else pdflatex -interaction=nonstopmode main && bibtex main && pdflatex -interaction=nonstopmode main && pdflatex -interaction=nonstopmode main; fi
clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.fls *.fdb_latexmk mainNotes.bib
