.PHONY: pdf clean

pdf: main.pdf

main.pdf: main.tex references.bib sections/*.tex
	latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	latexmk -C
	rm -f *.bbl *.blg *_pdf_page-*.png
