# future/f12: first science decks with several scalar fields on release core-v0.12 (F12 first part, F7)

Helper package of E-stoch-inf, batch 59, 2026-12-02 (decision 0058 items F12 and F7; decision 0071). Executable: the
release processor build `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena` (core-v0.12, read-only); 0 card-hours.
Specification `../plan/mf/SPEC_MULTIFIELD.md` with its accepted amendments (section 8), Track E's independent check
`../mf_check/CHECK.md`, interface `coord/INTERFACES/multi_field.md`. Predictions and outcomes, failed ones included:
`JOURNAL.md` (entries 0-9). Labels as CLAUDE.md; every number carries a run id.

**Decision 0069, said once for every second-order number below:** the release's kicks are first order; the kick
option completed at second order (`noise_kick_consistent`, branch `core/kick-order2`) is not in core-v0.12 and does not
run with several fields; the first-order formalism does not fix second-order scalar quantities. Every even part,
sign-pair or f_NL-like number of this package is the first-order kick's number and may change by order one under a
second-order completion.

## Contents

| Path | What |
|---|---|
| `JOURNAL.md` | predictions before each run, outcomes after (entries 0-9) |
| `CARDS.md`, `inputs/card_f12.list` | the 128^3 card entries proposed to the lead (C1 = SPEC M8, C2, C3), criteria fixed before any card run, card-hours, disk |
| `scripts/f12ref.py` | references: `make` (decks and mode files; my Bunch-Davies modes on paper B's background), `predict` (spectator power and energy, second-order estimate, transfer T_RS by my own integration in e-folds, separate-universe delta N, f_NL, one-point detectability); extends `../plan/mf/twofield_ref.py` (imported) |
| `scripts/f12ana.py` | analyses: `kicks` (M10, M11), `cross` (M12), `step` (M11 at half the step), `spect` (spectator spectrum, chi-R correlation), `twin` (amended M1 (ii)), `pair` (second order by the spectator's sign and scale), `cmp` (even parts across meshes), `turn` (transfer through the turn, overall sign pair); uses Track E's `../mf_check/mfcheck.py`, `mfref.py` (imported, with this directory's inputs) |
| `scripts/run_list.sh` | processor runs of a list file with the release build (`MAXJ` at a time) |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/` | decks `SPQ{32,64}{p,m,z,p2}` (paper B's quadratic inflaton + massless spectator, spectator mode scale +1, -1, 0, +2), `SF32` (single-field twin = paper B's deck), `TQ32{p,m}` (double-quadratic turn of mf_check M4, both scales +1, -1); mode files `SPQ_modes.txt` (u_11 from the release's `ladder/inputs/modes_n64.txt`, u_22 mine), `TQ_modes.txt` (copy of `../mf_check/inputs/M4_modes.txt`, byte-identical); `cases.json`; run lists `list_a32`, `list_b64`, `list_c` |

## How to rerun (from the worktree root; each step registered)

    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/E-stoch-inf/future/f12 --cores 1 --purpose "..." \
        -- python3 tracks/E-stoch-inf/future/f12/scripts/f12ref.py make '$NRPIC_RUN_DIR'      # then copy decks, modes, cases.json to inputs/
    ... --cores 3 -- bash -c 'MAXJ=3 bash tracks/E-stoch-inf/future/f12/scripts/run_list.sh tracks/E-stoch-inf/future/f12/inputs/list_a32.list'
    ... (list_b64, list_c the same way)
    ... -- python3 tracks/E-stoch-inf/future/f12/scripts/f12ref.py predict '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/future/f12/scripts/f12ana.py <kicks|cross|step|spect|twin|pair|cmp|turn> '$NRPIC_RUN_DIR' [options]

The exact analysis command lines are in the manifests of the runs named below (`../../runs/<run_id>/manifest.json`).
Disk: lean dumps (`dump_vars`, 17 variables, 13 for the twin): 32^3 runs about 0.1 GB each, 64^3 runs about 0.8 GB
each; this package wrote about 6 GB under `scratch/E-stoch-inf/` (README section "Disk").

## Results

Run ids: decks and modes E-20261202-091151-a631058 (make; first make E-20261202-090824-d0f51fc); runs list A32
E-20261202-091438-467508a, list B64 E-20261202-091435-e7305f9, list C32 (see JOURNAL); predict
E-20261202-094103-9abbe1d; analyses A E-20261202-094237-c2a5f8d; C32 runs E-20261202-100956-86439a9; analysis C E-20261202-102117-7896b9e (void
first attempt E-20261202-102040-333007f, JOURNAL entry 5); fit E-20261202-102244-8baca5d; analysis B (64^3)
E-20261202-104253-2709683. Figures named
are in the run directories `scratch/E-stoch-inf/<run_id>/` and were looked at.

### Part 1: a massless spectator beside paper B's quadratic inflaton (SPQ)

Deck: paper B's quadratic case exactly as Track E runs it (`../plan/inputs/f9_sr32.athinput`: m = 0.18288, phi* =
-2.6668, Pi* = 0.02973, seed 20261115, nmax2 = 64, window s = 5, sigma = 1) plus a massless field chi at rest. My
Bunch-Davies integration of the inflaton reproduces the release's mode file in modulus to 5.9e-7, du to 8.3e-7 and
du/u to 1.4e-6 at all 56 shells (a global phase per shell is a convention), which fixes the code's quantum amplitude
H*/m_Pl = 1.8924e-6 for the spectator's mode file [VERIFIED, E-20261202-091151-a631058, `fig_make_u11`].

| Test (criterion of SPEC section 8 / JOURNAL entry 2) | 32^3 (E-20261202-094237-c2a5f8d) | 64^3 (E-20261202-104253-2709683) | Verdict |
|---|---|---|---|
| M10 kick fields I_1, I_2, J vs synthesis from the code's src and my draws (1e-10) | 4e-16 to 6.4e-16, every dump | 6.0e-16, 6.1e-16 (J) | held |
| M11 lockstep u, u' vs my integration (3e-4) | 3.96e-4 (u), 4.04e-4 (u') at worst, 3.05e-4 at the end | 2.4e-5, 2.5e-5 | 32^3 failed as written (RK4 step error; top shell abs(n) = 8 against 6 on S2); 64^3 held |
| M11 at half the step (falls by 16 +- 1) | 15.6 to 16.7 at every dump from t = 1.5 | - | held (fourth order) |
| M11 control "M_IJ diagonal" | identical to the reference (M_12 = 0 on this deck) | - | void |
| M12 phi-chi cross power vs 0 (chi-square p > 0.01) | 55.6 for 54 shells, p = 0.41 | 55.5, p = 0.42 | held |
| M12 vs the realisation's own (1e-3 of sqrt(P11 P22)) | 1.3e-6 (abs(n)^2 <= 9), 5.2e-3 (all) | 1.6e-7, 1.2e-4 | 32^3 failed as written at the top shells (kh up to pi/2); 64^3 held |
| spectator power at N_k + 3 vs own linear field (1e-3 low, 5e-3 all) | 1.8e-4 (k <= k_max/2), 8.1e-3 (all) | 3.9e-6, 1.9e-4 (falls by 45, 43) | 32^3 low held, all failed as written; 64^3 held; the fall (4-64 predicted) held |
| spectator power vs expectation (chi-square p > 0.01) | 71.2 for 54, p = 0.058 | 71.0, p = 0.060 | held |
| spectator ensemble power at the end over (H_k/2 pi)^2 - 1 | -0.0061 at every shell (predict run; core T4: -0.0061 to -0.0064) | - | [VERIFIED by the reference] |
| no chi-R cross-correlation at first order (chi-square p > 0.01) | 51.1 for 54, p = 0.59 | 51.1, p = 0.59 | held |
| amended M1 (ii): spectator off vs the single-field run (1e-5) | 5.6e-7 (phi, K, chi), 2.1e-6 (Pi) | - | held |

Second order (the new question). By the chi -> -chi symmetry of this deck (V_2 even, V_12 = 0, Pi_b2 = 0, no field-2
term in the metric kicks or in the slice's Psi) the runs at spectator scale +s and -s are bitwise mirror images: the
odd part of zeta is exactly zero at every dump (32^3, scale 1) [VERIFIED]. The whole spectator effect on the curvature
perturbation is therefore the even part zeta(s) - zeta(0), quadratic in s. At s = 1 it is 2.0e-8 of rms zeta, near the
rounding floor of zeta (phi = -2.67 with H/Pi = 34), and its scale-2 test fails (ratio 3.27 for 4). The measurement
is therefore made at spectator scales 100 and 200 (list C32, E-20261202-100956-86439a9; analysis
E-20261202-102117-7896b9e, `fig_pair_32s100`; fit E-20261202-102244-8baca5d), every number per unit s^2:

| Quantity (32^3, t = 5.5, N = 5.4; first-order kick, decision 0069) | Number |
|---|---|
| scale test even(200)/even(100) | 4.0000 at every dump (three-term model leaves 4e-5 to 4e-4) |
| rms of the spectator's even part of zeta at scale 1 | 3.28e-13, i.e. 1.8e-8 of rms zeta (1.82e-5) |
| the s = 1 sign pair against it | correlation 0.996 on |n| <= 4, 0.46 on 12-16: right on long wavelengths, rounding near the grid scale |
| separate-universe estimate int dN delta rho_chi / rho_b (E1), per cell | rms 1.48e-12 (4.5 times larger) and anticorrelated: corr -0.55 (cells) |
| correlation with the kinetic part E2 / the gradient part G = E1 - E2, band |n| <= 4 | -0.60 / +0.55 |
| two-variable fit even = a E2 + b G, band |n| <= 4 (all cells) | a = -0.107 (-0.139), b = +0.425 (+0.440), R^2 = 0.65 (0.67) |
| odd part in s (mixed phi-chi terms) | exactly zero (bitwise mirror runs at s = +-1): the chi -> -chi symmetry |
| mesh leg 32^3 (s = 100) vs 64^3 (s = 1 pair, E-20261202-104253-2709683) | band abs(n) <= 4: correlation 0.9991, rms ratio 1.004; 4-8: 0.994, 1.015; 8-12: 0.96, 1.19; 12-16: 0.83, 1.77 (rounding and the 32^3 mesh): the long-wavelength part is converged to about 1 per cent; 128^3 is card entry C3 |

Reading [JUDGEMENT]: the spectator moves the curvature perturbation at exactly second order, by about 2e-8 of it at
paper B's amplitude, i.e. far below anything observable; the energy-density (separate-universe, slow-roll delta N)
estimate is wrong in sign and 4.5 times too large. The code's Z4c form makes d_t K = alpha [R + K^2 + 4 pi (S - 3E)]
(`athenak/src/z4c/z4c_calcrhs.cpp` L629-655), in which a massless field's kinetic energy cancels and its gradient
energy adds expansion; the fitted +0.42 on the gradient part is of that sign and size, the -0.11 on the kinetic part has
no account here. The first-order kick adds the spectator's energy without a Khat kick, so the second-order Hamiltonian
constraint is violated by that energy; a kick completed at second order (decision 0069) would act on exactly this
number, so it is the first-order formalism's answer, not the physical one.

### Part 2: two fields with a turn (TQ, the double-quadratic deck M4 of mf_check)

V = (phi1^2 + 81 phi2^2)/2 in model units (m2 = 9 m1), slice at N* = 29.5 of the model, last crossing of the box's
shells (|n| <= 6) at N = 1.8 after t*, turn rate peaking at 1.45 H at N = 4.75, run to N = 7.26 (32^3, both mode scales
+1 and -1; E-20261202-091438-467508a).

| Quantity | Number | Run |
|---|---|---|
| T_RS per shell, mesh (least squares over the shell's modes, N1 = 2.67 -> 7.26) vs my own integration in e-folds | 1.4e-6 relative for abs(n)^2 <= 9, at most 2.6e-4 at all 31 shells; fit residual 3.3e-4 | E-20261202-094237-c2a5f8d |
| T_RS (in units of 1/(field)) | -26.26 at abs(n) = 1 to -20.5 + 2.3i at abs(n)^2 = 36 | same |
| T_RR | 0.994 to 0.856 | same |
| entropy share of the final P_R per shell | expectation 0.82 to 0.88 with sampling sd 0.07 to 0.36; this realisation within about one sd at most shells (`fig_turn_TQ` (b)) | same |
| delta N (separate universe, full background equations, my mode X at N1, numerical gradient of N(phi, Pi) to the surface H = H(N2)) | T_RS = -26.36 at abs(n) = 1 (0.37 per cent from the modes, (k/aH)^2 = 0.005 at N1); -22.9 at the top shell (15 per cent: the mesh and the modes keep the gradient terms that delta N drops) | E-20261202-094103-9abbe1d |
| slow-roll delta N to the end of inflation (N = 2 pi sum phi_I^2, G = 1) | T_RS = -4 pi phi.e_perp = -26.53: the transfer is complete by N2 | same |
| delta-N f_NL ((6/5) f_NL = N_I N_J N_IJ / (N_K N_K)^2) | 0.0140 (fields, surface H(N2)); slow roll to the end 5/(12 N_*) = 0.0143 (N_* = 29.2) | same |
| one-point skewness of R in the 32^3 box from delta N | <R^3>/sigma^3 = 3.4e-6 against a Gaussian sampling sd of 0.157 | same |
| overall sign pair (scale +1 vs -1): even/odd of R per mode at the end | 3.9e-6 (cells of the zeta map: 3.4e-6); decision 0069 | E-20261202-094237-c2a5f8d |

The published expectation [labels at each item]: the delta-N formalism (Sasaki and Stewart, astro-ph/9507001; Lyth and
Rodriguez, astro-ph/0504045) is cited by Rigopoulos, Shellard and van Tent, astro-ph/0504508v4 main.tex L653-671 and
refs L1465-1471 [VERIFIED as citations]; the formula (6/5) f_NL = N_I N_J N_IJ/(N_K N_K)^2 [BACKGROUND, not read at a
locator in the corpus: TO VERIFY]; for sums of quadratic potentials f_NL = O(1/N) at the end of inflation (Vernizzi and
Wands, astro-ph/0603799) [TO VERIFY: not in the corpus]; that super-horizon evolution in several fields "can lead to
potentially observably large non-Gaussianity" (astro-ph/0504508v4 main.tex L938-941, referring to their astro-ph/0506704
and astro-ph/0511041) [VERIFIED as their statement]; whether astro-ph/0511041 computed this very mass ratio and the
size of its transient f_NL during the turn [TO VERIFY: not in the corpus]. The kb survey F7 (`origin/kb/main:
tracks/kb/future_work/SURVEY.md` L231-266) has no multi-field f_NL locator; F12 (L358-390) cites astro-ph/0504508
without source, but its source is in `kb-data/raw/arxiv/astro-ph_0504508/v4/src/main.tex`.

What a lattice run can add [JUDGEMENT]: (i) the transfer with the gradient terms of shells not far outside the horizon
when the turn begins (the mesh and my mode integration agree to 2.6e-4 where delta N is off by up to 15 per cent);
(ii) the paired, sampling-free second-order field of the overall sign pair (C2 of CARDS.md), which delta N predicts as
(1/2) N_ab dX_a dX_b plus the transfer of the second-order data at N1 - but on this code that field depends on the
second-order completion of the kicks (decision 0069) and needs a second-order gauge map before it can be compared;
(iii) not a bispectrum at physical amplitude: the one-point skewness is 5e4 times below the sampling scatter of a
32^3 box, and a larger box gains only as the square root of the number of its modes.

## Disk

About 3.6 GB under `scratch/E-stoch-inf/` (64^3 list B64 about 2.6 GB with 23 lean dumps per run; 32^3 lists A32 and
C32 1.05 GB; analyses a few MB). Nothing deleted.

## Not done (stated plainly)

- The 64^3 run at spectator scale 100 (the 64^3 leg used the s = 1 pair, rounding-limited near the grid scale) and
  every 128^3 run: card entries C1-C3 (CARDS.md), not queued (helpers do not queue).
- M4/M8 at 64^3 and 128^3 for the turn (C1); the second-order field through the turn beyond a size statement (C2 and a
  second-order gauge map, which does not exist here).
- A curvaton-like case with an analytic delta-N f_NL (PLAN F7-c): no locator in the corpus (kb request below).
- Three or four rolling fields, coupled potentials beyond the double quadratic, tensor sources beside two fields: not
  run in this package (core's T15/T16 and mf_check covered parts on the branch).
- The kick option of decision 0069 with several fields: it does not exist for several fields; no completed number.

## Requests

To the lead of E-stoch-inf:
1. Enter the card entries C1, C2, C3 of `CARDS.md` in that order (0.65 card-hours in all, about 17 GB), or decide
   against them; the helper did not queue them.
2. Two amendments of `../plan/mf/SPEC_MULTIFIELD.md` for decks with a larger mode set (both failed as written here at
   32^3 with nmax2 = 64, the code being right): M11's 3e-4 should scale with the top shell as 3e-4 (|n|_max/6)^4 at cfl
   0.25 (the deviation is the RK4 step error: it fell by 15.6-16.7 at half the step); M2/M12 "all shells" bounds should
   apply only to shells with k h <= 1.2 at the mesh in question (the failures sit at k h up to pi/2), the low-shell bounds
   unchanged.
3. Mark run E-20261202-102040-333007f as superseded (a bug in my analysis, JOURNAL entry 5); its repeat is
   E-20261202-102117-7896b9e.
To core:
4. Decision 0069 with several fields: the release's first-order kick adds a spectator's energy without a Khat kick, and
   the spectator's whole second-order effect on zeta (this package: 1.8e-8 of zeta per unit s^2, opposite in sign to the
   separate-universe estimate) is exactly the kind of quantity a second-order completion changes. If the consistent-kick
   option is generalised to several fields, the SPQ decks of `inputs/` with scales 0, 100, 200 are a ready test (the
   chi -> -chi mirror symmetry makes the odd part exactly zero).
5. Not blocking: say in `multi_field.md` that with V even in a field at rest and no coupling the runs at +s and -s of
   that field's mode scale are bitwise mirror images (measured here); it is a cheap regression item.
To kb:
6. Fetch and give line locators for: the delta-N f_NL formula (Lyth and Rodriguez, astro-ph/0504045); f_NL of sums of
   quadratic potentials (Vernizzi and Wands, astro-ph/0603799); the bispectrum of the double-quadratic turn and whether
   it uses m2/m1 = 9 (Rigopoulos, Shellard and van Tent, astro-ph/0511041). The README marks these [TO VERIFY].
7. A curvaton-like spectator case with an analytic delta-N f_NL and its locator (PLAN F7-c, still open).
