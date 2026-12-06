# JOURNAL of E-stoch-inf

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T13:55Z  session lead (Opus)  commits e303538..  runs see below

Lead session of the first wave. The four helpers (spec = E-pre-1, codebase = E-pre-2,
langevin = E-pre-3, noise = E-pre-4) finished; their journals are
`spec/JOURNAL.md`, `codebase/JOURNAL.md`, `langevin/JOURNAL.md`, `noise/JOURNAL.md`.
This entry records the lead's independent check of their artefacts, the check of core's
implementation on `core/scalar-field` (836ac86), and the G0 package.

### Predictions, written before the lead's runs (13:55Z)

L-R (reruns, `analysis/lead/rerun_helper.sh`, one registered run per package). Every
deterministic script reproduces its helper's numbers: numeric JSON leaves identical or
within 1e-9 relative (same code, same seeds, same machine). The langevin quadratic
reference rerun with 1e5 instead of 1e6 realisations (other effective sample): var/var_lin
at sigma = 0.01 within 3 of its standard errors (about 0.004) of the helper's 0.9981, and
sigma = 1 within 0.01 of 1.4492. Refuted by any deterministic leaf off by more than 1e-9
or a statistical one off by more than 3 standard errors.

L-B (`analysis/lead/lead_bg.py`, own integrator and own fixing formula, not the helper's).
Quadratic: phi0 = -14.0950, m = 1.73494e-6, eps1(N*) = 1.1107e-2 and V(N*) = 2.690e-2
(Mpl = 100 units) to 4 digits; inflection: USR (eps2 > 3) from about 2.5 to 6.5 e-folds
after N*, eps1 minimum near 1e-12. One slow-roll mode leaving at N* + 1.5: with metric
perturbations P_R(N_f) within 2 percent of H^2/(8 pi^2 eps1) at exit and a super-horizon
slope of ln P below 2e-3 per e-fold (3 to 6 e-folds after exit); without them a slope
within 15 percent of -4 eps1. Refuted by a digit mismatch of the background or slopes
outside these bands.

L-N (`analysis/lead/lead_dn.py`, iterated first-passage integrals, not the helper's
recursion). V2 of 2206.11234: <N> = 9.38603 and var N = 4.52154 to 1e-4 relative.
Refuted by a larger difference.

L-I (derivation, no run). The delta-Pi erratum of SPEC 5.3 follows from P2's own
dictionary (main_V2PRD.tex 297-313): delta Pi = d/dt delta phi^NR - phidot Psi_G with
chi^NR = int (Psi_G - Psi_B) dt; at t* (chi_0 = 0) the extra term is -sqrt(2 eps1) Mpl H
Psi_B whatever Psi_G is. Refuted if the dictionary gives a different term.

L-U (core's generator, `analysis/lead/u_runs.py`, runs U1-U8 of noise/NOISE_SPEC.md
section 9 with core's processor executable `wt/core-scalar/.work/exe/athena_cpu_836ac86`,
read only). Every deterministic test of the validator passes: A0 format, A1 exact
reconstruction from the keys (to 1e-11 of the rms; the dumps are double precision), A5,
A6, A8, A10, A11 (1, 8, 64 MeshBlocks bit-identical), A12 (restart at cycle 150
bit-identical), A13 (N = 32 against N = 64), A15 (seeds); the statistical tests pass at
the family-wise level 1e-3/D. Refuted by any deterministic failure; a single statistical
failure with all deterministic tests passing is read by the rule of NOISE_SPEC 10 (repeat
on U8). A smoke run of 4 cycles first measures the time per run.

13:58Z, smoke L-U0 (run E-20261115-135218-bdf4710; nrpic-run names runs with the short
owner id "E"): 4 cycles of the 64^3 base case took 78 s of processor time, 1.35e4
zone-cycles per second (the processor build of core's executable runs serially; Z4c
dominates). The 64^3 x 300-cycle base case would cost about 95 min per run, nine runs.
Change before the runs: a scaled base case `inputs/u_base32.athinput` (N = 32, nmax2 = 100,
hubble 1.1, 120 cycles, dumps every 40, restart at 60; U3 = 64 MeshBlocks of 8^3; U5a/U5b
N = 16 and 32 with nmax2 = 36). The predictions of L-U stand unchanged for this case;
statistical tests at shells with fewer than 100 effective modes report "n/a" by the
validator's rule. The 64^3 x 300 base case stays pending (card or a longer processor run).

### Outcomes so far (14:05Z)

- L-R spec (run E-20261115-135531-0c4e629): holds. All 1182 numeric leaves of
  summary/quadratic/inflection/norm_test identical bit for bit; ic_check identical.
- L-R noise (run E-20261115-135532-5ec2b09, exit 1): holds for every deterministic result
  (T-N0 bit-identity on 153684 + 2000 keys, self-test 49 leaves, T-N8 112 leaves identical;
  T-N1 counts; T-N5 reader bitwise across 1/8/64 MeshBlocks, 5.4e-8, axes 7e-2). The exit 1
  is one leaf: the maximum deviation of the library logarithm, 6.2e-13 against 1.16e-12
  (median 1.1e-15 in both), an environment property of numpy.log, not of the code path.
  Prediction refuted as worded for that one leaf; no consequence.
- L-R codebase (run E-20261115-140116-87c1cc5, exit 1): holds; d1, d3, d4, cost identical;
  in d2 only the six wall-clock "seconds" leaves differ (timings).
- L-B (run E-20261115-135532-3f958a1): holds. phi0 -14.094995, m 1.734945e-6, eps1(N*)
  1.110706e-2, V(N*) 2.69006e-2; inflection USR 2.5237 to 6.5498, eps1 min 9.72e-13 at 8.33.
  SR mode leaving at N* + 1.5: full P_R(N_f) = 1.0108, slope -5.8e-4/e-fold; without metric
  perturbations slope -0.0519 against -4 eps1 = -0.0513 (1.2 percent).
- L-N (same run): holds. <N> = 9.385995 +- 3e-6, var N = 4.5215404 +- 3e-9 (helper: 9.38603,
  4.521540).
- L-I (derivation): holds; written into SPEC 5.3. The printed eq. (17) has a Psi_G term
  (zero in the geodesic gauge, P2:490) where the Psi_B term belongs; it drops the chi-dot
  term of its own dictionary.
- L-U (run E-20261115-135523-a32c3a6): all nine AthenaK runs completed (U1-U3, U5a/b, U6-U8
  in 290-315 s each, U5a 37 s, U4 restart 137 s). Validations: Markov Heaviside passes
  everything; Markov tanh passes A0, A2-A8, A10 and FAILS A1 (exact reconstruction:
  1.07e-10 of the rms against 1e-11, worst stoch_c2 at cycle 120); the frozen validation
  did not run: the validator read U5a (N = 16) with U1's nmax2 = 100 and stopped ("cut
  reaches the Nyquist plane"). The second is a defect of the validator (it would have hit
  the specification's own base case, nmax2 = 256 at N = 32, the same way); fixed by the
  lead: `--res-lo-input`, `--res-hi-input`.

### Predictions before the follow-up runs (14:06Z)

L-U2 (`analysis/lead/lu_diag.py` on U6 and U1). The A1 excess of U6 is the conditioning
of sqrt(W(t) - W(t - dt)) for modes long past crossing (W near 1; both code and reference
form the difference naively, with libm and numpy exponentials that may differ by an ulp).
Expected: on modes with dW > 1e-6 the coefficient difference is below 1e-13 of the base
amplitude; on every mode it stays below the conditioning line 3 x 2u/(2 sqrt(dW)), u =
1.1e-16; in U1 (frozen, dW enters linearly) the A1 value is below 1e-11. Refuted by a large
difference on a mode with dW > 1e-6 (that would point to keys, times or the stage
bookkeeping) or by points above the line.

L-U3 (`analysis/lead/lu_validate.sh` on the outputs of E-20261115-135523-a32c3a6, each run
with its own input): frozen validation passes A0-A10 and A11 (1, 8, 64 MeshBlocks
bit-identical), A12 (restart at cycle 60 bit-identical), A13 (N = 16 against 32 within
eps_m), A15 (seeds); Markov Heaviside passes; Markov tanh fails A1 only, as before (the
contract is not loosened after seeing data). Refuted by any other failure.

### Outcomes of the follow-up runs (14:08Z)

- L-U3 (validations E-20261115-140502-2957846): holds. Frozen tanh: every test passes,
  A1 4.1e-14, A11 bit-identical for 1 vs 8 and 1 vs 64 MeshBlocks, A12 restart at cycle 60
  bit-identical, A13 2.4e-15 (N = 16 vs 32), A15 seeds independent. Markov Heaviside: all
  pass. Markov tanh: A1 only fails (1.07e-10 vs 1e-11), as predicted; the contract stays at
  1e-11. A1 passing in the frozen scheme confirms core's dump convention (the dump at
  cycle m holds the increment of the step ending at m: noise request C5 answered by data).
  The diagnostic part of this run failed on a syntax error in lu_diag.py (keyword names);
  rerun as E-20261115-140553-0b75e1e.
- L-U2 (diagnostic E-20261115-140553-0b75e1e, `fig_lu_diag.png` looked at): main part
  holds: in U6 the modes with dW > 1e-6 agree to 4e-14 of their base amplitude, the
  differences grow like 1/sqrt(dW) for modes past crossing (sqrt of a difference of numbers
  near 1; one ulp of W between libm and numpy exp). U1 sits at the 1e-15 floor. Refuted as
  worded: "every mode below the line 3 x 2u/(2 sqrt dW)": at dW ~ 0.1 points reach 1.5 times
  the line, which is the FFT rounding floor (~1e-15) that the line omits. Cause of the A1
  excess named after this run: conditioning, not keys, times or stage bookkeeping.
- The A2 shell means of core's output at shells 1-7 equal those of the noise helper's
  synthetic self-test (1.58, 0.98, 1.08, 1.19, 0.91, ...): same amplitudes because they are
  keyed by wave vector whatever N is.

### Did / found / changed my mind about / open

Did: reran the four helper packages from their commits (runs E-20261115-135531-0c4e629,
-135532-5ec2b09, -140116-87c1cc5, -140502-f70b223), checked their central claims by
independent code (L-B, L-N) and by derivation (L-I), read core's noise and kick code
against SPEC, ran core's generator through the noise validator (L-U), fixed two small
defects (validator inputs for U5; manifest status values that broke `nrpic-run budget`),
aligned SPEC 5.3, 5.4, 2.5, 10 and added A8, wrote the G0 package (spec/scope/SCOPE.md v1 with
the owner's decisions and the recommendation; stage/G0/CHECKLIST.md, EVIDENCE.md, OPEN.md),
stage/G1/STATUS.md, RISKS.md, nine outbox messages, acknowledged C-sidm's stream-2 note.
Helpers' journals: spec/JOURNAL.md, codebase/JOURNAL.md, langevin/JOURNAL.md,
noise/JOURNAL.md.

Found: everything the helpers claimed and the lead re-ran holds; the defects were in
wording (SPEC 5.3), cross-package consistency (SPEC 5.4 keys), and the validator's U5
handling. Core's generator is right to rounding; one test-only scheme needs a
cancellation-free window increment.

Changed my mind about: the processor build as the place for the noise unit test (it runs
Z4c serially; the specified 64^3 x 300 case is 95 min per run), and about the G0 needing
an FFT request (superseded by the wave-vector keys and the separable synthesis).

Open: G0 products (REVTeX note v0, schematics, verifier report); group decision; G1 waits
for core's initial slice, diagnostics, card build; the R^NR analysis code is Track E's next
item; U9 and the 64^3 base case on a card. Tool guard: `stage/G0/REPORT.md` could not be
written (subagent report-file guard); the scoping content is in spec/scope/SCOPE.md.

L-R langevin (run E-20261115-140502-f70b223, 14:10Z): holds. V2 identical (94 leaves);
quadratic reference at 1e5 realisations within 3 standard errors of the helper's 1e6 run at
every variant (sigma = 0.01: 0.9966 +- 0.0043 against 0.9981; sigma = 1: 1.4433 +- 0.0067
against 1.4492, inside the predicted 0.01).
Side effect found and repaired: the langevin scripts also write into `langevin/results/`
and `langevin/fig/`, so the 1e5 rerun overwrote the committed 1e6 reference files in the
worktree; restored from git before committing (HANDOFF trap).

## 2026-11-19T14:58Z  session lead wave 2b (Opus)  commits 8f056963..  runs see below

Review of the helpers of waves 2 and 2b (analysis, note, verifier, ladder) from their
artefacts, then the stage packages G0 and G1. Predictions written before each check ran:

- LR1 (rerun of the ladder's final analysis, `analyse_all.py`, `verdicts.py`,
  `make_figures.py` at the current commit on the raw outputs of runs
  E-20261115-172636-ce98836, -173719-e810503, -172618-f948386, -172629-312a82c,
  -172625-416fec0): every numeric leaf of `summary.json` and of the per-run JSON equal to
  the committed `ladder/results/final/` within 1e-9 relative (deterministic scripts, same
  inputs). Refuted by any larger difference outside paths and wall times.
- LR2 (rerun of `floor_analysis.py` on the rerun's `res/` and of `a6_analysis.py` on run
  E-20261119-142317-c851f27): `floor.json` and `a6.json` equal to the committed ones within
  1e-9 relative. Refuted likewise.
- LR3 (independent A2/A3 on L32p, my own code: own dump reader, complex FFT, amplitudes from
  core's twin `python/nrpic/scalar_field.mode_alpha` instead of the track's
  `noise/ref/philox_ref.py`, own background and Mukhanov-Sasaki integration with LSODA in
  place of DOP853): at the last dump max D_n over |n| <= 4 is 8.8e-5 within 10 percent and
  over all 1054 modes 4.1e-3 within 10 percent; A3: every mode with N_f - N_k >= 6 has
  |Q_n(N_f)/Q_n(first dump after N_k + 4) - 1| < 1e-4 and a drift of ln|R^NR_n|^2 equal to
  that of the reference within 1e-5 per e-fold. Refuted if the D_n differ from the
  ladder's by more than 20 percent or if any threshold (0.02, 0.01, 2.5e-3) fails.
- LR4 (constraint records read directly from `sr.sf.con.hst`): <|H|/[H]> at the last row
  3.12e-12, 1.83e-13, 1.12e-14 for L32p, L64p, L128p (factors near 16); box means of phi,
  Pi, K within 1e-10 relative of my own Friedmann integration at every row (A1).
  Refuted by other record values or an A1 deviation above 1e-10.
- LR5 (odd and even parts of H from the dumps of L32p/L32m and L32ph/L32mh, own code):
  odd-part halving factor 2.00 +- 0.01 and even part (box mean removed) 4.00 +- 0.05 at
  every dump from t = 0.5 to 4.0; odd/even above 100 at t = 2.5; order of the odd part
  between L32 and L64 (log-linear interpolation in time) between 5.3 and 5.9 at
  t = 2.0-3.5. Refuted by factors outside these bands.
- LA1 (rerun of the analysis package's synthetic tests T1-T5): 15 of 15 pass, numbers equal
  to run E-20261115-171445-36152c4 within 1e-12 relative.
- LV1 (rerun of the verifier's V1, V4, V8 scripts): JSON equal within 1e-9 relative
  (V4 uses fixed seeds).
- Development run of `stage/G1/scripts/lead_check.py` (into `scratch/E-stoch-inf/tmp/devcheck`,
  not a result, disclosed): it ran through; it counted only 40 modes for A3 because the
  crossing e-folds were computed for k = |n|^2 instead of |n| (my bug, fixed before the
  registered run). Seen there before registering: A2, the record values, A1 and the parts of
  H (the predictions above are unchanged).
- LR3-LR5 outcome (run E-20261119-150238-b81e33f, `fig_lead_check.png` looked at): all
  CONFIRMED. A2 on L32p at N_f = 8.10: max D_n 8.76e-5 for |n| <= 4 (ladder 8.8e-5), 4.08e-3
  over all 1054 modes (ladder 4.08e-3, top shell |n|^2 = 64). A3: 1051 modes; largest
  |Q_n(N_f)/Q_n(N_k + 4) - 1| 2.7e-6 (ladder 4.6e-6 with interpolation to N_k + 4; mine takes
  the first dump after it), drift of ln|R^NR|^2 at most 1.38e-4 per e-fold, NR minus linear
  1.4e-6. A1 from the records: phi 6.4e-13, 6.8e-13, 1.2e-12; Pi 4.5e-12, 3.4e-12, 4.4e-12;
  K 3.5e-12, 4.9e-13, 1.2e-12 (L32p, L64p, L128p); record <|H|/[H]> at t = 8.5: 3.124e-12,
  1.832e-13, 1.115e-14, factors 17.05 and 16.43. Parts of H at N = 32: odd halving factor
  2.000 and even 3.997-4.000 at every dump from t = 0.54 to 3.53; odd/even 745 at t = 2.50;
  order of the odd part 32 -> 64 5.64, 5.60, 5.54, 5.54, 5.55 at t = 1.5-3.5 and 3.79, 4.20
  at t = 0.5, 1.0 (the early orders the ladder attributes to the time error and the floor).
- LN1 (prediction before the run, small defect fixed by the lead): `noise/ref/noise_ref.py`
  now forms the tanh window increment as sinh(s H dt)/(2 cosh x1 cosh x0) (request of the
  analysis package). With it the unchanged validator `validate_noise.py` gives for U6
  (Markov tanh) A1 = 4.0e-15 on the card output of run E-20261115-170645-3b21217 and
  3.3e-15 on the scaled processor output of E-20261115-172423-5234cce, each within a factor
  1.5, and every other test passes as before (the values `val_cf.py` gave with the same
  formula in memory). Refuted if A1 stays above 1e-11 or any other test changes its verdict.
- LN1 outcome (run E-20261119-150541-3210cd6, `val_card_u6/fig_val_card_markov_tanh.png`
  looked at): CONFIRMED. The unchanged validator with the fixed reference gives A1 = 4.57e-15
  (card U6) and 4.02e-15 (scaled processor U6), all tests pass on both; the frozen card
  validation (U1-U3, U5, U8) passes as before, its A1 now 5.3e-15 instead of 9.8e-14 because
  core's power model takes the same increment.
- LR1 STOPPED (run E-20261119-145853-ef835c2, closed as failed, exit -15): the full rerun read
  the cold 128^3 and 256^3 dumps through the ladder's memory map at 3.6 MB/s (the disk gives
  124 MB/s sequentially; load average about 100); the original analysis ran right after the
  card jobs with the dumps in the page cache. Two of about 45 steps in 8 minutes; about 150 GB
  to read. Replaced by LR1', written before it runs:
- LR1' (partial rerun at the current commit): the original intermediate outputs
  (`res/` of run E-20261115-194633-9e04ed8, checksums verified today with `nrpic-run verify`:
  101 files PASS) are copied except those of the 32^3 and 64^3 rungs (L32p, L32m, L32ph,
  L32mh, NC32p, NC32m, L64p, L64m, NC64p, NC64m and their pairs), which are recomputed from
  the raw dumps; then `verdicts.py`, `make_figures.py`, `floor_analysis.py` and
  `a6_analysis.py` (on the six A6 runs of E-20261119-142317-c851f27) run as the package
  runs them. Prediction: the recomputed per-run and pair JSON equal the originals, and
  `summary.json`, `floor.json`, `a6.json` equal `ladder/results/{final,floor,a6}/` within 1e-9
  relative (paths and times excepted). Refuted by any larger difference.
- LR1' outcome (run E-20261119-150842-ca70d37): CONFIRMED. The 17 recomputed JSON files of the
  32^3 and 64^3 rungs (2295 numeric leaves) are bit-identical to those of run
  E-20261115-194633-9e04ed8; `summary.json`, `floor.json`, `a6.json` bit-identical to
  `ladder/results/`; the eight figures pixel-identical (rms 0) to `ladder/fig/`.
- LA1, LV1 outcome (run E-20261119-150346-a513bc8): CONFIRMED, every leaf identical (T1-T5:
  48; V1 91, V2 288, V3 2, V4 37, V5 3, V8 9).
- A12 from the registered checksums: U4 dumps and mode files equal U2's on processors and on
  the card (sha256sums.txt of E-20261115-170727-d15df12, -170645-3b21217, -180526-6b68c33).

### Did / found / evidence / changed my mind about / open

Did: merged main (decision 0016); closed the verifier's stranded run E-20261115-174600-81652ff;
reviewed the helpers of waves 2 and 2b from their artefacts (`stage/REVIEW-wave2.md`): reruns of
the ladder's analyses, of the analysis package's tests and of the verifier's computations, my
own code on the SR ladder, the noise reference fixed and revalidated, every figure relied on
looked at; corrected SPEC (P-e, the P2 equation name, dead pointer, cost), SCOPE (cost, A2
wording, locator key FKTT, section 4b with the proposed A4'/A5', note on section 6), RISKS
(R15-R17); G0 checklist re-collected and every item PASS or NA (REVIEW.md, VERIFY, OPEN,
EVIDENCE 5); G1 package written (CHECKLIST, STATUS with each criterion met or not, EVIDENCE,
OPEN, REVIEW, the lead's check script, figure and results); seven outbox messages; seven
inbox messages acknowledged.

Found: every number of the ladder that I reran or recomputed holds (sections 1-2 of the
review); G1's spectrum and freezing criteria are met at 256^3 in P1's set-up; the
constraints converge but the owner's A4 fails in its strict form in P1's set-up, and A4's
"M/[M] second order" was never consistent with P1:540-541. The Markov-tanh A1 failure of wave 1
was the reference's, now fixed. The P2 equation we called "eq. (17)" is the 23rd numbered
environment (kb found it).

Evidence: runs E-20261119-150238-b81e33f, -150842-ca70d37, -150346-a513bc8, -150541-3210cd6;
stopped -145853-ef835c2; figures looked at: `stage/G1/fig/fig_lead_check.png`, the ladder's
eight, the note's seven, `analysis/fig/fig_t2_extraction.png`, `fig_plane_constraint_ratios.png`,
the U6 validator figure.

Changed my mind about: the cost margin (now measured, 0.503 card-hours per SR realisation, and
the Courant factor justified by A6, so the verifier's theta = 0.025 case is moot); A4 as written
(it was ill-posed for M and too strict for P1's own resolution).

Open: the orchestrator's ruling on A4'/A5'; a G1 verifier; the G1 schematics and note
sections; core's release of the scalar-2 set-up; the USR package of wave 3a (`usr/`, not
reviewed here, run E-20261119-145835-67cde45 in flight); A6 at 64^3 on a card, L5, L9, a
second seed. Card-hours used this session: none (1.43 of 10 in all).

Addendum (same session, 15:50Z). `nrpic-stage verify E-stoch-inf G0 --no-checksums` failed
`compare` only on `note/tables/claims.{md,json}` (42 -> 43 agreeing numbers): the claims check
reads SCOPE.md and SPEC.md, which this session edited. Prediction LN2 before the rerun: a
registered rerun of `note/scripts/ledger.py` gives `ledger.tex` and `parameters.tex` identical
to the committed ones, and `claims.*` that differ only in line locators and in the rows whose
wording changed (cost and overhead in SCOPE 8/9, SPEC 11.2). Refuted by any other change.
The full verify with checksums was stopped twice (by PID) because the disk was shared with
two other leads' verifies (20 GB read in 11 minutes); G0 and G1 are verified without
checksums; the final ladder analysis was checksum-verified separately (nrpic-run verify
E-20261115-194633-9e04ed8, 101 files PASS). A first G1 verify ran by mistake from the main
checkout (the `cd` applied to a background subshell only); it wrote an export under
`scratch/orch/tmp/stage-verify/`, left in place.
- LN2 outcome (run E-20261119-154548-7885cdb): CONFIRMED. `ledger.tex` and `parameters.tex`
  byte-identical; `claims.md` identical once the file:line locators are removed (the "42 -> 43"
  of the compare was the line number of SCOPE.md's derived-parameter row, shifted by one line by
  the locator-key edit). The new `claims.*` are committed into `note/tables/`.
- Stage checks: `nrpic-stage verify E-stoch-inf G0 --no-checksums` PASS on 1d25517c (16 checks,
  ledger rerun included); G1 verify PASS on d480131e and rerun after the last commits; reports
  written with the decision paragraphs (G0: complete for review; G1: not met, not complete).

## 2026-11-21T06:35Z  session lead wave 3, batch 2a (Opus)  commits 08ef0ccd..  runs see below

Lead review of the wave-3 packages that finished in batch 1 (`g1verify`, `ladder`); stage
packages G0 and G1; outbox; owner files. State found: main merged (release core-v0.4 on main,
CLAUDE.md names `.work/build_{gpu,cpu}_v04`); no pause flag; no card job of this owner queued
or running. The packages `note`, `a4res`, `usr`, `window` of round 1 were cut at 14:35 PST on
2026-11-20 and are not finished: uncommitted files of `note/scripts/` (six modified, five new),
`a4res/scripts/` (three new), `usr/JOURNAL.md` and `usr/scripts/` (two new) are left alone
(HANDOFF lists them). Two card jobs of those packages ran to completion while their sessions
were gone (Slurm 4740 window scan, E-20261120-222424-0eb754b, 23 min; 4742 usr group 1,
E-20261120-222621-ba66218, 9.4 min); their manifests still say "submitted" and no analysis
exists; left to their packages.

Plan of the lead check (artefacts, not conclusions): (1) rerun the final analysis steps of
both packages unchanged from their registered inputs (`stage/review3/scripts/rerun_all.sh`)
and compare every JSON leaf with the registered output and with the committed copy
(`compare_json.py`); (2) own code on the raw dumps for the new ladder results
(`stage/review3/scripts/lead3_check.py`, built on the lead's wave-2b `stage/G1/scripts/lead_check.py`;
parameters read from the code's logged command line, amplitudes from core's twin
`mode_alpha`, LSODA references); (3) read every figure of both packages.

Predictions, written before either run (refuted where stated):
- LR (reruns): every numeric leaf of the twelve reruns (g1verify v123, v45, v45 addendum, v6,
  v7, v7 on the G1 executable; ladder final2, a6_64, l5 card, l5 scaling, seed-2 judge and
  comparison) equals the registered output bit for bit, apart from path-like strings; every
  committed copy equals its registered output. Refuted by a numeric leaf that differs by more
  than 1e-12 relative (a difference at 1e-15 would be thread-order rounding, recorded, not
  refuting) or by a committed copy that differs from its run's output.
- LW1 (seed 2 of P256, own code): seed read from the log 20261120, nmax2 4096; A2 maximum over
  |n| <= 32 at N_f 2.12e-4 within 10 percent (set by a mode with small |alpha|), over all modes
  4.49e-3 within 10 percent; A3 max |Q(N_f)/Q(N_k+4) - 1| below 1e-5, |drift| below 1.5e-4 per
  e-fold; A1 phi, Pi, K below 4e-12, 1.3e-11, 4e-12; e-folds minus ln a below 1e-8. Refuted if
  A2 differs by more than 10 percent from 2.12e-4 or any verdict changes.
- LW2 (P256 constraint split): odd/even of H at time-matched dumps at most 25.1 within 2
  percent, at t = 4.0; the index-paired last dump has times 0.0038 apart and odd/even 385
  within 5 percent. Refuted if the matched maximum exceeds 50 or the index-paired value is
  below 100 (then the verifier's explanation of the 385 would be wrong).
- LW3 (records): whole-record maxima <|H|/[H]>, <|M|/[M]>: P256 5.10e-11, 3.99e-4; P256s2
  5.11e-11, 4.00e-4, within 1 percent; P256 to t = 4.6: H 5.10e-11 at t = 4.547.
- LW4 (A6 at 64^3): Richardson orders of the perturbations of phi, chi, K in 3.8-4.2 at the
  dumps t >= 0.98, of <chi> 4.03 within 0.1; odd part of H at Courant 0.25 over that at 0.0625:
  0.97 and 1.62 within 5 percent at t = 0.49, 0.98, within 1.5e-3 of 1 at the dumps with
  e-folds >= 2.4. Refuted if an order leaves 3.5-4.5.
- LW5 (L5, card): even part of H at s = 100 over s = 50: 4.0000 within 1e-4 at every dump
  after t = 0; first-order M after one step 5.94e-7 (stencil) and 6.08e-7 (continuum) of
  <[M]> within 5 percent, continuum minus stencil 1.309e-7 within 5 percent (reference 1.293e-7).
  Refuted if the stencil's first-order M is below 1e-8 or the difference is not 1.29e-7 within
  30 percent.
- LW6 (L5 step test, 32^3): first-order M at Courant 0.25 over 0.125, common dumps with
  t <= 0.25: 15.5-19.5. Refuted if at most 4 (a ratio near 2 would be a first-order
  stage-timing defect of the hook).
- LR1 (risk R1 on processors, added 06:39Z before its run; the release core-v0.4 contains
  core/scalar-2 since 2026-11-21): L32p and L32m of `ladder/inputs/proc32.list` rerun with the
  release processor executable `.work/build_cpu_v04/src/athena` (`stage/review3/scripts/r1_run.sh`)
  give dumps equal word for word in all variables, times and cycles to those of
  E-20261115-172636-ce98836 (core/scalar-2 a58e95b) at every common dump, and identical records;
  the release may write one more final dump (its correction "final outputs no longer advance
  last_time"). Refuted by any differing word: then the SR results of G1 depend on the
  executable, and the size of the difference decides whether the 256^3 rung must be rerun.

Outcomes (06:47Z). Runs E-20261121-063551-7957a3d (LR, 4 cores, 11 min) and
E-20261121-063816-64ac0dc (LW1-LW6, 2 cores, 8 min; its first attempt
E-20261121-063758-d643396 FAILED on a recursion in my parameter reader, fixed in 64ac0dc5);
figures `stage/review3/fig/fig_rerun.png`, `fig_lead3.png` looked at; results copied to
`stage/review3/results/`.
- LR CONFIRMED: all 38136 numeric leaves of the twelve reruns equal the registered outputs bit
  for bit, and every committed copy equals its run's output; one string leaf differs (the npz
  path in `P256s2_judge.json`, a path written by the rerun).
- LW1 CONFIRMED: seed 20261120 and nmax2 4096 read from the code's command line; A2 2.121e-4
  over |n| <= 32 (ladder 2.12e-4), 4.494e-3 over all modes; A3 3.80e-6 (ladder 4.4e-6: the
  choice of the dump taken as N_k + 4, as between the ladder and the verifier on seed 1), drift
  1.380e-4 per e-fold, 2.1e-6 from the reference; A1 2.16e-12, 6.31e-12, 2.15e-12; e-folds
  1.28e-9 off.
- LW2 CONFIRMED: odd/even of H at the time-matched dumps of P256/P256m at most 25.15 (t = 4.0);
  the index-paired last dump has t = 4.50377 against 4.50000 and odd/even 384.8. The verifier's
  explanation of the "385" holds; the even part at that pair is 1.6e-13, a quarter of the
  plateau, i.e. the mismatch distorts the even part.
- LW3 CONFIRMED: maxima P256 5.105e-11 / 3.994e-4 (H at t = 4.547), P256s2 5.112e-11 /
  3.999e-4; P256 to t = 4.6: M 3.25e-4.
- LW4 CONFIRMED in the parts that test A6, REFUTED in one sub-claim: <chi> order 4.03 at every
  dump; odd part of H at Courant 0.25 over 0.0625: 0.968, 1.613 at t = 0.49, 0.98 and
  1.00006-1.00047 from N = 2.42 on; orders of the perturbations of phi 3.89-4.03, chi 3.84-4.04
  at t >= 0.98, and of K 3.92-4.02 from t = 1.47 on, but 3.52 at t = 0.98 (and 3.47 at t = 0.49),
  outside my 3.8-4.2. My norm is the maximum over the box, the ladder's the rms (3.82-4.01 for
  K); with the maximum the early K perturbation (before the entry) sits at the edge of A6's
  band. Not a failure of A6 at t >= 0.98 (3.5-4.5) [JUDGEMENT: the max norm picks single cells
  where the time error of K is not yet in its asymptotic regime].
- LW5 CONFIRMED: even factor of H 3.9999936-4.0000001; first-order M after one step 5.943e-7
  (stencil), 6.083e-7 (continuum), continuum minus stencil 1.3091e-7 (reference 1.293e-7).
- LW6 CONFIRMED: A/B of the first-order M 15.55, 15.53, 16.02, 17.25, 19.46 at t = 0.05-0.25;
  later it falls to 0.36 at t = 0.785 (the spatial part at 32^3, as the ladder recorded).
- LR1 CONFIRMED (run E-20261121-064707-77ec326, 2 cores, 436 s per rung; `stage/review3/fig/fig_r1.png`
  looked at): L32p and L32m on the release core-v0.4 processor build equal the core/scalar-2 runs
  of E-20261115-172636-ce98836 word for word: 18 dumps each, 12976128 and 5898240 64-bit words,
  0 differing, times and cycles bit-equal; `sr.sf.hst` and `sr.sf.con.hst` identical in all
  175 rows; no extra final dump. So on processors the SR results of G1 do not depend on which
  of the two executables made them; the card build is not tested (next card job).

Session close (06:58Z). Did: reviewed `g1verify` and `ladder` from their artefacts
(`stage/REVIEW-wave3.md`): all their analyses rerun bit for bit, the new ladder results
recomputed with own code, every figure looked at, every helper outcome compared with its
prediction (git ancestry checked); tested risk R1 on processors (release = branch, word for
word); copied the verifier's report into `stage/G1/`, corrected `stage/G1/STATUS.md` by the
verifier's findings D1-D8, recollected, verified and reported G1; reworded the L5 row of
`codebase/DESIGN_REVIEW.md` (ladder request 7); acknowledged six messages; posted three
(orch: a4-ruling-with-verifier, resume-cut-packages; core: scalar-checks-from-e).
Found: nothing wrong in either package's wave-3 results; the stage package's "385" was wrong
and is corrected; one sub-prediction of mine failed (K's max-norm order 3.52 at t = 0.98).
Evidence: runs E-20261121-063551-7957a3d, -063816-64ac0dc, -064707-77ec326; failed on record
-063758-d643396; figures `stage/review3/fig/fig_rerun.png`, `fig_lead3.png`, `fig_r1.png` and
the packages' 14 figures listed in `stage/G1/EVIDENCE.md` section 9.
Changed my mind about: R1 (the scouting caveat is now a card-build question only); the
verifier's "floor" reservation belongs in the A4' ruling itself, so it went to orch.
Open: A4' ruling (orch); the cut packages note, usr, window, a4res (HANDOFF lists what
remains; their files untouched); P256 on the release card build (0.5 card-hours). No card job
of this owner queued or running. Card-hours this session: 0 (processors only, at most 6 cores).

## 2026-11-21T12:58Z  session lead wave 3, batch 3 (Opus)  commits f9a0eb01..  runs see below

Lead review of the packages that finished since batch 2a: `note` (G1 products) and `usr` (USR
case on the cards, G2 material), both of batch 2b. State found: main merged (f9a0eb01; releases
core-v0.4 and core-v0.5 on main; decision 0021 item 1 adopted A4'); no pause flag; no card job
of this owner queued or running; untracked `a4res/scripts/{a4lib,make_list,twin_predict}.py`
(package `a4res`, still cut, left alone); `window` untouched since 2026-11-20 (card job 4740
finished, manifest E-20261120-222424-0eb754b still "submitted", left to its package). Inbox:
two info messages (release core-v0.5; core's answers on core-v0.4/v0.5).

Git ancestry of the helpers' predictions (checked before the runs below): usr entry 9.3 is in
ba66218 (14:26 PST), before job 4742 started (14:36:46 PST, sacct); entry 10 (the amended H bar
of U-A4) is first committed in 7f764776 (23:50 PST), after that job ran, so its pre-registration
rests on its own time stamp; entries 12.1, 13, 14.1, 14.3 are each in the commit of the run they
predict or earlier (a0cc3eb2, 1f579fe3 before job 4783 at 01:40 PST, 19571c7f, 2f068acc). note
N9-N12 are in the commits of the runs they predict (1849987a, 7fbe919a, 6112292a).

Predictions of the lead check, written before any run of this session (refuted where stated):
- LR4 (reruns from the registered outputs, unchanged scripts): (a) usr group 1
  (`analyse_cards.py --group g1` on E-20261120-222621-ba66218), `floor_split.py` on the rerun's
  summary and `quick_records.py`; (b) the U256/U256m pair analysis (`--group u256` on both runs);
  (c) `lockstep_shells.py` as in E-20261121-103157-96fee1d; (d) the note's `run_all.py`. Every
  numeric leaf of (a)-(c) equals the registered output to 1e-12 relative (threaded FFTs at 3
  workers may reorder sums: a difference below 1e-12 is recorded, not refuting) and every
  committed copy in `usr/results/runs/` equals its run's output; (d) every PNG of
  `note/figures/` equals the rerun's in pixels (bytes may differ only by metadata) and
  `note/tables/ledger_g1.{md,tex}`, `claims.md` are byte-identical. Also the single-run
  section U256 of the pair summary equals the summary of E-20261121-084815-63462b8 in every
  numeric leaf they share, to 1e-12. Refuted by any larger difference.
- LU1 (own code on the raw dumps, the verifier's reader `g1verify/scripts/nrsf.py`, numpy FFT;
  not the helper's card_lib): at N_f of U256 and U256m, R_phi = (H_b/Pi_b)(phi - <phi>) with
  H_b = -<K>/(3<alpha>), Pi_b = <Pi>, which the helper finds to carry 1.00 of R^NR (chi part
  6.1e-6, anisotropic 1.6e-6). Predicted: rms 0.89452 within 1e-4 in both runs; skewness
  +0.00237 (U256) and +0.00061 (U256m) within 1e-4; max |R| 4.568 and 4.557 within 0.01; the
  even/odd ratio of the mode coefficients, sqrt(sum|even|^2 / sum|odd|^2), 2.53e-4 over
  0 < |n|^2 <= 1024 and 2.88e-4 over 0 < |n|^2 <= 4096, each within 10 percent. Refuted if
  outside (the chi and anisotropic parts are too small to move any of these by more).
- LU2 (own code, group-1 halving at 128^3, dumps 4, 6, 8 at cN 2.06, 3.06, 4.05): raw halving
  factors of the odd and even parts of H and M (rms over cells; even parts with box means
  removed; U128p/m against U128hp/hm), and the floor-corrected even factor with
  f^2 = (4 o_h^2 - o_1^2)/3, equal to `floor_split` E-20261121-080134-a0cc3eb at those dumps
  within 1e-6 relative (same definitions, independent code): raw even M 3.9918, 3.9108, 3.8323;
  raw odd M 1.0008, 1.8007, 1.3580; corrected even M 4.0000, 3.9999, 4.0007; raw even H 3.9802,
  3.9648, 3.9625. Refuted by a difference above 1e-3 (a different definition would show as
  a percent-level difference).
- LU3 (records, own parse of `usr.sf.con.hst`): the whole-record maxima of <|M|/[M]> 2.519e-2
  (U256) and the value at N_f 2.127e-3; U256m equal to U256 in these two to 4 digits
  (entry 15: "records equal to 4 digits"); card time of jobs 4742, 4774, 4783 from sacct
  0.157, 0.617, 0.612 card-hours (one card each). Refuted by a difference in the 4th digit.

Outcomes (13:31Z). Runs E-20261121-130021-0140e4e (LR4, 3 cores, 30 min) and
E-20261121-130236-e39e143 (LU1-LU3, 2 cores, 21 s); figures `stage/review3/fig/fig_rerun4.png`,
`fig_lead4.png` looked at; results copied to `stage/review3/results/batch3/`.
- LR4 CONFIRMED in (a), (b), (d): group 1 0/4220 numeric leaves differ, floor split 0/241, quick
  records 0/294, pair 0/12289, single-run U256 section = summary of -084815-63462b8 in all 4279
  shared leaves; note: 12 PNGs byte-identical, six tables byte-identical; every committed copy
  equals its run. REFUTED in (c): 13 of 56 lockstep leaves differ, all from the 256^3 code-time
  reference (lowest shell 9.3072e-8 against 9.2992e-8, 8.6e-4 relative; L1 ratios 6.5e-7; L3
  8e-9). Cause read, not tested: my script exported OPENBLAS_NUM_THREADS=3, the registered run
  left it unset [JUDGEMENT]. No verdict changes.
- LU1 CONFIRMED: rms 0.8945204/0.8945199, skewness 0.0023740/0.0006108, max abs R 4.5678/4.5567,
  even/odd 2.533496e-4 (68532 modes) and 2.8766e-4 (548958 modes), all as the helper's to six or
  more digits, from the phi part alone.
- LU2 CONFIRMED against the file (18 numbers, relative difference 0); my written prediction
  FAILED for dump 4: I had copied the values of the dump at cN 1.55 (index 3), not 2.06.
- LU3 CONFIRMED for the maxima (2.5193e-2, 2.5195e-2) and the card time (0.157, 0.617, 0.612);
  FAILED for "equal to 4 digits" at N_f: 2.1269e-3 against 2.1283e-3 (7e-4 relative): the
  record of abs M is not even in s once the even part of M is as large as the odd part.
- Also found while the runs ran: a helper session of this batch works on `a4res` in this
  worktree (commits c4061303-aed608d2; card job 4798, run E-20261121-131000-b23055b, pending);
  the lead leaves it alone. `nrpic-stage verify G1 --no-checksums` (on 67413b28): every check
  passes except `clean` (my uncommitted review) and `runs` (my rerun then still running, and
  a4res's submitted job).

Session close (13:45Z). Did: reviewed `note` and `usr` from their artefacts
(`stage/REVIEW-wave3.md` Part B: helper predictions with git ancestry, reruns, own code, every
figure, the ledger row by row); closed the manifest of window's finished job 4740; judged all 18
G1 items PASS (`stage/G1/CHECKLIST.md`, `STATUS.md`, `OPEN.md`, `EVIDENCE.md` 10-11); applied the
note's requests (NOTATION, WRITING_GUIDE, ladder README A1 row); acknowledged two messages;
posted four (core: lockstep-record-substep; orch: usr-acceptance-after-data,
schedule-window-r1-a4res, g1-package-complete). Found: nothing wrong in the results of either
package; usr entry 10 cannot be dated before its job by git (rescues no verdict); "records equal
to 4 digits" holds for maxima only; note journal heading time out of order (cosmetic). Changed
my mind about: G1 completeness (C6 by decision 0021, C8-C15 delivered, C16's ledger part by the
B4 cross-check). Open: the G1 gate review (orch); U-A2'/U-A4' ruling; window analysis; a4res job
4798; P256 on the release card build. Card-hours this session: 0.

## 2026-11-21T20:19Z  session lead wave 3, batch 5 (Opus)  commits 3ac9fcb7..  runs see below

Aim (decision 0025 items 4-5): leave the cards loaded with G2 production runs, unattended, after
fixing the USR G2 criteria (decision 0023 item 1); review the finished packages `window` and
`a4res` from their artefacts.

Done before any run (commits 43dcc9cc, then the time correction): SCOPE section 4c (floor
f^2 = max(0, (4 o_{s/2}^2 - o_s^2)/3), clause on the maxima, U-A2', U-A4'(a)-(d), U-R, U-S,
U-W); package `g2prod` with deck, queue, sequencer, restart check and its predictions
(`g2prod/JOURNAL.md` entry 1: R0, T, P256v6, U256a, U320, U256b, U256h, U256nc).

Submitted (12:29 PST): timing E-20261121-202929-43dcc9c (Slurm 4827), P256v6
E-20261121-202935-31520bc (Slurm 4828); R0 on processors E-20261121-202941-da16544; sequencer
pid 2542133 (scratch/E-stoch-inf/g2prod_seq/). Review reruns: window E-20261121-203008-f104a3e,
a4res E-20261121-203016-7209255.

Predictions of the lead's checks (written before they ran):
- LC1 (a4res rerun): every numeric leaf of a4res.json and post.json equal (the analysis is
  deterministic on processors); refuted by any difference beyond 1e-12 relative.
- LC2 (window rerun): summary_usr.json, summary_sr.json, posthoc_usr.json equal up to BLAS
  thread-count rounding (<= 1e-9 relative) - the batch-3 rerun of usr found 8.6e-4 on lockstep
  leaves from the BLAS thread count, so a difference up to 1e-3 on fitted leaves would not
  refute a verdict; refuted if any verdict (W1-W8) changes.
- LC3 (own reader, stage/review5/scripts/lead5_check.py on the raw dumps of
  E-20261121-131000-b23055b, not a4res's code): largest odd/even of H over the dumps with t > 0:
  N64q16 0.455, N64q25 0.9997, N64q64 15.5 within 2 percent (a4res README); refuted beyond 2
  percent; a different box-mean or norm convention would show as a common factor.

Outcomes of the checks:
- R0 HELD (E-20261121-202941-da16544): restart of the production deck is byte-exact at 32^3 on
  the release processor build (details g2prod/JOURNAL.md).
- LC1: no difference in 5502 numeric leaves of a4res (rerun E-20261121-203016-7209255). This
  "prediction" was written after the rerun had finished and been compared (12:34 vs commit at
  12:35 PST); it is a post-hoc statement and is recorded as such in stage/REVIEW-wave3.md C.
- LC2 HELD, better than predicted: window rerun E-20261121-203008-f104a3e identical in all 1079
  numeric leaves and both tables (no BLAS-order difference).
- LC3 HELD (E-20261121-203540-a9b5d10, own reader): 0.4548, 0.9997, 15.45 against 0.455,
  0.9997, 15.5; figure looked at.
- Review written: stage/REVIEW-wave3.md Part C. Nothing WRONG in either package; Q6 (a4res) and
  W6, W2 per-mode clause, W3b premise, P-b (window) stay on record as failed predictions.

Session close (about 12:50 PST). Did: SCOPE 4c (G2 criteria before production), package g2prod
(deck, predictions, sequencer, restart check), submitted T and P256v6 on the release card build,
sequencer running for nine USR chains; reviewed a4res and window; G2 checklist collected; one
message acknowledged (release core-v0.6), two posted (core: a4res claims; orch: criteria, cards,
allotment, A4 information). Card-hours used this session: 0 (both jobs still queued at close).
Changed my mind about: the odd halving of U-A4' - with two amplitudes it is 2 by construction
of the floor, so SCOPE 4c judges only the even halving. Open: everything that the g2prod runs
will decide; the allotment for the last three labels; the timing before U320ap.

## 2026-11-22 17:45-19:15 PST, lead of batch 10a (analysis round after the card runs)

Read: CLAUDE.md, CHARTER to Owners, HANDOFF, g2prod JOURNAL entry 1, SCOPE 4c, decisions
0026-0028, brief 674-686 and 785-802. Sequencer: had ended by itself at 13:49 PST, all eleven
g2prod runs completed and closed (7.51 card-hours). Decision 0028 (merged into this branch by a
repro session) put three repro sessions into this worktree; I committed path-limited only.

Predictions: those of g2prod entry 1 (written 2026-11-21 before the runs); the reading of each
written as g2prod entry 2.0 before any analysis ran (17:55 PST); entry 3 (s = +-1/4 pair) before
its queueing.

Outcomes (details g2prod/JOURNAL.md entry 2): T held on time, memory band at 384^3 missed low;
P256v6 identical to the tested-branch run (G1 reservation 2 answered); seed A identical per mode
to the scouting pair; seed B U-S held; U320 predicted band of the factor (2.4-4.5) FAILED at 2.10
while U-R (bar 2.0-4.5) passes; U-A2' at s = 1/2 +14 percent (prediction "unchanged" FAILED);
U-A4'(a) FAILED at one dump of M (3.925 at cN 6.52) - prediction refuted, criterion failed as
written; control held (1.19e5). Finding: the flat odd-part error is a common factor of all
modes scaling as s^2 (the halving pair was the run in which this could have failed).

My own analysis defects: one-dump crash (E-20261123-015650-493cff5, failed) and seed B read
with seed A's realisation (E-20261123-014905-2bf3570, per-mode numbers invalid); both fixed in
analyse_g2.py and rerun.

Did: analyses and judge (6 registered processor runs, at most 6 cores); figures looked at; stage
G2 checklist judged, EVIDENCE/OPEN rewritten, verify and report; REVIEW-wave3 Part D; outbox to
orch (ruling on U-A4'(a), C2 gauge leg); queued U256qp/qm in the restarted sequencer (pid
3538144, waits for repro's two card jobs). Card-hours used this session: 0.
Changed my mind about: the odd part of a mirrored pair is not first order alone in USR at
256^3: a third-order common factor (4e-5) is visible, so per-mode resolution tests at 1e-4 need
smaller s or the s^2 part removed.

## 2026-11-24 15:27-16:15 PST, lead of batch 13 (after the reproduction)

Read: CLAUDE.md, CHARTER to Owners, HANDOFF (of batch 10a), coord/digests/reproduction-state.md,
decision 0030 item 2 (Track E ruling), repro/note README (verdicts, requests), repro/verify README
(requests), repro/figs RESULTS/HANDOFF/CARD_COSTS, repro/continue HANDOFF/journal, g2prod entry 3.

Did: pushed the reproduction's commits; closed what its packages left to the lead (commit 51b52c00):
conts.json with the fourth RSF256 continuation (K2 held; read from join_check.json of
E-20261124-225720-444aecc), SETUP_AUDIT item 4 corrected to N* + 8.10 (ln a 8.0989 at t = 8.5 in the
joined record, column 21; the audit's 8.04 was wrong), CARD_PLAN.md actual costs (reproduction 8.99
card-hours from the manifests), RESULTS.md S14 (99.5th: QUANT index 7). Review: stage/REVIEW-wave3.md
Part E. Package `floor` (new): predictions F1-F5 written and committed (bb70b5fe) before the two runs
were queued as q0037 FL128h and q0038 FL256h (priority 2, release card build, noise_mode_scale = 0.5).
The quarter pair U256qp/qm had run (2026-11-23) but was never read: analysis E-20261124-233223-51b52c0
started on 3 cores (predictions: g2prod entry 3, written 2026-11-22 before submission). Stage G2:
collect, checklist (C2 PASS by ruling 0030; C12 PASS; C3/C7 FAIL on record), OPEN.md rewritten with
the lacks and the review question, verify, report. Outbox: orch (G2 after the reproduction), core
(figstyle). Inbox: five messages acknowledged (core level-2 branch, review, executables; orch queue).

Predictions written this session: floor F1-F5 (before submission). No outcome yet.
Card-hours used this session: 0 (1.25 asked at the ceilings of q0037/q0038).
Changed my mind about: the HANDOFF of batch 10a said the quarter pair waited in the sequencer; it had
run and the sequencer had closed it on 2026-11-23 20:06 PST, unread for 20 hours.
Addendum 16:07 PST: `nrpic-stage verify` started 15:37 was stopped by its PID at 16:05 (checksum pass
at run 67 of 270, competing for the disk with the quarter-pair analysis, which had then finished its
reference pass, 21 dumps in 1881 s, and was reading the runs). `nrpic-stage report` was run on the
verify of 2026-11-23. The analysis E-20261124-233223-51b52c0 was still running at the close; its
judge `g2prod/scripts/judge_q.py` is committed (449b8b2c), not yet run.

## 2026-11-24 19:32-20:20 PST, lead of batch 15 (Opus): G2 records after the fresh verifier, note sections, stage

Predictions first, outcomes after, all on record in the package journals:
- g2prod entry 4.0 (expectation before judge_q from the verifier's numbers) -> 4.1: held. Q-a
  REFUTED (4.1275, prediction 3.98 +- 0.015), Q-b holds by its rule (-2.0725e-6; 0.03e-6 outside the
  stated band -2.5e-6 +- 0.4e-6), Q-c holds. Runs E-20261125-033357-a608cda, -033450-4c4a31c (figure
  fix: the common-mode panel was useless in the first version). 4.2: the three-amplitude reading
  recorded beside the failure, labelled after the data (ruling 0036 item 2).
- repro/note entries 19-26: predictions for R11-R16 written before each run; all held. Failed
  checks found and fixed by rerun: a halving legend and the ladder and ledger caption wrote the noise
  amplitude as s (the note's window steepness) -> lambda; an overfull equation; a caption over five
  lines; the appendix landing among the ledger floats (\clearpage); the compiled PDF at 5.56 MB above
  the 5 MB hook (one commit carried a 5.14 MB copy before I noticed; schematics now vector PDF, 5.05
  MB). The pre-commit hook refused one commit with the 5.3 MB PDF; recommitted without it.
- Stage G2: collect (20 items kept), CHECKLIST complete, EVIDENCE rows, OPEN, REVIEW-wave3 Part F;
  verify with --no-checksums (full checksum pass 1-2 h); report.
- Inbox: four infos acknowledged (core SIGTERM restart, orch core-v0.7 release and checksum, kb
  claims superseded). Outbox: two posts to orch.
Card-hours this session: 0. Floor runs q0037/q0038 still waiting in the shared queue (not read).

## 2026-11-25 03:46-04:40 PST, lead of batch 17 (Opus): after the signed G2; floor at 128; G3 scope and pilot

Gate G2 SIGNED, pass with reservations (coord/GATES.md 2026-11-24; decision 0038; tag
stage/E-stoch-inf/G2-pass-20261124); U-A4'(a) stays FAILED as written in the gate record.
- Review corrections F1-F4 (note eq. floor, STAGE_REPORT, fig_ladder, ledger estimator); note rerun
  R17 E-20261125-115608-b9c1b59 with its prediction first (repro/note/JOURNAL.md entry 27).
- Floor (R28): FL128h E-20261125-041742-71d74fb (0.031 card-h). First reading E-20261125-115056-983a32a
  with the recipe of floor entry 1 doubled the amplitude factor (the .modes record already carries
  it): the control F3 failed as designed; corrected reading E-20261125-115344-a22128b: F1, F2, F3 HOLD
  at 128 (R = 1.90, 2.00); the floor is second order in the amplitude. Not blind (entry 2 says why).
  FL256h q0038 dispatched as job 5284 (run E-20261125-115534-8414659) during the session.
- G3 scope SCOPE 4d committed (cbe20398) and pushed before the first G3 submission. Power estimate
  E-20261125-115822-29795d6: W1 holds; W2 and W3 FAILED (5.5e5 independent cells per box, not 1e3-1e5;
  0.46 seeds suffice at nu = 3): S = 256 fixed from the reach to nu = 4. 128-band one-patch delta-N
  reference E-20261125-115707-b845282 (2e5 paths): L1-L4 hold; lattice variant 0.980 of linear (R33).
- Pilot q0045 G3P (priority 5, one batch job, 14 runs at 128^3 on build_gpu_v07, <= 0.95 card-h);
  predictions g3/JOURNAL.md entry 2 (G3P-1..3).
- Provenance (0038 item 3): the superseded level-2 executable is kept by core at
  core_noise-level2_6ca93cba/athena_gpu; hash equal to the seven manifests (checked); outbox to core
  and orch.
Card-hours this session: 0 used by finished runs of this session (FL128h's 0.031 was spent on
2026-11-24 20:45); pending: FL256h (<= 1.0), G3P (<= 0.95).

## 2026-11-25 07:04-08:00 PST, lead of batch 19 (Opus): scope review checked, SCOPE 4d amended, floor closed, G3 queued

Decision 0040 item 1 (amend 4d before any G3 production run; gauge leg withdrawn).
- Scope review (g3/scope_review, batch 18) checked from its artefacts in g3/amend/ (README, JOURNAL
  entries 1-5), predictions written before each run. B1 CONFIRMED by own code (bins_lead.py,
  E-20261125-151230-a4f4059: 0.97786 as binned, 1.00002 fixed, LB1 holds); LB2 (flat control) REFUTED
  in part (0.99998, sparse low shells cancel the top-bin deficit by chance). B2 CONFIRMED (b2_lead.py,
  E-20261125-151429-83a040c, LB3 holds). B3 CONFIRMED from ladder_lib.py line 180 (zeta = -R^NR).
- ref_spec.py: top bin cut at NLAT, lattice-sigma tails, variance gate; corrected pilot
  E-20261125-151340-743c38c: RF1-RF3 hold (0.9993 +- 0.0032; other variants bit-identical).
- SCOPE 4d.9 A1-A13 written (905feb7c0), pushed before the first production entry; predictions for the
  amended criteria: g3/JOURNAL.md entry 4. Job size of the baseline noted before submission (A12).
- FL256h (q0038, 0.44 card-h) finished and read (E-20261125-151222-d5a5f2f): F1 at 256, F2, F4, F5 hold;
  R28 closed; three note sentences changed without a new number, compiled (repro/note JOURNAL entry 29).
- A4 implemented (langevin.py record_N; ref_spec state_Nf, variant filter). Smoke run failed once
  (E-20261125-152419-40200ec, figure code; fixed), rerun E-20261125-152619-d917a14: SM1, SM2 hold;
  phi at N_f skewed by 0.023 at 2e4, which I wrote up as a possible contradiction of the review (R35);
  the 4e6 direct reference E-20261125-152832-c301e92 refuted that reading: phi at N_f 0.0007 +- 0.0012,
  delta N 0.0199 +- 0.0012, gate 0.99865 +- 0.00058 (g3/amend entry 6; R35 withdrawn).
- zeta package: 32^3 mirrored pairs at s = +-1/4, +-1/2 on core-v0.7 processors (E-20261125-153148-cfad424);
  P1-P4 hold (E-20261125-155027-a9037d9): the even part of R_lin scales exactly as s^2 (a ratio 1.00004).
- Queue: q0045 removed and re-entered unchanged at priority 2 (q0050); q0051 G3C, q0052 G3R (priority 2);
  q0053 G3B00, q0054 G3B01 (priority 5, after G3P). Stage G3 collected (CHECKLIST, OPEN.md); REVIEW-wave3
  Part H. Inbox: four infos acknowledged. Outbox: request to core (field-dependent lapse, later), info to orch.
Card-hours this session: 0 used by runs of this session (FL256h's 0.44 was spent at 05:20 PST).

## 2026-11-25 07:54-09:05 PST, lead of batch 20 (Opus): zeta reader with Z0-Z2, the TO VERIFY of 4d.3, the reference proper at nu = 4 and sigma = 0.1

Processors only (cards held all session; q0050-q0054 waiting, none started, nothing read or queued from them).
Predictions before every registered run: zeta/JOURNAL.md entries 4-6, g3/amend/JOURNAL.md entries 7-8.
- zeta reader (zeta/zeta_reader.py; E-20261125-161456-8d3f43c): zeta = -1/2 ln(chi/<chi>) + Delta N_bg(phi, Pi/H)
  with RK4 in phi to phi_e = phi_bg(N* + 15). TO VERIFY of 4d.3 settled [VERIFIED]. Z0 3.0e-5 (pass); Z2(i) pass;
  Z2(iii) FAILED as written (-2.89 %, predicted: a_zeta = a_map - a_R); Z2(iii') pass (-0.25 %, pre-registered);
  Z1 FAILED as written along Pi alone (0.142), passes along phi and the box relation; the diagnostics place the
  floor in the independent integrator; the test that could have named it was stopped (E-20261125-161757-fb0eb95,
  too slow; status failed). Figure fig_zeta_tests.png looked at.
- A4 preview (32^3 against the 8-band reference E-20261125-160705-5f75bb4, 1e6 paths, gate 0.9971 +- 0.0013):
  consistent (variance 1.031 with 3.1 % box scatter; zeta skewness 0.0027 vs 0.0026 +- 0.0020).
- Reference at sigma = 0.1 on the lattice (E-20261125-160722-a6d1f26, 4e6): TS1 FAILED (gate 1.00245 +- 0.00050),
  TS2 holds as worded but A10's bound is not reached, TS3 holds. Figure looked at (cosmetic axis defect).
- Importance sampler (ref_tilt.py; E-20261125-160658-855db8c): constant shift of A9 failed its smoke test (mean
  weight 0.01); a variance-share profile replaces it (SCOPE 4d.9 A14 (a)). F(4) to 0.11 % per side; F_+(4)/Q(4) =
  1.222, F_-(4)/Q(4) = 0.798. Validation at nu = 3 failed on side + against the first direct run (-2.07 s.e., TL3);
  the independent direct repeat E-20261125-163825-ca2ebaa (seed tag _rep2) lands 0.15 s.e. from the tilted value,
  and against the pooled 8e6 direct paths both sides hold: A9 met (g3/amend entries 10-12). TL4 (mean weight)
  failed: ill-posed prediction.
- Defects fixed: sampler NaN at vanishing noise (sdn/langevin.py); ref_spec.py variance gate generalised.
- Process: a smoke process was stopped with a kill built from a ps listing filtered by pattern (numeric PIDs, own
  shell excluded); later ones by PID from a listing and by nrpic-run stop. Two submissions refused for a missing
  --preregistered (production), resubmitted.
- Failed predictions: TS1; TL1 (moot, constant shift); TL3 on side + against the first direct run; TL4; Z1 along
  Pi (as written); Z2(iii) failed as predicted. Failed or stopped runs: E-20261125-161757-fb0eb95 (stopped).
Card-hours this session: 0.

## 2026-11-25 18:17-19:35 PST, lead of E, batch 23 (processors; six queue entries)

- Merged main (decisions 0042, batch 22-23 specs). Pilot q0050 closed (E-20261126-002413-65295f3, failed: k/l members
  stopped at start-up on deck lines the deck lacks; ten baseline members fine). Measured cost 0.0351 card-h a run into
  SCOPE A12.
- Predictions first (g3 entries 5-6, zeta entry 8). Outcomes (g3 entry 9, zeta entry 9): G3P-1 (baseline), G3P-2 hold;
  G3P-3 holds except the sd clause (1.403 vs 1.4, failed as written); readers agree per cell to 4.3e-9 on b000 (P5-2);
  Z1 with variational expected values at the lockstep state passes; Z2(iii) fails as written, (iii') passes.
- Failed/stopped: three reading runs stopped (map too slow on 128^3; entries 7-8); P5-3, P5-5 not judged; R41 restated.
- Queued q0061-q0066 (baseline pairs 19-73, level-2 pairs 0-4 + kdriver record). G3C q0051 started (job 5348).
- Review stage/REVIEW-wave3.md Part J; stage G3 collected and reported (open); B's info message acknowledged.

## 2026-11-26 03:44-04:55 PST, lead of E, batch 27 (processors only; no card submission, no queue entry)

- Merged main (decisions to 0044, batch 24-27 specs). Inbox: B's GR-particle-mass note and orch's finder note (both
  acknowledged; neither touches E: no particles, no horizon finder).
- Closed G3C (q0051) and G3R (q0052) with nrpic-run finish (completed). Predictions first (g3 entries 10-12),
  outcomes entry 13. G3-C PASSES as written (E-20261126-115943-32970f2); G3-R PASSES as written
  (E-20261126-120438-9d48377); every prediction of entries 2 and 4 for them holds.
- Zeta at 128^3: table of the lead's map along the box relation (g3/zeta_table.py). TB-1 FAILED as written
  (E-20261126-115112-43da266); the diagnostic E-20261126-115925-a2c6da5 refuted both causes predicted in entry 11 and
  showed round-off of the double-precision map (R43). Rule of entry 12 written before the reading, met. Pilot zeta
  (E-20261126-120434-5dda273): P5-5 holds; P5-3 FAILED as written. The 16000-node reading E-20261126-115929-84cd060 is
  on record, its zeta not judged. R41 closed.
- Failed predictions: TB-1; both alternatives of entry 11 (and the table16000 bar); P5-3. Failed runs: none.
- Review stage/REVIEW-wave3.md part K; stage G3 OPEN.md, CHECKLIST.md updated, verified and reported (open).
- Card-hours this session: 0 submitted; 0.61 card-h of G3C/G3R ended since the last session.

## 2026-11-27 lead batch 34 (15:21-16:50 PST, processors only, at most 6 cores; no helpers)

- Found: the G3 baseline jobs G3B00-G3B05 complete; G3B06 (job 5419) and G3L00 (job 5420) cut by preemption on 2026-11-26
  (17 of 22 members and none); the queue had marked them done. Pairs 0-70 and p071 complete; level 2 none.
- Re-queued pairs 71-127 and level-2 pairs 0-15 at priority 2 (lists by g3/inputs/gen_lists.py, checked); most re-queued
  jobs were preempted within seconds and were queued again (g3 entries 14, 16, 18). Closed 8 card runs (finish) and 8 cut
  runs as stopped.
- Prediction first (g3 entry 15, committed before any read), then 8 registered readings of 143 boxes and the registered
  pair statistics E-20261128-000627-00ed437 (g3 entry 17): (T) agrees on every item; (V) FAILED as written (+0.28 +- 0.07
  per cent, 4.1 s.e.); P15-1..4, C6-1, C6-3 hold. Figures looked at (one-point, tails, pairs, mosaic, ladder).
- Working note: G3 section V with five figures and 17 ledger rows (runs E-20261128-000901-9c289e9, E-20261128-001644-
  500a097); checker clean, compiled, pages 12-15 read; PDF recompressed with ghostscript to stay under the 5 MB hook.
- Stage G3: review part L, CHECKLIST, OPEN, verify (one failed check: four card runs still in flight), report. G3 is not
  complete for review.
- Failed predictions: (V) of entry 4 (first clause). Failed runs: preemptions of jobs 5419, 5420, 5525-5529, 5532-5534.
- Card-hours: none newly consumed beyond preempted seconds; G3B07b running (about 0.75 card-h when it ends).

## 2026-11-27 lead batch 36 (18:20-18:45 PST, short, one aim: re-enter the preempted G3 members; no analysis, no stage)

- Merged main (decision 0048 item 9: the queue's `done` now means completed; batch 36 spec). Inbox: orch's note on the
  queue audit (acknowledged).
- `nrpic-queue audit --owner E-stoch-inf`: 15 entries marked done by the old rule were PREEMPTED (q0065, q0066, q0071-
  q0079, q0082-q0084, q0087); q0080, q0081 completed. From batch.list.status and the final dump of each member (none read):
  complete baseline pairs 0-76, 82-104, 115-116 = 102 of 128; level 2: lp005 only (g3 entry 19 lists every run).
- Closed with `nrpic-run finish` the eight runs still open: 5a83c08, 7ea62cc completed; 922a7ab, f4fbf9f, ea3b9f3,
  7ca1bf1, dbef4a2, 3b47d95 stopped (preempted).
- q0088 (G3L02b, job 5561) was preempted at 18:27 PST under the corrected dispatcher and went back to waiting by itself
  (auto-retry 1 of 2): not entered again.
- Prediction first (g3 entry 19, committed 9cb50d8c1 before queuing), then six entries at priority 2, lines copied by
  label (g3/inputs/pick_lists.py, check_lists.py clean, seeds and signs checked): q0101-q0104 (G3B12-G3B15: 47 baseline
  runs), q0105 (G3L03 = l2_00.list: 12), q0106 (G3L04: 11). About 25 minutes a job. When all seven entries have
  completed: 128 of 128 baseline pairs, 16 of 16 level-2 pairs and k000/k001.
- Failed predictions: none judged this session. Failed runs: the preemptions of jobs 5537, 5541, 5546, 5552, 5558, 5561.
- Card-hours: none submitted by hand; about 2.3 card-h ended since batch 34 (5538, 5540 complete: 1.53; preempted
  fragments 0.75; G3 now 8.01 used of 60); about 3 card-h queued.

## 2026-12-01 05:11-06:35 PST, lead of E, batch 47 (no helpers; processors only; at most 6 cores, exceeded once)

- Closed every G3 card run: q0088, q0101-q0106 completed (seven runs), the cut first attempts of q0101, q0104 stopped.
- Prediction first (g3 entry 20, committed b0bb2c3f8), then: readings A and B (288 boxes), the sigma-paired reference R39
  (ref_spec.py with paired streams, sigma 0.01/0.05/0.1, 1.5e6 paths each), and one statistics run (pairs on 128 of 128,
  level 2 on 16 pairs, R39 read against NR): E-20261201-134431-f4001b0. Outcomes in g3 entry 21: (V) fails again
  (+0.30 +- 0.06 per cent, 5.0 s.e.) and lies within the reference's coarse-graining dependence (+0.315 +- 0.018 per cent
  from 0.01 to 0.1) by the rule fixed beforehand; (T) agrees; level 2 within its bands.
- G3 package: CHECKLIST (C1, C2 PASS; C3, C7 open on A4), OPEN.md rewritten, cached verify, report; note section V
  rewritten for 128 pairs with the new Fig. 20 (R39) and level 2; compiled, checker clean, PDF 5.15 MB after ghostscript,
  pages 15-16 read. The ledger rows of section V still quote the 71-pair run: a registered run_all is owed.
- Tensor sector (decision 0057 item 5): posted the spec to core and orch (outbox), acknowledged inbox 1-5 (kb's
  tensor_sota among them); tensor/check: own TT reader with analytic tests (entry 1 predictions, entry 2 outcomes, run
  E-20261201-132521-7ac322a), SR64 decks and tests.list for TESTS.md, stage/G2T/CRITERIA.md. AUDIT.md queued no card entry,
  so there was nothing of it to read.
- Failed predictions: (V) (as written), tensor/check A6 (its number). Faults: core cap exceeded about ten minutes (wrapper
  tested the wrong run state); duplicate reading B closed as stopped.
- Card-hours: none submitted; about 3.2 ran since batch 36 (G3 about 11.2 of 60).

## 2026-12-01 08:32-09:05 PST, lead of E, batch 48 (helpers tensor/check, future/plan, tensor/audit_check finished before; processors only, at most 5 cores)

- Worktree found clean, 153 commits unpushed: pushed first. The helpers' outbox drafts posted (tensor-check verdict to
  core and orch; future-work plan requests to core, kb, orch). q0137 (T8/T9) submitted as job 6006, pending.
- `nrpic-stage verify E-stoch-inf G3 --full` started 08:35, detached (PID 2835876, export of d8dd7af84). It reads the
  whole track, 3.5 TB, at about 170 MB/s: about six hours, not the 300 GB the task assumed. Left running; its
  VERIFY_RESULTS lands in stage/G3/ (R49).
- A4 and A8 (g3 entries 22-23, run E-20261201-164232-8de7071): unit map and predictions committed first (85209bfcb);
  every prediction held; the (V) excess (+0.303 +- 0.060 per cent) is in the state at N_f, field and momentum alike, not
  in the map. Entry 4's skewness bar for d varpi failed as written, as entry 22 expected (the reference has 0.011 too).
- Review (REVIEW-wave3 part N): tensor/check checked with my own code (stage/review48, LR48-1..3 predicted first, all
  held, E-20261201-164343-354fb19); future/plan items each labelled reproduction, comparison or new with locators;
  audit_check's algebra and locators checked by reading the two printed lines and paper B's citation myself.
- Note R18 (repro/note entries 30-31, E-20261201-164829-b4a0d53): G3 ledger rows on 128 pairs plus A4, A8, R39, level 2;
  the amplitude paragraph, the constraint paragraph and the verdict row updated after the second check (decision 0060
  item 5); compiled, checker, pages 4, 14, 22, 35 read; 5.16 MB.
- Tensor: TESTS.md amendments A1-A7 accepted as dated, post hoc (A4's 20-floor variant not adopted); AUDIT.md section 3
  narrowed; G2T state column filled; PLAN.md's slice-only request withdrawn (noise_kick_tensor = false exists).
- G3 package: EVIDENCE.md, CHECKLIST, OPEN.md; (V) stated with its error beside R39 (ruling 0060 item 3).
- Inbox 1-5 acknowledged (core finder grid, kb future work, orch 0059, core noise-tensor, core v0.11 answers).
- Failed predictions: none of this session's (LR48-1..3, A4-0..4, A8, R18 all held); recorded failures carried: entry 4's
  d varpi skewness bar; the helpers' T2(a) and 3a floor predictions (their journal). Process note: two hand-written
  journal times were too late and corrected from the commits.
- Card-hours: none run; q0137 requests 0.6.
- Addendum 09:10: the G3 ladder schematic (note Fig. 16) still showed level 2 as "queued"; fixed and rebuilt as R20
  (E-20261201-170730-6636364, repro/note entries 32-34). Slip on record: my first edit script failed on an assertion and
  R19 (E-20261201-170354-cb45f84) ran the unchanged sources; commit cb45f8470 names a fix it does not contain (R19 is a
  byte-identical repeat of R18's figures; entry 33).

## Lead batch 49 (2026-12-01 10:46-11:12 PST, lead of E, no helpers this session)

- Start: merge of main (batch-50 workflow file only); worktree clean; plan_review package already committed (helper).
- q0137 (T8/T9 on the card build of core/noise-tensor, job 6006, 0.11 card-hours) had run 09:26-09:32, before core's
  q0136; closed (nrpic-run finish, 8.55 GB) and read with a new reader t8card.py (tensor/check entries 13-14, analysis
  E-20261201-185141-cfbc687, figures looked at): T8(a) 7.1e-6 (bound 1e-3), T8(c) median 0.9849 (0.983 +- 0.01), T9(b)
  1.2e-6 held; T8(b) 7 of 854 shells beyond 3 sigma, all upward (predicted about 2: FAILED); T9(c) H 29.1, M 9.26
  (predicted 3-10 and about 2: FAILED); under A7 H holds where it applies, M fails (9.26 > 3), cause open (R51).
- Plan review checked with my own code (stage/review49, LR49 predicted first, run E-20261201-185650-d54361a): B1-B4
  confirmed; my failures: round-off of my own symbol at theta <= 0.025; STOLAS peak 3.14 k0 not 3.07.
- PLAN.md section 6: dated amendments A-B1 (amplitude pair decides; Q in [15,17] induced, [3.8,4.2] leak; mesh leg only
  for convergence; gauge named), A-B2 (sampling tolerance; NR/linear ratios over the same k range; second box costed),
  A-B3 (F8: design note and 32^3 feasibility run before cards), A-B4 (F11 like-for-like at 256^3 or a Langevin
  reference with the box's interval; three causes named), A-B5 (multi-field tests), S1-S9, A-order.
- First round (future/round1, predictions entry 1 before any run; smoke S0 E-20261201-190001-7106d73 held): q0146
  E-f1t-half128 (branch, scouting, 0.3 card-h, ~6 GB), q0147 E-f1-amp128 (release, 0.4, ~11 GB), q0148 E-f3c-seeds128
  (release, 0.4, ~24 GB), q0149 E-f1-mesh256s (release, 1.0, ~18 GB); all waiting; production entries preregistered.
- Note R21 (repro/note entries 35-36, E-20261201-190515-3c07e93): ruling 0061 item 2 wording (abstract, results list,
  amplitude paragraph, Discussion); new Sec. VII "Tensor sources" with Fig. 26 and ledger table; predictions held;
  39 pages, 4.8 MB; pages 1, 18, 19 read.
- G3: full checksum pass PID 2835876 still running at 11:12 (started 08:35; expected end about 14:30); not waited for.
  Verifier lists written: stage/G3/VERIFIER_LIST.md, stage/G2T/VERIFIER_LIST.md.
- Inbox: core's two multi-field posts acknowledged and answered (outbox multi-field-check-plan); outbox to core
  (tensor-card-rows-q0137) and orch (plan-review-answered-round1-queued).
- Card-hours: none spent by this session's own submissions (q0146-q0149 waiting, 2.1 requested); q0137 used 0.11.

## Lead batch 52 (2026-12-01 14:11-14:40 PST, lead of E; helpers finished before: stage/G2T/verifier, future/mf_check)

- Start: worktree clean, main merged (up to date); G3's full checksum pass (PID 2835876) still running all session
  (6 h at 14:36); its VERIFY_RESULTS not yet rewritten, so nothing to commit from it.
- Review (REVIEW-wave3 part P): the G2T verifier's U3 decomposition rerun byte-identical (E-20261201-222615-0a66cab)
  and the mf_check slice test rerun byte-identical (E-20261201-222616-0bd9323); figures looked at; nothing WRONG;
  one NOT CONFIRMED number (mf_check Q_1 per shell at t = 0: figure shows 2e-3 at |n| = 6 against CHECK's 1.5e-4).
- G2T findings acted on: TESTS.md A8 (T10 reading), A9 (scale), A10 (A7-M replaced by a criterion with the mechanism),
  A6's s^2 pair queued; CRITERIA.md: the verifier's verdicts and the claim/no-claim lists; eps2 sentence requested
  from core. G2T judged ready for its gate review (open: T9(c) M on the card, T9(a), (d)).
- Several fields: A1-A7 accepted into SPEC_MULTIFIELD section 8 (dated; the slice is core's); F12's first run under
  core-v0.12 is M8 on the card, F7's is a processor deck after F7-c's analytic case exists.
- Round B (future/round2): predictions entry 1 before q0150 (E-t128-mech, A10 at 128^3 on the release card
  executable); FS deck built (E-20261201-222015-dac98ab), amplitude computed (E-20261201-223300-a81991d: physical
  vacuum gives rho_gw/rho_b = 13.8 at 128^3; F6 matched by sigma_h = A x 1e-5), smoke S1 PARTLY REFUTED
  (E-20261201-223333-fa3824a: nmax2 must keep 2 n_max < N; F6 members refused) and S1b held after the fix
  (E-20261201-223405-1eadbed); predictions entry 2 before q0151 (E-fs128-r1). q0149 removed (four waiting at most).
  The repeat of q0146 not queued: same binary as the release card executable by sha256 (ruling requested).
- q0146 ended (job 6024, 0.07 card-hours): run closed; T8(a) of SR128Th holds (7.09e-6, E-20261201-223206-d97fc46);
  an apparent low-shell r ratio of 2.2 instead of 4 was my misreading (compared with r_ref, not with q0137's
  member): against SR128T the ratio is 4.0000000 shell by shell (round1 entry 2, correction).
- Failed predictions of this session: S1 (F6 members refused at start-up: nmax2 = N^2/4 violates the code's cut).
  My figure of run 222015 has a y axis 1/H* too high (plotting line; corrected in the script; mode files right).
- DISK.md: 3.24 TB in 501 directories; 0.17 TB superseded (class A), 1.09 TB read under signed gates (class B).
- Outbox: core (interface-sentences-eps2-mf-keys), orch (ruling-q0146-on-release-binary; gate readiness and disk,
  below); inbox 1-3 acknowledged.
- Card-hours: 0.07 used (q0146); queued 0.5 (q0150) + 0.9 (q0151) + 0.8 (q0147, q0148). Cores: at most 3 at a time.
- 14:54 PST: G3's full checksum pass ended: checksums PASS, 27345 files, 3541.96 GB re-hashed; the one FAIL row was
  q0137's run seen as submitted in the export (as HANDOFF predicted); committed 02526a69b. Cached verify on it: PASS,
  0 failed checks; STAGE_REPORT regenerated (f9d181224). Also this session: mech.py (q0150 reader) reproduces q0137's
  record ratios (E-20261201-223848-f41c80b); f1pair.py (q0147 reader) self-test holds to rounding
  (E-20261201-224044-aa9af83; my predicted number 7.69 for A3 was an arithmetic slip, the formula gives 5.31); round2
  entry 4 restates Q3 on the history's real columns before q0151 runs.

## Lead batch 54 (2026-12-01 15:52-16:09 PST, lead of E; helpers finished before: the G3 fresh verifier, the G2T gate review)

Decision 0065: G2T signed with reservations (first order only); G3 rulings after the fresh verifier. Done in order:
(1) G3 package corrected FIRST and pushed (commits d467154a0 to ee1d54eb3): note R22 (E-20261201-235704-62008b5,
predictions repro/note entry 37, outcome entry 38: every prediction held; 39 pages; pages 14, 19, 35, 36 read):
(V) stated as failed as written with no statement of agreement, disagreement or cause; the mesh dependence (5.5e-4 per
step 128 -> 160 at fixed random numbers, verifier's run E-20261201-233212-8685893) beside (V) and R39; "lies within"
qualified (I read r39.json: the paired widest window 0.99998 stays below the boxes' 1.00157); ledger row 163 names the
reference's sum at N_e; 1.1 per cent; Table XVII Check column from the verifier. EVIDENCE, OPEN (three steps),
CHECKLIST C3/C6/C7/C17/C19; cached verify PASS; report regenerated (FAIL only for C9, C15: schematics not drawn).
(2) Paired mesh set of 0065 item 4(b): predictions g3 entry-24 (P24-1..4) committed before queueing; q0152
E-g3-mesh160, q0153 E-g3-mesh192a, q0154 E-g3-mesh192b at priority 2 on the core-v0.7 card build of the baseline;
about 1.9 card-hours and 63 GB of disk requested; the 128^3 and seed-0 160^3 members are reused.
(3) G2T recorded: stage/G2T/OPEN.md (T9, T8(b), T6 second clause, A6 pair; the six points of 0065 item 3 with owners);
CRITERIA.md claim refinements; note tensor section brought to the claim list (R22).
(4) Posted to core: the measured momentum field (U32TO of E-20261201-211309-cf82fa8) with its reader (vlib.py,
u3.py). Acked orch's 0064 message. Failed predictions this session: none. Card-hours used: 0. Processor: R22 (2 cores,
3 min) and a cached stage verify.

## Lead batch 56 (2026-12-01 21:34-22:10 PST): owed items of decision 0066 item 3; cards; v0.12

Merged main (0066, batch specs 55-56). Inbox empty. No helper package to review.
(1) Decision 0066 item 3, all done: note intro (v), abstract sentence, Sec. tails opening and a paragraph on what the
agreement measures, summary question on level 2, worded as GATE_REVIEW section 3 (null result of stated precision;
shared end-surface map; no variance statement); "five per cent" now says what is measured. C9 (new schem_params.py)
and C15 (schem_architecture.py, schem_timeline.py redrawn) with the vendored paperfig; renders read. Ledger rows:
level-2 rms change of zeta (0.0484-0.0493, 32 boxes, E-20261201-134431-f4001b0), one minus the field-momentum
correlation (2.94e-6 boxes, 2.92e-6 one patch, E-20261201-164232-8de7071), the review's R2 decomposition (0.0206; 0.043;
0.0026; 0.128, E-20261202-002155-26bd4c4). Predictions (repro/note entry 39) committed before R23
E-20261202-053925-9f05fd2; all held (entry 40). Compile 41 pages, 0 undefined; 4.84 MB after ghostscript; pages 1, 2,
14, 41 read. Checker: two decimals in the new paragraph kept (the review's numbers, each with a row); abstract
mathematics removed. CHECKLIST C9, C15 PASS; C2 stale line (F3) corrected; stage report regenerated: verdict FAIL only because the last verify (d368bf1) predates the merge of main (no checklist item fails); a cached verify started at 21:46 had not finished after 15 min and was stopped (no output written), so the verify is owed to the next session.
Not done: F6 (HANDOFF item 2).
(2) Cards: none of q0147, q0148, q0150-q0154 ended (q0147 job 6049 pending at 21:34); nothing to close; 0065 item
3(c), (e) wait for q0150/q0151.
(3) core-v0.12 not on main (no tag): no new 256-cell deck. F7 runs first F7-a then F7-b on processors; F12 runs M0-M7
on processors with v0.12, then M8, then the 256^3 turn with dump_vars.
(4) DISK.md updated from E-20261202-054412-565bec7 (24 new directories, 0.30 GB; /data 5.9 TB free); nothing deleted.
Failed predictions this session: none. Card-hours used: 0. Processor: R23 (2 cores, about 3 min), the du reading,
a cached stage verify stopped unfinished.

## 2026-12-02 (batch 59, lead of E, decision 0071): two card reads, eight helpers, the queue order, the note

Start: worktree clean; 11 local commits of the helpers pushed (af9d3344b). No queue entry of this owner waited on
"worktree not clean". Queue: q0150 submitted (job 6077 pending), q0151-q0154 waiting; q0147 and q0148 ended.
(1) Cards. q0147 and q0148 closed (nrpic-run finish; 11.4 GB and 20.2 GB checksummed). Predictions were round1 entry 1
(batch 49). Read in round1 entry 4: F1-a1 SR holds (Q = 16.00 on |n|^2 <= 4; leak Q = 4.00 above |n| = 16), USR fails
as written (33 per cent, predicted 80; crossover near |n| ~ 10 as in SR); F3-c fails at N = 6 (1.83 > 1.2; the seed
clause was not discriminating: r_M is seed independent to 1e-3). The first F1 read failed on a reader defect of mine
(gt_xx against the release's gxx; E-20261202-124725-7b191e7, kept) and was rerun after the fix. Figures
fig_f1pair_q0147.png and fig_f3c_seeds.png looked at.
(2) QUEUE_ORDER.md written; 256^3 USR deck with dump_vars (smoke E-20261202-125132-2e6eadc, rc 0, the ten named
variables); round1 entry 5 states the 256^3 prediction (crossover moves by 1.6-2.4 if it is the leak). No entry made:
four of this owner wait.
(3) Review part S: six helpers confirmed from artefacts with one number each (two recomputed from dumps by my own
lines); f7 and dn_pairs running. PLAN.md section 8 (amendments accepted/rejected, dated).
(4) Note R24: repro/gaps patch, section "Beyond the two papers", 31 ledger rows; predictions entry 41 held (entry 42).
(5) Outbox core, kb, orch; inbox 1-16 acknowledged. No stage package changed (G0-G3 and G2T signed; G4 not started).
Failed predictions this session: F1-a1 in USR (round1 entry 1 (c)); F3-c at N = 6 (round1 entry 1). Failed run: the
first F1 read (reader defect). Card-hours: 0.29 (q0147, q0148). Processor: four registered runs, at most 4 cores.

## 2026-12-02 (batch 66, lead of E alone, decision 0076 item 5): four cards, five helpers, the record, the SIGW scope

Start 17:21 UTC: main merged (0074-0076, batch 66 spec); worktree clean; repro/seeds helper running beside (left alone).
(1) Queue first: the 256^3 SIGN PAIR (0074 item 5(b), 4(c)): deck usr256_pair.athinput with Axx..Azz in dump_vars,
prediction round1 entry 6 committed, smoke E-20261202-172426-d99d4e8 held, entered q0169 and q0170 (priority 2, 1.0
card-h each, 21.5 GB). No other entry: E-fs128-r2 waits for a slice fix (asked of core); the 128-cell on/off set for
q0156; F4 and table decks for the repair release.
(2) Cards closed (nrpic-run finish) and read: q0150 (round2 entry 5; mech.py first read FAILED on a reader defect,
E-20261202-173050-1357b6d, kept; rerun E-20261202-173212-4c7b890): P1, P2 hold; A10(a)-(c) hold to t = 5.2 and FAIL at
t = 7.8, 10.4 (dM 2e-14-7e-14 absolute; not named); P6 fails at the end; P7 not read. q0151 (fs_read.py,
E-20261202-173412-f536a79): Q1, Q2, Q3b hold; Q3a FAILED (45 per cent box-level, the shells above |n| = 32); Q4's 1e6
clause FAILED (780); Q5 holds at A = 1 and FAILS at A = 1000 (0.571); Q6 holds for F6 (-0.032) but F6A1000 violates H at
19-36 per cent, so nothing physical is claimed; equal width: our A = 1000 is FS A = 435-847. q0152 + q0153 (mesh_read.py,
E-20261202-173732-bd01ef2): P24-1, P24-2 hold; p = 5.54 on seeds 0-1; the 128 -> 160 change -5.45e-4 is seed-independent
(36 per cent of the 128-pair excess); (V) stays failed as written. Figures fig_mech, fig_fs_read, fig_mesh_read looked at.
(3) Review part U: f7, dn_pairs, tt2/check, f1_kernel, family_check confirmed, one number each recomputed by my own
lines (E-20261202-173722-bc6682d; my own Kohri-Terada quadrature gives Q(1) = 0.8222435622); kb b63/b65 used. The record
of 0065 item 3, the bracket sentence and the amended f1_kernel sentence are in part U; PLAN section 9 dated.
(4) future/plan/sigw/SPEC.md: 2604.03628 read at its lines; its box and resolution are not in the source (deferred to
2506.11797, not in the corpus); targets, needs, cost, what cannot be matched, the reference spec for core (R1-R5), the
box on the peak (against for paper B's model, for at Case I P = 1e-3). Nothing entered; ruling asked.
(5) F4 box-R retest on core_defects (prediction f4 entry 14, run E-20261202-173834-d890fdc; reading
E-20261202-180456-7623e31): 3.484e-2 against 3.485e-2: table rounding not the cause; prediction held (f4 entry 15).
(6) Note R25 (entry 43 predictions, entry 44 outcome): Beyond the two papers per 0074-0076, six ledger rows, 44 pages,
0 undefined, 4.89 MB; pages 20-21 read. stage/G4/PLAN.md written (not started). DISK.md updated (E-20261202-174514-3078b13).
(7) Outbox core (slice energy, SIGW reference spec, q0150 late dumps), orch (state, ruling on SPEC), kb (fetch
2506.11797); inbox 1-8 acknowledged.
Failed predictions this session: A10(a)-(c) at the last two dumps and P6 at the end (q0150); Q3a, Q4 (1e6 clause), Q5 at
A = 1000 (q0151); P24-2's point band missed by 1 per cent (held as written). Failed run: the first q0150 read (reader).
Card-hours: 1.77 (q0150 0.19, q0151 0.37, q0152 0.51, q0153 0.70). Processor: eleven registered runs, at most 4 cores.

## 2026-12-02 13:56-15:2x PST, lead of E, batch 70 (alone; decisions 0078-0080; 0 card-hours)

(1) repro/seeds reviewed from its artefacts: primary row recomputed from the fifty new dumps with ladder_lib and a
hand-written quantile (E-20261202-222931-afb3a48): every seed equal to the package to 6.7e-16, 0 of 50 below P1;
patches applied (RESULTS B4c, note paragraph, Discussion sentence, Table IV row; eight ledger rows replacing two); R26
E-20261202-222958-620db5a (244 rows as predicted), R27 E-20261202-223638-399c887 (245 with the kicks-off row), compile
E-20261202-223819-38f7569 (45 pages, 0 undefined); pages 6 and 26 read. Kicks-off member E-20261202-220138-4a0a2fc
(prediction repro/seeds entry 5, written before): w_off/w_on 0.70-0.78 in the early rows, predicted about 0.2:
REFUTED by a factor ten in the variance share; the slice carries 49-60 per cent of the early variance, more than P1's
34-45 per cent deficit (entry 6; reading E-20261202-223600-c76996d). Both candidate causes act through the slice and
are of sufficient size; not separated; no cause named.
(2) q0154 closed (E-20261202-145133-438f4f2, 0.69 card-hours, run before this session); read with entry 25's reader
(E-20261202-222926-1bb3c8e; prediction g3 entry 26 written before): P24-1..3 hold on four seeds (p = 5.543), entry 26
holds, P24-4 reported (mesh part 7.70e-4, remainder 0.74e-3); (V) restated in stage/G3/OPEN.md.
(3) Draws (prediction draws entry 1 before the runs): 17 members E-20261202-220215-015ea59 on core_noise-draws (5
cores), readings E-20261202-223858-697c3bf and E-20261202-225200-f7f7997. D1, D3, D4, D6 hold; D2 failed as written
(var zeta -2.97 +- 1.21 per cent, 2.45 s.e., not refuted); D5 failed as written at one dump (2.85 s.e., not refuted);
an isotropic box-mean M residual from t = 5.25 in both ensembles was not predicted. stage/DRAWS.md written.
(4) sigw_prep entry 7 (prediction before): reconstruct.py --package (joins 0.200, Delta N 0.5978, anchor eps 0.0064 at
N_in - 7, V 3.17675e-9) run E-20261202-223859-223a090: tree-level peak 9.970e-4 at 4.2181 k_ref against the package's
9.948e-4 at 4.2181: HELD (+0.22 per cent, 0.00 per cent in k). Tables and _pkg decks committed.
(5) Records: review part V, DISK.md (E-20261202-225310-cb22b5f: 133 GB since 06:00 UTC, /data 4.4 TB free), RISKS R57,
R64 updated, R65, R66 new; inbox 1-13 acknowledged; outbox core (draws, isotropic M residual), orch (state, two
requests). Nothing entered in the queue (decision 0080 items 4-5).
Failed predictions this session: repro/seeds entry 5 (slice share, refuted); draws D2 and D5 (failed as written, not
refuted); the isotropic M residual (not predicted). Failed runs: none (one submit refused for a missing
--preregistered, one for an uncommitted reader; both resubmitted).
Card-hours: 0. Processor: about 4.3 core-hours, at most 6 cores at a time.

## 2026-12-04 11:44-12:30 UTC, lead of E, batch 75 (alone; decisions 0086, 0087; 0 new card entries)

(1) q0169/q0170 closed (E-20261203-230847-1d537e6, E-20261203-075439-80616ef; 17.92 GB each, 19243 MiB peak, 32.2 min
of card each). Reader future/round1/scripts/pair256.py written and tested on synthetic NRSFDMP2 dumps first (round1
entry 7 prediction; E-20261204-115336-33314b7: T1-T4 hold to 4e-14, figure looked at). Read (E-20261204-115347-ede0262,
round1 entry 8, figure looked at): entry 6 (a)-(d) HOLD as written: (b) O below the 128^3 leak by 465-2637 (>= 30
asked), (c) E = 128^3 power on |n|^2 <= 4 to 4.0e-4 (10 per cent allowed; my reason for 10 per cent did not show),
(d) first O > E at |n| = 23.5 (>= 18 asked). Not predicted: a bump of E at |n| ~ 20-32; no cause named.
(2) stage/DRAWS.md amended from draws/check/CHECK.md (second-agent column, 2.2 derived s.e., parity-even wording, odd-
derivative class, one new row) and the prior work of F1 cited (kb NOVELTY.md; decision 0086 item 4). Note: one
sentence with seven references for F2's general form; compiled (E-20261204-115606-a0fb88c), page 21 read.
(3) future/delta/ (decision 0087): P1 deck (two draws in the deck, 17 dump variables), P4 deck (5 variables), smoke of
every draws x kick combination on v0.13 (entry 1 predicted, E-20261204-120007-b8af249: HOLDS, a combination never run
before), list generator per clone root (E-20261204-120301-f804cc1: 10304 lines, all paths present), memory fit (entry 3
predicted, E-20261204-120352-9b9e4da: HOLDS, 1139 B/cell, 512^3 = 143 GiB), PLAN.md with members, decks, seeds,
signs, ensembles, options, memory, card-hours, dumps, disk, readers and predictions (entry 2, written before any run).
(4) Review part W: the check's 2.2 s.e. and the pair's (c), (d) recomputed by stage/review_b75.py
(E-20261204-120607-ee229ba). Outbox: core (consistent kick on several ranks or less memory for 512^3; gpu_batch resume;
the check's F2-F4 and acceptance of core's four-rank check request), orch (batch summary, cluster-plan memory and cost
corrections, two requests). Inbox 1-12 acknowledged. DISK.md (pair 35.8 GB), RISKS R59, R63, R65 updated, R67, R68 new.
Failed predictions this session: none. Failed runs: none.
Card-hours: 0 new (the pair, 1.07, ran before the session). Processor: 7 registered runs, at most 2 cores, < 0.3
core-hours.

## 2026-12-05 16:03-16:23 UTC, lead of E, batch 77 (alone; decision 0089 item 3; 2 card entries)

Prediction before every test (U1: future/round1 entry 9, committed 16:10:22 before the queue entries; note R28 and
compile: repro/note entry 47; review reruns: stage/REVIEW-wave3.md X.1), outcomes after.
- Four wordings of check256/CHECK.md applied (round1 entry 10 supersedes entry 8's sentences; note page 21: the
  "queued" sentence replaced after seven ledger rows quoting CHECK.md; R28 E-20261205-161212-cd3ea0a 252 rows as
  predicted; compile E-20261205-161535-926b947, 45 pages, 0 undefined; page read). DRAWS.md does not quote the pair.
- U1: statistics from the committed summary (E-20261205-160933-194e5ab; signed cosine O256 vs A128 median 0.99999,
  fourth-order share of A128 at most 0.65); prediction (first order, R_O median in [0.20, 0.30]; third order would be
  1/64, an even order 1/16 = broken sign symmetry); entries q0179/q0180 (s = +-1/2, v0.12 card build, priority 2),
  jobs 6252/6253 pending at 16:21.
- check256 review: reader rerun bit for bit (E-20261205-161620-ef3e059, compare E-20261205-162019-1649c24); reader
  equals read_dump on the USR256P 256^3 dump (E-20261205-162036-d5da15b). CHECK.md's cosine range not confirmed for six
  body class-shells (0.56-0.93).
- Failed runs: E-20261205-161959-a333c93 and E-20261205-162008-930ba55 (my comparison script: a keyword, an import
  path). Failed predictions: none.
- Records: four clock times first written from estimates corrected to commit times. RISKS R59 update, R69 (U1) new.
  DISK.md (+35.8 GB expected for the half pair; q0169/q0170 restart files class B). Inbox 1-4 acknowledged; one info
  to orch.
Card-hours: 0 used; 2 entries (about 1.07 expected). Processor: 7 registered runs, at most 4 cores, under 0.2 core-hours.

## 2026-12-06 13:53-14:31 UTC (date), lead of E, batch 78 (alone; decision 0090; no card entry)

Prediction before every test (reader self-test and the read plan: future/round1 entry 11, committed before any read;
the U1 clauses themselves: entry 9 of batch 77; smoke test: future/delta entry 4), outcomes after.
- q0179/q0180 closed (E-20261205-161035-ef2ab3d, E-20261205-161037-c720b39). Four-member reader u1read.py: self-test
  E-20261206-135942-a883df2 HOLDS (planted h1..h4 recovered to 1.3e-12; pure orders give 1/4 and 1/64 to 5e-12).
- U1 read E-20261206-140329-b2a0172 (figure looked at), judged as written: (a) holds; (P1) REFUTED (R_O median 1.027,
  none of 80 class-shells in [0.18, 0.35]); (K1) refuted (0.335), (K2) refuted (0.993), (K3) holds (0.0623-0.0625).
  The odd fields of the two pairs are the same field (cosine 0.9996): an odd part that follows the sign of
  noise_mode_scale, not its size, at 1.7e-3 of the even power; P(h3)/P(h1) = 0.339 against 16/49 for a pure
  amplitude-independent field. Origin untested ([JUDGEMENT] asymmetric rounding near 1); the 32^3 processor sextet
  that locates it is written down (round1 entry 12), not run. My prediction (first order) failed.
- Band rule: stage/BANDS.md (eleven families; touched: G3-C and level-2 shifts, the 128^3 references, the 128^3 tensor
  constraint/induced readings, the draws ensembles, F6, the G2 halving and the paper set-up's sign-flip/per-cell
  numbers, the kick residuals; not touched: 256^3 pairs, (T), (V), A4, A5, sixty seeds, first-order tensor power).
  Note: U1 sentence and a band paragraph; R29 E-20261206-141004-1857c89 (eight rows), compile E-20261206-141255-59f60f2
  (45 pages, 0 undefined), pages 21-22 read.
- future/delta: P1-128 -> P1-192 (band 0.50 -> 0.33), lists regenerated in parts of 48, costs 54.9 card-h and 0.52 TB;
  P4 not touched (one-point only). Smoke E-20261206-140514-eda1958 holds (rc 0, 17 names, size, 9.34 GiB, 25.8 min);
  one sub-clause (a kick report per cycle) failed as worded.
- Outbox: orch (results; request to update HANDOFF-DELTA.md step 2), core (U1 question). Inbox: core's slice-check
  request (batch-78 stage-2 session), orch's rulings, kb's zero-point reading acknowledged. RISKS R69 update, R70, R71.
Failed predictions: U1 (P1), K1, K2 (as written); the smoke test's per-cycle report line. Failed runs: none.
Card-hours: 0 used, 0 entered. Processor: 5 registered runs, at most 4 cores, about 0.6 core-hours (the 192^3 smoke
0.43 of it).
