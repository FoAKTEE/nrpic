# draws/check: second-agent check of the two-draw ensemble (Track E, batch 74)

Decision 0080 item 2(c). Checks release core-v0.13's `<scalar_field> noise_draws = pair |
independent | equal` (source `athenak/src/scalar_field/scalar_field_draws.cpp`, interface
`coord/INTERFACES/noise_draws.md`) against a derivation written before core's was read.
Processors only, 0 card-hours. Result and findings: `CHECK.md` (first lines: the blocking line).

## Files

| Path | What |
|---|---|
| `DERIVATION.md` | own derivation (committed 907ced03c before reading core's): covariances per mode, at a point and at a separation; box-mean momentum mean and variance; kicks; the two-draw ensemble as the first draw plus one new draw; every two-point function that differs |
| `CHECK.md` | term-by-term comparison with core, source review with lines, run results, marks for each row of `stage/DRAWS.md`, findings F1-F4, the blocking line |
| `JOURNAL.md` | predictions (entries 1, 3) before the runs and outcomes (entries 1, 4), failed predictions included (E2, T4) |
| `scripts/mc_derivation.py` | Monte Carlo of the algebra (numpy) |
| `scripts/check_read.py` | own reader: NRSFDMP2 dumps, `.modes`, slice transfer, FFT; subcommands slice, evolved, tensor, vzeta |
| `scripts/run_list.sh` | runs a member list on `.work/build_cpu_v13/src/athena`, one core each |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/sr_check.athinput`, `inputs/ut_check.athinput`, `inputs/check.list` | decks (example decks of `problems/scalar/` with con_signed and noise_draws in the deck) and the 50 members |
| `results/*.json`, `fig/*.png` | copies of the readings of the runs below |

## Runs

E-20261203-222116-6e4a389 (Monte Carlo), E-20261203-222814-03f48b1 (members),
E-20261203-223550-67906ea, E-20261203-223553-a3667c9, E-20261203-223556-bb21e38 (readings),
E-20261203-223350-ed897b0 (lead's eight-seed pairs). Outputs under
`/data/haiyangw/nrpic/scratch/E-stoch-inf/<run_id>/`.

## How to rerun (from the worktree root, with the worktree's .venv)

    harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --launcher local \
      --package tracks/E-stoch-inf/draws/check --cores 6 -- env MAXJ=6 bash \
      tracks/E-stoch-inf/draws/check/scripts/run_list.sh tracks/E-stoch-inf/draws/check/inputs/check.list '$NRPIC_RUN_DIR'
    # then, with R the members' run directory:
    python tracks/E-stoch-inf/draws/check/scripts/check_read.py slice|evolved|tensor --runs R --out OUT
    python tracks/E-stoch-inf/draws/check/scripts/check_read.py vzeta --pair <dn_pairs run> \
      --ind <draws run> --deck tracks/E-stoch-inf/draws/inputs/usr_prod_draws.athinput --dump 4 --out OUT
    python tracks/E-stoch-inf/draws/check/scripts/mc_derivation.py --out OUT

## Requests

- core: (F2) `scalar_field_noise_tensor.cpp` line 755 should test `draws_kind == kDrawsIndependent`,
  or the interface should say that `equal` differs from `pair` in columns 5-6 of `.sf.tens.hst` at
  rounding (2.8e-16); (F1) reword "every one-point moment of any first-order fields is the same" to
  parity-even quantities (interface section 2 table, journal entry 2.1); (F3) "1067 modes" in
  interface section 6 is 1054 in the code's log for noise_nmax2 = 64. A comparison of the several-
  field second draws (dof 259-261) with a twin is still owed by somebody.
- orch: decision 0080 item 2 carries the same one-point wording (F1).
- E lead: the open number of `stage/DRAWS.md` row 2 is 2.2 derived standard errors, not 2.45
  (CHECK.md section 5); rows 7 and the reading paragraph want the wording change of CHECK.md section 5.

## Disk

Members E-20261203-222814-03f48b1: 565 MB (dumps of 50 members; the readings above keep what this
check needs). Unregistered dry runs of the readers in `scratch/E-stoch-inf/tmp/{dry_slice,dry_ev,
dry_vz,mc_try}` (under 2 MB). Nothing deleted.
