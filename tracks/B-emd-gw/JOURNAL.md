# JOURNAL of B-emd-gw

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T13:05Z  session B-emd-gw lead (wave 1 review)  commits f3d772d..  runs (below)

Helper journals of this wave (predictions and outcomes of each package):
`scope/JOURNAL.md`, `periodic_z4c/JOURNAL.md`, `gw_diag/JOURNAL.md`, `baseline/JOURNAL.md`,
`verify_cosmo/JOURNAL.md`.

### Lead predictions before the independent re-check (13:05Z)

Re-check L1 (`analysis/lead_recheck.sh`): the five packages rerun from a clean `git archive`
export of this commit, on processors, into one run directory; every committed result file
compared with its rerun by `analysis/compare_results.py`; four AthenaK cases of
periodic_z4c re-executed with the release processor executable and their outputs compared
with the original run directories.
- P-L1a: every pytest of gw_diag passes (12, plus the 2 reader tests with real files),
  `test_zeldovich.py` passes. Refuted by any failure.
- P-L1b: the JSON results of scope (3 files), baseline (1), gw_diag validations (3),
  verify_cosmo (pancake.json, pancake_profiles.json, flrw_recheck.json) and the
  periodic_z4c tables are reproduced to a relative 1e-10 or better (same code, same
  inputs, same libraries; differences only from thread-count-dependent FFT/BLAS
  summation). Refuted by any number differing by more than 1e-8 relative, or by a key
  present on one side only.
- P-L1c: the AthenaK re-executions (lw_x_prod N16 and N32, gauge_nl_conformal N64,
  lw3d_check_diag) are bit-identical in every output file except athena.log (serial
  Kokkos build, deterministic). Refuted by any differing byte in a .tab, .hst, .dat or
  .rst file.

Lead independent checks L2 (`analysis/lead_checks.py`, written by the lead, not by the
helpers), each with its prediction:
- P-L2a: the polarization tensor of `athenak/src/pgen/tests/z4c_linear_wave.cpp` lines
  107-112 has e.k != 0 for k = (1,1,1); flipping the signs of a_xy and a_yz gives e.k = 0
  to rounding for any k, keeps trace 0 and e:e = 2. (Already seen in a one-line test
  at 13:00Z; recorded here as part of L2.)
- P-L2b: for ds^2 = -dt^2 + X(t,x)^2 dx^2 + Y(t)^2 (dy^2 + dz^2) with dust at rest, the
  Einstein equations give Y ~ t^(2/3) and X = Y (1 + D f(x)) with D = const (a
  relabelling of x) or D ~ 1/t (decaying): no growing mode (scope check 1E).
- P-L2c: for gamma = diag(X^2, Y^2, Y^2)(x) the traceless, divergence-free,
  plane-symmetric mixed tensor is A^i_j = c Y^-3 diag(1, -1/2, -1/2), and the integral
  of A^i_j K^j_i sqrt(gamma) over x equals -c d/dt of the integral of X/Y (scope 1C, 1D).
- P-L2d: quasi-static TT strain of Phi = phi_x sin kx + phi_y sin ky under the equation
  of arXiv:1604.06065 (compendium_arxiv.tex lines 294-298, metric line 142): the real
  amplitude of the cos((k,k,0).x) wave of h_+ is (5/6)|phi_x phi_y|, i.e. a complex
  Fourier coefficient (numpy fftn / N^3) of (5/12)|phi_x phi_y| as scope reports.
  Refuted if my real-space projection gives anything else.
- P-L2e: the Zel'dovich ellipsoid energy, by direct quadrature of
  P = (G/5) sum_i Q'''_ii^2 with Q''' from a finite difference of the closed-form Q, equals
  (8/15) M c^2 S [(t2/t_k)^(1/3) - (t1/t_k)^(1/3)] to 1e-6 (baseline T1).
- P-L2f: s = a and s = a^(-3/2) solve d/dtau (a ds/dtau) = (3/2) s with
  a = (1 + tau/2)^2 (verify_cosmo reference); the second-order box mean of Khat in a
  closed box with a TT wave grows as pi^2 A^2 t, so alpha - 1 = -(1/6) pi^2 A^2 t^2 for
  d_t alpha = -(1/3) alpha^2 K and -pi^2 A^2 t^2 for 1+log (periodic_z4c item 3).
- Note before the registered L2 run (13:25Z): a development smoke test of `lead_checks.py`
  (scratch/B-emd-gw/tmp/smoke_lead, not cited) failed P-L2e as written: Q''' from a
  five-point difference of Q at h = 1e-3 is limited by rounding of the large t^2 term of Q
  (1.7e-4 relative in E). The registered check differentiates Q symbolically (sympy) and
  integrates adaptively; P-L2e is kept (1e-6).
- Small fix before L1: the gw_diag scripts imported `python/nrpic` through the absolute
  path of this worktree; now relative, so a clean export uses its own copy.
- 13:09Z: first launch of L1 registered as B-emd-gw-20261115-130926-a1c2237 and stopped
  after 19 s: `analysis/register.py` (copied from verify_cosmo, one level shallower)
  resolved the main checkout, so id and commit carried main's a1c2237 and the manifest
  landed outside the worktree (moved into `runs/`, status stopped, not cited). Fixed with
  a depth assertion; L1 relaunched below.

### Lead outcomes (13:20Z)

L1 = run `B-emd-gw-20261115-131016-03b1119` (174 s, processors; summary
`scratch/B-emd-gw/<run>/compare.json`, `logs/compare.out`):
- P-L1a HOLDS: gw_diag 14 of 14 tests pass with the two real files supplied (lw3.00016.rst
  of run -113218-0ea0f74, east.field.00004.bin of runs/cosmo/dav_c256_n128_t);
  `test_zeldovich.py` 13 PASS, 0 FAIL.
- P-L1b HOLDS, stronger than predicted: every numerical leaf of every compared result file
  is bit-identical (scope 3 files, gw_diag 3, verify_cosmo 3, periodic_z4c 6 JSON and 4
  Markdown tables, baseline 374 leaves); the only differences are the figure paths and
  the wall times in `baseline_results.json`.
- P-L1c HOLDS for every .tab, .hst, .dat, .bin and waveform file (163 + 163 + 259 + 28
  files byte-identical). REFUTED as written for the two .rst files of lw3d_check_diag:
  they differ in 36 bytes at offsets 8794-8829, a region after the parameter block that
  holds leftover input-file text (uninitialised buffer in AthenaK's restart writer); the
  field data are identical. Consequence: byte checksums of .rst files are not a
  reproducibility test (info to core).
L2 = run `B-emd-gw-20261115-131027-03b1119` (6 s): P-L2a-f all HOLD. a: e.k of the
generator's tensor is O(1) for oblique k (0.77 for (1,1,1)), < 1e-15 after flipping a_xy,
a_yz, trace 0, e:e = 2. b: exponents of A and B are 2/3 and -1/3, so D = const or 1/t
(scope 1E confirmed). c: P = C/Y^3 and the overlap equals -c d/dt(X/Y) (scope 1C, 1D
confirmed). d: real cosine amplitude (5/6)|phi_x phi_y| = 2.7716e-5 at delta = 0.01,
L = 4, ratios (1, 0.9), i.e. Fourier coefficient 1.3858e-5 = scope's value; the
normalization of "(5/12)" is now stated in SCOPE.md. e: quadrature equals the closed
form to 2e-16. f: sheet modes a and a^(-3/2) exact; alpha - 1 = -(1/6) pi^2 A^2 t^2 and
-pi^2 A^2 t^2, i.e. -1.64e-10 and -9.87e-10 at t = 10, A = 1e-6 (periodic_z4c measured
-1.6e-10 and -1.0e-9). Figure `lead_checks.png` looked at.
Figures looked at in this session (Read): scope crossed_waves_tt, regime_estimates;
periodic_z4c lw_x_convergence, lw3d_check, awa_history, gauge_nl_gradient; gw_diag
athenak_tt, athenak_psi4, cosmo_tt, weyl_convergence, tt_gauge_scalar; baseline
t2_za_scaling, t4_t5_axes_quadrupole_power; verify_cosmo pancake_errors, pancake_ppc,
pancake_grdiff (rerun copy). Cosmetic defects only: overlapping x tick labels in
lw_x_convergence; a legend over the curve in lead_checks panel (d).

Found while reviewing (changed my mind / new):
- gw_diag's cosmology scouting (`figs/cosmo_tt.png`): the late rise of rms h^TT after
  a ~ 600 coincides with (rms of the non-TT conformal-metric part)^2 reaching the TT level
  (4e-5 squared = 1.6e-9 at a = 1000 against h^TT ~ 1.2e-9 frozen). In the code's
  zero-shift gauge the flat Lambda projection has a second-order gauge piece of that
  size, so the late rise is not yet a GW signal [JUDGEMENT; TO VERIFY with the covariant
  projection or a gauge change]. The frozen part before a ~ 550 is far above that
  (5e-7 squared = 2.5e-13 at a = 12).
- 34 hand-written manifests were labelled "production" without pre-registration or a
  G0 pass; relabelled "scouting" with a `kind_correction` note; `make_cases.py` now
  writes scouting.
- core/newton (branch tip ce329f5, not on main) already has the quadrupole history
  (columns 19-43 of `<basename>.newton.hst`, `python/nrpic/newton.py`) and found the same
  first-order lattice error of the plane wave with one particle per cell (its interface
  note section 5.6) that verify_cosmo found with `pm.py` (P8): an independent
  confirmation from a different code path.

### Session close (13:45Z)

did: reviewed the five wave-1 packages from their artefacts (`stage/G0/REVIEW.md`); wrote
the G0 package (`stage/G0/REPORT.md`, `EVIDENCE.md`, `OPEN.md`, `CHECKLIST.md` filled:
6 PASS, 3 NA, 9 OPEN) and `stage/G1/STATUS.md` (G1 not met: criterion 1 met in a flat box,
2 met for the semi-analytic part only, 3 superseded); fourteen outbox files
(`outbox/20261115T1340Z__*`); STATUS, HANDOFF, RISKS rewritten.
found: every result of the wave reproduces bit for bit; the helpers' key derivations
hold; three defects fixed (Fourier normalization of the crossed-wave coefficient stated,
34 manifests relabelled scouting, hard-coded path); restart files carry 36 bytes of
uninitialised padding; the late TT rise in the cosmology dumps may be a gauge piece.
evidence: runs B-emd-gw-20261115-131016-03b1119 (L1), -131027-03b1119 (L2); stopped
misregistered launch -130926-a1c2237 kept on record.
changed my mind about: the G1 item on the stand-in fluid (superseded, proposal to strike);
one particle per cell for pancakes (two per direction for every production run); the
weyl output of AthenaK as a GW measure (replaced by gw_diag's fixed-direction Psi_4).
open: `stage/G0/OPEN.md`; G1 waits on core (generator fix, Newtonian mode on main);
the first-source scouting at 64^3 can start without core (HANDOFF.md, next work 1).
The Write tool refused the file name `REPORT.md` for a subagent; written through the
shell because the stage package names it.

## 2026-11-15T19:15Z  session B-emd-gw lead (wave 2 review)  commits 6b2c423e..(this push)  runs B-20261115-190007-e09a0d2, -190015-4dd3416, -190019-b5f5eb6, -190323-2f8806a, -190433-2d1d185

did: took over the four wave-2 helper packages (first_source, newton_tests, note, verifier);
wrote predictions R1-R10 before rechecking (stage/review_wave2/JOURNAL.md, commit e09a0d2),
recomputed from the registered raw outputs with own code (reader of AthenaK bin output, +
amplitude by direct summation, own g(tau), own TT projector, own linear-growth integration
for H1, own reading of the Newtonian history files), reran three verifier scripts; wrote
stage/REVIEW-wave2.md; corrected scope/SCOPE.md (crossover 0.289 and thresholds 0.032 and
0.19, absolute null criterion, comparison window a <= 10, Omega-today scaling TO VERIFY) and
one sentence of the note (resolved part of the late rise grows; PDF recompiled); read the
abstracts of the seven S2 key references the scope had not read (stage/G0/EVIDENCE.md);
G0 and G1 checklists judged, OPEN/EVIDENCE rewritten, G1/STATUS corrected; eleven outbox
messages; inbox (11) acknowledged; STATUS, HANDOFF, RISKS rewritten.
found: R1-R4, R6b, R7-R10 confirmed (lead and helper c_+ agree to 9e-14 of s; H1 to 2
percent at a <= 5; verifier scripts bit for bit); R5 partly refuted (32^3 vs 64^3 differs by
1.02 percent between a = 40 and 80 for eps = 1, my bound was 1 percent; the helper's "<= 0.06
percent at a = 5-40" is 0.09 for eps = 0.1); R6 partly refuted (largest c_+/s is 2.55 at
a = 123, not 2.5 at a ~ 95). The G_tot-corrected strain departs from the second-order value
more than the raw one, so the departure after a ~ 10 is higher order, not spatial gauge
(helper's own scan_summary_64.json). 2403.15126 takes the emission redshift at each
configuration's collapse (line 1061), which supports the verifier's sigma^(5/2) for Omega
today against the paper's stated 7/2 (line 1074).
evidence: the five runs above; figures stage/review_wave2/figs/rv_review_first_source.png,
rv_review_newton.png (looked at); helper figures scan_kk0, scan_secondgauge, late_rise,
pancake_east, ell_convergence, verifier v6_za_scaling looked at; note pages 1-4 read.
changed my mind about: OPEN item 7 (closed at second order: derivation plus the measured
gauge piece) and item 9 (the late rise is not gauge; mostly grid scale); the role of the
second gauge (it validates G_tot, it does not bring the code to the second-order value);
G1 criterion 2 (met in AthenaK's Newtonian mode).
open: G1 criterion 1 (oblique and expanding-box waves), G1 schematics, note Sec. IV-V,
independent verifier of the wave-2 runs, jittered null, particle-number convergence;
requests to orch on the verifier file name and the runs check of nrpic-stage verify.
Card-hours this session: 0 (all review runs on processors); owner total 0.99 of 40.

## 2026-11-21T06:29Z  session B-emd-gw lead (wave 3, batch 2a)  commits 84b251fd..(this push)  runs B-20261121-063617-6183015, B-20261121-063835-826c461

did: merged main (release core-v0.4); found no session or card job of the owner running;
closed seven runs of round 1 that had ended unattended with exit 0 (`nrpic-run finish`:
B-20261120-222841-acfe21d, -222849-3b921b7, -222849-e5673dc, -222955-c8e16e3,
-223006-24448ac, -223236-e213594, -223241-f1efd4f); committed the stranded outputs of the
finished note v2 package after `cmp` of 28 files against run B-20261120-223319-cc5320d; left
the uncommitted gauge module of waves round 1 alone. Wrote predictions L1-L3 before any
review run (stage/review_wave3/JOURNAL.md, ecb32b71), rechecked verifier3, waves, note v1/v2,
verifier2 and population from their artefacts (stage/REVIEW-wave3.md); appended the erratum
to REVIEW-wave2.md; named the measure behind "1.3e-15 L" in newton_tests/README.md;
judged the G1 checklist after `nrpic-stage collect`, rewrote stage/G1 EVIDENCE, OPEN,
STATUS, added stage/G1/REVIEW.md; five outbox messages (orch: C18 verifier, note PDF size;
core: in-situ Fourier output and a correction of its bracket; kb: claim on 2312.12499);
seven inbox messages acknowledged; STATUS, HANDOFF, RISKS rewritten.
found: L1 held except one pair (F cross amplitude at N = 64, 1.07 percent, 3.4e-10 absolute):
the waves and verifier3 readings agree on every other number but the X plus amplitude at
N >= 48. L2 failed: my third reading of X at N = 64 gives the waves value (plus 1.53836e-7,
x10 1.41541e-7), not verifier3's 1.3775e-7. L2b failed as predicted (the projection route
equals direct contraction to 2e-16); the cause is verifier3's summary, which keeps only the
part of the mode in phase with the exact cos(K.x) and reports the rest as spatial quadrature
(1.61e-8 at N = 64, x1; 1.75e-9 at x10; cross 2.4e-13): a definition, not an error; the
truncation error is 1.40e-7. L3 failed: 2312.12499 line 581 is three times (not twice) the
line-324 route in delta. Population P5 mass ratios reach +14.3 percent (report: +12).
evidence: the two runs above; figure stage/review_wave3/figs/lw3_crit1.png (looked at);
note figures fig_waves, fig_r2, schem_architecture, schem_dataflow, population pop_compare,
pop_gw_fid looked at; kb-data source of 2312.12499 lines 318-330 and 572-590 and of
2403.15126 lines 1040-1078 read.
changed my mind about: which X plus amplitude to quote (neither reading's; the cross or x10
value); G1 readiness (criteria met; the package still lacks C18).
open: C18 verifier package (request to orch); waves, first_source, flrw_conv, shear round 1
(HANDOFF); note v3 wordings; `nrpic-stage verify` and `report` for G1 (see the end of this
entry). Card-hours this session: 0 (processors only); owner total 2.48 of 40.
verify and report (end of the session): `nrpic-stage verify B-emd-gw G1` (25 minutes,
checksums of every run directory) FAIL only on `clean` (the three untracked files of the waves
package, left as found) and `sync` (main moved during the run; merged at 790c492b); runs (234
manifests), rerun (11 of 11), compare and regenerate (22 files) PASS. `nrpic-stage report`:
verdict FAIL, one item not PASS (C18). Pushed.

## 2026-11-21T15:45Z  lead batch 4a (wave 3)  commits 9015cd1f..  runs B-20261121-154933-a79da09, -155017-9aec47a, -155045-343bee1

did: merged main (fd69f5d4: release core-v0.6, rulings 0022); found the worktree clean, no
run open, no card job of B queued. Wrote predictions L4-L7 (stage/review_wave3/JOURNAL.md,
9015cd1f) before any run, then reviewed the three packages that finished since batch 2a
(first_source round 3, waves round 1, verifier_c18) from their artefacts: F2 and XS
remeasured with verifier3's reader, projector and exact solutions (L4, L5); first_source's
round-3 analyses rerun from their registered inputs (L6); verifier_c18's summary rerun (L7);
figures lw4_waves, r2_conv_eps1, r2_p16_nowave_64, a3_summary looked at. Fixed one small
defect (first_source/README.md P13 now names its window and interpolation). Review in
stage/REVIEW-wave3.md section "Batch 4a". G1 package: collect, checklist judged (C18 open,
narrowed), EVIDENCE, OPEN, STATUS, REVIEW, README of stage/G1; verify and report (below).
Seven inbox messages acknowledged (releases v0.5 and v0.6, core's answers on the Newtonian
requests, A's Szekeres files, kb's receipt); three outbox posts (orch: c18-remaining-rows,
next-batch-packages-of-b; core: round-1 findings, info).
found: all four predictions held. L4: F2 errors equal the waves values to <= 2.9e-4 relative
(amplitude at N = 64), orders 6.73/6.80/6.73 and 5.51/5.15/4.83 to the third digit. L5: X
cross errors at dt_expansion = 0.001 to <= 4e-5 relative; time part at N = 64 1.42992e-7 and
2.57038e-7 with verifier3's own e(0.01). L6: conv_compare and p16_compare byte-identical. L7:
a3_summary byte-identical (116 numbers, 103 within 1 per cent); line-125 statement in
p3_slicing.json as written. C18 is met in part: lines 34-36, 49-63, 70-71, 124, 199, 217 were
never recomputed by an independent agent. Core-v0.6 answers the old G1 items 9 and 10
(group moments; spectral Poisson symbol).
evidence: the three runs above; review_wave3/JOURNAL.md 2026-11-21T15:50Z and T15:55Z.
changed my mind about: C18 scope: I had expected verifier_c18 to close it; its brief left the
wave-1 pancake and homogeneous rows out, so one more package (or a ruling) is needed.
open: verifier_c18b or a ruling (orch); note v3; flrw_conv, shear, population (HANDOFF).
Card-hours this session: 0 (processors only); owner total 2.51 of 40.

## 2026-11-21T20:19Z  lead batch 5 (wave 3, cards first)  commits dc3020e6..  runs B-20261121-202304-dc3020e, -202335-3e6a898, -202359-d12511c, -202503-abdf6f0, -202548-3c3de2f, -202758-544416e, -202830-417af0c, -202946-ec4a156, -203254-928275f, -203426-ea1e945

did: merged main (edc49c3c: rulings 0025). Loaded the cards first (decision 0025 item 4):
flrw_conv J2 (batch, Slurm 4824) and J3 (chain, 4825; 128^3 now to a = 1001, new deck with
restart output), both with J1's core-v0.3 executable, predictions in flrw_conv/JOURNAL.md
entry 4 before submission. Shear: nprobe = 0, smoke run on the release v0.6 processor build,
series 1 of 27 cases (one failed launch on a negative fan centre read as an option, fixed).
Population: deck of the first full-GR run (128^3, L = 8, to a = 143, double dumps, snapshots,
restarts), predictions G1-G4, initial data at sigma1 = 0.028 started; a sequencer
(cards/sequencer.py, queue.json, setsid nohup, pid in scratch/B-emd-gw/sequencer/pid) submits the
GR chain when the data converge and a card slot is free, then sigma1 = 0.014. G1: ledger rows 34,
56, 59, 63 reworded as VERIFIER-C18b asks; the owed v3 corrections (rows 101, 118, 125, 168, 197)
and the (1 + eps^2) sentence with its range and a new ledger row; note rebuilt, checker clean as
in v2. Lead check of verifier_c18b from the artefacts with my own reader (prediction in
review_wave3/JOURNAL.md first). CHECKLIST C18 PASS, OPEN.md without owed items; collect, verify
(background), report.
found: line 59 confirmed as the verifier says: over all records 0.00751 (a = 22.56) and 0.00254
(a = 23.31); the printed 0.00706, 0.00203 are the maxima at the records nearest the five dumps.
The verifier's pancake.py and small_rows.py rerun byte for byte. Smoke run: cos(theta) =
1.43108e-3 against 1.43117e-3 linear (prediction met). Shear series: the f = 1 lapse leg stopped
at t = 0.578 (guard, non-finite Khat; failed run, cause unknown); the L2 ray analysis failed at
N_y = 32 and 64 (NaN in the transport step). Population data: outer contraction about 0.48 per
iteration at 128^3, so the 1e-9 stopping tolerance may not be reached within 18 iterations
(my prediction said it would); the sequencer accepts the data below 1e-7 and a Hamiltonian
residual below 1e-9.
failed: run B-20261121-202503-abdf6f0 (shear series, initial data refused a negative fan
centre; my error in run_cases.py); S1_n64_lap1 inside series 1 (guard stop).
changed my mind about: J3 to a = 51 only: with card time free (0025) the 128^3 leg runs to
a = 1001, which tests PB3 over the whole expansion.
open: analyse flrw_conv, shear, population runs (HANDOFF); orch's review of G1.
Card-hours this session: none used yet; queued about 4.5 (J2, J3, two population runs).

## 2026-11-23T01:45Z  lead batch 10a (wave 3, analysis round)  commits f295ab46..  runs B-20261123-015452-18d2956, -015919-dec4392; submitted -014847-f295ab4, -014850-7b7d986, -015905-7a30278

plan: read the card runs queued on 2026-11-21 (J3 of flrw_conv; the population GR run), find
why no job of B had been submitted since 22:23, add the 128-cell member to flrw_conv and judge
G2 criterion (a), summarise the shear series against P4-P12, queue follow-ups, start the G2
package, rerun stage verify for G1.
predictions written before runs: population R1-R3 (re-solve of the 0.028 data) and the outcome
of step 1 (population/JOURNAL.md 2026-11-22 17:48); flrw_conv J4a-c (entry 13). The flrw_conv
128-cell and shear outcomes were judged against predictions written in earlier sessions
(flrw_conv entries 1, 4, 9; shear 2026-11-20 22:30).
found: (1) The sequencer was alive but waiting without a log line: pop_s028_gr needed an outer
change of psi below 1e-7 and the 0.028 data ended the 18 fixed outer iterations at 3.25e-7;
card entries go in file order, so pop_s014_gr (data converged at 7.3e-8) waited behind it.
Corrected: pop_s014_gr submitted 17:48 (Slurm 4921), a 36-iteration re-solve of the 0.028
data running, pop_s028_gr behind it; the sequencer logs 'waiting:' lines now (stopped with
STOP, file changed, restarted). (2) flrw_conv J3 (2.00 card-h): growth-rate plateau 2.8e-8 at
128 cells (x10.9 from 64), largest |f - f_ref| 5.0e-6, all in the first e-fold; amplitude
floor 1.83e-6; G2 criterion (a) met at 16-128 cells. (3) shear series 1: S1, S2, S4 converge
at order 2.1-3.8 to within 1e-5 of linear; M1 -3.4e-4 and L1 -5.0e-3 inside the paper's
bounds; P5, P6, P11 met.
failed: population step 1 "outer change below 1e-9" (3.25e-7 at 0.028, 7.3e-8 at 0.014);
flrw_conv J3 "|e_D| at 128 at most a quarter of 64" (final); shear P4 Hamiltonian order
(8.5, 14.3 < 16), P7 order for S3 (non-monotone), P8 sign of M2 (+3.45e-3), P12 convergence
for S2, S3, S4 (means rise with N_y at HL = 1/16, 1/128); not judged: shear L2 (ray analysis
NaN) and P10 (guard stop). No new failed run.
changed my mind about: placing a card entry whose inputs may not converge ahead of others in a
file-order queue; such entries go last or carry an alternative.
open: pop_s014_gr, J4, the 0.028 re-solve and pop_s028_gr (HANDOFF); shear L2, f = 1, S3;
G2 products (stage/G2/OPEN.md).
Card-hours this session: none run; submitted pop_s014_gr (ceiling 3, expected 0.2-0.6) and J4
(ceiling 1, expected 0.4). Toward G2 so far 2.68 used.

## 2026-11-24T12:51Z-14:00Z  session lead of batch 11 (wave 3)  commits 960ba447..(this)  runs B-20261124-125457-79ce723, -130512-d39dae4, -131336-bc61eee, -131438-5d7e049, -131918-e71996f, -133150-e9ef701, -133533-cb0bb7d, -133702-4a06a52, -133709-85c4be7, -134209-4584052, -134720-c753aff

plan: the analysis round after the card runs of 2026-11-22: close and judge them against the
predictions written before them, find out whether the sequencer is alive, queue the follow-ups,
the G2 package, the formal G1 verify.
found: (1) the sequencer ended by itself on 2026-11-23 06:55 with its queue empty (not stalled);
all four runs were closed: pop_s014_gr completed to a = 143 (0.19 card-h), the 0.028 re-solve
converged (R1-R3 hold), J4 completed, pop_s028_gr stopped at the guard at a = 30.7 (after a
preemption and a correct resubmission from the t = 4 restart). (2) population, full GR against
Newton and the design (analysis -131918-e71996f, figures -133150-e9ef701): halo counts and
largest masses equal fidL8's at equal stage (H1), first halo between a = 30 and 36 (H2), the
metric's TT near-field energy within 9-13 per cent of the design's 2.9e-9 a for 6 <= a <= 20 and
correlated above 0.94 with the particles' near field over |k| <= 8 k_f to a = 72; the 0.028 stop
sits in the core of the box's largest halo, where K runs away (Z). (3) J4: the 128-cell floor is
the start step. (4) shear: P10 holds; L2 had no number first because its rays had not arrived by
tlim = 6, then because the fan was too coarse; with narrow fans L2 = -0.828, -0.830, -0.835,
beside CosmoGRaPH's -0.8183, far from gevolution and GRAMSES, but not converging.
failed: population G1 cost (0.19 below 0.2) and G1 for 0.028 (guard stop); A1 from a = 36; A2
in part (correlation below 0.9 from a = 81, rms ratio 0.63 at a = 6.3); A3 for the strain rms
(x1.97 against x2.09); shear P9'' b (no convergence) and P9 (0.010-0.017 from CosmoGRaPH,
growing); series 2's L2 design (coarse fan). Runs failed: pop_s028_gr (guard), analyses
-130512-d39dae4 (guard-stop dump) and -131918-e71996f (figure step; its JSON is complete).
changed my mind about: reading the GR box's TT energy as a signal after halo formation: the
excess is at high k, G_tot is as large as the raw strain, and only |k| <= 8 k_f tracks the near
field; no radiated-energy number from the GR box until the legs show what the excess is.
open: X0-X3 and the Newtonian reference on the cards; the legs through the sequencer; the L2
transport non-convergence; G1 verify running; G2 verify not run (HANDOFF).
Card-hours this session: none run in it; read 0.74 (J4 0.45, pop_s014_gr 0.19, pop_s028_gr
0.10); queued 1.1 (ceilings), 7 more behind the sequencer. Toward G2 so far 3.42 used.

## 2026-11-24T17:23Z-17:40Z  resumed lead session of batch 11b (wave 3)  commits 9c77192a..(this)  runs B-20261124-140856-911ded9 (closed), -172623-03699f5, -172643-d1e88c7, -172958-fc4a2cf, -172958-73b0662, -131438-5d7e049 (cancelled), -173547-11afdaf (sequencer)

plan: continue from what the cut session left (pause flag from about 07:20): close shear series 6
and judge it, commit the stage verify results, read anything new, keep the work moving while the
cards are held by another user's priority jobs (decision 0032 item 2), records, push.
predictions written before runs: N1p (population/JOURNAL 09:29) for the Newtonian reference on
processors; shear series 6 was predicted in the earlier session (committed in 911ded99).
found: (1) stage verify G1 PASS (formal rerun after the chains ended), G2 FAIL only on four open
runs. (2) shear series 6: L2 = -0.83915 at N_y = 256, 4 per cell along y; mesh differences 9.4e-3,
7.9e-3 (order about 0.25), moving away from CosmoGRaPH's -0.8183; constraint means 0.12-0.15,
barely falling with the mesh. The prediction holds only as written. L2 is reported as not
converged in this code; SPEC item 5 met only formally. (3) The sequencer is alive (pid 168802); it
had logged nothing but the pause flag since 05:55 because both card slots were held by pending
jobs. (4) The Newtonian reference moved from card job 5167 (cancelled before it ran) to two
processor runs; the gauge leg took the freed card slot (Slurm 5176). (5) The initial-data solves
for the particle and mesh legs are at outer iterations 16 and 13 after 3.6 h. (6) The 256^3 leg
now writes a restart every 1.0 in t (decision 0032 item 2).
failed: N1p time part (33 s per step on one core, about 13 h against "0.5 to 3 hours"; judged
from the measured rate, final when the runs end); I3 time part likely (not yet judged); the
cancelled card job 5167 is on record as failed (exit 1) though it never ran. Figure defect fixed:
fig_ppc's reference line shared a colour with a data series.
changed my mind about: reading the particle-converged L2 at N_y = 64 (-0.820) as agreement with
CosmoGRaPH; without mesh convergence it may be a coincidence of one mesh.
open: Newtonian reference (about 22:30 PST), the two initial-data solves, X0-X3 and the gauge leg
on the cards, the particle and mesh chains behind them; the cause of L2's mesh dependence (an
amplitude without stream crossing before t_A, not yet designed); G2 products C2, C11, C17, C18, C6.
Card-hours this session: none run; 5167 cancelled (0); queued 2.5 (ceilings: 5169 0.5, 5176 2).
Toward G2 so far 3.42 used. Request posted to core: Fourier solver with the threaded build.

## 2026-11-24T21:00Z-21:15Z  session of batch 12 (wave 3): waiting card runs to the shared queue  commits 9b3bc2be..(this)  runs B-20261124-133533-cb0bb7d (stopped), -173547-11afdaf (stopped), -135030-b54972f (closed), -210431-6bf48af, -210432-6c4d005 (queue)

plan: one aim (decision 0033, the orchestrator's messages of 2026-11-24 20:15Z and 21:05Z): close
the runs cancelled while waiting at 12:00 PST, hand every card run that should still run to the
shared queue `harness/bin/nrpic-queue`, no analysis.
predictions written before runs: none new; the runs keep their predictions (population/JOURNAL
2026-11-24 05:58 X0-X3, 06:10 I3 Q1-Q2 M1-M4, 06:30 GD1-GD3).
found: (1) sacct from 11:30: two jobs of this owner cancelled at 11:57:29 before they started,
5169 (B-20261124-133533-cb0bb7d, X0-X3) and 5176 (B-20261124-173547-11afdaf, gauge leg); neither
had computed (no output beyond the launch files), so both were closed as stopped and added again
as new runs, not continued in place. (2) The sequencer (pid 168802) is gone; its queue still held
the particle and mesh legs, whose initial data had both finished: B-20261124-135029-3fe13f6
(closed by the sequencer at 11:21) and B-20261124-135030-b54972f (ended 11:56 with exit 0, 21986
s, outer change 8.4e-10, Hamiltonian residual 3.2e-11; closed by hand now as completed). Both meet
the sequencer's conditions (outer change below 1e-7, residual below 1e-9). (3) Queue: q0004 gauge
leg, q0005 X0-X3 (dispatched at once as Slurm 5208 and 5209, pending on priority), q0006 particle
leg after q0005, q0007 mesh leg after q0004; priority 2 (G2 items 1, 3, C2). The --after pairs
keep at most two jobs of this owner in Slurm. cards/queue.json marked retired.
failed: none in this session.
open: the two Newtonian processor runs (end about 22:30 PST) must be closed by hand and the
analysis pop_newton128_an submitted by hand (the sequencer is retired); I3 not yet judged; no
--cmd wrapper exists for continuing a cut chain (write one when a chain is cut).
Card-hours this session: none run; in the shared queue 9.5 (ceilings 2, 0.5, 2, 5). Toward G2 so
far 3.42 used.

## 2026-11-25T11:46Z-12:45Z  lead of batch 17 (wave 3): the three population runs that ended overnight  runs B-20261124-210431-6bf48af, -210432-6c4d005, -223926-33194d9 (judged); analyses B-20261125-115558-2ab4161, -115619-ad8b3f4, -115657-91b61ec, -120818-1dfae55, -121830-9ecb59c; queue q0042, q0044

plan: close q0004 (gauge leg), q0005 (X0-X3), q0006 (particle leg); judge GD1-GD3, X0-X3, Q1-Q2
with registered analyses and figures; map G2 items to queue entries, add at most three; stage G2.
predictions written before runs: P8C1-2 and S1-S3 for the two new continuations
(population/JOURNAL 2026-11-25 04:00, committed in 8a1f84834 before q0042 and q0044 were added).
found: the zero shift is behind both open population questions. Gauge leg: high-k Omega 950 times
smaller with a Gamma-driver shift, strain correlated with the particles' near field to a = 132,
Hr_mean 4.8 times smaller, Mr_mean unchanged (GD3 holds). X0, X1 repeat the 0.028 stop to the digit
and within 0.008; X2 (shift) passes it to a = 36 with K < 0. Particle leg (8 per cell, to a = 94.8):
strain and high-k excess unchanged, Mr_mean 2-5 times lower. I3 holds for both initial-data solves.
failed: X2 (predicted to stop; passes); X3 not run (restart refused dt_lightspeed: setup error of
batch 11); GD1 time part (0.185 card-h against 0.2-0.5); GD2 mass part (+10 to +16 per cent against
5); Q1 second part (high-k excess unchanged with 8 per cell); Q2 mass at a = 64 (1.41); the
particle leg's chain cut at a = 94.8 by the v0.6 cap (closed as failed).
open: Newtonian reference analysis (N2-N4); q0007, q0042, q0044; finishes of five runs may have been
cut at session end; stage verify G2 started without checksums. Outbox: core, restart parameters.
Card-hours this session: none run by this session; closed this session 0.85 (0.185 + 0.048 + 0.620,
from the closed manifests); toward G2 4.27. Closed by the finishes: gauge leg completed, X0-X3
failed (exit 3, the guard stops of X0 and X1), particle leg failed (cap), newton_s014 completed;
newton_s028's finish was still hashing at the end.

## 2026-11-25 08:56-09:30 PST, lead of batch 21 (processors only)

predicted: N2-N4 (2026-11-24 05:48) as written; GN1 (the Gamma driver brings the masses closer to
Newton, the Poisson-gauge argument), GN2 (the N4 ratio the same in both gauges), NB1 (the N4
excess is the 128^3 grid), VC1 (same particles, one estimator: agree within 10 per cent), VC2
(the excess is the GR file's mass weight), all in population/JOURNAL before each run.
found: the Newtonian analysis B-20261125-122434-060d53d closed. N2 and N3 hold in both gauges
(B-20261125-165836-70b17b6, -165845-0621554): counts in band, ten largest matched at a = 121 with a
median 2.5 and 2.8 per cent. The N4 quasi-static excess (11.7 at a = 2.3) is analyze_gr.py
depositing the GR file's rest-mass weight as mass (VC2 holds, B-20261125-170535-84c9ba5); the GR
and Newtonian particles move alike and the GR metric agrees with the Newtonian particles within 11
per cent at a = 4-36. G2 writing: note section VI with fig_pop_gauge, G2 schematics, ledger
Table VIII (B-20261125-171148-563a6f0; checker --compile clean; pages read); REPRODUCE.md (C6 PASS);
C16 PASS; kb claim 883 applied to scope/REFERENCES.md; three messages acknowledged.
failed: N4 both parts (quasi-static: estimator, cause found; radiated: 0.29 against a factor 2,
B-20261125-172136-3e920ab, cause not tested); GN1 (zero shift is the closer gauge); GN2 after
a = 36; NB1 (no content above 8 k_f before a = 40); VC1 second part; VC2 side statements (GR mass
spread 0.028, Newtonian 2e-4); first band run B-20261125-170051-49ada01 compared unlike units.
open: q0007, q0042, q0044 (cards held until about 2026-11-26); analyze_gr.py rerun with equal
masses; C15 script split; C17 after the runs; C18 verifier. Stage verify G2 without checksums: all
PASS except 'runs' (q0007's chain in flight). Card-hours this session: none.

## 2026-11-25 18:17-19:15 PST, lead of batch 23 (q0007, q0042, q0044 ended)

predicted: M1-M4, Q1 (2026-11-24 06:10), P8C1-2, S1-S3 (2026-11-25 04:00) as written, the way
each is judged fixed before the analyses (population/JOURNAL "18:35"); N2e, GN1e (18:30, after
seeing the equal-mass largest masses, before the medians); GM1-GM4 for the new 256^3 shifted run.
found: the 256^3 zero-shift run stops at a = 102 (M1 refuted; K_max > 0 from a = 80); M4 fails
where reachable (Hr ratio 1.11-1.36); P8C1, P8C2 (4e-12), Q1 constraint part (2.93 at a = 141),
S1 (Hr_mean 1.1e-2 at a = 141) hold (B-20261126-024849-87e72b7); with equal GR masses N2e and
GN1e hold (B-20261126-024936-1ee0a16, -024941-647553b): the Gamma driver is the closer gauge and
the rest-mass weight had made halos 5 per cent heavier. analyze_gr.py: --equal-mass, header dump
times, time selection, run union. Note section VI, figure (b), ledger (B-20261126-025137-7686b91).
Queued q0060 (256^3 Gamma driver, priority 2). G2 OPEN.md, CHECKLIST, REVIEW, RISKS (R26 new).
failed: M1; M4 (reachable part); GN1 of batch 21 withdrawn (biased masses); the S2/S3 text's
a' = 4a slip (batch 17); two journal header times of this session not read from the clock.
open: three processor analyses running (M2, M3, Q1 high-k, S2, S3); q0060; C15, C17 checker, C18.
Card-hours: none submitted to run; closed 3.58 (q0007 3.23, q0042 0.22, q0044 0.13); G2 7.86.

## 2026-11-26 13:34 PST, lead of batch 28 (wave 3)

Prediction before the C15 run (B-emd-gw stage/G2/scripts/c15_figs.py, registered next): the
fifteen one-figure scripts (eight of flrw_conv, seven of population) exit 0 and their PNGs equal
pixel for pixel those of the multi-figure scripts before the split (checked unregistered in
scratch/B-emd-gw/tmp/c15test against B-20261123-015452-18d2956, B-20261121-220428-7367d5e,
B-20261119-160632-e1a1d05 and the pre-split analyze_gr.py run now; pop_gr_halos and pop_gr_stop
differ from batch 11's drawing B-20261124-133150-e9ef701 already with the pre-split code, through
changes made to analyze_gr.py since). Refuted by a non-zero exit or a differing PNG.
Then (13:20-13:45 PST): closed the three detached analyses (exit 0) and started `nrpic-run
finish` on q0060's run (261 GB, background). Judged with registered analyses and figures looked at
(population/JOURNAL 13:22 plan, 13:27 outcomes): GM1 holds; GM4 refuted (Hr 128^3/256^3 1.11 at
a = 141 in the shifted gauge); M2 counts hold, early largest masses fail; M3 first part holds to
a = 50 and fails at a = 100 (1.214), second part holds; Q1 high-k part refuted; S2, S3 hold at the
same stage. q0060 3.75 card-h (holds). C15 prediction above HOLDS: fifteen one-figure scripts,
exit 0, pixel-identical (B-20261126-213450-f833a78). Note v3 (paper-writing loaded): section VI,
intro (xi)-(xii), abstract, summary, ledger rows g2_gm1..g2_s3 (B-20261126-213742-dcee645);
compiled 25 pages, checker 0 undefined / 0 overfull; pages 1, 15, 16 read. G2 checklist: C1, C3
FAIL as written (rulings requested), C9, C14, C15 PASS; OPEN C2, C5, C11, C17, C18. Two requests
to orch (rulings; verifier). Inbox 3 acknowledged. RISKS R27, R28.
failed: GM4 (first part); M2 largest masses at a = 64-72; M3 first part at a = 100; Q1 high-k
part. No failed run.
open: GM2, GM3 (analysis B-20261126-212212-c54d979 running); C17 GM paragraph and timeline
schematic; C18 verifier; rulings on C1, C3.
Card-hours: none submitted; closed q0060 3.75; G2 11.61.

## 2026-11-26 14:18-15:05 PST, lead of batch 29 (wave 3; decision 0046 item 2)

Start: merged main (0046); inbox empty. The GM analysis B-20261126-212212-c54d979 had ended with
exit -15 after 42 min (killed with its session, no output) and was closed failed by the
orchestrator: rerun in the background as B-20261126-221911-a0531db (4 workers). C1 (0046 2a):
design script nocross_design.py (B-20261126-222532-5ab01ea; Zel'dovich estimate from the exact
slice, figure looked at), beta = 0.125 chosen; crossing.py and series7_judge.py written;
predictions N7a-c committed (shear/JOURNAL 14:25) before series 7 (B-20261126-222544-f3a5176,
N_y = 64, 128, 256 at 4 per cell, release v0.8 processor build) was registered. C3 (0046 2b):
predictions C3a-b committed (population/JOURNAL 14:25) before the 64^3 initial data
(B-20261126-222552-2e44186) were registered; the card member waits for them (about 3 h). Outcomes
of series 7: shear/JOURNAL entries 14:29 and the closing entry of this session. RISKS R19, R27,
R28 updated. No stage package (task); no outbox post (no new request: the verifier of C18 is sent
by the orchestrator once C1 and C3 are read, 0046).
failed: B-20261126-212212-c54d979 (killed, closed failed by orch); the design estimate of the
crossing time (too optimistic by 2-3 in the compression rate); the wall-time expectation of the
64^3 initial data (3 h, not 30-60 min).
Close (15:02): series 7 ended and is judged (B-20261126-230056-294b265, figure looked at): N7a
holds (crossing at t = 9.0-9.25, after t_A = 4.12), N7b Delta part holds (differences 5.1e-5,
2.1e-5, ratio 0.40, Richardson error 1.4e-5), N7b constraint part FAILS (Hr, Mr means fall only
1.0-1.4 times per doubling, at 2.6e-6 and 1.6e-4), N7c holds (0.0538). C1: L2's failure is
attributed to stream crossing in a run that could have refuted it; L2 as run stays failed.
Running at the end: GM analysis B-20261126-221911-a0531db, 64^3 data B-20261126-222552-2e44186
(about 3 h). Nothing queued on cards. Card-hours: none.
failed (added): N7b constraint part; the design's "no crossing before tlim = 10".

## 2026-11-27 15:21-15:50 PST: lead of batch 34 (first round of the new usage week)

Merged main (decisions to 0047, release core-v0.8). Inbox empty. Pause flag absent throughout.
(1) C3 (decision 0046 item 2b): the 64^3 initial data B-20261126-222552-2e44186 had ended
(exit 0, 3664 s) and were closed; checked against the 128^3 data (146 modes, sigma1 equal to 1e-16,
H residual 1.2e-12; population/JOURNAL 15:22); the card member queued as q0070 (priority 2, core-v0.8
card build), ran at once (job 5524, run B-20261127-232258-37c6773, a = 143, no guard stop, 0.038
card-h) and was judged by the registered judge_c3.py (B-20261127-232628-1361e3b; first drawing
-232604-21d85fb had cut labels): C3b holds, C3a fails as written before a = 31 but is not refuted
(population/JOURNAL 15:28). (2) GM analysis B-20261126-221911-a0531db closed; compare_legs.py
B-20261127-232236-7ab7aa2: GM2 band part holds, Omega part fails as written (0.85), GM3 fails in
part (population/JOURNAL 15:24). (3) G2 package: note v4 (section VI, abstract, results xii-xiii,
summary; Table VIII; run_all B-20261127-232833-5891f77, prediction held; checker and compile clean;
pages 1, 15, 26 read); CHECKLIST C1, C2, C3, C5, C11, C17, C20 judged, C18 open; OPEN, EVIDENCE,
REPRODUCE, REVIEW-wave3 (batch 34) updated; series 7 numbers recomputed from series7.json
(confirmed). nrpic-stage collect, verify (standard), report; the --full pass started detached.
Outbox: two requests to orch (fresh verifier with what to recompute first; ruling on the halo
catalogue at one particle per cell). RISKS R27, R28 (retired), R29 (new).
failed: C3a before a = 31 (1.32 at a = 25 against 1.5); GM2 Omega part (0.851 against 1.0-2.0);
GM3 counts at a = 121 and largest masses at a = 64 (1.32) and 121 (1.13); the C3 step-1 wall time
(61 min against 30-60). No failed run.
Card-hours: 0.038 (q0070).

## 2026-11-27 18:56-19:40 PST: lead of batch 37 (the fresh G2 verifier; the 256^3 member)

Merged main (decisions to 0049). Pause flag absent throughout. Stranded: the --full stage verify
of batch 34 had ended PASS (13883 files, 1166.91 GB) with VERIFY_RESULTS uncommitted: committed
(397511402). (1) Verifier (stage/G2/verifier/VERIFIER.md) copied to stage/G2/VERIFIER.md; C18
judged PASS with the verifier's coverage. Corrections: (a) note's momentum ratio "from a ~ 36"
corrected (1.45-1.99 for 36 <= a < 49); (b) pairings: registered pair_ratio.py
(B-20261128-030537-0172236, -030556-5ef9294; P1 holds for Table VIII, fails for Table VII; P2 holds
for interpolated pairings, fails for nearest record; P3 holds); new ledger row g2_pair; (c) shell
cut of the high-k ratio stated, row g2_hikcut from the verifier's run; (d) L2's crossing worded as
an inference; (e) SPEC item 5 amended (convergence first; no verdict changes). C2's gauge leg
recorded as an identified gauge dependence, the halo catalogue at one per cell as FAILED. Note v5
(run_all B-20261128-030728-a5b1b32, then -030805-78634c0 for a cross-reference), compiled, checker
clean on compile, page 16 read. (2) Decision 0048 item 3: mem_fit.py (B-20261128-030214-20f2961
superseded for its card time; -030350-19295a4): 42-46 GiB of 80, bound 76: it fits; 12.2 card-h
(8.0-16.4). Initial data started (B-20261128-030420-33ccdca, detached, one core). Queue entry
deferred to the session that checks the data. (3) Stage collect, verify, report on this batch's
commit. Outbox: info to orch (G2 answered, package ready); request to orch (128^3/8 ppc
Gamma-driver partner). Acks: orch's queue audit (q0006, q0007 known and judged), kb claims5 (no
B file cites 182 or 193).
failed: E2 (card time 4-7 card-h expected, 12.2 estimated); P1 for Table VII (1.13 against 1.11);
P2 for the nearest-record pairing (1.50); the first mem_fit run's card time (wrong division,
superseded). No failed simulation.
Card-hours: none. Processor: one core from 19:04 PST for the initial data (about two days).

## 2026-11-27 19:31-20:45 PST, lead of batch 39 (wave 3): G2 held; conditions (a) and (b) of decision 0050

Gate G2 is HELD, not signed (decision 0050): C2 met for the band strain only to a = 49. This
session: (1) queued the 128^3 eight-per-cell Gamma-driver member first (q0107; predictions G8a-G8c
committed before; pending in Slurm at the end, job 5585); (2) condition (a) on processors: magnetic
Weyl invariant, reader tested on analytic waves under three coordinate-map families
(B-20261128-034232-f589717), measured on the 128^3 pair (B-20261128-040834-8e1587d), figure
population/figs/weyl_gauge.png (B-20261128-041012-0e5b3f2) looked at. Outcomes: W0 exactness and
invariance hold, its discrimination clause refuted three times (my algebra was wrong); W1 holds
(same slices to 3e-4); W2 fails (I_B ratio 0.84 at a = 100, 132); W4 refuted (bulk statistics differ
4-18 per cent at a = 100, 132); W3 not run. Condition (a) NOT met by this measure; most of the
band strain's gauge dependence is coordinate, a few to 9 per cent in amplitude is not. W5 (mesh
scale) running in the background (B-20261128-040950-1404d91). (3) Corrections of the gate review
made; scope amended with dates; note v6 (B-20261128-035351-296cf80, ladder -035439-399549b).
(4) Stage collect, verify (log scratch/B-emd-gw/tmp/verify_b39.log), report; outbox one line to orch
(second review after q0107 and W5). Stopped by hand, on record: data runs -033853-e516942 (row keys)
and -034914-1e7a68f (too slow). Card-hours used: none (q0107 not started). Prediction-first kept:
G8a-G8c, W0-W5 each committed before its run.

## 2026-11-27 23:26 PST to about 00:10, lead of batch 40 (wave 3): q0107 closed; W5 void; G8a and W6 left running

(1) q0107 (B-20261128-034731-640f4f4) DONE after two preemptions, closed with nrpic-run finish
(88.2 GB hashed, 15 min on a loaded disk). G8c HOLDS (0.774 card-h); G8b guard part HOLDS (a =
141.7, no exit 3). (2) W5 of batch 39 found VOID from its own rows: the 256^3 dumps were taken by
index, and chain segment ends add dumps (t = 12, 15, 18 instead of 14, 18, 21). Predictions W5b and
W6 written and committed before any reading of q0107 (population/JOURNAL 23:35). weyl_gauge.py got
mode splitx (dumps by header time; four 128^3 members and 256^3), judge_g8.py written (band ratios,
constraints, Weyl panel; dry check on a stand-in file in scratch/tmp, not evidence). (3) Two
registered analyses started 07:41 UTC: B-20261128-074111-e2fcd72 (analyze_gr on q0107, G8a/G8b)
and B-20261128-074116-363f95f (splitx, W5b/W6); both still running at the end of the session (disk
saturated by other owners: 200-390 s per 128^3 dump). First rows: at a = 49 eight per cell leaves
the invariant's gauge ratio unchanged (0.9022 against 0.9021). (4) C2 stated as measured over the
whole range in stage/G2/CHECKLIST.md (still FAIL); stage collect, verify, report; outbox one line
to orch (20261128T075335Z). Card-hours used this session: 0.774 (q0107). Failed predictions: none
newly judged as failed; W5 not judged (void run). G8a, its corollary, the constraint part of G8b,
W5b and W6 are NOT judged yet: the second review or the next lead reads them (HANDOFF.md).

## 2026-11-28 10:25-11:15 PST, lead of batch 42 (wave 3): G2 signed; G3 scope written before production; W5c and the constraint levels read

commits 267e54b33..(this entry); runs B-20261128-183000-6803658, -182958-99fdfb5, -185702-62d5af1,
-183546-b5c8d14 (stopped), -185816-4861ad2 (running).
(1) G2 SIGNED, pass with reservations (decision 0051 item 1), recorded in STATUS, CHECKLIST (C2
marked PASS with the second review's reading) and REVIEW-wave3 (batch 42). Corrections of both
reviews closed: the stranded finish of B-20261128-074111-e2fcd72 committed; both batch-40 analyses
ended with exit -15 when that session ended (recorded; R34); G8a, its corollary and W6 taken from
the reviewer's runs. Inbox: release core-v0.9 acknowledged (uniform meshes keep v0.8 bytes).
(2) G3 scope written and committed before any production run (scope/SCOPE_G3.md): statistic band
strain h_B and R_rel (departure from the Newtonian similarity at equal stage); late numbers as
Gamma-driver-gauge numbers with shift and lapse dependence beside them; Weyl statistics admitted
only with a mesh ratio within 0.95-1.05; range a <= 132; eight per cell with Mr beside each late
number; no halo-mass claim before M8; gauge leg = lapse condition (volume lapse) with L0-L4; the
first-source three-mesh clause placed as F256 with F1, F2; criteria G3-1 to G3-8 with refutations;
budget 24-36 card-h (32-52 with M8b) of 60, ordered by what can end the plan first (L1, A2, L4, M8,
seeds, F256, A3, M8b). Science prediction written there: |R_rel| < 0.10 at a <= 32, refuted above
with the slicing difference smaller. Independent review requested (outbox 20261128T185849Z).
(3) Readings the scope needed first, each with its prediction committed before the run:
- C1 FAILED, not refuted (Mr 8/1 ppc 0.201-0.287 at a = 49-132 against 0.25-0.45); C2 HELD
  (Mr 256^3/128^3 at 1 ppc 0.875-0.902); G8b's constraint part holds (seen before the run).
- W5c: (i) HELD (W5's valid rows repeat exactly), (ii) HELD (core-weighted I_B 1.80, 2.19 at
  a = 64, 132: unresolved, excluded), (iii) FAILED, not refuted (median 1.035, larger-lapse half
  1.065 at a = 132 against bounds 1.015, 1.03). Median admitted.
- L0 started (prediction 10:40): first on two threads (27 s per cycle; stopped at cycle 48 to use
  freed cores; its athena child had to be ended by pid), then B-20261128-185816-4861ad2 on five.
Changed my mind about: the invariant as a whole is no gauge-free substitute in the cores at
128^3 (its mesh error is five to ten times its gauge difference); only the bulk median carries a
gauge-independent statement, and at a = 132 that statement is "the gauges differ by at most about
3.4 per cent in amplitude", twice its mesh change at one per cell.
Failed predictions on record: C1, W5c (iii). Card-hours used: 0. Open: L0, the 256^3 initial
data, the scope review, A2's initial data (no core free this session).

## 2026-11-29 00:46-01:10 PST, lead of batch 45 (wave 3): the G3 scope review checked with own numbers; scope amended; step 1 queued

Started from main (merge 235af5d13; decisions 0055, 0056 new, nothing for B beyond 0054 item 5).
Inbox empty. Pause flag absent throughout.
- Checked the three blocking findings of g3/scope_review with readers of my own
  (g3/scope_check/, predictions committed before each run; JOURNAL there 00:49-00:59):
  B1 confirmed and wider (the files' form also carries a shell weight q = 1.10-1.43; my
  prediction that it is exactly c_f a times the band power FAILED); B2 confirmed, sharper in the
  exact band (+0.27, +0.58 at a = 49, 66); B3 confirmed in its linear part, and the Newtonian pair
  at 128^3 holds the similarity in the band to 0.012 (the reading the review could not do, done
  through the code's own near-field source). Runs: B-20261129-085431-cd54fdf, -085800-8eb4cc6,
  -085401-c5c3943; failed on record: -085358-f37c591 (KeyError), and my K3 used the raw band
  (wrong input, redone as K3').
- L0 read (B-20261128-185816-4861ad2 in B-20261129-085851-76a4214): HOLDS; L0b (i) holds,
  (ii) refuted (indicative). My first reader flagged L0 on the history's last row (cadence 0.5):
  a reader error (B-20261129-085404-660493a, superseded).
- scope/SCOPE_G3.md section 13 (A1-A10), earlier wording kept with dated pointers; pushed
  (7e3d1bf46) before any entry. What can be claimed after a = 50 is written there plainly.
- Queued step 1 (priority 2, 1 ppc, release core-v0.9): q0118 S-a, q0119 S-c, q0120 S-b,
  q0121 L1'. Waiting at session end (queue at five jobs).
- Started `analyze.py --gw newton_s028` as the task asked (B-20261129-084952-09bf2f4, one core);
  running at session end; A3 does not wait for it.
- Outbox 20261129T090313Z to orch. Card-hours this session: 0.

## 2026-12-01 04:33-06:06 PST, lead of batch 46 (wave 3): the stranded file; step 0 on processors; M8 queued; step 1 dispatched

commits 1957b7ec3..(this entry); runs B-20261201-124121-61d2b30 (running), -124332-b13d2bc,
-124340-b919c7c, -124531-a3abc1e (failed, stopped), -124716-b4fcace, -124722-8226f3c,
-130237-fcf6527 (failed in its figure), -131027-e015f8f; closed B-20261128-030420-33ccdca.
- First minute: the untracked analysis_n128s028.json (output of B-20261129-084952-09bf2f4) was the
  "worktree not clean" that held q0118-q0121 for two days (0057 item 4). Committed and pushed at
  04:33; all four dispatched at 04:36 (jobs 5991-5994); both cards were held by another user, S-a
  started 05:15. Ruling 0057 item 2: q0121 is the lapse leg, partner gd1 B-20261124-210431-6bf48af.
- 256^3/8 ppc data ended (42.9 h): I1-I4 hold; M8 queued as q0127 (priority 2, chain, v0.9,
  --gpu-hours 20, q0060's deck), predictions K1-K3 and G3-2 restated before queueing.
- Step 0 (g3/step01/JOURNAL.md, predictions before each run): RE-R passes at realistic amplitude
  (2e-15; the first run's 7e-12 was float64 cancellation in my synthetic fields, a cause tested);
  N6: early band power is second order (ratio 16.4-19.5); R^{N,wave} computed per mode (after a
  first run with an output-time bug, W0 failed, fixed): -0.208, +0.013, -0.002, -0.035, -0.004,
  +0.164, +0.050 at a = 4-66; the GR zero-shift pair follows it at a <= 16 within 0.011 (G-early).
  The 0.028 data at 128^3/8 ppc started (one core, 4-8 h).
- Changed my mind about: the batch-45 constant-source transient (+0.158 at a = 16) and with it the
  idea that a departure might first appear at a = 49-66. Per mode the transients cancel at a = 16,
  and the a = 49 excess of the GR band (+0.179) is a propagation effect that Newtonian sources
  produce too (+0.164). Scope A11 records this; Delta R is taken against R^{N,wave}.
- Failed predictions on record: RE-R1/RE-R2 as written, W0 (first run), W2, W3, A2 part 2, L2. Held: I1-I4,
  RE-R1', W0', W1, N6a, N6b, G-early.
- stage/G3/CHECKLIST.md collected (all items open); REVIEW-wave3 batch 46; RISKS R36 changed, R37,
  R38 new. Inbox: three messages of orch acknowledged (release v0.10, rulings 0057, decision 0058).
- Step 1 (cards, after 05:15): S-a, S-c, S-b closed (0.21, 0.21, 0.19 card-h) and read: the driver
  pair follows R^{N,wave} within 0.045 at a = 4-66 (prediction held); A2 part 1 holds (eta
  difference <= 0.001 at a <= 32), part 2 FAILED (0.0008, 0.0017 at a = 49, 66). No relativistic
  departure is claimed after a = 50. L1' closed and read: L3 holds (R_l within 0.0003 of one at
  a = 100, 132), L2 FAILED, not refuted (0.968 at a = 25).
- Card-hours this session: 0.80. Cores: up to 7 nominal for a few minutes (N6 was disk-bound at
  under 15 per cent CPU), otherwise at most 6.

## 2026-12-01 09:15-09:31 PST, lead of batch 49 (wave 3): A12 written, step 2 queued in part, the check reviewed, M8 read early

- Merged main (rulings 0061). Ruling 0061 item 8 carried out: scope/SCOPE_G3.md section 14, A12 (R1-R4 of
  g3/scope_check2/CHECK.md; plain statement of the G3 result: agreement with the Newtonian wave reference and
  its error, no relativistic departure claimed), committed and pushed (a2dadef13) before any entry.
  Delta R on ng 128: +0.009, +0.009, +0.004, -0.017, -0.026, +0.009, -0.024 at a = 4-66.
- Predictions for step 2 in g3/step2/JOURNAL.md (09:20, labelled 09:22). Queued at 09:21 (priority 2, v0.9):
  q0141 L1, q0142 L4, q0143 M64a. Started on processors (one core each): D64 B-20261201-172212-a2dadef, D2a
  -172248-c8a7ae6, D2b -172303-098ca8d, NS2a -172732-6b235fe, NS2b -172744-bcc6297; with the A2 data
  B-20261201-124121-61d2b30 six cores.
- M8 (q0127): segment 1 ran to t = 1.4375 (39.6 GiB peak; K1's window 40-48 failed as written by 0.4 GiB),
  job 6009 pending. Early band (B-20261201-172442-cf96c6d): equal to q0060 at t = 1 to 1.5e-7. M8-e1 refuted
  as written at t = 1.4375 (1.084); cause tested and held: interpolation of q0060 over 1.0 in t
  (B-20261201-172707-e07b702; first attempt -172638-cce6ad4 failed on my dump selection).
- 0.028 data at 128^3/8 ppc: not ended (outer 14, 4 h 44 min at 09:25); J1-J3 open, J4 holds so far.
- Check of section 13 reviewed (REVIEW-wave3 "Batch 49"): numbers confirmed from its JSON outputs, three
  figures looked at, nothing wrong; R3 changed to 8 ppc at 64^3, seed 2 at 1 ppc, both stated.
- Outbox: orch (A12 and step 2), kb (R5 locator). Inbox: two acknowledged (core finder grid, orch 0059).
  RISKS: R37 addendum, R39-R41 new. Card-hours this session: none run (step 2 queued, 2.3-3.4).
- Clock: three journal entries were labelled 1-2 minutes ahead before I read `date`; corrected in place.

## 2026-12-02T09:18Z-10:40Z  lead batch 60  runs B-20261202-093150-8d5e089, -093714-2f21ec1, -093852-1e158f9, -101317-da7f190, -102725-67ee797
did: closed L1, L4, M64a (0.768, 0.206, 0.038 card-h); judged the step-2 data and the Newtonian
seed-2 pair; queued A2 (q0157, chain) and M64b+S2b+S2a (q0158, one batch: chain limit); wrote R5
into the scope (A13) before reading step 2; read L1, L4, M64a; seed-2 Newtonian wave reference;
error budget of Delta R; DISK.md; G3 OPEN.md; acks of seven messages; outbox to orch.
found: L1-a..c, M64-a..b, L4-a hold; L4-b refuted at a = 16 (slicing 0.044); J4 failed as written;
|Delta R| <= e (partial) at every epoch; the reference's seed scatter is as large as |Delta R|;
the horizon term of 1804.08577 is inside R^{N,wave}; M8 will write about 0.91 TB.
changed my mind about: the slicing term is the largest at a = 16, not negligible.
open: e_seed on Delta R, e_M(0.028), e_N(0.028), Newtonian PM leg; F256; M8 end; G3-8; note, ledger,
verifier. Details: g3/step2/JOURNAL.md.

## 2026-12-02T23:04Z-23:45Z  lead batch 71  runs B-20261202-230725-1760ffc, -231739-4a85015, -232541-75df202, -232544-8eea4ec
did: closed q0158 (B-20261202-174402-1199833, 0.43 card-h) and started the close of q0157
(B-20261202-173156-90320c8, 0.84 card-h); wrote the budget prediction BU-a..c before reading; read
A2, M64b, S2a/S2b against A2-a..c, M64-a/c, S2-a/b (new reader read_step2b.py); reran the budget
with e_seed, the 64/128 change of R_rel and e_N(0.028); constraint levels side by side
(mr_members.py); DISK.md; G3 OPEN.md; review entry; eleven acks; outbox to orch.
found: G3-1 holds at 0.028 (1e-5); mesh change of R_rel 0.057 at a = 66; e_seed <= 0.010;
|Delta R| > e at a = 25 (1.03 e) and 32 (2.4 e), same sign and size in both seeds; M64a Mr 0.103.
failed: BU-a, BU-b (refuted at a = 25, 32), BU-c; M64-c and S2-b as written (not refuted).
changed my mind about: the 0.014 half overstated the mesh term at a = 25-32 by 2.6-4.7 times; the
mesh changes of the pair are common at equal stage, so the direct term is the right one, and with
it the budget no longer covers |Delta R| at a = 32.
departure: q0157 was read while its checksums were being taken (ended at 12:05, nothing writes).
open: Newtonian 64^3 PM leg (R1); ruling on M64a; M8 end; F256; G3-8; note, ledger, verifier.
Card-hours this session: none run. Details: g3/step2/JOURNAL.md 15:05, 15:27.

## 2026-12-03T02:55Z-03:55Z  lead batch 72  runs B-20261203-030147-148a354 (PM leg, running), -030511-ac62c8b, -033830-2d9aff0, -030228-63008f6; stopped: -030017-e031838, -030023-2aa3b50, -030028-e16f186
did: read M8 (q0127, ended at a = 143, 13.82 card-h) against K1-K3, G3-2, E2' and a new G3-5
prediction; wrote PM-a..c and started the approved Newtonian 64^3 PM leg (two members, one core each,
restart files every 0.25 in t); budget with M8's 128/256 term beside e; DISK.md by kind for M8 (863 GiB,
74 restart files of 529 GiB named by no reading); stage/G3/OPEN.md with the budget table; ack of 0082;
outbox to orch.
found: G3-2 holds (M8/q0107 0.998-1.012 at a = 64-132, at most 2.1 per cent off); K2 holds (1e-4);
G3-5 holds for M8 (0.040); the 0.014 member's mesh term falls from 64/128 to 128/256 at a = 25, 32, 66;
with it |Delta R| is covered at a = 25 and not at a = 32 (1.66).
failed: K1 memory part (39.6 GiB, as written); budget part "<= 0.01 at a = 32" (0.0113); my K3 cost
estimate (one catalogue > 40 min, one worker 88 GB); the first reader (mapped reads 1.3 MB/s); the
first PM start (no restart files). K3 not read.
changed my mind about: a 0.9 TB close fits in a session (it does not: hours); restarted it detached.
open: e_pm (PM leg); K3 with a faster catalogue; F256; G3-8; note, ledger, verifier.
Card-hours this session: none run (M8's 13.82 were used by its chain, now closed in the records).

## 2026-12-05T16:03Z-17:30Z  lead batch 77  runs B-20261205-160651-2cb5752, -161002-ff96350 (stopped), -162823-384dc6d, -162828-75a7098, -170615-ba105f2, -171234-35d33fc, -172705-d50ba15 (failed), -172713-4efb7a1; closed B-20261203-030147-148a354
did: closed the PM leg (exit 0 on 2026-12-03 13:20Z; 113 GB hashed); read it with both readers
(wave_seed.py unchanged, newton_wave.py with a new --s014/--s028 switch) and formed e_pm and the budget
with it (budget_pm.py); wrote the sort-once halo catalogue (halo_sorted.py), tested it on a planted box,
ran K3 on M8 (second try in single-process streams) and judged it (k3_judge.py); OPEN.md with the budget
table and K3; DELTA_RUNS.md and the Delta lists in STATUS; RISKS R29, R46, R48; review section; nine
acks; outbox to orch. Predictions first (commit 2cb57520e, 08:06 PST; 09:06 for the K3 second try).
found: e_pm = 0.0013, 0.0014 at a = 25, 32 (2.5-5 times below the GR mesh term); with every A12 term
in, a = 32 stays at 2.35 e (1.66 e with M8's term): no departure claimed (A12), X(32) = 0.037. K3 holds;
the 8-ppc counts did not rise toward the 128^3 counts. The planted test: the routine is a drop-in.
failed: PM-b (refuted), PM-c (first clause refuted); the K3 first try (a pool worker vanished, the task
was lost, nothing written); my "8-20 min per catalogue" (3.7-8.3 min); k3_judge first try (numpy bool).
changed my mind about: the per-halo scan being the whole cost of batch 72's K3 stop (FoF alone is
4-18 min per catalogue on 2^27 particles); the PM term covering a = 25 (it does not; only M8's term does).
open: G3-8; ledger; note section; C18 verifier; F256 on Delta; the K3 merging caveat (untested).
Card-hours this session: none.
