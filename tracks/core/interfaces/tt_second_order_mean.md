# The ensemble mean of the second-order transverse-traceless power of a stochastic-inflation run

Source item tt2-ensemble of core (batch 67, 2026-12-02; decisions 0077 item 1(iii), 0076
item 4; specification: Track E, `future/plan/sigw/SPEC.md` section 4). Branch
`core/tt2-ensemble`. Module: `python/nrpic/sf_tt2_mean.py` (its own file; `sf_tt2.py`, the
per-realisation reference it is built on, is unchanged); scripts and figures:
`tracks/core/analysis/tt2_ensemble/`; derivation, predictions and outcomes, the failed
ones included: `tracks/core/JOURNAL-tt2-ensemble.md`. No source of `athenak/` was
changed: every run of AthenaK is the release `core-v0.12`
(`/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`, processors). TSO =
`tt_second_order.md` (the predecessor's text: equations (2.8), (2.9), (5.1), section 3).
Labels: [VERIFIED] measured in the run named or read at the locator; [JUDGEMENT]; [TO
VERIFY]. TT = transverse-traceless. Every number carries the id of a registered run.

## 0. Answers in one screen

(a) The mean over realisations of the TT power per wave vector and per shell of the
second-order part of the metric is a sum over pairs of modes of the kicked (or
initialised) set, one deterministic response per pair, (E.3) to (E.5). Only the connected
Wick pairings contribute: the disconnected one lives at q = 0. It is the expectation of a
RUN on that mesh (stencil symbols, scheme and step of the code): with the draws of a
seed the same pair responses reproduce the per-realisation reference `sf_tt2.Reference`
wave vector by wave vector to 2e-15 (section 5, M2).

(b) Eight seeds of sign pairs at 32 cells on the slow-roll and the inflection deck: the
seed mean of the measured even-part power lies within 3 standard errors of the mean
reference on 14 of 14 shells |n|^2 <= 16 at t = 0.98, 1.96, 2.95 on both decks (largest
|z| 1.9); a reference with one Wick pairing dropped passes on 1, 0, 0 shells, one with
the disconnected pairing kept on 8, 3, 2 (section 5, R2).

(c) The variance of one realisation's shell power is NOT that of a Gaussian field: the
connected eight-point part is 51 to 82 per cent of it in the unit test and the seed
variance is 2.6 to 5.9 times the Gaussian estimate in the runs; the exact formula (E.6),
(E.7) agrees with 4000 random draws to 6 per cent and with the eight seeds to 20 per cent
(shell mean). One pair of runs fixes a shell's power to 20 per cent (48 wave vectors) to
71 per cent (shell 1) only.

(d) Gauges: the code's P[g2]; the physical metric in the code's gauge; the Poisson gauge
(form (G.1)); the FLAT gauge, new here, X(flat) = X(Poisson) - TT[d_i Psi d_j Psi]/(aH)^2 +
TT[(Psi/H)(2H h + h')], Psi the Poisson curvature potential, (F.1); each as one more
bilinear term per pair. The part from the field's gradient stress alone is a separate
output, for the field of the code's gauge ("matter") and of the flat gauge ("dec", the
decoupling limit of arXiv:2604.03628). In the kick decks at t = 2.95 the Poisson, flat
and "dec" powers are within 15 per cent of the code's and of each other; the band between
the lattice forms of a gauge map is at most 1e-4 of the power (section 6).

(e) The metric terms over the gradient-stress term scale as eps1: two backgrounds with
eps1 in the ratio 4.07 to 4.20 give 3.88 to 4.21 on every shell in both gauges (R4).

(f) On a deck whose slice holds every mode in its vacuum state with the kicks off (the
form F6) the shell-1 power grows by a factor 27.5 when the window wave number is doubled
(R5; 28.8 for the wave vector (1,0,0) alone). My prediction from the emission integral,
9.7, FAILED. The cause, named after a test it could have failed: a run is one CLASSICAL
realisation, and for a pair k1 + k2 = q with q small the kernel is T_k1 conj(T_-k2), the
difference frequency, which the Green's function does not average away; the same sum
with that kernel gives 27.7 (29.1 for (1,0,0); section 7).
This is what a classical lattice of vacuum fluctuations computes, ours and any other;
it is not the vacuum expectation value of the quantum calculation.

(g) Found on the way, and verified against single runs: the ensemble the code draws is
not isotropic. One complex draw per pair +-k with a complex mode function is a wave
travelling into the hemisphere of the mode set (n_x > 0, ...). The mean power of a wave
vector therefore depends on its direction (within an orbit of the lattice symmetries
0.5 to 1.4 per cent in the kick decks from t = 2, up to 6 per cent at t = 1; 11 per cent
between the axes of shell 1 in the F6 form), and EVERY RUN carries a net field momentum:
the box mean of Pi D_x phi of a single dump equals the travelling-wave sum of the
transfer functions with the seed's |a_k|^2 to 6e-7 in the kick decks and is 24 to 27
standard deviations from zero in the ensemble (section 7a). The box mean of the
momentum constraint at second order holds no second-order field (its linear operator
is a divergence): nothing but quadratic geometric terms of relative order eps1 can
balance a homogeneous momentum density on a torus.

(h) Not delivered: the ensemble mean of the stencil leak of the second-order conformal
factor (it needs the second-order scalar sector; the column holds the exact symbol
factor and the leak from a supplied u2, measured at most 1.4e-5 of X); see section 9.

## 1. What it computes, and what it refuses

Setting of TSO section 1: alpha = 1, beta^i = 0, no damping, no dissipation, chi = psi^-4,
uniform periodic cubic mesh, `<scalar_field> noise = mukhanov_sasaki`. Assumed about the
noise, and a deck outside it is refused with a message:

- `noise_level = 0`: the kick coefficients and the window are functions of the lockstep
  background alone, so the first order is linear in the draws with deterministic
  coefficients. At level 1 the coefficients are box means of the run, at level 2 local
  fields: the first order is then not linear in the draws and (E.4) is not the
  expectation. `noise_mode_eq = shells`, `noise_background_eq = constraint`, one field.
- Scalar sector alone (one complex Gaussian draw per wave vector of the hemisphere), or
  both sectors (`noise_tensor = true`, `noise_tensor_mode_eq = shells`: three draws, R, +,
  x), or the tensor sector alone (`noise_mode_scale = 0`).
- The three scalar kicks all on (the decks of `problems/scalar`), or all off with the
  slice holding the modes (`noise_kick_pi = noise_kick_k = noise_kick_a = false`: the form
  Track E calls F6; example deck `problems/scalar/f6_scalar.athinput`). A mix is refused.
  `noise_kick_tensor` true or false.
- `noise_nmax2 <= (N/2 - 1)^2`; wave vectors q != 0 mod N.

The draws: a^mu_k = (z1 + i z2)/sqrt 2 per k of the hemisphere and degree of freedom mu
(`mode_alpha`), a^mu_(-k) = conj(a^mu_k); <a conj(a)> = 1, <a a> = 0, <|a|^4> = 2.

## 2. Formulae

K = the kick set and its mirror, I = K x D the labels i = (k, mu), i-bar = (-k, mu).

    F_k(t) = sum_mu a^mu_k T^mu_k(t),  T^mu_(-k) = conj(T^mu_k)                                     (E.2)

T: the linear system of TSO section 3 for a unit draw (`Transfer`), with the scheme and
step of the code.

    X^s_q = sum over unordered pairs p = {i1, i2}, k1 + k2 = q mod N, of a_i1 a_i2 Z^s_p
    d_t Z_p = -2 W_p,  d_t W_p = K_b W_p + (chi_b/2) q2s(q) Z_p + c_p sigma_p eps^s_ij(q) B_ij(T_i1, T_i2)/2     (E.3)

B the symmetric bilinear form of TSO (2.8) (`sf_tt2.quadratic_source` on complex
amplitudes, by B(T1, T2) = [Q(T1 + T2) - Q(T1 - T2)]/4); c_p = 2 (1 for i1 = i2); sigma_p =
(-1)^(e_x + e_y + e_z) for an aliased pair k1 + k2 = q + N e (cell-centred mesh); Z = W = 0
at t = 0. X^s_q is the coefficient of exp(i q.(x - x0)); the transform of a mesh field
over N^3, as `sf_tt2.Projector.coefficients` gives it, is `phase_q` times it.

    <X^s_q conj(X^s'_q)> = sum_p w_p Z^s_p conj(Z^s'_p) =: m^ss'_q,   w_p = 1 (2 for i1 = i2)          (E.4)
    <Delta_tt>(n2) = k^3 L^3/(2 pi^2) (1/count) sum over |q|^2 = n2 of 2 (m^++_q + m^xx_q)             (E.5)

(the disconnected pairing <a_i1 a_i2><conj conj> needs k1 + k2 = 0 exactly: q = 0 only).
(E.5) is the expectation of `sf_tt2.Projector.shell_power` of the even part of a sign
pair, to fourth order in the amplitudes.

Variance of one realisation (X a quadratic form in Gaussian variables; A = Zm C, Ab = Zb
C with Zm_ij = Z_p/2 (Z_p on the diagonal), C_ij = delta_i,j-bar, Zb_ij = conj(Zm_i-bar,j-bar)):

    Cov(|X|^2, |X'|^2) = delta_q,q' |m^ss'_q|^2 + 16 [tr(A Ab A' Ab') + tr(A Ab Ab' A') + tr(A A' Ab Ab')]   (E.6)
    Var D = (4/n_h^2) sum_q,q' sum_s,s' Cov(|X^s_q|^2, |X^s'_q'|^2)   over the hemisphere of the shell        (E.7)

D the shell estimator of one sign pair; the mean of n_s seeds has the standard error
sqrt(Var D/n_s). The first term alone is the Gaussian estimate (`shell_power` returns
its square root); `shell_variance` returns both.

Gauge maps. Under a first-order generator xi = (T, d^i L), with d1g the first-order
metric (d1g_ij = a^2 (-2 psi delta + 2 d_i d_j E + h), d1g_0i = a^2 d_i b):

    X(new) - X(old) = (1/(2 a^2)) TT[ Lie_xi (d1g(old) + d1g(new)) ]_ij                                (E.8)
    (Lie_xi d1g)_ij/a^2 = T (2 H c_ij + c_ij') + d_k L d_k c_ij + c_kj d_k d_i L + c_ik d_k d_j L + d_i T d_j b + d_j T d_i b
    psi -> psi - H T,  E -> E + L,  b -> b - T/a^2 + L'

Poisson from the code's gauge: L = -E, T = -a^2 E': TSO (5.1) = (G.1). Flat (psi = E = 0):
L = -E, T = psi/H; from the Poisson gauge it is the time shift Psi/H, Psi = psi + H a^2 E':

    X(flat) = X(Poisson) - TT[d_i Psi d_j Psi]/(a H)^2 + TT[(Psi/H)(2 H h_ij + h_ij')]                   (F.1)

On the mesh each gauge term is the cell-by-cell product of fields differentiated with
the symbol of the first difference, projected with the stencil projector. DEFINITIONS:
Poisson = form (G.1) (as TSO section 5); flat = (G.1) plus (F.1) as written ("F1"). The
second forms, "91" and "F2" (+TT[Psi D_i D_j Psi]/(aH)^2), are equal to them with
continuum symbols and are returned beside them: their difference is the lattice
uncertainty of a Poisson- or flat-gauge number. Per pair the map adds c_p sigma_p eps^s_ij
G_ij(T_i1, T_i2)/2 to Z_p at the output time.

Parts: "matter", the response to -8 pi chi_b D_i f D_j f alone (f the field of the code's
gauge); "dec", the same with Q = f + (Pi_b/H) psi, the field perturbation of the flat
gauge: h'' + 3 H h' - lap h/a^2 = 16 pi a^-2 TT[d_i Q d_j Q], the equation of the published
decoupling-limit calculation, with Q from the full linear system; "rest" = code -
matter; "flat_metric" = flat - dec.

Leak of u2 (last term of TSO (2.9)): d_t W += -(chi_b/2) lam^s_q u2_q, lam^s_q = (1/2)
sum_a eps^s_aa(q)(q2_a - q_a^2). `leak_factor`: rms over the shell of |lam_q|/q2s(q).
`leak_response`: the response to a u2 the caller supplies.

## 3. The module

`python/nrpic/sf_tt2_mean.py`:

| Name | What |
|---|---|
| `from_deck(path, overrides, mode_file, tensor_mode_file, n2max, n2min, which, qvec, mult, rest, rest_n2max)` | a `MeanReference` of a deck for the shells n2min <= abs(q)^2 <= n2max; `which = "hemisphere"` (the shell mean; needed for the exact variance) or `"orbit"` (one wave vector per orbit of the 48 lattice symmetries with its multiplicity: an APPROXIMATION of the shell mean, section 7a) |
| `model_from_deck`, `Transfer`, `transfers_of` | the deck's model with the refusals of section 1; the first-order system for a unit draw |
| `MeanReference.run(times or cycles)` | snapshots: `Z[variant]` (pairs, 2 polarisations) for the variants `code, syn, poisson, poisson91, flat, flat2, matter, rest, dec, flat_metric`, with time, cycle, a, H, eps1 |
| `.moments(Z)`, `.shell_power(Z, control)` | m^ss'_q; per shell (n2, count, mean Delta_tt, Gaussian standard deviation); `control = "half"` or `"coherent"`: the two wrong contractions |
| `.shell_variance(Z)` | exact variance per shell: Gaussian part and connected part |
| `.draws(seed)`, `.random_draws(rng, n)`, `.realise(Z, a)`, `.shell_estimate(x)` | the draws of the code for a seed; random draws; X^s_q of given draws from the same pair responses; the shell estimator |
| `.leak_factor()`, `.leak_response(times, u2)`, `background_history` | the leak column |
| `MeanReference.from_tables(npz, ...)` | moments, variances, realisations of stored pair responses, without transfers |
| `gauge_forms`, `mode_amplitudes`, `shell_vectors`, `pair_count` | the bilinear gauge terms; amplitudes per mode; wave-vector sets; pair counts |
| `rest_n2max` | the geometric terms of (2.8) only on pairs with both abs(k)^2 below it (section 8) |

## 4. A tested example

From the worktree root (each line as a registered run, `harness/bin/nrpic-run submit --kind
scouting --gate G2 --purpose ... --cores 1 -- <command>`, the output directory as
`'$NRPIC_RUN_DIR'`); A = `tracks/core/analysis/tt2_ensemble`:

    python3 A/t_mean_unit.py OUT                                   # 56 checks, 45 s
    python3 A/ens_runs.py OUT1 --cores 6 --tlim 2.96 --seeds 20261203,20261204 SR32   # members
    python3 A/ens_mean.py OUT2 --member OUT1/s20261203 --name SR32P       # the mean reference, 5 min
    python3 A/ens_read.py OUT3 --mean OUT2 --tag sr32p --deck SR32 --members OUT1/s20261203,OUT1/s20261204

In Python, the mean power per shell of a deck in every gauge, 40 s (one wave vector per
orbit: the shell mean within 1 per cent at this time, section 7a; no exact variance).
`A/example.py` is this call at t = 0.98 with a table (run core-20261202-185813-9aa4a27:
shell 1 code 2.5430e-26, Poisson 2.5200e-26, flat 2.4853e-26, dec 2.2977e-26):

    from nrpic import sf_tt2_mean as tm
    mr = tm.from_deck("problems/scalar/sr_stochastic.athinput",
                      ["scalar_field/noise_mode_file=problems/scalar/sr_stochastic_modes.txt"],
                      n2max=16, which="orbit")
    snap = mr.run(times=[2.945])[0]
    n2, count, mean, sd_gauss = mr.shell_power(snap["Z"]["flat"])

The run core-20261202-184537-fa6c1a3 (R4) is this call on two backgrounds.

## 5. What is tested, by run

Unit tests `t_mean_unit.py`, run core-20261202-183430-99120bb (48 checks), repeated on
the final module with the refusals M5, core-20261202-192234-f5157f9 (56 checks; figure
`fig/fig_tt2mean_unit.png`); runs of AthenaK: members core-20261202-181603-e396f23 (26
members, new seeds) with the predecessor's core-20261202-125400-767e4c2 and
core-20261202-133553-c6c7361; F6 pair core-20261202-184025-dd3007a and its tenth
core-20261202-185330-0c06855.

| Test | Prediction (journal entry) | Outcome | Verdict |
|---|---|---|---|
| R1 = M1: one pair of plane waves of a frozen field on de Sitter space against the closed form of TSO U3 | error <= 1e-7 at step 0.01, ratio 14 to 18 per halving (2) | 4.56e-8; 16.93 (99120bb) | held |
| M2: synthesis X = sum_p a a Z_p with the draws of the seed against `sf_tt2.Reference`, per wave vector | <= 1e-12 (2) | scalar sector 1.2e-15, matter channel 1.6e-15, both sectors at 16 and 32 cells (14958 pairs, three degrees of freedom) 2.0e-15 and 1.7e-15, aliased pairs (8 cells, 66 aliased) 8.8e-16 with the control sigma = +1 at 3.6e-2, kicks off 9.3e-16 | held |
| R3 = M3: gauge maps per wave vector | Poisson G1 and 91 against `sf_tt2.poisson_terms` on the Reference's mesh fields, flat F1 and F2 against a mesh evaluation, <= 1e-12; with continuum symbols (G.1) + (F.1) = the literal rule (E.8) and F1 = F2; an exact time shift of FLRW gives X(flat) = 0 (2) | 2.6e-15 to 6.3e-15; 2.2e-15, 2.9e-15; 4.8e-16 | held |
| M3: band between the lattice forms, both sectors, 16 and 32 cells | 3e-3 to 1 and 4e-6 to 4e-3 of the gauge term (2) | Poisson 3.2e-6, 9.0e-8; flat 3.3e-7, 3.8e-12 (scalar sector, 16 cells: 1.9e-4, 4.5e-5) | FAILED AS WRITTEN by three to six orders (the bands are far smaller than I predicted) |
| M4: (E.5) and (E.7) against 4000 random draws; controls | abs z <= 4; variance ratio in [0.75, 1.33]; Gaussian part short on at least half of the shells; "half" off by 2.00, "coherent" off on at least half (2) | largest abs z 1.90; 0.940 to 1.020; Gaussian share 0.18 to 0.49 on all eight shells; 1.98 with abs z >= 83; coherent over mean 1.34 to 3.60 on all eight | held; both controls fail |
| R2: eight seeds of sign pairs, 32 cells, both decks, shells abs(n)^2 <= 16, at t = 0.98, 1.96, 2.95 | seed mean within 3 s.e. (exact (E.7)) on at least 13 of 14 shells; refuted at 10 or fewer (2) | 14 of 14 at every time on both decks; largest abs z 1.44, 1.88, 1.48 (SR32, core-20261202-183635-733d3a0) and 1.47, 1.71, 1.67 (US32, core-20261202-183700-9cbd5ff) | held |
| R2, per seed and wave vector: measured even TT against the synthesis | d <= 1e-3; synthesised seed mean within 2e-3 of the measured per shell (2) | d 6.4e-5 to 4.3e-4; ratio 0.99971 to 1.00004 from t = 1.96, 0.99356 to 1.00028 at t = 0.98 | d held; the 2e-3 FAILED AS WRITTEN at t = 0.98 on the shell with the least power (1.8e-29). Since the synthesis IS the per-realisation reference (M2), its seed mean lies within the same 3 s.e. of the ensemble mean on the same 14 shells |
| R2, the eight-seed scatter | seed variance over (E.7), shell mean, in [0.6, 1.6] (2) | 1.13, 0.99, 1.13 and 1.20, 0.98, 1.06; over the Gaussian part alone 2.6 to 5.9 | held |
| R2, controls against the runs | "half" within 3 s.e. on fewer than 7 of 14 shells at t = 2.95, "coherent" on fewer than 13 (2) | half: 1, 0, 0 and 1, 0, 0 of 14; coherent: 8, 3, 2 and 9, 4, 3 | both fail, as they must |
| R4: metric terms over the gradient-stress term on two backgrounds, eps1 ratio 4.07, 4.13, 4.20 at the three times | ratio 3.6 to 4.4 on the 14 shells; refuted outside [3, 5] (2) | code's gauge 3.88 to 4.15, 3.98 to 4.15, 3.97 to 4.08; flat gauge 3.96 to 4.13, 3.92 to 4.21, 3.89 to 4.05 (core-20261202-184537-fa6c1a3) | held |
| R5: F6 deck, shell-1 power with the window at abs(n) = 12 over that at 6 | 9.7 from the emission integral (core-20261202-184259-f345b9c), held within 15 per cent, refuted outside 25 (4) | 28.8 (shells 2 to 4: 30.0, 30.2, 32.8), the same in every gauge and part (core-20261202-184455-1c32620, -184458-363ad4e) | FAILED; see section 7 |
| R5, test of the diagnosis: the emission sum with the mode functions of a classical realisation | shell 1 within 15 per cent of 28.8, shells 2 to 4 within 20 per cent (5) | 29.06, 30.06, 30.09, 32.35 (core-20261202-185046-32c4a8a) | held |
| R5 for the shell MEAN (the rows above are the wave vectors (1,0,0), (1,1,0), (1,1,1), (2,0,0)): the hemisphere of shell 1, both windows | the classical emission sum over the three axes, 27.66 (core-20261202-190817-6e12701), within 5 per cent; the three axes over their mean within 0.02 (10) | ratio of the shell means 27.46 (27.48 at t = 1); axes 0.9245, 1.0354, 1.0400 against 0.9241, 1.0356, 1.0402 (core-20261202-191356-f02e7a8, -191358-cb9eadb) | held |
| F6 against a run: the even TT part of a sign pair of `f6_scalar.athinput` against the synthesis, 7 wave vectors | both members exit 0 with the kicks off; d <= 1e-2 from t = 0.4, refuted above 5e-2 (3) | exit 0; d 1.8e-3 at t = 0.40 rising to 7.3e-2 at t = 2.02 (core-20261202-184807-c66c360) | FAILED from t = 1.6; see the next row |
| F6 amplitude test: the same pair at `noise_mode_scale` = +-0.1 | if the departure is the fourth order of the run: d <= 1e-3 at every dump; if a defect of the reference: unchanged (6) | d 1.76e-5, 1.1e-4, 3.07e-4, 5.38e-4, 7.31e-4: one hundredth of the full amplitude's at every dump (pair core-20261202-185330-0c06855, reading -185754-5a1cbbb) | held: the kicks-off path agrees with AthenaK to 7e-4; the rest is the run's fourth order |
| Both sectors against a run: the even TT part of the predecessor's pair UT32P/UT32M (core-20261202-135213-51a76ea) against the synthesis from the pair responses of the three degrees of freedom R, +, x, seven wave vectors | d <= 1e-3 at t = 0.49, 0.98, 1.96, 2.95; the matter term alone misses by more than 1 (11) | d 1.6e-5, 1.4e-5, 7.6e-6, 1.0e-5; matter alone 3.2, 2.2, 1.8, 1.7 (core-20261202-191936-12df2ff, 57876 pairs) | held |
| M5: decks outside section 1 are refused (noise levels 1 and 2, one kick off, two fields, a lapse, `noise_mode_eq = mesh`, a kick set beyond the mesh); the three kicks off accepted | - | 8 of 8 (f5157f9) | held |
| Lattice symmetry of the mean (the claim of journal entry 1 that tr m_q depends on the orbit alone) | - | WRONG: spread within an orbit 0.5 to 1 per cent (16 cells), seen first in the example | corrected; see the next rows |
| Its cause: the same 16-cell mean with the real parts of the mode functions alone | spread below 1e-9 if the travelling-wave ensemble is the cause, unchanged if my pair sum is asymmetric (7) | complex 5.9e-3 to 1.0e-2; real 0 to 8.2e-16 (core-20261202-190130-3b6cd43) | held |
| F6 deck, three axes of shell 1 at t = 1 | differ by more than 5 per cent (7) | 0.926, 1.035, 1.039 of their mean; six face diagonals of shell 2: 0.967 to 1.043 | held |
| Net momentum of single runs: box mean of Pi D_x phi in the dumps against sum_k abs(a_k)^2 2 q_x Im[T^P_k conj(T^f_k)] with the seed's draws | equal within 1e-3 (kick decks), 1e-2 (F6); more than 20 s.d. from zero in the ensemble; y and z below a third of x (8) | six members of R2 at three times: within 6e-9 to 6e-7; F6 pair at scale 0.1: 1.3e-5 to 2.8e-5, at scale 1: 1.1e-3 to 2.4e-3; ensemble mean 24 to 27 s.d. from zero at t = 1.96 and 2.95 and 63 in the F6 form, but 5 to 6 at t = 0.98; y/x 0.34, 0.13, 0.105 (core-20261202-190315-8a0d5fc) | equality held; "20 s.d." and "a third" FAILED AS WRITTEN at t = 0.98 (6 s.d.; 0.339), held later |

Figures (all looked at): `fig_tt2mean_unit.png`, `fig_r2_sr32p.png`, `fig_r2_us32p.png`,
`fig_r4.png`, `fig_gauges.png`, `fig_cost.png`, `fig_f6.png`, `fig_f6_tenth.png`,
`fig_aniso.png`, `fig_momentum.png`, `fig_ut32.png` (axis labels are clipped in some:
test figures).

## 6. Sizes in the kick decks

32 cells, `noise_nmax2` = 64, t = 2.945, shells |n|^2 <= 16 (runs
core-20261202-182933-cf58ab3, slow roll, and -182936-79358bb, inflection; table and
figure core-20261202-185410-14d51d3, `fig/fig_gauges.png`). Mean Delta_tt of the code's
gauge: 1.13e-25 (shell 1), 2.2e-25 (shells 2, 3), 1.4e-25 (|n|^2 = 16) on the slow-roll
deck. Mean power over the code's P[g2]:

| | slow roll | inflection |
|---|---|---|
| matter term alone | 0.963 to 1.023 | 0.955 to 1.047 |
| "dec" (gradient stress of the flat-gauge field) | 0.954 to 1.048 | 0.955 to 1.096 |
| physical metric in the code's gauge (syn) | 1.029 down to 0.740 | 1.006 down to 0.658 |
| Poisson gauge | 0.991 to 1.075 | 0.993 to 1.150 |
| flat gauge | 0.991 to 1.073 | 0.993 to 1.149 |
| power of the geometric terms alone | 1e-4 to 8e-4 | 2e-4 to 2.8e-3 |
| band of the Poisson forms (G1 against 91) | at most 1.1e-4 | at most 7.8e-5 |
| band of the flat forms (F1 against F2) | at most 3.7e-8 | at most 1.4e-8 |
| standard deviation of one realisation over the mean, exact | 0.20 to 0.71 | 0.22 to 0.74 |
| the same, Gaussian part alone | 0.14 to 0.45 | 0.14 to 0.45 |
| leak symbol factor lam/q2s per shell | 0 (axes, diagonals) to 5.8e-5 | the same |
| leak of the u2 measured in the eight pairs over X, rms per shell | at most 2.7e-6 | at most 1.4e-5 |

Flat and Poisson differ by at most 2e-3 of the power here; the code's P[g2] differs from
the PHYSICAL metric of its own gauge by up to 26 and 34 per cent (the term -P[u g]): a
power quoted without its definition is ambiguous at that level (TSO section 8).

## 7. The F6 form: what a classical lattice of vacuum fluctuations computes (R5)

Deck `problems/scalar/f6_scalar.athinput` (from Track E's `fs128_tensor.athinput`, scalar
sector, 32 cells, window at |n| = 12 or 6 with the same width in k, kicks off; quadratic
potential, eps1 = 0.005, H*/Mpl = 4.1e-3 reduced). Mean Delta_tt, shell 1, window at 12:
2.52e-8, 2.36e-8, 2.21e-8, 2.18e-8 at t = 1, 2, 3, 4 for the wave vector (1,0,0)
(core-20261202-184455-1c32620): it is there after the first e-fold and decays slowly.
Window at 6: 7.58e-10 at t = 4. Ratio 28.8; (1,1,0), (1,1,1), (2,0,0): 30.0, 30.2, 32.8;
equal within 1e-3 in the code's gauge, the flat gauge, "dec" and the matter term (the
metric terms are 1e-4 of the power here). The MEAN over shell 1 (its three axes;
core-20261202-191356-f02e7a8, -191358-cb9eadb): 2.72e-8, 2.56e-8, 2.39e-8, 2.36e-8 with
the window at 12, 8.59e-10 at t = 4 with the window at 6: ratio 27.5 (per axis 28.8,
27.0, 26.8: section 7a).

The emission integral of the quantum calculation (two quanta emitted: the product of two
positive-frequency mode functions, a source at the SUM frequency, suppressed by 1/(k1 +
k2)^2) predicts 9.7 for the same mode set and windows (core-20261202-184259-f345b9c). A
run is one classical realisation, f = sum over the hemisphere of a_k T_k exp(i k.x) +
c.c.: for q small the partner of k1 is near -k1, in the other hemisphere, and the pair's
kernel is T_k1 conj(T_-k2), a source at the DIFFERENCE frequency. The same discrete sum
with that kernel gives 29.1, 30.1, 30.1, 32.4 (core-20261202-185046-32c4a8a) against the
reference's 28.8, 30.0, 30.2, 32.8, and 27.7 against 27.5 for the mean of shell 1, with
the three axes at 0.9241, 1.0356, 1.0402 of their mean against the reference's 0.9245,
1.0354, 1.0400 (core-20261202-190817-6e12701): the cause is named after tests in which
it could have failed. The power then grows as the equal-time weight of the stress, roughly k_w^5
(2^5 = 32).

What follows for a comparison with the inflation-era figure of arXiv:2604.03628 (its
appendix; set-up as read by Track E in SPEC.md sections 1 to 3) [JUDGEMENT, from the
above]:
- CAN be said: the reference gives, for a lattice of the same mode set, start time and
  potential, the expectation of the flat-gauge decoupling-limit power ("dec") and of
  the full flat-gauge power, with their difference (the metric terms, order eps1) and
  with the scatter of one realisation; a published curve from one lattice realisation
  can be placed against the mean with the standard deviation of section 2.
- CANNOT be said: that either lattice measures the vacuum expectation value of the
  induced tensor power. Both are dominated at low q by the difference-frequency term of
  classical vacuum noise, which depends on the ultraviolet cut of the lattice (window or
  Nyquist wave number) as about the fifth power and on the start time; the paper's own
  "arbitrary cut-off" and the absence of a convergence test for that figure (SPEC.md
  section 1, its L644, L689, L711) are consistent with this. A like-for-like comparison
  needs THEIR number of points, box and start time (not in the corpus until
  arXiv:2506.11797 is read), not only their potential.
- The kick decks (windowed, horizon-crossing injection) do not have this term at this
  size: there the modes enter frozen.

The run against which the kicks-off path was checked: section 5, the two F6 rows. At
`noise_mode_scale` = 1 this deck (H*/Mpl = 4.1e-3 reduced, modes to three quarters of
the Nyquist wave number) is NOT perturbative beyond a few per cent: the even TT part of
the pair departs from the second-order synthesis by 1.8e-3 at t = 0.4 and 7.3e-2 at t =
2.0, and by exactly one hundredth of that at a tenth of the amplitude.

## 7a. The ensemble the code draws is not isotropic and carries momentum

[VERIFIED in the runs named] The code attaches one complex draw a_k to a pair +-k: the
coefficient of exp(i k.x) is a_k T_k for k in the hemisphere of
`scalar_field.mode_set` (n_x > 0, or n_x = 0 and n_y > 0, or n_x = n_y = 0 and n_z > 0)
and its conjugate for -k, in the slice and in the kicks alike. While the complex mode
function T_k rotates in phase, a_k T_k(t) exp(i k.x) + c.c. is a wave travelling towards
+k; a mode with a constant phase (frozen, or a real mode function) is a standing wave.
Consequences, each measured:

1. The mean power of a wave vector depends on its direction on the lattice. Only q ->
   -q is an exact symmetry of the mean. Spread of tr m_q within an orbit of the 48
   lattice symmetries: 0.6 to 1.0 per cent (16 cells, kicks, t = 1.2); zero to rounding
   (8e-16) when the mode functions are made real (core-20261202-190130-3b6cd43). At 32
   cells, largest over the shells |n|^2 <= 16: 0.5 to 1.4 per cent at t = 1.96 and 2.95,
   1.8 (slow roll) and 5.6 (inflection) at t = 0.98, 6.7 and 9.9 at t = 0.49. F6 form
   at t = 1: the x axis of shell 1 is 7 per cent below the mean of the three axes, the
   other two 3.5 and 3.9 per cent above.
2. `which = "orbit"` is therefore an approximation. Its error for a shell mean, from the
   hemisphere runs at 32 cells: -0.8 to -0.1 per cent at t = 1.96 and 2.95 on both decks;
   -0.5 to +1.0 (slow roll) and -0.2 to +3.1 (inflection) at t = 0.98; up to +2.9 and
   +5.0 at t = 0.49. R4 and the first runs of R5 used it; R2, section 6 and the
   shell-mean run of R5 did not.
3. Every run has a net field momentum, at second order and without a sign partner: the
   box mean of Pi D_a phi is sum over the hemisphere of |a_k|^2 2 q_a(k) Im[T^P_k
   conj(T^f_k)] (T^f, T^P the transfer functions of the field and its momentum); it does
   not depend on the phases of the draws, so it does not average out, and q_x >= 0 on the
   whole hemisphere. Measured in single dumps against that sum with the seed's |a_k|^2
   (core-20261202-190315-8a0d5fc): equal to 6e-9 to 6e-7 for six members of R2 at t =
   0.98, 1.96, 2.95, to 1.3e-5 to 2.8e-5 for the F6 pair at a tenth of the amplitude.
   Ensemble mean of the x component, slow-roll deck: -2.19e-14 +- 3.96e-15 (t = 0.98),
   -5.53e-14 +- 2.33e-15 (1.96), -7.47e-15 +- 2.74e-16 (2.95); y/x 0.34, 0.13, 0.105; z/x
   0.10, 0.015, 0.011. F6 deck at scale 1: -3.73e-4 +- 6.0e-6 at t = 0.40, -3.0e-6 at
   2.02 (measured in the run: -3.82e-4, -3.11e-6).
4. [JUDGEMENT, TO VERIFY by Track E] 8 pi times this is a HOMOGENEOUS source of the
   momentum constraint. The box mean of that constraint at second order contains no
   second-order field (D_j A^j_i - (2/3) D_i K is a divergence at linear order), so no
   second-order completion of the slice or of the kicks can balance it; what stands
   against it is the box mean of the quadratic geometric terms, of relative order eps1
   (the total momentum of the first-order perturbation must vanish on a closed space
   with translation symmetry: its linearisation-stability condition). Expected
   signature: a momentum-constraint residual with a box mean along x that does not
   converge with the mesh and scales as the amplitude squared. Whether it is the
   residual Track E has been reading (its F4) was not checked here; the quadratic
   geometric terms were not computed.
5. [TO VERIFY at the sources, by kb or Track E] whether arXiv:2512.14649 and
   arXiv:2401.08530 prescribe one draw per pair +-k. A vacuum state sampled classically
   has two (the field and its momentum of a mode are then independent Gaussian
   variables; equivalently a second, independent draw on the conjugate mode function):
   that ensemble is isotropic and has no mean momentum. The reference would take it as a
   second degree of freedom per mode with the conjugate transfer; not built.

## 8. Cost, and what makes 256 cells feasible

Measured (core-20261202-185254-59198bb; one core): the step costs 5.0e-5 s a pair with
all terms, 3.4e-6 s a pair for the matter and decoupling channels alone, independent of
the mesh at a fixed kick set (0.59 s at 32 cells, 0.58 s at 64 cells for the same 11793
pairs); the exact variance 14 s per time and variant for the 128 wave vectors.

| Mesh, kick set | modes | pairs: hemisphere of abs(q)^2 <= 16 | pairs: one per orbit (15) | steps to t = 3 | all terms, orbit set | matter and "dec" on all pairs, geometric terms on abs(k)^2 <= 64 |
|---|---|---|---|---|---|---|
| 32, nmax2 = 64 | 2108 | 97698 | 11793 | 61 | 36 s (measured 4.6 min for the hemisphere) | - |
| 64, nmax2 = 64 | 2108 | 97698 | 11793 | 122 | 70 s | - |
| 128, nmax2 = 1024 | 137064 | 8.2e6 | 962230 | 244 | 3.3 h | 0.3 h |
| 256, nmax2 = 1024 | 137064 | 8.2e6 | 962230 | 489 | 6.5 h | 0.7 h |
| 256, F6, nmax2 = 127^2 | 8.6e6 | - | 6.3e7 (shell 1 alone: 4.3e6) | 489 | not feasible in one process | shell 1: about 11 h after the change named below [JUDGEMENT] |

The last two columns for 128 and 256 cells are products of the measured rates, not runs.
What makes 256 feasible: (i) one wave vector per lattice orbit (15 instead of 128 for
|q|^2 <= 16), an approximation good to 1 per cent in the kick decks from t = 2 and to 5
per cent at t = 0.5 (section 7a), not good for the F6 form (11 per cent between axes: use
the hemisphere of the low shells there); the exact variance needs the hemisphere and is
otherwise left to the Gaussian part plus a 32-cell estimate of the connected share; (ii) the geometric terms only on a
cut of the product set (`rest_n2max`): they are 1e-4 to 3e-3 of the power in the
scalar-only decks, and with the matter term on all pairs the error of the cut is 4.2e-3
(|k|^2 <= 16) to 6.9e-4 (|k|^2 <= 49) of the power at 32 cells; (iii) one process per
orbit. A cut on the WHOLE product set is not accurate: |k|^2 <= 36 of 64 keeps 91 to 99.8
per cent of the power, |k|^2 <= 16 only 47 to 98.5 (`fig/fig_cost.png`). Not built: the
stabiliser of q (a further factor up to 8 on axes); skipping the amplitudes of the
geometric fields for modes outside the cut (today 1.1 s a step for 124 000 modes, the
whole cost of the F6 form at 64 cells).

## 9. Not done, not tested

- The ensemble mean of the stencil leak of u2: needs the kernel of the second-order
  conformal factor per pair, i.e. the quadratic sources of the chi, Khat, Theta, Gam, phi
  and Pi equations (journal entry 1, 1.8). Delivered instead: the symbol factor and the
  response to a supplied u2. Measured with the u2 of the eight pairs: at most 2.7e-6
  (slow roll) and 1.4e-5 (inflection) of X in rms per shell on |n|^2 <= 16.
- Both sectors against an ENSEMBLE of runs: the three-degree-of-freedom pair sum equals
  the per-realisation reference to 2e-15 (M2) and the even TT part of one pair of runs
  to 1.6e-5 (section 5); no set of seeds with the tensor sources was run, so the mean
  and the variance with tensors are tested by random draws only (M4 is scalar).
- The flat-gauge map against a run: (F.1) is tested against the literal rule (E.8), an
  exact time shift and a mesh evaluation, not against dumps mapped to the flat gauge
  (no reader of dumps for it: `sf_tt2.poisson_terms` has the Poisson map only).
- Meshes other than 32 cells against runs (the mean at 64 cells was timed, not
  compared); `noise_level` 1 and 2 (refused); several fields (refused); a production
  mesh (section 8: estimated, not run).
- The F6 form at Track E's meshes (128, 256): one wave-vector set at 32 cells was run.
- The two reconstructed potentials of arXiv:2604.03628 (Track E's tables): the module
  takes any `potential = table` deck through `sf.potential`; none was run here.
- A check by a second agent that did not write this.

## 10. How to redo it

Section 4, and for the other tests (A as there):

    python3 A/r4.py OUT                                           # R4, 2.5 min
    python3 A/r5_predict.py OUT [--statistics classical]          # the emission sums
    python3 A/r5_ref.py OUT --window 12                           # R5 reference, 4.5 min; --window 6
    python3 A/f6_runs.py OUT --cores 2 [--scale 0.1]              # the F6 pair, 4.5 min
    python3 A/f6_read.py OUT2 --runs OUT                          # against the synthesis, 4 min
    python3 A/cost.py OUT --mean32 DIR:sr32p                      # counts, timings, the cut
    python3 A/gauge_fig.py OUT DIR:sr32p:SR32 DIR2:us32p:US32     # section 6
    python3 A/aniso.py OUT --mean DIR:sr32p:SR32 --mean DIR2:us32p:US32   # section 7a
    python3 A/momentum.py OUT LABEL:MEMBERDIR:SR32P ...           # net momentum of single runs

A second agent should start from the pair responses (`<tag>.npz` of `ens_mean.py`), the
dumps of the members and the JSON files of the runs named in section 5, not from this
text's conclusions.
