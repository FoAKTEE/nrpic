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
