# Second-agent check of the two-draw ensemble (`<scalar_field> noise_draws`, release core-v0.13)

Track E helper `draws/check`, batch 74, 2026-12-03 (decision 0080 item 2(c)). Processors only,
0 card-hours, at most 6 cores. Order kept: own derivation committed first (`DERIVATION.md`,
commit 907ced03c), then core's journal entry 2 and `coord/INTERFACES/noise_draws.md`, then the
source, then runs with a reader of my own (`scripts/check_read.py`; no module of
`python/nrpic`, no script of core or of the lead imported). Predictions before the runs:
`JOURNAL.md` entries 1 and 3; outcomes entry 4.

**Blocking for a paper that states the net momentum of the printed prescription and its
removal: nothing in the derivation, the source or the runs blocks it, provided the statement
(a) is restricted to what was run (noise levels 0 and 1, one rank, uniform mesh, one field
with or without the tensor sector, processors; several fields with two draws are compared
with no twin, by core or by me, and noise level 2 / `noise_mode_eq = mesh` stop), and (b)
words the "unchanged" claim as "every one-point moment of parity-even first-order fields"
(finding F1): the box-mean momentum is itself a same-point moment that changes.**

## 1. Runs

| Run | What | Outcome |
|---|---|---|
| E-20261203-222116-6e4a389 | Monte Carlo of the algebra of DERIVATION.md (4000 realisations, 128 modes; (i), (ii) operator form, (ii) first draw kept) | every formula met, largest bulk z 3.2; `fig/fig_mc_derivation.png` |
| E-20261203-222814-03f48b1 | 50 members on `.work/build_cpu_v13/src/athena`, seeds 20261301-08: slice of all 1054 modes without window (s), slow-roll deck to t = 2 (e), tensor deck to t = 1 (t); pair, independent, equal | 50 of 50 rc = 0 |
| E-20261203-223550-67906ea | slice reading | `results/slice.json`, `fig/fig_slice.png` |
| E-20261203-223553-a3667c9 | evolved reading | `results/evolved.json`, `fig/fig_evolved.png` |
| E-20261203-223556-bb21e38 | tensor reading | `results/tensor.json`, `fig/fig_tensor.png` |
| E-20261203-223350-ed897b0 | lead's eight-seed pairs (E-20261202-124925-ab2a243, E-20261202-220215-015ea59), dump 4 | `results/vzeta.json`, `fig/fig_vzeta.png` |

Every figure was looked at (Read) before its numbers were used.

## 2. Core's derivation against mine, term by term

| Core (JOURNAL-noise-draws entry 2; interface section 2) | Mine (DERIVATION.md) | Verdict |
|---|---|---|
| operator form (X a_k + conj(X) conj(a_-k))/sqrt 2 | (2.2) | same |
| A = (a + conj b)/sqrt 2, B = (a - conj b)/sqrt 2 independent CN(0,1); c = Re(X) A + i Im(X) B | (7.1), (7.2) | same; [VERIFIED] in my MC (power 1.0045 +- 0.0014 of the kept form, cross-spectrum Im 0) and in the code: the independent run's xi equals the pair run's alpha of the same seed to 3.1e-9 of the rms draw (slice run) |
| power per mode unchanged, no extra factor | section 3 | same; code: <\|eta\|^2> = 0.978 +- 0.011 over 8432 modes x seeds |
| cross-spectrum X conj Y vs Re[X conj Y] | section 3 table | same; code: Im of the shell cross-spectrum of the independent members chi2/dof 0.96, 0.97 (evolved), pair coherence 1 to 1e-7 |
| "every one-point moment of any set of first-order fields is the same" | section 4: true for parity-even quantities; differs for same-point bilinears with an odd number of derivatives | **core's wording too broad** (F1); its own J_a = <Pi d_a phi> is such a moment |
| odd part of two-point functions, 4 sum_H Im[X conj Y] sin(k.(x-y)) | (4.1) | same |
| J_a, mean 2 sum k_a w, variance 4 sum k_a^2 w^2 (pair); 0 and 2 sum (independent) | (5.2) | same (sign: core's J_a = <Pi d_a phi> = minus my J; both the same box mean of Pi d_a phi); code: pair seed mean on the formula at z = 0.59 (slice), -1.57 and -0.43 (evolved); independent at z = 0.53, 0.06, -0.26 |
| kicks: real-linear maps, same A, B for slice and every kick | section 6 | same; source: one shell factor x REAL projector for every kicked quantity (section 3 below) |
| constant phase of the mode function: ensemble unchanged, realisation selected | section 7 | same |
| tensor: rotation of the polarisation index, two draws per polarisation | section 8 | same |
| several fields: per quantum mode | section 8 | same |
| sign partner exactly minus; restart; level 2 stopped | not in mine | accepted (not re-tested by me) |
| — | unequal-time spectra differ (section 9 item 2) | core silent; not a defect |
| — | per-mode coherence 1 vs cos^2; scatter of the cross-power estimator Re^2 vs Re^2 + Im^2/2 (section 9 items 5-6) | core silent; measured: pair coherence >= 1 - 3e-11 (slice), independent = cos^2 of the transfer phase, mean deviation +0.004 over 54 shells |
| — | self-conjugate modes | not reachable: `2 n_max < N` is enforced (`scalar_field_noise.cpp` 269-272) and n = 0 is excluded |

## 3. Source, read against the derivation

| Item | Where | Result |
|---|---|---|
| arithmetic of the two-draw synthesis | `scalar_field_draws.cpp` 218-219 (scalar), 253-254 (several fields), 289-290 (tensor); pair lines `scalar_field_noise.cpp` 769-770 | cr = Re X Re A - Im X Im B, ci = Re X Im A + Im X Re B: exactly Re(X) A + i Im(X) B. Holds |
| normalisation | `scalar_field_draws.cpp` 172-184 against `scalar_field_noise.cpp` 529-541 | B = Normal2 x sqrt(1/2) per part as A: E\|B\|^2 = 1. Measured 0.978 +- 0.011. Holds |
| keys of the second draw | `scalar_field_draws.cpp` 174-180 (scalar, several fields), 323-354 (tensor); `utils/rng_mesh.hpp` 104-125 | stream word Stream(3, 2^16 + (dof \| 256)), entity of the mode, epoch of the first draw (scalar) or step 0 (tensor, as its first draws). dof 256, 257, 258, 259-261 are disjoint from every first-draw dof (0-5): independent of the first draws and of the tensor and several-field streams by key, [BACKGROUND] that the counter-based generator gives independent outputs for distinct stream words. Measured for the scalar second draw: <xi eta^*> = (-0.0060, +0.0062) +- 0.0077, corr(\|xi\|^2, \|eta\|^2) = -0.010, Kolmogorov p 0.82 and 0.34, largest cross-seed correlation 0.070 (s.e. 0.031, max of 112). Not measured: the tensor second draws individually (only their consequences, section 4) and dof 259-261 |
| fresh arrays for the second draw | `scalar_field_draws.cpp` 148-153 | new views for `independent` (the defect of core's entry 5 is not present); `equal` aliases. Holds |
| kick path: every kicked quantity on the same (A, B) | `scalar_field_noise.cpp` 828-834 (NoiseStage), `scalar_field_draws.cpp` 212-223 | all nfld fields (Pi, Khat, At_ij) use dof fld_dof(f) (= 0, ndof = 1 for one field, `scalar_field_noise.cpp` 323-324), one shell factor per stage and a REAL projector proj(f,q): one (A, B) per mode, real multipliers only, so no role swap of A and B is possible (DERIVATION section 6). Holds |
| slice: phi, Pi, Khat, conformal factor | `scalar_field_slice.cpp` 189-233 | three passes of NoiseSynthesize (A = W R, B = W'R + W R', Psi = psi_fac B with a real per-mode factor) with the same draws; chi from Psi. The conformal factor is not kicked during the evolution (no source on the constraints). Holds |
| tensor sector | `scalar_field_draws.cpp` 310-373 against `scalar_field_noise_tensor.cpp` 215-268; 380-407 against 712-755 | polarisation tensors formed by identical formulae (FirstSymbol = DrawsFirstSymbol, e1, e2); one (A^s, B^s) per polarisation fixed at set-up for slice (509) and every stage; realised weight re^2 \|A\|^2 + im^2 \|B\|^2 + 2 re im Im(A B^*) correct; window of the history identical. Holds |
| early exit, default bytes | `scalar_field_noise.cpp` 733, `scalar_field_multi.cpp` 631, `scalar_field_noise_tensor.cpp` 370, 755; `scalar_field_draws.cpp` 119-124, 168, 311 | pair bodies untouched; pair returns before any allocation; only alias assignments. Holds (core's T1 bytes; not re-run by me) |
| per-mode path (mesh) | `scalar_field_noise.cpp` 830, 923; `scalar_field_draws.cpp` 143-147 | syn_per_mode is set only with noise_mode_eq = mesh, which stops with two draws. Holds |

Findings (none changes a number of a production run):
- **F1 (wording).** Decision 0080 item 2, core's journal 2.1, interface section 2 (row "one-point
  moments of any first-order fields: same") and the lead's `stage/DRAWS.md` derivation paragraph
  ("every same-point covariance of first-order fields is Re(a b^*) in both") hold for parity-even
  quantities only. A same-point bilinear with an odd number of spatial derivatives (<Pi d_i phi>,
  <K d_i chi>, and every homogeneous vector or odd-rank tensor built from two first-order fields)
  has a mean along the hemisphere with one draw and zero with two (DERIVATION section 4). Proposed
  words: "every one-point moment of first-order fields without an odd number of derivatives".
- **F2 (record of the control).** `equal` is not byte-identical to `pair` in `<basename>.sf.tens.hst`:
  columns 5 and 6 differ in 11 of 22 rows by at most 2.8e-16 relative (run E-20261203-222814-03f48b1,
  te1 against tp1; the other 11 files identical). Cause, read in the source: line 755 of
  `scalar_field_noise_tensor.cpp` (`if (draws_kind != kDrawsPair && have_beta)`) sends `equal`
  through `DrawsTensorRealised`, whose weight multiplies in another order. Either test
  `draws_kind == kDrawsIndependent` there, or reword interface section 2 ("`equal` reproduces `pair`
  to the byte" holds for dumps and the scalar records, not for those two columns). Core's T5
  compared the dumps of UT32 only.
- **F3 (text).** Interface section 6 says "noise_nmax2 = 64 (1067 modes)"; the code logs "1054 modes
  in 54 shells" for these decks (my count of the hemisphere loop gives 1054).
- **F4 (scope, as core states).** The second draws of quantum modes 2-4 (dof 259-261) are checked by
  no comparison; restart (core T6), MeshBlocks (core T7), the kick option with two draws and the card
  build were not re-run by me.

## 4. Runs: what was measured (outcomes against entry 3 in JOURNAL entry 4)

Slice of all modes (slice_window = false, t = 0; 8 seeds; my transfer T^f = c_phi (A - psi B),
T^P = c_phi B - c_pi (A - psi B) from the `.modes` record and the formulae of
`scalar_field_slice.cpp`):
- pair: the solved (xi, eta) per mode have eta = xi to 6.8e-9 of the rms draw; <|alpha|^2> per seed
  0.964-1.039.
- independent: xi equals the pair member's alpha to 3.1e-9 (the first draw is kept, in the phase
  convention of the mode file); |eta - xi| rms 1.37-1.44 (sqrt 2 expected).
- equal: 4 of 4 files identical to pair in every seed.
- box mean of Pi d_x phi (real space, spectral derivative): equals the mode sum with the run's own
  draws to 3e-12 (pair) and 5e-13 of the scatter (independent); pair seed mean -4.49e-11 against the
  formula -4.53e-11 (z = 0.59), 76 s.e. from zero; independent +0.53 s.e. from zero.

Slow-roll deck, kicks on (dumps at t = 1.03 and 2.0):
- power per shell of phi and Pi, independent over pair: chi2/dof 0.74 and 1.08 over 94 ratios.
- per-shell coherence on H: pair >= 1 - 1.0e-7 (rank one at first order); independent equals cos^2
  of the pair members' phase, mean deviation -0.0001 and -0.003; three shells of 3-12 modes per dump
  deviate by 0.05-0.21 (rough z at most 1.96): my bound "0.05 in every shell" ignored the sampling
  of small shells (prediction E2 failed as written, not refuted).
- Im of the shell cross-spectrum, independent: chi2/dof 0.96 and 0.97.
- <Pi d_x phi> over the one-draw scatter sd1: pair -6.45 and -24.87 (formula built from the
  independent members' power and the pair phase: -5.90 and -24.72; z = -1.57 and -0.43); independent
  +0.015 and -0.064 (z = 0.06 and -0.26).
- `.sf.con.hst` column 22: <M_x>/(8 pi <Pi d_x phi>) = 1.0020-1.0041 (t = 1.03) and 1.0002-1.0009
  (t = 2.0) in the pair members. In the independent members <M_x>, <M_y>, <M_z> at t <= 2 are unequal
  and of the size of the momentum scatter: the isotropic residual the lead saw from t = 5.25 on (USR
  deck) is not seen here, which neither confirms nor refutes it (other deck, earlier times).
- equal ee1: 8 of 8 files identical to ep1.

Tensor deck (both sectors, 4 seeds):
- box mean of At_ij d_x gt_ij (an odd-derivative bilinear): pair 4 of 4 positive, 3.3, 17.9, 22.6
  s.e. from zero at t = 0, 0.54, 1.0; independent +1.54, -0.46, -2.59 s.e. (sample s.e. of four).
- `.sf.tens.hst`: realisation sums over mesh variances (col 5/3, 6/4) = 1 to < 1e-6 at t = 0, and
  0.992-0.998 at t = 1, in both ensembles (the two-draw weight with Im(A B^*) is right).
- mesh <gtTF gtTF> at t = 1: pair 2.77-3.17e-11, independent 2.29-3.47e-11 (means 2.98e-11 and
  2.99e-11; expectation column 7: 2.76e-11).
- equal te1: 11 of 12 files identical; finding F2.

## 5. The lead's table `stage/DRAWS.md`, row by row

| Row (statement) | Mark | Reason |
|---|---|---|
| Spectra per mode and shell; freezing | HOLDS | power per mode the same (DERIVATION section 3); measured chi2/dof 0.74, 1.08 |
| One-point widths of phi, Pi, K, R | HOLDS WITH A CHANGE | the expectation is the same (parity-even, section 4). The open number: my reading of the same eight seeds gives var phi -2.969 +- 1.212 per cent and var Pi -2.969 +- 1.212 per cent (run E-20261203-223350-ed897b0; the lead's -2.97 +- 1.21 reproduced). The derived per-seed sd of the paired difference is 3.77 per cent (observed 3.43), so the derived s.e. at eight seeds is 1.33 per cent and the deviation is **2.2 s.e.** (two-sided p 0.026), not 2.45. The pairing buys nothing here: the frozen modes' phase in the code's convention gives a weighted sin^2 = 0.74, and the paired sd (3.77) exceeds one member's sd (3.10). Second-order effects on a variance enter at O(R^2) ~ 1e-4 relative [JUDGEMENT], so a real -3 per cent is not expected; 24 more seeds per ensemble give s.e. 0.67 per cent at 32 seeds. Not run by me (task) |
| (V) of G3, variance of zeta over one-patch | HOLDS | first-order part identical; not testable at eight seeds (as the lead says) |
| (T) skewness, tails, a_zeta | HOLDS | the map is a function of same-point parity-even fields: same one-point joint distribution at first order |
| State part a_R | HOLDS | "possible in principle" is right: nonlocal second-order terms couple a field to another's gradient (section 9 item 4); no change seen |
| Box mean of the momentum constraint | HOLDS | 8 pi <Pi d_x phi> to 0.02-0.4 per cent in my pair members; zero mean with two draws |
| Local momentum-constraint norm | HOLDS WITH A CHANGE | "only through the box-mean part" should read "through the squares and products of odd-derivative same-point covariances, of which the box-mean momentum is one": <(Pi d_i phi)^2> differs by 2 <Pi d_i phi>^2 (Wick), and the geometric second-order terms of M carry other odd bilinears. Not measured here |
| Second homogeneous residual equal in x, y, z | NOT SHOWN | not the ensemble (equal components are not the hemisphere's x > y > z pattern); not present in my slow-roll members at t <= 2; cause open |
| Hamiltonian constraint norms | HOLDS | H is a scalar: its second-order box mean holds only even-derivative bilinears |
| First-order tensor power, r, TT fraction | HOLDS | per mode; tensor history ratios = 1 at t = 0 in both ensembles, mesh power equal within the seed scatter |
| Isotropy of the mean second-order TT field | HOLDS | products of odd parts with hemisphere signs s(k) s(q - k) break the lattice symmetry with one draw (section 9 item 4) |
| Early USR widths not reproduced (B4c) | HOLDS | one-point |
| Level-2 rows | HOLDS (open by construction) | option stops at level 2 |
| Reading paragraph | HOLDS WITH A CHANGE | add the class that can depend on the ensemble: every odd-derivative one-point bilinear (homogeneous vectors: dipoles, net momenta of the scalar and of the tensor sector, which my tensor runs show at 18-23 s.e. with one draw) and the odd part of cross and unequal-time correlations; and the s.e. of row 2 |

## 6. Not done

- No new seeds for the variance (task: not to run them); 24 more per ensemble are the lead's.
- No run with several fields, the kick option, restart or several MeshBlocks with two draws; no
  card run.
- The tensor second draws were not recovered mode by mode (no tensor slice transfer of my own);
  only their consequences were measured.
- Unequal-time spectra (DERIVATION section 9 item 2) were not measured.
