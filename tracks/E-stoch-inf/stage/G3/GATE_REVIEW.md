# GATE_REVIEW.md: independent gate review of G3 of E-stoch-inf

Reviewer of batch 54 (decision 0019 item 3; decision 0065 item 4(d)), fresh context, 2026-12-01 from 16:09 PST to
16:35 PST. I produced none of the work under review. No tag `stage/E-stoch-inf/G3-pass-*` existed when I
started (`git tag -l 'stage/E-stoch-inf/*'`: G0, G1, G2 and G2T pass tags only). Main was already merged
(`git merge --no-edit main`: up to date at 64c93d429).

**Read.** CLAUDE.md; CHARTER.md to "Owners" and sheet 9.8 (G3 of Track E: "tail statistics, compared with
E-pre-3"); brief lines 674-686; decisions 0013, 0016, 0038, 0040, 0060 item 3, 0061 item 6, 0064 item 3, 0065; the
package `stage/G3/` (STAGE_REPORT, CHECKLIST, EVIDENCE, OPEN, VERIFIER.md and `verifier/`, VERIFY_RESULTS);
`spec/scope/SCOPE.md` 4d and 4d.9 (A1-A14); `g3/JOURNAL.md` entries 2, 4, 17, 20-24; `zeta/JOURNAL.md` entries 6-9;
the note `repro/note/manuscript/main.tex` (intro list, Sec. "Tail statistics" lines 292-372, discussion, summary)
and its ledger table `tab:ledgertailstatistics`.

**Opened as evidence.** `pairs/pairs.json`, `level2/level2.json`, `r39/r39.json` of E-20261201-134431-f4001b0;
`a4.json` of E-20261201-164232-8de7071; `g3c.json` of E-20261126-115943-32970f2; `g3r.json` and `g3r_modes.npz` of
E-20261126-120438-9d48377; the reference JSON and both 4e6-path sample arrays (E-20261125-152832-c301e92,
E-20261125-163825-ca2ebaa); the verifier's `resolution_amp.json` (E-20261201-233212-8685893) and `stats.json`
(E-20261201-234450-f747891); the member dumps of seed 20262000 at 128^3 (G3-C, baseline b000/m000) and 160^3 (G3-R)
and of k000/k001. Figures, each looked at with the Read tool: fig_g3_onepoint, fig_g3_tails, fig_g3_pairs,
fig_g3_r39, fig_g3_level2 (E-20261201-134431-f4001b0), fig_a4_state (E-20261201-164232-8de7071), fig_g3c
(E-20261126-115943-32970f2), fig_g3r (E-20261126-120438-9d48377), the verifier's fig_resolution_amp and fig_t_pulls,
and my fig_review_g3 and fig_review_g3_r7.

**Ran.** (1) `harness/bin/nrpic-stage verify E-stoch-inf G3` (section 4). (2) My own check, registered, processors,
2 cores, no card time: **E-20261202-001931-91b6056** (R1-R6; its R3 tail-fraction rows carry a reporting bug of
mine, the model fractions multiplied by Q(nu) twice; kept on record), **E-20261202-002155-26bd4c4** (the same with
R3 fixed and the model's input error added; R1, R2, R4-R6 identical to the first run), **E-20261202-002606-2942d7c**
(R7). Scripts `scratch/E-stoch-inf/gate_review_G3/review_g3.py`, `review_g3_r7.py` (inputs of the manifests; they
use the fresh verifier's dump reader and map, `stage/G3/verifier/vlib.py`, for zeta, and my own code for the rest).
Output about 1 MB on /data.

## 0. Verdict

**Recommendation: PASS WITH RESERVATIONS, for a narrowed claim** (section 3): on 128 mirrored pairs of 128^3 USR
boxes (one seed set, one box and band |n| <= 32, the code's window sigma = 1, geodesic slicing, reading at N_f = N* +
10, end surface N_e = N* + 15, release card build core-v0.7, level 0), the tail shape of the delta-N curvature
perturbation agrees with one-patch stochastic delta N of the same band within three combined standard errors on
every pre-registered item; the variance is excluded (decision 0065 item 4(a); (V) failed as written, recorded).
Every item of A13, the scope's definition of "G3 met", exists and I found each one shown by its evidence; (V) fails
as written and A13 asks only that it be stated with its error, which it is.

What the gate may not sign, and why it is narrower than the package's wording suggests: the non-Gaussianity of
zeta is put in by the end-surface map Delta N_bg, which the reading and the reference share. The map alone gives a
skewness 0.0206; the lattice's state at N_f contributes -0.00089 (4.3 per cent); the reference's zeta skewness
equals the shared map minus its own state skewness to 8e-6 (R2). The skewness item of (T) is therefore the A4
comparison of the states' skewness, with a 3-standard-error reach of 0.0026, 13 per cent of the delta-N skewness,
and the eight items of (T) are one number: the boxes' tails follow a local-quadratic model of their own skewness to
a tenth of a per cent at nu = 3 (1 per cent at nu = 4), the reference's within about two of its errors (R3). The result is a null result at that
precision: the full-GR evolution of the band through USR to N_f adds no non-Gaussianity to the state that one-patch
Langevin lacks, above 13 per cent of the delta-N skewness. It says nothing about the separate-universe step after
N_f, which both sides take.

Conditions I attach: the note's introduction states a variance disagreement ("its variance is larger by a few parts
in a thousand", main.tex line 49) against decision 0065 item 4(a) and against its own Sec. "Tail statistics"; it
must be corrected before the gate record cites the note (finding F1). C9 and C15 (minimum schematics) are FAILED as
written and do not touch the science; they are owed before G4.

My own check could have shown a mesh dependence of the tail shape and did not: at the same points of space the
160^3 solution of seed 20262000 gives the 128^3 tail counts beyond 4 and 4.5 sigma exactly and F_pm(3) within 0.06
per cent (R7); the changes of up to 9 per cent at nu = 4 between the two grids are where the grid points
fall, not the solution (R1). This narrows the "one mesh" reservation for the tail shape to "one seed"; it does not
touch the variance, whose mesh dependence the verifier measured.

## 1. My own check: predictions (committed before the run)

Script `scratch/E-stoch-inf/gate_review_G3/review_g3.py` (input of the registered run), 2 cores, processors only,
reads committed run outputs; output a few MB on /data. Uses the fresh verifier's dump reader and map
(`stage/G3/verifier/vlib.py`, independent of the track's) for zeta; everything else is my own code. Seen before
writing these lines, so not predictions: the verifier's `resolution_amp.json` (pair skewness of seed 20262000 at
s = 1: 0.0194865 at 128^3, 0.0194813 at 160^3), `pairs.json`, `a4.json`, `g3r.json`, the G3-C and G3-R figures, and
a first-order Edgeworth estimate I made by hand (A(3) about 4.38 times the skewness: 0.086 for the boxes, 0.087 for
the reference's own skewness).

- R1a (identity). The G3-C 128^3 members of seed 20262000 at s = +-1 (21 dumps, constraint fields on) hold the
  same field at N_f as the baseline members b000 and m000: max |d phi| below 1e-10 of sd(phi) and max |d zeta|
  below 1e-9. Refuted above 1e-6 of sd(phi): then the mesh comparison below concerns another run than the baseline.
- R1b (mesh robustness of the tail shape; the question the gate has to answer for "one mesh"). For the seed-0
  mirrored pair, every item of (T) changes from 128^3 to 160^3 (same random numbers) by less than 0.5 of the
  combined standard error of its (T) comparison on 128 pairs: skewness (below 2e-5: a reproduction, the numbers
  above), excess kurtosis (below 8e-4), F_+(3) and F_-(3) at the own width (relative change about 0.2 per cent,
  bar 0.5 combined s.e. = about 0.47 per cent of F_+(3)), A(3) (below 0.003); the even-part coefficient a_zeta by
  less than 1e-3 of itself. F_pm(4) and A(4) of one pair carry the resampling of about 80 cells beyond 4 sigma per
  box and are reported, not judged. At s = 1/2 the relative changes are of the same size. Refuted if skewness,
  excess kurtosis, F_pm(3) or A(3) moves by more than 0.5 combined s.e.: then the tail shape has a mesh dependence
  comparable to the resolution of (T), and (T) cannot be signed at one mesh.
- R2 (what the comparison tests; arithmetic on the committed JSON). The skewness of zeta is the map's plus the
  state's: skew(zeta) = skew_map - skew(state) with skew_map = 6 a_map sigma_lin and a_map = a_zeta + a_R
  (A14 (b)). Expected: skew_map about 0.0206; the boxes' state contributes -0.00089 (a_R/a_zeta about 0.045); the
  reference's zeta skewness equals skew_map minus its own state skewness (0.00073 +- 0.00088) within 3e-4; the (T)
  skewness difference (-0.00014) equals minus the A4 state-skewness difference (-0.00016) within 5e-5. So the (T)
  skewness item is the A4 state comparison with the map's 0.0206 cancelled, and its 3-s.e. reach on the state is
  about 0.0026, 13 per cent of the map's skewness. Refuted if either side's zeta skewness misses map minus state by
  more than 3e-4: then something beyond a local quadratic map (gradients, a cubic term) enters, and (T) tests more
  than the state.
- R3 (the eight items are one number). A local-quadratic model zeta/sigma = (g + a (g^2 - 1))/sqrt(1 + 2 a^2) with a
  from each side's own non-Gaussianity reproduces the boxes' items: F_pm(3)/Q(3) within 1 per cent, A(3) within
  0.004, excess kurtosis within 1e-3, skewness within 1e-4 when a comes from a_zeta. For the reference (a from its
  own skewness) the model's A(3) is about 0.087 and the measured 0.0996 +- 0.0064 lies about two of its errors
  above it: the -2.1 pull of A(3) in (T) is then the reference's own sampling, not the lattice. Refuted if the box
  items miss the model by more than these bars (the boxes' tail would carry structure beyond the quadratic) or if
  the reference's A(3) lies within one error of its model (then the pull is not explained this way).
- R4 (A1 gate errors). Pooled 8e6 paths: var/lattice sum 0.99855; moment-based s.e. 5.0e-4 within 3 per cent (excess
  kurtosis near 0), so 2.9 s.e. from 1; batch-means s.e. (80 and 100 batches) within 15 per cent of the moment-based
  one (their own scatter is about 8 to 11 per cent), so the verifier's 3.2 s.e. is the scatter of an error estimate,
  not correlated paths. Each 4e6 sample alone within 3 moment-based s.e. Refuted if batch means exceed the moment
  error by more than 25 per cent (correlated paths: every reference error of (T) would be too small).
- R5 (G3-R, ledger row 182, which the verifier did not check). From the saved per-mode arrays: L = (8 O(1/2) - O(1))/3
  equals the stored L to 1e-12; factor of the maxima 3.116, median of the ratio 2.631, sign agreement 1.000 (real
  part) and 0.9965 (imaginary part), to four digits; order from the median about 4.3; the median ratio rises from the
  lowest shells (about 2.4) to the highest (about 2.8). This checks arithmetic and selection only, not the extraction.
- R6 (A8 record, ledger row 180, not checked by the verifier). k000, k001 against their geodesic twins b000, b001:
  rms(alpha - 1) at N_f 2.8e-6 and 2.5e-6 within 5 per cent; the first-order shift (phi_k - phi_b)/(dphi/dN), box
  mean removed, rms 5.0e-5 and 4.3e-5 sigma_lin within 10 per cent. Refuted outside.
- R7 (added after R1 had run, committed 16:26 PST in 2942d7c1e; the "16:33" first written here was wrong; R1's
  outcome is known and is the reason for R7). R1 found the seed-0 pair's
  F_pm(4) lower at 160^3 than at 128^3 in four of four cases (-1.4, -5.3 per cent at s = 1; -7.4, -8.7 per cent at
  s = 1/2), each one pair with 35 to 55 cells beyond 4 sigma per box. If that were a property of the solution and not of
  where the grid samples it, it would be several combined s.e. of the nu = 4 items of (T). Test
  (`gate_review_G3/review_g3_r7.py`, tested on an analytic field: resampling error 7e-14): the 160^3 fields evaluated
  at the 128^3 cell centres by Fourier interpolation (|n_i| < 64), zeta formed there with the same map, compared point
  by point with the 128^3 zeta. Prediction: at the same points rms(d zeta) below 2e-3 of sigma (per-mode differences of
  the first-order part 1e-6 to 1e-4 up to |n| = 16, G3-R, larger toward |n| = 32), and the pair's F_pm(4) differ by
  less than 1 per cent, F_pm(3) by less than 0.2 per cent, skewness by less than 2e-5: the changes of R1 at nu = 4 are
  the resampling of the grid. Control: the truncation |n_i| < 64 changes phi on its own grid by less than 1e-6
  relative. Refuted if the same-point F_pm(4) change exceeds 1 per cent (then the nu = 4 items of (T) carry a mesh
  dependence of the size of their judged error and cannot be signed at one mesh).

### 1b. Outcomes (runs E-20261202-001931-91b6056, E-20261202-002155-26bd4c4, E-20261202-002606-2942d7c)

`review_g3.json` and `review_g3_r7.json` in the run directories; figures `fig_review_g3.png` (mesh change of each
(T) item in combined s.e.; tail curves of the seed-0 pair at both meshes; G3-R ratio per mode) and
`fig_review_g3_r7.png` (own-grid against same-point changes; histogram of the same-point zeta difference), both
looked at.

- R1a HOLDS, exactly: the G3-C 128^3 members and the baseline b000/m000 have bit-identical phi and zeta at N_f
  (max differences 0). The mesh comparison below is of the baseline's own seed-0 members.
- R1b HOLDS for every judged item, s = +-1, 128^3 -> 160^3, in combined s.e. of (T): skewness -5.2e-6 (0.006),
  excess kurtosis -4.5e-6 (0.003), F_+(3) +0.41 per cent (0.41; my estimate "about 0.2 per cent" was low by a factor
  two, inside the bar), F_-(3) -0.10 per cent (0.10), A(3) +0.0025 (0.40), a_zeta 7e-6 of itself; s = +-1/2 alike.
  Reported: F_+(4) -1.4, F_-(4) -5.3 per cent, A(4) +0.019 (s = 1); -7.4, -8.7 per cent, +0.007 (s = 1/2).
- R7 HOLDS: at the same points the 160^3 solution differs from the 128^3 one by rms 6.45e-4 sigma in zeta (max
  3.2e-3 sigma); the pair counts beyond 4 sigma are identical (108 and 73 cells at s = 1; 99 and 83 at s = 1/2),
  beyond 4.5 sigma identical, F_pm(3) within 0.055 per cent, the skewness equal to the 160^3 grid's own to 3e-11;
  truncation control 6e-9 (phi) and 1.4e-7 (Pi). The nu >= 3.5 changes of R1 are where the two grids sample the same
  field; at fixed random numbers the tail shape is mesh-independent between 128^3 and 160^3. One seed only.
- R2 HOLDS: skew_map = 0.02059 (a_map = a_zeta + a_R = 6.948e-3); a_R/a_zeta = 0.045; the boxes' state contributes
  0.043 of skew_map; the reference's zeta skewness predicted from the shared map and its own state skewness,
  0.019858, against its measured 0.019850 +- 0.00088 (difference 8e-6); the (T) skewness difference -1.37e-4 against
  minus the A4 state difference -1.59e-4 (2.1e-5 apart). The 3-s.e. reach of (T) on the state's skewness: 0.0026,
  12.8 per cent of skew_map.
- R3 HOLDS (run 002155; run 001931's R3 rows are wrong by my bug, kept on record). Boxes, model from a_zeta sigma_lin
  = 0.003283: F_+(3)/Q 1.0878 against 1.0869, F_-(3)/Q 0.9154 against 0.9148, A(3) 0.0861 against 0.0860, excess
  kurtosis 0.0005 against 0.0004 +- 0.0007, skewness 0.019700 against 0.019713; F_pm(4)/Q 1.223, 0.806 against
  1.234, 0.815 (0.9 box s.e. each), A(4) 0.2054 against 0.2045. Reference, model from its own skewness: A(3) 0.0867
  +- 0.0038 (input error) against 0.0996 +- 0.0064 (+2.0 s.e., +1.7 with the model's error), F_+(3)/Q 1.0885 against
  1.1043 (+1.5), F_-(3)/Q 0.9147 against 0.9043 (-1.1); at nu = 4 (importance sampled) within the model's input error
  (pulls 0.9, 0.3; A(4) 0.3). So the (T) pulls -1.7 (F_+(3)) and -2.1 (A(3)) come from the reference's direct-sample
  tail at 3 sigma sitting 1.5 to 2 of its errors off its own skewness; the boxes' tail follows their quadratic
  coefficient to a tenth of a per cent at nu = 3 and to 1 per cent (0.9 box s.e.) at nu = 4.
- R4 HOLDS: pooled 0.99856 of the lattice sum; moment-based s.e. 4.99e-4 (2.88 s.e. from 1), batch means 4.97e-4
  (80 batches, 2.90) and 4.45e-4 (100 batches, 3.23; 11 per cent below, inside the 15 per cent bar); each sample
  alone 0.99865 +- 0.00071 (1.91) and 0.99847 +- 0.00071 (2.16). A1 passes as written, at 2.9 s.e.; the verifier's
  3.2 is the scatter of one batch-means estimate, not correlated paths.
- R5 HOLDS: from the saved arrays, factor of the maxima 3.1159, median ratio 2.6312, sign agreement 1.000 and 0.9965,
  L recomputed exactly; order from the median 4.34; median ratio 2.45 (|n| <= 4), 2.40, 2.56, 2.70 (12 < |n| <= 16).
  Ledger row 182 checked (arithmetic and selection, not the extraction).
- R6 HOLDS: k000 rms(alpha - 1) 2.81e-6, shift 4.99e-5 sigma_lin; k001 2.48e-6, 4.33e-5. Ledger row 180 checked.
  Row 181 read from `g3c.json`: largest |factor - 4| 8.36e-4 (H, 8 judged dumps; 1/2 over 1/4 at 5 dumps, 1.3e-4),
  6.77e-4 (M, 8 dumps; 1/2 over 1/4 at 6); the model test fails at no dump of the range; A6's four dumps are met.

## 2. Criteria one by one

The criteria: brief G3 ("pre-registered scan complete; robustness checks; comparison with the literature; null
results and failed runs on record"), charter sheet 9.8 ("tail statistics, compared with E-pre-3"), decision 0038
item 2 (scope), SCOPE 4d.9 A13 ("G3 met"), decision 0065 item 4, and the collected checklist C1-C19.

| # | Criterion | Evidence I opened | Verdict |
|---|---|---|---|
| A13.1 | Statistic of 4d.1 on 128 mirrored pairs with errors | `pairs.json` (n_pairs 128, no pair dropped, 256 boxes); the verifier's inventory of 288 boxes; R1a | PASS |
| A13.2 | (V) and (T) of A2 stated with errors | `pairs.json` V and T; EVIDENCE rows; note Sec. "Width and tail shape"; (V) +0.00303 +- 0.00060, FAILED as written and stated so; (T) every item within 3 combined s.e. (fig_g3_tails, fig_t_pulls) | PASS WITH RESERVATION (what (T) tests: section 3) |
| A13.3 | A4 stated with errors | `a4.json`, fig_a4_state; entry 22 predictions before run 164232 (commits 85209bfcb before 78313b1b5) | PASS |
| A13.4 | Reference variance gate A1 | R4: 2.88 moment-based s.e. pooled, 1.9 and 2.2 per sample | PASS WITH RESERVATION (marginal; the reference sits 0.14 per cent below its own linear lattice sum, cause open, OPEN step 3) |
| A13.5 | Zeta reader Z0-Z2 | `zeta/JOURNAL.md` 6-9: Z0 3.0e-5 (bar 1e-3); Z1 FAILED as run along Pi (0.142), cause ruled by decision 0042 item 1, passes with the ruled expected values (E-20261126-030949-30c5d47); Z2(i) passes, Z2(iii) FAILED as written as A14(b) foresaw, (iii') passes | PASS as amended, failures on record |
| A13.6 | 4d.4 + A6 (G3-C) and 4d.5 + A7 (G3-R) | `g3c.json`, fig_g3c; `g3r.json`, `g3r_modes.npz`, fig_g3r; R5, row 181 | PASS |
| A13.7 | 4d.7 level 2 reported | `level2.json`, fig_g3_level2: skewness +1.81e-4 +- 1.7e-6, F_pm(3) at most 1.1 per cent per pair | PASS |
| A13.8 | A8 slicing limitation stated with its record | SCOPE A8, entry 23, note Sec. "What the comparison does not yet cover"; R6 | PASS (limitation carried) |
| A13.9 | Fresh verifier recomputes the statistic from the dumps | `stage/G3/VERIFIER.md` = `verifier/VERIFIER.md`; runs 230955, 232801, 234450, 234650, 233212 | PASS WITH RESERVATION (no own one-patch integrator, V4; importance-sampled values taken from the track's JSON) |
| C1 | Pre-registered scan complete | as A13.1; SCOPE 4d.9 committed 905feb7c0 (2026-11-25 07:20 PST) before the pilot's registration (5a6b68a93, 16:24) | PASS |
| C2 | Robustness checks | G3-C, G3-R, level 2, R39, A8; my R1/R7 (mesh, tail shape) | PASS WITH RESERVATION (one seed for every mesh statement; slicing untested by design; one box, band, window) |
| C3 | Comparison with the literature | the comparison is against the track's own one-patch reference (E-pre-3), the formalism of arXiv:2512.14649, whose one-patch figures the note reproduces in the Ito reading (note Sec. "The one-patch reproduction"); no published tail statistic of this scenario and band exists in the package | PASS WITH RESERVATION (reference not regenerated independently; its internal consistency shown by R2, R3) |
| C4 | Null results and failed runs on record | EVIDENCE last paragraph; g3 entries 4, 7, 11, 13, 14, 16-18, 21, 23; zeta 6-9; STAGE_REPORT null-result list (80 runs); my own R3 bug | PASS |
| C5 | Result figures and tables | the five figures of run 134431, fig_a4_state, ledger table "Tail statistics" | PASS |
| C6 | Numerical ledger | 23 rows, each with a run id; rows 180-182 checked by me (R5, R6, g3c.json) | PASS WITH RESERVATION (F5: two numbers of the G3 text have no row) |
| C7 | Tail statistics compared with E-pre-3 | as A13.2, R2, R3 | PASS WITH RESERVATION (section 3) |
| C8 | Ruling 0013 | concerned G0-G2 | NA |
| C9 | Schematic: parameter-space sketch | not drawn (CHECKLIST) | FAIL as written; not a science item |
| C10-C12 | Data figures: results, robustness, comparison | fig_g3_onepoint, fig_g3_tails, fig_g3_pairs, fig_g3_level2, fig_g3_r39, fig_a4_state, fig_g3c, fig_g3r | PASS |
| C13 | Package documents | present; STAGE_REPORT stale (F4) | PASS WITH RESERVATION |
| C14 | Data figures registered, style, looked at | verify `fig-script`, `compare`, `regenerate` PASS for note/; the G3 figures come from run 134431 and the note's run_all R22 E-20261201-235704-62008b5 (repro/note), which verify does not rerun | PASS WITH RESERVATION (as at G2) |
| C15 | Architecture and timeline schematics updated | not updated for G3 (CHECKLIST) | FAIL as written; not a science item |
| C16 | Note with the checker | checker passed at R18 (repro/note entry 31); I did not rerun it | PASS WITH RESERVATION (F1, F2: the note must not be cited for G3 before they are corrected) |
| C17 | Fresh verifier | as A13.9 | PASS WITH RESERVATION |
| C18 | Null results in manifests | my verify: `runs` PASS, 512 manifests finished, 7 waived by coord/WAIVERS.md | PASS |
| C19 | STATUS, JOURNAL, HANDOFF current | HANDOFF names q0152-q0154 (the paired mesh set) and q0147-q0151 | PASS |
| 0065 4(a) | No statement of agreement, disagreement or cause in the variance | note Sec. "Tail statistics", EVIDENCE, OPEN comply; note intro item (v), main.tex line 49, does not | FAIL in one sentence (F1) |
| 0065 4(c) | Verifier's corrections in EVIDENCE, OPEN, note | EVIDENCE row (V), the mesh row, OPEN batch-54 update, ledger row 163 naming its sum, "1.1 per cent", "lies within" qualified | PASS |

## 3. What the gate can sign (decision 0065 item 4(d))

The question put to me: whether the tail statistics of zeta in ultra-slow roll against the one-patch reference, on
one seed set, one 128^3 mesh, one box, one window, geodesic slicing, are a science result G3 can sign.

Yes, as a null result of stated precision, worded as follows (every number with its run):

> On 128 mirrored pairs of 128^3 boxes of the inflection scenario (band |n| <= 32, the code's window sigma = 1,
> geodesic slicing, release core-v0.7, read at N_f = N* + 10 and mapped to the uniform-field surface at N* + 15), the
> delta-N curvature perturbation is positively skewed (0.019713 +- 0.000007) with a quadratic coefficient a_zeta =
> 6.647e-3 the same in every pair to 1.2e-5 of itself, and its tail shape agrees with one-patch stochastic delta N of
> the same band within three combined standard errors on all eight pre-registered items (E-20261201-134431-f4001b0;
> reproduced by the fresh verifier, E-20261201-234450-f747891). The skewness of zeta is set by the end-surface map that
> both calculations share (0.0206 for a Gaussian state); the comparison constrains what the full-GR evolution adds
> to the state at N_f, |delta skewness| < 0.0026 at three standard errors, 13 per cent of the delta-N skewness
> (E-20261202-002155-26bd4c4). The lattice's own second-order field non-Gaussianity, a_R = 3.01e-4, is measured but
> not resolved by the reference (its state skewness error equals the lattice value). Between 128^3 and 160^3, at
> fixed random numbers and the same points, the tail is unchanged (one seed, E-20261202-002606-2942d7c). The variance
> is not compared (decision 0065 item 4).

The gate may not sign: any statement on the variance or its cause; "full GR confirms (or changes) the
separate-universe tail" without "up to N_f, at 13 per cent of the delta-N skewness"; anything beyond nu = 4 (4.5 and 5
are reported only) or about the compaction function or black-hole abundance; independence of slicing, band, box,
window or reading time; the level-2 statement beyond 16 pairs.

## 4. Harness verify (my rerun)

`harness/bin/nrpic-stage verify E-stoch-inf G3` on 64c93d429f33 (clean export, 2026-12-02T00:10:06Z to 00:11:29Z):
**PASS, 0 failed checks**. PASS: clean, sync, export, size, note, package (now naming VERIFIER.md), note-pdf, style,
fig-script (12), min-figs (3 schematics, 9 data figures), runs (512 manifests finished, 30 hand-written read as
decision 0012 allows), status, rerun 12 of 12, compare 24 of 24 within tolerance, regenerate 24 of 24. WARN:
runs-waived (7 runs, coord/WAIVERS.md, the superseded level-2 executable), run-notes (30 older manifests),
checksums (30181 files, all from the cache; the full byte pass of 3541.96 GB is commit 02526a69b). Results kept in
`scratch/E-stoch-inf/gate_review_G3/verify/`; the stage copies of VERIFY_RESULTS were restored to their committed
state, so this review changes no package file but this one. The harness reruns only `note/` (the G1 note's
figures); the G3 figures and ledger live in `repro/note/` and are reproduced by the note's own registered run_all,
not by verify.

## 5. Findings (corrections for the lead; none changes the verdict)

- F1 (must precede any citation of the note for G3). `repro/note/manuscript/main.tex` line 49, result (v): "while its
  variance is larger by a few parts in a thousand" states a disagreement in the variance, contrary to decision 0065
  item 4(a) and to the note's own line 354. Suggested: "(v) at the end of USR the tail shape of the delta-N curvature
  perturbation on one 128^3 mesh agrees with one-patch delta N for the same band within the errors of the
  reference; the variance criterion failed as written and the variance is not compared (Sec. tails)".
- F2. Note Sec. "Tail statistics", first paragraph: "The lattice keeps what that picture drops ... Comparing its
  tail with one-patch delta N ... therefore tests the picture where the abundance is decided." Both sides apply the
  same separate-universe map after N_f; the comparison tests the evolution to N_f through the state's shape. Add
  the decomposition of R2 (map 0.0206, state -0.00089) and the reach (0.0026, 13 per cent), and say that the eight
  items follow one quadratic coefficient (R3).
- F3. CHECKLIST C2: "Open beside it: the A8 record of k000/k001 (rms(alpha - 1)) not read" is stale (entry 23 read
  it; R6 reproduces it).
- F4. STAGE_REPORT: "Decision requested from the group" is batch-48 text (full checksum pass running, no verifier
  yet); its verify table predates VERIFIER.md ("no verifier's report yet"); its figure table lists the G1 note's
  figures. Regenerate after F1-F3; the verdict line will stay FAIL while C9 and C15 are OPEN.
- F5. Two numbers of the G3 text lack a ledger row although their runs exist: the level-2 field change "five per
  cent of its width" (`level2.json` cells, rms_diff_over_sigma 0.048-0.049, E-20261201-134431-f4001b0) and "to
  3e-6 of one" (`a4.json` box corr 0.99999706, E-20261201-164232-8de7071).
- F6. Ledger: rows 180-182 can carry my checks in the Check column (R6, g3c.json, R5); rows 162 and 163 should name
  the estimator of the reference's error (Gaussian or moment-based 5.0e-4 against batch means; R4: 100 batches give
  4.45e-4, 80 give 4.97e-4, the scatter of the estimator, not correlated paths).
- F7. The note's summary still asks "How does level 2 of the backreaction change the tails" as open; G3 answers it
  for 16 pairs (F_pm(3) at most 1.1 per cent in any pair; F_+(4) -1.2 +- 0.6 and F_-(4) +0.4 +- 1.1 per cent over the
  pairs, entry 21); reword.
- F8. P20-5 rule (b) was written with the unpaired D about +0.004 already known (verifier section 3); the record says
  so and the note now qualifies "lies within"; nothing more to do, kept here so G4 does not cite R39 as a test that
  could have failed in practice.

## 6. Reservations carried to G4, and what a paper still needs

Reservations of this gate (each must appear wherever the G3 result is used):
1. Variance excluded; (V) FAILED as written (+0.30 +- 0.06 per cent, 5.0 s.e.; 5.4 by the verifier); no statement of
   agreement, disagreement or cause.
2. What (T) tests: the state at N_f under a shared end-surface map; reach 13 per cent of the delta-N skewness (R2);
   the eight items are one number (R3); the (T) pulls of -1.7 and -2.1 are the reference's 3-sigma sample.
3. One seed set, one box and band, one window (sigma = 1 in the code against sigma = 0.01 in the reference), one
   reading time and end surface, one build; mesh independence of the tail shown on one seed (R7).
4. Geodesic slicing only; a K-driven lapse coincides with it and tests nothing (A8).
5. The reference: not regenerated by an independent integrator; its importance-sampled nu = 4 values not
   recomputed; its variance 0.14 per cent below its own linear lattice sum (A1 passes at 2.9 s.e.).
6. Level 2 as a 16-pair sensitivity only.
7. Package figures C9 and C15 owed; note findings F1, F2.

What G4 (a paper) would still need, beyond the manuscript procedure of /paper-writing and a reproducibility package a
third party can rerun:
1. Either the three variance steps of OPEN.md (mesh limit from q0152-q0154 with entry 24's predictions; the reference
   at sigma = 0.01, 0.005, 0.0025 and halved dN; an account of each side against the common lattice sum) or the
   variance left out of the paper's claims.
2. A test that resolves what the lattice adds: the lattice's a_R = 3.009e-4 is known to 3e-4 of itself, the
   reference's state skewness only to 100 per cent. A second-order one-patch prediction of the state's quadratic
   coefficient (deterministic, no sampling), or about 100 times more paths, would turn the 13 per cent null result
   into a per-cent test of gradient and shear effects up to N_f.
3. The tail-shape mesh check of R7 on more seeds (the paired mesh set already queued), including nu = 4 and A(4) at
   the same points, and the 192^3 member.
4. A second band or box (the 256^3 band |n| <= 64, where the delta-N skewness is 0.038 and a 1e6-path reference
   exists) to show how the result scales with the band; a second reading time N_f.
5. An independent one-patch integrator (V4) and an independent check of the importance sampler at nu = 4.
6. The slicing question stated as a limitation, or a field-dependent lapse condition from core (the request of A8).
7. A clear separation in the text between one-point zeta tails at nu <= 4 and primordial black-hole abundance, which
   needs the compaction function (the charter's next item) and tails far beyond nu = 4.
8. The G3 figures under the harness's regeneration (`note/` or a VERIFY list naming the repro note's run_all), and
   the schematics C9 and C15.
