# Journal of the source item "tt2-ensemble": the ensemble mean of the second-order transverse-traceless power

Branch `core/tt2-ensemble` (worktree `wt/core-s4`, created from `origin/core/nrpic` at
ff947da12, main merged at 5e5353574, `python/nrpic/sf_tt2.py` and
`tracks/core/interfaces/tt_second_order.md` taken from `origin/core/defects`, commit
6b2fed542). Batch 67, 2026-12-02. Decisions 0077 item 1(iii), 0076 item 4. No line of
`athenak/src/` changes: every run of AthenaK is the release `core-v0.12`,
`/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena` (processors). Labels: [VERIFIED]
read at the locator or measured in the run named; [BACKGROUND]; [JUDGEMENT]; [TO VERIFY].
TT = transverse-traceless. Times by `date`, PST.

## Entry 0 (10:16): what was read; the members of R2 are started before the derivation

Read: Track E's specification `future/plan/sigw/SPEC.md` (sections 1 to 4; tests R1 to
R5), the predecessor's interface text `tt_second_order.md` (equations (2.8), (2.9), (5.1),
sections 3, 7, 8, 10) and module `python/nrpic/sf_tt2.py` (whole), the second agent's
`tt2/check/CHECK.md` (section 2: the floor on 16 < |n|^2 <= 64 is the term chi_b P[DD u2]
of (2.9); section 5: the two lattice forms of the gauge map), the knowledge base's
`gauge_tt2/GAUGE.md` (form (G.1); the general second-order rule), Track E's F6 deck
(`future/round2/inputs/fs128_tensor.athinput`, `fs_setup.json`).

The members of R2 cost wall time and need no derivation, so they start now; the reference
is derived and written while they run. Members: sign pairs (`noise_mode_scale` = +1, -1)
at 32 cells, scalar sector alone, `noise_nmax2` = 64, lean dump every 0.2454, to t = 2.96,
decks `problems/scalar/{sr,usr}_stochastic.athinput` exactly as the predecessor's
`tt2_runs.py` writes them (so its members are members of this set): slow-roll deck seeds
20261115 (run core-20261202-125400-767e4c2, SR32P/M) and 20261202
(core-20261202-133553-c6c7361), new 20261203 to 20261208; inflection deck seed 20261115
(core-20261202-125400-767e4c2, US32P/M), new 20261202 to 20261208. The predecessor's
64-cell members (core-20261202-125351-0e785ce) are NOT members: another mesh has other
stencil symbols, hence another expectation. New: 26 runs.

Prediction for the member runs (not for R2; that follows the derivation, entry 2): every
run exits 0, 13 dumps each (t = 0 to 2.945), about 160 s a run on one core (the
predecessor measured 313 s to t = 6.0), 26 runs on 6 cores in about 13 minutes, 1.5 GB.
Refuted by a non-zero exit, by a dump count other than 13, or if the members of seed
20261115 written here (none are: they are read from the predecessor) were needed again.

Started: run core-20261202-181603-e396f23 (26 members, 6 cores, background).

## Entry 1 (10:21): derivation, before any code

Notation of `tt_second_order.md` (cited as TSO): symbols q_a, q2_a, M_ab, q2s of TSO
section 1; first-order fields g, a, u, kap, G, f; X = P[g2] the TT part of the second-order
part of gt_ij; equations TSO (2.8) (quadratic source S2), (2.9) (the pair X, Y), section 3
(the linear system), (5.1) = (G.1) (Poisson gauge). N cells a side, box L, h = L/N.

### 1.1 What is random, and what is assumed about the noise

K+ = the hemisphere of `nrpic.scalar_field.mode_set(noise_nmax2)`, K = K+ u (-K+), M =
|K+|. Per k in K+ and per stochastic degree of freedom mu of the deck, D = {R} (scalar
sector alone) or D = {R, +, x} (`noise_tensor = true`: the two polarisations), ONE draw
for the whole run, a^mu_k = (z1 + i z2)/sqrt 2 with z independent standard normals
(`mode_alpha`, degrees of freedom 0, 1, 2 of stream 3), and a^mu_(-k) := conj(a^mu_k). So

    <a^mu_k conj(a^nu_k')> = delta_mu,nu delta_k,k',   <a^mu_k a^nu_k'> = delta_mu,nu delta_k,-k'   (k, k' in K)   (E.1)

and the a are jointly Gaussian with zero mean; <|a|^4> = 2. ASSUMED, and a deck that
breaks it is refused: `noise_level = 0` (the kick coefficients and the window are functions
of the lockstep background alone, so the first order is LINEAR in the draws with
deterministic coefficients; at level 1 the coefficients are box means of the run and at
level 2 local fields: the first order is then not linear in the draws and (E.3) below is
not the expectation); `noise_mode_eq = shells`, `noise_background_eq = constraint`, one
field, `noise_tensor_mode_eq = shells`; geodesic slicing, zero shift, no damping, no
dissipation (the refusals of `sf_tt2.model_from_deck`). Kicks: all three scalar kicks on
(the decks of `problems/scalar`), or all three off with the slice holding the modes
(`noise_kick_pi = noise_kick_k = noise_kick_a = false`: the form Track E calls F6); a mix
is refused. Tensor kicks on or off (`noise_kick_tensor`). A scale of zero removes a sector.

### 1.2 First order: transfer functions

The system of TSO section 3 item 4 (with item 6) is complex-linear in the coefficient of
the wave vector k and its forcing (slice and kicks) is proportional to a^mu_k. So every
first-order field F of TSO (2.8) has, for k in K,

    F_k(t) = sum_mu a^mu_k T^mu_k(t),   T^mu_(-k) = conj(T^mu_k),                                        (E.2)

T^mu_k the solution of that system for a^mu_k = 1 and the other draws zero, integrated
with the scheme and step of the code (so the truncation of a run in time is inside T). It
depends on the vector k, not on its shell alone: the symbols q(k), q2s(k), M(k) are those
of the mesh. Index i = (k, mu) in I = K x D; i-bar = (-k, mu).

### 1.3 Second order: one deterministic response per pair of modes

S2 of TSO (2.8) is a symmetric bilinear form B(F, F) in which every derivative acts on
one factor with its symbol, and the products are taken cell by cell. On the mesh
exp(i k1.x) exp(i k2.x) is the wave q = k1 + k2 mod N. With the cell centres x = (j +
1/2) h, k1 + k2 = q + N e (e integer) gives the sign sigma = (-1)^(e_x + e_y + e_z)
relative to the coefficient of exp(i q.(x - x0)). Per wave vector q of the mesh, q != 0
mod N, and polarisation s (c^s = eps^s_ij t_ij/2, TSO section 1):

    X^s_q(t) = sum over unordered pairs p = {i1, i2}, k1 + k2 = q mod N, of m_p Z^s_p(t),   m_p = a_i1 a_i2,
    d_t Z_p = -2 W_p,   d_t W_p = K_b W_p + (chi_b/2) q2s(q) Z_p + c_p sigma_p eps^s_ij(q) B_ij(T_i1, T_i2)/2,   (E.3)

Z = W = 0 at t = 0 (the slice has no second-order TT part, TSO section 3 item 6), c_p =
2 for i1 != i2 (the two orders of the sum), 1 for i1 = i2. (E.3) is TSO (2.9) without its
last term, written for one monomial of the draws; B(T1, T2) = [Q(T1 + T2) - Q(T1 - T2)]/4
with Q = `sf_tt2.quadratic_source` evaluated on complex amplitudes (it is a polynomial
without complex conjugation), so the kernel IS the predecessor's verified expression.
The sum over p is the double sum over the kicked (or initialised) set. Aliased pairs (e
!= 0) exist when 2 sqrt(nmax2) + |q| >= N (the F6 form), not for nmax2 = 64 on 32 cells
at |q|^2 <= 16.

### 1.4 The Wick contraction

<m_p conj(m_p')> = <a_i1 a_i2 conj(a_i1') conj(a_i2')> = <a_i1 a_i2><conj(a_i1') conj(a_i2')>
+ <a_i1 conj(a_i1')><a_i2 conj(a_i2')> + <a_i1 conj(a_i2')><a_i2 conj(a_i1')>. By (E.1) the first
(disconnected) term needs i2 = i1-bar, i.e. k1 + k2 = 0 as integer vectors, so it lives at
q = 0 mod N only: FOR q != 0 THE DISCONNECTED PART VANISHES IDENTICALLY, on the mesh as in
the continuum (no k of K is its own alias while nmax2 <= (N/2 - 1)^2, which the code
requires). The other two give delta_p,p' w_p with w_p = 1 (i1 != i2) and w_p = <|a|^4> =
2 (i1 = i2). Different monomials are orthogonal, hence

    <X^s_q conj(X^s'_q)> = sum_p w_p Z^s_p conj(Z^s'_p) =: m^ss'_q,     <X_q> = 0,   <X^s_q X^s'_q'> = 0 unless q' = -q,   (E.4)
    <Delta_tt>(n2) = k^3 L^3/(2 pi^2) (1/count) sum over |q|^2 = n2 of 2 (m^++_q + m^xx_q),          (E.5)

the expectation of `sf_tt2.Projector.shell_power` of the even part of a sign pair of that
deck on that mesh, to fourth order in the amplitudes. m^ss'_q is invariant under the 48
lattice symmetries up to a rotation of the polarisation basis, so tr m_q and ||m_q||_F
depend on the orbit of q only (the cut that makes large meshes feasible, entry on cost).
"One pairing dropped" would give half of (E.4) for i1 != i2; "the disconnected pairing
kept for every pair" (<a_i1 a_i2> = 1 instead of delta) would add |sum_p Z_p|^2, the
power of the realisation with every draw equal to one: the two controls that must fail.

### 1.5 Variance of one pair's power about the mean

X = sum_ij a_i Zm_ij a_j with the symmetric matrix Zm (Zm_ij = Z_p/2 for i != j, Z_p for
i = j), a quadratic form in Gaussian variables with <a a^T> = C, C_ij = delta_i,j-bar.
conj(X) is the form of Zb_ij = conj(Zm_i-bar,j-bar). The joint cumulants of quadratic
forms a^T M_r a are kappa(1..n) = 2^(n-1) sum over the (n-1)! cyclic orders of tr(M_1 C
M_s2 C ... M_sn C). With A = Zm C, Ab = Zb C (and primes for a second (q', s')), q and q'
in one hemisphere:

    Cov(|X|^2, |X'|^2) = delta_q,q' |m^ss'_q|^2 + 16 [tr(A Ab A' Ab') + tr(A Ab Ab' A') + tr(A A' Ab Ab')].      (E.6)

The first term is that of a circular complex Gaussian X; the second is the connected
eight-point part (the six cyclic orders are three pairs of equal traces), of relative
size 1/(number of pairs that carry the power). The shell estimator of one sign pair is
D = (1/n_h) sum over the hemisphere of the shell of 2 (|X^+_q|^2 + |X^x_q|^2) (P_-q = P_q
exactly), so

    Var D = (4/n_h^2) sum_q,q' sum_s,s' Cov(|X^s_q|^2, |X^s'_q'|^2),   Gaussian part: (4/n_h^2) sum_q ||m_q||_F^2,   (E.7)

and the mean over n_s seeds has the standard error sqrt(Var D/n_s). The A are sparse
(one entry per row and degree of freedom), so (E.6) is cheap. D is not Gaussian (few
degrees of freedom on the low shells: n_h = 3 on shell 1): "3 standard errors" is not a
99.7 per cent bound; the sampler of 1.9 gives the distribution.

### 1.6 Other gauges: one more instantaneous quadratic term per pair

General second-order rule (the one the knowledge base checked in GAUGE.md item 1), in my
words: under a first-order generator xi = (T, d^i L), with d1g' = d1g + Lie_xi g0 the
first-order metric in the new gauge, the second-order part without the factor 1/2 changes
by Lie_xi d1g + (1/2) Lie_xi Lie_xi g0 + Lie_xi2 g0, and the last has no TT part, so

    X(new) - X(old) = (1/(2 a^2)) TT[ Lie_xi (d1g(old) + d1g(new)) ]_ij.                                 (E.8)

For d1g_ij = a^2 c_ij, c = -2 psi delta + 2 d_i d_j E + h, d1g_0i = a^2 d_i b:
(Lie_xi d1g)_ij/a^2 = T (2 H c_ij + c_ij') + d_k L d_k c_ij + c_kj d_k d_i L + c_ik d_k d_j L +
d_i T d_j b + d_j T d_i b, and at first order psi -> psi - H T, E -> E + L, b -> b - T/a^2 + L'.
(i) Poisson from the code's gauge (b = 0): L = -E, T = -a^2 E'. (E.8) then gives, after
integrations by parts under TT, exactly TSO (9.1)/(5.1): a^2 d_i E' d_j E' - d_i d_k E d_j
d_k E + 4 psi d_i d_j E and -E' a^2 (2 H h + h') - d_k E d_k h - (h_ki d_j d_k E + h_kj d_i d_k
E) (worked by hand here: it reproduces the scalar x scalar and scalar x tensor terms of
the form "91" of `sf_tt2.poisson_terms` term by term, which is a check of (E.8)).
(ii) FLAT gauge (psi = 0, E = 0): L = -E, T = psi/H. Poisson and flat differ by the time
shift T_PF = Psi/H, Psi = psi + H a^2 E' the Poisson-gauge curvature potential, with L =
0; (E.8) with old = Poisson (c = -2 Psi delta + h, b = 0), new = flat (c = h, b = -Psi/(a^2
H)) gives

    X(flat) = X(Poisson) - TT[d_i Psi d_j Psi]/(a H)^2 + TT[(Psi/H)(2 H h_ij + h_ij')].                 (F.1)

(Composing two first-order generators differs from one by a second-order generator, which
has no TT part.) Check on an exact case, by hand: FLRW with the time shifted, t = t' +
eps T(x): g'_ij = a(t' + eps T)^2 delta_ij - eps^2 d_i T d_j T, so X(old) = -eps^2 TT[dT
dT]/a^2, psi' = -H eps T, b' = -eps T/a^2; the generator back is T_gen = psi'/H, and (E.8)
gives +eps^2 TT[dT dT]/a^2: X(flat) = 0, as it must. The scalar x scalar part of (F.1) is
the statement h(Newton) = h + TT[sigma_k sigma_l + ...] of arXiv:2512.15704 quoted by kb
(GAUGE.md item 3) with sigma = -T [BACKGROUND, not reread here].
LATTICE FORMS. Every gauge term is a product of two first-order fields; on the mesh it is
defined as the cell-by-cell product of fields differentiated with the symbol of the first
difference, projected with the stencil projector. Poisson: form (G.1) (the predecessor's
definition, `form="G1"`); its band is the difference to form "91". Flat: DEFINED as (G.1)
plus (F.1) with -TT[D_i Psi D_j Psi] ("F1"); the second form replaces it by +TT[Psi D_i
D_j Psi] ("F2", equal in the continuum by one integration by parts). The band between
the forms is quoted with every Poisson- and flat-gauge number. Per pair: Z^G_p = Z_p +
c_p sigma_p eps^s_ij G_ij(T_i1, T_i2)/2 at the output time, G the bilinear form of the
gauge terms; (E.4) to (E.7) hold with Z^G. Also the physical metric in the code's gauge,
X(syn) = P[g2] - P[u g] (TSO section 5, item 1).

### 1.7 The part from the field's gradient stress alone (decoupling limit)

The published calculation (arXiv:2604.03628, flat gauge, L648-653 as read by Track E)
solves h'' + 3 H h' - lap h/a^2 = 16 pi a^-2 TT[d_i dphi d_j dphi] with dphi the field
perturbation of the flat gauge and no metric perturbation. Two separate outputs:
"matter": the response (E.3) to the term -8 pi chi_b D_i f D_j f of (2.8) alone, f the
field of the CODE's gauge; "dec": the same with Q = f + (Pi_b/H) psi, psi = u/2 + lap E/3,
the field perturbation of the flat gauge (dphi -> dphi + phi_b' T, T = psi/H), built from
the first order of the full linear system. Flat-gauge metric terms := X(flat) - X(dec).
Expected sizes (TSO section 2): matter O(eps1 R^2), every other term O(eps1^2 R^2).

### 1.8 The stencil leak of the second-order conformal factor

Last term of TSO (2.9): d_t W += (chi_b/2) P[DD u2]^s = -(chi_b/2) lam^s_q u2_q, lam^s_q =
(1/2) sum_a eps^s_aa(q) (q2_a - q_a^2): zero on axes and body diagonals. Its ensemble mean
needs the kernel of u2 per pair, i.e. the quadratic sources of the chi, Khat, Theta, Gam,
phi and Pi equations (u2' = (2/3)(kap2 + u kap); kap2' = R2 + 2 K_b kap2 + kap^2 - 8 pi
chi_b (D f)^2 - 24 pi (V' f2 + V'' f^2/2); R2 needs G2 and f2). That second-order scalar
sector is NOT derived in this session. What the module gives as the separate column: (a)
the exact symbol factor lam_q/q2s per shell (rms over the shell), which bounds the leak's
share of X by lam/q2s times |u2_q|/|X_q| once frozen; (b) the leak's power computed from a
u2 that the caller supplies (the even part of chi/chi_b of sign pairs, as the second
agent's route does), integrated with the same Green's function. Measured sizes on record:
at most 3e-7 of X on |n|^2 <= 16 (CHECK.md section 7 item 2).

### 1.9 What the module returns, and its checks by construction

Per q and time: m_q (2 x 2) for each of: code (P[g2]), syn, Poisson (G1; 91), flat (F1;
F2), matter, dec, rest = code - matter, flat - dec; per shell (E.5), (E.7) with and
without the connected part; the leak factor (a). A sampler: X^s_q of a given seed or of
random draws from the same kernels, X = sum_p m_p Z_p. For the seed of a run this must
equal `sf_tt2.Reference` (the per-realisation reference) wave vector by wave vector to
rounding: the strongest test of (E.3), stronger than any average.

## Entry 2 (10:28): the module is written; predictions before its tests run

`python/nrpic/sf_tt2_mean.py` (its own file: `sf_tt2.py` stays byte-identical to the
defects branch, so the merge has nothing to resolve). Seen before this entry, in a smoke
run while writing (so no prediction can be claimed for it): the synthesis X = sum_p m_p
Z_p with the draws of the deck's seed equals `sf_tt2.Reference` per wave vector to 1.2e-15
(slow-roll deck, 16 cells, nmax2 = 9, 12 steps, 1665 pairs, 61 wave vectors); one step of
the 32-cell configuration of R2 (97698 pairs, 128 wave vectors) costs 4.3 s.

Predictions (unit tests `analysis/tt2_ensemble/t_mean_unit.py`; refutation in brackets):
- M1 = R1, one pair of plane waves of a frozen field on de Sitter space through the pair
  integrator, both q = k1 + k2 and k1 - k2, against the closed form of TSO U3: largest
  relative error to t = 3 at most 1e-7 at step 0.01, expected 4.6e-8 as U3 (the same
  equation and scheme); error at step 0.02 over error at 0.01 between 14 and 18 [above
  1e-7; a ratio below 12; a wrong c_p or polarisation convention gives an error of order
  one].
- M2, synthesis against `sf_tt2.Reference` per wave vector, not yet run: the matter
  channel alone against Reference(terms = matter); both sectors (inflection deck with
  the tensor sources, 16 cells, nmax2 = 9, three degrees of freedom); aliased pairs (8
  cells, nmax2 = 9: pairs with sigma = -1 exist); kicks off (a Reference whose kick is
  zeroed): each at most 1e-12 of the largest coefficient [above 1e-10]. Control: sigma
  set to +1 on the aliased case must differ by more than 1e-3.
- M3 = R3, gauge maps per wave vector from the same draws: Poisson forms G1 and 91
  against `sf_tt2.poisson_terms` on the Reference's mesh fields, at most 1e-12 of the
  total [1e-10]; flat forms F1 and F2 against a mesh evaluation written in the test
  (transforms, not pairs), 1e-12; with CONTINUUM symbols F1 = F2 = the literal rule (E.8)
  from the code's gauge (third derivatives of E and all) to 1e-12, which tests my
  integrations by parts in (F.1); the exact time-shifted FLRW case: X(flat) = 0 to
  rounding. Band with stencil symbols, both sectors, |n|^2 <= 9: F1 against F2 and G1
  against 91 differ by 3e-3 to 1 of the gauge term at 16 cells and by 4e-6 to 4e-3 at 32
  cells (the predecessor's plane-wave row: 9.8e-2 and 1.3e-4) [outside these ranges].
- M4, Wick contraction and variance by Monte Carlo over 4000 sets of random draws with
  the kernels of the 16-cell case at 24 steps: sample mean of the shell estimator within 4
  standard errors of (E.5) on every shell, sample variance over (E.7) (Gaussian plus
  connected) within [0.75, 1.33] on every shell; the Gaussian part alone is below the
  sample variance by more than 10 per cent on at least half of the shells [a shell
  outside; the Gaussian part sufficient]. Controls that must fail: "half" (one pairing
  dropped) off by a factor 2.00 and more than 10 standard errors on every shell;
  "coherent" (disconnected pairing kept for every pair) more than 4 standard errors off
  on at least half of the shells.
- R2 (runs of entry 0; judged at t = 0.98, 1.96, 2.95, shells |n|^2 <= 16, 14 shells, both
  decks): the mean over the eight seeds of the measured even-part Delta_tt lies within 3
  standard errors, sqrt(Var D/8) with the exact (E.7), of (E.5) on at least 13 of 14
  shells at each time [10 or fewer of 14]. Beyond the specification: (i) per seed and
  wave vector the measured even TT coefficients agree with the synthesis from the same
  kernels and the seed's draws as they did with the predecessor's reference: d <= 1e-3 on
  |n|^2 <= 16 from t = 0.98 [d > 5e-3]; so the seed mean of the synthesised power equals
  the measured seed mean per shell within 2e-3; (ii) the eight-seed scatter: the sample
  variance of D over the eight seeds divided by (E.7), averaged over the 14 shells, lies
  in [0.6, 1.6]; (iii) controls against the runs: with "half" fewer than 7 of 14 shells
  within 3 standard errors at t = 2.95; "coherent" likewise fewer than 13 of 14 [the
  controls pass].
- R4 (two backgrounds of the quadratic potential, the deck's with eps1* = 0.0111 and one
  with eps1 at N0 chosen so that eps1* is a quarter of it, phi0^2 four times larger; the
  ratio of the two eps1 drifts from 4.00 at t = 0 to 4.2 at t = 3): r = sqrt(<|X_rest|^2>
  /<|X_matter|^2>) per shell in the code's gauge and r_F = sqrt(<|X_flat - X_dec|^2>/<|X_dec
  |^2>) in the flat gauge; r(A)/r(B) and r_F(A)/r_F(B) on the 14 shells at t = 1.96 and
  2.95 between 3.6 and 4.4, expected 4.0 to 4.25 [a shell outside [3, 5]].
- R5: prediction in entry 3, from a continuum emission integral, before the reference
  runs on an F6 deck.
- Cost: step time proportional to the number of pairs, 4.4e-5 s a pair and step (97698
  pairs: 4.3 s); independent of N at fixed kick set and shells but for the number of
  steps.

## Entry 3 (10:39): outcomes of M1 to M4 and of R2; what R5 will be compared with

Runs: unit tests core-20261202-183430-99120bb (48 checks, none of the judged ones
failed; `fig/fig_tt2mean_unit.png`, looked at); members core-20261202-181603-e396f23 (26
of 26 exit 0, 13 dumps each, 155 s a run, 1.42 GB: the prediction of entry 0 held); mean
references core-20261202-182933-cf58ab3 (slow roll) and core-20261202-182936-79358bb
(inflection): 97698 pairs, 128 wave vectors, 4.55 and 4.62 s a step, 273 and 277 s to
cycle 60, the exact variance 14 s a cycle and variant; readings core-20261202-183635-733d3a0
(SR32) and core-20261202-183700-9cbd5ff (US32), `fig/fig_r2_{sr32p,us32p}.png`, looked at.
A first trial of the unit tests outside a registered run showed two errors OF THE TEST,
both mine and both corrected before the registered run: the aliased case at |q|^2 <= 9 had
only collinear aliased pairs (kernel zero, so the control could not fail: now |q|^2 <= 14,
60 live aliased pairs); the continuum comparison used a random g with a vector part, for
which neither gauge formula is written (0.42 off: now g = 2 (dd - delta lap/3) E + h).

| Test | Prediction (entry 2) | Outcome | Verdict |
|---|---|---|---|
| M1 = R1 | error <= 1e-7 at step 0.01 (expected 4.6e-8); ratio 14 to 18 | 4.56e-8; 16.93; largest at the first sample t = 0.25, 1e-10 at t = 3 | held |
| M2 synthesis against `sf_tt2.Reference` | <= 1e-12 each | scalar 1.2e-15 (seen before the prediction), matter channel 1.6e-15, both sectors 16 and 32 cells (14958 pairs, three degrees of freedom) 2.0e-15 and 1.7e-15, aliased (8 cells, 2671 pairs, 66 aliased, 60 with a kernel) 8.8e-16, kicks off 9.3e-16; control sigma = +1: 3.6e-2 | held |
| M3 = R3 gauge maps per wave vector | Poisson G1, 91 against `poisson_terms` <= 1e-12; flat F1, F2 against the mesh evaluation <= 1e-12; continuum: G1 + (F.1) = literal (E.8), F1 = F2 <= 1e-12; exact time shift: 0 | 2.6e-15 to 4.2e-15; 2.9e-15 to 6.3e-15; 2.2e-15, 2.9e-15 (and G1 = 91: 2.1e-15); 4.8e-16; -P[u g] 1.1e-15 to 3.4e-15 | held |
| M3 band between the lattice forms, both sectors | 3e-3 to 1 of the gauge term at 16 cells, 4e-6 to 4e-3 at 32 cells | Poisson (G1 against 91) 3.2e-6 and 9.0e-8; flat (F1 against F2) 3.3e-7 and 3.8e-12; scalar sector, 16 cells: 1.9e-4 and 4.5e-5 | FAILED AS WRITTEN, by three to six orders: with both sectors the gauge terms are scalar x tensor and tensor x tensor products in which no derivative moves between the forms; my range was the predecessor's row for two scalar plane waves |
| M4 Wick mean, 4000 draws | largest abs z <= 4 | 1.90 | held |
| M4 exact variance (E.7) | sample/formula in [0.75, 1.33] every shell | 0.940 to 1.020 | held |
| M4 Gaussian part alone | short by > 10 per cent on at least half of the shells | on all eight: the Gaussian share of the variance is 0.18 to 0.49 | held |
| M4 controls | half: factor 2.00, abs z > 10; coherent: abs z > 4 on at least half | 1.98, smallest abs z 83; all eight shells (coherent over mean 1.34 to 3.60) | both fail, as they must |
| R2, seed mean within 3 s.e. | at least 13 of 14 shells at t = 0.98, 1.96, 2.95, both decks | 14 of 14 at every time, both decks; largest abs z 1.44, 1.88, 1.48 (SR32) and 1.47, 1.71, 1.67 (US32) | held (the specification's 90 per cent: 100) |
| R2 (i) per seed and wave vector | d <= 1e-3; synthesised seed mean within 2e-3 of the measured per shell | d 1.0e-4 to 4.3e-4 (SR32), 6.4e-5 to 2.9e-4 (US32); seed-mean ratio 0.99971 to 1.00004 at t >= 1.96, but 0.99356 to 1.00028 (SR32) and 0.99873 to 1.00022 (US32) at t = 0.98 | d held; the 2e-3 FAILED AS WRITTEN at t = 0.98 (6.4e-3 on the shell with the least power, 1.8e-29: [JUDGEMENT] rounding of the run), held from t = 1.96 |
| R2 (ii) eight-seed scatter | seed variance over (E.7), mean over the shells, in [0.6, 1.6] | 1.13, 0.99, 1.13 (SR32); 1.20, 0.98, 1.06 (US32); over the Gaussian part alone 5.4, 2.9, 2.6 and 5.9, 3.2, 2.9 | held; the connected part is most of the variance |
| R2 (iii) controls against the runs | half: fewer than 7 of 14 within 3 s.e. at t = 2.95; coherent: fewer than 13 | half: 1, 0, 0 (SR32) and 1, 0, 0 (US32) of 14; coherent: 8, 3, 2 and 9, 4, 3 | both fail, as they must |

So R1, R2, R3 hold. One member's shell power scatters about the mean by 0.20 (48 wave
vectors) to 0.71 (shell 1) of it at t = 2.95, of which the Gaussian estimate gives 0.14
to 0.45: eight seeds fix the mean to 7 to 25 per cent a shell. Sizes at t = 2.95, 32 cells,
|n|^2 <= 16 (mean power over the code's P[g2]; runs cf58ab3, 79358bb): matter term alone
0.963 to 1.023 (SR32), 0.955 to 1.047 (US32); "dec" 0.954 to 1.048, 0.955 to 1.096;
Poisson 0.991 to 1.075, 0.993 to 1.150; flat within 2e-3 of Poisson; the physical metric
in the code's gauge (syn) 1.03 down to 0.74 (SR32) and 0.66 (US32); power of the geometric
terms alone ("rest") 1e-4 to 8e-4 and 2e-4 to 2.8e-3 of the code's. Band between the
lattice forms in the MEAN POWER: Poisson at most 1.0e-4 (SR32) and 6.9e-5 (US32), flat at
most 3.5e-8. Leak: symbol factor per shell 0 (axes, diagonals) to 5.8e-5 (|n|^2 = 14);
with the u2 measured in the eight pairs (even chi) the leak's response is at most 2.7e-6
(SR32) and 1.4e-5 (US32) of X in rms per shell.

R5, what the reference is compared with (the calculation is run and its number written
here, entry 4, BEFORE the reference runs on an F6 deck). Deck: Track E's
`future/round2/inputs/fs128_tensor.athinput` turned to the scalar sector at 32 cells
(`noise_mode_scale = 1`, `noise_tensor = false`, the three scalar kicks false, `noise_nmax2`
= 225, mode file `modes_fs_n4096.txt`), window at |n| = 12 (Track E's F6 values for 32
cells, sigma = 30.674, sharpness 2.5133) and at |n| = 6 (sigma = 15.337, sharpness
1.2566: the same width in k). Emission integral: for every pair k1 + k2 = q of the mode
set, the de Sitter response at late time of a massless field in its Bunch-Davies state at
t = 0, I = int_{eta*}^{0} d eta G_q(0, eta) Q_k1 Q_k2, G_q = -u2(q eta)/(q^3 eta^2), times
the window of each mode and the TT projection of q(k1) q(k2). For sub-horizon pairs the
integrand oscillates and I is its boundary term at eta*: every such pair adds the same
power in the continuum, so the continuum's shell power grows as the NUMBER of modes
below the cut (k_w^3: a factor near 8 for a doubled window, the divergence the paper
names at its L689 [as read by Track E]); on the mesh the source carries the
first-difference symbol, which is 0.59 of k at three quarters of the Nyquist wave number,
so a mode there adds about 0.59^4/0.87 = 0.14 of a continuum mode: I expect a factor well
below 8. The number: from the script `r5_predict.py` (discrete sum over the mode set,
analytic mode functions with the mesh's frequencies and symbols, no Runge-Kutta, no
metric terms).
Prediction for an AthenaK sign pair of that deck (window at 12, 32 cells, to t = 2,
seed of the deck), not yet run: both members exit 0 with the three kicks off; the even
TT part at seven wave vectors |q|^2 <= 4 agrees with the synthesis from the pair
responses, d <= 1e-2 at every dump from t = 0.4 [d > 5e-2; a refusal of the deck by the
code].

## Entry 4 (10:44): the number R5 is compared with, before the reference runs on an F6 deck

Run core-20261202-184259-f345b9c (`r5_predict.py`; the discrete emission integral of
entry 3 over the mode set |n|^2 <= 225 of 32 cells, both windows): shell-1 power with
the window at |n| = 12 over that with the window at 6: **9.74** with the mesh's symbols,
11.00 with continuum symbols; shells 2, 3, 4 (one wave vector each): 9.24, 2.88, 8.50.
My expectation of entry 3 ("well below 8") is contradicted by my own calculation before
any reference ran: the window at 6 with sharpness 1.26 is a soft power law, W = 1/(1 +
(k/k_w)^2.5), that already removes power below k_w, and most modes at |n| = 12 lie off the
axes, where the first difference is 0.97 of k, not 0.59. On record as a wrong estimate.
PREDICTION R5: the ensemble-mean reference on `problems/scalar/f6_scalar.athinput` (32
cells, kicks off) at t = 4 (shell 1 at q/(aH) = 0.05, frozen) gives a shell-1 power ratio
between the two windows of 9.7, held within 15 per cent (8.3 to 11.2) for the code's
gauge, the flat gauge and "dec" alike; refuted outside 25 per cent (7.3 to 12.7). The
estimate leaves out the metric terms (eps1 = 0.005), the W' part of the slice, the
departure of the mode functions from massless de Sitter ones and the time stepping.
Shell 3 at 2.9 against 9.2 and 8.5 on its neighbours is a feature I cannot explain
before the run: if the reference gives about 9 there, the estimate is wrong for the body
diagonal; if it gives about 3, it is a property of the lattice sum.

## Entry 5 (10:51): R4 holds; R5 FAILED as predicted, and a diagnosis to be tested

R4 (run core-20261202-184537-fa6c1a3, `fig/fig_r4.png`): backgrounds A (the deck, eps1* =
0.011107) and B (eps1* = 0.0027768, mode file made in the run), 11793 pairs each. Ratio of
eps1: 4.07, 4.13, 4.20 at t = 0.98, 1.96, 2.95. r(A)/r(B) over the 14 shells: 3.88 to
4.15, 3.98 to 4.15, 3.97 to 4.08 (code's gauge); 3.96 to 4.13, 3.92 to 4.21, 3.89 to 4.05
(flat gauge). Every shell inside 3.6 to 4.4: HELD (my narrower "4.0 to 4.25" missed by
up to 0.11 at the low end). Sizes: metric terms over the gradient-stress term, rms, at t
= 2.95: 0.011 to 0.028 (A, code's gauge), 0.016 to 0.034 (A, flat gauge); at t = 0.98 up
to 0.41 and 0.53.

R5 (runs core-20261202-184455-1c32620, window at 12, and -184458-363ad4e, window at 6;
26119 pairs each, one aliased; 271 s): shell-1 power at t = 3.99: 2.1819e-8 against
7.5815e-10, a ratio of **28.8** (shells 2, 3, 4: 30.0, 30.2, 32.8; the same within 1e-3
for the code's gauge, the flat gauge, "dec" and the matter term). Predicted 9.74, refuted
outside 7.3 to 12.7: THE PREDICTION FAILED by a factor 3. Shell 3 is like its neighbours:
the 2.9 of the estimate was the estimate's.
What I think is wrong with the estimate, to be tested before it is named a cause
[JUDGEMENT]: a run is one CLASSICAL realisation, f = sum over the hemisphere of a_k T_k
exp(i k.x) + c.c.; a pair k1 + k2 = q with q small has k2 near -k1, in the other
hemisphere, so its kernel is T_k1 conj(T_-k2): the DIFFERENCE frequency, a slowly
varying source that the Green's function does not average away. My estimate took the
product of two positive-frequency mode functions for every pair, as the vacuum
expectation value of the quantum calculation does (the emission of two quanta; the sum
frequency, suppressed by 1/(k1 + k2)^2). With the equal-time weight k^4 |Q|^4 ~ k^2 per
mode the classical sum grows as k_w^5: 2^5 = 32.
TEST (prediction now, run next): `r5_predict.py --statistics classical`, the same
discrete sum with the conjugate mode function for the modes of the negative hemisphere,
gives shell-1 28.8 within 15 per cent (24.5 to 33.1) and shells 2, 3, 4 within 20 per
cent of 30.0, 30.2, 32.8. Refuted if it stays near 10 or leaves these ranges: then the
diagnosis is wrong and R5 stays unexplained.

## Entry 6 (10:55): the F6 pair against the synthesis FAILED as predicted; amplitude test

Runs: pair core-20261202-184025-dd3007a (F6P, F6M exit 0 with the three kicks off, 260 s
each: that clause held), reading core-20261202-184807-c66c360 (45 000 pairs, 7 wave
vectors). d(even TT of the pair, synthesis with the seed's draws): 1.8e-3 at t = 0.40,
3.1e-2 at 1.21, 5.4e-2 at 1.61, 7.3e-2 at 2.02; correlation 0.999999 falling to 0.9974.
Predicted d <= 1e-2, refuted above 5e-2: FAILED from t = 1.6. The matter term alone
gives the same d to three digits: the geometric terms are not what is missing.
What it could be: (a) the run is not perturbative at this amplitude: the even TT field
is 1.1e-5 a mode (the kick decks: 1e-14), so the first order is some 3e-3 a mode summed
over 7000 modes to three quarters of the Nyquist wave number, and the fourth order,
which the even part of a sign pair keeps, may be several per cent of the second; (b) a
defect of the kicks-off path of the reference that grows in time. They differ in their
dependence on the amplitude. TEST (prediction now): the same pair at `noise_mode_scale`
= +0.1, -0.1. If (a): the fourth order falls by 100 relative to the second, d <= 1e-3 at
every dump from t = 0.4 to 2.0 (the even field is then 1e-7 a mode, far above rounding).
If (b): d stays at 3e-2 to 7e-2. Refuted as (a) by any d above 5e-3.

## Entry 7 (11:01): R5's diagnosis held; a claim of entry 1 is WRONG (orbit invariance)

R5 diagnosis (run core-20261202-185046-32c4a8a): the emission sum with the mode
functions of one classical realisation gives 29.06 (shell 1), 30.06, 30.09, 32.35 against
the reference's 28.78, 29.96, 30.22, 32.77: within 1.3 per cent, predicted within 15 and
20. HELD: the difference-frequency kernel of a classical realisation is named as the
cause of the factor 3 between R5 and the quantum emission integral.

A WRONG CLAIM OF MINE, found by the example (run core-20261202-185813-9aa4a27; a first
run of it, -185801-635c3d3, failed on its import path): with one wave vector per lattice
orbit the shell-1 mean at t = 0.98 is 2.5430e-26, with the hemisphere 2.5501e-26
(cf58ab3). Entry 1 (1.4) says tr m_q depends on the orbit alone. It does not: in the
stored hemisphere run the three axes of shell 1 give 2.0237e-27, 2.0298e-27, 2.0344e-27
per wave vector, and the spread within an orbit is 0.5 to 0.7 per cent on every shell.
What I think breaks the lattice symmetry [JUDGEMENT, to be tested]: the code attaches ONE
complex draw to a pair +-k, with the complex mode function T_k on the wave vector of the
hemisphere (n_x > 0, ...) and its conjugate on the other, f = a T_k(t) exp(i k.x) + c.c.
While T_k rotates in phase (before the mode freezes) this is a wave TRAVELLING towards
+k: every mode of a realisation travels into the same hemisphere. Parity leaves each
|X_q|^2 unchanged (X_-q = conj X_q), but a permutation of the axes maps half of the
hemisphere into the other one, and the image is not a member of the ensemble. Frozen
modes (constant phase) are symmetric, so the kick decks, which inject at horizon
crossing, break it at the half per cent level; a deck with sub-horizon modes on its
slice (F6) should break it strongly.
TEST (prediction now): the 16-cell case of the unit tests (nmax2 = 9, 12 steps) with the
mode functions of the mode file made REAL (imaginary parts of R and dR/dtau dropped: the
phase of every mode function is then constant up to the real linear system's own
evolution, a standing wave). If the diagnosis is right the spread of tr m_q within every
orbit falls from 6e-3 to below 1e-9. If it stays at 1e-3 or more, the asymmetry is in my
pair sum (a bug) and every mean of this session is in doubt by that much. Second
prediction: on the F6 deck (32 cells, window at 12) the three axes of shell 1 differ by
more than 5 per cent at t = 1 (the reading of the pair gave a three-axis mean of
2.55e-8 at t = 2.02 against 2.37e-8 for (1,0,0) alone at t = 2.00).
Consequences if it holds: `which = "orbit"` is an approximation (its error to be measured
from the stored hemisphere runs), R4 and R5 are statements about the orbit
representatives, and the F6 form as the code initialises it is not the isotropic vacuum:
to be told to Track E and the orchestrator.

## Entry 8 (11:04): outcomes of the amplitude test and of the anisotropy test; a test against runs

F6 amplitude test (pair core-20261202-185330-0c06855 at scale 0.1, reading
core-20261202-185754-5a1cbbb, `fig/fig_f6_tenth.png`): d = 1.76e-5, 1.1e-4, 3.07e-4,
5.38e-4, 7.31e-4 at t = 0.40 to 2.02, against 1.8e-3 to 7.31e-2 at scale 1: one hundredth
at every dump, correlation 0.9999997 or better. Predicted d <= 1e-3 if the departure is
the fourth order of the run: HELD. So the kicks-off path of the reference agrees with
AthenaK to 7e-4 at a tenth of the amplitude, and what remains scales as the amplitude
squared; at scale 1 the F6 run at this H*/Mpl is not perturbative beyond a few per cent
(fourth order 7 per cent of the second at t = 2 and growing).

Anisotropy (run core-20261202-190130-3b6cd43, `fig/fig_aniso.png`): 16 cells, complex mode
functions: spread of tr m_q within an orbit 5.9e-3 to 1.0e-2; with the real parts of the
mode functions alone: 0 to 8.2e-16. Predicted below 1e-9: HELD. The pair sum is
symmetric; the asymmetry is in the ensemble: one draw per pair +-k with a complex mode
function is a travelling wave, and all of them travel into the hemisphere of the mode
set. F6 deck, 32 cells, t = 1: the three axes of shell 1 at 0.926, 1.035, 1.039 of their
mean (x lowest), the six face diagonals of shell 2 at 0.967 to 1.043: predicted more
than 5 per cent, HELD (11). Error of `which = "orbit"` for a shell mean, from the stored
hemisphere runs: -0.8 to -0.1 per cent at t = 1.96 and 2.95 on both decks, -0.5 to +1.0
(slow roll) and up to +3.1 (inflection) at t = 0.98, up to +2.9 and +5.0 at t = 0.49.
CORRECTIONS that follow: entry 1 (1.4) "invariant under the 48 lattice symmetries" is
wrong: exact are only q -> -q; "orbit" is an approximation with the errors above; R4 (a
ratio of ratios on the same representatives) and R5 (q = (1,0,0), (1,1,0), (1,1,1),
(2,0,0); the classical emission sum used the same wave vectors) are statements about
those wave vectors, not about shell means: the F6 shell-1 mean is 1/0.926 times the
x-axis value at t = 1.

A consequence that RUNS can refute (prediction now): a travelling wave carries momentum.
The box mean of Pi D_a phi of ONE run is, at second order, sum over the hemisphere of
|a_k|^2 2 q_a(k) Im[T^P_k conj(T^f_k)], with no dependence on the phases of the draws
(so it needs no sign partner and does not average out), and since every k of the
hemisphere has q_x >= 0 the x component adds up while y and z get contributions from the
planes n_x = 0 and n_x = n_y = 0 alone. Predicted for the members of R2 (dumps at t =
0.98, 1.96, 2.95; D_a the first difference of the code) and for the F6 pair at scale
0.1: the measured box mean of Pi D_x phi equals that sum with the seed's |a_k|^2 within
1e-3 (kick decks) and 1e-2 (F6); it is NOT zero: more than 20 standard deviations of the
seed scatter away from zero; |y| and |z| below a third of |x| in the ensemble mean.
Refuted if the measured mean is consistent with zero or differs from the sum by more
than 5 per cent. If it holds, every run of these decks has a homogeneous momentum
density 8 pi <S_x> that no solution of the momentum constraint on a torus can carry:
to be told to Track E (its momentum-constraint residuals) and the orchestrator.

## Entry 9 (11:04): the net momentum of single runs; cost; what is delivered and what is open

Net momentum (run core-20261202-190315-8a0d5fc, `fig/fig_momentum.png`): the box mean of
Pi D_x phi in single dumps against sum_k |a_k|^2 2 q_x Im[T^P_k conj(T^f_k)] with the
seed's draws: six members of R2 (two decks, three seeds, both signs of one) at t = 0.98,
1.96, 2.95: equal within 6e-9 to 6e-7; F6 pair at scale 0.1: 1.3e-5 to 2.8e-5; at scale 1:
1.1e-3 to 2.4e-3 (its fourth order). Predicted 1e-3 and 1e-2: HELD by four orders. Not
zero: ensemble mean of the x component 24 and 27 standard deviations from zero at t =
1.96 and 2.95 and 63 in the F6 form; at t = 0.98 only 5 to 6: "more than 20" FAILED AS
WRITTEN at that time. y/x = 0.34, 0.13, 0.105: "below a third" FAILED AS WRITTEN at t =
0.98 (0.339, 0.342), held later; z/x 0.10 to 0.011. The sign-flipped member has the same
momentum to nine digits: it is even in the amplitudes. So the travelling-wave reading of
the ensemble is verified against AthenaK, not only against my own sums.

Cost (run core-20261202-185254-59198bb, `fig/fig_cost.png`): 5.0e-5 s a pair and step
with all terms at 32 cells and 4.9e-5 at 64 cells (predicted 4.4e-5, independent of N:
held within 14 per cent), 3.4e-6 for the matter and decoupling channels alone; pair
counts and the table for 128 and 256 cells in the interface text, section 8. A cut on
the whole product set is not accurate (|k|^2 <= 16 of 64 keeps 47 to 98.5 per cent of the
power); the geometric terms alone on a cut cost 4.2e-3 (|k|^2 <= 16) to 6.9e-4 (49).

Unit tests on the final module (docstrings changed after 99120bb): run
core-20261202-190456-a3aea35, 48 checks, none of the judged ones failed.

DELIVERED: `python/nrpic/sf_tt2_mean.py`; unit tests `t_mean_unit.py` (48 checks);
interface text `tracks/core/interfaces/tt_second_order_mean.md` (its own file); example
`analysis/tt2_ensemble/example.py`; example deck of the F6 form
`problems/scalar/f6_scalar.athinput` with `f6_scalar_modes.txt`; scripts and ten figures
under `analysis/tt2_ensemble/`; `scratch/core/exe/core_tt2-ensemble/` (links to the
release executables, READY, COMMIT, SHA256SUMS); posts to E-stoch-inf and orch.
Shared files touched: none outside these new files (`sf_tt2.py` and `tt_second_order.md`
are the copies of `origin/core/defects`, unchanged since).

Tests of the specification: R1 held; R2 held (14 of 14 shells, both decks, three times);
R3 held (the maps to 6e-15; my predicted BAND failed, the bands are far smaller); R4
held; R5 FAILED as I predicted it (28.8 against 9.7) and is explained by a test that
could have failed (29.1): a classical realisation has the difference-frequency kernel.
Predictions of mine that failed as written, all on record above: the lattice band (M3),
the 2e-3 of the synthesised seed mean at t = 0.98, R5, the F6 pair at full amplitude,
the orbit invariance (a wrong claim, not a prediction), two clauses of the momentum test
at t = 0.98.

OPEN, for whoever continues (no memory assumed):
1. The ensemble mean of the stencil leak of u2: needs the second-order scalar sector per
   pair (entry 1, 1.8). The measured leak is at most 1.4e-5 of X on |n|^2 <= 16.
2. The isotropic (two draws per pair) ensemble as an option of the reference, and the
   question whether the papers prescribe one draw or two: for kb and Track E; if two,
   it is a change of `athenak/src/scalar_field/` (slice and kicks) for core to rule on,
   since every run of these decks has the net momentum of entry 8.
3. No ensemble of seeds with the tensor sources, no mesh but 32 cells against runs, no
   production mesh, no table potential, no second-agent check.
4. `which = "orbit"` should be replaced by the true symmetry classes (q -> -q only is
   exact) or kept with its measured error; the F6 form needs the hemisphere.
5. Speed for the F6 form at 128 and 256 cells: skip the amplitudes of the geometric
   fields outside the cut (interface text, section 8).
No run of this session is left running; no card entry was made.

## Entry 10 (11:09): R5 for the shell MEAN (three axes), since the ensemble is not isotropic

Pushed at 11:07 (52464456c). One loose end that costs ten minutes: R5 as the
specification words it is about "the shell-1 power", and my runs took the wave vector
(1,0,0) alone, which entry 8 shows is 7 per cent below the mean of the three axes at t =
1. Prediction, before either run: the classical emission sum of `r5_predict.py
--statistics classical` over the three axes (its number is produced first and written
here before the reference runs) and the reference with the hemisphere of shell 1 agree
on the ratio of the shell means between the two windows within 5 per cent, and on the
three axes over their mean within 0.02 each (the estimate has no metric terms and
analytic mode functions). Refuted outside 15 per cent or 0.05.
The estimate's number (run core-20261202-190817-6e12701, before the reference runs with
the hemisphere): ratio of the shell-1 means between the windows **27.66**; the three
axes over their mean, window at 12: 0.9241, 1.0356, 1.0402. (The reference's axes at t =
1 are already known from the anisotropy run: 0.926, 1.035, 1.039; its RATIO of shell
means is not.)

Outcome (runs core-20261202-191356-f02e7a8, window at 12, and -191358-cb9eadb, window at
6; the hemisphere of shell 1, 20154 pairs each, 224 s): mean Delta_tt of shell 1 at t =
3.99: 2.3600e-8 against 8.5943e-10, ratio **27.46** (27.48 at t = 1; the same within 2e-4
for the flat gauge and "dec"). Estimate 27.66: 0.7 per cent apart, predicted within 5:
HELD. The three axes over their mean, window at 12: 0.9245 (x), 1.0354 (y), 1.0400 (z)
against the estimate's 0.9241, 1.0356, 1.0402: within 4e-4, predicted within 0.02: HELD.
Window at 6: 0.882, 1.052, 1.066. Per axis the ratio between the windows is 28.78 (x),
27.02 (y), 26.80 (z): the 28.8 of entry 5 was the x axis. So R5 in the specification's
words: doubling the window wave number raises the shell-1 power by 27.5, the emission
integral of the quantum calculation says 9.7, and the sum over the pairs of one
classical realisation says 27.7.

Also made precise in the interface text (section 7a item 4) after the posts were sent:
"a homogeneous momentum density has no solution of the momentum constraint on a torus"
is too short. At second order the box mean of the momentum constraint holds no
second-order field (its linear operator is a divergence), so no completion of the slice
or of the kicks can balance 8 pi <S_x>; what stands against it is the box mean of the
quadratic geometric terms, of relative order eps1 and not computed here. A correcting
message goes to both recipients.

## Entry 11 (11:19): both sectors against a run (three degrees of freedom), prediction

Not asked by the specification, but the module claims both sectors and so far only its
equality with the per-realisation reference shows it (M2, 2e-15). The predecessor's pair
with the tensor sources exists (run core-20261202-135213-51a76ea: UT32P, UT32M, the
inflection deck, 32 cells, both scales flipped). Test: the even TT part of that pair at
seven wave vectors |q|^2 <= 4 against the synthesis from the pair responses of the three
degrees of freedom (R, +, x) with the seed's draws, at the dumps t = 0.49, 0.98, 1.96,
2.95. Prediction: d <= 1e-3 at every one (the predecessor's reference: 1.8e-5 to 8.4e-5
on |n|^2 <= 16); the matter term alone misses by more than 1 (tensor x tensor terms
carry the field). Refuted by d > 1e-2.

Outcome (run core-20261202-191936-12df2ff, 57876 pairs of the degrees of freedom R, +, x,
`fig/fig_ut32.png`): d = 1.6e-5, 1.4e-5, 7.6e-6, 1.0e-5 at t = 0.49, 0.98, 1.96, 2.95,
correlation 1.00000000; the matter term alone misses by 3.2, 2.2, 1.8, 1.7. Both
predictions HELD. So the three-degree-of-freedom pair sum is verified against AthenaK on
one pair, one seed, seven wave vectors; an ensemble of seeds with tensors is still not
run. Mean shell-1 power with both sectors at t = 2.95 (three axes): 1.62e-24, fourteen
times the scalar sector's 1.13e-25 on the slow-roll deck and about six times the 2.8e-25
of the inflection deck's own scalar sector (79358bb).
Unit tests: seven refusals and one acceptance added (M5: noise levels 1 and 2, a mixed
kick, two fields, a lapse, the mesh mode equation, a kick set beyond the mesh; the three
kicks off accepted); rerun on the final module: run core-20261202-192234-f5157f9, 56
checks, none of the judged ones failed.

## Entry 12 (11:24): state at the end of the session, for a reader with no memory

Branch `core/tt2-ensemble` (worktree `wt/core-s4`), pushed. Everything of entry 9
("DELIVERED", "OPEN") stands, with these additions since: R5 for the shell mean (entry
10: 27.5; classical emission sum 27.7), both sectors against one pair of runs (entry 11:
1.6e-5), refusal checks in the unit tests, two correcting messages to E-stoch-inf and
orch (the R5 number; the momentum-constraint sentence). Messages posted:
`tracks/core/outbox/20261202T190728Z__to-E-stoch-inf__tt2-ensemble-mean-reference.md`,
`...__to-orch__tt2-ensemble-closed-three-findings.md`, and the two
`...tt2-ensemble-two-corrections.md`. Published: `scratch/core/exe/core_tt2-ensemble/`.
No run is left running; no card entry; nothing deleted. Disk: `tracks/core/DISK-tt2-ensemble.md`.
Run next (whoever takes the open items): `python3
tracks/core/analysis/tt2_ensemble/t_mean_unit.py OUT` (56 checks, 45 s), then entry 9's
list; the first decision is not core's alone: one draw or two per pair +-k (entry 8).
