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

## Entry 4 (2026-12-02 12:30 PST): outcome. Sixty seeds; P1's early widths lie below all of them

Runs: the fifty seeds E-20261202-145502-9471150 (U10-U59, six at a time, 14:55-20:01 UTC, about 30.5
core-hours, 34-35 core-minutes per seed, every exit 0, 10 dumps each, 3.17 GB); the reading over sixty
seeds E-20261202-200154-f31d3d2 (the decision-rule run, with the entry-2 test); the Gaussian field
refitted on sixty seeds E-20261202-200120-0032b06; the final reading with both fields, whose rows and J
equal the first reading's, E-20261202-201630-d56be7c (`results/seeds60.json`, `fig/fig_seeds60.png`,
`fig/fig_rows60.png`, both looked at). No restart file was written; nothing was deleted.

The sixty-seed distributions [VERIFIED for our runs]:

| row (N; P1 read at N) | mean | sd | median | min (seed) | P1/(2 pi)^(3/4) | over median | over min | z |
|---|---|---|---|---|---|---|---|---|
| delta phi 1.81 (1.73) | 6.38e-6 | 0.76e-6 | 6.22e-6 | 5.19e-6 (U22) | 4.74e-6 | 0.762 | 0.914 | -2.16 |
| delta phi 2.07 (2.00), primary | 6.71e-6 | 0.76e-6 | 6.55e-6 | 5.50e-6 (U51) | 5.21e-6 | 0.795 | 0.947 | -1.99 |
| delta phi 2.31 (2.30) | 6.33e-6 | 0.70e-6 | 6.15e-6 | 5.21e-6 (U51) | 5.00e-6 | 0.814 | 0.960 | -1.90 |
| delta K 1.55 (1.55) | 3.15e-7 | 0.45e-7 | 3.09e-7 | 2.47e-7 (U22) | 2.29e-7 | 0.742 | 0.928 | -1.92 |
| delta K 1.81 (1.80) | 3.15e-7 | 0.40e-7 | 3.06e-7 | 2.52e-7 (U22) | 2.38e-7 | 0.778 | 0.942 | -1.90 |

Skewness 0.47-0.52 in every row; the old ten and the new fifty agree (two-sample KS p = 0.20-0.25; new
fifty: primary row mean 6.75e-6, sd 0.72e-6). The joint statistic J over sixty: mean 0.087, sd 0.120,
min -0.111 (U22); P1's J0 = -0.182 (-0.162 at the factor 3.89, -0.205 at 4.06).

Decision rule of entry 1: r (new seeds below P1) = 0 of 50 for J and for each of the five rows, at the
factors 3.89, 3.969 and 4.06 alike; two-sided rank p = 0.039; fraction below P1 with Clopper-Pearson 95
per cent interval [0, 0.071] over the fifty and [0, 0.060] over the sixty (rank p over sixty 0.033).
VERDICT: **not reproduced within the realisation scatter**: P1's early USR widths, divided by
(2 pi)^(3/4), lie below every one of sixty realisations in each early row and jointly, 4 to 9 per cent
below the lowest and a fifth to a quarter below the median. The joint statement is the right one: the
five rows are one statistic of a realisation (smallest correlation of ln w between two rows over the
sixty seeds 0.9937), and P1's five values come from one figure of one run, so they are one draw, not
five; its J lies below all sixty, 0.071 below the lowest (0.051 at the factor 3.89).

Entry 2's Gaussian field: its test held for every row and J (sd of the fifty new seeds inside the
2.5-97.5 per cent range of fifty emulated draws, e.g. primary 0.72e-6 in [0.48, 0.76]e-6, near the top;
KS p of the fifty against the emulated sample 0.059-0.091 for the rows, 0.077 for J, all above 0.01), so
it is quoted: with the ten seeds' power, P(w < P1) = 0.0028 (primary) and 0.0030 (J); refitted on the
sixty seeds' power (E-20261202-200120-0032b06, KS p against the sixty 0.25-0.37), 0.0009 (primary;
bootstrap 10-90 per cent 0 to 0.0026) and 0.0011 (J; 0 to 0.0038), 0.0001-0.0023 over the rows. The
field is somewhat narrower than the seeds (sd 0.67e-6 against 0.76e-6 for the primary row) with the mean
right to 0.3 per cent [JUDGEMENT: a narrower law puts less weight in its tails, so the model's tail
probability is if anything too small; the rank test, which assumes nothing about the law, gives 0.039
and is the verdict's number; the model only says the value is far into the tail, not at its edge].

Predictions of entry 1, judged:
- Sixty-seed primary row: mean predicted 6.4-6.7e-6, observed 6.71e-6: FAILED by a hair as written (the
  refutation bound 6.2-6.9e-6 held); sd 0.7-1.0e-6: held (0.76e-6); positive skew: held (0.50); minimum
  5.3-5.8e-6, above P1's 5.21e-6: held (5.50e-6).
- r = 0 or 1 for J and every row, most likely 0: held (0 everywhere). Not refuted (r >= 3 never seen).
- Ratio delta phi/delta K at 1.81 with a spread near 1.2 per cent: held (20.29, 1.17 per cent; P1 19.94,
  1.7 per cent below our mean, 1.5 spreads).
- delta K maximum on dump 6 or 7 for every seed, the higher seeds on dump 6: held (29 on dump 6, 31 on
  dump 7; the dump-6 seeds have a mean rank 42.8 of 60 in the primary row). P1's peak near 1.75-1.8 (read)
  is where 31 of our 60 put it: the peak time is not a discriminator.
- The gamma law fitted to the ten seeds (3.4-5.2 of fifty expected below P1): refuted, as judged in
  entry 1: it put 9 per cent of the law below P1 where the fifty put none (P(r = 0) = 0.009 under it).
- The ten seeds' sd (0.94e-6) was high: the sixty give 0.76e-6; the two high old seeds U0 and U6 are the
  top of a right tail, not a sign of a wider law.

What the outcome means [JUDGEMENT]: the realisation does not explain the early deficit. After the factor
P1's early widths are 0.74-0.81 of our median, i.e. P1 (pixel) over our median is 2.95-3.23 at N =
1.5-2.3 against 3.9-4.06 for the many-mode late USR rows (repro/gaps entry 2). Something in P1's set-up
changes the first modes to enter by about a fifth in amplitude relative to the later ones. Two candidates,
neither tested here: P1's initial slice (P1:488 item iii, the procedure of its ref. Launay2025) is not
ours, and the early widths carry the first modes whose amplitude the slice sets; or the prefactor
behind the factor differs between P1's initial draw (P1:487 item ii) and its sources. What would decide:
our deck with the kicks off (`noise_kick_pi/k/a = false`), one 64^3 run of 35 core-minutes, gives the
share of the early width that our initial slice carries, which says how large a slice difference would
have to be; a run with P1's slice procedure is core work; the prefactors only the authors can state.

Patches (not applied; this package may not write `../gaps/` or `../note/`): `patches/RESULTS_B4c.patch`
(row B4c and the B4c bullet of `../gaps/RESULTS.md`, against b6529cafb), `patches/note_B4c.patch`
(the one-point paragraph, the Discussion sentence and the table row of `../note/manuscript/main.tex`,
against e58320967; both `git apply --check` clean), `patches/ledger_rows_seeds.csv` (the new numbers with
their runs). The note with the patch compiled in a scratch copy (`scratch/E-stoch-inf/tmp/seeds_note/`):
44 pages, no undefined reference, no overfull box; page 25 (Table IV) looked at, the row fits.

## Entry 5 (2026-12-02 14:15 PST, the lead of batch 70): the member with the kicks off, prediction before the run

Decision 0079 item 4 approves one 64^3 run of this deck with the kicks off (35 core-minutes). Seed U3 (777003), the
lean deck `inputs/usr_lean.athinput` with `scalar_field/noise_kick_pi=false noise_kick_k=false noise_kick_a=false`,
release core-v0.12 serial build, `scripts/run_kickoff.sh`; read with `scripts/kickoff_read.py` (the package's reader
`read_case` of seeds60.py: amp_rows half68 of the contrast) against U3 of check B (run E-20261202-141924-d80f37f,
the same deck and seed with the kicks on). Quantity: the share of the early width our initial slice carries,
w_off/w_on per row and dump, and its square (the variance share; the slice and the kicks use one draw per mode,
so on - off is not the kicks' own variance: the first shell adds coherently).

Prediction [JUDGEMENT, from the slice formula of coord/INTERFACES/scalar_field_2.md: W = (1 + tanh[s ln(sigma a H/k)])/2,
s = 5, sigma a H = 1 at t = 0 and k = |n| in the box 2 pi/sigma, so W = 0.5 on the first shell, 0.03 on |n| = sqrt 2
and less above; free massless modes with |u|^2 ~ (1 + (k/aH)^2)/k^3; lattice sum over |n| <= 16]: the slice carries
a variance share of 0.058 at N = 1.55, 0.050 at 1.81, 0.045 at 2.07, 0.041 at 2.31, i.e. w_off/w_on 0.24, 0.22, 0.21,
0.20 for delta phi/phi_b; for one seed the share moves with that seed's first-shell draws, so I expect 0.12 to 0.35
for the delta phi rows. For delta K/K_b the share is smaller (delta K follows delta rho, which sits in the modes near
the window at the time, and the slice's modes have left it): below 0.2 at N = 1.55 and 1.81. Refuted if w_off/w_on
exceeds 0.5 in a delta phi row (the slice would then carry more than a quarter of the early variance).

What it decides: P1's early widths over our median are 0.74-0.81 (entry 4), a variance deficit of 0.34-0.42 that
falls with N toward the late many-mode rows. The slice holds the first shell with weight w0 = 0.5 and the kicks add
the remaining 1 - w0 with the same draw, so the first shell carries s_v/w0^2 = 4 s_v of the early variance. Any change
of the initial slice alone, its procedure (P1:488 item iii) or a prefactor of its draw (P1:487 item ii), changes only
that shell's amplitude: an absent slice removes 3 s_v, an independent draw 2 s_v, a slice of opposite sign 4 s_v (the
whole shell). If s_v is near 0.05, the largest of these is about 0.18-0.2 of the variance at N = 2, short of the deficit
of 0.37: then neither candidate in that form can produce it alone, and the deficit sits in the early kicks or in the
content of the early box (the modes and window at the start), which this run cannot separate.

## Entry 6 (2026-12-02 14:37 PST, the lead of batch 70): outcome of the kicks-off member. Prediction of entry 5 REFUTED

Runs: the member E-20261202-220138-4a0a2fc (U3off, 33 min on one core, exit 0, 10 dumps, 63 MB); the reading
E-20261202-223439-5aec2b8 and again, with panel (b) redrawn as the slice's own share,
E-20261202-223600-c76996d (`results/kickoff.json`, `fig/fig_kickoff.png`, looked at). Reference: U3 with the kicks on
from check B (E-20261202-141924-d80f37f), the same deck, seed and build.

| row (N) | w_off/w_on | slice's own variance share | P1 over our median | P1's variance deficit |
|---|---|---|---|---|
| delta phi 1.81 | 0.720 | 0.518 | 0.762 | 0.420 |
| delta phi 2.07 (primary) | 0.708 | 0.502 | 0.795 | 0.367 |
| delta phi 2.31 | 0.697 | 0.485 | 0.814 | 0.337 |
| delta K 1.55 | 0.778 | 0.605 | 0.742 | 0.449 |
| delta K 1.81 | 0.739 | 0.546 | 0.778 | 0.395 |

Over the run (panel a): delta phi/phi_b off/on is 1.02 at N = 0.27 and 0.54, then falls monotonically to 0.70 at 2.31;
delta K/K_b follows it from N = 0.5 on; delta Pi/Pi_b off/on dips to 0.002 at N = 1.55 (the slice's momentum passes
through zero there) and recovers to 0.55.

Judged: entry 5 predicted w_off/w_on 0.20-0.24 (0.12-0.35 for one seed) and named > 0.5 as the refutation: measured
0.70-0.78 in every early row: REFUTED, by a factor of ten in the variance share. My lattice estimate (flat field
spectrum, the slice holding the first shell at W = 0.5 and the rest of the box at W < 0.03) does not describe this
slice; the dashed curve of panel (a) is that estimate. What makes the slice carry half the early variance is not
measured here (no cause named) [the slice formula, the early spectrum of this potential and the growth of the slice's
modes are the places to look; a run in which the answer could fail: the same member with slice_window = false and
with sigma halved].

What it says about the two candidates of entry 4 [JUDGEMENT on a measured basis]: our initial slice carries 49-60 per
cent of the early variance (the kicks the rest, coherently with it), more than P1's early deficit of 34-45 per cent
in every row, and the two fall together with N (share 0.52 -> 0.49, deficit 0.42 -> 0.34 for delta phi). A slice
smaller than ours (P1's procedure, P1:488 item iii) or a smaller prefactor on its initial draw than on its sources
(P1:487 item ii) is therefore large enough to produce the deficit, and the deficit should vanish where the slice's
share does, as it does on the late many-mode rows (factor 3.89-4.06, repro/gaps entry 2). Neither candidate is
excluded and the run cannot separate them (both act through the slice's amplitude). The cause stays open; the
early-width row of the note keeps "not reproduced within the realisation scatter" and gains the sentence that our
initial slice carries about half of the early variance (this run), so that a difference in the initial slice is a
candidate of sufficient size.
