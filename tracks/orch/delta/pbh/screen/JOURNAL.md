# Journal of the seed screen (DESIGN.md section 13.2)

Worktree `wt/pbh-screen`, branch `delta/pbh-screen` (from `delta/port` 29c6abf92). Owner id of the runs: orch.
Every test has its prediction and pass criterion here BEFORE it runs; outcomes follow, failures included.
Nothing is computed on the login node: steps of the processor lane (`LANE_cpuint`) and of the A100 lane
(`LANE_a100int`, one or two cards, pinned, after `nvidia-smi`).

## 2026-12-04 08:50 CST, entry 0: set-up, sources, what a seed draws

- Files here: `screen.py` (set-up from deck and shell-factor file, reference route, batched route, chunks, merge,
  strata), `fastdraws.py` (the twin's `normal2` as one numba kernel for processors and for a card), `bitexact.py`
  (test S1), `test1e6.py` (test S2), `timing.py` (test S3), `run_step.sh` (the Python that has torch and numba),
  `run_deck.sh` (a run of the deck with the release build). Reused, not copied: `analysis/make_shift.py`
  (`mode_set`, `shift_table`, `per_mode`), `analysis/weights.py` (`draws_twin`, `nu_field`, `draws_numpy`),
  `analysis/peaks.py` (Bardeen et al. number of maxima, lattice clipping), `python/nrpic/{rng,scalar_field,
  sf_tt2,sf_tt2_mean,figstyle}.py`.
- What a seed draws [read: `tracks/core/interfaces/noise_draws.md` sections 2, 4; `rng_6.2_noise_draws.md`;
  `python/nrpic/rng.py`; `scalar_field.py mode_alpha`]: with `noise = mukhanov_sasaki`, `noise_draws =
  independent`, for every wave vector n of the hemisphere with 0 < |n|^2 <= `noise_nmax2` two calls of the
  generator: key (seed, stream = 3 << 32 | 2^16 | dof), counter (entity of n, 0, step 0, draw 0 | kind normal |
  block), dof 0 for A_n = (z1 + i z2)/sqrt 2 and dof 256 for B_n. ONE epoch: the step word is 0, the amplitudes
  are frozen, the slice and every kick use the same A, B (the `.modes` header says "alpha epoch 0"). The seed is
  a 64-bit unsigned integer read from the text of `<job> rng_seed` (`utils/rng.hpp` line 306), so 1e10 seeds
  are available; the test S1 includes seeds above 2^32 and near 2^64.
- The `.modes` record does NOT hold the draws: its rows are per SHELL (n2, Re R, Im R, Re dR, Im dR, Re shell,
  Im shell: the lockstep mode function and the kick's shell factor). The brief's "amplitudes the code dumps" do
  not exist as a file; the draws of a run are recovered from the Fourier coefficients of its initial slice
  (entry 1). What the `.modes` record is good for here: the lockstep R_q at the reading time, i.e. the shell
  factor of the collective variable (DESIGN 3.2).
- Collective variable of the screen: nu_x of (3.1) with the table of `make_shift.shift_table`. Two inputs decide
  it and are parameters: the kernel (`one`: one-point zeta_lin, the CV of I3; `gbar` with r_0) and the file of
  the shell factor X_q (rows n2 Re Im): the deck's mode file (R at N*) or a `.modes` record at N_f with
  `--sign -1` (zeta = -R, DESIGN 3.2 [TO VERIFY, I2]). A wrong sign turns maxima into minima: nu -> -nu. The
  ensemble is the same, the selected seeds are not. Therefore every record holds both tails (smax = max nu,
  smin = max(-nu), each with its cell and its second separated maximum); the screen of the other sign is the
  same file read the other way, and no rescreening follows when I2 settles the sign.
- Grid: `weights.nu_field` index j is x_c + j h with x_c the lower corner of the box (S6's default centre): cell
  CORNERS. `python/nrpic/scalar_field.py analyse/synthesise` put the code's fields at (j + 1/2) h with the phase
  exp(i pi sum n / N); the coefficient c_n is that of exp(i k.(x - x_corner)). So nu_field without that phase is
  the field at the corners. Consistent with DESIGN section 14 item 4.
- Environment. The harness `.venv` has numpy and scipy only. `pytorch-conda/2.8` (Python 3.11, numpy 2.2.6,
  scipy 1.16.1, torch 2.8.0+cu128, numba 0.61.2; no cupy) is used through its interpreter
  `/sw/rh9.4/user/python/conda-env/pytorch-2.8-cu128/bin/python` (`run_step.sh`); nothing is installed anywhere.
  Found on the way: (1) numba's CUDA binding ends in a segmentation fault on these nodes as soon as a context
  exists (the driver call `cuCtxGetDevice` through ctypes; node driver CUDA 13.2); `fastdraws._patch_numba_context`
  replaces that one method (answer: card 0, a step sees one card) and refuses several cards; `cuCtxSynchronize`
  of numba also fails (error 709), torch's is used. (2) the first crash wrote an 800 MB core file into the main
  checkout; I removed it (my own file) and `run_step.sh` sets `ulimit -c 0`. (3) a probe file of mine,
  `scratch/orch/tmp/nbprobe.py`, is left (a removal inside a compound command was refused by the session's
  safety check); harmless, to be deleted by hand.
- Iteration steps so far (unregistered, no number of them is reported as a result): `probe.py` (kernel against
  `rng.normal2` for 7 seeds x 4913 wave vectors x 2 dof on processors and on gpua100 card 0: bits equal);
  `screen.py one` for seed 20261115 and a 16384-seed smoke on 8 cores with the deck's own mode file (N*): self
  check passed (max |nu - reference| 1.8e-15), 1.1e3 seeds/s at batch 2048, largest smax of the two chunks 5.71
  and 5.31. I have seen no histogram.

## 2026-12-04 08:50 CST, entry 1: prediction P-S1 (the draws of the screen are the draws of the released code)

Test `bitexact.py`: runs of `problems/scalar/usr_stochastic_draws.athinput` (32^3, noise_nmax2 = 64, 1054 wave
vectors in 54 shells) with the release processor build `.work/build_cpu_v13` and the release card build
`.work/build_gpu_v13`, `time/nlim=1`, seeds 20261115 (the deck's), 7, 2^32 + 5, 1e13 + 123 (the range of the
screens), 2^64 - 59; each with `problem/slice_window = false` (every mode at full size on the slice) and as the
deck is (`true`). From the dump of cycle 0: c^phi_n, c^Pi_n (`scalar_field.analyse`); with the slice's transfer
functions f, p (`sf_tt2_mean.Transfer`) the two draws follow from two complex equations per wave vector (formula
in the header of `bitexact.py`). "Bit-exact" cannot be shown through a synthesised field; what can be shown is
agreement to the rounding of synthesis and analysis, against controls that fail at order one. Why the window
matters: with the window on, the coefficients of the shell q on the slice carry the factor of the tanh window,
about q^-10 (1e-9 at q = 8), so those shells are read back from numbers at the rounding level of the largest
coefficient; core's T2 ("1.3e-10 of the largest coefficient") did not test them either.

P-S1, each clause separately:
(a) window off: max over wave vectors of |A - A_twin|, |B - B_twin| below 1e-8 for every seed and both builds
    (I expect 1e-12 to 1e-10: rounding 1e-16 times the conditioning |f||p|/|det| of the 2 x 2 system and the
    dynamic range of the coefficients);
(b) controls: against the twin of seed + 1 and against the twin with A and B exchanged the same maximum is above
    1 (order one), every run;
(c) window off: nu_x of the recovered amplitudes equals nu_x of the twin within 1e-8 at every cell, and the
    arg-max cell is the same; s to 1e-8;
(d) the batched route (numba kernel + real FFT) equals the twin's nu within 1e-11, and its normals are the
    twin's bit for bit (`screen.self_check`, which every run repeats);
(e) the deck as it is (window on): shells with n2 <= 4 within 1e-8; the higher shells are RECORDED per shell
    (expected to degrade as q^10, to order one at the top: not a failure of the draws but of the reading).
Recorded without criterion: the slices of the two builds against each other; core's T2 numbers.
Refuted by: (a) or (c) above 1e-8 for any seed (in particular one of the large seeds: a 64-bit path that differs
between the code's parser and the twin), a control that does not fail, or a batched normal that differs in a bit.

## 2026-12-04 08:50 CST, entry 2: prediction P-S3 (timing; hardware)

Measured with `timing.py` on the M0 deck (32^3 cells, 1054 wave vectors: 4216 normals and one 32^3 real FFT
per seed), registered. Known before the run: the probe gave 6 to 7e6 generator calls per second per core
(2108 calls per seed: 3e3 seeds/s/core for the draws alone) and the 8-core smoke gave 1.1e3 seeds/s at batch
2048, i.e. 140 seeds/s per core: the FFT and the passes over 0.5 GB batches, not the draws, were the cost.
P-S3:
(a) processors, one core, batch tuned to the cache (32 to 256 seeds): 800 to 2500 seeds/s per core; a node of 64
    cores at most 1e5 seeds/s;
(b) one A100: 1e5 to 1e6 seeds/s (the FFT bound: 3e4 points per seed, a card transforms 1e10 or more points per
    second in double precision; the draws at above 1e9 calls/s are not the bound);
(c) ratio card to core at least 100;
(d) the reference route (twin + `weights.nu_field`, numpy): 100 to 400 seeds/s per core.
Consequence if (b) and (c) hold: screens run on cards; 1e8 seeds in under 20 card-minutes, 1e10 in under 30
card-hours. If (b) fails by a decade (1e4/s): 1e8 is 3 card-hours, 1e10 needs batch jobs of 300 card-hours and
the kernel would have to move the FFT off torch.
The same table for the I3 set-up (128^3, noise_nmax2 = 1024: 68 600 wave vectors, 2.1e6 cells per seed) is
measured with a synthetic shell table if no mode file with 3 200 shells exists on this branch; expectation: 64
times fewer seeds per second than at 32^3 (the cost is per cell).

## 2026-12-04 08:50 CST, entry 3: prediction P-S2 (1e6 seeds: histogram of s against the Gaussian field)

Set-up: M0 deck, kernel `one`, shell factor = lockstep R_q of the `.modes` record at the end of a run of the deck
(t = 10.5, registered run of entry 4), sign -1; seeds 10^13 to 10^13 + 2^20 - 1 (1 048 576), every record kept;
16 chunks of 65 536. Compared by `test1e6.py`. What I have seen that bears on it: the two chunk maxima of the
smoke (5.71, 5.31 in 2 x 8192 seeds, with the OTHER shell factor, N*), nothing of this table.
Hand estimate, written before any number of the table exists [ESTIMATE]: high-peak limit of Bardeen et al.,
N(> nu) = V (<k^2>/3)^(3/2) (nu^2 - 1) exp(-nu^2/2)/(2 pi)^2; if the end-time spectrum is blue (k^4, weight at
|n| = 7 to 8), <k^2> is about 45 and N(> nu) = 3.6e2 (nu^2 - 1) e^(-nu^2/2): 1.8 at 4, 0.032 at 5, 1.9e-4 at 6,
4e-7 at 7. If it is as red as the N* table, several times fewer.
P-S2:
(a) exact identities (they test the draws, the table's normalisation and the transform, no approximation):
    cells with nu > 3, 4, 5 and with nu < -3, -4, -5 per seed equal N_x Q(nu) (44.23, 1.0378, 9.39e-3 for
    N_x = 32768), the variance of nu over all cells and at the centre equals 1, the mean at the centre 0: each
    within 4 standard errors, the error from the scatter of the 16 chunks;
(b) Gaussian-field expectation: P(s > nu), both tails together, over 1 - exp(-N_lattice(> nu)) with
    N_lattice the Bardeen et al. number above nu + dnu (`peaks.lattice_clip_dnu`, as phase A used it), at
    nu = 4.5, 5.0, 5.5: between 0.75 and 1.25 (plus 3 standard errors). Phase A found 0.98 with and 0.8 without
    the clipping at four cells per shortest wavelength, which is this deck's ratio (n_max = N/4); the estimate of
    the clipping is crude, hence the 25 per cent. The ratio to the continuum number is not above 1;
(c) brute force: 200 000 fields with numpy's generator through `weights.draws_numpy` + `weights.nu_field`:
    two-sample chi-square of the histograms (bins of 0.1) with p > 1e-3 for both tails of the screen, and the tail
    fractions at 4.5 and 5.0 within 3 combined standard errors;
(d) symmetry: the histograms of smax and smin agree (chi-square p > 1e-3);
(e) recorded, no criterion: the largest s of 1e6 seeds (hand estimate: 6.5 to 7.0 for a blue spectrum, 6.0 to
    6.5 for a red one), corr(smax, smin), the fraction of seeds with a second separated maximum above 4.
Refuted by: any of (a) (that would be a wrong draw key, a wrong normalisation or a wrong placement in the
transform); (c) or (d) (the twin's draws are not fair, or the two routes differ); (b) tests the peak formula
with its crude clipping more than the screen, and a failure there with (a), (c), (d) holding is recorded as the
formula's.

## 2026-12-04 09:10 CST, entry 4: outcomes of P-S1 (processor build), P-S3 (processors), P-S2

Registered runs (all scouting, G0, from the main checkout inside steps of the processor lane 24976152, cn137;
scripts of this branch at fa0821ec3 plus the path fix noted below):

| Run | What | Exit |
|---|---|---|
| orch-20261204-145303-29c6abf | M0 deck to t = 10.5, release processor build, 214 cycles, 475 s: `.modes` records 0 to 21 | 0 |
| orch-20261204-145337-c7ed690 | S1, first attempt: VOID, my mistake (looked for the build inside the worktree); no number | 1 |
| orch-20261204-145405-03b1401 | S1, processor build, 5 seeds x window off/on | 1 (clause (e)) |
| orch-20261204-145522-c7b7ac9 | S3 on processors | 0 |
| orch-20261204-150155-5a4275b | S2 part 1: screen of 2^20 seeds from 1e13, every record kept | 0 |
| orch-20261204-150555-7fa63e1 | S2 part 2: the comparison and the figure | 1 (clause (b)) |

The shell factor of the screens: `inputs/m0_usr32_t10.5.modes`, a copy of `usr.sf.00021.modes` of the first run
(sha256 bc7bb68a...58aeb6; time 10.5, ln a = 10.06, eps1 = 1.0e-12; |R_q| from 1.42e-2 at n2 = 1 to 1.9e-2: nearly
the same for every shell, with dR/R of 7e-5 per unit time: frozen), sign -1. With the kernel `one` the screen's
field is therefore close to band-limited white noise: gamma = 0.930, R_* = 1.30 CELLS, 242 maxima per box.

**P-S1.** (a) HOLDS: window off, all five seeds, max |dA|, |dB| = 0.9e-10 to 2.8e-10 (I expected 1e-12 to
1e-10; the conditioning of the 2 x 2 system is 1.3). The two large seeds (1e13 + 123, 2^64 - 59) and 2^32 + 5 as
good as the small ones: the 64-bit path of the parser and of the twin agree. (b) HOLDS: twin of seed + 1: 3.9 to
4.2; A and B exchanged: 3.5 to 4.0 (order one). (c) HOLDS: |nu_recovered - nu_twin| <= 3.5e-11 at every cell,
same arg-max cell, s equal to 1e-11 (3.421692078668 against 3.421692078665 for the deck's seed). (d) HOLDS:
batched route against the twin 1.3e-15 to 1.8e-15; normals equal bit for bit (the self check of every run, here
on 3 x 5 seeds; `probe.py` on 7 seeds x 4913 wave vectors on processors and on one A100). (e) **FAILS as
written**: with the window on, the shells n2 <= 4 are read back to 0.5e-7 to 2.8e-7, not 1e-8 (n2 = 1 alone:
4e-10; then 2e-7 at n2 = 5, 1e-5 at 19, 1e-3 at 29, 1e-2 above 50, up to 0.43): the window's suppression enters
already at the second shell, which I had not worked out. As (e) said, this is the reading, not the draws: the
same seeds with the window off agree to 3e-10 on EVERY shell, and core's T2 measure (coefficients against the
prediction with the twin's draws, relative to the largest) is 1e-11 to 1.5e-10 in both settings. Consequence
worth knowing: a run of the deck as it is does not carry the high shells' draws on its initial slice above
rounding; they enter through the kicks. What rests on S1: the screen's draws are those of the release build
for every wave vector, shown on the slice without the window; the card build is still to be compared (entry 6).

**P-S3 on processors** (cn137, one thread unless said). Reference route: 272 seeds/s at 32^3 (P-S3 (d), 100 to
400: HOLDS), 8.9 at 128^3 / n_max = 32. Batched route, 32^3: 904 seeds/s per core at batch 32 (draws 0.29 ms,
transform 0.20 ms, the reductions 0.62 ms per seed: the two masked second maxima and the six cell counts cost
more than the draws); 16 threads in one process: 1642 seeds/s (the torch part does not scale; processes do the
scaling). (a) "800 to 2500 per core": HOLDS for one process alone, **FAILS on a busy node**: the registered
screen with 32 concurrent single-thread workers ran at 177 seeds/s per worker (5.7e3 seeds/s for 32 cores),
five times below the single-process rate. I read this as memory traffic (a batch of 32 fields with its
temporaries is about 80 MB) but have not tested that reading; the next processor segment uses batch 4 (entry 5).
128^3, n_max = 32 (the I3 mesh): 12.7 seeds/s per core, 24 on 16 threads: a factor 71 below 32^3 (I wrote 64).

**P-S2** (run 7fa63e1; figure `fig/fig_screen_1e6.png` looked at).
(a) HOLDS, all nine exact identities within 2 standard errors: cells above 3, 4, 5 per seed 44.255, 1.0406,
9.49e-3 against 44.233, 1.0378, 9.393e-3 (pulls +1.2, +1.8, +1.0); below -3, -4, -5: pulls 0.0, +1.1, +0.2;
variance over all cells 1.000008 +- 0.000034; at the centre mean 0.0019 +- 0.0010 (pull +1.9), variance
1.0002 +- 0.0013.
(c) HOLDS: against 200 000 numpy fields chi-square 31.7 (max tail) and 36.8 (min tail) for 27 degrees of
freedom (p = 0.24, 0.10); tail fractions at 4.5, 5.0: pulls -0.3, -0.7 (and -0.3, -0.5, -0.8 at 5.5, 6, 6.5).
(d) HOLDS: smax against smin chi-square 34.6 for 30 (p = 0.26); corr(smax, smin) = 0.023.
(b) **FAILS**: P(s > nu) over the lattice-corrected Bardeen et al. number is 1.18, 1.31, 1.49 at 4.5, 5.0, 5.5
(bound 1.25), rising with nu (2.2 +- 0.25 at 6); over the continuum number it is 0.38, 0.29, 0.23 (not above 1:
that sub-clause holds). So at R_* = 1.3 cells the lattice loses 60 to 77 per cent of the continuum maxima above
nu, and `peaks.lattice_clip_dnu` (a quadratic top, dnu = gamma^2 nu/(8 R_*^2) = 0.32 at nu = 5) overcorrects
by 20 to 50 per cent. As written before the run, with (a), (c), (d) holding this is the formula's failure, not
the screen's; phase A met the same formula at R_* about 2.5 cells and found it "crude, at the edge". The
Gaussian-field expectation is not a usable check of the upper strata for this CV on this mesh; the brute-force
fields and the exact cell counts are. For M1 (compaction kernel, n_p = 4, R_* of several cells) the formula
should do better: to be measured when the M1 table exists, not assumed.
(e) recorded: largest smax 6.522, largest smin 6.648 in 2^20 seeds (hand estimate 6.5 to 7.0 for a blue
spectrum); P(s > nu) = 0.490, 0.0800, 7.76e-3, 5.5e-4, 3.7e-5 at 4, 4.5, 5, 5.5, 6 (both tails pooled).
Figure, three panels: the screen's two histograms and the numpy fields lie on each other over five decades,
peak at s = 3.95, nothing below 3.1; the survival curves of the screen run between the lattice (dash-dotted)
and the continuum (dashed) expectations, parallel to neither; the ratio to the lattice expectation climbs
steadily from 1.01 at 3.6 to 1.5 at 5.5. (Defects of the figure: the ratio panel's range cuts the points above
5.6 and its legend sits on them; fixed in `test1e6.py` for the next use, not rerun.)

## 2026-12-04 09:25 CST, entry 5: the large M0 screen is under way on processors; the card lane is gone; batch dry runs

- The A100 lane ended at 08:47 while my first card step was being launched (the lane file was empty); its
  renewals (jobs 24977570, then 24977995) are PENDING with no projected start as of 09:25. Nothing of P-S3 (b),
  (c) or of the card-build half of P-S1 is measured yet. What I have from the card: the kernel returns the
  twin's bits (probe, unregistered) and makes 1.8e10 generator calls per second (one unregistered timing of
  65536 seeds x 4913 wave vectors x 2: 0.037 s; not a registered number).
- New rule from the orchestrator (`AGENT_RULES.md`, read 09:20): card runs of minutes go through the card queue
  (`tracks/orch/delta/enqueue.sh`), short tests under 5 minutes may use a free card directly.
- Large M0 screen, registered segment orch-20261204-150825-379d4b1 (processor lane, 32 single-thread workers,
  batch 4): directory `scratch/orch/pbh-screen/m0_usr32_nf_1e8`, seeds 1e13 to 1e13 + 96 x 2^20 - 1
  (100 663 296), chunks of 131 072, records kept above 5.5 (either tail). Prediction for the rate, written
  after the 177 seeds/s per worker of the batch-32 screen: batch 4 keeps a worker's arrays in its cache, so 400
  to 800 seeds/s per worker. Outcome: 454 seeds/s per worker (chunks of 288 s): the memory reading of entry 4
  survives its test; 32 workers give 1.45e4 seeds/s, 1e8 seeds in 1.9 hours of my half of the node. The lane
  ended at 09:17 with 32 of 768 chunks written; the screen resumes when a lane is back.
- After that segment `fastdraws.reduce_cpu` replaced the torch reductions on processors (one or two passes per
  field); the self check now also compares the sums (cells above the levels, sum of squares) with numpy on the
  reference field. Unregistered timing on the busy node: 1.0e3 seeds/s at batch 1, no clear gain.
- Batch dry runs (`sbatch --test-only`, 09:15, `screen_a100.sbatch`): gpuA100x4 with 4 cards for 4 h or 0.5 h:
  start 2026-12-21 01:45; 1 card for 1 h or 20 min: 2026-12-21 01:10; 2 cards 2 h: 2026-12-21 01:21; one card
  on gpuA100x8: 2026-12-14; one H200: 2027-01-07. The card batch partitions are 10 to 17 days deep today: a
  screen that waits for batch cards arrives after the processors have finished it.

## 2026-12-04 09:25 CST, entry 6: M1 at P_max = 1e-2 (orchestrator's message of 09:18); the stratum variable; P-S4, P-S5

Targets received: stratum variable s = max over cells of Cbar_l(x; r0)/sigma with r0 k_p = 2.89 (r0 = 0.7225,
kernel `gbar`); 8 strata of width 0.5 from 3.0 to 7.0; 32 members per stratum at 128^3, 8 at 256^3; the top two
strata need 1e9 to 1e10 screened seeds. Merged delta/port (96be0385e). Deck
`m1/inputs/pbh_caseI_p1e-2_n128.athinput` (128^3, noise_nmax2 = 1024: 68 600 wave vectors); shell factor:
`inputs/m1_p1e-2_n128_Nf.modes`, a copy of `pbh.sf.00007.modes` (time 7.1609 = N_f) of the M1 agent's smoke
member in run orch-20261204-135738-3535433, sign -1.

**The cost problem.** At 128^3 a seed costs 2.1e6 cells and 1.4e5 generator calls: measured 12.7 seeds/s per
core (entry 4). 1e9 seeds are 2.2e4 core-hours, 1e10 are 2.2e5; on cards the transform alone is 2.1e15 to
2.1e16 cells. Not affordable as it stands.

**The way out is in 13.2 itself.** Stratified sampling is exact for ANY stratum variable that is a function of
the draws: E_p[F] = Sum_b pi_b E[F | b] needs only that the strata partition the seeds and that members are
drawn uniformly inside a stratum. s need not be the exact maximum of the exact CV; a poor s only costs
variance. The kernel Gbar = 4 j2(k r0) falls as (k r0)^-2 and the spectrum as k^-1 above the peak at n_p = 4,
so the CV lives in the low shells. Define

    s' = max over the G^3 sub-lattice of mesh corners x_c + j (N/G) h of nu restricted to |n|^2 <= Q,

with a_q, b_q of the FULL table (unit: sigma of the full CV). `screen.py --proxy Q,G`. With Q = 64, G = 32 a
seed costs what an M0 seed costs (1054 wave vectors, 32^3), 70 times less than the full field. The same s'
is defined for the 256^3 deck (same box, same wave vectors, same keys: the draws of |n|^2 <= 1024 are the
SAME numbers in both decks for a given seed; the 256^3 deck only adds shells), so one screen serves both
meshes and the 128^3 and 256^3 members of a seed are a pair in the field, up to the shell factors of the two
mode files [TO VERIFY by comparing the two mode files' common shells; the M1 journal says "different draws",
which is not what the keys say].

**P-S4** (`proxy_test.py`, 2000 consecutive seeds from 1e13, full field against the proxies 64,32 and 256,64),
written before any number of the M1 table exists:
(a) variance fraction of the band |n|^2 <= 64: above 0.95; of |n|^2 <= 256: above 0.995 [ESTIMATE: kernel
    squared times k^-1 beyond the first zero of j2 at |n| = 8];
(b) s - s' for (64,32): mean between 0 and 0.15, standard deviation below 0.12 (about sqrt(1 - fraction) times
    a number below one, plus the sub-lattice: a peak of radius 15 cells sampled every 4 cells loses about
    1 per cent of its height); correlation of s and s' above 0.95;
(c) for (256,64): standard deviation below 0.04.
Decision rule fixed now: use (64,32) if (b) holds; if only its standard deviation fails but is below 0.25, still
use it (strata of width 0.5 stay meaningful) and say so; otherwise (256,64). Refuted, and the idea with it, if
the correlation for (256,64) is below 0.9.
The members' full s (128^3, all shells) is computed for every selected seed and written beside s' in the
strata file, so the orchestrator sees what each member's true CV maximum is.

**P-S5** (M1 proxy screen, as many seeds as the lanes give today, target 1e8, records kept above 4.5):
(a) the exact identities hold as in P-S2 (a) for the proxy field with its own variance: cells above
    t sigma' per seed = G^3 Q(t/sqrt(fraction))... the levels are in units of the full sigma, so the expected
    count is G^3 Q(t/sqrt f) with f the variance fraction: within 4 standard errors (chunk scatter);
(b) P(s' > nu) is far below M0's (the CV field is smooth: of order 183 patches, not 3e4 cells): I expect
    P(s' > 4) about 0.01 to 0.03, P(s' > 5) about 1e-4 to 5e-4, P(s' > 6) about 5e-7 to 5e-6, P(s' > 6.5)
    about 3e-8 to 3e-7 [ESTIMATE: 183 patches x Q(nu) x (a factor 2 to 4 for the maxima of a smooth field,
    growing with nu)]; so 1e8 seeds give 50 to 500 seeds in [6, 6.5), 3 to 30 in [6.5, 7), and the stratum
    [6.5, 7) with 32 members needs 1e8 to 1e9 seeds, [7, 7.5) 1e10. Refuted if P(s' > 6) is outside
    [1e-7, 2e-5];
(c) here the Bardeen et al. number should work (R_* of several cells): ratio of P(s' > nu) to
    1 - exp(-N_lattice) between 0.8 and 1.25 at nu = 4, 4.5, 5 (the formula is for the full continuum field;
    the proxy has its own moments, which `test1e6.py` computes from the proxy's table, in units of the proxy's
    own sigma: recorded with that caveat).

## 2026-12-04 09:36 CST, entry 7: outcome of P-S4 (the proxy); the choice; what I saw before P-S5 runs

Runs: orch-20261204-152917-9d8c40a VOID (my own `timeout 115` killed the step while 32 processes were still
compiling on a node at load 216; closed as stopped, no number); orch-20261204-153111-6ef89c7 (exit 0): 2000
seeds from 1e13, M1 1e-2 at 128^3 (68 532 wave vectors; the mode set has 68 532, not the design's 68 600),
sigma_Y = 0.105376 (M1 agent: 0.1054).

| proxy Q,G | variance fraction | s - s' mean | sd | range | corr(s, s') |
|---|---|---|---|---|---|
| 64, 32 | 0.954736 | +0.296 | 0.165 | -0.25 to +0.81 | 0.875 |
| 256, 64 | 0.995480 | +0.070 | 0.059 | -0.14 to +0.34 | 0.984 |

(the minimum tail the same within 0.01). P-S4: (a) HOLDS, barely (0.9547 > 0.95, 0.99548 > 0.995).
(b) **FAILS** in all three numbers: mean 0.30 (I wrote 0 to 0.15), sd 0.165 (below 0.12), correlation 0.875
(above 0.95). (c) **FAILS**: sd 0.059 (below 0.04). My estimate "sqrt(1 - fraction) times a number below one"
was wrong: the maximum picks up the 4.5 per cent of variance in the shells above |n| = 8 almost coherently
(sqrt(0.045) = 0.21 would be a full standard deviation of the remainder at the peak, and the mean shift is
0.30: the maximum of the full field also moves to where the remainder is high). The idea is not refuted by its
own rule (correlation 0.984 for 256,64). By the decision rule fixed before the run, sd 0.165 < 0.25: **the
screen uses s' = proxy (64, 32)**, and I say what that means: a stratum of width 0.5 in s' is a band in the
true s that is shifted up by 0.30 and blurred by 0.17 (one third of its width). The estimator stays exact;
the price is that the collapse probability inside a stratum is less sharp than with the true s.
What I did not expect and saw in this output before the screen: the mean of the FULL s over 2000 boxes is 4.06
(largest 5.37). The CV field is much less smooth than "183 patches": P-S5 (b) (P(s' > 4) of 0.01 to 0.03) is
already unlikely to hold; with s' = s - 0.30 the median of s' will be near 3.7. The prediction stays as written.

A sharper scheme, proposed and NOT built today: two stages. Stage 1, s' for every seed (cheap); stage 2, the
full s (12.7 seeds/s per core, or the proxy 256,64) for the seeds with s' >= c only; strata in the pair
(s' < c) and (s' >= c, s in [e_b, e_b+1)). Exact for the same reason; the upper strata are then strata of the
true s. It costs 1e-2 to 1e-3 of the seeds a full field each: affordable up to 1e9 seeds.

Segment 1 of the M1 screen: registered, processor lane 24978047, 32 workers, batch 4,
`scratch/orch/pbh-screen/m1_p1e-2_proxy64_32`, seeds from 2e13, chunks of 131 072, records kept above 4.5.
The large M0 screen stays at its 32 chunks (4 194 304 seeds) for now: M1 has the lane (orchestrator's order).

## 2026-12-04 10:30 CST, entry 8: M1 at P_max = 1e-2: 6.5e7 seeds screened, first strata table and member list

Runs: orch-20261204-153312-0884128 (segment 1 of the screen: 494 chunks = 64 749 568 seeds from 2e13 in 46
minutes on 32 cores; 727 seeds/s per worker over the segment, 820 at the end with the single-pass reductions:
2.6e4 seeds/s for 32 cores; exit 0); orch-20261204-162225-5f5d88b (bulk screen of 2^20 seeds from 2.1e13 with
every record; strata; the members' full s; exit 0). The card lane has been pending since 08:47; three card
tasks wait in the card queue (`25-pbhscreen-cardtests`: P-S3 (b), (c) and the card build of P-S1;
`35-pbhscreen-m1-card0/1`: the screen from the far end, two cards).

Strata of s' (proxy 64,32; unit: sigma of the full Cbar_l), 64 749 568 seeds, the maximum tail (sign -1 of the
`.modes` record, [TO VERIFY I2]; the minimum tail is in the same records):

| s' | n_b | pi_b | binomial error | members listed | full s of the members (min, mean, max) |
|---|---|---|---|---|---|
| below 2.5 | 0 | 0 | (below 4.6e-8 at 95 per cent) | - | - |
| 2.5 to 3.0 | 77 730 | 1.2005e-3 | 4.3e-6 | 32 (bulk) | 3.16, 3.37, 3.82 |
| 3.0 to 3.5 | 14 890 840 | 0.22998 | 5.2e-5 | 32 (bulk) | 3.45, 3.74, 4.11 |
| 3.5 to 4.0 | 35 927 200 | 0.55486 | 6.2e-5 | 32 (bulk) | 3.65, 3.99, 4.36 |
| 4.0 to 4.5 | 11 978 818 | 0.18500 | 4.8e-5 | 32 (bulk) | 4.08, 4.39, 4.87 |
| 4.5 to 5.0 | 1 702 619 | 2.6295e-2 | 2.0e-5 | 32 | 4.49, 4.91, 5.46 |
| 5.0 to 5.5 | 160 582 | 2.4800e-3 | 6.2e-6 | 32 | 4.77, 5.41, 5.81 |
| 5.5 to 6.0 | 11 144 | 1.7211e-4 | 1.6e-6 | 32 | 5.37, 5.78, 6.29 |
| 6.0 to 6.5 | 610 | 9.42e-6 | 3.8e-7 | 32 | 5.93, 6.33, 6.88 |
| 6.5 to 7.0 | 25 | 3.86e-7 | 7.7e-8 | 25 (all there are) | 6.42, 6.83, 7.37 |
| 7.0 and above | 0 | 0 | (below 4.6e-8) | 0 | - |

Largest s' in the screen 6.978 (maximum tail), 7.073 (minimum tail). Files (copies in `results/`):
`strata_m1_p1e-2_full.json` (per stratum: n_b, pi, errors, the seeds, their s', cell on the 32^3 sub-lattice,
second separated maximum, full s) and `strata_m1_p1e-2.list` (one line per member: name, deck, `job/rng_seed=`).
Members are drawn uniformly without replacement inside a stratum (numpy default_rng(20261204 + b)); the lower
four strata from the bulk screen (a uniform subsample of seeds), the upper from the main screen.

P-S5 (b) is **REFUTED in every number**: P(s' > 4) = 0.214 (I wrote 0.01 to 0.03), P(s' > 5) = 2.66e-3 (1e-4 to
5e-4), P(s' > 6) = 9.8e-6 (5e-7 to 5e-6; inside the refutation bound 2e-5), P(s' > 6.5) = 3.9e-7 (3e-8 to 3e-7).
"183 patches" undercounts the independent places of this CV field by a factor of order ten (the box holds about
3e3 effective patches at nu = 5 to 6 if one divides by Q(nu)). Consequences, all favourable to the method:
the stratum [6.5, 7) of s' (full s 6.4 to 7.4) is filled by 1e8 seeds, not 1e9; one more half unit costs a
factor 24 (610 against 25), so [7, 7.5) needs about 2e9 seeds for 32 members and [7.5, 8) about 5e10.
(a) and (c) of P-S5 are judged by `test1e6.py` on the bulk screen in the next step.
The member's true height: s exceeds s' by 0.15 to 0.42 on average (less in the upper strata), spread 0.2 to 1.0
inside a stratum, as P-S4's outcome said.

## 2026-12-04 11:55 CST, entry 9: M1 screen complete at 1.05e8 seeds; P-S5 outcome; M0 strata; state at hand-back

Run orch-20261204-171809-f207506 (processor lane 24979146, 32 cores, exit 0): the remaining 306 chunks of the M1
screen, final strata with members and their full s, `test1e6.py` on the M1 bulk screen, M0 strata.

**M1, P_max = 1e-2, 128^3: 104 857 600 seeds (2e13 to 2e13 + 104 857 599), complete, no holes; 5 979 926
records above 4.5; 850 seeds/s per worker.** Stratum variable s' (proxy 64,32), maximum tail:

| s' | n_b | pi_b | binomial error | members | full s of the members (min, mean, max) |
|---|---|---|---|---|---|
| below 2.5 | 0 | 0 | (below 2.9e-8 at 95 per cent) | - | - |
| 2.5 to 3.0 | 125 648 | 1.1983e-3 | 3.4e-6 | 32 (bulk) | 3.16, 3.37, 3.82 |
| 3.0 to 3.5 | 24 119 325 | 0.23002 | 4.1e-5 | 32 (bulk) | 3.45, 3.74, 4.11 |
| 3.5 to 4.0 | 58 182 217 | 0.55487 | 4.9e-5 | 32 (bulk) | 3.65, 3.99, 4.36 |
| 4.0 to 4.5 | 19 393 324 | 0.18495 | 3.8e-5 | 32 (bulk) | 4.08, 4.39, 4.87 |
| 4.5 to 5.0 | 2 758 425 | 2.6306e-2 | 1.6e-5 | 32 | 4.48, 4.88, 5.28 |
| 5.0 to 5.5 | 259 758 | 2.4772e-3 | 4.9e-6 | 32 | 4.76, 5.36, 5.91 |
| 5.5 to 6.0 | 17 894 | 1.7065e-4 | 1.3e-6 | 32 | 5.35, 5.79, 6.16 |
| 6.0 to 6.5 | 973 | 9.28e-6 | 3.0e-7 | 32 | 5.97, 6.32, 6.88 |
| 6.5 to 7.0 | 36 | 3.43e-7 | 5.7e-8 | 32 | 6.42, 6.80, 7.37 |
| 7.0 and above | 0 | 0 | (below 2.9e-8) | 0 | - |

These files SUPERSEDE those of entry 8 (the upper strata were redrawn from the larger pool):
`results/strata_m1_p1e-2_full.json`, `results/strata_m1_p1e-2.list` (288 members). Per-member command line (one
card, from the repository root because the deck names its table and mode file relative to it):
`<build>/athena -i tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p1e-2_n128.athinput job/rng_seed=<seed>`;
as a batch: `harness/bin/nrpic-run submit --launcher batch --list tracks/orch/delta/pbh/screen/results/
strata_m1_p1e-2.list ...` (the list's lines are `<name> <deck> job/rng_seed=<seed>`), or the M1 agent's
`m1/scripts/run_member.sh` with the seed. For the 256^3 members take the first 8 seeds of each stratum with
the 256^3 deck: same seed, same draws on the common shells (entry 6, [TO VERIFY]).
Estimator: E_p[F] = Sum_b pi_b mean_b(F), var = Sum_b pi_b^2 var_b(F)/J_b + the binomial error of pi_b; the
strata are those of s', every seed is in exactly one, nothing lies below 2.5 or above 7 in 1.05e8 seeds (the
unsampled remainder has probability below 2.9e-8 per box at 95 per cent).

**P-S5.** (a) HOLDS: the nine exact identities of the proxy field within 2.2 standard errors (cells above 3, 4, 5
per seed 35.03, 0.6953, 5.20e-3 against 35.04, 0.6955, 5.08e-3; variance 0.954750 against the table's 0.954736).
(b) REFUTED (entry 8). (c) HOLDS, and better than at M0: P(s' > nu) over the lattice-corrected number of maxima
is 1.025, 1.050, 1.087 at 4, 4.5, 5 (1.16 +- 0.06 at 5.5); over the continuum number 0.69, 0.58, 0.51
(gamma = 0.885, R_* = 1.78 sub-lattice cells, 95 maxima per box). Against 100 000 numpy fields: chi-square 31.9
and 28.0 for 28 (p = 0.28, 0.46); the two tails against each other 35.5 for 30. Figure
`fig/fig_screen_m1_p1e-2_bulk.png` looked at: the three histograms coincide from 2.8 to 6.1; the survival curve
lies on the lattice expectation to 5.5 and the continuum curve sits a factor 1.5 to 2.5 above; the ratio panel is
flat at 1.02 to 1.09 up to 5.3, rises to 1.3 at 5.7 and scatters with bars of 0.2 to 0.4 beyond 5.9 (few seeds).

**M0** (validation deck 32^3, kernel `one`, shell factor at t = 10.5): 4 194 304 seeds of the large screen (32
of 768 chunks; stopped when M1 took the lane) plus the 2^20 bulk screen. Strata of s (both tails given because
the sign of zeta against the lockstep R is [TO VERIFY I2]); maximum tail: [3, 3.5) 1.763e-2 +- 6e-5,
[3.5, 4) 0.4938, [4, 4.5) 0.4088, [4.5, 5) 7.208e-2, [5, 5.5) 7.17e-3 +- 4e-5, [5.5, 6) 5.27e-4 +- 1.1e-5,
[6, 6.5) 3.36e-5 +- 2.8e-6 (141 seeds), above 6.5: 1.2e-6 +- 0.5e-6 (5 seeds). 32 members per stratum (5 in the
last): `results/strata_m0_usr32_max.{json,list}`, `..._min.{json,list}`. To finish M0 to 1e8: `screen_cpu.sh
$SCREEN_OUT 32 $SCREEN_ARGS --batch 4` with `screen_args_m0.sh` (about 65 minutes on 32 cores).

**Hardware, as measured today.** Processors: 850 seeds/s per core for a 32^3 screen (M0, or an M1 proxy seed),
2.6e4 seeds/s on half a node: 1e8 seeds in 64 minutes on 32 cores; 1e9 in 11 hours on 32 cores (5.4 on a node),
1e10 in 3.3e3 core-hours (54 node-hours). Cards: NOT MEASURED. The A100 lane never came back after 08:47
(P-S3 (b), (c) and the card build of P-S1 are open; task `25-pbhscreen-cardtests` waits in the card queue and
runs both in four minutes when a worker exists; I removed my two queued screen tasks, the screen being
complete). **Choice for now: processors**, because they are what exists: the interactive processor lane did
1e8 in two lane-hours, while every card batch partition projects a start 10 to 33 days out (entry 5). If the
card test confirms the expectation (1e5 seeds/s or more per card), one card does 1e9 in under 3 hours and 1e10
in about a day, and `screen_a100.sbatch` (four cards) is the route for 1e10; until then 1e9 on the processor
lane (11 lane-hours at 32 cores, resumable chunk by chunk) is the realistic next step, and it fills
[7, 7.5) of s' with about 15 seeds.

**Open, in order of weight.**
1. The sign of zeta against the lockstep R (I2). Until then the maximum-tail lists assume DESIGN 3.2's minus
   sign; the minimum-tail strata are in the same records (`screen.py strata --tail min`).
2. The card build's slices against the twin, and card timing (queued).
3. s' against s: strata of s' are exact but blurred (0.2 in s). The two-stage scheme of entry 7 gives strata of
   the true s above a cut; half a day of work.
4. The 256^3 pairing claim (same seed, same low shells) is read from the keys, not tested on a run.
5. Proposed text for DESIGN 13.2 (not edited): "s may be any function of the draws; on meshes above 32^3 the
   screen uses s' = max over a G^3 sub-lattice of the CV restricted to |n|^2 <= Q, and records the full s of the
   selected members"; "the Gaussian-field expectation is a check only where R_* exceeds about 2 cells; the exact
   checks are the cell counts N_x Q(nu) and brute-force fields"; "the `.modes` record holds shell factors, not
   draws; the twin is tested on initial slices with slice_window = false".
