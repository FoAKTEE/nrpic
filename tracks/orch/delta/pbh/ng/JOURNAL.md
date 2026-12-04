# Journal: estimators of the power spectrum, bispectrum and cumulants of the NR output (PBH program on Delta)

Worktree `wt/pbh-ng`, branch `delta/pbh-ng` (from `delta/port`). Scope: techpaper Sec. 6
(`techpaper/sections/06-measurement.tex`), DESIGN.md section 15 items 3 and 4. Every prediction is written
here BEFORE its run; outcomes after, failures kept, no prediction rewritten after its run. Labels as in
DESIGN.md: [VERIFIED] read at the path or computed in the named registered run; [ESTIMATE]; [JUDGEMENT];
[TO VERIFY]. Times are CST.

## Entry 0 (2026-12-04 09:25): what was read, and the layout

- Read: AGENT_RULES.md; techpaper sections 01, 03, 06, 07; DESIGN.md 2.1, 4, 5, 15; orchestrator journal
  entries 15, 16, 23, 26, 30; the M1 agent's journal on `delta/pbh-m1` (entries 0, 4, 5, 7; read only).
- Dump layout [VERIFIED `athenak/src/scalar_field/scalar_field_diag.cpp` lines 35-51, and the parser
  `analysis/track_e/g3/zeta_verify/scripts/zv_lib.py` read_dump]: NRSFDMP2 = 8 bytes magic, 7 int64
  (nmb, nx1, nx2, nx3, nvar, cycle, nnoise), 1 double (time), nvar names of 16 bytes, then per MeshBlock
  4 int64 (level, lx1, lx2, lx3), 6 doubles (extent), nvar arrays of nx3*nx2*nx1 doubles, x fastest.
  A lean dump `dump_vars = phi,Pi,chi,K` at 128^3 in 8 MeshBlocks of 64^3 is therefore
  72 + 4*16 + 8*(80 + 4*64^3*8) = 67 109 640 bytes.
- The reader (DESIGN (2.1)): zeta = -(1/2) ln(chi/<chi>) + Delta N_bg(phi, y = -3 Pi/K; phi_e) - <.>, with
  Track E's `zv_lib.efolds_to_surface` (fixed-step RK4 in N with a Newton last step) evaluated through Track
  E's table `zeta_table.table_map`; end surface phi_e = lockstep background at N* + 15 for M0 (Track E's
  choice, `analyse_pairs.py`), and the M1 agent's choice for M1 (asked for in the report).
  zeta_S = -(1/2) ln(chi/<chi>), delta phi = phi - <phi>.
- M1 decks exist on `delta/pbh-m1`: `tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p{1e-3,2e-3,5e-3,1e-2}_n{128,256}.athinput`
  with lean dumps (phi Pi chi K, 8 dumps of 67.1 MB at 128^3), 0.022 card-hours per 128^3 member, 0.47 per
  256^3 member [VERIFIED that journal, entries 4, 5, 7]. The task's 100 s and 26 min are the same numbers
  rounded up (79 s, 28 min).
- The M0 deck `problems/scalar/usr_stochastic_draws.athinput` has `noise_nmax2 = 64`: at 128^3 the box's
  mode set is |n| <= 8 only (2108 wave vectors without n = 0 [ESTIMATE, counted in entry 2]).
- Layout: `ng/estimators.py` (P, B, f_NL, templates, cumulants), `ng/ngreader.py` (dump -> zeta, zeta_S,
  delta phi), `ng/synthetic.py`, `ng/scripts/` (validation, counts, measurement, figures), `ng/tests/`,
  `ng/results/`, `ng/fig/`.

## Entry 1 (2026-12-04 09:28): prediction P-NG-1 before the M0 plain members (card queue)

Set: 16 plain members of `problems/scalar/usr_stochastic_draws.athinput` at 128^3, MeshBlocks 64^3, seeds
20270101 to 20270116, overrides `scalar_field/dump_dt=0.75 scalar_field/dump_metric=false
scalar_field/dump_vars=phi,Pi,chi,K` and the absolute mode-file path; tlim = 10.5 (the deck's). Queue
tasks `40-ng-m0-s<seed>`, one registered nrpic-run each.

Disk estimate, before: dumps at t = 0, 0.75, ..., 10.5 are 15 dumps of 67 109 640 bytes = 1.007 GB per
member, 16.1 GB for the set (the pipeline test's full dump was 369 MB for one time: 22 variables).
Card time: 856 cycles, 101 s evolve in the pipeline test with one dump; 15 lean dumps add a few seconds:
105 to 125 s per member, 0.5 card-hours for the set.

Predicted: (a) all 16 exit 0 with 856 cycles; (b) each run directory holds usr.sf.00000 to 00014.dump of
67 109 640 bytes each, the last at time 10.5 exactly, names phi, Pi, chi, K in that order; (c) wall 105 to
125 s on an A100; (d) all dumps finite, chi > 0, K < 0 in every cell.
Refuted if: any member exits non-zero; the dump count or size differs (then the dump schedule or the
comma-separated `dump_vars` override does not do what I read in the source); the last dump is not at tlim
(then N_f has to be taken from the dump before, and the decks need a tlim that is a multiple of dump_dt).

Note on times: entries 0 and 1 carry times I wrote from memory; the machine's clock at the enqueue of the
M0 tasks (entry 1) was 09:13. From here on the times are `date` on the login node.

Orchestrator's message (09:16), followed: delta/port merged (M1 decks now in this branch); the plain
members are the M1 agent's "64 unscreened members per amplitude" with the count set by my sigma(f_NL)
calculation; zeta maps and catalogues kept for every member, raw dumps for every 16th only; zeta through the
full non-linear reader (the M1 agent: a first-order reader on the mesh gives skewness 0.02 where one-patch
delta N gives 0.21).

## Entry 2 (2026-12-04 09:20): derivations used by the estimators

Notation of techpaper Sec. 1; zt_n = dx^3 FFT(zeta), <zt_n zt_m^*> = L^3 delta_nm P.

1. **Triangle sums by filtered maps.** I_b(x) = sum_{n in b} zt_n e^{ik.x} on a grid of G points per side.
   sum_x I_1 I_2 I_3 = G^3 sum_{n_i in b_i} zt zt zt [n1 + n2 + n3 = 0 mod G]. With |n_i| <= m per axis and
   G >= 3m + 1 only the exact closure survives. So the maps are built on a reduced grid (G = 25 -> 30 for
   m = 8; 97 -> 100 for m = 32) from the modes of the band alone; the mesh of the run only has to resolve
   the band. The sum is real (the maps are). N_tri is the same sum with zt -> 1 (ordered triples).
2. **Gaussian variance of a bin.** X_t = zt_1 zt_2 zt_3 for an ordered closed triple t. <|X_t|^2> =
   L^9 P1 P2 P3 for three different wave vectors; t and -t are complex conjugates, so sum_t Re X_t =
   2 sum_{half} Re X_t with Var(Re X) = <|X|^2>/2: Var(sum) = N_tri L^9 <P1P2P3> for three different shells,
   times 2 (6) when two (three) shells are the same, because then 2 (6) ordered triples are the same
   product. A triple with n1 = n2 (folded on the lattice) occurs once but has <|zt_1|^4> = 2 L^6 P1^2: the
   same factor. Hence Var B^ = s L^3 <P1P2P3>_tri / N_tri, s = 1, 2, 6; bins uncorrelated.
3. **Fisher information of an amplitude.** For B = A T: F = sum_bins T_b^2/Var_b per member; without
   binning F = sum_{ordered triples} T^2/(6 L^3 P1P2P3). For the local template T^2/(P1P2P3) =
   (36/25)[P1P2/P3 + 2 perm + 2(P1 + P2 + P3)], separable, so the unbinned F is two map sums
   (`fisher_local_unbinned`). sigma_1 = F^-1/2 is the one-member error; M members give sigma_1/sqrt(M);
   since T is quadratic in P, sigma_1 scales as P_max^-1/2 at fixed shape.
4. **Templates at f_NL = 1.** Local (6/5)(P1P2 + perm). Equilateral (18/5)[-(P1P2 + perm) - 2 (P1P2P3)^(2/3)
   + (P1^(1/3) P2^(2/3) P3 + 5 perm)] [BACKGROUND; \verify{Creminelli et al. 2006, the factorisable
   equilateral template}]; both equal (18/5) P^2 on equilateral triangles. Both are separable, so their
   averages over the lattice triangles of a bin are exact map sums with the spectrum per |n|^2. A template
   given as a function (TH-2's USR shape) is averaged by enumeration of the pairs (n1, n2) of the band (M0:
   2108^2 = 4.4e6) or by sampled pairs (M1).
5. **One-point.** S3 = kappa3/sigma^4, S4 = kappa4/sigma^6 from box moments pooled over members, error by
   the delete-one jackknife over members. Exact for the local model g + a(g^2 - s^2), a = 3 f/5:
   var = s^2 + 2a^2 s^4, kappa3 = 6a s^4 + 8a^3 s^6, kappa4 = 48a^2 s^6 + 48a^4 s^8. Tree level for a
   linearly filtered field (C_l = sum zt G(kr) e^{ikx}): var = L^-3 sum P G^2, kappa3 = L^-6 sum_closed B GGG.
6. **Local field: what the estimator should return.** <B^> = (6/5) f <P1P2 + perm> exactly at first order
   in f for every bin whose three shells are in the band (the product g(k1) g(k2) is in g^2(k3) for any
   k1, k2 of the band); corrections are O(f^3 P^3) (relative size of order a^2 s^2: 0.3 per cent at f = 5/12,
   s = 0.136; 4 per cent times a shape factor at f = 5/2). The spectrum of the local field is
   P + 2a^2 (P*P), white at low k: it exceeds the k^4 input there.
7. **Expected f_NL of M1** [M1 journal entry 7.1 item 3]: the one-patch map zeta = -2 ln(1 - zeta_G/2) =
   zeta_G + zeta_G^2/4 + ... gives (3/5) f_NL = 1/4, f_NL = 5/12 = 0.417. So sigma(f_NL) = 0.1 is a 4 sigma
   measurement of the expected value and 0.3 is none. The synthetic fields use f_NL = 0, 5/12 and 5/2
   (the sharp-USR value of techpaper Sec. 1).

## Entry 3 (2026-12-04 09:22): predictions V1 to V7 for the synthetic validation (before any run of it)

Runs: `scripts/validate.py`, 256 members at 128^3 per case, f_NL = 0, 0.4167, 2.5 from the same Gaussian
draw; cases `m1:1e-2` (M1 tree-level shell factors of the M1 build, band |n| <= 32, 14 shells), `m1:1e-3`,
and `m0like` (band |n| <= 8, calP = 2e-3 (n/8)^4, 8 unit shells). "s.e." is the error of the mean over the
256 members.

- **V1 (P^).** f = 0: the ratio to the input is within 3.5 s.e. of 1 in every shell; the member scatter of a
  shell over sqrt(2/N_b) is in [0.85, 1.15]. f = 2.5 at 1e-2: the ratio exceeds 1 by more than 5 per cent at
  |n| = 1 (white mode-coupling power against the k^4 input). Refuted: a shell off by more than 3.5 s.e. at
  f = 0 (normalisation or shell assignment wrong).
- **V2 (B^, Gaussian).** rms over bins of (mean B^)/s.e. in [0.88, 1.12]; mean over bins of
  Var(B^)/[s L^3 <PPP>/N_tri] in [0.98, 1.02]; no bin outside [0.6, 1.4]; rms off-diagonal correlation
  between bins within 20 per cent of 1/sqrt(255). Refuted: the variance formula (item 2) or N_tri is wrong.
- **V3 (f_NL, local fields).** With the input spectrum: f = 0 and 0.4167: the inverse-variance amplitude
  over all bins, over the peak bins (shells with 2 <= n_eff <= 8) and the equilateral bin at the peak are
  within 3 s.e. of the input; member scatter over the Gaussian sigma_1 in [0.9, 1.15]. f = 2.5 at 1e-2:
  amplitude/2.5 in [0.98, 1.15] (the O(f^3) terms), scatter/sigma_1 in [1.0, 1.6]. Refuted: bias beyond
  3 s.e. at f = 0.4167 (a factor in (6/5), the permutations or N_tri).
- **V4 (normalising with the measured spectrum).** With the ensemble-mean P^ per |n|^2 instead of the
  input: the amplitude (all bins) moves by less than 1 s.e. at f = 0.4167. Refuted: the measured-spectrum
  normalisation is biased at 256 members and the NR measurement needs the shell-smoothed spectrum.
- **V5 (binning loss).** sigma_1(binned, all)/sigma_1(unbinned) in [1.00, 1.10].
- **V6 (sizes) [ESTIMATE by hand: S/N^2 per triple about (36/25)(9/6) f^2 P/L^3].** sigma_1(local, peak
  bins) at P_max = 1e-2 is 0.1 within a factor 2; the ratio 1e-3 to 1e-2 is sqrt(10) within 5 per cent
  (the two shell-factor files differ slightly in shape).
- **V7 (cumulants).** zeta: S3 and S4 within 3 jackknife errors of the exact local values (S3 = 1.50 and
  8.6 to 8.9 for f = 0.4167 and 2.5; 0 for Gaussian). C_l at r k_p = 2.44, 2.74, 3.2: S3 within 3 errors of
  the tree-level sum at f = 0.4167 and within 15 per cent at f = 2.5. Refuted at f = 0.4167: the kernel or
  the tree sum is wrong.

## Entry 4 (2026-12-04 09:33): prediction P-NG-2 before the M1 plain members (card queue), and why 64

Unregistered debug pass of validate.py (16 members, `scratch/orch/tmp/pbh-ng/dbg`, not a result, quoted
nowhere) showed the script runs in 25 s per 16 members; the registered runs of entry 3 are under way.

Count, before the counts run (entry 5 will replace this by the registered number): by V6 the one-member
error of f_NL^local over the peak bins is about 0.1 at P_max = 1e-2 and 0.3 at 1e-3 [ESTIMATE], so sigma = 0.1
needs of order 1 to 10 members and the orchestrator's 64 per amplitude (the M1 agent's brute-force bulk,
entry 7.3 of its journal) is more than the target at every amplitude. I enqueue 64 per amplitude now and
add members only if the registered counts say so.

Set: decks `tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p<tag>_n128.athinput` (delta/port 09c3315f4), tags
1e-3, 2e-3, 5e-3, 1e-2, seeds 20270201 to 20270264, the SAME 64 seeds at the four amplitudes (the draws
are then paired across amplitudes: differences between amplitudes are free of sample variance, the four
ensembles are NOT independent of each other). Overrides: the seed, absolute paths of table and mode file.
Queue tasks `41-ng-m1-p<tag>-s<seed>`, one registered run each. Order in the queue: by amplitude tag, then
seed.

Disk, before: 8 dumps of 67 109 640 bytes = 0.537 GB per member, 256 members = 137 GB (with M0: 154 GB, under
the 200 GB limit). After reduction the raw dumps of every 16th member are kept (16 members, 8.6 GB), the
others deleted by me (my own runs), zeta maps (8.4 MB each as float32) kept for all.
Card time: 79 to 89 s per member [M1 journal entry 5]: 256 members = 5.6 to 6.3 card-hours (with M0: under 7
of the 64 allowed).

Predicted: (a) every member exits 0 after 584 cycles; (b) 8 dumps of 67 109 640 bytes, the last at tlim;
(c) wall 75 to 95 s; (d) no guard stop at any amplitude (the largest box sigma is 0.14 at 1e-2; a guard stop
would need a cell at chi <= 0). Refuted by any failed member: then that seed is reported, not replaced.

Addendum to entry 4 (09:34, at the enqueue): the 256 tasks are named `41-ng-m1-s<seed>-p<tag>`, so the queue
takes them seed by seed across the four amplitudes (a partial set is then balanced), not amplitude by
amplitude as written above.

## Entry 5 (2026-12-04 10:04): first validation run stopped by me (a driver fault, not a result)

Run orch-20261204-153201-9146108 (validate.py, case m1:1e-2) was stopped by me after 30 min without output
(`scancel` of its step 24978047.17; closed as stopped). Cause: nrpic-run starts the command with 16 threads
per process (`--cores 16`), and validate.py runs 16 processes, so the 16 workers ran 16 BLAS threads each on a
node that seven agents share (load 230 on 64 cores). My step was over its 16-core limit for half an hour.
Fixes before the rerun: the scripts set OMP/OPENBLAS/MKL threads to 1 before numpy is imported; validate.py
keeps one checkpoint file per member (`--ckdir`, under `scratch/orch/ng/ck/`), so that a lane ending on the
hour loses nothing. The predictions of entry 3 are unchanged; no number of the stopped run was seen.

## Entry 6 (2026-12-04 10:27): outcomes of V1 to V7 and of the counts; two predictions refuted, one fault of mine

Registered runs (256 members each, 128^3, f_NL = 0, 0.4167, 2.5 from the same Gaussian draw, seeds 7001 to
7256): **orch-20261204-160520-fa5092b** (m1:1e-2, 408 s), **orch-20261204-161246-14acede** (m0like),
**orch-20261204-161550-5ccdeb0** (m1:1e-3); summaries redone from their per-member arrays after the fault
below: **orch-20261204-162318-d10e2f2** (m1:1e-2), **orch-20261204-162442-75cb3ef** (m0like). Counts:
**orch-20261204-161323-20e4db6**. Mode sets: m1 14 shells, 314 triangle bins (53 "peak" bins: three
shells in 2.2 <= n_eff <= 8.0; 80 squeezed, 35 folded, 14 equilateral); m0like 8 shells, 98 bins.

- **V1 holds at f = 0, its clause at f = 2.5 is REFUTED.** f = 0: P^/P_input in [0.997, 1.011] (m1) and
  [0.997, 1.013] (m0like), largest deviation 3.07 s.e. (bound 3.5; one of 14 shells above 2.5), member
  scatter over sqrt(2/N_b) 0.93 to 1.11. f = 2.5 at 1e-2: the excess is 3.1 +- 2.0 per cent at |n| = 1 and
  GROWS with k to 17 per cent at |n| = 23 (I predicted more than 5 per cent at |n| = 1: wrong; P itself goes
  as k below the peak, not k^4, so the white mode-coupling term is not large there; it is large where P
  falls as k^-4, above the peak). At f = 0.4167 the excess is 0.2 to 0.5 per cent (1e-2).
- **V2 holds.** Gaussian: rms pull of the bin means 1.016 (m1), 0.998 (m0like); mean of
  Var(B^)/[s L^3 <PPP>/N_tri] 1.009 and 1.027 (the second is outside my [0.98, 1.02] by 0.007: 98 bins of
  scatter 0.089 give 0.009, so 3 sigma; recorded as a marginal failure of the bound, not of the formula);
  all bins in [0.74, 1.31]; rms off-diagonal correlation 0.0624 against 0.0626. Eq. for the variance and
  N_tri are right.
- **V3: the mean holds; the scatter clause is REFUTED for the all-bins amplitude.**
  m1:1e-2, input spectrum, mean +- s.e. (member scatter; Gaussian sigma_1):
  | f input | all bins | peak bins | equilateral bin at k_p |
  | 0 | -0.0002 +- 0.0008 (0.0124; 0.0126) | -0.0017 +- 0.0107 (0.172; 0.168) | -0.08 +- 0.16 (2.48; 2.56) |
  | 0.4167 | 0.4186 +- 0.0014 (0.0231; 0.0126) | 0.4178 +- 0.0114 (0.182; 0.168) | 0.33 +- 0.16 (2.51; 2.56) |
  | 2.5 | 2.706 +- 0.009 (0.141; 0.0126) | 2.619 +- 0.027 (0.426; 0.168) | 2.43 +- 0.18 (2.90; 2.56) |
  m1:1e-3: all 0.4173 +- 0.0028 (0.0446; 0.0398), peak 0.414 +- 0.034 (0.548; 0.531); f = 2.5: all
  2.527 +- 0.008, peak 2.519 +- 0.041 (0.650; 0.531). No bias at f = 0.4167 anywhere (largest 1.3 s.e.).
  At f = 2.5 and 1e-2 the amplitude is 8 per cent (all) and 5 per cent (peak) above the input: the O(f^3)
  terms, inside the predicted [0.98, 1.15]. Scatter: the all-bins amplitude at f = 0.4167, 1e-2 has
  1.84 sigma_1 (I predicted at most 1.15) and 11 sigma_1 at f = 2.5: the squeezed bins that dominate it
  share the few long modes, whose realisation multiplies the signal (a variance of order f^2 that the
  Gaussian weights ignore). The peak bins have 1.09 sigma_1 at f = 0.4167 (holds) and 2.5 sigma_1 at 2.5
  (outside [1.0, 1.6]). Consequences: (i) errors are taken from the member scatter, never from sigma_1;
  (ii) the counts use the peak bins and a factor 1.2 on the Gaussian count; (iii) the all-bins number is
  not 14 times better than the peak-bins number once f is not zero.
- **V4 REFUTED for all bins, holds for the peak bins.** With the measured ensemble spectrum the amplitude at
  f = 0.4167, 1e-2 is 0.4147 +- 0.0014 (all; 2.8 s.e. below the input-spectrum value) and 0.4127 +- 0.0113
  (peak; 0.45 s.e.). No shift at f = 0. The shift is not noise in P^: the spectrum of the local field is
  P + 2a^2(P*P), so f_NL DEFINED through Eq. (fnl) with the field's own spectrum is below the parameter of
  the local map by a loop-order term (0.5 to 1 per cent at f = 5/12, sigma = 0.136; 12 to 20 per cent at
  f = 2.5). The NR measurement uses the measured spectrum (the definition of techpaper Eq. (fnl)); a
  theory curve compared with it must be built the same way (B_theory over the theory's own P products),
  or the difference stated as a loop term.
- **V5 holds:** sigma_1(binned, all)/sigma_1(unbinned) = 1.018 (1e-2), 1.018 (1e-3), 1.001 (m0like).
- **V6 holds:** sigma_1(local, peak bins) = 0.168 at 1e-2; ratio 1e-3/1e-2 = 3.164 (sqrt 10 = 3.162).
- **V7 holds for zeta; for C_l after a fault of mine was removed.** zeta, m1:1e-2: S3 = 0.003 +- 0.022,
  1.498 +- 0.022 (exact 1.4955), 8.090 +- 0.027 (8.097); S4 = 0.03 +- 0.21, 2.99 +- 0.28 (2.98),
  88.1 +- 1.1 (88.5). C_l (m1:1e-2, f = 0.4167; r k_p = 2.44, 2.74, 3.2): 0.578 +- 0.020, 0.500 +- 0.021,
  0.414 +- 0.023 against tree 0.606, 0.520, 0.413; f = 2.5: 3.19, 2.75, 2.20 against 3.64, 3.12, 2.48
  (12, 12, 11 per cent low: inside 15). **Fault:** on m0like the first summary gave C_l S3 = 1.33, 0.99,
  0.63 against "tree" 0.36, 0.35, 0.37. The measurement was right and my tree sum was wrong: it restricted
  the third leg of the triangle to the band, but g^2 has modes up to twice the band edge and the C_l
  kernel passes them (rising spectrum: most of kappa3 is there). Corrected sum (`common.tree_cumulants`,
  third leg free): 1.128, 0.799, 0.452, and the measured values minus the f = 0 values of the same draws
  (0.209, 0.193, 0.183) are 1.125, 0.796, 0.451. For m1 the correction is 1 per cent (falling spectrum).
- **An unexplained fluctuation, test fixed now.** m0like at f = 0: local amplitude 0.128 +- 0.062 (all bins,
  2.1 s.e.), 0.208 +- 0.077 (peak bins, 2.7 s.e.), S3 = 0.23 +- 0.09 (2.5 s.e.); the same excess sits on
  f = 0.4167 and 2.5 (same draws). <B^> of a Gaussian field is zero by the symmetry g -> -g, and the three
  numbers are one fluctuation seen three times (the skewness is a sum of the same triangles), but 2.7 s.e.
  is not nothing. Test: 256 new members, seeds 9001 to 9256, same case. Prediction if it is the draw: the
  peak-bins amplitude at f = 0 is within 2 s.e. of zero. Refuted (a bias on the M0 mode set) if it is again
  above +2 s.e.

**Counts (run orch-20261204-161323-20e4db6; Gaussian sigma_1 of the local amplitude, M1 tree-level
spectrum; members = ceil(1.2 (sigma_1/sigma)^2)).**
| P_max | sigma_1 peak bins | marginalised over equilateral | equilateral bin at k_p | all bins 128^3 / 256^3 | members 0.1 / 0.3 (peak) | card-h 0.1 / 0.3 |
| 1e-3 | 0.531 | 1.014 | 8.08 | 0.0398 / 0.0135 | 34 / 4 | 0.75 / 0.09 |
| 2e-3 | 0.375 | 0.718 | 5.72 | 0.0281 / 0.0096 | 17 / 2 | 0.37 / 0.04 |
| 5e-3 | 0.237 | 0.454 | 3.62 | 0.0178 / (run) | 7 / 1 | 0.15 / 0.02 |
| 1e-2 | 0.168 | 0.321 | 2.56 | 0.0126 / (run) | 4 / 1 | 0.09 / 0.02 |
The peak-bins error is the SAME on a 256^3 member (same box, same shells; checked to four digits at 1e-3
and 2e-3), which costs 21 times more: 256^3 members buy nothing for f_NL at the peak. The single
equilateral bin at k_p (N_tri of a unit shell) needs 7843, 3922, 1569, 785 members for 0.1: not a target.
With the equilateral amplitude fitted jointly the local error is 1.91 times larger (3.65 times the
members: 124, 62, 25, 13 for 0.1). The 64 members per amplitude already in the queue give, for the peak
bins, sigma(f_NL^local) = 0.073, 0.051, 0.032, 0.023 (with the factor 1.2), and 0.14, 0.10, 0.062, 0.044
with the equilateral amplitude marginalised. No members are added.

## Entry 7 (2026-12-04 10:29): predictions for the NR measurement, before any member is read

No card has been available since the tasks were enqueued (A100 lane and the three batch nodes pending on
priority since 09:13); the 16 + 256 tasks wait in `scratch/orch/queue/pending/`. Predictions now, so that
they precede the data. Reduction: `scripts/reduce_members.py` (end surface N* + 15 for M0, N* + 12 for M1);
ensemble numbers: `scripts/measure.py`. f_NL of a variable is always B over the products of the SAME
variable's measured spectrum (entry 6, V4); "peak bins" as in entry 6.

**P-NG-3 (M1, 64 members per amplitude, the same seeds at the four amplitudes).**
- (a) Spectrum of zeta against the tree-level shell factors of the M1 build: per shell within
  max(3 s.e., 3 per cent) of 1 at every amplitude, at most one of the 14 shells outside. In particular the
  lowest shell (the M1 agent's unexplained 0.43 of one seed, its entry 5) is within [0.87, 1.13]. Refuted:
  a real deficit of the first shells in the code's slice or sources against the mode functions.
- (b) f_NL^local of zeta over the peak bins is in [0.30, 0.55] at each amplitude (one-patch delta N:
  5/12 = 0.417), and the difference between 1e-3 and 1e-2 (paired seeds) is below 0.1 in magnitude.
  Refuted: the peak-scale bispectrum is not the late-time local one (scale-dependent f_NL through the
  USR phase: then the template of TH-2 is needed before the number means anything), or the reader is
  wrong at second order.
- (c) The first-order reader zeta_1 has a much smaller skewness than zeta: S3 sigma of zeta_1 below 0.05 at
  1e-2 where zeta has 0.15 to 0.25 (the M1 agent: 0.02 against 0.21). Refuted: my reader does not
  reproduce the M1 agent's finding.
- (d) S3 of zeta in [1.2, 1.8] at each amplitude (18 f_NL/5 = 1.5 for a local field); S4 of zeta at 1e-2 in
  [3, 7] (the map -2 ln(1 - g/2) = g + g^2/4 + g^3/12 gives 48/16 + 24/12 = 5). S3 of C_l[zeta] at
  r k_p = 2.74 within max(3 errors, 20 per cent) of the tree value for local f_NL = 5/12 on the M1
  spectrum, 0.52.
- (e) zeta_S and zeta_phi = -(H/Pi) delta phi: NO numerical prediction. Expectation in words: on the
  synchronous slice the two are separately gauge-dependent (zeta = zeta_S + zeta_phi at first order), so
  their spectra need not equal that of zeta and their f_NL need not be 5/12; they are reported as measured,
  for TH-1 and TH-2 to compute in this gauge.
- (f) Freezing: rms over cells of zeta(N_f) - zeta(N_f - 1.02), over rms zeta, is below 1e-2 at every
  amplitude; the box's phi-y relation has correlation above 0.999 (the table of Track E's reader applies).

**P-NG-4 (M0, 16 members, band |n| <= 8).**
- (a) Spectrum of zeta against |R|^2 of the code's own mode record at the last dump (`usr.sf.00014.modes`):
  within 3 s.e. per unit shell (s.e. 7 to 25 per cent with 16 members), at most one shell of 8 outside.
- (b) f_NL^local of zeta over all bins in [0, 2.5] (0: no local term; 5/2: sharp end of USR), error between
  0.1 and 0.6 [ESTIMATE: sigma_1 of the stand-in spectrum over 4]. Not a test of physics with 16 members; a
  test that the pipeline returns a finite, stable number.
- (c) Pipeline: every dump finite, 15 dumps, the reader returns finite zeta in every cell, freezing between
  t = 9.75 and 10.5 below 1e-2 of rms zeta.

## Entry 8 (2026-12-04 10:51): orchestrator's second message; members at 2e-2 added, order of the queue

No card has run since 08:47 (A100 batch projects 2026-12-21 by `sbatch --test-only`; the interactive lane
projects 12:37). delta/port f20750646 merged (corrected one-patch reference, decks at 1.5e-2 and 2e-2).
Asked: the cheapest, most decisive measurement first. Change: 64 plain members at **P_max = 2e-2** (deck
`pbh_caseI_p2e-2_n128`, the same seeds 20270201 to 20270264), the first 16 seeds as tasks
`39-ng-m1-s<seed>-p2e-2` (before everything else of mine), the other 48 as `41-ng-m1-s<seed>-p2e-2`
(interleaved with the four amplitudes already queued). One lane hour of four cards is about 150 members:
16 at 2e-2, the 16 of M0, then 29 seeds at five amplitudes. Budget: +1.4 card-hours (total under 9 of 64),
+34 GB (total 188 GB of the 200 allowed). 1.5e-2 is NOT enqueued: with it the new output would be 222 GB
before any deletion; it needs the orchestrator's word or the raw dumps of the reduced members gone first.

Prediction P-NG-2b (2e-2 members): as P-NG-2 (exit 0, 584 cycles, 8 dumps, 75 to 95 s), with one more
risk: sigma_zeta = 0.19 and the momentum-constraint ratio grows as the amplitude (0.033 at 1e-2 -> about
0.046); still no guard stop. For the measurement, P-NG-3 applies unchanged (f_NL in [0.30, 0.55], S3 in
[1.2, 1.8]); in addition at 2e-2 the loop term of entry 6 (V4) lowers f_NL defined with the measured
spectrum by 1 to 2 per cent, below the error.

## Entry 9 (2026-12-04 11:27): second seed set, figures looked at, reducer debug pass

- **The fluctuation of entry 6 was the draw (prediction holds).** Run orch-20261204-172221-5c03700 (m0like,
  seeds 9001 to 9256): at f = 0 the local amplitude is -0.020 +- 0.061 (all bins), 0.005 +- 0.074 (peak
  bins), S3 = -0.02 +- 0.09; at f = 0.4167: 0.397 +- 0.061 and 0.423 +- 0.075, S3 = 1.477 +- 0.090 (exact
  1.500); at 2.5: 2.481 +- 0.064, 2.511 +- 0.076. C_l S3 at f = 0.4167: 1.130, 0.801, 0.455 against the
  corrected tree sum 1.128, 0.799, 0.452. Variance ratio 1.012.
- m1:1e-3 summary redone with the corrected tree sum (orch-20261204-172333-46dd119): C_l S3 at f = 0.4167
  0.522 +- 0.062, 0.461 +- 0.067, 0.417 +- 0.073 against 0.607, 0.521, 0.414.
- Figures (run orch-20261204-172400-81698dc), looked at. `fig/fig_validate_m1_1e-2.png`: top left, blue and
  red points on 1 within their bars, green rising from 1.03 to 1.17; top right, the 314 variance ratios
  scatter evenly about 1 inside the grey 3-sigma band with two blue points just outside (1.29, 0.74), no
  trend with N_tri and no offset of the black (all-equal) or red (two-equal) families, so s = 6, 2, 1 is
  right; bottom left, the per-bin f_NL of f = 0 and 0.4167 lie on their dashed lines for all 314 bins, the
  f = 2.5 points sit on 2.6 for the first 150 bins and climb to 3.0 for the bins of the highest shells (the
  O(f^3) terms grow with k); bottom right, blue and red histograms on the Gaussian of width 0.168, green
  twice as wide with a tail to +1.5. `fig/fig_counts.png` had two defects (legend on top of the dashed
  256^3 line; a flat "all bins" line at one member in the right panel that says nothing): script changed,
  figure to be redrawn with the NR figures.
- Unregistered debug pass of `reduce_members.py` and `measure.py` on one existing member of the M1 agent
  (run orch-20261204-135738-3535433, p1e-2_n128, read only; output `scratch/orch/tmp/pbh-ng/dbg_red`, not
  a result): the reader runs in 64 s per member with 8 dumps on one core, the table potential covers the
  end surface N* + 12, no script error. No number of it is quoted; the predictions of entry 7 stand as
  written (I saw that member's spectrum ratios; they are the M1 agent's known seed).

## Entry 10 (2026-12-04 12:00): rule change (no deletion at all); what it changes here

Orchestrator's rule, effective now (AGENT_RULES.md at delta/port 67c865014, merged): nothing on disk is
deleted, my own files included; `ulimit -c 0` before every run. Consequences: the plan of entries 4 and 8 to
delete the raw dumps of 15 of every 16 members after reduction is WITHDRAWN; all dumps of my members stay
(M0 16.1 GB, M1 five amplitudes 172 GB: 188 GB when all have run, inside the 200 GB limit), and they are
listed in the report as removable by the user. 1.5e-2 stays out of the queue for the same reason. My driver
scripts now start with `ulimit -c 0` (the card tasks run through `_athena_job.sh`, which sets it). For the
record: before the rule I ran one `rm -rf` on a debug directory of my own that did not yet exist
(`scratch/orch/tmp/pbh-ng/dbg_red`, entry 9); nothing was removed.
Still no card: the A100 lane's projected start has moved from 12:33 to 13:16.

Addendum to entry 10 (12:03): corrected by the orchestrator at the user's word (delta/port 92938caf9): own
temporary files may be deleted (to be said in the report); registered run outputs, results, data and other
agents' files never. The dumps of my members are registered run outputs: they stay. Nothing changes above.

## Entry 11 (2026-12-04 12:42): state at hand-back

- Counts figure redrawn (run orch-20261204-181950-ce2a559), looked at: left, three solid lines of slope -1/2
  (equilateral bin 8.1 to 2.6, peak bins 0.53 to 0.17, all bins 0.040 to 0.013) and the dashed 256^3
  all-bins line a factor 3 below; right, members for 0.1 (solid) and 0.3 (dotted): peak bins 34 to 4 and
  4 to 1, equilateral bin 7843 to 785. The legend entry "all bins" touches the blue line (left as is).
  `fig_validate_m0like.png`: the minor tick labels of the top-left x axis overlap (not cited; left as is).
- **No member has run.** P-NG-1, P-NG-2, P-NG-2b, P-NG-3, P-NG-4 are open: 16 + 256 + 64 tasks wait in
  `scratch/orch/queue/pending/` (the A100 lane's projected start went 12:33 -> 12:51 -> 13:16 -> 14:04 ->
  13:27 -> 14:14 during the morning). When cards run: `ng/scripts/after_cards.sh` on the processor lane after
  each lane hour (reduction is resumable), then copy json and png to `ng/results`, `ng/fig`, LOOK at the
  figures, write the outcomes against entry 7 and fill the \tbd of techpaper Sec. 6.
- Temporary files of mine, none deleted: `scratch/orch/tmp/pbh-ng/` (debug passes, driver copies, logs),
  `scratch/orch/ng/ck/` (per-member checkpoints of the validation, 1024 files, needed only to resume).
