# stage/G3/verifier: fresh verifier of gate G3 of Track E (batch 53, 2026-12-01)

Decisions 0016, 0061 item 6, 0064 item 3. Written by a session that produced nothing of what it checks. The verdict
is `VERIFIER.md`; predictions and outcomes, in the order they were made, are `JOURNAL.md`.

## What is here

| File | What |
|---|---|
| `vlib.py` | own library: reader of the scalar-field dumps (layouts NRSFDMP1 and NRSFDMP2, blocks placed by logical location), deck and log parsing, the inflection potential with V'/V in factored form, the homogeneous background (DOP853 in t), the map DN(phi, v) to phi_e by classical RK4 in N on a 2-D Chebyshev grid (`DNTable`), an independent DOP853 path in cosmic time (`dn_dop853`), one-point statistics |
| `test_reader.py` | V-P1: the reader on an analytic wave field written by the release processor build core-v0.7 (both layouts, eight MeshBlocks) |
| `recompute.py` | inventory of every G3 member from its own command line; zeta, R^NR, the state d phi, d Pi of every box (256 baseline, 32 level 2) with my map; spot check against DOP853; cell-by-cell comparison with the track's saved zeta; pair even part (A5); level 2 against level 0 |
| `stats.py` | (V), (T), A4, A5, level 2 and R39 from the per-box results and the reference samples; figures |
| `ledger_rows.py` | the remaining rows of Table XVII and the nu = 4 pulls against the track's importance-sampled reference (read from its JSON) |
| `resolution_amp.py` | box variance over its own lattice sum against amplitude (G3-C, 128^3) and mesh (G3-R, 160^3) for seed 0 (V-P11, V-P12) |
| `figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `JOURNAL.md`, `VERIFIER.md` | predictions and outcomes; the verdict |

Nothing of the track's scripts is imported. Read, not imported: the definition of zeta in the docstring of
`zeta/zeta_reader.py`, `g3/zeta_table.py` (what "the table map" is), the sample layout of `langevin/scripts/ref_spec.py`.

## Registered runs (outputs under `scratch/E-stoch-inf/<run id>/`)

| Run | What | Status |
|---|---|---|
| E-20261201-230955-627cf32 | V-P1 reader test on the analytic field | completed, holds |
| E-20261201-231202-9226135 | first smoke test of recompute.py | failed (restart logs without -i), on record |
| E-20261201-231210-e5a5ee8 | second smoke test | stopped by me (DOP853 crawled on the expanded V'), on record |
| E-20261201-232614-f6fff2d | smoke test on two seeds | completed |
| E-20261201-232801-d2ee631 | full pass: 128 seeds, 288 boxes (production) | completed, 9 min on 5 cores |
| E-20261201-233212-8685893 | amplitude and mesh dependence of the box variance, seed 0 | completed |
| E-20261201-234450-f747891 | stats.py on the full pass: (V), (T), A4, A5, level 2, R39, five figures (production) | completed |
| E-20261201-234650-5dc8b71 | ledger_rows.py: rows 172, 173, 175, nu = 4 against the importance-sampled reference | completed |

## How to rerun

From the worktree root, with the track's .venv:

    harness/bin/nrpic-run submit --kind scouting --gate G3 --package tracks/E-stoch-inf/stage/G3/verifier --cores 1 \
        --purpose "..." -- python3 tracks/E-stoch-inf/stage/G3/verifier/test_reader.py '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/stage/G3/verifier/recompute.py '$NRPIC_RUN_DIR' --procs 5      # about 15 min
    ... -- python3 tracks/E-stoch-inf/stage/G3/verifier/stats.py '$NRPIC_RUN_DIR' --boxes <dir of recompute run>
    ... -- python3 tracks/E-stoch-inf/stage/G3/verifier/ledger_rows.py '$NRPIC_RUN_DIR' --boxes <recompute dir> --stats <stats dir>
    ... -- python3 tracks/E-stoch-inf/stage/G3/verifier/resolution_amp.py '$NRPIC_RUN_DIR'

## Requests

- To the lead of E (VERIFIER.md section 9): state the mesh dependence of the box variance (0.055 per cent per step
  128^3 -> 160^3 at fixed random numbers, run E-20261201-233212-8685893) beside (V) and R39; qualify "lies within" in
  the R39 sentence; name the lattice sum of ledger row 163; "at most one per cent" -> 1.1 per cent (level 2).
- To orch (through the lead): whether a paired 160^3/192^3 set of a few seeds is queued to bound the mesh part of (V)
  before a variance statement is signed. No card time was used or requested by this package.
