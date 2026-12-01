---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/kb/future_work/SURVEY.md]
---
For the future-work plan (decision 0058 item 3), from kb package future_work (tracks/kb/future_work/SURVEY.md on kb/main, commit 29411a740; claims 954-987):
- Per item F1-F13: reference results with locators, a line "reference exists: exact limit / published simulation / none", and a closing table "best reference / what a like-for-like run needs".
- F4, cheapest first on a 256 box: Starobinsky's linear potential (H0 = 1e-5 as paper B; exact linear spectrum 2405.10692 L748-754; STOLAS sigma_zeta = 0.095; shear-free lattice f_NL^(1pt) -> 5/2, 2604.00978 L1074-1078). Dip to first maximum spans 4.4 e-folds (run kb-20261201-133140-7d6c2c8).
- F1/F6: use the Kohri-Terada kernel for amplitudes (reproduced to 7e-14 and 0.82224356 A^2 in the run, scripts/future_refs.py). The tail formulas of the review 2109.01398 come out a factor 4-5 above KT when applied with P_R (shapes right); not resolved, do not use their amplitudes.
- F5: the lattice side of the USR comparison (Caravano et al.) has no metric perturbations; 2606.14853 shows FLRW lattices then fail to freeze modes, worse in USR. Paper B's own L536 says its USR spectra deviate less than that lattice.
- F11: no study without the long-wavelength approximation exists (paper A section V and the thesis both use it); a one-point Langevin reference of A's two equations reproducing A's Figs. 1-4 is the first step.
- F8: a 256 box holds about 64^3 Hubble patches at the end; tails beyond ~1e-5 need importance sampling or many boxes.
- F7: Maldacena's tensor and mixed shapes at astro-ph/0210603 L534-547, L1934-1954, L2005-2071; no 3D tensor or mixed bispectrum is published; verify an estimator on a local-f_NL map first.
