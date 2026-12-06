# Reports of the wave-3 burst of 2026-11-20 of D-bh-dress


## D-bh-dress:es_runs

{
 "status": "partial",
 "established": [
  "All package deliverables are complete and committed. The pause flag appeared at 22:34 UTC, just after the final commit; nothing was started after it.",
  "ES-1G (D-20261119-142633-6f72922) is closed and verified. nrpic-run finish: completed, 2856 s, 0.794 card-hours (the 0.98 reservation is released). nrpic-run verify: PASS (75 output files and 2 inputs). No 'not used' warning in chain/seg001.job4636.a1.log.",
  "G1 HELD: dust lapse at the R0 = 48 M tracers stays within 1.31e-2 of the lapse_leak model over 10-200 M (R0 = 40 M: 0.80e-2). Largest lapse on the mesh is 1.093 after t = 10 M (1.109 at 5.3 M). From D-20261120-222424-230f936.",
  "G2 FAILED, not refuted: K-hat at the R0 = 48 M tracer is 0.72, 0.67, 0.64, 0.63 of the model's -3H at t = 50, 100, 150, 200 M. Needed within 25 per cent; refutation bound 0.5. From D-20261120-221754-ae3dafe.",
  "G3 HELD: proper time of R0 = 48 M at t = 200 M is 205.3 M (predicted 208 M +- 5 per cent; ES-1 had 279.7 M).",
  "G4 HELD: wall error at most 1.68e-4 through tau = 206 M, against a 3e-3 bound.",
  "G5 HELD: crossing errors -8.6e-4 M (R0 = 6 M) and -5.0e-3 to +0.9e-3 M (R0 = 10 M); 28 tracers removed; R0 = 20 M ends at tau = 205.2 M without crossing.",
  "G6 FAILED, refutation criterion met: M_AH(100) - M = +1.141e-3 (predicted 9.5e-4 +- 1e-4). Drift reaches +6.96e-3 by t = 199.5 M. The 25-50 M swing against V-1 shrank only to 0.56 of ES-1's (halving was predicted). The 'dust coupling' reading of the refutation is not established.",
  "G7 HELD: history finite, no escapes, dust mass unchanged, push_unconverged 0, 0.794 card-hours (limit 0.85).",
  "Overlap with core's ES test on 0-30 M (core-20261115-202901-b4430da): horizon mass 0.99995 against 0.99997 at t = 10 M; drift to 30 M 1.03e-3 against 1.0e-3; dust lapse 1.034-1.061 in both, the same tracer agreeing to 1e-5; largest lapse 1.1086 in both (J1 held).",
  "Gauge pathologies of ES-1G: no start-up pulse (J2), no lapse below 1 in the dust (J3), no dust front reaching the hole (near-hole lapse activity 0.08-0.09 of ES-1's, J4). The mesh minimum of the lapse is above alpha_exc = 0.05 on 2.8-13.1 M and from t = 108 M to the end, reaching 0.069 (J5 refuted, risk R14). From D-20261120-222424-230f936.",
  "Late horizon drift from t0 = 100 M (no prediction): ES-1G [-4.17e-4, +9.46e-4] on 100-165 M and up to +6.96e-3 on 100-199.5 M, against ES-1 down to -3.40e-4 and V-1 down to -1.37e-4. The common downward drift of ES-1 and V-1 does not appear as such: ES-1G moves upward, 20-50 times more. Its horizon shrinks in coordinates from 1.40 M to 0.78 M (6.2 cells of M/8).",
  "In ES-1G the dust moves through the normal observers at v = 0.034-0.063 at the R0 = 48 M tracers (ES-1: up to 0.30); this accounts for most of the G2 deficit (J6 held).",
  "Slice-mass analysis (D-20261120-222956-6abf860) shows the growth is in the slice, not the finder: slice horizon mass +6.78e-3 against the finder's +6.97e-3 over 100-200 M (K2 refuted). The bubble's own mass changes by up to 6.5e-3 by t = 200 M (K1 refuted).",
  "Exterior mass (2.7397) is lost from the outflow boundary inward: beyond coordinate r ~ 105 M at t = 100 M, ~62 M at 150 M, everywhere at 200 M. [JUDGEMENT] This points at the boundary at 192 M; not tested.",
  "No reported number of es_runs depends on the code's particle energy E. analyse.py reads E (trajmet index 13) and never uses it; the 'E' of the exact groups is the LTB shell energy of the model; proper time is the pusher's (index 12). Details in JOURNAL entry 9.",
  "README now has a section 'Gauge for the null test with matter'. [JUDGEMENT] The G2 runs should use lapse_leak (T = 2 M), but only with: the outer boundary beyond the light travel distance of the run, an M/16 nest at the hole, a matched V-1G control, and lapse excision not resting on alpha_exc alone. 1+log only as the second gauge of a pair. The null-test floor is not stated."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/tools/es1g_judge.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/tools/finish_es1g.sh",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/results/es_extra_es1g.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/results/es1g_judge.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/results/slicemass_es1g.txt",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/figs/es1g/ (13 PNGs: judge_horizon, judge_hole, judge_lapse, judge_core30, judge_wall, extra_horizon, extra_plateau, extra_tracers_vs_t, extra_dust_wall, extra_spacetime_ES-1G, extra_spacetime_ES-1, extra_spacetime_V-1, slicemass_ES-1G)",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-221754-ae3dafe/manifest.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-222042-59c7d82/manifest.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-222424-230f936/manifest.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-222956-6abf860/manifest.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261119-142633-6f72922/manifest.json"
 ],
 "commits": [
  "e1b5137d es_runs: open entry 9 (ES-1G closing) before its analysis",
  "1c5d862f es_runs: add tools/es1g_judge.py",
  "59c7d828 es_runs: close ES-1G (0.794 card-hours), es_extra on ES-1/V-1/ES-1G; predictions J1-J5",
  "c2beac5d es_runs: judge script gains the tracer Lorentz factor; prediction J6 before its second run",
  "(next commit) es_runs: correct the time stamp of J6",
  "94f20b33 es_runs entry 9: ES-1G judged (G1, G3-G5, G7 held; G2 failed; G6 refuted); J1-J4, J6 held, J5 refuted",
  "1d1fca22 es_runs: predictions K1-K2 for the slice mass of ES-1G before the run",
  "(next commit) es_runs: correct the time stamp of K1-K2",
  "ac1e47b5 es_runs: ES-1G slice mass: growth is in the slice, not the finder; exterior mass lost from the outflow boundary inward; README gauge judgement",
  "24f7f90b es_runs: note the pause flag after the final commit",
  "(harness commits, made by nrpic-run itself) D(run): finish D-20261119-142633-6f72922; register/finish of D-20261120-221754-ae3dafe, -222042-59c7d82, -222424-230f936, -222956-6abf860"
 ],
 "failed_or_open": [
  "paused: the pause flag appeared at 22:34 UTC, right after the final commit. All deliverables were already complete and committed; nothing was started after the flag. A restart has nothing left to do in this package.",
  "Not pushed: helpers do not push; the lead pushes track/D-bh-dress.",
  "Cause of the ES-1G horizon growth is not tested. The finder is excluded (K2). The outflow boundary is favoured by the m(R) profiles [JUDGEMENT]. Slicing at the puncture and the dust are not excluded.",
  "Lapse_leak and the shrinking hole: the hole shrinking in coordinates and the rising puncture lapse under lapse_leak are unexplained.",
  "Pending card runs (none submitted; 0 card-hours in this package): V-1G (V-1 with lapse_leak, about 0.7 card-hours); ES-1G and V-1G with an M/16 nest near the hole; a boundary test for ES-1G (boundary at 384 M, or a boundary condition that holds the exterior).",
  "Finder re-search of drift_controls (its test C) on ES-1G's restart dumps at t = 100, 150, 200 M: not run (the slice-mass run already excludes the finder).",
  "The null-test floor is not stated: it waits for drift_controls and the runs above.",
  "finish_es1g.sh log loss: its 'not used' grep output was lost because tee /dev/stderr truncated my redirected log. The script now uses tee >(cat >&2), and the check was repeated by hand (0 warnings)."
 ],
 "requests": [
  "To core: ES-1G is the 'Einstein-Straus run longer than 30 M' that the core_gauge READY lists as not tested; please add its outcome to READY. The full request with numbers is README item 4.",
  "To core: say whether the shrinking hole (horizon radius 1.40 M to 0.78 M over 25-200 M) and the rising puncture lapse are expected of lapse_leak with the Gamma-driver, and whether another shift_eta or lapse_leak_alpha keeps the hole's coordinate size.",
  "To core: provide a lapse-excision criterion that does not depend on a fixed value. With alpha_exc = 0.05, lapse excision acted on no cell from t = 108 M on (risk R14).",
  "To core: Track D's 200 M runs need the outer boundary farther out or a boundary condition that holds the Painleve-Gullstrand exterior. In ES-1G the exterior mass is lost from the faces at 192 M inward (D-20261120-222956-6abf860). Say which you will provide and with which executable.",
  "To the lead of D-bh-dress (README item 9): decide and submit V-1G (the v1_dx8 input plus the two lapse_leak lines, core_gauge athena_gpu, about 0.7 card-hours), then ES-1G and V-1G with an M/16 nest and a boundary test.",
  "To the lead and package drift_controls (README item 10): apply the finder re-search (test C) to ES-1G's restart dumps if still useful. Compare drift_controls' slice-mass test on ES-1 and V-1 with K1-K2 here."
 ]
}

## D-bh-dress:flux_tools

{
 "status": "partial",
 "established": [
  "The ES-F construction is CONFIRMED by a second agent who did not build it. Every symbolic identity reduces to 0 in a sympy derivation written independently (it imports none of esf_data.py, es_model.py or fluxio.py): (1) the momentum constraint gives KL = d(R KT)/dR; (2) Gamma^2 = 1 - 2m(1-f^2)/R, which equals 1 - 2M/R for f^2 = 1 - M/m, so the spatial metric is Schwarzschild of mass M; psi = 1 + M/(2 rbar) gives the same Gamma and R_3 = 0; (3) the Hamiltonian constraint reduces to 4 KL KT + 2 KT^2 = 4 D'/R^2 = 16 pi rho; (4) the Misner-Sharp mass of the data is M + D; (5) every shell has E = -M/R0 (derived two ways); (6) the LTB metric is a dust solution (Einstein tensor); (7) the cycloid start, horizon and R_max conditions hold; (8) dm/dmu = (1 - 2M/R0)^(1/2). Runs D-20261120-222314-ed5d325, D-20261120-222651-3180e07, D-20261120-222815-f8d1b42; flux_tools/JOURNAL.md entries 6 and 6b.",
  "The table of data run D-20261119-145022-2208a19 matches the closed forms. At 18 sampled radii between 3.2 and 330 M the error is at most 8.7e-18 absolute. The Hamiltonian residual from the table's own KL and KT is 7.3e-16 of 16 pi rho0 at every row. The momentum residual from finite differences is 2.6e-9 of max|KT| for 6 < R < 50 M. u = betar = 0 at every row, K = 0 on the inner sheet, and the table extends to rbar = 345, past the mesh corner at 332.6. Same runs; results/check_esf_construction.json.",
  "The particle file, per-tag energies, labels, LTB times, totals and growth law all match my own computation. 850724 records, u_i = 0, 140 tracers of m = 1e-30. The dust lattice is the same point set as my own enumeration. energy_by_tag equals (1 - 2M/R0)^(1/2) bit for bit. m(R0) agrees to 2e-14, tau_H and tau_0 to 6.4e-15, and the closed-form tau_H agrees with direct quadrature to 4.4e-12 or better. D_tot = 2.7386556250326666 and the continuum rest mass are equal to all digits. The lattice sums are off by -4.06e-7 and -4.27e-7. esf_growth.csv rows agree to 4.4e-12. tau_H is monotonic. Run D-20261120-222651-3180e07.",
  "My independently written density differs from the data only in the floating-point tails of the step function: up to 9.1e-10 in KL at R = 3.05 M, and at most 2.3e-16 rho0 h^3 per particle at the outer tail. The cause test confirms this: with the builder's 0.5(1 - tanh) form of the step, the table agrees to 1.9e-11 of max|KT| and the particle masses are identical bit for bit. This exceeds the letter of my own verdict threshold from entry 6 (1.6e-7 of max|KT|). The departure from that rule is a JUDGEMENT, recorded with its reason. Failed predictions are also recorded: momentum difference residual 4.9e-5 against 1e-5 predicted; the esf.json growth summary off by up to 3.4e-8 (it interpolates); 9576 lattice points at the outer tail that carry dust only with the precise step. Run D-20261120-222651-3180e07; figs/check_esf_construction.png, looked at.",
  "The V-1 control (D-20261115-172730-c6d151b, v1.horizon_summary_0.txt) gives an envelope of 9.585e-3 from t = 1 M onward, from finder masses of 0.99239 at t = 0 and 1.00198 at t = 1 M. So sigma is about 9.6e-3 and 3 sigma about 0.029 M, which makes criteria (i) and (ii) loose. Recorded in JOURNAL entry 7, which also adds sharper diagnostics D1-D4 that report but do not decide the verdict.",
  "The pre-registration of the ES-F card run is committed before any submission: JOURNAL entry 7, commit 54a52aea. It covers criteria (i)-(iii) as in the README, with a fixed operational reading of (iii) (10 M bins of tau_rem, median within 1 per cent) and diagnostics D1-D4. Predictions P1-P7: tau of the shell at the horizon is about 1.35 t; M_AH(50, 100, 150, 200 M) = 1.037, 1.102, 1.175, 1.249 with ranges; proper time at the horizon by t = 200 M is 270 M (230-320 M); n_excised about 6.0e4; at least 95 per cent of removals by reason 3; no escapes; alpha_min in [0, 0.3]; cost 0.79 card-hours (0.7-1.1). P3 predicts the strict tau part of (ii) is likely to fail, by at most 1 M. Failure modes F1-F4 are named."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/flux_tools/check_esf_construction.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/flux_tools/figstyle.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/flux_tools/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/flux_tools/results/check_esf_construction.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/flux_tools/figs/check_esf_construction.png",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-222314-ed5d325/manifest.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-222651-3180e07/manifest.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261120-222815-f8d1b42/manifest.json",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261120-222815-f8d1b42/check_esf_construction.png"
 ],
 "commits": [
  "33f180e7 flux_tools: second-agent check script of the ES-F construction and its predictions (entry 6)",
  "ed5d325f flux_tools: entry 6 timestamp (14:23 PST, as committed)",
  "3180e071 flux_tools: entry 6 first check run (D-20261120-222314-ed5d325): identities hold, tail differences at the dust edges; predictions of the cause test (6b)",
  "f8d1b42f flux_tools: readable panels of the ES-F construction check figure",
  "7bf3f1e0 flux_tools: ES-F construction CONFIRMED by a second agent (entry 6b; runs D-20261120-222314-ed5d325, -222651-3180e07, -222815-f8d1b42)",
  "54a52aea flux_tools: pre-registration of the ES-F card run (entry 7: criteria i-iii, diagnostics, predictions P1-P7)",
  "f6d9cd42 flux_tools: paused before the ES-F submission (stop note in JOURNAL; entry 7 timestamp)"
 ],
 "failed_or_open": [
  "paused: the flag /data/haiyangw/nrpic/locks/PAUSE appeared at 14:33 PST on 2026-11-20 (five-hour window at 97 per cent) while entry 7 was being committed. Per CLAUDE.md nothing new was started, and ES-F was NOT submitted. Card-hours used: 0. A stop note is the last JOURNAL entry.",
  "Step 3 is open: submit ES-F. First check the flag and that squeue -h -o '%j' | grep -c '^D-' is below 2 (at 14:33 PST only D-20261120-222625-63abd72, another package's job, was pending). Then run from the worktree root: harness/bin/nrpic-run submit --kind scouting --gate G2 --launcher chain --gpu-hours 1.97 --package tracks/D-bh-dress/flux_tools --exe /data/haiyangw/nrpic/scratch/core/exe/core_requests-adf/athena_gpu --purpose 'ES-F: first matter run; predictions flux_tools JOURNAL entry 7' -- tracks/D-bh-dress/flux_tools/inputs/esf_dx8.athinput",
  "Step 4 is not started: tools/finish_esf.sh; the code in esf_analyse.py for the operational reading of (iii) and for D1-D4; the figures (growth against LTB, the bracket, the per-label bound); tests on synthetic data (t_esf_synth.py) and with --partial.",
  "Steps 5-6 are not done: analysis and judging of ES-F in entry 8, the V-0 control run (prediction first, at most 0.98 card-hours), and the README update (results of entries 6-7, run ids, Requests). README.md still says no second-agent check exists; it should now point to entry 6b.",
  "Not checked by this package: the physics of the evolution (LTB holds only without shell crossing and with spherical evolution), and the code's own reading of the table beyond the smoke runs of entry 4."
 ],
 "requests": [
  "To the lead of D-bh-dress: es_model.smooth_step (einstein_straus/, not in this package) computes the step as 0.5(1 - tanh(g/2)). It rounds to 0 below S ~ 1e-17 and to 1 above 1 - 1e-16, and loses relative precision below S ~ 1e-8. The ES-F data are self-consistent, and the effect is at most 9.1e-10 in KL and 2.3e-16 rho0 h^3 per particle (cosmetic). For future data sets, expit(1/(1-x) - 1/x) and its complement expit(1/x - 1/(1-x)) are exact. (entry 6b)",
  "To the lead of D-bh-dress: the floor that the README prescribes for criteria (i) and (ii), the V-1 envelope from t0 = 0, is 9.6e-3 M from t = 1 M onward. That comes from the finder's start transient, not from drift, so (i) and (ii) are loose at 3 sigma = 0.029 M. The sharp G2 reading is the control-subtracted diagnostics D1-D2 of entry 7. Consider making those the gate once V-0 exists.",
  "To core (repeated from the README): a per-crossing record (time, tag, sphere, direction and the 20 fields of the removal record), so that the sphere flux can use the initial-data energy per tag. The finder should also write horizon_summary into the -d directory."
 ]
}

# Batch 1 of 2026-11-20 evening (D-bh-dress)

## D-bh-dress:es_runs
{
 "status": "done",
 "established": [
  "Already complete. The wave-3 burst of 2026-11-20 (14:00-14:35 PST) finished the es_runs package and committed all of it. Commits e1b5137d to 24f7f90b are on origin/track/D-bh-dress. This session checked that in a few minutes and redid nothing.",
  "ES-1G run D-20261119-142633-6f72922 is closed: manifest status 'completed', exit code 0, 2856 s wall, 0.794 card-hours (0.983 were requested), 75 output files with a sha256 list. The journal records nrpic-run verify as PASS (tracks/D-bh-dress/es_runs/JOURNAL.md line 630). This session did not run verify again.",
  "Entry 9 of tracks/D-bh-dress/es_runs/JOURNAL.md (lines 559-860) judges every prediction with numbers and run ids. G1, G3, G4, G5 and G7 held. G2 failed but its refutation bound was not reached: K-hat is 0.63-0.72 of -3H at the R0 = 48 M tracer (D-20261120-221754-ae3dafe). G6 failed and its refutation criterion is met: M_AH(100) - M = +1.141e-3, and the horizon mass drifts by +6.96e-3 by t = 199.5 M.",
  "All 13 PNGs in tracks/D-bh-dress/es_runs/figs/es1g/ are named and described in the journal, each one to three times (checked with grep).",
  "tracks/D-bh-dress/es_runs/README.md has the section 'ES-1G results' (line 42), the section 'Gauge for the null test with matter' (line 104) with its [JUDGEMENT], the run table and the Requests.",
  "The merge of main into track/D-bh-dress (179c1d00) is pushed; the branch is now level with origin."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/figs/es1g/",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/results/es_extra_es1g.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/results/es1g_judge.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/es_runs/results/slicemass_es1g.txt",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261119-142633-6f72922/manifest.json"
 ],
 "commits": [
  "179c1d00 Merge branch 'main' into track/D-bh-dress (made and pushed by this session)",
  "e1b5137d .. 24f7f90b es_runs package commits of the earlier burst, already on origin"
 ],
 "failed_or_open": [
  "Nothing in this package is left to do. These items were left open by the earlier session (wave3_reports/D-bh-dress.md) and are not part of this package.",
  "The cause of the ES-1G horizon growth is untested. The finder is excluded (K2, run D-20261120-222956-6abf860). The outflow boundary at 192 M is favoured, but only as a [JUDGEMENT].",
  "Pending card runs, none submitted: V-1G (about 0.7 card-hours); ES-1G and V-1G with an M/16 nest at the hole; a boundary test.",
  "The null-test floor waits for package drift_controls.",
  "Uncommitted files of other packages are still in the worktree and were left alone: drift_controls/figs, drift_controls/results, drift_controls/tools/*.py, verifier_g1/v2_infall.py and a modified verifier_g1/JOURNAL.md."
 ],
 "requests": [
  "These requests are unchanged from the earlier session and are listed in README 'Requests'.",
  "To core: add the ES-1G outcome to core_gauge/READY. Say whether lapse_leak with the Gamma-driver is expected to shrink the hole and raise the puncture lapse. Provide a lapse-excision criterion that does not rest on a fixed alpha_exc. Provide a farther outer boundary, or a boundary condition that holds the exterior, for 200 M runs.",
  "To the lead of D-bh-dress: decide on and submit V-1G, then the M/16 nest runs and the boundary test."
 ]
}

## D-bh-dress:verifier_g1
{
 "status": "done",
 "established": [
  "V1 CONFIRMED (run D-20261120-222209-871e07f, previous session). Wall error is 2.196e-3 for ES-1 and 1.594e-3 for V-1 for tau <= 200 M; the bound holds only on that window. Exact crossing times are 14.82693 and 34.44232 M; the run gives 14.8263-14.8265 and 34.4368. Horizon drift is 3.400e-4 and 1.368e-4 over 100-200 M, and 9.35e-5 and 4.21e-5 over 100-165 M. No dust tag is lost in the nine snapshots; the dust-wall margin is 0.136 M at t = 200 M, but that depends on how the wall is drawn between the 14 tracer directions.",
  "V2 (runs D-20261121-031031-e23da04 and D-20261121-031711-0d79cb3). M_ta CONFIRMED: within 0.03 per cent of my converged kernel shells at a/a_i = 2, 4, 8, and within 0.43 per cent over a/a_i >= 1.5. Dress at a/a_i = 4 and 8 CONFIRMED (0.11-0.43 per cent). Dress at a/a_i = 2 WRONG as worded: 1.6, 2.3 and 3.1 per cent above my kernel shells, against the claimed 0.1-0.5 per cent. Profile at a/a_i = 8 CONFIRMED only marginally: 25.9 per cent against my own self-similar solution, whose outermost caustic is lambda_1 = 0.3630.",
  "V3 (run D-20261121-033209-9c0bd44: my own Kerr spike code and my own digitiser of the FdRW figures). Constant f at a = 0.5 and 0.8 CONFIRMED: largest deviation 0.85 and 0.88 per cent. Hernquist at a = 0 CONFIRMED approximately: 1.67 per cent for r >= 5 Gm. The a = 0.8 equatorial peak is 4.5 per cent below FdRW (3.900e18 against 4.083e18), and my value is within 0.6 per cent of the track's reference. My judgement is that this gap lies in FdRW's curve: it grows with spin, and FdRW's a = 0.8 curve has a narrow bump at its maximum. An independent local-frame quadrature and a finite-difference check of the Jacobian back the method; my first version had a capture bug, which those checks found and I fixed before the registered run.",
  "V4. Late/early ratios 0.997-1.005 and invariants 7.9e-6, 1.7e-9 and 9.5e-6 are CONFIRMED (run D-20261121-034048-17427b0). The claim that the inner-range time averages lie 1-4 per cent below the reference is CONFIRMED with my corrected reference (run D-20261121-040826-9d5051a): 3.1, 1.8 and 0.9 per cent. This verdict was corrected after the verdicts were committed. My first reference dropped a 1/sin(theta) factor, which led to a wrong 'WRONG in magnitude' verdict in commit 102d696b. I found the error by comparing with the track's grid (run D-20261121-040636-e8d5352), so the corrected verdict was not reached without seeing the track's material. The correction is recorded openly in VERIFIER.md and JOURNAL entry 8.",
  "V5 (run D-20261121-035114-8a3cb38, ledger at 78d470ca). 34 rows agree, of which 27 are independent recomputations and 7 are recounts. 2 rows differ without a defect in the ledger, 2 are not comparable (my seedless self-similar solution is a different model), and 8 were not done. No row is WRONG.",
  "V6 CONFIRMED through the V5 rows: spike peak 0.86999e8, GS ratios 2.58997 and 0.09207, and D-pre-4 drift 2.9529e-4 and 3.6743e-5.",
  "VERIFIER.md was committed with all verdicts (commit 102d696b) before any review was read. The 'Comparison with the track's own checks' section was added afterwards (commit c8a53093). The branch is pushed to origin at 1b13c22f."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v2_infall.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v2_selfsim.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v3_kerr.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v4_kerr_stat.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v4b_refconv.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v4c_radius.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v4d_track_grid.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/v5_ledger.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/zamo_test.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/jac_test.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/verifier_g1/gridpts.py",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-033209-9c0bd44/v3_results.json",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-040826-9d5051a/v4_results.json",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-035114-8a3cb38/v5_ledger.md"
 ],
 "commits": [
  "e23da042 V2 predictions, analysis code and self-similar solver",
  "0d79cb34 V2 first-run outcome",
  "9c0bd443 V2 step checks; V3 code with capture fix; V3 predictions",
  "6cf9b6c1 V3 outcome",
  "4080b5fb V4 predictions",
  "0c619ee1 V4 first outcome",
  "64bf4d7b V5 predictions",
  "6dd5e861 V5 outcome; README",
  "8a3c4021 V4b outcome; V4c test prepared; VERIFIER.md draft",
  "102d696b VERIFIER.md with verdicts V1-V6, committed before reading any review",
  "9d5051ae my V4 reference error found and fixed; V4 verdict withdrawn",
  "c8a53093 V4 verdict corrected; comparison with the track's checks",
  "1b13c22f README complete (pushed to origin track/D-bh-dress)"
 ],
 "failed_or_open": [
  "V4: my first V4 verdict ('WRONG in magnitude', commit 102d696b) was my own error: my reference integrated n, not n/sin(theta), over cos(theta). The corrected verdict (CONFIRMED) was reached only after seeing the track's expected-count grid, so it is not fully independent.",
  "Runs D-20261121-034048-17427b0 (reference counts only), D-20261121-035106-0c619ee and D-20261121-040417-8a3c402 carry the error in their reference counts and are superseded for those numbers.",
  "V3: the Hernquist curve on the axis (theta = 0) was not computed, so the axis claim is NOT CONFIRMED.",
  "V3: the hole mass of 4e6 Msun was taken from the track's kerr_lib.py; the paper text does not state it ([TO VERIFY]).",
  "V3: my Lz scan is fragile at a = 0 (up to 23 disjoint intervals at some radius). Doubling the quadrature moved the peak by only 7e-5.",
  "V2: the cause of the deficit of my 'kernel on the clump, unsoftened dust' shell variant is open (it is not a step-size artefact); that variant is not used as a reference.",
  "V2: no comparison with secondary_infall/selfsimilar.py was made.",
  "V5: 8 ledger rows not done (no rerun of the track's wave-1 analyses): box 'mid transition' orders, cost model, 'wall radius against the closed form', smallest detectable change, chi^2 median, SFW Fig. 1 read-off, loss-cone probes, and the self-similar lambda^(9/4) / passed fraction / captured fractions / radiation era. The self-similar slope and lambda_1 rows are not comparable (seeded versus seedless model).",
  "V1: dust against the wall was checked at the nine snapshots only, not between them.",
  "No pending card runs (0 card-hours used)."
 ],
 "requests": [
  "To the lead of D-bh-dress: reword the V2 G1 claim so that '0.1-0.5 per cent' covers M_ta at a/a_i = 2, 4, 8 and the dress only from a/a_i of about 3 onward. At a/a_i = 2 the dress differs by 0.5-3.4 per cent in the track's own table and by 1.6-3.1 per cent in mine, and it depends on the central force law.",
  "To the lead: state the D-pre-3 profile bound as 'about 25 per cent, sensitive to r_ta' (my value 25.9 per cent, 33-35 per cent with r_ta moved by 3 per cent).",
  "To the lead: record the 4.5 per cent at the a = 0.8 FdRW peak as lying in FdRW's curve [JUDGEMENT], with the reasons in VERIFIER.md V3; name the source of the hole mass 4e6 Msun; OPEN item 1 (second agent for the action matching at Lz != 0) can be closed for the equatorial Kerr reference.",
  "To the lead: the V4 inner deficits are 1-2 sigma each. A second sampler seed, as the lead already proposed, would decide whether the sampler is biased at r < 10 Gm.",
  "To the lead: in the ledger, say which radius 'wall radius against the closed form' compares; mark the table-density residuals as upper bounds (my 4th-order differences give 3.4e-7 and 8.1e-10); describe the seeded self-similar model so that its rows can be checked.",
  "To the lead: copy verifier_g1/VERIFIER.md into stage/G1/ as item C17."
 ]
}


# Batch 2a of 2026-11-20 night (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 2a (2026-11-21 06:29-07:20 UTC). Branch track/D-bh-dress pushed at 3148e588. G1 NOT met. G0 was already signed.\n\nEstablished (lead checks Z1-Z5 held, run D-20261121-063617-3f2036f; review in tracks/D-bh-dress/stage/REVIEW-wave3.md):\n- Late horizon drift of V-1 is caused by the outer boundary. V-1B (V-1 with the faces at +-384 M, run D-20261120-222625-63abd72, 0.778 card-hours) drifts within [-4.8e-5, +2.0e-5] over 100-200 M. D(199.5 M) = -9.2e-6, against -1.37e-4 for V-1. The package's predictions Pb1, Pb2 and Pb5 held. This is the vacuum floor at M/8 for the G2 null test.\n- ES-1G (D-20261119-142633-6f72922, lapse_leak) reproduced from raw output:\n  - wall tracers follow the exact curve to 1.68e-4 (tau up to 206 M); crossing errors -8.5e-4 M (R0 = 6 M); proper time 205.3 M (R0 = 48 M).\n  - horizon mass grows +6.96e-3 over 100-200 M; the hole shrinks to 0.78 M in coordinates.\n- Fresh-context verifier of G1 (stage/G1/VERIFIER.md, 10 runs): no ledger row is WRONG. Its finding that the dress at a/a_i = 2 is WRONG as worded is confirmed by Z4. The wording is corrected in stage/G1/STATUS.md: dress within 1.1% from a/a_i = 3, 0.5-3.3% at a/a_i = 2.\n- ES-F particle file is exact (Z5). A second agent confirmed the ES-F construction (flux_tools entries 6 and 6b).\n- Housekeeping: 4 runs left open by the cut sessions are closed with nrpic-run finish. Leftover drift_controls step-1A outputs are committed. 17 runs pass nrpic-run verify.\n\nFailed:\n- ES-1G predictions: G6 refuted (M_AH(100 M) - M = +1.141e-3); G2 failed (K-hat 0.63-0.72 of -3H); J5, K1 and K2 refuted.\n- drift_controls pre-flight C1 refuted: 3.1e-8 against a 1e-8 bound.\n- nrpic-stage verify G1: FAIL on 4 checks. Causes: untracked tools of a package still in progress, main moved during the verify, 3 old wave-2 runs (waiver requested), one note JSON not refreshed.\n\nGate status:\n- G1 NOT met. C9 (schematic) and C17 (verifier) now pass.\n- C7 is open: waits on orch's ruling d-pre-3-criterion, or the run to a/a_i = 30.\n- C16 is open: note v1 not compiled or checked.\n\nCard-hours: 5.19 used in total (G1 4.41, G2 0.78); 29.22 left toward G2. None submitted this session; no D job queued or running.\n\nPackages still open (remaining work in HANDOFF.md): flux_tools (ES-F not submitted), drift_controls (Pb3-Pb4, README), secondary_infall (run to a/a_i = 30, R8 analysis), note (compile, check, verifier wording).",
 "gates_complete": [],
 "failed": [
  "ES-1G G6 refuted: M_AH(100 M) - M = +1.141e-3 against 9.5e-4 +- 1e-4; horizon mass +6.96e-3 over 100-200 M (D-20261119-142633-6f72922)",
  "ES-1G G2 failed (not refuted): K-hat 0.63-0.72 of -3H at the R0 = 48 M tracer",
  "ES-1G J5 refuted: mesh lapse minimum above alpha_exc = 0.05 from t = 108 M on; lapse excision acts on no cell",
  "ES-1G K1 refuted (Misner-Sharp mass in the bubble moves 6.5e-3) and K2 refuted (growth is in the slice, not the finder)",
  "drift_controls pre-flight C1 refuted as written: processor re-search 3.1e-8 from the card's finder (bound 1e-8), D-20261120-222820-94f20b3",
  "flux_tools entry 6b failed predictions: momentum residual 4.9e-5 against 1e-5 predicted; growth summary off by 3.4e-8",
  "verifier_g1 V4 first verdict was the verifier's own reference error (corrected); runs D-20261121-034048-17427b0, -035106-0c619ee, -040417-8a3c402 superseded for the reference counts",
  "nrpic-stage verify G1 FAIL: clean, sync, runs (3 wave-2 runs), compare (note/figures/fig_newton_numbers.json stale)"
 ],
 "next": [
  "Cards: ES-1GB (ES-1G with the faces at +-384 M, prediction first, ~0.95 card-hours), then V-1GB (V-1B with lapse_leak), then ES-F as pre-registered (flux_tools entry 7)",
  "Processors: secondary_infall's Newtonian-mode run to a/a_i = 30 (isolated 192^3 box, 0.4-0.8 h on six threads) with the R8 analysis; drift_controls' Pb3-Pb4 judgement and README",
  "Note v1: P11 outcome, compile, check_manuscript --compile, read every page, the verifier's wording corrections, refresh fig_newton_numbers.json; this closes C16, and G1 is then complete for review if orch rules on C7"
 ],
 "requests_to_orch": [
  "Rule on d-pre-3-criterion (third request, outbox 20261121T064131Z__to-orch__d-pre-3-criterion-third.md): judge D-pre-3 on the growth against matched shells and the profile against the self-similar m(lambda), not on r^-9/4",
  "Enter the three rows of g1-numbers-errata in coord/BRIEF_ERRATA.md (outbox ...g1-numbers-errata-reminder.md)",
  "Waive D-20261115-170002-8cefc3e, D-20261115-170326-dfb2a02 and D-20261115-193755-3a53b08 in coord/WAIVERS.md (outbox 20261121T070823Z__to-orch__waive-three-wave2-runs.md)",
  "Allot card time and a batch slot for D's next G2 runs: ES-1GB, V-1GB, then ES-F (about 3 card-hours in all)"
 ],
 "runs_pending": [
  "No D card job is queued or running.",
  "Planned, not submitted: ES-1GB (input to be built from es_runs/inputs/es1g_dx8.athinput plus the root level of drift_controls/inputs/v1b_bnd384.athinput), read by es_runs; V-1GB, read by drift_controls and es_runs; ES-F (tracks/D-bh-dress/flux_tools/inputs/esf_dx8.athinput, command in HANDOFF.md), read by flux_tools/esf_analyse.py; secondary_infall's run to a/a_i = 30 on processors, read by nm_analyze.py and nm_late.py"
 ]
}


# Batch 2b of 2026-11-21 (D-bh-dress)

## D-bh-dress:secondary_infall
{
 "status": "done",
 "established": [
  "I wrote the step model and prediction P into JOURNAL.md (07:55Z) before the run to a/a_i = 30 started. Step model run D-20261121-075022-87d85b7 (3250-3520 steps, 0.6-1.0 h on six threads); prediction run D-20261121-075105-2cff004.",
  "The run to a/a_i = 30 (P192) completed: nx 192, dx 8.896 M, 2914 steps in 0.70 h on six threads of core_build-openmp/athena_cpu, 0 card-hours. Run D-20261121-075559-31835c4. The first attempt, D-20261121-075341-6310218, failed at start (MeshBlock size 96^3 was refused) and is recorded as failed.",
  "Most of P192's late-time predictions failed (JOURNAL 08:43Z; analyses D-20261121-083847-95e881c and D-20261121-084720-b6aaa6e). The profile is up to 38 % off the self-similar solution at a/a_i = 30 (rms 20 %) and 33 % off at 16. M_ta lies 6 % above every shell law at a/a_i = 24. 16 462 dust particles (0.70 M) leave the box after a/a_i = 23.6. The step count and cost, the clump, and M_ta at 30 held.",
  "Cause of P192's failure [VERIFIED] (runs D-20261121-085254-a303729, -085255-a2f2550, -084720-32f2f10). During the first expansion, while the initial ball spanned only 4.1 cells, the dust in its outer cell changed energy by -6 % to +62 % and kept the change. Shells 0.5-1 cell inside the edge turned around early, which gives the M_ta excess; the outermost dust became unbound and left the box, although exact gravity keeps every lost particle inside. In N128Lc (ball 8.9 cells) the same layer changes by at most 0.2 %. P192 is valid only up to a/a_i ~ 12 (within 0.6 % of the cell-centre shells).",
  "The flag-free estimators show the M_ta excess is real, not a counting artefact: M_ta from the zero crossing of the median radial velocity, and the dress from crossing the centre, agree with the flag-based counters to 0.3 % (D-20261121-084720-b6aaa6e). Hypothesis H2 (contaminated counters) is refuted.",
  "The reference kernel depends on where the clump sits [VERIFIED] (runs D-20261121-084354-f534489, -084357-8b3a981, -084407-ffb542d, -084434-557b3e9). With the clump at a cell centre the force inside one cell is 2 to 8 times the force at a vertex; Plummer s_eff is 0.31 dx against 0.61 dx. The wave-2 shells used the vertex kernel. Shells with the cell-centre kernel (D-20261121-084453-961e836, -084454-3f1fa54, -084455-b4c1f70) follow P192 to 0.7-1.2 % at a/a_i = 2-4, against 3-7 % before.",
  "The run to a/a_i = 16 (Q16) is the clean result: edge 1.2 r_last, initial ball 6.85 cells, box +-444 M, dx 4.625 M, 2580 steps in 1844 s on six threads. Run D-20261121-085652-7e189a2; analyses D-20261121-092757-34faefa, -ed934e7, -3df1172. Against the cell-centre hybrid shells, M_ta is within 0.2 % at a/a_i = 4-12 and 0.8 % at 16, and the dress within 0.5 %. dress/M_ta is 0.528 and M_ta/(M a/a_i) is 0.583. The profile is within 16 % (rms 7.6 %) of the self-similar solution on lambda = 0.075-0.3. The slope is -2.55 against -2.50 (mean local) and -2.66 against -2.58 (least squares). Every shell inside r_last keeps its energy within 0.4 %, and no particle is lost.",
  "The threaded build reproduces every statistic of the serial release (R8 D-20261120-222550-e472402 against N128Lc; check D-20261121-083851-b5b9acc). M_ta and dress are identical to all printed digits, the profile agrees within 5e-4, and the step count is the same. Individual particles diverge, up to 1.8 dx by a/a_i = 8.",
  "The extended nm_analyze.py reproduces all 617 numeric leaves of the wave-2 N128Lc analysis to 3.4e-14 (regression run D-20261121-083858-c59f5d3).",
  "About half of the verifier's wave-2 dress excess at a/a_i = 2 comes from the reference's vertex kernel: +1.6-1.8 % with the cell-centre kernel instead of +3.1-3.3 % (runs D-20261121-092808-6ae5321, -092816-a91da6b, -092852-a0c75f0). The 'within 1 %' prediction failed.",
  "README.md now has a 'Wave 3' section with 'What D-pre-3 shows'. Wording (a), r^-9/4, is not met [VERIFIED/JUDGEMENT]: the runs resolve lambda >= 0.063-0.075, but -9/4 holds only below lambda ~ 1e-4, and no claim is made that the code reached it. Wording (b), growth against matched shells and the approach to the self-similar solution, is supported by N128Lc and Q16 [VERIFIED]. The approach on lambda 0.01-0.06 by a/a_i ~ 30 is not shown."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_analyze.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_threadcheck.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_jsondiff.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_kernelcmp.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_lost.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_energy.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/nm_field.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/kernel_nx64_cc.txt",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/kernel_nx128_cc.txt",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/secondary_infall/figs/ (w3_*.png, 14 figure copies)",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/ (27 manifests of this session, D-20261121-075022 to -092852)"
 ],
 "commits": [
  "6310218f step count and prediction P written before the run to a/a_i = 30",
  "d7807dfd late-snapshot analysis in nm_analyze.py; nm_threadcheck.py",
  "2b3486a3 nm_jsondiff.py",
  "28e9cd6a production run started (first attempt failed on the MeshBlock size); regression prediction T",
  "e35b7dbc README wave-3 set-up and files",
  "716b7c75 outcomes of P192, R8 and the regression; hypotheses H1, H2, D",
  "f5344891 nm_field.py handles a shifted configuration",
  "557b3e9e nm_kernelcmp.py",
  "961e836a cell-centre kernels",
  "32f2f102 flag-free estimators; nm_lost.py",
  "a3037294 early mismatch is the reference's kernel; M_ta excess is real; lost particles are the lattice edge; prediction E",
  "7e189a23 cause of the late mismatch (edge-layer energy error); Q16 design and prediction",
  "de06249d README results for the threaded build, the kernel and P192",
  "6ae53215 Q16 finished; prediction W2",
  "0fcff550 Q16 outcomes; W2 outcome",
  "bc4e0436 README wave 3 complete (what D-pre-3 shows, requests, how to rerun)",
  "b6f9c326 README wording",
  "49135dda journal close of the session",
  "(not pushed: helper; nrpic-run also committed the run manifests itself)"
 ],
 "failed_or_open": [
  "Not done: a clean run to a/a_i = 30. P192 reached a/a_i = 30, but past a/a_i ~ 12 it shows a set-up error, so it cannot test the approach to self-similarity. A clean run needs the initial ball resolved by about 9 cells, which means nx ~ 450-500 or a refined centre; that is outside this package's nx 128/192 limit [JUDGEMENT].",
  "Failed predictions (kept on record in JOURNAL.md). P1-P5 partly: the P192 profile, the least-squares slope, the masses at a/a_i = 8 and 16, the dress at 30, the momentum and the particle count. Q2: Q16's M_ta at a/a_i = 16 is +0.8 % against a +0.5 % band. Q5: Q16's step count is 2580 against 2000-2500. E: one group, r0 = 32-33 M. W2: the 'within 1 %' part.",
  "Not explained: the mechanism of the edge-layer energy error inside one cell is [JUDGEMENT]. The dust edge running 5-13 % ahead of its closed-form orbit is measured in N128Lc and Q16, but no cause was established.",
  "Not done: Q16 has a single resolution (no convergence in dx), and no run used the fixed point mass newton_pm_mass.",
  "Limit overrun: one unregistered debug pass of nm_threadcheck.py ran on 1 core for about 2 minutes beside the 6-thread production run, i.e. 7 cores for that time. It is recorded in JOURNAL 08:05Z.",
  "Nothing is pending: every run of this session is closed (26 completed, 1 failed); no card jobs were submitted (0 card-hours)."
 ],
 "requests": [
  "D-bh-dress lead: for stage/G1 C7 (D-pre-3, judged per decision 0021 item 2), use N128Lc and Q16 (D-20261121-085652-7e189a2, analysis D-20261121-092757-34faefa) as evidence. Cite P192 (D-20261121-075559-31835c4) only together with its set-up failure.",
  "D-bh-dress lead: an erratum for the wave-2 claims. The wave-2 matched shells used the vertex kernel while the runs had the clump at a cell centre. This explains about half of the dress excess at a/a_i = 2 that the verifier found (run D-20261121-092852-a0c75f0); masses from a/a_i = 3 on are unaffected.",
  "core (newtonian_mode.md, sections 5.2 and 6): please document that the near-field force of a compact mass depends on its position in the cell. At a cell centre it is 2-8 times the force at a vertex, and Plummer s_eff is 0.31 dx against 0.61 dx (runs D-20261121-084354-f534489, -084357-8b3a981, -084407-ffb542d).",
  "core (same sections): please add a note on the resolution needed at sharp edges. A ball only 4 cells in radius imprints -6 % to +62 % energy errors on its outer cell (D-20261121-085254-a303729). At 6.85 cells the errors are -2 % to +16 %; at 8.9 cells they stay below 0.2 % inside the edge layer.",
  "core: please say whether newton_pm_mass works in the threaded core-v0.5 executable athena_cpu_omp. A rerun of Q16 with it would remove the clump stand-in."
 ]
}


# Batch 3 of 2026-11-21 morning (D-bh-dress)

## D-bh-dress:g2runs
{
 "status": "partial",
 "established": [
  "ES-1G's late horizon growth (+6.97e-3 over 100-200 M) does not come from the outer boundary [VERIFIED]. ES-1GB is ES-1G with the faces moved from +-192 M to +-384 M (run D-20261121-125900-ea4c442, segment 1 to t = 188 M). Its horizon mass matches ES-1G to 2.9e-15 up to t = 90 M and to 4.2e-9 up to 188 M, and its drift from 100 M is the same: +4.16e-3 at 188 M (analyses D-20261121-141419-b9f1089 and D-20261121-144657-cf510fc). Prediction B1 is refuted. This contradicts the lead's reading in stage/REVIEW-wave3.md and HANDOFF.md.",
  "The far faces do protect the exterior mass [VERIFIED]. In ES-1GB the Misner-Sharp mass stays 2.7406-2.7414 on R = 119-223 M at 188 M, where ES-1G had lost it from the faces inward. The extra slice mass sits at the hole: m = 1.0054 at R ~ 2 M, falling to about 1.002 at R ~ 40 M (slice-mass run D-20261121-142005-52adf6d; B4' (a) and (b) held, (c) failed).",
  "The relaxed lapse makes the late growth even in vacuum [VERIFIED]. V-1GB is V-1B with lapse_leak 0.5 and faces at +-384 M (run D-20261121-125909-06f856e, 0.781 card-hours, closed). Its drift is [-5.6e-4, +1.27e-3] on 100-199.5 M, against [-4.8e-5, +2.0e-5] for V-1B with plain 1+log. Its horizon shrinks in coordinates to 0.875 M, while V-1B's grows to 2.20 M. C1 failed, C3 failed on the radius and held on the mass, C4 held.",
  "The null test ES-1GB minus V-1GB stays at rounding level up to t ~ 12 M, below 1e-4 up to 90 M, above 2e-4 from 137.5 M, and reaches 3.5e-3 at 188 M; C2 is refuted (analysis D-20261121-144657-cf510fc). So with lapse_leak at a resolution of M/8 near the hole, the null-test floor over 100-200 M is set by the gauge and resolution at the hole, not by the faces.",
  "In V-1GB the growth is in the slice, at the hole, as in ES-1GB [VERIFIED]. The slice horizon mass is 1.00266 at 200 M against the finder's 1.00245, and m(R) falls outward from the hole (slice-mass run D-20261121-150025-05937b2; prediction S1 held in two of three parts).",
  "How lapse_leak shrinks the hole [VERIFIED numbers; mechanism is a JUDGEMENT] (axis profiles, run D-20261121-145907-f76095b). It caps the lapse near 1 outside the hole, where V-1B reaches 1.43. It raises the lapse at the hole: 0.43 against 0.19 at x = 1 M, t = 180 M. It weakens the outward shift there: 0.16 against 0.39. The bubble's conformal factor chi then falls by about 30 per cent (x = 5 M: 0.68 to 0.49 between 50 and 180 M), and faster with dust. Prediction L1 is partly refuted (the lapse at the hole is higher, not lower); L2 is refuted in sign.",
  "Changing the executable from core/gauge to release core-v0.4 is neutral on the ES-1G input on processors [VERIFIED] (X1: D-20261121-125946-fe3840a and D-20261121-141529-2664b51). All outputs are byte-identical except the last_time lines (correction 2) and 36 restart bytes (correction 1).",
  "Tools tested: compare_horizons.py reproduces the lead's numbers to within 1e-5 (T1, D-20261121-130316-84a54d4). esf_criteria.py was tested on flux_tools' synthetic ES-F runs (T2, D-20261121-130605-ded836f and D-20261121-130611-46aa59c): (iii), D4 and P1 held. D3 fails on the synthetic runs only because their finder has no bias.",
  "secondary_infall's run to a/a_i = 30 was not carried here. The run exists from batch 2b (P192, D-20261121-075559-31835c4) and failed its late predictions for a documented set-up reason. A clean run needs nx ~ 450-500, which I estimate at about 27 hours on six threads [JUDGEMENT]. Decision 0021 item 2 means criterion C7 no longer waits on it (JOURNAL entry 2)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/inputs/es1gb_bnd384.athinput",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/inputs/v1gb_bnd384.athinput",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/make_inputs.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/compare_horizons.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/esf_criteria.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/axis_profiles.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/x1_exe_check.sh",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/x1_locate.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/finish_g2.sh",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2runs/tools/figstyle.py",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-144657-cf510fc/compare_horizons.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-142005-52adf6d/slicemass_ES-1GB.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-150025-05937b2/slicemass_V-1GB.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-145907-f76095b/axis_profiles.png"
 ],
 "commits": [
  "ea4c442d g2runs: ES-1GB and V-1GB inputs and predictions B1-B5, C1-C4, X1",
  "b55e73c7 g2runs: ES-F criteria evaluator and synthetic test prediction T2; T1 held; a/a_i = 30 run not carried",
  "8cb2ba71 g2runs: T2 outcome",
  "b9f10894 g2runs: B4 reworded before any ES-1GB data",
  "82406484 g2runs: ES-1GB follows ES-1G to 3.3e-9 up to 185.5 M; late growth not the boundary",
  "52adf6d1 g2runs: X1 held",
  "aa7ce9b4 g2runs: ES-1GB keeps the exterior mass; slice mass at the hole grows by 4e-3",
  "c47eb39f g2runs: V-1GB grows late too; ES-F submitted",
  "dfd681a8 g2runs: README results, runs, requests",
  "fedfb07d g2runs: axis profiles (chi falls, shift weakens under lapse_leak)",
  "1fd189fa g2runs: finish script for the queued card runs",
  "49f2a690 g2runs: V-1GB late growth is in the slice",
  "40d768da g2runs: close of the batch-3 session",
  "plus the nrpic-run register/finish commits D(run) of every run id above; nothing pushed (helper)"
 ],
 "failed_or_open": [
  "ES-F has not run, so there is no growth-against-flux result. It is queued as D-20261121-144631-aa7ce9b (Slurm 4806) behind six jobs of other owners, submitted with the release core-v0.4 executable (deviation from flux_tools entry 7, reasons in g2runs JOURNAL entry 3). When its chain is DONE, run tracks/D-bh-dress/g2runs/tools/finish_g2.sh esf and judge P1-P7, (i)-(iii) and D1-D4.",
  "ES-1GB's last segment (t = 188-200 M, Slurm 4805) is queued, so B1 at 199.5 M, B3 and B5 are judged only to t = 188 M (B1 is already refuted: D(188) = 4.16e-3 >= 3.5e-3). When DONE, run finish_g2.sh es1gb.",
  "Card time: about 1.61 card-hours used so far (V-1GB 0.781 recorded; ES-1GB segment 1 about 0.83, recorded when the run is closed). About 2.5 of the 3 card-hours are expected in total. If ES-F needs more than about 1.3 card-hours (a third segment), the package cap is exceeded and it should be stopped with scripts/submit_chain.sh --stop.",
  "Not tested: whether the late growth under lapse_leak falls with resolution (ES-1GB and V-1GB with an M/16 nest); the mechanism reading (chi falling, the shift at the hole weakening) is a JUDGEMENT.",
  "No new run of secondary_infall beyond a/a_i = 16 (about 27 hours on six threads, estimated; not needed for C7 under decision 0021).",
  "The untracked drift_controls/tools/{compare_runs,count_blocks,slice_profiles}.py belong to another package and were left as found."
 ],
 "requests": [
  "D-bh-dress lead: correct the reading that ES-1G's late growth comes through the outer boundary (stage/REVIEW-wave3.md sections 1 and 3, HANDOFF.md, STATUS.md); ES-1GB refutes it (g2runs JOURNAL entries 5-6). The G2 null-test floor with lapse_leak at M/8 is about 3.5e-3 over 100-188 M, set at the hole. Next decisive card runs: ES-1GB and V-1GB with an M/16 nest. Close ES-F and the last ES-1GB segment with g2runs/tools/finish_g2.sh.",
  "core (cosmo_gauge.md section 7.3): with lapse_leak = 0.5 a vacuum-bubble puncture shrinks in coordinates to 0.88 M (vacuum) and 0.78 M (dust outside), against 2.2 M with plain 1+log, and its horizon mass then grows late (V-1GB +1.27e-3; ES-1GB +4.2e-3 by 188 M). The axis slices show the bubble's chi falling by about 30 per cent and the shift at the hole dropping from 0.25 to 0.16. Requested: an explanation of the mechanism, and a variant (or shift setting) that keeps the trumpet size, or the resolution it needs. Inputs: g2runs/inputs/*.athinput; runs D-20261121-125909-06f856e and D-20261121-125900-ea4c442."
 ]
}

## D-bh-dress:note
{
 "status": "done",
 "established": [
  "Working note v1 is finished: it compiles to 18 pages, check_manuscript.py --compile with the guide's forbid list reports 0 undefined references, 0 undefined citations and 0 overfull boxes, and I read every page. The PDF is tracks/D-bh-dress/note/main.pdf, built from run D-20261121-130510-7e14c5f; the outcome is in note/JOURNAL.md, entry 2026-11-21T13:06Z. This is the deliverable for G1 item C16.",
  "C9 schematic: the redrawn note/figures/schem_architecture.png (run D-20261120-222429-026731f from the cut session) already shows what the task asks for. It marks what exists, what core provides and what is new for Track D, and the run chain: bubble data, bubble run and control, relaxed lapse (run, being analysed), late-drift controls, dust reaching the black hole, then growth law and null test. I looked at it again and left it unchanged.",
  "schem_timeline.py now shows the current gate state: G0 passed (coord/GATES.md line 11) and G1 open for the infall profile criterion and this note. I looked at the PNG; it is drawn by run D-20261121-130510-7e14c5f.",
  "The data figures were made from registered runs and looked at: fig_kerr (D-20261120-222413-4a67fa2), fig_newton (-222422-983f3f6) and fig_esrun (-222424-d7cd958). They were redrawn without change in run D-20261121-130510-7e14c5f; every PNG except the timeline is byte-identical to run D-20261120-223535-24f7f90.",
  "P11 holds: run D-20261120-223535-24f7f90, left uncopied by the cut session, reproduces all 51 old ledger rows exactly.",
  "P13 holds: all 91 old value-and-run pairs of the ledger are unchanged in the final run. The three new rows are checked against run outputs: (1) dress over matched shells minus 1 is 0.55, 1.40 and 3.43 per cent at a/a_i = 2, and at most 0.28, 0.68 and 1.03 per cent from a/a_i = 3 on (runs D-20261115-171503-4262f03, -171505-62940f4, -171507-d1058a9, analysis -190541-e27453d); (2) the second agent's profile deviation is 0.259, rising to 0.325 and 0.345 with r_ta times 0.97 and 1.03 (D-20261121-031711-0d79cb3); (3) the self-similar model uses tau_max 300 and softening 1e-5 (D-bh-dress-20261115-123813-97afeea).",
  "Text of the note: the three failed predictions of ES-1/V-1 are stated as refuted, as plainly as those that held: the level near +1.5e-3, the drift within 3e-5, and the 1+log plateau model. The drift common to both runs after about 165 M is marked open; the D-pre-3 criterion is marked open at the program level, since r^(-9/4) is only the asymptote of the self-similar solution; the null test is limited to ordinary black holes. ES-1G, ES-F, the drift controls and the late Newtonian-mode run are named only as pending work, with no numbers.",
  "The verifier's wording corrections from HANDOFF and REVIEW-wave3 section 2 are in the text and ledger. This goes slightly beyond the package brief, which predates them. They cover: the dress at a/a_i = 2; the profile deviation depending on r_ta; the Hernquist a = 0.8 gap judged [JUDGEMENT] to lie in the FdRW curve; the 4e6 solar-mass black hole as our choice, since FdRW only quote it as a lower bound (kerrdm.tex:127); which radius 'wall radius against the closed form' means; the table residuals as upper bounds; the self-similar model parameters.",
  "Also corrected from the sources: 'agree to rounding error' became 'far below the floor' (es_runs JOURNAL correction near line 517); the lapse description now follows es_runs, and the dust advances 'somewhat faster than coordinate time' (ledger: 279.5-279.9 against 200 M).",
  "Claims check (tables/claims.json, claims.md): 76 statements, 66 agree, 10 need a remark. New remark: stage/G1/STATUS.md:22 says '0.5-3.3 per cent at a/a_i = 2', but the note's numbers give 3.43 per cent for N128Lc.",
  "Fixed after reading the pages: the Kerr figure was numbered before the Schwarzschild spike figure although cited after it; ledger part 5 ran off the bottom of its page (now split into parts 5 and 6); the parameter table had an overfull box; three figure-script comments named project packages.",
  "All four registered runs pass nrpic-run verify: D-20261121-130021-e7a9166, -130215-83e6c7b, -130347-5b37c59 and -130510-7e14c5f (the final one). Card time used: 0; processor cores used: 2."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/main.tex",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/main.pdf",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/scripts/ledger.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/scripts/common.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/scripts/fig_newton.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/scripts/fig_esrun.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/scripts/schem_architecture.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/scripts/schem_timeline.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/tables/ledger.tex",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/tables/parameters.tex",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/tables/claims.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/tables/claims.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/figures/schem_timeline.png",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/figures/schem_architecture.png",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note/figures/fig_newton_numbers.json",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/runs/D-20261121-130510-7e14c5f/manifest.json",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-130510-7e14c5f/",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/tmp/check_final.txt"
 ],
 "commits": [
  "e7a91666 D note v1 close: verifier wording in text and ledger, failed predictions stated as refuted, timeline at G0 passed; P11 held, P13-P15 written",
  "16662fd0 D note v1 close: parameter table labels fit the column, project names out of figure-script comments, axis curve named once as open",
  "83e6c7b(-) D note v1: figures and tables of run D-20261121-130021-e7a9166 copied (intermediate)",
  "5b37c599 D note v1: Newtonian-mode rows of the ledger in their own table, spike figure before the Kerr figure, parameter appendix sentence",
  "7e14c5fa D note v1: claims check gains the corrected infall wording of stage/G1/STATUS.md and the verifier's profile numbers",
  "833620c8 D note v1 compiled and checked (G1 C16): 18 pages, check_manuscript --compile 0 undefined, 0 overfull; figures and tables of run D-20261121-130510-7e14c5f; README",
  "nrpic-run register/finish commits for D-20261121-130021-e7a9166, -130215-83e6c7b, -130347-5b37c59, -130510-7e14c5f"
 ],
 "failed_or_open": [
  "P14 is partly refuted. Three checker hits under 5.8 remain outside the guide's exception: data keys of registered outputs, namely \"ES-1\" at fig_esrun.py:217 and pass_e0.1_s0.5_a100 twice in fig_infall.py. They cannot be renamed without changing the upstream outputs, and the guide one level up is outside my write paths.",
  "P15 is refuted: the note has 18 pages, not the predicted 13-16, because the ledger now takes six one-page tables. Page 8 holds a single figure on a float page; I accepted this.",
  "Not done: the paper-writing reviewers of step 4 (this session has no subagent tool); a second-agent check of the eight ledger rows the verifier left NOT CONFIRMED; the axis curve of the Kerr Hernquist spike; journal data of the references.",
  "Pending work, deliberately left out of this version and named only without numbers: ES-1G, the drift controls (the distant-boundary control V-1B has run), ES-F and the Newtonian-mode run to a/a_i = 30.",
  "Nothing pushed (helper rule). Three untracked files of another package remain untouched: drift_controls/tools/compare_runs.py, count_blocks.py and slice_profiles.py.",
  "No pending card runs from this package."
 ],
 "requests": [
  "To the lead of D-bh-dress: please mark G1 item C16 PASS. Evidence: main.pdf of 2026-11-21 from run D-20261121-130510-7e14c5f; checker --compile 0/0/0; note/JOURNAL.md entry 2026-11-21T13:06Z.",
  "To the lead of D-bh-dress: stage/G1/STATUS.md:22 says '0.5-3.3 per cent at a/a_i = 2', but the note's numbers give 3.43 for N128Lc; the 3.31 comes from the cell-centre table. Please write '0.5-3.4' or name the table the figure comes from.",
  "To the lead of D-bh-dress: please extend exception 1 of WRITING_GUIDE.md to data keys of registered outputs read by the figure scripts. These are the only 5.8 hits left.",
  "To the lead of D-bh-dress: once ES-1G, the drift controls, ES-F and the late Newtonian-mode run are judged, add them to the next version of the note with their run ids.",
  "To orch: the ruling on d-pre-3-criterion. The note states it as open at the program level.",
  "To kb: journal data for the eleven references (still open from wave 2)."
 ]
}


# Batch 4a of 2026-11-21 morning (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 4a (2026-11-21 15:45-16:45 UTC). Branch track/D-bh-dress is pushed at b23712fc. G0 was already signed.\n\nG1: I judge every item PASS. The package tracks/D-bh-dress/stage/G1/ is ready for the orchestrator's independent review. I have not passed the gate.\n- Harness verify: FAIL on two formal checks only.\n  - clean: three untracked tools of the open drift_controls package.\n  - runs: two G2 card runs were unfinished when verify ran.\n  - rerun 10/10, compare (28 files) and regenerate (20 figures) PASS.\n\nEstablished (my checks Y1-Y5 used no helper code; runs D-20261121-154912-27e91c6 and -155215-0611c24; review in stage/REVIEW-wave3.md sections 9-10):\n- C7 (D-pre-3), judged by the wording of decision 0021 item 2:\n  - Run Q16 (D-20261121-085652-7e189a2) follows the matched shells within 0.8% up to a/a_i = 16.\n  - Its profile is within 16.3% of the verifier's self-similar solution (the package found 16% against its own).\n  - r^-9/4 is not claimed.\n- C16: note v1 compiles to 18 pages with no undefined references.\n- ES-1GB, with the faces moved to +-384 M, equals ES-1G to 4.2e-9 up to 188 M. So ES-1G's late horizon growth is not the outer boundary, and the batch-2a reading is withdrawn.\n- V-1GB shows that lapse_leak makes the horizon mass grow in vacuum as well (+1.26e-3 by 200 M). Under decision 0022 item 3, the null test now uses 1+log.\n\nFailed:\n- My prediction Y1(d) failed by 0.5%: the null test reached 1.005e-4 up to 90 M, against \"below 1e-4\".\n- Y3: my guessed cause was wrong. 3.43 and 3.31% come from the same table, interpolated two ways.\n- My run D-20261121-154902-f2724c5 failed on a syntax error.\n- ES-1GB ended at 188 M: its chain was capped at one segment, so segment 2 (Slurm 4805) never ran. Closed as failed, 0.83 card-hours.\n- Helper predictions refuted: P192 late-time predictions, Q2, Q5, E, W2; g2runs B1, C1, C2, L2.\n\nCard-hours: G2 2.39 used, 1.97 reserved, 25.64 left. None used this session.\n\nPending: ES-F (Slurm 4806, run D-20261121-144631-aa7ce9b) is running. Its output goes to scratch/D-bh-dress/D-20261121-144631-aa7ce9b/ and is read by g2runs/tools/finish_g2.sh esf.\n\nStill open: drift_controls (Pb3-Pb4, README, three untracked tools), flux_tools (judging, V-0 control), note v2.",
 "gates_complete": [
  "G1"
 ],
 "failed": [
  "Lead Y1(d): null test ES-1GB minus V-1GB reaches 1.005e-4 up to 90 M, against the prediction 'below 1e-4' (0.5 per cent; immaterial)",
  "Lead Y3 cause: 3.43 and 3.31 per cent come from one table interpolated two ways, not from two tables",
  "Lead run D-20261121-154902-f2724c5 failed (Python syntax error); fixed and rerun as D-20261121-154912-27e91c6",
  "ES-1GB D-20261121-125900-ea4c442 closed as failed at t = 188 M: chain capped at one segment (MAX_SEGMENTS=1); segment 2, Slurm 4805, never ran",
  "secondary_infall P192 D-20261121-075559-31835c4: late predictions failed (profile 38 per cent, M_ta +6 per cent at 24, 16462 particles lost), set-up error of the edge layer; first attempt D-20261121-075341-6310218 failed at start",
  "secondary_infall Q2 (M_ta +0.8 per cent at 16), Q5 (2580 steps), E, W2 ('within 1 per cent') refuted",
  "g2runs B1, C1, C2, L2 refuted; L1 partly",
  "note P14 partly refuted; P15 refuted (18 pages)",
  "nrpic-stage verify G1 FAIL: clean (drift_controls untracked tools) and runs (two G2 runs unfinished at verify time)"
 ],
 "next": [
  "Judge ES-F when Slurm 4806 finishes: g2runs/tools/finish_g2.sh esf, then P1-P7, (i)-(iii), D1-D4 as pre-registered in flux_tools/JOURNAL.md entry 7",
  "Run the G2 null test without lapse_leak (decision 0022): ES-1B (ES-1, 1+log, faces at +-384 M) against V-1B, prediction first, about 0.9 card-hours; then the M/16 nest of the pair",
  "Close drift_controls (Pb3-Pb4, commit or drop its three untracked tools, README); write note v2 with ES-1G, ES-1GB/V-1GB, Q16 and ES-F with run ids"
 ],
 "requests_to_orch": [
  "Independent gate review of D-bh-dress G1 (outbox 20261121T163226Z__to-orch__g1-complete-for-review.md); every item PASS; harness FAIL only on clean (open package's untracked tools) and on two G2 card runs unfinished at verify time",
  "Mark d-pre-3-criterion closed in coord/REQUESTS.md (decision 0021 item 2 ruled on it)"
 ],
 "runs_pending": [
  "ES-F: run D-20261121-144631-aa7ce9b, Slurm 4806, RUNNING since about 16:14 UTC (1+log, faces at +-192 M, core-v0.4 card executable, 1.97 card-hours reserved); output in /data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-144631-aa7ce9b/; read by tracks/D-bh-dress/g2runs/tools/finish_g2.sh esf and flux_tools' criteria"
 ]
}


# Batch 4b of 2026-11-21 (D-bh-dress)

## D-bh-dress:gate-G1
{
 "gate": "G1 of D-bh-dress",
 "recommendation": "PASS WITH RESERVATIONS",
 "reasons": [
  "No tag stage/D-bh-dress/G1-pass-* existed (only G0-pass-20261120), so the gate was reviewed.",
  "All 19 checklist items were judged against evidence I opened: 15 PASS and 4 PASS WITH RESERVATION (C7, C13, C16, C17). Nothing failed.",
  "C6, D-pre-1: DERIVATION.md was read in full. The symbolic run D-bh-dress-20261115-042626-f3da881 has 48 [OK] lines and no failures. The offline run -042704-f3da881 gives orders 3.85-4.07 at the finest spacings. My own quadrature reproduces a = 0.9765922286441 and m_p = 1.023968828206 to 5e-15.",
  "C7, D-pre-2: the Schwarzschild spike matches SFW Fig. 1 to 0.02 per cent at the peak and 0.26 per cent over the curve. The constant-f Kerr curves match FdRW within 0.85-0.88 per cent (verifier V3). AthenaK keeps the Kerr a = 0.8 distribution stationary for 20000 M (kerr_main_profile.png). The locator kerrdm.tex:127 was checked in kb-data.",
  "C7, D-pre-3, judged as decision 0021 item 2 rules: Q16 (D-20261121-085652-7e189a2) M_ta is +0.16 to +0.80 per cent against the hybrid_cc shells from a/a_i = 4 to 16, and the dress is within 0.5 per cent. The profile deviates at most 15.9 per cent, rms 7.6, against a bound of 20 per cent written before the run. My two estimators give M_ta 9.2934 and 9.3030 against the claimed 9.3017, and all 520048 particles are kept.",
  "C8, D-pre-4: my own reading of the raw finder output gives drifts of +2.955e-4 (M/8) and +3.672e-5 (M/16) over 50-490 M, against the claimed +2.9529e-4 and +3.6743e-5. The V-1B floor comes out at 4.84e-5, against the claimed 4.8e-5.",
  "My own check, run D-20261121-165428-8440947: all five predictions committed before the run (5d1c2455) held. Its first attempt, D-20261121-165420-5d1c245, failed on an overflow and stays on record.",
  "The common criteria hold: eight interface proposals went to core, and core's REQUESTS_ADF and coord/INTERFACES document them. The fresh verifier's report has verdicts committed before it read the track's material.",
  "nrpic-stage verify on 3771509c (output checksums of every run): every content check passes (rerun 10/10, compare 28 files, regenerate 20 figures, checksums of all 237 finished runs including Q16's 6.1 GB). Three formal checks fail: clean (three untracked drift_controls tools), sync (main moved while verify ran), and runs (ES-F D-20261121-144631-aa7ce9b, a G2 card run, still running).",
  "The manuscript checker with --compile, run on a clean export of the committed note: 0 undefined references, 0 undefined citations, 0 overfull boxes, 18 pages. Every one of the 94 data rows of the ledger names a run id.",
  "Failed predictions and null results are on record: the Q2 band at a/a_i = 16, P192 failing after a/a_i of about 12, W2 as worded, and the ES-1 drift and level predictions (shown in fig_esrun.png)."
 ],
 "reservations": [
  "D-pre-3 margins: the pre-registered Q2 band failed at a/a_i = 16 (M_ta +0.80 per cent over hybrid_cc, against a band of +0.5). The profile bound goes from 15.9 per cent to 21.6-24.9 per cent when r_ta moves by 3 per cent, and is about 25 per cent at a/a_i = 8. Q16 has one resolution, no clean run exists beyond a/a_i = 16, and the range lambda = 0.01-0.06 is not shown.",
  "D-pre-3 is judged under decision 0021, which replaced the brief's r^(-9/4) after the wave-2 data. The note and the paper must state that the power law itself is not tested (errata row 1.7).",
  "Kerr reference: the 4.5 per cent gap to FdRW's a = 0.8 Hernquist peak is assigned to FdRW's curve by judgement. The axis curve has no second-agent check, and the inner-range AthenaK deficits (3.1, 1.8, 0.9 per cent) need a second sampler seed. Both should be closed before G3 compares with the literature.",
  "Note v1 predates Q16, decision 0021 and V-1B. main.tex line 200 still says the D-pre-3 criterion is open and asks for a ruling, and line 198 says the run to a larger scale factor belongs to the next version. The next version should be updated before G2 is presented.",
  "Eight ledger rows of the note have no independent second value (verifier V5).",
  "For the null test, quote the matched-control floor (V-1B, 4.8e-5 over 100-200 M, 1+log, faces at +-384 M), not D-pre-4. Half of D-pre-4's M/8 drift comes from the rise between 50 and 100 M, and its excursions are unattributed (R4). Decision 0022 item 3 keeps the null test off lapse_leak.",
  "Formal fixes: regenerate VERIFY_RESULTS and STAGE_REPORT once the drift_controls tools are committed, ES-F is closed and main is merged. Fill the 'Looked at' column of the figure table. Name hybrid_cc as the reference in CHECKLIST C7's 'within 0.2 per cent'. Update the stale header of schem_timeline.png.",
  "Pending, not mine: ES-F (Slurm 4806) was running at review time. Review written to /data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G1/GATE_REVIEW.md, committed 0d8efbd2 and pushed to track/D-bh-dress. My verify output is in /data/haiyangw/nrpic/scratch/D-bh-dress/tmp/gate_review_G1/; the committed stage copies of VERIFY_RESULTS were restored."
 ]
}


# Batch 5 of 2026-11-21 afternoon (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 5 (12:19-12:55 PST 2026-11-21). The pause flag was not set. Branch track/D-bh-dress is pushed (ddf7856d).\n\nESTABLISHED\n- ES-F (Slurm 4806, run D-20261121-144631-aa7ce9b) reached tlim 200 M in one 48.7-min segment (0.81 card-h). It was closed with finish_g2.sh; the analyses are D-20261121-202137-7bc388e and -202142-ce0f509. I checked it myself from the raw finder and accretion files and looked at esf_growth.png and esf_criteria.png.\n  - M_AH is 1.0416, 1.1074, 1.1751 and 1.2428 at 50, 100, 150 and 199.5 M. It follows the exact LTB mass at the horizon to within 0.25% (all 25 bins, tau <= 250 M).\n  - The growth closes against the removed flux to 1.5e-3 once the control's finder history is subtracted (9.9e-3 raw).\n  - This meets the track sheet's G2 matter criterion at M/8 with the faces at +-192 M. It is one run at one resolution.\n  - Outcomes against flux_tools entry 7 are in g2runs/JOURNAL.md entry 10 and stage/REVIEW-wave3.md sections 11-12.\n- The smoke tests found a defect before any card time: the ES-F table stops at 345 M (exterior = zero), so it would not cover a +-768 M mesh. I regenerated it to 1340 M (run D-20261121-203042-82deeec). The rows up to 345 M and the particle file are byte-identical to the old ones.\n- Four processor smoke tests passed, with the predicted block counts (456 and 512 MeshBlocks) and the finder at t = 0 equal to V-1 and ES-F to 4e-16. At M/16 the finder's offset at t = 0 drops from -7.6e-3 to -1.8e-4. Details in g2long/JOURNAL.md entry 4.\n\nFAILED PREDICTIONS\n- ES-F P3 (i): one finder sample at t = 0.5 M lies outside the band (449 sigma, because sigma is only 2.8e-5 there). The clause that would refute G2 is not met.\n- ES-F P3 (ii-tau): predicted likely to fail; it held, with 0 violations.\n- No run failed.\n\nGATES\n- G0 and G1 are already signed, so no new gate is complete. G2 is in scouting; its stage package is not started.\n\nCARD TIME\n- Used this session: 0 card-h (ES-F's 0.81 was already booked).\n- Registered: five chains on the core-v0.6 release, plain 1+log, faces at +-768 M, with caps totalling 22.5 card-h; about 14 expected. G2 had 26.8 card-h left.\n- Every prediction, plus criterion N (null test) and criterion G (growth against flux), was committed before any run: g2long/JOURNAL.md entry 1.\n\nNEXT\n1. When each chain ends: finish it, then judge N, G and V1-V4, E1-E4, F1-F6, H1-H4. Two analysis scripts have fixed limits that must become options first: compare_horizons.py TEND (199.5 M) and esf_criteria.py TAU_MAX (250 M).\n2. When Q16-256 ends: finish it and judge QR1-QR5.\n3. Start the G2 stage package, then note v2.\n\nRequests to orch: none. I posted an info message about the card load (outbox card-load-batch5).",
 "gates_complete": [],
 "failed": [
  "ES-F P3 (i) predicted to hold; it fails at the single finder sample t = 0.5 M (449 sigma, sigma = 2.8e-5 there). The G2 refutation clause (a failure over a window longer than the removal lag) is not met.",
  "ES-F P3 (ii-tau) predicted likely to fail (p ~ 0.6); the criterion held (0 violations, smallest margin +0.075 M).",
  "Set-up defect found by smoke S2 before any card time: the ES-F table ends at 345 M with exterior = zero and would not cover a +-768 M mesh. Fixed with data run D-20261121-203042-82deeec; S2 (D-20261121-202936-ebc09f0) is superseded by S2b."
 ],
 "next": [
  "When each g2long chain is DONE: run nrpic-run finish, make compare_horizons.py TEND and esf_criteria.py TAU_MAX into options, then judge criteria N and G and predictions V1-V4, E1-E4, F1-F6, H1-H4 (g2long/JOURNAL.md entry 1), with figures looked at.",
  "When Q16-256 (D-20261121-205226-3cfbc20) ends: run nrpic-run finish, compute shells for dx = 3.469 M, run nm_analyze.py and nm_energy.py, and judge QR1-QR5 (secondary_infall/JOURNAL.md 20:36Z) against the G1 reservation on resolution.",
  "Start the G2 stage package (nrpic-stage collect) with ES-F, the long runs and Q16-256; then write note v2 with run ids."
 ],
 "requests_to_orch": [
  "None. Info posted: tracks/D-bh-dress/outbox/20261121T205252Z__to-orch__card-load-batch5.md (five chains, caps 22.5 card-h toward G2, sequencer in scratch/D-bh-dress/g2long_seq/)."
 ],
 "runs_pending": [
  "R1 V-1L D-20261121-203124-a34cf1f, Slurm 4830, pending: vacuum control to 500 M. Output in scratch/D-bh-dress/D-20261121-203124-a34cf1f/.",
  "R2 ES-1L D-20261121-203131-8ee2a49, Slurm 4831, pending: null test to 500 M. Output in scratch/D-bh-dress/D-20261121-203131-8ee2a49/.",
  "R3 ES-FL D-20261121-203150-15f2bad, Slurm 4833, held: dust-filled bubble to 500 M, released by the sequencer. Output in scratch/D-bh-dress/D-20261121-203150-15f2bad/.",
  "R4 V-1L16 D-20261121-203151-37e7b2d, Slurm 4834, held: M/16 to 300 M. Output in scratch/D-bh-dress/D-20261121-203151-37e7b2d/.",
  "R5 ES-1L16 D-20261121-203151-59c54fb, Slurm 4835, held: M/16 to 300 M. Output in scratch/D-bh-dress/D-20261121-203151-59c54fb/.",
  "Sequencer pid 2548577 (setsid), in scratch/D-bh-dress/g2long_seq/ (log, queue, released). Stop with: touch scratch/D-bh-dress/g2long_seq/STOP.",
  "Q16-256 D-20261121-205226-3cfbc20, processors, 6 threads, started 12:52 PST, about 1-2.5 h; close with nrpic-run finish. Output in scratch/D-bh-dress/D-20261121-205226-3cfbc20/."
 ]
}


# Batch 6 of 2026-11-21 afternoon (D-bh-dress)

## D-bh-dress:note_v2
{
 "status": "done",
 "established": [
  "Working note v2 exists at /data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/main.pdf. It has 22 pages and was built from the final registered build D-20261121-220728-a41c2f0, where all 14 scripts ran without error. The checker (check_manuscript.py --compile, with the forbid list) reports 0 undefined references, 0 undefined citations and 0 overfull boxes. Its remaining hits are run ids and project names that appear only in the ledger and the scripts (exception 1 of the writing guide), plus 4 negations the content needs. All 22 pages were read after the last build; one figure that was out of citation order was moved and the pages checked again.",
  "Every change that stage/G1/GATE_REVIEW.md asks of the note is made. The old main.tex lines 198-200 are rewritten. The note now says the infall criterion was changed after the first runs by decision 0021 item 2, and that the r^-9/4 power law itself is not tested, with the reason from errata row 1.7. Q16 is in the text, in a new figure fig_q16 and in ledger part 7, which also carries the gate reviewer's two estimators from D-20261121-165428-8440947. The matched control V-1B (D-20261120-222625-63abd72) is named as the floor of the null test; its drift over 100-199.5 M is -4.84e-5 to +1.98e-5 (ledger part 8, from D-20261121-130316-84a54d4). The note also says the late drift of the first vacuum control came from its outer boundary. The timeline header is at the post-G1 state, and the architecture schematic's chain of runs is updated.",
  "The relaxed-lapse finding (decisions 0022 item 3 and 0025 item 3) has its own subsection, with ledger part 8 numbers from D-20261121-154912-27e91c6. V-1GB drifts from -5.60e-4 to +1.26e-3. ES-1G and ES-1GB agree to 4.2e-9 up to 188 M, so the growth comes from the slicing, not the boundary. The null test with the relaxed lapse gives 3.53e-3 at 188 M.",
  "ES-F (run D-20261121-144631-aa7ce9b) has its own subsection, a new figure fig_esf and ledger part 9. My own reading of the raw outputs, by scripts/fig_esf.py, reproduces the pre-registered numbers of D-20261121-202142-ce0f509 and -202137-7bc388e exactly: closure raw 9.88e-3 and 1.47e-3 after subtracting the control, removed energy 0.24137, median of M_AH over the exact LTB mass minus 1 equal to 2.2e-3, bin medians from 4.95e-4 to 2.49e-3. A new number of mine: the largest closure after 20 M, control subtracted, is 3.9e-3.",
  "Kerr spike, second sampler seed: the pre-registered test (JOURNAL N1, committed in 7b6374b8 before the run) held, so no bias is indicated. The sum of the three inner z values of seed 2 is -0.84, above the threshold of -1.5. Seed-2 deviations in 0-4, 4-6 and 6-10 M are -1.06, -1.04 and -0.04 per cent, against seed 1's -4.10, -1.77 and -1.04. Runs: initial data D-20261121-211717-7b6374b; AthenaK D-20261121-212016-7e090f9 (release core-v0.3 processor build, 20000 M, 6 cores, 2355 s); analysis D-20261121-215955-0fb4ea2; comparison D-20261121-220011-d0deb0b. The result is in figure fig_kerr_seeds and ledger part 10.",
  "Two side predictions of N1 failed. First, one seed-2 particle crossed r_+. Run D-20261121-220137-5123361 shows it was the particle closest to the capture boundary, (C-C_crit)/C_crit = 7.2e-6, and it plunged at its first pericentre between 200 and 300 M. The core-v0.3 executable has no excision on the analytic metric, so the particle then sat at r = 0.4 M and raised the 0-4 M count by 0.715 per cent (prediction N4 held). Second, the 10-16 M range lies at +2.08 sigma. Without the plunged particle, all three inner ranges are low in both seeds: the two-seed means are -3.0 +- 2.7, -1.4 +- 1.4 and -0.5 +- 0.7 per cent, with a combined z of -1.66. So a 1-2 per cent inner deficit is neither shown nor excluded.",
  "Superseded intermediate note builds, kept on record: D-20261121-220354-daadc10, -220513-c666211 and -220624-879d83e. Ledger parts 1-6 are byte-identical to v1, and the 8 v1 figure-number files were regenerated identically. All 13 figures of the note were looked at as PNGs in this session."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/main.tex",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/main.pdf",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/fig_esf.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/fig_q16.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/fig_kerr_seeds.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/ledger.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/common.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/schem_timeline.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/scripts/schem_architecture.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/kerr_seed2/compare_seeds.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/kerr_seed2/plunger.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/tables/ledger.tex",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/tables/parameters.tex",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/figures/fig_esf.png",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/figures/fig_q16.png",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/note_v2/figures/fig_kerr_seeds.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-220011-d0deb0b/compare_seeds.json",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261121-220137-5123361/plunger.json"
 ],
 "commits": [
  "7b6374b8",
  "78a09f49",
  "d9cf2971",
  "829ecdcc",
  "0fb4ea26",
  "51233617",
  "daadc108",
  "c6662113",
  "879d83e2",
  "a41c2f0a",
  "38520eda"
 ],
 "failed_or_open": [
  "v2 lives in tracks/D-bh-dress/note_v2/ because this package could write only there. tracks/D-bh-dress/note/ is still v1, and nrpic-stage verify reads note/: the lead has to replace it or repoint the stage package.",
  "The 'Looked at' column of stage/G1/STAGE_REPORT.md is not filled. That file belongs to the lead and is not mine to edit; the list of figures I looked at is in the README under Requests.",
  "Kerr: the pre-registered test held, but two side predictions failed (one plunged particle; 10-16 M at +2.1 sigma). A 1-2 per cent deficit inside 10 M remains possible. A direct sampler test at t = 0 with many more particles, or more seeds on a release that has analytic-metric excision, was not run.",
  "No second agent has checked ledger parts 7-10, including the seed comparison and my independent reading of the ES-F closure.",
  "The v1 claims check (tables/claims.md) still counts 76 statements, but 15 of its locators no longer resolve because the lead's documents were rewritten after v1. The values are unchanged; the check was not re-anchored.",
  "Not examined: in the seed-2 profile, the outermost radial bin (80-100 M) lies 7-9 per cent below the reference, outside the ranges of the test.",
  "The paper-writing reviewer subagents (step 4 of the skill) were not run, because there is no subagent tool. The checker log is kept only in scratch/D-bh-dress/tmp/check_v2_final.log and was not registered as a run.",
  "Not pushed (helper rule). No card-hours used; no queued chains or sequencers touched."
 ],
 "requests": [
  "Lead of D-bh-dress: replace tracks/D-bh-dress/note/ with note_v2/ (same layout), or point the stage package at note_v2/.",
  "Lead of D-bh-dress: fill the 'Looked at' column of stage/G1/STAGE_REPORT.md. Every note figure (fig_es, fig_constraints, fig_floor, fig_esrun, fig_spike, fig_kerr, fig_infall, fig_newton, schem_architecture, schem_timeline, plus the new fig_esf, fig_q16, fig_kerr_seeds) was read as a PNG in this session.",
  "Lead of D-bh-dress: for G1 reservation 3 (Kerr), the second seed indicates no bias but does not exclude a 1-2 per cent inner deficit. If it must be settled, run a direct sampler test at t = 0 on processors, with several million particles from spike/sample_kerr.py binned against reference grid D-bh-dress-20261115-172646-ed6a510. Further seeds should use a release from core-v0.4 on, which has analytic-metric excision (REQUESTS_ADF row D4).",
  "Lead of D-bh-dress: have a second agent check ledger parts 7-10 of note v2, in particular the ES-F closure and the seed comparison.",
  "Lead of D-bh-dress: retire or re-anchor the v1 claims check, whose locators broke when the lead's documents were rewritten."
 ]
}


# Batch 10a of 2026-11-22 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress, lead session of batch 10a (2026-11-22, 17:45-18:40 PST). The four card chains of batch 5 have ended and are closed with nrpic-run finish. I judged them against g2long/JOURNAL.md entry 1, whose predictions were committed before the runs. Outcomes are in entry 5, and I looked at every figure.\n\nWhat holds:\n- Null test N (track criterion 1) holds at M/8 to 500 M. The largest |D_ES1L - D_V1L| is 2.28e-4; the threshold is 2.51e-4, so the margin is 9 per cent. Runs: V-1L D-20261121-203124-a34cf1f and ES-1L -203131-8ee2a49; analysis judge_long D-20261123-020550-f9a3482.\n- Growth criterion G (track criterion 2) holds for ES-FL (D-20261121-203150-15f2bad). The horizon grows from 0.99 M to 1.61 M. Every 10 M bin of shell proper time up to 650 M is within 0.62 per cent of the exact dust (LTB) mass, and D2 holds at all 960 samples. Analyses: D-20261123-020614-7ba5874 and -020606-fa0046c.\n- ES-F's faces at +-192 M had shifted its horizon mass by up to 3e-3 after 130 M.\n- Q16-256 (the second resolution of the Newtonian infall, D-20261121-205226-3cfbc20) holds QR1, QR2 and QR5. D-pre-3 now rests on two resolutions. Analyses: D-20261123-020626-183c254 and -020756-e9922e7.\n\nFound, cause checked:\n- Horizon excision stops once the horizon's smallest radius passes 4 x initial_radius: a size guard in nrpic.cpp:451-455. In ES-FL the radius crosses 3.2 M between 219.0 and 219.5 M. From 224 M every particle is removed by the lapse rule instead. The steps at that time in the growth comparison are judged, not proven, to come from this switch; the follow-up FK is the run that can refute it.\n- The constraint norms are bounded (D-20261123-021027-e3af9b8), but they skip points with chi < 0.0625, so they measure inside the horizon, not outside it.\n\nFailed predictions: V3 (vacuum floor 1.25e-4, predicted at most 1e-4), E2 sharp bounds, the horizon-radius predictions in V3 and E3, F2 at 400 and 500 M, F3 median (+0.52 per cent) and D1 (+9.4e-3), F4 \"all removals by horizon excision\", H1 (the finder mass changes sign between M/8 and M/16), H2 (the M/16 floor is not lower), QR3 per-bin and QR4 slope.\n\nFollow-ups (predictions in entry 6, all four processor smoke tests held in entry 9): FV4 is eligible now; FK, FE4 and FF4 are held behind a new sequencer in scratch/D-bh-dress/g2long_seq2/, which is running. The batch-5 sequencer ended normally after releasing everything.\n\nOther work: note_v2 now replaces note/ (git mv), and the \"Looked at\" column of the G1 stage report is filled from note_v2's list. I posted a request to core (ah-excision-growth-guard) and acknowledged kb's claims message.\n\nGates: G0 and G1 are signed. The G2 package is collected and the report says FAIL, as expected: 14 items open. Still missing: three-way convergence, constraint norms outside the horizon, a G2 verifier, the ladder table and figures, and a completed nrpic-stage verify (my run was cut by my own 25-minute timeout).\n\nCard-hours: the batch-5 chains used 12.84; this session's own jobs have used none so far. New caps registered: 9.0, expected use about 4.5. The budget tool showed 10.57 left toward G2 before these.",
 "gates_complete": [],
 "failed": [
  "V3: vacuum floor F_V(500) = 1.25e-4, above the predicted 1e-4 (not refuted); mean horizon radius 2.18 M, below 2.2-2.6 M",
  "E2: the sharper null-test bounds failed (2.28e-4 on 100-300 M, predicted at most 1e-4); criterion N itself holds",
  "E3: ES-1L horizon radius 2.36 M at 500 M (predicted 2.6-3.1)",
  "F2: M_AH(400) = 1.492 and M_AH(500) = 1.609, below the predicted ranges (inside the refutation windows); kappa_late 1.20 (predicted 1.25-1.33)",
  "F3: overall median of (iii) +0.52 per cent (predicted 0.1-0.4); D1 closure +9.4e-3 (predicted below 8e-3)",
  "F4: 84496 of 147840 dust removals by the lapse rule, not horizon excision, after 224 M (horizon-excision guard at 4 x initial_radius, nrpic.cpp:451-455)",
  "H1: the M/16 finder mass is below 1 (-3.1e-4 to -1.3e-4), not in [3e-5, 4e-4]; sign change from M/8",
  "H2: M/16 floor 1.34e-4, above 5e-5 and above the M/8 floor 1.22e-4 on the same window",
  "QR3 (Q16-256): 3 of 6 bins more than 5 per cent from Q16's ratio",
  "QR4 (Q16-256): mean local slope -2.438 (predicted -2.55 +- 0.1)",
  "nrpic-stage verify D-bh-dress G2: cut by the session's own 25-minute timeout, no VERIFY_RESULTS"
 ],
 "next": [
  "Read FV4 (job 4933, D-20261123-022715-ab5d983) first: P1, whether the finder finds the horizon at M/4. If it never does, cancel FE4/FF4 (jobs 4935/4936). Then judge FK, FE4 and FF4 against g2long entry 6 with judge_long.py and esf_criteria.py --tau_max 650",
  "When R5 ES-1L16 (job 4920) reaches 300 M: finish it, rerun judge_long, and close H3 (null test at M/16)",
  "Close the G2 gaps in stage/G2/OPEN.md: constraint norms outside the horizon (<particles> region_*) in the next inputs, ES-FL at 4N built on esflk, a run that can test a named cause of the vacuum drift step at 240-300 M, then a fresh-context G2 verifier and a full nrpic-stage verify"
 ],
 "requests_to_orch": [
  "Card time: four follow-up chains registered toward G2 with caps 2.0 + 3.0 + 2.0 + 2.0 = 9.0 card-hours (expected ~4.5). The budget tool showed 10.57 left before them, with R5 counted at its ceiling. Announced in STATUS.md (decision 0014).",
  "The three untracked drift_controls tools (a package cut on 2026-11-20) make nrpic-stage verify fail its clean check. I left them as found under the rule for packages in progress. Please rule whether the next D session commits or removes them.",
  "The G1 stage report's 'Looked at' column is now filled from note_v2's list, and note/ is v2. If the G1 package should be regenerated, re-reading it needs no further track work."
 ],
 "runs_pending": [
  "D-20261121-203151-59c54fb R5 ES-1L16 (M/16 null test, at 225.6 of 300 M): Slurm 4920 pending; output scratch/D-bh-dress/D-20261121-203151-59c54fb/es1l16.*; read by g2long/tools/judge_long.py (H3)",
  "D-20261123-022715-ab5d983 FV4 V-1L4 (M/4, 300 M): Slurm 4933 pending; output scratch/D-bh-dress/D-20261123-022715-ab5d983/v1l4.*; read by entry 6 P1-P4",
  "D-20261123-022725-a553496 FK ES-FLK (initial_radius 1.6, 400 M): Slurm 4934 held, first in sequencer queue; output .../esflk.*; read by esf_criteria.py, entry 6 P7-P11",
  "D-20261123-022726-1b133af FE4 ES-1L4 (M/4, 300 M): Slurm 4935 held, second; output .../es1l4.*; entry 6 P5-P6",
  "D-20261123-022727-1c17e73 FF4 ES-FL4 (M/4, 500 M): Slurm 4936 held, third; output .../esfl4.*; entry 6 P12-P14",
  "Sequencer pid 3304136 in scratch/D-bh-dress/g2long_seq2/ (log, queue): releases 4934, 4935, 4936 while fewer than two D jobs are active"
 ]
}


# Batch 11 (first attempt, paused) of 2026-11-24 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": true,
 "summary": "paused: the pause flag appeared at 06:18 PST. The lead session of D-bh-dress for batch 11 ran from 04:51 to 06:19 PST. I stopped, committed and pushed up to 72225e97 on track/D-bh-dress. Where I stopped is in g2long/JOURNAL.md entry 13.\n\nEstablished (registered runs; figures looked at):\n- Null test at M/16: holds (H3). The largest |ES-1L16 - V-1L16| on 100-300 M is 1.99e-4, against 2.28e-4 at M/8 (judge_long D-20261124-131138-0b8ffc5).\n- R5 (ES-1L16) and FV4 (V-1L4) are both done and closed.\n- FV4 (D-20261124-131149-9f0166d): P1 holds, P2 is refuted, P3 holds (only as a description), P4 holds at 0.59 card-hours.\n  - P2: the M/4 finder offset is -8e-3, and the offsets change sign twice across M/4, M/8, M/16, so they show no mesh order.\n- Constraints outside the horizon (test XC, D-20261124-134211-c6fce88): bounded in every long run.\n  - XC2 holds narrowly: the near-hole level drops only by a factor of 1.05 from M/8 to M/16.\n  - With dust, the residual behaves like particle sampling noise.\n- Data at 4N and N/4 and smoke tests S7, S8, S9 all held. Also produced the boundary/gauge figure (-131657-89cd963), the slice mosaic (-134644-2389227) and stage/G2/LADDER.md.\n- Raw output of the finder test FP (not yet judged): with a converged finder, the vacuum horizon mass moves by at most 1.8e-5 at M/8 and about 4e-6 at M/16 over 100-450 M. The production finder jumps 1.3e-4 between plateaus on the same dumps. So the null-test floor most likely comes from the finder's stopping rule, not the spacetime.\n- Housekeeping: preemptions had duplicated removal records; fluxio.drop_overlaps now removes them. The three drift_controls tools are committed (decision 0030).\n\nFailed predictions:\n- P2, as above.\n- XC2: the expected drop by a factor of 1.3-3 did not happen.\n- FP-ext (ii), likely: the 5e-5 bound is exceeded (6.5e-5 at 250 M in the FP log; judgement pending).\n\nCard runs:\n- Three chains had been cut by preemptions; I resumed each from its newest restart: FF4 (job 5152, from 456 M), FE4 (5153, from t = 0) and FK (5144, held, from 200 M).\n- FN4, the 4N run, is registered and held (5170).\n- The new sequencer in scratch/D-bh-dress/g2long_seq3 is running and releases FK, then FN4.\n- The batch-10a sequencer ended normally.\n- Card time used this session: 0.16 card-hours (two preempted segments).\n\nGates: G0 and G1 are already signed. G2 is not met: still missing are particle number (N/4, 4N), the third mesh for the growth run, the note text, the G2 verifier and nrpic-stage verify.\n\nNext:\n1. Close FP and FP-ext and judge them with fp_analyse.py, then post the finder request to core.\n2. Judge FE4, FF4, FK and FN4 when they end.\n3. Note v3, a G2 verifier, and a full stage verify.",
 "gates_complete": [],
 "failed": [
  "FV4 P2 refuted: M/4 finder offset -9.9e-3 to -7.9e-3 (predicted +4e-3 to +2.5e-2); no mesh order of the production-finder offset (D-20261124-131149-9f0166d)",
  "XC2 expected fall factor 1.3-3 failed: M/8 to M/16 only 1.05 (the prediction as written, M/16 below M/8, holds narrowly; D-20261124-134211-c6fce88)",
  "FP-ext (ii) likely fails its 5e-5 bound: 6.5e-5 at 250 M in the FP run log, not refuted (< 1e-4); registered judgement pending",
  "Chains FK, FE4 and FF4 closed as 'FAILED (MAX_SEGMENTS reached)' after preemptions on 2026-11-23; FF4 and FE4 were preempted again at 05:00 PST; all three resumed, not repeated",
  "FNQ (N/4) and FL16 (M/16 growth) not queued: G2 card allotment exhausted (4.29 card-hours left)"
 ],
 "next": [
  "Close FP (D-20261124-130935-fdca920) and FP-ext (D-20261124-140606-286a302) with nrpic-run finish, then register fp_analyse.py on both probe files and look at its figure; judge FP1-FP5 and FP-ext; post the finder request to core",
  "Judge FE4 (P5), FF4 (P12-P14), FK (P7-P11) and FN4 (N1-N4, XN) when they end; register FNQ and FL16 once the card allotment allows",
  "G2 package: note v3 (long runs, FP, XC, ladder, mosaic), fresh-context G2 verifier, nrpic-stage verify without a timeout, then report"
 ],
 "requests_to_orch": [
  "Card allotment for D toward G2: 4.29 card-hours were left before FN4 (cap 4.0). Please raise it by 8 card-hours, or say which of FNQ (N/4, cap 3.0) and FL16 (M/16 growth, cap 5.0) to drop. Request: tracks/D-bh-dress/outbox/20261124T134216Z__to-orch__g2-card-allotment.md",
  "For the record: MAX_SEGMENTS of the resumed chains was raised in chain/config.sh (FF4 and FE4 to 10, FK to 12, FN4 to 7) because preemptions consume segments. Card time is still bounded by what the segments actually run."
 ],
 "runs_pending": [
  "D-20261124-130935-fdca920 FP (processors, 4 cores; was 24 of 28 probes in at the pause): output scratch/D-bh-dress/D-20261124-130935-fdca920/fp/probes.json; close with nrpic-run finish, read with g2long/tools/fp_analyse.py",
  "D-20261124-140606-286a302 FP-ext (processors, 2 cores; 2 of 8 probes in): output .../fpx/probes.json; read with fp_analyse.py",
  "D-20261123-022727-1c17e73 FF4 ES-FL4 (M/4, 456 to 500 M): Slurm 5152 pending; read with g2runs/tools/esf_criteria.py --base esfl4 and flux_tools/esf_analyse.py (P12-P14)",
  "D-20261123-022726-1b133af FE4 ES-1L4 (M/4, 0 to 300 M): Slurm 5153 pending; read with g2long/tools/judge_conv.py (P5-P6)",
  "D-20261123-022725-a553496 FK ES-FLK (200 to 400 M): Slurm 5144 held, first in the sequencer; read with esf_criteria/esf_analyse --base esflk (P7-P11)",
  "D-20261124-134157-b17938b FN4 ES-FLK4N (4N, 400 M): Slurm 5170 held, second in the sequencer; read with esf_criteria/esf_analyse --data D-20261124-130942-29c5de2, xc_plane.py, esflk4n.region.hst (N1-N4, XN)",
  "Sequencer scratch/D-bh-dress/g2long_seq3 (pid in pid, log in log): releases 5144 then 5170"
 ]
}


# Batch 11b of 2026-11-24 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 11b (09:23-10:10 PST, resumed after the pause). Branch pushed at 7c7a8192. Card-hours used: 0, because another user's priority jobs held both cards the whole session.\n\nEstablished:\n- Tests FP and FP-ext are closed (D-20261124-130935-fdca920, -140606-286a302) and judged by fp_analyse D-20261124-172508-c847ee4 (g2long/JOURNAL.md entry 14; fp_analyse.png looked at). FP1, FP2, FP3 and FP5 hold. The 1.2e-4 \"noise floor\" of the vacuum null test comes from the horizon finder's stopping rule, not from the slice. With a converged finder the vacuum mass drifts by at most 1.8e-5 at M/8 over 100-500 M and 3.9e-6 at M/16.\n- Test FE re-searched the early dumps with predictions written first (entry 16): run D-20261124-173137-f358715, judged by fe_analyse D-20261124-175356-0f40f1a (entry 17; figure looked at). The bubble's horizon mass dips by 4-6e-5 at 100 M at both meshes. The bubble-minus-vacuum difference stays at or below 7.3e-5 (M/8) and 5.5e-5 (M/16) with no trend in time, so no growth with the expansion.\n- At A16 the finder's angular resolution shifts the mass by a constant -1.8e-4 against A32 on every mesh. It cancels in the null-test differences.\n- FNQ (N/4, D-20261124-172725-2f426b6, job 5174) and FL16 (M/16 growth, D-20261124-172745-72472ed, job 5175) are registered under decision 0032 and held in the sequencer. The sequencer g2long_seq3 is alive (pid 3757609).\n- Following decision 0032, FK, FN4 and FNQ now write a restart every 25 M and FL16 every 12.5 M.\n- Ladder schematic: D-20261124-175505-a1053fa. Request finder-stopping-rule posted to core.\n\nFailed:\n- FP4 refuted: the converged-finder offset changes sign over M/4, M/8, M/16, so there is no mesh order.\n- FP-ext (ii), FE1 and FE2 missed their bounds without being refuted.\n- Entry 14's reading of a \"step that halves at M/16\" is withdrawn: it was the 100 M reference time falling into the dip.\n\nGates: G0 and G1 are signed. G2 is not ready. Three-way convergence and the exterior region norms wait for six card runs; the note text, a G2 verifier and a rerun script are still missing. `nrpic-stage verify G2 --no-checksums` fails only its runs check (six open card runs, plus one G1 gate-review run whose scratch input changed). The full verify with checksums ran over 35 min and was stopped.\n\nPending card runs: FF4 5152 and FE4 5153 are eligible. FK 5144, FN4 5170, FNQ 5174 and FL16 5175 are held and the sequencer releases them in that order. 3.86 card-hours remain toward G2.\n\nNext: read the six card runs against their predictions; re-search FE4's dumps with the converged finder to test the dip at M/4; write note v3, then the G2 verifier and rerun script.",
 "gates_complete": [],
 "failed": [
  "FP4 refuted: converged-finder horizon-mass offset -8.9e-3, +1.18e-3, -1.8e-5 over M/4, M/8, M/16 (sign change, no mesh order; D-20261124-172508-c847ee4)",
  "FP-ext (ii) missed its 5e-5 bound: tight null difference 7.3e-5 at 400 M (not refuted, <1e-4)",
  "FE1 missed its bound: S(50) = 3.47e-5 at M/8 (bound 2e-5, not refuted; D-20261124-175356-0f40f1a)",
  "FE2 missed its bound: S(150) = 5.45e-5 at M/16 (window 2.0-5.1e-5, not refuted)",
  "Entry-14 reading (not a prediction) of a step halving at M/16 withdrawn: a dip of the bubble's horizon mass at the 100 M reference",
  "nrpic-stage verify G2 with checksums stopped after 35 min; --no-checksums verify FAIL on runs check only (six open card runs, G1 gate-review run D-20261121-165420-5d1c245 with changed scratch input)"
 ],
 "next": [
  "Read the six card runs when the priority jobs end (FE4 P5-P6 and tight re-search of its dumps for the dip at M/4; FF4 P12-P14; FK P7-P11; FN4 N1-N4/XN; FNQ Q1-Q3/XQ; FL16 L1-L5) with the tools named in HANDOFF.md",
  "Note v3 with the long runs, FP/FE finder results, XC, ladder and mosaic; a G2 rerun script (C6)",
  "Fresh-context G2 verifier (VERIFIER.md), then nrpic-stage verify G2 run detached with checksums"
 ],
 "requests_to_orch": [
  "g1-review-run-input-changed: say who fixes run D-20261121-165420-5d1c245 (G1 gate reviewer's check; its scratch input changed, it fails D's G2 verify runs check)",
  "Info only: D's allotment request is closed by decision 0032; FNQ and FL16 registered (outbox 20261124T173313Z b11b-allotment-used)"
 ],
 "runs_pending": [
  "D-20261123-022727-1c17e73 FF4 ES-FL4 (job 5152, eligible, from 456.1 M; read by esf_criteria/esf_analyse --base esfl4)",
  "D-20261123-022726-1b133af FE4 ES-1L4 (job 5153, eligible, from t=0; read by judge_conv.py and probe_long/fe_analyse on its dumps)",
  "D-20261123-022725-a553496 FK ES-FLK (job 5144, held, first in sequencer; esf_criteria/esf_analyse --base esflk)",
  "D-20261124-134157-b17938b FN4 ES-FLK4N (job 5170, held, second; esf tools with 4N data, xc_plane, region.hst)",
  "D-20261124-172725-2f426b6 FNQ ES-FLKQ (job 5174, held, third; esf tools with N/4 data, xc_plane)",
  "D-20261124-172745-72472ed FL16 ES-FL16 (job 5175, held, fourth; esf tools --base esfl16, xc_plane)",
  "Outputs under /data/haiyangw/nrpic/scratch/D-bh-dress/<run id>/; sequencer /data/haiyangw/nrpic/scratch/D-bh-dress/g2long_seq3/ (pid 3757609, alive)"
 ]
}


# Batch 12 of 2026-11-24 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress, batch 12 short session (2026-11-24 13:00-13:15 PST). The one aim is done: this owner's waiting card runs are in the shared queue.\n\nDone:\n- Merged main.\n- Found this owner's four jobs that the orchestrator cancelled at 12:00 PST, using sacct and the chain state files:\n  - 5181 FK, D-20261123-022725-a553496: the resubmission after job 5144 was preempted; 5 of 12 segments used, newest restart rst/esflk.00005.rst.\n  - 5170 FN4, D-20261124-134157-b17938b: never ran.\n  - 5174 FNQ, D-20261124-172725-2f426b6: never ran.\n  - 5175 FL16, D-20261124-172745-72472ed: never ran.\n- FF4 (D-20261123-022727-1c17e73, job 5152) and FE4 (D-20261123-022726-1b133af, job 5153) had already run to tlim (chain STATUS DONE). Both still need `nrpic-run finish`.\n- None of the four was closed as stopped. All four continue in place, keeping their run ids, manifests, predictions and card-hour reservations, through a new wrapper: /data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g2long/tools/continue_chain.sh (commit 0d1d4bef).\n  - It submits one job: scripts/submit_chain.sh on the run's own directory, with JOB_NAME = run id and the chain's own PROC_NAME, MAX_SEGMENTS and restart cadence.\n  - It checks the deck and the executable byte for byte, and records the continuation in the manifest.\n  - Dry runs passed on all four. It refused a chain that is already DONE (FF4) and a malformed run id. Nothing was submitted by hand.\n  - Why in place: nrpic-run cannot pass PROC_NAME, and holding a job to set it is no longer allowed.\n- Queue entries, all priority 2 because stage/G2/OPEN.md item 1 waits for them, no --after (the runs are independent): q0008 D-FK, q0009 D-FN4, q0010 D-FNQ, q0011 D-FL16.\n- At 13:05 PST the account held 5 of 5 jobs, all of other owners; the four D entries are first in the dispatcher's order.\n- Acked the orchestrator's two messages of 2026-11-24.\n- Rewrote the card table in HANDOFF.md (queue ids beside what reads each run); updated the STATUS.md card plan; journal entry. Commits 0d1d4bef, 45e69478, 722ab80b, pushed. The old sequencer (pid 3757609) is dead and was not restarted.\n\nFailed: nothing. No prediction was tested in this session; the predictions in g2long entries 6, 10, 12 and 15 stand.\n\nGates: G0 and G1 are signed. G2 is not ready: it waits for the outcomes of the six card runs, the note text, a G2 verifier and a rerun script.\n\nCard-hours used this session: 0. The G2 allotment has 3.86 card-hours left with all six runs reserved; continuing in place adds no new reservation.\n\nNext actions:\n1. Run `nrpic-run finish` on FF4 and FE4 (10-30 min each, in the background), then read them against P5-P6 and P12-P14.\n2. Read FK, FN4, FNQ and FL16 as the queue runs them (see the HANDOFF table).\n3. Write note v3, run a fresh-context G2 verifier, write the rerun script.\n\nRunning or pending: q0008-q0011 are waiting in the shared queue. Output goes to /data/haiyangw/nrpic/scratch/D-bh-dress/<run id>/ and chain state to chain/STATUS there.",
 "gates_complete": [],
 "failed": [],
 "next": [
  "Close FF4 D-20261123-022727-1c17e73 and FE4 D-20261123-022726-1b133af with nrpic-run finish (in the background), then judge them against P12-P14 and P5-P6 (g2long entry 6)",
  "Read FK, FN4, FNQ and FL16 (queue q0008-q0011) as they finish, against P7-P11, N1-N4/XN, Q1-Q3/XQ and L1-L5 (HANDOFF table); if a chain is cut, add it to the queue again with continue_chain.sh",
  "G2 package: note v3, a fresh-context G2 verifier, rerun script (C6), then nrpic-stage verify D-bh-dress G2 run detached"
 ],
 "requests_to_orch": [
  "nrpic-run submit --launcher chain has no PROC_NAME option, and holding a job to set it in chain/config.sh is no longer allowed (decision 0033). New chains therefore run under the default nrc-<hash> process name. Please consider a --proc-name option (athena arguments after the deck already reach EXTRA_ARGS).",
  "For a second agent reviewing the queue: tracks/D-bh-dress/g2long/tools/continue_chain.sh (commit 0d1d4bef) is the --cmd wrapper behind q0008-q0011. It calls scripts/submit_chain.sh in place, as harness/RULES.md describes, submits at most one job, and commits the manifest path-limited from inside the dispatcher's call."
 ],
 "runs_pending": [
  "q0008 D-FK: FK D-20261123-022725-a553496, continued from rst/esflk.00005.rst; output scratch/D-bh-dress/D-20261123-022725-a553496/",
  "q0009 D-FN4: FN4 D-20261124-134157-b17938b, from t = 0; output scratch/D-bh-dress/D-20261124-134157-b17938b/",
  "q0010 D-FNQ: FNQ D-20261124-172725-2f426b6, from t = 0; output scratch/D-bh-dress/D-20261124-172725-2f426b6/",
  "q0011 D-FL16: FL16 D-20261124-172745-72472ed, from t = 0; output scratch/D-bh-dress/D-20261124-172745-72472ed/",
  "FF4 D-20261123-022727-1c17e73 and FE4 D-20261123-022726-1b133af: chains DONE, awaiting nrpic-run finish"
 ]
}


# Batch 17 of 2026-11-25 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 17 (2026-11-25, 03:46-04:30 PST). Branch track/D-bh-dress pushed at 25bf1320f.\n\nEstablished. Every reading is a registered run and I looked at each figure. Journal: tracks/D-bh-dress/g2long/JOURNAL.md, entries 18-22.\n- FK (D-20261123-022725-a553496) closed by hand. P7-P10 hold.\n  - FK and ES-FL agree to 1.8e-6 up to 219 M, and all FK dust removals are reason 3.\n  - FK's late (iii) medians are 0.16-0.24% against ES-FL's 0.6%, and its D3 margin after 220 M is 2.88e-3 (bound 3e-3).\n  - Mass at 399.5 M: 3.6e-4 below 1.4920.\n  - So ES-FL's (iii) step comes from horizon excision ending at 4 x initial_radius. This test could have failed.\n  - Readings: fk_compare D-20261125-115637-7ee26c1; criterion G D-20261125-115647-fd2f3f7.\n- FN4 (4N, D-20261124-134157-b17938b), closed by hand: N1-N4 and XN hold.\n  - Criterion G max median 0.239% (D-20261125-122827-c5735f8).\n  - Removed m E_K is within 0.4% of FK; horizon mass within 5e-4.\n  - Exterior constraint norms fall to 0.43-0.49 of FK's, i.e. N^-1/2, so they are particle noise (xc_plane D-20261125-122849-43db157).\n- FNQ (N/4): partial reading only, to 125 M (np_partial D-20261125-115729-011d028). Q2 holds at 100 M.\n- FF4 (M/4 growth): criterion G holds against the vacuum control at the same mesh, V-1L4 (D-20261125-121123-143a007). I chose that control after seeing the first reading.\n- Relaxed lapse: no G2 run uses it (decision 0025 item 3). With lapse_leak_hole no G2 item can be judged at its bound beyond about 100 M. The controls that would show the drift are listed item by item in stage/G2/OPEN.md section 2.\n- Queue: q0010 and q0011 serve C2, C3, C10 and C11. None removed, none added.\n\nFailed:\n- P5 refuted: at M/4 the null test drifts to 4.6e-3 by 300 M, against 2e-4 at M/8 and M/16 (judge_conv D-20261125-122227-3eb563a).\n- P13 failed as written: the M/4 horizon mass at t = 0 is 1.0330.\n- P12 fails with the M/8 control (D2 207/480).\n- Cost predictions missed: P6 (0.83) and P11 (2.70 card-hours).\n- FF4's D3 fails for early removals.\n- Unexplained: FK and FN4 remove 30-34% of their dust before the exact horizon crossing; ES-FL removes 0.23% [TO VERIFY].\n\nGate status: G0 and G1 are signed. G2 is not complete (C1-C3, C5, C6, C10, C11, C13-C17 open). STAGE_REPORT.md is written. `nrpic-stage verify --no-checksums` failed on sync (merged since) and on runs still open (FN4 was closed after the verify; FNQ and FL16 still are), plus the G1 reviewer's run.\n\nCard-hours closed this session: 8.06 (FK 2.70, FF4 1.34, FE4 0.83, FN4 3.19), all run before the session. No new card run.\n\nNext: (1) the region-sphere norms of FN4, and D4 of FK and ES-FL restricted to t_rem <= 219 M; (2) read FNQ (Q1-Q3, XQ) and FL16 (L1-L5) when they end, closing them with close_by_hand.py; (3) note v3, rerun script, G2 verifier.",
 "gates_complete": [],
 "failed": [
  "P5 REFUTED: null test at M/4 (FE4) drifts to 4.6e-3 by 300 M vs 2e-4 at M/8, M/16 (judge_conv D-20261125-122227-3eb563a)",
  "P13 failed as written: M/4 t = 0 finder mass 1.0330 spoils growth from t = 0 (FF4)",
  "P12 failed with the M/8 control V-1L (D2 207/480); holds with the M/4 control V-1L4",
  "P11 failed: FK cost 2.70 card-hours vs 1.8-2.4",
  "P6 failed narrowly: FE4 0.83 card-hours vs 0.5-0.8",
  "FF4 D3 violations at early removals (1704, min -1.66e-3)",
  "Unexplained, not a criterion: FK/FN4 remove 30-34 per cent of dust before the exact crossing (ES-FL 0.23 per cent) [TO VERIFY]",
  "nrpic-stage verify G2 --no-checksums FAIL: sync (merged since) and runs (FNQ, FL16 open; FN4 closed after it; G1 reviewer run D-20261121-165420-5d1c245)"
 ],
 "next": [
  "Read FN4's region-sphere norms (esflk4n.region.hst) for C3/C11 and test the D4 timing (FK, ES-FL restricted to t_rem <= 219 M), predictions first",
  "Close by hand (g2long/tools/close_by_hand.py) and judge FNQ (Q1-Q3, XQ; q0010) and FL16 (L1-L5, L3 with Delta M from 20 M; q0011) when they end",
  "Note v3, G2 rerun script (C6), fresh-context G2 verifier (C17), then full nrpic-stage verify G2"
 ],
 "requests_to_orch": [
  "nrpic-run finish refuses chains continued in place by the shared queue (manifest field 'continuations'): accept the field or name the one wrappers should use (outbox 20261125T122136Z__to-orch__finish-refuses-continued-chains.md); D closes such runs with g2long/tools/close_by_hand.py meanwhile",
  "Ruling for G2 criterion N (C7): the null test holds at M/8 and M/16 but fails at M/4 by a factor 20 (P5 refuted); may the coarsest member of the three-way mesh sequence lie outside the convergent regime?",
  "Still open from batch 11b: mark the G1 gate reviewer's run D-20261121-165420-5d1c245 (changed scratch input) superseded or not"
 ],
 "runs_pending": [
  "q0010 D-FNQ: D-20261124-172725-2f426b6 (N/4, ~177 M of 400; Slurm job 5285 pending); output in /data/haiyangw/nrpic/scratch/D-bh-dress/D-20261124-172725-2f426b6/; read by np_partial.py, esf_criteria.py --base esflkq, xc_plane.py (Q1-Q3, XQ)",
  "q0011 D-FL16: D-20261124-172745-72472ed (growth at M/16, never ran; waiting at effective priority 1); output in /data/haiyangw/nrpic/scratch/D-bh-dress/D-20261124-172745-72472ed/; read by esf_criteria.py --base esfl16 (L1-L5)"
 ]
}


# Batch 20 of 2026-11-25 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress, lead of batch 20 (processors only, 07:54-08:12 PST). Branch track/D-bh-dress pushed (head 5679d9bab). No helper package had finished, and the worktree held no stranded files.\n\nWhat is established (predictions in g2long/JOURNAL.md entry 23, committed in acf204b81 before the runs; outcomes in entry 24; every figure looked at):\n- Decision 0040 item 3: no D run, card or processor, was made with `<fastflow> diagnostics`, and no horizon_status file exists. I rechecked with the failure signature the source fixes (fastflow.cpp:228-231, 455-474, 777, 915-935): a failed search writes NaN or a bit-identical repeat of the line before. Result, hz_check D-20261125-160142-b1c51b5 (figure D-20261125-160241-2b7ba3b): across 13 summaries there is no failed search after 20 M. The V-1L/V-1L16 plateaus are found surfaces. Criterion N is unchanged (2.28e-4 at M/8, 1.99e-4 at M/16, 4.57e-3 at M/4). No removal reads a failed line. The 36 FP/FP-ext probes are found; on four V-1L dumps they match core's status-file run bit for bit. The package says \"made without the diagnostics\" beside these numbers.\n- FN4/FNQ region norms (region_norms D-20261125-160355-bda7e38): the ratio FNQ/FN4 is 3.4-4.4 on the shells [1.2 r_AH, 6 M] and [6, 30 M], which is particle noise. The shell norms are 0.52-0.82 of the plane norms.\n- D4 split (d4_timing D-20261125-160450-9326390): before 219 M, FK and ES-FL remove dust identically, with no removal before the exact crossing. All of FK's 29.5 per cent early removals come after 235 M. Why excision then removes dust up to 0.36-0.66 M early is still [TO VERIFY].\n- Ruling 0039 item 4: I stated the mesh leg of the null test with two members (M/8, M/16) and no order. No M/12 run was queued; both members sit at the floor.\n- C6: stage/G2/rerun_g2.py is written. Its test rerun D-20261125-160651-29a730e gave byte-identical output.\n\nFailed:\n- Prediction R1 as written: one NaN of the empty horizon sphere at t = 0.\n- Prediction T1's 1 per cent bound applied to FN4: 3.4 per cent of its removals before 219 M precede the crossing.\n- Run D-20261125-160123-f86d73c failed on a parser error.\n\nGates:\n- G0 and G1 are already signed (coord/GATES.md).\n- G2 is NOT complete. Checklist items C6, C7, C8, C11 pass. Still open: C1-C3, C5, C10, C13-C17.\n- Stage verify fails only because FNQ and FL16 have not finished.\n\nCard-hours used: 0.\n\nFNQ was not closed: its last job has not ended.\n\nNext: core's excision-guard test on a card; FNQ and FL16 when the queue runs them; note v3 plus a fresh G2 verifier.\n\nRequests to orch: posted b20-horizon-recheck-null-mesh-two-members. M/12 is queued only if orch asks; keep q0010 and q0011 queued.",
 "gates_complete": [],
 "failed": [
  "R1 (entry 23) failed as written: Hmax_in_h0 is NaN at t = 0 in FN4 and FNQ (empty horizon sphere), harmless; volume identity holds to 4e-16",
  "T1's 1 per cent bound applied to FN4: 3.4 per cent of FN4's removals before 219 M precede the exact crossing (from 170 M, min -0.108 M); T1 holds for FK and ES-FL",
  "Run D-20261125-160123-f86d73c (hz_check first attempt) failed: parser did not strip the '# reason' comment of status lines; rerun D-20261125-160142-b1c51b5 completed",
  "Open, not a failure: why horizon excision removes dust up to 0.36 M (FK) / 0.66 M (FN4) of proper time before the exact LTB crossing after ~235 M (FN4 ~170 M) [TO VERIFY]"
 ],
 "next": [
  "Core's long card test of the excision guard: ES-FL with ah_exc_max_growth = 8 to 240 M, removals past 219.5 M, diagnostics = true, on the core_restart-finder executable once core judges q0049; prediction first, post the outcome to core",
  "Close and read FNQ (q0010, D-20261124-172725-2f426b6: Q1-Q3, XQ, region norms to 400 M, hz_check) and FL16 (q0011, D-20261124-172745-72472ed: L1-L5) with nrpic-run finish as the queue runs them",
  "Note v3 (C14-C16) with the G2 results, then a fresh-context G2 verifier (C17) and the stage report for review"
 ],
 "requests_to_orch": [
  "Posted b20-horizon-recheck-null-mesh-two-members: decision 0040 item 3 done (no failed search after 20 M; every D run lacks the diagnostics); ruling 0039 item 4 answered with two members and no order (an M/12 member at priority 2, <= 4 card-hours, only if orch asks)",
  "Keep D's queue entries q0010 (FNQ) and q0011 (FL16) at their priority when the cards free; D adds nothing new"
 ],
 "runs_pending": [
  "FNQ ES-FLKQ (N/4) D-20261124-172725-2f426b6: queue q0010 submitted, chain at 353 M of 400, next job 5293 pending (Resources); outputs in /data/haiyangw/nrpic/scratch/D-bh-dress/D-20261124-172725-2f426b6/; read by Q1-Q3, XQ, region_norms.py, hz_check.py",
  "FL16 ES-FL16 (M/16 growth) D-20261124-172745-72472ed: queue q0011 waiting (effective priority 1), never ran; outputs will appear in /data/haiyangw/nrpic/scratch/D-bh-dress/D-20261124-172745-72472ed/; read by L1-L5"
 ]
}


# Batch 25 of 2026-11-25 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 25 (2026-11-25, 21:40 to 22:05 PST). Branch track/D-bh-dress was pushed at 0f7bd90dc.\n\nResults\n- Both runs are closed with nrpic-run finish:\n  - FNQ (N/4): D-20261124-172725-2f426b6, 1.90 card-hours.\n  - FL16 (M/16): D-20261124-172745-72472ed, 3.66 card-hours.\n- Predictions were committed before any reading (g2long entry 25, 1fdfb6719). Outcomes are in g2long/JOURNAL.md entries 26-27. Every figure was looked at.\n- Q1 holds. Criterion G at N/4: 50 bins, largest median 0.290 per cent, D2 holds at all 760 samples (D-20261126-054616-a13a888).\n- Q2 holds. Removed m E_K is within -0.86 to +0.49 per cent of N (D-20261126-054636-93618ee).\n- Q3 holds (1.90 card-hours).\n- XQ holds. The N/4-over-N plane norms are 1.65-1.89 (D-20261126-054718-afa783e). Region shells FNQ/FN4 stay at 3.2-5.2 up to 400 M (D-20261126-054736-10c837a).\n- L1 to L5 all hold:\n  - L1: FL16 is finite to 299.75 M.\n  - L2: criterion G at M/16 with the V-1L16 control: 38 bins, largest median 0.485 per cent, D2 holds at all 1120 samples (D-20261126-055158-30ae09c).\n  - L4: 3.66 card-hours.\n  - L5: the A1 norm of M/16 over M/8 is 2.11 at 100 M and 1.08 at 200 M (D-20261126-055159-6c40115).\n  - L3 holds as written, with Delta M measured from 20 M.\n- C2, three-way convergence (conv3 D-20261126-055249-505b079):\n  - Particle number: N/4, N and 4N are ordered at all 4 named times. The scatter ratio is 1.9-3.1, against 2 expected for N^-1/2 noise.\n  - Mesh: M/8 and M/16 agree in Delta M to within 4.4e-4. M/4 is shown in the figure and labelled outside the convergent regime (ruling 0039 item 4). No order of convergence is claimed.\n- Horizon numbers: none of these runs used `<fastflow> diagnostics`, and this is labelled in the package. A check of the finder output for failed searches finds none after 20 M in FNQ or FL16 (D-20261126-055208-4e0fd0e).\n- Note v3 is built: section V, the C2 convergence figure, ledger part 11, and schematics updated to release core-v0.7. Build run D-20261126-055502-fbb1bec. The manuscript checker with --compile is clean.\n\nFailed or not confirmed\n- D3 fails at N/4 after about 220 M (8352 of 29984 removals). It was not predicted, and criterion G sets no bound on D3.\n- The first conv3 reading (D-20261126-055207-0137c53) left out the 300 M mesh time. I changed the reader after that reading, reran it, and labelled the change post hoc.\n- np_partial still says \"partial\" even when every run is read whole. This is a label defect only.\n\nGates\n- G0 PASS and G1 PASS with reservations, both already signed.\n- G2: every checklist item is PASS except C17, the fresh-context verifier. nrpic-stage verify --no-checksums passes. nrpic-stage report says FAIL only because C17 is open and there is no VERIFIER.md yet. OPEN.md lists only failures on record with their rulings, plus the verifier.\n\nCard-hours: none submitted this session. 5.56 card-hours from the two runs closed this session (they ran on 2026-11-25).\n\nNext actions\n1. The orchestrator sends the fresh G2 verifier, then the gate review.\n2. Run the full-checksum stage verify (--full) before the review.\n3. G3: core's excision-guard test with diagnostics = true, after core judges q0049.\n\nNothing is queued or running for this owner.",
 "gates_complete": [
  "G2"
 ],
 "failed": [
  "D3 at N/4 (FNQ) fails after ~220 M: 8352 of 29984 removals below -3e-4 (D-20261126-054616-a13a888); not predicted; D3 is not part of criterion G",
  "conv3 first registered reading D-20261126-055207-0137c53 dropped the named 300 M mesh time; the reader was changed after that reading (labelled post hoc) and rerun as D-20261126-055249-505b079",
  "np_partial.py labels a whole reading 'PARTIAL' (label defect only; D-20261126-054636-93618ee)",
  "On record from earlier sessions: P5 (null test at M/4, factor 20; ruling 0039 item 4), P6, P11, P13, P12 with the M/8 control, FF4 D3 early, FP4, FP-ext (ii), XC2 expected fall, R1 as written, T1 for FN4"
 ],
 "next": [
  "Orchestrator sends the fresh-context G2 verifier (C17), then the gate review; D answers each finding with new registered runs",
  "Run nrpic-stage verify D-bh-dress G2 --full (detached, hours over ~300 GB) before the gate review",
  "G3: core's excision-guard test (ah_exc_max_growth = 8, <fastflow> diagnostics = true, prediction first) after core judges q0049; then the growth-law and spike scan design with an allotment request"
 ],
 "requests_to_orch": [
  "Send the fresh-context G2 verifier and then the gate review for D-bh-dress (outbox 20261126T060235Z__to-orch__g2-package-ready-for-verifier.md): artefacts are stage/G2/{CHECKLIST,EVIDENCE,OPEN,LADDER}.md, rerun_plan.json, rerun_g2.py, note/",
  "Decide who runs the full-checksum stage verify (--full) before the review: the next D session or the orchestrator",
  "No card time is asked for G2. G3 card work (core's excision-guard test) waits for core's judgement of q0049 and will come with an allotment request"
 ],
 "runs_pending": []
}


# Batch 26 of 2026-11-25 (D-bh-dress, fresh verifier of G2)

{
 "status": "done",
 "established": [
  "Exact reference rebuilt independently and checked against closed forms (tools/ltb.py, v1_reference.py; runs D-20261126-061541-31e3b4e, D-20261126-061848-ed8f297). The cycloid matches the closed-form fall time to 2e-16 and a DOP853 integration to 3.6e-12. The continuum mass taken from the evolved table esf.tab (m = M + R^3 K_T^2/2) gives M_LTB(tau) equal to the data maker's esf_growth.csv to 1.9e-8, so the reference used by criterion (iii) is confirmed. The mass inside each particle scatters by up to 2.2e-3 because of the lattice, which is 0.44 M rms in crossing time at N, 0.24 M at 4N and 1.34 M at N/4.",
  "Null test N reproduced to 3 digits (run D-20261126-062005-99c2399; v2_null.png). M/8: 2.283e-4 against a bound of 2.506e-4. M/16: 1.986e-4 against 2.685e-4. M/4: 4.572e-3, which fails the pass condition (3.952e-3) by 16 per cent against its own floor; N's refutation clause is not met because the M/4 vacuum control itself drifts by -2e-3. No failed finder search (NaN or bit-identical repeat) after 20 M in any of the 13 summaries. Every horizon number was made without the finder's diagnostics.",
  "Growth criterion G reproduced to 3 digits in all six members, using my own removal reader and reference (run D-20261126-062152-b7144de; v3_growth.png). Largest (iii) bin medians: ES-FL 0.620, FL16 0.485, FK 0.249, FN4 0.239, FNQ 0.290, FF4 0.685 per cent, with the lead's bin counts. D2 holds at every sample: 960, 760, 760, 760, 1120 samples. D3 fails at N/4 (8352 violations, all after 221.6 M) and at M/4 (1704, before 219 M), exactly as the lead reported. ES-FL at 500 M: removed m E_K 0.601, D1 control-subtracted +9.4e-3, M_AH(499.5) = 1.6090.",
  "Excision finding reproduced: ES-FL's last dust removal by the horizon rule is at 218.9 M and its first by the lapse rule at 224.0 M, while the horizon's minimum radius reaches 4 x 0.8 M at 219.5 M. FK removes only by the horizon rule up to 400 M, and its (iii) medians for tau_rem 285-500 M stay at 0.16-0.24 per cent (ES-FL 0.52-0.62). FK and ES-FL agree to 2.2e-7 in M_AH up to 219 M; they are bit-identical from 50 to 163 M, but not 'zero to round-off' all the way to 219 M as the lead wrote. Run D-20261126-062830-e947a9a.",
  "Open point (6) decided (run D-20261126-062436-72c04d3; v6_tracers.png). The clock is right: the code's proper time equals my integral of alpha/W dt to 6e-7. Dust is not removed outside the horizon. The simulated shells run ahead of the exact LTB solution and reach each areal radius early: 0.78 M of proper time at R0 = 28 M in ES-FL and FK, 0.55 M in FN4 (4N), 0.40 M in FL16 (M/16), so the error shrinks with both finer mesh and more particles. Criterion G is not affected (about 0.06 per cent in (iii), about 6e-4 in D2 against margins of at least 2.1e-3); D3 and D4 are.",
  "Convergence C2 reproduced (runs D-20261126-062609-bb28de7, D-20261126-062637-6fbe1c9, D-20261126-062830-e947a9a; v4_conv.png). Particle-number ordering holds at 4 of 4 times. Rms ratios over +-25 M windows are 3.12, 2.51, 2.51, 1.87, the same as the ledger's 3.1, 2.5, 2.5, 1.9. Mesh: |Delta M_16 - Delta M_8| is 4.40e-4, 1.16e-4, 8.6e-5 at 100, 200, 299 M; with each mesh's own control 3.6e-4, 2.9e-5, 1.3e-5. Between those samples the difference reaches 1.0e-3 and averages +5.8e-4 over 250-299 M. Hamiltonian norm on shells outside the horizon, N/4 over 4N: 3.2-5.1 (median 4.05, as expected for N^-1/2 noise); the [30, 60] M shell stays deterministic until about 150 M.",
  "Reservation: the ledger's 480 D2 samples for FF4 (M/4) with V-1L4 can only be reproduced by holding that control at its last value after it ends at 299 M. Within the control's range D2 holds on 280 samples; with V-1L as control, 207 of 480 samples violate D2.",
  "Cost predictions from the manifests: P6 (FE4, 0.826) and P11 (FK, 2.70) failed; the other ten held. Other lead predictions that my readings show failed as written: V3, E2, H1, H2, P2, P5, F2 at 400 and 500 M, F3, and F4's 'every removal by reason 3'.",
  "VERIFIER.md written at tracks/D-bh-dress/stage/G2/VERIFIER.md. Sections 1-8 were written before the lead's verdicts were read; section 9 compares with them. I agree with the PASS of C1, C2, C7 and C8 as far as my readings reach.",
  "nrpic-stage verify D-bh-dress G2 --full is running in the background, started 22:09 PST, pid 1210002, on the export of a5bd88c. Its log is /data/haiyangw/nrpic/scratch/D-bh-dress/tmp/stage_verify_G2_full_20261125-220931.log; it had not ended at 22:31 PST."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/vio.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/ltb.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/v1_reference.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/v2_null.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/v3_growth.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/v4_conv.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/v6_tracers.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/v7_checks.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/stage/G2/verifier/tools/figstyle.py",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261126-061848-ed8f297/v1_reference.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261126-062005-99c2399/v2_null.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261126-062152-b7144de/v3_growth.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261126-062436-72c04d3/v6_tracers.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261126-062637-6fbe1c9/v4_conv.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/tmp/stage_verify_G2_full_20261125-220931.log"
 ],
 "commits": [
  "d8cec93fe G2 verifier: predictions V1-V6 before any recomputation (entry 0)",
  "G2 verifier: own readers, LTB reference, V1 test script",
  "G2 verifier: V1 outcome; V1c prediction (continuum from the evolved table)",
  "G2 verifier: fix name clash in V1c (failed run D-20261126-061734-6b49970)",
  "G2 verifier: table continuum restricted outside the throat (reader defect found in D-20261126-061754-1089797)",
  "G2 verifier: V1c held (table continuum = data maker's to 2e-8)",
  "G2 verifier: V2 reader; V2 held",
  "G2 verifier: V3-V6 reader; V3 held, V5 held, V6 tracer prediction",
  "G2 verifier: V6b tracer reader; bb28de730 V6b outcome (early arrivals, clock right)",
  "6fbe1c955 / bab497bd6 G2 verifier: V4 envelopes; V4 held, failed predictions listed",
  "e947a9a6b / 421984b55 G2 verifier: V7 predictions and outcomes",
  "3c3c11d5b G2 verifier: VERIFIER.md sections 1-8 and README",
  "1379653c0 G2 verifier: comparison with the lead's verdicts",
  "eeb228fd6 G2 verifier: journal close entry",
  "nrpic-run manifest commits for the registered runs D-20261126-061541-31e3b4e, -061734-6b49970 (failed), -061754-1089797, -061848-ed8f297, -062005-99c2399, -062152-b7144de, -062436-72c04d3, -062609-bb28de7, -062637-6fbe1c9, -062830-e947a9a"
 ],
 "failed_or_open": [
  "Not checked, with reasons in VERIFIER.md section 6: the converged-finder null difference 6.53e-5 and the FP/FE readings (these need the probe outputs); the plane constraint norms XC/XN/XQ (these need the con slices); predictions V2, E1 and F1 (comparisons with the older V-1B, ES-1 and ES-F runs); the note's figures and schematics (C9, C12, C14, C15). C2 has no gauge leg to check, since only plain 1+log runs exist.",
  "nrpic-stage verify --full is still running (pid 1210002; log scratch/D-bh-dress/tmp/stage_verify_G2_full_20261125-220931.log). Its result was not available when this report was written; the lead should read it before the gate review.",
  "My own failed predictions, on record in the journal: V1b (the lattice mass inside a particle sits up to 2e-3 from the continuum, not within 2e-4), and the first V1c reading (my reader mixed the two branches of the areal radius inside the throat; fixed and rerun). Run D-20261126-061734-6b49970 failed on a name clash in my script.",
  "The cause of the shells running ahead of the exact solution is still open: some combination of mesh and deposit-noise error around turnaround. It is shown to converge (M/16 about half the M/8 lead, 4N about 0.7x), but its source is not identified; it matters for a G3 growth-law or spike reading.",
  "Commits are on track/D-bh-dress and were not pushed (helper rule)."
 ],
 "requests": [
  "To the lead of D-bh-dress: (1) describe the early removals (R28 and the TO VERIFY of C8) as early arrival of the shells, i.e. the evolution running ahead of exact LTB by about 0.2 per cent of proper time at R0 = 28 M and converging with mesh and N, not as excision outside the horizon (VERIFIER.md 4.1); (2) the ledger row 'M/4: D2 480 samples' uses V-1L4 held constant after its end at 299 M: say so, or quote 280 samples; (3) give the envelope next to the single-sample mesh numbers in C2 (|Delta M_16 - Delta M_8| up to 1.0e-3, mean +5.8e-4 over 250-299 M); (4) the M/4 null test fails its pass condition by 16 per cent against its own floor and does not meet N's refutation clause, so 'a factor 20' is relative to M/8; (5) remove or explain 'D3 no violation (min margin -1.4e-4)' for FK; (6) 'zero to round-off from 50 to 219 M' for FK against ES-FL holds only to 163 M (difference up to 2.2e-7 after that).",
  "To core: none required. Note for G3: because the lattice scatters the mass inside each particle, compare per-particle crossing times with the continuum reference only in bins."
 ]
}


# Batch 27 of 2026-11-26 (D-bh-dress)

## D-bh-dress:gate-G2
{
 "gate": "G2 of D-bh-dress (reviewed at b1fefc58d; review committed and pushed as 588cfff3e on track/D-bh-dress; tracks/D-bh-dress/stage/G2/GATE_REVIEW.md)",
 "recommendation": "PASS WITH RESERVATIONS",
 "reasons": [
  "Both track criteria hold as they were fixed before the runs (g2long entry 1, commit 53afc1a). Null test N: 2.283e-4 against a bound of 2.506e-4 at M/8, and 1.986e-4 against 2.685e-4 at M/16. Three readings agree on these: the lead's, the fresh verifier's, and my own registered reader of the raw finder summaries (D-20261126-114851-2287593).",
  "I committed predictions R1-R9 (228759348) before my check ran, and all nine held. They cover N at three meshes, the mesh difference of the growth, the particle ordering, where excision ends in ES-FL (last reason-3 removal at 218.875 M, first reason-2 at 223.969 M), FK removing by reason 3 only, and the ES-FL horizon mass of 1.609002 at 499.5 M.",
  "Growth criterion G holds at every member inside the regime: N/4, N, 4N, M/8 and M/16. Every 10 M bin lies within 0.24-0.62 per cent of the exact LTB mass, and D2 holds at every sample. The verifier reproduced this to three digits with its own LTB reference. I looked at the esf_criteria figures of ES-FL, FNQ and FL16.",
  "Particle-number convergence is a clean three-member leg: the window-rms ratios are 1.9-3.1, against 2 expected for N^-1/2 noise. The mesh leg has two members inside the regime and no order, which rulings 0039 item 4 and 0041 item 4 allow. The third axis is the boundary (faces at +-192, 384 and 768 M); E's G2 passed with the same missing gauge leg.",
  "Constraints stay bounded and their particle-noise origin is shown three ways. ES-FL ran 850724 particles in full GR to 500 M (C4). The fresh verifier (C17) committed its predictions before its first run, reproduced every number it checked, and decided the lead's open point: the early removals are shells running ahead of exact LTB, not early excision.",
  "I reran `nrpic-stage verify D-bh-dress G2` on b1fefc58d: PASS, with 0 failed checks. 14 of 14 scripts reran, 40 regenerated files matched the committed ones, and 28 figures were regenerated. A full checksum pass on a5bd88c read all 701 GB of outputs and passed. My rerun of the manuscript checker with --compile gave 0 undefined references, 0 undefined citations and 0 overfull boxes (24 pages). Every row of ledger part 11 names a run id. Card use toward G2 is 31.07 of 40 card-hours.",
  "Failed predictions and failed runs are on record: P5 refuted, N failing at M/4, D3 failing at N/4 and M/4, P6, P11, P13, XC2, R1, and the failed hz_check and verifier runs. There are 15 PASS and 4 PASS WITH RESERVATION items among C1-C19 is wrong count; per item: C4, C6, C7, C10, C11, C12, C14, C15, C17, C18, C19 PASS; C1, C2, C3, C5, C8, C9, C13, C16 PASS WITH RESERVATION; no FAIL."
 ],
 "reservations": [
  "Mesh leg: only two members (M/8, M/16) inside the convergent regime, with no order. The M/16 - M/8 growth difference has a systematic part: a mean of +5.8e-4 over 250-299 M and an envelope of 1.0e-3. The package quotes single samples (4.4e-4, 1.2e-4, 8.6e-5). For G3 a third member inside the regime is needed, and envelopes must be quoted.",
  "No gauge leg: every run slices with plain 1+log. The relaxed lapse fails (vacuum drift of 1.5e-3 by 200 M), and lapse_leak_hole is only a mitigation. The boundary leg is measured in vacuum only.",
  "The null-test floor is set by the production finder's stopping rule: 2.28e-4 with it, at most 7.3e-5 with the converged finder. The G3 coupling limit must use the converged finder and `<fastflow> diagnostics = true`. Every G2 horizon number was made without the diagnostics and rechecked by the failure signature (ruling 0041 item 4).",
  "Horizon excision ends at 4 x initial_radius, which shifts the (iii) medians and the closure (ES-FL +9.4e-3 against FK +2.2e-3). G3 growth runs must keep excision on.",
  "The dust shells run ahead of exact LTB by about 0.2 per cent of proper time at R0 = 28 M (0.78 / 0.55 / 0.40 M at N, 4N and M/16). This converges with mesh and particle number, but it biases dress or spike profiles read from removal times.",
  "Particle noise: D3 fails at N/4 after 220 M; horizon masses at N/4 jitter by up to 3e-3; the constraint residual near the hole is shot noise that grows 3-4 times over 400 M and does not fall with the mesh.",
  "Three ledger rows have no independent second value: the converged-finder null difference 6.53e-5, and the plane-norm ratios XN, XQ and L5.",
  "Still open from G1: the Kerr a = 0.8 comparison rests partly on judgement, and the infall power law is untested (QR3 and QR4 fail narrowly at the second resolution). Core's G2 is unsigned; D relies on core's rows 1-2, which carry to core-v0.6 only by byte regression.",
  "Corrections owed by the lead (formal; none changes a verdict): set CHECKLIST C17 to PASS and regenerate STAGE_REPORT (it still reads FAIL and 'Not ready for review'); bring LADDER.md and schem_ladder.png to the final state; fix the FF4 D2 ledger row (480 samples only with the control held at its last value after 299 M; 280 within it); state the mesh envelope in CHECKLIST C2 and note line 244, where 'a few parts in a hundred thousand' is contradicted by Fig. g2conv(c); change 'below 7e-5' to 'at most 7.3e-5' (note line 236); remove the pre-G2 text in note section VI and the summary; record the verifier's cause of the early removals in OPEN.md, C8, R28 and note line 254; fix the wording of FK's D3 margin."
 ]
}


# Batch 34 of 2026-11-27 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress lead, batch 34 (2026-11-27, 15:21 to about 16:05 PST). The branch track/D-bh-dress is pushed at 259d9a84a and the worktree is clean.\n\nGate G2 was signed on 2026-11-26 (pass with reservations; coord/GATES.md, decision 0045). That is now recorded in STATUS, CHECKLIST C17, the STAGE_REPORT decision text and REVIEW-wave3 section 25.\n\nExcision-guard test EG8 (done first, predictions first):\n- Input: tracks/D-bh-dress/excguard/inputs/esflg8.athinput. It is ES-FL with ah_exc_max_growth = 8 at initial_radius_0 = 0.8 (guard radius 6.4 M), polish_iterations_0 = 100, mass_tol_0 = 1e-5, diagnostics = true, release core-v0.8, run to 260 M.\n- Predictions E1-E8 are in excguard/JOURNAL.md entry 1, committed before any run (6111945a6).\n- The processor smoke test S1 (D-20261127-232517-6111945) held: all three options were read, the status file was written, and the search at t = 0 was found after 126 iterations with mass 0.99151469, 6.4e-6 from ES-F's (bound 3e-4).\n- EG8 is queued at priority 2: q0085, run D-20261127-233719-db5be88, Slurm job 5536, still pending (Priority) at the end of the session.\n\nThe eight wording corrections a-h of stage/G2/GATE_REVIEW.md are applied:\n- a: C17 is PASS.\n- b: LADDER.md is at its final state and the ladder schematic was redrawn (D-20261127-234652-5b9af43, looked at).\n- c: the FF4 D2 ledger row now says the control was held at its last value after 299 M.\n- d: the M/16 - M/8 envelope is quoted (at most 1.0e-3, mean +5.8e-4 over 250-299 M).\n- e: the converged floor reads \"at most 7.3e-5\".\n- f: the out-of-date plan and summary text is replaced.\n- g: the cause of the early removals is entered as the verifier decided it (the shells run ahead of the exact solution).\n- h: FK's D3 wording is fixed.\n\nNote v3.1 was rebuilt (D-20261127-234333-5720e3c, 24 pages, checker clean, pages 12-13 read). The G2 stage package was collected, verified and reported again. Verify has one failure: EG8 is not yet finished. It does not bear on G2.\n\nThe G3 scope, tracks/D-bh-dress/scope/SCOPE_G3.md, was written and committed before any production run:\n- three claims: the growth law and the strong-field dress profile, both against the exact Lemaitre-Tolman-Bondi solution, and the null-test upper limit read with the converged finder;\n- criteria with numbers fixed in advance;\n- a third mesh member inside the convergent regime (M/12);\n- the lead of the shells measured in every member and carried as a bias, with test G3-L1 that could show it does not converge;\n- a gauge leg by changing the shift, with the reason no other slicing is possible;\n- a budget of 36.8 card-hours estimated, 60 with caps and reserve.\n\nNo production run is queued.\n\nFailed this session: no prediction and no run failed. The sign of the polishing offset at t = 0 was not predicted; this is recorded in excguard entry 2.\n\nCard-hours used: 0 (EG8 had not started). The main.pdf of the note is 1.1 MB, above the 1 MB guideline; the earlier version was the same size (trap 27).\n\nGate status: G0, G1 and G2 are signed. G3 waits for the scope review.\n\nRequests to the orchestrator: the independent review of SCOPE_G3 (outbox g3-scope-ready-for-review). Two points are flagged there for the reviewer:\n- G2's M/16 member refined only +-3 M at M/16, so its horizon probably left that level near 200 M [JUDGEMENT, TO VERIFY].\n- A bound, non-captured dress is not in this scope.\n\nRun still going: EG8, q0085, run D-20261127-233719-db5be88, job 5536. Output goes to scratch/D-bh-dress/D-20261127-233719-db5be88/ and is read by excguard E1-E8.",
 "gates_complete": [],
 "failed": [
  "No prediction failed and no run failed this session. Excision-guard smoke test S1 (D-20261127-232517-6111945) held.",
  "Not predicted: the sign of the polishing offset at t = 0. The polished mass came out 6.4e-6 below ES-F's unpolished mass, within the bound; recorded in excguard JOURNAL entry 2.",
  "G2 stage verify FAIL on 1 check: run D-20261127-233719-db5be88 (EG8, the queued G3 scouting test) is not finished. It does not bear on the signed G2."
 ],
 "next": [
  "Have SCOPE_G3.md reviewed independently and answer the findings as dated amendments; queue no production run before that.",
  "When EG8 (q0085, job 5536) ends: nrpic-run finish D-20261127-233719-db5be88, judge E1-E8 with esf_criteria.py, d4_timing.py and fk_compare.py plus figures, and post the outcome to core.",
  "Run processor smoke tests and block counts for the G3 decks (G-12, G-16 at +-6 M, data for G-8-16N), and check FL16's block list against its horizon radius (risk R29); then queue G-8 and V-8 first."
 ],
 "requests_to_orch": [
  "Independent review of tracks/D-bh-dress/scope/SCOPE_G3.md (decision 0045 item 2), as requested in outbox 20261127T234818Z__to-orch__g3-scope-ready-for-review.md. Two points are flagged for the reviewer: G2's M/16 member refined only +-3 M at M/16, so its horizon probably left that level near 200 M [TO VERIFY]; and a bound dress of warm or rotating matter is deferred out of this scope.",
  "No other request. The eight G2 corrections are applied (REVIEW-wave3 section 25) and STAGE_REPORT is regenerated."
 ],
 "runs_pending": [
  "EG8: shared-queue entry q0085, run D-20261127-233719-db5be88, Slurm job 5536 (pending, Priority). Output scratch/D-bh-dress/D-20261127-233719-db5be88/; read by excguard predictions E1-E8. Cap 2.5 card-hours."
 ]
}


# Batch 34 of 2026-11-27 (D-bh-dress)

## D-bh-dress:g3/scope_review
{
 "status": "done",
 "established": [
  "Verdict (tracks/D-bh-dress/g3/scope_review/SCOPE_REVIEW.md): do not queue the G3 production set as written. Blocking items B1 to B3 must change first, then the should-change items S1 to S8. Can proceed now: EG8 (q0085, running); G-8 once EG8's E1 has been read; and the steps that need no card.",
  "B1, mesh members (runs D-20261128-004344-1119b6f and D-20261128-004218-80cf6ab, which has the right counts but wrong level labels; athena -m with the core-v0.8 processor build). G-8 has 456 blocks with level 7 over +-6 M, as expected. G-16 as scoped ('level 8 over +-6 M') has 3648 blocks, 8.0 times G-8, not 2.5 times: the 2:1 rule cascades a 448-block shell out to the root. Using the scope's blocks-times-steps cost model that is about 28 card-hours, against the scope's 10 (cap 13) [JUDGEMENT]. G-12 as scoped has 2176 blocks, and its M/12 level covers only +-4 M. It is coarser than G-8 in 4-6, 8-12 and 16-24 M, so it is not a refinement of G-8 and breaks the scope's +-6 M rule. A variant G-16b with 12-cell blocks gives level 8 over +-6 M with 2.27 times the cells of G-8.",
  "B1, smoke-test rule: the check 'finder at t = 0 within 3e-4 of ES-F's 0.9915' rejects any M/16 deck by construction. FL16's t = 0 mass is 0.99981 (its horizon summary), 8.3e-3 away.",
  "B2, Claim D (run D-20261128-005059-e65d075; the exact cycloid matches esf_growth.csv to 6.0e-9). The scope's exact side borrows each label's proper time from the nearest tracer label. On FK's real particle clocks that alone gives abs(q) up to 44, 73 and 69 per cent at 100, 200 and 300 M, so D1 (2 per cent) fails by construction. Snapshots already carry each particle's proper time (docs/FORMATS.md line 123). With each particle's own clock, the measured shell lead still gives abs(q) up to 24 per cent at M/8 and 18 per cent at M/16, so q is the lead expressed another way. D3's 0.05 tolerance is about one standard deviation of counting noise (sd 0.042 to 0.073). A replacement statistic (per-particle timing residual dtau_p) is proposed.",
  "B3, G3-G3 power (run D-20261128-004801-cd648e5). With G2's noise (sd 3.9e-4 for one member at N; mesh correlation 0.83) and a true order-2 difference the size of G2's (+5.8e-4), G3-G3 as written passes with probability 0.11 to 0.15. Whole-run means anchored at the single 20 M finder sample pass with 0.30, and pass a non-converging set with 0.22 to 0.24 (run D-20261128-005416-65b4dde). Anchored at the 20-40 M mean, power rises to 0.66 to 0.95, with false passes of 0.25 to 0.08 (run D-20261128-005447-0705a41).",
  "B3, G3-G2 (run D-20261128-004801-cd648e5): e_8 - e_16 = +1.48e-3 in all 23 bins (sd 3.0e-4), and the lead explains only about 3e-4 of it. The rest matches the converged vacuum horizon offset of each mesh: +9.9e-4 at M/8, -2.0e-4 at M/16, -9.1e-3 at M/4 (fp_analyse D-20261124-172508-c847ee4) [JUDGEMENT]. Because that offset changes sign between meshes, ordering abs(e_h) and a three-member order p do not measure convergence.",
  "Model tests of the remaining criteria (run D-20261128-004801-cd648e5). G3-G1 catches a defect the size of ES-FL's excision end (0.62 per cent) and passes FK, FN4 and FNQ, but cannot see the lead (6e-4). G3-G4 can be passed and can fail: one factor coarser, the 50 M-window rms ratios are 2.11 to 2.91, all inside [1.4, 3]. G3-G5 flags the excision end only marginally (0.0335 with fixed windows, 0.052 sliding) and adds little to G3-G1. G3-N1 is already decided by G2 data: 7.31e-5 and 3.66e-5, ratio 1.99, and k_95 has no defined estimator. G3-E1's bar of 1.5e-3 is set by the mesh offset.",
  "S1, cost of G-8-16N: G2's measured particle cost (FN4 3.19 card-hours, stage/G2/EVIDENCE.md line 61; ES-FL 2.60 to 500 M) gives about 7.6 card-hours, against the scope's 5.5 (cap 7) [JUDGEMENT]. With measured block counts, the plan as written costs about 60 card-hours with no reserve, even with G-12 still invalid.",
  "Predictions that failed as written are kept in JOURNAL.md: A3, B1, B3, C1, B2b, and the full-noise half of B2c."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/SCOPE_REVIEW.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/README.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/tools/make_decks.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/tools/block_counts.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/tools/g2_analogs.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/tools/g3g3_power.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/tools/dress_model.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/tools/figstyle.py",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/decks/g8.athinput",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/decks/g12.athinput",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/decks/g16.athinput",
  "/data/haiyangw/nrpic/wt/D-bh-dress/tracks/D-bh-dress/g3/scope_review/decks/g16b.athinput",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261128-004344-1119b6f/block_counts.json",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261128-004801-cd648e5/g2_analogs.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261128-005059-e65d075/dress_model.png",
  "/data/haiyangw/nrpic/scratch/D-bh-dress/D-20261128-005447-0705a41/g3g3_power.png"
 ],
 "commits": [
  "5686fde65 scope_review: predictions A1-A3, B1-B5, C0-C3 before any calculation",
  "80cf6ab4a deck writer and block-count driver; prediction A4",
  "3758d563e outcome A (G-16 3648 blocks; G-12 covers only +-4 M at M/12)",
  "a2bf3cd64 outcome B (G3-G3 power; e_8 - e_16; slope test)",
  "ffb8d74b6 outcome C (Claim D's q; the tracer-label clock)",
  "65b4dde5b prediction B2b and its reader",
  "0705a410e B2b refuted; prediction B2c",
  "eac0b1afa outcome B2c",
  "45b6b7876, 3e9d582e2 journal times and prediction commits",
  "f807aaa2b SCOPE_REVIEW.md and README (verdict)",
  "the run register and finish commits that nrpic-run made for the six runs"
 ],
 "failed_or_open": [
  "Not pushed, as the task says; the lead pushes.",
  "No card run, as the task allows none. Card memory for the 3648-block G-16 deck and the 8296-block G-16b deck is not measured [TO VERIFY]. Card-hour figures for G-16, G-12 and G-8-16N come from the scope's blocks-times-steps model applied to measured counts [JUDGEMENT].",
  "Proposed in the review but not built: the per-particle-clock reader for Claim D and for the lead on G2 snapshots; re-searches of V-1L and V-1L16 restart files with polishing to get the vacuum offset of each mesh; block counts for a consistent 12-cell-block family (G-8b, G-12b).",
  "The +0.02 to +0.09 per cent left in e_h after the vacuum offset, the lead and the stopping rule are taken out is my own decomposition [JUDGEMENT]. The vacuum offset was measured in vacuum, and the horizon in the dust runs is larger.",
  "D3's counting noise comes from a Poisson bootstrap [JUDGEMENT]. The lattice is quieter than Poisson, while the dynamics adds scatter.",
  "The noise model behind the G3-G3 power estimate uses FK - FN4 surrogates. Its full-noise form treats the slow N-dependence of the lead as noise, which is the pessimistic case.",
  "EG8 (q0085) had not finished during this session. Using guard factor 10 in the G3 decks rests on EG8 testing factor 8."
 ],
 "requests": [
  "To the D-bh-dress lead: amend scope/SCOPE_G3.md by dated amendments for B1 to B3 and S1 to S8 before queueing any production run. Do the no-card items of SCOPE_REVIEW.md section 4 first: count blocks with athena -m for every candidate deck; build the per-particle-clock reader on G2 snapshots; get polished vacuum offsets for M/8 and M/16; compute the power of the amended mesh criteria. G-8 may be queued once EG8's E1 has been read.",
  "To core (through the D outbox): advise on the cheapest AthenaK hierarchy that holds M/16 (and M/12) over +-6 M without the 2:1 cascade to the root, and give the card memory per MeshBlock of a Z4c run with particles.",
  "To orch: with measured block counts, the mesh leg as written costs about half of decision 0045's 60 card-hours (G-16 alone about 28). A ruling is needed if the amended family still does not fit: either restrict the mesh leg in time or raise the allotment."
 ]
}


# Batch 35 of 2026-11-27 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress, lead of batch 35 (2026-11-27, 17:55-18:29 PST). Everything is committed and pushed (track/D-bh-dress at 1e62a4c57). The pause flag was not set.\n\nEstablished:\n- I checked the G3 scope review's three blocking findings with my own code (tracks/D-bh-dress/g3/amend/tools/check_review.py, run D-20261128-020346-c4079e9). Predictions were committed before the run, and I looked at the figure check_review.png. All three findings hold:\n  - B1: `athena -m` gives 3648 MeshBlocks for G-16 as written (8.0 times G-8) and 2176 for G-12, whose finest level reaches only +-4 M. The finder mass at t = 0 is 0.99152 at M/8 and 0.99981 at M/16, so the written smoke rule rejects every finer deck.\n  - B2: in FK's snapshot at 200 M, the clock of the nearest tracer label is off by up to 12.5 M of proper time. The particles of a single 1 M label bin spread over 6.2 M.\n  - B3: in my own Monte Carlo the written G3-G3 passes a real converging signal (5.8e-4) only 14 per cent of the time. The review's replacement form also loses all power (0.0) if the noise has a 10 M correlation time.\n- scope/SCOPE_G3.md now has dated amendments A1-A5 in section 11 (commit acee85249); the earlier text is kept. Predictions for the amended criteria are in g3/amend/JOURNAL.md entry 4. The main changes:\n  - The mesh leg is one uniform family, G-8/G-12u/G-16u: 456 blocks of 24/36/48 cells, finest level over +-6 M at M/8, M/12 and M/16 (confirmed by `athena -m`).\n  - Every member uses FK's excision guard of 6.4 M, so production no longer waits for the excision-guard test EG8.\n  - Claim D uses each particle's own proper time instead of a tracer clock.\n  - G3-G3 counts as a criterion only if its power on the measured noise is at least 0.8.\n  - The vacuum control V-8 is withdrawn.\n- The processor smoke test of G-8 (run D-20261128-020622-50e2cb6) held: 456 blocks, and the t = 0 mass equals EG8's polished value to 1e-15.\n- I wrote section 26 of stage/REVIEW-wave3.md and updated RISKS rows R29-R32. FL16's finest level covered +-3 M, and its horizon crossed 3 M at 191.25 M.\n\nFailed predictions (mine):\n- The g12s deck has 2472 blocks over +-3 M, not 3648 over +-6 M. I ignored how AthenaK aligns a refined region to the blocks of the next coarser level.\n- C3 predicted a proper-time spread above 2 M in every label bin inside 30 M; the bins at 27-30 M spread only 0.4-1.1 M.\n- I first wrote journal times 15-30 minutes ahead of the clock; they were corrected to the commit times before the push.\n\nGates: G0, G1 and G2 are already signed, so no stage package is offered. G3 is not ready.\n\nCard-hours: none submitted by this session have run yet. EG8 has used 0.68 so far.\n\nEG8 (q0085) has not completed, so E1-E8 are not judged. Slurm accounting shows all four jobs (5536, 5543, 5548, 5554) PREEMPTED. The run is at 120 M of 260 M, and job 5560 is pending.\n\nNext actions:\n1. Read the timing runs (q0095), fix how far G-16u can run within its 20 card-hour cap (t_16), and ask for a ruling if that is below 200 M.\n2. On processors: the Claim D reader on G2's snapshots, polished vacuum offsets from the V-1L4, V-1L and V-1L16 restart files, and the G3-G3 power on measured noise.\n3. Judge EG8 when it ends and read G-8 at 400 M.\n\nRequests to the orchestrator: a possible budget ruling (outbox g3-scope-amended-first-step). The full-time mesh leg is estimated at about 36 card-hours; it is capped by A1, and about 10 more card-hours would be needed to run G-16u to 400 M.",
 "gates_complete": [],
 "failed": [
  "My prediction for the g12s deck (root 144, blocks of 18): 3648 blocks over +-6 M predicted, 2472 over +-3 M measured, because I ignored the alignment of level 7 to level-6 blocks (run D-20261128-020346-c4079e9)",
  "My prediction C3: proper-time spread above 2 M in every label bin inside 30 M failed at 27-30 M, where it is 0.4-1.1 M (same run)",
  "EG8 chain (q0085): jobs 5536, 5543, 5548 and 5554 all PREEMPTED in Slurm accounting; at 120 M of 260 M, not failed, next job 5560 pending",
  "The review's proposed G3-G3 form has power 0.0 at a signal of 1.2e-3 if the noise has a 10 M correlation time (my Monte Carlo), so its wording alone does not fix B3"
 ],
 "next": [
  "Read the timing runs T-12u/T-16u (q0095): t = 0 masses, card memory, seconds per M; fix t_16 by amendment A1 as a dated note; ask orch for a ruling if t_16 < 200 M; then queue G-16u",
  "Processor work before the later members (A5): Claim D reader on G2 snapshots to fix D1*, polished vacuum offsets from V-1L4/V-1L/V-1L16 restart files, G3-G3 power on surrogates of the measured FK-FL16 noise",
  "Judge EG8 (q0085) when it ends (E1-E8, figures, post to core) and read G-8 (q0100) at 400 M"
 ],
 "requests_to_orch": [
  "Possible budget ruling (outbox g3-scope-amended-first-step): the uniform mesh family costs about 36 card-hours to 400 M (G-12u 8.8-10.4, G-16u 26-27, estimated); amendment A1 caps G-16u at 20 card-hours and runs it to t_16; if T-16u puts t_16 below 200 M, or the group wants the mesh leg to 400 M, about 10 more card-hours toward G3 are needed"
 ],
 "runs_pending": [
  "q0085 D-EG8: run D-20261127-233719-db5be88, chain at 120 M of 260 M, job 5560 pending; output scratch/D-bh-dress/D-20261127-233719-db5be88/ (base esflg8); read by excguard entry 1 (E1-E8)",
  "q0095 D-T12u16u: waiting; one batch card job, timing runs of G-12u and G-16u to 2 M (g3/amend/decks/timing.list), cap 0.6 card-hours; output under scratch/D-bh-dress/<run_id>/t12u and t16u; read by g3/amend entry 3",
  "q0100 D-G3-G8: waiting; production chain to 400 M, cap 3.5 card-hours, deck g3/amend/decks/g3g8.athinput; output scratch/D-bh-dress/<run_id>/ (base g3g8); read by the amended Claim G criteria in SCOPE_G3"
 ]
}


# Batch 40 of 2026-11-27 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "D-bh-dress, lead of batch 40 (23:26 to 23:48 PST). Branch track/D-bh-dress is pushed (0de86897b).\n\nEstablished:\n- EG8, the excision-guard test (q0085, run D-20261127-233719-db5be88, 11 jobs, the last COMPLETED, chain DONE, closed). Reader D-20261128-074210-aa0a37a, figure eg8_read.png looked at. The question of the batch has a yes: with ah_exc_max_growth = 8 and initial_radius_0 = 0.8, removals by the horizon rule go on past 219.5 M to the end at 260 M. All 76696 dust removals are by reason 3, 13352 of them after 219.5 M, and none by reason 2. The smallest horizon radius stays at or below 3.49 M, under the 6.4 M guard.\n- EG8 against the exact solution: criterion (iii) is between +0.175 and +0.250 per cent in 33 of 34 bins, with no step. E1 and E3 to E8 hold. E3: the polished finder minus FK's unpolished one has a median of +8.6e-5. E4: 515 of 515 searches found. E5: D2 and D3 hold. E6: no early removal before 219 M. E7: 1.47 card-hours. E8: exit 0. Details in excguard/JOURNAL.md entry 4.\n- Timing test (q0095, run D-20261128-055309-41ea07a, job 5610 COMPLETED, closed). Reader D-20261128-074128-24b2565, figure timing_read.png looked at. G-12u fits one card (69.0 of 80 GiB) and costs 73.8 s per M, 3.81 times G-8's 19.4 s per M. G-16u does not fit one card: it stopped at set-up when an 10.74 GiB allocation was refused. The two measured memory peaks put it at about 133 GiB, 1.66 cards. Details in g3/amend/JOURNAL.md entry 7.\n- Cost of the mesh leg to 400 M (seconds per M x 400 M x 1.15, as amendment A1 sets): G-8 2.5, G-12u 9.4, G-16u 25.9 card-hours. The G-16u figure is an estimate at one card's speed. A1's cap of 20 card-hours would stop G-16u near 309 M.\n- With G-16u at 400 M the whole G3 plan comes to about 51 of the 60 card-hours, so card-hours are not the limit; memory is.\n- What is lost if the leg stays on one card: the M/16 member, and with it any convergence order. G-8 and G-12u give only one difference.\n- A dated note under A1 in scope/SCOPE_G3.md lists the options (a) to (d). An inbox note is answered: secondary_infall/rd_checks.py now cites kb claim 931 with the kb lead's caveat.\n\nFailed predictions and runs:\n- E2 failed as written: its first bin is +0.056 per cent, under the band's lower edge of 0.10. My band was built from FK's late bins only; FK's own first bin is +0.050.\n- The T-12u mass band failed: 0.99975 against 0.9990 +- 0.0007.\n- T-16u and P-A1 are refuted because G-16u does not fit one card.\n- The first timing reader run, D-20261128-074025-07d95a4, had a parse defect. It was fixed and run again.\n\nGates: G0, G1 and G2 are signed; G3 is not ready for review.\n\nCard-hours: no new job was started this session. Between sessions, EG8's last segments used 0.79 and the timing job 0.05; G3 has used 1.52 of its 60.\n\nQueued: nothing. Amendment A5 holds every later member until its processor work is committed, and that work has not started. G-16u also waits for the orchestrator's ruling.\n\nRunning: q0100 G-8, run D-20261128-062142-c5666c4. It is at 17.5 M of 400 M after three preemptions, with the next job 5639 pending. Output goes to scratch/D-bh-dress/D-20261128-062142-c5666c4/. It is read at 400 M with the amended Claim G criteria.",
 "gates_complete": [],
 "failed": [
  "EG8 E2 as written: first criterion-(iii) bin (tau_rem 0-10 M, 128 removals) +0.056 per cent, below the band's 0.10 (band built from FK's late bins only; FK's own first bin +0.050); not refuted (no bin above 0.45 or below 0)",
  "T-12u mass band of g3/amend entry 3: t = 0 mass 0.99975, outside 0.9990 +- 0.0007 (A1's rule holds)",
  "T-16u refuted: G-16u does not fit one A100 (Kokkos could not allocate 10.74 GiB with 76.2 GB in use; exit 134; run D-20261128-055309-41ea07a, member t16u)",
  "P-A1 refuted: t_16 is not defined on one card",
  "Timing reader run D-20261128-074025-07d95a4: parse defect (G-8 segment start times not found), fixed and rerun as D-20261128-074128-24b2565"
 ],
 "next": [
  "Get the orchestrator's ruling on the G3 mesh leg (options a-d in the SCOPE_G3 note under A1). If option (b) is chosen, write a G-6u deck, count its blocks with athena -m, write a prediction, then queue a 2 M card timing run before any production run.",
  "Do the processor work that A5 requires before any later member: the Claim D reader on G2's snapshots (fixes D1*); polished re-searches of the V-1L4, V-1L and V-1L16 restart files with core-v0.9's restart parameters, testing first that v0.9 reads the old restart files; and the power of G3-G3 on phase-randomised surrogates of the measured noise.",
  "When the G-8 chain (q0100, run D-20261128-062142-c5666c4) ends: check sacct, close it with nrpic-run finish, and read it at 400 M with the A3 criteria. Filter its finder summary by the status file first."
 ],
 "requests_to_orch": [
  "Rule on the G3 mesh leg (outbox 20261128T074522Z__to-orch__g3-mesh-leg-ruling.md). G-16u needs about 133 GiB, 1.66 cards, so it cannot run on one card here. Costs to 400 M: G-8 2.5, G-12u 9.4, G-16u 25.9 card-hours. Options: (a) G-8 and G-12u only, 11.9 card-hours, no convergence order; (b) also a coarser G-6u member on one card, about 1 card-hour, after a timing run; (c) G-16u on two cards, which needs a two-card build from core (about 26-30 card-hours); (d) an M/16 check to about 190 M with FL16's mesh layout. My preference is (b) if G-6u's timing run finds the horizon at t = 0, with (d) as an extra check. With G-16u at 400 M the G3 total would be about 51 of 60 card-hours, so the limit is memory, not card-hours."
 ],
 "runs_pending": [
  "q0100 D-G3-G8 (production, chain, cap 3.5 card-hours), run D-20261128-062142-c5666c4: at 17.5 M of 400 M after three preemptions, next Slurm job 5639 PENDING. Output in /data/haiyangw/nrpic/scratch/D-bh-dress/D-20261128-062142-c5666c4/ (base g3g8). Read at 400 M with the SCOPE_G3 section 4 criteria as replaced by A3."
 ]
}


# Batch 41 of 2026-11-28 (D-bh-dress)

## D-bh-dress:lead
{
 "paused": false,
 "summary": "Track D lead, batch 41 (07:58-08:43 PST). No helper package ended since batch 40. Everything is committed and pushed (track/D-bh-dress at a0fa938ec).\n\nWhat is established:\n- G-8 (queue entry q0100, run D-20261128-062142-c5666c4). sacct shows ten jobs: seven were preempted and resumed, three completed (5673, 5684, 5691), and the chain finished at 400 M. Closed with nrpic-run finish, 2.20 card-hours.\n- G-8 read with g8_read.py (run D-20261128-160553-b500509, figure g8_read.png looked at). Its predictions (g3/amend entry 8) were committed before the run.\n  - Criterion G3-G1 holds: all 45 bins of 10 M of the swallowed dust's proper time, from 50 to 492 M, lie 0.172 to 0.254 per cent above the exact LTB growth (bound 0.5 per cent). With the shells' lead carried as a bias they lie 0.100 to 0.241 per cent above. Prediction P-G1 holds.\n  - The slope d ln M / d ln a agrees with the exact one to 3e-3.\n  - All 119848 dust removals were by the horizon rule; the finder found 795 of 795 searches.\n- SCOPE_G3 amendment A6 (dated 08:08) applies decision 0051 item 3. G-6u qualifies only through two tests, Q1 and Q2 (the timing run and the null test at M/6). It rewrites G3-G2 and G3-G3 for h = 1/6, 1/8, 1/12, makes G-12u the finest member, sets one build per family, and gives a new budget.\n- Processor checks of the A6 decks (run D-20261128-160418-b618bff):\n  - At M/6 the finder does not find the horizon at t = 0 (reason 6), both in G-6u's deck and in the two null-pair decks, so G-6u fails Q1 on processors. By A6 (written before the test) G-6u is not run and the null pair is not queued. The mesh error will be |e8 - e12| with no order, with FL16 shown beside it.\n  - core-v0.9 gives every output of the G-8 deck byte for byte as core-v0.8, restart files included. No G3 deck uses deposit compensation (deposit_comp_c defaults to 0) or deposit_fine_shape, so new members run on v0.9 and G-8 counts as the same build.\n- Smoke tests of the particle-leg and gauge-leg decks (run D-20261128-162112-e80048d): the t = 0 masses equal G-8's, both use 456 blocks, and memory peaks at 31 GiB.\n\nWhat failed:\n- My band for the size of the lead correction (low end 1.05e-4 against a predicted 2e-4).\n- \"Found at t = 0\" at M/6, in all three decks.\n- The 4N particle count (my prediction left out the 140 tracers).\n- \"Identical t = 0 row\" for the gauge-leg deck: two columns differ at round-off.\n- The first reader run D-20261128-160544-089d6f8 (syntax error in the reader).\n- Not predicted: the polished finder's mass minus FK's (unpolished) grows from 6.5e-5 to 1.6e-4 over the run.\n\nGates: G0, G1 and G2 ar",
 "gates_complete": [],
 "failed": [
  "Lead-bias size band (g3/amend entry 8): shift after 100 M 1.05e-4 to 6.3e-4, low end below the predicted 2e-4",
  "K2: the finder's search at t = 0 not found at M/6 (reason 6) in g3g6u, n6es, n6v (run D-20261128-160418-b618bff); G-6u fails Q1 on processors",
  "S-4N particle count: 3402772 read, predicted 3402632 (140 tracers left out of the prediction)",
  "S-e1 'identical t = 0 row': expansion columns differ from S-G8 at round-off (masses equal)",
  "Reader run D-20261128-160544-089d6f8 failed (syntax error in g8_read.py), rerun as D-20261128-160553-b500509",
  "Not predicted: G-8 minus FK finder mass rises from 6.5e-5 to 1.6e-4 over 400 M (median inside band as written)"
 ],
 "next": [
  "Read q0111 G-12u when DONE (G3-G1, e-bar_12 vs e-bar_8 without order, lead) with g8_read.py's method",
  "Processor work of A5/A6 before any G-12u criterion is read: Claim D reader on G2 snapshots (D1*), polished re-searches of V-1L4/V-1L/V-1L16 restart files, G3-G3 power on measured noise",
  "Queue G-8-e1 (gauge leg, smoke test held) when a D chain ends; produce the 16N data and check its memory"
 ],
 "requests_to_orch": [
  "Confirm the reading of decision 0051 item 3: G-6u's search at t = 0 is not found on processors (reason 6 at M/6, same deck as the timing run), so G-6u is not run and the mesh error is |e-bar_8 - e-bar_12| with no order; or ask for a retest with other finder settings (outbox 20261128T162656Z__to-orch"
 ],
 "runs_pending": [
  "q0110 D-T6u (batch, cap 0.2, core-v0.9): output scratch/D-bh-dress/<run_id>/t6u/; read the t = 0 status row against g3/amend entry 10",
  "q0111 D-G3-G12u (chain, cap 11, core-v0.9, deck g3/amend/decks/g3g12u.athinput): read when chain/STATUS is DONE",
  "q0112 D-G3-G8-4N (chain, cap 4, core-v0.9, deck g3/amend/decks/g3g84n.athinput): read when chain/STATUS is DONE"
 ]
}


## batch 46 (2026-12-01), D-bh-dress:lead

{
 "paused": false,
 "summary": "D-bh-dress, lead of batch 46 (2026-12-01, 04:33-05:45 PST). Branch track/D-bh-dress is pushed (85c7b81a0).\n\nEstablished:\n- I queued q0128 (G-8-e1, the gauge leg: chain, cap 3.5, core-v0.10, priority 2) first, with its prediction in g3/amend entry 14.\n- I closed T-6u (q0110), G-12u (q0111) and G-8-4N (q0112) with nrpic-run finish before reading them.\n- T-6u did not find the horizon at t = 0 on the card either (reason 6), so G-6u is not run. The mesh leg is G-8 and G-12u, with no order.\n- Reader D-20261201-133352-d1a0523 (legs_read.png, looked at):\n  - G3-G1 holds in every bin: M/12 +0.04 to +0.13 %, M/8 +0.17 to +0.25 %, M/8 with 4N +0.22 to +0.24 %.\n  - G3-G5 holds: slope within 4.4e-3.\n  - From M/8 to M/12 the deviation falls 2.1-3.5x in every window.\n  - Mesh error (no order): |e8 - e12| <= 1.7e-3 raw, 9.9e-4 after the vacuum offsets. It is a horizon-mass offset set in the first 20 M.\n- Ruling 0057 item 3 (D-20261201-124242-d313a1c, figure D-20261201-133715-bd0780f):\n  - Every deck states ntheta 16, lmax 8.\n  - That grid gives masses 2.2e-4 below the (48,24) grid at both meshes, equal to within 3e-6. The offset cancels between members.\n  - The polished re-search reproduces the card's own search to 4.3e-7.\n- Vacuum probes (D-20261201-125406-d4a8a2d) reproduce G2's tight finder values to 7e-9.\n- K4 (D-20261201-124227-ba1334a): core-v0.10 gives byte-identical outputs to core-v0.8 on the G-8 deck.\n- Written: stage/G3/OPEN.md (each item with its card-hours), REVIEW-wave3 section 29, and a dated note under A6 in SCOPE_G3. The note section \"Growth law on two meshes\" is in note/main.tex and compiles; ledger rows are still owed, and the rebuilt main.pdf (1.34 MB) was not committed.\n\nFailed:\n- The mesh-difference band (measured 1.7e-3 against [1e-4, 8e-4]).\n- The particle-leg direction: 4N lies 2-3e-4 above N late, and the rms band failed with it.\n- G-12u's predicted bin band at its low end (0.040 %).\n- PR1 on G-8 could not be tested as written: G-8 has no search of its own at 400 M.\n- The first K4 submission was cut by my own 60 s timeout (D-20261201-124101-171bc5d, failed).\n\nGates: G0, G1 and G2 are signed; G3 is not complete. Card-hours used toward G3: 15.15 of 60 (G-12u 8.55 and G-8-4N 2.87 this time).\nRequest to orch: outbox g3-mesh-leg-read-and-a6-reading.\nPending: q0128 D-G3-G8-e1 is first in the queue (Slurm 3 of 5). Its output goes to scratch/D-bh-dress/<run_id>/; read it with legs_read.py.",
 "gates_complete": [],
 "failed": [
  "Entry 14 mesh-difference band [1e-4, 8e-4]: measured max |e8 - e12| = 1.69e-3 raw, 9.9e-4 after the vacuum offsets (reader D-20261201-133352-d1a0523)",
  "Entry 14 particle leg: predicted e-bar_4N below e-bar_N; measured 4N above N in 7 of 8 windows after 100 M, by 1.8-3.2e-4 after 200 M (three windows beyond 3 standard errors); N - 4N rms band [1e-5, 3e-4] exceeded after 100 M (up to 6.6e-4)",
  "Entry 10 G-12u bin band [+0.05, +0.25] %: lowest bin at +0.040 % (G3-G1 itself holds)",
  "Entry 10 Q1 (T-6u finds the horizon at t = 0): refuted on the card, reason 6 (D-20261129-010630-a0fa938); entry 11's 'not found' held",
  "PR1 on G-8 not testable as written: the run has no search of its own at 400 M (entry 15)",
  "First K4 submission D-20261201-124101-171bc5d cut by my own 60 s timeout on the submit call (failed, on record; its orphaned process stopped by pid)"
 ],
 "next": [
  "Read G-8-e1 (q0128) when its chain is DONE: nrpic-run finish, add the member to legs_read.py, judge G3-E1 (window means within 3e-4 of G-8's) against g3/amend entry 14",
  "Processor work: A2's per-particle lead reader (t = 0 map test, D1* from FN4 on G2's snapshots, committed before any G3 snapshot is read), then Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M) with polish_probe.py",
  "G-8-16N: data by esf_data.py at h/2.52, processor smoke test with memory, prediction, queue (chain, cap 8) for G3-G4; then ledger rows and a note-style figure for the new note section"
 ],
 "requests_to_orch": [
  "Confirm or correct my item-by-item reading of A6's rule (G3-G1 and G3-G5 of G-12u read before A5's processor work; the mesh error read with re-searched vacuum offsets; G3-G3 lapses without G-6u; Claim D and G3-L1 unread): tracks/D-bh-dress/outbox/20261201T133709Z__to-orch__g3-mesh-leg-read-and-a6-reading.md"
 ],
 "runs_pending": [
  "q0128 D-G3-G8-e1 (chain, cap 3.5 card-hours, core-v0.10, priority 2): first in the shared queue at 05:40 PST (Slurm 3 of 5); output under scratch/D-bh-dress/<run_id>/ (run id appears in nrpic-queue list); read with g3/amend/tools/legs_read.py against g3/amend entry 14"
 ]
}

## batch 60 (2026-12-02)

{
 "paused": false,
 "summary": "D-bh-dress lead, batch 60 (01:18 to 01:57 PST). Everything is committed and pushed to track/D-bh-dress (last commit 6619b3d64).\n\nMain result: the gauge leg G-8-e1 (q0128, run D-20261201-134058-85c7b81, 2.19 card-hours) fails its G3 test, G3-E1.\n- I closed the run with nrpic-run finish (206 files, 52.9 GB) and read it with tracks/D-bh-dress/g3/amend/tools/gauge_read.py (run D-20261202-094032-e24dab7). I looked at gauge_read.png. Predictions were written before the read in g3/amend entries 14 and 18.\n- The run itself behaved as predicted: cost 2.19 card-hours, every dust removal by reason 3, 795 of 795 searches found, same mass at t = 0.\n- G3-G1 still holds at G-8-e1: every bin is between +0.19 and +0.34 per cent of the exact law.\n- G3-E1 is refuted. Halving the shift damping (shift_eta 1 instead of 2) moves the M/8 window means by up to 9.9e-4 after 150 M; the bound was 3e-4. This is a smooth drift of the horizon mass, levelling off near -2.0e-3, not scatter.\n- The gauge difference stays below the mesh difference (G-8 against G-12u) in every window. Under scope section 8 it is therefore quoted as a systematic of up to 1.0e-3 at M/8. The note and its ledger now say this.\n- With shift_eta 1 the horizon's coordinate radius is half as large (2.18 against 4.53 M at 400 M). Whether the difference is mesh error carried by the coordinates or a change of slicing is not known.\n\nOther work done:\n- G-8-16N is ready and queued. Data: D-20261202-092427-3136ab0 (13,613,248 dust particles; table and growth law identical to the N data). Deck: g3g816n. The processor smoke test D-20261202-092657-5d187c5 held every prediction: 456 blocks, 13,613,388 particles read, G-8's mass at t = 0, 33 GiB of memory. Queued as q0159 (chain, cap 8, priority 5 with --keep-rst 3 under decision 0064 item 6).\n- continue_chain.sh now passes KEEP_RST and KEEP_RST_LIST on from the chain's config.sh (decision 0070 item 3); the dry test passed 11 of 11 checks.\n- DISK.md was written from a registered reading (D-20261202-092720-6481ed2). Total 1145 GiB; 624 GiB of it are intermediate restart files of ended runs, G-12u alone 160.7 GiB. Nothing was deleted.\n- The note has ledger part 12 for the section \"Growth law on two meshes\" plus the gauge leg (ledger run D-20261202-094259-acf2af5). It compiles to 27 pages; I read pages 13 and 27. The rebuilt PDF is 1.35 MB, over the 1 MB commit limit, so it stays in scratch.\n- I acknowledged seven orchestrator messages and posted one request to the orchestrator: g3-gauge-leg-refuted-16n.\n\nFailed predictions and errors:\n- G3-E1 itself, and the three added comparisons P-E1b, P-E1c, P-E1d.\n- The band predicted for G-8-e1's bins was exceeded at the top (0.342 against 0.30).\n- My stated reason \"slicing unchanged\" was wrong: the deck advects the lapse with the shift.\n- The first ledger run (D-20261202-094238-f278326) had an escaping bug in one row; it was fixed and rerun.\n- Two journal headers were written ahead of the clock; corrected.\n\nGates: G0, G1 and G2 are already signed. G3 is not complete: G3-G4 waits for q0159; Claim D and the lead bias G3-L1 need A2's per-particle reader, which is not yet written; Claim N needs about 20 probes on processors.\n\nCard-hours: 17.34 of 60 used toward G3. No card time ran during this session.\n\nPending: q0159 D-G3-G8-16N is waiting in the queue; its run id appears in nrpic-queue once dispatched, with output under scratch/D-bh-dress/<run_id>/. Nothing runs locally.\n\nVerifier: not yet. Once G-8-16N is read, Claim G could be given to a verifier: the run directories of G-8, G-12u, G-8-4N, G-8-e1 and FL16, the exact law esf_growth.csv, SCOPE_G3 sections 4 and 8 with A1-A6, and journal entries 9-21.",
 "gates_complete": [],
 "failed": [
  "G3-E1 (gauge leg, A4 S6): window means of G-8-e1 within 3e-4 of G-8's - REFUTED, up to 9.9e-4 after 150 M (run D-20261202-094032-e24dab7); expected <= 1.5e-4",
  "P-E1b: gauge difference below a third of the mesh difference in every window after 100 M - refuted (53-80 per cent from 200 M)",
  "P-E1c: horizon-mass rms of the gauge leg at or below the particle leg's in 6 of 8 windows - refuted (above in 7 of 8)",
  "P-E1d: growth difference after the 20-40 M mean |mean| <= 2.7e-4 - refuted (-1.90e-3)",
  "Entry 18 band for G-8-e1 bins [+0.15, +0.30] per cent - failed at the top (+0.342)",
  "Entry 14's stated reason 'shift damping does not change the slicing' - wrong: the deck has lapse_advect = 1",
  "Ledger run D-20261202-094238-f278326: one row had a doubled backslash (fixed and rerun as D-20261202-094259-acf2af5)"
 ],
 "next": [
  "Read G-8-16N when q0159 ends (nrpic-run finish first) and judge G3-G4 against g3/amend entries 19 and 21",
  "Write A2's per-particle reader on processors: t = 0 map test, then D1* from G2's snapshots committed before any G3 snapshot is read, then Claim D and G3-L1 on G-8, G-12u, G-8-4N and G-8-e1; also the Claim N probes of ES-1L and V-1L at M/8 and M/16 over 100-300 M",
  "Note: note-style scripts for Fig. 14 and a gauge-leg panel, a registered run_all, and a PDF under the 1 MB limit; then the G3 package (CHECKLIST, EVIDENCE, nrpic-stage collect/verify/report) and its independent verifier"
 ],
 "requests_to_orch": [
  "g3-gauge-leg-refuted-16n (tracks/D-bh-dress/outbox/20261202T095624Z__to-orch__g3-gauge-leg-refuted-16n.md): is the gauge dependence, quoted as a systematic of up to 1.0e-3 at M/8 (scope section 8), enough for G3, or should G-12u-e1 run (shift_eta 1 at M/12, about 8.5 card-hours, chain at priority 5 with keep-rst 3) to tell mesh error carried by the coordinates from a slicing change? It has not been entered.",
  "A ruling on the note PDF size: main.pdf is 1.35 MB, above the 1 MB per-file commit limit of these sessions, so the committed PDF is a day old (current build in scratch/D-bh-dress/tmp/note_main_b60.pdf)",
  "DISK.md lists 624 GiB of intermediate restart files of ended D runs (G-12u 160.7 GiB first) with the files to keep, for the user's decision; nothing deleted"
 ],
 "runs_pending": [
  "q0159 D-G3-G8-16N: chain, cap 8 card-hours, priority 5, --keep-rst 3, release core-v0.10, deck tracks/D-bh-dress/g3/amend/decks/g3g816n.athinput; waiting in the shared queue since 01:56 PST; run id assigned at dispatch (nrpic-queue list), output under /data/haiyangw/nrpic/scratch/D-bh-dress/<run_id>/"
 ]
}

## batch 61 (2026-12-02)

{
 "paused": false,
 "summary": "D-bh-dress, batch 61 (short session). Both items of decision 0072 item 4 are done. Everything is committed and pushed to track/D-bh-dress (73b83c7).\n\nWhat was done:\n- The M/12 gauge leg is in the queue as q0161 D-G3-G12u-e1, waiting. It is a chain at priority 5 with a cap of 12 card-hours, --keep-rst 3 and --keep-rst-list 12,13,14.\n- Its deck is tracks/D-bh-dress/g3/amend/decks/g3g12ue1.athinput, written by make_g3_decks.py --only12ue1. It is G-12u's deck with shift_eta 1 instead of 2, the same change as G-8-e1. The finder grid stays at (16,8) as in G-12u. It runs on G-12u's own card build, core-v0.9. The submission dry run passed.\n- The prediction is g3/amend/JOURNAL.md entry 22, committed (dd33d23) before the run was queued. The test is r = Delta_12/Delta_8, the gauge difference on M/12 divided by the one on M/8, over the six 50 M windows from 200 to 450 M:\n  - (A) Mesh error carried by the coordinates: r near q = e-bar_12/e-bar_8 = 0.32 to 0.47. It holds if the median r is at most 0.60 and r is at most 0.75 in five of the six windows.\n  - (B) A change of slicing: r near 1. It holds if the median r is at least 0.75 and r is at least 0.60 in five of the six windows.\n  - A median between 0.60 and 0.75 is a mix, split window by window. A median above 1.33, or the opposite sign in three windows, refutes both.\n  - The uncertainty of r is about 0.1. My expectation is A, at about two chances in three.\n- Expected cost is 7.5 to 10.5 card-hours (about 8.5). Disk is at most about 65 GB, below the 0.3 TB limit for a new chain. q0159 and q0161 make two chains, the limit.\n- The later readings and the restart files they need are named. The partner files are also recorded in DISK.md. Their 200 M file numbers are deduced from each chain's restart sequence and still have to be confirmed.\n- stage/G3/OPEN.md now records that G3-E1 stays failed as written and is quoted as a systematic of 1.0e-3 at M/8 (from the read D-20261202-094032-e24dab7). Whether the package can go to its gate without the M/12 member is left to the gate reviewer.\n- The note's PDF (tracks/D-bh-dress/note/main.pdf, 27 pages, 1.35 MB) was rebuilt with latexmk -g and committed (8cb57b0). Its text is identical to the batch-60 build.\n- STATUS, JOURNAL, HANDOFF, RISKS (R35 updated, R37 new) and DISK.md are updated, and decision 0072 is acknowledged.\n\nNo run was read in this session, so no prediction was tested. Failures already on record: G3-E1, and P-E1b, P-E1c and P-E1d (batch 60).\n\nGates: G0, G1 and G2 are signed. G3 is open, and no package is offered. Card-hours: none used this session. The G3 account stands at 17.34 of 60, with queued caps of 8 and 12.\n\nNo local run is left going. Two chains are waiting, and their outputs will appear under scratch/D-bh-dress/<run_id>/ once dispatched:\n- q0159 D-G3-G8-16N: cap 8, read for G3-G4.\n- q0161 D-G3-G12u-e1: cap 12, read for the cause of the gauge difference.",
 "gates_complete": [],
 "failed": [
  "No prediction tested this session (no run read)",
  "Carried from batch 60: G3-E1 failed as written (9.9e-4 against bound 3e-4), now quoted as systematic 1.0e-3 at M/8 per decision 0072 item 4; P-E1b, P-E1c, P-E1d refuted"
 ],
 "next": [
  "When q0161 (G-12u-e1) ends: close it with nrpic-run finish, read r = Delta_12/Delta_8 per window with a copy of gauge_read.py against g3/amend entry 22 and make a figure. Then the polished finder probes R2 and R3 of the 400 M and 200 M slices beside the partners' files, confirming each file's time first.",
  "When q0159 (G-8-16N) ends: close it and judge G3-G4 against entries 19 and 21.",
  "Processor work while the cards are busy: the per-particle reader of SCOPE_G3 A2 (t = 0 map test, D1* from G2's snapshots, committed before any G3 snapshot is read), then Claim D and G3-L1; the Claim N probes."
 ],
 "requests_to_orch": [],
 "runs_pending": [
  "q0159 D-G3-G8-16N (chain, cap 8, priority 5, keep-rst 3; core-v0.10 card build; deck g3/amend/decks/g3g816n.athinput) - waiting; read for G3-G4",
  "q0161 D-G3-G12u-e1 (chain, cap 12, priority 5, keep-rst 3, keep-rst-list 12,13,14; core-v0.9 card build; deck g3/amend/decks/g3g12ue1.athinput) - waiting; read for the cause of the gauge difference (g3/amend entry 22)"
 ]
}

## Batch 77 (2026-12-05), D-bh-dress:lead

**paused**: False

**summary**: D-bh-dress lead, batch 77 (2026-12-05, 08:03 to 09:00 PST). Both chains were closed with `nrpic-run finish` before I read them. q0159 G-8-16N (D-20261203-023747-73b83c7) used 5.13 card-hours and q0161 G-12u-e1 (D-20261203-222421-27e4f97) used 8.43, both by sacct. G3 has now used 30.90 of its 60 card-hours, and nothing is queued.

Established. The reader `g3/amend/tools/g4r_read.py` was committed with the R2 prediction before the read (entry 23). It ran as D-20261205-162620-187076f, and I looked at both figures (g4_read.png, gauge12_read.png). Details are in g3/amend/JOURNAL.md entries 24 and 25.
- **G3-G4 (particle number) holds as written.** In all 7 windows the scatter of 4N against 16N is below that of N against 4N, with ratios 2.38 to 3.84, inside the [1.2, 4] band. The window means of N, 4N and 16N agree within 3.7e-4 (bound 1e-3). The error from particle number is about 3e-4 at N and 1e-4 at 4N.
- **Other criteria.** G3-G1 holds at all six members (G-8-16N +0.23 to +0.25 %, G-12u-e1 -0.03 to +0.05 %). G3-G5 holds. Every run item of both chains held.
- **Gauge leg at M/12: entry 22 reads NEITHER.** Delta_12 is -4.4e-4 to -7.9e-4, opposite in sign to Delta_8 in six of six windows (median r -0.66). Both readings A and B are refuted. The horizon-mass part of the gauge difference is +2.0e-3 at M/8 and -2.9e-4 at M/12. G3-E1 stays failed as written and is quoted as a systematic (decision 0072 item 4).
- **The finder's angular grid is not the cause at either mesh.** R2 at M/8 (D-20261205-160825-465898a) and at M/12 (D-20261205-162551-a00a5dd, figure D-20261205-165659-f19f26e) both held. R3 is not needed.
- **Delta memory.** From the job-log footers (D-20261205-161441-3a3bfd8), only G-12u (73.9 GB), G-12u-e1 (72.4 GB) and the T-16u timing run exceed 38 GB. The only remaining mesh member, G-16u (about 142 GB estimated, 25.9 A100 card-hours), fits no single Delta card. The table is in STATUS.md.

Failed predictions and refusals:
- Entry 22: readings A and B, my own expectation (A), its G3-G1 band and its mass-difference bands.
- Entry 19: the ratio band [1.4, 3] was exceeded in three windows.
- The first submission of the reader was refused because a production run needs --preregistered; I resubmitted it.
- The OPEN.md header was written 5 minutes ahead of the clock; corrected.

Gates: G0, G1 and G2 are signed. G3 is open, and no package is offered. Claim G is complete. Claims D and N and the lead reading are not read yet and need processor work only (stage/G3/OPEN.md).

Card-hours used by this session: none (the 13.56 above ran between sessions).

Records: REVIEW-wave3 section 31, OPEN.md, STATUS, HANDOFF, JOURNAL, RISKS (R35 updated, R37 closed, R38 and R39 added) and DISK.md (+71.1 GB). I acknowledged 20 inbox messages and posted outbox g3-16n-and-gauge-m12-read to the orchestrator. Everything is committed and pushed (d5f4e6eb7). No run is left going.

**gates_complete**

**failed**
- Entry 22 (G-12u-e1): readings A and B both refuted; my expectation (A, median r in [0.3, 0.6]) failed; the outcome is NEITHER (median r -0.66, opposite sign in 6 of 6 windows)
- Entry 22: predicted G3-G1 band [+0.03, +0.25] % failed (bins down to -0.025 %); mass-difference bands for 300-400 M failed (measured -2.9e-4 against A +0.7e-3..+0.9e-3 and B +2.0e-3)
- Entry 19 (G-8-16N): predicted rms-ratio band [1.4, 3] failed in three windows (3.14, 3.21, 3.84); G3-G4 itself holds inside the refutation band [1.2, 4]
- First submission of the reader was refused (a production run needs --preregistered); resubmitted as D-20261205-162620-187076f
- stage/G3/OPEN.md header was written 5 minutes ahead of the clock (corrected in the same session)

**next**
- Write A2's per-particle reader on processors: map test at t = 0, D1* from G2's snapshots committed first, then the six G3 members (G3-L1, Claim D, and the split of the gauge difference into a removal-moment part and a horizon-mass part)
- Claim N probes: polished re-searches of ES-1L and V-1L restart files at M/8 and M/16 over 100-300 M (about 20 probes), giving k_max(h); prediction first
- Note: add the 16N result and the M/12 gauge leg with note-style figures, registered run_all and a rebuilt PDF; then the G3 package (collect, verify, report) and its independent verifier

**requests_to_orch**
- Yes or no: may Claim G (G3-G1, G3-G4, G3-G5, the mesh and gauge systematics) go to an independent verifier now as a partial check, while Claims D and N are finished? (outbox 20261205T163038Z__to-orch__g3-16n-and-gauge-m12-read.md)
- Consider a helper package in the next batch for A2's per-particle reader; G3 now waits on processor work only
- Delta: the remaining mesh member G-16u (about 142 GB on the card, estimated) fits no single Delta card. It needs either a processor check that the default metric_drvts setting (about 131 GB, which would fit one H200) leaves the finder unchanged, or core porting removal_record and acc_nsphere to several MPI ranks

**runs_pending**

