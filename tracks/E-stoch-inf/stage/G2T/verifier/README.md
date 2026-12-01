# stage/G2T/verifier: fresh verifier of the addendum G2T (tensor stochastic sources, release core-v0.11)

Helper of E-stoch-inf, batch 52, 2026-12-01. Processors only (0 card-hours). I produced nothing of what is checked.
Verdicts and what the addendum may claim: `VERIFIER.md`. Predictions and outcomes, in order: `JOURNAL.md`.

## Contents

| Path | What |
|---|---|
| `VERIFIER.md` | per criterion my verdict beside the lead's; amendments A1-A7; the momentum residual (item 3); what G2T may and may not claim; what a gate reviewer should look at first |
| `JOURNAL.md` | entries 0-10: reading order, predictions (before each run), derivations, outcomes including failed predictions |
| `scripts/vlib.py` | own readers: dump (NRSFDMP1/2), Philox-4x64-10 and normal draws (pure Python), mode set, stencil symbols, polarisation rule, Fourier convention, TT reader, R_lin symbol, real-space sixth-order stencils. Imports nothing of Track E or `python/nrpic` |
| `scripts/test_vlib.py` | analytic tests V1-V6 of `vlib.py` (known-answer vectors, numpy Philox, polarisation identities, round trip, TT reader on TT/scalar/vector fields, R_lin by stencils vs symbol, with a control that fails) |
| `scripts/w123.py` | W1 (T1), W2 (T3, T4 with A2-A4), W3 (T10) from the checker's dumps |
| `scripts/v1lin.py` | own linear reference of the quadratic deck: background, Bunch-Davies tensor and scalar shells, lattice sourced system per wave vector; sign of the header eps2; mode files at t*; T10 with the lattice sum |
| `scripts/v1read.py` | own run V1 (release executable, quadratic deck, both sectors, 32^3) against the own reference: tensor e, TT and R^NR power per shell, r |
| `scripts/u3.py` | item (3): the momentum record of the inflection deck, decomposition in the tensor amplitude, step, lattice, mesh and mode-set pairs |
| `scripts/card4.py` | item (4): T8(a) of Track E's card run SR128T with the own reader |
| `scripts/a5.py` | T3(v)/A5: the continuum-projector control from the checker's PC/PCm |
| `scripts/run_list.sh` | runs a list of decks with the release processor executable, one core each |
| `scripts/figstyle.py` | copy of `harness/style/figstyle.py` |
| `inputs/` | decks (copies of Track E's tensor/check decks), the run list `runs_v.list`, the USR tensor mode file truncated to nmax2 = 256 |
| `fig/` | copies of the figures I looked at |

## Runs (all registered under `tracks/E-stoch-inf/runs/`; outputs in `scratch/E-stoch-inf/<run_id>/`)

| Run | What | Cores | Disk |
|---|---|---|---|
| E-20261201-211309-cf82fa8 | simulations on the release executable: V1 (quadratic, both sectors, 32^3), U32S/T/Tm/Th/TO/TL, U32Sd/Td, U64S/T, U64S2/T2 (inflection deck); 13 members rc 0, 3203 s wall | 6 | 4.0 GB (708 files) |
| E-20261201-211525-7b1cb05 | analytic tests of the readers | 1 | 0.1 MB |
| E-20261201-211941-e079904 | W1-W3 from the checker's dumps | 1 | 0.3 MB |
| E-20261201-212203-22d634c | own linear reference, mode files, T10 lattice sum | 1 | 0.1 MB |
| E-20261201-212509-7463365 | card SR128T, T8(a) | 1 | 0.1 MB |
| E-20261201-214003-3fe3ef8 | V1 reading, first (per-mode numbers superseded: my phase convention; shell powers stand) | 1 | 0.1 MB |
| E-20261201-214044-617c436 | V1 reading with phases aligned | 1 | 0.1 MB |
| E-20261201-215117-bd76a40 | A5 control from PC/PCm | 1 | 0.1 MB |
| E-20261201-220828-3766d85 | item (3): momentum record decomposition | 1 | 0.2 MB |

Superseded: the per-mode numbers of E-20261201-214003-3fe3ef8 (kept, 0.1 MB). The simulation run (4.0 GB) is the only
large directory; it could go once VERIFIER.md is accepted (nothing else reads it). I delete nothing.

## How to rerun

From the worktree root, each as a registered processor run:

    harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --launcher local --cores 6 --background \
        --package tracks/E-stoch-inf/stage/G2T/verifier -- bash -c 'MAXJ=6 bash tracks/E-stoch-inf/stage/G2T/verifier/scripts/run_list.sh tracks/E-stoch-inf/stage/G2T/verifier/inputs/runs_v.list'
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/stage/G2T/verifier/scripts/test_vlib.py '$NRPIC_RUN_DIR'
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/stage/G2T/verifier/scripts/w123.py '$NRPIC_RUN_DIR'
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/stage/G2T/verifier/scripts/v1lin.py '$NRPIC_RUN_DIR'
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/stage/G2T/verifier/scripts/card4.py '$NRPIC_RUN_DIR'
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/stage/G2T/verifier/scripts/v1read.py <simulation run dir>/V1 '$NRPIC_RUN_DIR'
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/stage/G2T/verifier/scripts/u3.py <simulation run dir> '$NRPIC_RUN_DIR'

Costs: the simulations about 55 min wall on 6 cores (64^3 members to t = 3.5 about 50 min each); each analysis
under a minute.

## Requests

See `VERIFIER.md`, section "Requests". In short: core, one sentence on the sign of eps2 in the `.tmodes` header
(interface section 5); the lead of E, the verdicts and the claim list for `CRITERIA.md`/`CHECK_VERDICTS.md`.
