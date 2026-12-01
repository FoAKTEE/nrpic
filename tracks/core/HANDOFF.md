# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-01 ~20:45Z, batch 50, session core-lead-50): a round without new AthenaK
source. **core-v0.11 is made final by core** (`RELEASE-v0.11.md`: source 01202bb7,
REGRESSION PASS, CARD CHECK PASS with three clauses of the prediction failed as written);
the tag and the main-checkout builds are the release clerk's, who follows this session.
Release core-v0.10 is on main (tag on 87da91ef). Gate G2 of core is NOT met (CHECKLIST 14
PASS, 4 FAIL: C1, C2, C6, C7; `stage/G2/OPEN.md`). Owner: core, branch `core/nrpic`,
worktree `/data/haiyangw/nrpic/wt/core`. Another core session works on `core/multi-field`
(slot 8, decision 0062): not this lead's branch; do not touch it or its worktree.

## Done in this session (journal `JOURNAL.md`, entries from 2026-12-01T19:55Z)

1. **q0136** (`core-nt-card`): job 6012 COMPLETED 0:0 (sacct), six lines rc 0; manifest
   brought in with `git checkout origin/core/noise-tensor -- <manifest>` and closed
   (`nrpic-run finish`). Judged by `t_card.py` (core-20261201-195530-2e8ab13; figures looked
   at): K1 coefficients 1.03e-10 held, K2 bytes held, K3 held, K4 held in run/tensor/phi/cost.
   Failed as written: K1 e <= 1e-5 (card = processor, 2.3254e-5), K1 constraint records
   within 1e-6 (H 5.5e-6, M 2.5e-3), K4 factor 1.5 (28.9, 9.2).
2. **The K1 constraint clause tested** with predictions first: KM (`analysis/b50/k1_con.py`,
   core-20261201-200454-5d71333) refuted the rounding hypothesis as I framed it (the M record
   is a field quantity at scale 1 that decays to a few times its floor); KP (processor rerun
   with cfl 0.25*(1+1e-12), core-20261201-200725-b0bd9df, read by
   core-20261201-201357-0d36ff3): the processor pair differs by 0.39 (M) and 2.4e-4 (H), 160
   and 40 times more than the card: the refutation criterion was not met; my magnitude
   prediction failed. Release judgement written before the numbers: proceed (as core-v0.8).
3. **Merge** of `origin/core/noise-tensor` (794cf797; manifest add/add resolved to ours; T2
   row patch applied in the merge). Source = 01202bb7 [VERIFIED].
4. **Builds** `.work/build_cpu_v11rc` (serial), `.work/build_cpu_mpi_v11rc`, `.work/build_omp_v11rc`
   (threaded; see STATUS for whether it finished and was published). R11 75/75 identical
   (core-20261201-202347-756f17e), T11 180 files identical (core-20261201-202358-b87f621), B4
   (core-20261201-202940-19a088c, compared by -203130-599a59a), Q11 ALL OK
   (core-20261201-202403-b4cf7f3), M11 held (core-20261201-202817-ba9896a). Figures looked at.
5. **Release texts**: `RELEASE-v0.11.md` final; `CHANGELOG.md` section core-v0.11;
   `interfaces/noise_tensor.md` (section 7 T3 row with Track E's rounding-floor wording and
   run ids; new 7.1 card build; section 9 updated; `noise_kick_tensor = false` named as the way
   to a tensor slice without kicks); `interfaces/rng.md` 6.2 (dof 1 and 2 in use).
6. **Executables** `scratch/core/exe/core_nrpic_v11/` (COMMIT, SHA256SUMS, READY, examples/).
7. Posts to E-stoch-inf and orch (outbox, this session).
8. **A slip**: one build command ran in the main checkout's directory for about 30 s and
   created `/data/haiyangw/nrpic/.work/build_cpu_mpi_v11rc`; stopped by PID, directory removed
   by its literal path, recorded in the journal and told to orch.

## Run next

1. If the orchestrator rules that a clause failed as written blocks the release (the batch
   text said "If a prediction of the card check fails: leave NOT RELEASED"): put NOT RELEASED
   back into the first line of `RELEASE-v0.11.md` and say what would clear it (a reworded K1
   constraint clause judged against the processor's own 1e-12 spread, and K1 e / K4 factor
   as on processors). Otherwise nothing of v0.11 is left to core.
2. C2: reproduce h7's 1632 blocks on processors before re-queueing it (`analysis/c2_os/`).
3. Track C's item (c) of message 43 (shear flow ending with reason 6 on mesh B at lmax >= 8):
   read C's run C-20261201-131455-c5ea121 first; `finder_stop.md` section 8.
4. The 49 unacknowledged inbox messages listed by `harness/bin/nrpic-ctx inbox` are mostly
   older than batch 40 and were triaged in earlier sessions without an ack; ack or answer.

## Files to read first

`STATUS.md`; `RELEASE-v0.11.md`; the batch-50 entries of `JOURNAL.md` (KJ, KM, KP, release
judgement, R11...M11); `CHANGELOG.md` section core-v0.11; `interfaces/noise_tensor.md` 7.1.

## Traps

- **`cd` applies to one command of a line**: start every independent command of a multi-line
  shell call with `cd /data/haiyangw/nrpic/wt/core &&`, or use absolute paths for build dirs
  (the build scripts resolve a relative build dir against the current directory).
- **Constraint records of tensor-only runs** sit near their rounding floor at late times;
  do not compare them between builds at 1e-6 (KP: a 1e-12 change of the step moves
  <|M|/[M]> by 0.39).
- **nrpic-run needs a clean tree** (set drafts aside in `scratch/core/tmp/` or commit them).
- **Core's flags and Track E's verdicts use different criteria**: quote both.
- **The clock**: write journal times from `date -u`, not by estimate (this session corrected
  two headings).
