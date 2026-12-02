HELD FOR RULING: CARD CHECK CLAUSE K3c FAILED AS WRITTEN (q0145, run core-20261202-042915-2bbc068, job 6045 COMPLETED; per-shell Q error card minus processor at t = 1.5217 at most 2.66e-4 (Q_1) and 6.84e-5 (Q_2) against the bound 1e-6, from |n| about 8 up; fields 4.3e-9 and 1.0e-9 of rms (held); K1c 7.7e-15, K1r 2.5e-14, K2 1.9e-6 relative, K4c held; readings core-20261202-053818-e501fe0, core-20261202-060615-d1f48d2; candidate core-v0.12 = branch core/multi-field 2bbc068b, source 1bf92df8, not merged)

Earlier first line (batch 52): NOT RELEASED: CARD CHECK MISSING (q0145 has not run; candidate core-v0.12 = branch core/multi-field 2bbc068b on top of core-v0.11)

# Candidate core-v0.12: branch core/multi-field (several scalar fields) on top of core-v0.11

Prepared by the lead of core on 2026-12-01 UTC (batch 52, session core-lead-52), as far as it
does not depend on the card. The release session that judges q0145 finishes it; this file
says what is done and what is left. Decision 0063 item 2 governs: a card check predicts card
against processor; statements about the scheme belong to the processor battery; a failed
clause puts "HELD FOR RULING" into the first line of this file and the session stops.

## The source

- Branch `core/multi-field` (written in slot 8 by another core session; journal
  `tracks/core/JOURNAL-multi-field.md` on that branch, entries 1 to 15; interface text
  `tracks/core/interfaces/multi_field.md`; changelog draft
  `tracks/core/interfaces/CHANGELOG-multi-field-draft.md`), head 2bbc068b, built on
  `core/noise-tensor` and holding tag core-v0.11 (01202bb7) [VERIFIED: `git merge-base
  --is-ancestor core-v0.11 origin/core/multi-field`].
- Trial merge (not on core/nrpic, not pushed): in a clone of this worktree under
  `scratch/core/tmp/trial_v012`, `git merge --no-ff` of origin/core/multi-field into
  core/nrpic c5a4b65b, no conflict, commit fdbcaf36 (tree 6e1581a7). `git diff mf HEAD --
  athenak/src python problems scripts docs` is empty: the merged source is the branch's
  source, `athenak/src` tree 6b877f9c on both, and the same tree at 1bf92df8, the commit of
  the branch's published executables (`scratch/core/exe/core_multi-field/COMMIT`) [VERIFIED].
- The real merge (when q0145 holds): `git merge --no-edit origin/core/multi-field` in
  `wt/core`; then `git diff fdbcaf36 HEAD -- athenak/src python problems scripts docs` must
  be empty (core/nrpic's source has not moved since c5a4b65b unless a later commit says so);
  if it is, the trial build below is the release candidate's processor build.

## What it adds, in one paragraph

n = 2 to 4 minimally coupled scalar fields with a common potential and their stochastic
sources of `<scalar_field> noise = mukhanov_sasaki` (one n x n mode matrix per shell, one
draw per wave vector and quantum mode; quantum mode alpha >= 2 on degree of freedom 1 +
alpha of stream 3, i.e. 3, 4, 5), the initial slice of `<problem> id = stochastic` for n
fields, the tensor sources beside them, and a lean dump (`dump_vars`) for one or several
fields. Option `<scalar_field> nfields` (absent = 1: the code path and the bytes of the
release) and the per-field options of the changelog draft. Uniform periodic mesh, one rank,
cards and processors; several fields on a refined mesh stop with a message (branch T17).
Not done (branch changelog draft): local coefficients at `noise_level = 2` and
`noise_mode_eq = mesh` for several fields, `noise_background_eq = evolved`, refined meshes,
several MPI ranks, a curved field-space metric, mesh outputs of fields 2..n, more than four
fields, a run of four rolling fields, an MPI build, Track E's M4 and M8 as E wrote them.

## Processor evidence (trial-merge tree, serial build `scratch/core/tmp/trial_v012/.work/build_cpu_v12rc`, JOBS=3, 21:10 to 21:15Z, sha256 36c641be...)

| Check | Run | Result |
|---|---|---|
| R12 byte regression against release `.work/build_cpu_v11/src/athena`, `regress_v04.py`, twelve set-ups, 2 cores | core-20261201-211748-585fb5d (figure core-20261201-213113-24168d5) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS (R12 held). Figure looked at: twelve bars, one colour |
| T12 scalar-field regression `noise_tensor/t_regress.py` (ten decks of core-v0.10, 12 cycles, four continued from a restart file) against `.work/build_cpu_v11`, 2 workers | core-20261201-212314-caf3ac2 | 180 files identical, none in another class: held (`flrw_dust_field` not run, as before). Figure looked at: fourteen bars, one colour |
| M12 the trial-merge build against the branch's published `athena_cpu` on the two-field card decks k1_ds32 and k2_dq32t (32^3, t = 4.5), `analysis/b52/mf_twobuild.py`, 4 cores | core-20261201-214152-3e77461 | 22 and 33 output files byte-identical, all four runs exit 0: held. Figure looked at |
| K3P processor counterpart of card case `k3_dq64` to t = 1.5 (branch processor build, same source tree) for the rewritten clause K3c | core-20261201-211817-9a99a7d, read by core-20261201-214042-386803f (`analysis/b52/k3p_read.py`) | exit 0; Q_I against the lockstep at t = 1.5 at most 8.5e-6 and 8.7e-6 for \|n\| <= 6 (prediction 2e-5: held), all shells up to 5.6e-3 at \|n\| = 16. Figure looked at |
| The branch's battery T1 to T17 on its own processor build of the same source | core-20261201-174305-7cadfe5, core-20261201-175558-5d06426, readings -175955-df49c9e, -180603-fbefb2a, and the runs of entries 11 to 15 | entry 8 of the branch journal: T1, T2, T3, T5, T7, T8, T10, T11 held; T4, T6, T9 held in part with the failed wordings and their discriminating runs on record; T12 three of four stops as predicted; T15, T16 held, T17 stops as written |
| Track E's independent check (own derivation of the linearised constraints, own decks, direct test of the noise correlation with a negative control) | `tracks/E-stoch-inf/future/mf_check/CHECK.md` on track/E-stoch-inf (14e7ed1d) | "blocking for a release: none" (section 3); decision 0063 item 4: no third reader needed |
| MPI smoke test | none | NOT DONE: no MPI build of the branch; several fields stop on several ranks by design |

## Card check (q0145, NOT RUN)

Queue entry q0145 (label `core-mf-card`, entered 2026-12-01T18:25Z by the branch session,
priority 2, list `tracks/core/analysis/multi_field/card.list` on core/multi-field, card
executable `scratch/core/exe/core_multi-field/athena_gpu`, 0.4 card-hours asked, about
1.5 GB on /data): `waiting`, attempts 0, at 21:07Z. Prediction K: entry 6 of
`JOURNAL-multi-field.md` (09:57 PST). Its clauses rewritten as card-against-processor
statements under 0063 item 2, with the earlier wording quoted: `tracks/core/JOURNAL.md`,
entry of 2026-12-01T21:16Z. In short: K1c (fields card against processor at 32^3) and K1r
(the T2 reader's numbers card against processor within 1e-6 absolute); K2 unchanged (already
card against processor); K3c (fields and per-shell Q error card against the processor run
K3P at t = 0 and 1.5); K4c (the 128^3 card run completes, finite, lean dump of 201 MB); K5c
only if a processor pair of `k5_dq64p/m` exists; the scheme statements of the earlier K3,
K4, K5 move to the processor battery and are open there (no processor run at 64^3 to
t = 4.5 or at 128^3).

To judge it: `harness/bin/nrpic-queue show q0145` gives the run id; `harness/bin/nrpic-run
finish <id>` (the manifest is on core/multi-field: bring it in with `git checkout
origin/core/multi-field -- tracks/core/runs/<id>/manifest.json` as for q0136); then
`tracks/core/analysis/multi_field/mf_card.py <out> --card scratch/core/<id> --cpu
scratch/core/core-20261201-174305-7cadfe5`, registered (it has never run on card output:
expect path fixes for the batch launcher's case directories), and a comparison of `k3_dq64`
against K3P (fields at the dumps of t = 0 and 1.5; Q per shell with `q_reading` of
mf_card.py on both directories). Figures `fig_k1_desitter`, `fig_k_card`, `fig_k5_odd`
looked at.

## Left for the release session (after the card check holds)

1. Real merge into core/nrpic and the source comparison with fdbcaf36 (above).
2. CHANGELOG.md section core-v0.12 from the branch's draft (seven option groups, no change
   without an option, formats with `nfields > 1`, what is not done).
3. Interface texts for the clerk: `tracks/core/interfaces/multi_field.md` (from the branch)
   and `tracks/core/interfaces/rng.md` section 6.2, a new row in the table of stream 3:
   "`mukhanov_sasaki` with `nfields > 1` | 3, 4, 5 | the amplitudes a_n^alpha of quantum
   modes alpha = 2, 3, 4 (`StochasticFieldDof(row)`: quantum mode 1 on dof 0, alpha >= 2 on
   1 + alpha; twin `python/nrpic/rng.py: stochastic_field_dof`; release core-v0.12); with
   `nfields` absent or 1 they are not drawn | 0", and the sentence after the table: dof 0 is
   quantum mode 1 of every field set, dof 1 and 2 stay the tensor polarisations, dof 3 to 5
   the further quantum modes, so the tensor and several-field draws never share a dof.
4. Executables in the NEW directory `scratch/core/exe/core_nrpic_v12/`: `athena_cpu` (this
   trial build if the source comparison holds, else a build of the merged tree),
   `athena_gpu` (copy of `scratch/core/exe/core_multi-field/athena_gpu`, the executable q0145
   runs), threaded and MPI builds, COMMIT, SHA256SUMS, READY with the examples
   (`problems/scalar/mf_*.athinput` and mode files).
5. The first line of this file: RELEASE core-v0.12 <source commit> with the verdicts, or
   HELD FOR RULING with the numbers.

Disk: R12 7.5 GB (superseded once judged), T12 1.7 GB, K3P 0.05 GB, trial clone 1.3 GB;
`DISK.md`.
