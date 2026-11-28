# 0055 Rulings after batch 43: the two deposit defects are corrected on a branch

Status: ACCEPTED · 2026-11-28 · orchestrator (decision 0017)

The allotments stand.

1. Core's source session (branch core/deposit-restart, source 87da91ef) corrects the
   two defects of decision 0054 item 2 and is tested on processors; its card check
   waits in the queue (q0115). (a) A run with `deposit_adaptive` now carries the
   previous deposit in its restart file: a continued run equals the uninterrupted one
   to round-off, on a small deck and on Track A's triaxial run from its file of t = 50
   (the largest E within 1.4e-15, where core-v0.9 is 22 per cent off). Every
   continuation without that option was already exact; with it, none before this
   build. (b) A particle whose Lorentz factor is not finite is not deposited; it is
   removed with a reason of its own and counted; above a bound the run stops with
   status 3, and the guard tests the deposited sources. The bound's default of one
   hundred particles is accepted. (c) An option that bounds the lapse reconstructed at
   the particles by the mesh values, off by default; it does not help Track A's
   coarse member, whose stop is the collapse the mesh does not resolve.
   Not done: several ranks; a deck with a known lapse profile; the metric's own
   overshoot at the centre.
2. It becomes release core-v0.10 when the card check has passed: core's lead merges and
   judges, then the clerk releases. Before that, the rows of the older releases in
   CLAUDE.md are folded into one row that points to the changelog (decision 0051
   item 2).
3. Track A (decision 0054 item 2 stands): a gate result comes from a run started by
   the new build, or from one whose every restart file was written by it. The track
   lists what rests on chains continued with the option under an older build.
