# Journal: the trial merge `core/union-v13` and the two-draw ensemble `core/noise-draws`

Session of batch 69 (2026-12-02, slot `wt/core-s3`), owner core. Decision 0079 items 2(c)
and 3. Times from `date` (PST). Labels: [VERIFIED], [BACKGROUND], [JUDGEMENT], [TO VERIFY].

## Entry 1 (12:31 PST): the trial merge, and what the regression should show

Done before this entry: `git switch -c core/union-v13 origin/core/nrpic` (ff947da12), `git merge
main` (b2dd2e8d2), then in the order of the task `origin/core/tracks-acf` (763932dd0),
`origin/core/defects` (d19327257), `origin/core/kick-order2` (b82a87c14),
`origin/core/kick-family` (c8ef5d43d), `origin/core/tt2-ensemble` (108e62bec). One conflict in
the whole chain, none in source: `tracks/core/DISK.md` (core/nrpic's section "Batch 64" and
core/defects' section "Batch 65" appended at the same place; both kept, in that order). The
processor executable built in 193 s (`.work/build_cpu_union`, g++ 11.4.0, Kokkos Serial).

Prediction U1 (byte regression, `tracks/core/analysis/release/regress_v04.py`, twelve set-ups,
against `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`): 75 of 75 items identical
(geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10).
Reason: the one change of the five branches that acts without an option on a field value is
the table potential of core/defects, and no regression set-up has `potential = table`; the
lockstep check of core/defects only stops runs whose lockstep data are not finite; the
branches' other changes are behind options (`deposit_cap_spread`, `adm_mass`,
`noise_kick_consistent`), or Python. Refuted by one item of class "other".

Prediction U2 (one example deck per branch against that branch's published executable, all
output files except the log): byte for byte in every case, because the later merges touch other
functions: (a) `core_tracks-acf`: `examples/deposit_cap_spread.athinput` (pcs, 4 cycles);
(b) `core_defects`: `examples/f8l32_s0.1.athinput` to t = 1 with the flat table (the repaired
table potential, the same source in the union); (c) `core_kick-order2b`:
`examples/usr_stochastic_consistent.athinput` to t = 1.26; (d) `core_kick-family`:
`examples/usr_stochastic_consistent_time.athinput` to t = 1.26. Where it could fail: (c),
because core/kick-family rewrote the entry of the kick option (`Kick2Member`, "true is k, whose
arithmetic is untouched") after `core_kick-order2b` was published, and (b)/(c)/(d) through the
lockstep check that core/defects added to `NoiseStage` and `NoiseUpdate`. A difference in any
data byte refutes U2 for that branch and is reported, not repaired here.

## Entry 2 (12:40 PST): derivation of the two-draw ensemble, before code

Sources read first: the knowledge base's reading `origin/kb/main:tracks/kb/lead_b68/DRAWS.md`
(paper B = arXiv:2512.14649 `PRD_v2.tex` L121-127, L297, L308-312, L375, L486 and its recipe
arXiv:2502.06783 `main_V2PRD.tex` L463-465, L852-856, L869-873: ONE complex draw per pair of
opposite wave vectors with the complex mode function, which is what the code does; paper A =
arXiv:2401.08530 `Stochastic_Inflation.tex` L452-463 as written: two independent draws,
(1/sqrt 2)[F^-1{dX_k alpha_k} + c.c.], <alpha_k alpha_k'> = 0 for all k, k'; the published
lattice run arXiv:2405.10692 `draft_JCAP.tex` L340: the real part of the cross-correlation
only), and `tracks/core/interfaces/tt_second_order_mean.md` section 7a (the net momentum).
Nothing below says anything about any authors' code. [VERIFIED that the texts read so: kb]

### 2.1 The two ensembles

Notation of `scalar_field_noise.cpp`: a real field is xi(x) = sum_{k in H} 2 Re[c_k e^{ik.x}],
H the hemisphere of the mode set, and every first-order quantity X (R^>, its derivative, the
kick sources S_R, T_ij) has a complex shell factor X_k(t) that is REAL-LINEAR in the lockstep
mode function (u_k, u_k') = (R, dR/dtau) of its shell.

- `pair` (the code so far): c^X_k = X_k a_k, one a_k ~ CN(0,1) per pair (k, -k).
- `independent`, operator form with a -> alpha (paper A L452): the coefficient of e^{ik.x} is
  c^X_k = (X_k a_k + conj(X_k) conj(b_k))/sqrt 2, with a_k the draw of +k and b_k = a_{-k} the
  draw of -k, independent, both CN(0,1). (conj(X_k) is the factor of the conjugate mode
  function because X is real-linear in u; X_{-k} = X_k: the factors depend on the shell.)
- The same ensemble in the basis the code uses. Put A = (a + conj b)/sqrt 2 and
  B = (a - conj b)/sqrt 2. (a, conj b) -> (A, B) is unitary, so A and B are again independent
  CN(0,1) (<A conj B> = (<|a|^2> - <|b|^2>)/2 = 0, <A B> = 0), and
      c^X_k = Re(X_k) A_k + i Im(X_k) B_k.                                        (1)
  The real part of the mode function carries one draw and its imaginary part the other. With
  B = A, (1) is X_k A_k: the pair ensemble. So the code keeps the draw it has (A = the alpha_n of
  degree of freedom 0, same key) and adds one new draw B per mode; `pair` is (1) with B := A,
  arithmetic unchanged; a run of each ensemble with one seed shares A (common random numbers:
  the two runs differ in the part of the field that multiplies Im u alone).
- Normalisation. <|c^X|^2> = Re(X)^2 + Im(X)^2 = |X|^2 in both: the power per mode is the same,
  no factor is needed beyond the 1/sqrt 2 of the operator form (which (1) has absorbed).
- Cross-spectrum of two quantities X, Y of one mode (field and momentum):
  pair <c^X conj c^Y> = X conj(Y) (complex); independent Re(X)Re(Y) + Im(X)Im(Y) = Re[X conj Y]
  (real: the symmetrised spectrum; the lattice paper's "real part only").
- One-point moments. At a point <xi_X xi_Y> = sum_H 2 Re<c^X conj c^Y> = sum_H 2 Re[X conj Y]
  in both ensembles, and the fields are Gaussian: every one-point moment of any set of
  first-order fields is the same. What differs is the odd part of the two-point functions,
  <xi_X(x) xi_Y(y)> - <xi_Y(x) xi_X(y)> = sum_H 4 Im[X conj Y] sin(k.(x - y)) (pair), 0
  (independent).

### 2.2 The box-mean momentum density

Pi = sum_H (c^P e^{ik.x} + c.c.), d_a phi = sum_H (i k_a c^f e^{ik.x} + c.c.), so the box mean is
<Pi d_a phi>_V = sum_H 2 k_a Im[c^P conj(c^f)]  (S_a = -Pi d_a phi; section 7a's formula).
With w_k = Im[T^P_k conj(T^f_k)] (T^f, T^P the first-order transfer functions of the field and
its momentum; a Wronskian: for a free mode 1/(2 a^3) whatever k):

- pair: Im[c^P conj c^f] = w_k |a_k|^2, so J_a := <Pi d_a phi>_V = sum_H 2 k_a w_k |a_k|^2,
  E[J_a] = 2 sum_H k_a w_k (no phase: it does not average out, and k_x >= 0 on H),
  Var[J_a] = 4 sum_H k_a^2 w_k^2 (|a|^2 is exponential: variance 1).
- independent, from (1): c^P conj c^f = P_r F_r |A|^2 + P_i F_i |B|^2 - i P_r F_i A conj B
  + i P_i F_r B conj A, imaginary part (P_i F_r - P_r F_i) Re(A conj B) = w_k Re(A_k conj B_k):
      J_a = sum_H 2 k_a w_k Re(A_k conj B_k),   E[J_a] = 0,   Var[J_a] = 2 sum_H k_a^2 w_k^2  (2)
  (Var Re(A conj B) = 1/2). In the operator basis Re(A conj B) = (|a_k|^2 - |a_{-k}|^2)/2: the
  momentum is sum over ALL wave vectors of k_a w_k |a_k|^2/... the occupation of +k minus that
  of -k. The pair ensemble puts every quantum on H; the independent one puts them on both
  sides with equal mean. Zero mean, and a scatter 1/sqrt 2 of the pair scatter about its mean.
- Control: B := A in (2) gives back sum_H 2 k_a w_k |A_k|^2, the pair value, exactly.
- Against the knowledge base's numbers (massless field in de Sitter, sharp crossing at sigma =
  1, 16 cells; DRAWS.md section 6: one-draw 0.5947 and 0.4901 of the local size, two-draw
  Monte Carlo scatter 0.073 and 0.037): for one shell w/(|u||udot|) = sigma/sqrt(1 + sigma^2) =
  0.707, mean = 0.707 sqrt 3 <k_x/k>_H = 0.61 for a continuous hemisphere (lattice shell:
  0.5947), and (2) gives the two-draw scatter 0.707 sqrt 3 sqrt(2/3)/(2 sqrt N_H) = 0.5/sqrt N_H
  = 0.071 for the 49 pairs of that shell. Prediction F1 (a registered script with the lattice
  sums, before any run of the code): my sums give 0.5947 and 0.4901 (x; kb's formula, same
  definition) and the independent scatter within 5 per cent of kb's Monte Carlo 0.073 and 0.037
  (4000 realisations: 1.1 per cent sampling error of a standard deviation); a scatter off by
  sqrt 2 (0.103 or 0.052) refutes the factor 1/2 of (2).

### 2.3 Time evolution: what the kicks become

The lockstep mode equation and every map from (u, u') to a shell factor (S_R = u W'' + [2u' +
(3 - eps2) H u] W', the slice's A = W u and B = W'u + W u', the tensor S_h) are linear with
REAL coefficients that depend on time alone. Hence Re u and Im u are each a solution, the
factor of Re u is Re X and that of Im u is Im X, and (1) at every stage is "the same linear map
applied to each of the two parts": the part with draw A evolves with (Re u, Re u'), the part
with draw B with (Im u, Im u'). The slice and every kick use the same A and B (one
realisation). No second set of lockstep data is needed: the complex mode function already is
the two real sets.
- noise_level = 0 (Friedmann lockstep) and 1 (box means): the coefficients are uniform and
  real in both; at level 1 they depend on the realisation through the box means (second
  order), which changes nothing in the argument. Exact.
- noise_level = 2 and noise_mode_eq = mesh: R and Pi_R are real mesh fields started from the
  synthesis ((1) applies there) and evolved with LOCAL real coefficients; the kick of a mode is
  S_R with the projections of the mesh fields, which contain the draws. A real field stays
  real and no step refers to a draw again, so the mesh path carries two draws through
  unchanged. What does not carry over is the record `.rmodes` (projection divided by alpha_n:
  the "effective mode function" has no meaning with two draws). [JUDGEMENT until run: the
  option is stopped at `noise_mode_eq = mesh` unless a test of this session covers it.]
- Linearised constraints of the kicks (kick sources of Pi, Khat, At_ij from one S_R per mode
  with real factors): they hold per complex coefficient, for any coefficient; (1) is one.

### 2.4 The initial slice

`scalar_field_slice.cpp` synthesises R^> = W u and dR^>/dtau = W'u + W u' and derives Psi,
delta phi, delta K, delta Pi, chi from the two coefficients (A_k, B_k of that file) with real
factors; its header shows the linearised Hamiltonian and momentum constraints vanish "for any
pair (A, B)". With (1) the pair is (Re(Wu) A + i Im(Wu) B, ...): another pair. The slice of the
independent ensemble satisfies the linearised constraints as the pair slice does, to rounding
with `slice_k2 = stencil`. Nothing to change beyond the synthesis.
At second order the slice does not satisfy the momentum constraint in either ensemble; what
changes is its box mean: 8 pi J_a is homogeneous and nonzero in every pair run, zero in the
mean with scatter (2) in an independent run.

### 2.5 Tensor sector, several fields

- Tensors: h_ij(k) = sum_s eps^s_ij(k) h_k beta^s_k (pair). Operator form: sum_s [eps^s(k) h
  a^s_k + conj(eps^s(-k)) conj(h) conj(a^s_{-k})]/sqrt 2. The eps^s are real; eps^s(-k) spans
  the same transverse trace-free plane as eps^s(k), related by a real rotation of the index s,
  and a rotation of two independent CN(0,1) draws is again two such draws. So in the basis of
  (1): h_ij(k) = sum_s eps^s_ij(k) [Re(h) A^s_k + i Im(h) B^s_k], two polarisations with two
  draws each; A^s = the beta^s of degrees of freedom 1, 2 (unchanged), B^s new.
- Several fields: the mode matrix u_I^alpha per shell, c^I_k = sum_alpha u_I^alpha a^alpha_k
  (pair); independent: sum_alpha [Re(u_I^alpha) A^alpha + i Im(u_I^alpha) B^alpha]; the
  matrix equation is real-linear, the argument of 2.3 holds per quantum mode alpha.

### 2.6 Random streams

Stream 3, mode-keyed sub-streams 2^16 + dof (rng.md section 6.2: dof 0 scalar and quantum mode
1, 1 and 2 the tensor polarisations, 3 to 5 quantum modes 2 to 4, 6 to 65535 unassigned).
Second draw B of the degree of freedom d: dof d + 256 (bit 8; `StochasticSecondDraw(d)`), same
entity, step 0, draw 0. Dof 256 to 261 are assigned by this, 6 to 255 and 262 on stay free.
With the option absent nothing new is drawn and every existing key is untouched.
`noise = power` (the generator's unit test) has no mode function: not built there (stop).

### 2.7 Mode files, sign pairs, second-order kick options, restart

- Mode files: the rows |n|^2, Re u, Im u, Re u', Im u' ARE the two real coefficient sets; the
  format does not change. Under `independent` columns 2 and 4 go with draw A, columns 3 and 5
  with draw B. A constant phase of the mode function, irrelevant under `pair` (it rotates a_k),
  now mixes the two sets: (1) is invariant only under u -> -u and u -> conj u... precisely,
  under a phase e^{i theta} the ensemble (not the realisation) is unchanged, because the
  operator form is invariant under a -> e^{-i theta} a, b -> e^{-i theta} b. So the phase
  convention of a mode file changes which realisation a seed gives, not the statistics.
- Sign pairs (Track E's `noise_mode_scale = -1`): u -> -u flips Re u and Im u together, (1)
  changes sign for every quantity: the first-order field of the partner is exactly minus, as
  before. The even/odd split of a sign pair stays exact.
- `noise_kick_consistent` (k, pi, flow, time): the second-order corrections are built from the
  synthesised kick fields and mesh fields (`Kick2Apply`), and member `time` from a difference
  of shell factors synthesised by `NoiseSynthesize`: real-linear in the shell factors, so (1)
  passes through. Compatible by construction. [TO VERIFY by a run, else stop.]
- Restart: the draws are functions of (seed, stream, mode, 0); `NoiseSetup` redraws them, the
  restart file holds the parameter. Nothing is stored.

### 2.8 Second-order transverse-traceless power within a lattice orbit

Pair: only q -> -q is a symmetry of the ensemble; the mean power of a wave vector depends on
its direction (0.6 to 1.0 per cent within an orbit at 16 cells, section 7a item 1). Independent:
the first-order field is Gaussian with covariances that depend on the wave vector through
lattice-symmetric functions alone (|T|^2 and Re[T conj T'] of shells and stencil symbols), so
the ensemble is invariant under all 48 lattice symmetries and the mean second-order power is
the same on a whole orbit: spread zero (rounding in a mean reference). In runs it cannot be
seen with seeds: the power of one wave vector in one realisation scatters by order one (the
variance is 2.6 to 5.9 times the Gaussian value, decision 0078 item 1), so the mean of N seeds
has a relative error sqrt(V/N) with V = 3 to 6 per wave vector; to resolve a spread of 6e-3 at
three standard errors needs N ~ V (3/6e-3)^2 ~ 1e6 seeds per orbit member (1e5 with the 12 to
24 independent members of an orbit pooled against each other). Eight seeds give 60 to 90 per
cent per wave vector. Only the ensemble-mean reference resolves it.

## Entry 3 (12:50 PST): outcome of U1 and U2, and of F1

- U1 HELD: 75 of 75 items identical to release core-v0.12 (run core-20261202-203127-5ed136f;
  figure core-20261202-204016-9be3686 looked at, twelve bars of one colour).
- U2 HELD in the four cases: defects 12 of 12, kick-order2b 12 of 12, kick-family 12 of 12 (run
  core-20261202-203149-fe00c42, closed as failed because its case a did not start: my script
  named the particle file of the tracks-acf example relatively), tracks-acf 13 of 13 (rerun
  core-20261202-203759-1ed70e6, 304 s per executable). Neither place where I said it could fail
  failed (the kick option's entry rewritten by core/kick-family; the lockstep check).
- F1 HELD (run core-20261202-203436-2d243d9, figure looked at): my lattice sums give 0.5947,
  0.1312, 0.0269 (case S) and 0.4901, 0.1054, 0.0263 (case C), the knowledge base's values to
  the four digits it prints; the two-draw scatter of formula (2) is 0.0718 and 0.0372 against
  the knowledge base's Monte Carlo 0.073 and 0.037, and a Monte Carlo of formula (1) itself
  gives 0.0726 and 0.0375 with mean -0.0009 and +0.0013 (4000 realisations); one-draw scatter
  0.1015 and 0.0526 (Monte Carlo 0.1009, 0.0523): ratio 1/sqrt 2 as derived. <Pi^2> and
  <phi Pi> agree between the ensembles (1.620 and 1.625 against 1.6253; -1.620 and -1.623
  against -1.6253). The factor 1/2 of (2) could have failed here and did not.
- Text for the release session: `tracks/core/UNION-v13.md`.

## Entry 4 (12:53 PST): source written; predictions of the tests, before any run of the new build

Source (branch `core/noise-draws` on the union): `athenak/src/scalar_field/scalar_field_draws.cpp`
(new: option, second draws, tensor second draws and sums), `utils/rng_mesh.hpp`
(`StochasticSecondDraw`), hooks: one branch each in `NoiseSynthesize`, `MultiSynthesize`,
`NoiseTensorSynthesize` (pair: the lines that were there, untouched), one call each in
`NoiseInit`, `NoiseDrawAlpha`, `NoiseTensorSetup`, `NoiseTensorHistory`, two stores of the
polarisation tensors and one branch of the start-up message in `NoiseTensorSetup`/`Slice`.
Values `pair` (default when absent), `independent`, and the control `equal` (the code path
of independent with B := A). Stops: `noise = power`, several ranks, refined mesh,
`noise_mode_eq = mesh` (so `noise_level = 2`). Python: `rng.stochastic_second_draw`,
`sf_tensor.amplitudes(second=True)`, `sf_tt2.Reference(draws=...)` (three lines of the scalar
sector and three of the tensor sector go through `_amp`, `_tamp`), `sf_tt2_mean`: degrees of
freedom "<dof>:re" and "<dof>:im" (`Transfer` of one part of the mode function; `transfers_of`
makes both when the deck says independent).

Predictions (decks `problems/scalar/sr_stochastic.athinput` = SR and `usr_stochastic.athinput`
= US at 32 cells with the lean dump, as R2 of `JOURNAL-tt2-ensemble.md`; seeds 20261202 to
20261209; processors):

- T1 bytes. (a) Option absent: every output file of SR32, US32 and of the tensor deck UT32
  (`usr_stochastic_tensor`, both sectors) to t = 0.5 has the bytes the union build writes.
  (b) `noise_draws = pair` in the deck: the same data bytes (dumps, histories, `.modes`,
  `.tmodes`; the copy of the deck and the parameter text differ by that line). Where it could
  fail: the two stores added to the polarisation loop of the tensor set-up, or a different
  contraction of the synthesis expressions now that a second branch stands beside them. A
  differing data byte refutes it, and then the default path is not "the union's bytes".
  (c) The twelve set-ups of `regress_v04.py` against core-v0.12: 75 of 75.
- T2 first order. With the draws of the Python twin the coefficient of every mode of delta phi
  in the dump at t = 0 equals T^f A (pair) and Re(T^f) A + i Im(T^f) B (independent) to 1e-9
  of the largest coefficient (the slice is linear in the draws; rounding of the synthesis),
  and at t = 0.98 to 1e-3 (second-order terms of the run). A wrong key of the second draw gives
  order one: this is the test that code and twin agree. Power per shell, mean over the modes
  of a shell and eight seeds of |c|^2/|T^f|^2: 1 within 3/sqrt(8 M_s) in both ensembles
  (M_s modes in the shell); box variances <dphi^2>, <dPi^2> and <dphi dPi> of the two
  ensembles agree within three standard errors of the seed mean and with 2 sum |T^f|^2 etc.
- T3 THE POINT. J_a = <Pi d_a phi>_V of every dump (t = 0.98, 1.96): pair equals
  sum 2 q_a w |A|^2 and independent equals sum 2 q_a w Re(A conj B) with the seed's draws, each
  to 1e-3 of the pair ensemble's scatter sd_1 = sqrt(4 sum q_a^2 w^2) (the remainder is higher
  order). Over eight seeds, x component: pair mean = 2 sum q_x w within 3 sd_1/sqrt 8 (which is
  many sd_1 from zero: section 7a gives 5.5 sd_1 at t = 0.98 and 24 at 1.96 on SR), independent
  mean within 3 sd_2/sqrt 8 of ZERO with sd_2 = sd_1/sqrt 2; sample scatter of the eight seeds
  within [0.5, 1.6] of sd_1 and of sd_2 (chi-square, 7 degrees of freedom, 95 per cent).
  Refuted if the independent mean is more than 3 sd_2/sqrt 8 from zero, or if a single
  independent run sits at the pair value.
- T4 momentum constraint (record `.sf.con.hst` with `con_signed = true`, which adds columns
  and changes no field). Box mean: <M_a> = 8 pi J_a (1 + O(eps1)) at second order (M_a = D_j
  A^j_a - (2/3) D_a K - 8 pi S_a, S_a = -Pi d_a phi; the divergence terms have no box mean at
  linear order). So <M_x> of a pair run is nonzero in every seed with the sign of 2 sum q_x w,
  and of an independent run scatters about zero; in both, <M_x>/(8 pi J_x) - 1 is small
  against one (I expect below 0.1: eps1 is 1e-3 to 1e-1 on these decks; if it is of order one
  the judgement of section 7a item 4 on the geometric terms is wrong). Local norm (<|M|/[M]>,
  column 7, and rms|M|, column 15): the same in the two ensembles within the seed scatter
  (20 per cent), because it is made of the fluctuating second-order residual, not of its mean.
- T5 control `noise_draws = equal`, one seed per deck: J_x returns to the pair run's value (to
  1e-10 relative; possibly to the byte). If the control gave the independent value the test T3
  would not test the second draw.
- T6 restart: an independent run cut at t = 0.5 and continued with `-r` writes the dumps and
  histories of the uninterrupted run byte for byte (the draws are functions of the seed).
- T7 MeshBlocks: an independent run on 2^3 MeshBlocks of 16 cells has the fields of the run
  on one MeshBlock to rounding (1e-12 relative; the synthesis sums in the same order).
- T8 cost: wall time per cycle of independent within 2 per cent of pair (two more array reads
  per mode and term in the synthesis; the draw is made once).
- T9 ensemble-mean reference (`sf_tt2_mean` with the parts ":re", ":im"), 16 cells, noise_nmax2
  = 9, t = 1.2 as in section 7a item 1: spread of the mean even transverse-traceless power
  within a lattice orbit 6e-3 to 1e-2 with one draw (the predecessor's numbers), below 1e-10
  with two (entry 2.8). A spread above 1e-6 with two draws refutes the isotropy argument.

## Entry 5 (13:12 PST): two failures on the way, both found by the tests written to fail

1. T1 FAILED at the first build (runs core-20261202-205349-6e49824, core-20261202-205353-f079397
   against the union's bytes of core-20261202-205226-483a350): with the option absent the dumps
   and histories of SR32, US32 and UT32 differed from the union's from the first kick (US and
   UT from the slice). Cause, tested by the next build: I had put the two-draw arithmetic as a
   second branch INSIDE the kernels of the three syntheses (and two stores into the
   polarisation loop); the compiler then contracts the products of the default branch
   differently, and the default was no longer the union's bytes. Repair: the three default
   syntheses are restored to the union's text, each with one line at its top that leaves for
   the two-draw form in `scalar_field_draws.cpp` (which holds its own copies of the sums; the
   polarisation tensors are formed there again). T1 (a), (b) then HELD: option absent and
   `noise_draws = pair` against the union build, SR32 8 of 8, US32 8 of 8, UT32 12 of 12 files
   identical (runs core-20261202-205600-822f620; comparisons registered after it).
2. T2 and T3 FAILED on the first eight-seed set (runs core-20261202-205648-1e10d29, reading
   core-20261202-210933-2735b70): the coefficients of the independent runs differed from the
   twin by order one (0.6 and 1.1 of the largest) and J_x had the one-draw mean (-23.5 against
   -23.1 one-draw scatters at t = 1.96, where zero was predicted). A fit of the measured
   coefficients of one slice to the four products {Re T A, i Im T B, Re T B, i Im T A} gave
   exactly (0, 1, 1, 0): the run's field was T B, the one-draw form with the second draw. Cause:
   `Kokkos::realloc` of a view whose extents do not change keeps the allocation, and the
   second-draw arrays were at that point views of the first: both names pointed at one array,
   and the second draw overwrote the first. Repair: the second-draw arrays are new views.
   This is the failure the twin comparison was there for; the derivation stands or falls with
   the rerun. The independent members of that set, and the control, MeshBlock and tensor runs
   started with that build (core-20261202-210921-cece19c, -210925-64bd3b9, -210929-11f635b),
   are closed as failed and are not read. The one-draw members of the set are valid (the
   default path): they agree with the twin to 4e-9 (slice) and 4e-7 to 4e-6 (t = 0.98, 1.96).

## Entry 6 (13:25 PST): outcomes with the repaired build (T1, T2, T3, T4, T9)

Runs: eight seeds 20261202 to 20261209 on SR32 and US32 to t = 2, one draw (option absent;
core-20261202-205648-1e10d29, its members `absent`) and two draws (core-20261202-211139-b5c14a8);
reading core-20261202-211943-2cbd81b (figures fig_momentum, fig_first_order, fig_constraint
looked at). sd_1 is the one-draw scatter sqrt(4 sum q_x^2 w^2) of the dump.

- T2 HELD, with one clause failed as written by the same amount in both ensembles. The
  coefficients of delta phi of every mode against the twin (T^f A, or Re(T^f) A + i Im(T^f) B
  with B from degree of freedom 256): slice 4.0e-9 (one draw) and 4.5e-9 (two) of the
  largest coefficient on SR, 1.6e-10 and 1.3e-10 on US; I had written 1e-9. At t = 0.98:
  4.4e-7 and 4.5e-7 (SR), 3.4e-7 and 3.3e-7 (US); at t = 1.96: 3.3e-7 and 3.5e-7, 3.5e-6 and
  3.5e-6. delta Pi: 6e-12 to 2e-11 on the slice, 1e-6 to 2e-5 later, the same in both. Code
  and twin agree on the second draw; the failed first set (entry 5) shows the test can fail.
  Power per shell (seed mean over modes, 65 shells): scatters about 1 in both ensembles
  inside the bars of 1/sqrt(8 M_s); box moments over the linear expectation at t = 0.98,
  SR: var phi 0.89 +- 0.06 and 0.97 +- 0.09, var Pi 0.95 +- 0.03 and 1.02 +- 0.05, cov 0.94
  +- 0.04 and 1.02 +- 0.08 (one draw, two draws); US 0.88 +- 0.07 and 0.98 +- 0.10, 0.94 +-
  0.03 and 0.99 +- 0.05, 0.92 +- 0.04 and 0.97 +- 0.04. The same within the sampling of
  eight seeds (the moments are dominated by the three modes of the first shell).
- T3 THE POINT, HELD in the mean, one clause on the scatter failed as written.
  Every run equals the sum with its own draws: largest |J - sum|/sd_1 over 96 dumps 3.6e-9
  (slices), 2.3e-6 and 2.8e-6 (t = 0.98), 2.1e-6 and 1.0e-5 (t = 1.96, US 1.7e-5 with one
  draw); predicted below 1e-3.
  Seed mean of J_x/sd_1 (formula in brackets):
    SR t = 0.98: one draw -4.91 (-5.53 +- 0.35), two draws -0.26 (0 +- 0.25);
    SR t = 1.96: one draw -23.14 (-23.77 +- 0.35), two draws +0.06 (0 +- 0.25);
    US t = 0.98: -4.87 (-5.48 +- 0.35) and -0.26; US t = 1.96: -22.32 (-22.95 +- 0.35) and
    +0.03. Slices: -0.53 (-1.02 +- 0.35) and -0.03.
  In units of the local size sqrt(<dPi^2><|D dphi|^2>/3) (linear): one draw -0.119 and -0.132
  (SR), -0.078 and -0.122 (US) at t = 0.98 and 1.96, formula -0.134, -0.136, -0.088, -0.126;
  two draws -0.006, +0.0004, -0.004, +0.0002. (The knowledge base's 0.49 and 0.60 are for a
  sharp crossing of all modes at sigma = 1 on 16 cells; here the window is smooth and most of
  the 1067 modes are far inside it or far outside at a given time, which lowers the ratio.)
  Scatter of the eight seeds over sd_1: one draw 0.57 and 1.05 (formula 1), two draws 1.19
  and 0.63 (formula 0.707). The clause "within [0.5, 1.6] of the formula" FAILED for two
  draws at t = 0.98 (1.19/0.707 = 1.69; the same on US, same draws). Placed in the
  distribution of the formula itself (20000 Monte Carlo sets of eight, with the weights of
  that dump): one-sided probability 0.007; the other five rows 0.07 to 0.43. Two of the eight
  seeds are far out at that time (+1.9 and -2.3 sd_1) and sit on their own sums to 2e-6, so
  the runs are right and the sample is unusual or the draws are not fair. The draws were
  tested for that (run core-20261202-212350-1ad02f5, 200000 seeds for each of four modes and
  four degrees of freedom, figure looked at): <|A|^2>, <|B|^2> = 1 within 0.006, <A conj B>
  and <A B> within 0.0034 of zero (standard error 0.0022), variance of Re(A conj B) 0.495 to
  0.504 (0.5 +- 0.0025), P(|Re(A conj B)| > 2) 0.0178 to 0.0188 (0.01832 +- 0.0003). Sixteen
  more seeds at t = 0.98 are running to see the scatter of twenty-four.
- T4 HELD. <M_x> of the record over 8 pi J_x of the same dump: one draw 1.0022 to 1.0039 (SR,
  0.98), 1.0044 to 1.0045 (SR, 1.96), 1.0045 to 1.0067 and 1.0088 to 1.0092 (US); two draws
  0.9965 to 1.0152, 0.983 to 1.010, 0.9987 to 1.0225, 0.936 to 1.019 (wider only because J_x
  itself is near zero there: the difference <M_x> - 8 pi J_x has the same size in both). So
  the box mean of the momentum constraint IS 8 pi times the net field momentum to better
  than one per cent where the momentum is not small: -23 one-draw scatters in every one-draw
  run at t = 1.96, +0.06 +- 0.25 in the mean of the two-draw runs. The judgement of section
  7a item 4 (geometric terms of relative order eps1) held where it could have failed.
  Local norm <|M|/[M]>: 5.28e-6 and 5.47e-6 (SR, 0.98), 7.075e-5 and 7.062e-5 (SR, 1.96),
  5.37e-6 and 5.47e-6, 6.84e-5 and 6.80e-5 (US); rms|M| the same to 1 to 6 per cent. The
  local residual does not see the ensemble; its box mean does.
- T9 HELD (run core-20261202-205712-484c641, figure looked at; the mean reference does not
  use the executable): spread of the mean even TT power within a lattice orbit 5.9e-3 to
  1.04e-2 with one draw (the predecessor's 0.6 to 1.0 per cent), 0 to 6.8e-16 with two.
  Shell means, two draws over one draw: 0.9968 (first shell), 0.9991 to 1.0005 (the others).
- T8 cost: wall time per run of the two sets 103.4 s (one draw) and 99 to 104 s (two draws)
  for 41 cycles of 32^3 on one core, set by the load of the machine; no difference resolved.

## Entry 7 (13:42 PST): outcomes of T3 with twenty-four seeds, T5 to T8, the other sectors

- T3, scatter, with sixteen more seeds (SR32 independent to t = 1, run core-20261202-212415-3b6b9fd;
  reading of the twenty-four core-20261202-213349-7bad0e4): J_x over the one-draw scatter at t =
  0.98: mean -0.13 (0 +- 0.14), scatter 0.82 against 0.707 (one-sided probability 0.13 in the
  distribution of the formula); on the slice -0.008 and 0.69. Every one of the twenty-four on
  its own sum to 1.8e-6. The eight first seeds were an unusual sample at that time (the sixteen
  new ones alone scatter by 0.61); the clause failed as written with eight and holds with
  twenty-four. Nothing in the code is implicated: the per-seed identity is exact.
- T5 control HELD, more strongly than predicted: `noise_draws = equal` gives the one-draw
  run to the byte where I compared bytes (UT32, both sectors: 5 of 5 dumps identical; run
  core-20261202-211856-c3c6ba7) and a largest relative difference of 0 of every dumped field on
  the kick-option deck and the two-field deck (run core-20261202-212411-b517f05, reading
  core-20261202-213133-2e85ffe). So the two-draw code path with B := A is the one-draw field:
  what T3 measures is the second draw and nothing else. (SR32 and US32 with `equal` ran too,
  core-20261202-211849-a03fdf4; the reader compares them against a one-draw run only when it
  is given the directory of one, and I gave it the two-draw set: not read.)
- T6 restart: my first form of the test was wrong (it cut the run with tlim = 0.5, which
  shortens the last step; run core-20261202-212411-b517f05 case R: six files differ, not a
  finding). Second form, continued with `-r` from the uninterrupted run's own restart file of
  t = 0.5 (run core-20261202-213217-3b77aaa, reading core-20261202-213338-4ea7d44): the four dump
  and mode files the continued run writes are identical to those of the uninterrupted run,
  and its two history records are lines of the other's, for independent and for one draw.
  HELD.
- T7 MeshBlocks HELD: 2^3 MeshBlocks of 16 cells against one MeshBlock, SR32 independent to
  t = 1 (core-20261202-211852-209ffab against the member of core-20261202-211139-b5c14a8):
  largest relative difference of the dumped fields 0 in each of the five dumps.
- T8: 99 to 104 s per run in both ensembles; the difference is below the load noise.
- Tensor sector (UT32 to t = 1, core-20261202-211856-c3c6ba7): the coefficients of gt_ij of
  the slice against `sf_tt2.Reference(draws="independent")` (second draws 257, 258): 2.0e-7 of
  the largest (one draw 2.2e-7: the remainder is the second-order normalisation of gt);
  mesh <gtTF gtTF> and <At At> over the linear sums of the realisation (columns 3/5 and 4/6
  of `.sf.tens.hst`, which now use both draws): 1.000000 at t = 0, 1.0026 and 1.0047 at t = 1
  (one draw 1.0029, 1.0039).
- Kick option (inflection deck with both sectors to t = 1.26, core-20261202-212411-b517f05):
  <|M|/[M]> 1.057e-5 without the option and 1.938e-6 with `true` and with `time` under two
  draws; 1.082e-5 and 2.152e-6 under one. The option does its work in both. It does not
  touch the box mean: <M_x> = -2.038e-12 with and without it under one draw, +1.975e-13 under
  two (the statement of section 7a item 4, that no second-order completion of the kicks can
  balance a homogeneous momentum, in a run where it could have failed).
- Several fields (`mf_double_quadratic` to t = 1, same run): constraints of the two-draw slice
  at the level of the one-draw slice (<|H|/[H]> 6.6e-12 against 6.2e-12, <|M|/[M]> 8.8e-6
  against 8.1e-6); <M_x> at t = 1: -2.6e-14 against -8.9e-13. No twin compares its
  coefficients (not done).
- Not tested and therefore stopped: `noise_mode_eq = mesh` / `noise_level = 2`.

## Entry 8 (13:44 PST): the card check, prediction before the entry is queued

List `tracks/core/analysis/noise_draws/card.list` (four cases at 32^3 to t = 1, seed 20261202,
decks of the published directory): C_SRa (slow roll, option absent: the baseline of the rule),
C_SRi, C_USi (two draws), C_UTi (both sectors, two draws). Processor twins P_*, and Pu_*, Pd_*
with the step changed by 1e-12 either way (`nd_card_runs.py`); judged by `nd_card.py`.
- K1: coefficients of delta phi of the card's slice against the twin with the draws of the
  ensemble: at most 1e-8 of the largest in all four (processors: 4e-9 on SR, 1e-10 on US).
  An order-one value in an independent case refutes: it is what the failure of entry 5 looks
  like, and the card build has its own memory space for the second-draw arrays.
- K2: for J_x of each of the five dumps (over its one-draw scatter) and every column of the
  last records of `.sf.hst` and `.sf.con.hst`: |card - P| at most ten times the largest of
  |Pu - P|, |Pd - P| and 1e-13 |P|. I expect the largest ratios in the columns that are at
  rounding level (<|H|/[H]>, rms|M_bssn - M_adm|), and J_x equal to 1e-9.
- The baseline C_SRa must pass by the same rule; if it does not, the factor ten is too
  tight for a card against a processor (two rounding realisations of one processor do not
  span the difference of fused arithmetic and of the order of the reductions), and the
  independent cases are then judged against the baseline's worst ratio, stated as such.
- Refuted (for the option) only by: K1 of order one, or a card J_x of an independent case at
  the one-draw value of that seed.

## Entry 9 (13:51 PST): final build, publication, card entry; where the session stops

- Final source: commit b5c14a8cc (the last change of `athenak/src`); both published
  executables are built from it (`scratch/core/exe/core_noise-draws/`: athena_cpu sha256
  ce4ca72f..., athena_gpu 4fb54199..., COMMIT, SHA256SUMS, READY, examples/, card.list).
- T1 (c) HELD: 75 of 75 items of `regress_v04.py` identical to release core-v0.12 with the
  final processor build (run core-20261202-213914-6f3f4cc; figure core-20261202-214922-47da6c3
  looked at: twelve bars of one colour).
- T1 (a), (b) on the published athena_cpu HELD: option absent and `pair`, SR32, US32, UT32:
  8, 8, 12 files identical to the union build's (run core-20261202-214739-33af1ad, comparisons
  core-20261202-214904-ee33bb5 and core-20261202-214907-78ca5e3).
- T5 on SR32 and US32 to t = 2 read after all (core-20261202-214916-a6aa0d7): `equal` writes 9
  of 9 dumps of the one-draw run to the byte. The one-draw momentum returns exactly.
- Card check: entry q0171 (`core-nd-card`, priority 2, 0.25 card-hours) is in the shared
  queue behind ten others; NOT run, not judged. Processor twins and rounding realisations:
  core-20261202-214547-30ca8ce (twelve runs). The judging script was run with the realisation
  Pu in the place of the card (core-20261202-214932-a3cd093): it runs; the spread of J_x
  between two processor realisations is 1e-9 of its scatter, so the rule of entry 8 asks the
  card for 1e-8. If that proves too tight the baseline case says so (entry 8).
- Figures looked at in this entry's runs: fig_extra (bars of the kick option, differences at
  zero), fig_draw_stats (the density of Re(A conj B) on exp(-2|x|) over four decades).
- Disk: reading core-20261202-214957-efc1765; `tracks/core/DISK.md`, section batch 69.
- Not done (also in `interfaces/noise_draws.md` section 7): `noise_level = 2` (stopped);
  several fields against a twin; `sf_tt2_mean` with two draws against seed means of runs;
  the threaded and MPI builds; the card run itself. The second-agent check of this option has
  not been made: Track E's pairs (decision 0079 item 2(d)) are the independent reading.
- Lines of shared source touched (for the merge with neighbouring branches): `scalar_field.hpp`
  one block of members before "several fields"; `scalar_field_noise.cpp` one line after
  `MultiNoiseTables()` in `NoiseInit`, one line after the two `deep_copy` of
  `NoiseDrawAlpha`, five lines after the `MultiSynthesize` return at the top of
  `NoiseSynthesize`; `scalar_field_multi.cpp` four lines at the top of `MultiSynthesize`;
  `scalar_field_noise_tensor.cpp` one line after the polarisation table of
  `NoiseTensorSetup`, four at the top of `NoiseTensorSynthesize`, two before the file name
  in `NoiseTensorHistory`; `utils/rng_mesh.hpp` one constant and one function before
  `StochasticModeStream`; `CMakeLists.txt` one line. Everything else is the new file.

## Entry 10 (13:53 PST): the per-realisation reference with two draws against the runs

Not predicted separately (it is the reference form of T2): `sf_tt2.Reference(draws =
"independent", second_order = False)` stepped to the dump cycles against the two-draw runs of
seed 20261202 (run core-20261202-215228-320a4fb, figure looked at). delta phi: 1.7e-9 (SR) and
5.2e-11 (US) of the largest coefficient on the slice, 2.9e-7 and 3.0e-7 at t = 0.98, 2.0e-7
and 3.5e-6 at t = 1.96; delta Pi 1.8e-12 and 6.2e-12, then 1.3e-6, 1.6e-6, 5.7e-7, 2.0e-5. The
level of the one-draw reference (entry 6), so the three scalar lines that now go through
`_amp` (slice and kick) are right; the tensor lines through `_tamp` were tested on the slice
only (entry 7: 2.0e-7), not with the kicks. The second-order part of the reference (the TT
field of one realisation) was not run with two draws.
Both branches are pushed; posts to E-stoch-inf and orch are in `tracks/core/outbox/`.

## Entry 11 (2026-12-02 19:15 PST, release session of batch 72): the card check q0171 judged as written

q0171 (job 6128, COMPLETED; four labels rc=0) closed as run core-20261203-021930-6b7d3f8; judged
with `nd_card.py` as the handoff names it (run core-20261203-030520-16a6d6c, exit 1 = verdict
FAIL; `fig_card.png` looked at: every quantity of the four labels lies below the line at ten but
two points at quantity 41, the con record's column 16, SRi at 24 and USi at 10.3).

- K1 HELD in all four: the card's slice against the twin 1.1e-9 (SRa), 1.7e-9 (SRi), 5.2e-11
  (USi, UTi), bound 1e-8, the same numbers as on processors.
- **K2 FAILED as written** for SRi (worst ratio 24.04, con column 16: card 1.5334e-15, processor
  1.6211e-15, realisations 1.6175e-15 and 1.6226e-15) and USi (10.27, the same column: 1.5524e-15
  against 1.6286e-15); HELD for SRa (6.39) and UTi (6.37). The baseline SRa passes the rule, so
  the fallback of entry 8 (judge against the baseline's worst ratio) does not apply.
- J_x of the last dump: card equals processor to 1e-9 in all four (SRi +0.532517185, USi
  +0.523113123, UTi +0.523113673): the option's refutation of entry 8 (J_x at the one-draw value)
  is not met; neither is K1 of order one.

My expectation (the largest ratios in columns at rounding level) held in where they fall: column
16 of the con record is at 1.5e-15. The clause fails as written: under decision 0063 item 2 the
branch is HELD FOR RULING, and it stands in any case on the branches whose own checks failed
(q0156, q0163, q0167, q0168).
