# Phase B: collapse benchmarks in amplitude (bench agent)

Branch `delta/pbh-bench`, worktree `wt/pbh-bench`. Brief: the orchestrator, 2026-12-11 (roadmap section 09,
items B1 to B5). Run ids are directories under `scratch/orch/`. Predictions are written before their runs
and never edited afterwards; outcomes follow in later entries.

## 2026-12-11 18:20 CST, entry 0: what was read

- Roadmap (`roadmap/sections/`): 09 phase B (B1 to B5); 07 (gauge, horizons, start condition, the
  specification); 06 (compaction, normalisations, Table dcq). The two corrections of the review that bear on
  phase B (orchestrator journal entry 54): the target for the Gaussian is 1e-4 with a resolution study
  (1e-5 is a bracket; the 3D value moves by 5e-5 when the resolution doubles); Ning et al.'s masses use
  aH r_m = 1 with the coordinate r_m, ours aH r_m e^{zeta(r_m)} = 1 (factor 1.80 at threshold).
- The fluid: `tracks/core/interfaces/fluid_cosmo.md`, `tracks/core/JOURNAL-delta-c1.md` entries 0 to 14, the
  F6 deck and `f6_analyse.py`; orchestrator journal entries 50 and 54 (F6, its t = 90 continuation).
- Collapse leg: README sections 9 to 13, `radiation_id.py`, `qfamily.py`, `nrcosmo2.py`,
  `scripts/make_v2_inputs.py`, `scripts/make_c1_inputs.py`, `analysis/threshold.py` (a fit, not a benchmark).
- Literature, TeX read as data (lit-src): 2512.21151 (Ning et al., 1D), 2608.13206 (Ning et al., 3D),
  1907.13065 (Escriva).
- Code read (not edited): `athenak/src/z4c/z4c_calcrhs.cpp` (the lapse driver), `z4c_newdt.cpp` and
  `z4c_newdt_gauge.cpp` (the step), `driver/driver.cpp` (outputs at the end of a run), `outputs/` (table
  slices, the `id` and `data_format` keys).

## 2026-12-11 18:50 CST, entry 1: profiles, normalisations, starts, decision rule, deck, gauge

Numbers below without another source are from the registered run orch-20261212-003842-b1c63f5
(`scripts/profiles.py`, processor lane, 8 cores). I wrote no numerical prediction before that run; its
expectations (C(r_m) equal to delta_m by construction, the data's C(r_m) off by O(eps^2)) are those of the
script's docstring.

### 1.1 Gaussian zeta (benchmark G)

- Profile: `zeta(r) = mu exp(-r^2/r_m^2)` with r the conformally flat coordinate of
  `a^2 e^{2 zeta} (dr^2 + r^2 dOmega^2)`: exactly Ning et al. (2512.21151 eq. zeta; 2608.13206 with
  k = 1/r_m and a window W that is 1 inside 0.8 of the half box). The generator takes this zeta as it is
  (`radiation_id(order="full")`). r_m is the radius of the maximum of C and of C_l: r zeta' = -2 mu x^2 e^{-x^2}
  has its minimum at x = r/r_m = 1.
- At mu_c = 0.79579: r zeta'(r_m) = -2 mu/e = -0.585510; **C(r_m) = (2/3)[1 - (1 - 2mu/e)^2] = 0.552132**;
  **C_l(r_m) = (8/3) mu/e = 0.780679**; q_l = 1, q = 3.411; zeta(r_m) = mu/e = 0.292755; rbar_m/r_m = 1.3401;
  e^{2 zeta(r_m)} = 1.796, the factor between Ning et al.'s mass normalisation and ours (masses only). Type II
  begins at mu = e/2 = 1.359.
- Starts, eps = 1/(a_i H_i r_m) with the coordinate r_m: Ning 1D r_m = 10 r_H, **eps = 0.1**; Ning 3D H_i = 50,
  r_m = sqrt(6)/10, a_i H_i r_m = 12.25, **eps = 0.0816**. The benchmark number 0.79579 is the 1D one: we use
  **eps = 0.1** (r_m = 10, H_i = 1, the F6 geometry).
- Content: zeta-tilde is proportional to exp(-k^2 r_m^2/4). Weight of each k in the linear central density
  (k^4 zeta-tilde): peak at k r_m = 2.83, 99.9 per cent below 6.41; in C_l(r_m): 2.33 and 5.80. At eps = 0.1
  the roadmap's x = k/(a_i H_i) is 0.28 at the peak and 0.64 at the 99.9 per cent point: the condition
  x_max <= 0.3 (07 eq. start) holds for the dominant wave number only; for k_999 it needs eps <= 0.047.
  Weighted decaying mode at the start (07 eq. AB), (2/15)<x^2> = 1.3 per cent (it decays as a^-3);
  growing-mode density error (07 eq. Dx), (17/1080)<x^4> = 2.2e-4.

### 1.2 Escriva's q = 1 profile (benchmark Q1)

- Source (1907.13065, eqs. frwmetric, compactionfunction, profile): `Kbar(rbar) = exp[-(rbar/rbar_m)^(2q)/q]`
  in `ds^2 = -dt^2 + a^2 [drbar^2/(1 - K rbar^2) + rbar^2 dOmega^2]`, K = A Kbar, C(rbar) = f K rbar^2,
  delta-bar_m = C(r_m); rbar is the areal coordinate (R = a rbar at leading order). For q = 1, with
  x = rbar/rbar_m: **C = delta_m x^2 exp(1 - x^2)**. Threshold **delta_c = 0.49774 +- 2e-5** (dt_0 = 1e-3,
  N_cheb = 400), with an O(1e-3) floor from the finite eps that the author attributes to the initial data.
- Our normalisation is the same function: C = f [1 - (1 + r zeta')^2] = f K rbar^2 (06 eq. K), the comoving
  2 dM/R of Musco and Escriva (06 Table conv). So delta_m is our C(r_m) with no conversion.
- Map to zeta: rbar = r e^{zeta}, Gamma = 1 + r zeta' = sqrt(1 - K rbar^2), so
  zeta(rbar) = Int_rbar^inf [(1 - (3/2) C)^(-1/2) - 1] drbar'/rbar', r = rbar e^{-zeta}
  (`collapse/qfamily.py`, `table(1, delta_m)`); the generator lays a spline of this table
  (`scripts/make_bench_data.py`; the spline agrees with an ODE solution to 1.3e-9 on mesh points, probe).
- **Check that our C(r_m) is Escriva's delta_m** (at delta_m = 0.49774):
  - C from our zeta(r) by differentiation, (2/3)[1 - (1 + r zeta')^2]: maximum 0.4977400000 (difference
    -1.8e-12) at r/r_m = 1 - 8e-9;
  - against Escriva's form for 0 < r < 4 r_m: largest |C - delta_m x^2 e^{1-x^2}| = 1.0e-11; K/K(0) against
    e^{-x^2}: 3.9e-8; the shape parameter evaluated in the zeta coordinate (06 eq. qzeta): 0.99999;
  - on generated initial data (order "full", 96^3 over 9.2 r_m, r_m = 10, peak on a mesh point), C(r_m) of
    the slice from its geometry, f (1 - Gamma^2) with Gamma = dR/dl along the x axis: 0.496900 at
    eps_areal = 0.1 (-8.4e-4) and 0.497531 at 0.05 (-2.1e-4). The difference falls by 4.0 when eps halves:
    it is the O(eps^2) part of the data, and C(r_m) tends to delta_m. From the density (06 eq. delta3,
    C = 3 f delta_CMC (H R_m)^2): -1.1e-3 and -4.3e-4. The Gaussian gives the same pattern: -9.2e-4 and
    -2.3e-4 (geometric), against 0.552132.
- At delta_c: C_l(r_m) = 0.662162; zeta(0) = 0.943651; zeta(r_m) = 0.370787; rbar_m/r_m = 1.4489;
  e^{2 zeta(r_m)} = 2.099. Along the family (delta_m: C_l, zeta(0), rbar_m/r_m): 0.46: 0.5910, 0.8039, 1.3677;
  0.48: 0.6278, 0.8744, 1.4079; 0.49: 0.6470, 0.9126, 1.4303; 0.50: 0.6667, 0.9530, 1.4545; 0.51: 0.6870,
  0.9960, 1.4808; 0.52: 0.7079, 1.0418, 1.5095; 0.54: 0.7521, 1.1438, 1.5760.
- Start: Escriva sets rbar_m = 10 R_H(t_0) with a_0 = 1: **eps = 1/(a_i H_i rbar_m) = 0.1 in the areal
  rbar_m**; in our zeta coordinate eps_zeta = 0.1 e^{zeta(r_m)} = 0.1449. We use the same: r_m = 10 (zeta
  coordinate, the mesh geometry of G and F6) and H_i = 1/(0.1 rbar_m) = e^{-zeta(r_m)}, from each run's own
  delta_m (0.6902 at delta_c, 0.710 at 0.48, 0.662 at 0.52), so that a_i H_i rbar_m = 10 for every run as in
  Escriva. (F6 started at eps_zeta = 0.1, eps_areal = 0.07.)
- **A finding about this profile.** Its zeta(r) has an exponential, not a Gaussian, Fourier tail:
  zeta-tilde(k r_m = 2, 5, 10, 15, 20, 25) = 1.53, 3.6e-2, 7.4e-4, 3.1e-5, 1.8e-6, 1.2e-7, the same from the
  spline and from an ODE solution (probe `scripts/probe_q1_smooth.py`, registered afterwards as orch-20261212-012548-625121e with the same digits). The core is
  compressed by e^{zeta(0)} = 2.57 in the conformally flat coordinate (zeta ~ 0.94 - 1.6 (r/r_m)^2 near the
  centre) and the map (1 - 1.5 C)^(-1/2) has a singularity near the real axis (1.5 delta_m = 0.75). The
  weight in the central density has its median at k r_m = 5.1 and 99.9 per cent below 23.6. Consequences:
  (i) at Escriva's start the roadmap's x at k_999 is 3.4 in coordinate wave number (1.3 in the physical one
  at the centre, k/(a_i H_i e^{zeta(0)})); x <= 0.3 would need eps_areal <= 0.009. In the areal coordinate
  the profile has one scale and Escriva's eps = 0.1 is his gradient-expansion parameter; the start-halving
  check of the specification (07, item 2) decides whether this matters for our data; (ii) a 64^3 file
  (r_m/7) cannot carry the core: the spectral constraint residual of the 96^3 check is already 7e-5 for Q1
  against 3e-12 for G. **Q1 therefore uses 256^3 files (r_m/28)**; G uses the 64^3 file as the brief says
  (its zeta-tilde at the 64^3 Nyquist wave number, k r_m = 22, is e^{-121}).

### 1.3 Decision rule (`scripts/decide.py`; the horizon finder is not used)

- **COLLAPSE**: a trapped coordinate sphere on the axes before t_end: on one of the six half-axes (slices of
  the Z4c variables along x, y, z every 0.5), at least two neighbouring cells with Theta+ < 0 and Theta- < 0,
  in two consecutive slices. In spherical symmetry on an axis s with a tangential direction b:
  R = |s| sqrt(gamma_bb), dl = sqrt(gamma_ss) ds, (R/2) Theta+- = +- dR/dl - R K_bb/gamma_bb, with
  gamma_ij = gt_ij/chi and K_bb/gamma_bb = At_bb/gt_bb + (Khat + 2 Theta)/3 (as `f6_analyse.py`, which used
  Theta+ alone on x). Theta- < 0 is required as well (07, item 5): with dR/dl > 0 it follows from
  Theta+ < 0; it excludes a throat. Radii 0.3 < s < 0.45 L.
- **DISPERSAL**: nothing trapped; the lapse ratio alpha-min/alpha-max has passed its minimum and is above 0.9;
  and rho-max/rho-mean has passed its maximum and fell over the last 2 time units.
- **UNDECIDED**: neither by t_end = 100 (10 r_m of conformal time): the run is extended once to 140
  (the sound of the periodic images reaches the centre near t = 140), then reported UNDECIDED and not used to
  narrow a bracket.
- The run script applies the rule every 30 s while AthenaK runs and stops AthenaK as soon as the run is
  decided (no restart file is written then).
- The horizon finder runs for information only, started at radius 12 (1.2 r_m), outside the 0.5 to 0.9 r_m
  where F6's shell formed; its step does not scale with the size of the surface (C1 entry 12), so I expect it
  to accept nothing.

### 1.4 The deck (`decks/bench_m16.athinput`, mesh M16)

From `f6_peak_c1.athinput` with the C1 corrections kept: `<refined_regionN>`; `<coord> a = 0.0`;
`<z4c> excise_chi = 0.0`; region edges 0.1 inside MeshBlock faces. Changes: cfl 0.25 -> 0.20, so that
dt = 0.2 x 0.0898 = 0.0180 = H_i dt for G and 0.0124 for Q1 (H dt <= 0.02 everywhere; the generator has no
expansion-rate step limit); tlim 100 (extension 140); Z4c slices on three axes every 0.5 at 13 digits;
restart files only when a segment ends (dt = 1000; AthenaK writes all outputs at the end of a run, wall limit
and SIGTERM included); finder at radius 12 from t = 30, every 256 steps.
- Geometry and mesh: r_m = 10 (zeta coordinate), box 92 = 9.2 r_m, peak at the origin, a cell corner on
  every level; root 64^3 (r_m/7) with MeshBlocks of 16^3; static levels 1 to 4 over +-2.3, +-1.15, +-0.575,
  +-0.29 r_m with spacings r_m/14, /28, /56, /111; 288 MeshBlocks, 1.18e6 cells (the F6 mesh).
- Refinement over the shell: in this mesh the region 0.5 to 1.15 r_m where F6's horizon formed is on levels 2
  and 3 (r_m/28 inside 1.15 r_m, r_m/56 inside 0.575 r_m), 1.15 to 1.5 r_m on level 1. A static level always
  covers a whole number of parent MeshBlocks with one parent block to spare on each side (the 2:1 rule), so
  with four root blocks per side each level covers half the extent of the one above. r_m/56 over 0.5 to
  1.5 r_m would need a level of 12^3 MeshBlocks of 16^3 (7e6 cells, more than a 40 GB card holds). The
  resolution study therefore scales the whole mesh: M20 (root 80^3, MeshBlocks 20^3, 2.4e6 cells) and M24
  (root 96^3, MeshBlocks 24^3, 4.1e6 cells) have the same level boundaries with spacings 1.25 and 1.5 times
  finer, M24 putting r_m/42 over the shell out to 1.15 r_m (30 cells across 0.7 r_m). Not run yet.
- 64 cells per shortest wavelength: for G the dominant wavelength (k r_m = 2.83, 2.2 r_m) has 62 cells on
  level 2 of M16, 125 on level 3; the 99.9 per cent wave number (k r_m = 6.4, 0.98 r_m) has 55 on level 3 and
  109 on level 4. For Q1 (k_99 r_m = 17.5, 0.36 r_m) only level 4 gives 40 cells: the Q1 core is resolved
  worse than the G core on every mesh of this family.

### 1.5 The lapse condition: what the code does

`z4c_calcrhs.cpp` evolves `d_t alpha = -f alpha Khat - mu alpha_ref alpha (Khat - Khat_ref)` with
f = lapse_harmonic alpha = alpha/3 (deck), mu = lapse_kdriver = 1, alpha_ref the largest lapse and Khat_ref
the mean of Khat weighted with the proper volume dx dy dz chi^(-3/2), both reduced at the head of every
stage over the MeshBlocks of the rank's pack. So it is 07 eq. proglapse with K replaced by
Khat = K - 2 Theta (the Z4c variable; the difference is the damped constraint Theta) and the mean over the
proper volume as 07 states. Two remarks: (1) the reduction has no MPI reduction: with several ranks each rank
would use its own mean and maximum, so these runs must stay on one rank (one card) as they do; (2) the step
limit counts the lapse's own speed, sqrt(f alpha chi) with f = alpha/3 + alpha_ref, i.e. 1.15 times the speed
of light in the background, through `dt_gauge` only if set; the cfl of 0.2 is the binding limit. Zero shift.

### 1.6 Executables

`scratch/orch/bench/bin/athena_gpu_a100` and `athena_cpu`: copies (sha256 in that directory, PROVENANCE.txt)
of `wt/core-c1/.work/build_gpu_c1/src/athena` (card, sm_80, no MPI; rebuilt from d939610b0 on 2026-12-11) and
`build_cpu_c1` (serial). `git diff d939610b0 delta/port -- athenak` is empty: the merged fluid is exactly
that source, so no new build is needed. None of the main checkout's `.work/build_gpu_*` (v13, v14, 12-04)
has the fluid. Copied so that a rebuild in the core-c1 worktree cannot change them under the queue.

## 2026-12-11 18:52 CST, entry 2: predictions for the processor tests

**P-T1 (`scripts/test_decide_f6.py`: decide.py on the two F6 card runs from the 256^3 files, their x slices
copied to the three axes).** Above threshold: COLLAPSE, the first slice of a confirmed pair between t = 58.0
and 59.1 (F6 slices every 1.0; the first trapped slice was 58.02 at x = 7.0), at a radius 5 < s < 9.5.
Below: DISPERSAL at the last record (lapse ratio 0.918 > 0.9, minimum 0.594 at 23.0 passed; density over
the mean 1.80, falling, maximum 10.2 near t = 31). Refuted by another outcome for either, or a collapse time
outside [58.0, 59.1].

**P-T2 (`scripts/test_start.sh`: the M16 deck for two steps on processors).** G at mu = 0.80 from a 64^3 file,
Q1 at delta_m = 0.50 from a 256^3 and from a 64^3 file. All three start with 288 MeshBlocks and no stop, and
write the three Z4c axis series. Initial Hamiltonian residual on the x axis in units of 16 pi rho_b: on level
4, rms below 1e-3 for G-64 (F6's q = 1 at 1.2 delta_c from a 64^3 file: 8e-4 to 1.0e-3 in these units) and
below 2e-4 for Q1-256 (F6, 256^3 file: 7e-5 to 9e-5); Q1-64 at least 3 times Q1-256 on level 4. Host memory
of one serial run between 6 and 20 GB. decide.py reads the output and answers UNDECIDED. Refuted otherwise.

**P-T3 (`scripts/test_plumbing.sh`, 32^3 test deck, serial executable).** (a) undecided at tlim 0.5, extended
once to 1.0, recorded UNDECIDED; (b) a forced decision at t >= 2 stops AthenaK while it runs (no restart file
in the run), recorded DISPERSAL with 2 <= t_decision <= 8; (c) the first segment ends on the wall limit with
a restart file linked into the chain, the same worker (as `wC.r1`) gets the run back, the second segment
starts with `-r` from that file and is decided. The state then holds one run in TA and two in TB, all done.
Refuted by any other path.

## 2026-12-11 18:57 CST, entry 3: outcomes of P-T1; P-T2 and P-T3 failed on a script name; one registration per session; prediction P-T4

**P-T1: HOLDS.** Run orch-20261212-005408-5375a72. Above threshold: COLLAPSE; first trapped slice t = 58.017
(three neighbouring cells, +x, s = 7.008, R = 319.4, Theta+ R/2 = -0.0073), confirmed by the slice at
t = 59.005 (predicted [58.0, 59.1]). Below: DISPERSAL at the last record t = 60 (lapse ratio 0.9176, minimum
0.5941 at t = 23.0; density over the mean 1.797, maximum 10.23 at t = 30.8; smallest Theta+ R/2 on the axes
1.006). The rule reproduces F6's reading.

**P-T2 and P-T3: first attempts void.** Runs orch-20261212-005612-c44e902 (P-T2) and
orch-20261212-005620-2479631 (P-T3) failed before AthenaK started: my bisection controller was named
`bisect.py`, which shadows the standard-library module `bisect` for every script in the same directory
(scipy imports random, which imports bisect). Renamed `bench_state.py`; nothing else changed in the tested
scripts. Both are rerun as written in entry 2.

**Change: one registration per session.** A registration through nrpic-run took about two minutes on the
processor lane (run directory 00:54:08Z, command start 00:56:11Z), serialised over all agents by one lock.
With one registration per bisection run, four cards opening together would wait 2, 4, 6 and 8 minutes and
pay it again for every run. `scripts/session.sh` now runs inside one registered run per card task and takes
bisection runs one after another (each in `<label>.s<segment>`) while the lane has at least 20 minutes
left; `worker.sh` registers the session only if the state has work. `test_plumbing.sh` gains a part (d).

**P-T4 (part (d) of `test_plumbing.sh`).** A session on a fresh state TC (initial amplitudes 0.8, 0.7, 0.9,
max_runs 2, forced decision at t >= 1) runs two segments, TC-01 at 0.8 and TC-02 at 0.9 (0.7 lies below the
verified lower end 0.8), both recorded DISPERSAL, then logs "max_runs 2 spent" and ends with status 0.
Refuted by another sequence.

## 2026-12-11 19:12 CST, entry 4: outcomes of P-T2, P-T3, P-T4

**P-T2: HOLDS** (run orch-20261212-005943-202b021; the second attempt orch-20261212-005804-7ec4edf failed
because my script gave AthenaK the deck by a path relative to the run directory). All three cases start with
288 MeshBlocks and no stop and write the three Z4c axis series, the density and constraint slices and the
histories; decide.py reads them and answers UNDECIDED ("no history yet"). Initial Hamiltonian residual on
the x axis in units of 16 pi rho_b (rms, largest), level by level from the root to level 4:

| Case | root | 1 | 2 | 3 | 4 | history rms (code units) | host memory |
|---|---|---|---|---|---|---|---|
| G, mu = 0.80, 64^3 file | 5.7e-10 | 9.0e-6 | 1.8e-4 | 1.6e-4 | 2.2e-4, 3.2e-4 | 1.5e-4 | 11.3 GB |
| Q1, delta_m = 0.50, 256^3 file | 2.4e-7 | 6.6e-9 | 1.1e-8 | 1.5e-6 | 1.2e-4, 2.0e-4 | 8.6e-6 | 13.0 GB |
| Q1, delta_m = 0.50, 64^3 file | 1.2e-5 | 1.1e-5 | 3.5e-4 | 1.0e-3 | 1.5e-3, 2.4e-3 | 3.2e-4 | 11.3 GB |

Against the clauses: G-64 level 4 2.2e-4 < 1e-3; Q1-256 1.2e-4 < 2e-4; Q1-64 is 13 times Q1-256 on level 4
(>= 3). Serial speed 1.33e4 to 1.36e4 cell updates per second, as C1 measured. Two remarks. (1) Measured
against the local source rather than 16 pi rho_b, the G-64 residual is not small: the central density
contrast of G at mu = 0.8 on the initial slice is about 6.5e-3, so 2.2e-4 is 3 per cent of it (Q1-256: about
0.6 per cent; Q1-64: 7 per cent). F6 found the 64^3 file harmless for a yes or no at 20 per cent; near the
threshold this is untested, so the G bracket at 1e-3 is to be checked at its two ends with 256^3 files
(entry 5). (2) Host memory of the serial run, 11.3 GB for 1.18e6 cells, agrees with C1's 10.9 GiB on the card.

**P-T3: HOLDS** (run orch-20261212-005757-d3adba3). (a) TA-01 undecided at tlim 0.5, extended once from its
restart file to 1.0, recorded UNDECIDED. (b) TB-01 stopped while running at t = 3.45 by the forced decision
(SIGKILL, status 137), recorded DISPERSAL. (c) TB-02's first segment ended on the wall limit at t = 13.885
with bench.00001.rst linked into the chain; worker wC.r1 got the run back, segment 2 started with `-r` from
that file and was decided at t = 15.44. One thing I had not foreseen: AthenaK writes every output at a
fresh start, a restart file at t = 0 included (b1/rst/bench.00000.rst; 2.4 GB on M16). bench_run.sh now
removes that file once the run has written its second axis slice (it is never needed: the data file is
kept). Label format fixed ("a1." -> "a1").

**P-T4: FAILS as written, the mechanism behaved as designed.** The session ran three segments, TC-01 (0.8),
TC-02 (0.9), TC-03 (1.0), all DISPERSAL, then logged "max_runs 3 spent" and ended with status 0. I predicted
two runs and "max_runs 2": the test's state used the common configuration of the script, max_runs 3, which
I misread; with the lower end at 0.9 and no collapse the third amplitude is one step (0.1) above, as the rule
says.

## 2026-12-11 19:13 CST, entry 5: predictions for steps 1 and 2 (1e-2, then 1e-3) of G and Q1; what is queued

Both benchmarks are bisected on the coarse mesh M16 by the card queue (README section 4): one state per
benchmark, the 1e-2 bracket being the stage the bisection passes on its way to 1e-3 (same mesh, files and
start, so the second step refines the first). Benches: **G16** (G, 64^3 files as the brief says, eps = 0.1;
initial amplitudes 0.795, 0.775, 0.815, then steps of 0.02 outward while an end is missing, then midpoints;
target 1e-3 in mu; at most 14 runs) and **Q16** (Q1, 256^3 files, eps_areal = 0.1; 0.4975, 0.4775, 0.5175;
target 1e-3 in delta_m; at most 14 runs). Executable `athena_gpu_a100`, deck `bench_m16.athinput`.

**P-G16-1 (1e-2).** 0.775 and 0.795 disperse, 0.815 and 0.805 collapse: the 1e-2 bracket is [0.795, 0.805].
**P-G16-2 (1e-3).** The final bracket's midpoint is 0.799 +- 0.003; refuted if the bracket lies outside
[0.795, 0.805]. Why: the profile and the start are those of the 1D source; the difference is resolution.
Ning et al.'s 3D bracket moved up by 5e-5 when they halved a finest spacing of r_m/1000; ours is r_m/111 at
the centre and r_m/28 to r_m/56 where the horizon forms, a factor 9 to 36 coarser, which extrapolates to an
upward shift of 5e-4 (linear) to 4e-3 (quadratic, over the factor 9); I take the threshold to rise with
coarseness (numerical diffusion in the fluid and the Kreiss-Oliger term work against the collapse), and add
the unknown effect of the 64^3 file's start residual (entry 4) as +-1e-3.
**P-Q16-1 (1e-2).** 0.4775 and 0.4975 disperse, 0.5175 and 0.5075 collapse: [0.4975, 0.5075].
**P-Q16-2 (1e-3).** Midpoint 0.501 +- 0.004 in delta_m (C_l(r_m) = 0.669); refuted if the bracket lies outside
[0.4975, 0.506]. Why: Escriva's 0.49774 at the same eps, shifted up by the same mechanism as G but more,
because the Q1 core is narrower in our coordinate (entry 1.2) and is resolved by fewer cells; plus Escriva's
own O(1e-3) floor from eps = 0.1, since our data differ from his at O(eps^2) (second-order growing mode with
the fluid from the constraints, against his first-order quasi-homogeneous solution).
**P-R (every run of both).** Collapses have their first trapped slice between t = 55 and 120 (F6 at +18 per
cent: 58.0; nearer the threshold, later); dispersals are decided between t = 45 and 120; at most two runs
per bench end UNDECIDED; the horizon finder accepts nothing; device memory at most 13 GiB (G) and 15 GiB
(Q1, with the 256^3 file); on average at most 0.35 card-hours per run.
**P-C (cost).** Each bench reaches 1e-3 within its 14 runs and 5 card-hours, 10 card-hours for both, a third
of the 30 card-hours of this pass. Estimate: F6's 0.204 s per step; a run decided near t = 70 is 3900 steps,
13 minutes, plus start (data: 1 s for 64^3, about 50 s for 256^3 on 8 cores) and the session's registration
(about 2 minutes, once per card and lane).

**Afterwards (not queued; written here so that the plan is on record).** (i) G16's two final bracket ends
again from 256^3 files (2 runs), which tests the brief's premise that the 64^3 file gives the same yes/no near
the threshold. (ii) Step 3, 1e-4 for G at three resolutions: M16, M20, M24 (same level boundaries, every
spacing 1, 0.8, 0.67 times; cfl 0.2 so the step scales with the spacing; files at twice the root: 128^3,
160^3, 192^3), each started from the 1e-3 bracket widened to +-2e-3, target 1e-4. Cost at 5.8e6 cell updates
per second, a run decided near t = 70: M16 0.25, M20 0.6, M24 1.2 card-hours (M24 needs two lanes per run;
the scripts continue a cut run from its restart file); about 5 runs each: 10 card-hours. (iii) The start
check of the specification (07 item 2) at the final ends: eps halved.

**Queued at the end of this entry:** `enqueue_bench.sh enqueue G16 8` and `enqueue_bench.sh enqueue Q16 8`:
tasks 11-bench-1-w01-G16 ... w08-G16 and 11-bench-1-w01-Q16 ... w08-Q16, --gpu a100, walltime header
1500 s, sorted so that the two benches alternate. The A100 lane (job 25195567) is projected to start
2026-12-12 20:57; no card lane is open now.

## 2026-12-11 19:17 CST, entry 6: predictions for the last processor tests (written before them)

**P-T3b (`test_plumbing.sh` again, after the change of entry 4).** As P-T3, and b1/rst/bench.00000.rst no
longer exists (removed while the run went on); the restart file of the cut segment c1 is kept.
**P-T5 (`scripts/test_worker.sh`: worker.sh as a card task runs it, with a test state on the 32^3 deck).**
worker.sh registers one session through nrpic-run from wt/prod (one run id, manifest committed there), the
session runs TW-01 at 0.8, which is UNDECIDED after its extension (tlim 0.5, then 1.0), logs "max_runs 1
spent" and ends; the run is recorded completed. A second worker afterwards finds nothing, registers nothing
and ends with status 0.
**P-F (`fig_bench.py` on the F6 runs as relabelled by P-T1).** Three panels: above threshold the lapse ratio
falls to 0.027, the density over the mean rises to 545, the smallest Theta+ R/2 crosses zero near t = 58;
below threshold the ratio dips to 0.594 near t = 23 and returns to 0.92, the density peaks at 10.2 near
t = 31, Theta+ R/2 stays above 1.

## 2026-12-11 19:35 CST, entry 7: outcomes of P-T3b, P-T5, P-F; state at the stopping point

**P-T3b: HOLDS** (orch-20261212-012107-b0c84aa). (a), (b), (c) as in P-T3; b1/rst is empty (the t = 0
restart file was removed while the run went on); c1/rst keeps only the file of the cut, bench.00001.rst,
which segment c2 resumed from; (d) three segments, then "max_runs 3 spent".
**P-T5: HOLDS.** worker.sh registered one session from wt/prod (orch-20261212-012425-ffe1c89; registration took
5.4 minutes, 19:20:24 to 19:25:47, behind three other registrations: on the card lane the fourth card of a
lane will wait as long); the session's wall limit came from the lane job (`-t 00:49:50`); TW-01 at 0.8 was
UNDECIDED after its extension; "max_runs 1 spent"; the session completed; a second worker found nothing and
ended with status 0 without registering.
**P-F: HOLDS** (orch-20261212-012401-a737ca5, `fig_f6_test.png`, looked at): above threshold the lapse ratio
falls to 0.027 without a turn, the density over the mean rises to 545, the smallest Theta+ R/2 on the axes
falls in a straight line from t = 18 and is first negative in the slice 58.02; below, the ratio dips to
0.594 at t = 23 and is back at 0.918, the density peaks at 10.2 at t = 30.8 and falls to 1.80, Theta+ R/2
stays at 1.006 or more. The lapse ratio of the run below threshold crosses 0.9 near t = 53, where the
monitor would have stopped it.
**Probe of entry 1.2** registered: orch-20261212-012548-625121e (same digits).
**Gauge step (remark to entry 1.5).** No step-limit warning of the gauge at start in the M16 runs of P-T2
(`z4c_newdt_gauge.cpp` prints one when the step the cfl allows exceeds the gauge's stability bound): the cfl
0.2 step lies inside it.

**State at the stopping point.** No card lane has run: the A100 lane (job 25195567) is now projected for
2026-12-12 17:16. Queued: 11-bench-1-w01..w08-G16 and 11-bench-1-w01..w08-Q16 (entry 5), states
`scratch/orch/bench/state/G16` and `Q16` initialised and empty. No bracket exists yet; predictions P-G16-1,
P-G16-2, P-Q16-1, P-Q16-2, P-R and P-C (entry 5) await the runs.
