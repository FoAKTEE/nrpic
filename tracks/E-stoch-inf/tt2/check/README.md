# tt2/check: second-agent check of core's second-order transverse-traceless reference

Track E helper package (batch 64; decision 0074 item 4(a), decision 0065 item 3 (b)-(d)).
Status: done (2026-12-02). Result in `CHECK.md`; blocking line at its top.

## What is here

- `DERIVATION.md` -- my derivation of the equation of the second-order TT part of the
  conformal metric in geodesic slicing, from the AthenaK source, committed (a2065a199) before
  core's derivation was read.
- `CHECK.md` -- the check: term-by-term comparison with core's (2.8); my route (odd part ->
  quadratic source -> integration per wave vector -> even part) on every pair of core's runs;
  controls; the leak; the gauge map in closed form and on the dumps; the both-sectors pair; the
  list "what Track E may claim" sentence by sentence.
- `JOURNAL.md` -- predictions (entries 1-4) and outcomes (entries 3, 5), failed ones included.
- `scripts/` -- `tt2lib.py` (own NRSFDMP reader, stencil symbols, TT projector, quadratic
  source Q1-Q13, port of the full At right-hand side for the algebra test, interpolation),
  `t_unit.py` (unit tests), `check_pair.py` (the route; schemes hermiteWd (default), hermiteW,
  hermite, lagrange; `--leak1` integrates the first-order leak equation; `--every 2` cadence
  test; `--save` per-vector predictions), `run_battery.py` (all pairs), `gauge_check.py`
  (closed form of kb's (G.1) against `sf_tt2.poisson_terms`), `summarize.py` (figures, summary),
  `extras.py` (gauge map on the dumps, both-sectors shell power).
- `fig/` -- the figures of the runs below, looked at: `fig_unit.png`, `fig_pairs.png`,
  `fig_sensitivity.png`, `fig_scatter.png`, `fig_flips.png`, `fig_leak.png`,
  `fig_increments.png`, `fig_gauge_check.png`, `fig_extras.png`.

## Runs (registered, processors, 0 card-hours; outputs in scratch/E-stoch-inf/<run id>/)

| run | what |
|---|---|
| E-20261202-142852-e9cf929 | R1 unit tests |
| E-20261202-142905-dc756ec | R2 first battery (plain Hermite/Lagrange scheme; superseded, on record) |
| E-20261202-142946-0c6e6f9 | R3 the both-sectors pair with the first scheme (failed prediction B10) |
| E-20261202-143406-d7e1991 | R4 gauge map, closed form against core's tool |
| E-20261202-144010-09dd8cd | R5 battery with the window-divided Hermite scheme (the result) |
| E-20261202-144815-9133092 | R6 own first-order leak equation |
| E-20261202-145247-871cf1d | R7 figures and summary.json from R5, R6 |
| E-20261202-145427-a5fbc69 | R8 gauge terms on the dumps (two forms), shell power UT32/US32 |

## How to rerun

From the worktree root, each a registered local run (`harness/bin/nrpic-run submit --kind
scouting --gate G2 --purpose ... --launcher local --package tracks/E-stoch-inf/tt2/check
--cores N -- <command>`; the output directory as `'$NRPIC_RUN_DIR'`), S = tracks/E-stoch-inf/tt2/check/scripts:

    python3 S/t_unit.py '$NRPIC_RUN_DIR'                                   # 5 s
    python3 S/run_battery.py '$NRPIC_RUN_DIR' --jobs 5                     # 8 min, 5 cores
    python3 S/run_battery.py '$NRPIC_RUN_DIR' --jobs 3 --only sr32_leak,us32_leak,sr64_leak
    python3 S/gauge_check.py '$NRPIC_RUN_DIR'                              # 1 min
    python3 S/summarize.py '$NRPIC_RUN_DIR' --r5 <battery dir> --r6 <leak dir>
    python3 S/extras.py '$NRPIC_RUN_DIR'

Inputs: the dumps of core's runs core-20261202-125400-767e4c2, core-20261202-125351-0e785ce,
core-20261202-133553-c6c7361, core-20261202-135213-51a76ea (scratch/core/), read only; the
gauge scripts extract `python/nrpic` of `origin/core/tt-second-order` into the run directory
(commit recorded in their json).

## Requests

- To core (for `tt_second_order.md`): (1) the reference leaves out the u2 stencil leak of (2.9);
  in the inflection deck it is what holds the Q8 difference at 2.0e-3 for the scale-2 pair
  (with the run's own u2 included, my route gets 3.2e-4 there); either include it from the
  run's even chi in run-to-reference comparisons or state it as the cause of the Q8 floor.
  (2) `poisson_terms(form="G1")` and `form="91"` are equal only in the continuum: on the mesh
  they differ by the discrete product rule (Q8 of the slow-roll dump at t = 5.89: 6.3e-3 of X,
  10 per cent of the gauge terms); say which form defines the Poisson-gauge field and quote the
  difference as its lattice uncertainty. (3) The wording of the leak sentence of section 7
  (which set the 8.6e-14 belongs to).
- None to other owners.
