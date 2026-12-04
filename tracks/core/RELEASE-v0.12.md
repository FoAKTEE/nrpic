RELEASE core-v0.12 1bf92df8f98b6f5c1e630c6ba472a00db36d69c9 REGRESSION PASS, CARD CHECK PASS (clause K3c failed as written and failed under the first rule of decision 0067; restated on 2026-12-02 by decision 0068 item 3 as criteria (i) to (iv), which hold for both fields)

Card check of the card executable of this source: PASS, run core-20261202-042915-2bbc068
(shared-queue entry q0145, label core-mf-card, Slurm job 6045, COMPLETED 2026-12-02 05:22Z, six
cases in 1 min 12 s, about 0.02 card-hours), judged by the registered readings
core-20261202-053818-e501fe0 (K1c, K1r, K2, K4c) and core-20261202-060615-d1f48d2 (K3c against
the processor run K3P2, core-20261202-054234-383dbc3). K1c, K1r, K2, K4c and the field part of
K3c held. **Clause K3c (per-shell Q error, card against processor at t = 1.5217, bound 1e-6
absolute at every shell) failed as written**: 2.66e-4 (Q_1) and 6.84e-5 (Q_2), 116 and 88 of
214 shells over the bound. It **failed also under the first rule of decision 0067 item 2**
(rounding run K3R core-20261202-061856-69947f5, step x (1 + 1e-12), judged by
core-20261202-064220-2d87ae6: the processor pair below one third of card minus processor at 27
of 116 and 16 of 88 shells), a rule that decision 0068 item 2 found ill-posed. **Restated,
dated 2026-12-02, by decision 0068 item 3** against two processor rounding realisations, K3R
and K3R2 (core-20261202-064958-2a716ac, step x (1 - 1e-12)), and judged by core-20261202-071225-1ac5d04
(`analysis/b58/k3r2_judge.py`, figure `fig_k3r2.png` looked at): (i) median |dC| over median |dR'| 0.70 (Q_1) and 0.74 (Q_2), at most 3 allowed; (ii) max |dC| 2.66e-4 and 6.84e-5 against 3 x 2.11e-3 and 3 x 1.19e-4; (iii) card minus processor per mode at most 4.6e-9 and 1.1e-9 of the rms over all shells (shell rms 2.45e-9 and 6.9e-10), below 1e-8; (iv) at |n| <= 6 at most 5.7e-9 and 4.1e-9, below 1e-7. All four hold for both fields. The earlier wordings
of K3c are kept below (section "Clause K3c: its three wordings"). Track E's independent check of
the processor build names nothing blocking (`tracks/E-stoch-inf/future/mf_check/CHECK.md`,
section 3); decision 0063 item 4: no third reader needed.

# Release core-v0.12: branch core/multi-field (several scalar fields) on top of core-v0.11

Prepared by the lead of core in batch 52 (session core-lead-52) up to the card, held in
batches 55 and 57, made final in batch 58 (session core-lead-58), 2026-12-02 UTC, after decision
0068. The commit of the first line is the source commit (last change of `athenak/` on the
branch; the branch's published executables `scratch/core/exe/core_multi-field/` were built from
it). Options, what changes without an option (nothing), what is not done:
`tracks/core/CHANGELOG.md`, section core-v0.12. Interface texts (to be copied to
`coord/INTERFACES/` by the clerk): `tracks/core/interfaces/multi_field.md` (new; section 2 with
Track E's sentence that every new key must be in the deck on a fresh start),
`tracks/core/interfaces/rng.md` (section 6.2 changed: dof 3, 4, 5 of stream 3 are in use with
`nfields > 1`) and `tracks/core/interfaces/noise_tensor.md` (section 5: the sign of eps2 in the
`.tmodes` header, a sentence for readers; nothing in the code changed). Predictions and
outcomes: `tracks/core/JOURNAL-multi-field.md` (branch: derivation, entries 1 to 15; prediction
K in entry 6) and `tracks/core/JOURNAL.md` (batch 52: clause rewrite, trial merge, R12, T12,
K3P, M12; batch 55: KC, K3P2, B12, Q12, MP12; batch 57: K3R, KD, KEEP_RST; batch 58: K3R2, the
merge, R12m, KRm, Q12m, B12m).

## The source

- Branch `core/multi-field` (written in slot 8 by another core session), head 2bbc068b, built
  on `core/noise-tensor` and holding tag core-v0.11 (01202bb7) [VERIFIED: `git merge-base
  --is-ancestor core-v0.11 origin/core/multi-field`, batch 52]. On origin it has since gained
  one commit, f6f5ac11, the dispatcher's registration of q0145 (a manifest only).
- Merged into `core/nrpic` at b1947f42eb1ad543080f6e70877b843933798325 (`git merge --no-edit
  origin/core/multi-field`, i.e. f6f5ac11). One conflict, add/add on
  `tracks/core/runs/core-20261202-042915-2bbc068/manifest.json` (q0145's registration on both
  sides), resolved to core/nrpic's version, the finished manifest. `git diff 1bf92df8 b1947f42
  -- athenak python docs` is empty; `-- problems` holds the seven example decks and mode files
  the branch added after its source commit (three and four fields, `mf_desitter3`,
  `mf_desitter4`, `mf_triple_quadratic`, one line of `mf_double_quadratic.athinput`); `--
  scripts` holds only `scripts/submit_chain.sh` and `scripts/tests/test_keep_rst.py`
  [VERIFIED]: **from this release on `scripts/submit_chain.sh` carries the retention of restart
  files `KEEP_RST` and `KEEP_RST_LIST`** (decision 0067 item 3(a), accepted by decision 0068
  item 4; commit 3b8c07ce, usage text at the top of the script 1d8d8e41; core's own work on
  `core/nrpic`, not the branch's). The trees of `athenak/` (f526b49f; `athenak/src` 6b877f9c),
  `python/`, `problems/` and `docs/` at the merge equal those of the trial merge fdbcaf36 of batch
  52, from which the processor builds below were compiled [VERIFIED by `git rev-parse
  <commit>:<path>` on both]; so they are builds of the merged tree.

## What it adds, in one paragraph

n = 2 to 4 minimally coupled scalar fields with a common potential, evolved with Z4c and
sourcing it, and their stochastic sources of `<scalar_field> noise = mukhanov_sasaki` (one
n x n mode matrix per shell in lockstep with the fields, one draw per wave vector and quantum
mode; quantum mode alpha >= 2 on degree of freedom 1 + alpha of stream 3, i.e. 3, 4, 5), the
initial slice of `<problem> id = stochastic` for n fields, the tensor sources beside them, and
a lean dump (`dump_vars`) for one or several fields. Option `<scalar_field> nfields` (absent =
1: the code path and the bytes of core-v0.11) and the per-field options of the changelog; a
new key must be in the deck on a fresh start (the command line refuses an unknown name there).
Uniform periodic mesh, one rank, cards and processors; several fields on a refined mesh or on
several ranks stop with a message. Beside it, in the run scripts: `KEEP_RST` (above).

What it does not do (say so wherever it is used): local coefficients (`noise_level = 2`,
`noise_mode_eq = mesh`) and `noise_background_eq = evolved` for several fields (stop); refined
meshes; several MPI ranks; a curved field-space metric; more than four fields; four rolling
fields (three are tested); mesh outputs of fields 2..n.

## Processor evidence

| Check | Run | Result |
|---|---|---|
| R12m byte regression of the serial build (`scratch/core/tmp/trial_v012/.work/build_cpu_v12rc`, sha256 36c641be..., the release's `athena_cpu`) against release `.work/build_cpu_v11/src/athena`, `regress_v04.py`, twelve set-ups, 3 cores, registered from core/nrpic after the merge (dd86d311 = b1947f42 plus a journal entry) | core-20261202-071342-dd86d31 | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: **REGRESSION PASS**. Figure core-20261202-072316-0b25ee0 looked at: twelve bars, all identical |
| R12 the same, registered from core/nrpic before the merge (batch 52), 2 cores | core-20261201-211748-585fb5d (figure core-20261201-213113-24168d5) | 75 of 75 items identical: held |
| KRm chain tests on the merged tree's `scripts/submit_chain.sh`: `scripts/tests/test_keep_rst.py --base 7a8da8c8a` and `scripts/tests/test_submit_chain.py` | core-20261202-071345-8b0dc5e | TEST PASS, 29 of 29 checks (A0: the script without the option behaves as the script of 7a8da8c8 in statuses, jobs, files, config.sh, events.log and --status) and TEST PASS, 70 of 70 expectations of the existing chain test: held (as KR, core-20261202-064455-e9bd4bf, before the usage text). Figures `fig_keep_rst.png`, `fig_submit_chain.png` looked at |
| T12 scalar-field regression `noise_tensor/t_regress.py` (ten decks of core-v0.10, 12 cycles, four continued from a restart file) against `.work/build_cpu_v11` | core-20261201-212314-caf3ac2 | 180 files identical, none in another class: held (`flrw_dust_field` not run, as before). Figure looked at |
| M12 the same build against the branch's published `athena_cpu` on the two-field card decks k1_ds32 and k2_dq32t | core-20261201-214152-3e77461 | 22 and 33 output files byte-identical: held. Figure looked at |
| B12m the branch's tests T15 (three mixed and four free fields in de Sitter space) and T16 (three rolling fields, scales +1 and -1) with the same build against the branch's runs of record (`mf_rerun_cmp.py`), after the merge | core-20261202-071426-e32085a | 88 of 88 files identical (22 in each of n/ds3, n/ds4, q3/m, q3/p): held. Figure looked at |
| B12 the same before the merge | core-20261202-055249-2989dd2 | 88 of 88 files identical: held. Figure looked at |
| Q12m `restart_test.py` with the same build against release core-v0.11, after the merge | core-20261202-071418-820af7d | ALL OK: held. Figure looked at |
| Q12 the same before the merge | core-20261202-055253-56c8da8 | ALL OK: held. Figure looked at |
| MP12 MPI build of the same tree (`.work/build_cpu_mpi_v12rc`, 3b9b6f92...), `mpi_smoke_v08.py` | core-20261202-055328-8f4cd8d | one rank writes the 17 files of the serial build byte for byte; two ranks equal one rank (0.0): held. Several fields on ranks stop by design, not exercised |
| K3P, K3P2 processor counterparts of card case k3_dq64 (branch processor build, same source tree) | core-20261201-211817-9a99a7d (to t = 1.5), core-20261202-054234-383dbc3 (to t = 1.55) | K3P: Q_I against the lockstep at t = 1.5 at most 8.5e-6 and 8.7e-6 for \|n\| <= 6 (held). K3P2: the reference of clause K3c |
| K3R, K3R2 the processor's rounding realisations of K3P2 (step x (1 +- 1e-12)) | core-20261202-061856-69947f5, core-20261202-064958-2a716ac | below, section "Clause K3c" |
| The branch's battery T1 to T17 on its own processor build of the same source | core-20261201-174305-7cadfe5, core-20261201-175558-5d06426, readings -175955-df49c9e, -180603-fbefb2a, and the runs of entries 11 to 15 | entry 8 of the branch journal: T1, T2, T3, T5, T7, T8, T10, T11 held; T4, T6, T9 held in part with the failed wordings and their discriminating runs on record; T12 three of four stops as predicted; T15, T16 held, T17 stops as written |
| Track E's independent check | `tracks/E-stoch-inf/future/mf_check/CHECK.md` on track/E-stoch-inf | "blocking for a release: none" (section 3); what Track E will test further: its `SPEC_MULTIFIELD.md` section 8 (amendments A1 to A7, tests M9 to M12) |

## Executables

Published 2026-12-02 by the lead of core in a new directory,
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/` (COMMIT, SHA256SUMS, READY,
`examples/`): `athena_cpu` (serial; the build of R12, R12m, T12, M12, B12, B12m, Q12, Q12m,
sha256 36c641be...), `athena_cpu_mpi` (Open MPI; the build of MP12, 3b9b6f92...),
`athena_cpu_omp` (threaded, 846d1e4b..., run in no test, not a byte reference) and
`athena_gpu` (one A100; copy of `scratch/core/exe/core_multi-field/athena_gpu`, b48b7e82..., the
executable q0145 ran), all of the source tree 1bf92df8 (athenak/src tree 6b877f9c). The
branch's directory `scratch/core/exe/core_multi-field/` stays. The release builds
`.work/build_{cpu,gpu}_v12` in the main checkout are the clerk's.

## Card check (q0145)

Run core-20261202-042915-2bbc068 (queue entry q0145, Slurm job 6045, COMPLETED with exit 0:0 in
1 min 12 s, 2026-12-02 05:21:38Z to 05:22:50Z; six cases, rc = 0 each). Read by
`analysis/b55/mf_card_judge.py` (the branch's `mf_card.py` run unchanged inside it):
core-20261202-053818-e501fe0 and core-20261202-060615-d1f48d2 (against K3P2, the processor run
whose second dump falls at the card's cycle); per-shell breakdown
core-20261202-060947-86b5e38. Rules of judgement: prediction KC (`JOURNAL.md`, batch 55,
05:37Z), before any number was read. Figures `fig_kc.png`, `fig_k1_desitter.png`,
`fig_k_card.png`, `fig_k5_odd.png`, `fig_k3c_shells.png` looked at.

| Clause (rewritten 21:16Z, batch 52) | Bound | Card against processor | Verdict |
|---|---|---|---|
| K1c fields phi_1, phi_2 at the last dump, k1_ds32 against a/ds of 7cadfe5 | 1e-6 of rms (expected 1e-9) | 6.7e-15, 7.7e-15; at most 3.2e-14 over ten dumps | held |
| K1r T2 reader: e_lat max per field, lockstep max | 1e-6 absolute | 2.3e-14, 2.5e-14 (e_lat 2.6645799e-5, 2.9469823e-5 on both), 3.8e-15 (lockstep 1.11494e-4 on both) | held |
| K2 Q error per dump (dumps 2 to 10), k2_dq32t against e/tboth | 20 per cent | at most 1.9e-6 relative; t = 0: 4.4911e-9 and 2.13359e-8 on both | held |
| K2 fields phi_I at every dump | 1e-8 of rms | at most 4.4e-9 (phi_1, t = 4.5), growing linearly in t | held |
| K2 mode matrices of `.modes` at every dump | 1e-12 relative | at most 1.9e-14 | held |
| K3c fields at t = 0 and t = 1.5217, k3_dq64 against K3P2 | 1e-6 of rms (expected 1e-8) | 0.0, 0.0; 4.27e-9, 1.00e-9 | held |
| **K3c per-shell Q error at t = 1.5217** | **1e-6 absolute at every shell (expected 1e-9)** | **at most 2.66e-4 (Q_1, \|n\| = 16) and 6.84e-5 (Q_2); 116 and 88 of 214 shells over 1e-6, from \|n\| = 9.54 and 10.82; at most 5.7e-9 for \|n\| <= 6 and 4.1e-7 for \|n\| <= 8; up to 0.29 and 0.30 of the processor's own per-shell error at some shell; rms over all modes equal to 2e-5 relative** | **failed as written** (restated below) |
| K4c k4_dq128: completes, every dump and record finite, lean dump size | 12 x 128^3 x 8 bytes + header | rc 0, ends at t = 4.5; four dumps of 12 variables, finite; `.modes` finite; 23 rows each of `.sf.hst`, `.sf.con.hst`, finite; 201,326,936 bytes = 201,326,592 + 344 | held |
| K5c | only with a processor pair at 64^3 | none exists | not judged |

## Clause K3c: its three wordings

1. **As written** (batch 52, 21:16Z, before q0145 ran): per-shell Q error at t = 1.5217, card
   against processor, at most 1e-6 absolute at every shell (expected 1e-9). **Failed**: 2.66e-4
   (Q_1, \|n\| = 16) and 6.84e-5 (Q_2); 116 and 88 of 214 shells over the bound, from \|n\| =
   9.54 and 10.82; at most 5.7e-9 for \|n\| <= 6.
2. **The first rule of decision 0067 item 2** (fixed before K3R ran): (a) if [1] in every shell
   with card minus processor over 1e-6 the two processor runs differ by at least a third of it,
   and [2] the shell rms of card minus processor per mode is below 1e-8 of the rms over all
   shells. **Failed** ([1] at 27 of 116 and 16 of 88 shells, smallest ratios 0.0017 and 0.0071,
   medians 0.98 and 1.15; [2] held, 2.45e-9 and 6.9e-10). Decision 0068 item 2: this rule
   compared two random differences of the same size shell by shell and was ill-posed; the fault
   is the orchestrator's.
3. **Restated, 2026-12-02, decision 0068 item 3** (fixed before K3R2 ran; prediction K3R2,
   `JOURNAL.md`, batch 58, 06:49Z): with dC the card's per-shell difference from K3P2, dR that
   of K3R and dR' that of K3R2, for each field over the 214 shells: (i) median \|dC\| <= 3 median
   \|dR'\|; (ii) max \|dC\| <= 3 max(max \|dR\|, max \|dR'\|); (iii) card minus processor per mode
   below 1e-8 of the rms over all shells; (iv) max \|dC\| below 1e-7 in the shells \|n\| <= 6.

Outcome of the restated clause (run K3R2 core-20261202-064958-2a716ac: K3P2's command with `time/cfl_number=0.24999999999975`, branch processor build, one core, 1325 s, exit 0, second dump at t = 1.5217089415810, the same cycle as the card's 1.5217089415826; judged by core-20261202-071225-1ac5d04, `analysis/b58/k3r2_judge.py`, all 214 shells):

| Criterion | Q_1 | Q_2 | Verdict |
|---|---|---|---|
| (i) median \|dC\| <= 3 median \|dR'\| | 1.39e-6 against 3 x 1.98e-6 | 5.39e-7 against 3 x 7.29e-7 | holds, holds |
| (ii) max \|dC\| <= 3 max(max \|dR\|, max \|dR'\|) | 2.66e-4 against 3 x 2.11e-3 (max \|dR\| 8.58e-4) | 6.84e-5 against 3 x 1.19e-4 (max \|dR\| 8.62e-5) | holds, holds |
| (iii) per mode below 1e-8 of the rms over all shells (shell rms D_s / largest single mode) | 2.45e-9 / 4.62e-9 | 6.9e-10 / 1.13e-9 | holds, holds |
| (iv) max \|dC\| at \|n\| <= 6 (31 shells) below 1e-7 | 5.66e-9 | 4.13e-9 | holds, holds |

The prediction (K3R2, `JOURNAL.md` batch 58, 06:49Z) held, with one point number failed (max \|dR'\| of Q_1 2.11e-3 against my range up to 2e-3). Figure `fig_k3r2.png` looked at: the three per-shell differences form one cloud against \|n\| for both fields; the cumulative distributions of card, K3R and K3R2 lie on one another; D_s of card minus processor near 1e-9 (Q_1) and 3e-10 (Q_2) at every shell. Reading [JUDGEMENT]: at the top shells the card build differs from the processor build by what the processor build differs from itself when its step changes by one part in 1e12 either way; the clause as first written asked for more than rounding allows at those shells after 62 steps.

## Not done in this release

Local coefficients and the evolved background for several fields; refined meshes; several
ranks (stop; not exercised on the MPI build); a curved field-space metric; more than four
fields; four rolling fields; mesh outputs of fields 2..n; Track E's decks M4 and M8 as E wrote
them; the scheme bounds of the card prediction's earlier wording at 64^3 to t = 4.5 and at
128^3 without a processor run (recorded, not judged: K3 \|n\| <= 6 at 64^3 7.3e-6, 7.8e-6; K4 at
128^3 1.4e-6, 6.9e-7; K5 odd parts at 64^3 up to 8.6e-7 and 2.5e-6). The second-order
agreement Track E measured between the one-field path and the two-field path with the
spectator off (At_ij and late Pi, `CHECK.md` 2b) is not explained: neither path interpolates
the kick in time (source read, answer to E in core's outbox, batch 58); no run names its
cause. CHANGELOG, section core-v0.12.

## For the release clerk

Merge `core/nrpic` into main; tag `core-v0.12` on the source commit of the first line
(1bf92df8), or on the merge on main after comparing the source trees (`git diff 1bf92df8
<merge> -- athenak python docs` empty; `-- problems` only the branch's seven later example
files; `-- scripts` only `submit_chain.sh` and `tests/test_keep_rst.py`, the retention option); build `.work/build_gpu_v12` and
`.work/build_cpu_v12` from that source. Copy to `coord/INTERFACES/`: new
`tracks/core/interfaces/multi_field.md`; replace `rng.md` by `tracks/core/interfaces/rng.md`
(section 6.2: dof 3, 4, 5 of stream 3 are the quantum modes 2 to 4 of `nfields > 1`); replace
`noise_tensor.md` by `tracks/core/interfaces/noise_tensor.md` (section 5: the sign of eps2 in
the `.tmodes` header). CLAUDE.md row: several scalar fields with their stochastic sources
(`<scalar_field> nfields` = 2 to 4 and the per-field options, `v_int`,
`noise_mode_scale_<alpha>`, `<problem> phi0_<I>, pi0_<I>, amp_<I>, omega_<I>`; new keys in the
deck on a fresh start), the lean dump `dump_vars` for one or several fields; nothing changes
without an option; uniform mesh, one rank, no local coefficients or evolved background for
several fields, at most four fields; `scripts/submit_chain.sh` gains `KEEP_RST` and
`KEEP_RST_LIST` (retention of restart files of chains, absent = every file kept);
executables `scratch/core/exe/core_nrpic_v12/`. `harness/RULES.md`: the line on `KEEP_RST` where
chains are described (decision 0068 item 4; the text proposed in core's outbox
20261202T064606Z). Compare a release build with core's `athena_cpu` by `regress_v04.py` as for
v0.11 (V11).

## Release builds against core's published executables (batch 60, 2026-12-02; decision 0070 item 1)

The clerk built `.work/build_cpu_v12` and `.work/build_gpu_v12` (processors 2026-12-01 23:32
PST) from main after the merge e63c81f8 of this release. The processor build is compared with
the published `core_nrpic_v12/athena_cpu`; the two files differ as files (other build
directory and time), which says nothing about their outputs.

| Test | Run | Outcome |
|---|---|---|
| `.work/build_cpu_v12/src/athena` (sha256 c5445df4) against `scratch/core/exe/core_nrpic_v12/athena_cpu` (36c641be), `regress_v04.py`, twelve set-ups, 2 cores | core-20261202-091951-b9ae5d5 (figure core-20261202-093227-c08dcb0) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS (V12 held, prediction of 2026-12-02T09:20Z in `JOURNAL.md`). Figure looked at: twelve bars, one colour. The run directory holds 8.0 GB of outputs of both executables (superseded now; `DISK.md`) |

The card build `.work/build_gpu_v12` is not compared here (card runs with deposition are not
byte-reproducible from run to run); it is the build of the release's source, as the clerk
states.

## History

The first line of this file had three earlier versions; each is quoted here so that
the first line above is the only one in force.

- Batch 52 (2026-12-01), earlier first line: "NOT RELEASED: CARD CHECK MISSING (q0145 has not
  run; candidate core-v0.12 = branch core/multi-field 2bbc068b on top of core-v0.11)".
- Batch 55 (2026-12-02T06:12Z), earlier first line: "HELD FOR RULING: CARD CHECK CLAUSE K3c FAILED AS WRITTEN (q0145, run core-20261202-042915-2bbc068, job 6045 COMPLETED; per-shell Q error card minus processor at t = 1.5217 at most 2.66e-4 (Q_1) and 6.84e-5 (Q_2) against the bound 1e-6, 116 and 88 of 214 shells over the bound, from |n| = 9.54 and 10.82 (|n| <= 6 agree to 6e-9; breakdown core-20261202-060947-86b5e38); fields 4.3e-9 and 1.0e-9 of rms (held); K1c 7.7e-15, K1r 2.5e-14, K2 1.9e-6 relative, K4c held; readings core-20261202-053818-e501fe0, core-20261202-060615-d1f48d2; candidate core-v0.12 = branch core/multi-field 2bbc068b, source 1bf92df8, not merged)"
- Batch 57 (2026-12-02, 06:43Z), earlier first line: "HELD FOR RULING: CARD CHECK CLAUSE K3c FAILED AS WRITTEN, AND THE DECIDING TEST OF DECISION 0067 ITEM 2 GIVES (b) (rounding run K3R core-20261202-061856-69947f5, step x (1 + 1e-12), judged by core-20261202-064220-2d87ae6: rule [1] fails, the two processor runs differ by less than one third of card minus processor at 27 of the 116 Q_1 shells and 16 of the 88 Q_2 shells over 1e-6 (smallest ratios 0.0017 and 0.0071, median ratios 0.98 and 1.15); rule [2] holds, per-mode shell difference card minus processor at most 2.45e-9 and 6.9e-10 of the rms over all shells against 1e-8; per-shell Q error card minus processor 2.66e-4 (Q_1) and 6.84e-5 (Q_2) at most, K3R minus processor 8.6e-4 and 8.6e-5; fields K3R minus processor 5.10e-9 and 1.12e-9 of rms, card minus processor 4.27e-9 and 1.00e-9; candidate core-v0.12 = branch core/multi-field 2bbc068b, source 1bf92df8, not merged)"

The deciding test of decision 0067 item 2 (batch 57), as it was recorded then:

> Decision 0067 item 2 fixed, before the run, the test and the rule: one processor run of the
> card case changed only at rounding, compared per shell with K3P2; (a) if [1] in every shell
> where card and processor differ by more than 1e-6 the two processor runs differ by at least
> one third of that difference, and [2] the card/processor difference per shell is below 1e-8 of
> the rms of the field over all shells, the clause is recorded as failed as written, restated,
> and the release proceeds; (b) otherwise the release stays held and "the difference is a defect
> to be found before any card run with several fields is used". Quantities and reading of [2]
> fixed in prediction K3R (`JOURNAL.md`, batch 57, 06:18Z) before the run.
>
> | Item | Run | Number | Rule |
> |---|---|---|---|
> | K3R: K3P2's command with `time/cfl_number=0.25000000000025` (branch processor build, 1 core, 1353 s) | core-20261202-061856-69947f5 | exit 0; second dump at t = 1.5217089415841 (card and K3P2 1.5217089415826) | - |
> | Fields at t = 1.5217, std(X - K3P2)/std(K3P2), phi_1 and phi_2 | core-20261202-064220-2d87ae6 | card 4.27e-9, 1.00e-9; K3R 5.10e-9, 1.12e-9; card - K3R 5.11e-9, 1.12e-9 | - |
> | [1] dR = \|e_K3R - e_K3P2\| >= dC/3 at every shell with dC = \|e_card - e_K3P2\| > 1e-6 | same | Q_1: fails at 27 of 116 shells (\|n\| 10.4 to 15.8; smallest ratio 0.0017, median 0.98); Q_2: fails at 16 of 88 (smallest 0.0071, median 1.15) | **fails** |
> | [2] D_s = shell rms (per mode) of Q_card - Q_K3P2 over the rms (per mode) of Q_K3P2 over all 214 shells, below 1e-8 at every shell | same | at most 2.45e-9 (Q_1) and 6.9e-10 (Q_2); the pair's own D_s at most 3.0e-9 and 8.3e-10 | holds |
> | Per-shell Q error differences at the top shells | same | card - K3P2 at most 2.66e-4, 6.84e-5; K3R - K3P2 8.6e-4, 8.6e-5; card - K3R 5.9e-4, 1.0e-4 | - |
> | Not part of the rule: the three differences over the over-bound shells | core-20261202-064338-5c239fd | medians 1.55e-5, 1.47e-5, 1.61e-5 (Q_1) and 7.1e-6, 7.5e-6, 6.4e-6 (Q_2); KS test log dC against log dR p = 0.46, 0.50 | - |
>
> Outcome by the rule as written: **(b)**. Clause K3c is not restated; the release stays HELD
> FOR RULING; nothing of "After the ruling" below was done (no merge of `core/multi-field`, no
> `scratch/core/exe/core_nrpic_v12/`, no changelog section, no interface texts). Figures
> `fig_k3r.png` (the three differences against \|n\|, the ratio, D_s) and `fig_k3r_stats.png`
> looked at. My point prediction (a) failed (`JOURNAL.md`, outcome K3R).
>
> What the numbers show beyond the rule [JUDGEMENT; for the next ruling, not a reason to
> proceed]: the processor build's own response to a 1e-12 change of its step is as large as
> the card/processor difference, in the fields, per mode and per shell, and the per-shell
> differences of the three pairs have one distribution (KS p about 0.5); rule [1] compares, shell
> by shell, two random quantities of equal size and fails where one of them happens to be small
> (0.17 to 0.23 of the shells). A rule that would separate a card defect from rounding with
> these data compares distributions (for example the median of dC over the processor pair's, or
> a KS test), or takes several processor rounding realisations and asks dC to lie inside their
> spread shell by shell. That choice is the orchestrator's.
