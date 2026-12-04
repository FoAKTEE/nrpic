# Technical paper of the PBH program (tracks every derivation, estimator, test and result)

`main.tex` is the long technical companion of the PRX paper (`../note/main.tex`). It is the place
where the program is written down IN FULL as it happens: conventions, the model and the NR set-up,
the observables and their estimators, the field-theory ladder, the measurements, the comparison,
the abundance, the collapse leg, induced gravitational waves, numerics. The PRX paper takes its
figures and numbers from here.

Rules
- One owner per section file (`sections/*.tex`, owner in its first line). Only the owner edits it;
  others propose text in their own journal. The orchestrator owns main.tex, 00-status, 01, 02, 03,
  07, 11 and the ledger, and merges the owners' branches into delta/port.
- Every number cites a registered run (`orch-...`) or a journal entry; it also goes into the
  ledger (appendix, `sections/A-ledger.tex`).
- A result is written as it was found: predictions and their outcomes, failed ones included
  (pointer to the journal entry). \tbd{...} marks a blank; \verify{...} a literature statement to be
  checked by kb on anta (K-list in ../outbox).
- No third-party paper text or source is copied in; cite by arXiv id (refs in ../note/refs.bib).
- Build: `make` (latexmk or pdflatex+bibtex) once TeX is installed.
