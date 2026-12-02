# future/f11: statistics on uniform-field slices against paper A's Langevin equations (F11)

Track E, helper package of batch 59 (2026-12-02); decision 0058 item F11, PLAN.md F11 and its amendment A-B4
(section 6). Paper A = arXiv:2401.08530v2, section V (A L782-875): Langevin equations for the e-folds N and the
lapse alpha in the uniform-field gauge, with the long-wavelength Hamiltonian constraint; "a more complete
numerical study" left to future work (A L800). This package defines what the lattice runs of the program (all
gradients, all constraints, geodesic slicing) are compared with, builds and tests the reader of uniform-field
slices, puts paper A's scenario on the release executable, computes what part of a lattice - Langevin difference
the long-wavelength approximation explains at first order and how large a difference can be seen, and proposes
the card entries. No card time used (budget 0). Processors only; release core-v0.12 (`athena_cpu`,
`/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`), one core per run.

Read first: `COMPARE.md` (what is compared and why, error terms, the references, criteria, results), then
`JOURNAL.md` (predictions and outcomes, failures kept), then `CARDS.md` (entries for the lead).

## Contents

| Path | What |
|---|---|
| `COMPARE.md` | sections 1-7: paper A's quantity; the lattice's quantity and the reader; error terms; the scenario on the lattice; references R1/R2/R3 (variants a3tau, a3, m1, lin) and the attribution chain; floors (B4); criteria; results on processors |
| `CARDS.md` | proposed card entries (not entered), cost, disk, the gate before entering |
| `JOURNAL.md` | entries 1-13: predictions before each run, outcomes after (failed predictions and failed runs kept) |
| `scripts/ufslice.py` | the reader: first passage of phi* per cell (cubic Hermite), N, dN, alpha, psi, flags; gradient form; separate-universe map; `pi_dot` |
| `scripts/test_reader.py` | tests TA-TE of the reader on analytic separate-universe fields and hand-made series |
| `scripts/paperA.py` | paper A's scenario (tuned background) in code units, flipped field, table writer |
| `scripts/make_deck.py` | writes `inputs/`: table potential, USR mode files (sigma = 1, 0.5, 0.1; nmax2 64, 256, 1024), decks pa_s1, pa_s05, pa_s01, pa_s01_l2 (level-2 noise), pa_s1_lean (card dump settings) |
| `scripts/linear_lw.py` | first-order lattice vs long-wavelength Langevin difference per mode and per box; one-box sampling floor of the variance |
| `scripts/detect.py` | one-box sampling floor of variance, skewness, kurtosis (Gaussian fields with the box's modes) |
| `scripts/langevin_box.py` | R3: paper A's Langevin equations at every cell driven by the box's own noise (Philox draws of the run's seed), variants a3tau (proper-time clock: the lattice's separate-universe limit), a3 (paper A as printed), m1, lin; `--no-npz` for seed ensembles |
| `scripts/langevin_r2.py` | R2: the same equations, independent paths with the covariance of the box's band (50 000 paths, bands 32-256, sigma 1 and 0.1) |
| `scripts/seed_stats.py`, `scripts/seeds_r3.sh` | box-to-box scatter of raw, control-variate and paired skewness over R3 seed ensembles |
| `scripts/attribution.py` | variance excess and skewness differences over the windows sigma = 1, 0.5, 0.1, with their power of sigma |
| `scripts/cmp_reads.py`, `scripts/lean_check.sh` | two reads of the same box compared per cell (dump cadence, lean dump) |
| `scripts/analyse_member.sh` | read + R3 + paired comparison of one member, as one registered run |
| `scripts/read_run.py` | the reader applied to a member's dumps (slices, moments, flags, gradient form, SU map, linear check), per-cell npz |
| `scripts/paired.py` | lattice member against its R3, cell by cell |
| `scripts/run_list.sh`, `scripts/lgv32.sh`, `scripts/pair32.sh` | run drivers (members of a list on the release processor build; R3 and pairing of the first 32^3 boxes). `run_list.sh` returns 0 whatever its members do: a member's status is its `EXIT` file |
| `inputs/` | `paperA_table.txt`, `modes_pa_*.txt`, the five decks, `deck_info.json`, member lists `runs32.list`, `runs64.list`, `one_<member>.list` |

## Registered runs (manifests in `tracks/E-stoch-inf/runs/<id>/`, outputs `scratch/E-stoch-inf/<id>/`)

| Run | What | Status |
|---|---|---|
| E-20261202-091726-4fc4af7 | reader tests TA-TE (entry 1) | completed |
| E-20261202-092017-987f334 | first-order lattice vs long-wavelength Langevin, one-box floor of the variance (entry 2) | completed |
| E-20261202-092429-2dc065f | one-box floor of variance, skewness, kurtosis, Gaussian fields (entry 4) | completed |
| E-20261202-095458-7adc4aa | replot of its figure | completed |
| E-20261202-092623-b336d43 | first 32^3 submission on 3 cores (P32a, P32L, P32b) | failed: killed by numeric PID after start, not used (entry 3) |
| E-20261202-093500-b4e9e13 | member P32L (sigma 1, amplitude x 1e-3) | completed, exit 0 |
| E-20261202-094040-14cf5b7 | member P32b (sigma 0.1) | completed, exit 0 |
| E-20261202-094136-cfa6244 | member P32a (sigma 1, seed 20261202) | completed, exit 0 |
| E-20261202-094952-487f155 | member P32a2 (sigma 1, seed 20261203) | completed, exit 0 |
| E-20261202-095709-4103e48 | member P32a3 (sigma 1, seed 20261204) | completed, exit 0 |
| E-20261202-095503-ccb958f | member P32h (sigma 0.5) | completed, exit 0 |
| E-20261202-095935-2f15a8f | member P32N, first attempt | member exit 1 at start-up (key not in the deck; entry 11) |
| E-20261202-101753-a19aa17 | member P32N (sigma 0.1, level-2 noise) | completed, exit 0 |
| E-20261202-102525-2617ad5 | member P32lean (card dump settings, P32a's draws) | completed, exit 0 |
| E-20261202-095945-76795f6 | member P64a (64^3, sigma 1) | completed, exit 0 (89 min, 1.6 GB) |
| E-20261202-100219-ba625e5 | member P64b (64^3, sigma 0.1) | completed, exit 0 (46 min, 1.6 GB) |
| E-20261202-092915-727453e | scouting read of the 64^3 inflection member M64U of E-20261123-020704-2b99463 (entry 5) | completed |
| E-20261202-094110-0b22ec3 | read of P32L, first attempt | failed (no deck in the member directory; fixed with --deck) |
| E-20261202-094141-276887a | read of P32L with the linear check | completed |
| E-20261202-094750-846a456 | read of P32a | completed |
| E-20261202-094752-7be38d0 | read of P32b | completed |
| E-20261202-094013-25df2d9 | R2, bands 32-256, sigma 1 and 0.1 (entry 7) | completed |
| E-20261202-094046-5df468c | R3 v1 (sign +1: per-cell values of the mirrored box; entry 8) | completed, superseded |
| E-20261202-094650-749997d | R3 v2 (sign fixed, a3tau) for P32L, P32a, P32b | completed |
| E-20261202-094824-87ce5fd | paired comparison P32L, P32a, P32b (entry 8) | completed |
| E-20261202-095901-61eb69e | read + R3 + pairing of P32a2 | completed |
| E-20261202-101832-cfd2258 | read + R3 + pairing of P32a3 | completed |
| E-20261202-100425-635ade4 | read + R3 + pairing of P32h | completed |
| E-20261202-102339-64b934b | read + R3 + pairing of P32N | completed |
| E-20261202-095654-b761307 | R3 on 40 seeds x 2 windows, seed_stats (entry 10) | completed |
| E-20261202-101836-f1ad36d | seed_stats with the lin control variate (entry 12) | completed |
| E-20261202-101943-be08029 | seed_stats figure remade | completed |
| E-20261202-102004-0145499 | attribution over the windows (entries 8, 9) | completed |
| E-20261202-103103-d14ebee | read of P32lean against P32a's read, cell by cell (entry 13) | completed |
| E-20261202-104900-58222bd | read + R3 + pairing of P64b | completed |
| E-20261202-112851-3a22a44 | read + R3 + pairing of P64a | completed |
| E-20261202-113208-f406dbc | attribution at 64^3 (P64a, P64b) | completed |

## How to rerun

From the worktree root (`/data/haiyangw/nrpic/wt/E-stoch-inf`), committed code, the worktree's `.venv`:

```text
cd /data/haiyangw/nrpic/wt/E-stoch-inf                     # committed code, the worktree's .venv; one core each
R="harness/bin/nrpic-run submit --kind scouting --gate G3 --package tracks/E-stoch-inf/future/f11 --cores 1 --purpose ..."
F=tracks/E-stoch-inf/future/f11; S=/data/haiyangw/nrpic/scratch/E-stoch-inf
python3 $F/scripts/make_deck.py $F/inputs                                   # inputs (deterministic, rewrites the same bytes)
$R -- python3 $F/scripts/test_reader.py '$NRPIC_RUN_DIR'                     # reader tests TA-TE (4.5 min)
$R -- python3 $F/scripts/linear_lw.py '$NRPIC_RUN_DIR'                       # first order (14 s)
$R -- python3 $F/scripts/detect.py '$NRPIC_RUN_DIR'                          # one-box floors (20 min)
$R -- python3 $F/scripts/langevin_r2.py '$NRPIC_RUN_DIR' --paths 50000       # R2 (1 min)
$R -- env MAXJ=1 bash $F/scripts/run_list.sh $F/inputs/one_P32a.list '$NRPIC_RUN_DIR'      # a member (6 min at 32^3; P64*: 1-2.5 h)
$R -- bash $F/scripts/analyse_member.sh '$NRPIC_RUN_DIR' <run>/P32a P32a $PWD/$F/inputs/pa_s1.athinput 32 64 $PWD/$F/inputs/modes_pa_s1_n64.txt 20261202
$R -- bash $F/scripts/analyse_member.sh '$NRPIC_RUN_DIR' <run>/P64a P64a $PWD/$F/inputs/pa_s1.athinput 64 256 $PWD/$F/inputs/modes_pa_s1_n256.txt 20261202
$R -- bash $F/scripts/analyse_member.sh '$NRPIC_RUN_DIR' <run>/P64b P64b $PWD/$F/inputs/pa_s01.athinput 64 256 $PWD/$F/inputs/modes_pa_s01_n256.txt 20261202
$R -- bash $F/scripts/seeds_r3.sh '$NRPIC_RUN_DIR' 20261300 40              # R3 seed ensembles (25 min)
$R -- python3 $F/scripts/attribution.py '$NRPIC_RUN_DIR' --pairs <pair_*.json ...> --linear-lw $S/E-20261202-092017-987f334/linear_lw.json
$R -- bash $F/scripts/lean_check.sh '$NRPIC_RUN_DIR' <run>/P32lean $S/E-20261202-094750-846a456/P32a.npz
```

The 64^3 analyses (R3 with a noise grid of 1.7 GB) need about 3 GB of memory; `langevin_box.py` at 128^3 needs
13 GB for its noise grid and is not run (CARDS.md).

Wall times on one core (machine load 25-125): test_reader 4.5 min, linear_lw 14 s, detect about 20 min, a 32^3
member 6-10 min, a 64^3 member 46 min (sigma = 0.1, 123 cycles) to about 2.5 h (sigma = 1, 245 cycles),
langevin_box 10-20 s per 32^3 box and 100 s per 64^3 box, analyse_member.sh on a 64^3 member a few minutes.

## Results

Every number has its run in the table above and its prediction in `JOURNAL.md`; COMPARE.md section 7 has the
tables. Second-order statements carry decision 0069 (the lattice uses the release's first-order kick).

1. Reader [VERIFIED on analytic fields]: first passage of phi* by cubic Hermite, dN error 1.9e-3, 1.1e-4, 7.0e-6
   at dump steps 0.4, 0.2, 0.1 e-fold (order 4.0, within 1.04 of the bound (27/384) dt^4); censoring and
   non-monotonic flags exact; the gradient form A L789-790 is pointwise slicing-independent but not conserved in
   USR (misses by 0.5-1 relative), so F11 reads slices (E-20261202-091726-4fc4af7).
2. First order [VERIFIED, 32^3]: psi = -R^NR per cell to 1e-4; the lattice equals W R of its own draws per cell to
   2-4e-4; the long-wavelength system's first-order excess of the variance is +18, +28, +41, +45 per cent at N_b =
   3..6 for sigma = 1 at 32^3 and +0.15..0.33 per cent for sigma = 0.1, measured paired as predicted (E-20261202-092017-987f334,
   E-20261202-094824-87ce5fd).
3. sigma = 0.1 [VERIFIED, one 32^3 box]: the full lattice (all gradients, both constraints, geodesic slicing) IS
   paper A's Langevin system with the noise on the proper-time clock, cell by cell: rel rms 1.5e-3, skewness
   0.552, 0.296, 0.198 at N_b = 4, 5, 6 on both sides (E-20261202-094824-87ce5fd).
4. Gradient part [VERIFIED, 32^3, sigma = 1 three seeds, 0.5, 0.1]: lowers the variance of dN by the first-order
   factor 1/1.45 and the skewness by 0.076, 0.049, 0.011 at N_b = 4, 5, 6 (sigma = 1); both scale as sigma^2
   (E-20261202-102004-0145499).
5. Completions of the noise [VERIFIED, 32^3, one box each; JUDGEMENT on what they mean]: at N_b = 6 the skewness is
   0.095 (multiplier 1), 0.198 (lattice level 0 = proper-time clock), 0.257 (paper A as printed), 0.315 (lattice
   level 2); the completion, not the long-wavelength approximation, sets the skewness here
   (E-20261202-102339-64b934b; decision 0069).
6. Floors (review B4) [VERIFIED]: one-box skewness sd 0.11 (32^3) to 0.03-0.055 (256^3) unpaired; 0.006-0.06 with
   the control variate skew(dN) - skew(W R); 0.0005-0.013 paired (E-20261202-092429-2dc065f,
   E-20261202-095654-b761307, E-20261202-102004-0145499). Smallest detectable differences: COMPARE.md 7.5.
7. Scouting read of an existing inflection run (task item 4; member M64U of E-20261123-020704-2b99463, run
   E-20261202-092915-727453e): no flagged cell, the separate-universe map agrees with the slice to 2e-7 after USR,
   the gradient form correlates 0.9994-1.0000 late, the scalar-shear term is 1e-7.
8. Card dump settings [VERIFIED, 32^3]: lean dumps at a cadence of 0.2 read dN like the full dump at 0.1 (cell
   rms <= 5e-5, skewness to 0.0015) but the lapse on slices N_b <= 4 only to 3 per cent of its spread
   (E-20261202-103103-d14ebee); CARDS.md sets the cadence per entry accordingly.
9. 64^3, sigma = 0.1 [VERIFIED, one box]: the lattice equals a3tau per cell to 1.5e-3 again; with the longer band
   the completions separate: skewness at N_b = 6 of -0.44 (m1), 0.151 (lattice), 0.446 (a3, paper A as printed)
   (E-20261202-104900-58222bd).
10. 64^3, sigma = 1 [VERIFIED, one box]: variance excess first order to 0.001 at N_b = 5, 6 (1.438 against
   linear_lw's 1.437 at N_b = 6); the gradient part of the skewness -0.090, -0.079, -0.023 at N_b = 4, 5, 6, larger
   than at 32^3 (E-20261202-112851-3a22a44, E-20261202-113208-f406dbc).
Open: the sigma = 1 offset (-0.03 to -0.045) of the control-variate mean against R2 (JOURNAL entry 12, cause not
established); no box above 64^3; `langevin_box.py` needs a chunked noise grid before 128^3 (13 GB at 128^3).

## Requests

- To the lead of Track E: enter the CARDS.md entries in order once its gate holds (left: item 6, a chunked noise
  grid in `langevin_box.py` before 128^3 and the nmax2 = 4096 modes before 256^3); none is entered by this helper (decision 0071 item 4,
  budget 0). State F11's skewness results with the decision-0069 qualifier and the completion spread of
  COMPARE.md 7.4; the sigma = 1 control-variate offset (JOURNAL entry 12) is open and blocks F11-c at sigma = 1.
- To core: nothing blocking. For information only: a fresh start refuses a command-line key that the deck does not
  hold, so level 2 needs `noise_mode_eq = mesh` in the deck (member P32N, first attempt; as documented in
  CLAUDE.md).
- To kb: none.
