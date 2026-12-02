# JOURNAL of package g3 (Track E, gate G3): tail statistics of the curvature perturbation in the inflection scenario

Scope: `../spec/scope/SCOPE.md` section 4d (written in batch 17 before any G3 run; decision 0038 item 2).

## entry-1 (2026-11-25 03:59 PST, lead of E, batch 17): the power estimate, predictions before its run

`power.py` draws Gaussian random fields with the linear spectrum of the 128^3 USR box at N_f (the
lockstep record `usr.sf.00020.modes` of the 128^3 window-scan run b_p, E-20261120-222424-0eb754b,
nmax2 = 1024, t = tlim) and measures the box-to-box scatter of the exceedance fractions F_pm(nu),
the skewness and the kurtosis; 400 boxes, 2 cores. The difference Delta used in (a) is the 256-band
value of `../langevin/results/ref_inflection.json` (P(dN > 3 sigma_lin) = 1.57e-3 against the Gaussian
1.35e-3, Delta = 2.2e-4) until the 128-band reference (run E-20261125-115707-b845282) has run.
Predictions:
- W1: the field variance equals the linear lattice variance (var_ratio mean 1 within 0.01) and the
  mean F_+(3) is the Gaussian 1.35e-3 within three standard errors of the mean (a test of the
  synthesis and the normalisation; refuted otherwise: the script is wrong and no seed count is
  taken from it).
- W2: the effective number of independent cells for F(3) lies between 1e3 and 1e5 (the band ends at
  |n| = 32, so a box holds of order 32^3 = 3e4 independent regions; clustering of exceedances lowers it).
- W3: seeds for (a) between 5 and 300; for (b) on F(4) at least 10 times more than for F(3).

Outcome (run E-20261125-115822-29795d6, 400 boxes, 2 cores; `power.json`, `fig_power.png` looked at):
- W1 HOLDS: var_ratio 1.0001 +- 0.0002; mean F_+(3) 1.3501e-3 +- 2.5e-6 against Q(3) = 1.3499e-3;
  F_+(4) 3.167e-5 +- 3e-7 against 3.167e-5. sigma_lin = 0.4940 (record t = 10.0016 of the window
  deck, nmax2 = 1024).
- W2 REFUTED: 5.5e5 effectively independent cells for F(3), five times above the band's top. The
  spectrum rises so steeply toward k_max (P_R from 1e-5 to 0.53 across the band, ref run
  E-20261125-115707-b845282) that the field decorrelates within a few cells; my count of 32^3
  regions treated the band as flat.
- W3 REFUTED for (a): 0.46 seeds (not 5-300) detect the 256-band delta-N excess at nu = 3 at three
  standard errors; for (b) F(4) needs 26 times the seeds of F(3) (3.6 against 0.13): holds.
Consequence for the scope: statistics at nu = 3 are not seed-limited; the seed count is set by the
reach into the tail (nu = 4 to 5). SCOPE 4d.2 fixes S = 256 from these numbers.

## entry-2 (2026-11-25 04:06 PST, lead of E, batch 17): predictions for G3 (SCOPE 4d), written before any G3 run

Pilot (queue label G3P, one batch job on .work/build_gpu_v07, list `inputs/pilot.list`): ten baseline
seeds i = 0..9 (rng_seed 20262000-20262009, s = +1, geodesic, level 0), seeds i = 0, 1 under
lapse_kdriver = 2, seeds i = 0, 1 at level 2; 128^3, nmax2 = 1024, dumps at t = 0 and tlim.
- G3P-1 (cost): 0.02-0.06 card-hours per baseline seed, wall including the two dumps; level 2 at most
  1.7 times a baseline seed; kdriver within 1.2 times. Refuted outside: the budget of 4d.8 is redone.
- G3P-2 (health): every run reaches tlim with finite fields; records <abs H'/[H]> and <abs M/[M]>
  below 1e-9 and 1e-1 as in 4c U-A4'(c) (the M bar at 128^3: the G2 group-1 value 2.47e-2).
- G3P-3 (estimator on real output): per seed, sigma of R^NR at N_f within 3 per cent of sigma_lin of
  its record; the seed-to-seed standard deviation of F_+(3) of R^NR within a factor 1.4 of the
  Gaussian 4.96e-5 (power run); mean F_+(3)/Q(3) of R^NR over ten seeds in [0.9, 1.3].
G3 proper (each judged when its runs exist; refutations stay on record):
- G3-T: skewness of R^NR over 256 seeds in [-0.01, 0.05]; F_+(4)/Q(4) in [0.9, 1.4] and F_-(4)/Q(4)
  in [0.6, 1.1] for both variables. For zeta against the one-patch reference: |r(3)| and |r(4)| below
  three combined standard errors [JUDGEMENT: at N_f the band is far outside the Hubble radius and
  the separate-universe picture holds]. Refuted if |r| exceeds three combined errors at nu = 3 or 4:
  then NR differs from one-patch delta N, the result S11 asks for, and it is reported only together
  with 4d.6 and 4d.7.
- G3-C: the model test holds at every dump with cN in [2.0, 6.6] and every judged factor lies within
  4 +- 0.05 at 128^3 (G2 at 256^3: within 4 +- 0.005 with the three-amplitude level).
- G3-R: the Richardson factor of D^L from 128 to 160 in [2.0, 4.5]; T changes by less than 10 per cent.
- G3-G: zeta tail statistics agree between geodesic and kdriver slicing within three paired standard
  errors; R^NR one-point sigma differs by less than 1 per cent.
- G3-L2: level 2 moves F_pm(3) of zeta by less than 10 per cent and the skewness by less than 0.02.

## entry-3 (2026-11-25 04:10 PST, lead of E, batch 17): the per-seed reader on existing USR output, predictions

`read_seed.py` (variable (i), R^NR, as dumppass forms it; sigma_lin from the run's own record with the
function of power.py) on two existing USR runs at their last dump, before the pilot exists: the
128^3 window-scan run b_p (E-20261120-222424-0eb754b, scouting build, t = 10.0) and the 256^3
release run seed A, s = +1 (E-20261121-211214-0377aab, core-v0.6, t = tlim). A test of the
estimator on real output, not a G3 result (no seed of the G3 list).
- RS1: sigma(R^NR)/sigma_lin within [0.97, 1.03] for both (U-S found the 256^3 rms 0.894 against
  the lattice ensemble 0.89366).
- RS2: F_+(3)/Q(3) in [0.9, 1.3], F_-(3)/Q(3) in [0.7, 1.1], skewness in [-0.01, 0.05], for both.
- RS3: the one-point density follows the Gaussian of the linear variance down to 1e-5 within a
  factor 1.5 (figure). Refuted outside any band: then either the reader or the linear picture of
  the box at N_f is wrong, and G3P-3 is reconsidered before the pilot is read.

Outcome (run E-20261125-120930-980b18e, 2 cores; `W128bp.json`, `U256A.json`, `fig_seeds.png` looked at):

| | W128bp (128^3, t = 10.00) | U256A (256^3, t = tlim) |
|---|---|---|
| sigma_lin (own record) | 0.49395 | 0.89365 |
| sigma(R^NR)/sigma_lin | 1.0016 | 1.0010 |
| skewness, excess kurtosis | 0.0014, 0.011 | 0.0024, 0.0011 |
| F_+(3)/Q(3), F_-(3)/Q(3) | 1.048, 1.034 | 1.017, 1.016 |
| F_+(4)/Q(4), F_-(4)/Q(4) | 1.10, 1.22 | 1.10, 1.09 |
| extreme x | -4.95, +4.68 | -4.99, +5.11 |

- RS1 HOLDS (both within 0.2 per cent; U256A agrees with U-S's 0.894).
- RS2 HOLDS (both tails at nu = 3 within the bands; skewness 0.001-0.002). At 128 one box measures
  F(3) to 3.7 per cent (power run), so 1.048 and 1.034 are about one standard error high.
- RS3 HOLDS where the bins hold at least about 20 cells (density >= 1e-4); between 1e-4 and 1e-5 a bin
  holds a few cells and the points scatter by up to a factor 3 about the Gaussian (Poisson), so the
  band of RS3 is not testable there from one box.
Reading [JUDGEMENT]: the linear extraction R^NR is Gaussian to the precision of one box; its skewness
(0.001-0.002) is an order of magnitude below the one-patch delta-N skewness of the same band (0.023
at 128, 0.038 at 256). The non-Gaussianity that G3 compares lives in the nonlinear variable zeta
(SCOPE 4d.1 (ii)); R^NR serves as the Gaussian control and the check of sigma_lin. This is the
reason zeta and its tests come before the full set.

## entry-4 (2026-11-25 07:40 PST, lead of E, batch 19): predictions for the amended criteria (SCOPE 4d.9), before any G3 production run

The scope review (`scope_review/SCOPE_REVIEW.md`) and the lead's checks (`amend/JOURNAL.md` entries 1-4)
changed 4d by the dated amendments A1-A13 of SCOPE 4d.9. Entry 2's G3-T and G3-G are superseded as stated
here; G3P-1..3, G3-C (as amended by A6), G3-R and G3-L2 of entry 2 stand. Refutations stay on record.
- Z0 (32^3, s = +-1/4): rms(O_zeta + O_R)/rms(O_R) about 1e-4, below the 1e-3 bar (the difference is third
  order in s plus the chi and anisotropic terms of R^NR, about 1e-6 of sigma). Refuted above 1e-3.
- Z1: first and second finite-difference coefficients of the reader's Delta N_bg within 0.1 per cent of
  the independent integrator (bar 1 per cent). Refuted above 1 per cent.
- Z2 (32^3): a_zeta > 0 (delta-N skewness positive in this scenario), a_zeta sigma_lin in [0.002, 0.008]
  (a local quadratic model gives skewness = 6 a sigma, and the reference skewness lies at 0.02-0.04);
  a_zeta at s = 1/4 and 1/2 agree within 2 per cent. Refuted outside any band.
- V (128 pairs): |sigma^2_zeta/var_ref - 1| below three combined standard errors and below 0.01 (the
  window-scan box gave sd(R^NR)/sigma_lin = 1.0016 on one box, E-20261125-120930-980b18e).
- T (128 pairs, zeta against the corrected reference): skewness of zeta in [0.015, 0.032] and within three
  combined standard errors of the reference's 0.0234 +- 0.0037 (2e5 pilot; the 4e6 value replaces it);
  A(3) of zeta in [0.05, 0.16] (pilot reference 0.108); F_+(4)/Q(4) of zeta in [1.1, 1.8], F_-(4)/Q(4) in
  [0.5, 1.0]. For R^NR: skewness in [0, 0.002] (review N1: 8.4e-4 on one pair), F_pm(4)/Q(4) in [0.85, 1.2]
  both. "NR differs in the tail" is not expected [JUDGEMENT: at N_f the band is far outside the Hubble
  radius; the box's own non-Gaussianity, a_R = 2.8e-4, is below the comparison's reach (review S1)].
- A4: variance of the box's d phi at N_f within 1 per cent of the reference's phi variance at N_f; both
  skewnesses below 0.005 in magnitude [JUDGEMENT: the non-Gaussianity enters through the map].
- G3-C with A6 (six 128^3 runs): M judged at four or more dumps for both factors; H for 1 over 1/2 at four
  or more; H for 1/2 over 1/4 may come out "not testable" [JUDGEMENT, about even odds: at 256^3 G2 judged H
  at three dumps from the quarter pair]. Every judged factor within 4 +- 0.05; the model test holds at two
  thirds of the dumps of the range or more.
- G3-R with A7: Richardson factor of the maximum and median of D^L from 128 to 160 in [2.3, 4.0] (order four
  to six at the ratio 1.25); the sign agrees at 128 and 160 for more than 90 per cent of the modes.
- A8 (pilot k000/k001, read for the record): rms(alpha - 1) at N_f below 1e-5 and rms of H int (alpha - 1)
  dt below 1e-3 sigma_lin.
- A9: a tilted run of 4e6 paths per side reaches a relative standard error at or below 2 per cent at nu = 4
  [JUDGEMENT; refuted if above 3 per cent with the shift that centres the tilted median in [3.5, 4.5]].

## entry-5 (2026-11-25 18:21 PST, lead of E, batch 23): the pilot has ended; predictions for its reading, written before any read

The pilot (queue q0050, run E-20261126-002413-65295f3, job 5340, 17:46:42-18:07:51 PST) is closed by `nrpic-run
finish` with status "failed (exit 1)": the ten baseline members b000-b009 ended with rc = 0; the four others
stopped at start-up, before any step, because `athenak/src/parameter_input.cpp` line 400 only replaces lines the
deck already has: `Parameter 'lapse_kdriver' in block 'z4c' on command line not found` (k000, k001) and
`Parameter 'noise_mode_eq' in block 'scalar_field' on command line not found` (l000, l001). The deck
`g2prod/inputs/usr_prod.athinput` has neither line. A defect of my list, not of the code; no card time was spent
on them (1-2 s each). The other waiting lists (base00, base01, g3c, g3r) use only lines the deck has (checked
with awk over every override of every list, this session).
Predictions for the reading (only b000-b009 exist; `read_pilot.py`, `compare_readers.py`, `../zeta/z1_variational.py`):
- G3P-1 (cost) for the baseline as written in entry 2: 0.02-0.06 card-hours a run. kdriver and level 2: not
  measurable (failed); recorded as such, not as a pass.
- G3P-2 and G3P-3 as written in entry 2 (H' as column 25 <|H-<H>|/[H]>, M as column 7 <|M|/[M]> of
  `usr.sf.con.hst`, maximum over all records).
- P5-1 (map applies): v = Pi/H_cell > 0 in every cell of every member.
- P5-2 (readers per cell, b000 at N_f): the lead's map (zeta_reader.py's V, dV, map_rk4, verbatim through ast)
  and the verifier's (zv_lib long-double RK4 in N, h = 2e-3, phi_e from the lockstep record) give per-cell zeta
  (box means removed) with max |difference| below 1e-8 and rms below 2e-9 (basis: 2.2e-9 in N along the relation
  for |zeta| <= 3, E-20261125-173501-2644c27). Refuted above 1e-6 at the maximum: then the 128 band carries
  states where the two maps differ and the reader is not cleared for G3 at 128.
- P5-3 (steps): the lead's map at 1000 steps against 4000 on 20000 random cells per member: max |dN| below 1e-9.
- P5-4 (box relation at 128, single members): correlation of (Pi - <Pi>) with (phi - <phi>) above 0.999 and the
  slope within 10 per cent of the 32^3 value 0.0132235 [JUDGEMENT: the high-k end of the 128 band left the
  horizon later]. Refuted below 0.99.
- P5-5 (zeta, ten single members; a preview of (T), not its judgement, which needs the pairs): sd(zeta)/sigma_lin
  in [0.98, 1.02]; mean skewness of zeta in [0.015, 0.032]; skew(zeta) + skew(R^NR) per member (the part free of
  Gaussian sample scatter) in [0.017, 0.023] (6 a_zeta sigma_lin with a_zeta = 6.76e-3 of the 32^3 pairs and
  sigma_lin = 0.494); mean A(3) of zeta with its own sd in [0.05, 0.16]; mean F_+(4)/Q(4) in [1.1, 1.8],
  F_-(4)/Q(4) in [0.5, 1.0]. For R^NR: mean skewness in [-0.002, 0.004] (per-member sample scatter about
  sqrt(6/5.5e5) = 0.0033, entry 1's effective cell count).

## entry-6 (2026-11-25 18:27 PST, lead of E, batch 23): predictions for the next card entries, written before they are queued

To be queued only if the pilot's reading (entry 5) holds. Lists (every override checked against its deck with
`check_lists.py`): `inputs/base02.list` .. `base06.list` (mirrored pairs 19-29, 30-40, 41-51, 52-62, 63-73; 22 runs a
job; queue labels G3B02..G3B06, preregistered to entry 4 like G3B00/G3B01) and `inputs/l2_00.list` (level 2, mirrored
pairs 0-4 at noise_level = 2, mesh mode by default, the same seeds and modes as baseline pairs 0-4; with k000, k001 of
the pilot on `inputs/usr_prod_kd.athinput`, the production deck with the line lapse_kdriver = 0.0 added; label G3L00).
- C6-1 (cost, baseline): 0.033-0.038 card-hours a run (pilot 0.0351, 125-128 s), a job of 22 in 45-50 minutes.
  Refuted if a job reaches its 55-minute limit.
- C6-2 (cost, level 2 at 128^3): wall per run 1.1-1.7 times the baseline run (core's interface: 1.14-1.16 at 64^3,
  1.63 at 256^3; coord/INTERFACES/noise_level2.md); kdriver within 1.2 times (G3P-1). Refuted outside.
- C6-3 (health): G3P-2 of entry 2 for every member of every job.
- C6-4 (level 2, preview on five pairs; G3-L2 of entry 2 is judged on all 16): per pair, level 2 changes F_pm(3) of
  zeta by less than 10 per cent and the skewness by less than 0.02 against the level-0 pair of the same seed.
- A8 (entry 4) for k000/k001: rms(alpha - 1) at N_f below 1e-5 and rms of H int (alpha - 1) dt below 1e-3 sigma_lin.

## entry-7 (2026-11-25 18:49 PST, lead of E, batch 23): the first reading runs were stopped; what changes, before the rerun

Both runs of entry 5 were stopped by `nrpic-run stop` after 24 minutes with no member finished (E-20261126-022447-40a80b4,
E-20261126-022448-9510ee9, status stopped, no output): on this machine (load 85-100) the lead's map at 4000 steps on a
full 128^3 dump takes far more than R41's 11 core-minutes (at least 24, likely about 40: the 32^3 timing did not carry
over; the arrays no longer fit in cache). R41 is restated. Changes, nothing else: the pilot reading runs the map at 1000
steps for every cell, with the 4000-step map on 20000 random cells per member as the check of P5-3 (the same comparison
entry 5 predicted, the other way round); the cell-by-cell comparison of P5-2 runs on 100000 random cells of b000 plus
every cell with |R^NR| > 2.5 sigma_lin (about 25000), the cells that decide F(3) and F(4). Predictions of entry 5 stand
as written; P5-2 is judged on those cells.

## entry-8 (2026-11-25 19:09 PST, lead of E, batch 23): zeta of the pilot is not read this session

The rerun at 1000 steps (E-20261126-024953-ed2d15f) was stopped after 18 minutes with no member finished: the map is
memory-bound on 2.1e6 cells (about 220 array passes a step), so on this machine a member takes of order 1.5 hours at 1000
steps and some 6 at 4000. P5-3 and P5-5 (zeta) are not judged this session; P5-1 and P5-4 and the R^NR part (G3P-2,
G3P-3) are read now with `read_pilot.py --msteps 0` (no map). The zeta of G3 needs a cheaper evaluation of the same map
before the baseline can be read (R41: a table of the map along the box relation with its second-order correction
across it, checked against map_rk4 on sampled cells, is the candidate); written into the handoff. The pilot holds or not
on G3P-1..3 as entry 2 defined it (R^NR is the variable of G3P-3).

## entry-9 (2026-11-25 19:11 PST, lead of E, batch 23): outcomes of entries 5 and 7 (pilot without zeta; readers cell by cell)

Runs: pilot reading E-20261126-030904-76e7c72 (`read_pilot.py --msteps 0`, ten members; `pilot.json`, `fig_pilot.png`
looked at); readers cell by cell E-20261126-024954-1c0a893 (`compare.json`, `fig_compare.png` looked at).
- G3P-1 HOLDS for the baseline: 125-128 s a run, mean 0.0351 card-hours (batch status of job 5340). Level 2 and kdriver:
  NOT MEASURED (their members stopped at start-up; entry 5).
- G3P-2 HOLDS (ten members): all reach t = 10.4375 = tlim with finite records; max over records <|H-<H>|/[H]> = 7.15e-12
  (bar 1e-9), max <|M|/[M]> = 0.0323 (bar 1e-1; G2 group 1 had 2.47e-2).
- G3P-3: sigma(R^NR)/sigma_lin = 1.0002-1.0029 per member (bar 3 per cent): holds. Mean F_+(3)/Q(3) of R^NR over ten
  members 1.0075 (band [0.9, 1.3]): holds; F_-(3)/Q(3) 0.994. Seed-to-seed sd of F_+(3) = 6.96e-5 against the Gaussian
  4.96e-5: ratio 1.403, the bar was "within a factor 1.4": FAILED as written by 0.3 per cent of the bar. With ten members
  the sd itself is uncertain by about 24 per cent (1/sqrt(18)); F_-(3) gives 0.84 of the Gaussian value. Recorded as a
  failed clause, not a defect found [JUDGEMENT].
- P5-1 HOLDS: no cell with v <= 0 in any member. P5-4 HOLDS: corr(d phi, d Pi) = 0.9999971 (bar 0.999), slope 0.0132252
  against 0.0132235 at 32^3 (+0.013 per cent). rms dK/|K| at N_f = 5.0e-13.
- P5-2 HOLDS: lead's map (4000 steps) and verifier's (long double, h = 2e-3) on 124402 cells of b000 (100000 random,
  25668 with |R^NR| > 2.5 sigma_lin): max |difference| 4.26e-9 (bar 1e-8), rms 9.1e-10 (bar 2e-9); no cell changes side
  at 3 or 4 sigma_lin; the two parsers read identical fields. The verifier's map took 967 s for 1.2e5 cells.
- R^NR one-point, ten members: mean skewness 0.0006 (band [-0.002, 0.004]: holds), member scatter 0.0041 (entry 1's
  sqrt(6/N_eff) = 0.0033); excess kurtosis -0.003; F_pm(4)/Q(4) 0.968, 0.976.
- P5-3 and P5-5 (zeta): NOT JUDGED (entry 8).
Reading: the pilot holds for the baseline on G3P-1..3 with one clause failed narrowly as written; the box is healthy and
R^NR is Gaussian to one-box precision, as at 128^3 before (entry 3). The two zeta readers agree per cell at 1e-8 of
sigma on the G3 box. What is not yet possible is reading zeta on 2.1e6 cells a member at acceptable cost (R41).

## entry-10 (2026-11-26 03:50 PST, lead of E, batch 27): readings of G3C and G3R, and the table map; predictions before any read

G3C (q0051, run E-20261126-030044-6933f21, job 5348) and G3R (q0052, run E-20261126-041110-0a78c93, job 5353) have
ended (batch status rc = 0 for all six and all four members); `nrpic-run finish` closes them before any read. Nothing
of them has been read yet. Readers written this session, before any read: `read_g3c.py` (4d.4 with A6, own code on
card_lib.read_fields; D1, D2, sigma per cell as 4d.4 says; M = (Mx, My, Mz) together, box mean removed per component;
cN from the efolds column of c_p1's con.hst at the dump's cycle; the 4c estimator of judge_g2.floor_halving beside it
for both amplitude pairs) and `read_g3r.py` (4d.5 with A7; per-mode coefficients of card_lib.Extractor, reference
card_lib.ShellReference on modes_usr_n1024.txt with alpha_n of rng_seed 20262000; modes |n| <= 16; for A7's "sign"
of the complex ratio L_n/cref_n - 1 the sign of its real part, fixed here; the imaginary part is reported).
Predictions are those of entry 2 (G3-C, G3-R) and entry 4 (G3-C with A6, G3-R with A7), unchanged. Restated for the
record: G3-C every judged factor within 4 +- 0.05, M judged at >= 4 dumps for both factors, H for 1 over 1/2 at >= 4,
H for 1/2 over 1/4 possibly "not testable" (even odds), model test holding at >= 2/3 of the dumps in the range;
G3-R factor of max and median of D^L in [2.3, 4.0] (bar [2.0, 4.5]), sign agreement > 90 per cent, T changes < 10
per cent. One addition before the read [JUDGEMENT]: at 128^3 the M factor at the late dumps (cN near 6.5) is where
G2 missed at 256^3 (3.9245); the three-amplitude level is expected to bring it inside the band here too.

Table map for zeta (R41; `zeta_table.py`, written this session, nothing run yet). Per member, from the member's own
dump at N_f: v = Pi/(-K/3); the box relation v = v0 + b (phi - <phi>) by least squares; u = phi - <phi>, w = v - v0 -
b u. Table of the lead's map_rk4 (4000 steps, verbatim through ast as read_pilot.py does) on 4097 uniform nodes in u
over the box range (2 per cent margin) times 7 Chebyshev nodes in w over the box range (5 per cent margin); per cell
a not-a-knot cubic spline in u at each w node and the Lagrange polynomial through the 7 w nodes. Cost: 28679 map
evaluations instead of 2.1e6.
- TB-1 (bar, validation on b000 of the pilot at N_f, the 124402 cells of compare_readers.py: 100000 random with
  seed 11 plus every cell with |R^NR| > 2.5 sigma_lin): zeta of the table against zeta of map_rk4 at 4000 steps on
  every one of these cells: max |difference| <= 1e-10, rms <= 2e-11 (two orders under the readers' agreement,
  4.26e-9, entry 9). Refuted above 1e-9 at the maximum: then the table is not used and the baseline waits.
- TB-2: table against the verifier's map (zv_lib, long double, h = 2e-3) on the 25668 tail cells of b000: max
  |difference| (means removed) below 1e-8 and rms below 2e-9, the P5-2 bar. Refuted above 1e-6.
- TB-3 (cost): table plus evaluation under 3 core-minutes a member at 128^3 on this machine (load about 50).
  Refuted above 10.
Then the pilot's zeta with the table, ten members, P5-3 (1000 against 4000 steps on 20000 random cells per member,
max |dN| below 1e-9) and P5-5 (as written in entry 5) judged as written; per member a spot check of the table
against map_rk4 at 4000 steps on 4000 cells (2000 random, 2000 of the largest |R^NR|) with TB-1's bar.

## entry-11 (2026-11-26 04:00 PST, lead of E, batch 27): TB-1 refuted; a diagnostic, prediction before it runs

Outcome of entry 10 (run E-20261126-115112-43da266, `validate.json`): TB-1 REFUTED as written: table against map_rk4 at
4000 steps on 124402 cells of b000, max |difference| 5.41e-9, rms 1.23e-9 (bar 1e-10 / 2e-11, refuted above 1e-9).
TB-2 HOLDS: table against the verifier's long-double map on the 25668 tail cells (means removed), max 3.87e-9, rms
9.8e-10 (bar 1e-8 / 2e-9). TB-3 HOLDS: 22 s for table and evaluation on the whole box (bar 180 s), against 82 s for
the full map on 124402 cells. By entry 10's rule the table is not used for G3 readings as it stands. Three
differences on the same cells (lead full map L, table T, verifier V; rms 0.91e-9 L-V from entry 9, 0.98e-9 T-V,
1.23e-9 T-L) are consistent with independent noise of about 0.8e-9 in L, 0.9e-9 in T and 0.4e-9 in V; T and L share
the same 4000-step map at the nodes, so a smooth step error would cancel between them [JUDGEMENT: the 4000-step map
is not smooth in (phi, v) at 1e-9, or the table does not resolve it].
Diagnostic (`diag_table.py`, 20000 cells of b000: the 2.5-sigma tail cells first, filled with random cells): (a) map_rk4
at 4000 steps, (b) at 16000 steps, (c) the table on 4000-step nodes, (d) the table on 16000-step nodes, (e) the
verifier's map. Prediction: if the 1e-9 part is the fixed-step error of map_rk4 (not smooth across cells), then
rms(b - e) and rms(d - e) fall below 1e-10 and rms(d - b) below 1e-10 while rms(c - a) stays near 1e-9; refuted if
rms(d - b) stays above 3e-10 (then the table's interpolation is the cause and the table needs more nodes). Either
way the outcome is a reason, not a new bar: TB-1 stays refuted as written; a table on 16000-step nodes would be
judged against a bar written here before its run: max |d - b| <= 1e-9 and max |d - e| <= 4.3e-9 (the cleared
readers' agreement of entry 9).
The pilot reading with a table on 16000-step nodes (`read_pilot.py --map table --msteps 16000`; P5-3 stays 1000
against 4000 steps of the full map on 20000 random cells per member, as written) is started beside the diagnostic to
save time; its zeta numbers are judged against P5-5 only if the diagnostic meets the table16000 bar above, otherwise
they are recorded as not judged.

## entry-12 (2026-11-26 04:04 PST, lead of E, batch 27): outcome of entry 11; the rule for the table, before its reading

Diagnostic E-20261126-115925-a2c6da5 (`diag.json`, `fig_diag.png` looked at; 20000 tail cells of b000), rms / max
with means removed: rk4(4000) - verifier 0.99e-9 / 4.25e-9; rk4(16000) - verifier 3.55e-9 / 9.74e-9; table4000 -
rk4(4000) 1.29e-9 / 5.42e-9; table16000 - rk4(16000) 4.86e-9 / 1.82e-8; table4000 - verifier 0.99e-9 / 3.87e-9;
table16000 - verifier 3.36e-9 / 9.24e-9. Both alternatives of entry 11 are REFUTED: the step error is not the cause
(16000 steps are four times further from the long-double map than 4000, not 256 times closer), and the table16000
bar fails (max |d - b| 1.8e-8 > 1e-9). The prediction's "interpolation" flag is set by its rule but the reading is
another one: the difference between rk4(16000) and rk4(4000) sits on discrete levels (fig_diag left panel), the mark
of round-off in the double-precision fixed-step map (p += h accumulated m times misses phi_e by whole ulps, scaled
by dN/dphi at the end), which grows with the number of steps. This run could have refuted that cause (16000 steps
closer to the verifier) and did not. So map_rk4 at 4000 steps carries round-off noise of about 1e-9 per cell; a
table built on it inherits noise of the same size; TB-1's bar (1e-10 against map_rk4) lay below the noise of its
own reference: TB-1 stays FAILED as written. The pilot reading started with 16000-step nodes (E-20261126-115929-84cd060)
fails the table16000 bar and its zeta numbers are NOT judged (its P5-3 part, full map 1000 against 4000 steps, is
independent of the table and is judged).
Rule from here (written before the reading below): the G3 reader of zeta is the table on 4000-step nodes (the
lead's cleared map, unchanged) when (i) on b000 it agrees with the verifier's long-double map within the readers'
agreement of entry 9 (max 4.3e-9) [post hoc for b000: measured as 3.87e-9 in E-20261126-115112-43da266 and
E-20261126-115925-a2c6da5 before this rule], and (ii) on every member its spot check against map_rk4(4000) (4000
cells: 2000 random, the 2000 largest |R^NR|) stays below 1e-8, twice the largest difference seen between two cleared
maps. The noise (1e-9 = 2e-9 sigma_lin) moves a cell across nu = 3 with probability about 4e-12 per cell; no
statistic of 4d.1 resolves it [JUDGEMENT]. Pilot reading on these terms: `read_pilot.py --map table --msteps 4000`,
P5-3 and P5-5 judged as written in entry 5; prediction (ii) per member max below 6e-9.

## entry-13 (2026-11-26 04:08 PST, lead of E, batch 27): outcomes of entries 10-12 (G3-C, G3-R, table, pilot zeta)

Runs (all registered, figures looked at): G3C and G3R closed by `nrpic-run finish` (E-20261126-030044-6933f21, 52.4 GB,
and E-20261126-041110-0a78c93, 13.2 GB, status completed; card time 15.8 and 21 minutes); G3-C reading
E-20261126-115943-32970f2 (`g3c.json`, `fig_g3c.png`); G3-R reading E-20261126-120438-9d48377 (`g3r.json`,
`fig_g3r.png`); pilot zeta with the 4000-node table E-20261126-120434-5dda273 (`pilot.json`, `fig_pilot.png`); the
16000-node reading E-20261126-115929-84cd060 is on record, its zeta not judged (entry 12).
- G3-C (4d.4 with A6) PASSES as written. Ten dumps in cN [2.0, 6.6]; the model test holds at all ten for H and for M
  (rms D2/rms D1 0.999-1.003, corr -0.234 to -0.245; model -4/17 = -0.235). Judged factors: H 1 over 1/2 at 8 dumps,
  max |f - 4| 8.4e-4; H 1/2 over 1/4 at 5 dumps, 1.3e-4; M 1 over 1/2 at 8 dumps, 6.8e-4; M 1/2 over 1/4 at 6
  dumps, 1.2e-4 (band 0.05). Entry 4's prediction holds, including the even-odds clause: H 1/2 over 1/4 was testable
  (5 dumps). Entry 10's addition holds in this sense: the 4c two-amplitude estimator (reported, not judged) leaves
  the band at the late dumps (M: 3.80 at cN 4.54, 3.55 at 5.04; H: 3.85 at 4.05, 5.19 at 5.04, 5.27 at 5.53, all with
  the 1/2-over-1/4 pair, whose floor estimate is poor), the three-amplitude level brings every judged factor to
  4 within 1e-3: the G2 failure of U-A4'(a) is a failure of the floor estimator, now shown on a run designed for it.
  Outside the range (reported): beyond cN 7 the even parts fall below 3 sigma and nothing is judged.
- G3-R (4d.5 with A7) PASSES as written: 8538 modes |n| <= 16 at N_f; max D^L 1.146e-4 (128) and 3.68e-5 (160),
  factor 3.12; median of the per-mode ratio 2.63; Re(L/cref - 1) has the same sign at both resolutions for 100 per
  cent of the modes (imaginary part 99.6). Entry 4's [2.3, 4.0] holds for both. Reported: O(1) alone, factor of max
  3.41 but median ratio 1.54 and sign agreement 0.74 (T caps it: |T/cref| = 1.28e-5 on every mode at both
  resolutions, `fig_g3r.png` right); T changes by 5.6e-4 between resolutions (prediction below 0.1 holds). At the
  lowest modes D^L falls from 1.4e-6 to 0.6e-6, a factor near 1.25^4 = 2.44.
- Table rule of entry 12: (i) b000 against the verifier 3.87e-9 <= 4.3e-9 [post hoc, measured before the rule];
  (ii) spot check against map_rk4(4000) on 4000 cells per member: max 4.45e-9 to 5.91e-9, all below 1e-8; the
  prediction "below 6e-9" holds, narrowly (b002 5.907e-9). The `spot_holds` field of the member json files uses
  TB-1's 1e-10 bar and reads false; the rule's bar is 1e-8. Table and evaluation 16-23 s a member (TB-3).
- P5-3 FAILED as written: 1000 against 4000 steps, max |dN| 3.2e-9 to 4.1e-9 per member against 1e-9. Reading: the
  round-off of entry 12 (about 1e-9 at 4000 steps, quantized levels); 4e-9 is 8e-9 sigma_lin [JUDGEMENT: below
  every statistic of 4d.1].
- P5-5 (preview, ten single members; zeta from the 4000-node table) HOLDS on every clause: sd(zeta)/sigma_lin
  1.0003-1.0030 (mean 1.0016; band [0.98, 1.02]); mean skewness of zeta 0.0200 (sd 0.0040; band [0.015, 0.032]);
  skew(zeta) + skew(R^NR) per member 0.0204-0.0208 (sd 1.2e-4; band [0.017, 0.023]; 6 a_zeta sigma_lin = 0.0200);
  mean A(3) of zeta 0.082 (sd 0.028; band [0.05, 0.16]); mean F_+(4)/Q(4) 1.195 (band [1.1, 1.8]) and F_-(4)/Q(4)
  0.751 (band [0.5, 1.0]); F_+(3)/Q 1.071, F_-(3)/Q 0.909; excess kurtosis -0.003; corr(zeta, R^NR) -0.999988.
  For orientation only (not the (T) comparison, which needs the 128 pairs): the 4e6 reference skewness is 0.0199
  +- 0.0012 (E-20261125-152832-c301e92); ten members give 0.0200 +- 0.0013.
Consequence: the zeta of a 128^3 member costs about 20 s of table plus the reading (about 1.5 min a member in all on
one core of the loaded machine), against 1.5 core-hours before (R41): 256 members take about 6 core-hours. R41 closes.

## entry-14 (2026-11-27 15:24 PST, lead of E, batch 34): two jobs were preempted; what is re-queued, predictions before it is queued

State found at the start of batch 34 (from the batch status files and Slurm logs, before any read of the dumps): G3B00-G3B05
(q0053, q0054, q0061-q0064) ended with every member rc = 0 (14, 14, 22, 22, 22, 22 runs). G3B06 (q0065, job 5419) was CANCELLED
DUE TO PREEMPTION at 2026-11-26 18:04:09 PST after 17 of its 22 members (p063-p071, m063-m070 rc = 0; m071 cut at cycle 220;
pairs 72-73 not started). G3L00 (q0066, job 5420) was CANCELLED DUE TO PREEMPTION at 18:07:39 PST while its first member lp000
was at cycle 820 of about 850 (no member finished; k000/k001 and the other level-2 members not started). The queue lists both
entries as "done"; the dispatcher does not resubmit a preempted batch job. Complete now: pairs 0-70 (142 runs) and p071.
Seen before this entry was written (so not a prediction): lp000's log gives 131.5 s at cycle 820 against 0.149 s a cycle of the
baseline member p070 (32.7 s at cycle 220): a level-2 step costs about 1.08 times a baseline step at 128^3, below C6-2's band.
Re-queued at priority 2 (the G3 package waits for them), lists written by `inputs/gen_lists.py` from the lines of base06 and
l2_00 with seed and sign changed only, every override checked with `check_lists.py`, release card build core-v0.7 as the common
set-up of SCOPE 4d fixes (core-v0.8 changes restart outputs, the finder and figure files only, none of which these runs use;
keeping one build for the whole set is the scope's rule [JUDGEMENT]): G3B07 (m071 and pairs 72-81, 21 runs), G3B08-G3B11 (pairs
82-92, 93-103, 104-114, 115-125, 22 runs each), G3L00 again (l2_00.list unchanged: level-2 pairs 0-4 with k000, k001), G3L01
(level-2 pairs 5-10), G3L02 (level-2 pairs 11-15 with the baseline pairs 126-127). The incomplete m071 of job 5419 is not read.
Predictions (entry 6 restated, unchanged): C6-1 a baseline run 0.033-0.038 card-hours, a job of 22 in 45-50 minutes, refuted if a
job reaches its 55-minute limit; C6-2 a level-2 run 1.1-1.7 times a baseline run (the partial lp000 above points below the band;
the band is not moved); C6-3 G3P-2 for every member; C6-4 and A8 as written in entries 2, 4, 6. A job preempted again keeps its
finished members; the rest are listed anew with the same seeds (SCOPE 4d: never skipped) and the preemption stays on record.

## entry-15 (2026-11-27 15:27 PST, lead of E, batch 34): reading of the 71 complete pairs, predictions before any read

What is read (nothing of these dumps has been read before this entry): every member of G3B00-G3B06 with `read_pilot.py --map
table --msteps 4000 --save-fields` (the cleared table map of entry 12; the new flag only writes the zeta and R^NR fields as
float32 for the pair statistics, nothing else changes), one registered run per card run, at most 6 cores in all; the pilot's
b000-b009 (the + members of pairs 0-9) are taken from E-20261126-120434-5dda273 (same reader and table rule; reader files
unchanged since) and read again with --save-fields for the pair fields. Then `pairs_g3.py` (written this session): pairs 0-70
(p071 alone is read but enters no pair statistic), the pair as the unit (A5), against the reference of the 128 band: the two
direct 4e6 runs pooled (E-20261125-152832-c301e92, E-20261125-163825-ca2ebaa; samples at N_e) for variance, skewness, excess
kurtosis, F_pm(3) at the own standard deviation and A(3); the importance sampler (E-20261125-160658-855db8c, own-sigma values)
for F_pm(4) and A(4). Standard errors: NR, standard deviation over pairs / sqrt(71); reference, batch means over 40 blocks of
the samples (the sampler's own errors at nu = 4). This is the reading of 71 of the 128 pairs of A13; the statement on 128
pairs follows when q0071-q0075 have run (entry 14), with the same script.
Rules (written now): the spot check of entry 12 (ii) per member below 1e-8, else the member is not used; a member with
n_cells_rolling_back > 0 or a non-finite record is not used (and its pair with it).
Predictions: entry 4's (V) and (T) as written (bands and the three-combined-error clauses), and for R^NR. Beside them, my
expectation from numbers already on record [JUDGEMENT, not a new bar]: the pilot gave sd(zeta)/sigma_lin = 1.0016 on ten
members (entry 13) and the reference variance is 0.9986 of the lattice sum (A1 gate), so sigma^2_NR/var_ref - 1 is expected
near +0.004, inside entry 4's 0.01 but, with a combined standard error of about 6e-4 (the reference's 0.00058 dominates),
outside three combined errors: (V) would then fail by its first clause, which is entry 4's own refutation, and the result
would read "NR differs from one-patch delta N in the variance by about 0.4 per cent". Further, before the read:
- P15-1 (health, C6-3): every member reaches tlim, finite, max <|H-<H>|/[H]> < 1e-9 and max <|M|/[M]> < 0.1; no cell with v <= 0.
- P15-2 (pairs, A5, reported): the even part of zeta regressed on O^2 - <O^2> gives a_zeta in [6.5e-3, 7.4e-3] (the pilot's
  skew_sum 0.0206 / (6 sigma_lin) = 6.95e-3) with a pair-to-pair sd below 5 per cent of it; |a_R| below 5e-4 (review S1:
  2.8e-4); the pair mean of F_+(+) - F_-(-) at nu = 3 (own sigma) positive, in [0.08, 0.25] Q(3).
- P15-3 (mirroring works): the pair mean of skew(zeta) has a standard error at least five times smaller than the member mean.
- P15-4: the tail fractions at three and four sigma_own and A(3), A(4) agree with the reference within three combined
  errors (entry 4's (T) clause), F_+(4)/Q(4) of zeta in [1.1, 1.8], F_-(4)/Q(4) in [0.5, 1.0].

## entry-16 (2026-11-27 15:36 PST, lead of E, batch 34): the re-queued jobs were preempted at once; queued again

q0071-q0076 (jobs 5525-5529, 5532) started at 15:27-15:30 PST and were CANCELLED DUE TO PREEMPTION after 6-23 s each
(sacct state PREEMPTED; a job of another user in the partition "priority" holds the cards). No member finished; the
runs E-20261127-232703-090c8ee, -232704-ea5f466, -232706-adde60b, -232707-e5d2e68, -232708-8451c1e, -232910-4cf6b15 are
closed as stopped and stay on record. By entry 14's rule the same lists are queued again unchanged (labels G3B07b-G3B11b,
G3L00b); q0077, q0078 (G3L01, G3L02) still wait in Slurm. Predictions of entry 14 stand.

## entry-17 (2026-11-27 16:10 PST, lead of E, batch 34): outcomes of entry 15 (71 pairs read); the G3 statement so far

Runs (all registered and closed; figures looked at): card runs closed by `nrpic-run finish` (G3B00-G3B05 completed,
G3B06 E-20261127-011021-d486e1b and G3L00 E-20261127-011026-3ddef60 stopped by preemption); readings, one per card run,
E-20261127-232843-3bf1357 (pilot b000-b009), -233216-4f58e3d, -233404-20d88a2, -234211-b43ef71, -235124-a47a503,
-235851-e1205c6, E-20261128-000141-77a990e, -000310-cd9ad64 (143 boxes: pairs 0-70 and p071); pair statistics
E-20261128-000627-00ed437 (`pairs.json`, `fig_g3_onepoint.png`, `fig_g3_tails.png`, `fig_g3_pairs.png`).
- P15-1 HOLDS: 143 of 143 boxes reach tlim with finite records; max <|H-<H>|/[H]> 7.15e-12, max <|M|/[M]> 0.0324; no cell
  with v <= 0; table spot check max 6.67e-9 (rule 1e-8); no pair dropped. C6-1 HOLDS: 125.7 s a run (124-136 s), 0.0349
  card-h. C6-3 holds (= P15-1). P5-3 as written would fail again on every box (max 4.1e-9 against 1e-9; the round-off of
  entry 12), recorded, not judged here.
- (V) of entry 4 FAILED as written (first clause): sigma^2_NR/var_ref - 1 = +0.00279 +- 0.00067, 4.1 combined standard
  errors (second clause, below 0.01, holds). Split against the lattice sum: NR 1.00134 +- 0.00045, reference 0.99855
  +- 0.00050 (each about 2.9 of its own errors, on opposite sides); R^NR gives the same NR excess (var 0.244293 against the
  lattice sum 0.244008). By A2 the result reads "NR differs from one-patch delta N in the variance by 0.28 +- 0.07 per
  cent". My expectation of entry 15 (about +0.004, outside three errors) holds in kind; no cause is named [JUDGEMENT:
  candidates are the finite-band second-order variance of the lattice field and the reference's own deficit at sigma =
  0.01, R39; a run that could tell them apart is the sigma-paired reference and a 160^3 baseline subset].
- (T) of entry 4 HOLDS on every item ("agrees within"): skewness 0.019721 +- 0.000010 against 0.01985 +- 0.00088 (-0.15
  combined s.e.); excess kurtosis 0.0014 +- 0.0009 against 0.0015 +- 0.0015 (-0.03); at the own width F_+(3)/Q 1.0889 vs
  1.1043 (-1.5), F_-(3)/Q 0.9164 vs 0.9043 (+1.35), F_+(4)/Q 1.2546 vs 1.2349 (+1.1, sampler), F_-(4)/Q 0.8327 vs 0.8071
  (+1.8), A(3) 0.0860 +- 0.0003 vs 0.0996 +- 0.0064 (-2.1), A(4) 0.202 +- 0.003 vs 0.2095 +- 0.0007 (-2.1). Entry 4's bands:
  skewness in [0.015, 0.032], A(3) in [0.05, 0.16], F_+(4)/Q in [1.1, 1.8], F_-(4)/Q in [0.5, 1.0], R^NR skewness 0.00089 in
  [0, 0.002], R^NR F_pm(4)/Q 1.047, 1.025 in [0.85, 1.2]: all hold. Reported, not judged: r at fixed nu sigma_lin
  (F_+(3) -0.1 %, F_-(3) +2.8 %, F_+(4) +3.9 %, F_-(4) +5.5 %, 0-3 s.e.), the trace of the variance excess (A2).
- P15-2 HOLDS: a_zeta = 6.647e-3 (pair-to-pair sd 7.9e-8), a_R = 3.0e-4, F_+(+) - F_-(-) at 3 sigma = 0.172 +- 0.001 Q(3)
  (at 4: 0.42 +- 0.01 Q(4)). P15-3 HOLDS: the pair mean of the skewness has a standard error 40 times below the single boxes'.
- P15-4 HOLDS.
- Level 2 (4d.7, reported) and kdriver records (A8): none ran (entries 14, 16); the sensitivity cannot be stated yet.
- A13 status: 71 of 128 pairs; (V) failed, (T) agrees, A1 gate passes on the pooled reference (2.9 s.e., barely), Z0-Z2
  passed, 4d.4 and 4d.5 pass, A4 not yet computed on the baseline, level 2 not run, the slicing limitation stated, no fresh
  verifier yet. G3 is NOT complete for review.

## entry-18 (2026-11-27 16:21 PST, lead of E, batch 34): level-2 jobs preempted again; queued once more

G3L01 (q0077, job 5533, E-20261127-232915-206b9ba) and G3L02 (q0078, job 5534, E-20261127-232917-76e1e18) were PREEMPTED
after 68 s at 15:58 PST; no member finished; both closed as stopped. Queued again unchanged as G3L01b, G3L02b (entry 14's
rule). G3B07b (q0079, job 5537) is running since 16:02; q0080-q0082 pend in Slurm; q0083, q0084 wait in the shared queue.

## entry-19 (2026-11-27 18:32 PST, lead of E, batch 36): the members still missing after the queue audit; predictions before they are queued

Found (queue audit of decision 0048 item 9, `nrpic-queue audit --owner E-stoch-inf`; sacct; each run's batch.list.status
and, per member, the final dump usr.sf.00001.dump; nothing of the dumps read): of the re-queued jobs of entries 14, 16 and
18, G3B08b (q0080, job 5538, E-20261127-233721-5a83c08) and G3B09b (q0081, job 5540, E-20261128-000123-7ea62cc) COMPLETED
with 22 of 22 members rc = 0 (pairs 82-103); every other one was PREEMPTED: G3B07b (job 5537, -233720-922a7ab) after 12 of
21 (m071, pairs 72-76, p077; m077 cut), G3B10b (job 5541, E-20261128-000127-f4fbf9f) after 2 of 22 (pair 104; p105 cut),
G3B11b (job 5546, -011609-ea3b9f3) after 4 of 22 (pairs 115-116; p117 cut), G3L00b (job 5552, -012413-7ca1bf1) after 0 of
12 (lp000 cut), G3L01b (job 5558, -014814-dbef4a2) after 1 of 12 (lp005; lm005 cut), G3L02b (q0088, job 5561,
-015422-3b47d95) after 0 of 14 at 18:27 PST (lp011 cut). All eight runs are closed (completed or stopped) and stay on
record. Complete baseline pairs now: 0-76, 82-104, 115-116, i.e. 102 of 128 (pair 71 joins p071 of job 5419 with m071 of
job 5537: same seed, sign, deck and build, entry 14's rule). Level-2 pairs: none (lp005 alone).
Missing: baseline m077, pairs 78-81, 105-114, 117-125 (47 runs), and 126-127 (in q0088); level 2: pairs 0-4 with k000,
k001 (12 runs), lm005 and pairs 6-10 (11 runs), pairs 11-15 (in q0088).
q0088 was dispatched under the corrected queue (dispatcher restarted 02:25Z): as a preempted batch entry it goes back to
waiting by itself (at most twice, RULES "Automatic retry"), so its 14 members are NOT entered again here. If the
dispatcher leaves it `incomplete` instead, the next lead retries it by hand (`nrpic-queue retry q0088`).
Entered again at priority 2 (six entries at most, no spares; shorter jobs than before, about 25 minutes each, so that a
preemption costs less and a retry repeats less), lines copied unchanged by label with `inputs/pick_lists.py`, every
override checked by `check_lists.py`, seeds and signs checked against the labels, release card build core-v0.7 as before:
G3B12 (base12.list: m077, pairs 78-81 and 105; 11 runs), G3B13 (base13: pairs 106-111; 12), G3B14 (base14: pairs 112-114,
117-119; 12), G3B15 (base15: pairs 120-125; 12), G3L03 (l2_00.list as it stands: level-2 pairs 0-4 with k000, k001; 12),
G3L04 (l2_04.list: lm005, level-2 pairs 6-10; 11). When all six and q0088 have completed: 128 of 128 baseline pairs and
16 of 16 level-2 pairs with the two kdriver records (A8, A11, A13).
Predictions (written before the entries are queued):
- P19-1 (C6-1 restated): a baseline run 0.033-0.038 card-h (on record 125.7 s); G3B12 in 22-26 min, G3B13-G3B15 in 24-28
  min; refuted if a job reaches its 45-minute limit.
- P19-2 (C6-2 kept as written, 1.1-1.7 times a baseline run): my expectation 1.05-1.15 (lp000 pointed to 1.08, lp005
  finished 141 s after the job started, start-up included), so the band's lower edge may fail; G3L03 and G3L04 in 24-32 min.
- P19-3 (C6-3 and P15-1 restated): every member rc = 0, finite records, max <|H-<H>|/[H]> < 1e-9, max <|M|/[M]> < 0.1;
  refuted by one member that fails.
- P19-4 (queue): preemption stays frequent (15 of 22 jobs of entries 14-18 were cut); I expect at least one of the seven
  entries to be preempted at least once and all seven to complete within their two automatic retries; refuted, in the sense
  that the plan needs a lead, if an entry ends `incomplete` after its third preemption.
- The readings and pair statistics follow entries 15 and 17 unchanged (same reader, rules, script, `--pairs 0-127`); the
  pairs read in entry 17 are not read again except with --save-fields where a member lacks them.

## entry-20 (2026-12-01 05:15 PST, lead of E, batch 47): the last members, 128 pairs, level 2, and the sigma-paired reference; predictions before any read

State found (sacct-equivalent record: each run's `batch.list.status` and, per member, the final dump; nothing of the dumps
read): q0088 (E-20261128-112653-f7f60b8, 14 of 14 rc = 0), q0101 (E-20261129-075140-3041dfa, 11 of 11), q0102
(-141111-8495e1b, 12 of 12), q0103 (-220410-3c3b5c3, 12 of 12), q0104 (E-20261129-075142-e69a67b, 12 of 12), q0105
(E-20261128-213607-27374c8, 12 of 12), q0106 (E-20261129-054521-21160eb, 11 of 11) completed; they are closed this
session by `nrpic-run finish`. The first attempts of q0101 (E-20261128-200346-6cc90c9, m077 only) and q0104
(E-20261129-012847-ca5565d, p120 only) were cut when the orchestrator entered the two entries again; both are closed as
stopped and are not read (the complete repeats hold the same members). Seen before this entry (so not predictions): the
status times give 125 s a baseline member and 138-139 s a level-2 member (ratio 1.10: C6-2's band 1.1-1.7 holds at its
lower edge; P19-2's expectation 1.05-1.15 holds); P19-1 holds (jobs of 11-12 members in 23-25 min); P19-3's rc part holds.
Unread so far: the members of the six earlier runs listed in entry 19 (m071, pairs 72-76, p077, 82-104, 115-116, lp005)
and of the seven runs above. Reading: `read_pilot.py --map table --msteps 4000 --save-fields` unchanged (entry 15 rules),
in two registered runs (A: the six earlier card runs; B: the seven above), 3 cores each at most; then `pairs_g3.py
--pairs 0-127`; then `level2_pairs.py` (new, this session): per pair i in 0-15 the paired differences level 2 minus
level 0 of skewness, excess kurtosis, F_pm(3), F_pm(4) at the own width and the variance, for zeta and R^NR, mean over
the 16 pairs with the standard error over pairs.
Predictions:
- P20-1 (health, P15-1 restated): every new member finite, max <|H-<H>|/[H]> < 1e-9, max <|M|/[M]> < 0.1, table spot
  check below 1e-8, no pair dropped. Refuted by one member that fails.
- P20-2 ((V) of entry 4 on 128 pairs, as written): I expect the excess to stay: sigma^2_NR/var_ref - 1 in [+0.0015,
  +0.0040] with a combined standard error near 6e-4 (the reference's 5e-4 dominates), i.e. (V) fails again by its first
  clause (3 to 5 combined errors); NR over the lattice sum in [1.0005, 1.0022]. If the excess falls below three combined
  errors, the 71-pair failure was a fluctuation and is recorded as such.
- P20-3 ((T) on 128 pairs): every item agrees within three combined errors, as on 71 pairs; the bands of entry 4 hold.
- P20-4 (level 2, G3-L2 of entry 2 and C6-4, reported, not judged): over the 16 pairs, level 2 moves F_pm(3) of zeta by
  less than 10 per cent and the skewness by less than 0.02 [the bands as written]. My expectation [JUDGEMENT, low
  confidence: the USR box has sd(R) about 0.49, so local coefficients do move]: mean paired change of the skewness below
  0.005 in size and of F_pm(3) below 5 per cent.
- P20-5 (R39, the sigma-paired reference; `langevin/scripts/ref_spec.py` with the new `NRPIC_REF_PAIRSEED`: the lattice
  variants sigma = 0.01, 0.05, 0.1 with the same random streams, so step i after the window opens draws the same normals
  at every sigma; 1.5e6 paths each, 128 band; `g3/r39_paired.py` reads the samples at N_e). From the unpaired values on
  record (0.99855 +- 0.0005 of the lattice sum at 0.01, pooled 8e6; 1.0025 +- 0.0005 at 0.1, E-20261125-160722-a6d1f26)
  I expect D = [var(0.1) - var(0.01)] / var_lattice in [+0.002, +0.006], at least five paired standard errors from zero
  (pair correlation above 0.9), and var(0.05) between the two. How it is read (fixed now): (a) if D is below three
  paired standard errors or below +0.0014 (half the NR excess of entry 17), the reference does not move with the
  coarse-graining enough to carry the excess, and coarse-graining of the reference is REFUTED as the cause of (V)'s
  failure; (b) if D is at least the NR excess minus its combined error and the NR value lies inside the range the
  reference spans over sigma in [0.01, 0.1], the failure of (V) is within the coarse-graining dependence of the
  one-patch reference and is stated so ("consistent with"; the code's window sigma = 1 lies outside the tested range,
  so this does not show which sigma the lattice corresponds to); (c) anything between is reported as undecided. The
  skewness: the paired difference of the skewness between 0.01 and 0.1 is reported against A10's bound 0.0027.

## entry-21 (2026-12-01 05:52 PST, lead of E, batch 47): outcomes of entry 20 (128 pairs, level 2, R39)

Runs (all registered and closed; figures looked at: fig_g3_onepoint, fig_g3_tails, fig_g3_pairs, fig_g3_level2, fig_g3_r39):
card runs closed by `nrpic-run finish` (q0088 E-20261128-112653-f7f60b8, q0101 E-20261129-075140-3041dfa, q0102
E-20261128-141111-8495e1b, q0103 E-20261128-220410-3c3b5c3, q0104 E-20261129-075142-e69a67b, q0105
E-20261128-213607-27374c8, q0106 E-20261129-054521-21160eb completed; the cut first attempts E-20261128-200346-6cc90c9 and
E-20261129-012847-ca5565d closed as stopped, not read); readings E-20261201-131800-0dc17a7 (A, 63 boxes of six earlier card
runs) and E-20261201-132556-0445852 (B, 76 boxes of the seven above); R39 E-20261201-131547-dad2014; statistics
E-20261201-134431-f4001b0 (`pairs/`, `level2/`, `r39/`). Two process faults, on record: (1) my wrapper waited for reading
A by testing for the state "submitted", which a local run never has ("running"), so reading B started at 05:25:56 beside
reading A and R39: 9 of my cores ran for about ten minutes against the cap of 6 (load average about 50 of 144); (2) a
second copy of reading B (E-20261201-133534-f1d8cab) started at 05:35 from the corrected wrapper and was stopped by
`nrpic-run stop` after one card run; closed as stopped, not used.
- P20-1 HOLDS: 256 baseline boxes and 32 level-2 boxes pass every rule of entry 15 (pairs_g3 drops no pair; level 2: max
  <|H-<H>|/[H]> 7.2e-12, max <|M|/[M]> 0.032, table spot check at most 6.5e-9, no cell with v <= 0).
- P20-2 HOLDS (band) and (V) of entry 4 FAILS again as written, first clause: on 128 of 128 pairs sigma^2_NR/var_ref - 1 =
  +0.00303 +- 0.00060, 5.04 combined standard errors (second clause, below 0.01, holds). NR over the lattice sum 1.00157
  +- 0.00033. My parenthesis "3 to 5 errors" is exceeded by 0.04; the band [+0.0015, +0.0040] holds.
- P20-3 HOLDS: (T) agrees on every item: skewness 0.019713 +- 0.000007 vs 0.01985 +- 0.00088 (-0.16), excess kurtosis
  (-0.65), F_+(3) (-1.70), F_-(3) (+1.20), F_+(4) (-0.08), F_-(4) (+0.78), A(3) 0.0860 vs 0.0996 (-2.13), A(4) 0.204 vs
  0.209 (-1.73 combined s.e.); entry 4's bands all hold; A5: a_zeta = 6.647e-3, a_R = 3.0e-4; mirroring gain 40.
- P20-4 HOLDS (level 2 minus level 0, 16 pairs, mean +- s.e. over pairs): variance +2.6e-4 relative (+6.26e-5 +- 3.3e-7);
  skewness of zeta +1.81e-4 +- 1.7e-6 (0.9 per cent of it); F_+(3) +0.29 +- 0.08 per cent, F_-(3) +0.08 +- 0.11, F_+(4)
  -1.2 +- 0.6, F_-(4) +0.4 +- 1.1 per cent; per pair at most 1.1 per cent in F_pm(3) and 1.9e-4 in the skewness (bands
  10 per cent and 0.02). Cell by cell the field moves more than its statistics: rms(zeta_L2 - zeta_L0) = 0.048-0.049
  sigma_lin in every box, correlation >= 0.9988 (reported; no cause named). Cost ratio 1.10 (entry 20, C6-2 at its edge).
- P20-5 HOLDS and decides by rule (b): with paired streams (path correlation 0.993) the one-patch variance rises from
  sigma = 0.01 to 0.1 by D = +0.00315 +- 0.00018 of the lattice sum (17.6 paired errors), to 0.05 by +0.00037 +- 0.00006;
  rule (a) cannot apply (D > 3 errors and > 0.0015); D is at least the NR excess minus its error (0.00315 >= 0.00243).
  NR against the range the reference spans: this run's own values are 0.99684, 0.99721, 0.99998 (each +- 0.0012,
  unpaired), NR 1.00157 lies 1.3 of those errors above the top; with the pooled 8e6 value at 0.01 (0.99855 +- 0.0005)
  plus the paired D, the reference at sigma = 0.1 reads 1.00170 +- 0.0005 and NR differs from it by -0.00013 +- 0.0006.
  Statement (entry 20 (b)): the failure of (V) lies within the coarse-graining dependence of the one-patch reference; the
  comparison at the fixed sigma = 0.01 is not sharper than that dependence. The test could have refuted coarse-graining
  as the cause (rule (a)) and did not [VERIFIED, runs above]. It does not show which coarse-graining the lattice
  corresponds to (the code's window has sigma = 1, outside the tested range) [JUDGEMENT]. Skewness: paired change
  0.01 -> 0.1 = -0.00016 +- 0.00045, so A10's bound (0.0027) is met: OPEN item 3 closes.
- Not done this session: A4 (box d phi, d Pi at N_f against the reference state; needs a pass over the dumps), the A8
  record of k000/k001 (rms(alpha - 1)), the fresh verifier. A13 therefore is not yet met (A4 is one of its items).
- Later the same session: 12 automatic retries of preempted G3 entries (2026-11-28/29) were still "submitted"; closed
  as stopped (none read; their members are repeated by completed runs). `nrpic-stage verify E-stoch-inf G3 --no-rerun`
  then PASSES with cached checksums; --full not run.

## entry-22 (2026-12-01 08:41 PST, lead of E, batch 48): A4 (state at N_f) and the A8 record; unit map, precision and predictions before any read

What is compared (SCOPE 4d.9 A4): the box's d phi and d Pi at N_f (final dump `usr.sf.00001.dump` of each of the 256
baseline members of pairs 0-127, box means removed) against the (phi, varpi) state that `ref_spec.py` recorded for every
path of the lattice variant sigma = 0.01 at N = N_f = 13 (`state_Nf` and columns 3-4 of `ref_inflection_samples.npz`
of E-20261125-152832-c301e92 and E-20261125-163825-ca2ebaa, 4e6 paths each, pooled 8e6). Reader: `g3/a4_state.py`
(new; reads only phi, Pi, alpha from the dump by offset; its first member is checked against
`g3/zeta_verify/scripts/zv_lib.read_dump` inside the run, bit for bit).

Unit map (risk R48), written before the read. The deck is in code units G = c = 1, time unit 1/H*, a* = 1
(`g2prod/inputs/usr_prod.athinput` header); the reference uses the reduced M_Pl = 1 and time in 1/M_Pl. So
- phi_ref = S phi_code with S = sqrt(8 pi) = 5.013257: the deck's phi0 = -0.164328188347 times S is -0.823819366,
  the reference background phi at N* = 3 (-0.8238193664599758, ref json `background`) [VERIFIED, arithmetic];
- varpi_ref = dphi_ref/dt_ref = S H* Pi_code, H* = 9.36231877388068e-6 (`usr/results/usr_reference.json` T1/H_star,
  equal to the ref background H at N = 3): the deck's pi0 = 0.0323658652791 gives 1.51910e-6 against the reference's
  dphi/dN H = 0.16225839 x 9.36232e-6 = 1.51912e-6 at N* [VERIFIED, arithmetic; Pi_code = +dphi/dt on the geodesic
  slice, alpha = 1, zero shift].
Variances map with S^2 and (S H*)^2, skewness and correlation are unit-free. The box's slice at tlim is the
reference's slice: on the geodesic slice K is uniform (rms dK/|K| 5e-13 at N_f, member json `rms_dK_over_K`) and rms
dchi/chi is 8e-7, so local e-folds agree to 4e-7 while zeta ~ 0.49 (A8's finding).

Reference values (sigma = 0.01 lattice variant, N_f = 13): var_phi 4.9133e-13 +- 2.8e-16 and 4.9124e-13 +- 2.7e-16
(the two runs; 0.06 per cent each, 0.04 pooled), skew_phi 0.0007 +- 0.0012 and 0.0008 +- 0.0013, var_varpi 7.534e-27 +-
4.4e-30 and 7.532e-27, skew_varpi 0.0110 +- 0.0012 (both), corr(phi, varpi) 0.9999971 (both); mean_phi -0.27981015
(background -0.2798101506, difference 1 s.e.), mean_varpi 1.26546e-11 (background 1.26545e-11).

Precision, fixed now: box statistics per pair = mean of the two members' (variance, skewness, excess kurtosis,
correlation); mean and standard error over the 128 pairs. Expected s.e. of the box variance about 0.035 per cent (the
per-pair scatter of the zeta variance about the ensemble, 0.0037, over sqrt(128): entry 21's 1.00157 +- 0.00033), the
reference's 0.04 per cent pooled, combined about 0.055 per cent. Skewness: the box's pair mean removes the first-order
(Gaussian) sample part (mirroring gain 40 for zeta, entry 21), so the reference's 0.0009 pooled dominates.

Predictions:
- A4-0 (map, R48): the box mean of phi at tlim mapped by S lies within 5e-9 of the reference's mean_phi (0.7 per cent of
  sd(phi) = 7.0e-7) in every member; the mapped box mean of Pi within 1 per cent of mean_varpi. A wrong factor in the
  map shows as an order-one miss. Refuted by any member outside.
- A4-1 (variance of d phi): var_box/var_ref - 1 = +0.0030 +- 0.0007, the excess of (V) (entry 21: +0.00303 +- 0.00060),
  because zeta at N_f is the end-surface map of this state and the map is shared by reader and reference: the excess
  is in the state, not in the map. Refuted if the ratio lies outside [+0.0010, +0.0050], i.e. if more than about three
  combined errors of the (V) excess are not in the state (then part of it is in the map). The bar of entry 4 ("within
  1 per cent") is reported as well.
- A4-2 (variance of d Pi): the same ratio as d phi within 0.002 (the reference's corr 0.999997: varpi follows phi on the
  attractor) [JUDGEMENT].
- A4-3 (skewness): box skew(d phi) in [-0.002, +0.003] and within three combined s.e. of the reference's 0.0007; box
  skew(d Pi) in [0.007, 0.015] and within three combined s.e. of the reference's 0.0110 (the curvature of the attractor
  varpi(phi), which the box shares if it is on it) [JUDGEMENT]. Entry 4's "both below 0.005 in magnitude" is reported as
  written: I expect it to FAIL for d Pi (the reference itself sits at 0.011, which was not known when entry 4 was
  written).
- A4-4 (correlation): box corr(d phi, d Pi) per member at least 0.9999.
- A8 record (k000, k001 of E-20261128-213607-27374c8, K-driven lapse, seeds 20262000 and 20262001, twins: the pilot's
  geodesic b000 and b001 of E-20261126-002413-65295f3, same seed and amplitude): rms(alpha - 1) at N_f below 1e-5 (entry
  4); H int (alpha - 1) dt per cell estimated without a time series as (phi_k - phi_twin)/(dphi/dN) at N_f (first order,
  box means removed and kept, both reported) below 1e-3 sigma_lin in rms; the uniform part from the history's <alpha>
  (column 7, trapezoid in t). Refuted if either rms is above its bar.

## entry-23 (2026-12-01 08:48 PST, lead of E, batch 48): outcomes of entry 22 (A4 and the A8 record; run E-20261201-164232-8de7071)

Run: `g3/a4_state.py`, 256 final dumps of pairs 0-127 (phi, Pi read by offset; 3 workers, about 4 min), reference
pooled from the two 4e6-path samples (block standard errors, 80 blocks), A8 from k000/k001 against b000/b001. Reader
check: phi and Pi of p000 bit-identical to `zv_lib.read_dump`. Figure `fig_a4_state.png` looked at (per-pair variance
ratios scatter by about 0.004 around the mean; the (V) band of entry 21 lies on the A4 band; skewness points; box
means against the reference).
- A4-0 HOLDS (map, R48 closed): the mapped box mean of phi differs from the reference's mean_phi by at most 2.0e-10 in
  every member (0.03 per cent of sd(phi) = 7.0e-7; bar 5e-9), and from the background phi(N_f) by -5.1e-11; the
  mapped box mean of Pi from mean_varpi by at most 2.1e-6 relative (bar 1 per cent). The map phi_ref = sqrt(8 pi)
  phi_code, varpi_ref = sqrt(8 pi) H* Pi_code is right.
- A4-1 HOLDS: var_box(d phi)/var_ref - 1 = +0.00303 +- 0.00060 (5.0 combined standard errors; box s.e. 0.00033,
  reference 0.00050), equal to the (V) excess of zeta (+0.00303 +- 0.00060, entry 21) to the digits shown. So the
  excess of (V) is in the state at N_f, not in the end-surface map that reader and reference share. Entry 4's bar
  ("within 1 per cent") holds.
- A4-2 HOLDS: var_box(d varpi)/var_ref - 1 = +0.00288 +- 0.00060, 0.00015 from d phi's (bar 0.002).
- A4-3 HOLDS: skew(d phi) box 0.000892 +- 0.0000003 (pair means), reference 0.00073 +- 0.00088, difference +0.18
  combined s.e.; skew(d varpi) box 0.011170 +- 0.000004, reference 0.01098 +- 0.00088, +0.22 combined s.e. Both in
  their bands. Entry 4's "both skewnesses below 0.005 in magnitude" FAILS as written for d varpi (0.0112), as entry 22
  expected: the one-patch state carries the same 0.011 (the curvature of the attractor varpi(phi)), which entry 4 did
  not know.
- A4-4 HOLDS: smallest per-member corr(d phi, d varpi) 0.9999970 (box mean 0.99999706, reference 0.99999708).
- A8 record HOLDS (k000, k001): rms(alpha - 1) at N_f 2.8e-6 and 2.5e-6 (bar 1e-5; box means -4e-12); H int (alpha - 1)
  dt per cell, estimated at first order as (phi_k - phi_twin)/(dphi/dN), rms 5.0e-5 and 4.3e-5 sigma_lin (bar 1e-3);
  its uniform part from the history's <alpha>, -6e-11 sigma_lin. The K-driven lapse moves the end state by 5e-5 of the
  width: the slicing limitation of A8 stands as written (a K-driven slicing tests nothing in this model).
What (V)'s failure now rests on [VERIFIED, runs E-20261201-164232-8de7071, E-20261201-134431-f4001b0]: the boxes' state
at N_f, field and momentum alike, is wider than the sigma = 0.01 one-patch state by 0.30 per cent, five combined errors;
the one-patch state itself widens by 0.315 +- 0.018 per cent from sigma = 0.01 to 0.1 (R39). A13's "comparison of A4
stated with its errors" is met by the lines above; the G3 note section takes them.

## entry-24 (2026-12-01 16:04 PST, lead of E, batch 54): the paired mesh set of decision 0065 item 4(b); predictions before any run

Purpose: the mesh dependence of the box variance found by the fresh verifier (seed 20262000: var(zeta)/own lattice sum - 1
= 2.713e-3 at 128^3, 2.162e-3 at 160^3, both signs paired, s = 1; 2.649e-3, 2.098e-3 at s = 1/2; run
E-20261201-233212-8685893) measured on four seeds and three meshes, the first of the three steps that must precede any
statement on the variance (stage/G3/OPEN.md, batch 54). No statement of agreement, disagreement or cause follows from
this set alone.
Members: seeds 20262000-20262003, s = +1 and -1, decks of g3r.list (nmax2 = 1024, the same mode file and random numbers),
dumps at t = 0 and tlim, release card build core-v0.7 (.work/build_gpu_v07/src/athena, sha256 2992fe8f..., the build of
the baseline and of G3-R). 128^3: the baseline's b000-b003 and m000-m003 (no rerun); 160^3: seed 0 from G3-R
(E-20261126-041110-0a78c93), seeds 1-3 new (inputs/mesh160.list, 6 runs); 192^3: seeds 0-3 new (inputs/mesh192a.list,
mesh192b.list, 4 runs each). Cost from G3-R's 304 s per 160^3 run: 160^3 6 x 0.085 = 0.51 card-hours; 192^3 at x2.1
per run, 8 x 0.18 = 1.4 card-hours; total about 1.9 card-hours in three queue entries at priority 2. Disk: 3.2 GB per
160^3 member (G3-R: 13 GB for four), about 5.5 GB per 192^3 member: 19 + 44 = about 63 GB on /data.
Reader: per member var(zeta) over its own lockstep lattice sum at N_f, zeta by the track's table map (g3/zeta_table.py)
or by the verifier's map (stage/G3/verifier/vlib.py, resolution_amp.py), pair means E(seed, mesh). Figure: E against
1/N^2 per seed with the pair-mean line.
Predictions (P24-1 to P24-4), written before any run:
P24-1 The 128^3 -> 160^3 change of E is the same for every seed: seeds 1-3 each within 30 per cent of -5.5e-4 (the
      verifier calls the mesh change first order in the amplitude and seed-independent to the extent the per-mode error
      is). Refuted if any seed's change lies outside [-7.2e-4, -3.9e-4].
P24-2 E converges: the 160 -> 192 change has the sign of the 128 -> 160 change and is smaller. For a power law in the
      spacing with order p between 2 and 5 its size is between 0.29 and 0.54 of the 128 -> 160 change, i.e. seed 0 at
      192^3: E between 1.86e-3 (p = 2) and 2.00e-3 (p = 5). Refuted if E(192) of seed 0 lies outside [1.70e-3,
      2.10e-3] or the change reverses sign.
P24-3 The order p read from the three meshes (pair means over the four seeds) lies between 2 and 6. Refuted outside
      [1.5, 7]. [JUDGEMENT: G3-R measured order 5 on the first-order part of R mode by mode; the variance may carry the
      second-order stencil error of the kick.]
P24-4 Extrapolated to vanishing spacing with the p of P24-3, the mesh-dependent part of the 128^3 excess is between 0.8e-3
      and 1.6e-3 (seed-independent); the 128-pair mean excess over the box's own sum (1.51e-3, verifier) minus that part
      lies between -0.1e-3 and +0.7e-3. This number is reported, not judged: it is one input of step 3 of OPEN.md.
What would make the set uninformative: a 192^3 member that stops (guard, memory) or a seed whose 128^3 member here
differs from the baseline's dump (none is rerun; the pairing rests on equal decks and build).

## entry-25 (2026-12-02 17:42 UTC, lead of E, batch 66): q0152 and q0153 read against entry 24 (two of three meshes complete)

q0152 E-g3-mesh160 (run E-20261202-132526-884d9fe, job 6082 COMPLETED 30 min 26 s, 0.51 card-hours; closed, 83 files,
19.7 GB) and q0153 E-g3-mesh192a (run E-20261202-133728-43736bf, job 6084 COMPLETED 41 min 43 s, 0.70 card-hours;
closed, 57 files, 22.4 GB). q0154 E-g3-mesh192b (seeds 2-3 at 192^3, run E-20261202-145133-438f4f2, job 6087) was
still running at this read. Reader `g3/mesh_read.py` (the fresh verifier's map and lattice sum, unchanged), run
E-20261202-173732-bd01ef2, figure `fig_mesh_read.png` looked at (E against 1/N^2, four seeds, the 192^3 points of seeds
0-1). E = pair mean of var(zeta)/own lattice sum - 1:
| seed | 128^3 | 160^3 | 192^3 |
|---|---|---|---|
| 0 | 2.713e-3 | 2.162e-3 | 2.019e-3 |
| 1 | 4.087e-3 | 3.540e-3 | 3.398e-3 |
| 2 | 3.997e-3 | 3.454e-3 | (q0154) |
| 3 | 3.614e-3 | 3.069e-3 | (q0154) |
- P24-1 HOLDS: the 128 -> 160 change is -5.47e-4, -5.43e-4, -5.45e-4 for seeds 1-3 (seed 0: -5.51e-4, the verifier's
  value), all inside [-7.2e-4, -3.9e-4]; seed-independent to 1.4 per cent although E itself differs by 1.4e-3 between seeds.
- P24-2 HOLDS as written (E(192) of seed 0 = 2.019e-3 inside [1.70e-3, 2.10e-3]; same sign, 0.26 of the first step);
  the point band "1.86e-3 (p = 2) to 2.00e-3 (p = 5)" was missed by 1 per cent because p is 5.5.
- P24-3 HOLDS on the two seeds that have three meshes: p = 5.540 (seed 0), 5.543 (seed 1), 5.54 for their mean;
  inside [2, 6]. Not complete (seeds 2-3 at 192^3 pending).
- P24-4 (reported, not judged): with p = 5.54 the mesh-dependent part of the 128^3 excess is 7.7e-4 (seeds 0-1), 4 per
  cent below the predicted [0.8e-3, 1.6e-3]; the 128-pair mean excess (1.51e-3, verifier) minus it is 0.74e-3, just
  above the predicted [-0.1e-3, +0.7e-3]. Two seeds only: not a result.
- What this does to criterion (V) of G3, stated only from what the third mesh cannot overturn: on all four seeds the
  excess of the 128^3 box variance over its own lattice sum falls by 5.45e-4 +- 0.02e-4 when the spacing shrinks by
  1.25 at fixed random numbers, 36 per cent of the 128-pair mean excess. The 128^3 excess of (V) is therefore not a
  property of the continuum system at that size; (V) stays failed as written and no statement of agreement or
  disagreement follows. What q0154 decides: the order and the extrapolated remainder (0.74e-3 on seeds 0-1).
- Card-hours of the two entries: 1.21.

## entry-26 (2026-12-02 14:20 PST, lead of E, batch 70): q0154 closed; what the read of seeds 2-3 at 192^3 is expected to give

q0154 E-g3-mesh192b (run E-20261202-145133-438f4f2, job 6087) closed by `nrpic-run finish` at 22:02 UTC (four members
x192_p2, x192_m2, x192_p3, x192_m3). The reader is entry 25's `g3/mesh_read.py` unchanged, now with `--q0154`. Entry 24's
P24-1 to P24-4 stand as written; added before the read, from entry 25: the 160 -> 192 change of seeds 2 and 3 equals
that of seeds 0 and 1 (-1.43e-4, -1.42e-4) to within 5 per cent, so p of the four-seed pair mean lies in [5.3, 5.8] and
the extrapolated mesh part of the 128^3 excess is 0.74e-3 to 0.80e-3. Refuted if a seed's 160 -> 192 change lies
outside [-1.6e-4, -1.25e-4] or the pair-mean p outside [5.0, 6.1].

## entry-27 (2026-12-02 14:42 PST, lead of E, batch 70): the paired mesh set on three meshes, read against entries 24 and 26

Run E-20261202-222926-1bb3c8e (`g3/mesh_read.py --q0154`, 2 cores, 4 min; `g3/mesh/mesh_read.json`,
`g3/mesh/fig_mesh_read.png`, looked at: four parallel lines in 1/N^2, curving toward the finest mesh). E = pair mean of
var(zeta)/own lattice sum - 1:
| seed | 128^3 | 160^3 | 192^3 | 128->160 | 160->192 | p |
|---|---|---|---|---|---|---|
| 0 | 2.713e-3 | 2.162e-3 | 2.019e-3 | -5.51e-4 | -1.434e-4 | 5.540 |
| 1 | 4.087e-3 | 3.540e-3 | 3.398e-3 | -5.47e-4 | -1.422e-4 | 5.543 |
| 2 | 3.997e-3 | 3.454e-3 | 3.312e-3 | -5.43e-4 | -1.413e-4 | 5.545 |
| 3 | 3.614e-3 | 3.069e-3 | 2.927e-3 | -5.45e-4 | -1.417e-4 | 5.544 |
| mean of four | 3.603e-3 | 3.056e-3 | 2.914e-3 | | | 5.543 |
- P24-1 HOLDS (four seeds; done in entry 25). P24-2 HOLDS. P24-3 HOLDS, now complete: p = 5.543 for the four-seed mean,
  5.540-5.545 per seed, inside [2, 6]. P24-4 (reported): with p = 5.543 the extrapolation removes 7.70e-4 from the
  four-seed 128^3 value (E0 = 2.833e-3); 4 per cent below the predicted [0.8e-3, 1.6e-3]; the 128-pair mean excess over
  the own sum (1.51e-3, verifier) minus it is 0.74e-3, just above the predicted [-0.1e-3, +0.7e-3].
- Entry 26: the 160 -> 192 change of seeds 2 and 3 (-1.413e-4, -1.417e-4) inside [-1.6e-4, -1.25e-4]: HOLDS; p in
  [5.0, 6.1]: HOLDS; mesh part 0.74-0.80e-3: HOLDS (0.770e-3).
- (V) as it now stands (stage/G3/OPEN.md update batch 70): FAILED AS WRITTEN at 128^3; the mesh dependence in numbers
  is above; no cause named and no statement of agreement or disagreement (decision 0065 item 4(a)).
