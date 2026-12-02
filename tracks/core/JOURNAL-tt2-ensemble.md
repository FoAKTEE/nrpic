# Journal of the source item "tt2-ensemble": the ensemble mean of the second-order transverse-traceless power

Branch `core/tt2-ensemble` (worktree `wt/core-s4`, created from `origin/core/nrpic` at
ff947da12, main merged at 5e5353574, `python/nrpic/sf_tt2.py` and
`tracks/core/interfaces/tt_second_order.md` taken from `origin/core/defects`, commit
6b2fed542). Batch 67, 2026-12-02. Decisions 0077 item 1(iii), 0076 item 4. No line of
`athenak/src/` changes: every run of AthenaK is the release `core-v0.12`,
`/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena` (processors). Labels: [VERIFIED]
read at the locator or measured in the run named; [BACKGROUND]; [JUDGEMENT]; [TO VERIFY].
TT = transverse-traceless. Times by `date`, PST.

## Entry 0 (10:20): what was read; the members of R2 are started before the derivation

Read: Track E's specification `future/plan/sigw/SPEC.md` (sections 1 to 4; tests R1 to
R5), the predecessor's interface text `tt_second_order.md` (equations (2.8), (2.9), (5.1),
sections 3, 7, 8, 10) and module `python/nrpic/sf_tt2.py` (whole), the second agent's
`tt2/check/CHECK.md` (section 2: the floor on 16 < |n|^2 <= 64 is the term chi_b P[DD u2]
of (2.9); section 5: the two lattice forms of the gauge map), the knowledge base's
`gauge_tt2/GAUGE.md` (form (G.1); the general second-order rule), Track E's F6 deck
(`future/round2/inputs/fs128_tensor.athinput`, `fs_setup.json`).

The members of R2 cost wall time and need no derivation, so they start now; the reference
is derived and written while they run. Members: sign pairs (`noise_mode_scale` = +1, -1)
at 32 cells, scalar sector alone, `noise_nmax2` = 64, lean dump every 0.2454, to t = 2.96,
decks `problems/scalar/{sr,usr}_stochastic.athinput` exactly as the predecessor's
`tt2_runs.py` writes them (so its members are members of this set): slow-roll deck seeds
20261115 (run core-20261202-125400-767e4c2, SR32P/M) and 20261202
(core-20261202-133553-c6c7361), new 20261203 to 20261208; inflection deck seed 20261115
(core-20261202-125400-767e4c2, US32P/M), new 20261202 to 20261208. The predecessor's
64-cell members (core-20261202-125351-0e785ce) are NOT members: another mesh has other
stencil symbols, hence another expectation. New: 26 runs.

Prediction for the member runs (not for R2; that follows the derivation, entry 2): every
run exits 0, 13 dumps each (t = 0 to 2.945), about 160 s a run on one core (the
predecessor measured 313 s to t = 6.0), 26 runs on 6 cores in about 13 minutes, 1.5 GB.
Refuted by a non-zero exit, by a dump count other than 13, or if the members of seed
20261115 written here (none are: they are read from the predecessor) were needed again.
