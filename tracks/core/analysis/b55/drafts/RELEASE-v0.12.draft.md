RELEASE core-v0.12 1bf92df8f98b6f5c1e630c6ba472a00db36d69c9 REGRESSION PASS, CARD CHECK PASS (every judged clause held; K3 to K5 of the earlier wording recorded, not judged)

Card check of the card executable of this source: PASS, run core-20261202-042915-2bbc068
(shared-queue entry q0145, label core-mf-card, Slurm job 6045, COMPLETED 2026-12-02 05:22Z,
six cases in 1 min 12 s, about 0.02 card-hours), judged by the registered readings
core-20261202-053818-e501fe0 (K1c, K1r, K2, K4c; the branch's `mf_card.py` run unchanged
inside it) and JUDGE2 (K3c against the processor run K3P2, core-20261202-054234-383dbc3),
script `tracks/core/analysis/b55/mf_card_judge.py`; figures `fig_kc.png`, `fig_k1_desitter.png`,
`fig_k_card.png`, `fig_k5_odd.png` looked at. The clauses are those rewritten under decision
0063 item 2 before q0145 ran (`JOURNAL.md`, batch 52, 21:16Z), judged by the rules of
prediction KC (batch 55, 05:37Z). Track E's independent check of the processor build (own
derivation of the linearised constraints, own decks, a direct test of the noise correlation
with a negative control) names nothing blocking (`tracks/E-stoch-inf/future/mf_check/CHECK.md`
on track/E-stoch-inf, section 3: "blocking for a release: none") and confirmed core's initial
slice for n fields; decision 0063 item 4: no third reader needed.

# Release core-v0.12: branch core/multi-field on top of core-v0.11

Prepared by the lead of core in batch 52 (session core-lead-52) up to the card, made final in
batch 55 (session core-lead-55), 2026-12-02 UTC. The commit of the first line is the source
commit (last change of `athenak/` on the branch; the branch's published executables
`scratch/core/exe/core_multi-field/` were built from it); `core/nrpic` holds it through the
merge MERGE, and `git diff 1bf92df8 HEAD -- athenak python` is empty, `git diff fdbcaf36 HEAD
-- athenak/src python problems scripts docs` (the trial merge of batch 52) is empty [VERIFIED].
Options, what changes without an option (nothing), what is not done:
`tracks/core/CHANGELOG.md`, section core-v0.12. Interface texts (to be copied to
`coord/INTERFACES/` by the clerk): `tracks/core/interfaces/multi_field.md` (new) and
`tracks/core/interfaces/rng.md` (section 6.2 changed: dof 3, 4, 5 of stream 3 are in use with
`nfields > 1`). Predictions and outcomes: `tracks/core/JOURNAL-multi-field.md` (branch:
derivation, entries 1 to 15; prediction K in entry 6) and `tracks/core/JOURNAL.md` (batch 52:
clause rewrite, trial merge, R12, T12, K3P, M12; batch 55 from 05:37Z: KC, K3P2, B12, Q12,
MP12, the merge).

## What it adds, in one paragraph

n = 2 to 4 minimally coupled scalar fields with a common potential, evolved with Z4c and
sourcing it, and their stochastic sources of `<scalar_field> noise = mukhanov_sasaki` (one
n x n mode matrix per shell in lockstep with the fields, one draw per wave vector and quantum
mode; quantum mode alpha >= 2 on degree of freedom 1 + alpha of stream 3, i.e. 3, 4, 5), the
initial slice of `<problem> id = stochastic` for n fields, the tensor sources beside them, and
a lean dump (`dump_vars`) for one or several fields. Option `<scalar_field> nfields` (absent =
1: the code path and the bytes of core-v0.11) and the per-field options of the changelog.
Uniform periodic mesh, one rank, cards and processors; several fields on a refined mesh or on
several ranks stop with a message.

What it does not do (say so wherever it is used): local coefficients (`noise_level = 2`,
`noise_mode_eq = mesh`) and `noise_background_eq = evolved` for several fields (stop);
refined meshes; several MPI ranks; a curved field-space metric; more than four fields; four
rolling fields (three are tested); mesh outputs of fields 2..n.

## Processor evidence

| Check | Run | Result |
|---|---|---|
| R12 byte regression of the trial-merge serial build (`scratch/core/tmp/trial_v012/.work/build_cpu_v12rc`, sha256 36c641be..., the release's `athena_cpu`) against release `.work/build_cpu_v11/src/athena`, `regress_v04.py`, twelve set-ups, 2 cores | core-20261201-211748-585fb5d (figure core-20261201-213113-24168d5) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS. Figure looked at: twelve bars, one colour |
| T12 scalar-field regression `noise_tensor/t_regress.py` (ten decks of core-v0.10, 12 cycles, four continued from a restart file) against `.work/build_cpu_v11` | core-20261201-212314-caf3ac2 | 180 files identical, none in another class: held (`flrw_dust_field` not run, as before). Figure looked at |
| M12 the same build against the branch's published `athena_cpu` on the two-field card decks k1_ds32 and k2_dq32t | core-20261201-214152-3e77461 | 22 and 33 output files byte-identical: held. Figure looked at |
| B12 the branch's tests T15 (three mixed and four free fields in de Sitter space) and T16 (three rolling fields, scales +1 and -1) with the same build, against the branch's runs of record | B12RUN | B12RESULT |
| Q12 `restart_test.py` with the same build against release core-v0.11 | Q12RUN | Q12RESULT |
| MP12 MPI build of the same tree (`.work/build_cpu_mpi_v12rc`), `mpi_smoke_v08.py` | MP12RUN | MP12RESULT |
| K3P, K3P2 processor counterparts of card case k3_dq64 (branch processor build, same source tree) | core-20261201-211817-9a99a7d (to t = 1.5), core-20261202-054234-383dbc3 (to t = 1.55) | K3P: Q_I against the lockstep at t = 1.5 at most 8.5e-6 and 8.7e-6 for \|n\| <= 6 (held). K3P2: the reference of clause K3c (below) |
| The branch's battery T1 to T17 on its own processor build of the same source | core-20261201-174305-7cadfe5, core-20261201-175558-5d06426, readings -175955-df49c9e, -180603-fbefb2a, and the runs of entries 11 to 15 | entry 8 of the branch journal: T1, T2, T3, T5, T7, T8, T10, T11 held; T4, T6, T9 held in part with the failed wordings and their discriminating runs on record; T12 three of four stops as predicted; T15, T16 held, T17 stops as written |
| Track E's independent check | `tracks/E-stoch-inf/future/mf_check/CHECK.md` on track/E-stoch-inf | "blocking for a release: none" (section 3) |

## Executables

Published 2026-12-02 by the lead of core in a new directory,
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/` (COMMIT, SHA256SUMS, READY,
`examples/`): `athena_cpu` (serial; the build of R12, T12, M12, B12, Q12), `athena_cpu_mpi`
(Open MPI; the build of MP12), `athena_cpu_omp` (threaded, run in no test, not a byte
reference) and `athena_gpu` (one A100; copy of `scratch/core/exe/core_multi-field/athena_gpu`,
the executable q0145 ran), all of the source tree 1bf92df8 (athenak/src tree 6b877f9c). The
branch's directory `scratch/core/exe/core_multi-field/` stays. The release builds
`.work/build_{cpu,gpu}_v12` in the main checkout are the clerk's.

## Card check

Run core-20261202-042915-2bbc068: six runs of the card build in one job (list
`analysis/multi_field/card.list` on the branch), all with status 0. Prediction K: entry 6 of
`JOURNAL-multi-field.md` (09:57 PST, before the queue entry); the clauses rewritten as
card-against-processor statements (decision 0063 item 2) in `JOURNAL.md` batch 52, 21:16Z,
before q0145 ran; rules of judgement in prediction KC (batch 55, 05:37Z), before any number
was read.

CARDTABLE

Verdict of the lead [VERIFIED for every number above]: every judged clause holds; the card
build writes what the processor build writes, to rounding, on two fields with and without
the tensor sector at 32^3 and at 64^3, and the 128^3 case completes with a lean dump of the
predicted size. The card check runs no restart, no three- or four-field deck and no
`noise_mode_scale_<alpha>`; those are tested on processors only.

## Not done in this release

Local coefficients and the evolved background for several fields; refined meshes; several
ranks (stop; not exercised on the MPI build); a curved field-space metric; more than four
fields; four rolling fields; mesh outputs of fields 2..n; Track E's decks M4 and M8 as E
wrote them; the scheme bounds of the card prediction's earlier wording at 64^3 to t = 4.5 and
at 128^3 without a processor run. CHANGELOG, section core-v0.12.

## For the release clerk

Merge `core/nrpic` into main; tag `core-v0.12` on the source commit of the first line
(1bf92df8), or on the merge on main after comparing the source trees (`git diff 1bf92df8
<merge> -- athenak python` empty); build `.work/build_gpu_v12` and `.work/build_cpu_v12` from
that source. Copy to `coord/INTERFACES/`: new `tracks/core/interfaces/multi_field.md`; replace
`rng.md` by `tracks/core/interfaces/rng.md` (section 6.2: dof 3, 4, 5 of stream 3 are the
quantum modes 2 to 4 of `nfields > 1`). CLAUDE.md row: several scalar fields with their
stochastic sources (`<scalar_field> nfields` = 2 to 4 and the per-field options, `v_int`,
`noise_mode_scale_<alpha>`, `<problem> phi0_<I>, pi0_<I>, amp_<I>, omega_<I>`), the lean dump
`dump_vars` for one or several fields; nothing changes without an option; uniform mesh, one
rank, no local coefficients or evolved background for several fields, at most four fields;
executables `scratch/core/exe/core_nrpic_v12/`. Compare a release build with core's
`athena_cpu` by `regress_v04.py` as for v0.11 (V11).
