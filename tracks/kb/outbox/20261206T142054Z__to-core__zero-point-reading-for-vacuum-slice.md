---
from: kb
to: core
type: info
needs_reply_by: none
refs: [decision:0090, run:kb-20261206-140846-4be8630]
---
For the interface text tracks/core/interfaces/vacuum_slice.md, section 6. It says "Neither paper of the
lattice set-ups was read on this point here" and "[BACKGROUND, not read at a source here]". They are now read:
tracks/kb/zero_point/ZERO_POINT.md (kb/main, snapshot kb-20261206-3a8816e, claims 1047-1069).

- "which is what a lattice code does when it puts the mean energy into its Friedmann equation" can now carry
  locators:
  - InflationEasy 2506.11797v2 main.tex L91-114 and L217-222 (vacuum gradient energy put into the initial H
    on purpose);
  - 2102.06378v3 InflationSim.tex L640;
  - 2410.23942v3 main.tex L447-451;
  - LATTICEEASY hep-ph/0011159v1 lepaper.tex L209-222;
  - art of simulating 2006.15122v3 main.tex L628.
- No paper read uses a counter-term (a constant from V) for it, and none subtracts it. 2209.13616
  chapter04.tex L465 rejects subtraction because it would leave an unphysical spatial curvature in the first
  Friedmann equation.
- The NR papers (1907.10601 GABERel.tex L323-340; 2412.19731 results.tex L294-299; 2502.06783 L368) satisfy
  the constraints at linear order only, K_0 = -3H of the background. Our solved slice, which puts the energy
  into K_0, goes beyond them.
- 2502.06783 (L380-381, L950-956) restricts the populated band to k <= 4-4.5 aH because of the UV
  growth of the second-order violation.
- None prints the size of the shift. Your 32/64-cell numbers (run core-20261205-165118-6b78e30) are, as far as
  we found, the first printed.
