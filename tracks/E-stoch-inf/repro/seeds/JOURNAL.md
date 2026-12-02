# JOURNAL of repro/seeds (Track E, batch 64): fifty more seeds for the early ultra-slow-roll widths of paper B

Paper B = P1 = arXiv:2512.14649 (`kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex`). The rows in
question: `../gaps/RESULTS.md` row B4c, P1's Fig. 4 (P1:458-463, file `256usr_back__Contrastfields.pdf`),
top panel (inflaton contrast delta phi/phi_b) and third panel (extrinsic-curvature contrast
delta K/K_b), 68 per cent contour, N = 1.5-2.3. Ruling: `coord/DECISIONS/0074-...md` item 6 (fifty
more seeds at 64 cells on processors approved). P1's values are the pixel readings of run
E-20261201-152248-5502b82 (`bands.json`, package tensor/audit_check), single comparison values,
divided by (2 pi)^(3/4) = 3.9686 (decision 0061 item 2); nothing read off a figure is stored here
as data.

## Entry 1 (2026-12-02 06:20 PST): set-up, reading and prediction, written before any run of this package

### What runs (exactly the deck and executable of the ten seeds)

The ten seeds of repro/gaps (U0 = seed 20261115, USF256's draws, and U1-U9 = 777001-777009; runs
E-20261201-152621-a6d5ea6 for U0-U2 on core-v0.10, E-20261202-090231-ad63ace, -092220-3f13620,
-094245-f5cf6c9 for U3-U9 on core-v0.12) all used:
- deck `tracks/E-stoch-inf/repro/scope/inputs/usr_paper.athinput` (sha256 b5504f1c...3017a), mode file
  `tracks/E-stoch-inf/usr/inputs/modes_usr_n256.txt` (sha256 5b1e0704...ecb8), command line
  `mesh/nx1..3=64 meshblock/nx1..3=64 scalar_field/noise_nmax2=256 scalar_field/noise_mode_file=<that>
  time/tlim=2.36 scalar_field/dump_magnitudes=false scalar_field/dump_constraints=false
  output1/dt=100.0 job/rng_seed=<seed>`, one core, `OMP_NUM_THREADS=1`;
- executable `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena` (sha256 c5445df4...3776, release
  core-v0.12 serial processor build) for U3-U9 (checked: `inputs.sha256` of the three runs).
  U0-U2 ran on core-v0.10 (`build_cpu_v10`); core-v0.11 and v0.12 change no output of a run
  without their options (CLAUDE.md, release lines).

The fifty new seeds (U10-U59, seeds 777010-777059, `inputs/seeds50.list`) run with the same
executable, the same command line and a LEAN copy of the deck, `inputs/usr_lean.athinput`, which
differs only in output: `<scalar_field> dump_vars = phi Pi K` (the dumps hold only the three
variables the reader uses; the key must be in the deck on a fresh start, multi_field.md section 2)
and no `<output1>` block (no restart file; `output1/dt=100.0` is dropped from the command line with
it). Ten dumps per seed (dump_dt of the deck), the two records and the ten `.modes` files are kept.
Script: `scripts/run_seeds.sh lean inputs/seeds50.list 6` (a pool of six one-core cases), one
registered run. Disk: about 6.3 MB per dump, about 65 MB per seed, about 3.3 GB for the fifty
(the ten seeds wrote 478 MB each with the full dumps and restart files).

### Byte check before the fifty (seed U3 = 777003 again)

- A (orig): `run_seeds.sh orig inputs/check.list`: the deck and command line of the ten seeds. Predicted:
  every file of the original U3 directory (10 dumps, 10 `.modes`, `usr.sf.hst`, `usr.sf.con.hst`,
  2 restart files and their `.sf` companions) byte-identical; `athena.out` identical without the
  wall-clock fields. Refuted by any differing byte.
- B (lean): `run_seeds.sh lean inputs/check.list`: predicted `usr.sf.hst`, `usr.sf.con.hst` and the ten
  `.modes` byte-identical to the original U3, each dump with the same time and cycle, exactly the
  variables phi, Pi, K, every array equal bit for bit to the original's, the reader's half-widths
  identical, and no restart file. Refuted by any difference; then the fifty do not run on the lean
  deck (they would run on the original deck instead, with the restart files).
- Judged by `scripts/bytecheck.py` (registered).

### The reading (the same reader, the same times, the same comparison values)

`scripts/seeds60.py` (to be written; it imports `../gaps/scripts/seeds.py`'s helpers unchanged where it
can): the audit check's reader `tensor/audit_check/amp_rows.py` (Dump, contrast, half68 =
(P84.13 - P15.87)/2, con_record, efolds_at) unchanged, over dumps 0-9 of each of the 60 seeds
(the ten of repro/gaps, from their original directories, and the fifty new). The early USR rows of
B4c, as repro/gaps read them (seeds.json of run E-20261202-102406-c8cbd5b): delta phi/phi_b at dumps
7, 8, 9 (N = 1.81, 2.07, 2.31) against P1 (pixel) at N = 1.73, 2.00, 2.30, and delta K/K_b at dumps
6, 7 (N = 1.55, 1.81) against P1 at N = 1.55, 1.80, each P1 value divided by (2 pi)^(3/4). The
primary row is delta phi/phi_b at N = 2.07 (P1 2.066e-5 at N = 2.00, / 3.9686 = 5.207e-6).

Joint statistic (P1's five values come from ONE realisation, read off one figure): per seed
J = mean over the five rows of ln(w_row / m_row), m_row the median of the row over the ten old seeds
(fixed now, `predict.json`); for P1 the same with P1's values: J0 = -0.182.

### Decision rule (stated before the runs)

Under H0, "P1's run is one more draw of the ensemble of our runs, and the factor (2 pi)^(3/4) maps
it to ours", P1's value and our seeds are exchangeable, so the count r of seeds below P1's value is
uniform. The ten old seeds raised the question (P1 below all ten), so the TEST uses the fifty new
seeds only; the sixty are reported as the description. r = number of the fifty new seeds whose value
lies below P1's; two-sided rank p-value p = 2 min(r + 1, 51 - r)/51.
- r = 0 (P1 below all fifty; p = 0.039): **not reproduced** at the 5 per cent level, two-sided: P1's
  early widths lie outside the realisation scatter of our ensemble; the realisation does not explain
  them.
- r = 1 (p = 0.078): **undecided**; what would decide is said in the outcome (more seeds, or the
  Gaussian-field tail below).
- r >= 2 (p >= 0.118): **reproduced within the realisation scatter**.
The verdict is made on J (the joint statement) and stated for every row; since the rows are one
realisation, rows are not counted as independent tests. It must also hold at the two ends of the
factor measured on the many-mode rows (P1/ours from 3.89 to 4.06, repro/gaps entry 2): if r crosses
a class boundary within that range, the verdict is "undecided (factor)". Every fraction below P1's
value is given with its Clopper-Pearson 95 per cent interval, over the fifty and over the sixty.

### Prediction (numbers: run E-20261202-141747-abd1a02, `predict.json`, from the ten old seeds only)

What the ten seeds say:
- Rows (P1/(2 pi)^(3/4); ten-seed mean, sd, min): delta phi at 1.81: 4.74e-6; 6.23e-6, 0.94e-6,
  5.45e-6. At 2.07 (primary): 5.21e-6; 6.55e-6, 0.94e-6, 5.80e-6. At 2.31: 5.00e-6; 6.18e-6,
  0.87e-6, 5.50e-6. delta K at 1.55: 2.29e-7; 3.04e-7, 0.54e-7, 2.59e-7. At 1.81: 2.38e-7; 3.06e-7,
  0.50e-7, 2.65e-7. J0 = -0.182 against the ten-seed J: mean 0.058, sd 0.143, min -0.068 (z = -1.68).
- The rows are one statistic: the correlation of ln w between any two rows over the ten seeds is
  at least 0.994. So the joint rank and the row ranks will agree within a seed or two.
- Under H0 with the ten old seeds all above P1, r over the fifty is beta-binomial(50, 1, 11):
  P(r = 0) = 0.18, P(r = 1) = 0.15, P(r >= 2) = 0.67, mean 4.2.
- A gamma law fitted by moments to w^2 of the ten seeds (w^2 a weighted sum of squared Gaussian
  amplitudes) puts 6.9-10.5 per cent of the law below P1's values (rows), so 3.4-5.2 of the fifty
  expected below, P(r = 0) = 0.004-0.03, and a sixty-seed minimum near 4.3e-6 for the primary row.

My prediction [JUDGEMENT]: the gamma fit overstates the lower tail. The ten seeds are eight in a tight
core (delta phi at 2.07: 5.80-6.76e-6, about +-8 per cent) and two above (U6 7.8e-6, U0 8.6e-6): the
widths behave like a nearly fixed sum over many modes plus a right tail from the few lowest modes,
which bounds the lower tail more sharply than a gamma law of the same variance. I predict:
- the sixty-seed distribution of delta phi at N = 2.07 has mean 6.4e-6 to 6.7e-6, sd 0.7e-6 to
  1.0e-6, positive skewness, and its minimum between 5.3e-6 and 5.8e-6, i.e. above P1's 5.21e-6;
- r = 0 or 1 for J and for every row (most likely 0 for the primary row): the verdict "not
  reproduced" (r = 0) or "undecided" (r = 1);
- REFUTED if r >= 3 for J or for the primary row (then P1's value is in the lower tail of an
  ordinary draw, and the realisation explains the early-USR deficit), or if the sixty-seed mean of
  the primary row leaves 6.2e-6 to 6.9e-6 (then the ten seeds were not representative).
- The ratio delta phi/delta K at N = 1.81 keeps a seed-to-seed spread near 1.2 per cent over sixty
  (both widths carry the same lowest modes), and the time of the delta K maximum stays on dump 6 or
  7 for every seed, the higher seeds on dump 6.

A Gaussian-field tail estimate (the shell power of delta phi/phi_b at N = 2.07 averaged over the
seeds, random Gaussian amplitudes, the same half68 reading) is to be written as entry 2 before the
fifty start, with its own prediction, so that a p-value below 1/51 can be stated if r = 0.

## Entry 2 (2026-12-02 06:45 PST): Gaussian-field tail, a second prediction, before the fifty start

Run E-20261202-142107-4194f4f (`scripts/grf_tail.py`, `results/grf_10.json`; 1 core, 16 min): the shell
power of each row's contrast field measured on the ten old seeds' dumps, 8000 Gaussian realisations
drawn with it (the five rows from one white noise, so J too), the run's half68 reading; bootstrap of
the ten seeds (20 x 800) for the spread of the tail probability. It is a semi-analytic model of the
ensemble at linear order, not a simulation: shell-averaged power, rows coherent [JUDGEMENT].

What it gives:
- Primary row (delta phi at 2.07): emulated mean 6.55e-6 (seeds 6.55e-6), sd 0.62e-6, 1st and 5th
  percentiles 5.38e-6 and 5.65e-6; P(w < P1/(2 pi)^(3/4) = 5.21e-6) = 0.0028 (bootstrap 10-90 per cent:
  0 to 0.0064); expected minimum of sixty draws 5.39e-6.
- Other rows: P(w < P1's) = 0.0004 (delta phi 1.81), 0.0039 (2.31), 0.0051 (delta K 1.55), 0.0045
  (1.81); J: 0.0030 (bootstrap 90th percentile 0.0064). Emulated correlation of ln w between rows
  0.992-0.999, as the seeds' (>= 0.994).
- A tension inside the prediction: the emulated sd (0.62e-6) is two thirds of the ten seeds' sd
  (0.94e-6), which rests on the two high seeds U0 (8.6e-6) and U6 (7.8e-6). Either those two are a
  fluctuation of the upper tail, or the ensemble has a heavier upper tail than a Gaussian field with
  the mean shell power has.

Prediction from it (refutable by the fifty):
- If the emulator holds: r = 0 for the primary row with probability 0.87 and for J with 0.86
  ((1 - q)^50); expected r over all rows 0.02-0.26. The sixty-seed minimum of the primary row near
  5.4e-6.
- Test of the emulator itself, decided before it is used: it is accepted if the sd of the fifty new
  seeds lies inside the 2.5-97.5 per cent range of the sd of fifty emulated draws (computed in the
  reading run) and a two-sample KS test of the fifty against the emulated sample gives p > 0.01; else
  it is refuted and its tail probability is not quoted as a p-value (the rank test stands alone).
- If accepted and r = 0, the decision rule's rank p-value (0.039) is the verdict's number and the
  emulated tail probability (with its bootstrap band) is quoted beside it as the model estimate.

## Entry 3 (2026-12-02 06:56 PST): outcome of the byte checks A and B; the fifty start

Runs: A E-20261202-141901-ee9437a (orig), B E-20261202-141924-d80f37f (lean), one core each, 35 min
each; judged by E-20261202-145446-a2ff8e4 (`results/bytecheck.json`; the first judging run,
E-20261202-145427-e3bf353, failed writing numpy booleans to JSON and is on record as failed).
- A HELD: all 27 files of the original U3 directory (E-20261202-090231-ad63ace/U3: 10 dumps, 10 `.modes`,
  both records, two restart files and their `.sf` companions) are byte-identical; `athena.out` is
  identical without its wall-clock fields. Release core-v0.12 on this machine reproduces seed U3 of
  repro/gaps byte for byte.
- B HELD: `usr.sf.hst`, `usr.sf.con.hst` and the ten `.modes` files byte-identical; each of the ten
  dumps has the original's time and cycle, exactly the variables phi, Pi, K, every array equal bit
  for bit, the reader's half-widths identical; no restart file. 63.4 MB per seed against 500 MB.
So the fifty run on the lean deck. Started now: `run_seeds.sh lean inputs/seeds50.list 6`, one
registered run, six cores.
