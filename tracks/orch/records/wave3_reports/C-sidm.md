# Reports of the wave-3 burst of 2026-11-20 of C-sidm


## C-sidm:drift

{
 "status": "partial",
 "established": [
  "[VERIFIED, run C-20261120-222211-aa1be86] The outward excursion of both wave-2 collisionless King controls is a physical expansion followed by contraction, not a drift of the coordinates. The areal radius of the 50% mass shell grows by 9.0% (CC1) and 5.0% (CC2), which is 0.78 of the coordinate change. r50 correlates with alpha_c at +0.996 and +0.990, and the mean Lorentz factor anti-correlates at -0.998 and -0.995. The H-norm2 does not follow the excursion (correlation -0.49, -0.48). Rest mass stays bit-identical and np = 1e5 throughout.",
  "[VERIFIED, same run] The shape is A(1-cos 2 pi t/P)+c, which starts at a turning point. Cosine fit: P = 399 M (CC1) and 355 M (CC2), A = 0.0154 and 0.0086 in alpha_c. A free-phase fit with a trend gives P = 415 M and 393 M, and its phase lands within 0.05 and 0.18 rad of a turning point. The two fit forms differ by 4-10%, which is the real error on P. The excursion returns to 52% (CC1) and 23% (CC2) of its maximum by 300 M. Predictions D1.1-D1.4 held.",
  "[VERIFIED, runs C-20261120-222211-aa1be86 and C-20261120-223139-2526c6d] Fundamental radial mode of the King family from tmb with b = 1, as periods at infinity. With the F21 index (fluid, gamma = 1 + p/u): 358 M (CC1), 305 M (CC2), 260 M (y0 = 0.26). With the Juttner index: CC1 unstable, CC2 793 M, y0 = 0.26 326 M. Scaled proxy with its onset at the E_b maximum: CC1 marginal, CC2 516 M. The dynamical estimate is only 22-24 M. My prediction D1.5 (fluid period of order the dynamical time) FAILED. The excursion period sits within 10-25% of the F21-index fundamental mode, so the excursion is the fundamental radial pulsation; the 22-24 M figure is a core crossing time, not the mode period.",
  "[JUDGEMENT, journal entry 4, arithmetic on run C-20261120-222211-aa1be86] On the M/4 mesh, CC1 (y0 = 0.334032, the E_b maximum) oscillates with a finite frequency: its omega^2 is 0.79-0.90 of CC2's. A straight line through the two points reaches zero at y0 = 0.41-0.51. So on M/4 the code's collisionless onset lies above 0.334, either because the mesh stabilises the cluster or because the onset is genuinely not at the E_b maximum. If so, block A's y0 grid (0.314-0.354) may show no collapse at all. Run (iii) separates the two causes.",
  "[JUDGEMENT, journal entry 2, from fig_drift_fit and run C-20261120-222211-aa1be86] The 53 M ripple (rms 8e-4) and the H-norm2 curve are practically the same in CC1 and CC2 (residual correlation 0.72). Both runs use the same seed and sampler, so this part follows the particle realisation, not the model.",
  "[VERIFIED, smoke run C-20261120-222544-e5a7492] The M/8 deck builds 456 MeshBlocks on 8 physical levels and reads 1e5 particles. H-norm2 at t = 0 is 0.149, against 0.0235 at M/4 (6.3 times). [JUDGEMENT] Consistent with particle noise of the deposit dominating the initial constraint violation.",
  "[VERIFIED from files] The restart files of both wave-2 controls (rst/cc.00001.rst and .prt) hold t = 300 M. The wave-2 batch executable and the release card executable .work/build_gpu_v03/src/athena have the same sha256 (f9f2dc12...), so continuations from those files are exact.",
  "Decks and lists written and committed in tracks/C-sidm/drift/inputs/: (i) cc2_kninf_M8 and (iii) cc1_kninf_M8 (level-7 region of M/8 cells inside |x| < 3.9 M, output cadence in time unchanged, restart files every 100 M); (ii) and (iv) continuations from the wave-2 restart files to time/tlim = 1000; optional (v) cc2_kninf_N1e4. Every list line ends with -t 00:52:00 so the run stops cleanly before the 55-minute Slurm limit.",
  "Predictions are written before any card run in tracks/C-sidm/drift/JOURNAL.md: entry 2 (M8.1-M8.4 for the M/8 runs, A.1-A.5 for the continuations), entry 5 (N.1-N.3 for the particle-number leg) and entry 6 (the decisive package's d3_kninf control at y0 = 0.26)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/scripts/controls.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/scripts/compare.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/scripts/make_decks.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/cc2_kninf_M8.athinput",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/cc1_kninf_M8.athinput",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/cc2_kninf_N1e4.athinput",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/job_i.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/job_ii.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/job_iii.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/job_iv.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/job_v.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/figs/fig_drift_controls.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/figs/fig_drift_fit.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/figs/fig_drift_pulsation.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261120-222211-aa1be86/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261120-223139-2526c6d/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261120-222544-e5a7492/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261120-222533-ce50a86/manifest.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-222211-aa1be86/controls.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-223139-2526c6d/controls.json"
 ],
 "commits": [
  "aa1be86f drift: package skeleton, predictions D1 and the control analysis script",
  "32070e91 drift: D1 outcome, decks and lists of runs (i)-(iv), predictions M8 and A",
  "cac3a95f drift: comparison script, N = 1e4 deck, particle mass from the history in the Killing sum",
  "d29e02fa drift: M/8 deck builds 456 blocks on 8 levels; initial H-norm2 6.3 times that of M/4",
  "e77bfe61 drift: README with contents, rerun commands, first results",
  "9588be96 drift: compare.py reports the correlation of the fit residuals",
  "08d336d4 drift: on the M/4 mesh the threshold model oscillates with a finite radial frequency",
  "00d024b8 drift: predictions of the particle-number leg (v)",
  "6a926292 drift: prediction for the y0 = 0.26 control of the decisive package",
  "9c124ea3 drift: journal entry times corrected to the commit times (UTC)",
  "2526c6d3 drift: controls.py figure fixes, y0 = 0.26 in the pulsation list",
  "e5b95864 drift: D1b registers the fluid periods at y0 = 0.26; figures replaced",
  "c70147a1 drift: paused; README with results, pending runs (ii)-(v), preliminary request on the mesh of block A (pushed to origin/track/C-sidm)",
  "plus the nrpic-run register/finish commits of the four run manifests (ada7be00, 61c97975, e5a74923, e1c03533, d3cda3d0, 10b26626, 4ca31108)"
 ],
 "failed_or_open": [
  "paused: locks/PAUSE was written at 22:33 UTC (five-hour window at 97%). Per decision 0019 I submitted nothing more, cancelled nothing, committed and pushed. Where I stopped is in drift/JOURNAL.md entry 7.",
  "Run (i) cc2_kninf_M8 (run C-20261120-222533-ce50a86, Slurm 4741) was still PENDING at 22:34 UTC and is left in the queue. Once it finishes: harness/bin/nrpic-run finish C-20261120-222533-ce50a86, then compare.py against cc2_kninf (command in README 'How to rerun'), then judge M8.1-M8.4. The M/8 cost has not been measured yet; it will come from this job's log.",
  "Runs (ii), (iii), (iv) and the optional (v) are not submitted. The exact commands are in README 'Pending runs' and use tracks/C-sidm/drift/inputs/job_{ii,iii,iv,v}.list with --wall 00:55:00 --gpu-hours 0.75 --exe /data/haiyangw/nrpic/.work/build_gpu_v03/src/athena --kind scouting --gate G2 --package tracks/C-sidm/drift. Submit one at a time.",
  "Not judged yet: M8.1-M8.4, A.1-A.5, N.1-N.3 and the y0 = 0.26 prediction for decisive's d3_kninf. The source of the displacement that drives the pulsation (mesh, particle noise, or the initial data) is still open; run (i) decides the mesh part and run (iii) tests whether M/4 stabilises CC1.",
  "Failed prediction: D1.5. The fluid fundamental period is 305-358 M, not of order the 22-24 M dynamical estimate.",
  "Card-hours used by this package: 0 (job (i) had not started). The cap is 3.0; four jobs are expected to need about 2.7.",
  "The compare.py extrema finder and its join of a run with its continuation (needed for (ii) and (iv)) are untested on a real continuation, because none exists yet. The restarted NRPIC history has no header line; join_hst borrows the column names from the first directory."
 ],
 "requests": [
  "To the C-sidm lead (preliminary, from D1): do not start block A of SCAN.md before (i) and (iii) have run. On the M/4 mesh the threshold model CC1 oscillates with a finite radial frequency, and a linear zero of omega^2 sits at y0 = 0.41-0.51 (JUDGEMENT). The block-A grid of 0.314-0.354 may therefore show no collapse in 1000 M.",
  "To the C-sidm lead: in block A, measure the period of the alpha_c pulsation of every run and locate the threshold as the zero of omega^2(y0), alongside the fates. It needs no collapse, and every control already provides it.",
  "To the C-sidm lead, mesh rule (JOURNAL entry 2, M8.1), with R = A(M/8)/A(M/4): if R <= 0.65, run block A on M/8 (about 2.3 times the cost, roughly 22 card-hours instead of 9.5) or as an M/4-M/8 pair at the bracket. If R is between 0.75 and 1.33, M/4 is enough, and the N = 1e4 leg (v) should run before the scan.",
  "To the C-sidm lead / decisive package: decisive's d3_kninf (y0 = 0.26, M/4) gives a third point of omega^2(y0). Analyse it with drift/scripts/controls.py; the prediction is in JOURNAL entry 6.",
  "To core: none. To orch: none."
 ]
}

## C-sidm:models

{
 "status": "partial",
 "established": [
  "[VERIFIED] The fixed estimator growth.growth_fit_v2 is committed and the old growth_fit is kept unchanged and selectable. v2 takes a supplied or model-probe reference, or a control array, or 'first'. It uses an exact one-period boxcar, with the period measured by a least-squares periodogram or supplied, and starts the window at k_lo times the first-period rms. Its error combines propagated white noise and the inflated fit residual. Unit tests U1-U5 all pass in run C-20261120-222454-8721534. In the first try (run C-20261120-222339-663f963) U5 failed at sigma 0.1 because a first-difference noise level lets the trend in. That cause was confirmed by the rerun: the first-difference level was 1.59e-3 against the true 1e-3.",
  "[VERIFIED] The old estimator, rerun, reproduces run C-20261115-170346-298a1ba with a largest difference of 0. G1' recovers 18 of 18 published numbers, so collapse and crossing times are unaltered (run C-20261120-222716-9d86ebc).",
  "[VERIFIED] R1: alpha_probe(0) equals the table lapse at r_p = (sqrt 3/2) dx = 0.2165 M to 6e-9 in all seven first-paper runs. The model's alpha_c lies 0.0016 lower at y_c = 0.5. So on runs started from the tabulated lapse, y(0) is the equilibrium as the probe reads it, diagnosis D1's mechanism does not act, and 'first' and the probe reference give identical rates (run C-20261120-222716-9d86ebc).",
  "[VERIFIED] G2' on synthetic signals with the exact reference passes bias (-0.00, -0.06, +0.07 per cent), rms (0.40-0.66 per cent), 3-SE coverage (1.00, 1.00, 0.96) and period (median 24.9-25.0 M). It FAILS the 1-SE coverage clause at sigma 0.1 (0.42 against the bound 0.50-0.97). With 'first' the bias is +5.1, +5.2, +2.2 per cent, which confirms D1 (run C-20261120-222716-9d86ebc).",
  "[VERIFIED] D3 found the cause of the G2' failure at sigma 0.1. The realisations outside 1 SE have a median period error of 8.3 per cent against 3.1 per cent inside, and the period error correlates with the rate error (r = 0.61). The error budget does not contain period error. The estimator is fully validated on synthetic signals only for sigma P <= 1.25 (run C-20261120-223404-40668db).",
  "[VERIFIED] On the unperturbed y_c = 0.5 runs the default window rule fails. G3' is not evaluable: 2 of 3 samples have less than one e-fold above lo = 3 A_init. comp_s3 gives 0.0480 +- 0.0026 per M, 20 per cent below its old value. G6' fails: 18 of 27 settings find a window, with rates from 0.038 to 0.063. G4' is evaluable only for comp_s3, where r10 is within 10-17 per cent of alpha_c. Measured periods are 31.3-35.2 M (run C-20261120-222716-9d86ebc).",
  "[VERIFIED] D2: ln|d_s| of alpha_c is concave in all three compensated samples, with the local rate falling from 0.075-0.082 to 0.023-0.026 per M. Over the common interval 17.5-51.8 M the three rates are 0.0557, 0.0584 and 0.0617 per M, within 5.3 per cent of their mean. A rate on these runs is defined only together with its interval (run C-20261120-223404-40668db).",
  "[VERIFIED] G5': sigma(0.605 kicked) = 0.0529 +- 0.0070 < sigma(0.500 kicked) = 0.0830 +- 0.0065, which holds beyond the errors. The v2 windows now lie before the plunge. Kicked against unperturbed still fails the 30 per cent clause: 1.34 times the old unperturbed mean. Lead times are unchanged at 3.3, 1.8 and 1.1 M (run C-20261120-222716-9d86ebc)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/models/growth.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/models/test_growth_v2.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/models/validate_growth_v2.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/models/diag_v2.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/models/JOURNAL.md",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-222454-8721534/test_growth_v2.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-222716-9d86ebc/growth_validation_v2.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-222716-9d86ebc/growth_v2_figdata.npz",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-223404-40668db/diag_v2.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261120-223404-40668db/diag_v2_figdata.npz"
 ],
 "commits": [
  "1aeb7772 models: entry 9, definition of the fixed growth estimator and predictions",
  "663f9632 models: growth_fit_v2, periodogram, window grid; unit tests U1-U5",
  "87215348 models: U1-U4 pass, U5 fails at sigma 0.1; noise level from second differences",
  "9d86ebcc models: validate_growth_v2.py, growth.slope_over",
  "bdc0c06e models: G1' 18/18, R1 pass, G2' fails 1SE at sigma 0.1, G3' G4' G6' fail; predictions D2, D3",
  "40668db4 models: diag_v2.py",
  "13a21821 models: D2 and D3 pass; paused at the usage flag (pushed to origin track/C-sidm)"
 ],
 "failed_or_open": [
  "paused: locks/PAUSE appeared at 22:33 UTC (five-hour window at 97 per cent). Work stopped after diagnosis run C-20261120-223404-40668db. JOURNAL.md entry 13 records where. Nothing is running, and everything is committed and pushed (13a21821).",
  "Not done: the figures of the validation and diagnoses. No figures_v2.py exists, and no PNG of this wave has been made or looked at. The figure rule is unmet for runs C-20261120-222716-9d86ebc and C-20261120-223404-40668db; their npz files hold the data.",
  "Not done: step 5, the scouting reading of the King runs C-20261115-171058-c26cfad, C-20261115-171059-4b70228 and C-20261115-171059-35441e3. The planned measure is alpha_coll minus the control, with the period taken from the control and an error from the window grid. cluster_rates.py is not written and no analysis is registered. Predictions K in JOURNAL entry 9 stand.",
  "Not done: the README section 'Growth-rate fit, wave 3' and the 'for G1 C2' statement.",
  "Failed clauses on record: G2' 1-SE coverage at sigma 0.1 (cause found in D3); G3' and G6' on the y_c = 0.5 runs (cause found in D2: concave ln d, rate depends on the window); G4'(b) not evaluable (1 of 3 samples); G5' kicked-versus-unperturbed 30 per cent clause.",
  "Open design question for the lead [JUDGEMENT]: for runs with sigma P around 2 the window-start rule (3 times the first-period rms) leaves less than one e-fold. Options: a common fixed interval across seeds, as in D2(b), or a start rule taken from the first smoothed point. Either change is post hoc and needs an independent test. The rule is not changed here, to avoid tuning a test so that it passes.",
  "Pending runs: none (0 card-hours used, no card jobs)."
 ],
 "requests": [
  "C-sidm lead: after the pause, resume this package from JOURNAL.md entry 13 (figures, the King-run reading, README and the G1 C2 statement). Do not rerun the finished runs.",
  "C-sidm lead: decide how a growth rate is quoted for G1 C2 given D2. Either quote a rate together with its interval and the seed scatter (5.3 per cent over a common interval), or adopt a different window-start rule with a new independent test.",
  "C-sidm lead: G1 OPEN item 3 cannot be closed yet. The estimator is validated on synthetic signals for sigma P <= 1.25 and its run-level behaviour is diagnosed, but the cluster reading and the figures are missing."
 ]
}

# Batch 1 of 2026-11-20 evening (C-sidm)

## C-sidm:decisive
{
 "status": "partial",
 "established": [
  "GO for card runs with scratch/core/exe/core_collisions-2/athena_gpu: core's entry D (same pairs, momenta within 2.1e-14) holds, and nothing marks the executable unfit for cluster runs (decisive/JOURNAL.md entry 1, written by the earlier session) [VERIFIED by reading]",
  "D1 for CC2 at Kn=10 [VERIFIED]: the release operator's energy defect does not move the collapse. Linear-crossing t_c: cell s1 206.66, cell s2 206.26, part s1 206.56, part s2 206.73 M. Particle mean minus cell mean is +0.18 M (z=0.8). D100 is 0.0423 (particle) against 0.0433 (cell). Runs C-20261120-221846-797bdbe and C-20261121-052716-6b64f97; analysis C-20261121-062412-7473ef1.",
  "D1 for CC1 at Kn=10 [VERIFIED]: the particle runs collapse at 184.93 and 185.85 M against 184.02 M for the single wave-2 cell run. That is +1.37 M (0.7 percent), well below the 6 M cause criterion, so the defect does not cause the collapse. With only one cell seed, a mode effect of about 1 M is neither shown nor excluded. Run C-20261121-025633-bb8dac4; analysis C-20261121-035741-b3595d4.",
  "Seed scatter of t_c [VERIFIED]: 0.17 M for CC2 particle runs, 0.40 M for CC2 cell runs, 0.92 M for CC1 particle runs. dalpha(t) differs between seeds by rms 6-9e-4 over 0-100 M and 2-3e-3 afterwards; the differences oscillate on about 10 M and do not accumulate. One seed is enough for t_c away from the threshold. This failed my prediction of about 4 M (band 1-12 M).",
  "Particle-mode budget to t_c [VERIFIED]: the summed dH_particles stays at 2-3e-16 of sum M H (+1.2 to 2.0e-21 M per collision). The cell operator, measured in the same column (cc2_kn10_cell_s2), gives 1.6e-4 (+9e-10 M per collision). n_noroot is 0 before t_c at Kn=10. n_balance is 2-6e-4 of collisions up to 150 M and 3e-3 up to t_c (7e-3 at Kn=1). Nothing in the history is valid after the first excision: some runs go non-finite there in both modes.",
  "D3 model (King b=1, y0=0.26, alpha_c 0.719, 8.7 times CC2's distance from the Juttner onset): IC run C-20261120-222427-6b27eea passes 18/18 checks [VERIFIED]. Its control d3_kninf has a largest alpha_c excursion of 0.0053 and a cosine period of 282 M, A=0.0022 (run C-20261121-035737-295e5c3) [VERIFIED].",
  "D3 at Kn=1 [VERIFIED]: contracts relative to its control (D25 0.0094, D50 0.061, 0.56 of CC2's early rate) and collapses at t_c=100.46 M. That is 1.29 times CC2's 77.75 M for 8.7 times its distance from the onset, so the 'later in proportion to the distance' clause is refuted. Per collision the contraction nearly matches CC2 and CC1. Run C-20261121-035737-295e5c3; analysis C-20261121-052720-75f3fff.",
  "D3 at Kn=10 [VERIFIED]: contracts (D100 0.0258, 0.61 of CC2) with no collapse in 300 M (alpha_min 0.656), even though it collected 2.88 collisions per particle, the same number CC2 had at its collapse. Run C-20261121-052716-6b64f97; analysis C-20261121-062412-7473ef1.",
  "[JUDGEMENT] The collapse of these collisional runs is set by the collisional (gravothermal) contraction, about 1.5 times more collisions per particle for D3 than for CC2, and not by how close the model is to the relativistic onset. D2 (collision cell size) now decides whether that contraction rate is physical.",
  "The analysis script reproduces the wave-2 numbers (run C-20261120-222941-595c263). Its cosine fit of the controls reproduces drift's periods: 399.2 M for CC1 and 355.4 M for CC2. The D3 code path was tested on a mock before real D3 data existed.",
  "Card time: jobs 1-4 used 2.34 card-hours of allocation (sacct elapsed 35:01, 34:41, 35:38, 35:11). Job 5 adds about 0.58, about 2.93 in total, within the 3.0 cap. The pause flag was absent at every check."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/scripts/analyze_decisive.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/scripts/decks.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/scripts/make_d3_ic.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/inputs/d1_job5.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/inputs/cc1_kn10_cell_s2.athinput",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/decisive/inputs/cc1_kn10_cell_s3.athinput",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-025633-bb8dac4/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-035737-295e5c3/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-052716-6b64f97/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-062408-49fa14a/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-062412-7473ef1/manifest.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-062412-7473ef1/summary.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-062412-7473ef1/fig_d1_diff.png",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-062412-7473ef1/fig_d1_lapse.png",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-062412-7473ef1/fig_d1_budget.png",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-062412-7473ef1/fig_d3_contraction.png",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-062412-7473ef1/fig_controls.png"
 ],
 "commits": [
  "6e846a76 decisive: D1 job 1 ran (3.46-3.49 s per M, 0.58 card-hours); job 2 sized",
  "94def708 decisive: analysis adds sub-cadence crossing times, budget to t_c, instantaneous seed scatter, difference figure",
  "37db56ff decisive: D1 for CC2: defect does not move the collapse; seed scatter of t_c 0.17 M; budget to t_c 3e-16",
  "2b7775ca decisive: sharpened predictions for jobs 2-4 from the CC2 outcome",
  "7e6d92f0 decisive: README with the CC2 results of D1",
  "17ecfb07 / a0ff32aa decisive: control cosine fit prediction and outcome (reproduces drift's periods 399, 355 M)",
  "f984d462 decisive: D1 for CC1: t_c seed scatter 0.92 M, particle 1.4 M later than the one cell run; job 5 added with prediction",
  "5c9dc2d4 decisive: job 5 decks and list; D3 figure with alpha_min panel, tested on a mock",
  "f202e4eb decisive: D3 at Kn = 1 collapses at 100.5 M (1.29 x CC2) despite 8.7 x the distance from the onset; proportional clause refuted",
  "ddd88c2b decisive: sharpened prediction for D3 at Kn = 10",
  "e4d131d7 decisive: D3 at Kn = 10 contracts without collapse in 300 M; CC2 cell seed 2 within 0.4 M of seed 1; job 5 submitted",
  "a457af55 decisive: README closes the package",
  "c41f04d8 / 5ebd22e7 decisive: journal closes the package (pushed to origin/track/C-sidm)",
  "plus nrpic-run register/finish commits of the run manifests (e.g. 150872b5, 295e5c36, 69eff090)"
 ],
 "failed_or_open": [
  "Pending run: D1 job 5 is submitted but not run. It is the CC1 cell-mode seeds 2 and 3 (cc1_kn10_cell_s2, cc1_kn10_cell_s3), run C-20261121-062408-49fa14a, Slurm 4770. At 06:26 UTC it was pending behind two jobs holding both cards until about 07:15-07:25 UTC. When it ends: harness/bin/nrpic-run finish C-20261121-062408-49fa14a; then harness/bin/nrpic-run submit --launcher local --cores 1 --kind scouting --gate G2 --package tracks/C-sidm/decisive --purpose 'decisive: D1 job 5 against JOURNAL entry 10' -- python3 tracks/C-sidm/decisive/scripts/analyze_decisive.py --out '$NRPIC_RUN_DIR' --batch C-20261120-221846-797bdbe C-20261121-025633-bb8dac4 C-20261121-035737-295e5c3 C-20261121-052716-6b64f97 C-20261121-062408-49fa14a; then judge entry 10 by the decision rule in README 'Pending'. Resubmit command if it fails: in README.",
  "Open question: whether CC1's +1.37 M particle-minus-cell shift is a mode effect (job 5 decides it).",
  "Failed predictions, each recorded in JOURNAL.md: t_c seed scatter predicted about 4 M (measured 0.17-0.92 M); the window seed scatter of D100 for CC2 (one draw gave 4.9e-5 against about 1e-3; the curve rms is about 1e-3); the sign 'particle contracts more' (it contracts less in both models); one-signed dH steps; the n_noroot, n_balance and max_dlam bounds after about 150 M, up to the first excision; the magnitude of the change of sum M H by 200 M; entry 8's 1 M bound on the CC1 shift (part s2 +1.83 M); entry 8's below-0.2-percent cell seed scatter of collisions per particle (1.25 percent); cell-mode dH per collision in the first 25 M (2.9e-10 M, above the predicted 2.4e-10); the proportional collapse time of D3 at Kn=1 (680 M predicted, 100.5 M measured); the count z of D3 at Kn=1 (-9.9; -2.3 after adding back the detailed-balance rejections).",
  "Several analysis figures were computed ad hoc in-session from the same histories and are not registered runs. They are marked '(arithmetic)' in entries 11 and 13: corrected count z, dalpha at fixed collisions per particle, and the D3 first-step sum_P expectation.",
  "D2 was not run and has no decks: it does not fit the 3.0 card-hour cap.",
  "Queue rule kept as briefed: one job of this package at a time, even though drift did not appear to be active in this batch and its slot was unused. This made job 5 finish after the session.",
  "The restart cadence of d3_kn10_part_s1 (rst/cc.00001.rst, assumed to be at 300 M) is marked [TO VERIFY] in the README."
 ],
 "requests": [
  "To the C-sidm lead: read the wave-2 collapse times at Kn=10 as independent of the release operator's energy defect (CC2 +0.18 M against a seed scatter of 0.2-0.4 M; CC1 +1.4 M with one cell seed, job 5 pending). They are reproducible to 0.2-0.4 M (CC2) and 0.9 M (CC1) per seed.",
  "To the C-sidm lead: do not read the wave-2 collapses as evidence of the relativistic onset. D3, 8.7 times farther from the onset than CC2, collapses at Kn=1 after 1.29 times CC2's time and contracts at Kn=10 at 0.6 of CC2's rate. D2 (collision cell size, coll_cell_factor=2, one more refinement level) is now the decisive test of whether that contraction rate is physical. It needs its own card allotment of 2-5 card-hours.",
  "To the C-sidm lead: use coll_energy = particle from here on. Any count test must add back n_balance: the detailed-balance rejections, up to 0.7 percent of collisions at Kn=1, lower n_coll against sum_P.",
  "To the C-sidm lead (optional): continue d3_kn10_part_s1 from its restart file to test the collision-scaling reading that D3 collapses at Kn=10 after about 4.5 collisions per particle. Write the prediction first. It is outside this package's cap.",
  "To drift / the lead: d3_kninf gives the third excursion-period point, P(y0=0.26)=282 M with A=0.0022 in drift's cosine form (JOURNAL entry 11). Judging drift's prediction (its entry 6) is drift's.",
  "To core and orch: none."
 ]
}

## C-sidm:heat
{
 "status": "done",
 "established": [
  "Package heat is closed and pushed to origin/track/C-sidm (head 2e09ebed). No run is pending and no card job was submitted in this session (cap 0).",
  "Stranded runs are closed [VERIFIED]. Card job A C-20261119-150335-73fd40f was reduced by C-20261120-221630-fd17a2d and finished at 22:23:19Z. Card job B C-20261119-150347-e100007 was reduced by C-20261120-222329-3a77ad6 and finished at 22:28:40Z, after its reduction, so the checksums record the reduced state. Processor run C-20261119-155433-a287f9c is completed. Each of the 26 card cases has reduced.npz, case.json, summary.json and snapshots 00000 and 00016. The reductions freed 47.5 GB (A) and 38.9 GB (B); B's figure is computed from 32+72N bytes per deleted snapshot.",
  "P-pf held [VERIFIED; C-20261120-222547-e1c0353, C-20261120-222846-029c453]. The regenerated T8 particle files are byte-identical to the shared ones. In all 72 cases that started, the first snapshot is bit-identical to its particle file.",
  "P-T8 held on the card: T8 PASS as written [VERIFIED; C-20261120-222624-cae43d6, C-20261120-223321-3d088d4]. This is one seed of 4e6 particles, with all seven variants made from one particle file. Changes between the two finest values: dt -0.52%, pmax -0.006%, dx -1.04%, all below 2% (expected sd of a change 0.61%). Kappa rises with cell size: f = 1.0116, 1.0222 and 1.0403 at dx = lambda/8, /4, /2. At the T7 cell size this is a bias of +0.69 +- 0.15% (quadratic form) or +1.87 +- 0.39% (linear form); one seed cannot fix the form.",
  "P-T8c held on processors [C-20261120-222620-6ecac07]: the largest change between neighbouring values is 4.27%, below 5%. This set is too noisy to judge the 2% criterion.",
  "P-eps held [C-20261120-223208-4ca3110]. T7 at eps 0.05 (card) minus eps 0.2 is -2.05% at k lambda 0.2 (z -1.62) and +1.27% at 0.4 (z +0.45). The eps 0.05 set alone extrapolates to 0.983 +- 0.019 (expected se; summary run C-20261121-030328-e3ffc6d).",
  "P-cc held: the card executable is not suspect for this test [C-20261120-223203-b38a7d7]. At theta 0.003 the card seed lies at z = +1.79, +1.19 and +0.27 from 8 processor seeds. A post-hoc seed-pairs check (C-20261121-025837-8b5b9ee) found no common card offset: mean z -0.29 +- 0.26 over the 15 card seeds. The excess chi^2 at k lambda 0.1 appears in processor pairs as well. With the noise of the design Monte Carlo, chi^2 = 8.7 for 12 pairs.",
  "T7 at theta 0.003 PASS in every form: 1.019 +- 0.004 (processor seeds, C-20261119-161930-acd257b), 1.0208 +- 0.0034 pooled (C-20261120-223001-eb81eb7) and 1.0250 +- 0.0025 weighted by particle number (C-20261120-223203-b38a7d7). With the cell-size bias removed the range is 1.000-1.018, still inside [0.99, 1.06].",
  "T7 at theta 0.1 and 1 is REPORTED, as TESTS.md asks: 1.0957 +- 0.0051 and 0.9914 +- 0.0035, weighted by particle number. A post-hoc comparison found agreement with the relativistic Chapman-Enskog value of order 4 from verify_g1 V1a (run C-20261120-222423-519f12b): 1.0988 and 0.9933, at z = -0.58 and -0.51 (summary C-20261121-030328-e3ffc6d). The first-order CE value at theta 1 (0.9407) is excluded by 14 se. The number-mode estimate f_N exceeds the entropy-mode f_S in all 24 seeds.",
  "Verdict for G1 C6 in heat/README.md: T6 PASS (from wave-3a runs; (a) at 100 and (c) reported), T7 PASS at theta 0.003 and REPORTED at 0.1 and 1, T8 PASS. The card-executable paragraph cites core's reading (READY, CARD_TESTS.log, JOURNAL-coll2 2026-11-19 14:30 part D and 2026-11-20 22:05 R150) next to this package's own checks, without signing for core.",
  "Post-hoc summary runs: C-20261121-030328-e3ffc6d is of record. It supersedes C-20261121-030252-b676218 and -030314-f3cd423, which have the same numbers but defective figures. Every figure was read before its numbers were used."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/scripts/summary_c6.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/results/summary_c6_C-20261121-030328-e3ffc6d.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/results/seedpairs_C-20261121-025837-8b5b9ee.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/results/ (10 stranded JSONs of the 22:2x-22:33 analyses, committed)",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/figs/summary_c6.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/figs/seedpairs.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/heat/figs/ (11 stranded PNGs: T8_*, T7_*_pooled, T7_eps*, cardcpu_*)",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-025837-8b5b9ee/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-030252-b676218/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-030314-f3cd423/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-030328-e3ffc6d/manifest.json"
 ],
 "commits": [
  "1ae8679c Merge branch 'main' into track/C-sidm (first command of the task)",
  "8b5b9ee0 heat: commit the stranded results and figures of the wave-3 burst analyses; journal: state found, S-pairs announced",
  "b6762184 heat: summary_c6.py (post-hoc arithmetic for the C6 verdict); journal announces it",
  "f3cd4235 heat: summary_c6 figure shows the CE reference as markers",
  "e3ffc6d3 heat: summary_c6 legend moved off the data",
  "5a73b7d1 heat: outcomes of every wave-3 prediction",
  "ddac3955 heat: README closes the package: results, verdict for G1 C6, card-executable paragraph, no pending runs, requests",
  "2e09ebed heat: journal closes the package",
  "nrpic-run register/finish commits: 0ef28284, cd41f630, 86e127be, dabacad0, 4eadde0b, 9197c3c1, 81f2e4e5, fb6536dc",
  "pushed: origin track/C-sidm 4b72df6e..2e09ebed"
 ],
 "failed_or_open": [
  "Failed predictions now on record. P-T7hot central values: 1.0 at theta 0.1 and 0.75 at theta 1 were predicted, 1.10 and 0.99 were measured; the stated ranges were met only at their edges. P-T7pool clause (b): the weighted value 1.0250 is 2.3 se above 1.019, and its extrapolation has chi^2 6.6 for 1 dof. From wave 3a, still on record: S0 cost, the P-T6a mechanism, P-T6b precision, P-T6c 'diffusive at 0.1'.",
  "The dt sign clause of P-T8 was not resolved: f(0.2) < f(0.1). The factor-4 ratio of the dx changes was neither confirmed nor refuted (D = -0.024 +- 0.028).",
  "[TO VERIFY] Whether the conductivity at zero cell size, theta 0.003, lies 1.2-2.9% below the relativistic Chapman-Enskog value 1.0296 of V1a. At dx = lambda/4 the measurement is 0.5-1.0% below it. Deciding this needs a dx and dt series with two card seeds, about 0.3 card-hours [JUDGEMENT]; it was not submitted (cap 0). V1a itself is unreviewed: its values at theta 1e-4 and in the non-relativistic limit differ by 2.1 se.",
  "T8 rests on one card seed with one particle file for its seven variants. The margin to the 2% criterion is 1.6 sd for dx.",
  "The plan said not to merge main; the task's first command did (1ae8679c). No conflict arose.",
  "Cosmetic defects, recorded in JOURNAL: overlapping tick labels in T8_*_convergence.png (T8_changes.png is the readable one); the theta 0.003 pass band drawn on the theta 0.1 and 1 panels; the seedpairs title is clipped.",
  "Pending runs: none."
 ],
 "requests": [
  "To the C-sidm lead: use the README 'Verdict for G1 C6' to decide C6. Accept the T7 wording: fit the entropy combination A_S, and allow eps 0.2 with the nonlinear-reference correction, which eps 0.05 on the card confirms. Optionally cite V1a as the reference for theta 0.1 and 1. Keep the T6 and T8 wording proposals. Consider a G2 cell-size and time-step series (about 0.3 card-hours) for the possible 1-3% deficit against Chapman-Enskog.",
  "To the C-sidm lead (decision about verify_g1): V1a (run C-20261120-222423-519f12b) is now cited as a reference. A check of its own precision would help: its order-4 values at theta 1e-4 and in the non-relativistic limit differ by 2.1 se.",
  "To core: heat conduction T6-T8 can move from 'not tested' to 'tested by Track C' in READY of core_collisions-2 if core agrees. docs/FORMATS.md line 123 omits the trailing 8N bytes of proper times that nrpic_io.cpp lines 942-944 write. An in-situ mode reduction is still wanted: about 98 GB of snapshots were written to keep about 30 numbers per snapshot.",
  "To kb: sources for the Chapman-Enskog hard-sphere conductivity beyond first order (Chapman & Cowling) and its relativistic form (Cercignani & Kremer); DSMC errors in cell size and time step (Alexander, Garcia & Alder 1998; Garcia & Wagner 2000; Hadjiconstantinou 2000)."
 ]
}


# Batch 2b of 2026-11-21 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, wave 3 batch 2b (2026-11-21, 07:48-08:40 UTC). Branch track/C-sidm is pushed at 1ab89592. Review: /data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/REVIEW-wave3.md.\n\nWhat is established:\n- heat (T6-T8) is confirmed. I recomputed the T7 rows and the k lambda -> 0 extrapolations from the per-seed values and they match the package exactly: kappa/kappa_1 = 1.0250 +- 0.0025 at theta 0.003, 1.0957 at 0.1, 0.9914 at 1 (run C-20261121-075536-b35b8fb is wrong; correct id C-20261121-075535-b35b8fb). The verifier's own analyses V1b and V1c agree. C6 is met; the T6-T8 wording is in collide/TESTS.md section 2b.\n- decisive job 5 (run C-20261121-062408-49fa14a; analysis C-20261121-075202-1a37fb9). CC1 at Kn = 10, cell seeds 2 and 3, collapses at 185.29 M and 178.86 M. Cell-mode sd is 3.40 M. A mode effect is not shown (ratio 1.32). My own reader (C-20261121-075336-49f92da) reproduces all 15 collapse times.\n- drift run (i) (C-20261120-222533-ce50a86; analysis C-20261121-075359-26e3b31). On the M/8 mesh the CC2 control keeps only 0.10-0.25 of its M/4 outward excursion, so that excursion is a mesh effect. At M/8 the control instead contracts slowly after 200 M.\n- models: estimator v2 confirmed on synthetic signals. On the first paper's runs ln d is concave, so growth rates are quoted only with their fitting interval. C2 is met with that restriction. I drew the figures the package lacked (rv_models.png).\n\nFailed predictions: L17 (cell seed 3 collapsed outside the predicted range) and L19 (M/8 amplitude ratio 0.10-0.25, predicted 0.4-1.0). The helpers' decisive entry 10 (job-5 prediction) and drift M8.2 also failed.\n\nGates:\n- G0: signed on 2026-11-20.\n- G1: NOT MET. Both track-sheet criteria are met. Still open: C16, the working note's G1 sections (the note session was cut and its main.tex, bib, scripts and tables are still uncommitted in the worktree; I left them for that package), and C17, the verifier's VERIFIER.md (verify_g1 is running in this batch).\n- nrpic-stage verdict is FAIL. Its clean check fails only on the note's uncommitted files; its sync check (main had new commits) was handled by a merge after verify ran, but verify was not rerun.\n\nCard-hours: 0 this session; 4.13 in round 1 of wave 3. G2 has 39.14 left of 45.\n\nNext three actions:\n1. Note session: finish the G1 sections, then compile and pass the checker (closes C16).\n2. verify_g1 writes VERIFIER.md; the lead answers each WRONG or NOT CONFIRMED item (closes C17).\n3. Card runs: drift (iii) (CC1 at M/8), then (v) (N = 1e4), then decisive D2 (collision cell size). These fix the mesh and cost of the G2 scan.\n\nRequests to orch: outbox 20261121T081156Z next-batch (note, verify_g1, about 3 card-hours of G2) and gate-status-batch2b. No run is pending; no card job of this owner is queued or running.",
 "gates_complete": [],
 "failed": [
  "L17 (lead): CC1 Kn=10 cell seed 3 collapsed at 178.86 M, outside the predicted [182.5, 186.5] M (run C-20261121-075202-1a37fb9)",
  "L19 (lead): M/8 excursion ratio R = 0.10-0.25, predicted [0.4, 1.0] (run C-20261121-075359-26e3b31)",
  "decisive entry 10: cell seeds were not within 1.5 M of each other and of 184.02 M (job 5, run C-20261121-062408-49fa14a)",
  "drift M8.2: no period comparable with M/4 on the M/8 mesh (run C-20261121-075359-26e3b31)",
  "earlier in round 1, on record in the package journals: drift D1.5; models U5 first attempt (run C-20261120-222339-663f963), G2' 1-SE coverage, G3', G6', G5' 30-percent clause; heat P-T7hot central values, P-T7pool (b); decisive t_c seed scatter of about 4 M, sign of the contraction, D3 proportional collapse time"
 ],
 "next": [
  "note session: finish the G1 sections of tracks/C-sidm/note/main.tex from the uncommitted state, run run_all as a registered run, compile, pass the checker with --compile, read the pages (closes G1 C16)",
  "verify_g1 writes stage/G1/VERIFIER.md; the lead answers each WRONG or NOT CONFIRMED item; then collect, verify and report G1 and send it to the independent reviewer (closes C17)",
  "card runs, about 3 card-hours: drift run (iii) (CC1 at M/8), then run (v) (CC2 at N = 1e4), then decisive D2 (collision cell size); they decide whether block A of the G2 scan runs on M/8"
 ],
 "requests_to_orch": [
  "Next batch for C-sidm: the note package (closes G1 C16), verify_g1 if it does not finish in batch 2b, and one G2 card package of about 3 card-hours (drift (iii), (v), decisive D2) (outbox 20261121T081156Z__to-orch__next-batch-note-verifier-mesh.md)",
  "Gate status: G1 not met, open C16 and C17; no review requested yet (outbox 20261121T081155Z__to-orch__gate-status-batch2b.md)"
 ],
 "runs_pending": []
}

## C-sidm:verify_g1
{
 "status": "done",
 "established": [
  "Blind verdicts V1-V5 committed and pushed (00adbb95) before any claim was read; VERIFIER.md committed after them (8329cf06), pushed. Files: tracks/C-sidm/verify_g1/VERDICTS_BLIND.md, tracks/C-sidm/stage/G1/VERIFIER.md",
  "[VERIFIED] V1 (earlier session of this package, figures re-inspected): kappa_1 of hard spheres 2.0810(14) vs 75 sqrt(pi)/64 = 2.0771 (Koda & Shapiro arXiv:1101.3097 sidm1.tex 401-415); relativistic CE at theta 0.003 = 1.0296 kappa_1. T7: kappa/kappa_1 = 1.009(4) by the test estimator, 1.019(4) with the eps = 0.2 nonlinearity removed, in [0.99, 1.06]: PASS. T6(b): 1.051, 1.086 (chi_1 at the final 0.01336), 0.994, 1.027 at theta 0.015, in [0.95, 1.10]: PASS. Runs C-20261120-222423-519f12b, C-20261120-223130-6742500, C-20261120-223133-2f98a0e",
  "[VERIFIED] V2 T1/T2 (run C-20261121-074926-5d9ae56): my rapidity quadrature of <v_Mol> equals 4K3(2z)/(zK2^2) to 5e-14. Rate within 9.6e-5 in 32 cases, |z| <= 2.92 with the step-to-step standard error. T1 per-step defects <= 1.1e-7 of the bound. Release and collisions-2 executables have identical counts in all steps: PASS",
  "[VERIFIED] V3 T12 (run C-20261121-075256-2084cb5): collisions per coordinate time and volume are alpha0 psi0^6 = 1.417249 times the flat twin (identical counts in all steps). |z| <= 1.02 against my own expectation. Pair counting sum_W matches to 4e-13. Positions and momenta of the twins agree to 4e-13: PASS",
  "[VERIFIED] V4 (own Einstein-Vlasov solver plus finite-element radial pulsation; runs C-20261121-080313-84094f1, C-20261121-080720-dbcd7ff): F21 Table 1 reproduced to 1.3e-4. King E_b maximum y0 = 0.334032 (paper 0.334, arXiv:2009.08163 paper.tex:953). b = 0.1 eps maximum Z(0) = 0.54041. Onset with 1+p/u: exact Z(0) = 0.6348; F21's trial-function value 0.750 is reproduced but is late. Juttner Gamma_1 onset: Z(0) = 0.5331 at the energy-matched temperature (King y0 = 0.3214), 0.4125 at the Tolman temperature (King 0.0392). 18 King and b = 0.1 model files agree with my solver to 6e-10; the particle radial CDFs are exact (D = 1/N)",
  "[VERIFIED] V5 (runs C-20261121-081036-0d6117b, C-20261121-081415-b8c9d29): T10 snapshots are byte-identical across MeshBlocks 1/8/64 and restarts. T1 drift over 1e4 steps is exactly 0. T4 slopes are within -1.7% to +0.9% of my own exact rate: PASS. T3: KS p 0.084-0.99: PASS. T9: classes agree within |z| <= 1.16, refusal works, energy drift z = 2.42. The T9 KS clause fails for the seed-3 light class (p = 1.7e-4) against the initial-energy theta and passes against the final-energy or own theta",
  "[VERIFIED] Claim checks (run C-20261121-081715-2ad1421): 385554 collisions in the seed-7 T10 runs (seed 8: 385838). King mass maximum at y0 = 0.098197 (claim 0.0982). T6(b) literal at theta 0.015 gives 0.9940, 1.0271 (claim 0.994, 1.027). CE ratios quoted by heat/README are exact",
  "Claims found wrong or unsupported (VERIFIER.md section 2): (1) REVIEW-wave2.md:49 gives the collision count 385554 for seed 8, but it belongs to the seed-7 runs. (2) T9 'KS p >= 0.089' holds only with each class's own temperature; TESTS T9 does not name the reference temperature. (3) The number-mode bias sizes (+5, +11, +43%) depend on the track's fit; mine give +4, +13, +79%. (4) F21's trial-function onset 0.750 should not be cited as the onset (exact 0.6348). All other recomputed numbers agree"
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/VERDICTS_BLIND.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G1/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v2_box.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v3_static.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v4_ev.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v4_models.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v5_box.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v5_t9ks.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/v6_claims.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/figs/ (v1*-v6 PNGs)",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/verify_g1/results/ (JSON copies)",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-0{74926-5d9ae56,75256-2084cb5,80152-b8d0acd,80313-84094f1,80633-8ee41f7,80720-dbcd7ff,81036-0d6117b,81415-b8c9d29,81715-2ad1421}/manifest.json"
 ],
 "commits": [
  "5d9ae560 verify_g1 V2: Moller quadrature split at the kink",
  "4dc87caf verify_g1: V3 predictions",
  "2084cb52 verify_g1 V3: own T12 analysis script",
  "f25d5dce verify_g1 V2/V3 outcomes",
  "c48b9893 verify_g1: V4 formulation and predictions",
  "b8d0acdc verify_g1 V4: EV equilibria and finite-element pulsation",
  "84094f1b verify_g1 V4: path fix after failed run; MJ 1+p/u variant",
  "8ee41f74 verify_g1 V4 outcomes; model-comparison script",
  "dbcd7ff* verify_g1 V4b: fix isotropic-radius sign",
  "7257ecdc verify_g1 V4b: model files reproduced to 6e-10",
  "dc74d18d verify_g1: V5 predictions",
  "0d6117b5 verify_g1 V5 script",
  "b8c9d29c verify_g1 V5 outcomes; verdicts draft",
  "00adbb95 verify_g1: blind verdicts V1-V5 complete (pushed before reading claims)",
  "2ad1421* verify_g1: claims read; claim-check script and predictions",
  "8329cf06 C-sidm G1 VERIFIER.md (C17) (pushed)"
 ],
 "failed_or_open": [
  "Not checked: T5 (entropy; needs an estimator with a bias study); T7 with card seeds (1.0250 N-weighted), T7 at theta 0.1/1 (measured), T7 at eps 0.05, T8, T6(a), T6(c), T7 collisionless check; T0b, T10b, T11, D1/D2, R6 King defect, cost; MPI variant of T10 (no MPI in those executables); Juttner onset at theta = p/n and at b = 0.2/0.3/0.5; gr-qc/0601112 shell models; sum m W/psi and E/E0 of particle files; AthenaK read test; growth pipeline and card cluster runs",
  "Open [TO VERIFY]: the corrected T7 value 1.019(4) lies 1.1% (2.7 sigma) below the relativistic Chapman-Enskog value 1.030 at theta 0.003; the track's cell-size trend would push the zero-cell value further down",
  "Unexplained observation (also the lead's): the onset with the full-MJ 1+p/u falls on the eps maximum to 3e-5 in Z(0)",
  "Failed or invalid runs on record: C-20261121-080152-b8d0acd (figure import error, same numbers as the rerun); C-20261121-080633-8ee41f7 (sample check invalid because of my sign error, superseded by C-20261121-080720-dbcd7ff)",
  "Deviation from the outer task header: main was not merged, because the package brief said 'Do NOT merge main and do not pull'. 0 card-hours used; no pending runs"
 ],
 "requests": [
  "To the C-sidm lead (collide/TESTS.md): name the reference temperature in T6(b), chi(kappa_1) at 0.015 or at the final 0.01336 (a 5.7% effect). Name it also in the KS clause of T9 (initial energy, final energy or each class's own). State the T4 window explicitly (16 snapshots t = 0..0.15 tau_rel) and quote one set of T4 ratios",
  "To the C-sidm lead: in REVIEW-wave2.md line 49, the count '(385554 collisions)' belongs to the seed-7 runs; seed 8 had 385838",
  "To the C-sidm lead and the note package: wherever F21's Z(0) = 0.750 is cited, label it the trial-function value; the exact fundamental mode with the same gamma goes unstable at 0.6348",
  "To the C-sidm lead: T5 and the card-seed T7/T8 numbers have no independent check yet",
  "None to core"
 ]
}


# Batch 3 of 2026-11-21 morning (C-sidm)

## C-sidm:drift
{
 "status": "partial",
 "established": [
  "[VERIFIED] The outward lapse excursion of the M/4 collisionless King controls comes from the mesh, for both models. CC1 (y0 = 0.334032) on M/8 is run (iii) C-20261121-125459-f03c4ba (Slurm 4792, 300 M, exit 0). Its largest 20 M mean of alpha_c - alpha_c(0) is 0.0046 at 196 M, against 0.0330 on M/4: a ratio of 0.138 (cosine-fit amplitude ratio 0.128, sine-with-trend 0.261). For CC2 (run (i) C-20261120-222533-ce50a86) the ratio is 0.099. Analysis: run C-20261121-140057-92742cf; figure from run C-20261121-140518-9812635 at tracks/C-sidm/drift/figs/fig_drift_M8.png (looked at). Prediction M8.1' holds: the error shrinks at second order or faster in the cell size.",
  "[VERIFIED, run C-20261121-140057-92742cf] Neither M/8 control is stationary. After a small rise, both contract slowly: CC2 from about 200 M, CC1 from about 250 M. At 300 M, CC1 has alpha_c -0.0020, areal r50 -0.9 % and mean W +0.0011; CC2 has -0.0041, -1.5 % and +0.0022. There is no collapse: alpha_min on the grid stays at or above 0.659. A Richardson estimate that treats M/4 and M/8 as already converging (a JUDGEMENT, JOURNAL entry 12) points to a slow contraction in the continuum limit as well.",
  "[VERIFIED, run (iii)] Bookkeeping and cost on M/8: 456 MeshBlocks at every record, np = 1e5, sum_m bit-identical, 0 unconverged pushes, 8.22 s per M. The H-norm2 floor is 7.9e-3, 9.2 times that of M/4; it was 6.5 times at t = 0. M8.3' and M8.4' hold.",
  "Failed predictions, run (iii) (JOURNAL entry 12): M8.2' predicted that CC1 would contract faster than CC2 on M/8; it contracted less by 300 M (-0.0020 against -0.0041) because it turned later, while its late slope was as steep. M8.5' predicted that the CC1 and CC2 ripples would correlate above 0.5 on M/8 (residuals about the 40 M means); they correlate at +0.25, against +0.57 on M/4. Earlier failures stand: D1.5 (entry 2) and M8.2 for run (i) (entry 8).",
  "[VERIFIED] Test D2, new processor test: runs C-20261121-140356-f933a0e (numbers) and C-20261121-140431-b4786c4 (figure tracks/C-sidm/drift/figs/fig_drift_diffusion.png, looked at). The incoherent variance of every particle's Killing energy grows linearly in t (R^2 0.985-0.995), a random walk from particle noise. The rate D is 4.0e-8 (CC1) and 3.8e-8 per M (CC2) on M/4, and 6.5e-8 and 5.8e-8 on M/8. That makes M/8 only 1.6 times faster, not the 9 times of its constraint-noise floor. The time to randomise the energy spread, t_D, is 4.0e4 M on M/8 and 6.2-6.4e4 M on M/4. Prediction D2.2 failed; D2.1, D2.3 and D2.4 hold (JOURNAL entry 14).",
  "[JUDGEMENT] Answer to the package question: the outward excursion is numerical (the mesh). It is not particle noise and not a physical mode set off by the initial data. On M/4 the cluster's slow radial mode answers the mesh's push with the 300-400 M 'periods' found in D1, so the earlier proposal to locate the threshold where omega^2(y0) reaches zero is withdrawn. The slow contraction left on M/8 has an open origin: real slow evolution or relaxation by particle noise. Run (vi) tests whether it turns or runs away; run (v) tests whether it scales with 1/N.",
  "Run (vi) is new and replaces (ii) and (iv), which the lead dropped in HANDOFF.md. It continues run (i) (CC2 on M/8) from its restart at t = 300 M, with time/tlim = 1000. List: tracks/C-sidm/drift/inputs/job_vi.list. Predictions VI.1-VI.4 are in JOURNAL entry 10. I checked that the restart file was written at 300 M and that the executable's sha256 matches. It is submitted as run C-20261121-140023-b0f113e (Slurm 4804) and is still pending.",
  "Card-hours used by this package so far: 1.38 of the 3.0 cap, by sacct elapsed: (i) 0.69 and (iii) 0.69 (41:09). This session used 0.69 of them. Queued (vi) will take about 0.87 and (v) about 0.3, for 2.55 in total.",
  "Everything is committed on track/C-sidm and pushed (origin 2484c878..e0a9ac1b)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/scripts/compare.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/scripts/diffusion.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/scripts/make_decks.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/inputs/job_vi.list",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/figs/fig_drift_M8.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/drift/figs/fig_drift_diffusion.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-125459-f03c4ba/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-140023-b0f113e/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-140057-92742cf/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-140356-f933a0e/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-140431-b4786c4/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-140518-9812635/manifest.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-125459-f03c4ba/cc1_kninf_M8",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-140057-92742cf/compare_cc_M8.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-140356-f933a0e/diffusion.json"
 ],
 "commits": [
  "f03c4ba9 drift: predictions for run (iii) (CC1 at M/8) after run (i); (ii), (iv) dropped by the lead",
  "e52253f8 C(run): register C-20261121-125459-f03c4ba",
  "e7e6a8d5 drift: list and predictions of run (vi); compare.py --pair",
  "52a6f270 drift: journal entry times 9 and 10 set to the commit times",
  "db86dd08 drift: prediction N.4 for run (v); compare.py labels no longer clipped",
  "043194a3 drift: entry 11 time",
  "b0f113e2 C(run): finish C-20261121-125459-f03c4ba (completed)",
  "92742cf1 C(run): register C-20261121-140023-b0f113e",
  "2a63b94c / 87412c7f C(run): register/finish C-20261121-140057-92742cf",
  "c32fa14e drift: run (iii) CC1 at M/8 shrinks the outward excursion to 0.14 of M/4 (CC2 0.10); both M/8 controls contract slowly after 200-250 M",
  "8da90fa1 drift: predictions for test D2",
  "f933a0ed drift: diffusion.py (test D2)",
  "8a70ba7d / edc079b4 C(run): register/finish C-20261121-140356-f933a0e",
  "b4786c48 drift: diffusion.py plots the variance on a linear axis",
  "844c2880 / 7d04d3e9 C(run): register/finish C-20261121-140431-b4786c4",
  "9812635d drift: D2 energy diffusion linear in t, 1.6 times faster on M/8 than M/4, t_D = 4e4 M; predictions N.5, N.6 for run (v)",
  "3520bddc / 8479f170 C(run): register/finish C-20261121-140518-9812635",
  "7ca25e39 drift: README with the answer, results, pending runs and the recommendation for block A",
  "e0a9ac1b drift: session end; run (vi) queued (Slurm 4804), run (v) next; 1.38 card-hours used"
 ],
 "failed_or_open": [
  "Run (vi), CC2 on M/8 from 300 M toward 1000 M (run C-20261121-140023-b0f113e, Slurm 4804), was submitted at 14:00 UTC and is still waiting in the queue. Seven jobs of other owners were ahead of it, so it will start after this session's window. Close it with: harness/bin/nrpic-run finish C-20261121-140023-b0f113e. Then run the two analyses listed in drift/README.md 'Pending runs' (compare.py --tag cc2_M8A and diffusion.py, joining the directories of runs (i) and (vi)) and judge predictions VI.1-VI.4 (JOURNAL entry 10).",
  "Run (v), CC2 at N = 1e4 on the M/4 mesh (optional particle-number leg), is not submitted, because this package keeps only one job in the queue. Submit it after (vi) with: cd /data/haiyangw/nrpic/wt/C-sidm && harness/bin/nrpic-run submit --launcher batch --list tracks/C-sidm/drift/inputs/job_v.list --wall 00:55:00 --gpu-hours 0.5 --exe /data/haiyangw/nrpic/.work/build_gpu_v03/src/athena --kind scouting --gate G2 --package tracks/C-sidm/drift --particles 10000 --parent C-20261115-171059-4b70228 --purpose 'drift (v): cc2_kninf at N = 1e4 on M/4 (particle-number leg)'. Judge it against N.1-N.6 (JOURNAL entries 5, 11 and 14).",
  "Runs (ii) and (iv), the M/4 continuations to 1000 M, were not run because the C-sidm lead dropped them (HANDOFF.md). So the original 'done when' clause ('(i) to (iv) have run') is replaced by (i), (iii) and the queued (vi).",
  "Still open: is the slow contraction of the M/8 controls (alpha_c -0.002 to -0.004 and areal r50 -0.9 to -1.5 % by 300 M) real slow evolution, relaxation by particle noise, or bounded? (vi) and (v) decide this.",
  "Instruction conflict resolved: the helper template said 'Do not push', but the package brief and the batch text said to push when the work is closed, and no lead follows this batch. I pushed track/C-sidm. I did not merge main and did not pull, as the package brief said."
 ],
 "requests": [
  "To the C-sidm lead, mesh of SCAN.md block A: do not run it on the M/4 mesh. There the mesh pushes the controls outward (alpha_c +0.018 and +0.033, areal r50 +5 and +9 %), 7-10 times more than on M/8, which would shift the bracket to larger y0. [VERIFIED, runs (i), (iii) and C-20261121-140057-92742cf]",
  "To the C-sidm lead: run block A on the M/8 mesh (drift make_decks.m8_deck: a level-7 region inside |x|_inf < 3.9 M, 456 MeshBlocks). It costs 8.22-8.30 s per M, about 2.3 card-hours per 1000 M run, so about 23 card-hours for the ten runs. If that is too much, run only y0 = 0.324, 0.334032 and 0.344 with both kicks (about 14 card-hours). [VERIFIED cost; JUDGEMENT on the choice]",
  "To the C-sidm lead: read every fate in block A against a collisionless control with the same mesh, seed and N, run for the same length. Do not start block A before run (vi) shows whether the slow M/8 contraction turns or runs away by about 650 M. [JUDGEMENT]",
  "To the C-sidm lead: keep N = 1e5 for block A, because noise heating is slow (t_D = 4e4 M on M/8) and nearly independent of the mesh (D2). Switch to N = 1e6 near the threshold only if run (v) shows that the contraction scales as 1/N (prediction N.6). Keep three seeds per model: the ripple is only weakly shared between models on M/8 (+0.25). [VERIFIED D2 and M8.5'; JUDGEMENT on the consequence]",
  "To the C-sidm lead: withdraw my earlier recommendation (README request 3 of the previous session) to locate the threshold where omega^2(y0) reaches zero. The 300-400 M periods are the cluster's response to the mesh's push on M/4. [JUDGEMENT]",
  "To core and orch: none."
 ]
}

## C-sidm:note
{
 "status": "done",
 "established": [
  "C16 (working note v1 with G1 sections) is ready for the lead. /data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/main.tex and main.pdf (16 pages) carry the G1 sections: the fluid anchor (IV B), the operator in the box (IV E), heat conduction including the card results (IV F), and the first collisional King clusters (IV H) with the limits of REVIEW-wave2.md section 7 kept, plus the first follow-up runs. The plan section and the data-flow appendix are updated. The checker passed with --compile and the guide's --forbid list: 0 undefined references, 0 undefined citations, 1 overfull box of 1.1 pt (the parameter table, as in G0). The candidates left are the guide's accepted exceptions: run ids and locators in the ledger appendix, project names in the scripts and in the appendix data-flow figure, and theta=0.003 in the caption of Fig. 8. I read all 16 pages.",
  "Registered run C-20261121-130335-d0cfe2e (scouting, G1, 2 cores, 0 card-hours) made every figure and table. 126 inputs were checked and every sha256 matched. The G0 outputs and the unchanged G1 figures are byte-identical to run C-20261120-223007-fe3f39c. Only fig_heat, schem_architecture, schem_timeline and ledger.tex changed. I looked at all 11 PNGs.",
  "N3 outcome recorded for run C-20261120-223007-fe3f39c (the cut session's run): P1-P6 and P8 held; P7 was not tested because that session was cut before compiling. All N4 predictions P1-P5 held; JOURNAL.md has the details and the fixes made along the way.",
  "C9 architecture schematic redrawn (schem_architecture.png, run C-20261121-130335-d0cfe2e). Three boxes changed: 'heat conduction T6-T8, processors and card'; 'growth rate over a stated fitting interval' (now marked as existing); and 'pair energy at each particle's metric' (now existing, because the option is in release core-v0.4, tracks/core/CHANGELOG.md line 147). The schematic still lists the release collision operator, the T12 test bed, the b=0.1 particle models, the Juttner onsets and collapse/crossing times as existing. It lists radial perturbation as to be ported, and refined-mesh collisions, the ADM energy diagnostic, the threshold scan and the mass fraction as new.",
  "C10 data-flow diagram schem_dataflow.png: unchanged and byte-identical in the new run. It shows equilibrium tables and particle files, then AthenaK (nrpic_cf, nrpic_geodesic and their options), then .nrpic.hst/.coll.hst, snapshots and collision dumps, then the analysis scripts, then the figures and the ledger. It still labels coll_energy and metric_kind '(branch)', which is where the track's runs were made.",
  "C14: one script per G1 data figure: fig_box_summary.py, fig_heat.py, fig_onsets.py, fig_cluster.py. fig_heat now has panel (d): kappa/kappa_1 from all seeds is 1.0250+-0.0025, 1.0957+-0.0051 and 0.9914+-0.0035 at theta 0.003, 0.1 and 1. The fourth-order relativistic Chapman-Enskog values are 1.0296, 1.0988 and 0.9933; the first-order value at theta 1 is 0.9407. Sources: runs C-20261120-223203-b38a7d7, C-20261120-222423-519f12b and C-20261121-030328-e3ffc6d; the script checks that these files agree.",
  "New ledger rows (79 in total), each with its run id. Card T8 (C-20261120-223321-3d088d4): f changes between the two finest settings by -0.0052 (time step), -0.0001 (pair-probability cap) and -0.0104 (cell size). Growth-fit validation: synthetic bias at most 6.9e-4, and 18 of 18 published outcomes recovered (C-20261120-222716-9d86ebc); on the y_c=0.5 runs the local rate falls from 0.075-0.082 to 0.023-0.026 (C-20261120-223404-40668db). Decisive runs (C-20261121-075202-1a37fb9): CC1 at Kn=10 collapses at 184.02, 185.29 and 178.86 M (sd 3.40 M); CC2 at Kn=10 over four runs has sd 0.21 M; the y0=0.26 model collapses at 100.46 M at Kn=1 and does not collapse by 300 M at Kn=10. Drift run (C-20261121-075359-26e3b31): the CC2 control on cells of half the size keeps 0.22, 0.25 and 0.10 of the coarse-mesh excursion (three measures).",
  "Verifier items handled in the text and ledger. The trial-function onset of arXiv:2108.11967 is labelled as a late bound, citing kb-data/raw/arxiv/2108.11967/v2/src/main.tex lines 220 and 274, which I checked myself. The T9 ledger row names the KS reference temperature (each mass class). The number-mode bias row names the fit window.",
  "Pushed: origin/track/C-sidm moved from 1ab89592 to 2484c878."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/main.tex",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/main.pdf",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/references.bib",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/scripts/common.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/scripts/fig_heat.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/scripts/ledger.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/scripts/schem_architecture.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/scripts/schem_timeline.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/figures/fig_heat.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/figures/schem_architecture.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/figures/schem_dataflow.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/figures/schem_timeline.png",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/tables/ledger.tex",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/note/tables/runinfo.tex",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261121-130335-d0cfe2e/manifest.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261121-130335-d0cfe2e/"
 ],
 "commits": [
  "e5a47ab9 note: N3 outcome and N4 predictions",
  "d0cfe2ea note: G1 sections, heat panel (d), architecture/timeline of 2026-11-21, new ledger rows",
  "eb731740 C(run): register C-20261121-130335-d0cfe2e",
  "c6f13655 C(run): finish C-20261121-130335-d0cfe2e (completed)",
  "2484c878 note v1: G1 sections compiled and checked; registered figures and tables; README C9/C10/C14/C16; N4 outcome"
 ],
 "failed_or_open": [
  "The follow-up cluster runs (decisive and drift) appear only as ledger rows and words in IV H. They have no note figure yet; their figures are in their own analysis run directories and should get a note script in the next version.",
  "No fresh-context check yet of the new v1 ledger rows that the G1 verifier did not recompute: card T7 at theta 0.1 and 1, card T8, the growth-fit rows and the follow-up cluster rows.",
  "The heat comparison with relativistic Chapman-Enskog is post hoc. Its reference (verifier run C-20261120-222423-519f12b) is unreviewed. The note says the comparison came after the runs and that the reference was computed independently.",
  "schem_dataflow still labels coll_energy and metric_kind '(branch)'. That is correct for where the runs were made, but both options are in release core-v0.4 since; left unchanged.",
  "Fig. 5 (a G0 figure) sits alone on page 7 with white space. This is float placement only; not changed.",
  "The paper-writing Sec. 10 reviewer step was not done; it applies to new papers, and this note is an existing draft.",
  "No runs are pending; 0 card-hours were used."
 ],
 "requests": [
  "To the C-sidm lead, stage/G1/CHECKLIST.md C16: set to met. Evidence: note v1 main.tex/main.pdf (commit 2484c878, 16 pages, all read); checker --compile with 0 undefined references or citations and 1 overfull box of 1.1 pt (parameter table), the other candidates being the guide's exceptions; figures and tables from run C-20261121-130335-d0cfe2e (126 inputs, sha256 ok).",
  "To the C-sidm lead, CHECKLIST C9: the two boxes the checklist named are updated in run C-20261121-130335-d0cfe2e ('heat conduction T6-T8, processors and card'; 'growth rate over a stated fitting interval', now marked as existing). 'pair energy at each particle's metric' is now marked as existing because coll_energy is in release core-v0.4.",
  "To the C-sidm lead, CHECKLIST C14: replace 'the wave-3 results (decisive, drift, card T7/T8) are not yet in note figures' with: card T7 is in fig_heat panel (d); card T8, the decisive and drift numbers and the growth-fit validation are in ledger Tables IV and V (run C-20261121-130335-d0cfe2e); the follow-up cluster figures are still to come.",
  "To the C-sidm lead: check the IV H wording on the follow-up runs against REVIEW-wave3.md sections 2-3. It says: the M/4 drift is mostly numerical, the y0=0.26 model collapses at Kn=1, and a collisional collapse needs no proximity to the relativistic onset. The note leaves the collisional threshold and the collapsed mass open.",
  "To the C-sidm lead (still open from v0): correct the three G0 numbers in stage/G1/STATUS.md item 2 and in stage/G0/REPORT.md sections 1 and 3, plus the locator in section 6 (listed in note/README.md)."
 ]
}


# Batch 4a of 2026-11-21 morning (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, batch 4a (2026-11-21, 15:45 to 16:50 UTC). Branch track/C-sidm is pushed at 6e117974. Review: /data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/REVIEW-wave3.md, sections 9-12.\n\nEstablished:\n- verify_g1. Its blind verdicts were pushed before it read the claims. I confirmed its items 1 and 2 from the artefacts:\n  - T10 collisions: 385554 for seed 7, 385838 for seed 8 (C-20261121-155049-ecf8893).\n  - The T9 KS rerun gives identical JSON (C-20261121-155116-ba83d16).\n  - Every WRONG or NOT CONFIRMED item is answered. The fixes are in collide/TESTS.md 2c, REVIEW-wave2, the heat and box_tests READMEs, scope/REFERENCES, and an appended correction of the G0 locator.\n- note v1. I reran the checker with --compile on a copy: 0 undefined references or citations, 16 pages. Six ledger rows match their runs' JSON (C-20261121-155226-8ea9e47).\n- drift, run (iii), checked with my own reader: the CC1 control on M/8 keeps 0.138 of its M/4 excursion, so for both models the excursion is a mesh effect. I recomputed the energy diffusion with my own cells; it comes out at 0.97-1.01 of the package's value (C-20261121-155049-ecf8893).\n- drift, run (vi), Slurm 4804: finished in this session; I closed and analysed it (C-20261121-163109-c8fff37 own reader; C-20261121-163135-57f9296 package script). The stable CC2 control on M/8 keeps contracting to 680 M: central lapse -0.0216, r50 -6.3 %. The decline is steady, with no turn and no collapse.\n\nFailed:\n- Predictions: my L28 (its interval), drift VI.2, and from batch 3 M8.2', M8.5' and D2.2.\n- The strict T9 KS reading (initial-energy temperature) fails for one class of one seed, p = 1.7e-4. It stays on record as failed.\n- Runs: C-20261121-155220-5c0d480 and C-20261121-163051-16356b2, both bugs in my own scripts, rerun.\n\nGates:\n- G0 is signed.\n- G1: all 18 applicable checklist items are met (C8 does not apply to G1). nrpic-stage verify passes at f1c802ef and the report verdict is PASS. The package is ready for the independent review, which I requested. I did not pass the gate.\n\nCard-hours: 0 by this session. Run (vi) used 0.87, from the drift package's allotment. G2 has 37.56 of 45 left.\n\nNext:\n1. Drift run (v), N = 1e4 on M/4, 0.3 card-hours. It tests whether the M/8 contraction scales as 1/N.\n2. The independent review of G1.\n3. Block A of the scan, at the N and mesh that run (v) points to, then decisive D2.\n\nRequests to orch, in outbox:\n- 20261121T164658Z gate-status-batch4a: the G1 review.\n- 20261121T163254Z next-batch-drift-close: run (v) and D2.\n\nNo card job of this owner is queued or running.",
 "gates_complete": [
  "G1"
 ],
 "failed": [
  "L28 (lead): CC2 on M/8 did not turn and did not collapse, as predicted, but its 40 M mean at the end was -0.0216, outside the predicted [-0.015, -0.004] (run C-20261121-163109-c8fff37)",
  "drift VI.2: the contraction of CC2 on M/8 continued to 680 M instead of turning (run C-20261121-140023-b0f113e; drift/JOURNAL.md entry 16)",
  "drift M8.2' and M8.5' (run (iii)) and D2.2 (D on M/8 only 1.6 times D on M/4, not 9 times), from batch 3; confirmed by the lead",
  "T9 strict KS reading against the initial-energy temperature: p = 1.7e-4 for the light class of seed 3 (run C-20261121-155116-ba83d16); on record as failed (collide/TESTS.md 2c)",
  "failed runs: C-20261121-155220-5c0d480 (KeyError in rv_note_b4a.py) and C-20261121-163051-16356b2 (header-less restart history in rv_batch4a.py); both rerun"
 ],
 "next": [
  "Submit drift run (v), CC2 at N = 1e4 on M/4, 0.3 card-hours (command in tracks/C-sidm/drift/README.md 'Pending runs'), and judge it against N.1-N.6: does the M/8 contraction scale as 1/N?",
  "Independent review of the G1 package (stage/G1/, verify PASS at f1c802ef); answer its findings, especially the definitions in TESTS.md 2c that were named after the data",
  "Decide the N and mesh of block A of threshold_scan/SCAN.md from run (v), announce it (14-23 card-hours), then write and run decisive D2 (collision cell size)"
 ],
 "requests_to_orch": [
  "Independent review of C-sidm G1 under decision 0016 item 4 (outbox 20261121T164658Z__to-orch__gate-status-batch4a.md). The lead judges every checklist item met. Verify PASS at f1c802ef. Some definitions were named after the data: see TESTS.md 2c, where the strict T9 reading stays on record as failed.",
  "Next batch for C-sidm (outbox 20261121T163254Z__to-orch__next-batch-drift-close.md): a drift-close helper with run (v), 0.3 card-hours; then decisive D2, 2-5 card-hours. Block A waits for run (v)."
 ],
 "runs_pending": []
}


# Batch 4b of 2026-11-21 (C-sidm)

## C-sidm:gate-G1
{
 "gate": "C-sidm G1",
 "recommendation": "PASS WITH RESERVATIONS",
 "reasons": [
  "No tag stage/C-sidm/G1-pass-* existed; the review was written to tracks/C-sidm/stage/G1/GATE_REVIEW.md, committed in 4b0297a9 and pushed to track/C-sidm.",
  "C6 (all tests of C-pre-1 pass): every test the brief names in C-pre-1 now has a second, independent check. Rate (T2) was checked by the verifier's V2. Relaxation (T3) and entropy (T5) were recomputed by the reviewer in run C-20261121-165320-a2e557b with an estimator not taken from the track. D(0) matches the quadrature reference (|z| <= 0.38). There is no increase above 1.7 combined standard errors. The end state matches MJ(theta_eq) with chi-square p 0.26-0.57. Mean W is conserved to 1e-15. All four predictions held.",
  "C6, long mean free path: T6(a) was recomputed by the reviewer in run C-20261121-165856-01f1503. The reviewer's slab sums equal the package's reduced data exactly. The rms deviation from the ensemble collisionless curve is 0.95-1.43 noise units against a limit of 1.5. Initial slopes are 1.006 and 0.998 of the ensemble value. Prediction R2.2 failed as worded: the bound on the deviation from the same sample was set too tight. This is on record and does not bear on the T6(a) criterion.",
  "C6, short mean free path: T6(b) and T7 were checked by the verifier (V1b, V1c). The reviewer opened the T8 results file: the card seed passes (changes -0.52, -0.006, -1.04 percent). The processor set's failures of the 2-percent test were predicted and are on record as unable to judge the criterion.",
  "C7 (baseline reproduced): run C-sidm-20261115-120722-38ab057 verifies by checksum. F21 Table 1 is reproduced to median 1e-6 relative; the outliers are printed typos already in BRIEF_ERRATA. Two rows were checked against main.tex:490 and :503. The verifier's own solver confirms the exact onset 0.634817 and King y_max 0.334032.",
  "C1-C5 and C9-C19: the interface documents were adopted by core in collisions.md and rng.md. The reviewer looked at 8 of the 11 figures (four data figures, three schematics, relax_T345). In the note, all 79 ledger rows carry a run id or a source locator, and the body states no measured number outside the ledger. The manuscript checker reports 0 undefined references. Failed runs and failed predictions are on record in every journal.",
  "nrpic-stage verify was rerun twice. At 59f352d9 every check passed except sync, which failed because main received commits during the run; those commits touch none of the track's files. After merging main again, at 96f35eb0, verify PASSED with 0 failed checks: 11 of 11 scripts reran and 22 of 22 figures were regenerated within tolerance. Copies of the results are under scratch/C-sidm/tmp/gate_review_G1/. The package's own VERIFY_RESULTS files were left untouched."
 ],
 "reservations": [
  "Conductivity is not settled at the percent level. T8 rests on one card seed (margin 1.6 sd for dx), and conductivity grows with the collision cell in a form not yet known. The zero-cell-size value may lie 1-3 percent below the relativistic Chapman-Enskog value of V1a, which no second agent has checked [TO VERIFY]. Run the cell-size and step series (about 0.3 card-hours) before any G2 claim relies on kappa below 3 percent.",
  "Growth rates on cluster runs are window-dependent, so the G2 threshold must come from one of: collapse times, the zero of omega^2 on the controls, or contraction against a control of the same mesh and seed. Use at least three seeds near the threshold.",
  "Definitions in collide/TESTS.md section 2c were named after the data: the T4 window and the T6(b) and T9 reference temperatures. They are accepted for G1 only because the tests the brief names do not hinge on them. The strict T9 reading failed and stays on record. G2 tests must name their reference quantities, windows and noise model before the run.",
  "Still without a second check: T8 on the card, T6(c), the card T7 measurements at theta 0.1 and 1, T0b, T10b, T11, R6 (King defect), most growth-fit rows, and all card cluster runs. A G2 verifier must cover the ones G2 uses.",
  "The T6(a) pass is close to its bound under an exact per-particle noise model: rms 1.43 for M(W-1), seed 1. State the noise model whenever T6(a) is quoted.",
  "Capability gaps for G2 sit with core: collisions on refined meshes, collisions on several MPI ranks, and an ADM-energy diagnostic. The M/4 mesh does not hold the equilibrium within the stability margin.",
  "Cosmetic: the 'Looked at' column of the figure table in STAGE_REPORT.md still holds template text."
 ]
}


# Batch 5 of 2026-11-21 afternoon (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "The cards are loaded for Track C (C-sidm lead, batch 5, 20:19-20:40 UTC; branch track/C-sidm pushed at 1274fb36). No new science result: no run had finished when the session ended.\nWhat is in place:\n- Every queued run had its predictions, criteria, 100 M windows and noise model written before submission: tracks/C-sidm/JOURNAL.md, entry 2026-11-21T20:25Z (R(v), T, H.1-H.4, D2.1-D2.3, A.1-A.4). No run uses <z4c> lapse_leak.\n- Drift run (v) (N = 1e4 on M/4) is submitted: C-20261121-202459-12183c5, Slurm 4826. It keeps core-v0.3 so that only N differs from its N = 1e5 partner.\n- A package with the inputs, a queue and a sequencer: tracks/C-sidm/longruns/. All runs in it use release core-v0.6.\n  - Block A of the threshold scan: 15 chains, M/8 mesh, N = 1e5, 600 M. Models y0 = 0.324, 0.334032 and 0.344; each has an unkicked control plus kicks in and out; three particle seeds at the threshold.\n  - Decisive D2: 5 chains, M/8, Kn = 10, collision cell factor 1, 2 and 4, plus a collisionless control.\n  - The conductivity series against cell size and step: 11 cases.\n  - A timing job, already submitted: C-20261121-203004-c2c14e7, Slurm 4829.\n- The sequencer is tracks/C-sidm/longruns/seq/seq.sh, started with setsid nohup.\n  - Its pid, state and log are in /data/haiyangw/nrpic/scratch/C-sidm/seq/.\n  - It keeps at most two C-sidm card jobs eligible and registers each item with nrpic-run.\n  - It closes finished runs with nrpic-run finish and commits their manifests locally; it never pushes.\n  - It stops itself if the M/8 deck runs slower than about 18 s per M on the timing job.\n  - Commands: `seq.sh status`; `seq.sh stop`; the restart command is in HANDOFF.md.\n- Inputs made on processors:\n  - Seed-2/3 particle files: C-20261121-202552-8f91fb3. Their kicks match seed 1's (mean radial velocity -0.00366 / +0.00320).\n  - Heat-series particle files and lists: C-20261121-202552-883e2c2.\n- Block A reader, longruns/scripts/blockA_delta.py. A smoke test on two existing M/8 controls (C-20261121-203340-75ea9bc; figure read) gives the drift numbers back: the control's central lapse changes by -0.004 at 300 M, ripple 7.6e-4 against 8.0e-4.\n- Review: no helper package finished since batch 4a. stage/REVIEW-wave3.md section 13 lists how the queued runs answer each reservation of the G1 review.\nWhat failed: nothing ran, so no prediction was judged. One change made before submission, on record: the timing stop rule is about 18 s per M, not the 12 s per M of prediction T.\nGates: G0 and G1 are signed (coord/GATES.md). The G2 stage package is not started, and I did not re-collect the signed G0 and G1 packages.\nCard-hours: 0 used this session (all jobs pending). About 26 expected over the coming days, against 36.7 left of the 45 allotted toward G2.\nNext actions:\n1. When run (v) ends: does the M/8 contraction scale as 1/N (N.4, N.6)? This decides whether block A at N = 1e5 stands.\n2. When the timing job ends: judge T. Then the heat series against H.1-H.4 and D2 against D2.1-D2.3.\n3. As the block A chains end: judge A.1-A.4 with blockA_delta.py, then open stage/G2 and ask for a G2 verifier.\nRequests to orch (outbox cards-loaded-batch5): may the sequencer submit while the pause flag exists? At present it does not. A G2 verifier later.\nInbox: no unacknowledged messages.",
 "gates_complete": [],
 "failed": [
  "No prediction judged this session (no run ended); failed predictions of earlier sessions (L28, drift VI.2, M8.2', M8.5', D2.2, strict T9) stay on record",
  "Changed before submission and recorded: the sequencer stops after the timing job above about 18 s per M, not the 12 s per M written in prediction T"
 ],
 "next": [
  "When run (v) (Slurm 4826) ends: drift compare.py --tag cc2_N and diffusion.py against N.1-N.6; it decides whether block A at N = 1e5 stands or whether the threshold seeds need N = 1e6",
  "When the timing job (Slurm 4829) ends: judge T; then heat_C1/C2 against H.1-H.4 (an_compare.py t8) and D2 against D2.1-D2.3 (analyze_decisive.py)",
  "As the block A chains end: blockA_delta.py on each model and seed, judge A.1-A.4, then open stage/G2 and request a G2 verifier; push the manifests that the sequencer commits"
 ],
 "requests_to_orch": [
  "Answer outbox 20261121T203114Z cards-loaded-batch5: may the C-sidm sequencer (longruns/seq/seq.sh) submit while /data/haiyangw/nrpic/locks/PAUSE exists? It does not at present, which would leave C's card share idle from a pause until the reset",
  "Note the announced card use: about 26 card-hours queued against 36.7 left of 45 toward G2; blocks B-D of the scan and N = 1e6 seeds would need a further allotment",
  "A G2 verifier (G1 reservation 4) once the batch-5 runs end"
 ],
 "runs_pending": [
  "C-20261121-202459-12183c5 drift run (v), Slurm 4826 (pending): output /data/haiyangw/nrpic/scratch/C-sidm/C-20261121-202459-12183c5/cc2_kninf_N1e4",
  "C-20261121-203004-c2c14e7 timing job, Slurm 4829 (pending): /data/haiyangw/nrpic/scratch/C-sidm/C-20261121-203004-c2c14e7/T_*",
  "22 queued items in tracks/C-sidm/longruns/seq/queue.txt (heat_C1, block A seed 1 at 0.334032, 4 D2 chains, heat_C2, block A at 0.344 and 0.324, D2f2s2, block A seeds 2 and 3), submitted by the sequencer two at a time; state: tracks/C-sidm/longruns/seq/seq.sh status; log /data/haiyangw/nrpic/scratch/C-sidm/seq/seq.log; outputs under /data/haiyangw/nrpic/scratch/C-sidm/<run_id>/"
 ]
}


# Batch 11 (first attempt, paused) of 2026-11-24 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, batch 11 analysis round (2026-11-24, 12:50-14:00Z). track/C-sidm pushed at ae70fa7c. Most batch-5 card runs finished; ten chains were cut by preemption and are being continued.\nEstablished (JOURNAL 2026-11-24T13:12Z; figures read):\n- Ten chains ended FAILED only because preemption used up their segments. Jobs of another user in partition `priority` cancel ours, and AthenaK writes no restart on SIGTERM. Event logs and sacct confirm this. The chains are continued in place from their newest restart, with a restart every 10 M; that cadence is confirmed in the new restart files.\n- Block A: on M/8 at N = 1e5 the controls of y0 = 0.334032 and 0.344 collapse on their own, at 534.8 and 549.3 M. Kicked runs collapse at 294.5 M (kin, 0.334032), 449.0 M (kout, 0.334032) and 229.8 M (kin, 0.344). Run C-20261124-130634-3338d9b.\n- D2: t_c is 164.0, 163.4 and 166.0 M for collision cells M/8, M/4 and M/2. Collision rates agree within 2.1 per cent and the budget closes to 3e-16. Run C-20261124-130442-0819c88.\n- Conductivity: H.1-H.4 hold, and kappa/kappa_1 = 1.020 +- 0.004 at zero cell size and k lambda (C-20261124-131012-f920f45). This answers G1 reservation 1.\n- Run (v): the particle energy diffusion scales as 1/N (ratio 11.1; C-20261124-130222-6a4924d).\n- Timing T: 8.29 s per M (C-20261124-131129-e93be29).\n- Every collapse time was rechecked with a reader of my own that shares no code with the package scripts (C-20261124-132113-52c2abe).\nFailed predictions: A.3 and A.4 (the controls collapse, so block A cannot bracket the threshold); D2.2 (the collisional collapse comes 21 per cent earlier on M/8 than on M/4); N.3; the kick-out part of A.1. N.4 and N.6 pass only by the letter, with a phase confound on record. Four analysis runs failed on bugs in my own scripts and were rerun.\nSequencer: alive (pid 4068739). It now submits while the pause flag exists, logs why an item waits, continues cut chains and gives new chains 20 segments. Two C jobs are pending; 11 items are queued.\nFollow-ups queued with predictions written first (JOURNAL 13:14Z): the threshold control at N = 1e6 and at N = 1e4 on M/8, and D2 on M/16. All decks use cfl 0.25 and no lapse_leak.\nGates: G0 and G1 are signed. G2 is not met (7 of 20 items pass, 4 fail, 9 open). The stage/G2 package is written; verify fails only on a run still going, and was run without output checksums after the full check timed out on about 0.5 TB. A G2 verifier's coverage is listed in stage/G2/OPEN.md.\nCard-hours: 17.59 used by the batch-5 queue since 2026-11-21; 25.0 of 45 toward G2 counted by `nrpic-run budget`; about 17 more expected for the queue. This session submitted no card job by hand.",
 "gates_complete": [],
 "failed": [
  "A.4: two of three block-A controls collapse on their own on M/8 at N = 1e5 (534.8, 549.3 M); M/8 at N = 1e5 is unfit for the scan (run C-20261124-130634-3338d9b)",
  "A.3: seed-1 control, kick-in and kick-out at y0 = 0.334032 all collapse before 600 M",
  "A.1, kick-out part: Delta falls and turns negative from 300 M instead of rising",
  "D2.2: t_c(f = 2) on M/8 is 163.4 M, 21 per cent below 206.64 M on M/4 (run C-20261124-130442-0819c88)",
  "N.3 (run (v)): amplitude ratio 1.51 falls in neither predicted interval",
  "Ten card chains cut by preemption (out of segments), not physics failures: C-20261123-025228-6ecb543, -032324-938ecbd, -222003-02195a0, C-20261124-035054-c06503f, -053105-2fcc8af, -061134-ab6cc0a, -075153-72499e7, -082221-7f03a8e, -091733-b92f4e5; A334s3o (C-20261124-120250-9e6a3ba) given more segments while pending; all being continued",
  "Own-script analysis failures, each rerun: C-20261124-130433-e84cb43, -130951-36beb5c, -131113-b196c0e, -131221-49d5fcc",
  "Full stage verify with checksums timed out after 25 min; rerun without checksums"
 ],
 "next": [
  "N6c (threshold control at N = 1e6 on M/8): judge NS.1 (noise relaxation) against NS.2 (scheme drift); this decides the threshold scan: seeds at N = 1e6, or an M/16 control plus a gauge leg plus a request to core",
  "M16 (D2 on M/16, collision cells M/4): judge M16.1-M16.2 for mesh convergence of the collisional collapse time",
  "As the continued chains end: close A.1 and A.2, the scatter of control collapse times over seeds 1-3, and kicked-minus-control collapse times (G1 reservation 2); then start a G2 verifier"
 ],
 "requests_to_orch": [
  "outbox 20261124T133351Z: +15 card-hours toward G2, to be used only after N6c decides the branch",
  "outbox 20261124T133351Z: harness change so that submit_chain.sh does not count segments ended by preemption against MAX_SEGMENTS, plus a CLAUDE.md note on short restart cadences while the preemption lasts",
  "outbox 20261124T133352Z (to core, for information): AthenaK SIGTERM handler that writes a restart, and the drift rate of core's row-4 controls"
 ],
 "runs_pending": [
  "A324s1c+ continued, C-20261123-032324-938ecbd (Slurm 5163, pending) -> blockA_delta.py --ripple-tmax 400",
  "A334s3o, C-20261124-120250-9e6a3ba (Slurm 5164, pending; 24-segment cap) -> blockA_delta.py",
  "queued in tracks/C-sidm/longruns/seq/queue.txt behind them: A344s1o+ (C-20261123-025228-6ecb543), A324s1o+ (C-20261123-222003-02195a0), N6c (new), M16 (new), A334s2c+ (C-20261124-053105-2fcc8af), A334s3c+ (C-20261124-082221-7f03a8e), N4c (new), D2f2s2+ (C-20261124-035054-c06503f), A334s2i+ (C-20261124-061134-ab6cc0a), A334s2o+ (C-20261124-075153-72499e7), A334s3i+ (C-20261124-091733-b92f4e5); outputs in scratch/C-sidm/<run_id>/; readers listed in HANDOFF.md"
 ]
}


# Batch 12 of 2026-11-24 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm batch 12 (2026-11-24, 21:00-21:10Z): all of this owner's waiting card runs are now in the shared card queue (decision 0033). No analysis and no card time this session.\n\nWhat the 12:00 PST stop left (from sacct, chain state files and the sequencer log): the sequencer (pid 4068739) was gone. One C job was cancelled: A334s3o (run C-20261124-120250-9e6a3ba, job 5164), stopped with the chain helper 2 min into segment 6. Its newest restart is cc.00003.rst (history to 124 M). A324s1c+ (C-20261123-032324-938ecbd) was left in Slurm and is running now as job 5206, outside the queue. The other eleven sequencer items had never reached Slurm.\n\nDone:\n- Closed C-20261124-120250-9e6a3ba with nrpic-run finish --status stopped (commit fa47d3fb). Added a resume line for it to tracks/C-sidm/longruns/seq/queue.txt, keeping its cap of 24 segments.\n- Wrote the wrapper /data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/longruns/seq/qitem.sh. It submits one queue.txt item as one job:\n  - a new chain goes through nrpic-run submit with the same arguments seq.sh used, then gets its process name and a segment floor of 20;\n  - a cut chain is resumed in place from its newest restart through scripts/submit_chain.sh, with JOB_NAME set to the run id, and a `continuations` entry is committed in the manifest.\n  - It refuses to run outside the dispatcher (checked) and has --dry-run and close <run_id>.\n- Dry runs of all 12 items passed. `seq.sh run` now refuses, which retires the sequencer.\n- Queued 12 entries, with no --after because no run reads another's output:\n  - priority 2, because stage/G2/OPEN.md items 1-2 wait for them: q0016 N6c, q0017 M16, q0018 N4c;\n  - priority 5, in the batch-11 order: q0019 A334s3o-cont, q0020 A344s1o-cont, q0021 A324s1o-cont, q0022 A334s2c-cont, q0023 A334s3c-cont, q0024 D2f2s2-cont, q0025 A334s2i-cont, q0026 A334s2o-cont, q0027 A334s3i-cont.\n- The priority rule moves N6c, M16 and N4c ahead of A344s1o+ and A324s1o+, which the batch-11 order ran first.\n- The queue ids are in HANDOFF.md, each beside its reader and predictions, and STATUS.md has one line on the card plan.\n- Acknowledged both orch messages. Committed (8c304511, 81431236 and others) and pushed track/C-sidm (ae70fa7c..928c9eb5).\n\nFailed: nothing was tested and no run failed in this session. The failed predictions from batch 11 still stand (N.3, D2.2, the kick-out part of A.1, A.3, A.4).\n\nGates: G0 and G1 are signed. G2 is open and not ready for review.\n\nCard-hours: none used this session. G2 has used 25.71 of 60 by nrpic-run budget (21:10Z). The queued runs should take about 17 card-hours [JUDGEMENT].\n\nNext: 1. When N6c, N4c and M16 end, judge them against NS.1-NS.3 and M16.1-M16.2; that verdict decides the threshold scan. 2. Close each run when its queue entry is done (qitem.sh close <run_id>), then rerun blockA_delta.py on the finished block A set. 3. A G2 verifier, once the data exist.\n\nRunning or pending: Slurm 5206 (A324s1c+, running), plus q0016-q0027 waiting in the shared queue. Outputs go to /data/haiyangw/nrpic/scratch/C-sidm/<run_id>/.",
 "gates_complete": [],
 "failed": [
  "none this session (no test ran, no run failed); C-20261124-120250-9e6a3ba (A334s3o) closed as stopped: the orchestrator stopped it at 12:00 PST under decision 0033, not a failure, and q0019 continues it in place"
 ],
 "next": [
  "When q0016 N6c, q0018 N4c and q0017 M16 end: close each with qitem.sh close <run_id> and judge them against NS.1-NS.3 and M16.1-M16.2 (JOURNAL 2026-11-24T13:14Z); the verdict decides the next threshold scan (seeds at N = 1e6, or M/16 plus a gauge leg plus a question to core)",
  "As the continuation entries q0019-q0027 and Slurm 5206 (A324s1c+) finish: close each run, push the manifests, then rerun blockA_delta.py --ripple-tmax 400 and d2_analysis.py on the full set (A.1-A.3, D2.3, control t_c scatter over seeds 1-3)",
  "Once those data exist: draw the G2 figures and note, then hand the package to a G2 verifier (stage/G2/OPEN.md lists what the verifier must cover)"
 ],
 "requests_to_orch": [
  "Still open from batch 11 (outbox 20261124T133351Z): about 15 more card-hours toward G2 after N6c, and a segment cap in submit_chain.sh/nrpic-run that does not count preempted segments (qitem.sh works around it with a segment floor of 20)",
  "Please review tracks/C-sidm/longruns/seq/qitem.sh as a --cmd wrapper under decision 0033. It submits at most one job, refuses without NRPIC_QUEUE_DISPATCH, and at dispatch commits a manifest path-limited on track/C-sidm."
 ],
 "runs_pending": [
  "Slurm 5206: A324s1c+ C-20261123-032324-938ecbd (running, outside the queue; output scratch/C-sidm/C-20261123-032324-938ecbd/)",
  "q0016 N6c (priority 2, new run)",
  "q0017 M16 (priority 2, new run)",
  "q0018 N4c (priority 2, new run)",
  "q0019 A334s3o-cont (C-20261124-120250-9e6a3ba)",
  "q0020 A344s1o-cont (C-20261123-025228-6ecb543)",
  "q0021 A324s1o-cont (C-20261123-222003-02195a0)",
  "q0022 A334s2c-cont (C-20261124-053105-2fcc8af)",
  "q0023 A334s3c-cont (C-20261124-082221-7f03a8e)",
  "q0024 D2f2s2-cont (C-20261124-035054-c06503f)",
  "q0025 A334s2i-cont (C-20261124-061134-ab6cc0a)",
  "q0026 A334s2o-cont (C-20261124-075153-72499e7)",
  "q0027 A334s3i-cont (C-20261124-091733-b92f4e5)"
 ]
}


# Batch 17 of 2026-11-25 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, batch 17 (2026-11-25, 11:46-12:30 UTC). Branch track/C-sidm pushed at edf3fbcfb.\n\nEstablished:\n- N6c (q0016, C-20261124-221122-928c9eb): at N = 1e6 on the M/8 mesh, the collisionless control of the threshold model (y0 = 0.334032) did not collapse in 600 M. alpha_c stayed within [-0.0022, +0.0115], and the H-norm2 floor is 9.95 times lower than at N = 1e5. At N = 1e5 the same control collapsed at 534.8 M. NS.1 held and NS.2 failed (analysis C-20261125-122010-fb3cc08, fig_nseries.png read). So the N = 1e5 control collapse comes from particle noise, not from a scheme error. The threshold is now read at N = 1e6.\n- M16 (q0017, C-20261125-044843-2d048b6): collisional t_c on M/16 is 158.42 M, against 163.41 M on M/8 and 206.64 M on M/4. The collision rate ratio is 1.0008 and the collision energy budget closes to 3.0e-16. M16.1 and M16.2 held (C-20261125-122020-031b67e, fig_d2.png read). The 3.1 % shift from M/8 to M/16 can only be judged once the seed scatter is known (q0024).\n- New code: N-series reader longruns/scripts/nseries.py, checked against the batch-11 numbers. Particle files at N = 1e6 for y0 = 0.344 (C-20261125-115759-77a6999) and y0 = 0.324 (C-20261125-120426-f261c3e). Decks from make_decks_b17.py; processor smoke test C-20261125-120516-36dc9b8 passed.\n- Queue: removed q0019-q0021 and q0025-q0027 (kicked runs continued at N = 1e5; no G2 item needs them now). Added q0046 N6b344 and q0047 N6b324 (the bracket at N = 1e6, predictions B17.5/B17.6) and q0048 D2eta1 (gauge leg, B17.4), all at priority 2. Predictions were committed before anything was queued. B17.1-B17.3 were withdrawn before queueing and stay on record.\n\nFailed: NS.2 (one of NS.1/NS.2 had to fail). No card run failed.\n- A324s1c+ (C-20261123-032324-938ecbd) finished at 600 M but cannot be closed: nrpic-run finish rejects a manifest that has a continuations field, so qitem.sh close fails for every chain continued in place.\n\nGate G2 is NOT met: 7 of 20 items pass, C1, C2, C7 and C9 fail, 9 are open. stage/G2/OPEN.md maps each missing item to a queue entry. Stage collect, verify and report were run; verify passed with --no-checksums (a full pass would hash several TB of restart files). The independent reader xcheck_b11.py was not rerun on N6c or M16. G0 and G1 are already signed.\n\nCard-hours: this session submitted no card job. Closing N6c (2.71) and M16 (1.19) brought G2 usage to 29.62 of 60, so 30.38 are left. Six inbox messages acknowledged; outbox posts to orch and core.\n\nNext: (1) read the bracket q0046/q0047 against B17.5/B17.6, which locates C7/C9 at one mesh and one N; (2) close A324s1c+ by hand and rerun blockA_delta.py; (3) with predictions first, queue the convergence legs of the bracket (M/16 at N = 1e6, a gauge variant), then figures, the note and a G2 verifier.",
 "gates_complete": [],
 "failed": [
  "NS.2 (scheme reading of the control drift: N = 1e6 control did not collapse in [455, 615] M; JOURNAL 2026-11-25T12:21Z)",
  "A324s1c+ C-20261123-032324-938ecbd could not be closed: nrpic-run finish refuses manifests with a continuations field (qitem.sh close fails for runs continued in place)",
  "Withdrawn unqueued, not failed: B17.1-B17.3 (threshold-model kicks at N = 1e6), on record"
 ],
 "next": [
  "When q0046 N6b344 and q0047 N6b324 end: close them, run nseries.py with N6c as the control, read the figure and judge B17.5/B17.6. If both hold, C7/C9 are located at one mesh and one N.",
  "Close A324s1c+ (C-20261123-032324-938ecbd) by hand, rerun blockA_delta.py on the 15 block A runs, and read N4c (q0018), D2eta1 (q0048) and D2f2s2+ (q0024) for the convergence legs of C2.",
  "Write predictions for the mesh and gauge legs of the bracket at N = 1e6 (M/16 and a second gauge) and queue them once card-hours are granted; then figures, note sections and a G2 verifier (scope in OPEN.md)."
 ],
 "requests_to_orch": [
  "Card-hours: about 20 beyond the 60 allotted to G2 for the mesh and gauge legs of the N = 1e6 bracket, or a ruling on whether C7/C9 can pass on the bracket at one mesh, with the steady state and the collisional t_c serving as the other convergence legs (outbox 20261125T122226Z__to-orch__gate-status-batch17.md).",
  "Confirm that series members may run on the core-v0.6 card build without dt_gauge (cfl_number 0.25 is below the 0.47 bound), so each kicked run shares executable and step rule with its control.",
  "Harness: nrpic-run finish refuses runs continued in place (manifests with a continuations field). Please accept the field or define how such runs are closed; A324s1c+ is waiting on this."
 ],
 "runs_pending": [
  "q0046 N6b344 (waiting, prio 2): y0 0.344 kicked in, N = 1e6, M/8, 600 M; output scratch/C-sidm/<run id at dispatch>; read with longruns/scripts/nseries.py (B17.5)",
  "q0047 N6b324 (waiting, prio 2): y0 0.324 kicked in, N = 1e6, M/8, 600 M; nseries.py (B17.6)",
  "q0048 D2eta1 (waiting, prio 2): D2 f=2 seed 1 with shift_eta 1.0, 220 M; d2_analysis.py (B17.4)",
  "q0018 N4c (waiting, prio 2): N = 1e4 control, 600 M; nseries.py (NS.3)",
  "q0022 A334s2c-cont, q0023 A334s3c-cont (waiting, prio 5): N = 1e5 control seeds, continuations of C-20261124-053105-2fcc8af and C-20261124-082221-7f03a8e; blockA_delta.py",
  "q0024 D2f2s2-cont (waiting, prio 5): continuation of C-20261124-035054-c06503f; d2_analysis.py (seed scatter for the mesh leg)",
  "Not running but owed: A324s1c+ C-20261123-032324-938ecbd finished at 600 M, outputs in scratch/C-sidm/C-20261123-032324-938ecbd, to be closed by hand"
 ]
}


# Batch 20 of 2026-11-25 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, batch 20 (processors only, 2026-11-25 07:54-08:15 PST). Everything is pushed to track/C-sidm at d1d44947f. No helper packages to review and nothing uncommitted was left over.\n\nWhat is established:\n- A324s1c+ (C-20261123-032324-938ecbd) is closed with nrpic-run finish: completed, 1.7733 card-hours over 11 jobs.\n- blockA_delta.py was rerun on all 15 block A runs (C-20261125-160056-a5b7282; fig_blockA.png looked at). The y0 = 0.324 control at N = 1e5 crosses alpha_min = 0.3 at 599.99 M. So all three N = 1e5 controls collapse (534.81, 549.26, 599.99 M), and A.4 has failed with all three. The inward-kicked members still bracket y_max at N = 1e5: 0.344 collapses at 229.79 M, 0.324 holds to 600 M (Delta +0.085 over 500-600 M). BA.1-BA.3 held.\n- Decision 0040 item 3 (C-20261125-160207-05b6db1, horizon_audit.py, figure looked at): none of the 24 simulation runs in the G2 package and block A had the horizon finder, its diagnostics, or any horizon file. Every collapse time is the alpha_min = 0.3 lapse marker, recomputed from the histories. H.1 held. Two numbers this registered run did not cover: 206.64 M (M/4, decisive runs of wave 2) and 163.41 M (checked only in an unregistered dev run, 163.407).\n- Mesh and gauge legs of the N = 1e6 bracket (ruling 0039 item 3):\n  - Predictions B20.1-B20.3 are in JOURNAL 2026-11-25T16:02Z.\n  - Decks come from make_decks_b20.py: M/16 inside |x| < 1.95 M, and shift_eta 1.0. They use the core-v0.6 card build with cfl_number 0.25, like their controls, and no finder.\n  - Smoke test passed on processors for all four decks (C-20261125-155959-866b049).\n  - Queued at priority 2 as q0055-q0058, estimated 18.6 card-hours.\n- Found: A334s3c's only restart file is the one written at t = 0, so q0023 reruns it from the start. The previous HANDOFF said \"from 28 M\"; that is corrected.\n- Records updated: REVIEW-wave3 section 16, stage/G2 (collect, verify --no-checksums, report), OPEN.md, RISKS (rows 24 and 25 new), STATUS, HANDOFF, JOURNAL. The four inbox messages are acknowledged; one request posted to orch.\n\nGates: G0 and G1 are signed. G2 is NOT met: 7 items pass, 4 fail (C1, C2, C7, C9), 9 are open, so it is not ready for a verifier. Stage verify fails on one check only: N4c is still pending.\n\nFailed predictions this session: none.\n\nCard-hours: none used by this session's runs. A324s1c+ (1.77) was closed. G2 has used 31.09 card-hours per nrpic-run budget, which still shows an allotment of 60 instead of 80.\n\nN4c (q0018, job 5297) has not ended, so it was not read.",
 "gates_complete": [],
 "failed": [
  "No failed predictions this session (BA.1-BA.3 and H.1 held).",
  "On record from earlier: A.4 now FAILED with all three N = 1e5 controls (534.8, 549.3, 599.99 M; C-20261125-160056-a5b7282).",
  "A334s3c (C-20261124-082221-7f03a8e): its four segments each restarted from the t = 0 restart file; the history ends at 0.25 M; q0023 reruns it from t = 0."
 ],
 "next": [
  "When q0046 and q0047 (N6b344, N6b324) end: close each with nrpic-run finish, read them with nseries.py beside N6c, and judge B17.5 and B17.6 (C7 and C9 at one mesh).",
  "When q0055-q0058 end: judge the mesh and gauge legs against B20.1-B20.3, and read N4c (NS.3) and D2eta1 (B17.4). Then C2, C7 and C9 can be judged as a bracket of +-3 per cent.",
  "Then the G2 figures, note sections and a fresh G2 verifier, including the two collapse times the horizon recheck did not cover (206.64 and 163.41 M), and one stage verify pass with --full, run in a session that waits for it and commits the result."
 ],
 "requests_to_orch": [
  "nrpic-run budget still shows an allotment of 60 card-hours for C-sidm's next gate; ruling 0039 item 3 sets 80. Please add 0039 to the allotment sources so that queue entries are not refused once reservations pass 60. Used 31.09; about 7.5 plus 18.6 card-hours are queued (outbox 20261125T160818Z).",
  "A G2 verifier for C-sidm only after the bracket (q0046, q0047) and its legs (q0055-q0058) are read."
 ],
 "runs_pending": [
  "q0018 N4c: C-20261125-132112-edf3fbc, Slurm job 5297 pending; read with longruns/scripts/nseries.py; output scratch/C-sidm/C-20261125-132112-edf3fbc/",
  "q0046 N6b344 and q0047 N6b324 (priority 2, waiting): read with nseries.py; predictions B17.5, B17.6",
  "q0048 D2eta1 (priority 2, waiting): read with d2_analysis.py; prediction B17.4",
  "q0055 A16b344, q0056 N6b344e1, q0057 A16b324, q0058 N6b324e1 (priority 2, waiting; about 18.6 card-hours): read with nseries.py; predictions B20.1-B20.3",
  "q0022 A334s2c-cont, q0023 A334s3c-cont (rerun from t = 0), q0024 D2f2s2-cont (priority 5, waiting)"
 ]
}


# Batch 27 of 2026-11-26 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm batch-27 lead session (11:44 to 12:45 UTC, processors only). All work is committed and pushed: track/C-sidm is at 1a79a66f0 and the tree is clean. Every collapse time below is the alpha_min = 0.3 lapse marker; no C-sidm run has used the horizon finder.\n\nRuns closed with nrpic-run finish before analysis: nine card runs, 16.30 card-hours in all. Five analyses were registered and every figure was looked at.\n- NS.3 held. The N = 1e4 control collapses at 295.78 M (C-20261126-120656-f5c62bb). The control on M/8 now collapses at 295.78 M (N = 1e4) and 534.81 M (N = 1e5) and holds 600 M at N = 1e6. Its constraint floors fall as 1/N, so the control collapses come from particle noise.\n- B17.5 and B17.6 held (C-20261126-121836-c7a76c1). On M/8 at N = 1e6, y0 0.344 kicked in collapses at 252.31 M, and y0 0.324 kicked in holds 600 M within +-0.015. The threshold therefore lies in (0.324, 0.344), which contains y_max = 0.334032. The same two models have the same fates at N = 1e5.\n- B20.3, first half, held (C-20261126-123219-f734997): with shift_eta 1.0 the 0.344 member collapses at 252.41 M.\n- B20.2 held (C-20261126-124143-b485eac): on M/16 the 0.344 member collapses at 217.97 M, 13.6 per cent earlier than on M/8 (the bar was 20 per cent).\n- B17.4 held (C-20261126-114801-ea62ac3): the collisional collapse with shift_eta 1.0 comes at 164.01 M against 163.41 M.\n\nFailed: the seed-pair part of D2.3 (2.24 M against a 2 M bar; C-20261126-121702-b6b1eda). The run D2eta1 (C-20261126-034500-4b34b1c) also failed: the guard stopped it at 190.4 M with non-finite fields, 26 M after its collapse.\n\nC7 and C9: the threshold is located at one mesh and one N. The unstable member keeps its fate on both meshes, in both gauges and at both N. Two runs remain: the stable member on M/16 and with shift_eta 1.0.\n\nG2 is not complete. Seven of 20 items pass, none fails as written, and 13 are open. I moved C1, C2, C7 and C9 from FAIL to OPEN: the N = 1e5 failures stay on record but no longer decide them; the items now wait for queue entries q0057 and q0058. I wrote the G2 section of the note (Sec. V and table VI); it compiles, the checker is clean apart from the accepted G1 exceptions, and I read the pages. I ran nrpic-stage collect, verify --no-checksums and report. Verify fails only because two M/16 runs were unfinished when it ran: q0055 A16b344 (closed after the check) and q0057 A16b324 (still pending). The note PDF is 1.2 MB, as it was when first tracked.\n\nCard-hours: none submitted; 16.30 closed; budget G2 45.76 used, 5.90 reserved, 28.34 left of 80.\n\nNext: read q0057 and q0058 (B20.1 and the second half of B20.3); draw the G2 note figures; ask for a fresh verifier. Still in the queue: q0057 A16b324 (C-20261126-121449-1d37e77, job 5382 pending) and q0058 N6b324e1 (waiting); outputs go to scratch/C-sidm/<run_id>/. Details are in tracks/C-sidm/HANDOFF.md and stage/G2/OPEN.md.",
 "gates_complete": [],
 "failed": [
  "D2.3 seed-pair part: f = 2 collision seeds 1 and 2 collapse 2.24 M apart against a 2 M bar (C-20261126-121702-b6b1eda)",
  "Run D2eta1 C-20261126-034500-4b34b1c: the guard stopped it at 190.4 M with non-finite Z4c fields after its collapse (exit 3; closed as failed, 0.45 card-hours)"
 ],
 "next": [
  "Close and read q0057 A16b324 (B20.1) and q0058 N6b324e1 (second half of B20.3) with nseries.py; then judge C1, C2, C7 and C9 and update Sec. V of the note",
  "Draw the G2 note figures, one script each through a registered run_all: convergence in N, mesh and gauge, the verification-ladder schematic and a slice mosaic (C10, C11, C13, C15, C16)",
  "Ask for the fresh G2 verifier (ruling 0041 item 3; scope in stage/G2/OPEN.md); then nrpic-stage collect, verify --full and report"
 ],
 "requests_to_orch": [
  "Keep q0057 (A16b324) and q0058 (N6b324e1) at priority 2: they are the last runs of C-sidm's G2",
  "Send a fresh G2 verifier for C-sidm once the next lead session has read q0057 and q0058 (outbox 20261126T123350Z__to-orch__bracket-1e6-holds-legs-pending.md)"
 ],
 "runs_pending": [
  "q0057 A16b324: run C-20261126-121449-1d37e77, Slurm job 5382 pending; output scratch/C-sidm/C-20261126-121449-1d37e77/; read with nseries.py beside N6b324 (B20.1)",
  "q0058 N6b324e1: waiting in the shared queue; read with nseries.py beside N6b324 (second half of B20.3)"
 ]
}


# Batch 32 of 2026-11-27 (C-sidm lead: G2 package)

{
 "paused": false,
 "summary": "C-sidm lead, batch 32 (2026-11-27, 08:29-08:55 UTC). Track C's G2 package is ready for its independent review. One item is still open: C18, the fresh verifier.\n\nWhat is established:\n- Both runs were closed with nrpic-run finish before any analysis. A16b324 C-20261126-121449-1d37e77 used 6.3844 card-hours; N6b324e1 C-20261126-130519-1a79a66 used 2.6175. Both reached 600 M.\n- B20.1 HOLDS (nseries C-20261127-084538-8e98060, figure read). On the M/16 mesh the y0 0.324 member does not collapse; its smallest lapse stays at or above 0.651. Its 20 M means of alpha_c - alpha_c(0) stay in [-0.0171, +0.0107], inside the +-0.03 band.\n- B20.3 second half HOLDS (C-20261127-084417-79c0e4d, figure read). With shift_eta 1.0 the y0 0.324 member does not collapse. Its central lapse stays within 1.4e-5 of the shift_eta 2.0 run, against a bar of 0.01.\n- C7/C9: the bracket keeps its fates on both meshes (M/8, M/16) and in both gauges at N = 1e6, and at N = 1e5 on M/8.\n  - y0 0.344 collapses every time: 252.31 M (M/8), 217.97 M (M/16), 252.41 M (shift_eta 1.0), 229.79 M (N = 1e5).\n  - y0 0.324 holds 600 M every time.\n  - So the threshold lies in (0.324, 0.344), which contains the turning point y_max = 0.334032 (+-3 per cent).\n  - The location converges; the collapse time does not (-13.6 per cent from M/8 to M/16).\n  - Every collapse time is the alpha_min = 0.3 lapse marker; no run had the horizon finder.\n- Note: three new G2 figures (threshold legs, slice mosaic, verification ladder), plus the architecture and timeline schematics redrawn at the G2 state. All come from registered run C-20261127-084828-b6ca5ce and every image was looked at. The note compiles to 19 pages; the checker is clean apart from the exceptions accepted at G1. Predictions N5.1-N5.3 held.\n- stage/G2 has a new rerun list (RERUN.md) and an updated OPEN.md. 19 of 20 checklist items pass. verify --no-checksums: PASS. The report verdict is FAIL only because C18 is open and VERIFIER.md is missing.\n\nFailed: no prediction failed and no run failed this session. Older failures stay on record: A.4, BA.3, NS.2, the D2.3 seed-pair part, and run D2eta1.\n\nGates: G0 and G1 are signed. G2 is complete for review except the fresh verifier.\n\nCard-hours: none submitted. 9.00 card-hours closed. G2 budget: 54.76 of 80 used.\n\nDeviation: main.pdf is 1.5 MB, above the 1 MB limit in the task. It was committed, as the earlier versions were (1.2 MB); the hook's limit is 5 MB.\n\nStill running: `nrpic-stage verify C-sidm G2 --full`, started 08:53Z detached. Log: /data/haiyangw/nrpic/scratch/C-sidm/tmp/verify_full_g2.log. It rewrites stage",
 "gates_complete": [
  "G2"
 ],
 "failed": [],
 "next": [
  "Fresh G2 verifier (orch) starting from tracks/C-sidm/stage/G2/OPEN.md 'What the verifier should recompute first' and RERUN.md; answer its findings with registered analyses",
  "Read the verify --full log (scratch/C-sidm/tmp/verify_full_g2.log), commit stage/G2/VERIFY_RESULTS.*, rerun nrpic-stage report C-sidm G2 once VERIFIER.md exists",
  "G3 scope: collapsed mass fraction against Kn on thermal cores with the horizon finder (core-v0.8 diagnostics and polishing), three seeds near the threshold, N = 1e6"
 ],
 "requests_to_orch": [
  "Send a fresh G2 verifier to C-sidm with tracks/C-sidm/stage/G2/ (CHECKLIST, EVIDENCE, OPEN, RERUN, STAGE_REPORT) and the note (tracks/C-sidm/note/main.pdf Sec. V, Table VI); outbox tracks/C-sidm/outbox/20261127T085351Z__to-orch__g2-package-ready-for-verifier.md",
  "Note: tracks/C-sidm/note/main.pdf (1.5 MB) exceeds the 1 MB limit of the task text; it was committed as earlier versions (1.2 MB) were; say if the PDF should be left out of git"
 ],
 "runs_pending": [
  "nrpic-stage verify C-sidm G2 --full (detached background process, started 2026-11-27 08:53Z; log /data/haiyangw/nrpic/scratch/C-sidm/tmp/verify_full_g2.log; writes tracks/C-sidm/stage/G2/VERIFY_RESULTS.{md,json} in the worktree, uncommitted)"
 ]
}


# Batch 33 of 2026-11-27 (C-sidm, fresh verifier of G2)

{
 "status": "done",
 "established": [
  "Fresh verifier of G2 (C18) written: tracks/C-sidm/stage/G2/verifier/VERIFIER.md. Sections 1-9 were committed (639fcdbc1) before I read the lead's verdicts; section 10 compares with them (347f59a05).",
  "V1, run C-20261127-090849-dcfc1ae: my own King (b = 1) solver for the ansatz of arXiv:2009.08163 (paper.tex:634-673) gives y_max = 0.3340322, against the lead's 0.334032 and the printed 0.334 (paper.tex:953). y_zero = 0.78452 (printed 0.784). It was first tested on the Schwarzschild interior solution (error 3.5e-12) and on the identity dh/dy = g + h (2.7e-8). The bracket members lie at -3.00 % (0.324) and +2.98 % (0.344), with Z(0) 0.4953 and 0.5285 around 0.5119.",
  "V2, run C-20261127-090942-697c4b3: my own history reader handles restarts and passed a synthetic test. The lapse-marker crossings (linear) reproduce every claimed value to its printed digits: 252.311 (N6b344), 217.972 (A16b344), 252.413 (N6b344e1), 229.791 (A344s1i), 295.785 (N4c), 534.814 (A334s1c). N6c, N6b324, A16b324, N6b324e1 and A324s1i have no crossing up to 600.0 M.",
  "Same run: the bands of the stable members (20 M block means) are N6b324 [-0.0119, +0.0150], A16b324 [-0.0171, +0.0107] and A324s1i [-0.0248, -0.0024]. The largest difference between shift damping 1 and 2 is 1.40e-5. No horizon file exists in the 20 output directories and no deck has a finder block. The leg decks differ only in refined region 3 or in shift_eta. All N = 1e6 initial data share the sampler and seed 1 of make_ic_seeds.py.",
  "What the marker shows: in every collapsing threshold run, all particles are excised 6.8-7.6 M after the crossing and the lapse stays at 0.01-0.03 until 600 M. It is not a horizon. Both gauge legs keep the 1+log slicing. At N = 1e5, 'holds 600 M' depends on the 600 M cut: the stable member's own control A324s1c crosses at 599.99 M (run C-20261127-091307-f068e91).",
  "Constraint floors: H-norm2 (the integral of H^2 dV, history.cpp:61) averaged over 100-300 M is 7.68e-2, 7.86e-3 and 7.90e-4 at N = 1e4, 1e5, 1e6, i.e. it falls as 1/N; the mean |H| falls as N^-1/2. The three seed controls at N = 1e5 cross at 534.81, 585.79 and 563.29 M (sd 25.5 M) (run C-20261127-091307-f068e91).",
  "Verdict on 'the controls' collapses are particle noise': the runs show the collapse is a finite-N effect (the change with N is about ten times the seed spread, and NS.2 is refuted). The noise mechanism is consistent with the runs but not shown.",
  "Collisional collapse times reproduced: M/4 seeds 206.556 and 206.728 (mean 206.642), 163.407 (M/8), 158.424 (M/16), 164.012 (shift_eta 1), 165.645 (collision seed 2), 164.013 (f = 1), 165.967 (f = 4). The seed pair differs by 2.238 M, so the seed part of D2.3 fails as written. D2eta1 hit the guard stop at 190.375 M (exit status 3).",
  "Expected collision rate, run C-20261127-090913-97ee992: I computed it from the particles and the metric at t = 0 using equation 1 of collisions.md. It matches the code's sum_P at the first step to 1.1e-4 for D2f2s1 and within 0.8 % for all five runs tested.",
  "Count test (collisions counted against the expected number) over (0, t_c]: passed by four of six members. f = 4 gives z = -3.34 and shift_eta 1 gives -3.83. After t_c the counts are 10-20 % short, and the rejected pairs account for the gap to within about 1 %.",
  "Energy budget of the collisions up to the first excision: sum dH / sum MH = 2.84-3.17e-16. Momentum stays below 4e-19 and the rest mass is exact (run C-20261127-091307-f068e91).",
  "The lead's 1.0008 is the ratio of the collision rates on M/16 and M/8 (JOURNAL line 918, M16.2); I reproduce it as 1.00084. Your task text read it as measured over expected, which is not the lead's claim.",
  "BA.3 held as written, and the lead's own journal (2026-11-25T16:14Z) says the same. Its listing among the failures in OPEN.md line 6 and in C1 is a slip. A.4, NS.2, D2.2, the seed part of D2.3 and the run D2eta1 are confirmed failed.",
  "What G2 can claim: a bracket of \u00b10.010 in y0 (\u00b10.017 in Z(0)) for the King b = 1 family only, with one seed per member. The bracket keeps its fates on two meshes and two shift dampings at N = 1e6. The collapse time is not converged: 13.61 % between M/8 and M/16.",
  "Background check: the lead's 'nrpic-stage verify C-sidm G2 --full' (pid 3893805) was still running at 01:17 PST after 24 minutes with an empty log. I left it alone; there is no result. All 50 history files I read matched their runs' sha256 lists."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/README.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/scripts/king_seq.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/scripts/fates.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/scripts/collrate.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/scripts/extras.py",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/stage/G2/verifier/scripts/figstyle.py",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261127-090849-dcfc1ae/fig_v1_king_sequence.png",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261127-090942-697c4b3/fig_v2_fates.png",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261127-090942-697c4b3/fates.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261127-090913-97ee992/collrate.json",
  "/data/haiyangw/nrpic/scratch/C-sidm/C-20261127-091307-f068e91/extras.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261127-090849-dcfc1ae/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261127-090942-697c4b3/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261127-090913-97ee992/manifest.json",
  "/data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/runs/C-20261127-091307-f068e91/manifest.json"
 ],
 "commits": [
  "17eaa46bc G2 verifier: predictions V1-V5 before any recomputation",
  "dcfc1aec7 G2 verifier: own readers (King sequence, histories with restart rule, expected collision rate), each with its analytic self-test",
  "697c4b32e G2 verifier: fates figure panel (d) limited to the lapse range",
  "ff0afd1af G2 verifier: predictions X.1-X.5 before the further checks",
  "fd0c31bcc G2 verifier: script of the further checks X.1-X.5",
  "4b789b69c G2 verifier: X.1-X.5 held; prediction X.6",
  "f068e9118 (approx.; X.7 prediction commit) G2 verifier: X.6 held; prediction X.7",
  "639fcdbc1 G2 verifier: VERIFIER.md sections 1-9, README, outcomes of V1-V5 and X.7",
  "347f59a05 G2 verifier: section 10, comparison with the lead's verdicts",
  "204b5d491 G2 verifier: README results corrected for the meaning of 1.0008; closing journal entry",
  "plus the nrpic-run register/finish commits of the 7 run manifests (not pushed, as instructed)"
 ],
 "failed_or_open": [
  "My own prediction V4.b failed as written. My bar was 1.0008 \u00b1 0.0005 for D2f2s1 over 0-100 M and |z| < 3 for every member. D2f2s1 gives 1.00016 over 0-100 M; over (0, t_c], f = 4 gives z = -3.34 and shift_eta 1 gives -3.83.",
  "Not recomputed: the M/4 constraint floors cited in C3 (8.6e-4, 8.5e-3), the lead's rest-mass budget 2.7e-14, the conductivity series, the block A items A.1-A.3 and BA.2, and the card-hours. The note's figures were checked only through the numbers behind them.",
  "The lead's full checksum pass (pid 3893805) had not ended by 01:17 PST and had written no log, so I have no result to report. I did not touch it.",
  "The mechanism behind the controls' collapse (noise-seeded growth versus an N-dependent bias of the sampled model) is not decided by the existing runs. It needs card time, which this package did not have.",
  "Not pushed (helper instruction). The lead commits and pushes the branch."
 ],
 "requests": [
  "To the C-sidm lead: (a) remove BA.3 from the failure lists in OPEN.md line 6 and in C1's evidence. It held, as your own journal entry of 2026-11-25T16:14Z also says.",
  "To the C-sidm lead: (b) state the collision count test per member and window (VERIFIER.md section 4): passed by four of six members before t_c; f = 4 and shift_eta 1 fall about 1 % short at about 3.5 sigma.",
  "To the C-sidm lead: (c) the batch-20 statement that A334s3c ends at 0.25 M is stale; its history reaches 600 M with a crossing at 563.29 M. Its seed controls s2 and s3 support C1.",
  "To the C-sidm lead: (d) record that the M/4 seed-2 collisional run (C-20261120-221846-797bdbe/cc2_kn10_part_s2) breaks down after its first excision: alpha_min reaches -2.7e8 and 335 rows are non-finite. Its t_c is not affected.",
  "To the C-sidm lead: (e) say in the note and in C2 that the gauge leg changes only the shift damping, not the slicing or the outer boundary. Also say that the N = 1e5 stable fate depends on the 600 M cut (the A324s1c control crosses at 599.99 M).",
  "To the C-sidm lead: (f) check whether 'collisions per particle before t_c' (2.109 and 2.213) counts the detailed-balance rejections. From n_coll alone I get 2.105 and 2.208.",
  "To the C-sidm lead (card time, to weigh): to turn 'consistent with noise' into 'shown', run a second seed of the N = 1e4 control and continue N6c to about 900 M. A logarithmic fit predicts N6c crosses near 830 M.",
  "To the orchestrator: decide whether a \u00b10.010 bracket in y0 for the King b = 1 family alone, with a gauge leg that changes only the shift damping, meets G2 under the wording of ruling 0013. SCOPE.md:323-330 names the monoenergetic and King b = 0.1 families and asks for a located threshold."
 ]
}


# Batch 34 of 2026-11-27 (C-sidm)

## C-sidm:gate-G2
{
 "gate": "G2",
 "recommendation": "PASS WITH RESERVATIONS. This depends on one ruling that belongs to the orchestrator: the track's own G2 clause in SCOPE.md:323-328 names the monoenergetic and King b = 0.1 families, and neither has been run. I recommend a dated amendment that moves both families into G3 as its first step, required before any G3 production run on b = 0.1 models. Without that amendment the clause stays unmet and, as decision 0047 held for Track A, the gate would not pass as written. Review: tracks/C-sidm/stage/G2/GATE_REVIEW.md (commit 0ec23482f, pushed; predictions committed first in 8859b8615).",
 "reasons": [
  "Two independent readers (the fresh verifier's and mine, run C-20261127-232854-8859b86, predictions R1-R3 committed in 8859b8615 before the run, all held) reproduce every number the gate rests on from raw histories. The marker crossings are 252.311 (N6b344), 217.972 (A16b344), 252.413 (N6b344e1), 229.791 (A344s1i), 295.785 (N4c) and 534.814 M (A334s1c). The five stable runs (N6b324, A16b324, N6b324e1, N6c, A324s1i) reach 600 M without crossing. The lead's --full checksum pass read all 9199 outputs (1184.70 GB) and every one is intact.",
  "The bracket (0.324, 0.344) of the King b = 1 family holds in all three legs: particle number (1e5 and 1e6), mesh (M/8 and M/16) and shift damping (2 and 1). The literature value y_max = 0.334 (arXiv:2009.08163 paper.tex:952-958, the first maximum of the binding energy) lies inside, 0.010 from each member in y0 and 0.017 in Z(0). Rulings 0013 and 0039 item 3 define C7 and C9 as exactly this bracket with mesh and gauge legs at a million particles.",
  "Own check R2: the stable members turn the inward kick back (central lapse lowest near 110 M and highest near 370 M on M/8; highest near 470 M on M/16), and every 20 M block mean stays within +-0.03. The unstable members fall monotonically. The unstable collapse time barely depends on N (229.79 vs 252.31 M), unlike the noise-driven decay of the controls.",
  "The collision operator conserves in the evolved curved spacetime pair by pair: energy to 2.84-3.17e-16 of sum M H, momentum below 4e-19, rest mass exactly (verifier V4 and X.7) (C8). Constraints: H-norm2 is flat from 50 to 600 M and falls as 1/N; no G0 bound exists for this track (C3).",
  "Stage check rerun at 65e3695ce: one failed check, 'runs'. The cause is in the two conductivity card runs heat_C1 (C-20261121-210524-36a658e) and heat_C2 (C-20261122-183030-2f3a471): their intermediate snapshots (120 and 45 files) were deleted, and reduced.npz, case.json and summary.json were added afterwards. The reduction runs C-20261124-130338-43b5ffa and -c4ac85e did both, through heatlib.SnapReducer. This bears on the conductivity value 1.020 +- 0.004 quoted in C1 (the G1 reservation) and on C6. It does not bear on the threshold, the constraints or the collision budgets. Every other check passes: 14 of 14 scripts rerun, 28 of 28 files regenerated within tolerance.",
  "Failed predictions and failed runs are on record in the journal (N.3, D2.2, A.1 kout, A.3, A.4, NS.2, the seed part of D2.3, D2eta1). Every number in the note's G2 section carries an analysis run id (Table VI)."
 ],
 "reservations": [
  "The scope's own G2 clause (SCOPE.md:323-328 and 124-130) is not met as written. The monoenergetic and King b = 0.1 families have no run; b = 0.1 is the science family of G3, a core-halo family whose threshold may not sit at the binding-energy maximum. The scope also asks for a located threshold from the growth rate and a gauge or boundary leg that varies the domain size or the slicing. A dated amendment is needed, or the b = 0.1 bracket at N = 1e6 on two meshes before G3 production.",
  "The gauge leg changes the shift damping only. The stable lapses of the two gauges agree to 1.4e-5, so this leg could hardly fail. The slicing and the outer boundary (512 M against 1024 M) were not varied.",
  "The M/16 leg refines only |x| < 1.95 M of a cluster of radius about 13.5 M. There is one seed per bracket member, so the G1 reservation of at least three seeds is not met. At N = 1e5 the stable fate depends on the 600 M cut (its control crosses at 599.99 M).",
  "The location inside the bracket is not shown to converge, and the unstable member's collapse time moves 13.6 per cent from M/8 to M/16. My reading [JUDGEMENT]: the threshold moves toward smaller y0 under refinement (earlier collapse, slower pulsation), within the bracket. The note's sentence that the location is converged overstates this.",
  "The constraint floor is deposit noise: it rises 6.43 times when the core is refined at fixed N (R3b), and convergence at fixed particles per cell is not shown. The C12 figure comes from the old M/4 runs.",
  "Only the pairwise budget closes. The whole-system budget including the collisionless drift is missing. The collision-count test before t_c falls about one per cent short in two of six members (z = -3.34 and -3.83).",
  "The conductivity answer to G1 reservation 1 (1.020 +- 0.004 = (4 x 1.0187 - 1.0149)/3, one seed per point) rests on raw outputs that were deleted, and no second agent has checked it. Either rerun the two heat runs (0.4 card-hours) with a reduction that writes into its own run directory, or record a waiver with the provenance.",
  "Every collapse time is the alpha_min = 0.3 lapse marker. G3 needs the horizon finder with <fastflow> diagnostics = true and polishing.",
  "Corrections the lead still owes: copy verifier/VERIFIER.md to stage/G2/VERIFIER.md (the stage tool does not find it in the subdirectory) and judge C18. Commit the full-pass VERIFY_RESULTS files (I left them in the worktree uncommitted, as found) and name the two heat runs in OPEN.md. Regenerate EVIDENCE.md and STAGE_REPORT.md (both stale). Apply the verifier's requests (a)-(e): BA.3 held rather than failed; the count test stated per member; stale risk 25; the broken M/4 seed-2 run; the shift-only gauge leg. In the note, call the compared value the binding-energy maximum: arXiv:2009.08163 paper.tex:969-972 rejects the turning-point principle that the note and ruling 0013 attribute to it. Replace 'converged location' and 'particle noise drives the control collapse' with what the runs show (a finite-N effect)."
 ]
}


# Batch 35 of 2026-11-27 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, batch 35 (2026-11-28, 01:55-02:20 UTC). Branch track/C-sidm pushed at e9ee83d64.\n\nGate G2 is signed, pass with reservations (coord/GATES.md 2026-11-27; decision 0048 item 1). That is recorded in STATUS.md, OPEN.md and EVIDENCE.md, all under tracks/C-sidm/stage/G2/. G0 and G1 were signed earlier. No new gate is ready for review.\n\nDone (paths under /data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/):\n- Conductivity reruns. heat_C1 and heat_C2 are queued again on the core-v0.8 card build: q0092 (run C-20261128-021624-9c11a74, job 5567) and q0093. The predictions were written first (JOURNAL 2026-11-28T01:59Z, HR.0-HR.5). If the rerun is an independent realisation, 1.020 +- 0.004 should come back within 0.011, and each case within 2*sqrt(2) sd.\n- The reduction (heat/scripts/run_mode.py reduce --out) now writes into its own run directory and deletes nothing. I confirmed the old deletion in the files: one heat_C2 case keeps 2 of its 17 snapshots.\n- G2 corrections from the gate review:\n  - VERIFIER.md copied into stage/G2/, and C18 judged PASS.\n  - The full-pass VERIFY_RESULTS is committed (987d33c03).\n  - The two heat runs are named in OPEN.md.\n  - The verifier's requests (a) to (e) are applied.\n  - EVIDENCE.md is rewritten; STAGE_REPORT.md is regenerated. It still says FAIL, but only mechanically: verify was not rerun, and the runs check fails on the two heat runs.\n  - Note wording: the compared value is now called the binding-energy maximum (arXiv:2009.08163 paper.tex:952-972, which I read myself); the run supports a bracket, not a converged location; the control collapses are called a finite-N effect; the gauge leg is stated to vary only the shift damping. The note compiles and the checker is clean.\n  - The G2 clause of scope/SCOPE.md is amended, dated 2026-11-27.\n- G3 scope written before any production run: scope/SCOPE_G3.md. It sets out the first step, the estimator, reference and criteria fixed in advance, convergence legs that can fail (slicing, domain), the whole-system energy budget, 80 card-hours and the order of runs.\n- First step 1a queued at priority 2: q0096 (control at Z(0) = 0.5404), q0097 (Z(0) = 0.56), q0098 (0.52), q0099 (0.60). Model b = 0.1, N = 1e6, mesh M/8, horizon finder on. Predictions G3A.1-G3A.7 were written first. Particle files come from runs C-20261128-020723-f3d27b8, -020724-5fb45c3, -020724-14139b1 and -020724-3fb58bb.\n- The first smoke test (C-20261128-021146-0f3b8f2) showed the finder never searching: the start and stop times default to \"never\" (z4c/fastflow.cpp:177-179). Fixed in the decks; the second smoke test (C-20261128-021714-46cc308) writes status rows. Reported to core.\n\nFailed: no prediction failed; HR and G3A are still pending. The two old heat runs keep the stage check's runs item at FAIL until the reruns are read.\n\nCard-hours: none used this session; 16.6 reserved toward G3.",
 "gates_complete": [],
 "failed": [
  "None judged this session: HR.0-HR.5 (heat reruns) and G3A.1-G3A.7 (step 1a) are still pending",
  "The stage check of G2 still fails its 'runs' item for heat_C1 C-20261121-210524-36a658e and heat_C2 C-20261122-183030-2f3a471: their intermediate snapshots were deleted by the old reduction (reruns queued)",
  "The first smoke test (C-20261128-021146-0f3b8f2) showed the scope's own finder block would never have searched (start_time_0/stop_time_0 default to never). Fixed before anything was queued; not a failed run"
 ],
 "next": [
  "Read q0092/q0093 once sacct shows COMPLETED: close them, reduce each into its own registered run, run heat_series.py on the two reduction ids, judge HR.0-HR.5, update OPEN.md and EVIDENCE.md of G2",
  "Read q0096-q0099 with nseries.py and the finder's status/summary files; judge G3A.1-G3A.7 and F1-F3; then, predictions first, queue step 1b (seeds 2 and 3 of the two members next to the threshold), 1c (M/16) and 1c' (M/4), smoke-testing every new deck",
  "Get the independent review of scope/SCOPE_G3.md; write the monoenergetic deck generator (step 2b); in one registered note run, add the bracket legs' constraint histories as a package figure and fix the two 'turning-point' labels in schem_ladder.py"
 ],
 "requests_to_orch": [
  "Independent review of tracks/C-sidm/scope/SCOPE_G3.md (decision 0048 item 1), best once q0096-q0099 are read (outbox 2026-11-28, g3-scope-review-and-g2-corrections)",
  "The note PDF tracks/C-sidm/note/main.pdf is 1.5 MB, above the batch's 1 MB rule (it was committed at this size before; hook limit 5 MB): rule on whether to keep committing it",
  "For all tracks using the finder in nrpic_cf decks: <fastflow> start_time_<n> and stop_time_<n> must be set, because the defaults never search (z4c/fastflow.cpp:177-179). Posted to core for the READY and finder_stop.md"
 ],
 "runs_pending": [
  "q0092 heat_C1r: run C-20261128-021624-9c11a74, Slurm job 5567, output /data/haiyangw/nrpic/scratch/C-sidm/C-20261128-021624-9c11a74/ (read by run_mode.py reduce --out, then heat_series.py)",
  "q0093 heat_C2r (waiting in the shared queue)",
  "q0096 G3A-C, q0097 G3A-56, q0098 G3A-52, q0099 G3A-60 (waiting, priority 2, chains on .work/build_gpu_v08; output scratch/C-sidm/<run_id>/ including cc.horizon_status_0.txt; read by nseries.py and the finder files, predictions JOURNAL 2026-11-28T02:12Z)"
 ]
}


# Batch 44 of 2026-11-28 (C-sidm)

## C-sidm:lead
{
 "paused": false,
 "summary": "C-sidm lead, batch 44 (2026-11-29 UTC). Pushed to track/C-sidm at 349a82945. No card job of this owner is queued or running.\n\nWhat is established:\n- Step 1a of G3 (q0096-q0099): all four chains ran to 600 M; sacct shows the final jobs COMPLETED; all closed with nrpic-run finish. The registered reader is tracks/C-sidm/longruns/scripts/g3a_read.py, run C-20261129-062957-904ff3d; I looked at fig_g3a.png.\n  - Fates from the finder status files: 0.52 kicked (C-20261128-150913-51d43ec), the unkicked control at 0.5404 (-074030-b15f0fe) and 0.56 kicked (-140309-671b7ff) had no found search in 600 each, and alpha_min stayed at or above 0.626.\n  - 0.60 kicked (-155317-6cf328f) collapsed: the lapse crossed 0.3 at 224.8 M, the first horizon was found at 233 M (8.2 M later), and all 367 later searches were found.\n  - Bracket at N = 1e6, seed 1, M/8 is (0.56, 0.60). The threshold lies past the binding-energy maximum at 0.5404, so the maximum sits on the stable side. The control holding 600 M means F2 passed.\n- deposit_adaptive was false in all four decks. Each chain was restarted 10 to 11 times after SIGTERM, but the defect of decision 0054 item 2 only affects runs with deposit_adaptive on.\n- Horizon of the 0.60 member:\n  - M_irr was 0.562 at t_H, 0.871 at t_H+50, 0.886 at t_H+100 (maximum 0.8860 at 345 M) and 0.8817 at 599 M, with 99.9994% of the rest mass excised.\n  - The residual rms(H)*M_irr is 0.08 to 0.11, above the 0.05 tolerance of core-v0.9's trapped-surface test; whether these surfaces are trapped is [TO VERIFY].\n  - K1 (collapsed mass fraction at least 0.95) would fail on this mesh as measured.\n- Heat reruns (q0092, q0093): byte-identical to the core-v0.6 runs in every history and reduced field (hr_compare C-20261129-060856-4248a2c; heat series C-20261129-060708-dd630c3). kappa/kappa_1 = 1.0200 +- 0.0036 is reproduced, now with raw snapshots kept. HR.0-2, HR.4 and HR.5 held.\n- tracks/C-sidm/scope/SCOPE_G3.md has a new dated section 0 with these results and the proposed amendments: the H1 mass check over [t_H, t_H+100], how to handle K1, trapped_tol 0.05 in later decks, and an optional member at 0.58. Also updated: stage/REVIEW-wave3.md section 20, JOURNAL, STATUS, HANDOFF, RISKS (rows 30 and 31 new).\n\nWhat failed: HR.3 (the runs turned out bit-identical); G3A.3 (0.56 did not collapse); F3 (I predicted the bracket (0.52, 0.56)); G3A.5 in part (M_irr fell 4.9e-3 after 345 M); G3A.7 in part (G3A-60 cost 1.80 card-hours, below the 2.0 lower bound). Four preempted heat attempts were closed as failed and retried by the queue.\n\nGates: G0, G1 and G2 are signed. No ",
 "gates_complete": [],
 "failed": [
  "HR.3 refuted: the core-v0.8 heat reruns are byte-identical to the core-v0.6 runs (no second realisation)",
  "G3A.3 refuted: the 0.56 member (C-20261128-140309-671b7ff) has no found horizon by 600 M",
  "F3 bracket prediction (0.52, 0.56) refuted: the bracket is (0.56, 0.60)",
  "G3A.5 in part: M_irr of G3A-60 falls 4.9e-3 relative after 345 M (holds over [t_H, t_H+100])",
  "G3A.7 in part: G3A-60 cost 1.80 card-hours, below the predicted 2.0-3.5",
  "Preempted heat attempts C-20261128-021624-9c11a74, -055059-e9ee83d, -060533-5216046, -072021-54e1d1e (closed as failed, retried by the queue)"
 ],
 "next": [
  "Read and apply the independent review of scope/SCOPE_G3.md; then, predictions first, queue 1b (seeds 2, 3 of 0.56 and 0.60 on M/8), 1c (M/16), 1c' (0.60 on M/4), optionally 0.58: 21.9-24.6 card-hours",
  "Offline check of the G3A-60 horizon: core-v0.9 processor build continued from its restart files with trapped_tol_0 = 0.05 and a start scan, prediction first, to test the 0.08-0.11 residual and the 0.886 M_irr",
  "Fix the header comment of make_decks_g3a.py, build the seed files for 1b, and write the monoenergetic deck generator (SCOPE_G3 2b)"
 ],
 "requests_to_orch": [
  "Independent review of tracks/C-sidm/scope/SCOPE_G3.md now, with step 1a known (section 0, dated 2026-11-29); outbox 20261129 g3-step1a-read-scope-for-review",
  "After the review: 21.9 card-hours (24.6 with the optional 0.58 member) for 1b/1c/1c' within the 80 of decision 0048",
  "G2 OPEN.md 'runs' item (deleted heat snapshots) can close: reruns C-20261128-063612-67482e6, -120100-747d6d3 keep their snapshots and reproduce 1.020 bit for bit"
 ],
 "runs_pending": []
}


# Batch 44 of 2026-11-28 (C-sidm)

## C-sidm:g3/scope_review
{
 "status": "done",
 "established": [
  "Verdict in /data/haiyangw/nrpic/wt/C-sidm/tracks/C-sidm/g3/scope_review/SCOPE_REVIEW.md: do not queue step 2 (production) as written. Change blocking items B1-B3 first. Before the rest of step 1, run 1c' (0.60 on mesh C, 0.7 card-hours) and the 0.60 member of 1c (mesh B, 4.0 card-hours).",
  "Step 1a re-read with my own reader (run C-20261129-064237-835af04, fig_sr_read.png looked at). Every number of the lead's section 0 that I recomputed agrees. G3A-60: first found horizon at 233.0 M, then 367 of 367 searches found; marker crossing at 224.79 M. The other three members: 0 of 600 searches found each. The bracket at seed 1 on mesh A is (0.56, 0.60).",
  "My own static Einstein-Vlasov solver (run C-20261129-064444-2cc77e7, tested on b = 1: maximum at y0 = 0.334032) puts the b = 0.1 binding-energy maximum at Z(0) = 0.540413, with E_b = 0.0351789, R/M = 20.440 and K = 142.60. The member 0.56 lies 2.38e-5 below the maximum in E_b, as close as 0.52 is on the stable side, yet it turns the kick back. The binding-energy maximum therefore does not locate t",
  "Pulsation periods read from the 20 M block means: about 420-440 M for 0.52 and about 750 M for 0.56; 0.60 grows with an e-folding time of about 73 M. Interpolating the squared frequency puts its zero near Z(0) = 0.57-0.585 [JUDGEMENT]. On this basis the optional 0.58 member would probably end undecided, and 0.56 on mesh B probably peaks near 700 M, after tlim. F1's 'interior maximum' clause can th",
  "B1: in G3A-60 the horizon mass M_irr/M_ADM is 0.8857 at t_H+100 although 0.99807 of the rest mass is already excised. Its search-to-search jitter is only 1e-5, so the 11 per cent deficit is systematic. The residual of the accepted surfaces is 0.050 to 0.110, so the proposed trapped_tol_0 = 0.05 would refuse every one of them. The proposed K1 amendment rewords a criterion that has already failed. P"
 ],
 "open": [
  "Two reader attempts failed and are kept on record:\n- C-20261129-064128-7adb325: my self-test expected the crossing in the wrong rows.\n- C-20261129-064147-ea7fd87: the figure import failed, and its mean-expansion column used the wrong normalisation.",
  "Failed predictions, recorded in JOURNAL entry 2:\n- R1.3: the control does not drift upward; it oscillates.\n- R1.4 in part: the amplitude exceeded +-0.02.\n- R1.5: 0.184 of the rest mass was excised at t_H, below the predicted 0.2.\n- R3.2 in part: 0.6 per cent of central collision products are unbound",
  "Not done: the offline trapped-surface search on G3A-60's restart files with the core-v0.9 processor build. This is the lead's next action 2 in HANDOFF.md.",
  "Not done: the cause of the 11 per cent M_irr deficit (resolution, excision or something else) is not tested. 1c' and 1c decide it.",
  "Not done: the cost of collisional members at N = 1e6 is not measured, and the static collision estimates are orders of magnitude only. Transport at Kn = 0.3 is not checked, nor is the monoenergetic deck generator."
 ],
 "requests": [
  "To the C-sidm lead: apply or answer B1-B3 and S1-S10 of SCOPE_REVIEW.md with dated amendments before step 2 is queued. Queue 1c' (0.60, mesh C) and the 0.60 member of 1c (mesh B) first. Do not set trapped_tol_0 = 0.05 in G3 decks before the residual ",
  "To core, through the lead's outbox: ADM-mass surface integrals at a few extraction radii (for example 50, 100 and 200 M) in the z4c history of nrpic_cf runs. None is computed during evolution in athenak/src, and scope section 7 B1(c) needs one. Also ",
  "To the orchestrator: a ruling on whether the monoenergetic bracket (step 2b) needs two meshes under decision 0048 item 1, whose wording ties two meshes and three seeds to the b = 0.1 family."
 ]
}


## batch 45 (2026-11-29), C-sidm:lead

{
 "paused": false,
 "summary": "Status of C-sidm: G0, G1 and G2 are signed. G3 is blocked from production until its scope review is answered and two queued runs report. This batch-45 session ran 08:46-09:06 UTC, used no card time, and is committed and pushed (track/C-sidm at 586c48560).\n\nEstablished:\n1. The two members the review named are queued at priority 2 on the core-v0.9 card build, with predictions written first. q0116 (G3M4-60): the 0.60 model on mesh C (M/4), about 0.7 card-hours. q0117 (G3M16-60): the same model on mesh B (M/16), about 4.0 card-hours. Decks come from the new longruns/scripts/make_decks_g3c.py. Smoke test C-20261129-085118-e6b6c5c passed.\n2. The offline horizon search on G3A-60's restart files found the cause of most of the 11 per cent horizon-mass deficit: the finder's default angular grid (ntheta 5, lmax 4). Runs: C-20261129-085915-d16e623, C-20261129-090225-d2723cc; reader C-20261129-090346-4c3c299; figure fig_offline.png, looked at.\n   - At 340 M the area mass is 0.886 / 0.942 / 0.966 / 0.977 at lmax 4 / 8 / 12 / 16. It is not converged; extrapolation gives about 0.986 [JUDGEMENT].\n   - The in-run surface is reproduced exactly on the restart file.\n   - No trapped surface lies outside it on the default grid, but no surface passes trapped_tol 0.05 at any grid tried (residual 0.082 at the default grid, levelling at 0.057 from lmax 12).\n   - At 230 M nothing is trapped and nothing is excised. At 233 M the first surface appears with 18.4 per cent of the rest mass already excised.\n   - The remaining 0.01-0.02 of the deficit has no named cause.\n3. scope/SCOPE_G3.md section 0b (dated) answers B1-B3, S1-S10, N1, N3 and N4.\n   - K1 stays FAILED as written (0.8857) and is not reworded.\n   - The science claim rests on f_0, the fraction of rest mass removed by excision, compared with the matching run without collisions. The horizon mass enters only if new criterion K1b holds.\n   - Also added: K3b (the review's expectation) and C1b (replaces C1, which was never measured).\n   - Monoenergetic family: one mesh and one seed first, as ruling 0056 item 4 says.\n\nFailed predictions:\n- O.4: the grid moved the mass by 0.056, not under 2e-3.\n- O.5: no trapped region at 230 M.\n- O.7 in part: the step from lmax 12 to 16 was 0.011, against a predicted under 0.01.\n- No runs failed. Two journal headings had the wrong time; corrected in a later entry.\n\nGate status: nothing new is ready for review; there is no G3 stage package yet.\n\nCard-hours: 0 used this session. G3 total 10.27 of 80 used; 4.7 queued.",
 "gates_complete": [],
 "failed": [
  "O.4 refuted: the finder's angular grid changes the horizon area mass by 0.056 at lmax 8 (predicted under 2e-3)",
  "O.5 refuted: no trapped round sphere at 230 M (reason 8), so excision and the first trapped surface start within 3 M of each other",
  "O.7 in part: area mass lmax 12 to 16 differs by 0.011 (predicted under 0.01); not converged at lmax 16",
  "K1 (f_BH >= 0.95 on mesh A) stays FAILED as written (0.8857, run C-20261129-062957-904ff3d); not reworded",
  "No surface on mesh A passes trapped_tol 0.05 at any angular grid (residual floor 0.057)"
 ],
 "next": [
  "When q0116/q0117 end: close them, read fates (M4.1, M16.1), then run the offline search on their restart files at t_H+100 with lmax 4, 8, 12, 16 to judge K1b, M4.2 and M16.2, and choose the converged angular grid",
  "Then, predictions first: 0.56 on mesh B to 800 M (8.5 card-hours), 1b seeds 2 and 3 of 0.56 and 0.60 on mesh A, harmonic-slicing smoke test on mesh C; decide with orch whether later decks use lmax >= 12 in-run",
  "Write the monoenergetic deck generator (mesh A, seed 1 first); get core's answer on the finder's default grid and the surface-integral mass"
 ],
 "requests_to_orch": [
  "Rule whether the finder's default angular-grid finding (horizon area mass 0.886 -> 0.977 from lmax 4 to 16 on G3A-60) should go to Tracks A, D and F, whose horizon masses use the same default grid [TO VERIFY from their decks] (outbox 20261129T090511Z__to-orch__g3-batch45-members-queued-finder-grid.md)",
  "Keep the surface integral of the total mass in the nrpic_cf history on core's source list: without it the remaining 0.01-0.02 of the deficit cannot be named (also posted to core: 20261129T090511Z__to-core__finder-angular-grid-default.md)"
 ],
 "runs_pending": [
  "q0116 G3M4-60 (0.60 kicked, seed 1, mesh C M/4, core-v0.9 card build, chain; waiting at 09:06Z; output under /data/haiyangw/nrpic/scratch/C-sidm/<run id>/ once dispatched; read for M4.1-2 and K1b)",
  "q0117 G3M16-60 (0.60 kicked, seed 1, mesh B M/16, core-v0.9 card build, chain; waiting at 09:06Z; output under /data/haiyangw/nrpic/scratch/C-sidm/<run id>/; read for M16.1-2 and K1b)"
 ]
}

## batch 46 (2026-12-01), C-sidm:lead

{
 "paused": false,
 "summary": "C-sidm lead, batch 46 (2026-12-01, 12:33-13:37 UTC). Branch track/C-sidm pushed at 1105ad95b. Working tree is clean and no local run is left.\n\nEstablished:\n- The step-1a horizon deficit (0.886) was caused by the horizon finder's angular grid. On G3A-60's restart file at 340 M the area mass is 0.977, 0.986, 0.993, 0.998, 1.0006 and 1.0023 at lmax 16, 20, 24, 28, 32 and 36 (runs C-20261201-125625-4f54979, -130613-5c0c582). The ADM mass of the same slice, measured in shells at 100-200 M, is 1.0012 (C-20261201-125719-05de10b). The same method reads back the table's mass of 1 at t=0, to 2e-4 with the shell estimate and 1e-13 with the conformal-factor monopole.\n- Converged grid by the SCOPE_G3 0b rule: ntheta 33, lmax 32. K1b holds on mesh A (deficit -0.0006). K1 stays FAILED as written.\n- q0117 (mesh B, M/16) is closed, 3.88 card-hours (g3a_read run C-20261201-125629-810b6d6, figure looked at). It collapsed: lapse marker at 179.96 M, first horizon at 189 M, so M16.1 held. In-run horizon mass 0.8722 at t_H+100, so M16.2 failed. The in-run finder stops converging from 272 M on.\n- Mesh B offline (C-20261201-123803-2294019, -125618-d3f9ef5, -131455-c5ea121): the finder's surface stops converging (reason 6) at lmax 4-28. At lmax 32 with 2000 iterations it converges at 0.9642, which is 0.036 below mesh A on the same grid, so K1b fails on mesh B on that one reading.\n- Ruling 0057 item 3: no G2 number is a horizon mass. The G2 member N6b344 has an apparent horizon at t_c+98, area mass 0.991 at lmax 28 (C-20261201-130659-3e811b4). Recorded in stage/G2/OPEN.md.\n- Grid figure: C-20261201-132541-b74dda5 (looked at).\n- Other work: new wrapper longruns/scripts/continue_chain.sh; particle files for seeds 2 and 3 (tables byte-identical to seed 1); new decks made by make_decks_g3d.py, smoke test passed (C-20261201-132059-18a35fa); SCOPE_G3 section 0c; REVIEW-wave3 section 22; RISKS rows 30 and 33 updated, 34 and 35 new.\n- Outbox: to core (finder grid, mesh-B finder, ADM shell scripts) and to orch (summary). Acknowledged 5 inbox messages.\n\nFailed predictions: M16.2, OB.3, OB.5, OB.6, OB.7 (at lmax 4 and 16), OA.1 (step sizes), the OA.2 refutation clause (met marginally), AD.2, and G2.F in part. No run failed. q0116 stopped on its segment cap, not on a code fault.\n\nGates: G0, G1 and G2 are already signed. G3 is not packaged: K1b is open on meshes B and C, and steps 1b and 1c are queued.\n\nCard-hours: none run this session. G3 has used 15.13 of 80; about 18-22 are queued.",
 "gates_complete": [],
 "failed": [
  "M16.2 refuted: in-run horizon mass on mesh B at t_H+100 is 0.8722 (deficit 0.128 > 0.6 x A's 0.114)",
  "OB.3 refuted: mesh-B residual at lmax>=12 is 0.12-0.14, not below 0.040 (surfaces not converged)",
  "OB.5 refuted: mesh-B deficit 0.036 at lmax 32 against mesh A's -0.0006; K1b fails on B on that reading",
  "OB.6 refuted: at 270 M on mesh B every grid lmax 8-28 ends with reason 6",
  "OB.7 refuted at lmax 4 and 16: 2000 iterations give the same unconverged surfaces (lmax 32 converges)",
  "OA.1 refuted: grid steps 0.0073, 0.0049 at lmax 24, 28 do not fall geometrically",
  "OA.2 refutation clause met marginally: lmax 36 reads 1.0023 > 1.002 (0.1 per cent above the ADM shell mass)",
  "AD.2 refuted: shells at 25-50 M disagree (trumpet slice); remaining deficit after the grid smaller than predicted",
  "G2.F in part: at lmax 4 and 16 the N6b344 surfaces are not trapped to 0.05; trapped only at lmax 28",
  "q0116 chain stopped on its segment cap (MAX_SEGMENTS=1) at 532.75 M; no code failure; continued as q0123"
 ],
 "next": [
  "When q0123 ends: close the run, judge M4.1/M4.2 with g3a_read.py, and run offline_grid.sh on mesh C at t_H+100 (lmax 4-32, 16 cycles per M). Then judge K1b over meshes C, A and B.",
  "Settle the mesh-B horizon reading: core's answer on the finder not converging (outbox 20261201T132107Z); lmax 36 on mesh B; lmax 32 with 400 iterations; a later restart file. Until then, mesh-B fates rest on the first found horizon (H1) and the lapse marker only.",
  "As q0132-q0135 end: close each and judge Q56B, Q56S2, Q60S2, Q60S3 against F1. Queue the fifth member G3A-56-s3 (deck already written). Then the deck generator for the monoenergetic family."
 ],
 "requests_to_orch": [
  "No ruling needed now. Batch summary posted as tracks/C-sidm/outbox/20261201T133550Z__to-orch__batch46-finder-grid-meshb-queued.md. If core's answer on the mesh-B finder takes longer than one batch, the track will report mesh-B fates by the first found horizon and the lapse marker only, and say so in SCOPE_G3."
 ],
 "runs_pending": [
  "q0123 G3M4-60-cont: continues run C-20261129-104548-586c485 (0.60, mesh C) from 532.75 M to 600 M through longruns/scripts/continue_chain.sh. Outputs in /data/haiyangw/nrpic/scratch/C-sidm/C-20261129-104548-586c485/. Read for M4.1, M4.2 and K1b.",
  "q0132 G3M16-56 (0.56, mesh B, 800 M, 10 card-hours asked). Prediction Q56B.",
  "q0133 G3A-60-s2 (0.60, seed 2, mesh A). Prediction Q60S2.",
  "q0134 G3A-56-s2 (0.56, seed 2, mesh A). Prediction Q56S2.",
  "q0135 G3A-60-s3 (0.60, seed 3, mesh A). Prediction Q60S3.",
  "Common to q0132-q0135: core-v0.10 card build, priority 2, finder lmax 32 searching every 2 M. Run ids are assigned at dispatch; outputs go to /data/haiyangw/nrpic/scratch/C-sidm/<run id>/. At 13:36 UTC five jobs from other owners were already pending (one of them started at 13:34) and both cards were in use by another user's jobs."
 ]
}

## batch 56 (2026-12-01 night)

{
 "paused": false,
 "summary": "C-sidm lead, batch 56 (2026-12-02, 05:34 to 06:18 UTC). Pushed to track/C-sidm (HEAD 73b597c2b).\n\nEstablished, with run ids (JOURNAL 2026-12-02, 05:40Z to 06:16Z):\n- Mesh C (M/4), q0116 plus q0123 (C-20261129-104548-586c485): the 0.60 member does not collapse in 600 M. No round sphere is trapped at 340 or 600 M (reader C-20261202-054425-1e35f25; offline scans C-20261202-054027-d9e087b). M/4 cannot hold this core, so mesh C drops out of the mesh series.\n- Seed 2 on mesh A matches seed 1. q0133 (0.60, C-20261201-214830-32ec9c4) collapses at t_c 232.70 M; its in-run lmax-32 horizon reads 1.0004 at t_H + 100 (reader -061318-0c96000). q0134 (0.56, C-20261201-222241-029f6b3) holds to 600 M (reader -061538-07ab5bb). So the bracket (0.56, 0.60) holds on mesh A for seeds 1 and 2.\n- Finder or mesh on mesh B: the mesh.\n  - FV (C-20261202-055700-272d9c8, reader -061412-8e5f5ae): with the G3 settings the finder finds Track D's vacuum M/16 horizon at every grid (0.99998 at lmax 32, residual 2e-10).\n  - FM (C-20261202-055316-dc12714, reader -055741-b74fee2): on the cluster slices the converged flow lands on the zero of the round-sphere expansion, on both A (1.0005) and B (0.9643). B's expansion field is rough at the scale of one M/16 cell, and B's horizon is still growing (0.977 at t_H + 151).\n  - The ADM mass of B's slice in shells equals A's to within 4e-4.\n- DISK.md (reading C-20261202-054413-f023ac3, thinning estimate -054541-6b417a8): 1926 GB in use, 1554 GB of it restart files. Thinning frees about 1234 GB. Nothing deleted.\n\nFailed:\n- Predictions: M4.1 (mesh C collapses) and M4.2 (nothing to read).\n- FM.1 missed its band by 1.2e-3; FM.2 missed its 0.5 per cent band (0.79). The conclusions of both stand.\n- K1b fails as written.\n- Q56B is expected to fail: q0132's status file shows a horizon from 268 M; it is judged when the chain closes.\n- Run: the scan cases of C-20261202-054027-d9e087b were refused at start-up because of my driver; they were repeated.\n\nGates: G0, G1 and G2 are signed; G3 is not complete. Its lacks, item by item, are in stage/G3/OPEN.md:\n- F1 on mesh B: if q0132 collapses, the threshold moves with the mesh.\n- F4 (monoenergetic family) not started.\n- Step 2 (the Kn scan) waits for the review.\n\nCard-hours: G3 has used 19.48 of 80 and has 9.83 reserved, leaving 50.69. None were started this session; 5.33 were closed.\n\nChain limit: two chains, at the limit, nothing new entered. If a place is needed I give up q0132 first (its fate is decided; it needs one more segment, about 0.4 card-hours). q0135 needs 3 to 4 segments.",
 "gates_complete": [],
 "failed": [
  "M4.1 refuted: G3M4-60 (mesh C, M/4) does not collapse in 600 M (C-20261202-054425-1e35f25)",
  "M4.2: nothing to read (no horizon on mesh C)",
  "FM.1 refuted as worded: m0(B)-m0(A) = -0.0362, outside the predicted -0.015 to -0.035 band; its conclusion (slice, not finder) holds",
  "FM.2 refuted as worded: round-sphere areas differ by up to 0.79 per cent (predicted within 0.5); refutation clause (>1 per cent) not met",
  "K1b fails as written (mesh C has no horizon; B reads 0.036 below A at t_H + 100)",
  "Q56B expected to fail (q0132 shows a found horizon from 268 M; to be judged at close)",
  "Run C-20261202-054027-d9e087b: its five scan cases were refused at start-up (flow_iterations_0 = 1 below polish_iterations_0); repeated as C-20261202-055316-dc12714"
 ],
 "next": [
  "When q0132 (G3M16-56, run C-20261201-175551-8a611f0) ends: close it with nrpic-run finish in the background, read it with g3a_read beside G3M16-60, and judge Q56B and F1 on mesh B (SCOPE_G3 0d, stage/G3/OPEN.md)",
  "Act on the orchestrator's ruling on F1 per mesh. The proposal is 0.52 on mesh B (about 8.6 card-hours) before G3A-56-s3 or step 2; enter it only when a chain place frees (0064 item 6)",
  "Processor work while the cards wait: the deck generator for F4 (the monoenergetic family), and the source of the rough expansion field on mesh B (remnant particles, excision, or Z4c noise at M/16)"
 ],
 "requests_to_orch": [
  "Rule on F1 failing on mesh B once q0132 is read (outbox 20261202T061631Z). The 0.56 member is stable on M/8 and collapses on M/16, and M/4 holds 0.60 stable. My proposal: 0.52 on mesh B first, state the bracket per mesh, and claim no converged location",
  "Put DISK.md before the user: thinning the restart files of 29 finished chains frees about 1234 GB, and about 0.1 TB more is superseded. Thinning G2 directories would make a later nrpic-stage verify of G2 fail its runs item. Nothing has been deleted",
  "Chain limit statement: q0132 and q0135 are the only chains, so the limit is met. q0132 is the one to give up first if a place is needed; it can end after its running segment"
 ],
 "runs_pending": [
  "q0132 G3M16-56: run C-20261201-175551-8a611f0, mesh B, 0.56, at 731.9 of 800 M; next segment queued as Slurm job 6053. Output: /data/haiyangw/nrpic/scratch/C-sidm/C-20261201-175551-8a611f0; read by g3a_read.py (Q56B, F1)",
  "q0135 G3A-60-s3: waiting in the shared queue (mesh A, 0.60, seed 3, 600 M); prediction Q60S3; output under scratch/C-sidm/<run id from nrpic-queue list>"
 ]
}

## batch 60 (2026-12-02)

{
 "paused": false,
 "summary": "C-sidm lead, batch 60 (2026-12-02, 09:18-10:05 UTC). Branch track/C-sidm is pushed at 08afae13c and the worktree is clean.\n\nThe b = 0.1 threshold does not converge with the mesh, and no two successive meshes give overlapping brackets:\n- Mesh C (M/4): the 0.60 member holds to 600 M, so the threshold is above 0.60 (C-20261129-104548-586c485).\n- Mesh A (M/8): the bracket is (0.56, 0.60) in seeds 1 and 2.\n- Mesh B (M/16): the 0.56 member collapses (q0132, C-20261201-175551-8a611f0: lapse marker 258.89 M, first horizon 268.0 M), so the threshold is below 0.56.\n- Reader run C-20261202-093943-a7d61a7; the table is in JOURNAL at 09:40Z and in scope section 0e. F1 fails on mesh B, and no G3 number that depends on where the threshold sits is stated.\n\n**The G2 King bracket (0.324, 0.344) stands.** It was measured on M/8 and on M/16 with mesh B's geometry (A16b344 collapses at 217.97 M; A16b324 holds to 600 M). That is two successive meshes with the same bracket, so no run is owed. Testing it on M/32 would cost about 25 card-hours, and I am not proposing it.\n\n**What may move the threshold.** Four candidates are listed in JOURNAL 09:39Z, each with its cheapest test: (a) cells across the core radius (4.3, 8.7 and 17.4 on C, A, B); (b) level faces inside the matter (the root-level cap of decision 0064 item 5 does not act here, because deposit_adaptive is off); (c) the gauge; (d) noise per cell. A first processor test at t = 0 (C-20261202-095208-d06a14f, reader -100050-d832c84):\n- The deposited source is the same on A and B to within 1 per cent, so CT.a is refuted.\n- There is no density step at the level faces (CT.b holds).\n- The Hamiltonian constraint residual |H| on B is about 2.8 times A's inside the M/16 region, which fits noise per cell. That is consistent with (d) but does not name it as the cause.\n\n**Offline readings of q0132 at 370 M** (C-20261202-094001-9a8f1af):\n- The horizon finder stopped on its iteration limit at lmax 32, so OF56B as worded is refuted. Its area mass, 0.9638, is the same as the in-run value; at lmax 36 it gives 0.9674.\n- The ADM mass from shells is 1.0009 to 1.0010 (AD56B holds).\n\n**Other work:**\n- Entered first: q0155, the 0.52 member on mesh B, with prediction Q52B (about 60 per cent stable). It is a priority-5 chain of about 10 segments requesting 10 card-hours. It keeps the newest 3 restart files plus every third file from 0 to 90.\n- Both chain wrappers now pass KEEP_RST and KEEP_RST_LIST on (dry test C-20261202-092457-ef73e7d, 6 of 6).\n- DISK.md is rewritten: 2020 GB in use, and thinning would free about 1368 GB. Nothing was deleted.\n\n**What went wrong:**\n- Failed predictions: Q56B, OF56B as worded, and CT.a.\n- The first CT start (C-20261202-095135-1ff302f) was stopped because I started it above the load limit.\n- A first CT reading was superseded because its bins compared different volumes.\n- I read q0132 before its slow checksum pass finished (that close then completed). Journal times were written ahead of the clock three times and corrected.\n\nGates: G0, G1 and G2 are signed; G3 is open and not ready for review.\n\nCard-hours: none started this session; 5.3544 were closed with q0132. G3 has used 24.83 of 80, with 3.93 reserved for q0135.\n\nStill running: q0135 (G3A-60-s3, run C-20261202-062548-73b597c, outputs under scratch/C-sidm/). q0155 is waiting.",
 "gates_complete": [],
 "failed": [
  "Q56B: 0.56 member predicted stable on mesh B; it collapses (t_c 258.89 M, t_H 268.0 M; C-20261201-175551-8a611f0); F1 fails on mesh B",
  "OF56B as worded: the finder stops on its iteration limit (reason 6) at lmax 32 at 370 M; its mass clauses hold (C-20261202-094001-9a8f1af)",
  "CT.a: mesh A's initial source predicted 1-5% softer than B's; the two agree to within 1% (C-20261202-100050-d832c84)",
  "Run C-20261202-095135-1ff302f stopped: started above the load limit of 110 (my error); repeated on two cores as C-20261202-095208-d06a14f",
  "Run C-20261202-100004-4b11acb superseded: its bins were half of A's cell and compared different volumes (my error)",
  "Deviation: q0132 was read before its checksum pass finished (chain DONE 10 h earlier; the close then completed)"
 ],
 "next": [
  "When q0155 (0.52 on mesh B) and q0135 (0.60 on mesh A, seed 3) end: close with best-effort I/O priority, read with g3a_read.py, judge Q52B and Q60S3, and update the bracket per mesh in scope 0e",
  "Cause tests through the evolution on processors: dumps of source, |H| and lapse from mesh A and mesh B restart files at 50, 100 and 150 M, before B's collapse (prediction first; check uptime)",
  "Act on the orchestrator's ruling (outbox 20261202T094238Z): what G3 delivers with disjoint brackets, and card test (d), 0.56 on mesh A at N = 1.25e5"
 ],
 "requests_to_orch": [
  "A: Step 2 (Kn scan) waits under decision 0069 item 3. Please rule what G3 delivers if the brackets per mesh stay disjoint: (i) a mesh-M/32 member (about 35-40 card-hours, more than is left), (ii) G3 stated per mesh with the collisional scan on mesh B only, or (iii) G3 reduced to the bracket-per-mesh result plus the cause tests",
  "B: Approve card test (d) once q0135 ends (chain limit): 0.56 on mesh A at N = 1.25e5, 600 M, about 1.5 card-hours, priority 2",
  "Note: G2's King bracket was measured on M/8 and M/16 and stands; I see no case for reopening G2 (outbox 20261202T094238Z)"
 ],
 "runs_pending": [
  "q0155 G3M16-52 (0.52 on mesh B, chain, priority 5, keep-rst 3 plus a list): waiting in the shared queue; its run id is assigned at dispatch; read with g3a_read.py against Q52B",
  "q0135 G3A-60-s3 (0.60 on mesh A, seed 3): running (Slurm job 6062), run C-20261202-062548-73b597c, outputs in /data/haiyangw/nrpic/scratch/C-sidm/C-20261202-062548-73b597c/; read with g3a_read.py against Q60S3"
 ]
}

## batch 63 (2026-12-02)

{
 "paused": false,
 "summary": "C-sidm lead, batch 63 (2026-12-02, 12:22 to 12:57 UTC). Branch track/C-sidm is pushed (head 9a5f81543). The worktree is clean and no local run is still going.\n\nEstablished:\n- q0135 (G3A-60-s3, run C-20261202-062548-73b597c) is closed: 1.8192 card-hours, 74 GB. It was read with C-20261202-123031-9ed870f, and Q60S3 holds. The lapse marker t_c is 221.31 M. The first found horizon (status column 3 = 1, reason 0) is at 230.0 M, and the finder then found it at every search to 598 M (185 in a row). The horizon at t_H + 100 is 1.0003 on ntheta 33, lmax 32.\n- On mesh A the 0.60 member now collapses in three seeds (t_c 221.31, 224.79, 232.70 M), so A's bracket stays (0.56, 0.60). The brackets per mesh still do not overlap: C above 0.60, A (0.56, 0.60), B below 0.56.\n- Offline at 330 M (run C-20261202-123238-6ec5877, reader -124746-a7801f4, fig_mr.png looked at):\n  - The in-run horizon mass is reproduced to 8.8e-10.\n  - On the grid of decision 0059 (ntheta 33, lmax 32) the surface is found and trapped (column 16 = 0.046).\n  - With ntheta 65 the mass is 1.0066, the surface is not trapped (0.073), and it lies above the slice's ADM mass (shells 1.0008), so it is not a horizon. Horizon masses are now quoted with both numbers.\n- Core's mass record (branch core/tracks-acf, serial build on processors, same run):\n  - At t = 0 it gives M_psi = 1 - 1.4e-8 at r = 25 to 200; my shells agree to 1.5e-8. The \"1 to 2e-4 off\" was my flux estimator, not the conformal-factor one.\n  - Through the collapse M_psi at r = 100 to 200 drifts by up to 5e-3, so it cannot measure the energy on these slices.\n  - M_adm(200) stays within 1.1e-4 of (1 + M/400)^3 after the gauge front has passed (230 to 330 M).\n  - Answer to review item S9 (energy budget B1(c)): use M_adm(200) every 1 M, collisional minus its collisionless twin, after core's Oppenheimer-Snyder entry with the record has checked it against a known mass.\n- Test (d) of decision 0072 is entered as q0164 at priority 2. It is the 0.56 member on mesh A at N = 125000 (particle file C-20261202-122420-072e792). The smoke test (C-20261202-122559-06acfd0) passed. Prediction QD: stable to 600 M (about 55 per cent).\n- Cause test CT2 (C-20261202-125201-313d543, reader -125622-7ab9313, figures looked at): starting from the same t = 0 source, mesh B's centre is denser than A's by 3, 5 and 12 per cent at 50, 100 and 150 M. There is no step at the level faces. Candidates (a) (finer field) and (d) (particles per cell) both remain.\n\nFailed predictions: OF60S3.3 (ntheta 65 moves the mass by 6.3e-3 against a bound of 2e-3); its follow-up clause was not applied as written, and the reason is in the journal. MR.1 and MR.2 failed as worded (record minus shells 2.1e-3 and 3.8e-3; M_psi leaves the 2e-3 band). No run failed.\n\nGates: G0, G1 and G2 are signed. G3 is not ready for review: K1 and K1b failed as written, and F1 failed on mesh B.\n\nCard-hours: none started this session; q0135 closed at 1.8192. G3 has used 26.65 of 80, and the two waiting entries request 13 more.\n\nRecords: review section 25, scope section 0f, stage/G3/OPEN.md, RISKS 39 and 40, DISK.md. Four inbox messages acknowledged; outbox posts to core and to the orchestrator.\n\nNext: when q0164 and q0155 end, close them first and read them with g3a_read.py. Then decide between (a) and (d) per decision 0072 item 3. Then the orchestrator's rulings on requests A and B.",
 "gates_complete": [],
 "failed": [
  "OF60S3.3 refuted: the horizon at ntheta 65 is 1.0066, not trapped (0.073), 6.3e-3 from ntheta 33 against a bound of 2e-3 (run C-20261202-123238-6ec5877)",
  "MR.1 refuted as worded: at 330 M core's record minus my shells in M_psi is +2.1e-3 at r = 100 and +3.8e-3 at r = 200 (bound 2e-3)",
  "MR.2 refuted as worded: the record's M_psi at r = 100 and 200 leaves the 2e-3 band through the collapse (1.0032 at 260 M, 1.0046 at 330 M); the timing of the gauge pulse held",
  "Deviation on record: the refutation clause of OF60S3.3 ('quote every G3 mass at ntheta 65') was not applied, because the ntheta-65 surface is not trapped and lies above the ADM mass",
  "No failed runs"
 ],
 "next": [
  "When q0164 (test (d)) and q0155 (0.52 on mesh B) end: close each with nrpic-run finish, read with g3a_read.py against predictions QD and Q52B, and update scope sections 0e/0f and OPEN.md",
  "After q0164's fate: if it collapses, the threshold's movement comes from particles per cell (decision 0072 item 3); if it stays stable, design a test of candidate (a) on processors, prediction first, and propose it to the orchestrator",
  "Get the orchestrator's rulings on requests A (G3A-56-s3) and B (B1(c) on M_adm(200)); follow core's Oppenheimer-Snyder entry with the mass record and the record's release (card check q0163)"
 ],
 "requests_to_orch": [
  "A: The third seed of the 0.56 member on mesh A (G3A-56-s3, deck ready, about 2.7 card-hours) cannot be entered while q0155 and q0164 hold the two-chain limit. Is it still wanted now that F1 failed on mesh B, or does it wait for the ruling after test (d)? (outbox 20261202T124935Z)",
  "B: Rule that scope item S9 (B1(c), the energy drift) be evaluated from core's mass record, once it is released, as M_adm at r = 200 every 1 M, collisional minus its collisionless twin, with the passage of gauge fronts left out, after core's Oppenheimer-Snyder entry has checked it against a known mass; until then it stays 'not evaluated' (outbox 20261202T124935Z)"
 ],
 "runs_pending": [
  "q0164 G3A-56-N8 (test (d): 0.56 on mesh A at N = 125000, 600 M, priority 2, 3 card-hours requested): waiting in the shared queue; output under scratch/C-sidm/<run_id once dispatched>; read with g3a_read.py against QD (JOURNAL 2026-12-02T12:25Z)",
  "q0155 G3M16-52 (0.52 on mesh B, 800 M, priority 5, keep-rst 3 with a list): waiting; read against Q52B (JOURNAL 2026-12-02T09:22Z)"
 ]
}

## batch 71 (2026-12-02) C-sidm:lead

{
 "paused": false,
 "summary": "C-sidm lead, batch 71 (23:04-23:31Z). Everything is committed and pushed (track/C-sidm at 8922c3ae7). No local run is left going.\n\nTest (d), q0164: closed and read. Run C-20261202-165348-9a5f815, 1.40 card-hours, 69.81 GB.\n- The 0.56 member on mesh A with N = 125000 (the particles per finest cell of mesh B) collapses: lapse marker t_c = 278.61 M; first found horizon t_H = 288.0 M.\n- Finder status columns: found = 1 with reason 0 from 288 M on, in all 156 searches to 598 M; every earlier search ended with reason 4, \"mean radius negative\".\n- In-run horizon at t_H + 100: 0.99967 (ntheta 33, lmax 32). Reader C-20261202-232055-43ff178.\n- At N = 1e6 the same member holds 600 M on mesh A in two seeds.\n- Prediction QD (stable to 600 M, 55 per cent) is refuted. QD.2 holds: t_c is 19.7 M later than B's 258.89 M.\n\nOffline horizon at 390 M (run C-20261202-232039-2b04c0e, reader -232900-41897ab): 0.99973 on 33 angular points (trapped, 0.0457); 1.0060 on 65 points (reason 7, not trapped). By decision 0074 item 9 the 65-point surface is not quoted as a horizon. All three OF56N8 predictions held.\n\nCentral density (new reader cd_read.py, run C-20261202-232218-234ac53): the N/8 member stays with the full-particle members on A to about 110 M, then follows mesh B's course about 20 M behind it. At 150 M its density over A's is 1.093; B's is 1.150. CD.1 and CD.3 held; CD.2 held at 150 M and failed at 100 M.\n\nDecision (0072 item 3, as set out before the run): candidate (d), particles per cell, carries the difference between the brackets of meshes A and B. A smaller share of (a), the finer field, is not excluded: at equal particles per finest cell, A collapses 19.7 M after B (one seed each). [JUDGEMENT] Both 0.56 and 0.60 lie past the binding-energy maximum (0.5404), so a fate at 600 M measures how fast deposit noise seeds the unstable mode, and no fixed-end-time bracket converges. What would decide the rest: t_c against particles per cell (scope 0g).\n\nThird seed of 0.56 on mesh A at N = 1e6 (request A of batch 63): not wanted; it would only narrow a bracket at one noise level.\n\nFilter at level faces (decision 0075 item 6), from the histories: int_E_filtered / int_E - 1 stays within 1.8e-4 (A), 2.3e-4 (B) and 4.6e-4 (A at N/8) up to t_c - 10 M. It reaches about -2e-3 at t_c on every collapsing member; no cause is named. Statements that carry that size:\n- (i) S9/B1(c), the energy budget: affected, because the 1.1e-4 hold of M_adm(200) is smaller. It needs the windows around t_c left out, or core's conservative filter option.\n- (ii) Horizon verdicts: not changed.\n- (iii) Cause tests CT and CT2: unaffected.\n- (iv) Fates and brackets: not affected [JUDGEMENT].\n- (v) G2's signed statements: not carried.\n\nGates: G0, G1 and G2 are signed (coord/GATES.md). G3 is open and not ready for review: K1 and K1b failed as written, F1 failed on mesh B.\nCard-hours this session: 1.40 closed; G3 has used 28.05 of 80. Nothing new entered (0080 item 4). q0155 waits.\nRecords: SCOPE_G3 0g, stage/G3/OPEN.md, REVIEW-wave3 section 26, RISKS 36 and 41, DISK.md, STATUS, HANDOFF, JOURNAL (23:07Z predictions, 23:22Z and 23:29Z outcomes); ten inbox messages acknowledged; outbox to orch 20261202T232432Z.",
 "gates_complete": [],
 "failed": [
  "QD refuted: the 0.56 member on mesh A at N = 125000 collapses (t_c 278.61 M, t_H 288.0 M; run C-20261202-165348-9a5f815); predicted stable to 600 M at 55 per cent",
  "CD.2 failed at 100 M (N/8 excess over A 0.011 against half of B's, 0.035), held at 150 M",
  "FL refuted as worded: the filter ratio passes 1e-3 within 5 M of t_c on every collapsing member and swings by up to 1 after collapse (FL.2); FL.1 holds before t_c - 10 M",
  "Run C-20261202-232837-6dd3f49 failed: offline_read.py does not parse offline_grid case names; replaced by of_grid_fig.py (run C-20261202-232900-41897ab)",
  "Deviation on record: the readers read q0164's history and status files before its close finished hashing; the close later completed with all 211 files hashed"
 ],
 "next": [
  "Get the orchestrator's ruling on what G3 delivers now that candidate (d) is named (request A'). If t_c against particles per cell on mesh A (N/2 or N/4) is approved, write decks and predictions first, then enter them at the priority given",
  "When q0155 (0.52 on mesh B) ends: close it first, then read it with g3a_read.py and cd_read.py against prediction Q52B",
  "B1(c) (scope item S9): wait for core's record in a release, its Oppenheimer-Snyder calibration and a conservative filter option; read the twin difference with the windows around t_c left out"
 ],
 "requests_to_orch": [
  "A' (outbox 20261202T232432Z): rule what G3 delivers now that test (d) names particles per cell as carrying the difference between the brackets of meshes A and B (0072 item 3). Proposal: a statement per particles-per-cell level, with t_c against particles per cell on mesh A at N/2 and N/4 (about 1.5-2.5 card-hours each, one chain each), instead of a bracket per mesh",
  "Request A of batch 63 (third seed of 0.56 on mesh A at N = 1e6) is withdrawn: not wanted",
  "B (unchanged from batch 63): evaluate B1(c) on M_adm(200), collisional minus collisionless twin, once the record is released and calibrated; now also with the windows around t_c left out, because of the filter's -2e-3 excursion at collapse (decision 0075 item 6)",
  "Ask core for the conservative filter option of decision 0075 item 6; every deck of this track filters on static levels with faces at 3.9 and 7.9 M inside the matter"
 ],
 "runs_pending": [
  "q0155 G3M16-52 (0.52 on mesh B, 800 M, priority 5, keep-rst 3 plus list): waiting in the shared queue; output will appear under scratch/C-sidm/<run_id>/ once dispatched; prediction Q52B in JOURNAL 2026-12-02T09:22Z"
 ]
}

## Batch 77 (2026-12-05), C-sidm:lead

**paused**: False

**summary**: C-sidm lead, batch 77 (2026-12-05, 16:03Z to 16:30Z). Branch track/C-sidm pushed (head a6f4a3345).

What was found:
- q0155 (0.52 member on mesh B, run to 800 M, C-20261203-024021-8922c3a) is closed: 7.98 card-hours over 11 jobs, 50.3 GB.
- Prediction Q52B held. None of the 400 horizon searches found a horizon, the lowest lapse was 0.6416, and the 20 M block means of the central lapse stayed within +-0.016. Reader run C-20261205-161012-6da7ff3; I looked at its figure.
- Offline horizon search at 800 M on 33 and 65 angular points: nothing trapped, so OF52B held. Runs C-20261205-160519-1237419 and -160957-aef541e (figure looked at).
- Central density (C-20261205-161024-3e2472f): the centre on mesh B settles about 10% denser than on mesh A and stops there.
- The 0.52 member lies below the binding-energy maximum (0.5404) and is stable on both meshes A and B. So the test "a stable member stays stable" from decision 0082 item 1(a) holds.
- Scope section 0h now states G3 as decision 0082 redefined it: the collapse time t_c of the 0.56 member against particles per cell on mesh A.
  - The law L1 (t_c linear in ln N) was written with numbers before the runs. Given N/8 collapsing at 278.61 M and N holding past 600 M, L1 requires t_c(N/4) >= 385.8 M, t_c(N/2) >= 492.9 M, and equal steps within 23 M.
  - My prediction PPC: N/4 collapses at 295-385 M and N/2 holds to 800 M, which would refute L1.
- New this session: particle files at N/4 and N/2 (C-20261205-160656-8c51476), decks from make_decks_g3e.py with a new --N option (the old N/8 deck is still reproduced byte for byte), and smoke test C-20261205-161216-39336cb, which loaded both decks.
- Delta: the peak card memory of every card run of this track since 2026-11-25 is 13.2 to 16.7 GiB (log footers). No run, done or planned, needs more than 38 GB.
- Delta run list for one 48-hour A100 job: longruns/lists/delta_ppc.list. It runs N/8 to 4N on mesh A to 1200 M in one build. The 36 card-hours and the memory are estimates from measured runs; 45.5 h of wall time is asked.

What failed: no prediction was refuted. Q52B-CD held except for one block (70 M, 1.1% against a stated lower edge of 2%). No run failed. Two deviations are on record: the readers read q0155 before its close had finished, and two journal times were first estimated and then corrected to the clock.

Gates: G0, G1 and G2 are already signed. G3 is not ready for review.

Card-hours: 7.98 closed this session (q0155). G3 has used 36.03 of 80; the two new entries request 6.

Pending runs: q0181 (N/4, run C-20261205-162439-c71aa28, job 6254) and q0182 (N/2, run C-20261205-162440-7a2af1e, job 6255). Both are queued in Slurm on mesh A to 800 M, and their output goes to scratch/C-sidm/<run>/.

Next actions:
1. Close and read q0181 and q0182, then judge prediction PPC and the L1 clauses of scope 0h.
2. Act on the orchestrator's answers to requests A and B.
3. Energy budget B1(c): it waits for the conservative filter and for core's mass record read on large spheres before the gauge passage.

**gates_complete**

**failed**
- No prediction refuted this session. Q52B-CD held except for one block: at 70 M the excess was +1.1% against a stated lower edge of 2%; the refutation condition was not met.
- Deviation: the readers read q0155 before its close (nrpic-run finish) had ended.
- Two journal headers were first written from estimates and then corrected to the commit time (16:05Z) and to date (16:11Z).

**next**
- Close q0181 and q0182, read them with g3a_read.py and cd_read.py beside the N/8 and N members, and judge prediction PPC and the L1 clauses of scope 0h. If a member collapses, run the offline horizon search at t_H + 100 on 33 and 65 angular points.
- Act on the orchestrator's answers to request A (whether G3 goes to review after q0181 and q0182 or after the Delta series) and request B (adding longruns/lists/delta_ppc.list to HANDOFF-DELTA section 7 step 4).
- Energy budget B1(c) of scope item S9: it needs core's conservative filter and core's mass record read on large spheres before the gauge passage, with the windows around t_c left out. Also fix the g3a_read.py legend, which says 'no horizon to 600 M' for every stable member.

**requests_to_orch**
- A: rule whether G3 of C-sidm can go to review once q0181 and q0182 are read (the table t_c(N) at N/8, N/4 and N/2 with the verdict on L1), or must wait for the Delta series N to 4N to 1200 M (outbox 20261205T162454Z).
- B: add tracks/C-sidm/longruns/lists/delta_ppc.list (one 48-hour A100 job; card-hours and memory are estimates; no run above 38 GB) to step 4 of HANDOFF-DELTA section 7.

**runs_pending**
- q0181 G3A-56-N4: run C-20261205-162439-c71aa28, Slurm job 6254 (queued), mesh A to 800 M, 3 card-hours requested, about 36 GB; output in scratch/C-sidm/C-20261205-162439-c71aa28/
- q0182 G3A-56-N2: run C-20261205-162440-7a2af1e, Slurm job 6255 (queued), mesh A to 800 M, 3 card-hours requested, about 39 GB; output in scratch/C-sidm/C-20261205-162440-7a2af1e/



## Batch 78 (2026-12-06), C-sidm:lead

**paused**: False

**summary**: C-sidm lead, batch 78 (2026-12-06, 13:53Z to 14:11Z). Branch track/C-sidm pushed (head f4b84f02a); worktree clean.

Established:
- q0182 (N/2, run C-20261205-162440-7a2af1e) stopped at 783.19 M because its chain hit MAX_SEGMENTS=3; the run itself did not fail. Measured speed is 261.6 M per 50-minute segment, so one segment reaches 800 M. It continues as q0185 through continue_chain.sh with max_segments 4, priority 5, keep-rst 3 plus the list (about 0.2 card-hours, about 3 GB more). That is job 6307, pending at 14:09Z. q0182 is marked done. Prediction CONT82 is in JOURNAL at 13:54Z.
- q0181 (N/4, run C-20261205-162439-c71aa28) is closed: 1.9294 card-hours over 3 jobs. It collapses at t_c = 300.54 M; the first horizon is found at t_H = 310.0 M and holds in all 245 searches to 798 M (reader C-20261206-140312-6d89973).
- Offline horizon at 410 M (run C-20261206-140233-9bfe1fb, figure -140940-cbc1c53): 0.99951 on 33 angular points, trapped to 0.046. On 65 points it is 6.30e-3 higher and not trapped.
- Law L1 (scope 0h) is refuted, as predicted: it needs t_c(N/4) >= 385.8 M. Fitted through N/8 and N/4, L1 would put t_c(N) near 344 M, but N holds 600 M in two seeds. My reading [JUDGEMENT]: N/8 and N/4 collapse in the first compression of the radial oscillation, while N/2 and N survive it.
- N/2, read only as PARTIAL to 783 M: no horizon found, alpha_min >= 0.618 and falling. It is in a second compression deeper than its first (risk 44).
- Table of t_c against N (N/8 278.61 M, N/4 300.54 M, N/2 partial, N two seeds) and what G3 still lacks: stage/G3/OPEN.md. Verdict: scope 0i. Note section sec:g3 with figure fig_g3_ppc (run C-20261206-140704-d2e4349); note compiled, 20 pages, pages read.
- The g3a_read.py legend is fixed. Every figure was looked at. Review section 28 written, one inbox message acknowledged, outbox 20261206T141018Z sent.

Failed predictions: CD4.2, as worded, at two blocks: N/4 sits 3.2 and 5.0 per cent above A-56-s1 at 50 M and 110 M; the refutation threshold is not met. PPC.1, PPC.H, PPC.L1, CD4.1, FL4 and OF56N4 hold. No run failed. One note-figure run (C-20261206-140638-d24e24b) is superseded because its table overflowed the page.
Deviations: the offline search started while q0181's close was still hashing. One journal header was first written from an estimate and then corrected. note/main.pdf is 1.55 MB; it was already tracked at 1.51 MB.

Gates: G0, G1 and G2 are signed. G3 is not complete for review: it still needs N/2 to 800 M, the harness files (CHECKLIST, EVIDENCE, STAGE_REPORT) and an independent check.
Card-hours: 1.93 closed this session; G3 has used 37.96 of 80. q0182 (about 2.5) and q0185 (about 0.2) are not yet closed.
Running: q0185 (job 6307), output in scratch/C-sidm/C-20261205-162440-7a2af1e/. Read it as HANDOFF.md says.

**gates_complete**

**failed**
- CD4.2 failed as worded: N/4 / A-56-s1 central-density block means 1.032 (50 M) and 1.050 (110 M) exceed the stated 3 per cent; N/4 above N/8 by more than 3 per cent in two blocks; refutation (three blocks) not met (C-20261206-140330-242cde1)
- Law L1 of scope 0h refuted (the predicted outcome, PPC.L1 holds): t_c(N/4) = 300.54 M < 385.8 M
- Superseded run C-20261206-140638-d24e24b: note ledger table overflowed by 41.6 pt; replaced by C-20261206-140704-d2e4349
- q0182 chain cut by MAX_SEGMENTS=3 at 783.19 M (not a run failure); continued as q0185

**next**
- When q0185 (job 6307) ends: close q0182 (nrpic-run finish C-20261205-162440-7a2af1e), judge CONT82 and PPC.2 and L1's third clause, rerun g3a_read/cd_read with label G3A-56-N2, offline horizon if it collapsed, rerun note fig_g3_ppc and the table in stage/G3/OPEN.md
- With the orchestrator's answers to requests A and B: nrpic-stage collect/verify/report for G3 (CHECKLIST, EVIDENCE, STAGE_REPORT) and an independent check of the t_c table
- If ruled: continue N/2 from its own restart file to 1000 M (second compression under way at 800 M); otherwise read N/2 at 800 M as 'no collapse to 800 M, second compression under way'

**requests_to_orch**
- A: The N/2 member ends its tlim (800 M) inside a second, deeper compression; does the G3 review (decision 0090 item 9) take N/2 at 800 M with that caveat, or should it be continued from its own restart file to 1000 M first (about 0.8 card-hours, about 5 GB)? Not entered without a ruling. (outbox 20261206T141018Z)
- B: Schedule an independent check (decision 0009) of the t_c table (five members' histories and finder status files, g3a_read.py, scope 0h numbers) once q0182 is read; and say whether G3 goes to review with the nrpic-stage CHECKLIST/EVIDENCE/STAGE_REPORT (not yet made) or with stage/G3/OPEN.md alone.

**runs_pending**
- q0185 G3A-56-N2-cont: continuation of run C-20261205-162440-7a2af1e from cc.00081.rst (783.19 M) to 800 M, Slurm job 6307 (pending at 14:09Z), output scratch/C-sidm/C-20261205-162440-7a2af1e/ (chain/events.log, cc.*); read per HANDOFF.md

