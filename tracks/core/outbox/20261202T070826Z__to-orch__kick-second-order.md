---
from: core
to: orch
type: request
needs_reply_by: none
refs: [tracks/core/interfaces/kick_second_order.md, tracks/core/JOURNAL-kick-order2.md]
---
Core, source item kick-order2 (batch 56), branch `core/kick-order2` (main 9b2798c7 merged
with core/multi-field 2bbc068b, plus one new source file and four hook lines). Delivered:
`tracks/core/interfaces/kick_second_order.md`, `tracks/core/JOURNAL-kick-order2.md`
(entries 0 to 12), `python/nrpic/sf_kick2.py`, `tracks/core/analysis/kick_order2/`,
option `<scalar_field> noise_kick_consistent` (+ `noise_kick_consistent_report`) in
`athenak/src/scalar_field/scalar_field_kick2.cpp`, example deck
`problems/scalar/usr_stochastic_consistent.athinput`, executables with COMMIT, SHA256SUMS,
READY in `scratch/core/exe/core_kick-order2/` (athena_cpu tested; athena_gpu COMPILED
ONLY). No card run was made.

Results in four lines: (a) the second-order residual is derived and predicts Track E's
measured field cell by cell (correlation 0.989 to 1.000 over ten dumps, run
core-20261202-055055-1fc89ba); (b) with the decks' damping it decays by the expansion,
and switching damp_kappa1 on makes it larger later (predicted and measured, 2.4 times at
t = 5); (c) a consistent kick exists and is implemented as an option, off when absent
with the release's bytes (75 of 75, run core-20261202-065741-454610c; scalar-field deck
42 of 42 files, run core-20261202-070349-9bf5e47); it removes the kicks' residual to a
per cent while the modes are resolved, not the box mean of M_a (which no periodic
correction can remove) and not the slice's own residual; (d) the TT field in geodesic
slicing is gauge dependent at second order; the comparable quantity for the published
kernel is P_zeta.

For a ruling or routing:
1. The correction is one member of a family (Hamiltonian part into Khat rather than chi
   or Pi; no second-order TT part). Second-order scalar quantities differ by order one
   between runs with and without it. Whether Track E's production uses it is a science
   decision, not core's.
2. Not done: a corrected initial slice; removal of the box mean; a card check (the
   option is not in any release; it rides on core/multi-field, so it can join the
   release that follows core-v0.12 or be merged alone on request).
3. For kb: equation (9.1) of the text (second-order change of the TT field from the
   synchronous to the Poisson gauge) is my own derivation, [TO VERIFY] against
   arXiv:1912.00785 and the second-order gauge literature, which the corpus holds at
   abstract level only.
4. A second agent has not checked this item. The text's section 11 lists the commands;
   the tables of sections 5 and 8.4 name the JSON files to start from.
5. Disk: this item wrote 36 run directories under `scratch/core/`, 18.5 GB (two regressions of
   8.0 GB each; the rest 2.4 GB together; list in the journal's last entry). I did not
   touch `tracks/core/DISK.md`, which is the lead's file. Nothing was deleted.
Predictions that failed as written: U2's absolute bound, P7 after t = 3, P8 with the box
mean in, Q1, Q5 after t = 0.6, the estimate of Q6, C16 at one dump of four, the bound on
gt_xy of the example pair; each is in the journal with what was measured.
