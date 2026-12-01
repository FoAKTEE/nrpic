# Journal of the fresh verifier of G3, Track E (batch 53, 2026-12-01)

Helper package `stage/G3/verifier/` (decisions 0016, 0061 item 6, 0064 item 3). I produced nothing of what I check.
Read before any run: CLAUDE.md, CHARTER to "Owners", decision 0064, `stage/G3/{VERIFIER_LIST,EVIDENCE,CHECKLIST,OPEN}.md`,
SCOPE 4d with 4d.9 A1-A14, the dump format in `athenak/src/scalar_field/scalar_field_{io,diag}.cpp`, the inflection
potential in `scalar_field.hpp` lines 57-89, the wave initial data in `pgen/nrpic/scalar_field_tests.cpp`. Of the
track's scripts I read, not imported: the docstring and definitions of `zeta/zeta_reader.py` (lines 1-120, the
definition of zeta and of the map), `g3/zeta_table.py` (what "the table map" is) and the sample layout of
`langevin/scripts/ref_spec.py` (columns of the sample files). The task text and g3 entry 21 (read for its run list)
told me the lead's numbers before I computed anything; my recomputation does not start from them.

## entry-1 (2026-12-01 15:10 PST): predictions, written before any run of this package

Definitions I use (mine, from SCOPE 4d.1 and 4d.9 A2/A4/A5): zeta(x) = -1/2 ln(chi/<chi>) + DN(phi, v) - <DN>,
v = Pi/H_cell, H_cell = -K/3 (alpha = 1 on the geodesic slice), DN the e-folds of a homogeneous Friedmann-Klein-Gordon
universe in the code's units (G = 1, H^2 = 8 pi V/(3 - 4 pi v^2)) from (phi, v) to phi_e = background field at
N_e = N* + 15. My map: classical RK4 in N (not in phi, as the track's), all nodes of a 2-D Chebyshev grid in
(phi, v) over the union of the cells of every box at once, crossing of phi_e by cubic Hermite interpolation between
steps; per cell a 2-D Chebyshev sum. Checked against scipy DOP853 in cosmic time at random cells.

V-P1 (reader, analytic field). A 16 x 12 x 8 periodic box of eight MeshBlocks (8 x 6 x 4), id = wave with
n = (1, 2, 3), amp = 0.01, run on the release processor build core-v0.7 to one dump at t = 0, written once in layout
NRSFDMP1 and once in NRSFDMP2 (dump_metric on, constraints off): my reader returns phi and Pi equal to
phi0 + amp cos(k.(x - x0)) and pi0 + amp omega sin(k.(x - x0)) within 1e-15 absolute, chi = alpha = 1 exactly, in
both layouts. Refuted by an error above 1e-13 or by an O(amp) error (a block placed wrongly or axes transposed).

V-P2 (inventory and pairing). From each member's own command line (log line "# cmd:") I find exactly 128 seeds
20262000 + i, i = 0..127, each with one complete member at noise_mode_scale +1 and one at -1 (level 0, geodesic),
and 16 seeds with both signs at level 2; the members of a pair differ in nothing but noise_mode_scale. Refuted by a
missing or doubled member, or by a pair whose decks differ elsewhere.

V-P3 (my map). Chebyshev table against DOP853 at 2000 random cells of four boxes: max |difference| below 1e-9 e-folds.

V-P4 (table map on a second member, cell by cell). My zeta against the track's saved zeta (float32) for b001 of the
pilot and one card member of a later job: max |difference| below 2e-7 (float32 half-ulp at |zeta| < 2.5 is 1.2e-7,
plus the track's 1e-8 table rule), rms below 5e-8. Refuted above 1e-6.

V-P5 ((T) on 128 pairs). Same data and estimator as the lead's, so my pair means agree with the ledger to the last
digit quoted where the definitions agree. Skewness of zeta about 0.0197 (6 a sigma with a ~ 6.6e-3 at sigma ~ 0.494:
the map's own quadratic term); every (T) item within 3 combined s.e. of the reference. I predict the pair s.e. of
the skewness to be tiny (1e-5) because mirroring cancels the Gaussian sample skewness. Refuted if any (T) item
exceeds 3 combined s.e. in my numbers, or my values differ from the ledger beyond rounding.

V-P6 ((V) and its error). sigma^2_NR/var_ref - 1 = +0.003 with combined s.e. about 0.0006 (NR pair s.e. about 3e-4
relative, reference 5e-4 at 8e6 paths). Error check I add: the box-to-box scatter of the box variance predicted from
the lattice spectrum of the run's own lockstep record (Gaussian field: Var(S)/S^2 = sum_half P^2/(sum_half P)^2)
must match the measured pair scatter within 20 per cent; mirroring does not reduce it (both members share the
Gaussian part). Refuted if the measured scatter differs from that prediction by more than 20 per cent, or if (V)
moves by more than 0.5 of its s.e. under a different but defensible estimator (pooled variance instead of mean of
per-box variances).

V-P7 (R39). From the paired samples of E-20261201-131547-dad2014: var(0.1)/var(0.01) - 1 = +0.003 with paired s.e.
about 2e-4; var(0.05)/var(0.01) - 1 much smaller (an order of magnitude). The paired s.e. by batch means equals the
delta-method s.e. within 20 per cent. Judgement to be made, not a number: R39 measures the reference's dependence
between 0.01 and 0.1; the box's window has sigma = 1, so R39 cannot show that the NR excess IS the coarse-graining
dependence, only that the comparison at sigma = 0.01 is not sharper than that dependence.

V-P8 (A4). Box d phi and d varpi at N_f (unit map varpi = sqrt(8 pi) H* Pi, phi = sqrt(8 pi) phi) against columns 2,
3 of the 8e6 reference samples: variance excess of both about +0.3 per cent, equal within errors to (V)'s, since the
map DN is nearly linear along the box relation; skewness of d phi and d varpi consistent with the reference within
3 combined s.e. Refuted if the d phi excess differs from the zeta excess by more than 2 combined s.e.

V-P9 (level 2, 16 pairs). Paired change level 2 minus level 0: variance of zeta changes by less than 0.1 per cent,
skewness by less than 1e-3; per pair F_pm(3) by less than 3 per cent.

V-P10 (A5). a_zeta from the even part of each pair regressed on O^2 - <O^2>: about 6.6e-3, the same in every pair
within 2 per cent.

## entry-2 (2026-12-01 15:20 PST): outcome of V-P1 (run E-20261201-230955-627cf32)

V-P1 HOLDS. Both layouts (NRSFDMP1 with the ten default variables; NRSFDMP2 with phi, Pi, chi, K, alpha and the 12
metric variables): max |phi - exact| 5.6e-17, max |Pi - exact| 2.9e-15, chi and alpha exactly 1, time 0, eight
blocks placed by their logical location into a 8 x 12 x 16 array [k, j, i]. The test can fail: the same field with
the blocks shifted by one block along x differs by 0.020, with y reversed by 0.020 (2 amp). Figure
`fig_reader_test.png` looked at: the slice shows the oblique (1, 2, 3) pattern, the difference map is round-off
(+-5e-17), Pi read against Pi exact lies on the diagonal for both layouts.

Before the full pass, one check found outside a run: the lattice sum of the lockstep record of b000 (dump 00001,
`usr.sf.00001.modes`, |R_n|^2 summed over the 137064 lattice vectors 0 < |n|^2 <= 1024, over L^3 = (2 pi)^3) gives
sigma_lin = 0.4939873331, the value in the track's b000.json to all ten digits; the Gaussian prediction of the box-to-
box relative s.d. of the box variance is 0.00389 (sqrt(2 sum P^2)/sum P). Over 128 pairs whose members share the
Gaussian part that is 0.00344 as the standard error of the mean variance ratio. This is recomputed per box in the
registered pass (recompute.py) and is the yardstick for "are the errors of (V) right" (V-P6).

## entry-3 (2026-12-01 15:40 PST): two smoke runs and a finding about the potential's derivative

- E-20261201-231202-9226135 FAILED at once (inventory: logs of restarts carry no "-i"); fixed in vlib.member_cmd.
- E-20261201-231210-e5a5ee8 STOPPED by me after 10 minutes without a finished seed: the DOP853 spot check took 30 s
  per cell (2.1e6 right-hand-side evaluations to cross 5 e-folds). Cause, found by timing four cells outside a run:
  d ln V/d phi written as 2/phi + P'/P - 2Q'/Q (and dV in the expanded form that scalar_field.hpp and the track's
  reader use) cancels to 1e-7 of its terms at phi = -0.0558, because the inflection point is a double root:
  2PQ + phi P'Q - 2 phi P Q' = -6 sqrt2 v (phi + sqrt2 v)^2 (phi - sqrt2 v) (my algebra; checked against a complex-step
  derivative of V at five fields away from the inflection point, 7e-15). The rounding noise of the expanded form,
  about 5e-10 of V'/V, made the step control of DOP853 crawl. With the factored form DOP853 needs about 500
  evaluations per cell, and DOP853 (rtol 1e-11 to 1e-13) and my RK4 in N (h = 5e-4 to 1.25e-4) agree on DN within
  3e-12 at four test states. [JUDGEMENT] The noise of the expanded form is far below anything G3 resolves (it
  enters the code's force at round-off of V', and any map that steps over many ulps of phi averages it); recorded
  as a remark, not a defect.
- Correction of entry 2: the standard error over 128 pairs of the mean variance ratio is 0.00389/sqrt(128) =
  0.00034, not 0.00344.
- E-20261201-232614-f6fff2d (smoke, seeds 20262000-20262001, eight boxes): completed in 63 s. First readings:
  inventory 370 member logs, 330 complete, 128 level-0 and 16 level-2 complete pairs, 23 members complete more than
  once (re-queued jobs); the final dumps of every doubled member have equal sha256 in the runs' own sha256sums.txt
  (23 of 23), so which copy is read does not matter. DOP853 spot check at most 1.8e-11 (V-P3 bar 1e-9); my zeta
  against the track's saved float32 zeta of b000, m000, b001, m001: max 1.20e-7, rms 1.26e-8 (V-P4 bar 2e-7). The
  level-2 boxes found no saved zeta of the track (the reading B writes per card run in subdirectories: the index now
  reads those too). The full pass follows (all 144 seeds, 5 processes).

## entry-4 (2026-12-01 15:45 PST): two extra discriminating readings of the (V) excess, predictions before they run

Context, from the full pass running now and from my reading of the definitions: the box variance over the box's OWN
linear lattice sum (sigma_lin^2 from the lockstep record) is a lattice-internal number, free of the reference. If it
exceeds 1 by more than the pair errors, the (V) excess is partly a property of the lattice run itself. The two runs
below reuse dumps of seed 20262000 that exist already (no new card time): G3-C at 128^3 with s = +-1, +-1/2, +-1/4
(E-20261126-030044-6933f21, final dump 00020) and G3-R at 160^3 with s = +-1, +-1/2 (E-20261126-041110-0a78c93).
The same seed and the same mode keys give the same random numbers at every s and both meshes, so the realisation's
own sampling deviation (about 0.4 per cent, a linear-order effect) is common to all and cancels in the differences.
E_s = <var(zeta)/(sigma_lin,s^2)> over the +- pair minus 1.

V-P11 (amplitude). The quadratic part of the map gives var/sigma_lin^2 - 1 = 2 a^2 sigma^2 ~ 2e-5 and the lattice's own
second-order part far less, so I expect E_1 - E_1/4 below 3e-4 in size: the excess over the lattice sum does not
come from second order in the amplitude. Refuted if |E_1 - E_1/4| > 5e-4 with E_1/2 between them (then the excess is
nonlinear and the reference comparison at sigma = 0.01 measures a real nonlinear difference).

V-P12 (mesh). [JUDGEMENT, low confidence] the excess is discretisation of the linear evolution or of the injection:
E_1(160) - E_1(128) differs from zero by more than 3e-4. Refuted (the excess does not depend on the mesh at the
level of the (V) excess) if |E_1(160) - E_1(128)| < 3e-4 and the same holds at s = 1/2.

## entry-5 (2026-12-01 15:35 PST): outcomes of V-P11 and V-P12 (run E-20261201-233212-8685893)

Clock note: entries 3 and 4 carry times written ahead of the clock (actual about 15:25 and 15:31 PST).

Seed 20262000, E_s = pair mean of var(zeta)/sigma_lin,s^2 - 1 (my map; DOP853 spot check at most 1.6e-11 on every box):
128^3: E_1 = 2.713e-3, E_1/2 = 2.649e-3, E_1/4 = 2.633e-3; 160^3: E_1 = 2.162e-3, E_1/2 = 2.098e-3.
- V-P11 HOLDS: E_1 - E_1/4 = +8.1e-5, E_1 - E_1/2 = +6.4e-5 (the ratio 1.26 is that of s^2: (1 - 1/16)/(1 - 1/4) = 1.25),
  so a part of 8.6e-5 at s = 1 is second order in the amplitude and the rest of the box's excess over its own lattice
  sum is first order. [VERIFIED, run above]
- V-P12 HOLDS: E(160) - E(128) = -5.51e-4 at s = 1 and -5.51e-4 at s = 1/2: with the same random numbers the box
  variance over its lattice sum falls by 0.055 per cent from 128^3 to 160^3, at first order in the amplitude. The
  excess of the 128^3 boxes over the linear lattice sum (the lead's +0.157 +- 0.033 per cent over 128 pairs) is
  therefore, at least in part, discretisation of the first-order lattice evolution, not physics the reference lacks.
  [VERIFIED for seed 0 on two meshes; the convergence order is not measured: with order 5 (the G3-R factor 3.12 per
  step) the 128^3 discretisation part would be 0.08 per cent, with order 2 0.15 per cent - JUDGEMENT]
  Consequence for (V) [JUDGEMENT]: the first clause of (V) failed at 128^3 by 0.30 +- 0.06 per cent; one mesh step
  moves the box variance by 0.055 per cent, about one combined standard error of (V), and the continuum value of the
  excess is not known from one mesh. Figure fig_resolution_amp.png looked at: two parallel lines in s^2, the 160^3
  line 0.55e-3 below the 128^3 line, slopes 8.6e-5 per unit s^2 on both.

## entry-6 (2026-12-01 15:52 PST): outcomes of V-P2..V-P10 (full pass E-20261201-232801-d2ee631, statistics
E-20261201-234450-f747891); prediction for the remaining ledger rows

- V-P2 HOLDS: 370 member logs, 330 complete; 128 seeds 20262000-20262127 with both signs at level 0, 16 seeds (0-15)
  with both signs at level 2; within a level the members differ only in rng_seed and noise_mode_scale (two override
  sets at level 0: the pilot's ten + members carry no dump_constraints=false, which changes the dump layout, not the
  evolution); one copy of the deck file in all 330; 23 members doubled, equal sha256 of their final dumps.
- V-P3 HOLDS: 7680 spot cells over 288 boxes, max |table - DOP853| 2.3e-11 (bar 1e-9).
- V-P4 HOLDS, on all 288 boxes instead of one: my zeta against the track's saved float32 zeta, max 1.23e-7, rms at
  most 1.26e-8 in every box; no box without a saved zeta of the track.
- V-P5 HOLDS: every (T) item within 3 combined s.e. (pulls: S -0.15, K -0.69, F+(3) -1.86, F-(3) +1.12, F+(4) -1.51
  and F-(4) -0.57 against the direct 8e6 reference, A(3) -2.12, A(4) -0.53 direct); my NR values equal the ledger's
  to the digits quoted; the reference F+(3) at the own width comes out 1.106 Q(3) against the ledger's 1.104.
- V-P6 HOLDS: (V) = +0.00302 +- 0.00056 (5.4 combined s.e.; the ledger 5.0 with the Gaussian s.e. 5e-4 of the
  reference variance, mine 4.5e-4 by batch means); measured relative s.d. of the pair variance 0.00378 against the
  Gaussian prediction 0.00389 from the lattice spectrum (3 per cent apart): the NR error of (V) is right. Pooled
  variance and mean of box variances are the same estimator here (equal cell counts, box means removed).
- V-P7 HOLDS: D(0.1) = +0.00316 +- 0.00019 (delta method; batch means 0.00020), D(0.05) = +0.00037 +- 0.00007, path
  correlation 0.993; unpaired cross-check from independent streams (a6d1f26 against the pooled 8e6): +0.0039 +- 0.0008.
- V-P8 HOLDS: d phi excess +0.00302 +- 0.00056, d varpi +0.00287 +- 0.00056, skewness pulls +0.18, +0.21.
- V-P9 HOLDS: level 2 - level 0 over 16 pairs: variance +2.56e-4 relative, skewness +1.81e-4 +- 1.7e-6, F+(3) +0.29
  +- 0.08 per cent, at most 1.1 per cent per pair.
- V-P10 HOLDS: a_zeta = 6.6467e-3, pair-to-pair s.d. 8.0e-8 (1.2e-5 relative).
Figures looked at: fig_v_variance (pairs scatter around +0.30 per cent, ref ladder 0.01 / 0.05 / 0.1 and NR),
fig_t_pulls (all inside +-3), fig_onepoint (NR and one patch overlap to |x| = 4, both above the Gaussian on the right,
below on the left), fig_map_checks (spot checks 4e-12 to 2e-11; track differences all at 1.2e-7 max, 1.26e-8 rms),
fig_a4_level2 (the three excesses equal; level-2 changes in a tight cloud).
Prediction for ledger_rows.py: rows 172 (R skewness 0.00089), 173 (mirroring gain 40.4), 175 (0.172) and the nu = 4
pulls against the importance-sampled reference (-0.1, 0.8; A(4) -1.7) come out as in the ledger to its digits, given
one of the two definitions of the mirroring gain matches.

## entry-7 (2026-12-01 15:58 PST): outcome of the ledger-row prediction (run E-20261201-234650-5dc8b71); close

HOLDS: R^NR skewness 0.000892 +- 3.4e-7 (row 172: 0.00089); mirroring gain 40.4 as the ratio of standard errors
(row 173; 57.2 as a ratio of standard deviations); even part of F(3) 0.1723 +- 0.0007 (row 175: 0.172 +- 0.001);
F_pm(4) against the track's importance-sampled values -0.08, +0.78 (rows 169: -0.1, 0.8), A(4) -1.73 (row 171).
Checked beside it, from the outputs of E-20261201-232801-d2ee631: all 256 single-box skewnesses positive (0.0086 to
0.031), all single-box A(3) positive; R^NR over its lattice sum +0.134 per cent against zeta's +0.151.
Verdict written to VERIFIER.md (sections 1-9). Not done: own one-patch integrator (V4), the importance sampler, G3-C,
G3-R, A8 (ledger rows 180-182). No card time used.
