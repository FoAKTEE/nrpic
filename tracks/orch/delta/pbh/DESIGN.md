# Design: the abundance of primordial black holes from inflation, computed with numerical relativity

Written 2026-12-04 on Delta (login node `dt-login04`, clone `/work/hdd/bfvt/hwang57/nrpic`, branch
`delta/port`) by the design session, for a reader with no memory of the conversation that ordered it.
Nothing was run for this document except a few seconds of arithmetic on the login node (section 12).
It is a design: it contains no result. The user's goal, in their words (2026-12-04): "We want to make
the world's first numerical relativity simulation for primordial black hole abundance! This is a purely
inflation problem." Production on Delta, A100 (40 GB) and H200 (141 GB) cards only, double precision,
never A40; tests on the one-hour interactive partitions, production in 48-hour batch jobs; a working
paper kept in git.

Labels on every statement: [VERIFIED] read in this repository at the path given (a file of this clone,
or of another branch through `git show <branch>:<path>`), or a registered run id quoted from such a
file; [BACKGROUND] standard physics, not checked at a source here; [JUDGEMENT]; [TO VERIFY] must be
checked at a source or by a run before it is relied on; [ESTIMATE] a number scaled or computed here,
to be re-measured. Literature: [ABSTRACT] = confirmed today from an arXiv abstract or search result;
anything about a paper's content beyond that is [TO VERIFY] and from memory. Abbreviations:
NR = numerical relativity, USR = ultra slow roll, PBH = primordial black hole, CV = collective
variable, IS = importance sampling, E: = `git show origin/track/E-stoch-inf:tracks/E-stoch-inf/`.

Paper A = arXiv:2401.08530 (Launay, Rigopoulos, Shellard, "Stochastic Inflation in General Relativity")
[ABSTRACT]; paper B = arXiv:2512.14649 (same authors, "Stochastic Inflation in Numerical Relativity",
Phys. Rev. D 113, 123515) [ABSTRACT]. Their sources are not in the clone and are never committed.

## 0. The design in one screen

1. **Claim aimed at** (section 1): the mass fraction beta(M) of PBHs for a stated single-field USR
   model, from ensembles of 3+1 full-GR simulations (Z4c, constraints monitored) of the inflationary
   stage with the stochastic sources of papers A and B, with exactly weighted rare-event sampling,
   read as the non-linear curvature perturbation zeta on a late slice and passed through the
   compaction function and published radiation-era collapse thresholds. The collapse itself is NOT
   simulated (limit 3 of the plan). The headline number is the ratio beta_NR / beta_(delta N) at
   matched model, band and threshold, with its error; a null result (ratio consistent with 1) is a
   result.
2. **Observable chain** (section 2): dump at N_f -> zeta(x) = -(1/2) ln(chi/<chi>) + Delta N_bg(phi, Pi, K)
   - mean (the G3 reader of Track E, tests Z0 to Z2) -> peaks -> angular mean zeta_bar(r) ->
   C(r) = (2/3)[1 - (1 + r zeta_bar')^2] and its volume average -> threshold -> mass by critical
   scaling -> weighted sum.
3. **Rare events** (section 3): the noise of a run is a FINITE set of frozen Gaussian amplitudes
   (one or two complex numbers per wave vector, drawn once) [VERIFIED `coord/INTERFACES/scalar_field.md`
   7.1, 7.3; `noise_draws.md` 2]. So the linear compaction at a point is an exactly Gaussian linear
   functional nu of the draws; we draw nu from a chosen density g (strata in the tail), keep the
   orthogonal part of the draws untouched (Hoffman-Ribak), and weight each box by the translation
   mixture w = [ mean_x g(nu_x)/phi(nu_x) ]^-1. Exact (it estimates E_p[F ; S], S = "some centre has nu_x
   in the support of g": section 14), bounded weights. One small
   source item (S6: a per-shell shift of the amplitudes).
4. **Consequence for the machine**: with IS a box needs ONE patch, not many. 128^3 and 256^3 members
   on one A100 (8 GB at 256^3) carry the whole program; release `core-v0.14` (several ranks) is needed
   only for one convergence leg. Budget about 1450 of the 3918 card-hours (section 6).
5. **First runs**: analysis tests on analytic fields (processors); then S6 and its tests; then V2/V3
   (IS against exact Gaussian and against one-patch stochastic delta N in paper B's inflection model,
   128^3, about 60 card-hours); then the pilot on the reconstructed model "Case I" at three amplitudes.

## 1. The claim

### 1.1 What is computed in full general relativity, and what is not

Computed in the code (release `core-v0.13`, table "What exists" of `CLAUDE.md`) [VERIFIED there]:

- the Einstein equations in the Z4c formulation with a minimally coupled scalar field in a periodic
  box, geodesic slicing (alpha = 1, beta = 0) as paper B, both constraints recorded
  (`<basename>.sf.con.hst`);
- the stochastic sources of papers A and B: every mode enters at k = sigma a H through a window, on
  the initial slice (`<problem> id = stochastic`) and as kicks on Pi, Khat, At_ij
  (`noise = mukhanov_sasaki`), with mode functions integrated in lockstep on the background (level 0)
  or on box means (level 1); two draws per pair of wave vectors (`noise_draws = independent`,
  finding F1); kicks consistent with the constraints at second order (`noise_kick_consistent`);
- after a mode is injected its whole evolution is non-linear and relativistic: gradients, shear,
  the momentum constraint, mode coupling through the USR phase. This is what the separate-universe
  (delta N) calculations do not have.

NOT computed in the code, stated in the paper as such:

1. **The collapse.** PBHs form when the peak re-enters the Hubble radius in the radiation era, long
   after inflation. The code has no reheating and no radiation era that this program has tested
   [VERIFIED `coord/PLAN-cluster-stochastic-inflation.md` section 3, limit 3]. Collapse enters through
   published thresholds on the compaction function and the critical-scaling mass law (section 2.5),
   which come from other groups' radiation-era NR simulations of spherical collapse [BACKGROUND].
2. **The rest of inflation.** The run ends a few e-folds after the band has frozen, not at the end of
   inflation. zeta is taken as conserved from N_f to re-entry (single field on the attractor, no later
   feature, instant reheating) [BACKGROUND assumption, stated].
3. **The quantum-to-classical step.** The amplitude each mode is injected with is that of LINEAR mode
   functions on the homogeneous background; non-linearity before Hubble crossing and loops are absent
   (finding F2: the formalism is first order in the noise; second-order quantities are fixed only
   after choices) [VERIFIED plan section 2, F2].
4. **Modes outside the box** (longer than L, shorter than the band cut) and their coupling.

### 1.2 The strongest defensible claim, and the fallbacks

- **Claim A (aim).** "For the single-field USR model M (stated potential), with peak tree-level power
  P_max in {..}, we compute the PBH mass fraction beta(M) from N_ens importance-sampled full-GR
  simulations of the inflationary stage with stochastic sources. beta_NR = .. (+-.. stat) (+-.. syst
  from threshold, band, mesh, second-order completion). The ratio to stochastic delta N of the same
  band is ..; to the Gaussian peak estimate ..." To our knowledge the first abundance obtained from
  NR of the inflationary stage. What makes the word "first" defensible is three things together:
  (i) the generation of the perturbation is in full GR beyond the separate universe, (ii) an actual
  beta with an error bar that reaches 1e-15 (rare-event sampling with exact weights), (iii) a
  systematics budget measured by runs. It is NOT "an NR simulation of PBH formation from inflation":
  the title and abstract must say "abundance from NR simulations of inflation", never "of collapse".
- **Claim B (fallback 1, what the data give if the systematics are larger than a factor of ten in
  beta).** The NR-to-delta-N ratio of the tail: P(C_bar > c) and P(zeta > z) from NR against one-patch
  stochastic delta N down to 1e-12, with errors; "delta N is confirmed / corrected by x in the
  exponent". No absolute beta.
- **Claim C (fallback 2).** The size of what the first-order stochastic formalism leaves open in the
  tail (F2 carried from the skewness to beta): "the published NR prescription fixes beta only to a
  factor X". A paper on the method's limits.
- **Claim D (fallback 3, method).** Exact conditional sampling for NR stochastic inflation, validated
  against exact Gaussian tails and stochastic delta N. Publishable only with one of A to C.
- **Stretch (not on the critical path, section 7 item S9; radiation route scoped 2026-12-04, section 14 item 11: it
  needs no reheating model beyond "instant" and takes the member's own periodic box as the collapse box).** The collapse in the same code: a model
  whose inflation ends in kination (no reheating needed: the field itself collapses), followed
  through re-entry with a horizon finder; or a radiation fluid through AthenaK's `dyn_grmhd`
  (`athenak/src/dyn_grmhd/`, `athenak/src/eos/ideal_*` exist in the tree [VERIFIED by listing];
  never run by this program). Either would upgrade A to an end-to-end statement. Both are bounded by
  prior work (next section, Joana) and by Track A's open gate.

### 1.3 Prior work that bounds novelty

Each row: what I could confirm today, and what remains from memory.

| Work | What it does | Bound on our claim | Label |
|---|---|---|---|
| arXiv:2401.08530, 2512.14649 (papers A, B) | stochastic sources in ADM/BSSN; NR implementation; slow-roll and inflection-point USR tests; abstract of B names future work on USR and PBH production | the method is theirs; they give no abundance and no rare-event sampling as far as the abstracts say. A later paper by the same group with an abundance would remove "first" | [ABSTRACT]; "no abundance in B" also [VERIFIED] by Track E's reading of the source (E:`future/f1_kernel/README.md` item 4 on what B leaves as future work); a 2026 follow-up with PBHs: none found in one search [TO VERIFY by kb] |
| arXiv:2606.07467 (Launay, "Stochastic scalar-tensor inflation and beyond") | extension to several fields | none on abundance | [ABSTRACT, title and date only] |
| arXiv:2405.10692 (STOLAS; Mizuguchi, Murata, Tada) and arXiv:2603.04850 (hybrid extension) | lattice of separate-universe Langevin patches (stochastic delta N), importance sampling, "estimate the current PBH abundance non-perturbatively" | THE closest prior work: a lattice + IS + abundance, WITHOUT gradients or GR. Our novelty is the dynamics (NR), not the idea of biasing a lattice. Their bias is a sinc profile (E:`langevin/README.md`, lines 870-933 of their source [VERIFIED by Track E]); momentum noise neglected, 64^3 [same] | [ABSTRACT] + [VERIFIED Track E reading] |
| arXiv:2206.11234 (Jackson et al.), arXiv:2410.13683 | importance sampling for one-patch stochastic delta N (PyFPT); noise modelling beyond slow roll | IS in stochastic inflation is established; Track E has its own validated sampler (to P = 3.4e-14 on an exact case, E:`langevin/README.md`) and found a sign misprint in 2206.11234 | [ABSTRACT] + [VERIFIED Track E] |
| arXiv:2312.12911, 2510.09303 (Raatikainen, Rasanen, Tomberg) | compaction function per stochastic patch in USR; "very spiky" profiles; abundance changes by up to 36 orders of magnitude depending on mass range and collapse criterion | the compaction function from stochastic inflation exists (separate universe); their spikiness result is the systematic our gradient-resolving runs can test (section 2.5) | [ABSTRACT] |
| arXiv:2501.05371, 2606.30087 (FOREST; Animali, Auclair, Blachier, Tomberg, Vennin) | compaction function, type I and II, on stochastic trees; mass function; type II can dominate in the quantum regime | same class (separate universe); sets the standard that type II must be treated | [ABSTRACT] |
| arXiv:2410.23942, 2506.11795, 2604.03628 (Caravano, Franciolini, Renaux-Petel) | lattice simulations of USR WITHOUT gravity; II builds non-linear 3D zeta maps by delta N on lattice output and reports a strengthened positive tail "relevant for PBH abundances"; III induced waves | non-perturbative zeta maps with gradients exist without metric perturbations. Whether II quotes a beta: [TO VERIFY by kb]. Our models in section 4 are theirs, reconstructed by Track E | [ABSTRACT]; set-up details [VERIFIED Track E, E:`future/sigw_prep/README.md`] |
| arXiv:2306.09990 (Escriva, Atal, Garriga), arXiv:2512.04986 | trapped vacuum bubbles behind a barrier as a second PBH channel; bubble channel dominates for large non-Gaussianity | members whose field never passes the feature are a known channel, not a failure (section 2.6) | [ABSTRACT, partly from talk abstracts] |
| arXiv:2607.20423 (Joana, Phys. Rev. D accepted 2026-11-17, "Primordial black holes forming during kination: the trapped, the overdense, and the void"; spherical); arXiv:2510.11611 (voids); and, distinct, arXiv:2507.19166 (Cheng, Giannadakis, Heurtier, Lim, JCAP 07 (2026) 048, 3D NR of collapse during kination; corrected 2026-12-11, Delta journal entry 51: this row first conflated the two) | NR of a single-field model through slow roll, transient USR and kination; follows individual sub-Hubble fluctuations across the transition and their re-entry and collapse | NR through USR to collapse EXISTS for chosen single fluctuations (no stochastic ensemble, no abundance as far as the abstract says). It bounds the stretch claim; the sentence "first NR simulation of PBH formation from an inflationary feature" is NOT available | [ABSTRACT of the accepted paper via search; author list of 2507.19166 not confirmed] |
| NR and Misner-Sharp simulations of collapse in the radiation era; thresholds: Shibata-Sasaki compaction function; Escriva-Germani-Sheth (arXiv:1907.13311) shape-dependent threshold and universal average 2/5; type II: arXiv:2401.06329, 2411.07648; geometric origin arXiv:2409.05544; arXiv:2304.13284 | what we take as input for the collapse step | we add nothing there | ids of the last five [ABSTRACT, titles]; formulas of section 2.5 from memory [TO VERIFY] |

**Literature check still needed from the knowledge base (it lives on `anta`; post a request, do not
fetch arXiv from Delta — the fetch lock is per machine, `HANDOFF-DELTA.md` section 2):**
(K1) any 2025-2026 paper that quotes a PBH abundance from a simulation with metric perturbations
during inflation (NR or lattice with gravity), including follow-ups of paper B and GRTeclyn/ISTORIz
talks; (K2) STOLAS: the exact bias, estimator and whether f_PBH(M) is quoted; (K3) Caravano et al. II:
whether a beta or a threshold exceedance is quoted, and their tail numbers for Case I; (K4) the
accepted Joana paper: does it estimate an abundance; (K5) the threshold formulas of section 2.5 at
their source lines; (K6) type-II collapse: is the mass law known; (K7) the conversion beta -> f_PBH.
"First" is written into the paper only after K1 to K4 come back, and the user reads the result.

## 2. The observable chain, derived

Conventions of the code [VERIFIED `coord/INTERFACES/scalar_field.md` section 2]: G = c = 1;
gamma_ij = psi^4 gt_ij with psi^-4 = chi^(-4/p), p = `chi_psi_power` (so ln a_loc = (2/p) ln chi;
with p = -4, gamma_ij = gt_ij/chi and ln a_loc = -(1/2) ln chi) [TO VERIFY p in the production
deck; Track E's reader uses -(1/2) ln chi, E:`spec/scope/SCOPE.md` 4d.1]; K = -3H in expansion;
Pi = n^mu d_mu phi.

### 2.1 zeta on the reading slice

[BACKGROUND] The non-linear curvature perturbation is the perturbation of the local number of e-folds
on a uniform-density slice: gamma_ij = a(t)^2 e^{2 zeta} (delta_ij + TT part) there, and zeta is
conserved on super-Hubble scales for adiabatic perturbations.

The run is in geodesic slicing, whose slices are not uniform-density. At the reading time t_f
(e-fold N_f) every band mode is super-Hubble by e^-(N_f - N_entry), so each cell evolves from t_f on
as a homogeneous universe with its own (phi, Pi, H_loc = -K/3) up to gradient terms of relative size
(k_max / a_f H_f)^2 = (n_max e^-(N_f - N*))^2 (with paper B's box, L k_sigma(N*) = 2 pi; 2e-6 for
n_max = 32, N_f - N* = 10) [ESTIMATE]. Moving each cell along its own homogeneous trajectory to a
common field value phi_e multiplies its metric by e^{2 Delta N}. Hence

    zeta(x) = [ -(1/2) ln chi(x) - < . > ] + [ Delta N_bg( phi(x), Pi(x), K(x) ; phi_e ) - < . > ],     (2.1)

Delta N_bg = e-folds of the homogeneous Friedmann-Klein-Gordon system from the cell's state
(phi, dphi/dN = Pi/H_loc) to phi = phi_e. This IS Track E's G3 reader [VERIFIED E:`spec/scope/SCOPE.md`
4d.1 and A3: sign convention zeta = -R^NR at first order, positive zeta = more e-folds = field behind
on the roll; reader tests Z0, Z1, Z2; files E:`g3/zeta_table.py`, E:`g3/zeta_verify/`]. Reuse it;
do not rewrite it. Requirements that are part of the estimator and must be shown by a run:

- phi_e lies on the slow-roll attractor after the feature: d(Delta N_bg)/d Pi at fixed phi is below
  1e-4 of its phi-derivative times the box spread [criterion]. In paper B's model the slice N_f = 13
  was too early for a sigma = 0.01 reference by 3.8 per cent in variance [VERIFIED
  E:`langevin/README.md`]; the end surface there is N* + 15.
- zeta read at two times N_f - 1 and N_f agrees per cell to the gradient estimate above
  (freezing check; costs one more dump).
- The reader is shared with the delta-N reference only in the map Delta N_bg. What NR adds is the
  STATE at N_f. G3 quantified this split for the skewness (the end-surface map carries all but 4.5
  per cent of the local non-Gaussianity [VERIFIED plan section 2, R1]). The same split is reported
  for the tail (section 6, prediction P-3).

Alternative reading, kept as a cross-check and not as the primary [JUDGEMENT]: the curvature of the
constructed slice. With Z = zeta + const and gamma^UD_ij = e^{2Z} gt_ij (gt_ij from the dump),

    R[gamma^UD] = e^{-2Z} ( R[gt] - 4 Dt^2 Z - 2 |Dt Z|^2 ),      flat gt:  R = -2 e^{-2 zeta} ( 2 lap zeta + |grad zeta|^2 ).   (2.2)

### 2.2 The compaction function: derivation

[BACKGROUND, derived here in full so that the code can be checked against it.] Spherical
perturbation on the super-Hubble slice, dl^2 = a^2 e^{2 zeta(r)} (dr^2 + r^2 dOmega^2). Areal radius
R = a r e^{zeta}, dR = a e^{zeta} (1 + r zeta') dr. From (2.2),
R3 = -(2/a^2) e^{-2 zeta} (2 zeta'' + 4 zeta'/r + zeta'^2).

Leading order of the gradient expansion: on a constant-mean-curvature slice the Hamiltonian
constraint R3 + (2/3) K^2 - .. = 16 pi rho gives delta_CMC = R3 / (6 H^2) (16 pi rho_b = 6 H^2). On
the comoving slice, for a fluid with p = w rho, delta_com = f(w) delta_CMC with
f = 3(1 + w)/(5 + 3w) = 2/3 for radiation (equivalently the familiar
delta_com = -(8/9) (aH)^-2 e^{-5 zeta/2} lap e^{zeta/2}, using R3 = -8 a^-2 e^{-5 zeta/2} lap e^{zeta/2}).

Mass excess inside R: dM = 4 pi rho_b Int delta R^2 dR = f (4 pi rho_b / 6H^2) Int R3 R^2 dR
= (f/4) Int R3 R^2 dR, because 8 pi rho_b / 3 = H^2. The integrand is a total derivative:

    R3 R^2 dR/dr = -2a e^{zeta} r^2 (1 + r zeta') (2 zeta'' + 4 zeta'/r + zeta'^2)
                 = -2a d/dr [ e^{zeta} r^2 zeta' (2 + r zeta') ]

(check: d/dr[e^z (2 r^2 z' + r^3 z'^2)] = e^z [4 r z' + 5 r^2 z'^2 + r^3 z'^3 + 2 r^2 z'' + 2 r^3 z' z''],
which is the product on the first line term by term). Therefore

    C(r) := 2 dM / R = (f / 2R) Int_0^R R3 R~^2 dR~ = -f r zeta' (2 + r zeta') = (2/3) [ 1 - (1 + r zeta')^2 ].   (2.3)

a and H have dropped out: C is constant in time while the perturbation is super-Hubble. Useful forms:

    C_l(r) := -(4/3) r zeta'(r)   (linear compaction),    C = C_l - (3/8) C_l^2,    max C = 2/3 at C_l = 4/3.   (2.4)

Type I: C_l < 4/3 everywhere (R monotonic in r). Type II: 1 + r zeta' < 0 somewhere, i.e. C_l > 4/3:
the areal radius has a throat and C DEcreases as the amplitude grows, so thresholds must be applied
to C_l (monotonic in amplitude), not to C.

The middle form of (2.3) is purely geometric (the areal-weighted integral of the Ricci scalar of the
slice) and is the definition for a non-spherical 3-metric: around a point x_p, with A(r) the proper
area of the coordinate sphere, R_A = sqrt(A/4 pi), and <R3>(r) the area-weighted mean on the sphere,

    C_R(x_p; r) = (f / 2 R_A(r)) Int_0^r <R3>(r~) R_A(r~)^2 (dR_A/dr~) dr~ .                                   (2.5)

For conformally flat spherical data (2.5) equals (2.3) identically; on the NR maps the difference
C_R - C[zeta_bar] measures asphericity and the TT part and is reported, not thresholded [JUDGEMENT].

### 2.3 Spherical averaging on the lattice, and the linear kernels

zeta_bar(x_p; r) = angular mean of zeta on the sphere |x - x_p| = r. For a band-limited periodic
field this is exact in Fourier space: the angular mean of e^{i k.x} is j0(kr), so

    zeta_bar(x_p; r) = Sum_k zeta_k e^{i k.x_p} j0(kr),
    C_l(x_p; r)      = Sum_k zeta_k e^{i k.x_p} G(kr),        G(y) = (4/3) y j1(y),                              (2.6)
    Cbar_l(x_p; r)   = (3/r^3) Int_0^r C_l r~^2 dr~ = Sum_k zeta_k e^{i k.x_p} Gbar(kr),   Gbar(y) = 4 j2(y)

(d/dr j0(kr) = -k j1(kr); Int y^3 j1 dy = y^3 j2). So C_l and Cbar_l at ALL centres for one r cost one
FFT pair, with no interpolation onto spheres; the non-linear C follows from (2.4) per centre and
radius. G(kr) equals (4/9)(kr)^2 W_TH(kr), the top-hat-smoothed linear density contrast at horizon
crossing [BACKGROUND], which is the cross-check with the literature's variable.

UV behaviour, which decides the collapse variable [JUDGEMENT, with the arithmetic]: G(y) does not
decay (|G| -> (4/3)|cos y|), so C_l on a sphere receives power from every k up to the band cut. For
a spectrum falling as k^-1 above the peak (Case I, section 4) the part of var(C_l) above k_max is
about (8/9) P_max k_p/k_max: 5 per cent of the variance at k_max = 6.4 k_p, i.e. a factor of about
five in beta at nu = 8 (d ln beta / d ln sigma = nu^2) [ESTIMATE]. Gbar(y) = 4 j2 decays as 1/y, so
var(Cbar_l) converges as k^-3. This is the lattice counterpart of the "spiky compaction" of
arXiv:2312.12911/2510.09303. **Primary collapse variable: the volume-averaged compaction Cbar; the
shell value C with a shape-dependent threshold is the secondary criterion; their difference is a
quoted systematic.**

### 2.4 Peaks and the scale r_m

1. From the zeta map compute Cbar_l(x; r) on a ladder of radii r_j (geometric, ratio 1.1, from 3
   cells to L/4).
2. A candidate is a local maximum of Cbar_l over (x, r) (26 neighbours in x, both neighbours in r);
   sub-cell position and r_m by a quadratic fit. Edge maxima in r (smallest or largest radius) are
   flagged and excluded from beta, counted in a table.
3. At each candidate: the profile zeta_bar(r), C_l(r), C(r) by (2.6) and (2.4) with the centre
   shifted to the sub-cell position (a phase in Fourier space); r_m,shell = innermost maximum of
   C_l(r); type I or II by max C_l against 4/3; the shape parameter
   q = -r_m^2 C''(r_m) / (4 C(r_m) [1 - (3/2) C(r_m)]) [TO VERIFY K5]; C_R by (2.5) on a subset.
4. Cloud-in-cloud: if two accepted candidates overlap (|x_1 - x_2| < max r_m), keep the larger
   r_m [JUDGEMENT; the other choice is run as a variant and the difference quoted].

### 2.5 Threshold and mass

All of this paragraph is input from the collapse literature, from memory, [TO VERIFY K5, K6] before
it enters the paper:

- Averaged criterion (primary): collapse iff Cbar(r_m) >= 2/5, Cbar the volume average of C inside
  r_m weighted in areal radius (Escriva-Germani-Sheth, arXiv:1907.13311). Applied to type I. On the
  lattice: Cbar = (3/R_m^3) Int_0^{R_m} C R^2 dR along the profile of step 3.
- Shell criterion (secondary): collapse iff C(r_m) >= delta_c(q), delta_c(q) = (4/15) e^{-1/q}
  q^{1 - 5/(2q)} / [Gamma(5/2q) - Gamma(5/2q, 1/q)], from 0.4 (q -> 0) to 2/3 (q -> infinity);
  equivalently C_l(r_m) >= C_l,c = (4/3)[1 - sqrt(1 - (3/2) delta_c)] (0.49, 0.67, 0.87 for
  delta_c = 0.4, 0.5, 0.587) [arithmetic VERIFIED section 12].
- Type II (C_l > 4/3 at r_m): counted as collapsing, in a separate column, with the mass set to the
  horizon mass at re-entry of r_m [JUDGEMENT; arXiv:2401.06329 and 2606.30087 say type II collapses
  and can dominate in some regimes, K6]. If the type-II share of beta exceeds 10 per cent the paper
  quotes beta with and without it.
- Mass: M = K M_H(r_m) (X - X_c)^gamma with gamma = 0.36, K about 4 (3 to 6 by profile), X the
  criterion variable; valid near threshold; far above it M is capped at M_H [BACKGROUND, K5].
- Horizon mass at re-entry: R_m = a r_m e^{zeta_bar(r_m)} = 1/H in radiation (aH proportional to
  1/a, M_H = 1/(2H) proportional to a^2), so relative to a reference scale k_*

      M_H(r_m) / M_H* = ( k_* r_m e^{zeta_bar(r_m)} )^2 .                                                     (2.7)

  The absolute scale is a label of the model: M_H(k) about 17 M_sun (k / 1e6 Mpc^-1)^-2 [BACKGROUND,
  K7]; an asteroid-mass window (1e-12 M_sun) is k about 4e12 Mpc^-1 [arithmetic section 12]. A toy
  eta(N) model does not fix how many e-folds separate the peak from the end of inflation, so the
  paper quotes beta against M/M_H* and gives f_PBH for stated choices of k_*.

### 2.6 The estimator and its error

Radiation in a comoving volume V at the time the horizon mass is M_H* has energy
M_H* N_H*, N_H* = V (a* H*)^3 / (4 pi/3) = V k_*^3/(4 pi/3) (comoving Hubble volumes). PBH mass over
radiation energy, both scaled to that time, per logarithmic mass bin b:

    beta_b = (1/N_H*) (1/n) Sum_{members i} w_i Sum_{collapsing peaks p of i, M_p in b} M_p / M_H* ,          (2.8)

w_i the importance weight of section 3 (w = 1 for brute force); beta = Sum_b beta_b. Today's
fraction: f_PBH(M) about 3.8e8 beta (M/M_sun)^(-1/2) up to factors of order one in gamma_coll, g_*, h
[BACKGROUND, K7]; so f = 1 needs beta about 2.6e-15 at 1e-12 M_sun and 8e-17 at 1e-15 M_sun
[arithmetic section 12].

Error: members are independent, so var(beta_b) = (1/n) var_q( w Y ), Y the inner sum, estimated by
the sample variance within strata (section 3.3); reported with (a) the standard error, (b) the
effective sample size n_eff = (Sum w Y)^2 / Sum (w Y)^2, (c) for a bin with zero events the bound
3/n_stratum at 95 per cent, (d) a bootstrap over members for log10 beta. Not treated as independent:
peaks within a member. Systematics are separate rows (section 6.5): criterion (averaged or shell),
type II in or out, K and gamma, band cut, mesh, N_f, second-order completion of the kicks, noise
level, one or two draws.

Other classes, counted and reported, never silently dropped: (N) members stopped by the guard
(status 3) or with non-finite fields; (T) cells whose homogeneous trajectory never reaches phi_e
(Delta N_bg does not exist: the field stays behind the feature; this is the trapped-bubble channel
of arXiv:2306.09990, a PBH channel of its own). beta is quoted for the adiabatic channel; the
weighted number density of (T) regions is quoted beside it.

## 3. The rare-event problem

### 3.1 Why brute force fails, in numbers

For a peak at lattice wave number n_p (k_p = 2 pi n_p/L), the monochromatic profile has
r_m = 2.744/k_p (maximum of y j1(y), [arithmetic VERIFIED section 12]), so L/r_m = 2.29 n_p and a box
holds N_patch = 2.87 n_p^3 spheres of radius r_m; a mesh of N cells has N/(2.29 n_p) cells per r_m:

| n_p | patches per box | cells per r_m at 128^3 | at 256^3 |
|---|---|---|---|
| 4 | 183 | 14.0 | 28.0 |
| 5 | 358 | 11.2 | 22.4 |
| 8 | 1470 | 7.0 | 14.0 |
| 16 | 11700 | 3.5 | 7.0 |

The plan's P4 (1e4 boxes at 128^3, about 800 card-hours [VERIFIED plan section 4]) therefore reaches,
at three events, beta about 1.6e-6 with a resolved peak (n_p = 4) and about 3e-8 with an unresolved
one (n_p = 16). The window of interest is beta = 1e-16 to 1e-8. Brute force is short by 6 to 10
orders of magnitude; it stays useful only as the overlap check at nu = 3 to 4.

### 3.2 The structure that makes exact sampling possible

[VERIFIED `coord/INTERFACES/scalar_field.md` 7.1, 7.3; `noise_draws.md` section 2; `rng.md` 6.2]
With `noise = mukhanov_sasaki` the randomness of a run is ONE set of frozen amplitudes, drawn at
start from counter-based streams (stream 3, key = seed, dof, wave-vector entity): for every wave
vector n of the hemisphere H with 0 < |n|^2 <= `noise_nmax2`,

    A_n = (a1 + i a2)/sqrt2   (dof 0),      B_n = (b1 + i b2)/sqrt2   (dof 256, with noise_draws = independent),

a1, a2, b1, b2 independent N(0,1). Slice and every kick use the same A, B; the coefficient of
e^{i k.x} of any first-order quantity with complex shell factor X_q(t) (q = |n|) is
c_n = Re(X_q) A_n + i Im(X_q) B_n. There is no noise that is new in every step. So a member is a
deterministic function of a vector z in R^{4M} with standard normal law p (M = 68 600 wave vectors
for n_max = 32, 549 000 for n_max = 64 [ESTIMATE, (2 pi/3) n_max^3]), and any other sampling law q
on z has the exact likelihood ratio p(z)/q(z).

Linear prediction of the end-slice zeta: zeta_lin(x) = L^(-3/2) Sum_H 2 Re[ c_n e^{i k_n.x} ] with
X_q = the shell factor of zeta at N_f (minus the lockstep R_q(N_f), window = 1; from the run's
`.modes` record or from `python/nrpic/sf_inflation.py`). The collective variable at centre x:

    Y(x) = Cbar_l^lin(x; r_0) = L^(-3/2) Sum_H 2 Re[ Gbar(k_n r_0) c_n e^{i k_n.x} ],
    sigma_Y^2 = L^-3 Sum_H 2 Gbar^2 |X_q|^2,        nu_x := Y(x)/sigma_Y = u_x . z,   |u_x| = 1.               (3.1)

At x = 0: Y(0) = L^(-3/2) Sum_H sqrt2 Gbar_q [ Re X_q a1_n - Im X_q b2_n ], so u_0 has the components
sqrt2 Gbar_q Re X_q L^(-3/2)/sigma_Y on a1_n, -sqrt2 Gbar_q Im X_q L^(-3/2)/sigma_Y on b2_n, zero on
a2_n and b1_n: **it depends on the shell |n|^2 only**. r_0 = 3.34/k_p (maximum of j2) for a narrow
peak; any r_0 is valid, a poor one only costs variance.

### 3.3 Recommended method: conditional (Hoffman-Ribak) sampling in nu, stratified, with the translation-mixture weight

Sampling law q_0 of a member:
1. draw z from p with the member's seed (the code's own draws);
2. draw the target nu_t from a chosen density g on the tail (deterministically allocated strata:
   n_s members with nu_t uniform in [nu_s, nu_s+1], so g = Sum_s (n_s/n) U[nu_s, nu_s+1]);
   [superseded by the allocation of section 14 item 9]
3. replace the component along u_0: z' = z + (nu_t - u_0.z) u_0. In the code's variables
   (s = nu_t - u_0.z):

       A_n += s Gbar_q Re X_q L^(-3/2) / sigma_Y ,        B_n += -i s Gbar_q Im X_q L^(-3/2) / sigma_Y .     (3.2)

   Everything orthogonal to u_0 keeps its unbiased law. The density ratio is
   q_0(z')/p(z') = g(nu_0)/phi(nu_0), phi the standard normal density.

Weight. A member biased at the origin also holds unbiased rare peaks elsewhere, and with the plain
weight phi/g(nu_0) those would carry weights of order e^{+nu^2/2} and ruin the variance. The cure is
exact: the lattice problem is invariant under translations by cells (the mode set and the equations
are), so sampling from q_0 and evaluating a translation-invariant functional F (number or mass of
collapsing peaks in the whole box) is the same as sampling from the mixture
q_mix = (1/N_x) Sum_x q_x over all N_x centres. Hence

    w(z) = p(z)/q_mix(z) = [ (1/N_x) Sum_x g(nu_x(z)) / phi(nu_x(z)) ]^-1 ,       E_p[F] = E_{q_0}[ w F ] ,     (3.3)

where nu_x(z) is the LINEAR CV field (3.1) of the realised (shifted) draws at every cell: one FFT in
Python from the draws' twin (`python/nrpic/rng.py`) and the shell table; it needs no simulation
output. Proof of the second equality: E_{q_mix}[wF] = E_p[F] by construction, and
E_{q_x}[wF] = E_{q_0}[wF] for every x because w and F are translation invariant and q_x is the
translate of q_0. [Amended 2026-12-04, section 14: the proof holds where q_mix > 0, so for a g of
bounded support E_{q_0}[wF] = E_p[F ; S] and E_q[w] = P_p(S), not 1; the bound is
w <= N_x min over centres in supp g of phi/g <= N_x phi(nu_lo)/g(nu_lo).] Properties: unbiased for
any g and any r_0 in the sense just stated; w bounded; every peak of the box is counted (no target volume to choose); beta per bin by (2.8) with
V the whole box.

What the method measures on the way, a result in itself: p_coll(nu), the probability that the
conditioned patch collapses given its linear height. If p_coll is a sigmoid of width w_c in nu
around nu_c, then beta_patch = Q(nu_c / sqrt(1 + w_c^2)) and the integrand peaks at
nu* = nu_c/(1 + w_c^2) where p_coll(nu*) = Q(nu_c w_c/(1 + w_c^2)) [BACKGROUND, Gaussian integral].
Numbers for nu_c = 8 [arithmetic section 12]:

| w_c | beta / Q(nu_c) | nu* | p_coll(nu*) | members per event at nu* |
|---|---|---|---|---|
| 0.1 | 1.4 | 7.92 | 0.21 | 5 |
| 0.2 | 3.5 | 7.69 | 0.062 | 16 |
| 0.3 | 15 | 7.34 | 0.014 | 70 |
| 0.5 | 670 | 6.40 | 6.9e-4 | 1500 |

So the efficiency hangs on w_c. Expectation [JUDGEMENT, peak theory]: given a high value at the
origin the profile is nearly deterministic, the maximum over position and radius differs from the
value at (0, r_0) by O(sigma/nu), and the non-linear map zeta(zeta_lin) is monotonic, so
w_c = O(1/nu_c) x O(1), i.e. 0.1 to 0.3. w_c is measured in the pilot (prediction P-2) and decides
between this method and its upgrade:

- **Upgrade (cross-entropy round, same source item in its per-mode form).** From the collapsing
  members of round 1 estimate the mean of z given collapse, m = E[z | collapse] (weighted); take
  u' = m/|m| as the new direction (it absorbs the non-linear dynamics: a different r_0, an offset,
  the shape the USR map prefers) and repeat. Weights stay exact by (3.3) with nu_x = u'_x . z.
- Truncation: g has support [nu_lo, nu_hi]. Realisations of p with no cell in the support are not
  sampled. Above nu_hi the Gaussian mass is negligible if nu_hi >= nu_c + 3. Below: the missing part
  [truncation rule superseded: section 14 item 9] is E_p[F; max_x nu_x < nu_lo]; nu_lo is set where phi(nu) p_coll(nu) has fallen to 1 per cent of
  its maximum ON THE MEASURED CURVE, and the lowest stratum must show zero or near-zero collapse
  (criterion fixed before the run; if p_coll at nu_lo is not small, strata are added below).

Variance (per member, single-patch picture): relative variance of w F about
(1/p_coll_eff)(g-dependent factor of order the number of strata that matter); with 10 strata and
32 members each and w_c <= 0.2 the statistical error of log10 beta is about 0.1 to 0.15 [ESTIMATE; measured
instead in section 14 item 9];
the systematic sensitivity d ln beta / d ln sigma = nu^2 = 64 dominates: 1 per cent in the linear
amplitude is a factor 1.9 in beta. G3's variance excess of +0.30 +- 0.06 per cent against one-patch
delta N [VERIFIED `coord/GATES.md`, E G3] would be 10 per cent in beta at nu = 8.

### 3.4 Alternatives considered

| Method | For | Against | Verdict |
|---|---|---|---|
| Mean shift of all draws along u_0 (exponential tilting, STOLAS-like) | simplest; same source item (s fixed instead of nu_t - u.z) | it is the special case g = N(nu_b, 1) of 3.3; unconditioned nu wastes members on both sides of the transition | covered as an option of S6; not the default |
| Peak-constrained initial data (set the profile, no weights) | cheap, intuitive | no measure: gives collapse of chosen profiles, not an abundance. With the Gaussian measure in nu attached it IS method 3.3 | absorbed |
| Multilevel splitting / cloning in time | adapts to the non-linear dynamics with no guess of direction | the amplitudes are frozen: branching needs a redraw of the not-yet-injected shells (a second source item: seed per shell range), restart trees, correlated members whose error is hard to state; the reaction coordinate during the run is not conserved until the band freezes | fallback only if w_c > 0.5 after the cross-entropy round |
| Brute force | no assumption | section 3.1 | overlap check at nu <= 4 only |
| Emulate: fit the local map zeta = F(zeta_lin, grad..) on NR members and integrate analytically | tiny cost | it is a model, not a computation; exactly what the claim wants to avoid | reported as a comparison curve |

### 3.5 Validation of the sampler (each can fail)

- **I0 (processors, no simulation).** Gaussian random fields with the model's spectrum on 64^3 and
  128^3; "collapse" defined as Cbar_l > c. Estimator (2.8)+(3.3) against the exact peak-free
  quantities it can be compared with: E[number of cells with Cbar_l > c] = N_x Q(c/sigma) exactly, for
  nu = 4 (also by brute force), 6, 8; and the sum of weights E_q[w] = 1. Pass: within 3 standard
  errors on all, n_eff/n > 0.2. Includes the deliberately wrong weight (plain phi/g(nu_0)) to show
  that it fails by its variance.
  [Outcome and amendment, 2026-12-04, section 14: run orch-20261204-135344-db43c2e. The estimator
  held at nu = 4, 6, 8; "E_q[w] = 1" FAILED as written and is wrong for a bounded-support g; the
  plain weight fails by BIAS (5e-5 to 1.6e-4 of the truth), not by variance. From now on I0 tests
  E_q[w N_in] = N_x [Q(nu_lo) - Q(nu_hi)] exactly and E_q[w] = P_p(S) against brute force.]
- **I1 (code, 32^3, processors on the `cpu` partition).** S6's own tests (section 7): zero shift
  gives identical bytes; the realised nu of the slice equals nu_t to 1e-12; twin agreement.
- **I2 (slow roll, cards, 64^3).** Paper B's quadratic case, amplitude 1e-5: the chain is linear, so
  the CV read from the NR end slice by the full reader equals nu_t to 1e-3 and the weighted
  exceedance fractions of zeta/sigma equal Q(nu) to nu = 8 within errors.
- **I3 (where delta N holds, cards, 128^3).** Paper B's inflection deck as run for G3 (E:`g2prod/
  inputs/usr_prod.athinput` at 128^3, n_max = 32, release build, now with `noise_draws =
  independent`): CV = one-point zeta_lin at the origin (Gbar -> 1); weighted one-point tail of zeta
  against the one-patch stochastic delta-N reference with IS (E:`langevin/sdn/langevin.py`,
  E:`langevin/scripts/ref_spec.py`, lattice density of states, sigma = 0.01, end surface N* + 15) at
  nu = 3, 4 (overlap with the 128 mirrored pairs of G3, whose numbers are in E:`langevin/results/`
  and the G3 statistics run E-20261201-134431-f4001b0) and at nu = 5, 6, 7 (new). G3 signed
  agreement of the tail SHAPE at nu <= 4 within three combined standard errors and excluded the
  variance; I3 uses the same split (variance and shape judged separately, own-sigma thresholds,
  E:`spec/scope/SCOPE.md` 4d.9 A2).

## 4. Models

| | M0: paper B's inflection | M1: "Case I" (mild) | M2: "large NG" |
|---|---|---|---|
| Source | arXiv:2512.14649; V = Lambda v^4 phi^2 (3 phi^2 + 2 sqrt2 phi v + 6 v^2)/(3 (3 phi^2 + 2 v^2)^2), Lambda = 1.86e-6, v = 0.198, phi0 = -1.2 M_pl [VERIFIED E:`spec/scope/SCOPE.md` section 2] | arXiv:2410.23942 / 2604.03628 table: eta_H = 0 -> 3.5 -> -0.5 with tanh joins of width 0.5; Delta N_USR = 2.6 + 0.29 log10 P_max [VERIFIED E:`future/sigw_prep/JOURNAL.md` lines 17-23] | same papers: 0 -> 8 -> -5 (one e-fold) -> 0; Delta N = 0.86 + 0.088 log10 P_max; join width NOT printed, fitted 0.2069 by Track E [VERIFIED E:`future/sigw_prep/README.md`] |
| In the code | `potential = inflection`; decks exist | `potential = table`; tables, mode files, decks at 32, 64, 256 cells made by E:`future/sigw_prep/scripts/{sigw_model,reconstruct,make_decks}.py` for P_max = 1e-3; tree-level peak within 0.22 per cent of the published package; the row reproduced to 0.004 dex up to 1e-2 | same scripts; peak fitted; 0.002 dex up to 1e-2 |
| Spectrum | rises as k^4, 0.53 at n = 32, peak 1.15 at k = 170 a*H*, then a PLATEAU near 1 for 155 e-folds [VERIFIED E:`future/f1_kernel/README.md` (2a), E:`langevin/README.md`] | peak at 4.22 k_ref; k^4.4 below, k^-1 above | peak at 4.19 k_ref; about k^-10 above, then a plateau |
| Physical for PBHs? | **No.** Power of order one on every scale that leaves after the USR phase: every patch is non-linear, beta is of order one, the universe is overclosed by black holes at every mass below the peak scale; Track E's own verdict: "a numerical test case for the NR pipeline, not a viable PBH model" [VERIFIED E:`langevin/README.md`] | yes as a toy: amplitude is a dial | yes as a toy; large non-Gaussianity (the regime where bubbles may dominate, arXiv:2512.04986) |
| Role here | validation only (I3: continuity with G3 and the delta-N reference) | **primary model** | second model, after M1's pilot; its fitted join is a caveat to state |

**Amplitudes for M1** [ESTIMATE from the Gaussian peak estimate; replaced by the one-patch delta-N
tail before the pilot]. For a narrow peak of integrated power A, var(C_l(r_m)) = 2.01 A
[arithmetic section 12], and with delta_c = 0.587 (C_l,c = 0.872) the Gaussian nu_c = 0.872/sqrt(2.01 A):

| A = Int P dln k | nu_c (Gaussian) | Q(nu_c) |
|---|---|---|
| 0.0237 | 4 | 3.2e-5 |
| 0.0105 | 6 | 9.9e-10 |
| 0.0077 | 7 | 1.3e-12 |
| 0.0059 | 8 | 6.2e-16 |
| 0.0047 | 9 | 1.1e-19 |

USR non-Gaussianity raises the tail (for a sharp end of USR zeta = -(1/3) ln(1 - 3 zeta_G), an
exponential tail [BACKGROUND, TO VERIFY for eta = 3.5 with smooth joins]), so the interesting
amplitudes are lower than the Gaussian table says. Three amplitudes bracketing the window, chosen
by peak tree-level power: **P_max = 2e-3, 5e-3, 1e-2** (Delta N_USR = 1.82, 1.93, 2.02 by the row),
plus 1e-3 (Track E's existing tables) as the near-Gaussian anchor. beta(P_max) across them is the
science curve: its slope is what distinguishes Gaussian, delta-N and NR.

**Box and band for M1 (new decks; Track E's put the peak at n = 19 of a 256^3 box, 5.9 cells per
r_m, which is too coarse for a compaction profile [ESTIMATE section 3.1]).** Keep paper B's
convention L k_sigma(N*) = 2 pi (the fundamental crosses the Hubble radius at N*) and choose N* so
that the peak sits at n_p = 4: N* = N_cross(k_p) - ln 4 = N_cross(k_p) - 1.39. Then:

| Mesh | n_max = N/4 | band in k_p | cells per r_m | patches | role |
|---|---|---|---|---|---|
| 128^3 | 32 | 0.25 to 8 | 14 | 183 | pilot, most members |
| 256^3 | 64 | 0.25 to 16 | 28 | 183 | production |
| 384^3 | 96 | 0.25 to 24 | 42 | 183 | mesh and band leg (largest that fits one A100, 27 GB [ESTIMATE]) |
| 256^3, n_max = 32 | 32 | 0.25 to 8 | 28 | 183 | separates mesh from band |
| 256^3, n_p = 8 | 64 | 0.125 to 8 | 14 | 1470 | box-size leg (long modes) |

Run length: the last shell enters at N* + ln n_max (3.5, 4.2, 4.6); N_f = max(N* + ln n_max, end of
USR) + 3 for freezing and the attractor, so N_f - N* about 7 to 8, checked by the two-time reading
of section 2.1. Mode functions start from Bunch-Davies data 3 e-folds before N* as in the existing
decks. Decks: `noise_sharpness = 5`, `noise_sigma = 1`, `cfl_number = 0.25`, `noise_level = 0`,
`noise_draws = independent` [VERIFIED keys in `problems/scalar/usr_stochastic_draws.athinput`].

## 5. Numerics on Delta

### 5.1 Memory and cost

| Mesh | Memory | Card-hours per member | Fits |
|---|---|---|---|
| 128^3 | about 1 GB | 0.08 (A100 80 GB on `anta`, G3 deck, 10 e-folds) [VERIFIED plan section 3] | one A100 |
| 256^3 | 8 GB | 0.6 to 0.72 [VERIFIED same; E:`future/sigw_prep/CARDS.md`: 1.40 s per step] | one A100 |
| 384^3 | 27 GB [ESTIMATE, N^3] | 3.5 [ESTIMATE, N^4] | one A100 (40 GB), margin to be measured |
| 512^3 | 64 GB [ESTIMATE plan] | about 10 to 11 | one H200 (charge 3x, queue about 5 days), or four A100 with `core-v0.14` |
| 1024^3 | 515 GB | about 170 | not in this program |

All of it is to be re-measured on Delta's 40 GB A100 (port test D10 of `HANDOFF-DELTA.md` section 6)
before the production allotment is fixed; the plan's numbers are from an 80 GB A100 elsewhere.
Cost scales as N^4 x (N_f - N*) [ESTIMATE: steps = (N_f - N*) N/(2 pi cfl) for L H* = 2 pi].

### 5.2 Options that exist (release `core-v0.13`) and how they are used

| Option | Use here | Constraint [VERIFIED `CLAUDE.md` table, `noise_draws.md`] |
|---|---|---|
| `noise = mukhanov_sasaki`, `noise_mode_file`, `noise_nmax2`, `noise_sigma`, `noise_sharpness` | the sources | uniform periodic mesh, one rank |
| `noise_draws = independent` | default of this program (F1: one draw leaves a net momentum and a homogeneous momentum-constraint residual) | stops with `noise_level = 2`, `noise_mode_eq = mesh`, several ranks; must be in the deck on a fresh start |
| `noise_level = 0 \| 1` | 0 baseline, 1 as a leg | level 2 (local coefficients) only with one draw |
| `noise_kick_consistent = true \| k \| time \| pi` | the F2 systematics leg: the members of the family differ at second order | stops for cell numbers with a prime factor above 7 (128, 256, 384 are fine), `nfields > 1`, level 2, several ranks; `time` only at level 0 |
| `noise_mode_scale` | amplitude dial for tests; sign partner | - |
| `potential = table`, `table_file`, `v_offset` | M1, M2 | repaired in v0.13 (flat tables exact) |
| `dump_vars` (lean dump, layout NRSFDMP2), `dump_dt` | dumps of phi, Pi, chi, K at N_f - 1 and N_f (4 variables); + gt_ij on an audit subset | - |
| `con_signed`, `.sf.con.hst` | constraint record of every member | - |
| `<z4c_guard>` | on (default): non-finite members stop with status 3 and are counted (class N) | - |
| exact restart on periodic boxes | only for 384^3 and above | - |

### 5.3 What is missing

1. The amplitude shift (S6). Nothing else blocks the pilot.
2. Several ranks for the stochastic module (`core-v0.14`, branch `core/sf-mpi`; card check q0176 not
   yet read [VERIFIED `HANDOFF-DELTA.md` section 1]): needed only for 512^3 on four A100. S6 must be
   written so that it works there (per-shell table: trivially rank-independent).
3. Two draws at level 2 (plan item S3): needed for the level-2 leg with the right ensemble.
4. Consistent kicks on several ranks: not needed below 512^3.
5. A run-list launcher that fills the four cards of a node inside ONE job (`scripts/gpu_batch.sh`
   passes a fixed `-c 1` and no account, `HANDOFF-DELTA.md` section 8 item 2): harness item H1.
6. Radiation era / collapse: stretch only (S9).

### 5.4 Convergence and robustness legs (each a run set with a prediction)

At fixed draws (same seeds, same nu_t, so differences are paired and free of sample variance):
(a) mesh at fixed band: 128^3 against 256^3 with n_max = 32; (b) band at fixed mesh spacing per
mode: n_max = 32, 64, 96; (c) box: n_p = 4 against 8; (d) time step: cfl 0.25 against 0.125;
(e) reading time: N_f against N_f + 1; (f) window: sigma = 1 against 2, sharpness 5 against 10 (the
modes then enter later; delta N says sigma = 1 is not a valid separate-universe limit, the NR run
keeps gradients so its answer should NOT depend on sigma: a clean test of "beyond separate
universe"); (g) kicks: off-family `true | k | time | pi`; (h) level 0 against 1; (i) one draw
against two; (j) criterion: averaged against shell, type II in or out. Quantity judged in each:
the per-member change of Cbar at the conditioned peak and the shift of nu_c (the 50 per cent point
of p_coll), converted to beta by d ln beta = -nu_c d nu_c.

## 6. Run plan and budget

Account `bfvt-delta-gpu`, 3918 hours left of 7001 on 2026-12-04; charge per card-hour: A100 batch 1,
A100 interactive 2, H200 batch 3, H200 interactive 6; queue snapshot: A100 interactive now, A100
batch about 4 h, H200 batch about 5.5 days [VERIFIED `tracks/orch/delta/JOURNAL.md` entry 2].
[TO VERIFY: the allocation's end date; the note in the home directory's `CLAUDE.md` is from an
earlier period.] Rules that bind every submission (home `CLAUDE.md`, `HANDOFF-DELTA.md` section 4):
`--account`, `--time`, `--mem` always; `sbatch --test-only` first; nothing on a login node beyond a
minute (processor work on `cpu` with `bbgx-delta-cpu`); at most five jobs queued until the user
names another cap; one running job per interactive partition; every run registered; prediction
written before the run; criteria fixed before the deciding run; failed predictions stay on record.
H200 is not used except as the fallback for 512^3 [JUDGEMENT: three times the charge and a five-day
queue for a leg that four A100 can do].

### 6.1 Phases

| Phase | Runs | Mesh | Members | Card-h | Charged | Disk kept |
|---|---|---|---|---|---|---|
| 0 Port (not this program's, but first) | D1, D2, D4, D5, D6a, D8 for `noise_draws` and `kick_family`; D10 timing of the pilot deck at 128, 256, 384 | - | - | 15 | 30 (interactive) | 5 GB |
| A Analysis tests | T-a1 to T-a8 of section 7.2, I0 | processors | - | 0 | 0 (`cpu`) | 1 GB |
| V1 Source item | S6 tests I1; card check of S6 (4 decks) | 32^3, 64^3 | 20 | 1 | 4 (interactive) | 1 GB |
| V2 Linear chain | I2 | 64^3 | 64 | 1 | 4 (interactive) | 2 GB |
| V3 delta-N regime | I3: 10 strata x 32 members; brute-force overlap 64 mirrored pairs | 128^3 | 448 | 36 | 40 (batch, one 4-card job) | 30 GB |
| P1 Pilot, M1 | 4 amplitudes x 384, adaptive (192 first, to 384 where the fitted w_c exceeds 0.12; section 14 item 9; was 12 strata x 16 = 768, 62) | 128^3 | 1536 | 124 | 124 | 100 GB |
| P2 Pilot legs | legs (a) to (i) of 5.4 on one amplitude: 10 variants x 32 at 128^3, 2 x 32 at 256^3 | 128^3, 256^3 | 384 | 70 | 70 | 40 GB |
| P3 Cross-entropy round | new direction, 3 amplitudes x 8 strata x 16 | 128^3 | 384 | 31 | 31 | 25 GB |
| development on interactive | deck work, reader on real output | 128^3 | - | 20 | 40 | - |
| X1 Production, M1 | 3 amplitudes x 384, adaptive, valid for w_c <= 0.2 (section 14 item 9) | 256^3 | 1152 | 810 | 810 (five 4-card 48-h jobs) | 160 GB maps + 90 GB audit dumps |
| X2 Mesh and band | 48 members paired with X1 | 384^3 | 48 | 170 | 170 | 25 GB |
| X3 Large box | 8 members at 512^3 (needs `core-v0.14`; else H200: 264 charged) | 512^3 | 8 | 90 | 90 | 20 GB |
| X4 Second model M2 | 2 amplitudes x 10 strata x 16 at 256^3, only if M1's pilot holds | 256^3 | 320 | 225 | 225 | 45 GB |
| **Total** | | | | about 1530 | **about 1580** | about 500 GB of 1 TB |

Reserve: 3918 - 1580 = about 2340 charged hours, of which 800 are held for reruns of this program
and the rest is for the other programs of `HANDOFF-DELTA.md` section 7 (the user decides). One
4-card 48-hour job is 192 card-hours: about 270 members at 256^3 or 2400 at 128^3 [ESTIMATE].

Disk rule (the quota is 1 TB and nothing is deleted without the user's word): a member writes its
dumps to the node-local `/tmp` of the job; the frozen reader runs inside the job on the node's
cores and copies to `scratch/orch/<run_id>/` only (i) the zeta map in double precision (17 MB at
128^3, 134 MB at 256^3), (ii) the peak catalogue with profiles, (iii) the history and constraint
records, (iv) the member's shift table and nu_t; a fixed audit subset (every 16th member) also
keeps its raw dumps with gt_ij (1.3 GB each at 256^3), which a second agent reads with an
independent reader. Members below one hour write no restart file [a deviation from the 30-minute
rule of `HANDOFF-DELTA.md` section 4 item 5, to be ruled by the orchestrator: a failed member is
rerun with the same seed]. Ask for 5 TB on `/work/hdd` before X1 regardless.

### 6.2 Predictions, to be copied into the journal BEFORE each phase runs

Each has a number and what refutes it; the author of the phase may sharpen them before the run,
never after.

- **P-0 (I0).** The mixture estimator reproduces N_x Q(nu) at nu = 4, 6, 8 within 3 standard errors
  with 320 fields; the plain weight's n_eff/n is below 0.01. Refuted by a bias beyond 3 s.e.
  [Outcome, journal entry 22: the mixture clause HELD (pulls -0.88, -0.15, +0.96 at 128^3); the
  plain-weight clause FAILED as written (n_eff/n 0.013 to 0.045): it fails by bias, section 14.]
- **P-1 (I2, I3).** I2: nu read from the NR slice equals nu_t within 1e-3. I3: variance of zeta in
  the unbiased overlap members within 0.5 per cent of the one-patch reference (G3 found +0.30 +- 0.06
  with one draw; with two draws the same within errors); tail SHAPE (own-sigma exceedance ratios,
  skewness) agrees with the reference at nu = 3, 4 within 3 combined s.e. (reproducing G3 by IS) and
  at nu = 5 to 7 within 3 s.e. or 30 per cent, whichever is larger. A disagreement above nu = 4 that
  survives the mesh leg is the first NEW result of the program (NR differs from delta N in the far
  tail), not a failure of the sampler, PROVIDED I0 and I2 passed.
- **P-2 (P1).** (a) w_c <= 0.3 at every amplitude [sharpened 2026-12-04 before P1, section 14 item 9: X1 as
  budgeted needs w_c <= 0.2; for 0.2 < w_c <= 0.3 X1 needs 3 x 1536 members (3240 card-h) for 0.15 dex
  or 3 x 768 (1620 card-h) for 0.19 dex: run the cross-entropy round P3 first and return to the user]; (b) nu_c (averaged criterion) below the Gaussian
  value of section 4 by 5 to 30 per cent, more at higher amplitude; (c) type II below 10 per cent of
  the weighted mass at P_max <= 5e-3; (d) class T (trapped) and class N (stopped) each below 1 per
  cent of members in strata below nu_c + 1; (e) momentum-constraint norm of biased members within a
  factor 2 of unbiased ones at equal time. Refuted individually; (a) refuted -> cross-entropy round
  first; (d) refuted -> the trapped channel becomes part of the result and geodesic slicing in those
  members is examined before production.
- **P-3 (P2).** Paired shifts of nu_c: mesh at fixed band < 0.5 per cent; band 32 -> 64 with the
  averaged criterion < 1 per cent and with the shell criterion > 2 per cent (the UV argument of
  2.3); sigma = 1 -> 2 below 1 per cent; kick family (g) below 0.5 per cent (F2 measured 3.7e-4 to
  2.9 per cent on the skewness coefficient at 32^3 [VERIFIED plan F2]; carried to the tail it is
  unknown: this leg is the measurement); one draw against two: no shift of nu_c beyond 3 s.e.
  Share of the NR-minus-delta-N difference carried by the state at N_f against the map: reported.
- **P-4 (X1).** log10 beta at the three amplitudes with statistical error <= 0.15 [the error is the anchored
  interval of `analysis/allocation.py`; the model share below nu_lo is reported beside beta]; the ratio
  beta_NR/beta_(delta N) between 0.1 and 10 at every amplitude [JUDGEMENT: G3 bounds what NR adds to
  the skewness at 13 per cent of the map's]; the curve log beta against P_max steeper than delta N's
  by less than 20 per cent. The claim-A sentence is fixed in the journal with its numerical blanks
  before X1 is read.
- **P-5 (X2, X3).** beta changes by less than a factor 2 from 256^3 to 384^3 at fixed band, and
  from n_max = 64 to 96 with the averaged criterion. Refuted -> the paper quotes the dependence and
  falls back to claim B.

### 6.3 Order and gates between phases

A -> (S6 from core) -> V1 -> V2 -> V3 -> P1 -> P2/P3 -> decision "production deck frozen" (reader,
criterion, strata, legs all fixed in a file `PRODUCTION-FREEZE.md` here, reviewed by a second agent
that did not write them) -> X1 -> X2 -> X3 -> X4. A phase starts only when the phase before has its
outcome journalled. Phase A and the deck work need no card and start tomorrow. Core's work on S6 is
on `anta` or here, by the rule of decision 0010 (only core writes `athenak/src/`).

### 6.4 Second-agent checks owed before any number enters the paper

The reader on the audit subset (independent code); the weights (independent implementation of 3.3
from the twin); the threshold formulas at their sources (K5); the one-patch reference for M1 (it
exists for M0 only: the HiggsInflection model of E:`langevin/sdn/models.py`; a table-potential model
must be added and validated against the linear spectrum to 0.5 per cent as Track E did).

### 6.5 Systematics table of the paper (filled by P2, X2, X3)

Rows: criterion; type II; K, gamma; cloud-in-cloud rule; band cut; mesh; box; N_f; cfl; window
sigma, s; kick family; noise level; draws; instant reheating (stated, not measured); modes outside
the box (stated). Columns: shift of nu_c, factor in beta, run set.

## 7. Source items and analysis code

### 7.1 Source items for core (numbering continues the plan's S1 to S5)

| # | Item | Specification | Tests (reference by this track, implementation by core) | Size | Priority |
|---|---|---|---|---|---|
| S6 | Shift of the frozen amplitudes: `<scalar_field> noise_shift_file`, `noise_shift_mode = constrain \| shift`, `noise_shift_value`, `noise_shift_center_x1..3` | File: rows `\|n\|^2  a_q  b_q` (real, per shell), a_q = Gbar_q Re X_q L^(-3/2)/sigma_Y, b_q = Gbar_q Im X_q L^(-3/2)/sigma_Y of (3.2), normalised so that the sum over the mode set of 2 (a_q^2 + b_q^2) is 1 (the code checks it to 1e-12 and stops otherwise; generator: this track's `pbh/analysis/make_shift.py`). The collective variable of the code's own draws is nu_rand = Sum_n 2 Re[ (a_q A_n + i b_q B_n) e^{i k_n.x_c} ] (host loop over the mode set in a fixed order; x_c the centre, default the lower corner). `constrain`: s = value - nu_rand; `shift`: s = value. Then A_n += s a_q e^{-i k_n.x_c}, B_n += -i s b_q e^{-i k_n.x_c}, before the slice is synthesised and for every kick (the shifted run then has nu = nu_rand + s exactly). Writes nu_rand, s and the file's checksum to the log and to a one-line `<basename>.sf.shift`. Absent: bytes of the release. Works with `noise_draws = pair` (uB ignored, complex shift on A), tensor sector untouched, level 0 and 1, `noise_kick_consistent`, restart (s stored in `<rst>.sf`), several ranks when v0.14 is merged | (1) value such that s = 0 by construction (`shift`, 0): bytes of the run without the option; (2) slice fields of a shifted run minus the unshifted run equal s x the Python synthesis of the shift mode to 1e-13 of rms; (3) `constrain`: nu of the slice recomputed in Python from the dump equals the value to 1e-12, and nu_rand equals the twin's (`python/nrpic/rng.py`) to 1e-13; (4) restart exact; (5) 2, 4 ranks byte-equal to one (after v0.14); (6) card check: tests 2, 3 on a card at 64^3 within the yardstick of decision 0083 | one source session, about 150 lines in `scalar_field_draws.cpp`/`scalar_field_noise.cpp` + twin in `python/nrpic/scalar_field.py` | **1 (blocks V1 onward)** |
| S6b | Per-wave-vector shift file (binary: n_x, n_y, n_z, dA, dB complex) | for the cross-entropy direction and off-centre or aspherical biases | as S6 (1) to (4) | half a session on top of S6 | 2 (needed for P3) |
| S1 | several ranks (`core-v0.14`) | exists on a branch; release and card check | D9(d) of the handoff | - | 3 (X3 only) |
| S3 | two draws at level 2 | plan | plan | one session | 3 (level-2 leg) |
| S7 | In-run reduction is NOT requested | the reader stays Python (decision 0010: analysis lives outside the tree) | - | - | - |
| S8 | Lean dump at chosen e-folds: `dump_times` list (or confirm `dump_dt` + `tlim` suffices) | two dumps at t(N_f - 1), t(N_f) without the intermediate ones | bytes of the dumps equal those of a `dump_dt` run at the same cycles | small | 4 |
| S9 (stretch) | Collapse in the code: (a) kination route: restart of a periodic scalar-field run onto a refined mesh with 1+log lapse and Gamma-driver shift, noise off, horizon finder (`finder_box.md`, `flow = shear`, `mass_tol = 1e-5`, `polish_iterations = 100`); (b) radiation route: `dyn_grmhd` with Gamma = 4/3 on a periodic expanding box, initial data from zeta by the gradient expansion | (b) scoped 2026-12-04 (delta/pbh-collapse, merged): `collapse/README.md`, techpaper section 09, draft request `outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md` (C1 fluid in `nrpic_cosmo`, about 250 lines; C2 lapse-ratio ladder without particles, conditional); verdict feasible after C1; estimated 260-780 A100 card-h for validation and a 16-peak pilot. Earlier text: not specified here; a design note of its own after claim A stands. Track A's experience bounds it: no horizon found in any periodic run yet, an unexplained constraint floor in the ball runs (G2 not passed) [VERIFIED `coord/GATES.md`, A G2] | - | several sessions | 5, not on the critical path |

Harness items (orchestrator, `scripts/`, `harness/`; not `athenak/src/`): H1 a run-list launcher that
runs four lists on the four cards of one node in one job with `--account`, `--mem=240g`,
`--cpus-per-task=16`, per-card `srun --gpus=1`, post-processing hook per member, tested with the
fake-Slurm tests of `scripts/tests/`; H2 `nrpic-run` launcher for `cpu` jobs (handoff section 8
item 7).

### 7.2 Analysis code (Python, `tracks/orch/delta/pbh/analysis/`, outside the source tree)

Reused from Track E by copying through git with the source commit recorded (never edited in place
on its branch): the dump reader and zeta map (E:`g3/zeta_table.py`, E:`g3/zeta_verify/scripts/`),
the reference package (E:`langevin/sdn/`), the model builder (E:`future/sigw_prep/scripts/`).
New modules, each with tests on analytic fields BEFORE it sees a run:

| Module | Does | Test on analytic input (pass criterion) |
|---|---|---|
| `compaction.py` | (2.6): zeta_bar, C_l, Cbar_l at all centres by FFT; (2.4); profiles at sub-cell centres | T-a1: zeta = mu exp(-r^2/2s^2) on 64^3, 128^3 periodic (s << L): C(r) against (2.3) analytic to 1e-6 off-lattice-centre; T-a2: mu scanned through type II (1 + r zeta' < 0): C_l > 4/3 detected, C decreasing; T-a3: single plane wave: kernels j0, G, Gbar to 1e-12 |
| `ricci_compaction.py` | (2.2), (2.5) from chi-like and gt fields with the code's finite differences | T-a4: equals `compaction.py` on T-a1 data to the stencil's order (4th: ratio 16 between meshes) |
| `peaks.py` | maxima over (x, r), sub-cell fit, r_m, q, cloud-in-cloud | T-a5: two planted Gaussian peaks at known positions and scales recovered to 0.1 cell, 1 per cent in r_m; T-a6: Gaussian random field: number density of maxima of Cbar_l above nu against the Bardeen et al. peak density within 3 s.e. |
| `threshold.py` | averaged and shell criteria, delta_c(q), type flags, mass law, (2.7) | T-a7: delta_c(q) limits 0.4 and 2/3; a family of published profiles against their published thresholds once K5 supplies the numbers |
| `make_shift.py`, `weights.py` | shell table u from the mode file and lockstep X_q; nu_x field from the twin draws + shift; (3.3) | I0 of section 3.5 (P-0) |
| `abundance.py` | (2.8), strata bookkeeping, errors, bootstrap, classes N and T | T-a8: synthetic p_coll sigmoid: recovers Q(nu_c/sqrt(1 + w_c^2)) within errors; zero-event bound |
| `onepatch_table.py` | one-patch stochastic delta N for a table potential with IS | linear spectrum of M1 to 0.5 per cent; flat-well exact tail (Track E's F8 references, E:`future/f8/scripts/onepatch.py`) |

All run on the `cpu` partition (`bbgx-delta-cpu`), registered, each with a figure that is looked at.

## 8. The working paper

Location `tracks/orch/delta/pbh/note/` (REVTeX 4.2, Physical Review style, written with
`/paper-writing`; guide and notation one level above the manuscript). No TeX exists on Delta
[VERIFIED journal entry 2]: the source is committed here and compiled on `anta` (or a TeX
distribution is installed under `/work/hdd` by the user's decision).

Title candidates:
1. "Primordial black hole abundance from numerical-relativity simulations of stochastic inflation"
2. "The tail of the curvature perturbation in full general relativity: primordial black hole
   abundance from ultra-slow-roll inflation"
3. "Rare-event sampling for stochastic inflation in numerical relativity, and the abundance of
   primordial black holes"

Abstract draft (blanks are numbers the runs give; no sentence survives that the runs do not support):
"The abundance of primordial black holes is exponentially sensitive to the tail of the primordial
curvature perturbation, which is usually computed in the separate-universe approximation. We
compute it from three-dimensional simulations of the inflationary stage in full general relativity,
in which quantum fluctuations enter the Einstein-scalar system as stochastic sources. Because these
sources are Gaussian with known covariance, we condition each simulation on the linear compaction
of one patch and weight it exactly, which reaches mass fractions of [1e-XX] with [N] simulations of
[256^3] cells. For a single-field model with a transient ultra-slow-roll phase and peak power
[P_max] we find beta = [..] at M = [..] M_H, [a factor .. above/below | consistent with] stochastic
delta N for the same modes and [..] orders above the Gaussian estimate. Gradients and the
constraints change the collapse threshold in the linear variable by [..] per cent; the choices that
the first-order stochastic formalism leaves open change beta by a factor [..]. The collapse itself
is not simulated: we use the compaction function of the simulated slice with published
radiation-era thresholds, and quantify the dependence on that step."

| Section | Shows | Fed by |
|---|---|---|
| I Introduction | the question; what separate-universe methods assume; prior work of section 1.3; what is and is not computed | K1 to K7 |
| II Stochastic inflation in NR | equations (Z4c + scalar + sources), gauge, two draws, consistent kicks, what is first order | interfaces; Track E note |
| III From the slice to beta | section 2 with the derivation of C in an appendix | T-a tests |
| IV Rare-event sampling | section 3; proof of (3.3); validation I0, I2, I3 | A, V2, V3 |
| V Model and numerical set-up | M1 (and M0 for validation), box, band, costs | section 4, D10 |
| VI Results | p_coll(nu); profiles; type I/II; beta(M) at three amplitudes; ratio to delta N and to Gaussian; where the difference arises (state at N_f against map) | P1, X1 |
| VII Systematics | table of 6.5; convergence figures | P2, X2, X3 |
| VIII Discussion | what a collapse simulation would add; trapped regions; second model; limits 1 to 4 of section 1.1 | X4 |
| Appendices | derivation of (2.3) and (2.5); estimator variance; reader tests Z0 to Z2; numerical ledger with run ids (Supplemental Material) | all |

Figures planned: (1) schematic of the chain, what is NR and what is input (paperfig); (2) spectrum
of M1 with the box's band and the kernels G, Gbar; (3) slices of zeta of an unbiased member and of
members at nu_t = 5, 7, 9; (4) profiles zeta_bar(r), C(r), Cbar for the same, type II example;
(5) validation: weighted tail against exact Gaussian (I2) and against one-patch delta N (I3) down to
1e-12, with the brute-force overlap; (6) p_coll(nu) at the amplitudes, NR against delta N and
Gaussian; (7) beta(M) with errors, f_PBH axis for two choices of k_*; (8) beta against P_max: NR,
delta N, Gaussian; (9) convergence and systematics (paired shifts of nu_c); (10) constraints of
biased against unbiased members in time. Every data figure from a registered run by one script,
PNG looked at.

## 9. Risks and kill criteria

| # | Risk | Sign | Action / kill |
|---|---|---|---|
| R1 | "First" is not true (K1 to K4) | kb finds an abundance from NR or gravity-lattice inflation | reframe to claim B (comparison) before any production; decided by the user |
| R2 | The collapse step dominates the uncertainty: criteria differ by orders of magnitude (the 36 orders of arXiv:2510.09303) | averaged and shell criteria differ by more than a factor 100 in beta at converged band | quote both; headline becomes the NR/delta-N RATIO at fixed criterion (robust to the criterion at first order); abandon absolute beta (claim B) |
| R3 | UV sensitivity: beta does not converge with the band even for Cbar | P-5 refuted | state the cut as a physical smoothing scale; claim B; no claim A |
| R4 | The CV is a poor predictor (w_c > 0.5 after the cross-entropy round) | P-2(a) refuted twice | splitting (3.4) needs a second source item and about 3x the budget: stop and return to the user |
| R5 | Extreme members break: geodesic slicing in a patch that barely inflates past the feature, guard stops, trapped regions | classes N + T above 5 per cent near nu_c | examine 8 members by hand; if the slicing fails, the lapse options of `scalar_field_3.md` section 5 on a leg; if trapped regions are physical, report them as the second channel and restrict beta to the adiabatic one |
| R6 | The NR prescription itself is ambiguous at the order that sets the tail (F2) | kick-family leg shifts nu_c by more than 2 per cent (factor 3.6 in beta at nu = 8) | this IS claim C; beta quoted as a band |
| R7 | NR does not differ from delta N within errors | ratio consistent with 1 | publish the null result with its precision (a bound on what gradients and constraints do to the tail), as G3 did for nu <= 4 |
| R8 | The early-USR width discrepancy with paper B (F3, cause open) and the variance excess (V) are a defect of our slice, and the tail inherits it | I3's variance leg off by more than 0.5 per cent | settle the slice question (E:HANDOFF "next" item 3: `slice_window = false` member, halved sigma) before P1; no production with an unexplained variance offset above 0.5 per cent |
| R9 | Costs on a 40 GB A100 exceed the estimates by more than 2x, or 384^3 does not fit | D10 | drop X2 to 320^3; budget still holds up to 2x |
| R10 | S6 is delayed | no release within a week | V3 and P1 can run WITHOUT S6 only by brute force (useless for the tail): do phase A, the decks, the one-patch reference for M1 and I0 meanwhile; nothing else |
| R11 | The toy model's link to a mass and to f_PBH is arbitrary | referees | present beta(M/M_H*) as the result, f_PBH as an illustration; M2 or a potential with a full history as future work |
| R12 | Second-agent checks and the rule "prediction first" slip under time pressure | a number in the note without a run id or without its prediction entry | the stage check refuses it; no exception |

Kill of the whole program as designed (return to the user with what was learned): I0 or I2 fails
and the cause is not found in two sessions (the sampler is wrong); or R4 after the upgrade; or R8
unresolved with an offset that maps to more than a factor ten in beta.

## 10. First three steps for tomorrow

1. **Post the two requests** (files under `tracks/orch/delta/pbh/outbox/`, forwarded by the
   orchestrator): to core, item S6 with the specification and tests of section 7.1 and the
   reference `make_shift.py`; to kb (on `anta`), K1 to K7 of section 1.3 with a deadline before P1.
2. **Phase A on the `cpu` partition** (no card): create `tracks/orch/delta/pbh/{analysis,inputs,
   JOURNAL.md}`; write predictions P-0 and the T-a criteria into the journal first; implement
   `compaction.py`, `peaks.py`, `weights.py`, `abundance.py` with tests T-a1 to T-a8 and I0;
   figures looked at; a second agent checks (2.3), (2.6) and (3.3) from this document alone.
3. **Decks and reference for M1**: copy E:`future/sigw_prep/scripts/` (record the commit), rebuild
   the Case I table at P_max = 1e-3, 2e-3, 5e-3, 1e-2 with the box of section 4 (n_p = 4; new N*),
   mode files for n_max = 32 and 64, decks `pbh_caseI_p<amp>_n<N>.athinput` with two draws; check
   the homogeneous background of each table against eta(N) on processors (Track E's criterion 1e-3);
   compute the linear sigma of Cbar_l and the Gaussian nu_c per amplitude, and add the table
   potential to the one-patch sampler. In parallel, once the port tests D1, D2, D5 hold: time the
   128^3 and 256^3 deck on an interactive A100 (D10) — the only card use of the day.

## 11. Blocking [TO VERIFY] items, collected

| # | Item | Blocks |
|---|---|---|
| B1 | K1 to K4: no prior abundance from NR/gravity-lattice inflation; what STOLAS, Caravano II and Joana quote | the word "first", claim A's framing |
| B2 | K5, K6: threshold formulas (averaged 2/5 and its weighting, delta_c(q), q), mass law, type II | every absolute beta |
| B3 | K7: beta -> f_PBH and M_H(k) | the f_PBH axis only |
| B4 | S6 implemented and passing its six tests | everything from V1 |
| B5 | The port tests on Delta and the measured costs (D10); `chi_psi_power` and dump variables of the production deck | budget; the reader |
| B6 | The variance offset and the slice question (R8); I3 | P1 onward |
| B7 | w_c <= 0.3 (P-2a) | the member counts of X1 |
| B8 | A one-patch delta-N reference for the table model M1 | the ratio beta_NR/beta_(delta N) |
| B9 | USR non-linear map for eta = 3.5 with smooth joins (amplitude choice only) | choice of amplitudes, not the claim |
| B10 | The allocation's end date; a `/work/hdd` quota above 1 TB; the job cap on Delta | scheduling of X1 |

## 12. Arithmetic done for this document (login node, Python standard library, seconds)

max of y j1(y) = 1.0631 at y = 2.744; (4/3 x that)^2 = 2.009; C_l,c = (4/3)[1 - sqrt(1 - 1.5 delta_c)]
= 0.490, 0.667, 0.872, 0.912 for delta_c = 0.4, 0.5, 0.587, 0.6; Q(4..9) = 3.17e-5, 2.87e-7, 9.87e-10,
1.28e-12, 6.22e-16, 1.13e-19; the w_c table of 3.3 from Q(nu_c/sqrt(1 + w_c^2)); patches
(2 pi n_p/2.744)^3/(4 pi/3); hemisphere mode counts (2 pi/3) n_max^3; beta for f = 1 from
f = 3.8e8 beta (M/M_sun)^(-1/2); k(M) from M_H = 17 M_sun (k/1e6 Mpc^-1)^-2. None of these is a
result of the program; each is recomputed by a registered run before it is quoted in the note.

## 13. Addendum: independent cross-check by a second design session, and three additions

Provenance. A second design session worked from the same brief on 2026-12-04, independently, and
found this file already in place when it went to write its own (06:39 CST). It did not overwrite
it: sections 0 to 12 above are untouched, and this section holds only what the second derivation
confirms, where its numbers differ, and what it adds. Labels as above. Arithmetic of this section:
a few seconds of NumPy on the login node; nothing is a result.

### 13.1 What the independent derivation confirms, and where numbers differ

Confirmed by a separate route [JUDGEMENT that two derivations by sessions of the same model count
as one check, not as the second-agent check of 6.4]:

- (2.3) from the density contrast directly: delta_com = -(4/9)(aH)^-2 e^{-2 zeta}[zeta'' + 2 zeta'/r
  + zeta'^2/2], dM = 4 pi rho_b Int delta R^2 dR, integrand = d/dr[e^{zeta}(r^2 zeta' + r^3 zeta'^2/2)]
  (checked term by term), giving C = -(4/3) r zeta'(1 + r zeta'/2). Same result.
- (2.6): the kernel y j1(y), its maximum 1.0631 at y = 2.7437, C_l = 1.4175 mu for the sinc
  profile; C_l,c = 0.872 and mu_c = 0.615 for delta_c = 0.587; type II from mu = 0.941.
- The limits 2/5 and 2/3 of delta_c(q) (from the incomplete-gamma asymptotics).
- 3.2: read in the source, not only in the interface: `ScalarField::NoiseDrawAlpha`
  (`athenak/src/scalar_field/scalar_field_noise.cpp` lines 524-548) and `DrawsSecond`
  (`scalar_field_draws.cpp` lines 167-189) fill `alpha_re/im(dof, q)` with z sqrt(1/2) from
  `rng::Normal2` once per epoch, and nothing else draws [VERIFIED]. This is also the one place
  where S6 adds its shift.
- (3.3): the translation-mixture weight, its proof, and E_q[w] = 1 as a test every ensemble must
  pass [wrong for a bounded-support g: section 14]. A literature anchor for this change of measure for excursions of Gaussian fields is
  arXiv:1005.0812 (Annals of Applied Probability 22, 1167) [existence ABSTRACT; whether its
  construction is this mixture: TO VERIFY, add to K-list].
- Plain mean shift (the special case of 3.4, row 1): relative variance per member
  e^{nu^2} Q(b + nu)/Q(b)^2 - 1, which is sqrt(2 pi) b/2 - 1 at nu = b (4.0 at b = 4, 9.0 at
  b = 8); a Monte Carlo of 4e5 samples gives relative standard deviations 2.12, 2.61, 3.03 at
  b = 4, 6, 8 and Q(8) to one per cent [ESTIMATE]. So even the unconditioned shift costs linearly
  in nu; the conditional form of 3.3 is better, never worse.

Numbers that differ:

- Mode counts, exact by enumeration: 8538, 68532, 548958, 4289239 wave vectors in the hemisphere
  for n_max = 16, 32, 64, 127 (3.2 quotes the estimates 68 600 and 549 000; 68532 is also the mode
  count in the G1 row of `coord/GATES.md` [VERIFIED]).
- The ultraviolet loss of the SHELL variable (2.3 quotes 5 per cent of var(C_l) at k_max = 6.4 k_p).
  For the idealised Case I shape, k^4 below the peak and k^-1 above, at the radius of largest
  variance (r k_p = 2.33): total var(C_l) = 1.44 P_max (not 2.01 A of a narrow peak), and the
  share above the cut is 31.6, 18.5, 15.6, 7.8, 3.9 per cent for k_max = 2, 3.4, 4, 8, 16 k_p; the
  share below k_p/8 is 3e-8. At P_max = 1e-2 the cut at 4 k_p moves the Gaussian nu_c of the shell
  criterion from 7.27 to 7.91, a factor 140 in Q. For k^-2 the share above 4 k_p is 2.7 per cent,
  for k^-3 0.5 per cent (8 per cent in Q) [ESTIMATE]. This strengthens the choice of the averaged
  variable Cbar as primary, and adds a criterion for the secondary one: the shell criterion is
  quoted only for a model and band whose linear loss above k_max is below 2 per cent, which Case I
  (k^-1) meets on no box of this plan and the steep side of M2 does.
- Gaussian nu_c for that idealised shape with the shell criterion (C_l,c = 0.872), full band:
  7.3, 5.1, 4.2, 3.3 at P_max = 1e-2, 2e-2, 3e-2, 5e-2. Section 4's table is in terms of the
  integrated power A of a narrow peak; for the broad Case I shape the row's P_max = 2e-3 to 1e-2
  sits at Gaussian nu_c above 7, so the non-Gaussian enhancement must carry the lower amplitudes
  into the window. Compute sigma of Cbar_l for the real table spectrum before fixing the pilot's
  amplitudes (already step 3 of section 10); if nu_c exceeds 9 at 5e-3, add P_max = 2e-2
  (Delta N_USR = 2.11 by the row check of E:`future/sigw_prep/results/reconstruct.json`:
  1.44, 1.73, 2.02, 2.31, 2.60 e-folds for 1e-4 to 1 [VERIFIED]).

### 13.2 Addition 1: exact strata by screening seeds, with NO source change (changes risk R10)

R10 says that without S6 only brute force is possible. That is not so. The collective-variable
field nu_x(z) of a seed is a function of the draws alone and the twin `python/nrpic/rng.py`
returns the code's bits, so it can be evaluated for very many seeds without any simulation
(about 2.7e5 normals and one small FFT per seed at n_max = 32; milliseconds [ESTIMATE, to be
timed on 1e6 seeds]). With s(z) = max over cells of nu_x(z):

1. screen N_scr seeds on the `cpu` partition (`bbgx-delta-cpu`), record s per seed;
2. bin s into strata b with fractions pi_b = n_b/N_scr (binomial error; the upper strata can be
   checked against the expected number of maxima of a Gaussian field);
3. run in NR, with the RELEASED code and each member's own seed, J_b seeds drawn uniformly from
   each stratum;
4. E_p[F] = Sum_b pi_b mean_b(F), var = Sum_b pi_b^2 var_b(F)/J_b.

This is exact stratified sampling from p itself: no shift, no weight formula, no translation
argument (s is translation invariant). Reach: the rarest stratum has probability about
10/N_scr per box. With 1e8 seeds, 1e-7 per box, i.e. s up to about 6 for a box of 183 patches;
with 1e10 seeds (of the order of 1e4 core-hours [ESTIMATE]) s up to about 7. It does not reach
nu = 8 to 9; S6 stays necessary for the dark-matter window.

Use: (i) I3 at nu = 3 to 6 and the lower strata of the pilot P1 can run before S6 is released,
so V3 does not wait for core; (ii) a permanent cross-check of S6 and of `weights.py`: two exact
samplers that share only the twin must give the same weighted tail at s = 5 to 6. Add to phase A:
`screen.py` with the test "histogram of s over 1e6 seeds against the Gaussian-field expectation
and against brute-force fields". Prediction to register (P-B): the S6 estimator and the screened
strata agree on the weighted number of cells above the threshold and on p_coll in the overlap
strata within 3 combined standard errors; a disagreement with I0 passing means S6 or its weight
bookkeeping is wrong, not the physics.

The unsampled bulk is the same in both methods: strata below the lowest sampled one contribute
E_p[F; s < s_lo], bounded only at the brute-force level (rule of three). The closure test is the
one of 3.3 (truncation): the integrand phi(nu) p_coll(nu) must fall on both sides inside the
sampled range.

### 13.3 Addition 2: a paired separate-universe twin on the same draws (complements B8)

The headline ratio beta_NR / beta_(delta N) of section 0 is taken against a ONE-PATCH reference:
it carries the sample variance of both sides and the open variance offset (R8). A sharper
comparison: for every NR member, evolve every cell as its own homogeneous universe driven by the
SAME draws (each cell receives the same mode amplitudes through the same window, without
gradient terms between cells), read with the same map and the same compaction pipeline. The
per-member difference of Cbar at the conditioned peak, and the shift of nu_c, then have no
sampling noise from the draws, as in the paired legs of 5.4. It is a set of N^3 uncoupled
ordinary differential equations (128^3 cells are cheap on processors), the class of reference
Track E's `langevin/` belongs to. Whether decision 0010 lets it live in Python or wants it as an
option of the code is the orchestrator's ruling [JUDGEMENT; ask]. Caveat to state with it: the
separate-universe system with sigma = 1 overshoots the linear variance by 13/9 (E:`langevin/README.md`
[VERIFIED]), so the twin runs with the reference's sigma = 0.01 timing of the same modes, which
is exactly the comparison leg (f) of 5.4 prepares.

### 13.4 Addition 3: a surface form of the geometric compaction (beside (2.5))

For a closed surface S in the constructed slice with mean curvature H_S (sum of the principal
curvatures), area A and R_A = sqrt(A/4 pi),

    g_W(S) = 1 - (1/16 pi) Oint_S H_S^2 dA,        C_W = f g_W.

For a round coordinate sphere in a^2 e^{2 zeta} delta_ij, H_S = (2/R)(1 + r zeta'), so
g_W = 1 - (1 + r zeta')^2 and C_W equals (2.3) exactly; g_W is 2 M/R_A of the Hawking mass of S
in a slice with vanishing extrinsic curvature [BACKGROUND]. It needs the metric on the sphere
only, no volume integral of second derivatives, so it is cheaper and less noisy than (2.5) at
r_m of 14 cells; the pair (C_R, C_W) against C[zeta_bar] is the asphericity and tensor-part
diagnostic. Test: as T-a4, on the data of T-a1 and with an injected tensor mode.

Remark that belongs in the paper's section on the observable: during inflation the density
contrast on the comoving slice is suppressed by the slow-roll parameter (f(w) -> 0 as w -> -1),
so a mass excess measured in the inflating box is not the collapse variable. What inflation
hands on is the intrinsic geometry g = 1 - (dR_A/dl)^2 of the uniform-field slice; the factor
f = 2/3 is put in by the radiation era. This is why the chain goes through zeta and not through
a quasi-local mass of the run [JUDGEMENT].

### 13.5 Changes this addendum proposes to the plan above

- Section 9, R10: replace "only by brute force" by the screening method of 13.2; V3 and the lower
  pilot strata do not wait for S6.
- Section 7.2: add `screen.py` (13.2) and, after the ruling, `su_twin.py` (13.3); add the Willmore
  form to `ricci_compaction.py` (13.4).
- Section 2.3 and R3: quote the shell criterion only under the 2 per cent band criterion of 13.1.
- Section 11: add B11, the ruling on the separate-universe twin; and to K-list the construction of
  arXiv:1005.0812.
- Section 10, step 2: time the seed screen on 1e6 seeds in the same `cpu` job.

## 14. Amendments of 2026-12-04 after two independent readings

Two readings that did not see each other: the phase A implementation (branch delta/pbh-analysis,
run orch-20261204-135344-db43c2e, its JOURNAL entries 0-5) and the second-agent check of section 6.4
(branch delta/pbh-check, `checks/CHECK-2.3-2.6-3.3.md`, which read only sections 2, 3, 6.4 and 12 of
this file). Orchestrator's journal entries 22 and 28. Where they agree, the text above is amended.

1. (2.3) with (2.4) and (2.6) HOLD as written (both readings; check: four forms agree to 2.5e-14 for
   amplitudes 0.05 to 2.5; maps against analytic C(r) to 9e-16; phase A T-a3, T-a4). Conditions now
   written down: f = 2/3 is radiation only; the integral in (2.3) is over r, not over R, for type II;
   Cbar (section 2.5, non-linear, areal weight) and Cbar_l of (2.6) (linear, coordinate weight) are
   different functionals; (2.6) is exact for the band-limited interpolant of the lattice field, with
   the continuum |k| = 2 pi |n|/L (a finite-difference wave number moves C_l by +0.6 per cent), a
   small-y series at k = 0, and r < L/2; the NR zeta is not band limited, so a reader test on a
   field of width 0.7 to 1 cell (0.2 to 1 per cent) belongs in Z1.
2. (3.3): E_{q_0}[w F] = E_p[F ; S], S = "some centre has nu_x in the support of g". E_q[w] = P_p(S)
   (check's toy: 0.16176 +- 0.00032 against brute force 0.16143 +- 0.00015; phase A: 0.0090 +-
   0.0025 against 0.0092). Exact for any g: E_q[w N_in] = N_x [Q(nu_lo) - Q(nu_hi)], N_in the number
   of centres in the support. For beta this costs nothing when nu_lo lies below every nu at which a
   box can hold a collapsing peak (p_coll(nu_lo) = 0); the strata, or a share of unconditioned
   members (g > 0 everywhere), must guarantee it, and P1 checks p_coll at the lowest stratum.
3. Bound: w <= N_x min over centres in supp g of phi/g <= N_x phi(nu_lo)/g(nu_lo). The bound with
   nu_max is void when nu_max lies above nu_hi (0.4 to 1.9 per cent of the check's members).
4. Implementation requirements, each a measured bias when broken (check's toy at nu 6 to 9): the nu_x
   grid contains the conditioning point and is shifted by whole mesh cells only (half a cell off:
   +4.0 per cent, 17 s.e.; with S6's default centre the grid is the cell CORNERS: phase A,
   `weights.nu_field`); every cell is a centre (every second cell: -2.3 per cent, 6 s.e.); no
   self-normalisation (biased by 1/E_q[w]); the shift (S6) and the weight use the same shell table;
   F is invariant under cell shifts through the whole chain, peak finder included; noise_draws =
   independent.
5. The plain weight phi/g(nu_0) fails by BIAS, not variance: it estimates E_p[F ; nu_0 in supp g]
   (factor 15 to 28 low in the check's toy, 1e-4 in phase A), with a normal-looking n_eff.
6. Error bars (phase A, T-a8): with 6 unit strata x 32 members the +-3 s.e. interval covers the truth
   in 91.5, 79.5 and 53.5 per cent of replicas at w_c = 0.1, 0.2, 0.3. Replaced by item 9.
7. Peak finding at n_max = N/4 loses 8 to 16 per cent of the lattice maxima of Cbar_l: thresholds use
   the polished maximum (phase A, `peaks.py`).
8. (2.8) refers beta to the reference time a_*, the f_PBH conversion of 2.6 to formation: a factor
   sqrt(M_H(r_m)/M_H*) per bin between them, to be settled with K7.
9. Allocation with honest errors (run orch-20261204-143645-77ba97d; analysis journal entries 6-9;
   `analysis/allocation.py`). Strata of width 0.25 on [5, 11) and an open top stratum; nu_t drawn
   from phi restricted to the stratum, so g/phi = (n_s/n)/P_s is constant on it; 2 scouting members
   per stratum, then batches of 48 by Neyman allocation on a probit fit of the members so far.
   nu_lo is the highest edge below which the fitted phi p_coll holds at most 5 per cent of its sum;
   that share is added from the fit and quoted separately (must stay below 10 per cent); beta is
   direct above nu_lo. Error: the anchored interval (Beta posterior per stratum with one
   pseudo-observation at the fitted probability, event sizes resampled, central 99.73 per cent).
   Relative variance R/n with R = 2.6, 28, 205 at w_c = 0.1, 0.2, 0.3; realised scatter 0.06 dex at
   192 members (0.1), 0.12 at 384 (0.2), 0.15 at 1536 (0.3); members per amplitude for 0.15 dex and
   coverage >= 95 per cent: 192, 384, 1536. Plain +-3 s.e. undercovers at w_c = 0.3 at every count.
   Checks in P1: no collapse among scouting members below nu_lo where the fit expects fewer than
   0.05 (else nu_lo moves down one stratum); (1/n) Sum w N_in = N_x Q(nu_lo) within 3 s.e.; w <=
   N_x/min c_s for every member. Failed as written in the study (kept on record): coverage 0.935 at
   w_c = 0.2 with 192 members; 0.865 and 0.940 at w_c = 0.3 with 192 and 384; mean/exact 1.53 +- 0.13
   at w_c = 0.3 with 384; lattice mean weight 0.30-0.34 of N_x Q(nu_lo) against a predicted factor 2.
   Open: skewness against steering bias at small n; the model share tested only against an exact
   probit; the model share must be fitted on the functional it is applied to.

10. M1 built and smoke-tested (delta/pbh-m1, merged; m1/JOURNAL.md entry 7.1 lists the design points
   found wrong). Memory: 128^3 4.0 GB, 256^3 27.4-28.9 GB, 384^3 92-98 GB (one H200; not one
   A100), 512^3 about 220 GB. Cost: 0.022 card-h per 128^3 member, 0.47 per 256^3 member. The
   non-linear map for Case I is zeta = -2 ln(1 - zeta_G/2) (one-patch delta N, within about 1 per
   cent to 10 sigma), not -(1/3) ln(1 - 3 zeta_G); local f_NL = 5/12 at second order. The
   cutoff-safe collective variable is Cbar_l at r0 k_p = 2.89 (var = 1.11 P_max); the averaged
   criterion is the stable one (shell criterion with fixed delta_c differs by five decades in Q at
   1e-2). Gaussian nu_c: 26.5, 18.7, 11.9, 8.4 at P_max = 1e-3, 2e-3, 5e-3, 1e-2 (with the map
   20.0, 14.2, 9.0, 6.3). Amplitude grid from now on: 1e-3 (linear anchor of the ladder), 2e-3, 5e-3
   (needs S6), 1e-2, 1.5e-2, 2e-2 (screening reaches the last three); the first production
   ensembles are the screened strata at 1e-2 and 2e-2 plus unscreened plain members at every
   amplitude (they also serve the power spectrum and bispectrum, section 15 item 4). Dumps: keep
   zeta maps and catalogues for every member, raw dumps for every 16th (all dumps about 0.85 TB).
11. Collapse leg scoped (delta/pbh-collapse, merged; collapse/README.md, collapse/JOURNAL.md entries 0-3).
   Verdict: feasible after core item C1 (radiation fluid in nrpic_cosmo read from a file carrying the
   full metric, K, A_ij, lapse, density and velocity; about 250 lines) and, conditionally, C2 (the
   lapse-ratio refinement ladder without particles). Tested: dyn_grmhd's ideal gas with Gamma = 4/3 and
   a tracer rest mass of 1e-8 reproduces the exact p = e/3 shock tube (plateau within 3.4e-4, shock
   0.16 cell; run orch-20261204-152922-b95636c, figure collapse/fig/radtube.png looked at), so no
   equation-of-state item (C3) is needed. Initial data on the K = -3H radiation slice are algebraic in
   zeta (no elliptic solve), derived by hand, not yet checked numerically. Cost (estimate, factor 3):
   2-6 A100 card-h per run; validation V0-V6 plus a 16-peak pilot 260-780 card-h, plus 32 peaks
   420-1260; gate: first run above 8 card-h cuts the plan. The leg measures w_c (section 14 item 9):
   at nu = 8 a 2 per cent threshold scatter multiplies beta by 2.3. C1 is drafted, not sent; it queues
   behind S6 for core. Fallback if the leg slips: beta across threshold prescriptions with a smeared
   threshold, headline quantities first-order insensitive to the threshold (beta_NR/beta_deltaN at the
   same prescription; the amplitude for f_PBH = 1).
   Addendum (initial-data writer, collapse/JOURNAL.md entries 4-8, merged 21fa1b4e9): collapse/radiation_id.py
   writes the 20 arrays C1 must read (14 if conformally flat). Checks: smooth map, constraints 3e-13;
   real M1 map (p1e-2 128^3, first-order zeta only) Hamiltonian/momentum 2.7e-3/8.9e-4 native, 2.2e-5/
   5.4e-6 at 192^3 (spectral convergence; the native prediction < 1e-3 failed by 2.7); against the
   exact linear growing mode the data needed a trace term, (C.2b), after which density is off by
   -0.016 x^4 and momentum by (4/15) x^2 (x = k/aH); spherical peaks q = 1, 3 recover C(r) and C at r_m
   to the expected x^2 term. Requirements found: with fourth-order differences the restart mesh needs
   about 8-12 points per shortest wavelength (0.078/0.050 at 4 points), so the restart must be finer than
   the member's mesh or the band limit lower; V2 runs first at q = 1 and 3 (q = 0.5 has an r^3 cusp and
   converges only algebraically; use q = 0.75 or a two-resolution tolerance). Still open: the check on a
   non-linear zeta map of a production member and on a peak sub-box at restart resolution.
12. Seed screen built and run (delta/pbh-screen 8cccb2359, merged cda8139a8; screen/JOURNAL.md entries 0-9).
   Twin of the code's draws exact to 0.9e-10-2.8e-10 per wave vector on five seeds (processor build; card
   half queued as task 25-pbhscreen-cardtests); exact Gaussian identities and brute-force fields hold on
   2^20 M0 seeds. On meshes above 32^3 a full-field seed costs 12.7 seeds/s per core, so the screen
   stratifies on a proxy s' (max over a 32^3 sub-lattice of Cbar_l/sigma with |n|^2 <= 64, 95.5 per cent
   of the variance; s - s' = +0.30 +- 0.165, correlation 0.875) and records the full s of every selected
   member; stratification is exact for any function of the draws, so the proxy costs variance, not bias.
   M1 at P_max = 1e-2: 1.05e8 seeds, nine strata of 0.5 in s' from 2.5 to 7.0 with 32 members each
   (results/strata_m1_p1e-2_full.json, .list: 288 members, full s up to 7.37); the tail is fatter than
   predicted (P(s' > 6) = 9.8e-6); [7, 7.5) needs about 2e9 seeds (11 lane-hours at 32 cores). M0: strata
   for both tails from 4.2e6 seeds. Open before production: the sign of zeta against the code's R (I2),
   which decides whether the maximum-tail lists are the peaks; the lists assume the minus sign of 3.2 and
   every record holds both tails. Adopted for 13.2 (the agent's proposal): s may be any function of the
   draws; above 32^3 the screen uses the proxy and records the full s of members; the Gaussian-maxima
   expectation is a check only where R_* exceeds about 2 cells (it failed by up to 1.49 on the M0 field with
   R_* = 1.3 cells, held to 1.03-1.09 for the M1 proxy); the `.modes` record holds shell factors, not draws.
13. Linear rung R0 in the code's gauge (TH-1, delta/pbh-th1 0a4eea5ec, merged; techpaper section 04).
   On geodesic slices zeta_S is not zeta even at order (k/aH)^0: zeta_S = -H Int eps1 R dt + ..., 8e-6 of R
   in M1 at N_f; the curvature perturbation sits in delphi and the reader's map carries it (adopted: leg
   5.4(f) judges the reader, not zeta_S or delphi; the zeta_S entry of the observables table reads
   H Int eps1 R dN). NR against R0, paired with each member's own draws: the STATE (delphi, zeta_1) is
   linear to 1e-4-1e-3 up to peak power 0.1 (second order 6e-3 sigma_zeta, set at the USR exit), while the
   READER departs as 0.31-0.36 sigma_zeta, reproduced within 0.88-1.02 by the one-patch map applied to a
   Gaussian field (an estimate). 32^3 processor ensembles plus single 128^3 members; the 13 card tasks at
   128^3 (30-32-th1-*) are queued.
14. Non-Gaussian rungs R1-R3 (TH-2, delta/pbh-th2 1d04d6be0, merged; techpaper section 05). After the first
   join Case I is one quadratic potential (V''/H^2 = -7/4, Wands dual), so delphi is Gaussian and
   zeta = -2 ln(1 - zeta_g/2) exactly; f_NL = 5/12, g_NL = 25/108, tau_NL = 1/4. In-in tree bispectrum on
   1239 box triangles 0.384-0.417, local in shape (the bulk part -0.033 to -0.010 is the only shape
   dependence); one loop Delta P/P = sigma^2/2 plus a convolution term below 0.5 per cent. Section 4's map
   for M1 is -2 ln(1 - zeta_g/2) (adopted). beta with ONE fixed threshold on Cbar_l (c_c = 0.883):
   P_max for beta = 2.6e-15 is 1.150e-2 (R0), 1.070e-2 (R1), 1.006e-2 (R2), 8.38e-3 (R3), 6.53e-3 (M1's
   mean profile with the map). FAILED: the peak pipeline with the averaged criterion has no threshold at
   1e-2 (the non-linear averaged compaction of located peaks sits at 0.39-0.42 with scatter 0.02-0.03 for
   linear Cbar_l from 0.65 to 0.94); its beta values are artefacts. Adopted for 2.5: the criterion is
   defined, and checked to have a sharp threshold on lattice peaks, before any beta is quoted.
   CONSEQUENCE for the PRX claim (orchestrator, journal entry 43): with items 13 and 14, M1 is a model in
   which full NR to N_f is linear in the field and the reader is the exact delta-N map, so NR should
   reproduce R3/R4 by construction: M1 is a precision validation (NR = delta N to a stated per cent), not
   the place where NR can differ. Where NR can differ: models whose potential is not quadratic through and
   after the transition (the sharp family with finite h, M0 at larger amplitude, M2), the evolution after
   N_f, and the collapse itself (C1). Decision on the model for the PRX claim: the user's (asked).

## 15. Target: Physical Review X (the user's decision, 2026-12-04)

The program is written for PRX. What that adds to the PRD-length plan above, and what decides it.

1. Claims. (A) A full-GR computation of the PBH abundance from inflation ["first" only after K1-K4
   and the user's reading]. (B) The ladder: field theory, order by order, against NR for the power
   spectrum, the bispectrum and the tail, modelled on the post-Minkowskian-against-NR figure of
   arXiv:2204.05194 (its Fig. 1); the regime where perturbation theory diverges (sigma nu^3 of order
   one) is where black holes form. (C) The amplitude for f_PBH = 1 rung by rung, and (later phase)
   its scalar-induced gravitational-wave signal for LISA and pulsar-timing arrays.
2. Two papers, both in git and written as the work happens: the PRX paper `note/main.tex`, and the
   technical record `techpaper/main.tex` (one owner per section file; status table updated with
   every outcome; numbers only from registered runs).
3. New work, assigned 2026-12-04: TH-1 (linear rung in the code's variables and gauge: geodesic
   slicing, zero shift, the code's sources and initial slice; branch delta/pbh-th1); TH-2 (in-in
   bispectrum through USR, delta N to all orders, g_NL and tau_NL, one loop, the PDF rung by rung;
   delta/pbh-th2); the estimator agent (P, B, cumulants of the NR output, validated on synthetic
   fields, member counts for sigma(f_NL); delta/pbh-ng); the collapse agent (scoping an end-to-end
   leg from the NR peaks through re-entry to collapse in GR hydrodynamics; delta/pbh-collapse).
4. Plain members for P and B need neither S6 nor screening: M0 and M1 at 128^3 (about 100 s per
   member on one A100), at P_max = 1e-3 (where R0 must hold), 2e-3, 5e-3, 1e-2; counts from the
   estimator agent's sigma(f_NL). They run now on the card queue.
5. What PRX needs that the plan did not guarantee: the dark-matter window (nu = 8 to 9) needs S6
   (screening reaches s = 6 to 7); the collapse step is the main referee target (end-to-end leg if
   the scoping says it is feasible, else robustness across threshold prescriptions); generality:
   M2 becomes required, with the amplitude scan of M1; honest errors: item 9 above.
6. Go/no-go for the PRX framing, after P1: (i) the perturbative rungs spread where NR is measured;
   (ii) NR differs from the best separate-universe rung (R3 or R4) by more than its interval in the
   amplitude for f_PBH = 1, or agrees at a precision that closes the question; (iii) w_c <= 0.2.
   Otherwise return to the user with the alternative (PRL with a PRD companion).
7. The user's decision of 2026-12-04 (afternoon; journal entry 44), after items 13-14 of section 14 showed that
   in M1 NR to N_f is linear in the field and the reader is the exact delta N map: THE NR RESULT OF THE PRX PAPER
   IS THE COLLAPSE, through C1 (and C2): full-GR collapse of realistic three-dimensional non-Gaussian peaks, taken
   with their environment from the NR inflation members, evolved through re-entry to a trapped surface or
   dispersal; this replaces "published radiation-era thresholds applied to the slice" (claim A) and supplies the
   collapse criterion that the averaged compaction does not give on lattice peaks (section 14 item 14). M1 is the
   validation model (NR = delta N to a stated precision; the ladder of claim B). A second model whose potential is
   not quadratic through the transition (the sharp family of TH-2, f_NL = (5/2) h^2/(h - 6)^2) is built at low
   priority, processors only until the collapse path is served. Critical path: C1 (F1-F6), C2 started at once
   (adaptive refinement onto the collapsing region, the user's question of the same afternoon), the program's
   initial-data writer and references, then the collapse pilot on screened members (16 peaks, then 32), with
   card priority over every other task. Go/no-go (ii) of item 6 becomes: the collapse threshold and its
   scatter measured on NR peaks, and beta with it, against beta from the best criterion on the slice.

