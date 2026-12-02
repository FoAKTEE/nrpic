# future/f8: F8 design, a regime in which quantum diffusion dominates that a box can hold

Helper package of Track E (batch 59, 2026-12-02), item F8 of `../PLAN.md` as amended by its section 6
(A-B3) and the review's B3 (`../plan_review/REVIEW.md`). Card time used: 0. Results and verdict:
`DESIGN.md`; card entries proposed for the lead: `CARDS.md`; predictions and outcomes: `JOURNAL.md`.

## Contents

| Path | What |
|---|---|
| `DESIGN.md` | the design note: candidates (a) start inside a flat well, (b) tilted well, (c) plateau after USR, with numbers; references; what a lattice adds; the 32^3 runs; decision 0069; criteria; verdict; requests |
| `CARDS.md` | card entries for the lead, conditional, with decks, commands, card-hours, disk, predictions |
| `JOURNAL.md` | entries 1-7: predictions before each test, outcomes after, failures kept |
| `scripts/design_numbers.py` | closed-form design numbers (D1-D4) and `fig_design` |
| `scripts/onepatch.py` | one-patch references: exact flat/tilted well (P17, P21), white-noise Langevin, box-like patches with the box's lattice noise (R1 separate universe, R2 linear-exact), the deck's potential |
| `scripts/onepatch_tests.py` | tests T1-T7 of the references (exact formulas, entry velocity, tilt, lattice variance, window sharpness) |
| `scripts/make_deck.py` | tables (V - V0 with `v_offset`), mode files (massless de Sitter at N*) and decks for core-v0.12 |
| `scripts/run32.sh`, `run32diag.sh`, `run32tilt.sh` | the processor runs at 32^3 (entries 3-5) |
| `scripts/read_diag.py`, `read_tilt.py`, `read32.py` | readers of the runs against the references (read32.py is for runs that complete; not used yet) |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/` | flat-well and free-control decks, tables, mode files (entry 3); `inputs/tilt/` the tilted-well deck (entry 5) |
| `results/*.json`, `fig/*.png` | copies of the registered runs' outputs (the run ids are in each JSON and in JOURNAL) |

## Registered runs

| Run | What |
|---|---|
| E-20261202-091135-4c05fc0 | design numbers D1-D4 |
| E-20261202-092042-92d134e | reference tests T1-T7 |
| E-20261202-092234-1e045ef | 32^3 W01, L01, W1 on core-v0.12 (all failed: entry 3) |
| E-20261202-093733-d890ced | diagnostics D1-D4 (entry 4) |
| E-20261202-094701-877c307 | reading of the failures and diagnostics (`fig/fig_read_diag.png`) |
| E-20261202-094306-79229b0 | tilted well T01 at 32^3 (candidate b): finite, exits follow the reference (entry 7) |
| E-20261202-095643-d12b387 | first reading of T01 (superseded: three reference times uninitialised) |
| E-20261202-100138-68ca4b2 | reading of T01 (`fig/fig_read_tilt.png`) |

## How to rerun (worktree root, committed code, `.venv`)

```text
P=tracks/E-stoch-inf/future/f8/scripts
harness/bin/nrpic-run submit --kind scouting --gate G3 --package tracks/E-stoch-inf/future/f8 --cores 1 \
  --purpose "F8 design numbers" -- python3 $P/design_numbers.py --out '$NRPIC_RUN_DIR'
harness/bin/nrpic-run submit ... --purpose "F8 reference tests" -- bash -c \
  'OMP_NUM_THREADS=1 python3 '$P'/onepatch_tests.py --out "$NRPIC_RUN_DIR" --patches 300000'   # ~10 min
.venv/bin/python $P/make_deck.py --out <dir> [--tilt 3.376e-7 --y0 0.1]                          # inputs
harness/bin/nrpic-run submit ... -- bash $P/run32.sh        # or run32diag.sh, run32tilt.sh (1 core, minutes)
harness/bin/nrpic-run submit ... -- python3 $P/read_diag.py --runs <run32 dir> <diag dir> --out '$NRPIC_RUN_DIR'
harness/bin/nrpic-run submit ... -- python3 $P/read_tilt.py <tilt run dir> --out '$NRPIC_RUN_DIR'
```

Executable: `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena` (release core-v0.12; sha256 in each
run directory). Disk written: about 100 MB in all (32^3 dumps of five variables, 1.3 MB each).

## Requests

- **core** (blocks the flat-well start; not the tilted deck): the homogeneous momentum (lockstep Pi_b
  and the box mean of Pi alike) departs from its free decay by an absolute few 1e-10 code units within
  0.1 e-folds and changes sign at t = 0.236 when Pi_b(0) = -6.7e-10, in an exactly flat table
  potential, with no noise at all (run E-20261202-093733-d890ced D3); with the kicks on, the fields
  become non-finite at t = 0.43 and the processor run ends in a segmentation fault (W01, L01, D4) or a
  guard stop (W1). Minimal reproducer: `inputs/f8l32_s0.1.athinput` with `scalar_field/noise_mode_scale=0
  time/tlim=1.0`, 32^3, one core, about a minute. Asked: (1) the cause; (2) kicks regular as Pi_b -> 0
  (delta phi from u/a rather than (Pi_b/H) R); (3) a stop with a message instead of the fault; (4) why
  the initial slice's <|M|/[M]> is 0.8 at t = 0 in the tilted deck (T01). This is a request to post;
  the lead of E forwards it (helpers do not write outboxes).
- **kb**: the coarse-graining prescription of zeta for a cell scale in stochastic delta N (conditional
  mean of the remaining e-folds) with its locator, for cells still inside the well when a box's noise
  ends (Tada-Vennin 2111.15280 or Ando-Vennin 2012.02031, [TO VERIFY]).
- **lead of E**: PLAN.md F8 (5.4 card-hours) to be replaced by DESIGN.md section 0 and CARDS.md.
