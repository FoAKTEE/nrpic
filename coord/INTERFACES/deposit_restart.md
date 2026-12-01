# Deposit state across a restart, particles without a finite Lorentz factor, guard on the sources, bounded lapse

Proposal of core, branch `core/deposit-restart` (source session of batch 43a, 2026-11-28),
for release core-v0.10. Items 2 and 1 of `tracks/core/NEXT_SOURCE.md` (2026-11-28), decision
0054 item 2. Journal with every prediction and outcome: `tracks/core/JOURNAL-deposit-restart.md`.
Executables: `scratch/core/exe/core_deposit-restart/` (READY, COMMIT, SHA256SUMS).
Labels: [VERIFIED] by the run named, [JUDGEMENT], [TO VERIFY].

## 1. What changes, in one table

| | Acts | Changes the output of |
|---|---|---|
| 1 | without an option | a run CONTINUED with `-r` from a restart file written with `<particles> deposit_adaptive = true` by this build: its first deposits are now those of the uninterrupted run. The file `<rst>.prt` of such a run gets one more block |
| 2 | without an option | a run in which the metric reconstructed at a particle gives no finite Lorentz factor: the particle is not deposited and is removed (reason 5); above 100 such particles the run stops with status 3 |
| 3 | without an option | a run whose deposited sources are not finite while the fields of the spacetime solver still are: the guard stops it one cycle earlier, with another reason |
| 4 | `<particles> badmetric_max = N` | the bound of 2 (100 when absent; negative: none) |
| 5 | `<particles> interp_lapse_bound = true` | every run with `metric = mesh`: the lapse at a particle is kept within the eight cell values around it (off when absent) |

Every other run writes the bytes of release core-v0.9: byte regression, 75 of 75 items,
section 7. Both options are read only if present (a parameter dump without them keeps its
bytes); a new start refuses them on the command line unless the deck holds them, a
continued run takes them from the command line (core-v0.9).

## 2. Restart with the adaptive level cap (item 2 of the list; decision 0054 item 2)

What was wrong [VERIFIED by reading `nrpic.cpp` and by run core-20261128-195730-c5b29ef].
With `deposit_adaptive` the level on which a cloud is deposited is the finest level whose
cells hold `deposit_ppc` particles at the density of the deposit before. That density was
deposited with caps from the deposit before it, and so on back to the start of the run. A
continued run started this recursion again: two deposits at start-up, the first at
`deposit_min_level`. So the sources of the dump time, and through them the caps of the next
deposits, were not those of the uninterrupted run.

What the restart file lacked: the density that set the caps of the last deposit before the
dump (`e_prev`, sqrt(gamma) E on the active cells). Nothing else: the deposit is a function
of the particle state, the metric and that density; the densities of `source_extrap` for the
coming step are in the file since format NRPRST04, and the density of the deposit before
(`tm_prev`) is rebuilt from the sources of the dump once those are rebuilt exactly.

The fix. `<rst>.prt` gets a block behind the conservation block (model: `NRPCNS01`):

    8 bytes "NRPDEP01", int64 n_badmetric, double mass_badmetric, int64 has_eprev,
    if has_eprev = 1: 4 int64 (MeshBlocks, nx3, nx2, nx1), MeshBlocks x nx3 x nx2 x nx1
    doubles (e_prev on the active cells, MeshBlock by MeshBlock)

written only when `deposit_adaptive` is on and the last deposit used the density, or when
particles of section 3 were removed; on one rank. A continued run that finds the block
deposits once at start-up, with caps from the stored density, and prints
"NRPIC: level caps of the first deposit from the density of the restart file
(deposit_adaptive)". The file grows by 8 bytes per active cell (the small deck: 3.04 MB to
8.81 MB; Track A's S1L: see section 6).

Compatibility. A file without the block (older releases; several ranks) is continued as
before, with the defect. A file with the block is read by core-v0.9 (it stops reading behind the conservation block) and continued with the old
start-up [VERIFIED, run core-20261128-201225-dd976ee]; core-v0.8 has the same reader
[JUDGEMENT, not run]. A
restart file written BEFORE this build cannot be repaired: the density is not in it. The
first restart file a continued chain writes with this build holds the block, and from there
on the chain repeats the run that the continued state defines.

For which options a continuation was already exact. Without `deposit_adaptive`: all of
them, to the precision the mesh state allows (periodic set-ups byte for byte, refined
meshes with outflow faces to round-off, CLAUDE.md "Machine"): the sources of the dump are
one deposit of the particles of the dump. Tested: fixed cap (`deposit_max_level = 1`) on the
small deck, core-v0.9 and this build, 0 of 20 rows differ (below); the lead's pair n6 on
Track A's S1L with `deposit_adaptive = false`, every column within 1e-13 (run
core-20261128-184151-393d854). With `deposit_adaptive`: none before this build.

Not covered. Several MPI ranks (the block is neither written nor used there; the old
start-up). A change of the mesh by adaptive refinement between the dump and the restart
does not occur (the restart file holds the mesh); a block that does not fit the mesh is
ignored with a line in the log. The Newtonian mode takes the block the same way (three
lines in `nrpic_newton.cpp`), not tested there.

## 3. Particles without a finite Lorentz factor (item 1a)

Rule. The deposit computes W = sqrt(1 + gamma^ij u_i u_j) with the metric reconstructed at
the particle. A particle whose W is not a number, not positive or above 1e300 deposits
nothing and is removed behind the deposit loop:

- it is counted with the excised particles (columns 17 and 18 of `<basename>.nrpic.hst`,
  n_excised and m_excised; the history has no new column, its bytes are those of core-v0.9);
- one line in the log and one in `<basename>.badmetric.txt` per deposit that found any:
  time, cycle, number in this deposit, number and rest mass so far, and of the first one
  the tag, position, momentum, level, 1 + gamma^ij u_i u_j, det gamma and lapse as
  reconstructed (the file exists only in runs with such a particle);
- reason 5 in the removal record (`removal_record = true`): state after the push of the
  cycle, metric of the deposit that found it (fields 16 and 17 are then not finite), time
  of the start of that cycle;
- the counts are kept across a restart (block `NRPDEP01`).

Why removal is right [JUDGEMENT]. Such a particle has no energy that the code can compute,
and the push of the next cycle would read the same metric. Where it happens in a collapse
it is at a centre the mesh no longer represents (Track A's case: determinant of the
reconstructed metric -20, lapse 1.79 where no cell value is above 1; section 6), inside
the region that horizon excision would empty. Depositing it put NaN into E and S_ij of the
cells of its cloud and ended the run a cycle later in another place.

When it would hide an error. When the metric fails for a reason that is not a collapsed
centre: a gauge or boundary instability, a step above the stability bound, bad initial
data. Matter would then leave the run without a stop. Hence the bound: when more than
`<particles> badmetric_max` particles (100 when absent; a negative value: no bound; 0: stop
at the first) have been removed for this reason, the guard stops the run with exit status
3 and the reason "more particles without a finite Lorentz factor than <particles>
badmetric_max" (also when `<z4c_guard> stop_nonfinite = false`). A handful is a centre;
hundreds are a region. A particle whose W is finite but below one (a reconstructed metric
that is not positive definite, with a small momentum) is deposited as before: flagging it
would have changed runs that pass today [JUDGEMENT; not counted in any run].

Not covered. The same Lorentz factor in the collision operator (`nrpic_collide.cpp`) and in
the accretion diagnostics is not tested there: a particle of this kind reaches them only
between the push and the next deposit, which removes it. Several ranks: the flag is
honoured by the deposit across ranks (two conditions in `nrpic_mpi.cpp`), the counts in the
file are those of rank 0; not run on several ranks.

## 4. The guard tests the deposited sources (item 1b)

`GuardCheck` (`nrpic_guard.cpp`) sums, after the fields of the spacetime solver, over the
ten deposited sources on the active cells (and over the densities of the coming step with
`source_density`). A non-finite value stops the run in the cycle in which it appears,
exit status 3, reason "non-finite values in the deposited matter sources", with the number
per source and the first cell with its sources. When the fields are not finite the report
is the one of core-v0.9. With rule 3 a non-finite source can still come from a particle of
infinite mass or from a cell whose metric is not finite.

## 5. The lapse at the particles next to a steep centre (`interp_lapse_bound`)

Test [VERIFIED, run core-20261128-200005-b7e2a18, reader core-20261128-200341-3003933].
Track A's RT2a-A from its restart file of t = 48 on the serial processor build with the
removal record on: at cycle 3074 the lapse excision (`alpha_exc` = 0.1) removes 55984
particles, all within 0.0053 of the origin (the corner common to the eight central cells
of level 5), with a reconstructed lapse of 0.086 to 0.09999 (median 0.093), while the
smallest lapse on the mesh is 0.3265; at the next cycle 3264 more with 0.019 to 0.099 (mesh
0.307). So the cubic spline through the cell values does return a lapse below every cell
value at particles next to the centre, by a factor of 3.5 here. None was negative (the
prediction had expected some).

Option. `<particles> interp_lapse_bound = true` keeps the lapse returned at a particle
within the smallest and largest of the eight cell values around it, at both time levels,
for the pusher, the excision test and the removal record (both reconstructions, `interp =
hermite | bspline`; the derivatives of the lapse stay as reconstructed). Off when absent.

What it does and does not do in Track A's case [VERIFIED, same run, variant L2]. With the
option no particle is removed at cycles 3074 to 3076 (the smallest mesh lapse stays above
0.27). The matter then stays at the centre, the largest energy density rises from 3.0 to
9.1 in three cycles, 30 particles lose their Lorentz factor at the deposit of cycle 3076,
59767 are removed at cycle 3077 with a state that is not finite, and the guard stops the
run at cycle 3078 on the fields: three cycles EARLIER than without the option (3081 on
core-v0.9). The option removes the excision by a lapse the mesh does not hold; it is not a
cure for a collapse the mesh does not resolve, and in this run the excision it prevents
was what kept the run alive a little longer. For Track A's coarse member the setting that
works stays the lead's: `ah_exc_factor = 1.0` before the first horizon find (run
core-20261128-184550-5ced205).

Whether the lapse of 0.09 at the centre is wrong cannot be told from this run: a collapsing
lapse is lower between the eight central cell centres than at them, and the spline
continues the cusp. What is certain is that it lies outside the range of the cell values.
Not done: a bound on the reconstructed metric gamma_ij (the determinant of -20 at the
centre is the same overshoot in the metric); a processor deck with a known lapse profile.

## 6. Tests (processors; every number with its run)

| Test | Run | Result |
|---|---|---|
| R1/R2 small deck `problems/tests/deposit_adaptive_restart.athinput` (4e4 particles, three static levels, flat space): A straight to t = 4, B continued from A's file of t = 2, history rows of cycles 21 to 40 | core-20261128-195730-c5b29ef, reader core-20261128-200012-4160af9 | core-v0.9, adaptive: 20 of 20 rows differ, E_max 33 per cent off at the first row, up to 36 per cent; int_E within 8.5e-14. This build, adaptive: 0 of 20 rows differ (byte for byte). Fixed cap, core-v0.9 and this build: 0 of 20. A of this build equals A of core-v0.9 byte for byte, adaptive and fixed. R1 and R2 HELD |
| R3 Track A's S1L from its file of t = 50, cycle 5386 (the lead's test RS, pair a9): A straight to cycle 5390 with a restart file at 5388, B continued from it; history rows of cycles 5389, 5390 | core-20261128-200003-a46f266, reader core-20261128-201135-0de7f64; core-v0.9: the lead's core-20261128-184151-393d854 | core-v0.9: E_max 0.219 off, alpha_min 1.2e-8, mean_K 8.9e-10, int_E 7.9e-13. This build: time, sum_mW, int_E, alpha_min, alpha_max equal, E_max within 1.4e-15, mean_K within 2.8e-14. A of this build equals the lead's A of core-v0.9 byte for byte in all four rows. `peak.00002.rst.prt` 347865576 bytes, the block from byte 338428328 (2.8 per cent more). R3 HELD |
| M1 one particle with u_x = 1e200 in `problems/tests/deposit_smr.athinput` | same runs | this build: removed at start-up, one line in the log and in `dep.badmetric.txt`, np 9999, n_excised 1, m_excised 1.2108e-4, and every history column but 17 and 18 equal byte for byte to core-v0.9 on the file without the particle. core-v0.9 with it: int_E not finite in the first row only (its push then removes the particle with reason 4; the prediction said every row). M1 HELD but for that |
| M2 three such particles in the periodic box with Z4c (`problems/tests/restart_outputs.athinput`) | core-20261128-195949-e985048 | `badmetric_max = 2`: exit 3 at cycle 0, reason of the bound. Default: exit 0, three counted. M2 HELD |
| G1 one particle of infinite mass in the same box | core-20261128-195949-e985048 | this build: exit 3 at cycle 0, reason "non-finite values in the deposited matter sources", 160 values, first cell named. core-v0.9: exit 3 at cycle 1 on the fields, 24288 values, 1910 particles lost on the way. G1 HELD |
| GA Track A's reproducer (RT2a-A from t = 48), no new option | core-20261128-200005-b7e2a18, reader core-20261128-200341-3003933 | 288 particles (not one, as the lead expected) lose their Lorentz factor at the deposit that ends cycle 3079 (first: tag 505 at r = 0.010, 1 + gamma^ij u_i u_j = -3316, det gamma = -20.0, lapse 1.79), are removed, and the bound of 100 stops the run at cycle 3080 with status 3; no non-finite source, no non-finite field. core-v0.9 stopped at 3081 on the fields. GA HELD (the stop by the bound was not predicted) |
| GA3 the same with `badmetric_max = -1` (final build) | core-20261128-201152-a8fccec | the 288 particles are removed as in GA1 and the run goes on; the guard stops it at cycle 3083 on the fields (smallest lapse -2e119), two cycles later than core-v0.9. The removal takes away the first symptom, not the blow-up of the centre. GA3 HELD |
| L1, L2 lapse at the particles | section 5 | L1 HELD (none negative: that part refuted), L2 HELD |
| B byte regression of the final build against `.work/build_cpu_v09`, twelve set-ups | core-20261128-200641-0de5456, figure core-20261128-201305-11d4333 | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10); classes a, b, a+b, other empty: REGRESSION PASS. B HELD |
| C1 restart files across the two formats, small deck | core-20261128-201225-dd976ee | core-v0.9 continues from this build's file (with the block), this build from core-v0.9's file (without): both histories equal core-v0.9 continued from its own file byte for byte. C1 HELD |
| F1 the small decks again on the final build | core-20261128-201626-f6c0fa7, reader core-20261128-201834-9c460e3 | the outcomes of R, M1, M2, G1 repeat; the history files of R (new build, adaptive and fixed, A and B), of M1 and of M2 equal those of the first build byte for byte. F1 HELD |
| O1 Track A's reproducer on the threaded build, three threads, no new option | core-20261128-202420-76a97bc | 55984 removed at cycle 3074, 288 particles of reason 5 at the deposit ending cycle 3079, stop by the bound at cycle 3080: as the serial build (history columns equal to 13 digits or more). O1 HELD |
| K card check (`analysis/deposit_restart/card.list`, judge `dr_card_check.py`) | shared queue entry q0115 (label core-dr-card, priority 2), card run core-20261129-060923-04b34f2 (job 5818, 20 s), judged by core-20261129-084920-c430b8c (figure `fig_card.png` looked at) | K1 continued against straight on the card: E_max within 1.6e-14, int_E within 4.0e-16 (two straight card runs differ by up to 1.1e-15; core-v0.9 was 0.33 off); K2 tag 17 removed at cycle 0, np 9999; K3 both stops at cycle 0 with their reasons; K4 Track A's reproducer: 55984 removed at cycle 3074, 288 of reason 5 at the deposit ending 3079, stop by the bound at 3080; with the bounded lapse none at 3074-3076, 30 of reason 5 at 3076, stop on the fields at 3078: the processors' numbers. CARD CHECK PASS (batch 45, core lead; `JOURNAL.md` 2026-11-29T08:50Z) |

Figures (looked at): `fig_small.png` of core-20261128-200012-4160af9, `fig_ga.png` of
core-20261128-200341-3003933, `fig_s1l.png` of core-20261128-201135-0de7f64,
`fig_regress_v04.png` of core-20261128-201305-11d4333 (under `scratch/core/<run id>/`).
Builds: the runs before 12:06 PST used `.work/build_cpu_dr` (source c5b29ef4); the published
build `.work/build_cpu_dr2` (source 87da91ef) differs from it by one format string of the
guard report, and B, C1, GA3 and F1 ran on it.

## 7. Which regression items could differ

Prediction before the run: none of the 75. The block `NRPDEP01` enters a `.prt` file only
with `deposit_adaptive` (no regression deck sets it: `east`, `flrw`, `deposit_smr`, `jeans`
say false, the others do not name it) or after a removal of reason 5 (none of the
set-ups has such a particle); the deposit kernel has one more comparison per particle and
no other arithmetic; the guard's sum over the sources writes nothing unless it finds a
value; the options are read only if present. Outcome [VERIFIED, run core-20261128-200641-0de5456]: none differs, 75 of 75 identical.

## 8. Lines touched in shared files (for the merge)

New file `athenak/src/particles/nrpic_depstate.cpp` (everything of items 1 to 4 that is not
a hook) and one line in `athenak/src/CMakeLists.txt`. Hooks:

- `particles/nrpic.cpp`: `NrpicInit` one call (`NrpicDepStateInit`); `NrpicPush` four
  lines after the set-up of the metric functor (lapse bound); `NrpicDepositSources` six
  lines at its head (`prev_loaded`, `e_prev_used`), six in the kernel behind
  `LorentzFactor` (the flag), one call behind `NrpicMpiDepositRemote`
  (`NrpicBadMetricRemove`); `NrpicInitializeSources` four lines (`NrpicDepStateApply`);
  the comment of `NrpicRemoveFlagged`.
- `particles/nrpic_io.cpp`: `NrpicWriteRestart` one call; `NrpicReadRestart` four lines
  behind `NrpicConsReadRestart`.
- `particles/nrpic_newton.cpp`: three lines in `NrpicNewtonInitialize`.
- `particles/nrpic_mpi.cpp`: two conditions in `NrpicMpiDepositRemote` (`pi(PGID,p) >= 0`).
- `particles/nrpic_mesh.hpp`: `MeshMetric` members `bound_alp, p0, p1`, method `BoundLapse`,
  two lines in `operator()`.
- `particles/nrpic_accretion.cpp`: five lines in `NrpicAccRecordRemoved` (lapse bound),
  comment of the record (reason 5).
- `particles/nrpic_guard.cpp`: the early return, the block before the MPI sum, two
  branches of the reason, two report blocks, the head comment.
- `particles/particles.hpp`: two options at the end of `NrpicOptions`, a block of members
  and five methods behind `ts_restart_dims`.
- `particles/nrpic_cosmo_ext.hpp`: two includes, three declarations at the end.
