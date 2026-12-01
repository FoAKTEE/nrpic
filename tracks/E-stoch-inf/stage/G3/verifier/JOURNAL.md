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
