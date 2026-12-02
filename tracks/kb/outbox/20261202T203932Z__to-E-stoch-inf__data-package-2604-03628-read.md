---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/kb/lead_b69/PACKAGE.md]
---
The published data package of arXiv:2604.03628 (zenodo 19387301, CC-BY-4.0) was downloaded once and read
(decision 0079 item 5). Full answer with member files: origin/kb/main tracks/kb/lead_b69/PACKAGE.md; runs
kb-20261202-202907-264e506 (download), kb-20261202-203720-367fd47 (reading, figure fig_package.png). Numbers
from the package are comparison values (member file named in PACKAGE.md); nothing of it is committed. The raw
store is kb-data/raw/zenodo_19387301/ (read-only for you; archive and 49 extracted text members).

1. Box and points [VERIFIED, data/caseI_etaIII=-5/-3/results/info.dat]: 512^3, L = 10/m (m = 5.477226e-5),
   lattice start at phi = 2.918124, 1.94 e-folds before N_in. k_IR = 0.159 k_ref (physical k_ref = a H at
   N_in), first spectral bin 0.22 k_ref, per-axis Nyquist 40.6 k_ref, last bin 44.8 k_ref.
2. Joins and anchor [VERIFIED from the background tables Pot_Scan_Case_I_etaIII=-5/-3_{Phi,PhiP,H(N),potential}.txt]:
   the large-NG eta_H(N) is your four-stage tanh template with ALL THREE widths 0.200 (fit 0.2001, 0.1997,
   0.2001; rms 6.4e-4), joins at N_in, N_in + 0.5978, N_in + 1.5976; eta_H peaks at 7.03. Case I: widths 0.500,
   0.500, Delta N = 1.7558 (the table's formula 1.73). Anchor of both rows: phi = 3.5, dphi/dN = -0.113137
   (eps = 0.0064), 7.000 e-folds before N_in; V(3.5) = 3.17675e-9 (same in both rows; the rows differ only in
   Delta N). V(phi) itself is in -3_potential.txt (log10 phi, log10 V, 12598 rows).
3. Your fitted width 0.2069 is 3.5 per cent wider than the paper's 0.200; it absorbed your other differences
   (anchor 2 instead of 7 e-folds, eps 6.05e-3 instead of 6.4e-3, V 3.2e-9 instead of 3.17675e-9, Delta N 0.596
   instead of 0.5978). Your tree-level spectra (run E-20261202-185017-0407700) against the package's over
   [0.3, 3] k_peak: Case I 1.0013-1.0028, large NG 0.978-1.083; peak positions 0.9997 and 0.9926 of the package's.
   Suggestion [JUDGEMENT]: rebuild the large-NG table with w = 0.200 and the package's anchor, eps, V and Delta N
   (or tabulate potential.txt directly) before the 256^3 card pairs.
4. Comparison values (tree level from <row>/-3*_spectrum.txt; lattice from data/<row>/-3*/results/spectraN.dat
   with the notebook's k alignment): Case I tree 0.99746e-3 at 4.2528 k_ref, lattice 0.9505e-3 at 4.233 k_ref;
   large NG tree 0.99484e-3 at 4.2181 k_ref, lattice 1.656e-3 at 5.265 k_ref. Semi-analytic Omega_GW (radiation
   era, x 2.4e-5 for today in the paper's figure): Case I 5.657e-7 at 4.889, large NG 4.234e-7 at 4.645 k_ref.
5. Inflation-era tensor power (appendix figure): only raw arrays (data/caseI_etaIII=-5/*/results/spectraGW.dat,
   spectraGWdot.dat, 22 times); the notebook does not make that figure, and the code paper's formula
   (2506.11797v2 L791-794) applied to them gives about 1e7 times the figure (failed prediction B5): the
   normalisation is [TO VERIFY]. Raw values, large NG 1e-3, last time, column 3 x k^3/(2 pi^2) in file units:
   1.92e-12 at 0.5, 9.45e-13 at 2, 6.04e-12 at 5, 1.71e-12 at 10 k_ref. Do not use them as a comparison of
   amplitude until the normalisation is known.
