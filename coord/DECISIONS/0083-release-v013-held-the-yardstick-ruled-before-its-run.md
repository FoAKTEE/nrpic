# 0083 Release core-v0.13 is held; how its failed clauses are judged, fixed before the deciding run

Status: ACCEPTED · 2026-12-02 (20:05 PST) · orchestrator (decision 0017)

The allotments stand.

1. The release session judged the five card checks as written: each failed at least
   one clause (q0156 K3, K4; q0163 K1; q0167 K3, K4; q0168 K1; q0171 K2). It wrote
   HELD FOR RULING, merged only the Python reference, tested the candidate while
   held (scalar-field regression 180 of 180, restart, MPI smoke, chain tests, twins:
   all held) and the clerk refused the release. The rule of decision 0063 item 2
   worked as meant.
2. Two clauses bounded a difference of the card from ONE processor run at 1e-12
   without the yardstick the standing rule requires (decision 0068: quantities that
   rounding moves are judged against two processor realisations). The release
   session measured the yardsticks with predictions written first (run
   core-20261203-031118-69b2ad0): the sum of the particle masses of q0163 has the
   same value, 4 (1 + 1.004e-12), in the serial build of release `core-v0.12`
   itself, a sum the branch does not touch; the quantity of q0168 is 1.31e-12 and
   8.9e-13 in two processor realisations and 1.026e-12 on the card, inside their
   band at every row. Judged by the standing criterion both hold. Branches
   `core/tracks-acf` and `core/defects` are let in; the release file keeps both
   clauses as failed as written and restated here.
3. The other failed clauses used the yardstick of decision 0068 and show that it is
   blind in one place: a change of the step by 1e-12 moves nothing at the first
   records, and it does not emulate the different rounding of the card's arithmetic
   (fused multiply-adds). The failing quantities are norms of constraint residuals
   (differences of large terms): rms(H) differs between card and processor by up to
   1.6e-6, the median of rms|M| at 64 cells by 1.5e-4, the option's reduction ratio
   by 1.0e-5 at one dump of twelve, and one column of q0171 holds values of 1.5e-15.
   That these are rounding of the same arithmetic is a JUDGEMENT until a run in
   which it could fail. The criterion, fixed here before that run: (a) a second
   processor build of the candidate source with floating-point contraction switched
   off runs the processor members of the three card lists; (b) for every failed
   part the yardstick Y is the difference between the two processor builds in that
   part's quantity, evaluated exactly as the clause evaluates card against
   processor; (c) the part is restated as held if the card's difference is at most
   ten times Y; otherwise its branch, and every branch on it, stays held and goes to
   a source session; (d) a column whose values are below 1e-13 in absolute size is
   judged in absolute difference by (b) and (c), not in ratio. The factor ten is
   fixed now. Prediction of the orchestrator: Y of rms(H) at the first records lies
   between 1e-7 and 1e-5, of the reduction ratio above 2e-6; the reading is refuted
   wherever Y is below a tenth of the card's difference.
4. What is released follows from items 2 and 3 without a further ruling: all five
   branches if every restated part holds (section 5 of `RELEASE-v0.13.md`); else
   the branches that hold, merged and rebuilt in the order of that file. The
   release file records every clause as failed as written, the restated criterion,
   the runs and the numbers.
5. The rule for card checks from now on (amends the rule of decision 0068): a
   quantity that rounding moves is judged against two yardsticks prepared before
   the card run, two step realisations (accumulated sensitivity) and a processor
   build without contraction (the arithmetic itself, at every record), with an
   absolute floor stated for quantities at the rounding floor.
6. Track A, the spread pair (q0165): both members were cut by the wall before the
   crossing. At equal time the member with the new spread leads its control (its
   smallest Jacobian 6.7 per cent lower at t = 30, the lead growing); the control
   itself leads the old member by about five code units, which differ in the cloud
   and in the build, so comparisons across builds carry that caveat (the lead's
   risk 81, to the fresh reader). Approved within the allotment, as single jobs at
   priority 2: the member with the new spread continued to its crossing (about 1.1
   card-hours) and the twin of the control with the linear cloud on the same build
   (about 0.6 card-hours), which separates the cloud from the build.
7. Track B, the large member: the 256-cell band over the 128-cell band at eight
   particles per cell is within 2.1 per cent to the last common time; from one to
   eight particles per cell at 256 cells the band changes by at most 1e-4. With its
   mesh term in the budget the difference to the Newtonian wave reference is covered
   at one of the two times of decision 0082 item 2 and is 1.66 times the error at
   the other: no claim. The particle-mesh leg may use two cores. The 74 restart
   files of that run that no reading names (529 GiB) go to the user's list.
8. Usage: 76 per cent at 19:34 PST.
