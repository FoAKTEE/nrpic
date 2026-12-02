# JOURNAL of future/f12 (F12 first part and F7: first decks with several scalar fields on release core-v0.12)

Helper of E-stoch-inf, batch 59, 2026-12-02. Labels as CLAUDE.md. Predictions are written here before each run;
outcomes after it, failed ones included. Every number carries a run id.

## Entry 0 (2026-12-02 01:05 PST): plan

Executable under test: the release processor build `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`
(core-v0.12, read-only); 0 card-hours. Decks:
- SPQ: paper B's quadratic deck exactly as Track E runs it (`../plan/inputs/f9_sr32.athinput`: m, phi*, Pi*, seed
  20261115, nmax2 = 64, window s = 5, sigma = 1) with a massless spectator chi at rest (V_2 = 0, chi_b = Pi_chi = 0);
  32^3 and 64^3 with the same mode set; spectator mode scale s2 in {+1, -1, 0, +2} (the sign pair and the scaling);
  single-field twin SF32 (nfields absent, the release's mode file).
- TQ: mf_check's M4 deck (double quadratic m2 = 9 m1, turn peak about 4.75 e-folds after t*), both mode scales +1
  and -1 (the overall sign pair), 32^3.
- Lean dumps (`dump_vars`) of 17 variables (13 for the twin).

Tests: M10-M12 (SPEC_MULTIFIELD section 8, A2) on SPQ; spectator spectrum against its own linear field and against
the expectation with the sampling error; first-order cross-correlation of chi with R; second order: even part in s2
of the delta-N map against an estimate from the spectator's energy density; TQ: transfer T_RS per shell, mesh against
my own integration in e-folds and against delta N. Decision 0069 caveat on every second-order number.

## Entry 1 (2026-12-02 01:07 PST; committed 01:08 before the run): prediction for the make step

My Bunch-Davies integration of the inflaton (start at k = 1000 aH, background integrated backward from (phi*, Pi*),
amplitude H*/m_Pl = (H*/Mpl)/sqrt(8 pi) with H*/Mpl = 9.4869151038149e-06 of `ladder/scripts/ladder_lib.py` L35)
reproduces u_11 = (Pi/H) R of the release's mode file `ladder/inputs/modes_n64.txt` within 1e-5 relative at every
shell (the release file starts its modes far earlier; a start at 1000 aH leaves about 1/(2 * 1000^2) = 5e-7 of the
other branch). Refuted if any shell is off by more than 1e-4: then my background or my normalisation of the code's
units is wrong, and the spectator's mode file (same machinery) cannot be trusted. A factor sqrt(8 pi) = 5.01 or 8 pi
would show a units error. Off-diagonal elements of my mode matrices: exactly 0 (M_12 = 0).

Outcome of entry 1 (run E-20261202-090824-d0f51fc): FAILED AS WRITTEN. The complex u_11 differs from the release's by
up to |u/u_rel - 1| = 1.52 (same for du): a global phase per shell, not an amplitude. The moduli agree to 5.9e-7 at
every shell. The phase of a Bunch-Davies mode is a convention (the origin of conformal time in exp(-i k tau); the
release's file starts its modes at another time), so the raw complex comparison was the wrong criterion; it says
nothing about the normalisation, which the moduli fix. Not a cause to change the spectator's mode file: the phase of
u_22 relative to u_11 only picks which realisation the draws give, not its statistics. The phase-invariant parts
(|u|, |du|, du/u) are added to the check and the step is rerun (prediction for the rerun: all three within 1e-5).

Outcome of the rerun (run E-20261202-091151-a631058, `fig_make_u11.png` looked at): HELD. Phase-invariant parts of my
inflaton modes against the release's file: |u| 5.9e-7, |du| 8.3e-7, du/u 1.4e-6 at worst over the 56 shells; the
raw complex numbers differ by a phase per shell (1.52 as before). The normalisation H*/m_Pl = 1.8924e-6 of the code's
units is confirmed, so the spectator's u_22 (same machinery) is trusted. Decks, mode files and cases.json of this run
are copied to `inputs/`; TQ_modes.txt is byte-identical to `../mf_check/inputs/M4_modes.txt`.

## Entry 2 (2026-12-02 01:14 PST; time corrected from the commit): predictions for lists A32 and B64 (release build, processors)

SPQ (32^3: s2 = +1, -1, 0, +2, +1 at cfl 0.125; 64^3: +1, -1, 0), SF32 (single field), TQ32 (both scales +1 and -1).
Criteria of SPEC_MULTIFIELD section 8 (A2-A6), fixed before these runs:
- M10: I_1, I_2, J at every dump against my synthesis from the code's `.modes` src column and my draws: <= 1e-10
  (expected about 6e-16 as on S2).
- M11: lockstep u, u' against my integration <= 3e-4 at cfl 0.25 (expected about 1e-4), falling by 16 +- 1 at half
  the step. The control "M_IJ diagonal" is VOID on SPQ: M_12 = 0 identically (Pi_b2 = 0, V_12 = 0), so the control
  integration equals the reference; it is not counted.
- M12: phi-chi cross power per shell against the expectation 0: chi-square over shells p > 0.01; mesh against the
  realisation's own within 1e-3 of sqrt(P11 P22).
- Spectator spectrum: at N_k + 3 against its own linear field within 1e-3 (k <= k_max/2) and 5e-3 (all shells) at 32^3;
  at 64^3 the all-shell number smaller by a factor between 4 and 64 (refuted if it does not fall). Against the
  expectation at the last dump: chi-square p > 0.01.
- First order, chi against R: per-shell correlation, chi-square p > 0.01 (zero cross-correlation at first order).
- Amended M1 (ii): SPQ32z (spectator scale 0) against SF32: <= 1e-5 of the perturbation (mf_check: 5.8e-7 on its deck).
- Second order (SPQ sign pair; delta-N map zeta = -(1/2) ln(chi/<chi>) - (H/Pi)(phi - <phi>)): the even part in s2 is
  second order: the run at s2 = 2 gives even(2)/even(1) = 4.00 +- 0.05 and the three-term model zeta(2) = zeta(0) +
  2 odd + 4 even leaves below 1e-2 of 4 even. Its size and its relation to the spectator's energy density: fixed in
  entry 3 from the predict step, before the pair is read. Decision 0069: these second-order numbers are for the
  release's first-order kick; they depend on the second-order completion of the kicks.
- TQ: transfer T_RS per shell from the mesh (least squares over the shell's modes, N1 = 2.75 -> end) against my own
  integration in e-folds within 1e-3 relative for |n|^2 <= 9 and 1e-2 at all shells (mf_check's M4 on the same deck
  held P_R within 7.9e-4); fit residual (linearity of the mesh) below 1e-3. Entropy share of the final P_R in this
  realisation within 3 sampling sd of its expectation at every shell but one or two.
Refuted (each) if the number is outside the bound; failures stay on record.

## Entry 3 (2026-12-02 01:42 PST; time corrected from the commit): numbers of the predict step, and predictions fixed before the pair and turn analyses

Predict step: run E-20261202-094103-9abbe1d (`fig_predict.png` looked at). Its numbers:
- SPQ: box sigma_R at the end (lattice sum) 1.54e-5; sigma_chi 4.58e-7; the spectator's per-shell ensemble power at
  the end over (H_k/2 pi)^2 is 1 - 0.0061 at every shell (eps_k about 0.0097; core's T4 measured -0.0061 to -0.0064,
  multi_field.md section 7). Spectator energy over rho_b: kinetic about 1e-12 until the last crossing (N = 2.1), then
  falling as a^-6; gradient about 2e-13, falling as a^-2. The separate-universe estimate zeta_2 = int dN
  delta rho_chi / rho_b, with the rms of delta rho_chi taken coherent in time (an upper bound on the rms): 3.7e-12
  (all energy, E1) and 3.0e-12 (kinetic only, E2), i.e. 2.4e-7 and 1.9e-7 of sigma_R.
- TQ (N1 = 2.75 -> N2 = 7.50, turn peak 1.45 H at N = 4.75): transfer of my own integration in e-folds, T_RS =
  -26.26 at |n| = 1 to -19.8 + 1.85i at |n|^2 = 36 (in units of the entropy perturbation's field units), T_RR 0.995 to
  0.822; the growth of shell power N1 -> N2 7.8 to 9.1; the share of the final P_R that comes from the entropy at N1
  is 0.82 to 0.87. Separate-universe delta N with the full background equations (my mode X at N1 contracted with the
  numerical gradient of N(phi, Pi)): T_RS = -26.36 at |n| = 1 (0.37 per cent from the modes, (k/aH)^2 = 0.005 at N1),
  -22.9 at the top shell (15 per cent: (k/aH)^2 = 0.15 there). phi-derivatives only: -26.53; slow-roll end of
  inflation (R_end = -4 pi phi.dphi): -26.53. delta-N f_NL: 0.0140 (fields, surface H = H(N2)); slow roll to the end of
  inflation 5/(12 N_*) = 0.0143 with N_* = 29.2. One-point skewness of R in the 32^3 box from delta N:
  <R^3>/sigma^3 = 3.4e-6 against a sampling sd of 0.157 for a Gaussian field with these modes: unmeasurable by a factor
  of 5e4 at physical amplitude.

Predictions for the analyses (registered after this entry is committed):
- SPQ sign pair. The deck has the symmetry chi -> -chi (V_2 = 0 is even, V_12 = 0, Pi_b2 = 0, the metric kicks carry no
  field-2 term, the slice's Psi has no field-2 term), so s2 -> -s2 maps the solution to chi -> -chi exactly. Prediction:
  the odd part in s2 of phi, Pi, chi, K (and so of zeta) is zero to rounding; I expect bitwise identity of these fields
  between s2 = +1 and -1 if the code's arithmetic is sign-symmetric [JUDGEMENT]; refuted if the odd part exceeds 1e-12
  of the field's perturbation.
- The even part of zeta is the whole spectator effect. rms(zeta_even)/rms(zeta) at the last dump between 3e-8 and
  3e-7 (estimate 1.9e-7 to 2.4e-7 as an upper bound); scale-2 test even(2)/even(1) = 4.00 +- 0.05; per cell the measured
  even part correlates with the energy-density estimate E1 or E2 with coefficient above 0.5, slope within [1/3, 3]
  [JUDGEMENT]. Refuted (the energy-density picture) if both correlations are below 0.3. Decision 0069: whichever way it
  comes out, it is the first-order kick's number; a kick completed at second order would add a Khat kick from the
  spectator's energy and may change it by order one.
- TQ transfer as entry 2 (1e-3 for |n|^2 <= 9, 1e-2 at all shells; fit residual < 1e-3); the mesh's T_RS against
  delta N: within 1 per cent at |n|^2 <= 2, departing as (k/aH)^2 at N1 at the top shells (up to 15 per cent).
- TQ overall sign pair: the even part of R per mode over the odd part at the last dump of order f_NL sigma_R ~ 0.014 x
  5e-5 ~ 1e-6 if delta N governs it, but the 32^3 mesh's truncation of a quadratic field may dominate [JUDGEMENT]: no
  criterion, a size statement only (decision 0069).

## Entry 4 (2026-12-02 01:44 PST; time corrected from the commit): first outcomes of analyses A (run E-20261202-094237-c2a5f8d), and a new run

Outcomes (figures `fig_kicks_SPQ`, `fig_cross_SPQ`, `fig_step_SPQ`, `fig_spect_SPQ`, `fig_twin`, `fig_pair_32`,
`fig_turn_TQ` in the run directory; looked at below, entry 5):
- M10 HELD: I_1, I_2, J against my synthesis from the code's src column and my draws 4e-16 to 6.4e-16 at every dump.
- M11 FAILED AS WRITTEN by a little: lockstep u, u' against my integration up to 3.96e-4 (u, t = 0.79) and 4.04e-4
  (u', t = 1.28), 3.05e-4 at the end, against 3e-4 asked. At half the step the deviations fall by 15.6 to 16.7 at
  every dump from t = 1.5 (16 +- 1: HELD), so the excess is the RK4 step error of the lockstep, larger than on S2
  (1.3e-4 with nmax2 = 36) because this deck's top shell has |n| = 8, not 6 [JUDGEMENT: (8/6)^4 = 3.2 against a ratio
  2.3 measured]. The control "M_IJ diagonal" is void here, as predicted (identical integration).
- M12: chi-square of the phi-chi cross power against 0: 55.6 for 54 shells, p = 0.41: HELD. Against the realisation's
  own: 1.3e-6 of sqrt(P11 P22) for |n|^2 <= 9 but 5.2e-3 at all shells: FAILED AS WRITTEN at the top shells (kh up to
  pi/2 on 32^3 with nmax2 = 64; mf_check had 2.2e-4 with nmax2 = 36). The 64^3 runs decide whether it is the mesh.
- Spectator spectrum at N_k + 3 (54 shells): against its own linear field 1.8e-4 for k <= k_max/2 (HELD, 1e-3) and
  8.1e-3 at all shells (FAILED AS WRITTEN, 5e-3; the top shells, as M12). Against the expectation at the last dump:
  chi-square 71.2 for 54, p = 0.058: HELD. First order, chi against R: chi-square 51.1 for 54, p = 0.59: HELD (no
  cross-correlation at first order).
- Amended M1 (ii): two fields with the spectator off against the single-field run: at most 2.1e-6 (Pi), 5.6e-7 (phi,
  K, chi) of the perturbation: HELD (1e-5).
- TQ transfer: T_RS of the mesh (fit over the shell) against my own integration in e-folds: 1.4e-6 at |n|^2 <= 9 and
  at most 2.6e-4 at all shells; fit residual 3.3e-4: HELD (1e-3, 1e-2; residual 1e-3). Entropy share of the final P_R:
  within the sampling sd of its expectation (to be read from the figure).
- SPQ sign pair: the odd part in s2 of zeta is EXACTLY zero at every dump (bitwise mirror runs): HELD. The even part:
  rms 3.7e-13 at the end, 2.0e-8 of rms zeta: below the predicted band (3e-8 to 3e-7): FAILED. It ANTI-correlates with
  the energy-density estimates (correlation -0.49 with E1, -0.60 with E2; slopes -0.12, -0.15): the predicted positive
  relation FAILED. The scale-2 test FAILED: even(2)/even(1) = 3.27 at the end (3.0 to 3.56 on the way), and the
  three-term model leaves 0.42 of 4 even. A quartic term of 6 per cent at s2 = 1 is not physical with delta chi =
  4.6e-7, so I suspect rounding: the even part is 2e-8 of zeta, near the rounding floor of zeta from phi = -2.67 with
  H/Pi = 34 (a rounding of phi of 1e-14 gives 3e-13 in zeta). Core met the same at scales 2/1 and used 200/100 (T4).
  This is a cause I name only after a run in which it could fail:

Prediction for list C (32^3, s2 = 100 and 200; 64^3, s2 = 100; release build): by the chi -> -chi symmetry the even
part at scale s is zeta(s) - zeta(0) exactly (zeta(-s) = zeta(s) bitwise), so no mirror run is needed.
(a) even(200)/even(100) = 4.00 +- 0.05 (second order once above rounding); refuted if outside.
(b) even(100)/1e4 differs from the s2 = 1 even part by more than 30 per cent rms (the s2 = 1 number is rounding-
    dominated); refuted (my rounding reading) if they agree within 10 per cent.
(c) at s2 = 100 the correlation with the kinetic estimate E2 is negative and below -0.5, slope between -1 and -0.05:
    the first-order kick adds the spectator's energy without a Khat kick, so the Hamiltonian constraint is violated at
    second order and the local expansion feels the extra matter only through the Raychaudhuri equation (deceleration,
    d_t K gains 4 pi (E + S) = 8 pi Pi_chi^2), whose quasi-static response is -E2 [JUDGEMENT; derivation in README].
    Refuted if the correlation is positive.
(d) 64^3 at s2 = 100: even part within 20 per cent (rms) of 32^3's, cell-by-cell correlation above 0.9 (converged in
    the mesh); else stated as not converged.
Decision 0069 applies to all of (a)-(d).

Addendum to entry 4 (01:48 PST, before list C has started; it waits for free cores): I read the Z4c right-hand sides
of the release (`athenak/src/z4c/z4c_calcrhs.cpp` L629-655; `use_z4c` true by default, `z4c.cpp` L171): d_t Khat =
alpha (A.A + K^2/3) + 4 pi alpha (S + E) and d_t Theta = alpha Ht/2 - 8 pi alpha E (kappa1 = 0 in these decks), with
K = Khat + 2 Theta driving chi. So d_t K = alpha [R + K^2 + 4 pi (S - 3E)] (Ht = R - A.A + 2K^2/3): for a massless
spectator S - 3E = -2 |grad chi|^2 and its kinetic energy drops out of the local expansion. My mechanism (c) assumed
the BSSN-like Raychaudhuri form (4 pi (E + S) = 8 pi Pi_chi^2), which this code does not use. Two hypotheses, fixed now:
(c1) Z4c form: on the long-wavelength band (|n| <= 4 of the even field) the even part correlates POSITIVELY with the
     gradient-energy estimate G = E1 - E2 (corr > +0.5), and weakly (|corr| < 0.3) with the kinetic one E2;
(c2) Raychaudhuri form (my entry-4 (c)): corr with E2 below -0.5 on that band.
The s2 = 100 pair decides between them (or refutes both). The analysis now also reports corr and slope against G
and per |n| band. The entry-4 prediction (c) stays on record as written.

## Entry 5 (2026-12-02 02:20 PST): a bug in my analysis, not a result

Analysis run E-20261202-102040-333007f (pair at scale 100, and scale 1 again) is VOID: the scale-squared divisor of
the even part had the same name (s2) as the kinetic estimate's rate inside the time loop, so from the second dump on the
even part was divided by a field and alternated between 1e-11 and 1e6. Fixed in `f12ana.py` (renamed `sc2`); the
earlier analysis A (E-20261202-094237-c2a5f8d) used the code before the scale option existed and is not affected. The
run stays on record as superseded; the analysis is repeated with the fixed script (entry 6).

## Entry 6 (2026-12-02 02:22 PST): outcomes of list C32 and analysis C

Runs: SPQ32s100, SPQ32s200 (E-20261202-100956-86439a9, 300.6 s and 303.6 s); analysis E-20261202-102117-7896b9e
(`fig_pair_32s100`, `fig_pair_32s1`, `fig_cmp_s1_vs_s100` looked at). The mirror runs at -100 were not made: by the
chi -> -chi symmetry zeta(-s) = zeta(s) bitwise (shown at s = 1), so the even part is zeta(s) - zeta(0). Every number
below is per unit s^2 and is the first-order kick's (decision 0069).
- (a) HELD: even(200)/even(100) = 4.0000 at every dump; the three-term model leaves 4e-5 to 4e-4 of 4 even.
- (b) HELD: the s = 1 even part and even(100)/1e4 differ by 44 per cent rms (correlation 0.896); by band of |n| the
  correlation is 0.996 (|n| <= 4), 0.976 (4-8), 0.856 (8-12), 0.46 (12-16): the s = 1 number is right on long
  wavelengths and rounding-dominated near the grid scale, which is why its scale-2 test failed.
- The spectator's second-order effect on zeta at the last dump (t = 5.5, N = 5.4): rms 3.28e-13 per unit s^2 at
  scale 1, i.e. 1.8e-8 of rms zeta (1.82e-5). The separate-universe estimate E1 (coherent bound of entry 3: 3.7e-12;
  the per-cell time integral: rms 1.48e-12) is 4.5 times larger and of the opposite sign.
- (c) as written (entry 4): negative correlation with the kinetic estimate E2 below -0.5 and slope in [-1, -0.05]:
  HELD on cells (corr -0.68, slope -0.15) and on the band |n| <= 4 (corr -0.60, slope -0.11).
- Addendum hypotheses: (c2) corr with E2 below -0.5 on |n| <= 4: HELD (-0.60). (c1) positive with G above +0.5 AND
  weak with E2: FAILED AS WRITTEN (corr with G +0.55, but with E2 -0.60, not weak). Neither the Z4c-K reading alone
  nor the Raychaudhuri reading alone accounts for both signs; kinetic and gradient energies of the same field are
  themselves correlated, so a two-variable fit would be needed to separate them [not done]. Cause not named.
- What is established [VERIFIED, 32^3 only]: the spectator moves zeta at exactly second order (4.0000 on doubling),
  by 1.8e-8 of zeta per unit s^2 on paper B's quadratic deck, anticorrelated with its own kinetic energy, and the
  energy-density (separate-universe) estimate gets neither its size nor its sign. [JUDGEMENT] On this code the
  first-order kick adds the spectator's energy without a Khat kick, so the second-order Hamiltonian constraint is
  violated by exactly that energy (decision 0069); the number is the first-order formalism's and may change by order
  one under a second-order completion. Not converged in the mesh: one mesh only (the 64^3 and 128^3 legs are card
  entry C3).

## Entry 7 (2026-12-02 02:22 PST, committed before run E-20261202-102244-8baca5d): prediction for a two-variable fit of the even part (no new run of the code)

Fit even = a E2 + b G (E2 kinetic, G gradient part of the separate-universe estimate) on the s = 100 even part per unit
s^2 (pair_32s100_last.npz of E-20261202-102117-7896b9e), on all cells and on Fourier bands. Prediction: a < 0 and b > 0
on the band |n| <= 4 with R^2 above 0.5 there (the two single correlations were -0.60 and +0.55 with E2 and G
themselves positively correlated); refuted if either sign differs or R^2 < 0.3. Whatever the fit gives, it describes
the first-order kick's second-order field on one mesh and names no mechanism (decision 0069).

Outcome of entry 7 (run E-20261202-102244-8baca5d; numbers only, no figure of its own: the scatter is panel (b) of
`fig_pair_32s100`): HELD. Band |n| <= 4: a = -0.107, b = +0.425, R^2 = 0.65; band 4-8: -0.216, +0.424, R^2 0.75;
band 8-16: -0.238, +0.160, R^2 0.86; all cells: -0.139, +0.440, R^2 0.67. The long-wavelength even part of zeta is
about +0.42 times the gradient-energy part of the separate-universe estimate minus 0.11 times its kinetic part.
[JUDGEMENT, not a cause] The Z4c form read in the addendum (kinetic energy absent from d_t K, gradient energy adding
expansion with quasi-static weight 1/3 in the metric alone) is consistent with the sign and size of b; the negative a
has no account here.

## Entry 8 (2026-12-02 02:24 PST): predictions for analysis B (64^3, list B64 still running)

Beside entry 2's 64^3 criteria (M10, M12, spectator power falling by 4-64 against 32^3, chi-square p > 0.01, chi-R p >
0.01): the 64^3 sign pair at s = 1 against the 32^3 even part at s = 100 (per unit s^2, Fourier coefficients |n_i| <=
15, `cmp`): on the band |n| <= 4 correlation above 0.9 and rms ratio within [0.8, 1.25] (the long-wavelength
second-order field is converged in the mesh); on 8-16 no prediction (rounding at s = 1 and resolution both act).
Refuted (mesh convergence of the long-wavelength part) if the band-0-4 correlation is below 0.8.

## Entry 9 (2026-12-02 02:43 PST): outcomes of list B64 and analysis B (entries 2 and 8)

Runs SPQ64p, SPQ64m, SPQ64z (E-20261202-091435-e7305f9: 5176, 5259, 5134 s on one core each); analysis
E-20261202-104253-2709683 (`fig_kicks_SPQ`, `fig_spect_SPQ` (32 and 64), `fig_cmp_32s100_vs_64s1` looked at;
`fig_cross_SPQ`, `fig_pair_64s1` written).
- M10 at 64^3 HELD: 6.0e-16 (I_1, I_2), 6.1e-16 (J).
- M11 at 64^3 HELD: lockstep u, u' against my integration 2.4e-5, 2.5e-5 at worst (dt halved: 32^3's 3.05e-4 / 16 =
  1.9e-5 expected for the RK4 step error).
- M12 at 64^3 HELD: chi-square 55.5 for 54, p = 0.42; against the realisation's own 1.6e-7 (|n|^2 <= 9) and 1.2e-4 at all
  shells (the 32^3 failure at the top shells is the mesh: it falls by 43).
- Spectator power against its own linear field: 3.9e-6 (k <= k_max/2), 1.9e-4 (all) at N_k + 3: HELD at 64^3 (1e-3,
  5e-3), falling from 32^3 by 45 and 43 (prediction: between 4 and 64, HELD; sixth-order space and fourth-order time
  together); expectation chi-square p = 0.060, chi-R p = 0.59 (same realisation as 32^3): HELD.
- Entry 8 HELD: the 64^3 even part at s = 1 against the 32^3 even part at s = 100 (per unit s^2): band |n| <= 4
  correlation 0.9991, rms ratio 1.004; 4-8: 0.994, 1.015; 8-12: 0.961, 1.19; 12-16: 0.83, 1.77 (rounding at s = 1 and
  the 32^3 mesh). The long-wavelength second-order effect of the spectator is converged between 32^3 and 64^3 to
  about 1 per cent; the grid-scale part is not, and is not used.
- The 64^3 s = 1 even part relates to the estimates as on 32^3 (|n| <= 4: corr -0.59 with E2, +0.56 with G).
