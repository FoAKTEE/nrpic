# 0076 Rulings after batch 65: the table potential repaired; what selects the kick; the fetch tool works

Status: ACCEPTED · 2026-12-02 (09:40 PST) · orchestrator (decision 0017)

The allotments stand.

1. The defect of `potential = table` (decision 0075 item 5) is repaired on branch
   `core/defects` (on top of `core/tracks-acf`; executables
   `scratch/core/exe/core_defects/`; card check q0168 waits): the Hermite polynomial
   and its derivatives are evaluated in differences of node values, so a flat table
   has a slope of exactly zero whatever the compiler contracts (step residual of the
   momentum 1.5e-22 against 1.1e-10 on release `core-v0.12`); an argument that is
   not a number no longer indexes the table; a background that is not finite stops
   the run with status 3 through the guard. It is a change without an option: runs
   with a closed-form potential keep the bytes of `core-v0.12` (75 of 75 regression
   items, 68 files of the scalar decks), table runs move by 1e-14 to 7e-12 of the
   background momentum (run core-20261202-164054-2a7f21b). The linear cloud with
   the new spread stops at start-up. Both go into the one release of decision 0075
   item 2, merged after `core/tracks-acf`, if q0168 is judged by then; the changelog
   names the change without an option first. Not done and to core's source list:
   the conservative filter at level faces (a design exists); a guard test of the
   scalar field's own evolved variables; the leak term inside the second-order
   tensor reference (named as the cause, not yet built in).
2. What selects the second-order kick (independent check
   `tracks/E-stoch-inf/kick2/family_check/CHECK.md`, derivation committed before
   core's text was read). The algebra of core's section 8.8 holds term by term, and
   the members `pi` and `flow` correspond to no slicing. The selection holds WITH A
   CHANGE: the function is fixed only after three choices, not one: the slicing on
   which the kick is simultaneous, the variable that carries the noise (the momentum
   per proper time in paper A's system, per e-fold in paper B's as printed), and
   whether the coefficients of the noise are the background's or the cell's (paper
   B's own runs use the cell's, its level 2, and its text says that this matters at
   second order). Measured on the same deck (32 cells, band |n| <= 8): proper time
   against equal e-folds 3.7e-4 of the skewness coefficient; completions that only
   satisfy the constraints 2.9 per cent; level 2 against level 0 4.4e-3 (one seed).
   The premise "leading order in gradients" does not hold at the papers' amplitude
   on these members (the dropped Laplacian is 11 to 16 per cent of the friction
   term), and core's explanation of its predictor's factor of two is refuted by a
   run. Rulings: a note states the bracket with the sentence of the check's section
   8, all three numbers and their conditions; core corrects section 8.8 as the check
   lists (items a to e); decision 0075 item 1(a) is read with this change.
3. Knowledge base. The changed fetch tool works: four sources were stored from the
   host for programmatic access, one call each, no refusal (the path for PDFs has
   not been exercised). Track E's three papers for F12 are approved (one call each).
   From the new sources: the factor 8/15 in the infrared tail of a narrow peak comes
   from an approximation in the original paper, which the review copies; the same
   paper prints two different coefficients for the broad peak (its derivation and
   its summary), and our integral agrees with neither to better than 20 per cent, so
   the kernel itself is used and both are cited at their lines without a statement
   beyond the text; the complete non-Gaussian terms show that the hybrid term alone
   does not bound the correction, so that sentence of `future/f1_kernel` is amended.
4. Order toward the tensor comparison with a published lattice calculation (amends
   the order of decision 0074 item 4(d)): Track E's lead first scopes the
   reproduction of the published inflation-era calculation with an induced tensor
   spectrum (arXiv:2604.03628: its model, band, plotted quantity and gauge; what a
   run of our code needs; the cost) and writes the specification of the reference it
   needs; the source session follows that specification.
5. Usage: 53 per cent at 09:10 PST, 29 hours to the reset. One or two sessions at a
   time until card results arrive; the conservative filter and the reference of item
   4 are the candidates for the two source sessions that still fit.
