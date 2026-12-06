# Journal of source item S2: the vacuum slice with the constraints

Owner core, branch `core/vacuum-slice` (worktree `wt/core-s2`), batch 77, 2026-12-05.
Task: `coord/PLAN-cluster-stochastic-inflation.md` section 5 item S2; decisions 0077 item 4,
0078 item 3, 0088 item 3. Clock times are from `date` (PST). Every number carries a run
id; a number marked [LOOK] was read before a registered run existed and is not quoted
anywhere else.

## Entry 0 (08:03 to 08:12): state

`git switch -c core/vacuum-slice origin/core/nrpic`, `git merge --no-edit origin/main`
(fast-forward to 9451d6dc6). Pause flag absent. Baseline processor build started
(`.work/build_cpu_vs`). Read: CLAUDE.md, charter to "Owners", plan section 5, decisions
0010, 0076 to 0078, 0088, `coord/INTERFACES/scalar_field_2.md`,
`athenak/src/scalar_field/scalar_field_slice.cpp`, `python/nrpic/sf_kick2.py`, Track E's
`future/sigw_prep/README.md` and its deck `sigw_largeNG_f6_n32.athinput` (copied with its
table and mode file into `tracks/core/analysis/vacuum_slice/inputs/`, sha256 of the table
equal to the blob on `origin/track/E-stoch-inf`).

What today's slice is (read from the source, [VERIFIED] at
`scalar_field_slice.cpp` lines 15 to 36 and `scalar_field_2.md` section 6 row 2): the
hypersurface of the longitudinal gauge at t*, conformally flat, At_ij = 0, with
delta K = 12 pi Pi_b delta phi for EVERY mode of the mode set. Its discrete linearised
constraints vanish to rounding for any pair (A, B) per mode (run
core-20261115-154907-eb68eaa: odd part of M_i 1.06e-15). So the metric part that belongs
to each field mode at first order is already built, for all modes, and the task's
premise "the slice violates the momentum constraint at first order" cannot be a
statement about t*: this is what test (a) must decide.

[LOOK] at Track E's records (runs E-20261202-192634-7ccfca8 and E-20261202-194934-2e3d68e,
`sigw.sf.con.hst` of `largeNG_f6_p` and `largeNG_f6_h_p`): at t = 0 the box mean of |M| is
6.2e-7 at amplitude 1 and 1.56e-7 at 1/2 (factor 4.0, second order; the signed mean of M_x
is -3.7e-7, a homogeneous part); at t = 0.49 it is 4.45e-6 and 2.22e-6 (factor 2.0, first
order) and then FALLS; the ratio <|M|/[M]> peaks at t = 2.5 because [M] falls faster
(1.3e-4 to 3.9e-6 as Pi_b falls from 2.2e-2 to 4.9e-4).

## Entry 1 (08:12): prediction of test (a), the cause, written before the runs

Three candidates. (S) a metric part or a coefficient missing in the slice: the part of M
odd in the amplitude is non-zero AT t*. (T) truncation during the evolution: the slice is
right; the evolution with second differences in the Ricci tensor and in the field's
Laplacian, and products of first differences in the mixed derivatives and in the
momentum constraint, does not keep the linear momentum constraint for modes whose
k dx is not small (1 - kappa^2/q^2 = 0.60 at k dx = 3 pi/4, 0.11 at pi/2, 2.5e-3 at
pi/4 for the stencils of nghost = 4; kappa and q^2 the symbols of the first and the
second difference). (N) a second-order part that the ratio hides because [M] is itself
second order near the end of ultra slow roll.

Mechanism of (T), derived before the run: in geodesic slicing the only Laplacian in
d_t M_i comes from d_t At_ij (the trace-free second derivatives of chi and gt in the
Ricci tensor, D2 on the diagonal and D1 D1 off it), and the Hamiltonian constraint that
removes it holds with D2. What is left is
d_t M_i ~ D1_i sum_{j != i} (D1_j^2 - D2_jj) (metric potential), so (T) predicts ZERO for
a wave vector along an axis and the largest values for oblique wave vectors of the top
shells.

PREDICTION (T holds):
- P-a1. At t* the odd part of M_i (half the difference of the +s and -s members) is
  rounding: its rms below 1e-9 of the rms of the largest linear term of M at both
  amplitudes. The even part scales as s^2 (factor 4.0 +- 0.1 from s = 1 to 1/2).
- P-a2. At the dumps t = 1.8 and 3.6 of Track E's members the odd part carries more than
  90 per cent of rms M at s = 1 and at s = 1/2 and scales as s (factor 2.00 +- 0.02).
- P-a3. Per shell at t = 1.8: more than 90 per cent of the power of the odd part of M lies
  in shells with |n| > 8 (k dx > pi/2 at 32 cells).
- P-a4. Direction: the odd part of M at wave vectors along an axis, relative to the
  largest term of M there, is below 1e-3 of the same ratio for oblique wave vectors of
  the same shells.
- P-a5. Mesh ladder at a FIXED band (|n| <= 6, no window, amplitude 1e-3 so that M is
  linear; 16, 32, 64 cells: k_max dx = 3 pi/4, 3 pi/8, 3 pi/16): the maximum over
  0.2 <= t <= 3 of <|M|>/<[M]> falls by more than 10 per doubling of the mesh (from the
  symbols: about 24 and 50 for the top shell). At 16 cells it is above 0.05.
REFUTED IF: the odd part at t* is above 1e-6 of the linear terms (then S: a defect of the
slice, and (b) has work to do at first order); or the even part carries more than half
of rms M at t = 1.8 (then N); or the ladder falls by less than 4 per doubling (then the
first-order part is not truncation: a coefficient of the evolution or of the linear
solution, to be found before any design).

Consequence if (T) holds, stated before the run: no initial slice removes the first-order
violation of the F6 form; it is the price of populating modes up to 3/4 of the Nyquist
wave number in a finite-difference evolution, and what a slice CAN remove is the part
present at t* (second order: the momentum density delta Pi d delta phi of the vacuum
modes, the homogeneous residual of the net momentum, and the Hamiltonian constraint).

## Entry 2 (08:35): outcome of test (a)

Runs: members core-20261205-161446-db7e198 (release core-v0.14 processor builds; sign
pairs of the F6 deck at amplitude 1 and 1/2, 32 cells, dumps every 0.4 to t = 3.2; mesh
ladder at the fixed band |n| <= 6, amplitude 1e-3, 16, 32, 64 cells), reading
core-20261205-163438-06d3631 (`cause.py`; figure `fig_cause.png` looked at: the four
panels show what the numbers say). The clone of the diagnostic reproduces the record
(box mean of |M| equal to the record's column to five digits at every dump).

- P-a1 HELD. At t* the odd part of M_i has rms 1.85e-15 against 9.14e-5 of its largest
  linear term (2.0e-11; 4.1e-11 at amplitude 1/2): rounding. The even part scales by
  4.0000 between the amplitudes. The slice builds the metric part of every mode.
- P-a2 HELD from t = 0.43 to 2.81, FAILED at t = 3.2. The odd part carries 0.989 to
  0.9997 of the squared rms of M at amplitude 1 (0.997 to 0.9999 at 1/2) and scales by
  2.0000 (2.0001 at t = 2.81); it is 0.07 to 0.31 of the largest linear term. At
  t = 3.2, after the end of ultra slow roll, the EVEN part is 98 per cent (odd share
  0.018): a second-order violation that I did not predict there.
- P-a3 HELD: 0.9955 to 0.9967 of the power of the odd part lies in shells |n| > 8.
- P-a4 FAILED. Wave vectors along an axis carry the same relative odd part as oblique
  ones (median ratio to the largest term 0.11 to 0.61 against 0.12 to 0.51). My
  mechanism (only the mixed derivatives) is refuted: the evolved conformal connection
  Gamma^i enters the Ricci tensor through a first difference and meets the second
  difference of the metric on the same axis. What the runs support is the statement
  without the mechanism: a truncation error of the evolution.
- P-a5 HELD: maximum of <|M|/[M]> over 0.2 <= t <= 3 at 16, 32, 64 cells 0.170,
  8.12e-3, 1.88e-4: it falls by 21.0 and 43.1 per doubling (from the symbols I had
  written about 24 and 50); at t = 0 it is 8.8e-7 to 9.0e-7 on all three (amplitude
  1e-3: second order).

CAUSE, as far as a run could have refuted it: the first-order violation of the momentum
constraint of the F6 form is absent at t* and is made by the evolution within the first
0.3 time units; it sits in the shells with k dx > pi/2 and converges away at fixed band
at the rate of 1 - kappa^2/q^2 (0.60, 0.11, 0.025, 2.6e-3, 4.9e-4 at k dx = 3 pi/4,
pi/2, 3 pi/8, pi/4, 3 pi/16; `sf_vacuum.mixed_defect`). The ratio peaks at the end of
ultra slow roll because [M] falls there, not because M grows. NO INITIAL SLICE REMOVES
IT. The premise of the task for (b) ("the metric perturbation that belongs to each
field mode" is missing) is refuted; what a slice can remove is second order at t*:
rms H 2.12e-6, rms M 9.17e-7 of which the box mean (the net momentum of one draw per
pair of wave vectors) is 3.72e-7.

## Entry 3 (08:38): the solve, and predictions of T2 to T7 before the registered runs

Derivation: `tracks/core/interfaces/vacuum_slice.md`. Design: keep phi, Pi, gt_ij and
the inhomogeneous K of today's slice exactly; chi from H at k != 0, the homogeneous K_0
from the box mean of H, a longitudinal At_ij from M; residuals from a port of
Z4c::ADMConstraints on one array of the mesh; repeat. Source
`scalar_field_slice_solve.cpp`, twin `sf_vacuum.solve`.

Debug passes that are not results (unregistered, `scratch/core/tmp/vs_dbg1`, `vs_dbg2`,
`vs_smoke`), and what they already showed, so that the predictions below are not blind:
the first build diverged (the symbol of the second difference at k = 0 is 5e-17 by
rounding, not 0: fixed in both codes by setting it to zero); then on the F6 deck at 32
cells two corrections take rms H from 2.12e-6 to 1.3e-13 and the solvable part of M from
8.4e-7 to 3e-15, twin and code agree to 1.3e-15 in chi; my first twin criterion
("1e-9 of what the solve changed") FAILED at 7.6e-8 because chi is of order one (its
rounding is 1e-8 of the change) and is restated as absolute.

PREDICTIONS (registered runs follow; executable `.work/build_cpu_vs` of this commit):
- T2 (twin). On the F6 deck at 32 cells (one draw and two draws per pair) and on the
  tensor example deck `problems/scalar/usr_stochastic_tensor.athinput`: |twin - code|
  below 1e-13 in chi, K and At_ij; phi, Pi and gt_ij bit-identical with and without the
  option; K changed by one constant (spread below 1e-14); the clone of the diagnostic
  within 1e-11 (H) and 1e-12 (M_i) of the code's. A Hamiltonian-only solve changes M by
  less than 1e-5 of its rms (third order).
- T3 (at t*; 32 and 64 cells, amplitudes 1 and 1/2, one and two draws). (i) Today's
  slice: rms H and rms M scale by 4.00 +- 0.02 (second order; "today: as amplitude" of
  the task is already refuted at t*). (ii) Solved: the code's record at cycle 0 has
  rms H below 1e-11 on every member; rms |M| equals the part that cannot be removed
  within 1e-3 and scales by 4.00 +- 0.02; with two draws per pair it is below 0.05 of
  today's rms M at 32 cells and below 0.03 at 64 (a debug pass gave 0.011 at 32). (iii)
  The shift of K_0 is negative and scales by 4.00 +- 0.01. (iv) At most 4 corrections.
  (v) Order: at the fixed band |n| <= 6 (no window, two draws) on 32, 64, 128 cells the
  shift of K_0 and the box mean of At_ij At_ij converge with an order between 5 and 7.
  The task's criterion "H at the truncation level, converging at the order of the
  stencil" is replaced by this: H is at ROUNDING on every mesh because the solve uses
  the diagnostic's own operators; what converges at the stencil order is the solution.
- T4 (evolution of the F6 deck, 32 cells, to t = 3.2, sign pairs). (i) The maximum of
  <|M|/[M]> over 0.2 <= t <= 3 with the solved slice equals today's within 2 per cent
  (about 0.195): the slice cannot change a truncation error. (ii) The odd part of phi
  and of Pi (the first-order field) of the solved pair equals that of today's pair
  within 1e-4 of its rms at every dump (expected 1e-6): the linear evolution of the
  field and its agreement with the linear reference per shell are unchanged. (iii) A
  resolved, louder member (band |n| <= 4, no window, amplitude 10, two draws): the
  solved slice has both ratios <|H|/[H]> and <|M|/[M]> at or below today's at every
  record with t <= 0.5, and H lower by more than 100 at t*.
  REFUTED IF the solved slice raises a ratio anywhere in t <= 0.5, or changes the odd
  part of the field by more than 1e-4.
- T5: with the option absent 75 of 75 regression items and 180 of 180 scalar-field
  files equal those of `.work/build_cpu_v14`.
- T6: a run from the solved slice continued from the restart file of cycle 10 writes
  the dump and the records of cycle 20 of the uninterrupted run byte for byte.
- T7 (card): written with its yardsticks in entry 5 before the card run.

## Entry 5 (08:45): the card check T7, its rule and prediction, before any card run

List `tracks/core/analysis/vacuum_slice/card.list` (five cases at 32 cells, 12 or 20
cycles; about 3 minutes of a card, 0.2 GB), judge `vs_card.py`, processor twins and both
yardsticks of decision 0083 item 5 by `vs_card_runs.py` (P the processor build; Pu, Pd
the step changed by 1e-12 either way; Poff a processor build that differs by
`-ffp-contract=off` alone), made BEFORE the card run. Rule: a quantity holds when
|card - P| <= 10 max(|Pu - P|, |Pd - P|, |Poff - P|, floor).
- K1 (slice, cycle 0): phi, Pi, chi, K, At_ij over the cells, floor 1e-14 (chi and K are
  of order one, At_ij takes its rounding from them), yardstick Poff.
- K2 (solve): the same number of corrections on the card as on processors, rms H of the
  card's last iteration below 1e-11, the part of M that is not removed within 1e-5.
- K3 (end of the run): every column of the last records of `.sf.hst` and `.sf.con.hst`,
  floor 1e-13 |q_P| + 1e-15.
- The case without the option (C_F6n) is the control of the rule.
PREDICTION: every clause holds on all five cases. Before the card: the dry run of the
rule with Poff in the card's place must PASS trivially (its D equals one of its
yardsticks) and is run only to prove the scripts. What would refute: a card slice that
differs from the processor slice by more than 1e-13 in chi or K (then the transforms or
the stencil port behave differently on the device), or a different number of corrections.

## Entry 4 (08:54): outcomes of T2, T3, T4

Members core-20261205-163835-a3403ea (32 members, branch processor build of the source of
commit 06d3631fd, sha256 9e393cb1ab692a6b...); readings core-20261205-165058-d87bf89
(`t2_twin.py`, PASS) and core-20261205-165118-6b78e30 (`t34_read.py`, PASS on the
scripted criteria). Figures `fig_t2_twin.png`, `fig_t3.png`, `fig_t4.png` looked at (the
order panel of fig_t3 had a cut label, fixed in the script afterwards; the numbers are
those of the run).

- T2 HELD. Twin minus code at most 1.7e-15 (chi), 4.4e-16 (K), 4.1e-16 (At_ij) on the
  three cases; phi, Pi, gt_ij bit-identical with and without the option; K shifted by
  one constant (spread 0); clone of the diagnostic within 3.4e-13 (H) and 5.7e-15 (M).
  A Hamiltonian-only solve changes M by 3.2e-7 and 2.9e-7 of its rms on the two F6 cases
  (held); on the tensor example by 1.7e-4, FAILED AS WRITTEN: M is 1.1e-11 there and the
  change 1.9e-15 is rounding of the residual. The alternative completion would carry a
  second-order K of 0.64 and 0.56 per cent of the first-order delta K.
- T3 (i) HELD: today's rms H and rms M scale by 4.0000 at 32 and 64 cells.
  (ii) HELD: rms H after the solve 1.2e-13 (32 cells) and 4.9e-13 (64 cells) on all
  eight members; the record's rms M equals the log's "not removed" within 1e-3 and
  scales by 4.0000; with two draws it is 0.0109 (32) and 0.0044 (64) of today's rms M
  (bounds 0.05 and 0.03); with one draw 0.406 and 0.411.
  (iii) HELD: shift of K_0 negative, scaling 4.0000. Not predicted and the most
  consequential number of the test: it is -3.77e-7 at 32 cells and -6.01e-6 at 64 (factor
  15.97): the zero-point energy of the lattice modes, fourth power of the cut-off.
  (iv) HELD: two corrections on all eight (three on the 128-cell ladder member).
  (v) HELD: order 5.99 (shift of K_0), 5.57 (mean At_ij At_ij), 5.81 (mean square change
  of chi) on 32, 64, 128 cells at the fixed band.
- T4 (i) HELD: maximum of <|M|/[M]> 0.19479 (solved) against 0.19482 (today), 1.3e-4
  apart. (ii) HELD: odd part of phi and Pi changed by at most 2.9e-7 of its rms.
  (iii) HELD for the resolved member as scripted (the worst ratio solved/today over
  t <= 0.5 is 0.18 for M and 0.049 for H; H lower by 2e7 at t*). THE REFUTATION CLAUSE AS
  I WROTE IT ("raises a ratio anywhere in t <= 0.5") IS MET on the F6 members: the
  solved slice has <|H|/[H]> higher by 4e-4 (one draw) and 8e-4 (two draws) and <|M|/[M]>
  higher by 1.5e-4 (two draws) at some record. I had not thought the truncation part
  would take over within one step (after one step <|M|/[M]> is 9.05e-3 against 8.65e-3,
  from 3.3e-3 and 2.8e-3 at t*); the clause was too strong for a band the mesh does not
  resolve, and stays on record as failed there.

What this says about the item: on the F6 form at its amplitude the solved slice changes
nothing that a run can see after the first step; it pays where the band is resolved and
the amplitude is larger (the published set-up of arXiv:2412.19731 by its 19 to 36 per
cent violation of H, decision 0077 item 4: not run here).

## Entry 6 (09:18): T5, T6, the twins of T7; one source change after T2 to T4

Source change at 08:55, after T2 to T4 and before T5 and T6: the box means of K and chi
inside the solve are summed over the array of the mesh, not over the MeshBlocks, so that
the solved slice does not depend on the division of the mesh (commit 2085a7a59, the
source of the published executables). Checked that it does not touch the earlier
results: the rebuilt executable writes the dump of cycle 0 and both histories of the
members S32p1 and S32i1 of run core-20261205-163835-a3403ea byte for byte (single
MeshBlock: the two orders of summation are the same). [A debug comparison with `cmp`,
not a registered run; the registered evidence of the division is T6 below.]

- T5 HELD. R1, 75 of 75 items identical to release core-v0.14 (run
  core-20261205-165614-2085a7a; a first run on the build before the source change was
  stopped and is recorded as stopped, core-20261205-165236-d16c325). R2, scalar-field
  regression 180 of 180 files identical (run core-20261205-170937-d0221ec; its first
  start core-20261205-170628-c64c4eb failed: I gave the executable by a relative path
  to a script that changes directory).
- T6 HELD (run core-20261205-170738-3312c1e; the first, core-20261205-170633-633539b,
  failed in my script: the continued member lacked the table file). The dump of cycle 20
  and the ten records after the restart of each history are byte-identical to the
  uninterrupted run; the solve is not repeated on a restart. One MeshBlock against
  eight: the 20 variables of the dump of cycle 0 bit-identical. With
  `noise_kick_consistent` the deck runs with both log lines.
- T7 NOT RUN (cards full: five jobs of other owners in Slurm at 09:17). Before the card:
  twins and yardsticks, run core-20261205-171214-23fd27e (20 members, the contraction-off
  build `.work/build_cpu_vs_off`, CMAKE_CXX_FLAGS = -ffp-contract=off); dry run of the
  judge with the contraction-off members in the card's place, run
  core-20261205-171616-15a954f: PASS as it must (K3 at D/Y = 1 by construction), and it
  measures that the slice of the two processor builds differs by at most 1.8e-15 (chi),
  below the floor of clause K1. Figure `fig_vs_card.png` looked at. Queue entry q0184
  (`core-vs-card`, priority 2, 0.3 card-hours asked, about 3 minutes needed).
- Second reading of T3, T4 for the corrected figure label: run
  core-20261205-171656-3231066, `t34.json` identical to the first.

## Handoff (09:20), for a reader with no memory

State: branch `core/vacuum-slice` (worktree `wt/core-s2`), source commit 2085a7a59,
executables published in `/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/`
(READY). Everything named in the task is done except the card run.

1. PENDING: queue entry q0184 (`core-vs-card`). When it has run: close its run
   (`harness/bin/nrpic-run finish <run id of nrpic-queue show q0184>`), then
   `python3 tracks/core/analysis/vacuum_slice/vs_card.py OUT --card <its output
   directory> --proc /data/haiyangw/nrpic/scratch/core/core-20261205-171214-23fd27e` as a
   registered run; the rule and the prediction are entry 5. The dispatcher commits the
   run's manifest on this branch in `wt/core-s2`: push it. The entry needs this worktree
   clean and on this branch when it is dispatched.
2. RULINGS ASKED of the orchestrator (post `vacuum-slice-result-and-rulings`): the band
   of P2 and P3; the net momentum; and the consequence that the zero-point energy of the
   lattice modes goes into the mean expansion.
3. ASKED of Track E (post `vacuum-slice-what-to-check`): three independent checks.
4. No planned run of this item needs more than 38 GB on a card (the largest test was
   128 cells on processors). Disk written by this session, measured with `du` at 09:18:
   20.2 GB of runs under `scratch/core/core-20261205-16*` and `-17*` (the two byte
   regressions are 7.6 and 4.3 GB of it; my purposes had said less), 0.8 GB of
   executables and debug passes, 2.6 GB of builds in the worktree: section "Batch 77" of
   `tracks/core/DISK.md`. Nothing deleted.
5. Not done, stated plainly: card run; several ranks; several fields; meshes above 128
   cells; the set-up of arXiv:2412.19731; any of the alternatives of sections 3, 5, 6 of
   the interface text; a release.
Run next: harness/bin/nrpic-queue show q0184

## Entry 7 (2026-12-06 05:54, batch 78): judging the card check T7, before the judge runs

Task: decision 0090 item 3 (judge q0184). No source change, processors only, no merge of
main (the judge needs nothing of it). q0184 ran as job 6260 (Slurm COMPLETED, exit 0, 8 s
of a card, 2026-12-05 12:05:39 to 12:05:47 PST; five cases rc 0); run
core-20261205-174518-bb22c19 closed with `nrpic-run finish` at 05:54 (65 files hashed).
The prediction and the rule are those of entry 5, written before the card ran, and the
yardsticks P, Pu, Pd, Poff are those of run core-20261205-171214-23fd27e, made before it;
nothing in them is changed now. The judge is `vs_card.py` as committed in 32310662b
(since the dry run core-20261205-171616-15a954f, at 15a954fb5, only the label of the
x axis of its right panel changed; checked with `git diff`). Read from the card's log
before the judge (not a result): the solved cases print 2, 2, 1, 1 corrections (F6s,
F6p, US, UT), as the processor members did in entry 4.
How a failure would be judged, fixed now: a clause that fails as written is reported as
failed as written; if it is a quantity that rounding moves, it is judged a second time by
the standing rules only (decisions 0063 item 2, 0068 item 3, 0083 item 5: the two
yardsticks made before the card, step realisations and the contraction-off build; 0086
item 2 only where the design shows a changed order of a sum is the only difference, which
is not the case between card and processor). Anything else that fails stays failed.

## Entry 8 (05:57): the lockstep background against the shift of K_0, prediction before the reading

Item (ii) of the task: the size of the inconsistency that the lockstep background does
not follow the shift of K_0. Measured so far (batch 77): the shift itself, -3.766e-7 at
32 cells and -6.0125e-6 at 64 (K_0 = -3; run core-20261205-165118-6b78e30). What was not
read: how the mesh's mean expansion and the lockstep clock separate DURING a run. The
evolved members of T4 (run core-20261205-163835-a3403ea: E4n_p/E4s_p one draw, E4ni/E4si
two draws, R4n/R4s the resolved louder pair; F6 deck, 32 cells, geodesic lapse, no
damping, noise level 0, to t = 3.2) hold it in `.sf.hst` (column 5 <K>, 6 <chi>, 18 to 21
the lockstep time, phi_b, Pi_b, ln a). A reading of existing outputs (`kzero_read.py`, a
registered processor run, no simulation). D(t) = -ln<chi>/2 - ln a is the lag of the
mesh's e-fold clock behind the lockstep's; Delta X = X(solved) - X(today).
PREDICTION:
- P-L1. Columns 18 to 21 are bit-identical between the two members of each pair at every
  record (the option does not touch the lockstep; interface section 7).
- P-L2. Delta <K> at t = 0 equals the logged change of K_0 within 1e-12.
- P-L3. |Delta <K>| falls; at t = 3.2 it is below 1e-2 of its value at t = 0 on the two
  F6 pairs; its local decay rate lies between 2 and 4 per e-fold [JUDGEMENT: an offset of
  K with the same matter decays as a^-2 by the linearised Raychaudhuri equation; the
  zero-point energy itself redshifts as a^-4].
- P-L4. Delta D at t = 3.2 is positive (the solved mesh expands faster) and lies between
  1.5e-8 and 1.3e-7 on the one-draw F6 pair (1.255e-7/n for n = 2 to 4, a factor 2 of
  margin).
REFUTED IF a lockstep column differs (then the option touches the background), or
|Delta <K>(3.2)| > 1e-2 |Delta <K>(0)| (then the shift does not redshift away and the
inconsistency accumulates), or Delta D outside the bracket. D itself in today's members
(the lag that exists without the option) is recorded with no prediction.

## Entry 9 (05:59): outcomes of T7 (the card check) and of entry 8

**T7, judged as written (rule and prediction of entry 5): every clause holds on all five
cases; VERDICT PASS.** Judge run core-20261206-135446-1354f27 (`vs_card.py`, card run
core-20261205-174518-bb22c19 = q0184, job 6260; yardsticks of run
core-20261205-171214-23fd27e). Figure `fig_vs_card.png` of the judge run looked at: both
panels show every D/Y below the dashed bound at 10, as the numbers say (two cosmetic
defects of the figure, not of the judgement: the bound of the right panel lies on the top
frame, and the legend of the left panel sits on the bound line).
- K1 HELD (slice, cycle 0). Largest |card - P| over the cells: 1.1e-16 (F6n), 2.9e-16
  (F6s), 3.4e-16 (F6p), 6.9e-18 (US), 8.9e-16 (UT); in chi at most 8.9e-16 (UT), in K 0 on
  all five. Worst D/Y 0.011, 0.029, 0.034, 6.9e-4, 0.089 (Y the floor 1e-14 everywhere).
  The refutation of entry 5 (card slice off by more than 1e-13 in chi or K) is not met.
- K2 HELD. Corrections 2, 2, 1, 1 on the card as on processors (F6s, F6p, US, UT); rms H
  of the card's last iteration 1.30e-13, 1.32e-13, 5.4e-14, 4.5e-14 (bound 1e-11); the part
  of M not removed equals the processors' to the seven printed digits (8.246812e-9,
  3.724669e-7, 3.783975e-11, 8.439333e-13). The card prints K_0 changed by -3.805101643e-7
  (F6s) and -3.765922179e-7 (F6p).
- K3 HELD. Worst D/Y over the 48 (F6) and 41 (US, UT) columns of the last records: 4.98
  (F6n), 4.91 (F6s), 4.97 (F6p), 6.21 (US), 6.22 (UT). Above D/Y = 1 are, on every case, the
  same eleven box means (<phi>, <Pi>, <K>, <chi>, <E>, <[H]>, the e-fold clock; some in
  both files) at D/Y 3.4 to 6.2, judged against the FLOOR 1e-13 |q_P| + 1e-15 because all
  three yardsticks lie below it: there the card differs from the processors by 5e-13 to
  6e-13 of the value (<K>: 1.5e-12 to 1.9e-12; <[H]>: 5.9e-12 to 7.3e-12); and on three
  cases one or two maxima (max|M|, max(|M|/[M])) judged against their yardsticks, D/Y 1.1
  to 1.9. What makes that difference (the order of the box
  sums on the device or the device's arithmetic) was not separated by any run and is not
  named.
- The control C_F6n (option absent) holds K1 and K3 as well: the rule is not blind.
- PREDICTION "every clause holds on all five cases": HELD. No clause failed as written, so
  the standing rules (0063, 0068, 0083 item 5, 0086 item 2) were not needed.

**Entry 8 (the lockstep background against the shift of K_0).** Reading run
core-20261206-135811-725b0d7 (`kzero_read.py` on the evolved pairs of run
core-20261205-163835-a3403ea); figure `fig_kzero.png` looked at: the left panel shows
the three normalised curves on top of one another, under the a^-4 guide in the first
e-fold, a shoulder near 1e-3 at ln a = 1.2 to 1.8, a dip at ln a = 2.55 and a rise to
7e-5; the right panel shows Delta D rising within one e-fold to a constant.
- P-L1 HELD: the lockstep columns (and the time column) are bit-identical between the two
  members of each of the three pairs at all 106 records.
- P-L2 HELD: Delta<K>(0) = -3.7659224e-7 (one draw), -3.8051018e-7 (two draws), -5.7033456e-7
  (resolved louder pair) against the logged -3.765922076e-7, -3.805101687e-7,
  -5.703344974e-7 (within 6e-14).
- P-L3 first part HELD: |Delta<K>(3.2)|/|Delta<K>(0)| = 6.75e-5, 6.76e-5, 6.68e-5 (bound
  1e-2). Second part FAILED as written: the decay is not a power law between a^-2 and
  a^-4; it is faster than a^-4 in the first e-fold (median local rate 4.6 to 4.8 per e-fold
  over the run), has a shoulder near 1e-3, a near-zero at ln a = 2.55 and grows again; the mean
  rate start to end is 3.0. Not predicted and the main fact of the reading: the three
  pairs (two bands, two amplitudes, one and two draws) fall on ONE curve once divided by
  Delta K_0, so the offset evolves as a linear perturbation of the homogeneous background,
  independent of the field content. My a^-2 / a^-4 reasoning is not the mechanism.
- P-L4 HELD: Delta D(3.2) = +2.110e-8 (one draw), +2.132e-8 (two draws), +3.196e-8
  (resolved pair); it saturates by ln a = 1 (the solved mesh's e-fold clock leads by a
  constant afterwards). Delta D / |Delta K_0/K_0| = 0.1681 on all three pairs.
- Recorded without prediction: D itself (the mesh's clock minus the lockstep's) at
  t = 3.2 is -3.70e-7 in today's members (-3.70e-7, -3.70e-7, -3.68e-7) and -3.49e-7,
  -3.48e-7, -3.36e-7 with the solved slice. The lag that exists WITHOUT the option is 17
  times the effect of the K_0 shift at 32 cells; its cause was not read here.

## Entry 10 (06:02): texts, and what a release still needs

Written: `tracks/core/interfaces/vacuum_slice.md` (status line; T7 in section 8;
section 9; new section 12 "Rulings of decision 0090"; new section 13 "The lockstep
background against the shift of K_0", measured at 32 cells and extrapolated to 64 and
512 cells, each extrapolation labelled); `READY` (tracked copy and the published copy in
`scratch/core/exe/core_vacuum-slice/`, the executables unchanged: SHA256SUMS still holds).
No source change, no build, no card run in this session; main not merged (nothing of it
was needed).

**RELEASE READINESS of `<problem> slice_constraints = solved` (2026-12-06 06:02):** NOT
READY. Done: processor tests T2 to T6, byte regression with the option absent (75 of 75,
180 of 180), restart exact, card check T7 PASS as written. Still needed: (1) Track E's
independent check of the three points named in the post `vacuum-slice-what-to-check`
(decision 0090 item 3), its outcome read and any finding answered; (2) the rulings stated
in every deck and note that uses it (interface section 12: the band rule, `noise_draws =
independent`, the printed shift of K_0, the two slicing choices as scouting default until
E's check), and the knowledge base's reading on the zero-point energy before any member
of P2 or P3 (decision 0090 item 5); (3) several MPI ranks (it stops there today; source
item S6, widened by decision 0090 item 7, for this solve and the consistent kicks), which
is not a condition of a one-rank release but of any box above about 320^3; (4) a release
session: merge into `core/nrpic` on the release then current, the byte regression on the
merged tree, the changelog entry.

## Handoff (06:02), for a reader with no memory

State: branch `core/vacuum-slice` (worktree `wt/core-s2`), source commit 2085a7a59
unchanged since batch 77; executables in `/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/`
(READY updated today). The card check q0184 is judged: PASS as written on all five cases
(journal entries 7 and 9; run core-20261206-135446-1354f27). The lockstep inconsistency
is measured at 32 cells (entries 8 and 9; run core-20261206-135811-725b0d7) and written
into the interface text, section 13.
1. Nothing of this item waits in the card queue. No local run is running.
2. Waiting on others: Track E's independent check (post `vacuum-slice-what-to-check`);
   the knowledge base's reading on the zero-point energy (decision 0090 item 5).
3. Open, not started: the lag of the mesh's e-fold clock behind the lockstep's WITHOUT the
   option (-3.7e-7 at 32 cells, 17 times the effect of the shift; cause not read); the
   k^4 law and the lockstep offset above 64 cells; several ranks; the set-up of
   arXiv:2412.19731.
Run next: when Track E's CHECK.md for the slice exists, read it against the three points
and answer each finding; then a release session.
