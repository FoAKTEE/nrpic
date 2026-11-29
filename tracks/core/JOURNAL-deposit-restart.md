# Journal of the package deposit-restart (core, branch core/deposit-restart)

Source session of batch 43a (2026-11-28), items 2 and 1 of `tracks/core/NEXT_SOURCE.md`
(the lead's list of 2026-11-28T18:50Z) and decision 0054 item 2. Worktree `wt/core-s6`.
Times are from `date` (PST, UTC-8). Labels: [VERIFIED] by a run named here or by reading
the source at the line given, [JUDGEMENT], [TO VERIFY].

## Entry 1, 2026-11-28 11:42 to 11:55 PST: state, reading, design, predictions (no test run yet)

State. `git merge main` (96c01260) and `git merge core/nrpic` (63301bc5: the lead's records
and analysis scripts of batch 42; `git diff main core/nrpic -- athenak/src` is empty), branch
renamed `core/s6` -> `core/deposit-restart`. Worktree clean, nothing stranded. Baseline
processor build `.work/build_cpu_dr` of the unchanged source built.

Read [VERIFIED by reading, at this commit]:
- `nrpic.cpp` `NrpicDepositSources`: with `deposit_adaptive` the level cap of a particle is
  the finest level whose cells hold `deposit_ppc` particles at the density `e_prev`, and
  `e_prev` is filled at the start of every deposit from what `u_tmunu` then holds, the
  sources of the deposit before (after filter and Lambda), times sqrt(det gamma) of the
  metric now. The caps of a deposit therefore depend on the deposit before, whose caps
  depended on the one before it: a recursion over the run. `NrpicInitializeSources` (start,
  restart, change of the mesh) sets `e_prev_valid = false` and deposits twice, the first at
  `deposit_min_level`.
- A continued run rebuilds the sources of the dump in `NrpicInitializeSources` by those two
  deposits. Without `deposit_adaptive` one deposit of the particle state of the dump with
  the metric of the dump gives the same sources as the uninterrupted run had (nothing but
  the particles and the metric enters), and `tm_prev` of `source_extrap` is rebuilt from
  them while the extrapolated densities of the coming step are in the file since NRPRST04.
  With `deposit_adaptive` the two deposits give sources of the dump time with other caps
  than the uninterrupted run used, and the next deposit takes its caps from those.
  So the state the restart file lacks is `e_prev` as the last deposit before the dump used
  it; `tm_prev` needs no place in the file once the sources of the dump are rebuilt exactly.
- `nrpic_io.cpp`: blocks behind the particle records (accretion, then `NRPCNS01`), each read
  only if its magic is there.
- `nrpic_guard.cpp` `GuardCheck` sums over `pz4c->u0` only.
- No regression set-up of `analysis/release/regress_v04.py` has `deposit_adaptive = true`
  (grep of the twelve decks: east, flrw, deposit_smr, jeans say false, the others do not
  name it).

Design.
- Item 2: block `NRPDEP01` at the end of `<rst>.prt` (model: `NRPCNS01`), written only with
  `deposit_adaptive` (after a deposit that used `e_prev`) or with removed particles of item
  1, one rank: `e_prev` on the active cells. A continued run that finds it deposits once
  with caps from the stored density. New file `particles/nrpic_depstate.cpp`; hooks in
  `nrpic.cpp` (deposit: 8 lines; initialization: 5), `nrpic_io.cpp` (write 3, read 5),
  `nrpic_newton.cpp` (3).
- Item 1a: in the deposit kernel a particle with W not in (0, 1e300) deposits nothing and
  gets the grid ID -5; behind the loop `NrpicBadMetricRemove` counts them (one sum over the
  grid IDs per deposit), writes a log line and `<basename>.badmetric.txt` (first one: tag,
  position, level, 1 + gamma^ij u_i u_j, det gamma, lapse), and removes them through
  `NrpicRemoveFlagged` (so they are in columns 17 and 18 of the history, n_excised and
  m_excised, and have reason 5 in the removal record). Why removal is right: such a
  particle has no energy the code can compute and the next push would read the same
  metric; where this happens in a collapse it is inside the region a horizon would excise.
  When it would hide an error: when the metric fails for another reason (a gauge or
  boundary instability, bad initial data) outside any horizon; then matter would leak away
  quietly. Hence `<particles> badmetric_max` (100 when absent): above it the guard stops
  the run with status 3. The history file gets no new column (its bytes must not change).
- Item 1b: the guard also sums over `u_tmunu` (and `u_tmunu_step`).
- Lapse: decided after test L1 below.

Predictions (written before any test of the new source ran).
- R1 (own deck `problems/tests/deposit_adaptive_restart.athinput`: a Gaussian blob of 4e4
  particles expanding over three static levels in flat space, `deposit_adaptive`, ppc 2;
  A straight to t = 4 with restart files every 1; B continued from A's file of t = 2;
  history every cycle). Release core-v0.9: B's rows differ from A's from the first row
  after the restart in E_max or E_min (columns 31, 32) by more than 1e-6 relative; int_E
  agrees to round-off (the deposit conserves whatever the caps). With `deposit_adaptive =
  false` (cap fixed at level 1) on core-v0.9: B's rows equal A's byte for byte. Refuted if
  the adaptive pair of core-v0.9 agrees to 1e-12 (the deck would then not see the defect and
  another is needed).
- R2 (new build, same deck): B's rows equal A's byte for byte, adaptive and fixed (flat
  static metric, particle state exact in the file, one core, same order of sums). A's
  history of the new build equals A's of core-v0.9 byte for byte. Refuted by one differing
  byte in the rows of cycles 21 to 40.
- R3 (Track A's S1L file of t = 50, the lead's pair a9 with the new build: A straight
  cycles 5386 to 5390 with a restart file at 5388, B continued from that file): time,
  int_E, sum_mW, alpha_min, E_max, alpha_max, mean_K of cycles 5389 and 5390 agree within
  1e-12 relative (the lead's pair without `deposit_adaptive` agreed within 1e-13; core-v0.9
  with it: E_max 22 per cent off). A's rows of the new build equal those of the lead's a9/A
  (core-v0.9) byte for byte. Refuted if E_max differs by more than 1e-10.
- M1 (item 1a, own deck: the flat SMR deck with one particle of u_x = 1e200, so that
  gamma^ij u_i u_j overflows): new build: one line in the log and in `dep.badmetric.txt`
  at start-up, np one less, n_excised = 1, and every other history column equal byte for
  byte to core-v0.9 run on the file without that particle. core-v0.9 on the file with it:
  int_E not finite in every row.
- M2 (bound; periodic box with Z4c, deck `problems/tests/restart_outputs.athinput`, three
  such particles): with `badmetric_max = 2` exit status 3 at the initial check with the
  reason of the bound; without the option (bound 100) exit 0 and three particles counted.
- G1 (item 1b; same box, one particle of mass 1e308*10 = inf, finite W): new build stops at
  the initial check (cycle 0), status 3, reason "non-finite values in the deposited matter
  sources", naming a cell next to the particle; core-v0.9 stops one cycle later with the
  reason of the evolved fields. Refuted if the new build's first stop names the fields.
- GA (Track A's reproducer, RT2a-A from its file of t = 48, nine cycles): new build: at
  least one particle counted with reason 5 at the deposit of cycle 3080 (the lead predicted
  one), no stop by the sources; whether the run then passes t = 48.14 is open (the lead's
  GA6: the centre blows up two cycles later). Refuted if no particle is counted and the
  guard stops by the sources at cycle 3080 (the NaN would then come from elsewhere).
- L1 (lapse; same file, core-v0.9 behaviour, `removal_record = true` added on the restart):
  at cycle 3074 about 55984 particles are removed with reason 2 and a recorded lapse below
  0.1, some of them negative, while column 16 of the history (smallest lapse on the mesh)
  stays above 0.3. Estimate before the run: a dip of the lapse two cells wide with 0.34 in
  the eight central cells and 1 around gives 1 - 0.66 x (2 x 0.598)^3 = -0.13 at the common
  corner with the cubic spline through the nodes (cardinal spline 0.598 at half a cell).
  Refuted if the recorded lapses of the removed particles lie within the range of the mesh
  values (the removal would then have another cause).
- L2 (new option `interp_lapse_bound = true`, same run): no particle is removed with reason
  2 at cycle 3074 while the smallest mesh lapse is above `alpha_exc` = 0.1. Refuted if more
  than a thousand still are.
- B (byte regression against `.work/build_cpu_v09`, 75 items): no item of class "other".
  Items that could differ: none. The block `NRPDEP01` enters a `.prt` file only with
  `deposit_adaptive` or after a removal of reason 5, the deposit kernel has one more
  comparison per particle and no other arithmetic, the guard's new sums write nothing
  unless they find something, and the new options are read only if present.

## Entry 2, 2026-11-28 12:10 PST: outcomes of the first tests; predictions for the rest

Build `.work/build_cpu_dr` (source c5b29ef4) for the runs of this entry. Runs:
core-20261128-195730-c5b29ef (small decks R and M1; ended with exit 2 after those groups:
the script was edited while it ran, an error of the session, the data of R and M1 are
complete), core-20261128-195919-f73127a (M2 default and G1; M2 with the bound did not
start: a new start refuses a parameter its deck lacks), core-20261128-195949-e985048 (M2 and
G1 again, bound in the deck), reader core-20261128-200012-4160af9 (figure `fig_small.png`,
looked at); core-20261128-200005-b7e2a18 (GA1, L2), reader core-20261128-200341-3003933
(`fig_ga.png`, looked at).

- R1 HELD. core-v0.9 with the adaptive cap: 20 of 20 rows of the continued run differ,
  E_max 0.329 off at the first row (cycle 21), at most 0.363, int_E within 8.5e-14; fixed
  cap: 0 of 20 rows differ.
- R2 HELD. New build: 0 of 20 rows differ with the adaptive cap and with the fixed cap;
  the straight runs of the new build equal those of core-v0.9 byte for byte in both modes;
  `dar.00001.rst.prt` 8807616 bytes with the block against 3040384 without.
- M1 HELD but for one statement. New build: particle 17 removed at start-up (log line,
  `dep.badmetric.txt`: 1 + gamma^ij u_i u_j = inf), np 9999, n_excised 1, m_excised
  1.2108e-4; columns 17 and 18 are the only ones that differ from core-v0.9 on the file
  without the particle. REFUTED: "core-v0.9: int_E not finite in every row": only the row
  of cycle 0 is not finite, the first push removes the particle (reason 4, state not
  finite after the push).
- M2 HELD. Bound 2: exit 3 at cycle 0, reason of the bound, three counted. Default: exit 0.
- G1 HELD. New build: exit 3 at cycle 0 on the sources (160 values: eight cells, ten
  sources, deposited and step densities), first cell named; core-v0.9: exit 3 at cycle 1 on
  the fields (24288 values).
- GA HELD, with a count nobody predicted. 288 particles (the lead expected one) lose their
  Lorentz factor at the deposit that ends cycle 3079 (first: tag 505 at r = 0.010, 1 +
  gamma^ij u_i u_j = -3316, det gamma = -20.0, lapse 1.79); they are removed, no source and
  no field is non-finite, and the bound of 100 stops the run at cycle 3080 with status 3.
- L1 HELD in its main statement, REFUTED in one. 55984 particles removed at cycle 3074 with
  a recorded lapse of 0.0863 to 0.09999 (median 0.0932) while the smallest lapse on the
  mesh is 0.3265; all of them within 0.0053 of the origin. At cycle 3075 3264 more with
  0.0185 to 0.0989 (mesh 0.3069). None is negative (predicted: some): the estimate of -0.13
  was for a dip with a flat floor of eight cells, the real profile is less steep.
- L2 HELD. With `interp_lapse_bound` no particle is removed at cycles 3074 to 3076. Not
  predicted: the run then fails sooner. E_max rises 3.04, 3.57, 4.45, 9.13 over cycles 3073
  to 3076, 30 particles lose their Lorentz factor at the deposit ending cycle 3076, 59767
  are removed at cycle 3077 with reason 4, E_max 2.6e57, and the guard stops at cycle 3078
  on the fields (core-v0.9: 3081). The bounded lapse is not a cure for this run.

Source change after these runs: one format string of the guard report (names of the
sources printed with a doubled prefix), commit 87da91ef, build `.work/build_cpu_dr2`. This is
the build that is published; the byte regression and the runs of entry 3 use it.

Predictions for the runs still to come (written before they start).
- R3: as in entry 1 (the run core-20261128-200003-a46f266 is under way with the first build).
- F1 (the small decks again on the final build): the outcomes of this entry repeat, and the
  history files of R (both arms of the new build) and of M1/new_bad equal those of the
  first build byte for byte.
- C1 (`dr_cross.sh`): core-v0.9 continues from the new build's file with the block, and the
  new build from core-v0.9's file without it; both histories equal core-v0.9 continued from
  its own file byte for byte. Refuted by an error at start-up or a differing byte.
- GA3 (`badmetric_max = -1`): the 288 particles are removed as in GA1 and the run goes on;
  the guard stops it on the fields by cycle 3085 (the lead's GA6: the centre blows up two
  cycles after the NaN deposit is avoided). Refuted if the run reaches cycle 3096.
- K (card, `card.list`, judged by `dr_card_check.py`): K1 the continued run on the card
  agrees with the straight one within ten times the difference of two straight card runs
  (card deposits do not repeat bit for bit, and a cap can flip on a rounding difference)
  or 1e-10, and nowhere near the 0.33 of the defect in cycles 21 to 24; K2 one particle
  counted in m1_bad; K3 the two stops at cycle 0; K4 55984 removed at cycle 3074 in ga1 and
  none in l2 at cycles 3074 to 3076.

## Entry 3, 2026-11-28 12:20 PST: R3, regression, cross-format, GA3, final build; predictions K and O1

- R3 HELD (run core-20261128-200003-a46f266, first build; reader core-20261128-201135-0de7f64,
  `fig_s1l.png` looked at: left panel core-v0.9 with E_max at 0.2 and alpha_min rising to
  1e-8, right panel new build with nothing above 3e-14). Continued against straight at
  cycles 5389, 5390: time, sum_mW, int_E, alpha_min, alpha_max equal; E_max within 1.4e-15,
  mean_K within 2.8e-14 (prediction: 1e-12). The lead's pair on core-v0.9: E_max 0.219,
  alpha_min 1.2e-8, mean_K 8.9e-10, int_E 7.9e-13. The straight run of the new build equals
  the lead's straight run of core-v0.9 byte for byte in the four rows 5387 to 5390. The
  restart file `peak.00002.rst.prt` has 347865576 bytes, the block from byte 338428328 (the
  size of core-v0.9's file): 9.4 MB, 2.8 per cent more. The rows of the pair are not byte
  for byte equal (two columns at 1e-14 and 1e-15); the small deck's are. Cause not sought:
  S1L has refinement and Z4c, whose mesh state after a restart is known to differ at
  round-off (CLAUDE.md "Machine").
- B HELD (run core-20261128-200641-0de5456, final build; figure core-20261128-201305-11d4333
  looked at: twelve bars, one colour): 75 of 75 items identical, classes a, b, a+b, other
  empty.
- C1 HELD (run core-20261128-201225-dd976ee): core-v0.9 continued from the new build's file
  with the block, and the new build continued from core-v0.9's file, both give the history
  of core-v0.9 continued from its own file byte for byte.
- GA3 HELD (run core-20261128-201152-a8fccec, final build): with `badmetric_max = -1` the
  288 particles are removed at the deposit ending cycle 3079 and the run goes on to cycle
  3083, where the guard stops it on the fields (smallest lapse on the mesh -2.2e119 in that
  row; 119 more particles removed at 3082 and 870 at 3083). core-v0.9 stopped at 3081. The
  rows up to cycle 3080 equal those of GA1 on the first build (read from both histories).
- F1 HELD (run core-20261128-201626-f6c0fa7, reader core-20261128-201834-9c460e3, figure
  looked at: the same three panels as entry 2): outcomes repeat on the final build; the
  histories of R (new arms), M1/new_bad, M2/default and `dep.badmetric.txt` equal those of
  the first build byte for byte (`cmp`); the guard report now prints `tmunu_Sxx` once.

What Track A's coarse member gets from this session: the first symptom (a NaN deposit) is
gone and the stop says what happened (288 particles at a centre whose reconstructed metric
has a negative determinant); the cause of its stop, the unresolved collapse of the centre,
is untouched, and the bounded lapse makes that run fail sooner, not later.

Predictions still open (written before the runs).
- K (card; `card.list`, judge `dr_card_check.py`): as in entry 2.
- O1 (threaded processor build of the same source, three threads, Track A's reproducer
  without a new option): 55984 particles removed at cycle 3074 and a stop by the bound at
  cycle 3080 with particles of reason 5 counted at the deposit ending cycle 3079; their
  number may differ from the 288 of the serial build by a few (another order of the sums).
  Refuted by a stop on the fields or on the sources.

## Entry 4, 2026-11-28 12:34 PST: threaded build, publication, card check queued; handoff

- O1 HELD (run core-20261128-202420-76a97bc; threaded build `.work/build_omp_dr`, three
  threads, 59 s): 55984 particles removed at cycle 3074, 288 of reason 5 at the deposit
  ending cycle 3079, stop by the bound at cycle 3080; the printed history columns agree
  with the serial build to 13 digits or more (E_max of row 3073: 3.041892766000157 against
  3.041892766000139).
- K (card check): NOT RUN. Queued in the shared queue as q0115 (label `core-dr-card`,
  priority 2; eighth of ten waiting entries at 12:33 PST, five jobs of the account in the
  Slurm queue, the cards held by another partition). No card time was used by this session.

Published: `/data/haiyangw/nrpic/scratch/core/exe/core_deposit-restart/` with `athena_cpu`
(sha256 0cfe10ee...), `athena_gpu` (4bf54986...), `athena_cpu_omp` (0e169130...), COMMIT
(source 87da91ef1d04067f91cc8319a9dd19bafe532f31), SHA256SUMS, READY, `examples/`. Message to
Track A: `tracks/core/outbox/20261128T203256Z__to-A-emd-pbh__deposit-adaptive-restart-fixed-use-core-deposit-restart.md`.

### Handoff (for a reader with no memory)

What this branch is. `core/deposit-restart` (worktree `wt/core-s6`) = main at 99daf1cd
merged with `core/nrpic` at 63301bc5, plus one source change for release core-v0.10: new
file `athenak/src/particles/nrpic_depstate.cpp` and hooks in nine files (lines in
`tracks/core/interfaces/deposit_restart.md` section 8). It does four things: (1) a run with
`deposit_adaptive` continued from a restart file written by this build repeats the
uninterrupted run (block `NRPDEP01` in `<rst>.prt`); (2) a particle at which the
reconstructed metric gives no finite Lorentz factor is not deposited and is removed (reason
5; above `<particles> badmetric_max`, 100 when absent, the run stops with status 3); (3) the
guard tests the deposited sources; (4) `<particles> interp_lapse_bound = true` keeps the
lapse at a particle within the eight cell values around it (off when absent).

State of the evidence. Processors: every prediction of entries 1 to 3 judged (held: R1,
R2, R3, M2, G1, GA, GA3, L2, B, C1, F1, O1; held but for one statement: M1, L1). Byte
regression against core-v0.9: 75 of 75. Card: not checked.

What the lead has to do.
1. When q0115 has run: `harness/bin/nrpic-queue show q0115` gives the run id; close the run
   (`harness/bin/nrpic-run finish <run id>`), then
   `harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "card check of
   deposit-restart" -- python3 tracks/core/analysis/deposit_restart/dr_card_check.py --run
   /data/haiyangw/nrpic/scratch/core/<run id> --out '$NRPIC_RUN_DIR'`, look at `fig_card.png`,
   and write the verdict (K1 to K4) into READY and into this journal. If it was preempted:
   `harness/bin/nrpic-queue retry q0115`.
2. Merge the branch into `core/nrpic` (no conflict expected: the source of `core/nrpic`
   equals main's), rebuild, repeat the byte regression, and take section 1 of the interface
   text into the changelog of core-v0.10.
3. Tell Track A when the release exists (decision 0054 item 2: it reruns what a gate rests
   on).

What is not done, plainly.
- The card build is untested on a card.
- Several MPI ranks: not run; the restart block is not written there, so the defect of
  item 2 stays on several ranks.
- The lapse test is Track A's file only; no processor deck with a known lapse profile was
  written, so "undershoot" is shown against the cell values, not against an exact lapse.
- No bound on the reconstructed metric gamma_ij (its determinant of -20 at the centre is
  the same overshoot): the removal of item 1 takes its place.
- A particle whose Lorentz factor is finite but below one is still deposited.
- The cause of the stop of Track A's coarse member (the collapse the mesh does not resolve)
  is untouched: with the removal it stops at cycle 3080 by the bound or at 3083 on the
  fields, with the bounded lapse at 3078.
- `tracks/core/STATUS.md`, `HANDOFF.md`, `CHANGELOG.md` and `NEXT_SOURCE.md` are the lead's
  and were not changed.

Errors of this session, on record: the first small-deck run (core-20261128-195730-c5b29ef)
is closed as failed with exit 2 because its script was edited while it ran (its groups R
and M1 had finished and are used); the second (core-20261128-195919-f73127a) printed exit 0
for runs that had ended with status 3 (the status was read after a command substitution)
and could not start the bound test from the command line; both were repeated
(core-20261128-195949-e985048, core-20261128-201626-f6c0fa7).
Processor time: about one core-hour of runs (sum of the wall times of the manifests times
their cores) and four builds; at most six cores at a time. Card time: none.

## Entry 5, 2026-11-29 01:13 PST (09:13Z), core lead, batch 45: K judged, merged, released

- K HELD (card run core-20261129-060923-04b34f2, job 5818, judged by
  core-20261129-084920-c430b8c, `fig_card.png` looked at): K1 E_max 1.6e-14 and int_E 4.0e-16
  continued against straight on the card; K2 tag 17 removed at cycle 0; K3 both stops at cycle
  0 with their reasons; K4 55984 at 3074 and 288 of reason 5 before the stop at 3080 in ga1,
  none at 3074-3076 and a stop on the fields at 3078 in l2. Details: `JOURNAL.md`
  2026-11-29T08:50Z.
- Merged into `core/nrpic` at 37eeb029 (source identical to 87da91ef). Byte regression of the
  merged build 75 of 75 (core-20261129-085622-8097c58); this journal's small decks repeat byte
  for byte with the merged build (core-20261129-090851-ee88c9c); restart test ALL OK; MPI smoke
  test held. Release record `RELEASE-v0.10.md`; executables `scratch/core/exe/core_nrpic_v10/`.
- The run manifest of q0115 was closed on `core/nrpic`, not on this branch (the branch's copy
  of `tracks/core/runs/core-20261129-060923-04b34f2/manifest.json` still says submitted; the
  closed copy is on `core/nrpic`).
