

# Batch 1 of 2026-11-20 evening (B-emd-gw)

## B-emd-gw:stage/G1/verifier3
{
 "status": "done",
 "established": [
  "V1 and V2 were committed by the 14:13 session. V3 had not run there (its submit was refused for lack of free cores), so it ran in this session. Measurement run B-20261121-025826-80973e3, summary run B-20261121-030121-58fe5dc, results in stage/G1/verifier3/results/v3_summary.json. Test F, N = 16..64: TT amplitude error -1.409e-4, -1.717e-6, -1.574e-7, -3.101e-8; phase lag 2.531e-4, 1.218e-5, 2.273e-6, 7.067e-7 rad. Local orders: amplitude 6.36, 5.89, 5.65; phase 4.38, 4.14, 4.06.",
  "I wrote my own predictor for test F: sixth-order symbol, Kreiss-Oliger sin^8 rate, RK4 amplification, and the cycle counts from the dumps. It reproduces the README's predicted column to the printed digits. Measured over predicted is 1.000-0.979 in amplitude and 1.000-1.005 in phase (run B-20261121-030848-59f89b5).",
  "Test F, the two diagnostics: TT from h alone differs from Psi_4 by |delta sin(w t)| with delta = theta^6/1120. That is the backward discrete wave the continuum initial data excite; the measured maximum is 0.99-1.00 of delta for N <= 48 (run B-20261121-030542-b2e3eff, figs/v3_F_diag_diff.png). With the forward combination the two agree to 6.0-6.4e-11 at every N; the README says 1.2e-11. The polarization ratio x/+ equals 0.5 e^i to within 1.08e-9.",
  "Test F, non-TT part of gt - delta: it is 1.44e-4 of the TT part at every N and grows as t^2 at late times. 99.9997 per cent of it sits at k = 0, as a traceless shear proportional to TF(khat khat) (run B-20261121-030542-b2e3eff).",
  "Test X, N = 16..64. Amplitude error, plus: -7.048e-5, 1.3166e-6, 4.2346e-7, 1.3775e-7; cross: -7.048e-5, 1.3169e-6, 4.2498e-7, 1.3989e-7. Phase lag, plus: 8.304e-5, 3.089e-6, 6.478e-7, 3.854e-7 rad; cross: 8.304e-5, 3.065e-6, 5.880e-7, 2.762e-7 rad. TT and spectral Weyl agree to 1.9-2.4e-8 at every N and both amplitudes, and the gap tracks the background error in calH. My prediction P3.5 failed from N = 32 on: the amplitude error becomes a gain converging at order 2.8-3.9, starting after the step becomes h/4 (run B-20261121-030121-58fe5dc).",
  "Test X at x10 (N = 64): the plus/cross phase asymmetry falls from 1.09e-7 to 1.09e-8 rad, so it is rounding, which supports the README's judgement. Amplitude errors are truncation-limited: 1.38-1.40e-7 for both polarizations and both amplitudes.",
  "Verdicts on the waves/README claims are in VERIFIER.md section 3. Confirmed: F1, F3, F6, F7, F8, X4, X7, N2. Confirmed in part: F2, F4, F9, X2, X3, X5, X6, X8, N1, N3. Not confirmed as worded: F5 (holds only for the forward combination, and at 6e-11 rather than 1.2e-11) and the X plus amplitudes at N = 48 and 64 (README 4.362e-7 and 1.538e-7; mine 4.2346e-7 and 1.3775e-7). Not checked: N4, A1.",
  "G1 criterion 1 holds for both tests. Flat oblique wave: the two diagnostics agree to 6.4e-11 or better (forward combination) and to theta^6/1120 with h alone (3.2e-6 at N16, 8e-10 at N64); the errors against the exact wave are common to both and converge as predicted. Expanding box: the two agree to 2.4e-8 or better, and the errors against the exact mode are at most 1e-4 at N16 and at most 4e-7 at N64.",
  "V4 derivation: the second-order spatial gauge piece of the flat TT projection, G = Lambda[L_zeta hbar], with a density term -(2/3) div(zeta) for the conformal metric. Tested on exact pure-gauge data (run B-20261121-031220-8b9c4d7): the residual falls as eps^3.000, and the density term is required. fslib/gauge.py gauge_piece_total is term by term the same formula, taken relative to transverse coordinates.",
  "V4 scan from the raw dumps, c_+(1,1,0), zero shift against Gamma driver, 64^3, a = 5, 10, 20, 40, 60 (run B-20261121-031808-3ef8c39). Raw difference: 1.26e-3, 3.26e-3, 1.39e-2, 4.31e-2, 8.74e-2. After G with zeta = int beta: 2.31e-5, 4.15e-5, 4.81e-5, 6.57e-4, 2.71e-3. After G_tot in each gauge: 2.06e-5, 6.92e-5, 2.88e-4, 2.62e-3, 9.13e-3; its after/before ratios match ledger row 119 to 1 per cent. The float32 floor of the bin dumps is 3-7e-6.",
  "V4 energies (run B-20261121-031833-c0ec479): the largest ratio of kinetic to gradient energy of the TT part for a >= 12 is 8.82e-3 (eps 1, a = 13.0), 8.59e-3 (eps 0.1), and 1.80e-2 for the Gamma-driver shift. Ledger row 101 gives 0.00821 for eps 1, which is my value sampled only at the restart cadence.",
  "VERIFIER.md, JOURNAL.md (entries 6-16), README.md, scripts, results and figures are committed, and branch track/B-emd-gw is pushed (5fc50b84..9c1cbb97)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v3_extra.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v3_classify.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v3_summary.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v4lib.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v4_gauge_test.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v4_scan.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/scripts/v4_energy.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/results/",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier3/figs/"
 ],
 "commits": [
  "ed4a8751 verifier3: restart note",
  "58fe5dc5 v3_summary key fix",
  "b2e3effe V3 numbers committed",
  "483924b9 TT-Psi4 difference is the dispersion-excited backward wave",
  "59f89b51 classification script and predictions C1-C3",
  "37a44de1 classification numbers",
  "62c383c2 V4 derivation and predictions",
  "8b9c4d75 V4 gauge library and pure-gauge test",
  "b3d46450 V4 pure-gauge test passes",
  "1d2f8a95 fslib comparison and scan/energy scripts",
  "3ef8c390 v4_scan sign and float32 floor",
  "2631e2ca VERIFIER.md sections 1-4, 6, 7",
  "009e24ee V4 scan and energies",
  "5f544fd7 VERIFIER.md complete",
  "9c1cbb97 VERIFIER.md wording (pushed)"
 ],
 "failed_or_open": [
  "Not checked: the README's RK4()4[2S] predictor for test X. Only the measured side is confirmed: my cross values equal its predicted column, and driver.cpp names rk4 as RK4()4[2S].",
  "Not checked: the amplitude scan at N16; the A-scaling of the F non-TT part; the X shift and Hamiltonian-constraint norms; F2 (direction (1,2,0)) and the X dt-split run (other helpers' packages); AthenaK's built-in Psi_4.",
  "Not checked in V4: ledger rows 120-125; eps = 0.1 and 0.3 in rows 116-117; the slicing-change part of row 115; the gauge comparison at every dump (only a = 5, 10, 20, 40, 60 were done); the double-precision restart dumps (the float32 floor was estimated instead).",
  "Failed predictions, kept on record: P3.5 (X amplitude error order about 7; it is 2.8-3.9 with a sign change); P4.5 (raw gauge difference of order one; it is 1e-3 to 1e-1); P4.7 (energy ratio about 0.068 at a = 12; it is 0.0067, ten times lower, because the TT part is nearly static). Failed runs: B-20261121-025612-ed4a875 (my 120 s shell timeout) and B-20261121-030110-52ae004 (key sort).",
  "The V4 residual after the gauge piece (2.3e-5 to 2.7e-3) is above my third-order estimate and changes little with resolution. Attributing it to particle, deposit or nonlinear differences between the two runs is my judgement, untested.",
  "I did not run git merge main: the package brief forbids merge and pull in this shared worktree. The push was a fast-forward, so no pull was needed."
 ],
 "requests": [
  "Lead, waves/README: say that 'spectral Weyl vs TT 1.2e-11' holds only for the forward combination W = P + iP'/|k|; my value is 6.4e-11. With h alone the two differ by theta^6/1120 |sin w t|, which is 3.2e-6 at N16.",
  "Lead, waves/README X1: flag the X plus amplitudes at N48 and N64 (4.362e-7, 1.538e-7) as rounding-limited, or replace them with 4.2346e-7 and 1.3775e-7, which equal the cross. The x10 run gives 1.40e-7 for both polarizations. 'Deviates by 39 per cent' is a phase statement only.",
  "Lead: state how the sixth-order curvature behind the Weyl-6 numbers is built. Their level depends on it: mine differ by 4-5 per cent in amplitude and 14-24 per cent in the TT difference.",
  "Lead, ledger row 101: give 0.0088 (eps 1, a = 13.0, all dumps) or say the maximum is over the restart cadence. Consider adding the Gamma-driver value 0.018.",
  "Lead, ledger rows 118-119: define s next to the rows. Consider a row for the direct zero-shift-to-Gamma-driver map, which leaves 1-6x less residual than G_tot at a >= 10.",
  "Lead: future scans should write double-precision bin output; float32 puts a floor of about 5e-6 under the gauge differences at a <= 10.",
  "Core: none."
 ]
}


# Batch 2a of 2026-11-20 night (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 2a (2026-11-20, 22:29-23:25 PST). Branch track/B-emd-gw pushed at 1a79af3a. No pause, no card time used.\n\nEstablished:\n- The two GW diagnostics agree on analytic linear waves (G1 criterion 1). Three independent readings were compared: the waves package, verifier3 and my own. They agree to 1 percent on every number except the X plus amplitude at N >= 48. Runs B-20261121-063617-6183015 and B-20261121-063835-826c461.\n- That one disputed number comes from a difference of definition, not an error. Waves takes the modulus of the complex mode amplitude. verifier3 keeps only the part in phase with the exact solution (v3_summary.py lines 99-112), which drops a rounding share of 1.6e-8 at N = 64. The truncation error is 1.40e-7: the cross value, and the x10 run for both polarizations.\n- Review: tracks/B-emd-gw/stage/REVIEW-wave3.md. Journal: stage/review_wave3/JOURNAL.md.\n- Seven round-1 runs had ended unattended with exit 0. I closed them with nrpic-run finish; none is analysed yet.\n- Note v2 (21 pages) was committed after checking all 28 figure and table files byte for byte against run B-20261120-223319-cc5320d.\n- Small fixes: an erratum in REVIEW-wave2.md, and newton_tests/README.md now names its measure.\n- G1 package updated: collect, the checklist judged, then verify and report.\n\nFailed predictions:\n- L2: my third reading gave the waves value 1.5384e-7, not verifier3's 1.3775e-7.\n- L2b: the projection route equals the direct contraction to 2e-16, so the difference is not there.\n- L3: arXiv:2312.12499 line 581 is three times, not twice, the line-324 route.\n- L1 marginal: the F cross amplitude at N = 64 differs by 1.07 percent (3.4e-10 absolute), just over my 1 percent bound.\n- Population P5 mass ratios reach +14.3 percent; its report said +12.\n\nGates:\n- G0: signed PASS on 2026-11-19.\n- G1: not met. Criteria 1 and 2 are met and criterion 3 is struck. Item C18 is open in part: ledger rows not yet recomputed by an independent verifier (the second-round table, gauge rows 120-125, and others).\n- nrpic-stage verify: FAIL only on clean (three untracked files of the waves package still in progress) and sync (main moved during the run; merged afterwards). Runs, rerun and regenerate pass.\n\nCard-hours: 0 this session, 2.48 of 40 in total. No card job queued or running.\n\nOpen packages, listed in HANDOFF.md:\n- waves: F2 and XS runs done, not analysed; uncommitted gauge module (gw_diag gauge.py, its tests, waves/scripts/check_gauge.py).\n- first_source round 3: P12, P13 and the (1 + eps^2) test.\n- flrw_conv: J2 and J3 not submitted.\n- shear: deck fix, then the smoke run.\n- population: full-GR timing and initial data at L = 8.\n\nMessages: five outbox posts (orch 2, core 2, kb 1); seven inbox messages acknowledged.",
 "gates_complete": [],
 "failed": [
  "L2 (lead): predicted the X plus amplitude at N = 64 to equal verifier3's 1.3775e-7; the third reading gave 1.53836e-7, the waves value (run B-20261121-063617-6183015)",
  "L2b (lead): predicted the difference to sit in verifier3's projection step; the routes agree to 2e-16; the cause is the summary keeping only the in-phase part (run B-20261121-063835-826c461)",
  "L3 (lead): predicted a factor two between 2312.12499 lines 324 and 581; it is three in delta",
  "L1 (lead), marginal: F cross amplitude at N = 64 differs between waves and verifier3 by 1.07 percent (3.4e-10 absolute), outside the 1 percent bound",
  "verifier3 predictions on record: P3.5 (X amplitude order), P4.5 (raw gauge difference), P4.7 (energy ratio ten times lower)",
  "population: P2, P5 (11 of 16 matched; mass ratios to +14.3 percent, report said +12), P8, P10b, I1 (L = 8 initial data not to tolerance, L = 16 NaN)",
  "failed runs on record: B-20261120-223445-3686145 (shear smoke, nprobe deck error), B-20261120-222232-3d7d57e, B-20261121-025612-ed4a875, B-20261121-030110-52ae004 (verifier3)",
  "nrpic-stage verify B-emd-gw G1: FAIL on clean (untracked files of the in-progress waves package) and sync (main moved during the run)"
 ],
 "next": [
  "verifier4 package for G1 item C18 (fresh agent, processors only): recompute every ledger row not yet recomputed independently (the second-round table, gauge rows 120-125, eps 0.1 and 0.3 of rows 116-117, wave-1 rows outside the G0 claims); then nrpic-stage collect/verify/report and the G1 gate request",
  "Close round 1: waves (analyse F2 and XS runs B-20261120-222841-acfe21d, -222849-3b921b7, -222849-e5673dc; test and commit the gw_diag gauge module; README wordings from verifier3), first_source (P12, P13, the (1 + eps^2) test from B-20261120-223236-e213594 and -223241-f1efd4f), note v3 (ledger rows 101, 118-119, 168)",
  "G2 legs: flrw_conv (analyse J1 B-20261120-222955-c8e16e3 and P1 -223006-24448ac, submit J2 and J3, 1.25 card-hours), shear (nprobe = 0, smoke run, series); population: full-GR timing at 128^3 and 256^3 and core-v0.4 id_solve on the torus at L = 8"
 ],
 "requests_to_orch": [
  "Schedule one fresh verifier package for B-emd-gw G1 item C18 in the next batch (outbox 20261121T065439Z__to-orch__g1-verifier-for-c18.md); the lead will not call G1 complete before it has run",
  "Rule on tracks/B-emd-gw/note/main.pdf (1,151,043 bytes, already tracked at 1.09 MiB since note v1): exempt the compiled working note from the 1 MB guideline, or say it should be untracked (outbox 20261121T065447Z__to-orch__note-pdf-size.md)"
 ],
 "runs_pending": [
  "No card job of B-emd-gw queued or running (squeue checked at the end)",
  "Finished but not analysed (closed by the lead with nrpic-run finish): B-20261120-222841-acfe21d (card job 4745, waves F2 N = 64 and XS N = 16-64; read by the waves package), B-20261120-222849-3b921b7 and -222849-e5673dc (waves F2 and XS on processors), B-20261120-222955-c8e16e3 (card job 4746, flrw_conv J1; read by flrw_conv/scripts/analyze_f.py and analyze_b.py), B-20261120-223006-24448ac (flrw_conv P1), B-20261120-223236-e213594 and -223241-f1efd4f (first_source round 3 scan JSON); outputs under /data/haiyangw/nrpic/scratch/B-emd-gw/<run id>/"
 ]
}


# Batch 2b of 2026-11-21 (B-emd-gw)

## B-emd-gw:first_source
{
 "status": "done",
 "established": [
  "Step 1: all four second-round manifests were already finished and committed by the round-1 session. B-20261119-153655-2deca0a used 0.6125 card-h; B-20261119-143238-b7961ef, -144416-5f1ab7a and -153624-224805d are completed. Step 2 (predictions) was also already committed (e2135942, f89fea8d). In this session I merged main (53ffa254) at the start, as the batch frame asked.",
  "Defect found and fixed before use: scripts/conv_compare.py (commit f89fea8d) used the variable rt one line before assigning it. No earlier number came from that code (commit d019ace7).",
  "P12 (particle number) CONFIRMED, comparison B-20261121-075302-a9fcc43 of analyses B-20261120-223241-f1efd4f and -223236-e213594. For 2<=a<=40, 1 and 8 per cell differ from 27 per cell by at most 7.8e-5 and 7.4e-5 (bound 1e-3). For 80<=a<=140, 8 vs 27 per cell differ by at most 3.4e-5, while 1 vs 27 differ by up to 2.5e-4. P12(c) rerun floor: 1.4e-10.",
  "P13 (mesh) CONFIRMED. For a<=40, 128^3 vs 64^3 differ by at most 1.6e-4 and 1.8e-4. After shell crossing the rms of c(128,1)/c(64,8)-1 is 1.30e-2, below the 3.39e-2 of 64^3 vs 32^3 (an observed order of about 1.4). Before a~60 the mesh differences stay near 1e-4 and do not fall with the mesh. Figure: figs/r2_conv_eps1.png.",
  "128^3 at 8 per cell: NOT RUN, decision written in JOURNAL before any card submission. The mesh leg is conclusive: the particle effect after shell crossing (1.4e-4) is a hundredth of the mesh difference (1.3e-2). The brief's parenthetical trigger (copied into JOURNAL lines 825-828) is inverted relative to its own words and, read literally, would have fired. I followed its words; the lead may overrule.",
  "P11 at 32^3: analysis B-20261121-075255-631c3d9, comparison B-20261121-075547-32aba8f. Box modes CONFIRMED: moduli 0.71-0.98 of the prediction, phases within 0.24 rad. A-ratio at K1 CONFIRMED (2.90-3.15); at K2 REFUTED (3.06 against 3.43 +-10 percent). rms TT ratio between the two jitter amplitudes 2.9 (CONFIRMED). The null is 0.080-0.093 of the eps=0.1 signal (CONFIRMED). Figure: figs/r2_null_32.png.",
  "P14 at 32^3 reproduces 64^3: |dev|<=0.5 percent up to a=33 (eps=1) and a=38 (eps=0.3); R=17-19 at a=30-60. Figure: figs/r2_delta_32.png.",
  "(1+eps^2) advance test, run B-20261121-075616-97f039f on the double-precision dumps. For a=30-60: R=17.1-19.1 and Q=1.007-1.036 at 32^3; Q=1.006-1.023 at 64^3. At a=20 it fails: Q=1.16 (32^3) and 1.10 (64^3); R=21.5 for eps=0.3 at 32^3. Figure: figs/r2_eps2_test.png.",
  "P16' (jittered lattice without any wave), initial data B-20261121-075249-d019ace (64^3) and -080035-188411b (32^3). make_waves accepted ratios 0,0,0 with delta=0.01, so no substitute delta was needed. The momentum residual is 0.0 without the wave (7.6e-4 with it): the residual came from the wave's moving particles.",
  "P16' card run B-20261121-080222-2293fae (Slurm job 4778, 64^3, release core-v0.5, 99 s, 0.0275 card-h) and processor run B-20261121-080244-f575dfe (32^3). Comparisons: B-20261121-085202-b95efda (64^3) and B-20261121-084352-8b1c988 (32^3); figures figs/r2_p16_nowave_64.png and figs/r2_p16_nowave_32.png.",
  "P16' decides for projector leakage. At a<=2.3 the grid-scale TT power is the same with and without the wave: D=0.994 and 0.856 at 64^3, 0.9996 and 0.918 at 32^3. The per-shell TT/non-TT fractions agree to 1-17 percent. By a=12 the wave adds grid-scale TT and non-TT power (D=0.27 and 0.37), and there the two do not separate.",
  "P16'(v) CONFIRMED: jit0p3 minus the run without the wave follows the cross-term prediction from the initial data (moduli 0.73-1.18, phases within 0.12 rad, both meshes). P16'(iv) REFUTED: the noise-noise formula over-predicts the box modes of the noise alone (K1 median 0.56 and 0.51 of the prediction). This also accounts for the refuted K2 A-ratio of P11 at 32^3.",
  "README corrected: verifier2 wordings (stage/G1/OPEN.md item 4), the round-3 tools and how to rerun them, the 'State of round 3' section and requests 13-20. Summaries are in results/r2_*.json and looked-at figures in figs/r2_*.png. Package tests: 8 pass."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/scripts/conv_compare.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/scripts/p16_compare.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/scripts/build_ic_jitter.sh",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/scripts/run_cpu_r2.sh",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/inputs/batch_r3_p16.list",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/results/r2_conv_eps1_summary.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/results/r2_null_summary_32.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/results/r2_delta_summary_32.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/results/r2_eps2_summary.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/results/r2_p16_nowave_64.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/results/r2_p16_nowave_32.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/figs/r2_conv_eps1.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/figs/r2_null_32.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/figs/r2_delta_32.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/figs/r2_eps2_test.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/figs/r2_p16_nowave_64.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/first_source/figs/r2_p16_nowave_32.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/ (18 manifests B-20261121-075249-d019ace ... B-20261121-085202-b95efda)"
 ],
 "commits": [
  "53ffa254 Merge branch 'main' into track/B-emd-gw (session start, per batch frame)",
  "d019ace7 first_source r3: state after the cut, conv_compare defect corrected, build_ic_jitter RATIOS, prediction P16'",
  "044e3384 P12 and P13 confirmed; 128^3 at 8 per cell not run; p16_compare.py and P16' card list",
  "592dfbcb 32^3 companions judged; (1 + eps^2) advance test holds for a = 30-60, fails at a = 20",
  "ee53848e copies of summaries and looked-at figures",
  "188411b9 P16' also at 32^3 on processors; p16_compare kcut/shells, run_cpu_r2 THREADS/EXTRA",
  "04bf797e P16' initial data without momentum residual; box-mode prediction; card run submitted (job 4778)",
  "78c50aec README: verifier2 wordings, round-3 tools and rerun",
  "56551cac README: state of round 3",
  "0fd1d76d P16' at 32^3 decides for leakage",
  "233f4c8d P16' at 64^3 confirms leakage",
  "ca6534df first_source r3 closed: README state, requests 13-20",
  "plus nrpic-run's own register/finish commits of the 18 manifests"
 ],
 "failed_or_open": [
  "Not pushed. The batch frame's helper section says 'Do not push'; the planner's brief asked for a push. The branch is 472 commits ahead of origin; the lead or the orchestrator should push track/B-emd-gw.",
  "Failed predictions, kept on record in JOURNAL: P11(c') A-ratio at K2 at 32^3 (3.06 vs 3.43 +-10 percent). (1+eps^2) test at a=20 (Q=1.10-1.16; R=21.5 for eps=0.3 at 32^3). P14(c) read at 32^3 at a=10 (collapse ratios 1.53 and 1.95). P16'(i) at a=12 (non-TT power ratio 0.31 and 0.54). P16'(ii) per-shell ratio at a=12 (0.19 and 0.35, outside the factor 2). P16'(iv) noise-noise box-mode prediction (K1 0.45-0.90, phases up to 0.59 rad).",
  "128^3 at 8 per cell (about 1.3 card-h, a chain) not run by decision. The lead may overrule; the brief's literal parenthetical trigger was inverted and would have fired.",
  "Not established: whether the extra grid-scale TT that the wave adds by a=12 is leakage of a wave-modulated noise field or a genuine response. These runs cannot separate the two.",
  "Checked by hand, not registered: the release v0.5 and requests-b processor builds write byte-identical double-precision dumps (cmp at 8 cycles). The single-precision files differ at byte 14479 (assumed to be the header; the data arrays were not compared separately).",
  "Not taken up: note/README.md request 6 (definition behind rho_GW/rho_bar = 3.5e-6 vs the lead's 4.2e-6).",
  "stage/G1/OPEN.md has no item 11 in its current version; the brief's items 7, 8 and 11 refer to the older version (ac58fd83), now items 6 and 7, plus delta=0.0025. Item 8 of the current version (G_tot into gw_diag) is not this package's work.",
  "Pending runs: none. Card time this session: 0.0275 of the 1.6 card-h cap (job 4778)."
 ],
 "requests": [
  "To the B-emd-gw lead (README request 13): close G1 OPEN item 6 (old item 7) with the P12/P13 outcomes, or overrule the decision not to run 128^3 at 8 per cell.",
  "To the lead (request 14): close OPEN item 7 (old item 8). The run without any wave decides for projector leakage at a<=2.3; earlier Request 9 (cut k h >= pi/2 from TT spectra of noisy lattices) is now tested.",
  "To the lead (request 15): the note's (1+eps^2) sentence should carry its range. It holds to 0.6-3.6 percent for a=30-60 at delta=0.0025 on both meshes and fails at a=20. This answers note/README request 4.",
  "To the lead (requests 16-18): OPEN item 4 wordings are done in the README; item 8 (G_tot into gw_diag) is not this package's; push track/B-emd-gw.",
  "To core (request 19, for REQUESTS_B.md section 5): make_waves --jitter has zero momentum residual without a wave (runs B-20261121-075249-d019ace and -080035-188411b) and 7.6e-4 with the plane wave. The jitter modulates the momentum density of the moving particles.",
  "To core (request 20, information): the release core-v0.5 processor build reproduces the requests-b double-precision dumps of conv.athinput byte for byte (8 cycles at 32^3, hand check)."
 ]
}


# Batch 3 of 2026-11-21 morning (B-emd-gw)

## B-emd-gw:stage/G1/verifier_c18
{
 "status": "done",
 "established": [
  "I recomputed 116 numbers from raw dumps with my own code and compared each with the printed value: 103 agree within 1 per cent and 113 within 5 per cent. Summary in /data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/VERIFIER-C18.md and figs/a3_summary.png (run B-20261121-132955-cb150b2).",
  "My own code (scripts/vlib.py: readers, TT projection, junk solution g, G_tot from note Eq. 9) passed its tests on analytic fields (run B-20261121-130334-a86cff6). The TT projection of a pure gradient is 0. g matches a DOP853 integration to 1.2e-11. On an exact pure-gauge metric, TT h - G_tot falls as the cube of the gauge amplitude. Single- and double-precision dumps agree to float32 rounding.",
  "Second-round table, ledger lines 200, 204, 205 and 207-215: every printed digit reproduced (runs M1a B-20261121-130345-622e9e4 and A1 B-20261121-131827-5d48168).",
  "Line 197 (rerun floor): CONFIRMED at about 1e-12. I get 9.53e-13 and 4.31e-13 by direct sum and 9.47e-13 and 4.79e-13 by FFT. The second digit is the diagnostic's own rounding.",
  "Line 198: CONFIRMED; the initial-data files of the two tools are byte-identical. Line 216: CONFIRMED as recorded, 0.4806 card-h (run B-20261121-130454-bbbf320).",
  "Lines 201-203 and 206 CONFIRMED in substance by my own second-order noise prediction (growing part only). Measured over predicted, median: 1.08 and 1.04 at (k,k,0), 0.944 and 0.953 at (k,-k,0). These are within 5 per cent of the ledger's ratios; the rms ratio is 12.0-14.8 against the ledger's 12-14.7 (run P2 B-20261121-131447-6f56217).",
  "Spatial-gauge lines 116-117 (including eps = 0.1 and 0.3) and 120-123 CONFIRMED to the printed digits with my own G_tot (runs M1b B-20261121-130410-0ff2a75 and A1). This is new evidence that the track's gauge code is right, beyond the two-gauge consistency.",
  "Line 125 CONFIRMED in digits (-0.999, 5.48e-5, 0.0408; run P3 B-20261121-132053-5191d8e). Wording defect: 5.48e-5 is the initial slice. The evolved dumps (a = 12-121) give 3.8e-3 to 0.0408.",
  "Line 101 (control): 0.00857 and 0.00821 hold only over the 22 double-precision dumps. Over all 217 dumps the eps = 1 maximum is 0.00882, as verifier3 found; the change is still owed in ledger.tex.",
  "Wave-1 lines 26-27 (three-wave runs at a = 36 and 1000) CONFIRMED to the printed digits; the gauge piece in line 27 is the quadratic piece G (run M1e B-20261121-132637-1083d74).",
  "Round 3 of first_source (batch 2b) CONFIRMED (runs M1c B-20261121-131318-6a9bad1, M1d B-20261121-131930-79b125f, A2 B-20261121-132010-bf007b5): P12 gives 7.76e-5, 7.44e-5, 3.35e-5 and 2.51e-4. The (1 + eps^2) test gives R 17.1-19.1 and Q 1.007-1.036 at 32^3 and 1.006-1.023 at 64^3; at a = 20, Q is 1.16 and 1.10. P16' gives D = 0.994, 0.856 and 0.275.",
  "P13: below a = 40 I get 1.62e-4 and 1.86e-4. The rms after crossing is 1.38e-2 here against the report's 1.30e-2 (6 per cent; range and interpolation are not fixed by the report); 64^3 vs 32^3 gives 3.39e-2 exactly.",
  "VERIFIER-C18.md section 4 compares this report with the track's review (stage/G1/REVIEW.md, REVIEW-wave3.md, REVIEW-wave2.md). No number contradicts it. The review had deferred lines 120-125, eps 0.1/0.3, the second round and round 3 to a later verifier; those are now checked.",
  "Every test had its prediction written in verifier_c18/JOURNAL.md before it ran, and its outcome after; every figure was looked at. Failed and corrected along the way, all on record: my first restart-file parse; my first 32^3 dump pairing, which gave 0.0168 and 1.88, now fixed; and my bound for the direct-sum route, 1e-12 predicted against 3.9e-12 measured."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/VERIFIER-C18.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/vlib.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/t0_tools.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/m1_measure.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/a1_rows.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/a2_round3.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/a3_summary.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/p1_ic.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/p2_null_pred.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/scripts/p3_slicing.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/results/",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18/figs/",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/ (manifests B-20261121-130334-a86cff6, -130345-622e9e4, -130410-0ff2a75, -130454-bbbf320, -131318-6a9bad1, -131447-6f56217, -131827-5d48168, -131930-79b125f, -132010-bf007b5, -132053-5191d8e, -132637-1083d74, -132955-cb150b2)"
 ],
 "commits": [
  "a86cff60 verifier_c18: predictions, own reader, TT, junk reference, gauge piece; tool tests",
  "bbbf3204 initial-data comparison script (rows 198, 199, 216)",
  "43568d16 T0 and P1 outcomes, round-3 predictions, analysis scripts A1, A2, light measurement mode",
  "6f562179 own growing-mode noise prediction for rows 201-203, 206 and its prediction",
  "5d481689 A1 pairs dumps by nearest time; FFT route for the rerun floor",
  "5191d8e0 slicing check script (row 125) and its prediction",
  "499bd581 VERIFIER-C18.md sections 1-3",
  "6d3127ce comparison with the track's review (section 4), README, journal entry 6",
  "22ab8f9a rms of the gauge pieces, dump filter in M1; prediction for wave-1 lines 26-27",
  "1083d74a journal entry times corrected",
  "cb150b20 M1e outputs copied; summary script A3",
  "c41eac25 wave-1 lines 26-27 confirmed; summary of 116 numbers; report and README updated",
  "11d280f5 journal time of entry 8",
  "459666d4 name the three numbers beyond 5 per cent correctly",
  "plus nrpic-run's own register/finish commits of the 12 run manifests"
 ],
 "failed_or_open": [
  "Not pushed. The helper frame says 'Do not push'; the package brief asked for a push. The lead must push track/B-emd-gw.",
  "Line 124 (magnetic Weyl part across the two gauges) not recomputed: this package has no magnetic-Weyl code of its own.",
  "Line 199 (constraint residuals of the jittered initial data) was only read from the tool's id.json, not recomputed.",
  "Lines 201-203 and 206 were checked against my own simpler prediction (growing part only), not against a re-implementation of the track's prediction with its decaying parts. Differences are up to 5 per cent in the ratios and up to 7 per cent in the phases.",
  "Line 217 (the note's own second-reading bookkeeping) not recomputed.",
  "Wave-1 lines 34-36, 49-63 and 70-71 not recomputed: the pancake and homogeneous-run dumps were not read.",
  "Round 3 not checked: P16' per-shell fractions and box-mode moduli (iv, v); the 32^3 run without the wave; P11 and P14 at 32^3 beyond the (1 + eps^2) numbers.",
  "Limit of independence: I read the track's definitions (note/scripts/r2data.py, the docstring of first_source/fslib/modes.py, the docstrings of eps2_test.py and p16_compare.py). A wrong definition in the track's code would therefore be shared. Reader, projection, reference and gauge piece are my own.",
  "Writing outside verifier_c18/: the package brief named tracks/B-emd-gw/stage/G1/VERIFIER-C18.md as the report, so I wrote and committed it there. The helper frame lists only verifier_c18/ and runs/; I took the brief's explicit path as intended.",
  "Card time used: 0. No pending runs."
 ],
 "requests": [
  "To the B-emd-gw lead (note v3), three wordings. Line 125: say that the smallest rms ratio 5.48e-5 is the initial slice (evolved dumps 3.8e-3 to 0.0408). Line 101: say that 0.00857 and 0.00821 are maxima over the double-precision dumps (0.00882 over all dumps for eps = 1; already owed). Line 197: quote the floor as about 1e-12.",
  "To the B-emd-gw lead: judge G1 item C18 on stage/G1/VERIFIER-C18.md. Still open: line 124, the residuals of line 199, line 217, wave-1 lines 34-36, 49-63 and 70-71.",
  "To the B-emd-gw lead: push track/B-emd-gw."
 ]
}

## B-emd-gw:waves
{
 "status": "done",
 "established": [
  "Step 1 (x10 rounding check) was already finished and judged by the cut wave-3 session (JOURNAL 2026-11-20 22:25; analysis B-20261120-221708-d8eae03, figure B-20261120-222234-4e2435d; manifest of B-20261119-155758-458cf17 finished). I did not redo it. Result: the polarization-ratio error falls 9.86x (argument) and 9.62x (modulus) for 10x amplitude, so the X plus-polarization excess at N >= 48 is rounding of the diagonal 1 + h. Now written into README Results 5.",
  "F2, k = 2 pi (1,2,0), judged at N = 16, 32, 48 (processor run B-20261120-222849-3b921b7) and N = 64 (card run B-20261120-222841-acfe21d) with TT, Weyl order 6 and spectral Weyl. Analysis B-20261121-125625-7af3965 (results/f120_results.json; figures figs/f120_errors.png and f120_convergence.png, looked at). Both polarizations match the whole-Z4c symbol model to <= 0.12% in amplitude and 0.09% in phase. Orders: amplitude 6.73/6.80/6.73, phase 5.51/5.15/4.83. Weyl-6 vs TT is 0.80 x the stencil symbol error (orders 5.87/5.96/5.97). Spectral Weyl vs TT is 2.2-2.3e-11. F2-1, F2-2, F2-3, F2-5 and F2-6 are confirmed.",
  "Time/space split of the X error judged: card XS at N = 16-64 (B-20261120-222841-acfe21d) and processor XS at N = 16, 32 (B-20261120-222849-e5673dc; same script and executable, byte-identical data, only dt_expansion changes). Analyses B-20261121-125625-18183ef and B-20261121-130242-7781791; split B-20261121-130317-4e8107e (results/xs_split.json, figs/xs_split.png, looked at). Errors at 0.001 match the 2S prediction to <= 0.2%. The measured time part matches the predicted one to 4 digits at every N (N = 64: 1.4299e-7 amplitude, 2.5704e-7 phase). The space part has order 7.05/7.23/8.06 in amplitude and 5.97/5.96/5.81 in phase. The background error drops to 2.2e-11. XS-1 and XS-2 are confirmed.",
  "The 2e-8 spectral-Weyl vs TT offset of X is a step effect: it falls 83-305x to <= 2.8e-10 at the small step, and Weyl-6 vs TT then converges at order 6 down to 8.1e-9 at N = 64 (README Results 7).",
  "gw_diag gauge module committed (57232954): gwdiag/gauge.py with gauge_piece, gauge_piece_A, gauge_piece_total (functions unchanged from first_source) plus tt_strain and tt_strain_from_conformal (raw, G, corrected). first_source's six tests are ported and one tt_strain test added. On real dumps it equals first_source bit for bit (run B-20261121-125606-e2ebf60; rms G_tot/rms raw 1.1e-13, 5.0e-15, 7.2e-8).",
  "gw_diag binio.read_bin (committed earlier, 5499ec6c) checked on four real dumps (run B-20261121-130433-3658490): bit-identical to waves measure.read_bin and first_source binread.read_bin, and to the old float32 reader on the float32 file. The old reader raises OverflowError on double files. gw_diag README and JOURNAL entries committed (9d4d4213). gw_diag tests: 26 pass, 2 skip.",
  "waves README updated (Results 5-8, criterion paragraph, Open, Requests; verifier3 wordings F5/X1/'39 per cent'/how Weyl-6 is built) and JOURNAL has predictions and outcomes. Commit de7ad894; branch track/B-emd-gw pushed (ca6534df..de7ad894).",
  "Criterion-1 verdict for the lead [JUDGEMENT]: G1 criterion 1 met for F, F2 and X with no open sub-item."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/scripts/xs_split.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/scripts/check_gauge.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/results/f120_results.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/results/xdt_card_results.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/results/xdt_cpu_results.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/results/xs_split.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/figs/f120_errors.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/figs/f120_convergence.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/figs/xdt_card_errors.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/figs/xdt_cpu_errors.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/waves/figs/xs_split.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/gw_diag/gwdiag/gauge.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/gw_diag/tests/test_gauge.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/gw_diag/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/gw_diag/JOURNAL.md"
 ],
 "commits": [
  "57232954 gw_diag: gauge module with tt_strain; first_source test_gauge ported (26 pass, 2 skip)",
  "e2ebf60a waves: batch 3 state and prediction of the gauge-module check",
  "9d4d4213 gw_diag README and JOURNAL: binio and gauge modules",
  "77817916 waves: F2 judged at N = 16-64 with TT and Weyl; F2-4 per-dump Gamma band fails at the nodes",
  "(unnamed) waves: XS processor analysis results",
  "a17ec047 waves: time/space split of X judged; XS-4 refuted",
  "0ff2a751 waves JOURNAL: entry times as measured",
  "36584903 waves: prediction of the reader check",
  "de7ad894 waves round 1 closed: README Results 5-8, verifier3 wordings, Open, Requests (pushed)"
 ],
 "failed_or_open": [
  "Failed prediction F2-4 (per dump): the |Gamma at +k| and non-TT parts match the symbol in median (0.25% at N = 16, 0.1% at N = 32), but at the nodes they hit a floor of about 1e-15 to 1e-14. Worst cases: one dump 2.4x the symbol at N = 32, up to 1.56x at N = 48, median 1.85x at N = 64. Judged rounding [JUDGEMENT]; not tested.",
  "Failed prediction XS-3 bound at N = 64 (marginal): spectral Weyl vs TT 2.76e-10, against the predicted <= 2e-10 and a factor >= 100 (factor 83). Its direction is confirmed. Whether the offset enters through the background in calH h' or through the mode's own time error is not separated.",
  "Failed prediction XS-4: the rounding of the plus polarization does not grow with the number of steps (arg R ratio 0.90-1.02 for 5.4-10x more steps). Judged an error rate of the right-hand side fixed by the state [JUDGEMENT].",
  "Open: the small-step spectral-Weyl vs TT residual (6e-11 at t = 10, spikes 2.8e-10 at t = 2 and 6) is not explained. An x10 run of F2 at N = 64 would test the Gamma floor; not run.",
  "No pending runs. Card-hours this session: 0. Round 1 total: 0.0641 (jobs 4662 and 4745) of the 0.3 allowed.",
  "Push: the outer helper frame said 'do not push', but the package brief and the batch frame said push when closed, and no lead follows this batch. I pushed track/B-emd-gw (ca6534df..de7ad894) without pull, since pull was forbidden; it was a fast-forward."
 ],
 "requests": [
  "Lead (B-emd-gw): G1 criterion 1 verdict for stage/G1 [JUDGEMENT]: met for F (1,1,1), F2 (1,2,0) and X with no open sub-item. Evidence: x10 B-20261120-221708-d8eae03, F2 B-20261121-125625-7af3965, split B-20261121-130317-4e8107e, final B-20261119-164402-7438a99. Failed predictions on record: F2-4 per dump, XS-3 bound at N = 64, XS-4.",
  "Lead: G1 OPEN item 9 and first_source request 1 are done (gw_diag binio + gauge.tt_strain; runs B-20261121-130433-3658490 and B-20261121-125606-e2ebf60). The verifier3 README wordings (F5, X1, '39 per cent', Weyl-6 construction) are applied in waves/README items 1 and 2.",
  "Core (information, no action): along (1,2,0), the continuum-TT data of z4c_linear_wave have a discrete divergence (4.1e-4 relative at 16 cells). The Gamma constraint damping turns it into a non-TT part of 2.1e-5 of the wave at N = 16, falling as N^-6. This is harmless for the TT and Psi_4 diagnostics."
 ]
}


# Batch 4a of 2026-11-21 morning (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 4a (2026-11-21, 07:45-08:41 PST). Branch track/B-emd-gw pushed at eb7232f2. The pause flag was not set. No card time was used.\n\nEstablished (all four predictions held; L4-L7 were committed in 9015cd1f before any run):\n- L4: I remeasured the waves F2 runs (k = 2 pi (1,2,0)) with verifier3's own code. The errors match the waves values to 2.9e-4 relative or better. The convergence orders (amplitude 6.73/6.80/6.73, phase 5.51/5.15/4.83) match to the third digit. Run B-20261121-154933-a79da09.\n- L5: The XS cross-polarization errors at dt = 0.001 match to 4e-5 relative or better. The time part of the error at N = 64 is 1.42992e-7 (amplitude) and 2.57038e-7 (phase), using verifier3's own e(0.01). Same run.\n- L6: I reran first_source round 3's conv_compare and p16_compare from their registered inputs. The summaries are byte-identical (run -155017-9aec47a).\n- L7: verifier_c18's summary reruns byte for byte (run -155045-343bee1): 116 numbers, 103 within 1 per cent, none contradicted.\n- Figures were looked at. The review is in tracks/B-emd-gw/stage/REVIEW-wave3.md, section \"Batch 4a\".\n- One small fix: the P13 rms in first_source/README.md now names its window (80 <= a <= 140) and its interpolation.\n- I accepted first_source's decision not to run 128^3 at 8 particles per cell. After shell crossing the particle effect (1.4e-4) is about a hundredth of the mesh difference (1.3e-2), so the run would not change the conclusion.\n\nFailed predictions (on record in the package journals; none from this session):\n- first_source: P11(c') K2 at 32^3; the (1 + eps^2) test at a = 20; P14(c) at a = 10; P16'(i) and (ii) at a = 12; P16'(iv).\n- waves: F2-4 per dump; the XS-3 bound at N = 64; XS-4.\n- No run failed this session.\n\nGates:\n- G0 was signed on 2026-11-19; its package is unchanged.\n- G1 is NOT met. Criteria 1 and 2 are met; criterion 3 is struck (decision 0013).\n- `nrpic-stage verify` passes on 5a1c117f with 0 failed checks. `nrpic-stage report` gives FAIL, on C18 only.\n- C18 is met in part. Ledger lines 34-36, 49-63, 70-71, 124, 199 and 217 have no independent recomputation yet.\n- The note v3 wordings are also still owed.\n\nCard-hours: 0 this session; 2.51 of 40 in total.\n\nMessages: 7 inbox messages acknowledged; 3 posted (2 to orch, 1 info to core).\n\nPackages left open (listed in HANDOFF.md): flrw_conv (J1 and P1 ran but are not analysed; J2 and J3 not submitted), shear (deck fix and smoke run still to do), population (G3 design).\n\nNo run of B is queued or running.\n\nKey files: /data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/{OPEN.md,CHECKLIST.md,STAGE_REPORT.md}, /data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/HANDOFF.md",
 "gates_complete": [],
 "failed": [
  "first_source round 3 (batch 2b): P11(c') K2 A-ratio at 32^3 (3.06 vs 3.43 +-10%); (1 + eps^2) test at a = 20 (Q = 1.10-1.16); P14(c) at a = 10; P16'(i), (ii) at a = 12; P16'(iv) noise-noise box-mode prediction",
  "waves round 1 (batch 3): F2-4 per-dump Gamma band at the nodes; XS-3 bound at N = 64 (2.76e-10 vs 2e-10); XS-4 (the plus rounding does not grow with the step count)",
  "G1 C18 still open in part: ledger lines 34-36, 49-63, 70-71, 124, 199, 217 not recomputed by an independent agent",
  "This session: no failed prediction (L4-L7 held) and no failed run"
 ],
 "next": [
  "verifier_c18b: a fresh verifier package (processors only, artefacts only) on ledger lines 34-36, 49-63, 70-71, 124, 199, 217 (stage/G1/OPEN.md item 1), or the orchestrator's ruling that the wave-1 scouting rows move to G2; then nrpic-stage report G1 and the gate request",
  "note v3: the wordings of verifier3 and verifier_c18 into the ledger and main.tex (rows 101, 118-119, 125, 168, 197, and the range of the (1 + eps^2) test); then registered run_all, compile, check and read the pages",
  "G2 legs: flrw_conv (analyse J1 B-20261120-222955-c8e16e3 and P1 -223006-24448ac; submit J2 and J3, 1.25 card-h, with the core-v0.6 executable) and shear (nprobe = 0 fix, smoke run, series S1-S4)"
 ],
 "requests_to_orch": [
  "c18-remaining-rows (outbox 20261121T155410Z): either schedule verifier_c18b in B's next batch, or rule that the wave-1 scouting rows 34-36 and 49-63 move to G2 and C18 is judged on the rest",
  "next-batch-packages-of-b (outbox 20261121T155410Z): verifier_c18b, then note v3 (which can run beside it), then a short lead session for the G1 report and gate request; then flrw_conv and shear",
  "note-pdf-size (outbox 20261121T065447Z): still open"
 ],
 "runs_pending": []
}


# Batch 4b of 2026-11-21 (B-emd-gw)

## B-emd-gw:stage/G1/verifier_c18b
{
 "status": "done",
 "established": [
  "Ledger lines 34-36, 49-63, 70-71, 124, 199 and 217 were recomputed from the raw outputs with my own code: 58 numbers on 22 lines. 56 are CONFIRMED, line 59 (two numbers) is NOT CONFIRMED as worded, and none are WRONG. Report: tracks/B-emd-gw/stage/G1/VERIFIER-C18b.md",
  "Line 59 is NOT CONFIRMED as worded: the printed 0.00706 and 0.00203 are the largest of five dump epochs (a = 22, 25, 30, 35, 41.9), not the largest over a = 22-42. The largest over all cstat records is 0.00751 (a = 22.56) and 0.00254 (a = 23.31), 6 and 25 per cent higher (run B-20261121-170003-23f500e)",
  "Lines 49-58 and 60 (pancake) are CONFIRMED: crossings 21.03/21.81/21.38/21.27/21.55/21.22/22.85/22.28/21.35; differences at a = 10 0.003216/0.003203/0.003202/0.05168, ratio 16.14; Zel'dovich departures; Hr/Mr from cstat; plane symmetry 4.51e-14 and 1.25e-12. My own mean |H| from the field dumps equals the code's Hr_mean to 1e-9 where the times coincide (B-20261121-170003-23f500e)",
  "Line 56: the 'a = 10' values are those of the record at a = 9.96. At a = 10.00 they are 4 and 12 per cent higher, because the two-per-cell curve oscillates there",
  "Lines 34-36, 61, 63, 70, 71 are CONFIRMED (B-20261121-170159-535438f). Line 34: the printed 0.81 and 3.57 are values on a sampled grid; the closed form 12 sqrt(delta/0.56) gives 0.802 and 3.586 at the endpoints (1 per cent). Cost rates were rebuilt from the AthenaK logs (checksums match). Line 61 matches sacct (1023 s and 710 s). The ellipsoid energy agrees at 50 digits; the second-order lapse is -1.6449e-10 and -9.8696e-10",
  "Line 63 is CONFIRMED (1.914e-7, 7.002e-8, 6.046e-8). Provenance gap: the cstat.hst of runs/cosmo/dtexp_test/lim behind the third value (sha256 ed6353a8...) is not a checksummed input of manifest B-emd-gw-20261115-115414-7ffbde1",
  "Line 124 is CONFIRMED: medians 0.001205 (magnetic Weyl) and 0.01385 (flat TT strain) over the 13 restart dumps with 1.5 < a <= 64. Restart reader checked against the t = 0 field dump; B_ij checked on an analytic wave to 5e-16. Including the dump at a = 64.07 gives 0.00185 and 0.0157 (B-20261121-171152-4241a93)",
  "Line 199 is CONFIRMED: momentum residuals 7.6287e-4 and 2.8278e-4 match id.json to 4e-15. The Hamiltonian residual 3.699e-11 is reproduced only with cubic B-spline interpolation of psi; cubic Lagrange gives 1.0e-9 and linear 3.0e-9 (all negligible against the 1.04 term). New finding: the momentum residual lies entirely on the Nyquist planes of the mesh (B-20261121-170611-c616c57)",
  "Line 217 is CONFIRMED: 30 pairs. All printed values match the helper's comparison files to three digits. My own reduction matches exactly or to 1.6e-9; with the track's ODE tolerance it gives 1.9607e-12, the printed value (B-20261121-171519-ad8f227)",
  "A first pancake pass (run B-20261121-165713-459347e) had a reader bug of mine (one Newtonian sheet not wrapped into the box); it is superseded and kept on record. Two sub-predictions failed and are recorded in JOURNAL.md: the exact-sheet crossing offset is +0.029, not 4e-4, because a lattice point sits on the density peak; and the Hamiltonian residual is about 1e-9 with my first interpolant"
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/VERIFIER-C18b.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/scripts/pancake.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/scripts/small_rows.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/scripts/residuals.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/scripts/weyl.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/scripts/r2second.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/results/",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/verifier_c18b/figs/",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261121-170003-23f500e/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261121-170159-535438f/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261121-170611-c616c57/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261121-171152-4241a93/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261121-171519-ad8f227/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261121-165713-459347e/manifest.json"
 ],
 "commits": [
  "eb2a795f verifier_c18b: predictions for the C18 rows still without an independent value",
  "3fc8366e verifier_c18b: outcomes for ledger lines 34-36, 49-61, 63, 70, 71",
  "b908a248 verifier_c18b: outcomes for ledger lines 124, 199, 217",
  "9dbedcfc verifier_c18b: VERIFIER-C18b.md, 56 of 58 numbers confirmed, line 59 not confirmed as worded, none wrong",
  "dc213b08 verifier_c18b: closing journal entry (pushed to origin/track/B-emd-gw, fast-forward)"
 ],
 "failed_or_open": [
  "Ledger line 59 needs rewording or new values in note v3: 'largest at the dumps a = 22, 25, 30, 35, 42', or print 0.0075 and 0.0025",
  "Optional wording for line 34 (printed values are on a sampled delta grid; closed-form endpoints 0.802 and 3.59) and line 56 (values at the nearest record, a = 9.96)",
  "Line 63: the provenance gap (cstat.hst not among the manifest's checksummed inputs) is not fixed; the request is to the lead",
  "Not done, outside this package's ledger-row list: P16' per-shell fractions and P16'(v) of round 3",
  "Not checked: what AthenaK's finite differences do with the momentum-source part on the Nyquist planes in the jittered data"
 ],
 "requests": [
  "To the B-emd-gw lead (note v3): reword or recompute ledger line 59; optionally state the sampling behind lines 34 and 56; add the cstat.hst of runs/cosmo/dtexp_test/lim (sha256 ed6353a8...) to the checksummed inputs of the run behind line 63, or cite it with its checksum",
  "No requests to other owners"
 ]
}


# Batch 5 of 2026-11-21 afternoon (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 5 (2026-11-21, 12:19-13:10 PST). Everything is committed and pushed to track/B-emd-gw (tip 866e0331).\n\nEstablished:\n- G1 package closed. The ledger rows VERIFIER-C18b asked about (34, 56, 59, 63) are reworded. The v3 corrections owed to earlier verifiers are made (rows 101, 118, 125, 168, 197), and the (1 + eps^2) sentence now carries its range with a new ledger row. Ledger runs B-20261121-202548-3c3de2f, -202758-544416e and -203254-928275f; the note was rebuilt with 0 undefined references and 0 overfull boxes, and the manuscript checker is as clean as for v2. CHECKLIST item C18 is now PASS, and stage/G1/OPEN.md holds nothing owed by the gate.\n- I checked verifier_c18b independently with my own reader (run B-20261121-203426-ea1e945; figure looked at). Over all records the largest values of line 59 are 0.00751 and 0.00254; the printed 0.00706 and 0.00203 are the maxima over the five dumps, so the verifier is right. Its two reruns (pancake.py, small_rows.py) reproduce its outputs byte for byte. Written up in stage/REVIEW-wave3.md, section \"Batch 5\".\n- Shear smoke run (B-20261121-202359-d12511c), after the nprobe = 0 fix: cos(theta) = 1.43108e-3 against 1.43117e-3 linear. Prediction met.\n- flrw_conv J2 (B-20261121-202304-dc3020e): all three cases reached a = 1001, using 0.35 card-hours against 0.57 estimated. Not yet analysed.\n\nFailed:\n- Shear series run B-20261121-202503-abdf6f0 failed at the initial data: a negative fan value was read as an option (my error). Fixed and resubmitted.\n- In shear series 1 (B-20261121-202830-417af0c), the lapse_harmonic = 1 case S1_n64_lap1 was stopped by the guard at t = 0.578 (non-finite Khat). Cause not established (RISKS R18).\n- The ray analysis failed for L2 at N_y = 32, 64 and 128 (NaN in the transport step).\n- My prediction that the population initial data would reach the 1e-9 outer tolerance is likely to fail: it contracts by about 0.48 per outer iteration. The sequencer accepts the data at an outer change below 1e-7.\n\nGates: G0 is signed. G1 is complete for the independent review in my judgement. nrpic-stage verify fails one check only: four G2 runs of this session were still running when it read them. All other checks pass (11 of 11 scripts rerun, 22 of 22 regenerated files equal). See STAGE_REPORT.md, lead's assessment for batch 5.\n\nCard-hours: 0.35 used (J2). About 4 more are queued against G2: J3 2.4-3.1, and the population runs 0.2-0.6 each.\n\nRuns still going:\n- J3, B-20261121-202335-3e6a898: Slurm 4825, a chain at 128^3 to a = 1001 with the v0.3 executable, output in scratch/B-emd-gw/B-20261121-202335-3e6a898/.\n- Population initial data, B-20261121-202946-ec4a156: processors, output in .../gr_L8_n128/.\n- The sequencer (pid 2548041; log and state in scratch/B-emd-gw/sequencer/; stop with a STOP file there) closes these runs when they end. It submits the population GR chain pop_s028_gr once the data converge and a card slot is free, then the sigma1 = 0.014 data and their chain. tracks/B-emd-gw/cards/README.md says how to see and stop it.\n\nRequests to orch (outbox): g1-package-complete (independent review), and chain-dependency-and-proc-name (nrpic-run cannot pass a Slurm dependency or a process name to chains).",
 "gates_complete": [
  "G1"
 ],
 "failed": [
  "Run B-20261121-202503-abdf6f0 (shear series 1, first launch) failed at the initial data: a negative fan value was read as an option (my error in run_cases.py); fixed and resubmitted as B-20261121-202830-417af0c",
  "Shear case S1_n64_lap1 (lapse_harmonic = 1) was stopped by the guard at t = 0.578 (non-finite Khat); prediction P10 cannot be judged; cause unknown (RISKS R18)",
  "Shear ray analysis failed for L2_n32, L2_n64 and L2_n128 (NaN in the transport step of analyze_rays.py)",
  "Prediction that the population initial data (128^3, L = 8, sigma1 = 0.028) reach the 1e-9 outer tolerance within 18 iterations is likely to fail (contraction about 0.48 per iteration); the sequencer accepts the data below 1e-7",
  "nrpic-stage verify G1 fails the runs check only because four G2 runs were still running when it read them"
 ],
 "next": [
  "Analyse flrw_conv J1, P1, J2 and J3 (when the chain ends) against predictions PF1-PF6 and PB1-PB5, with figures (G2 criterion a)",
  "Shear: write the summary script (Richardson extrapolation per case, figures), judge P4-P12, and find the causes of the lapse = 1 guard stop and of the L2 analysis NaN",
  "Population: when the sequencer's GR chain has run, read the first full-GR box against predictions G1-G4 (halo finder on snapshots, TT strain from the double-precision dumps, comparison with the Newtonian fidL8 run)"
 ],
 "requests_to_orch": [
  "Independent review of stage/G1 of B-emd-gw and the gate decision (outbox 20261121T210947Z__to-orch__g1-package-complete). If the runs check must pass first, verify can be rerun after chain B-20261121-202335-3e6a898 ends",
  "Harness: nrpic-run submit cannot pass a Slurm dependency or PROC_NAME to submit_chain.sh or gpu_batch.sh. Requested: --after JOBID and --proc-name, or one shared sequencer for all owners (outbox 20261121T205723Z__to-orch__chain-dependency-and-proc-name)"
 ],
 "runs_pending": [
  "B-20261121-202335-3e6a898: flrw_conv J3, Slurm 4825, a chain at 128^3 to a = 1001 with the v0.3 executable (2.4-3.1 card-hours); output in scratch/B-emd-gw/B-20261121-202335-3e6a898/; the sequencer closes it",
  "B-20261121-202946-ec4a156: population initial data at 128^3, L = 8, sigma1 = 0.028 (processors); output in scratch/B-emd-gw/B-20261121-202946-ec4a156/gr_L8_n128/",
  "Queued in the sequencer (pid 2548041; scratch/B-emd-gw/sequencer/; queue tracks/B-emd-gw/cards/queue.json): pop_s028_gr (full-GR chain, 128^3, L = 8, to a = 143, v0.6 executable), then pop_s014_ic (processors) and pop_s014_gr (card)"
 ]
}


# Batch 6 of 2026-11-21 afternoon (B-emd-gw)

## B-emd-gw:flrw_conv
{
 "status": "partial",
 "established": [
  "VERDICT on G2 criterion (a) at 16, 32 and 64 cells: MET, with one stated floor. The 128^3 row (J3) is still running, so the verdict is not yet final at 128 cells. Details: tracks/B-emd-gw/flrw_conv/README.md section 'Verdict' and JOURNAL entries 7, 9, 10, 11.",
  "Leg F, lattices (homogeneous dust, a = 1 to 1000). Largest scale-factor error from the extrema of alpha: 3.81e-7 (16 cells), 1.86e-7 (32), 1.23e-8 (64). From 32 to 64 cells it falls by 15.1, i.e. fourth order in the step. At 32 cells, 8 and 27 particles per cell match 1 per cell to 2.3e-12 relative. Hamiltonian constraint Hr_max is at most 1.8e-7. Analysis run B-20261121-211951-b735833 on data runs P1 B-20261120-223006-24448ac, J1 B-20261120-222955-c8e16e3 and J2 B-20261121-202304-dc3020e.",
  "Leg F with position noise (largest error 5.3e-5 at amplitude A2, 16 cells). The noise part of the alpha extrema scales as 1 : 0.32 : 0.16 for 1, 8, 27 particles per cell (predicted 1 : 0.354 : 0.192). It is 10.0 times larger at A2 than at A1, and scales as 1 : 0.54 : 0.26 for 16, 32, 64 cells (predicted proportional to the cell size h). The noise part of the volume at a = 30 scales as 1 : 0.10 : 0.030 with particles per cell (predicted 1/N_c) and is independent of the mesh to within 40 percent. Same analysis run, B-20261121-211951-b735833.",
  "Optional Poisson-like start (P2, run B-20261121-212128-67b349a; displacements up to half a cell, 32 cells, 1 per cell). The scale factor stays sub-percent to a = 1000. Largest errors: alpha extrema 4.69e-3, chi extrema 4.26e-3, proper volume 2.93e-3, mean K 2.13e-3. The noise part of the volume follows the A^2 law to 10 percent (3.7e-4 at a = 30, 1.86e-3 at a = 300). Analysis run B-20261121-220428-7367d5e.",
  "Leg B, test B of arXiv:1904.07841 (references checked in kb-data/raw/arxiv/1904.07841/v2/src/Main.tex lines 413-415, 629, 633 and 673). Largest |f - f_ref| from the density estimators: 8.4e-5 (16 cells), 6.5e-6 (32), 4.9e-6 (64). Here f_ref = a/(a + 3/k^2) for delta, which is the relativistic dictionary at the box scale and differs from the Einstein-de Sitter value 1 by 0.12 at a = 1.1; f_ref = 1 for delta_*. The plateau of the f error (median over a >= 3) is 6.7e-5, 4.9e-6, 3.0e-7: fourth order in the mesh. At 32 cells with particle number it is 4.9e-6, 1.2e-6, 1.5e-6 for 1, 8, 27 per cell, where the mesh part of 32 cells remains. Analysis run B-20261121-211956-b30627b.",
  "Provisional 128^3 row from the partial J3 output (records to a = 189.5; run B-20261121-220441-06021c4). The f plateau on 3 <= a <= 180 is 6.8e-5, 4.8e-6, 2.4e-7, 2.6e-8 for 16, 32, 64, 128 cells, so it is still converging. The early part (a <= 2) is 4.85e-6 at 128 cells, the same as at 64.",
  "The floor has been traced to its cause by runs that could have refuted it: P3 (run B-20261121-220450-e011c57), P4 (run B-20261121-222813-560158b), analysis run B-20261121-225745-773ffab. It is a start error of the step, second order in the step limit. Halving the limit from 0.002 to 0.001 changes D_*/A a by 1.47e-6; halving again to 0.0005 changes it by 3.5e-7 (ratio 4.2). Extrapolating, the limit 0.002 puts -1.9e-6 into the amplitude, which matches the flat -1.76e-6 amplitude error at 128 cells. At the production limit 0.01 the error would be about 25 times larger, about 5e-5 (JUDGEMENT; not run). The card and processor executables agree to 7e-8 at the same step.",
  "The potential estimator (from chi) is the weakest. |f_phi - 1| is up to 3.1e-3 at 16 cells and 1.7e-4 at 64. It is set by an oscillation of period 2.342 in conformal time, a speed of 1/sqrt(3), which is the gauge speed of the slicing (JUDGEMENT: a gauge wave). Its amplitude falls with mesh and with particle number. Run B-20261121-211956-b30627b.",
  "Failed predictions are recorded in the journal: PF6 in part (the alpha extrema are about 2x the predicted size; the Hamiltonian constraint of the noise runs grows to order one with negative cell densities from the compensated cloud, while the scale factor is unaffected); PB1 for the potential estimator; PB2 at 16 cells; the PB3 floor; PB4 for the amplitude (1 per cell differs from 8 and 27 by 4.5e-5); P2 'alpha noise part constant' (it triples by a = 300); the J3 amplitude prediction (provisional: -1.76e-6 at 128 cells against -7.2e-7 at 64); and P3 'the step is not the cause'. The P4 second-order prediction held.",
  "Card time: J1 0.31, J2 0.35, J3 segment 1 0.83 card-hours by Slurm accounting. J3 needs about 1.2 more, so the package will total about 2.7 card-hours against its cap of 2.5. Running J3 to a = 1001 was the lead's choice under decision 0025. No card job was submitted in batch 6; P2, P3 and P4 ran on processors with 6 threads."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/scripts/flrwlib.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/scripts/analyze_f.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/scripts/analyze_b.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/scripts/analyze_step.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/inputs/runs.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/inputs/runs_j3_partial.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/inputs/runs_step.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/inputs/cpu_p2.list",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/inputs/cpu_p3.list",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/inputs/cpu_p4.list",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/figs/",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/flrw_conv/results/",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261121-211951-b735833/",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261121-211956-b30627b/",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261121-220428-7367d5e/",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261121-220441-06021c4/",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261121-225745-773ffab/"
 ],
 "commits": [
  "e54164d0 flrw_conv: case map of J1, P1, J2 and the analysis to run (entry 6)",
  "b7358334 flrw_conv: analysis scripts v2",
  "2fe08cdc flrw_conv: legs F and B at 16-64 cells meet criterion (a); failed sub-predictions recorded; prediction of P2",
  "67b349a2 flrw_conv: journal entry 7 range corrected",
  "cf9a2d51 flrw_conv: reader keeps last segment of restarted records; step test P3 prediction (entry 8)",
  "96a3170c flrw_conv: README with verdict, results tables, pending J3, card time; figures and JSON",
  "ef76318c flrw_conv: case map gains P2",
  "973b6431 flrw_conv: P2 keeps scale factor within 4.7e-3; provisional 128^3 row",
  "a6822177 flrw_conv: case map of step test P3",
  "560158b9 flrw_conv: P3 refutes 'step not the cause'; P4 prediction",
  "12ec42da flrw_conv: README with P2, provisional 128^3, step test, run list",
  "2372e228 flrw_conv: step-test case map gains P4",
  "6b3bd860 flrw_conv: amplitude floor is the start error of the step, second order; README verdict final pending J3",
  "5c8997aa flrw_conv: entry 11 correction",
  "16000696 flrw_conv: entry 11 time stamp",
  "plus the nrpic-run manifest commits of runs B-20261121-211524-e54164d, -211626-e2a4df8, -211951-b735833, -211956-b30627b, -212128-67b349a, -220428-7367d5e, -220441-06021c4, -220450-e011c57, -222718-311b50f, -222813-560158b, -225745-773ffab"
 ],
 "failed_or_open": [
  "Pending: J3 = run B-20261121-202335-3e6a898, a chain of submit_chain.sh (leg B at 128^3 to a = 1001). Segment 1 (Slurm 4825) ran 12:44-13:34 PST to t = 25.5 (a = 189). Segment 2 is Slurm 4849, PENDING at 14:59 PST, with about 13,600 steps left. Predictions (JOURNAL entries 4, 8, 9): the f plateau keeps converging (2.6e-8 provisionally); the early part stays about 5e-6 in f; the amplitude error stays near -1.8e-6 (a step floor, not a mesh floor). Batch 6 rules: I did not touch the chain.",
  "Not pushed. The helper instructions say 'Do not push' and forbid git pull, so the commits on track/B-emd-gw are local (23 ahead of origin, including other helpers' commits). The lead must pull and push.",
  "Not tested: the early part of the f error (about 5e-6 for a <= 2 at 64 and 128 cells) could not be separated from the step at 32 cells, because the plateau there (5.6e-6) is just as large. The part of the fitted decaying mode that does not depend on the step (about 3.3e-6 at 32 cells, 1 per cell, after extrapolation) has no identified cause (TO VERIFY).",
  "Not run: test B at the production step limit 0.01. I estimate a start error of about 5e-5 in the amplitude (JUDGEMENT). Also not run: a 64^3 step series that would confirm the second-order start error at 64 cells.",
  "Not done: a 64^3 run with more than one particle per cell, so the particle-number leg exists only at 32 cells. Not requested by the brief beyond 32 cells."
 ],
 "requests": [
  "To the lead: after the J3 chain ends, add \"b_n128_p1\": \"B-20261121-202335-3e6a898\" to tracks/B-emd-gw/flrw_conv/inputs/runs.json, rerun scripts/analyze_b.py as a registered run (the reader handles restarted segments), and record the outcome against entries 4, 8 and 9. The package will exceed its 2.5 card-hour cap by about 0.2 if J3 completes.",
  "To the lead: push branch track/B-emd-gw (the helper did not push).",
  "To the lead (optional, cards, about 0.1 card-hour): run test B at 64^3 to a = 9 with step limits 0.002, 0.001 and 0.0005. This would confirm the second-order start error and separate the early f floor from the plateau. Also run test B at the production limit 0.01 to measure the start error the science runs carry (predicted about 5e-5 in the amplitude).",
  "To core (no action needed for criterion (a)): the relative momentum constraint Mr in .cstat.hst is rounding divided by rounding on a homogeneous slice. It reads 1.41 for lattices at rest while |M| is about 1e-11 (run B-20261121-211951-b735833). A floor in its denominator, or a note in the format description, would prevent misreading it."
 ]
}

## B-emd-gw:gate-G1
{
 "gate": "G1",
 "recommendation": "PASS WITH RESERVATIONS. Review: /data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G1/GATE_REVIEW.md, commit 16e95534 on track/B-emd-gw, pushed. No tag stage/B-emd-gw/G1-pass-* existed when the review started.",
 "reasons": [
  "Criterion 1 (the two diagnostics agree on analytic linear waves) is met. My own registered run B-20261121-212222-3260317 read the raw double-precision dumps of test F at N = 16, 32, 48 and 64. It used AthenaK's upstream reader, plus my own TT projector, helicity basis and full nonlinear Weyl E and B. It reproduces every amplitude and phase error the track states: within 0.8 per cent for amplitude and 0.16 per cent for phase. The local orders agree within 0.02. The fourth-order Weyl route lies on its stencil symbol to 1e-7 of the deviation.",
  "After evolution the two routes differ by 1.3e-10 of the wave at every N. My run B-20261121-212429-7812339 (amplitude scan at N = 16) shows this is a third-order effect: it scales exactly as A^2 (ratio 100.01 for ten times the amplitude) and grows as t^2. It is not a defect of either diagnostic.",
  "Criterion 2 (the Newtonian baseline reproduces the scaling of the literature) is met. I read the cited lines of arXiv:2403.15126 (pII_GW_Vir_C2_Arx.tex:1007, 1031, 1074): delta_L^(7/2), sigma^(7/2), omega_peak proportional to sigma^(3/2), Omega_GW proportional to sigma^(7/2). From the raw Newtonian-mode histories, the code holds the single-patch (2 alpha)^(7/2) law across four alphas to a spread of 7.5e-15 and 3.1e-14. The crossing time converges at order 2.28 to within 5e-5 of the ODE value.",
  "Criterion 3 (stand-in matter) is struck by decision 0013 and counts as not applicable.",
  "The common items are met: baseline results without the NRPIC coupling, interface proposals (35 outbox messages, answered in core's REQUESTS_B.md), the schematics, and the working note (21 pages, 0 undefined references, 0 overfull boxes; every data row of the ledger names a run). Four verifier reports cover every ledger row (C18b: 56 of 58 confirmed, none wrong; line 59 reworded). Failed runs and failed predictions are on record. I looked at six figures with Read: fig_waves, fig_newton, schem_architecture, schem_dataflow and my two figures.",
  "I reran harness/bin/nrpic-stage verify B-emd-gw G1 on 43834604. It fails only the 'runs' check, on G2 runs still in flight when it read them: flrw_conv chain J3 (B-20261121-202335-3e6a898, still submitted) and the population initial data (B-20261121-202946-ec4a156, completed by 21:31 UTC). Neither is G1 evidence. All other checks pass: rerun 11 of 11 scripts, compare and regenerate 22 of 22 files, figure scripts, style, package. The verify outputs are kept in scratch/B-emd-gw/gate_review_G1/, and the stage copies were restored to their committed state.",
  "Two of my own sub-predictions failed and are recorded in GATE_REVIEW.md. F1: the two helicities differ by 1.6e-3 and 3.6e-3 of the error at N = 48 and 64, which is at the rounding level. F4: the spectral Weyl and TT routes differ by 1.3e-10, above the 1e-10 I predicted but below the 1e-9 refutation threshold. Before the registered runs I ran one unregistered debugging pass by hand; its numbers are not used. No card-hours were used."
 ],
 "reservations": [
  "Criterion 1 wording: the package's agreement levels (1.2e-11 in the ledger, <= 6.4e-11 in the report) depend on how the Weyl tensor is constructed. State the agreement as linear-order agreement with a measured third-order difference proportional to A^2 t^2 (1.3e-10 for A = 1e-6 after four periods), and name the construction in the ledger row.",
  "The pipeline is validated only on single-mode linear waves (one direction per test, amplitude 1e-6). At linear order the Weyl route is an algebraic re-expression of the TT route (verifier3, weakest point 1). The regime of the science runs (scalar tidal fields, shift, power up to the Nyquist scale) still needs a check at G2.",
  "Criterion 2 rests on an exact symmetry of the Newtonian single-patch problem. The energy constant converges at first order only: 0.0621, 0.0772 and 0.0855 at 32, 64 and 128 cells against the ODE value 0.0946. The ensemble average of arXiv:2403.15126 is not redone. The Omega-today exponent (7/2 at line 1074 against 5/2 from its eq. result_OmZ) stays [TO VERIFY].",
  "The architecture schematic predates core-v0.6: it still marks the species quadrupole history and the improved Newtonian force as to be written.",
  "The manuscript checker was not rerun on note v3.",
  "This review did not recheck test X or F2. Verifier3 covered X; the lead remeasured F2 with verifier3's code (run B-20261121-154933-a79da09).",
  "The harness verdict will stay FAIL on 'runs' until the G2 chain flrw_conv J3 (B-20261121-202335-3e6a898) finishes; rerun verify after that."
 ]
}


# Batch 10a of 2026-11-22 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 10a (2026-11-22, 17:45 to 18:35 PST). Everything is pushed to track/B-emd-gw (last commit d4d09515).\n\nWhy the full-GR population run never reached the cards: the sequencer was running (pid 2548041), but it was stuck without writing anything to its log. Its first card entry, pop_s028_gr, needed an outer change of psi below 1e-7. The sigma1 = 0.028 initial data (B-20261121-202946-ec4a156) stopped at 3.25e-7 after the 18 fixed outer iterations; the change was still falling, by about 0.66 per iteration. Card entries go out in file order, so pop_s014_gr waited behind it even though its own data had converged (7.3e-8, B-20261121-211707-d795743). It was not the allotment and not the card queue.\n\nFix:\n- pop_s014_gr was submitted at 17:48 as B-20261123-014847-f295ab4 (Slurm 4921; chain, v0.6 executable, cfl 0.25, zero shift, no lapse_leak).\n- The 0.028 data are being re-solved with 36 outer iterations (make_ic --outer, B-20261123-014850-7b7d986). pop_s028_gr now queues behind it.\n- The sequencer now writes a 'waiting:' line saying why an entry waits. I stopped it with the STOP file, changed the file, and restarted it (pid 2942856).\n\nflrw_conv is closed: the 128-cell member (J3 = B-20261121-202335-3e6a898, 2.00 card-h) is in, and the analysis was rerun (B-20261123-015452-18d2956). G2 criterion (a) is met at 16-128 cells:\n- growth-rate plateau 2.8e-8, a factor 10.9 below 64 cells;\n- largest |f - f_ref| 5.0e-6, all of it in the first e-fold;\n- amplitude floor 1.8e-6, which I attribute to the start step from runs at 32 cells.\nI queued J4 (B-20261123-015905-7a30278, Slurm 4922) to test that floor at 128 cells; its predictions J4a-c are written first.\n\nShear series 1 summary (B-20261123-015919-dec4392):\n- S1, S2 and S4 converge to within 1e-5 of linear theory.\n- M1 (-3.4e-4) and L1 (-5.0e-3) are inside the paper's bounds.\n- P5, P6 and P11 are met.\n\nFailed predictions:\n- population: outer change below 1e-9 (both amplitudes);\n- flrw_conv J3: 128-cell amplitude error at most a quarter of 64-cell;\n- shear P4: Hamiltonian-constraint order (8.5 and 14.3, predicted 16);\n- shear P7: S3 order (it does not converge monotonically);\n- shear P8: M2 sign (+3.45e-3);\n- shear P12: constraint means rise with N_y at small HL.\n\nNot judged: shear L2 (ray analysis gives NaN) and P10 (the f = 1 lapse run stopped at the guard). No new run failed. The figures were looked at; defects are noted in the journals.\n\nGates:\n- G0 and G1 are signed. The formal G1 verify rerun is still going (pid 2996426); its results files will be uncommitted when it ends.\n- G2 package started (stage/G2: CHECKLIST, EVIDENCE, OPEN, STAGE_REPORT, verdict FAIL). C4, C7, C12, C19 and C20 pass, C8 does not apply, 14 items open. G2 is not met.\n- I stopped the G2 verify because it was reading the same files as the G1 verify; it needs a rerun.\n\nCard-hours: none used this session. Toward G2: 2.68 used, 3.95 reserved.\n\nInbox acknowledged (3). One outbox note to the orchestrator (information only).",
 "gates_complete": [],
 "failed": [
  "population step 1: 'outer change of psi below 1e-9 within 18 iterations' refuted (3.25e-7 at sigma1 0.028, B-20261121-202946-ec4a156; 7.3e-8 at 0.014, B-20261121-211707-d795743); 0.028 data not used, re-solve queued",
  "flrw_conv J3: '|e_D| at 128^3 at most a quarter of 64^3' fails (final): 1.83e-6 vs 1.37e-6 (B-20261123-015452-18d2956)",
  "flrw_conv PB1 for the potential estimator (1.72e-4 > 1e-4 after a = 2 at 128 cells, as at 32/64)",
  "shear P4: Hamiltonian constraint at t = 0 converges by 8.5 and 14.3 per doubling, predicted >= 16 (B-20261123-015919-dec4392)",
  "shear P7 for S3: order not defined (non-monotone over N_y = 32-128)",
  "shear P8: M2 Delta = +3.45e-3, predicted negative",
  "shear P12: constraint means do not fall by 4 per doubling for S2, S3, S4; at HL = 1/16 and 1/128 they rise with N_y",
  "shear P9 for L2 and P10 not judgeable: L2 ray analysis returns NaN at every N_y; f = 1 lapse leg stopped at the guard (series run B-20261121-202830-417af0c, closed as failed in batch 5)"
 ],
 "next": [
  "Read pop_s014_gr (B-20261123-014847-f295ab4) when it ends against predictions G1-G4: halos and TT strain compared with Newtonian fidL8 by sigma1*a scaling and with DESIGN.md's signal estimate; then pop_s028_gr once the re-solve (B-20261123-014850-7b7d986) meets R1-R3",
  "Read J4 (B-20261123-015905-7a30278) against J4a-c to test the cause of the 128-cell amplitude floor; commit the G1 VERIFY_RESULTS when pid 2996426 ends, rerun nrpic-stage verify and report for G2",
  "Shear on processors: diagnose the L2 NaN arrival, the f = 1 guard stop (gauge leg of the G2 three-way convergence) and S3 at N_y = 256"
 ],
 "requests_to_orch": [
  "None to decide. Information (outbox 20261123T020159Z__to-orch__population-run-on-the-cards): B's sequencer waited without logging anything on an entry whose condition never held, and its file-order rule blocked every later card entry. Other owners' sequencers built from B's design may have the same gap; worth checking their logs."
 ],
 "runs_pending": [
  "B-20261123-014847-f295ab4 pop_s014_gr: full-GR population box 128^3, L=8, sigma1=0.014, to a=143 (Slurm 4921 pending, chain; output scratch/B-emd-gw/B-20261123-014847-f295ab4/; read by population/JOURNAL.md G1-G4)",
  "B-20261123-015905-7a30278 flrw_conv J4: 128-cell step test (Slurm 4922 pending, batch; output scratch/B-emd-gw/B-20261123-015905-7a30278/<case>/; read by analyze_step.py, predictions J4a-c in flrw_conv/JOURNAL.md entry 13)",
  "B-20261123-014850-7b7d986 pop_s028_ic2: re-solve of sigma1=0.028 data, 36 outer iterations (processors, background, about 75 min; output .../gr_L8_n128/; predictions R1-R3); the sequencer then submits pop_s028_gr",
  "nrpic-stage verify B-emd-gw G1 (pid 2996426, background; writes stage/G1/VERIFY_RESULTS.{md,json}, uncommitted; log scratch/B-emd-gw/tmp/verify_G1_20261122.log)",
  "Sequencer pid 2942856 (scratch/B-emd-gw/sequencer/) closes these runs and submits pop_s028_gr when its data converge and a card slot is free"
 ]
}


# Batch 11b of 2026-11-24 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 11b, resumed session (2026-11-24 09:23-09:40 PST). The earlier session stopped at the pause flag around 07:20. All commits are pushed (track/B-emd-gw at 087cc94a).\n\nEstablished:\n- Stage verify: G1 passes (formal rerun after the chains ended). G2 fails on one check only: four runs were still open. Results are in tracks/B-emd-gw/stage/G{1,2}/VERIFY_RESULTS.md.\n- Shear series 6 (B-20261124-140856-911ded9) is closed. Summary runs B-20261124-172623-03699f5 and -172643-d1e88c7 produced shear/figs/fig_ppc.png, which now has a mesh panel; I looked at it.\n  - At 4 particles per cell along y, L2 is -0.822, -0.831, -0.839 at N_y = 64, 128, 256. The differences are 9.4e-3 and 7.9e-3, an order of about 0.25, and each refinement moves away from CosmoGRaPH's -0.8183.\n  - The prediction holds as written, but only just. L2 is reported as not converged in this code; SPEC item 5 is met only formally.\n- The sequencer (pid 168802) is alive and has not stalled. Both its card slots were taken by jobs held in the priority partition.\n- Newtonian reference moved from the held card job 5167 (cancelled before it ran) to two processor runs, B-20261124-172958-fc4a2cf and -73b0662. The gauge leg took the freed card slot: B-20261124-173547-11afdaf, Slurm 5176.\n- The 256^3 leg in the queue now writes a restart file every 1.0 in t (decision 0032 item 2).\n- G2 package updated: CHECKLIST items C1, C2 and C9, OPEN.md and the report. REVIEW-wave3 has a \"Batch 11b\" section; STATUS, HANDOFF, JOURNAL and RISKS (R19) are rewritten.\n\nFailed:\n- The time part of prediction N1p: the processor runs take 33 s per step, about 13 h, against 0.5-3 h predicted.\n- The time part of I3 (256^3 initial data in 3-8 h) will likely fail; not judged yet.\n- Card job 5167 is on record as failed (exit 1), but it never started.\n- One figure defect, fixed: the reference line in fig_ppc shared a colour with a data series.\n\nGates: G0 and G1 are signed. G2 is not met. It still lacks:\n- a mesh-converged L2, or an explained cause for its mesh dependence;\n- a gauge leg at three meshes (C2, C11);\n- the population box's gauge, particle and mesh legs;\n- an explanation of the 0.028 halo-core stop;\n- the products C6, C17 and C18.\n\nCard-hours: none used this session; 3.42 used toward G2 so far. 2.5 are reserved by pending jobs 5169 and 5176.\n\nRequest sent to core (outbox 20261124T173601Z): test the Fourier Newtonian solver with the threaded build. Inbox empty.",
 "gates_complete": [],
 "failed": [
  "population N1p time part: Newtonian reference on one processor core runs at 33 s per step (about 13 h against the predicted 0.5-3 h; judged from the measured rate, final when runs B-20261124-172958-fc4a2cf and -73b0662 end)",
  "population I3 time part (256^3 initial data in 3-8 h) likely to fail at about 16 min per outer iteration; not yet judged",
  "card job 5167 (B-20261124-131438-5d7e049) cancelled by the lead before it ran; manifest records failed (exit 1)",
  "shear series 6: prediction held only as written; L2 does not converge in the mesh at 4 per cell (order about 0.25, moving away from CosmoGRaPH), so SPEC item 5 is only formally met",
  "stage verify G2 FAIL on the runs check (four open runs; every other check PASS)"
 ],
 "next": [
  "Read the Newtonian reference when it ends (about 22:30 PST): sequencer analysis pop_newton128_an, then compare_newton.py against B-20261124-131918-e71996f (N2-N4), giving the halo-by-halo GR-minus-Newton statement",
  "When the cards return: X0-X3 (Slurm 5169) for the cause of the 0.028 core stop (R21), and the gauge leg (Slurm 5176, GD1-GD3); then the particle and mesh legs once their initial data converge (Q1-Q2, M1-M4, R22)",
  "Shear: design and predict an amplitude between M2 and L2 with no stream crossing before t_A, at N_y = 64, 128, 256 with 4 per cell (cause of L2's mesh dependence, R19); then G2 products C11, C17, C18, C6 and a fresh stage verify G2 once the open runs close"
 ],
 "requests_to_orch": [
  "The request in outbox 20261124T134243Z (stage verify with incremental checksums) still stands: each stage verify of B takes about an hour.",
  "Information: B moved its Newtonian reference from the held cards to processors and cancelled card job 5167 before it ran. Its manifest says 'failed (exit 1)' but it never started; please do not count it as a failed science run."
 ],
 "runs_pending": [
  "B-20261124-172958-fc4a2cf: Newtonian reference newton_s014 on one processor core, output scratch/B-emd-gw/B-20261124-172958-fc4a2cf/newton_s014; the sequencer closes it and starts pop_newton128_an",
  "B-20261124-172958-73b0662: Newtonian reference newton_s028 on one processor core, output scratch/B-emd-gw/B-20261124-172958-73b0662/newton_s028",
  "B-20261124-135029-3fe13f6: initial data 128^3 x 8 per cell on processors (outer 16 at 09:30), scratch/B-emd-gw/<id>/gr_L8_n128; feeds card chain pop_s014_gr_p8",
  "B-20261124-135030-b54972f: initial data 256^3 on processors (outer 13 at 09:30), scratch/B-emd-gw/<id>/gr_L8_n256; feeds card chain pop_s014_gr256",
  "B-20261124-133533-cb0bb7d (Slurm 5169, pending in the priority partition): X0-X3 restarts of the 0.028 run, scratch/B-emd-gw/<id>/x0_ctrl..x3_f1",
  "B-20261124-173547-11afdaf (Slurm 5176, pending): gauge leg pop_s014_gr_gd card chain, scratch/B-emd-gw/<id>/",
  "sequencer pid 168802 (alive): will submit pop_s014_gr_p8 and pop_s014_gr256 card chains after their initial data converge and a slot frees"
 ]
}


# Batch 12 of 2026-11-24 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "Batch 12 session of B-emd-gw (2026-11-24, 13:00-13:15 PST). The one aim is done: this owner's waiting card runs are in the shared queue. No analysis or stage work was done.\n\nEstablished:\n- sacct from 11:30 shows two B jobs cancelled at 11:57:29, both before they started: Slurm 5169 (B-20261124-133533-cb0bb7d, X0-X3 restarts) and 5176 (B-20261124-173547-11afdaf, gauge leg). Neither had produced anything beyond launch files, so both are closed as stopped and were added to the queue again as new runs, not continued in place.\n- The initial data for the particle and mesh legs had finished. B-20261124-135029-3fe13f6 was already closed. B-20261124-135030-b54972f (256^3) ended at 11:56 with exit 0; I closed it as completed. Both meet the old sequencer's start conditions (outer change about 8.4e-10, below 1e-7; Hamiltonian residual 2-3e-11, below 1e-9; from gr_L8_n*/id.json).\n- Queue ids I added, all at priority 2 because G2 items 1, 3 and C2 wait for them:\n  - q0004, pop_s014_gr_gd: gauge leg, B-20261124-210431-6bf48af, Slurm 5208, pending.\n  - q0005, pop_s028_stopx: X0-X3, B-20261124-210432-6c4d005, Slurm 5209, pending.\n  - q0006, pop_s014_gr_p8: particle leg, starts after q0005.\n  - q0007, pop_s014_gr256: mesh leg, starts after q0004.\n- The `--after` pairs keep at most two B jobs in Slurm at once. The old queue file tracks/B-emd-gw/cards/queue.json is marked retired so the sequencer is not restarted.\n- Records: HANDOFF.md has the queue ids next to the predictions that read each run (population/JOURNAL 05:58 X0-X3, 06:10 Q1-Q2 and M1-M4, 06:30 GD1-GD3). STATUS.md has a \"cards\" line and a JOURNAL.md entry was added. The orchestrator's two messages are acknowledged. Pushed track/B-emd-gw at 33194d9e.\n\nFailed: no runs or predictions failed in this session.\n\nGates: G0 and G1 are signed. G2 is not met (stage/G2/OPEN.md) and was not touched this session.\n\nCard-hours: none used this session. The four runs in the queue are allowed up to 9.5 card-hours (2 + 0.5 + 2 + 5). G2 total used so far: 3.42 of 40.\n\nNext:\n1. When the Newtonian processor runs end (about 22:30 PST), close them by hand and start the analysis the sequencer used to start (pop_newton128_an). Then compare against the GR run with compare_newton.py and judge N1p and N2-N4.\n2. When q0004 to q0007 finish, close each run with nrpic-run finish and judge GD1-GD3, X0-X3, Q1-Q2 and M1-M4. Judge I3 for both initial-data solves.\n3. Write the `--cmd` wrapper tracks/B-emd-gw/cards/continue_chain.sh (tested with a dry run) before any chain is cut. Then do the shear amplitude design (R19) and the remaining G2 products (C11, C17, C18, C6).\n\nRunning: two processor runs, B-20261124-172958-fc4a2cf and -73b0662, writing to scratch/B-emd-gw/<id>/newton_s0xx/.",
 "gates_complete": [],
 "failed": [],
 "next": [
  "Close the Newtonian processor runs B-20261124-172958-fc4a2cf and -73b0662 when they end (about 22:30 PST), submit the analysis pop_newton128_an by hand (argv in cards/queue.json), run compare_newton.py, judge N1p and N2-N4",
  "When q0004-q0007 are done, close each run with nrpic-run finish and judge GD1-GD3, X0-X3, Q1-Q2, M1-M4; judge I3 for B-20261124-135029-3fe13f6 and -135030-b54972f",
  "Write and dry-run tracks/B-emd-gw/cards/continue_chain.sh for cut chains; then shear amplitude design (R19) and G2 products C11, C17, C18, C6"
 ],
 "requests_to_orch": [
  "Requests still open from earlier sessions: incremental checksums in nrpic-stage verify (outbox 20261124T134243Z)",
  "Note: four B entries (q0004-q0007) are at priority 2 because G2 items 1, 3 and C2 of tracks/B-emd-gw/stage/G2/OPEN.md wait for them; lower them if the reproduction or another gate needs the slots first"
 ],
 "runs_pending": [
  "q0004 pop_s014_gr_gd: B-20261124-210431-6bf48af (Slurm 5208, pending), output scratch/B-emd-gw/B-20261124-210431-6bf48af/",
  "q0005 pop_s028_stopx: B-20261124-210432-6c4d005 (Slurm 5209, pending), output scratch/B-emd-gw/B-20261124-210432-6c4d005/{x0_ctrl,x1_cfl125,x2_gd,x3_f1}",
  "q0006 pop_s014_gr_p8: waiting in the shared queue after q0005",
  "q0007 pop_s014_gr256: waiting in the shared queue after q0004",
  "processor B-20261124-172958-fc4a2cf (newton_s014) and B-20261124-172958-73b0662 (newton_s028), end about 22:30 PST, output scratch/B-emd-gw/<id>/newton_s0xx/"
 ]
}


# Batch 17 of 2026-11-25 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 17 (2026-11-25 03:46-04:35 PST). Branch track/B-emd-gw pushed (c552d07ba).\nESTABLISHED (population/JOURNAL.md 2026-11-25 04:00, 04:10, 04:20; stage/REVIEW-wave3.md \"Batch 17\"):\n- Gauge leg q0004 (B-20261124-210431-6bf48af, Gamma-driver shift, 128^3, reached a = 143): with the shift, the high-k TT Omega above 16 k_f is 950 times smaller than with zero shift at a = 121 (2.1e-7 against 2.0e-4). So the late-time high-k \"excess\" of the zero-shift box came from the coordinates, not from radiation or mesh error (GD3 holds). The strain tracks the particles' near field (correlation >= 0.93) to a = 132. Hr_mean is 4.8 times lower; Mr_mean is unchanged. Analysis B-20261125-115558-2ab4161, comparison -120818-1dfae55, figs/pop_legs.png.\n- Stop of the 0.028 box, q0005 (B-20261124-210432-6c4d005; analysis B-20261125-115619-ad8b3f4, figs/pop_stop028.png): X0 repeats the stop to every digit (t = 9.0865) and X1 with half the step stops 0.008 earlier. X2 with the shift passes the stop to a = 36 with K < 0 everywhere. The zero shift is implicated.\n- Particle leg q0006 (8 per cell, B-20261124-223926-33194d9): reached a = 94.8 (cut, see below). Mr_mean is 2-5 times lower; the strain and the high-k excess are identical to 1 per cell (analysis -115657-91b61ec, comparison -121830-9ecb59c). I3 holds for both initial-data solves.\nFAILED (on record):\n- X2 refuted (predicted to stop; it passes).\n- X3 never ran: setup error of batch 11, a restart refused z4c/dt_lightspeed.\n- GD1 time part: 0.185 card-h, predicted 0.2-0.5.\n- GD2 mass part: largest halos 10-16 per cent heavier in the shifted gauge.\n- Q1 part 2: the high-k excess does not change with 8 per cell.\n- Q2: mass at a = 64 off by a factor 1.41.\n- q0006 chain cut at a = 94.8 by the v0.6 segment cap after two preemptions; closed as failed. Batch X0-X3 closed as failed (exit 3).\nGATES: G0 and G1 are signed. G2 is not met; stage/G2/OPEN.md maps each missing item to the run that serves it. Verify was run with --no-checksums (a full pass takes about an hour): every check passed except 'runs' (seven runs still open). STAGE_REPORT regenerated.\nCARD-HOURS: none submitted by this session. Runs closed this session used 0.85 (0.185 + 0.048 + 0.620). Toward G2 4.27.\nQUEUE: kept q0007 (mesh leg); added q0042 (p8 continuation) and q0044 (shifted 0.028 box), predictions P8C1-2 and S1-S3 written first. q0043 was removed and re-added as q0044 with --after.\nRUNNING:\n- q0007 B-20261125-093500-242d3a3: mesh leg, Slurm 5283 pending, in scratch/B-emd-gw/<id>.\n- Newtonian analysis B-20261125-122434-060d53d, detached processor run (N2-N4).\n- nrpic-run finish of B-20261124-172958-73b0662 may be cut at session end.\nOutbox: one request to core (restart parameters). Four inbox messages acknowledged.",
 "gates_complete": [],
 "failed": [
  "X2 prediction refuted: the Gamma-driver restart of the 0.028 box passes the zero-shift stop to a = 36 (B-20261124-210432-6c4d005)",
  "X3 not run: restart refused command-line parameter z4c/dt_lightspeed (setup error of batch 11); batch closed as failed exit 3",
  "GD1 time part: 0.185 card-h against predicted 0.2-0.5 (B-20261124-210431-6bf48af)",
  "GD2 mass part: largest halos +10 to +16 per cent in the shifted gauge, predicted within 5 (B-20261125-120818-1dfae55)",
  "Q1 second part: high-k excess unchanged with 8 particles per cell (B-20261125-121830-9ecb59c)",
  "Q2 mass at a = 64: ratio 1.41 against 5 per cent",
  "Particle-leg chain B-20261124-223926-33194d9 cut at a = 94.8 by the v0.6 MAX_SEGMENTS cap after two preemptions; closed as failed",
  "N1p time part (earlier, on record): Newtonian processor runs took about 12.5 h each"
 ],
 "next": [
  "Close and read the Newtonian reference analysis B-20261125-122434-060d53d; run compare_newton.py against both GR gauges (N2-N4; halo masses depend on the gauge, R23)",
  "Read q0042 (p8 continuation: P8C, then Q1 at a = 141 over both directories), q0044 (shifted 0.028 box: S1-S3) and q0007 (256^3 mesh leg: M1-M4) when they end; decide on a shifted-gauge run at a second mesh for the C2/C11 gauge leg",
  "G2 writing without cards: note sections (C17), schematics (C16), one script per figure (C15), reproducibility list (C6); then a fresh verifier (C18) and stage verify with checksums"
 ],
 "requests_to_orch": [
  "No ruling is needed this batch. A finding for Tracks A and C: in a periodic zero-shift box a collapsing halo core crunches in coordinates and stops the run, and a Gamma-driver shift passes that point (population/JOURNAL 2026-11-25 04:00).",
  "Still open from 20261124T134243Z: incremental checksums in nrpic-stage verify. Finishing runs of 45-62 GB took 30-40 min each this batch."
 ],
 "runs_pending": [
  "q0007 pop_s014_gr256: B-20261125-093500-242d3a3, Slurm 5283 pending, segment 2 of 5; output scratch/B-emd-gw/B-20261125-093500-242d3a3",
  "q0042 pop_s014_gr_p8_cont: waiting in the shared queue (batch restart of rst/pop.00008.rst to a = 143)",
  "q0044 pop_s028_gd2: waiting after q0042 (0.028 box with Gamma-driver shift from t = 8 to a = 143)",
  "B-20261125-122434-060d53d: Newtonian reference analysis, detached processor run, output scratch/B-emd-gw/B-20261125-122434-060d53d",
  "nrpic-run finish of B-20261124-172958-73b0662 (newton_s028) may be cut at session end; rerun if its manifest still says running"
 ]
}


# Batch 21 of 2026-11-25 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 21 (2026-11-25, 08:56 to 09:24 PST, processors only, no card-hours used). Everything is committed and pushed (track/B-emd-gw at 5100a2286).\n\nWhat is established:\n- The Newtonian reference analysis B-20261125-122434-060d53d is closed (exit 0). Its package copies (results/analysis_n128.json and three figures) had been left uncommitted; they are committed now.\n- compare_newton.py was run against both relativistic gauges: B-20261125-165836-70b17b6 (zero shift) and B-20261125-165845-0621554 (Gamma driver). I recomputed every number from the JSON and looked at both figures.\n- N2 holds in both gauges. Halo counts stay inside the noise band at every catalogue. At a = 121 all ten largest halos are matched, with median mass differences of 2.5% (zero shift) and 2.8% (Gamma driver).\n- N3 holds: in the Newtonian runs, amplitude 0.028 at a matches 0.014 at 2a.\n- Cause of the N4 excess found (the run that could have refuted it is B-20261125-170535-84c9ba5): analyze_gr.py deposits the rest-mass weight W psi^6 stored in the GR particle file as if it were Newtonian mass (2.8% spread). With equal masses, the GR and Newtonian particles agree within 6% at a = 2.3 to 36. Their velocities agree within 0.6%, and the GR metric agrees with the Newtonian particles within 11% at a = 4 to 36.\n- Halo masses depend on the gauge (risk R23). For the largest halo, zero shift gives 2 to 5% below Newton and the Gamma driver 7 to 11% above. The earlier statement that the two gauges \"bracket\" the Newtonian mass is withdrawn.\n- G2 products that need no card:\n  - Note section VI (the population box in two gauges against the Newtonian mode) and ledger Table VIII (G2 numbers with run ids).\n  - Figure fig_pop_gauge.py and the G2 schematics (architecture and timeline on release core-v0.7), all from run B-20261125-171148-563a6f0 and all looked at.\n  - The note compiles; the manuscript checker passes with --compile (0 undefined references, 0 overfull boxes), and I read the new pages.\n- Also: stage/G2/REPRODUCE.md (C6), C16 marked PASS, REVIEW-wave3 batch 21 section, OPEN.md rewritten, new risk R25 (mass weight in GR particle files). Posted an info note on it to all owners, and acknowledged three inbox messages.\n\nWhat failed:\n- N4 failed in both parts. The radiated part gave a ratio of 0.29 against the predicted factor of 2 (B-20261125-172136-3e920ab); its cause is untested.\n- GN1 (shifted gauge closer to Newton) was refuted. GN2 failed after a = 36.\n- NB1 was refuted: the excess is not the grid.\n- VC1 failed in its second part, and VC2's side statements failed.\n- The first band run, B-20261125-170051-49ada01, compared quantities in different units. It stays on record; the corrected rerun is B-20261125-170116-0b635a0.\n\nGate status: G0 and G1 are signed. G2 is not met: 10 items are open. Stage verify without checksums passes every check except \"runs\", because q0007 is still in the queue.\n\nNext three actions:\n1. Rerun analyze_gr.py with equal masses (prediction first) and redo the particle-estimate numbers A1-A3 and GD3.\n2. Read q0042, q0044 and q0007 when they end, then the C1-C3/C11 sections of the note and a fresh verifier (C18).\n3. Split the package analysis scripts into one figure per script (C15), and add a halo mass by proper distance.\n\nRequests to the orchestrator: none.\n\nPending card runs (nothing partial was read):\n- q0007, B-20261125-093500-242d3a3: Slurm 5283 pending.\n- q0042: waiting.\n- q0044: waiting.\n\nOutputs will appear under scratch/B-emd-gw/<run id>/.",
 "gates_complete": [],
 "failed": [
  "N4 (population/JOURNAL 2026-11-24 05:48), quasi-static part: GR-particle Omega_qs is 11.7x the Newtonian at a = 2.3 and 1.17x at a = 36 (predicted within 10%). Cause found in B-20261125-170535-84c9ba5: analyze_gr.py deposits the rest-mass weight as mass.",
  "N4, radiated part: Omega_rad at a = 120 is 0.29 of the sigma^(7/2)-scaled fidL8 value (predicted within a factor 2), B-20261125-172136-3e920ab; cause not tested",
  "GN1 refuted: the Gamma driver does not bring halo masses closer to Newton (mean median |dM| 6.0% against 2.9% with zero shift)",
  "GN2 failed after a = 36: the N4 ratio differs between gauges (1.55 against 2.19 at a = 132)",
  "NB1 refuted: the N4 excess is not the 128^3 grid; nothing lies above 8 k_f before a = 40",
  "VC1 second part refuted: through one estimator the GR set still gives 11.6x at a = 2.3",
  "VC2 side statements failed: GR mass spread is 0.028 (predicted 1e-3 to 1e-2) and Newtonian 2e-4 (predicted round-off)",
  "Defective analysis run B-20261125-170051-49ada01 compared unlike units; on record, rerun B-20261125-170116-0b635a0"
 ],
 "next": [
  "Add an equal-mass option to population/scripts/analyze_gr.py hqs_particles. Write a prediction, rerun on B-20261123-014847-f295ab4 and B-20261124-210431-6bf48af (about 1 h on 2 cores), and redo the A1-A3 and GD3 particle-estimate numbers.",
  "When q0042, q0044 and q0007 end: finish the runs, judge P8C/Q1, S1-S3 and M1-M4, write C1-C3/C11 into note section VI, then a fresh G2 verifier on ledger Table VIII (C18).",
  "C15: split the figures drawn by analyze_b.py, analyze_f.py, analyze_gr.py and analyze.py into one script each. Add a proper-distance halo mass for R23, and repeat the N4 radiated test at one snapshot cadence."
 ],
 "requests_to_orch": [],
 "runs_pending": [
  "q0007 pop_s014_gr256: B-20261125-093500-242d3a3, Slurm 5283 pending (segment 2 of up to 5). Output: /data/haiyangw/nrpic/scratch/B-emd-gw/B-20261125-093500-242d3a3/. Read by M1-M4.",
  "q0042 pop_s014_gr_p8_cont: waiting in the shared queue (continuation of B-20261124-223926-33194d9 from t = 16). Read by P8C1-2 and Q1.",
  "q0044 pop_s028_gd2: waiting after q0042 (shifted 0.028 box from t = 8). Read by S1-S3."
 ]
}


# Batch 23 of 2026-11-25 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 23 (2026-11-25 18:17-19:13 PST). Everything is pushed to track/B-emd-gw at 6343c1317.\n\nEstablished (population/JOURNAL.md, entries 18:22-18:51):\n- q0007 (mesh leg, 256^3, zero shift, B-20261125-093500-242d3a3) stopped at a = 102 with non-finite fields, after the largest K in the box turned positive at a = 80. M1 is refuted and the run is closed as failed (3.23 card-h).\n- M4 cannot be judged at a = 141 because the run stopped first. Where it can be judged it fails: Hr 128^3/256^3 is 1.11-1.36 at a = 36-100. Mr barely changes (1.09-1.15).\n- q0042 (B-20261125-221742-5100a22): P8C1 and P8C2 hold (the continuation repeats the cut run to 4e-12). The constraint part of Q1 holds: Mr is 2.93 times smaller with 8 particles per cell at a = 141.\n- q0044 (B-20261126-011415-449c8ce): S1 holds; the shifted 0.028 box reaches a = 141 with Hr_mean 1.1e-2.\n- Histories: B-20261126-024849-87e72b7, figure looked at.\n- I added --equal-mass to analyze_gr.py (risk R25), plus dump times read from file headers and selection of times and runs.\n- Equal-mass halo comparisons (B-20261126-024936-1ee0a16, -024941-647553b): N2e and GN1e hold. The Gamma-driver gauge is closer to Newton (median |dM| 3.8% against 5.7% for zero shift). The rest-mass weight had made GR halos about 5% heavier, which reversed GN1 in batch 21; that verdict is withdrawn on record.\n- Note section VI, figure fig_pop_gauge (b) and the ledger are updated (B-20261126-025137-7686b91, compiled; manuscript checker not rerun).\n- Decision: the gauge needs testing at a second mesh. I wrote predictions GM1-GM4 first, then queued q0060 pop_s014_gr256_gd (256^3, Gamma driver, priority 2, ceiling 6 card-h).\n\nFailed predictions and defects: M1; M4 where reachable; GN1 (batch 21, withdrawn); the a' = 4a slip in S2/S3 (batch 17; judged at the same stage, a' = 2a); two journal header times I wrote without reading the clock (corrected in the journal). For about ten seconds the session ran seven processes, one over the six-core limit.\n\nGates: G0 and G1 are signed. G2 is not met. Open items:\n- C1, C2, C3, C11 wait for q0060.\n- M2, M3, the high-k part of Q1, and S2, S3 wait for three analyses that are still running.\n- C15 (one script per figure), C17 (checker, abstract and summary) and C18 (verifier) are writing work.\n- Stage verify without checksums passes everything except 'runs', which fails only because the three analyses are still open.\n\nCard-hours: none run by this session. Closed this session: 3.58 (q0007 3.23, q0042 0.22, q0044 0.13). G2 total is 7.86 of 40.\n\nNext:\n1. Close the three analyses, then judge M2, M3, Q1 high-k, S2 and S3 with compare_legs.py and judge_s028gd.py.\n2. Read q0060 against GM1-GM4.\n3. Do C15, then run a fresh G2 verifier.\n\nOutbox: an info message to all owners about GR particle masses and the zero-shift failure at 256^3. The inbox was empty.",
 "gates_complete": [],
 "failed": [
  "M1 refuted: 256^3 zero-shift mesh leg B-20261125-093500-242d3a3 stopped with non-finite fields at a = 102 (K_max > 0 from a = 80); run closed as failed",
  "M4 not judgeable at a = 141 (run stopped first) and fails where reachable: Hr ratio 128^3/256^3 1.11-1.36 at a = 36-100 against a bound of 2",
  "GN1 of batch 21 withdrawn: it was judged with GR rest-mass weights as masses; with equal masses GN1e holds and the Gamma driver is the closer gauge",
  "S2/S3 prediction text (batch 17) wrote a' = 4a for 'same stage' (correct is a' = 2a): recorded as a defect of the prediction, judged at the same stage",
  "Two journal header times this session ('18:35', '18:50') were not read from the clock; corrected in the 18:30 entry",
  "analyze_gr.py assumed one dump per 0.25 in t from the file index (wrong for the 256^3 chain); fixed before any 256^3 analysis"
 ],
 "next": [
  "Close B-20261126-022356-52c2460, -022403-82f6e69 and -022838-27fab1b (nrpic-run finish), then judge M2, M3, the Q1 high-k part (compare_legs.py) and S2, S3 (judge_s028gd.py), looking at each figure",
  "Read q0060 (256^3 Gamma driver) against GM1-GM4 when it ends; then close C2, C3 and C11 and write the G2 abstract and summary, running the manuscript checker",
  "C15 (one script per figure for analyze_b/analyze_f/analyze_gr/analyze); redo the strain parts of A1-A3 and GD3 with equal masses; then a fresh-context G2 verifier (C18) and stage verify --full"
 ],
 "requests_to_orch": [
  "None needed for G2. Information: B posted an info message to all owners (tracks/B-emd-gw/outbox/20261126T025649Z__to-all__gr-particle-mass-halos.md). Halo masses built from the masses in nrpic GR particle files carry the rest-mass weight and come out about 5% heavier. Separately, the zero-shift gauge fails at 256^3 in the periodic box."
 ],
 "runs_pending": [
  "q0060 pop_s014_gr256_gd (shared card queue, waiting, priority 2): 256^3 Gamma-driver box to a = 143, predictions GM1-GM4; output under scratch/B-emd-gw/<run id assigned at dispatch>/",
  "B-20261126-022356-52c2460 (processors, 3 workers, running): analyze_gr.py --equal-mass on the 256^3 zero-shift run, for M2 and M3; output scratch/B-emd-gw/B-20261126-022356-52c2460/analysis_gr_m256.json",
  "B-20261126-022403-82f6e69 (processors, 2 workers, running): analyze_gr.py --equal-mass on the shifted 0.028 box, input to S2 and S3; output scratch/B-emd-gw/B-20261126-022403-82f6e69/analysis_gr_s028gd.json",
  "B-20261126-022838-27fab1b (processors, 1 worker, running): the 8-per-cell leg joined to a = 141, for the Q1 high-k part; output scratch/B-emd-gw/B-20261126-022838-27fab1b/analysis_gr_p8u.json"
 ]
}


# Batch 28 of 2026-11-26 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 28 (2026-11-26, 13:20 to 14:04 PST). Branch track/B-emd-gw is pushed (36899cd1b) and the worktree is clean.\n\nEstablished:\n- q0060 (run B-20261126-105021-6343c13): the 256^3 Gamma-driver box reached a = 143 with no guard stop, and the largest K in the box stayed below zero after t = 9, so GM1 holds. The run is closed as completed: 3.75 card-h against a prediction of 3.5-5, which holds.\n- GM4 is refuted. Hr_mean at 128^3 over 256^3 is only 1.11 at a = 141 (1.1-1.4 at earlier epochs), while Mr_mean is 0.88, inside the predicted 20 per cent. Histories in B-20261126-212502-e9e4f4e.\n- The three detached analyses of batch 23 are closed and judged with equal particle masses (B-20261126-212541-b647c59, -212604-a508e94):\n  - M2: halo counts hold; the largest masses fail at a = 64-72 (ratios 1.35-1.37).\n  - M3: holds to a = 50; the band strain misses narrowly at a = 100 (1.214 against 1.2); the high-k part holds (4-23 times larger with the mesh).\n  - Q1 high-k part: refuted (8 per cell over 1 per cell 0.98-1.01).\n  - S2, S3: hold at the same stage a' = 2a (largest masses within 9 per cent, raw strain ratio 3.84-4.76).\n  - All figures were looked at.\n- C15 is done. The four multi-figure analysis scripts now write numbers only, and every G2 figure has a script of its own. All fifteen figures match the previous drawings pixel for pixel (B-20261126-213450-f833a78).\n- Note v3: section VI, the abstract, summary and ledger rows g2_gm1 to g2_s3 are written, and the schematics are refreshed (B-20261126-213742-dcee645, B-20261126-215051-2a5e90d). It compiles to 25 pages; the checker reports 0 undefined references and 0 overfull boxes.\n- Two requests went to orch; three inbox messages are acknowledged.\n\nFailed predictions: GM4 (first part), M2 largest masses at a = 64-72, M3 first part at a = 100, Q1 high-k part. No run failed.\n\nGates: G0 and G1 are signed. G2 is not complete:\n- C1 (shearing-dust L2) and C3 (constraints do not fall with the mesh at 1 particle per cell) fail as written; rulings requested.\n- C2 and C11 wait for the GM2/GM3 analysis.\n- C17 needs one GM paragraph; C18 needs the fresh verifier.\n- nrpic-stage verify (without checksums) fails only on 'runs', because the GM analysis is still running.\n\nCard-hours: none submitted this session; G2 total 11.61.\n\nStill running: processor analysis B-20261126-212212-c54d979 (GM2, GM3; 5 cores, started 13:22). Its output appears in scratch/B-emd-gw/B-20261126-212212-c54d979/analysis_gr_m256gd.json. Nothing of B is in the card queue.\n\nNext actions:\n1. Close the GM analysis; run compare_legs.py against the gauge leg with --halo-base set to the equal-mass catalogue; judge GM2 and GM3; then complete C2, C11 and the note paragraph.\n2. Apply the orchestrator's rulings on C1 and C3.\n3. After the fresh verifier (C18), run nrpic-stage verify --full and report.",
 "gates_complete": [],
 "failed": [
  "GM4 first part: Hr_mean 128^3/256^3 in the Gamma-driver gauge 1.11 at a = 141 (predicted >= 1.5, refuted below 1.2); B-20261126-212502-e9e4f4e",
  "M2 largest-mass part: 256^3/128^3 zero shift 1.37, 1.35 at a = 64, 72 (bound 10 per cent); B-20261126-212541-b647c59",
  "M3 first part at a = 100: band strain ratio 1.214 (bound 1.2); B-20261126-212541-b647c59",
  "Q1 high-k part: Omega_cor above 16 k_f, 8 over 1 per cell 0.98-1.01 at a = 56-132 (predicted at least 2x smaller); B-20261126-212541-b647c59",
  "G2 items failing as written (rulings requested): C1 shearing-dust L2 not mesh-converged; C3 constraints not falling with the mesh at one particle per cell"
 ],
 "next": [
  "Close B-20261126-212212-c54d979, run compare_legs.py --base B-20261125-115558-2ab4161/analysis_gr_gd.json --halo-base B-20261126-022407-87e8803/analysis_gr_gd.json --leg m256gd:<json> (registered), judge GM2/GM3 with the figure; then C2, C11 and the GM paragraph plus ledger row in note section VI (C17)",
  "Apply the orchestrator's rulings on C1 (L2) and C3 (constraint level follows particles per cell) to the G2 checklist",
  "After the fresh verifier's VERIFIER.md (C18): nrpic-stage verify B-emd-gw G2 --full and report for the gate review"
 ],
 "requests_to_orch": [
  "Rulings on two G2 items that fail as written (tracks/B-emd-gw/outbox/20261126T213945Z__to-orch__g2-rulings-l2-and-constraints.md): C1, shearing-dust L2 not converged in the mesh (failure on record now, or the stream-crossing-free run required for G2?). C3, the constraints fall with particles per cell but not with spacing at 1 particle per cell (judge under 0039 item 2(c), or require a mesh pair at fixed 8 per cell?)",
  "A fresh-context verifier for C18 of Track B's G2 once GM2/GM3 are in note section VI (tracks/B-emd-gw/outbox/20261126T213945Z__to-orch__g2-fresh-verifier-c18.md)"
 ],
 "runs_pending": [
  "B-20261126-212212-c54d979 (processor, registered, running since 13:22 PST, 5 cores): analyze_gr.py --equal-mass on the 256^3 Gamma-driver box for GM2/GM3; output scratch/B-emd-gw/B-20261126-212212-c54d979/analysis_gr_m256gd.json; close with nrpic-run finish"
 ]
}


# Batch 29 of 2026-11-26 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 29 (2026-11-26, 14:18 to 15:05 PST), following decision 0046 item 2. Everything is committed and pushed to track/B-emd-gw (66824b9b9).\n\nWhat is established:\n- C1, the shearing-dust run without stream crossing: series 7 (B-20261126-222544-f3a5176, judged by B-20261126-230056-294b265; I looked at series7.png). It uses beta = 0.125, H L = 4 and N_y = 64, 128, 256 at 4 particles per cell, on the release v0.8 processor build.\n  - No stream crosses before the light rays arrive at t_A = 4.118. The first crossing comes at t = 9.0 to 9.25.\n  - Delta is 0.053749, 0.053800 and 0.053821. The mesh differences are 5.1e-5 and 2.1e-5 (ratio 0.40, order 1.3). The Richardson value is 0.05383 with error 1.4e-5.\n  - So the observable converges with the mesh where streams do not cross, while L2 moved away with each refinement. L2's failure is now attributed to stream crossing, tested by a run that could have refuted it. L2 as run stays failed on record. Outcome entry: shear/JOURNAL.md 15:02.\n- The design estimate is recorded (B-20261126-222532-5ab01ea, nocross_design.py, figure looked at). New scripts: crossing.py and series7_judge.py.\n- C3: predictions C3a and C3b are written in population/JOURNAL 14:25. The 64^3 initial data at 8 per cell are running (B-20261126-222552-2e44186). Its first outer iteration matches the 128^3 data (change of psi 2.57e-4 against 2.58e-4).\n- GM2 and GM3 are not judged. The analysis they wait for was rerun in the background as B-20261126-221911-a0531db (4 workers).\n\nWhat failed:\n- The earlier GM analysis B-20261126-212212-c54d979 ended with SIGTERM after 42 minutes, with no output. It was closed as failed.\n- N7b constraint part: the constraint means fall only 1.0 to 1.4 times per mesh doubling (predicted at least 1.5). They sit at a floor of Hr 2.6e-6 and Mr 1.6e-4, four to five orders of magnitude below L2. No cause is named.\n- The design's claim of no crossing before tlim = 10 is refuted: the Zel'dovich estimate was too optimistic by a factor of 2 to 3.\n- The 64^3 initial data need about 3 hours, not the predicted 30 to 60 minutes.\n\nGate status: G0 and G1 are signed. G2 is not met. No stage package was made in this session.\n\nCard-hours: none used. Nothing of B is in the card queue; the C3 member is queued once its data exist. The exact queue line is in HANDOFF.md: priority 2, v0.8 card build, about 0.1 card-hour.",
 "gates_complete": [],
 "failed": [
  "B-20261126-212212-c54d979 (GM analysis): killed by SIGTERM with its session after 42 min, no output; closed failed and rerun as B-20261126-221911-a0531db",
  "N7b constraint part: Hr and Mr means over 1 <= t <= t_A fall only 1.32 and 1.07 (Hr) and 1.40 and 1.01 (Mr) per doubling, against the predicted 1.5 (series 7, B-20261126-230056-294b265)",
  "Design claim of no stream crossing before tlim = 10 at beta = 0.125 refuted: the streams cross at t = 9.0 to 9.25 (after t_A, so N7a holds)",
  "Wall-time expectation for the 64^3 initial data refuted: about 3 h, not 30-60 min (B-20261126-222552-2e44186)",
  "C1 (L2) and C3 (one particle per cell) stay failed as written on record (decision 0046)"
 ],
 "next": [
  "When B-20261126-222552-2e44186 ends (near 17:30 PST): nrpic-run finish, check meta.json (146 modes, sigma1 0.012343, residual below 1e-10), queue the 64^3 eight-per-cell card member with the HANDOFF line (priority 2, v0.8 card build), then judge C3a and C3b against the 128^3 member with fig_leg_histories.py",
  "When B-20261126-221911-a0531db ends: nrpic-run finish, register compare_legs.py (gauge base, equal-mass halo base), look at pop_legs.png, judge GM2 and GM3, then close C2 and C11",
  "Note section VI: paragraphs on GM2/GM3, series 7 (C1) and C3, with ledger rows (C17); update OPEN.md and CHECKLIST for C1 and C3 with the run ids; G2 stage collect, verify and report for the fresh verifier"
 ],
 "requests_to_orch": [
  "Decision 0046: C1's run without stream crossing is done and judged (series 7, B-20261126-222544-f3a5176 and B-20261126-230056-294b265; shear/JOURNAL 2026-11-26 15:02). The C3 mesh pair waits for its 64^3 initial data (about 17:30 PST) and then one card segment at priority 2. Please send the fresh verifier after C3 is read.",
  "No outbox post this session: there is no new request beyond the verifier that 0046 already schedules."
 ],
 "runs_pending": [
  "B-20261126-221911-a0531db: GM2/GM3 analysis, processor background, 4 workers; output in scratch/B-emd-gw/B-20261126-221911-a0531db/analysis_gr_m256gd.json; close with nrpic-run finish",
  "B-20261126-222552-2e44186: 64^3 initial data at 8 per cell for C3, processor background, about 3 h (end near 17:30 PST); output in scratch/B-emd-gw/B-20261126-222552-2e44186/gr_L8_n64/",
  "C3 card member (64^3, 8 per cell): not yet in the queue; queued after the initial data are checked, with the line in tracks/B-emd-gw/HANDOFF.md"
 ]
}


# Batch 34 of 2026-11-27 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 34 (2026-11-27 15:21 to 16:10 PST). The branch track/B-emd-gw is pushed (d5d09217a). The pause flag was absent the whole session.\n\nEstablished (all runs registered and closed; every figure looked at):\n- C3 step 1: the 64^3 initial data at eight particles per cell (B-20261126-222552-2e44186) have the same 146 modes and the same sigma1 as the 128^3 data (equal to 1e-16). The Hamiltonian residual is 1.2e-12.\n- C3 card member: q0070, run B-20261127-232258-37c6773, Slurm job 5524, core-v0.8 card build. It reached a = 143 with no guard stop, and K_max stayed below zero after t = 9.\n- C3 judgement (B-20261127-232628-1361e3b, c3_mesh_pair.png): with eight particles per cell held fixed, the late constraint means fall when the spacing halves. Hr_mean 64/128 is 1.64-2.34 after a = 36; Mr_mean is 1.71-2.16. At one particle per cell the same ratio is only 1.05-1.4.\n- GM2/GM3 (B-20261127-232236-7ab7aa2, on the analysis B-20261126-221911-a0531db): in the Gamma-driver gauge the band strain at 256^3 matches 128^3 to 1.1 per cent up to a = 64 and to 2.8 per cent up to a = 132.\n- C1: I recomputed series 7 (B-20261126-230056-294b265) from series7.json and confirmed it. Without stream crossing the observable converges: ratio of successive differences 0.40, Richardson error 1.4e-5.\n- Note v4 (B-20261127-232833-5891f77): section VI, abstract and summary updated, new ledger Table VIII. The prediction for the rebuild held (figures byte-equal, one new table). The checker is clean apart from earlier sections' known candidates; compile has 0 errors; pages 1, 15 and 26 read.\n- Stage G2: collect, a quick verify (--no-checksums) and report were run. Verify PASS with 0 failed checks (383 runs finished). The report verdict is FAIL only because C18 is open and there is no VERIFIER.md.\n- Records: OPEN.md, CHECKLIST.md, EVIDENCE.md, REPRODUCE.md and REVIEW-wave3.md (section \"Batch 34\") updated. RISKS: R28 retired, R29 new.\n\nFailed predictions (on record):\n- C3a failed as written before a = 31 (1.32 at a = 25 against the predicted 1.5) but is not refuted.\n- GM2, Omega part: 0.851 at a = 121 against the predicted 1.0-2.0.\n- GM3 in part: halo count at a = 121 (15 against 31, outside the counting band) and largest mass 1.32 at a = 64 and 1.13 at a = 121.\n- The step-1 wall time was 61 min against the predicted 30-60 min.\n- No run failed.\n\nGate status: G0 and G1 are signed. In my judgement G2 is complete for independent review: C1 and C3 pass under decision 0046 item 2 with their failures on record. C2 passes for the strain, with the halo catalogue's failure on record and a ruling requested. C18 is open.\n\nCard-hours this session: 0.038 (q0070). Total toward G2: 11.65.\n\nStill running: the full checksum pass `nrpic-stage verify B-emd-gw G2 --full`, started 16:08 PST, detached, PID 2643528. Its log is scratch/B-emd-gw/tmp/verify_full_b34.log and it writes stage/G2/VERIFY_RESULTS.md and .json.\n\nThe verifier should recompute first, in this order:\n1. C3 from the two cstat histories.\n2. Series 7 Delta and the crossing time from the snapshots.\n3. GM2 band strain and GM3 counts.\n4. Note Table VIII.",
 "gates_complete": [
  "G2"
 ],
 "failed": [
  "C3a failed as written before a = 31 (Hr ratio 1.32 at a = 25 against 1.5), not refuted (smallest value 1.64 at a >= 49)",
  "GM2 Omega part: Omega over all shells 256^3/128^3 = 0.851 at a = 121 against the predicted 1.0-2.0; not refuted (bound 0.8-3)",
  "GM3 in part: halo count 15 against 31 at a = 121, outside 2 sqrt(N) + 2; largest mass 1.32 at a = 64 and 1.13 at a = 121, against the 10 per cent predicted",
  "C3 step-1 wall time 61 min against the predicted 30-60 min; batch 29's extrapolation to 3 h was also wrong",
  "On record from batch 29: N7b constraint part (series-7 constraint floor not falling with the mesh); the design claim 'no crossing before tlim'"
 ],
 "next": [
  "Fresh-context verifier for C18 (orchestrator sends it), then answer every WRONG or NOT CONFIRMED item with registered runs, a note rerun and a stage re-report",
  "Read the detached --full verify (log scratch/B-emd-gw/tmp/verify_full_b34.log), commit VERIFY_RESULTS, regenerate STAGE_REPORT; for any checksum FAIL, say whether it bears on the gate",
  "G3 scope for the population at eight particles per cell in the Gamma-driver gauge; queue a 256^3 member at eight per cell if the GM3 ruling asks for it (prediction first)"
 ],
 "requests_to_orch": [
  "Send the fresh-context verifier for G2 C18 of B-emd-gw (outbox 20261127T234330Z__to-orch__g2-package-ready-verifier.md; the list of what to recompute first is at the end of stage/G2/OPEN.md)",
  "Rule on G2 C2: is a halo catalogue that is not mesh-converged at one particle per cell (GM3, M2) acceptable with the failure on record, the strain being converged, or is a 256^3 member at eight per cell (about 1.5-3 card-h) required first? (outbox 20261127T234330Z__to-orch__g2-ruling-halo-catalogue-mesh.md)"
 ],
 "runs_pending": [
  "Detached nrpic-stage verify B-emd-gw G2 --full (PID 2643528, started 2026-11-27 16:08 PST on commit 631acef88): log /data/haiyangw/nrpic/scratch/B-emd-gw/tmp/verify_full_b34.log, results in tracks/B-emd-gw/stage/G2/VERIFY_RESULTS.md/.json (uncommitted until the next session)"
 ]
}


# Batch 35 of 2026-11-27 (B-emd-gw)

## B-emd-gw:stage/G2/verifier
{
 "status": "done",
 "established": [
  "I tested my own readers, flat TT projector and friends-of-friends finder on analytic cases first (run B-20261128-021054-577fc9d). All tests pass: a synthetic dump split into shuffled meshblocks and a synthetic particle file read back exactly; the projector returns a random TT field to 1.5e-16 and removes a pure-gauge field to 5e-32; FoF recovers clumps across the periodic face. One earlier unregistered dry run failed at the Nyquist planes; that failure is on record and was fixed before any claim was read.",
  "The linear-wave tests reproduce to every printed digit against exact solutions I wrote myself (B-20261128-021125-515c0cc). Flat wave F at N=16,32,48,64: amplitude error -1.4092e-4, -1.7174e-6, -1.5742e-7, -3.1218e-8; phase error 2.531e-4 down to 7.069e-7. Matter-era mode X, cross polarization: -7.048e-5, 1.317e-6, 4.250e-7, 1.399e-7. The plus-polarization departures at N=48 and 64 also reproduce (+2.6%/+10% amplitude, +10%/+39% phase).",
  "The box-mode strain in the Gamma-driver gauge (256^3 against 128^3) reproduces at 3 digits: largest deviation 0.010897 up to a=64 and 0.027699 up to a=132 (B-20261128-021923-351e31f). My raw strain from the dumps equals the analysis files to 1e-15. The gauge correction is 0.03-1.07% of the strain. Interpolating the 128^3 dumps in time (they lie 0.0082 later) changes the deviations only to 0.0115 and 0.0271. The TT measure over all shells (0.851) and above 16 k_f (0.805) at a=121 reproduce from the files.",
  "The high-k ratio (zero shift over Gamma driver above 16 k_f at a=121) reproduces as 945.6 from the files' corrected spectra. My raw ratio is 1700 against the files' 1864. The cause is found (B-20261128-022328-1a9d681): the files' spectrum stops at shell 64, dropping the cube's corner modes, which hold 9% of the Gamma-driver run's measure. With that cut my raw value equals the files' to 1e-15.",
  "My own FoF with equal particle masses reproduces the halo claims exactly (B-20261128-021413-6b4d7a1): at a=121, 108 (zero shift), 98 (Gamma driver) and 106 (Newtonian mode) halos of at least 100 particles. The ten largest halos differ from the Newtonian ones by a median 0.0264 and 0.0124 (claimed 0.0124 is 0.0123). For 256^3 against 128^3 in the Gamma-driver gauge: counts above the common limit 8/11 at a=64 and 15/31 at a=121, the latter outside the counting band; largest mass 1.3235 and 1.1279 times. My 256^3 catalogues match the lead's file.",
  "The stop of the 256^3 zero-shift box reproduces (B-20261128-022330-6e6076d): the largest K first turns positive at a=79.88; the last finite record is at a=101.25 with largest K 0.02244. In the Gamma-driver gauge after t=9 the largest K stays negative: -0.000844 (256^3) and -0.00141 (128^3).",
  "The constraints (C3) reproduce at 3 digits (B-20261128-021515-a6306af, B-20261128-022330-6e6076d). At eight particles per cell, 64^3 over 128^3: Hamiltonian ratio 1.324-2.340 over 25<=a<=141 and at least 1.638 from a=36; momentum ratio 1.715-2.159 from a=49. Gamma driver at one particle per cell: 1.105-1.36 with nearest-record pairing, as claimed. Particle leg at a=140.74: Hamiltonian 1.575 and momentum 2.932 times smaller at eight per cell. The continued run repeats the cut run to 4.23e-12.",
  "Shearing-dust series 7 reproduces (B-20261128-021337-d0c2105): Delta 0.0537486, 0.0538000, 0.0538206; ratio of differences 0.4007 (order 1.32); finest minus extrapolated -1.379e-5. My closed-form linear reference equals the files' to all digits. My own stream-crossing check from the particle snapshots finds no crossing before the rays arrive (t_A=4.12): smallest spacing 0.699 of the lattice spacing, first crossing at t=9.25, 9.25, 9.00. The constraint means over 1<=t<=t_A reproduce exactly (B-20261128-022420-5d1f804); the momentum mean falls only 1.5% from N_y=128 to 256.",
  "The L2 shearing case at four particles per cell does move away from CosmoGRaPH's -0.8183 with each refinement: distance 0.0035, 0.0129, 0.0208 at N_y=64, 128, 256, with a ratio of differences of 0.84, so it does not converge. It stays failed, as claimed.",
  "VERIFIER.md (sections 1-5 written before reading any lead verdict) says what G2 can and cannot claim. It can claim the strain's mesh convergence, the halo population matching the Newtonian mode, the breakdown of the zero shift, constraint convergence at eight per cell, and series-7 convergence. It cannot claim a mesh-converged halo catalogue at one particle per cell, convergence across gauges, an order of convergence for the constraints, or L2. Its section 6 agrees with the lead on C1 and C3, but says C2's gauge leg is a choice of gauge, not a convergence: the band strain differs by 20% between gauges at a=100.",
  "The lead's detached full checksum run (nrpic-stage verify B-emd-gw G2 --full, PID 2643528) ended at 18:21 PST: PASS, 0 failed checks, 13883 output files read again (1166.91 GB). It left stage/G2/VERIFY_RESULTS.md and .json modified and uncommitted; I did not touch them."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/vlib.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v0_tests.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v1_waves.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v2_strain.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v3_constraints.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v4_shear.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v5_halos.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v6_figs.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v7_highk.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/v8_shear_cstat.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/figs/v1_waves.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/figs/v2_strain.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/figs/v3_constraints.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/figs/v4_shear_crossing.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/stage/G2/verifier/figs/v5_halos.png",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/ (13 manifests B-20261128-021054-577fc9d to B-20261128-022420-5d1f804)"
 ],
 "commits": [
  "7778f837a B G2 verifier: predictions V0-V8 written before any recomputation",
  "577fc9d26 B G2 verifier: readers, TT projector, FoF and recomputation scripts V0-V7 (tested in dry runs)",
  "072e411ee B G2 verifier: mesh reader sizes in Python integers (int32 overflow; run B-20261128-021349-a57f21e failed on it)",
  "9bcadb61f readable constraint-ratio figure, shear label",
  "a6306af... pairing sensitivity of the constraint ratios (commit before run B-20261128-021515-a6306af)",
  "351e31f6e V2 pairs the two gauges' dumps within 1e-3 in t",
  "d182a2d... figure script for V1 and V4",
  "1a9d68186 V3 shell-cut check script; linear axis for the constraint figure",
  "d146688aa prediction V7c before it runs",
  "5d1f8048c V7c script",
  "b7a3f7a31 outcomes of V0-V7c",
  "b61c5f925 VERIFIER.md sections 1-5 written before reading the lead's verdicts",
  "8ad0f2001 ledger coverage and section 6 against the lead's verdicts",
  "420a9008a README run list, requests and summary",
  "cfa4835f8 journal and report times from the commit times",
  "08dc9ef51 state what of the lead's files was seen before the predictions",
  "plus the nrpic-run register/finish commits of the 13 runs; nothing pushed (per instructions)"
 ],
 "failed_or_open": [
  "The VERIFIER.md I wrote is at tracks/B-emd-gw/stage/G2/verifier/VERIFIER.md. My task allowed writes only under verifier/, so the lead must copy it to stage/G2/VERIFIER.md, the file the stage check looks for.",
  "Not reproduced: the zero-shift one-particle-per-cell Hamiltonian ratio 128^3/256^3. All three of my pairings give a maximum of 1.39-1.41 against the claimed 1.36 (Table VII) and 1.37 (Table VIII). The Table VII minimum of 1.11 over 36<=a<=100 is 1.13-1.17 in my readings. No conclusion changes; the note's '1.05 to 1.4' holds.",
  "Failed as written: my prediction that my raw high-k ratio would be within 10% of the files' (1700 against 1864). The cause is the files' shell cut at n/2, confirmed in a run that could have failed. The claimed 'about 950 times' depends on that cut by about 10%.",
  "Not checkable: L2's 'streams cross before the rays arrive'. Every L2 run wrote only the t=0 particle snapshot. The lead's own basis is a Zel'dovich estimate (t=2.1-2.2). That same estimate put series 7's crossing at 10.7-14.9, while the snapshots show 9.0-9.25, so it is not conservative as stated.",
  "Not recomputed (no statement): C7 (FLRW sub-percent and convergence), the particle-number leg of the strain (Q1), the corrected strain's gauge piece from the dumps (I used the files' corrected spectra), the 0.028 box, the zero-shift 256^3 halo counts, halo epochs other than a=64 and 121, the Weyl rows of Table V, and Tables I-VI. C18 as worded ('every number recomputed') is therefore not fully met; VERIFIER.md has a coverage section.",
  "Two registered V2 attempts failed on bugs of mine and stay on record: B-20261128-021349-a57f21e (int32 overflow) and B-20261128-021412-072e411 (exact time match).",
  "The worktree has uncommitted modifications to stage/G2/VERIFY_RESULTS.md and .json, left by the lead's --full verify. They are the lead's files and I did not touch them. Nothing pushed."
 ],
 "requests": [
  "To the lead (B-emd-gw): copy verifier/VERIFIER.md to stage/G2/VERIFIER.md.",
  "To the lead: apply or answer corrections a-e of VERIFIER.md section 5. (a) The note's 'from a ~ 36' for the momentum ratio should say a >= 49, since it reaches 1.45 at a = 36-49. (b) State the pairing used for, or correct, the zero-shift one-per-cell extremes of Tables VII and VIII. (c) State the shell cut at n/2 for the high-k measure. (d) Word L2's crossing before the rays arrive as an estimate, labelled [TO VERIFY]. (e) SPEC section 7 item 5 can be met by a series that does not converge; the criterion should ask for convergence first.",
  "To the lead and the gate review: record C2's gauge leg as an identified gauge dependence, not a convergence (the band strain differs by 20% between gauges at a=100), and the halo catalogue at one particle per cell as failed.",
  "To the lead: commit or regenerate stage/G2/VERIFY_RESULTS.{md,json}, modified by the --full verify (PASS, 0 failed checks). Its package line predates this report.",
  "None to other owners."
 ]
}


# Batch 37 of 2026-11-27 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 37 (2026-11-27, 18:56 to 19:16 PST). The pause flag was absent throughout.\n\nWhat is established:\n- The full checksum pass of batch 34 had been left uncommitted. It passed (0 failed checks, 13883 files, 1166.91 GB) and is now committed (397511402).\n- The verifier's report is copied to tracks/B-emd-gw/stage/G2/VERIFIER.md. I judged C18 PASS, limited to what it covers: the numbers the gate rests on, not every number in the ledger.\n- Corrections (a) to (e), all answered:\n  - (a) Wrong in the note. The 8-per-cell momentum ratio is 1.45-1.99 for 36<=a<49 and 1.71-2.16 from a=49.\n  - (b) A pairing effect. The 1-per-cell zero-shift Hamiltonian ratio is 1.05-1.37 at the catalogue epochs and 1.05-1.41 over every record (pair_ratio, B-20261128-030556-5ef9294). Table VII's 1.11 was not reproduced. A new ledger row shows the pairings; the conclusion stands.\n  - (c) The cut of the shells changes the high-k ratio by about 10 per cent (946 with the cut; raw 1864 with the cut, 1700 without). The note now says so.\n  - (d) L2's stream crossing before the rays arrive is an inference, not a measurement: no L2 snapshot exists after t=0, and the Zel'dovich estimate came late for series 7 (10.7-14.9 against 9.0-9.25 seen). The note is reworded.\n  - (e) Item 5 of shear/SPEC.md now asks for convergence first (dated amendment). No verdict changes.\n- The note was rebuilt as v5 (run_all B-20261128-030805-78634c0). It compiles with 0 undefined references and 0 overfull boxes; page 16 was read.\n- C2: the gauge leg is recorded as an identified gauge dependence, not a convergence. The halo catalogue at one particle per cell is recorded as FAILED.\n- The 256^3 member at eight particles per cell fits one 80 GiB card: 42-46 GiB by two models, at most 76 GiB in the worst case (B-20261128-030350-19295a4). It costs about 12.2 card-h (8-16), out of 28.36 left toward G2. Its initial data are running.\n\nWhat failed:\n- E2: I expected 4-7 card-h for the member; the estimate is 12.2.\n- P1 for Table VII: the epoch pairing gives 1.13, not 1.11.\n- P2 for the nearest-record pairing: it gives 1.50, a pairing artefact.\n- The first memory-fit run's card time (B-20261128-030214-20f2961) was a wrong division and is superseded.\n- No simulation failed.\n\nGates:\n- G0 and G1 are signed.\n- G2 is complete for the independent gate review in my judgement. The automated stage report says FAIL, from one check only: the still-running initial-data run B-20261128-030420-33ccdca. Every other check passes on a553fd8.\n\nCard-hours used this session: 0.\n\nRunning and pending:\n- Initial data B-20261128-030420",
 "gates_complete": [
  "G2"
 ],
 "failed": [
  "E2: card time of the 256^3 eight-per-cell member, 4-7 card-h expected, 12.2 estimated (B-20261128-030350-19295a4)",
  "P1 for Table VII: the epoch pairing gives 1.13-1.37 over 36<=a<=100, not 1.11-1.36 (B-20261128-030556-5ef9294)",
  "P2 for the nearest-record pairing: maximum 1.50 against 1.38-1.42 predicted (a pairing artefact)",
  "First mem_fit run B-20261128-030214-20f2961: card time wrong (divided one segment's wall time by all cycles), superseded",
  "Halo catalogue at one particle per cell recorded as FAILED in the mesh (C2, decision 0049 item 1)"
 ],
 "next": [
  "When initial data B-20261128-030420-33ccdca end: nrpic-run finish, check I1-I4 against the 128^3 data, then nrpic-queue add the 256^3 eight-per-cell member (priority 2, release build, chain; command in HANDOFF.md)",
  "Gate review of G2 by the orchestrator; answer its findings",
  "G3 scope: population runs at eight particles per cell in the Gamma-driver gauge; strain read in that gauge; halo catalogue quoted only at fixed particles per cell"
 ],
 "requests_to_orch": [
  "G2 package ready for the gate review with the verifier's findings answered (outbox info g2-verifier-answered-package-ready)",
  "Allow a 128^3 eight-per-cell Gamma-driver partner of the 256^3 member (about 0.85 card-h, initial data exist) so the mesh pair at eight per cell is in one gauge (outbox request g2-p8-gamma-driver-partner-128)"
 ],
 "runs_pending": [
  "B-20261128-030420-33ccdca: initial data 256^3 at eight per cell, one processor core, detached since 2026-11-27 19:04 PST, 30-55 h expected; output scratch/B-emd-gw/B-20261128-030420-33ccdca/gr_L8_n256/, log run.log",
  "256^3 eight-per-cell card member: not yet queued (needs the initial data above); about 12 card-h"
 ]
}


# Batch 38 of 2026-11-27 (gate review of G2)

{
 "gate": "B-emd-gw G2",
 "recommendation": "PASS WITH RESERVATIONS. The pass covers the band strain only up to a \u2248 49; it does not cover the whole time range. Review: tracks/B-emd-gw/stage/G2/GATE_REVIEW.md, commit 7e2a34853, pushed on track/B-emd-gw. Own check: registered run B-20261128-032405-7c4aa64, predictions committed first in 7c4aa6463, all held.\n\nThe verdict on C2 (three-way convergence) is split. For the band strain (|k| <= 8 k_f) of the halo box, all three legs agree within 1.6% up to a = 49, so C2 is met as written there. After a \u2248 50 the gauge leg does not converge: the strain differs between the two gauges by 5% at a = 64, 20% at a = 100 and 36% at a = 132. On top of that, the particle-number leg was only ever run with zero shift. No eight-particles-per-cell run exists in the Gamma-driver gauge the strain is read in, so the checklist's 'three-way in the Gamma-driver gauge' is wrong as written.\n\nIf the orchestrator reads C2 as covering the whole time range the science uses, the answer is no. It would become yes when either (a) a gauge-invariant or gauge-qualified late-time strain is shown to agree between the gauges, or (b) the late strain is shown to converge in particle number in its own gauge.\n\nThe pending 256^3 member at eight per cell can change the C2 verdict after a \u2248 50, through its predictions K2 and K1, but not the gate as a whole. Its 128^3 partner in the same gauge (0.85 card-hours, allowed by decision 0049 item 7, not yet queued) answers the same question sooner and should run first.\n\nC7, the track sheet's own criterion (sub-percent scale factor and growth rate, converging in particle number and mesh), is reproduced from the raw files with my own readers: it passes by two orders of magnitude.",
 "reasons": [
  "nrpic-stage verify rerun on ae31c146f: FAIL only on the 'runs' check, for one run: the initial data B-20261128-030420-33ccdca of the pending member, still running by design. Every other check passes (15/15 reruns, 30/30 regenerated files); the lead's full checksum pass (13883 files) is committed in 397511402.",
  "C7 holds with an estimator independent of the lead's (run B-20261128-032405-7c4aa64): growth-rate error at most 7.9e-5, medians 6.75e-5, 4.81e-6, 2.75e-7, 2.87e-8 from 16 to 128 cells (about fourth order); 8 and 27 particles per cell lower it; scale-factor error 3.8e-7 at rest and 5.3e-5 with 1% noise. The lead's numbers are reproduced within 10%.",
  "Particle-number leg of the band strain, 8 against 1 per cell at 128^3: within 2.0e-3 up to a = 132, but only in the zero-shift gauge (pop_gr_run.athinput lines 52-54).",
  "Gauge leg (Gamma driver over zero shift, corrected band strain): within 0.2% up to a = 36 and 1.6% at a = 49, then 0.950, 0.803, 0.643 at a = 64, 100, 132.",
  "Mesh leg in the Gamma-driver gauge (256^3 against 128^3 within 1.1-2.8%), the halo comparison with the Newtonian mode, the eight-per-cell constraint ratios and the series-7 numbers were reproduced by the fresh verifier; I looked at pop_legs, c3_mesh_pair, series7, fig_b_conv, the mosaic and both schematics.",
  "Failures on record and confirmed: shearing-dust case L2 as run; constraints not falling with the mesh at one particle per cell; halo catalogue not converged in the mesh (15 against 31 halos at a = 121); gauge leg is a dependence, not a convergence; zero shift fails at 256^3. None of them removes a capability the G3 science needs, provided the G3 conditions hold.",
  "Precedent: D and E were signed with no gauge leg at all, and C with a gauge leg that could hardly fail. B ran a gauge leg that could fail, and it showed where it does.",
  "Scope text against checklist: the scope's section-6 clause for the first source (truncation error falling at second order across 64, 128 and 256 cells) is unmet and was never assigned to a gate. The scope's G3 gauge leg is the lapse condition, but the package varied the shift. Neither enters the G2 checklist; both must be placed by a dated scope amendment before G3."
 ],
 "reservations": [
  "G3 condition: the 128^3 eight-per-cell partner in the Gamma-driver gauge (0.85 card-h), or K2 of the 256^3 member, must be read before any strain claim after a = 50 enters G3; no halo count or mass claim against the mesh before K3 is read (decision 0049 item 7).",
  "G3 condition: an independently reviewed G3 scope before production runs. It must place the scope's section-6 mesh clause, name the gauge leg (the scope says lapse condition; only the shift was varied), and make the late-time strain either gauge-invariant (Weyl or rho_K compared between gauges) or gauge-qualified with the measured dependence in its error.",
  "G3 condition: population runs at eight or more particles per cell, quoting the constraint level beside every late number. The mean relative momentum constraint at a = 141 is about 0.2 at one per cell and about 0.07 at eight.",
  "The gauge dependence of the late band strain is 5% at a = 64, 20% at a = 100 and 36% at a = 132; the particle-number leg exists only in the zero-shift gauge.",
  "The halo catalogue is not converged in the mesh at one particle per cell; halo masses differ by 10-17% between gauges.",
  "Constraints converge with the mesh only at a fixed eight per cell, on a single coarse pair (64/128), in the zero-shift gauge. Two levels are unexplained: the series-7 constraint floor (by decision 0039 item 2(c), a defect to be explained) and the FLRW Hr that rises with the mesh.",
  "Shearing-dust L2 failed as run, and its cause (stream crossing) is inferred, not measured. That inference conflicts with arXiv:2003.08014 draft.tex:360, where all three reference codes that report a number at H L = 4 are particle codes and CosmoGRaPH quotes +-0.0004.",
  "The zero shift fails in resolved cores; the driven shift has not been tested at eight particles per cell (prediction K1 of the pending member).",
  "Corrections owed by the lead: state in the C2 evidence and in note main.tex:318 that the particle leg is zero shift; quote the gauge dependence as a function of a; reword main.tex:328; replace the stale note Section VII and the stale ladder schematic; update EVIDENCE.md and REPRODUCE.md with the batch-37 runs; name the pancake row under C1."
 ]
}


# Batch 39 of 2026-11-27 (B-emd-gw lead after G2 was held)

{
 "paused": false,
 "summary": "B-emd-gw lead, batch 39 (2026-11-27 19:31-20:15 PST). Gate G2 is HELD, not signed (decision 0050). C2 (three-way convergence) is met for the band strain only up to a = 49 and now reads FAIL in stage/G2/CHECKLIST.md. After a = 49 the two gauges differ by 5, 20 and 36 per cent at a = 64, 100 and 132 (reviewer's run B-20261128-032405-7c4aa64).\n\nEstablished:\n- (1) q0107 is queued at priority 2 with the core-v0.8 release build: 128^3, eight particles per cell, Gamma-driver shift. Its run is B-20261128-034731-640f4f4, Slurm job 5585, pending at the end. Predictions G8a-G8c were committed before it was queued (population/JOURNAL 19:36). Not judged.\n- (2) Condition (a) was measured on processors and is NOT met.\n  - The magnetic Weyl reader was tested on an analytic wave first (B-20261128-034232-f589717): exact to 1e-4 at 64^3, and it moves by at most 2e-5 under three families of coordinate maps.\n  - On the 128^3 pair the slices are the same: volume, <K> and <alpha> agree to 3e-4 (W1 holds).\n  - The invariant still differs between the gauges (B-20261128-040834-8e1587d). At a = 100 and 132 the median ratio is 0.936 and 0.821, the larger-lapse half 0.957 and 0.883, the mean 0.837 and 0.841.\n  - In amplitude this is far less than the band strain (0.80, 0.64). So most of the gauge dependence is a coordinate effect, but up to 9 per cent is not.\n  - Figure population/figs/weyl_gauge.png (B-20261128-041012-0e5b3f2), looked at.\n- (3) All corrections from the gate review are made:\n  - C1 now lists the pancake row.\n  - C2 and the note say the particle-number leg was run with zero shift only.\n  - The gauge ratio is quoted as a function of a (ledger row g2_gauge_a).\n  - The shearing-dust L2 cause is open again: the reference codes are particle codes (draft.tex:360, read).\n  - Note Sec. VII is rewritten and the ladder schematic redrawn (B-20261128-035439-399549b).\n  - EVIDENCE and REPRODUCE are updated, and scope/SCOPE.md has two dated amendments (2026-11-27).\n  - Note v6 (run_all B-20261128-035351-296cf80) compiles; the checker found no undefined references or overfull boxes.\n- (4) Stage collect, verify and report are done. Verify fails only on `runs`, because three runs are still running or queued. Everything is pushed (8c58ad03a).\n\nFailed: W0's claim that the coordinate maps would shift the TT band by more than 10 per cent (refuted three times). W2 (I_B within 5 per cent) failed. W4 was refuted. Two data runs were stopped by hand and are on record: B-20261128-033853-e516942 (row keys) and B-20261128-034914-1e7a68f (too slow).\n\nCard-hours used: 0; q0107 will use about 0.85 ",
 "gates_complete": [],
 "failed": [
  "W0 discrimination clause (coordinate maps were predicted to move the TT band by more than 10 per cent; they moved it by 2e-4 to 4e-2), refuted for all three map families (B-20261128-034232-f589717)",
  "W2: I_B gauge ratio predicted within 5 per cent; measured 0.913, 0.837, 0.841 at a = 64, 100, 132 (B-20261128-040834-8e1587d)",
  "W4 refuted: the larger-lapse half and the median differ 4-18 per cent at a = 100, 132; the gauges differ where both resolve the field, not only in the cores",
  "Condition (a) of decision 0050 not met by the magnetic Weyl measure",
  "First W0 run B-20261128-033804-a68e9a1 failed (inv3 returns a pair)",
  "Data run B-20261128-033853-e516942 stopped by hand (rows keyed by dump time)"
 ],
 "next": [
  "When q0107 (B-20261128-034731-640f4f4, job 5585) ends: nrpic-run finish, judge G8a-G8c (band strain 8/1 per cell in the Gamma-driver gauge at a = 64, 100, 132; guard stop, constraints), then the Weyl split statistics at eight per cell in both gauges ",
  "Finish and judge W5 (B-20261128-040950-1404d91, 256^3 mesh scale of the invariant) against the gauge difference; regenerate weyl_gauge.png; then one outbox line asking for the second review limited to C2",
  "G3 scope text: lapse-condition leg, the late strain gauge-qualified (or a <= 49), eight particles per cell; written and reviewed before any production run"
 ],
 "requests_to_orch": [
  "Second review of G2 limited to C2 (decision 0050 item 3) after q0107 and W5 are read. Condition (a) is measured and not met by the magnetic Weyl invariant; outbox 20261128T041156Z__to-orch__g2-held-condition-a-not-met-b-pending.md"
 ],
 "runs_pending": [
  "q0107 pop_s014_gr_p8_gd: run B-20261128-034731-640f4f4, Slurm job 5585 (pending, priority 2, about 0.85 card-h); output scratch/B-emd-gw/B-20261128-034731-640f4f4/; read by population/JOURNAL predictions G8a-G8c",
  "W5 background processor run B-20261128-040950-1404d91 (256^3 Weyl statistics, 3 cores); output scratch/B-emd-gw/B-20261128-040950-1404d91/weyl_split.json; close with nrpic-run finish",
  "Initial data 256^3 at eight per cell B-20261128-030420-33ccdca (one core since 19:04 PST, about two days); checks I1-I4"
 ]
}


# Batch 40 of 2026-11-27 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw lead, batch 40 (2026-11-27 23:26 to about 00:02 PST). G2 is still HELD (decision 0050). C2 is FAIL and is now written out over the whole range the science uses.\n\nWhat is established:\n- q0107, the 128^3 run at eight particles per cell with the Gamma-driver shift (run B-20261128-034731-640f4f4): finished DONE after two preemptions, each continued from its restart file. It is closed (164 files hashed, 88.2 GB).\n  - G8c holds: 0.774 card-h.\n  - The guard part of G8b holds: the run reached a = 141.7 with no guard stop.\n- Batch 39's W5 run (B-20261128-040950-1404d91) is VOID. Its own rows file shows it read the 256^3 dumps by file index. Chain segment ends add extra dumps, so files 14, 18 and 21 are at t = 12, 15 and 18, not 14, 18 and 21.\n  - weyl_gauge.py has a new mode, splitx, that picks every dump by the time in its header (committed). judge_g8.py is written.\n  - The 256^3 particle files have no extra dumps, so the verifier's halo catalogues of that member are at the stated epochs.\n- First rows of W6 (from the log of B-20261128-074116-363f95f, which has not ended): eight particles per cell leave the Weyl invariant's gauge ratio almost unchanged.\n  - At a = 49: I_B ratio 0.9022 at eight per cell against 0.9021 at one; median 0.9973 against 0.9976.\n  - At a = 64: I_B ratio 0.918 against 0.913; median 0.985 against 0.985.\n  - So up to a = 64 the remainder of the gauge difference does not fall with the sampling. W6 itself is judged at a = 100 and 132.\n- C2 as measured (band strain |k| <= 8 k_f, a = 2.3-141), in stage/G2/CHECKLIST.md:\n  - mesh, Gamma driver, 256^3 over 128^3: within 2.8 per cent over the whole range (met);\n  - mesh, zero shift: not met after a = 50 (ratio 1.21 at a = 100, run stops at a = 102);\n  - particle number, zero shift, 8 over 1 per cell: within 2e-3 to a = 132 (met);\n  - gauge: 0.950, 0.803, 0.643 at a = 64, 100, 132, within 1.6 per cent only to a = 49 (not met);\n  - Weyl invariant (condition (a)): not met.\n- Stage G2: collect done; verify FAILs only on `runs`, for the three runs still running; report written.\n- Outbox: tracks/B-emd-gw/outbox/20261128T075335Z__to-orch__g2-second-review-c2-ready-in-part.md.\n- Records updated and pushed (branch head 2ec6533c8): STATUS, JOURNAL, HANDOFF, RISKS (R31 addendum, new R32), REVIEW-wave3 section \"Batch 40\", population/JOURNAL predictions W5b and W6.\n\nFailed: W5 run void (wrong epochs). Not yet judged: G8a, its corollary, the constraint part of G8b, W5b and W6. The disk was saturated by other owners: one 128^3 dump took 200-390 s against 13 s on a quiet disk, and the band analysis is CPU-bound at eight particles per cell.\n\nGate status: G0 and G1 signed; G2 held; C2 FAIL. G2 is not complete for review until G8a is read. Card-hours this session: 0.774 (q0107). Nothing queued.\n\nStill running, all on processors (HANDOFF.md says how to read each):\n- B-20261128-074111-e2fcd72: analyze_gr on q0107 (G8a and G8b); output in scratch/B-emd-gw/B-20261128-074111-e2fcd72/analysis_gr_p8gd.json.\n- B-20261128-074116-363f95f: weyl_gauge.py splitx (W5b and W6); output in weyl_splitx.json.\n- B-20261128-030420-33ccdca: initial data for 256^3 at eight per cell.",
 "gates_complete": [],
 "failed": [
  "W5 run B-20261128-040950-1404d91 void: 256^3 dumps read by file index, so its mesh ratios compare a = 49, 72, 100 with a = 64, 100, 132 (not judged)",
  "G8a, its corollary, the constraint part of G8b, W5b and W6 not judged: analyses B-20261128-074111-e2fcd72 and B-20261128-074116-363f95f were still running on a saturated disk at the end of the session",
  "nrpic-stage verify G2: FAIL on runs only (three runs still running)"
 ],
 "next": [
  "When B-20261128-074111-e2fcd72 ends: nrpic-run finish, then a registered judge_g8.py --gd8 .../analysis_gr_p8gd.json; judge G8a (8/1 ppc band ratio in the Gamma-driver gauge within 1 per cent at a = 64 and 100 and 2 per cent at 132; refuted outside 0.95-1.05), the corollary and the constraint part of G8b; look at judge_g8.png",
  "When B-20261128-074116-363f95f ends: finish; judge_g8.py --weyl; judge W6 (R8 against R1 at a = 100, 132) and W5b (mesh ratio M against gauge ratio R); amend C2 in CHECKLIST, then stage verify and report",
  "G3 scope text: which gauge leg, and the late strain either with its measured gauge dependence as an error or restricted to a <= 49; the 256^3/8 ppc member once its initial data (B-20261128-030420-33ccdca) are checked"
 ],
 "requests_to_orch": [
  "Second review of B G2, limited to C2 (decision 0050 item 3): C2 is stated over the whole range in stage/G2/CHECKLIST.md (still FAIL). G8a and W6 are read from runs B-20261128-074111-e2fcd72 and B-20261128-074116-363f95f once they end; HANDOFF.md has the commands and the refutation bounds. W5 of batch 39 is void."
 ],
 "runs_pending": [
  "B-20261128-074111-e2fcd72 (processor, analyze_gr on q0107, G8a/G8b; output scratch/B-emd-gw/B-20261128-074111-e2fcd72/analysis_gr_p8gd.json)",
  "B-20261128-074116-363f95f (processor, weyl_gauge.py splitx, W5b/W6; output scratch/B-emd-gw/B-20261128-074116-363f95f/weyl_splitx.json)",
  "B-20261128-030420-33ccdca (processor, one core, 256^3 initial data at eight per cell, 30-55 h)"
 ]
}


# Batch 40 of 2026-11-27 (B-emd-gw)

## B-emd-gw:gate-G2
{
 "gate": "G2 (B-emd-gw), second review limited to C2, three-way convergence (decision 0050)",
 "recommendation": "sign (pass with reservations): C2 is PASS WITH RESERVATION under decision 0050 item 2(b), valid for a <= 132.3. After a ~ 50 the band strain counts as a quantity of the Gamma-driver gauge, not as a gauge-independent amplitude.",
 "reasons": [
  "The lead's own readings of today left condition (b) unread. Both batch-40 analyses ended with exit -15 at 08:00:35Z, although HANDOFF.md said none was to be killed. B-20261128-074111-e2fcd72 (G8a) wrote no row, and B-20261128-074116-363f95f (Weyl statistics, W6) stopped after a = 64. I therefore measured it myself with readers that are not the lead's. Predictions were committed first (5e8dc1977).",
  "Condition (b) is met, measured by a run that could have failed. In the Gamma-driver gauge, the band strain |k| <= 8 k_f (corrected) at 8 against 1 particle per cell is 1.00000, 0.99999, 1.00000 and 0.99999 at a = 49, 64, 100 and 132 (B-20261128-085358-7d3a1b4, report B-20261128-090728-b147338). The raw strain stays within 3.6e-5 at a = 25-132. The same test with zero shift moves 2.0e-3, which reproduces part 1's RC1. My gauge ratios equal part 1's (from the lead's analysis files) to 1e-16.",
  "So in the gauge the strain is read in, the late band strain converges in mesh (256^3/128^3: within 2.8 per cent to a = 132; verifier and part 1) and in particle number (1e-5) over a = 2.3-132.",
  "Item 5 of decision 0050 (does the remainder fall with the sampling?). For the band strain the gauge ratio does not move at all with sampling: at 8 per cell it is 0.95032, 0.80289 and 0.64387 at a = 64, 100 and 132, against 0.95032, 0.80264 and 0.64258 at 1 per cell. This is a property of the coordinate observable, not a numerical error.",
  "Item 5, magnetic Weyl invariant (my rerun of the lead's script, B-20261128-084129-a0a5947; judgement and figure B-20261128-085530-88085a3). In the bulk statistics the gauge difference falls with sampling: at a = 132 the median ratio goes from 0.821 to 0.933 and the larger-lapse-half ratio from 0.883 to 0.964, so the two gauges agree within 3.4 per cent in amplitude at 8 per cell. The core-weighted mean does not move (0.841 to 0.846, about 8 per cent in amplitude). The lead's W6 is not refuted.",
  "Stage verify rerun (2026-11-28T08:55:47Z) fails only on clean (the lead's uncommitted manifest of e2fcd72), sync (core-v0.9 was merged into main during the session) and runs (the 256^3 initial data running by design, e2fcd72, and my run that was still running). Rerun 15/15, compare 30/30 and regenerate 30/30 all pass.",
  "Failures are on record: my prediction RE5 failed, my first band run was stopped (too slow), and the second failed in its print loop after writing its numbers. The lead's failed predictions W0, W2, W4 and W5 (void) are in population/JOURNAL. Part 2 is appended to tracks/B-emd-gw/stage/G2/GATE_REVIEW.md and pushed (9994edebf)."
 ],
 "reservations": [
  "Band strain after a ~ 50 depends on the gauge by 5, 20 and 36 per cent at a = 64, 100 and 132, and sampling does not change this. Every late number in G3 must be quoted as a Gamma-driver-gauge quantity with this dependence stated beside it as a separate systematic, or through an invariant measure.",
  "The Weyl invariant still differs between the gauges by about 8 per cent in amplitude in the halo cores at a = 100-132. This is not particle noise, and its mesh scale is untested: W5 was void and W5b never ran. Read W5b (256^3, files 16, 21 and 25 chosen by header time) before any G3 claim about the cores, or any claim that the remaining difference is truncation.",
  "No leg has been read for 132 < a <= 141.7. Read the legs at the last dumps before quoting numbers there, or end the science at a = 132.",
  "The momentum-constraint part of G8b (q0107 pop.cstat.hst, Mr_mean at a = 141) is unread. Read it before G3 production adopts 8 particles per cell in the driven gauge. The band strain itself does not need 8 per cell; the constraints and the halo catalogues do.",
  "Part 1's G3 conditions 2-4 and reservations 3-9 stand. Its condition 1 is met by this review.",
  "The lead owes record corrections: commit the finish of B-20261128-074111-e2fcd72 (failed, -15); record that both batch-40 analyses were killed; judge G8a and W6 from the reviewer's runs; update C2 in CHECKLIST.md; merge main (core-v0.9)."
 ]
}


# Batch 42 of 2026-11-28 (B-emd-gw)

## B-emd-gw:lead
{
 "paused": false,
 "summary": "B-emd-gw, lead of batch 42 (2026-11-28 10:25-11:05 PST). Processors only; no cards used.\nGate status: G0 and G1 were already signed. G2 is now signed too, pass with reservations (coord/GATES.md, decision 0051, tag stage/B-emd-gw/G2-pass-20261128). I recorded it in STATUS, in stage/G2/CHECKLIST.md (C2 now PASS on the second review's reading) and in stage/REVIEW-wave3.md (batch 42 section).\nG3 has a scope but no review yet. Nothing of the production set is queued.\nCorrections from both G2 reviews are closed:\n- the stranded finish of B-20261128-074111-e2fcd72 is committed;\n- both batch-40 analyses ended with exit -15 when that session ended; this is recorded (risk R34);\n- G8a, its corollary and W6 are taken from the second reviewer's runs, not rerun;\n- main is merged (core-v0.9) and its message acknowledged;\n- the G2 stage report is regenerated. The harness still says FAIL on 'runs', because the 256^3 initial data are running on purpose.\nG3 scope (tracks/B-emd-gw/scope/SCOPE_G3.md), written and committed before any production run:\n- Statistic: band strain h_B, |k| <= 8 k_f, corrected TT, read by two independent readers. R_rel measures how far the strain departs from the Newtonian prediction at equal stage.\n- Every number after a = 49 is quoted as a Gamma-driver quantity. The measured shift dependence sits beside it: 0.950, 0.803, 0.643 at a = 64, 100, 132. The lapse dependence will sit beside it too.\n- Weyl statistics count only if their 256^3/128^3 ratio is within 0.95-1.05. Range stops at a = 132.\n- Eight particles per cell, with the momentum-constraint level (Mr) beside every late number. No halo-mass claim before the 256^3, eight-per-cell member M8.\n- Gauge leg: the lapse condition (volume lapse against conformal-time lapse), with predictions L0-L4 that can fail.\n- The first-source clause across three meshes is placed as F256, with predictions F1 and F2.\n- Criteria G3-1 to G3-8 have numbers and refutations. Budget is 24-36 card-h, or 32-52 with the optional M8b, out of 60.\nReadings done first (predictions committed before each run, figures looked at):\n- Constraints (B-20261128-183000-6803658): Mr at eight per cell is 0.0075-0.057 at a = 49-132. C2 held (the 256^3/128^3 Mr ratio is 0.88-0.90). G8b's constraint part holds.\n- W5c, the Weyl mesh scale by header time (B-20261128-182958-99fdfb5, judged in B-20261128-185702-62d5af1):\n  - the core-weighted invariant doubles from 128^3 to 256^3 (2.19 at a = 132), so it is excluded;\n  - the median moves by 1.035, so it is admitted;\n  - with the median, the two shift gauges differ by 3.4 per cent in amplitude at a",
 "gates_complete": [],
 "failed": [
  "C1 (momentum constraint 8/1 per cell): ratio 0.201-0.287 at a = 49-132 against the predicted 0.25-0.45; failed, not refuted (run B-20261128-183000-6803658)",
  "W5c (iii): Weyl mesh ratio of the median 1.035 and larger-lapse half 1.065 at a = 132 against bounds 1.015 and 1.03; failed, not refuted (B-20261128-185702-62d5af1)",
  "B-20261128-183546-b5c8d14 (L0 on two threads) stopped on purpose at cycle 48 to restart on five threads; its detached athena child had to be ended by process id",
  "B-20261128-074111-e2fcd72 and B-20261128-074116-363f95f (batch 40) ended with exit -15 when their session ended; finish committed and recorded"
 ],
 "next": [
  "Read L0 (B-20261128-185816-4861ad2) when it ends against L0 and L0b (population/JOURNAL 2026-11-28 10:40), using a registered reader and a figure. A stop refutes the volume lapse; the K-driver then gets its own L0.",
  "After the independent scope review, queue step 1 (L1: sigma1 = 0.014, 128^3, eight per cell, volume lapse, 0.8-1.0 card-h) and step 2 (A2: sigma1 = 0.028). Before A2, build its 128^3 eight-per-cell initial data on processors, started detached.",
  "When the 256^3 eight-per-cell initial data (B-20261128-030420-33ccdca) end, judge I1-I4 and then queue M8 (8-16.4 card-h, priority 2) for the mesh leg and the halo catalogue."
 ],
 "requests_to_orch": [
  "An independent review of tracks/B-emd-gw/scope/SCOPE_G3.md before any production run (decision 0051 item 1; outbox 20261128T185849Z, reply by 2026-11-30)."
 ],
 "runs_pending": [
  "B-20261128-185816-4861ad2: L0, volume lapse with the Gamma driver, 64^3 at eight per cell, processors with five threads, detached; output in scratch/B-emd-gw/B-20261128-185816-4861ad2/; read by the next lead",
  "B-20261128-030420-33ccdca: initial data at 256^3, eight per cell, one core since 03:04 UTC, 30-55 h; output in scratch/B-emd-gw/B-20261128-030420-33ccdca/gr_L8_n256",
  "No card job of B-emd-gw is queued or running"
 ]
}


# Batch 43 of 2026-11-28 (independent review of the G3 scope)

{
 "status": "done",
 "established": [
  "Verdict (tracks/B-emd-gw/g3/scope_review/SCOPE_REVIEW.md): do not queue the production set as written. First fix three blocking items (B1-B3) and four that should change (S1-S4), then queue in the order of section 4. No card time was used.",
  "B1 (blocking): the h_B estimator the scope names (files' form, sum S_n/n^2 over spec_cor) carries a factor sqrt(a). Files' form over band power grows 5.43 between a = 25 and 132 while a grows 5.29 (run B-20261128-195432-abda58d, P1). R_rel compares a with 2a, so as written it is offset by 2^(-1/2): R_form = -0.317, -0.279, -0.300, -0.172, -0.310 at a = 16, 25, 32, 49, 66. Without the factor a the ",
  "B2 (blocking): nothing in the run list separates a shift effect in R_rel from a relativistic one. If the shift effect followed coordinate time (H_clock), the measured R_s would put +0.000, +0.019, +0.052, +0.215, +0.460 into R_rel at a = 16-66 (P3). The existing data rule out H_clock at a = 66 (-0.025 measured) but sit inside it at a = 49 (+0.171, largest +0.177 at a = 50.8). That +0.171 exceeds 3",
  "B3 (blocking): R_rel = 0 in the Newtonian limit is not established. (1) The linear tensor transient from conformally flat data (h = h' = 0 at tau0 = 2) breaks the factor 4 by +0.158 at a = 16 and -0.067 at a = 32 (shell n = 1 alone: +0.18 at a = 16); prediction P5 refuted. (2) The GR band does not show that transient (-0.034 at a = 16); cause not tested. (3) The code's Newtonian-mode near field (6",
  "S1: the Weyl admission rule was committed (c5f09ad48, 10:34:24 PST) before W5c was judged (10:57, B-20261128-185702-62d5af1), so that part is in order. But it admits the median with a mesh change of 3.5 per cent in power against a 6.7 per cent gauge difference (ratio 0.52). The band n <= 8 carries only 1.4 to 0.8 per cent of the k^4-weighted corrected TT power at a = 100-132 (P8), so the median me"
 ],
 "open": [
  "The first calculation run, B-20261128-195349-a08d583, failed (exit 1, no output) because the 128^3 Newtonian analysis has GW rows for newton_s014 only. P4 was amended before the rerun to the 64^3, L = 4 Newtonian pair. That pair is a different box and an all-k, k^2-weighted measure, so finding B3(3)",
  "Failed predictions: P5 refuted (the linear transient is larger than I predicted); P6 refuted (the 0.028 constraint falls late); P4' range failed (-0.21 to +0.36 against my -0.13 to +0.18); P2's band at a = 66 failed (-0.025 against 0.0 to +0.25); P1's q range missed by 0.03 at the top.",
  "Not done: the band reading of R_rel^N on the 128^3 L = 8 Newtonian pair (it needs analyze.py --gw newton_s028 first); the check of the initial TT content that would explain why the GR band lacks the linear transient (N6); the shift_eta = 2 value is a judgement, and no run tests it.",
  "Not pushed, as instructed. The scope text itself was not changed; that is the lead's.",
  "L0 (B-20261128-185816-4861ad2, the lead's run) is still running: t = 7.1 of 21.9 at 11:57 PST."
 ],
 "requests": [
  "To the lead of B-emd-gw: change scope/SCOPE_G3.md for B1-B3 and S1-S5 (proposed wordings in SCOPE_REVIEW.md) and the notes N1-N4 before any production entry is queued. Run population/scripts/analyze.py --gw newton_s028 on the 128^3 L = 8 Newtonian me",
  "To orch: rule whether gauge legs of the band strain (B2's three members) may run at one particle per cell. G8a measured that h_B changes by 1e-5 between 1 and 8 ppc; decision 0051 asks eight per cell for population runs.",
  "None to core."
 ]
}


## batch 45 (2026-11-29), B-emd-gw:lead

{
 "paused": false,
 "summary": "B-emd-gw, lead of batch 45 (2026-11-29, 00:46 to 01:05 PST). The pause flag was absent throughout. I used no card-hours and pushed track/B-emd-gw at c61128c95.\n\nAll three blocking findings of the independent G3 scope review hold up when checked with my own scripts (in tracks/B-emd-gw/g3/scope_check/; predictions committed before every run):\n- B1 (the strain estimator is biased) is confirmed and is worse than the review said. The band formula in the files carries a factor a and also a shell weight q of 1.10 to 1.43, which the review's proposed fix leaves in (run B-20261129-085431-cd54fdf). The scope now uses the exact per-mode band power. Measured with it at 128^3 and 1 particle per cell, the departure from the Newtonian prediction, R_rel, is -0.003, +0.026, -0.025, +0.179, +0.023 at a = 16, 25, 32, 49, 66. The shift ratio R_s is 0.983, 0.947, 0.768, 0.591 at a = 49, 64, 100, 132 (B-20261129-085800-8eb4cc6).\n- B2 (no run separates a shift effect from a relativistic one) is confirmed. If the shift effect followed coordinate time it would add +0.27 to R_rel at a = 49 and +0.58 at a = 66. The measured +0.179 at a = 49 falls inside that range. The measured +0.023 at a = 66 rules that hypothesis out there.\n- B3 (the measure is not shown to vanish in the Newtonian limit) is confirmed in its linear part. The linear tensor transient of conformally flat data gives +0.158 at a = 16 (shell 1: +0.183). I also did the reading the reviewer could not do: the Newtonian 128^3 pair keeps the similarity in the band to within 0.012 at a = 4 to 66 (B-20261129-085401-c5c3943).\n- The run \"analyze.py --gw newton_s028\" that the task asked for was still running at the end (B-20261129-084952-09bf2f4). It gives the box energy measure, not the band, so the amended scope does not depend on it.\n\nI amended scope/SCOPE_G3.md with a new section 13 (amendments A1 to A10, dated, earlier wording kept with pointers) and pushed it (7e3d1bf46) before queueing anything. It also says plainly what can be claimed after a = 50: only numbers labelled as belonging to the Gamma-driver gauge, and bounds. No departure after a = 50 is called relativistic unless the shift-damping (eta) runs show R_rel changes by less than a third of the departure. Even then it is stated only for that gauge family. The track has no gauge-independent measure of the band.\n\nL0 held: the volume lapse reached t = 21.916 at 64^3 with no guard stop (read in B-20261129-085851-76a4214). The side prediction L0b (ii) was refuted, though it was indicative only.\n\nFailed predictions: K2 part 1 (that the file formula is exactly the band power times a constant times a); K3 (my input was wrong, the raw band, so I redid it); K2' (the exact band differs from the file formula divided by a by 0.047 at a = 66, against my bound of 0.03); L0b (ii). Failed run, kept on record: B-20261129-085358-f37c591.\n\nNo new gate package. G0, G1 and G2 are signed; G3 has no results yet.\n\nNext:\n1. Read q0118 to q0121 when they end, against A2 and L2/L3.\n2. Step 0 on processors: test the new strain reader; read the initial strain content (review note N6); build the Newtonian reference that includes the transient; make the 0.028 initial data at 8 particles per cell.\n3. Run M8 once the 256^3 initial data finish.\n\nWaiting and running at the end: q0118 to q0121 (waiting in the shared queue), the 256^3 initial data B-20261128-030420-33ccdca, and B-20261129-084952-09bf2f4.",
 "gates_complete": [],
 "failed": [
  "K2 part 1 refuted: the files' band formula is not exactly c_f a times the band power; it also carries a shell weight q = 1.10-1.43 (B-20261129-085431-cd54fdf)",
  "K3 refuted by my own wrong input (raw band of both shifts); redone as K3', which held (B-20261129-085800-8eb4cc6)",
  "K2' failed, not refuted: exact band minus files' form / a was 0.030 at a = 16 and 0.047 at a = 66, against my bound of 0.03",
  "K4 sub-prediction failed: shells n >= 3 are not all below 0.05 at a = 16 (n = 4: -0.085, n = 6: +0.093)",
  "L0b (ii) refuted (indicative only): minimum lapse / a at t = 21 was 0.874 with the volume lapse against 0.850 in q0070",
  "Run B-20261129-085358-f37c591 failed (KeyError on raw-only rows); on record",
  "Reader error: B-20261129-085404-660493a flagged L0 from the last history row (written every 0.5 in t); superseded by B-20261129-085851-76a4214"
 ],
 "next": [
  "When q0118-q0121 end: close each run, then read R_rel at eta 1 and eta 2 and the lapse ratio R_l in the exact band (adapt g3/scope_check/scripts/exact_rrel.py), against scope A2 and item 7 L2/L3",
  "Step 0 on processors: test the exact band reader on a synthetic pair; read the band strain of the GR members at t = 0 and a <= 4 (N6); build the Newtonian reference that includes the transient (Newtonian source propagated by the matter-era tensor equation); make the 0.028 initial data at 128^3, 8 particles per cell",
  "When the 256^3, 8 particles-per-cell initial data (B-20261128-030420-33ccdca) end: I1-I4, then queue M8; run F256 after step 1, whatever the population shows"
 ],
 "requests_to_orch": [
  "Look at scope/SCOPE_G3.md section 13 (A1-A10) before step 2 (outbox 20261129T090313Z)",
  "Rule whether decision 0054 item 5 (gauge legs of the band strain at 1 particle per cell) also covers the lapse leg L1' (q0121); if not, remove q0121"
 ],
 "runs_pending": [
  "q0118 S-a (0.028, 128^3, 1 ppc, Gamma driver from t = 0, eta 1): waiting in the shared queue; output in scratch/B-emd-gw/<run id>/ once dispatched",
  "q0119 S-c (0.028, eta 2): waiting",
  "q0120 S-b (0.014, eta 2): waiting",
  "q0121 L1' (0.014, volume lapse, 1 ppc): waiting",
  "B-20261129-084952-09bf2f4 analyze.py --gw newton_s028 (one core, local): running; output in scratch/B-emd-gw/B-20261129-084952-09bf2f4/analysis_n128s028.json",
  "B-20261128-030420-33ccdca 256^3, 8 ppc initial data (one core, local): running since 2026-11-28 03:04 UTC; output in scratch/B-emd-gw/B-20261128-030420-33ccdca/"
 ]
}

## batch 46 (2026-12-01), B-emd-gw:lead

{
 "paused": false,
 "summary": "B-emd-gw lead, batch 46 (2026-12-01, 04:33-06:06 PST). Everything is committed and pushed (fd41aa8af). Predictions and outcomes are in tracks/B-emd-gw/g3/step01/JOURNAL.md.\n\nUnblocking the queue:\n- The stranded file tracks/B-emd-gw/population/results/analysis_n128s028.json (from B-20261129-084952-09bf2f4) is committed (1957b7ec3). q0118-q0121 then dispatched at 04:36.\n- Lapse leg q0121 (ruling 0057 item 2): its partner is gd1, B-20261124-210431-6bf48af.\n- The 256^3, 8 ppc initial data (B-20261128-030420-33ccdca, 42.9 h) are closed. Checks I1-I4 hold. M8 is queued as q0127 (priority 2, v0.9 card build, at most 20 card-h, about 0.64 TB of disk).\n\nStep 0 (processors):\n- Reader test RE-R passes at 2e-15 (B-20261201-124722-8226f3c).\n- N6: the early band power is second order, ratio 16.4-19.5 (B-20261201-124340-b919c7c).\n- The Newtonian wave reference R^{N,wave} is now computed per mode: -0.208, +0.013, -0.002, -0.035, -0.004, +0.164, +0.050 at a = 4-66 (B-20261201-124716-b4fcace).\n- The GR zero-shift pair follows it within 0.011 at a <= 16 (B-20261201-130237-fcf6527).\n- The batch-45 constant-source estimate (+0.158 at a = 16) is withdrawn; it came from the shell approximation. Recorded as scope amendment A11.\n\nStep 1 (cards, 0.80 card-h; all four runs closed and read):\n- S-a against gd1: Delta R = R_rel(GR) - R^{N,wave} is +0.009, +0.008, +0.004, -0.024, -0.034, +0.015, -0.045 at a = 4-66 (B-20261201-133735-2a562a1). The a = 49 excess (+0.179) is matched by the Newtonian wave reference (+0.164).\n- Changing the shift's damping from eta 1 to eta 2 changes R_rel by at most 0.0017 at every epoch (B-20261201-134455-b3b4cef).\n- The volume lapse changes the band strain by at most 0.2 per cent after a = 49, but by up to 3.2 per cent at a = 25 (B-20261201-135554-ff56904).\n- Plainly, on what the gauge legs show after a = 50: neither damping nor slicing moves the band, so the numbers there are robust within the Gamma-driver family. But the excess is a propagation effect that Newtonian sources also produce, and what remains (|Delta R| <= 0.045) lacks the error terms of A5 and the slicing leg L4. No relativistic departure is claimed. Whether a shift is present at all still moves the band by 5-41 per cent (R_s).\n\nFailed predictions: RE-R1 and RE-R2 as written (7e-12; cause tested and fixed); W0 in the first R^{N,wave} run (bug, fixed); W2; W3; A2 second part (eta difference 0.0008 and 0.0017, predicted >= 0.06); L2 (R_l = 0.968 at a = 25). Failed runs on record: B-20261201-124531-a3abc1e (stopped) and B-20261201-130237-fcf6527 (failed in its figure; rerun).\n\nGates: G0, G1 and G2 are signed. G3 is open and not ready for review. stage/G3/CHECKLIST.md is collected; all items are open.\n\nRequests to orch: outbox 20261201T132240Z (a reader for section 13, A1-A11, before step 2; M8 disk and card time). Three inbox messages acknowledged.\n\nStill running:\n- q0127 M8 (waiting; output in scratch/B-emd-gw/<run id>/).\n- 0.028 initial data at 128^3, 8 ppc: B-20261201-124121-61d2b30, one core, 4-8 h, output in scratch/B-emd-gw/B-20261201-124121-61d2b30/gr_L8_n128.",
 "gates_complete": [],
 "failed": [
  "RE-R1/RE-R2 as written: 7.2e-12 and 8.1e-12, not within 1e-12 (B-20261201-124332-b13d2bc); cause, float64 cancellation in the synthetic 1 + h, tested in RE-R1' (2e-15)",
  "W0 in the first R^{N,wave} run B-20261201-124531-a3abc1e (1.2e-2 against the closed form; output-time bug in rk4; run stopped, failed on record; fixed, W0' 7e-7)",
  "W2: R^{N,wave}(16) = -0.002, not +0.06 to +0.20 (refuted)",
  "W3: |R^{N,wave} - R^{N,qs}| = 0.154 at a = 49, bound 0.05 (refuted)",
  "A2 second part: eta difference of R_rel 0.0008 and 0.0017 at a = 49, 66, predicted >= 0.06",
  "L2: R_l = 0.979 (a = 16) and 0.968 (a = 25), outside 0.98-1.02; not refuted (all within 5 per cent)",
  "Run B-20261201-130237-fcf6527 failed in its figure (empty log axis) after writing step1.json; reran as B-20261201-131027-e015f8f",
  "Batch-45 readings found wrong: the constant-source transient estimate +0.158 at a = 16 (withdrawn); R_rel at a = 25 that mixed shift gauges (+0.026; same-gauge pairs give -0.059 to -0.074)"
 ],
 "next": [
  "After the reader of section 13 (decision 0057 item 2): step 2. When B-20261201-124121-61d2b30 ends, judge J1-J4, then queue the 0.028 member at 8 ppc (A2), L4 (0.028 with the volume lapse) and seed 2, at priority 2",
  "Measure the error terms of A5 (e_M from the 64^3 pair or M8b, e_seed, e_N of the Newtonian wave reference) so that Delta R against R^{N,wave} (|Delta R| <= 0.045) can be called significant or bounded; consider a shift_Gamma leg, since eta does not probe the shift",
  "When q0127 (M8) ends: nrpic-run finish, then judge K1-K3, G3-2 and E2' (population/JOURNAL 2026-11-27 19:02 and 2026-12-01 04:39)"
 ],
 "requests_to_orch": [
  "Decision 0057 item 2: a reader who did not write section 13 of tracks/B-emd-gw/scope/SCOPE_G3.md checks A1-A11 (A11 is new: Delta R is taken against the per-mode Newtonian wave reference) before step 2 (outbox 20261201T132240Z)",
  "Note q0127 (M8): 8-16 card-h expected, at most 20; about 0.64 TB of scratch disk; restarts every 1.0 in t, about 33 card-minutes apart (relies on SIGTERM restarts)"
 ],
 "runs_pending": [
  "q0127 M8 (b-g3-M8-s014-256p8): waiting in the shared queue; chain on the v0.9 card build; output under scratch/B-emd-gw/<run id>/",
  "B-20261201-124121-61d2b30: 0.028 initial data, 128^3, 8 ppc, one core (setsid), started 04:41 PST, 4-8 h; output scratch/B-emd-gw/B-20261201-124121-61d2b30/gr_L8_n128/"
 ]
}

## batch 48b (2026-12-01), B-emd-gw:g3/scope_check2

{
 "status": "done",
 "established": [
  "Verdict in tracks/B-emd-gw/g3/scope_check2/CHECK.md: 'Step 2 may be queued as written' (A2 at 8 ppc, L1, L4, seed 2). Each run can still fail on something (survival, G3-1 at 0.028, the Mr trigger, the size of the slicing term), but the science outcome is fixed in advance: no relativistic departure can be claimed whatever the runs show. R1-R5 should go into the scope before G3-6 is judged.",
  "B1 -> A1 ANSWERED [VERIFIED, B-20261201-141359-c3ea71b]. My own dump parser and full-FFT TT band read a plane wave as A^2 to 4e-16, with shell weight q = 1 and 2 exactly. On the step-1 members q runs from 1.306 to 1.469, and the files' form divided by c_f a moves R_rel by up to 0.050, so withdrawing both forms was needed. My eta-1 R_rel (-0.1990, +0.0219, +0.0016, -0.0593, -0.0381, +0.1791, +0.0050 at a = 4-66) is within 0.0009 of the lead's.",
  "B2 -> A2/A11 ANSWERED IN PART [VERIFIED, same run]. The eta difference of R_rel is <= 0.0017 at every epoch (the lead's numbers reproduced). But eta does not probe whether a shift is present at all. Only the zero-shift pair does, and it exists only to a = 25, where it moves R_rel by <= 0.014. After a = 25 the shift's share in R_rel is unmeasured. A11's 'no relativistic claim' is what makes this harmless.",
  "B3 -> A3/A11 ANSWERED [VERIFIED, B-20261201-141229-a17e8db]. An exact Green's-function propagation (self-test 2.4e-14) reproduces R^{N,wave} within 5e-4 at all seven epochs. The Newtonian wave reference does produce +0.164 at a = 49. That value is shell 1's (+0.208 alone; shells 2-8 give +0.038) and sits at the crest of one oscillation (+0.08 at a = 40, +0.05 at a = 66).",
  "Own error of R^{N,wave} [VERIFIED, B-20261201-141229-a17e8db]. Propagation scheme <= 5e-4; interpolation and snapshot cadence <= 1e-4. The analysis mesh (ng 128 vs 64) moves it by <= 0.008 at a <= 49 but 0.022 at a = 66, half the residual there (Delta R(66) goes from -0.045 to -0.024). Seed and Newtonian particle-mesh terms are not measured by any existing run. The half-mode jackknife scatters R^{N,wave} by 0.011-0.068.",
  "Lapse leg reproduced [VERIFIED, B-20261201-141359-c3ea71b]. R_l raw and corrected are within 0.0005 of the lead's at a = 16-132. L2 failed but was not refuted; L3 holds.",
  "Item 3 [VERIFIED, B-20261201-142636-0c4d0c6]. The Gamma-driver band equals the Newtonian-propagated band of its own particles: within 1.5% to a = 49 and 9% to a = 132 (0.014), and within 2.7% to a = 32 and 10.5% to a = 66 (0.028). The zero-shift raw band departs from it from a ~ 49 (x1.11, 1.56, 4.5, 8.7 at a = 49, 64, 100, 132). So R_s's 5-41% is the zero shift diverging, not an uncertainty of the driver band. The driver band is a well-identified coordinate observable, not a gauge-invariant one.",
  "Item 2 [arithmetic/JUDGEMENT]. A5's significance threshold with the unmeasured terms filled as stated is 0.047-0.11 at a = 16-32 and 0.12-0.19 at a = 49-66, against a measured |Delta R| <= 0.045. A2 at 8 ppc cannot move Delta R (RE1: 1e-5), and L4 and seed 2 only add threshold terms. Step 2 can therefore end only in a bound X(a), and at a >= 49 not even that until e_M(0.028) is measured."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/CHECK.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/README.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/scripts/own_wave.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/scripts/own_band.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/scripts/own_abs.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/g3/scope_check2/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261201-141215-bf0765f/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261201-141229-a17e8db/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261201-141359-c3ea71b/manifest.json",
  "/data/haiyangw/nrpic/wt/B-emd-gw/tracks/B-emd-gw/runs/B-20261201-142636-0c4d0c6/manifest.json",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261201-141229-a17e8db/own_wave.png",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261201-141359-c3ea71b/own_band.png",
  "/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261201-142636-0c4d0c6/own_abs.png"
 ],
 "commits": [
  "3e441380b predictions W-a..W-f, G-0..G-d before any run",
  "own_wave.py commit and failed-run record (B-20261201-141215-bf0765f, own self-test bug, fixed)",
  "eb5cb5af7 G-0 held; prediction A-1/A-2; own_abs.py",
  "79d4c7a64 own band reader reproduces R_rel, R_l, eta difference; q moves R_rel by up to 0.05",
  "a06d6c323 R^{N,wave} reproduced by Green's function; analysis-mesh 0.022 at a = 66",
  "3cdd2eec6 driver band equals Newtonian-propagated band within 9-10.5 per cent; zero shift diverges",
  "cfe1b8b00 CHECK.md: step 2 may be queued as written; requests R1-R5",
  "fdcd65eb3 CHECK.md cross-reference fix"
 ],
 "failed_or_open": [
  "Failed run on record: B-20261201-141215-bf0765f. My closed-form self-test solved a stacked 2x2 system; it was fixed and rerun as B-20261201-141229-a17e8db.",
  "Failed predictions (as written, not refuted): W-c (the analysis mesh moves R^{N,wave} by 0.022 at a = 66; the bound was 0.01) and W-f (half-mode jackknife std at a = 49 is 0.026; the bound was 0.03).",
  "Not measured by anyone: the seed scatter of Delta R (no seed-2 Newtonian pair at L = 8), the Newtonian member's own particle-mesh error, e_M(0.028), and the slicing difference of R_rel (L4 not run). The thresholds in CHECK.md section 4 use stated fills for these.",
  "Not checked by me: Delta R in the corrected rather than the raw band, A6's Mr values, A4's mesh and gauge numbers (taken from the text, arithmetic only), and the first-source items (A8).",
  "No local runs are left running. Commits were not pushed, as instructed (helper)."
 ],
 "requests": [
  "To the lead of B-emd-gw, R1: add the reference's own error to A5's e (analysis mesh, measured 0.022 at a = 66; Newtonian particle mesh, unmeasured; a processor run of the same particles on a 64^3 Fourier mesh [TO VERIFY that run_newton.sh accepts it]). Quote Delta R on ng = 128 or justify 64.",
  "To the lead, R2: a seed-2 Newtonian pair at 128^3, L = 8, on processors (about 12.5 h per member on one core) scheduled with the GR seed-2 members, so that e_seed is the scatter of Delta R rather than of R_rel.",
  "To the lead, R3: put A5's 64^3/128^3 pair at both amplitudes (0.1 card-h) into step 2, to measure R_rel's mesh change directly instead of adding e_M in quadrature.",
  "To the lead, R4: write the step-1 outcomes into SCOPE_G3 section 13 (A2 parts, L2 failed not refuted, L3 held), and name A11 in the pointers of sections 2 and 10 for G3-6.",
  "To the lead, R5: before the step-2 numbers are read, state the expected size of the leading relativistic correction to the band at a = 16-66, with a locator (kb), so that the bound X(a) can be compared with something.",
  "To the lead: include the disk line of decision 0059 item 7 when queueing A2 at eight per cell.",
  "None to core. To orch only if the lead disputes the step-2 line."
 ]
}

## batch 49 (2026-12-01), B-emd-gw:lead

{
 "paused": false,
 "summary": "B-emd-gw lead, batch 49 (2026-12-01 09:15-09:31 PST). Branch track/B-emd-gw pushed (c63da3173). The worktree is clean.\n\nEstablished:\n- Ruling 0061 item 8 is carried out. scope/SCOPE_G3.md section 14 (A12) now holds R1-R4 of g3/scope_check2/CHECK.md. It was committed and pushed (a2dadef13) before any queue entry.\n- A12 says in plain words what G3 will claim: how far the relativistic band strain (Gamma-driver gauge, 128^3) agrees with the Newtonian wave reference of the same particles, and the error of that agreement. No relativistic departure is claimed from these runs.\n- R1: the error of the Newtonian reference itself now enters e. Delta R is quoted on the analysis mesh ng = 128: +0.009, +0.009, +0.004, -0.017, -0.026, +0.009, -0.024 at a = 4-66. On ng = 64 the a = 66 value was -0.045; the analysis mesh moves the reference by 0.022 there (B-20261201-141229-a17e8db, read by me).\n- R2: a Newtonian seed-2 pair is added so the seed term is measured on Delta R. R3: a 64^3/128^3 pair at both amplitudes is in step 2. R4: the step-1 outcomes are recorded in the scope.\n- Review of the independent check (stage/REVIEW-wave3.md, Batch 49): I read its JSON outputs and looked at its three figures. Its numbers are confirmed and I found nothing wrong. I did not rerun its scripts.\n- M8 (q0127, B-20261201-143118-79d4c7a): segment 1 reached t = 1.4375 with a peak of 39.6 GiB; segment 2 (job 6009) is pending. At about 15 segments the projection is about 12.7 card-h, under the 20-hour cap. At t = 1 its band equals q0060 to 1.5e-7 and q0107 to 0.26 per cent (B-20261201-172442-cf96c6d). K2, K3 and G3-2 cannot be judged before a = 64.\n- The 0.028 data at 128^3 with 8 particles per cell (B-20261201-124121-61d2b30) has not finished: 4 h 44 min, outer iteration 14 of at most 36. J1-J3 are judged when it ends; J4 holds so far.\n\nFailed:\n- M8-e1 failed as written: M8/q0060 = 1.084 at t = 1.4375. The cause was tested and confirmed: q0060 was interpolated over 1.0 in t. Interpolated the same way, q0107 is off by 7.7 per cent (B-20261201-172707-e07b702). K2 is now read only where both members have a dump.\n- The first attempt at that cause test failed on my dump selection (B-20261201-172638-cce6ad4, kept on record).\n- K1's memory window (40-48 GiB) failed as written by 0.4 GiB so far.\n\nGates: G0, G1 and G2 are signed. G3 is open and not ready for review.\n\nCard-hours: none were used by this session's own runs. G3 total so far is about 1.65 (step 1 0.80, M8 segment 1 about 0.85). Step 2 is budgeted at 2.3-3.4 card-h and about 0.43 TB of disk.\n\nNext:\n1. When the processor data finish, judge J1-J4, D64 and D2. Then queue M64b, A2, S2a and S2b, with at most four step-2 entries waiting.\n2. Write R5 into the scope before any step-2 number is read: the expected size of the relativistic correction, with a locator (asked of kb). Run R1's Newtonian 64^3 leg.\n3. Read L1, L4 and M64a, and M8 when its chain is DONE.\n\nRequests to orch: none blocking. Two choices differ from the check's wording (outbox 20261201T172830Z): seed 2 at 1 particle per cell and the 64^3 pair at 8 per cell. Nothing of seed 2 is queued yet, so either can still change.",
 "gates_complete": [],
 "failed": [
  "M8-e1 failed as written at t = 1.4375 (M8/q0060 = 1.084). Cause tested and confirmed: interpolation of q0060 over 1.0 in t (B-20261201-172707-e07b702). At t = 1 the two agree to 1.5e-7.",
  "First attempt of the cause test (B-20261201-172638-cce6ad4) failed on my selection of integer-t dumps (header times are 0.25 n + 0.008); kept on record.",
  "K1 memory window 40-48 GiB failed as written so far (39.6 GiB peak in M8 segment 1); not refuted (bound 70 GiB)."
 ],
 "next": [
  "When the processor data finish: judge J1-J4 (0.028 data, 128^3, 8 ppc), D64 and D2a/D2b, then queue M64b, A2, S2a and S2b with predictions already written (at most four step-2 entries waiting, priority 2).",
  "Write R5 into SCOPE_G3 section 14 before any step-2 number is read: the expected size of the relativistic correction with a locator (kb asked). Run R1's Newtonian 64^3 leg on processors.",
  "Read L1, L4 and M64a against L1-a..c, L4-a..b and M64-a..b; read M8 when its chain is DONE (K1-K3, G3-2, K2 at integer t only)."
 ],
 "requests_to_orch": [
  "None blocking. Outbox 20261201T172830Z: A12 is written and step 2 is queued in part. Two choices differ from the check's wording: seed 2 at 1 particle per cell, and the 64^3 pair of R3 at 8 per cell. A line is enough to change either before seed 2 is queued.",
  "Disk note: step 2 is about 0.43 TB and M8 about 0.64 TB on /data; no single run is above 1 TB."
 ],
 "runs_pending": [
  "q0127 M8 chain B-20261201-143118-79d4c7a: segment 2 job 6009 pending; output in scratch/B-emd-gw/B-20261201-143118-79d4c7a/",
  "q0141 L1 (0.014, 128^3, 8 ppc, volume lapse): waiting in the shared queue",
  "q0142 L4 (0.028, 128^3, 1 ppc, volume lapse): waiting",
  "q0143 M64a (0.014, 64^3, 8 ppc): waiting",
  "B-20261201-124121-61d2b30: 0.028 initial data, 128^3, 8 ppc, processors (A2's data), scratch/B-emd-gw/B-20261201-124121-61d2b30/",
  "B-20261201-172212-a2dadef D64: 0.028 initial data, 64^3, 8 ppc, processors (M64b's data)",
  "B-20261201-172248-c8a7ae6 D2a and B-20261201-172303-098ca8d D2b: seed-2 initial data, 128^3, 1 ppc, processors",
  "B-20261201-172732-6b235fe NS2a and B-20261201-172744-bcc6297 NS2b: Newtonian seed-2 pair, processors, 9-16 h each"
 ]
}

## batch 60 (2026-12-02)

{
 "paused": false,
 "summary": "B-emd-gw lead, batch 60 (2026-12-02, 01:18 to 02:40 PST). Branch track/B-emd-gw pushed at 90320c82d; worktree clean; none of this owner's local runs are still going.\n\nEstablished (each run closed, its figure looked at):\n- L1 (q0141, B-20261201-194222-e0cf0ae, 0.77 card-h): L1-a, L1-b and L1-c hold. It reaches a = 143 with no guard stop. R_l at 8 ppc equals R_l at 1 ppc to within 4.5e-6. Mr(132) = 0.054. Reader run B-20261202-101317-da7f190.\n- L4 (q0142, 0.21 card-h): survives (L4-a holds). M64a (q0143, 0.04 card-h): M64-a and M64-b hold; the 64^3/128^3 band ratio is 1.000 up to a = 32 and 0.963 at a = 132.\n- Processor runs: J1 to J3 hold; D64, D2 and the Newtonian seed-2 pair hold (B-20261202-093150-8d5e089). The seed-2 Newtonian wave reference holds WS-a to WS-c; its realisation scatter is 0.005 to 0.054 at a = 16-66 (B-20261202-093714-2f21ec1).\n- These unblocked three members, queued at priority 2: q0157 A2 as a chain, and q0158 as one batch job holding M64b, S2b and S2a. The batch is used because M8 and A2 already hold the two chains allowed per owner.\n- R5 is now in the scope as SCOPE_G3 A13, written at 01:39 before any step-2 number was read. The matter-era horizon term comes from arXiv:1804.08577 L406-L411 (checked at the lines) and kb run kb-20261202-055029-7484dd1; it is at most 0.076 to 0.018 on shell 1. That term is already inside the Newtonian wave reference by construction, and it moves R by 0.03 to 0.21. There is no prediction for the slicing-dependent remainder.\n- Error budget (B-20261202-102725-67ee797): the terms measured so far give e = 0.044, 0.021, 0.034, 0.009, 0.046 at a = 16, 25, 32, 49, 66. |Delta R| on ng 128 is 0.004, 0.017, 0.026, 0.009, 0.023, so it stays within e at every epoch. The largest terms are slicing (0.044 at a = 16), the 0.014 mesh half (0.033 to 0.038) and the reference analysis mesh (0.022 at a = 66).\n- What can be said today: the full-GR band agrees with the Newtonian wave reference to a few per cent (|Delta R| up to 0.026) at 1 ppc and seed 1. The error budget still lacks four terms, and no departure is claimed.\n- DISK.md (B-20261202-093852-1e158f9): 2.10 TiB in total; 414 GiB are intermediate restart files of 17 ended chains, 150 and 126 GiB of them in the 261 and 272 GB directories. Nothing was deleted.\n\nFailed:\n- L4-b refuted at a = 16: the slicing difference is 0.044 against a bound of 0.04. A5's slicing criterion fails at a = 16, 25, 49 and 66, as I had expected.\n- J4 failed as written: 8.9 h against 4-8 h (not refuted).\n- The seed-2 reference figure carries seed-1 overlays with wrong labels; the JSON numbers used above are unaffected.\n\nGates: G0, G1 and G2 are signed. G3 is open and not ready for review (stage/G3/OPEN.md).\n\nCard-hours: about 1.0 closed this session (L1, L4, M64a). M8 has run 10 segments, about 8.5 card-h. Toward G3, about 10.6 of 60 used, with about 6.3 more queued.\n\nStill running: q0127 M8 (B-20261201-143118-79d4c7a) is at t = 13.9 (a = 63) with about 6 segments to go; output in scratch/B-emd-gw/B-20261201-143118-79d4c7a. It is projected to reach about 0.91 TB against the 0.64 TB stated (orchestrator asked).",
 "gates_complete": [],
 "failed": [
  "L4-b refuted at a = 16: slicing difference R_rel(volume) - R_rel(conformal) = 0.044 > 0.04 (B-20261202-101317-da7f190)",
  "A5 slicing criterion (difference < |Delta R|/3) fails at a = 16, 25, 49, 66 (the expected failure)",
  "J4 failed as written: the 0.028 data at 128^3/8 ppc took 8.9 h against 4-8 h (not refuted)",
  "wave_seed.py figure: own_wave.py draws seed-1 overlays into the seed-2 figure (labels wrong); the JSON numbers are unaffected",
  "M8 disk statement: about 0.91 TB projected against 0.64 TB stated"
 ],
 "next": [
  "When q0158 ends: read M64b (M64-c), S2a and S2b (S2-a, S2-b) for e_seed on Delta R and e_M(0.028), then rerun budget.py. When q0157 A2 ends: A2-a to A2-c and G3-1 at 0.028.",
  "Run the Newtonian particle-mesh 64^3 leg on processors (R1 e_ref, about 13 h on one core) in a session that can close it, and add an option to wave_seed.py that drops the seed-1 overlays from its figure.",
  "After A2 ends: enter F256 (chain, priority 5, --keep-rst 3) for G3-7 and C7; read M8 K1-K3 and G3-2 when its chain is DONE, and name its restart files to keep in DISK.md."
 ],
 "requests_to_orch": [
  "Confirm that M8 (q0127, B-20261201-143118-79d4c7a) may run to its end at about 0.91 TB (0.27 TB above the stated 0.64 TB; every restart file is kept because it started before core-v0.12), or tell me to stop the chain after a segment (outbox 20261202T095251Z).",
  "Note: the step-2 members M64b, S2b and S2a run as one batch entry (q0158), not as chains, because of the two-chain limit; the deck, build and options are unchanged."
 ],
 "runs_pending": [
  "q0127 M8 chain B-20261201-143118-79d4c7a (running; t = 13.9 of 21.916; output scratch/B-emd-gw/B-20261201-143118-79d4c7a)",
  "q0157 A2 chain (waiting, priority 2, about 1 card-h)",
  "q0158 batch M64b + S2b + S2a (waiting, priority 2, about 0.5 card-h; list g3/step2/inputs/b60_m64b_s2.list)"
 ]
}

## batch 71 (2026-12-02) B-emd-gw:lead

{
 "paused": false,
 "summary": "Lead of B-emd-gw, batch 71 (2026-12-02 15:04-15:34 PST). Branch track/B-emd-gw is pushed at 5dfa974ef and the worktree is clean.\n\nWhat is established. I closed both finished card entries: q0157 A2 is B-20261202-173156-90320c8 (0.84 card-h) and q0158 is B-20261202-174402-1199833 (0.43 card-h). I read them against the predictions written before the runs, in g3/step2/JOURNAL.md (2026-12-01 09:20) and the budget prediction written at 15:05. The new reader is g3/step2/scripts/read_step2b.py, run as B-20261202-230725-1760ffc. I looked at all three figures (step2b.png, budget.png, mr.png).\n- G3-1 holds at amplitude 0.028. The band-strain ratio of A2 (8 particles per cell) to S-a (1 particle per cell) is 0.99941 to 1.000001, and R_rel moves by about 1e-5 between the two samplings.\n- The 64/128 mesh change of R_rel is 0.0002 to 0.016 at a = 16-49 and 0.057 at a = 66.\n- The seed error e_seed, measured on Delta R, is 0.0001 to 0.010.\n- Budget (B-20261202-232541-75df202): with every step-2 term measured, e = 0.045, 0.017, 0.011, 0.021, 0.062 at a = 16-66. |Delta R| is 0.004, 0.018, 0.026, 0.009, 0.023 for seed 1 and 0.008, 0.023, 0.030, 0.006, 0.023 for seed 2.\n- So |Delta R| is larger than the measured e at a = 25 (1.03 e) and a = 32 (2.4 e), with the same sign in both seeds. It stays below 3e and below the conservative e of 0.022 and 0.035. No departure is claimed (scope A12); where |Delta R| > e the bound becomes X(a) = |Delta R| + e.\n- G3-5 (B-20261202-232544-8eea4ec): the 128^3 members at 8 particles per cell sit at Mr 0.057-0.058. The 64^3 member M64a reaches Mr 0.103 at a = 132, just above the 0.10 bound.\n- Source filter at refinement faces (decision 0075 item 6): none of this track's statements can carry that error. Every member runs on one uniform periodic level, and all 14 decks set nfilter = 0.\n- Disk (B-20261202-231739-4a85015): scratch/B-emd-gw holds 2.54 TiB. M8 is at 803 GiB at t = 20.5 and will reach about 860 GiB (0.92 TB) at its end, which decision 0072 allows.\n- I acknowledged 11 inbox messages and posted one request to orch (outbox 20261202T232823Z).\n\nWhat failed:\n- Budget predictions: BU-b was refuted at a = 25 and 32; BU-a and BU-c failed.\n- M64-c failed as written at a = 66 (0.057 against 0.04), not refuted.\n- S2-b failed as written (the factor-two drop was not met at a = 25 and 49), not refuted.\n- My first close of q0157 ran in the wrong directory and failed. The rerun succeeded, but A2 was read while its checksums were still being taken; this is on record.\n\nGate status: G0, G1 and G2 are signed. G3 is not ready for review. Of its items, only the reference's particle-mesh term in G3-6 is still unmeasured. G3-5 waits for a ruling on M64a, F256 (G3-7) is not entered, and G3-8, the note, the ledger and the verifier are not done. stage/G3/OPEN.md lists each item with its card-hours.\n\nCard-hours: 1.27 used by the two entries this session; about 16.4 of 60 used toward G3 in total. I entered nothing new: decision 0080 item 4 holds new chains back and M8 holds this owner's chain place.\n\nStill running: q0127 M8, run B-20261201-143118-79d4c7a, segment 16 (job 6108) at t = 20.5 of 21.916. Its output goes to scratch/B-emd-gw/B-20261201-143118-79d4c7a; when it ends it is read for G3-2, K1-K3 and G3-5.",
 "gates_complete": [],
 "failed": [
  "BU-a (budget prediction, written 15:05): e did not grow at a = 25 and 32 (0.021 -> 0.017, 0.034 -> 0.011), because the direct mesh term is smaller than the half-estimate",
  "BU-b REFUTED at a = 25 and 32: |Delta R| = 0.0175 and 0.0263 against e = 0.0170 and 0.0111 (B-20261202-232541-75df202)",
  "BU-c failed at a = 25 (largest term the slicing) and a = 32 (the reference's analysis mesh)",
  "M64-c failed as written at a = 66: mesh change of R_rel 0.0565 against 0.04; not refuted (B-20261202-230725-1760ffc)",
  "S2-b failed as written: the Delta R seed scatter is not half the R_rel scatter at a = 25 and 49; not refuted (majority smaller)",
  "G3-5: M64a Mr(a = 132) = 0.103 > 0.10 (B-20261202-232544-8eea4ec)",
  "First nrpic-run finish of q0157 ran from the main checkout and failed (no manifest); the rerun succeeded, but A2 was read while its checksums were being taken (recorded)"
 ],
 "next": [
  "Newtonian 64^3 particle-mesh leg on processors (scope R1; one core, about 13 h; a deck change of pop_newton128.athinput), with its prediction written first: the last term of e, which decides whether |Delta R| at a = 25-32 is covered (needs orch approval)",
  "When M8 (q0127) ends: nrpic-run finish first (0.86 TB takes long), then read G3-2 (256/128 at 8 particles per cell to a = 132), K1-K3 and G3-5 with mr_members.py",
  "Enter F256 (G3-7/C7; chain, priority 5, --keep-rst 3, about 0.12 TiB) once a chain place frees and decision 0080 item 4 allows; then the G3 note section, ledger and a fresh verifier (C17, C6, C18)"
 ],
 "requests_to_orch": [
  "Ruling on G3-5 for M64a (64^3, 8 particles per cell): Mr = 0.103 > 0.10 at a = 132. The section-5 trigger prescribes a 27-per-cell member at 128^3, which does not address a 64^3 mesh-leg member. Proposal: quote its a = 132 value (it enters only the a = 66 mesh term) with its Mr beside it, and run nothing (outbox 20261202T232823Z)",
  "Approve the Newtonian 64^3 particle-mesh leg on processors (one core, about 13 h), the last unmeasured term of the error budget, for the next session of this track"
 ],
 "runs_pending": [
  "q0127 M8 chain, run B-20261201-143118-79d4c7a, segment 16 (job 6108) at t = 20.5 of 21.916; output in /data/haiyangw/nrpic/scratch/B-emd-gw/B-20261201-143118-79d4c7a; read for G3-2, K1-K3 and G3-5 when chain/STATUS is DONE"
 ]
}

## batch 72 (2026-12-02) B-emd-gw:lead

{
 "paused": false,
 "summary": "B-emd-gw lead, batch 72 (2026-12-02, 18:55-19:55 PST). The branch track/B-emd-gw is pushed (de8b61985).\n\nEstablished, with the figures looked at:\n- M8 (q0127, B-20261201-143118-79d4c7a) ran to a = 143 in 13.82 card-h (sacct over jobs 6002-6115). Prediction E2' (8.0-16.4 card-h) holds.\n- The reader is B-20261203-030511-ac62c8b (m8_final.png). G3-2 holds: the 256^3 band divided by the 128^3 band at 8 ppc is 1.012, 1.011 and 0.998 at a = 64, 100 and 132. It is never more than 2.1% from 1 up to a = 132, and 0.990 at a = 143.\n- K2 holds: going from 1 to 8 particles per cell at 256^3 changes the band by at most 1.0e-4 over 21 common dumps.\n- G3-5 holds for M8: Mr(132) = 0.040, inside my prediction of 0.03-0.07. M64a stays quoted as failed as written at 0.103 (decision 0082 item 2).\n- K1: the run had no guard stop and K_max stayed below 0 after t = 9.\n- Budget with M8 beside it (B-20261203-033830-2d9aff0): the 128-to-256 mesh term of the 0.014 member is 0.0001, 0.005, 0.011, 0.013 and 0.001 at a = 16 to 66. It is smaller than the 64-to-128 term at a = 25, 32 and 66. With it, |Delta R| is covered at a = 25 (0.98 of e) but not at a = 32 (1.66 of e). No claim is made.\n- The approved Newtonian 64^3 particle-mesh leg is running: B-20261203-030147-148a354, two members on one core each, started 19:01 PST, about 11-13 h. The prediction PM-a..c is in g3/step2/JOURNAL.md (19:00). Its first part holds: the 64^3 Fourier mesh accepts the 128^3 particles.\n- DISK.md: M8 takes 863 GiB (restart files 558, particle snapshots 198, field dumps 107). No reading names the 74 restart files pop.00001-00037 (529 GiB); their list is in B-20261203-030228-63008f6/m8_disk.json, for the user's decision. Nothing was deleted.\n- stage/G3/OPEN.md now has M8 and the budget table. I acknowledged decision 0082 and posted the report to the orchestrator (outbox 20261203T034016Z).\n\nFailed:\n- K1 memory part, failed as written: 39.6 GiB against the predicted 40-48.\n- One part of the budget prediction failed as written: the M8 mesh term at a = 32 is 0.0113, above the 0.01 written.\n- K3 (halo counts) was not read. The halo-finder run on 2^27 particles had not finished one catalogue after 40 min, so I stopped it (B-20261203-030028-e16f186). My cost estimate for it was wrong.\n- Two first tries were stopped and are on record: the first reader (B-20261203-030023-2aa3b50), whose memory-mapped reads ran at 1.3 MB/s, and the first PM-leg start (B-20261203-030017-e031838), which wrote no restart files.\n\nGates: G0, G1 and G2 are signed; G3 is open and not ready for review.\nCard-hours this session: none. Toward G3: 16.91 of 60.\n\nStill running:\n- The PM leg, with output in scratch/B-emd-gw/B-20261203-030147-148a354/newton_s0{14,28}_pm64.\n- The close of M8 (nrpic-run finish), detached and hashing 0.86 TB for several hours. Its log is scratch/B-emd-gw/tmp/finish_M8.log, and it commits the manifest itself when it ends.\n- Nothing is in the card queue.",
 "gates_complete": [],
 "failed": [
  "K1 memory part failed as written: 39.6 GiB peak against the predicted 40-48 GiB (not refuted)",
  "Budget prediction of 19:07, part '<= 0.01 at a = 32', failed as written: the M8 128/256 term is 0.0113",
  "K3 not read: FoF halo catalogue on 2^27 particles did not finish one catalogue in 40 min (run B-20261203-030028-e16f186 stopped); my cost prediction (10-40 min and 30-120 GB per catalogue) failed",
  "First band-reader try B-20261203-030023-2aa3b50 stopped: memory-mapped cold reads ran at 1.3 MB/s per process",
  "First PM-leg start B-20261203-030017-e031838 stopped after one minute: no restart files; restarted with them as B-20261203-030147-148a354",
  "The session-bound nrpic-run finish of M8 was stopped after 17 min without a cache; restarted detached"
 ],
 "next": [
  "Close the PM leg B-20261203-030147-148a354 when its run.log shows exit 0. Run newton_wave.py on the two 64^3 members (add a --members switch) to get e_pm, add it to budget.py and budget_m8.py, and judge PM-a..c (g3/step2/JOURNAL.md 19:00).",
  "K3: rewrite analyze.halo_catalog to sort the labels once instead of looping per halo. Rerun the equal-mass halos-only catalogue on M8 at t = 14, 16, 18, 20, 21 on 2 cores and compare with q0060's counts (8, 13, 15, 15, 22).",
  "F256 (G3-7/C7), when decision 0080 item 4 allows: priority 5, --keep-rst 3. Then G3-8, the note, the ledger and a fresh verifier (C17, C6, C18)."
 ],
 "requests_to_orch": [
  "Confirm that the PM leg may use two cores (one per amplitude member, about 11-13 h) instead of one core for about 26 h. R^{N,wave} needs both s014 and s028 (outbox 20261203T034016Z).",
  "Pass to the user the list of M8 restart files that no reading names: pop.00001-00037, 74 files, 529 GiB. The paths are in scratch/B-emd-gw/B-20261203-030228-63008f6/m8_disk.json under unnamed_paths (DISK.md, batch 72). Keep pop.00000 and pop.00038."
 ],
 "runs_pending": [
  "B-20261203-030147-148a354: Newtonian 64^3 PM leg on processors (2 cores), started 19:01 PST 2026-12-02, about 11-13 h. Output in scratch/B-emd-gw/B-20261203-030147-148a354/newton_s014_pm64 and newton_s028_pm64. Close it with nrpic-run finish.",
  "nrpic-run finish B-20261201-143118-79d4c7a (the close of M8): detached, hashing 0.86 TB for several hours. Log at scratch/B-emd-gw/tmp/finish_M8.log; it commits the manifest itself when it ends.",
  "Card queue: nothing of B-emd-gw is queued or running."
 ]
}

## Batch 77 (2026-12-05), B-emd-gw:lead

**paused**: False

**summary**: I closed the Newtonian particle-mesh run and measured its error term. Every error term the scope (A12) defines is now measured, and a = 32 is still not covered: no departure is claimed there, as A12 requires. I also wrote the halo catalogue routine that sorts labels once, and with it K3 holds. Nothing failed silently, nothing is running, no card-hours were used, and the branch is pushed (71d744441).

**Runs left from batch 72.** Both had ended. M8's close finished on its own (commit 90c67a4fa). The particle-mesh run B-20261203-030147-148a354 exited 0 on 2026-12-03 at 13:20Z. I closed it this session; it hashed 113 GB.

**Particle-mesh term (e_pm).** I read the run with both readers of the reference: wave_seed.py (B-20261205-162823-384dc6d) and newton_wave.py with a new two-member switch (B-20261205-162828-75a7098). The budget run is B-20261205-171234-35d33fc; I looked at budget_pm.png and newton_wave.png.
- e_pm = 0.0001, 0.0013, 0.0014, 0.0065, 0.0109 at a = 16, 25, 32, 49, 66. That is 2.5 to 5 times smaller than the mesh error of the relativistic runs.
- With e_pm in, |ΔR|/e = 0.09, 1.02, 2.35, 0.38, 0.37. Adding M8's 128/256 mesh term gives 0.09, 0.98, 1.66, 0.33, 0.37.
- At a = 32, |ΔR| is 2.35 e (1.66 e with M8's term). What the runs support there is the bound X(32) = 0.037 (0.042 with M8's term). Two possible causes are not measured: the shift's share after a ≈ 30, and a 256³ member at amplitude 0.028 (M8b).

**K3 (halo counts of M8).** The new routine halo_sorted.py gave the same catalogue as the old one to the bit on a planted test box (B-20261205-160651-2cb5752). Results are from catalogues B-20261205-170615-ba105f2 and judgement B-20261205-172713-4efb7a1; I looked at k3.png.
- M8 halo counts are 9, 11, 14, 8, 11 against q0060's 8, 13, 15, 15, 22, inside 2√N+2 at every epoch.
- The counts did not rise toward the 128³ counts.
- Unexpected: M8's largest group is about 3 times q0060's at a = 121 to 132. I suspect groups merging in the finder at 8 particles per cell, but that is untested.

**Failed:**
- Prediction PM-b was refuted: e_pm is not within a factor 3 of the relativistic mesh term.
- PM-c was refuted by its first clause: e_pm(25) = 0.0013, below the 0.006 needed to cover a = 25.
- The first K3 run (B-20261205-161002-ff96350) lost a catalogue when a pool worker vanished and the pool hung. I stopped it; the cause is not known.
- My K3 cost prediction ("8-20 min per catalogue") was wrong: they took 3.7 to 8.3 min.
- The first try of the K3 judge script (B-20261205-172705-d50ba15) failed on a numpy bool; I fixed it and reran.

**Gates.** G0, G1 and G2 are signed. G3 is not ready for review: F256, the literature item G3-8, the ledger, the note section and a verifier are missing (stage/G3/OPEN.md).

**Delta (in STATUS.md, details in DELTA_RUNS.md):**
- M8b at 39.6 GiB does not fit a 40 GB A100; it goes to an A40 or an H200.
- F256 is estimated at 31 to 36 GiB. It runs on an A100 only if its first segment measures below 37 GiB, otherwise on an A40.
- A 512³ member would need 240 to 310 GiB (estimate) on 8 to 16 cards. The population deck has never run on several ranks, so a two-rank test comes first.
- F256 was not entered here because of the disk rule.

All nine inbox messages are acknowledged. I posted one message to the orchestrator (20261205T172855Z).

**gates_complete**

**failed**
- PM-b refuted: e_pm/(GR mesh 64/128 term) = 0.24, 0.20, 0.40, 0.19 at a = 25-66, outside a factor three at a = 25, 32, 66 (B-20261205-171234-35d33fc)
- PM-c refuted by its first clause: e_pm(25) = 0.0013 < 0.006; a = 25 is not covered by e with e_pm (1.02 e), only with M8's term (0.98)
- K3 first try B-20261205-161002-ff96350: a pool worker vanished and its task was lost, so nothing was written; stopped and closed as stopped; cause not known (a memory kill is possible, untested)
- Cost prediction for the K3 second try ('each catalogue 8-20 min') failed on the fast side: 3.7-8.3 min
- K3 judge first try B-20261205-172705-d50ba15 failed on a numpy bool in the JSON; fixed and rerun as B-20261205-172713-4efb7a1

**next**
- G3-8 on processors from existing dumps: the sigma^(7/2) law at equal stage, and the 0.014 band against the near-field estimate within 15 per cent at a = 6-20
- Write the C6 ledger and the C17 note section for G3, then a fresh C18 verifier of the G3 numbers (steps 1-3, M8, the reference with e_pm, K1-K3)
- F256 on Delta per DELTA_RUNS.md once the port tests allow, measuring the first segment to choose A100 or A40; optional ~10 min processor test of the K3 merging caveat (linking length 0.1, or a spherical-overdensity finder on M8 at a = 121)

**requests_to_orch**
- Once the G3 ledger exists, schedule a fresh C18 verifier session for the G3 numbers (outbox 20261205T172855Z)
- Note for the Delta plan (information, no action needed now): M8b needs an A40 or an H200; F256 is an A100 or A40 depending on its measured first segment; a 512^3 member needs 8-16 cards and a two-rank test of the population deck first (DELTA_RUNS.md)

**runs_pending**

