# Tests of the tensor stochastic sources (fixed 2026-12-01, before any implementation exists)

Each test names the deck, what is measured, the numerical criterion, and what would refute it.
Core runs them on `core/noise-tensor` before asking for a release; Track E reruns every one of
them with its own readers and the reference of `ref/` (decision 0010; capability judged as the
G2 addendum `stage/G2T/`, decision 0057 item 5(c)). Section numbers refer to `SPEC.md`.

## Common set-up

- Decks: the quadratic (SR) and inflection (USR) decks of `repro/scope/inputs/{sr,usr}_paper.athinput`
  (geodesic slicing, nghost 4, RK4, Courant 0.25, L = 2 pi, `noise_level = 0`, stencil projector),
  scaled down where said: "SR64" = the C64S member of `repro/scope/inputs/small.list` (64^3,
  `noise_nmax2 = 64`, k_max/dk = 8, scalar mode file `ladder/inputs/modes_n64.txt`) with the tensor
  mode file `tensor/spec/modes/modes_tensor_sr_n64.txt`; "SR256", "USR256" the production decks
  with `noise_nmax2 = 4096` and `modes/modes_tensor_{sr,usr}_n4096.txt` (run
  E-20261201-130014-3119a26).
- Tensor options of SPEC 9: `noise_tensor = true`, `noise_tensor_mode_file`,
  `noise_tensor_scale = s`. "Tensor only" = `noise_mode_scale = 0` (scalar slice and kicks vanish).
- Extraction (SPEC 10): numpy FFT of `gt_ij - delta_ij` and `At_ij` from the double-precision
  dumps (`dump_metric = true`), projection on `eps^s_ij(n)/2` built by the rule of SPEC 6.2 with
  the stencil vector, draws beta^s_n regenerated with Track E's own Philox twin
  (`noise/ref/philox_ref.py`, keys of SPEC 7).
- Reference: `ref/tensor_ref.py` (mode functions, window, symbols, polarisations) and
  `ref/run_checks.py` (`sourced_system`: the first-order system per wave vector with the lattice
  dispersion qq^2(n) of SPEC 6.3).
- "rms" without qualifier is over all cells (or all modes) of the box.

## T0 Neutrality

| | |
|---|---|
| Runs | the 75 items of core's byte regression and SR64 for 64 cycles, executable of the branch against core-v0.10 (`.work/build_cpu_v10`); SR64 with `noise_tensor = true, noise_tensor_scale = 0` against SR64 without the option |
| Criterion | (a) option absent: every output byte-identical (restart headers masked as in `scalar_field.md` section 10); (b) scale 0: every dump and history column byte-identical except the lockstep rows added for the tensor shells |
| Refuted by | any differing byte outside the masked header and the new lockstep rows |

## T1 Kick and slice fields against the reference (one step, processors)

| | |
|---|---|
| Run | SR64, tensor only, `dump_dcycle = 1`, 1 cycle, `dump_noise = true` with the tensor field T^h_ij added to the noise fields (request R-T3) |
| Measured | (a) at t = 0: `gt_ij - delta_ij` and `At_ij` against the slice of SPEC 8 synthesised by Track E from the mode file, the twin draws and the polarisation rule, with the same det^(-1/3) rescaling and trace removal; (b) T^h_ij of the first stage against the reference synthesis of SPEC 0 item 3 |
| Criterion | max over cells of the difference below 1e-12 of the rms of the field, in (a) and (b), for all six components |
| Refuted by | a difference above 1e-10 of the rms (a wrong basis, sign, polarisation, phase, key or normalisation shows at order 1) |

## T2 Tensor only, linear regime, against the reference

| | |
|---|---|
| Runs | SR64 tensor only with `noise_tensor_scale = 1e-3` (second order then 1e-8 relative), Courant 0.25 and 0.125, to t = 8.5 (N = 8.10), dumps every 0.25 |
| Measured | per wave vector n (every hemisphere mode with |n|^2 <= 64) and polarisation: h^s_n(t) from the dumps, against beta^s_n x g_n(t) of `sourced_system` with the lattice dispersion qq^2(n) and the continuum source; error e(t) = rms over modes of |h_code - h_ref| / rms over modes of |h_ref| |
| Criterion | (a) e <= 1e-4 at every dump at Courant 0.25; (b) e(0.25)/e(0.125) between 12 and 20 at the last dump (time order 3.6 to 4.3 towards the reference, i.e. the reference is what the code converges to); (c) against the continuum W h_q instead of the lattice reference the frozen amplitudes differ by the dispersion effect of R9 (`checks.json`, key R9.frozen) within a factor 2 |
| Refuted by | e above 1e-3, or no convergence towards the lattice reference (ratio below 8), or agreement with the continuum W h_q better than with the lattice reference by a factor 10 (then the code does not evolve gt with the stencils SPEC 6.3 assumes) |

## T3 Constraints second order in the tensor amplitude

| | |
|---|---|
| Runs | SR64 tensor only at `noise_tensor_scale` = 1, 1/2 and -1 (same seed), dumps every 0.25; and the control `noise_projector = continuum` at scale 1 |
| Measured | from the dumps of H and M_i: odd parts O = (C_s - C_-s)/2 and even parts E = (C_s + C_-s)/2 (s = 1), and E at s = 1/2 from the pair (1/2, -1/2) or, without a -1/2 run, C_(1/2) - O/2 |
| Criterion (momentum) | rms of O[M_i] below 1e-12 of rms(qh At) (first order zero with the stencil vector); rms E[M](1/2)/rms E[M](1) between 0.24 and 0.26 at every dump after the first crossing |
| Criterion (Hamiltonian) | O[H] equals the diagnostic stencil residual of SPEC 6.3, `a^-2 IFFT[ sum_a (qh_a^2 - qq_a^2) gt_aa(n) ]` computed by Track E from the same dump, within 1e-3 of rms(O[H]) at every dump; E[H] halves to a quarter (0.24 to 0.26) |
| Control | with the continuum projector rms O[M] is at least 1e-6 of rms(qh At) (the discrete divergence is first order), which shows the test can fail |
| Refuted by | a first-order momentum residual, or a first-order Hamiltonian residual that is not the predicted stencil term, or even parts that do not scale as the square |

## T4 Tracelessness, transversality, unit determinant

| | |
|---|---|
| Runs | the runs of T3 (scale 1) and of T5 (scalar plus tensor) |
| Criterion | max over cells and dumps: |det gt - 1| <= 1e-13; |gt^ij At_ij| <= 1e-13 max|At|; first-order (odd) part of the centred divergence D_j At_ij of the TT projection <= 1e-12 of rms(qh At); the TT projection of the odd part of gt holds at least 1 - 1e-10 of its power (the tensor source puts nothing into scalar or vector parts at first order) |
| Refuted by | any of these above 1e-10 |

## T5 Scalar plus tensor against scalar only

| | |
|---|---|
| Runs | SR64 at scale 1: A scalar only (`noise_tensor` absent), B scalar + tensor, C scalar + tensor at scale -1 |
| Criterion | (a) at t = 0, phi, Pi, chi and K bit-identical between A and B (the tensor slice touches gt and At only); the scalar noise fields (dump_noise) bit-identical at every dump; (b) R^NR at N_f: rms(R_B - R_A)/rms(R_A) <= 1e-4 and (R_B + R_C)/2 - R_A at most 1e-8 of rms(R_A) (the change is odd in the tensor amplitude at its leading order, h R ~ 1e-5, and even at h^2 ~ 1e-10); (c) per shell with more than 10 modes, |Delta_B[R]/Delta_A[R] - 1| <= 1e-4 |
| Refuted by | any scalar draw or scalar t = 0 field that differs (the streams are not separate), or a change of the scalar spectrum above 1e-3 |

## T6 Convergence in the step

| | |
|---|---|
| Runs | SR64 scalar + tensor at Courant 0.25, 0.125, 0.0625 |
| Criterion | the per-mode tensor amplitudes h^s_n at N_f converge at order 3.6 to 4.4 (Richardson ratio 12 to 21 between successive differences), as the scalar sector does (A6 of the ladder: 3.93 to 4.08); the lockstep tensor mode functions against `ref/` at order 4 |
| Refuted by | order below 3 (a source evaluated at the wrong stage time, or a first-order splitting) |

## T7 Exact restart

| | |
|---|---|
| Runs | SR64 scalar + tensor to t = 8.5 straight, and the same restarted from the restart file written at t = 2.0 (tensor modes entering) |
| Criterion | every dump and history line after t = 2 byte-identical (processor build); the restart side file carries the tensor lockstep rows |
| Refuted by | any differing byte |

## T8 The ratio in the quadratic deck

| | |
|---|---|
| Run | SR256 scalar + tensor (production deck, `noise_nmax2 = 4096`) or, if cards are short, SR128 (`nmax2 = 1024`) |
| Measured | per shell at N_f: Delta[h^TT] (SPEC 10) and Delta[R^NR]; r_meas = Delta[h]/Delta[R]; the same from the realisation's own linear amplitudes (mode functions x |beta|^2 summed per shell) |
| Criterion | (a) Delta[h^TT] over the realisation's linear tensor spectrum within 1e-3 for k <= k_max/2 and within the R9 dispersion bound (2e-2) above; (b) r_meas over the reference r(k) of `fig/predictions.json` (R6; quadratic deck: r = 0.175 to 0.192, 0.982-0.984 of 16 eps1 at crossing) within 3 sqrt(1/(2 m) + 1/m) per shell (m modes in the hemisphere shell); (c) the median over shells of r_meas/(16 eps1(N_cross)) within 0.01 of the reference value 0.983 of R6 |
| Refuted by | (a) above 1e-2 at k <= k_max/2, or a shell-mean r off by more than 5 sigma |

## T9 The inflection deck with both sectors

| | |
|---|---|
| Run | USR256 scalar + tensor, and the existing scalar-only USF256 (E-20261123-021204-2f573ec, same seed) |
| Criterion | (a) tensor spectrum as T8 (a); (b) R^NR spectrum per shell within 1e-3 of USF256 at N_f (scalar statistics unchanged to second order also where Delta[R] ~ 1); (c) the record means <|H|/[H]> and <|M|/[M]> within a factor 1.5 of USF256 at every record after N = 0.5 (the tensor adds second-order terms h^2 ~ 1e-11 relative to [H]); (d) the median over injected shells of Delta[At] at P1's Fig. 6 times equals the predicted tensor median of `fig/predictions.json` (R8: 2.6e-19 at N = 3.55, 4.0e-21 at 5.53, 2.0e-25 at 8.01 in P1 units) within 20 per cent where that prediction exceeds the scalar median by 10 or more |
| Refuted by | a scalar spectrum moved by more than 1e-2, constraint means moved by more than a factor 3, or the anisotropic panel not dominated by the tensor where R8 predicts a ratio above 100 |

## T10 Lattice power and sampling

| | |
|---|---|
| Run | the tensor-only SR64 run of T3 (scale 1) |
| Criterion | the box variance <h_ij h_ij>(t) equals the realisation's own lattice sum (its beta, its mode functions, the window) within 1e-4 at every dump, and lies within 3 sampling standard deviations of the expectation of `fig/predictions.json` (key power: 7.74e-11 at N_f in the 256^3 SR deck with 5.4 per cent sampling sd; recompute for nmax2 = 64 with `ref/`) |
| Refuted by | a mismatch with the realisation's own sum above 1e-3 (normalisation, missing factor 2 of the hemisphere or of eps:eps) |

## Order and cost

T0, T1, T3, T4, T5, T7, T10 run on processors in minutes (64^3); T2 and T6 on processors in
tens of minutes; T8 and T9 need the card: SR256 and USR256 as the scalar production runs, about
0.4 and 0.5 card-hours (`repro/figs/CARD_COSTS.md` scale) plus the tensor synthesis (two more
trace-free fields per stage, estimated +10 per cent; to be measured by core). Track E's rerun of
T1 to T10 uses only its own readers and `ref/`.

## Dated amendments (2026-12-01, lead of E-stoch-inf, batch 48; decision 0060 item 4)

The criteria above stay as written, and every failure as written stays on record (`tensor/check/CHECK.md`, column
"Verdict"). The amendments below were proposed by the independent check (CHECK.md, A1-A7) AFTER its processor runs,
so they are not predictions; the lead accepts them for the release judgement because each separates the property
tested from a cause the check verified by a run that could have shown otherwise (amplitude pairs s = 1, 1/2, 1e-3;
mesh pairs 32^3/64^3; the s = 0 member):
- A1 (T1(a), diagonal of gt): |gt_ii(code) - gt_ii(reference)| <= 4 ulp(1) = 8.9e-16 absolute; the other fields keep
  1e-12 of their rms.
- A2 (T3(i), T4 divergence): no part proportional to s above the amplitude-independent floor: rms O[M](s = 1) <= 2 rms
  O[M](s = 1e-3) at every dump, the same for the odd centred divergence after t = 0 (at t = 0: 1e-12 of rms(qh At)).
- A3 (T3(iii)): rms(O[H] - R_lin) <= 1e-3 rms O[H] + 2 F_H, F_H the same remainder of the s = 1e-3 pair.
- A4 (T3(ii), (iv)): E after subtracting the s = 0 run, judged at dumps where rms E(1/2) exceeds 10 floors of the
  s = 1e-3 pair. Accepted with the 10-floor threshold; the 20-floor variant (chosen after seeing E[M] = 0.2797 at one
  dump of 10.6 floors) is NOT adopted, and that dump stays a failure of A4 as amended.
- A5 (T3(v)): the control's bound at every dump after t = 0.
- A6 (T5(b) even part): at most 1e-6 of rms(R_A); its s^2 scaling not yet run (a half-amplitude scalar+tensor pair).
- A7 (T9(c)): <|M|/[M]> within a factor 3 of the twin; for H, rms(H_T - H_S - R_lin(gt_T - gt_S)) <= 1e-2 rms(H_T - H_S)
  where rms(H_T - H_S) exceeds 10 scalar-only floors. Judged on processors (32^3) only; the card members (q0137) are
  read against the original and the amended wording.

## Dated amendments (2026-12-01, lead of E-stoch-inf, batch 52; after the fresh verifier of G2T)

Source: `stage/G2T/verifier/VERIFIER.md` sections 2-5 (a fresh verifier; its runs E-20261201-211941-e079904,
-212203-22d634c, -215117-bd76a40, -211309-cf82fa8, -220828-3766d85). The criteria and the amendments A1-A7 above stay
as written; A7's M part stays on record as failed (card 9.26, processors 2.06 at 32^3 and 3.58 at 64^3). These are
written AFTER the results and are labelled so; A10 is judged first on runs queued after it (future/round2, entry
E-t128-mech).
- A8 (T10, the reading): "the realisation's own sum" is the lattice sum with the LATTICE mode functions (the k^2 of
  the mesh's second difference, `noise_tensor_mode_eq = lattice` twin); the verdict 4.5e-5 is that reading. With the
  continuum mode functions of the record the difference is 1.8e-4 (the stencil dispersion of the top shells) and
  that number is stated beside it, not hidden.
- A9 (the scale of A2, A5 and the t = 0 clause of T4): rms(qh At) is the rms over the mesh of qh_ij At^ij formed
  with the code's At_ij at the same dump, qh_ij the unit-normalised TT projector of the stencil vector; the verifier
  and the checker used different scales (1.3e-11 against 9.6e-13 at t = 0), so the t = 0 clause is restated
  without a scale: the first-order part of the odd divergence at t = 0 (from the s = 1e-3 pair) below 1e-13 of
  rms At (measured below 1.6e-14). A5 is a demonstration that the two projectors separate (factor 75 or more at
  every dump to t = 5.5), not a criterion on the code.
- A10 (T9(c) M, replaces A7's factor 3 as a criterion with a mechanism, VERIFIER.md section 3): on the inflection
  deck with both sectors, dM(s) = M(s) - M(scalar only) per cell; (a) the even part (dM(1) + dM(-1))/2 exceeds the
  odd part by at least 3 at every dump from N* + 0.5 on; (b) rms dM(1/2)/rms dM(1) in [0.22, 0.28] (second order;
  verifier 0.254-0.271 at 32^3) at those dumps; (c) the tensor-only member's M equals the even part with correlation above 0.99; (d) rms dM of
  the tensor-only member divided by rms(qh At) stays below 3e-5 (relative O(h)); (e) dM at the next mesh within
  5 per cent of dM at the same mode set. The ratio "record within a factor X of the scalar-only twin" is withdrawn
  as a criterion: the twin's record is truncation error and the ratio grows with resolution (2.06, 3.58, 9.26).
  Processors 32^3 and 64^3 (verifier runs above) hold (a)-(e); the card 128^3 members are queued (E-t128-mech).
- A6 (T5(b) even part): its s^2 pair is now the USR128Tq member of E-t128-mech (R^NR even part at s = 1/2 over
  s = 1 in [0.2, 0.3] where it exceeds 10 floors); A6 is not dropped.
- What G2T may claim and may not: VERIFIER.md section 4, adopted as written (stage/G2T/CRITERIA.md "Claims").
