HELD FOR RULING: CARD CHECK CLAUSE K3c FAILED AS WRITTEN, AND THE DECIDING TEST OF DECISION 0067 ITEM 2 GIVES (b) (rounding run K3R core-20261202-061856-69947f5, step x (1 + 1e-12), judged by core-20261202-064220-2d87ae6: rule [1] fails, the two processor runs differ by less than one third of card minus processor at 27 of the 116 Q_1 shells and 16 of the 88 Q_2 shells over 1e-6 (smallest ratios 0.0017 and 0.0071, median ratios 0.98 and 1.15); rule [2] holds, per-mode shell difference card minus processor at most 2.45e-9 and 6.9e-10 of the rms over all shells against 1e-8; per-shell Q error card minus processor 2.66e-4 (Q_1) and 6.84e-5 (Q_2) at most, K3R minus processor 8.6e-4 and 8.6e-5; fields K3R minus processor 5.10e-9 and 1.12e-9 of rms, card minus processor 4.27e-9 and 1.00e-9; candidate core-v0.12 = branch core/multi-field 2bbc068b, source 1bf92df8, not merged)

Earlier first line (batch 55, 2026-12-02T06:12Z): HELD FOR RULING: CARD CHECK CLAUSE K3c FAILED AS WRITTEN (q0145, run core-20261202-042915-2bbc068, job 6045 COMPLETED; per-shell Q error card minus processor at t = 1.5217 at most 2.66e-4 (Q_1) and 6.84e-5 (Q_2) against the bound 1e-6, 116 and 88 of 214 shells over the bound, from |n| = 9.54 and 10.82 (|n| <= 6 agree to 6e-9; breakdown core-20261202-060947-86b5e38); fields 4.3e-9 and 1.0e-9 of rms (held); K1c 7.7e-15, K1r 2.5e-14, K2 1.9e-6 relative, K4c held; readings core-20261202-053818-e501fe0, core-20261202-060615-d1f48d2; candidate core-v0.12 = branch core/multi-field 2bbc068b, source 1bf92df8, not merged)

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

## The deciding test of decision 0067 item 2 (batch 57, 2026-12-02): outcome (b), the release stays held

Decision 0067 item 2 fixed, before the run, the test and the rule: one processor run of the
card case changed only at rounding, compared per shell with K3P2; (a) if [1] in every shell
where card and processor differ by more than 1e-6 the two processor runs differ by at least
one third of that difference, and [2] the card/processor difference per shell is below 1e-8 of
the rms of the field over all shells, the clause is recorded as failed as written, restated,
and the release proceeds; (b) otherwise the release stays held and "the difference is a defect
to be found before any card run with several fields is used". Quantities and reading of [2]
fixed in prediction K3R (`JOURNAL.md`, batch 57, 06:18Z) before the run.

| Item | Run | Number | Rule |
|---|---|---|---|
| K3R: K3P2's command with `time/cfl_number=0.25000000000025` (branch processor build, 1 core, 1353 s) | core-20261202-061856-69947f5 | exit 0; second dump at t = 1.5217089415841 (card and K3P2 1.5217089415826) | - |
| Fields at t = 1.5217, std(X - K3P2)/std(K3P2), phi_1 and phi_2 | core-20261202-064220-2d87ae6 | card 4.27e-9, 1.00e-9; K3R 5.10e-9, 1.12e-9; card - K3R 5.11e-9, 1.12e-9 | - |
| [1] dR = \|e_K3R - e_K3P2\| >= dC/3 at every shell with dC = \|e_card - e_K3P2\| > 1e-6 | same | Q_1: fails at 27 of 116 shells (\|n\| 10.4 to 15.8; smallest ratio 0.0017, median 0.98); Q_2: fails at 16 of 88 (smallest 0.0071, median 1.15) | **fails** |
| [2] D_s = shell rms (per mode) of Q_card - Q_K3P2 over the rms (per mode) of Q_K3P2 over all 214 shells, below 1e-8 at every shell | same | at most 2.45e-9 (Q_1) and 6.9e-10 (Q_2); the pair's own D_s at most 3.0e-9 and 8.3e-10 | holds |
| Per-shell Q error differences at the top shells | same | card - K3P2 at most 2.66e-4, 6.84e-5; K3R - K3P2 8.6e-4, 8.6e-5; card - K3R 5.9e-4, 1.0e-4 | - |
| Not part of the rule: the three differences over the over-bound shells | core-20261202-064338-5c239fd | medians 1.55e-5, 1.47e-5, 1.61e-5 (Q_1) and 7.1e-6, 7.5e-6, 6.4e-6 (Q_2); KS test log dC against log dR p = 0.46, 0.50 | - |

Outcome by the rule as written: **(b)**. Clause K3c is not restated; the release stays HELD
FOR RULING; nothing of "After the ruling" below was done (no merge of `core/multi-field`, no
`scratch/core/exe/core_nrpic_v12/`, no changelog section, no interface texts). Figures
`fig_k3r.png` (the three differences against \|n\|, the ratio, D_s) and `fig_k3r_stats.png`
looked at. My point prediction (a) failed (`JOURNAL.md`, outcome K3R).

What the numbers show beyond the rule [JUDGEMENT; for the next ruling, not a reason to
proceed]: the processor build's own response to a 1e-12 change of its step is as large as
the card/processor difference, in the fields, per mode and per shell, and the per-shell
differences of the three pairs have one distribution (KS p about 0.5); rule [1] compares, shell
by shell, two random quantities of equal size and fails where one of them happens to be small
(0.17 to 0.23 of the shells). A rule that would separate a card defect from rounding with
these data compares distributions (for example the median of dC over the processor pair's, or
a KS test), or takes several processor rounding realisations and asks dC to lie inside their
spread shell by shell. That choice is the orchestrator's.

## Card check (q0145): judged in batch 55, clause K3c failed as written: HELD FOR RULING

Run core-20261202-042915-2bbc068 (queue entry q0145, Slurm job 6045, COMPLETED with exit
0:0 in 1 min 12 s, 2026-12-02 05:21:38Z to 05:22:50Z; six cases, rc = 0 each; closed with
`nrpic-run finish`, its registration brought in from core/multi-field f6f5ac11). Read by
`analysis/b55/mf_card_judge.py` (the branch's `mf_card.py` run unchanged inside it; no path fix
was needed): core-20261202-053818-e501fe0 (first reading; K3c compared t = 1.5217 on the card
with t = 1.5 of K3P, two different times, not judged) and core-20261202-060615-d1f48d2 (second
reading against K3P2, core-20261202-054234-383dbc3, the processor run whose second dump falls
at the card's cycle); per-shell breakdown core-20261202-060947-86b5e38. Rules of judgement:
prediction KC (`JOURNAL.md`, batch 55, 05:37Z), before any number was read. Figures
`fig_kc.png` (both readings), `fig_k1_desitter.png`, `fig_k_card.png`, `fig_k5_odd.png`,
`fig_k3c_shells.png` looked at.

| Clause (rewritten 21:16Z, batch 52) | Bound | Card against processor | Verdict |
|---|---|---|---|
| K1c fields phi_1, phi_2 at the last dump, k1_ds32 against a/ds of 7cadfe5 | 1e-6 of rms (expected 1e-9) | 6.7e-15, 7.7e-15; at most 3.2e-14 over ten dumps | held |
| K1r T2 reader: e_lat max per field, lockstep max | 1e-6 absolute | 2.3e-14, 2.5e-14 (e_lat 2.6645799e-5, 2.9469823e-5 on both), 3.8e-15 (lockstep 1.11494e-4 on both) | held |
| K2 Q error per dump (dumps 2 to 10), k2_dq32t against e/tboth | 20 per cent | at most 1.9e-6 relative; t = 0: 4.4911e-9 and 2.13359e-8 on both | held |
| K2 fields phi_I at every dump | 1e-8 of rms | at most 4.4e-9 (phi_1, t = 4.5), growing linearly in t | held |
| K2 mode matrices of `.modes` at every dump | 1e-12 relative | at most 1.9e-14 | held |
| K3c fields at t = 0 and t = 1.5217, k3_dq64 against K3P2 | 1e-6 of rms (expected 1e-8) | 0.0, 0.0; 4.27e-9, 1.00e-9 | held |
| **K3c per-shell Q error at t = 1.5217** | **1e-6 absolute at every shell (expected 1e-9)** | **at most 2.66e-4 (Q_1, \|n\| = 16) and 6.84e-5 (Q_2); 116 and 88 of 214 shells over 1e-6, from \|n\| = 9.54 and 10.82; at most 5.7e-9 for \|n\| <= 6 and 4.1e-7 for \|n\| <= 8; up to 0.29 and 0.30 of the processor's own per-shell error at some shell; rms over all modes equal to 2e-5 relative** | **failed as written** |
| K4c k4_dq128: completes, every dump and record finite, lean dump size | 12 x 128^3 x 8 bytes + header | rc 0, ends at t = 4.5; four dumps of 12 variables, finite; `.modes` finite; 23 rows each of `.sf.hst`, `.sf.con.hst`, finite; 201,326,936 bytes = 201,326,592 + 344 | held |
| K5c | only with a processor pair at 64^3 | none exists | not judged |

Recorded, not judged (scheme statements of the earlier wording, branch reader at t = 4.5):
K3 |n| <= 6 at 64^3 7.3e-6, 7.8e-6 (earlier bound 2e-5); K4 at 128^3 1.4e-6, 6.9e-7, median
ratio 64^3/128^3 1.86 and 2.74 (earlier range 1 to 64); K5 odd parts at 64^3 on the card up
to 8.6e-7 (H) and 2.5e-6 (M), ratio 32^3 (processor) over 64^3 (card) at t = 2.4 to 3.1 53.9
and 54.1 (earlier: at least 10).

What would decide the ruling [JUDGEMENT, not run]: a processor run of K3P2 that differs from
it only at rounding (as run KP did for v0.11): if two processor runs differ at the top shells
by as much as card and processor, the clause asked for more than rounding allows and the
failure says nothing about the card build; if they agree to 1e-9, the card build differs at
the top shells beyond rounding. About 23 min on one core.

## Card check (q0145): state of batch 52, before it ran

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

## After the ruling (batch 55 state; nothing below was done, by decision 0063 item 2)

If the ruling lets the release go on, these are ready and need no new run:
- Processor evidence of the release candidate's builds of the trial-merge tree (source = the
  branch's 1bf92df8, athenak/src tree 6b877f9c), all held: R12, T12, M12 (batch 52); **B12**
  core-20261202-055249-2989dd2 (T15 and T16 rerun with the serial build: 88 of 88 files
  identical with the branch's runs); **Q12** core-20261202-055253-56c8da8 (`restart_test.py`
  against core-v0.11: ALL OK); **MP12** core-20261202-055328-8f4cd8d (MPI build, one rank =
  serial byte for byte, two ranks = one rank).
- Builds in `scratch/core/tmp/trial_v012/.work/`: `build_cpu_v12rc` (serial, sha256
  36c641be...), `build_cpu_mpi_v12rc` (3b9b6f92...), `build_omp_v12rc` (threaded, 846d1e4b...,
  run in no test).
- Drafts (not in force): `tracks/core/analysis/b55/drafts/` (`changelog_v012.md`, `READY_v12`,
  `RELEASE-v0.12.draft.md` with placeholders for the card table, `rng.md.v012` with the
  section 6.2 row for dof 3, 4, 5).
- The steps below, unchanged.

## Left for the release session (after the card check holds; state of batch 52)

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
