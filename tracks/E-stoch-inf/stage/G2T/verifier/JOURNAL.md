# JOURNAL of the fresh verifier of G2T (tensor stochastic sources, release core-v0.11)

Helper stage/G2T/verifier of E-stoch-inf, batch 52, 2026-12-01. I produced nothing of what I check. Release under
test: core-v0.11 (tag on 01202bb7), processor executable `scratch/core/exe/core_nrpic_v11/athena_cpu` (sha256
3f168be7..., COMMIT 01202bb7). My readers and references are in `scripts/` and import nothing of Track E
(`tensor/check/*.py`, `tensor/spec/ref/*`, `noise/ref/*`, `ladder/scripts/*`) or of core (`python/nrpic/*`).

## Entry 0 (13:05 PST): what I read, and in which order

Read, in this order: CLAUDE.md, CHARTER.md to "Owners", decisions 0010 and 0063, `stage/G2T/VERIFIER_LIST.md`,
`stage/G2T/CRITERIA.md`, `stage/G2T/CHECK_VERDICTS.md`, `tensor/spec/TESTS.md` (T0-T10, amendments A1-A7),
`tensor/check/CHECK.md`, `tracks/core/RELEASE-v0.11.md`, `coord/INTERFACES/noise_tensor.md`, `tensor/spec/SPEC.md`
sections 3-11 (equations, normalisation, polarisation rule, draws, slice, extraction), the dump layout in
`athenak/src/scalar_field/scalar_field_diag.cpp:30-50`, `utils/rng.hpp`, `utils/rng_mesh.hpp`, the stencil
symbols `scalar_field_noise.cpp:99-108`, `scalar_field_slice.cpp:60-70`, Track E's `ladder_lib.curvature` (for the
definition of R^NR only; my R^NR is derived in entry 2). Independence is therefore partial: VERIFIER_LIST.md asks
that the verifier not be given CHECK_VERDICTS.md and CHECK.md; my task named CHECK.md and I read both before
writing a prediction. I say where my predictions lean on the checker's numbers.

## Entry 1 (13:10 PST): predictions for item (1), before any reader exists

W1 = T1 (run E-20261201-144230-0d0a8e9, member T1, 64^3, tensor only, one cycle, dump_tensor):
- P1a: At_ij of dump 0 equals my synthesis (mode file, own Philox draws, own polarisation rule, window from the
  .tmodes header's H, eps1 and noise_sigma, noise_sharpness; then minus a third of the gt-trace) within 1e-13 of
  rms(At) in all six components. Refuted: above 1e-10 of rms (basis, sign, phase, key or normalisation).
- P1b: off-diagonal gt within 1e-13 of rms(gt - delta); diagonal gt within 4 ulp(1) absolute but NOT within 1e-12 of
  rms (I expect the rounding of 1 + h, as the checker reported: this leans on CHECK.md).
- P1c: T^h_ij of dump 0 equals my synthesis with the record's S_h within 1e-13 of rms; my own S_h (window
  derivatives from H, eps1, eps2 of the header) equals the record's S_h per shell within 1e-10 relative where
  |S_h| > 1e-8 max|S_h|. Refuted: 1e-6 or worse (another W'' formula or another eps2 convention).
- P1d: my Philox (pure Python from the published algorithm) agrees with numpy.random.Philox and with the
  Random123 known-answer vectors for philox4x64-10; refuted by any differing word.
W2 = T3/T4 (runs E-20261201-150553-0707bfd P1, PM, PH, PMH, L3, L3m; E-20261201-154454-2897314 P0; 32^3):
- P2a: odd part O[M] absolute rms 1e-16 to 1e-13 at every dump, the same within a factor 3 at s = 1 and s = 1e-3
  (rounding floor; leans on CHECK.md). O[M]/rms(qh At) above 1e-12 at late dumps (so T3(i) as written fails).
- P2b: O[H] equals my R_lin = chi_b IFFT[sum_a (kappa_a^2 - qq_a^2) gt_aa] (derived in entry 2 from the stencil
  symbols, before reading H) within 1e-3 of rms O[H] for 1 <= t <= 6; above that at t = 0 and the last dumps.
  Refuted: a ratio O[H]/R_lin away from 1 by more than 1e-2 where O[H] is 100 floors above rounding (a factor
  in the code's normalisation of H, or another stencil).
- P2c: even parts after subtracting P0: E(1/2)/E(1) in [0.24, 0.26] (H and M) at every dump where E(1/2) is 10
  floors (s = 1e-3 pair) above rounding; without P0 subtracted E[H] ratio near 1 (the homogeneous part).
- P2d: T4: |det gt - 1| <= 1e-14, |gt^ij At_ij| <= 1e-14 max|At|, TT fraction of odd gt >= 1 - 1e-12; centred
  divergence of odd At at the rounding floor (absolute, same at s = 1e-3).
W3 = T10 (P1): box <gtTF gtTF> equals the realisation's own sum 4 L^-3 sum_H |W h|^2 (|b+|^2 + |bx|^2) (record h, W;
  my draws) within 1e-4 at every dump after t = 0.25 (at t = 0: below 1e-6); the realisation lies within 3 sd of its
  expectation 8 L^-3 sum_H |W h|^2 (sd from the chi^2 of 4 real dof per mode), z positive and below 2 [leans on 0.84].
Own run V1 (release executable, quadratic deck, both sectors, 32^3, nmax2 = 64, to t = 8.5, dumps every 0.5):
- P4a: my own linear reference (background and Bunch-Davies tensor and Mukhanov-Sasaki modes integrated from
  k/aH = 200, written here, not from any mode file) gives at t* |h| and h'/h within 1e-5 of the tensor mode file
  `tensor/spec/modes/modes_tensor_sr_n64.txt` (and |R|, R'/R within 1e-5 of `ladder/inputs/modes_n64.txt`).
- P4b: mesh TT power per shell at t = 8.5 over (my linear |h|^2 x the realisation's |beta|^2, window W = 1 at the
  end): within 1e-3 for |n|^2 <= 16, within 2e-2 for all shells (the `shells` dispersion at k dx up to pi/2).
- P4c: lockstep (.tmodes, .modes) r per shell = 16 eps1(crossing) x (0.975 to 0.99); mesh Delta[h^TT]/Delta[R^NR]
  per shell over the realisation's linear ratio (my mode functions x its draws) within 1e-3 for |n|^2 <= 16.
  Refuted: a mesh ratio off by 1e-2 at low shells, or a lockstep r outside [0.97, 1.0] of 16 eps1.

## Entry 2 (13:12 PST): derivations my readers use (written before reading any constraint field)

- Fourier convention. A field X(x) = L^(-3/2) sum_{n in H} 2 Re[c_n e^(i k_n.(x - x0))] on cell centres x - x0 =
  (j + 1/2) dx has numpy FFT F[n] = N^3 L^(-3/2) c_n e^(i pi (n_x + n_y + n_z)/N), so c_n = F[n] L^(3/2)
  e^(-i pi sum n/N) / N^3; box variance <X^2> = 2 L^-3 sum_H |c_n|^2. For h_ij = sum_s eps^s_ij c^s with
  eps:eps = 2: <h_ij h_ij> = 4 L^-3 sum_H (|c+|^2 + |cx|^2), and c^s = eps^s_ij X_ij(n)/2.
- Spectra: Delta[X](k) = k^3/(2 pi^2) <|c_n|^2> over a shell (for h: sum_ij |X_ij(n)|^2), so that the variance is
  the integral over ln k. P_t = (2 k^3/pi^2)|h|^2, P_R = k^3/(2 pi^2)|R|^2 for <|beta|^2> = <|alpha|^2> = 1.
- R_lin. For gamma_ij = a^2 (delta_ij + h_ij) with h transverse to the stencil vector kappa (sum_j kappa_j h_ij = 0)
  and trace-free, the first-order Ricci scalar as a diagnostic with Dxy = Dx Dy off the diagonal (symbol
  -kappa_i kappa_j) and Dxx on it (symbol -qq_i^2) is a^-2 [-sum_{i!=j} kappa_i kappa_j h_ij - sum_i qq_i^2 h_ii]; the
  transversality gives sum_{j!=i} kappa_i kappa_j h_ij = -kappa_i^2 h_ii, hence R_lin(n) = a^-2 sum_i (kappa_i^2 -
  qq_i^2) h_ii(n). With chi = det(gamma)^(-1/3) = a^-2 at first order: R_lin = chi_b IFFT[...]. Symbols for nghost 4:
  kappa dx = 1.5 sin t - 0.3 sin 2t + sin 3t/30, qq^2 dx^2 = 49/18 - 3 cos t + 0.3 cos 2t - cos 3t/45 (t = k_d dx).
  I test the formula on an analytic TT field with real-space stencils before using it (test V5 of `test_vlib.py`).
- R^NR (for r). gamma_ij = a^2 [(1 + 2A) delta_ij + 2 d_i d_j E]: chi = a^-2 (1 - 2A - (2/3) lap E), gt_ij - delta_ij =
  2 d_i d_j E - (2/3) delta_ij lap E. In Fourier space delta chi/(2 chi) = -A + k^2 E/3 and (1/4) n_i n_j dgt_ij =
  -k^2 E/3, so -A = delta chi/(2 chi) + (1/4) n_i n_j dgt_ij, and the comoving curvature (A - H dphi/dphi_dot, up to
  sign) gives R = delta chi/(2 chi_b) + (H/Pi_b) delta phi + (1/4) n_i n_j dgt_ij(n) (n the continuum unit vector;
  zeta = -R). Only |R|^2 enters r.

## Entry 3 (13:12 PST): predictions for item (3), the momentum record of the inflection deck with both sectors

Facts I start from (CHECK.md, RELEASE-v0.11.md; not mine): <|M|/[M]> with both sectors over the scalar-only twin
reaches 2.06 at N = 0.88 on 32^3 (nmax2 = 64) and 9.26 at N = 2.53 on the card at 128^3 (nmax2 = 1024); the H
record's excess is the diagnostic's first-order stencil term. Note: the card differs from 32^3 in the MODE SET
(nmax2 1024 vs 64), not only in the mesh; both have the top shell at k dx = pi/2.
Runs (release executable, inflection deck, nmax2 = 64 unless said; all members on one core each):
U32S scalar only; U32T s = 1; U32Tm s = -1; U32Th s = 1/2; U32TO tensor only (noise_mode_scale = 0, s = 1); U32TL
s = 1 with noise_tensor_mode_eq = lattice; U32Sd, U32Td the scalar-only and s = 1 members at Courant 0.125; U64S,
U64T at 64^3 to t = 3.5; U64S2, U64T2 at 64^3 with nmax2 = 256 to t = 3.5 (top shell again at k dx = pi/2).
Decomposition: dM(s) = M(s) - M(0) per cell; odd part (dM(1) - dM(-1))/2 = cross terms scalar x tensor (linear in
s); even part (dM(1) + dM(-1))/2 = tensor x tensor (s^2).
- P3a [main hypothesis]: the excess is second order in the tensor amplitude (tensor x tensor): rms of the even part
  exceeds rms of the odd part at the dumps where the record ratio is largest; rms dM(1/2)/rms dM(1) in [0.2, 0.35]
  there. Refuted: ratio above 0.4 (linear dominates: a cross term or a first-order diagnostic term) or near 1
  (amplitude-independent: rounding).
- P3b: the tensor-only member U32TO has an M field whose rms is within a factor 1.5 of the even part of U32T/U32Tm
  (the s^2 part does not need the scalar sector). Refuted: U32TO's M at the rounding floor while the even part is not.
- P3c: halving the step changes rms dM(1) by less than 10 per cent (not a time-discretisation error of the kick).
  Refuted: a fall by 8 or more.
- P3d: lattice mode equation: rms dM within 10 per cent of the shells member.
- P3e: mesh 32^3 -> 64^3 at the same mode set: rms dM(1) changes by less than a factor 2 (a property of the
  continuum second-order sources, not of truncation); the scalar-only M also within a factor 2 (also second order).
  Refuted: dM falls by 16 or more (truncation) or grows by 4 or more (rounding through derivatives).
- P3f: mode set 64 -> 256 at 64^3: the record ratio <|M|/[M]>_T/<|M|/[M]>_S grows (more tensor shells whose power is
  flat, while the USR scalar power at the added shells is below the tensor's early on). Refuted: no growth.
- Meaning, predicted: the tensor-induced momentum violation is second order, about h^2 relative to the first-order
  fields, so a tensor result at first order (spectra, r) is untouched at the 1e-5 level, while any second-order
  tensor statement (induced tensors, tensor-scalar correlations) carries a violation of its own order.

## Entry 4 (13:23 PST): outcomes of P1d, P1a-c, P2a-d, W3 and P4a

Runs: analytic tests E-20261201-211525-7b1cb05; W1-W3 E-20261201-211941-e079904 (`w123.json`, figures fig_w1-3
looked at); own linear reference E-20261201-212203-22d634c (`v1lin.json`, fig_v1lin looked at).
- P1d HELD: three Random123 known-answer vectors and 200 of 200 numpy.random.Philox calls agree word for word; the AGM
  logarithm differs from numpy.log by at most 1.0e-13 in the normals (V2). V3-V6 held: polarisation identities 1.8e-15;
  Fourier round trip 1.4e-15; TT reader recovers planted amplitudes to 1.9e-15, scalar and vector fields put 2e-32 of
  their power into TT; R_lin by real-space stencils equals the symbol formula within 1.9e-13 (stencil vector), and
  misses by 1.3e-2 with the continuum vector (the control fails as it should).
- P1a HELD: At_ij of dump 0 within 2.7e-15 to 3.4e-15 of rms in all six components.
- P1b HELD as predicted: off-diagonal gt within 2.3e-15 of rms h; diagonal gt 4.4e-16 absolute (2 ulp(1)) = 5.3e-10
  of rms h, so T1(a) as written fails for the diagonal and holds under A1.
- P1c: the kick field T^h with the record's S_h HELD (2.5e-15 at dump 0, 3.1e-15 at dump 1, T^h_zz = -xx - yy
  2.4e-15). My own S_h FAILED as predicted-refuted: 2.2e-4 relative. Cause found by a check that could have failed:
  the .tmodes header's eps2 is -dln eps1/dN (header -0.0221331, my background +0.0221331 for dln eps1/dN at t*,
  v1lin (a)); the interface does not state the sign. With that reading my S_h equals the record within 9.0e-16.
  Not a defect of the code [JUDGEMENT]; a missing sentence in `noise_tensor.md` section 5.
- P2a HELD: odd M absolute rms 6.9e-16 (t = 0) to 2.2e-14, s = 1 over s = 1e-3 at most 1.76 (A2's factor 2 holds,
  with little margin); relative to my rms(qh At) 1.6e-9 at t = 0 rising to 1.8e-4 at t = 8.5 (T3(i) as written fails).
- P2b HELD: least-squares factor odd H / R_lin = 1.0000 (0.934 at t = 0, where both sit near rounding); the
  remainder is under 1e-3 of rms odd H only for 1.03 <= t <= 6.04 (T3(iii) as written fails at t <= 0.79 and t >=
  6.28); A3 holds at all 35 dumps (remainder at s = 1 and s = 1e-3 equal within a factor 2).
- P2c: E[H] ratio 0.2483-0.2554 at the 15 dumps after t = 0 above 10 floors (HELD); E[M] 0.2413-0.2797 at 20 such
  dumps, t = 5.25 (0.2797, 10.6 floors) outside [0.24, 0.26] (one failure under A4, as the checker recorded); without
  P0 subtracted E[H] ratio 1.00-1.75 and E[M] 0.24-1.05 (as written: FAILED, as predicted).
- P2d HELD: |det gt - 1| <= 1.3e-15, |gt^ij At_ij| <= 6.5e-16 max|At|, TT fraction of odd gt 1 - 2e-16 over the mode
  set and no power outside it (1e-15). Odd divergence absolute: equal at s = 1 and 1e-3 after t = 0 (factor <= 1.05);
  at t = 0 it is 1.3e-11 of my rms(qh At) at s = 1 and 1.6e-14 at s = 1e-3, so it is not first order (it would be
  equal in relative terms); my scale gives 1.3e-11 where the checker reports 9.6e-13 with its own scale definition.
- W3 / T10: z = +0.844 at the end (HELD, as predicted). The 1e-4 clause depends on what "the realisation's own lattice
  sum" means: with the lattice mode functions (my y_n, run 212203) the mesh variance is within 4.5e-5 after t = 0.25
  (2.4e-5 at the end): HELD; with the continuum mode functions W h_q of the record it is 1.8e-4 (with mine 2.1e-4):
  FAILED as I had predicted it (I wrote "own sum (record h, W)" within 1e-4). The difference is the stencil dispersion
  of the top shells under `noise_tensor_mode_eq = shells` (interface 3.4), not normalisation (the refutation bound
  1e-3 is not reached either way).
- P4a HELD: my mode functions at t* against the mode files: |h| 1.2e-7, h'/h 2.5e-7, |R| 2.2e-7, R'/R 8.6e-7.

## Entry 5 (13:25 PST, before run 212509 started at 13:25:09): prediction for item (4), card run E-20261201-153921-9bc2b1f member SR128T, one quantity

Quantity: T8(a) at the last dump (t = 8.5): per shell the mesh Delta[h^TT] (my TT reader, stencil polarisations) over
the realisation's linear spectrum (the .tmodes record's W h of that dump x my own Philox draws), and e per mode.
Prediction: |ratio - 1| <= 1e-4 at every shell with |n|^2 <= 256 (k dx <= pi/4, dispersion tiny), at most 1e-2 at
the top shells (stencil dispersion of the `shells` mode equation at k dx = pi/2: 1.8 per cent in k^2, a frozen
amplitude moved by a few 1e-3); box variance of the trace-free gt over the realisation's own (continuum) sum within
5e-4. Refuted: any low shell beyond 1e-3 (normalisation, draws or polarisation of the card build differ).

## Entry 6 (13:26 PST): outcome of item (4), card SR128T (run E-20261201-212509-7463365, fig_card4 looked at)

68532 hemisphere modes, 854 shells, t = 8.5. Per shell mesh Delta[h^TT] over the realisation's linear spectrum: at
|n|^2 <= 256 max |dev| 1.6e-4, rms 2.4e-5; e per mode 5.4e-6; all shells max 7.7e-3, rising smoothly with k (about
k^6 on the log plot, the stencil dispersion of `shells`). My prediction (<= 1e-4 at low shells) FAILED by a factor
1.6 at the shells just below |n| = 16; T8(a) itself (1e-3 at k <= k_max/2, 2e-2 above) HELD. Box variance over the
realisation's continuum sum 3.7e-3: my 5e-4 FAILED; the variance weights every ln k equally, so the top-shell
dispersion (a few 1e-3) dominates it, as for T10 on 32^3 (entry 4). The card build's realisation (draws, polarisation,
normalisation) is the one my processor reader reconstructs: e = 5.4e-6 per mode at |n|^2 <= 256.

## Entry 7 (13:28 PST): item (2), the amendments A1-A7, judged before the item-(3) runs end

For each: could the amended criterion still fail (and on what), and is the earlier wording on record as failed.
Numbers from my runs of entries 4-6. Record of the failures as written: TESTS.md (header of the amendments: "every
failure as written stays on record"), CHECK.md column "Verdict", CRITERIA.md column "State" [VERIFIED by reading].
- A1 (diagonal gt <= 4 ulp(1)): the written bound, 1e-12 of rms(h) = 2.5e-18 absolute, lies below the spacing of
  doubles near 1 (2.2e-16): no double-precision code could meet it. The amendment can fail: any first-order defect of
  the diagonal is of order h = 1e-6. Measured 4.4e-16 = 2 ulp, margin 2. Earlier wording on record as failed: yes.
- A2 (odd M at s = 1 within 2 x the s = 1e-3 floor): can fail on any part proportional to s that exceeds the floor
  (about 3e-15 absolute), i.e. a first-order term above 1.6e-9 (t = 0) to 1.8e-4 (t = 8.5) of rms(qh At): the test's
  power falls by 1e5 over the run because At decays while the floor does not. The factor 2 was set after the
  checker saw 1.76; I measure 1.763 on the same runs, and the floor ratio of single pairs scatters 0.6-1.8, so the
  bound can also fail by chance on another seed [JUDGEMENT]. On record as failed: yes. The t = 0 divergence clause:
  my scale gives 1.3e-11 (s = 1), above 1e-12; its first-order part is bounded by the s = 1e-3 pair at 1.6e-14 of
  rms(qh At) (the s = 1 value is the third-order rescaling term). TESTS.md does not define rms(qh At); the number
  depends on that definition (mine: rms of sum_ij (D_j At_ij)^2 without the cancellation).
- A3 (odd H minus R_lin <= 1e-3 rms + 2 F_H): R_lin was predicted in SPEC 6.3 before the implementation and
  confirmed with factor 1.0000; the amendment only adds the rounding floor. It can fail on a first-order term other
  than the stencil residual wherever odd H is well above the floor (1 <= t <= 6); it is vacuous where odd H is within
  a few floors (t >= 7.5). On record as failed: yes.
- A4 (even parts with s = 0 subtracted, 10 floors): the written test could not hold for H (the homogeneous
  violation, even in s, dominates E[H]); subtracting s = 0 is the test that was meant. It can fail and does: one dump
  of E[M] (t = 5.25) fails it on my numbers too; the lead kept that failure and did not adopt the 20-floor variant.
  On record: yes. The most defensible amendment.
- A5 (continuum control after t = 0): a control, not a criterion on the code; it still shows the test can fail from
  t = 0.79 on. I did not recompute PC/PCm.
- A6 (even part of R^NR change <= 1e-6, was 1e-8): raised 100 x after a 5.8e-8 measurement, without the s^2 scaling
  pair it calls for (not run). An even part cannot show a first-order defect, so A6 tests little; with 17 x margin it
  fails only on a gross second-order error. On record: yes. Weak [JUDGEMENT]; not recomputed by me.
- A7 (M record within 3 x, H with R_lin removed): the H part rests on the predicted R_lin and is sound. The M part's
  factor 3 was set after seeing 2.06 on 32^3, with no cause named, and it fails on the card (9.26). Both wordings are
  on record as failed for M. A bound without a mechanism; item (3) asks for the mechanism.

## Entry 8 (13:42 PST): outcomes of P4b, P4c (own run V1, member of E-20261201-211309-cf82fa8; readings 214003, 214044)

V1: release executable, quadratic deck, both sectors, 32^3, nmax2 = 64, ran to t = 8.5 in 472 s (rc 0).
- First reading (E-20261201-214003-3fe3ef8): shell powers as below, but e per mode 1.93 and R^NR per mode 0.86 off:
  my Bunch-Davies phase convention differs from the mode files' by a constant phase per shell (interface 4 says a
  mode function is fixed only up to it). Not a prediction outcome; a fault of my reader, kept on record. The second
  reading aligns my phase to the files at t* (E-20261201-214044-617c436); powers do not depend on it.
- P4b HELD: mesh TT power per shell over my linear power x the realisation's |beta|^2: |n|^2 <= 16 within 1.6e-5
  (lattice and continuum reference alike); all shells within 3.9e-4 (lattice) and 8.1e-3 (continuum; the stencil
  dispersion of `shells` at the top shells, as T2(c) and R9 predict). Per mode: e against my lattice reference at most
  5.9e-5 (5.4e-5 at the end), against my continuum W h 3.2e-4 at the end. These equal the checker's T2(a) 5.9e-5 and
  T2(c) 3.2e-4, which were measured tensor-only at scale 1e-3; here both sectors at scale 1, so the scalar sector does
  not move the tensor modes at that level.
- R^NR per mode (my formula of entry 2) against W R_q alpha_n with my scalar draws (dof 0): 8.8e-5 at |n|^2 <= 16,
  median 2.9e-4: my curvature reading and the scalar draws are those of the code.
- P4c HELD: lockstep r per shell / (16 eps1 at crossing) 0.9828-0.9836 (my own modes: the same within 3.2e-6); mesh
  Delta[h^TT]/Delta[R^NR] over the realisation's linear ratio at |n|^2 <= 16: 0.99984-1.000001.

## Entry 9 (13:51 PST): A5 recomputed (run E-20261201-215117-bd76a40, fig_a5 looked at), and a first look at item (3)

No prediction was written for A5 before this run (I had marked it "not recomputed" in entry 7); I record the outcome
as a measurement only. Continuum-projector control PC/PCm: rms odd M over my rms(qh At) 2.8e-7 at t = 0, 6.0e-7 at
t = 0.29, 4.8e-6 at t = 0.54, rising to 1e-2 from t = 2; the stencil pair P1/PM sits 75 times below at t = 0.29 and
crosses 1e-6 itself at t = 5.8 (its floor grows relative to the decaying At). With my scale A5 fails at t = 0.29
(6.0e-7 < 1e-6); the checker, with its scale, reports A5 held. The control still separates the projectors by 75 or
more at every dump to t = 5.5. Same lesson as A2: TESTS.md must define rms(qh At).
Item (3), records only (members U32S, U32T, U32Tm of run 211309 finished; analysis follows in u3.py): the con.hst
records of U32S and U32T on the release executable are byte-identical to the branch build's in the checker's run
E-20261201-153133-f431df9 (to be confirmed inside the registered u3 run).

## Entry 10 (14:10 PST): outcomes of item (3), P3a-P3f (simulations E-20261201-211309-cf82fa8, all 13 members rc 0;
## analysis E-20261201-220828-3766d85, fig_u3 and fig_u3_mesh looked at)

- Release vs branch: the `usr.sf.con.hst` records of U32S and U32T on the release executable are byte-identical to the
  branch build's of the checker's run E-20261201-153133-f431df9. My record ratios therefore reproduce the checker's
  32^3 numbers exactly: <|M|/[M]> ratio 2.056 at N = 0.88 (s = +1), 2.065 (s = -1); <|H|/[H]> 7.85 at N = 6.0.
- P3a HELD: rms dM(1/2)/rms dM(1) = 0.254-0.271 for 0.5 <= t <= 5.0 (0.394 at t = 0, where the odd and even parts are
  equal); the even part (tensor x tensor) exceeds the odd part (scalar x tensor) by 3.7-10 from t = 0.54 on. After
  t = 6 both approach the rounding floor (5e-15) and the ratio goes to 1.
- P3b HELD, more sharply than predicted: the tensor-only member's M equals the even part of the both-sector pair to
  three digits with correlation 1.000 for t <= 5. The residual does not need the scalar sector.
- P3c HELD: dM at Courant 0.25 and 0.125 at coinciding dumps (t = 1.52, 2.01, 2.50, 4.52, 5.01) agree within
  1.2e-3; beyond t = 7 both are at rounding.
- P3d HELD: lattice mode equation changes rms dM by 0.0-0.5 per cent.
- P3e first half HELD: at the same mode set dM on 64^3 equals dM on 32^3 within 0.7 per cent (t <= 3), a property of
  the continuum sources, not of truncation. Second half FAILED: the scalar-only M on 64^3 is 19-48 times lower than
  on 32^3 after t = 2 (records), i.e. the scalar twin's early record is truncation-dominated on 32^3 and falls by
  about 2^5.5 per doubling. Hence the record ratio grows with the mesh: 2.06 (32^3), 3.58 at N = 1.93 (64^3), the
  card's 9.26 at 128^3 continues the trend [JUDGEMENT for the card: its mode set differs as well].
- P3f FAILED: the mode set 64 -> 256 at 64^3 does not raise the record ratio (3.58 -> 3.44); dM grows with the added
  shells after t = 2, but the scalar-only M grows more.
- Size: rms of the even part over the tensor-only member's uncancelled divergence rms(qh At) = 3.2e-6 to 9.6e-6
  (0.5 <= t <= 5), i.e. of the order of the tensor amplitude itself (rms of the trace-free gt about 2.5e-6 at t = 0
  from `usr.sf.tens.hst`): a second-order term, relative O(h). In units of the record's magnitude, rms dM / <[M]> =
  6.5e-6 to 7.4e-5, against the scalar-only 6.6e-6 (t = 1) rising to 1.7e-2 (t = 3.5, the USR phase).
- Meaning (written into VERIFIER.md section 3): the residual is the second-order inconsistency of a first-order
  source (kick on At only); it is mesh- and step-independent and needs no scalar sector. Statements at first order in
  the tensor amplitude (spectra, r, variance) are untouched at O(h) = 1e-5 relative; statements at second order
  (induced tensors, tensor-scalar cross terms, constraint ratios against a scalar twin) are not supported. A record
  ratio against a scalar-only twin is not a property of the tensor sector: it grows as the mesh removes the twin's
  truncation error.

## Entry 11 (14:10 PST): close of the package

VERIFIER.md written (verdicts beside the lead's, amendments, item (3), claim and no-claim lists, what a gate reviewer
should read first, requests). Not done: T0, T2 (on the checker's runs), T5, T6, T7, T8(b), T9(a, b, d) not
recomputed; no card time used (task: 0 card-hours). My failed predictions, on record above: P1c second half (my
S_h with the wrong eps2 sign), W3/T10 with the continuum sum (1.8e-4), entry 5 (card low shells 1.6e-4 > 1e-4; card
variance 3.7e-3 > 5e-4), P3e second half (the scalar-only M is truncation-dominated on 32^3), P3f (mode set does not
raise the ratio). Disk written: 4.0 GB in E-20261201-211309-cf82fa8 (could go after acceptance), under 1 MB in each
analysis run. No local run writes into the worktree.
