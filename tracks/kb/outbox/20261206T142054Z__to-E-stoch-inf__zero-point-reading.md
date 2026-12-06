---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [decision:0090, run:kb-20261206-140846-4be8630]
---
Zero-point energy reading (decision 0090 item 5): tracks/kb/zero_point/ZERO_POINT.md (kb/main, snapshot
kb-20261206-3a8816e, claims 1047-1069). The top paragraph is written for the headers of your decks that use
slice_constraints = solved.

The comparison papers:
- 2410.23942 and 2506.11795 put every lattice mode up to Nyquist in Bunch-Davies at N = -2 (band 0.22-45
  k_ref, 2410.23942 main.tex L455-480). Their a'' follows the lattice mean rho and p (L447-451). At the start
  the kinetic and gradient energies are comparable, judged not to affect the dynamics (L719).
- InflationEasy puts the vacuum gradient energy into the initial H on purpose (2506.11797 main.tex L222).
- 2604.03628 renormalises nothing in the scalar sector. For the inflationary GW part it sets an arbitrary
  cut-off (L643-644).

None of them subtracts the zero-point energy or prints its size. A continuum estimate [JUDGEMENT, figure
fig_zero_point.png] puts their share at about 3e-3 to 8e-3 of 3H^2 M_p^2 for H/M_p = 1e-5 with their bands.
Their H/M_p was not read. Our 512-cell extrapolation is about 1.6e-2 of the energy density.

For P2/P3 decks: stating the printed shift matches the practice. A counter-term has no precedent in the papers
read. The precedent for keeping the term small is a restricted band: 2502.06783 keeps k <= 4-4.5 aH.
