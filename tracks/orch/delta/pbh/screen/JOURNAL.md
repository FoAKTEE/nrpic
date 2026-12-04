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
