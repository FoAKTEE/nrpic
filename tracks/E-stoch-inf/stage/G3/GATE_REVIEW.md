# GATE_REVIEW.md: independent gate review of G3 of E-stoch-inf

Reviewer of batch 54 (decision 0019 item 3; decision 0065 item 4(d)), fresh context, 2026-12-01 from 16:09 PST.
I produced none of the work under review. No tag `stage/E-stoch-inf/G3-pass-*` existed when I started
(`git tag -l 'stage/E-stoch-inf/*'`: G0, G1, G2 and G2T pass tags only).

(Sections 0 and 2-6 follow after my own check has run; this commit holds only the predictions.)

## 1. My own check: predictions (committed before the run)

Script `scratch/E-stoch-inf/gate_review_G3/review_g3.py` (input of the registered run), 2 cores, processors only,
reads committed run outputs; output a few MB on /data. Uses the fresh verifier's dump reader and map
(`stage/G3/verifier/vlib.py`, independent of the track's) for zeta; everything else is my own code. Seen before
writing these lines, so not predictions: the verifier's `resolution_amp.json` (pair skewness of seed 20262000 at
s = 1: 0.0194865 at 128^3, 0.0194813 at 160^3), `pairs.json`, `a4.json`, `g3r.json`, the G3-C and G3-R figures, and
a first-order Edgeworth estimate I made by hand (A(3) about 4.38 times the skewness: 0.086 for the boxes, 0.087 for
the reference's own skewness).

- R1a (identity). The G3-C 128^3 members of seed 20262000 at s = +-1 (21 dumps, constraint fields on) hold the
  same field at N_f as the baseline members b000 and m000: max |d phi| below 1e-10 of sd(phi) and max |d zeta|
  below 1e-9. Refuted above 1e-6 of sd(phi): then the mesh comparison below concerns another run than the baseline.
- R1b (mesh robustness of the tail shape; the question the gate has to answer for "one mesh"). For the seed-0
  mirrored pair, every item of (T) changes from 128^3 to 160^3 (same random numbers) by less than 0.5 of the
  combined standard error of its (T) comparison on 128 pairs: skewness (below 2e-5: a reproduction, the numbers
  above), excess kurtosis (below 8e-4), F_+(3) and F_-(3) at the own width (relative change about 0.2 per cent,
  bar 0.5 combined s.e. = about 0.47 per cent of F_+(3)), A(3) (below 0.003); the even-part coefficient a_zeta by
  less than 1e-3 of itself. F_pm(4) and A(4) of one pair carry the resampling of about 80 cells beyond 4 sigma per
  box and are reported, not judged. At s = 1/2 the relative changes are of the same size. Refuted if skewness,
  excess kurtosis, F_pm(3) or A(3) moves by more than 0.5 combined s.e.: then the tail shape has a mesh dependence
  comparable to the resolution of (T), and (T) cannot be signed at one mesh.
- R2 (what the comparison tests; arithmetic on the committed JSON). The skewness of zeta is the map's plus the
  state's: skew(zeta) = skew_map - skew(state) with skew_map = 6 a_map sigma_lin and a_map = a_zeta + a_R
  (A14 (b)). Expected: skew_map about 0.0206; the boxes' state contributes -0.00089 (a_R/a_zeta about 0.045); the
  reference's zeta skewness equals skew_map minus its own state skewness (0.00073 +- 0.00088) within 3e-4; the (T)
  skewness difference (-0.00014) equals minus the A4 state-skewness difference (-0.00016) within 5e-5. So the (T)
  skewness item is the A4 state comparison with the map's 0.0206 cancelled, and its 3-s.e. reach on the state is
  about 0.0026, 13 per cent of the map's skewness. Refuted if either side's zeta skewness misses map minus state by
  more than 3e-4: then something beyond a local quadratic map (gradients, a cubic term) enters, and (T) tests more
  than the state.
- R3 (the eight items are one number). A local-quadratic model zeta/sigma = (g + a (g^2 - 1))/sqrt(1 + 2 a^2) with a
  from each side's own non-Gaussianity reproduces the boxes' items: F_pm(3)/Q(3) within 1 per cent, A(3) within
  0.004, excess kurtosis within 1e-3, skewness within 1e-4 when a comes from a_zeta. For the reference (a from its
  own skewness) the model's A(3) is about 0.087 and the measured 0.0996 +- 0.0064 lies about two of its errors
  above it: the -2.1 pull of A(3) in (T) is then the reference's own sampling, not the lattice. Refuted if the box
  items miss the model by more than these bars (the boxes' tail would carry structure beyond the quadratic) or if
  the reference's A(3) lies within one error of its model (then the pull is not explained this way).
- R4 (A1 gate errors). Pooled 8e6 paths: var/lattice sum 0.99855; moment-based s.e. 5.0e-4 within 3 per cent (excess
  kurtosis near 0), so 2.9 s.e. from 1; batch-means s.e. (80 and 100 batches) within 15 per cent of the moment-based
  one (their own scatter is about 8 to 11 per cent), so the verifier's 3.2 s.e. is the scatter of an error estimate,
  not correlated paths. Each 4e6 sample alone within 3 moment-based s.e. Refuted if batch means exceed the moment
  error by more than 25 per cent (correlated paths: every reference error of (T) would be too small).
- R5 (G3-R, ledger row 182, which the verifier did not check). From the saved per-mode arrays: L = (8 O(1/2) - O(1))/3
  equals the stored L to 1e-12; factor of the maxima 3.116, median of the ratio 2.631, sign agreement 1.000 (real
  part) and 0.9965 (imaginary part), to four digits; order from the median about 4.3; the median ratio rises from the
  lowest shells (about 2.4) to the highest (about 2.8). This checks arithmetic and selection only, not the extraction.
- R6 (A8 record, ledger row 180, not checked by the verifier). k000, k001 against their geodesic twins b000, b001:
  rms(alpha - 1) at N_f 2.8e-6 and 2.5e-6 within 5 per cent; the first-order shift (phi_k - phi_b)/(dphi/dN), box
  mean removed, rms 5.0e-5 and 4.3e-5 sigma_lin within 10 per cent. Refuted outside.
- R7 (added 16:33 PST after R1 had run; R1's outcome is known and is the reason for R7). R1 found the seed-0 pair's
  F_pm(4) lower at 160^3 than at 128^3 in four of four cases (-1.4, -5.3 per cent at s = 1; -7.4, -8.7 per cent at
  s = 1/2), each one pair with 35 to 55 cells beyond 4 sigma per box. If that were a property of the solution and not of
  where the grid samples it, it would be several combined s.e. of the nu = 4 items of (T). Test
  (`gate_review_G3/review_g3_r7.py`, tested on an analytic field: resampling error 7e-14): the 160^3 fields evaluated
  at the 128^3 cell centres by Fourier interpolation (|n_i| < 64), zeta formed there with the same map, compared point
  by point with the 128^3 zeta. Prediction: at the same points rms(d zeta) below 2e-3 of sigma (per-mode differences of
  the first-order part 1e-6 to 1e-4 up to |n| = 16, G3-R, larger toward |n| = 32), and the pair's F_pm(4) differ by
  less than 1 per cent, F_pm(3) by less than 0.2 per cent, skewness by less than 2e-5: the changes of R1 at nu = 4 are
  the resampling of the grid. Control: the truncation |n_i| < 64 changes phi on its own grid by less than 1e-6
  relative. Refuted if the same-point F_pm(4) change exceeds 1 per cent (then the nu = 4 items of (T) carry a mesh
  dependence of the size of their judged error and cannot be signed at one mesh).
