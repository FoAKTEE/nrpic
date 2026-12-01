RELEASE core-v0.11 01202bb73d6adae7307055bd1636bf3ecd93f503 NOT RELEASED: CARD CHECK MISSING (q0136 not run); processor evidence and Track E's check complete

What is missing, exactly (2026-12-01 16:42Z, batch 48, session core-lead-48):

1. **The card check (decision 0060 item 1(a)).** Shared-queue entry q0136 (label
   `core-nt-card`, priority 2, added 13:47Z from `wt/core-s7`, list
   `tracks/core/analysis/noise_tensor/card.list` of branch `core/noise-tensor`, executable
   `scratch/core/exe/core_noise-tensor/athena_gpu`, 0.6 card-hours asked) is **waiting**: it
   was never dispatched (attempts 0, no job id). At 16:33Z and 16:41Z five jobs of the
   account were in Slurm (6005 to 6009, all pending on priority behind another user's job),
   so the dispatcher could submit nothing. Nothing was preempted; nothing needs a retry.
   K1 to K4 (prediction in `JOURNAL-noise-tensor.md` entry 3 on the branch) are not judged.
2. Because of 1, nothing of step (4) of the batch was done: no merge of
   `origin/core/noise-tensor` into `core/nrpic`, no build of the merged tree, no byte
   regression of a merged build, no final changelog section in `CHANGELOG.md`, no interface
   texts handed to the clerk as final, no `scratch/core/exe/core_nrpic_v11/`.

What exists and holds (no card needed):

| Condition of decision 0060 item 1 | State | Evidence |
|---|---|---|
| (a) card check, K1-K4 | **missing** | q0136 waiting (above) |
| (b) Track E's independent check, nothing blocking | **met for processors** | `tracks/E-stoch-inf/tensor/check/CHECK.md`, section "Blocking for release core-v0.11": "none (processor build, 32^3 and 64^3)"; committed on Track E's local branch at e857d228 (not yet on `origin/track/E-stoch-inf` at 16:40Z); it says the card build is not judged by it (q0136, and E's own q0137 = Slurm job 6006, pending) |
| (c) battery analysis rerun with the corrected criteria, registered | **done** | runs core-20261201-163809-2415c21 (corrected criteria as committed: T2 did not run, `KeyError`), core-20261201-164046-e13653b (with the one-line row fix `analysis/b48/t_runs_t2_rows.patch`; stored flags of record), comparisons core-20261201-164025-14300f5 and -164108-98fedf5; JOURNAL.md, predictions and outcomes B2, B2a, B3 |

Stored flags of record (run core-20261201-164046-e13653b, criteria corrected in 30590b48
after the battery ran, plus the row fix): T0b, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, L, B
held; **G not held** (e at most 3.84e-5 with the lapse up to 1.62, against 1e-5 as written).
The first wordings of T1, T2, T3, T5, T9 and T0b failed and stay failed on record
(`JOURNAL-noise-tensor.md` entries 2 and 5 on the branch; `JOURNAL.md` B2 to B3).

Facts for the session that releases (checked 16:42Z):
- `git diff 92f7180b HEAD -- athenak/src python problems scripts` on `core/nrpic` is empty,
  and `git diff 01202bb7 origin/core/noise-tensor -- athenak python problems scripts` is
  empty: the code of a merge equals the branch's source commit, whose byte regression
  against `.work/build_cpu_v10` is 75 of 75 identical (run core-20261201-134705-01202bb,
  branch journal entry 5). A trial `git merge-tree` of `core/nrpic` (3d525c7b) and
  `origin/core/noise-tensor` (701937c0) shows no path changed on both sides.
- The release still needs, in this order: q0136 run and judged (`t_card.py`, handoff of
  `JOURNAL-noise-tensor.md`); merge; build of the merged tree (processor and card); byte
  regression of the merged processor build against `.work/build_cpu_v10` (75 items,
  identical predicted); the branch's tests (`t_regress.py`, `t_runs.py --analyse-only` with
  the row fix) and the quick tests; this file made final in the form of RELEASE-v0.10.md;
  the changelog section from `interfaces/CHANGELOG-v0.11-draft.md` (with "not done": local
  coefficients of the tensor sector at noise level 2, several ranks, in-run tensor power
  per shell, options no run exercised: `noise_kick_tensor = false` and `<problem>
  slice_window = false` by core, the first exercised by Track E's check (3c)); interface
  texts `noise_tensor.md` and `rng.md` section 6.2 (dof 1 and 2 in use); executables in
  `scratch/core/exe/core_nrpic_v11/` with COMMIT, SHA256SUMS, READY.
- Wording for the interface text at the release (Track E's CHECK.md, request (ii), and message
  of 16:34Z): `noise_tensor.md` section 7 states the odd part of M_i as "at most 1.5e-8 of
  rms(At)/dx"; Track E shows it is an amplitude-independent rounding floor (same absolute rms
  at s = 1, 1/2, 1e-3; 5-6 times larger on 64^3 than on 32^3; 1e-15 to 2e-14 absolute on
  32^3; runs a2, a3, a4, a6, a7 of CHECK.md): state it as that floor, with E's run ids.
- What the candidate does not do, to be said wherever it is used (decision 0060 item 2): at
  noise level 2 the tensor sector runs with uniform coefficients; uniform mesh and one rank;
  no tensor power per shell during the run (read from dumps).
