# latexmk if present, else pdflatex + bibtex twice
main.pdf: main.tex refs.bib
	@if command -v latexmk >/dev/null; then latexmk -pdf -interaction=nonstopmode main.tex; \
	else pdflatex -interaction=nonstopmode main && bibtex main && pdflatex -interaction=nonstopmode main && pdflatex -interaction=nonstopmode main; fi
clean:
	rm -f main.aux main.bbl main.blg main.log main.out main.fdb_latexmk main.fls mainNotes.bib
