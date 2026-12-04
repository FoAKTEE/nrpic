# Working paper of the PBH-abundance program (Delta)

`main.tex` (REVTeX 4.2, Physical Review D style), `refs.bib`, `Makefile`. Outline and figure plan:
`../DESIGN.md` section 8. Rules: every number in the text comes from a registered run, named in the
ledger (`ledger.md`, and Appendix "Numerical ledger" of the manuscript); a blank `\tbd{...}` stays
until its run exists; "first" is not written before the knowledge-base checks K1-K4 come back and
the user has read them (`../outbox/`).

Build: no TeX on Delta yet. TinyTeX under `/projects/bfvt/hwang57/tex` waits for the user
(`TINYTEX_DIR=/projects/bfvt/hwang57/tex sh /projects/bfvt/hwang57/tex/install-tinytex.sh`); until
then `make` is run on anta, or the source is read as it is.
