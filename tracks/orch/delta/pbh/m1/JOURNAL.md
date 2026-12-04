# Journal: model M1 ("Case I") made ready for production (PBH program on Delta)

Worktree `wt/pbh-m1`, branch `delta/pbh-m1` (from `delta/port` 8cb7350e3). Scope: DESIGN.md section 4
(models, amplitudes, box, band), section 10 step 3, section 7.2 (row `onepatch_table.py`), blocking items
B8 and B9 of section 11. Every prediction and criterion is written here BEFORE its test runs; outcomes
after, failures kept. Labels: [VERIFIED] read at the path or computed in the named registered run;
[BACKGROUND]; [JUDGEMENT]; [ESTIMATE]; [TO VERIFY]. Debug passes in `scratch/orch/tmp/pbh-m1/` are not
results and nothing quotes them.

## Entry 0 (2026-12-04 07:30 CST): sources, layout, conventions

- Track E's code is copied through git from `origin/track/E-stoch-inf` at commit
  **cd43d9e9d0267a36d8502e830c61795787618d5b** into `m1/trackE/`, unedited (`git show <commit>:<path>`):
  `future/sigw_prep/scripts/{sigw_model,reconstruct,make_decks}.py`, `future/f8/scripts/onepatch.py`,
  `langevin/sdn/{__init__,langevin,linear,models,exact}.py`, and three data files used by tests
  (`future/f8/inputs/well_table.txt` -> `f8_well_table.txt`, `future/f8/inputs/deck_params.json` ->
  `f8_deck_params.json`, `future/sigw_prep/results/reconstruct.json` -> `sigw_reconstruct.json`).
  `m1/trackE/SOURCE` lists them with checksums. Nothing on that branch is touched.
- Model [VERIFIED E:`future/sigw_prep/JOURNAL.md` entry 1, README section 1]: eta_H(N) = 0 -> 3.5 -> -0.5,
  tanh joins of width 0.5 at N_in = 0 and N_end = Delta N = 2.6 + 0.29 log10 P_max; exact Hamilton-Jacobi
  reconstruction; anchor of 2410.23942 (phi = 3.5, phi_N = -0.11, V = 3.2e-9) at N_CMB = -2; V rescaled by a
  per-cent factor so that the tree-level peak is exactly P_max (Track E's rule for 1e-3, applied here per
  amplitude). The physical model at 1e-3 is therefore Track E's; only the box changes.
- Box (DESIGN section 4): paper B's convention L k_sigma(N*) = 2 pi, i.e. L = 2 pi in code units (a* = 1,
  H* = 1), and the peak at lattice wave number n_p = 4. I fix N* by k_p = 4 a(N*) H(N*) exactly; the design's
  N* = N_cross(k_p) - ln 4 differs from it by ln[H(N_cross)/H(N*)] (predicted below 1e-3, reported).
  Since k_p is about 4.25 k_ref and k_ref leaves at N_in = 0, N* is about +0.06: **the box starts inside the
  first join, with eta_H(N*) about 1.9, not on a slow-roll attractor** (Track E's started at N* = -2). The
  slice and the mode file are consistent with that (the mode functions are integrated from Bunch-Davies
  data at k/aH = 200, 5.3 e-folds before each mode's crossing, in the model background which extends to
  N = -14; this replaces the design's "3 e-folds before N*", which would put the n = 1 mode at k/aH = 20
  at its start).
- Run length: one N_f for both meshes, N_f = N* + ln 64 + 3 = N* + 7.159 (the design's rule for n_max = 64;
  for n_max = 32 the rule gives 6.47, the common value is kept so that the paired mesh and band legs of
  DESIGN 5.4 read the same slice). Dumps: `dump_dt = tlim/7` (8 dumps of phi, Pi, chi, K; the last two are
  N_f - about 1.02 and N_f). The code has no list of dump times (`scalar_field.cpp` Diagnostics: dumps at
  multiples of dump_dt only, none at tlim unless it is a multiple): design item S8 is real; without it the
  two reading dumps cost six more.
- MeshBlocks 64^3 (user's rule; orchestrator journal entry 6). `hist_dcycle = 4`, `con_dcycle = 8`,
  `con_signed = true`. Seed 20261204 in the decks; a member overrides `job/rng_seed`.
- Files: `m1/scripts/` (m1_build.py, m1_gauss.py, checks, launch wrappers), `m1/inputs/` (per amplitude
  `p<amp>/`: table, mode files; decks `pbh_caseI_p<amp>_n<N>.athinput`), `m1/results/`, `m1/fig/`,
  `analysis/onepatch_table.py` with `analysis/tests/test_onepatch_table.py`.

## Entry 1 (2026-12-04 07:45 CST): predictions before the build and the background checks

Registered run to come: `m1_build.py` on the processor lane (16 cores).

- **P-M1-1 (N*).** k_p/k_ref between 4.22 and 4.27 at the four amplitudes (Track E's row check: 4.227 to
  4.259 from 1e-4 to 1e-2), so N* between 0.05 and 0.07, and |N* - (N_cross - ln 4)| < 1e-3. Refuted outside.
- **P-M1-2 (table, Python; criterion of the task: 1e-3).** The Friedmann-Klein-Gordon background integrated
  in the written table (cubic-Hermite twin of the code) reproduces eta(N) on [N*, N_f] within 1e-3 at every
  amplitude; expected about 1e-6 (Track E: 7.4e-7 with 20 nodes across the narrowest join), with the 2h
  table about 8 times worse. Refuted above 1e-3. Tables below 5 MB (pre-commit limit): expected 3000 to
  20000 nodes because the box now starts at N* - 0.75 and not at -2.5, though the higher amplitudes have a
  slower field at the end of USR (h falls as e^{-3.5 Delta N}).
- **P-M1-3 (homogeneous run of the code, criterion 1e-3).** The release processor build with the deck's
  table, `noise_mode_scale = 0`, at the time steps of the 128^3 and 256^3 decks (dt = 0.25 x 2 pi/N), gives
  eta_run = 3 + V'(phi)/(H Pi) from `pbh.sf.hst` within 1e-3 of eta(N) on the whole run for every
  amplitude (Track E: 1.74e-5 for Case I at dt = 0.03 from N* = -2). The start inside the join could make
  it worse than Track E's; refuted above 1e-3 anywhere.
- **P-M1-4 (spectrum on the lattice).** P_R at N_f: the largest shell value is at |n|^2 = 16 or its
  neighbours (15 to 18) and within 1 per cent of P_max; UV log-slope over 2 to 8 k_p is -1.0 +- 0.15;
  |X_q| changes over the last e-fold by less than 1e-4 for |n| <= 8 and less than 1 per cent for every
  shell up to 64 (gradient estimate (k/aH)^2 = e^-6 = 2.5e-3 at the top shell one e-fold... at N_f itself,
  7e-3 x order one at N_f - 1). Mode functions continued in the TABLE background from N* agree with the
  model background to 1e-5 at N_f. Refuted outside these.
- **P-M1-5 (linear sigma, Gaussian nu_c).** From DESIGN 13.1 (idealised k^4 / k^-1 shape): var(C_l) at its
  best radius is 1.44 P_max over the full band at r k_p = 2.33, less 7.8 per cent (cut at 8 k_p) and
  3.9 per cent (16 k_p). I predict for the real spectrum var(C_l)/P_max = 1.2 to 1.5 at r k_p = 2.2 to 2.6,
  n_max = 64 above n_max = 32 by 3 to 6 per cent; hence the Gaussian nu_c of the shell criterion
  (C_l,c = 0.872) about 23, 16.5, 10.5, 7.4 at P_max = 1e-3, 2e-3, 5e-3, 1e-2 (+- 8 per cent). For the
  volume-averaged variable (kernel 4 j2, maximum 1.227 at y = 3.34): var(Cbar_l)/P_max = 0.8 to 1.2 at
  r k_p = 2.8 to 3.4, changing by less than 1 per cent between n_max = 32 and 64 (the k^-3 convergence of
  DESIGN 2.3). Consequence predicted: **at P_max <= 5e-3 the Gaussian nu_c is above 9**, so those
  amplitudes are in the window only if the non-Gaussian map lowers nu_c strongly (to be measured with the
  one-patch reference), and 2e-2 may have to be added (DESIGN 13.1). Refuted if var(C_l)/P_max is outside
  [1.0, 1.7] or the two bands differ by more than 10 per cent in var(C_l) or 2 per cent in var(Cbar_l).

### Entry 1, addendum (08:05 CST): a debug pass, and one more prediction before the registered build

- A debug pass of `m1_build.py` for P_max = 1e-2 alone (unregistered, `scratch/orch/tmp/pbh-m1/dbg1`, NOT a
  result) ran through; its printed numbers were seen before the registered run: var(C_l)/P_max about 2.0 at
  r k_p about 3.2 (my P-M1-5 said 1.2 to 1.5 at 2.2 to 2.6: it will fail on the registered run as written;
  it stays as written), and the table had 7761 nodes. After it I changed, before the registered run: the
  table now ends at N_f + 6 instead of N_f + 3 (the one-patch reference of sigma = 0.01 lets the last shell
  in at N* + 4.6 + ln 64 = N* + 8.8, later than N_f, so its end surface is N* + 12), and `m1_gauss.py`
  gained the shell criterion with the shape-dependent threshold delta_c(q) of DESIGN 2.5.
- Why the debug numbers differ from the idealised shape [JUDGEMENT, from the debug figure]: the real
  spectrum is not a broken power law; the logarithmic slope falls smoothly from 3 at k_p/4 through 0 at k_p
  to -1 only at 2.5 k_p, so the peak is about twice as wide as k^4/k^-1 and var(zeta) is about 1.9 P_max.
- **P-M1-6 (the two criteria on the Gaussian mean profile).** For the mean profile around a point conditioned
  on Cbar_l(0; r0) = nu sigma (r0 the radius of largest variance), nu_c of the averaged criterion
  (areal-volume average of C inside r_m equal to 2/5) and nu_c of the shell criterion with ITS OWN shape
  parameter, C(r_m) = delta_c(q), agree within 5 per cent (they are meant to be the same criterion,
  arXiv:1907.13311 [TO VERIFY K5]); the shell criterion with the fixed delta_c = 0.587 of DESIGN section 4
  lies below both. Refuted if the two differ by more than 5 per cent.
