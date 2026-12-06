# Reports of the wave-3 burst of 2026-11-20 of A-emd-pbh


## A-emd-pbh:conv_ball

{
 "status": "partial",
 "established": [
  "Paused at 14:34 PST. The pause flag /data/haiyangw/nrpic/locks/PAUSE appeared (five-hour usage window at 97 per cent) while the series was still being designed. Nothing is running and no card job was submitted.",
  "Planner's facts checked: BH-1R (run A-20261119-164634-f1fe887) used 568 MeshBlocks of 32^3, 1317216 particles, 1024 cycles, 1769 s and a memory peak of 80633 MiB [VERIFIED, bh_smr/athena.log].",
  "The planner's fact about BH-1 is wrong. BH-1 at uniform M/8 (bh_n256 of run A-20261119-144419-13d5601) had 64 MeshBlocks of 64^3, not 512; its memory peak was 41223 MiB [VERIFIED, its athena.log].",
  "Particle memory and cost are small. sr1l_n256 in the same job has the same mesh and 28768 particles; comparing it with bh_n256 gives about 2e-4 MiB and 6e-8 s per particle and step (tracks/A-emd-pbh/conv_ball/scripts/nested.py).",
  "Design input from run A-20261120-222355-cc8e0af (geometry_probe.py on BH-1R; figure fig_geometry.png looked at). The finder's horizon sits at a mean coordinate radius of 0.418-0.443 M from t = 10.875. The core shells start at coordinate radius 2.43 M or less and are inside 0.4 M by then. The core edge reaches its exact trapping proper time at t ~ 10.9. Particles are first removed at t = 12.70.",
  "Source paper level checked: OS horizon-mass error Delta M/M_ADM <~ 1e-3 (main.tex:945). Five-seed RMS errors are 2.061e-3, 9.362e-4 and 7.347e-4 for A1-A3, with no monotonic trend for the fixed-N sequence (main.tex:1484-1485) [VERIFIED].",
  "Geometry chosen and committed in a9c36d98. Finest box [-1,1]^3, level boundaries at 1, 2, 4 and 8 M, outer boundary at 16 M (32 M for the boundary leg). Members A, B and C have finest cells M/16, M/32 and M/64, roots of 32^3, 64^3 and 128^3, blocks of 8^3, 16^3 and 32^3, and 288 leaf blocks each. The particle lattice is nested, one particle per local cell.",
  "Cost estimates come from a code test of design_calc.py that is not yet a registered run, so they are not results. C: about 41 GiB and 1.3 card-hours, needing a chain of two segments. B: 0.12 card-hours. A: 0.02 card-hours. All legs together: about 2.1 card-hours.",
  "The nested-lattice generator works in a code test in tmp (not a result): 77704 particles for mesh A, with total rest mass equal to the continuum value. The table it writes is byte-identical to the table of data set 3 (run A-20261119-143524-334e553)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/nested.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/design_calc.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/make_decks.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/geometry_probe.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/prep_bh.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/compare.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/common.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/fields.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/summary3.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/nest16_L16.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/nest32_L16.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/nest64_L16.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/nest16_L32.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/nest32_L32.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/nest64_L32.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261120-222355-cc8e0af/manifest.json",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-222355-cc8e0af/fig_geometry.png"
 ],
 "commits": [
  "cc8e0aff conv_ball: copies of the runs_ball scripts at 9cddbfc6 (paths adjusted) and a geometry probe of finished collapse runs",
  "ce55c65f / 6b5f101a A(run): register and finish A-20261120-222355-cc8e0af (geometry probe of BH-1R)",
  "a9c36d98 conv_ball: nested static geometry, nested lattice generator, cost/memory model calibrated on BH-1R, deck generator and six decks",
  "92f14e50 conv_ball: paused during design (locks/PAUSE); journal records design inputs and the restart steps"
 ],
 "failed_or_open": [
  "Paused: locks/PAUSE appeared at 14:33 PST (five-hour window at 97 per cent). The work stopped during step 2 (design). The steps still to do are listed in tracks/A-emd-pbh/conv_ball/JOURNAL.md entry 2.",
  "Not done: the registered run of design_calc.py, and DESIGN.md.",
  "Not done: predictions for each member in JOURNAL.md.",
  "Not done: registered prep runs. These are data set 3 with nested lattices nestA, nestA2, nestA4, nestB, nestB2 and nestC, and the larger balls with lam = 1.25 and 1.35 using nestA and nestB.",
  "Not done: processor smoke tests of the six decks with core_gauge/athena_cpu.",
  "No card run submitted; nothing is pending in Slurm for this package. Planned job 1, a 58-minute batch: A, B, A-N8, A-N64, A-R1.25, A-L32, B-N8. Planned next: a chain of member C, about 1.3 card-hours estimated. Then B-R1.25, B-L32 and the lam = 1.35 members.",
  "Risk not yet tested: the coarsest member A has M/16 only inside [-1,1]^3 and M/4 at the initial core edge (r of about 2.4-2.65 M). This is much coarser than BH-1R outside the centre, so A may not form a horizon. If it does not, the triple has to shift to B, C and a finer member.",
  "Not checked: whether AthenaK accepts MeshBlocks of 8^3 with nghost = 4 under static refinement. The smoke test of nest16_L16 will show it.",
  "Not pushed: the task text says both 'Do not push' and 'push'. Because of the pause I left pushing to the lead."
 ],
 "requests": [
  "orch / lead of A-emd-pbh: the planner's FACTS say BH-1 at uniform M/8 had 512 MeshBlocks. Its log says 64 blocks of 64^3. Memory per block is therefore not twice that of BH-1R: blocks of 32^3 with static refinement use about 142 MiB each, blocks of 64^3 on a uniform mesh about 644 MiB each.",
  "lead of A-emd-pbh: on restart, resume conv_ball from JOURNAL.md entry 2. The executable stays scratch/core/exe/core_gauge for every member."
 ]
}

## A-emd-pbh:szekeres

{
 "status": "partial",
 "established": [
  "Choice of eps: 0.2. The rule was fixed before any run (JOURNAL entry 7). It rests on an unregistered trial of scripts/run_eps_choice.py at n=32, whose output is in scratch/A-emd-pbh/tmp/szekeres/eps_test. Regularity margins: 10.0 and 3.94 at eps=0.1, 5.0 and 1.97 at eps=0.2; both scale exactly as 1/eps. The order-4 initial residuals in the shell grow by only 3 to 22 per cent from 0.1 to 0.2 (Hamiltonian L2 1.53e-4 -> 1.59e-4 at N=128), while the non-spherical signal doubles (factor 2.0 to 2.2 at every tau up to 40). The registered repeat at n=128 (P16) has not run yet. Path: tracks/A-emd-pbh/szekeres/JOURNAL.md entry 7.",
  "Predictions P16-P23 are written and committed before any run (JOURNAL entry 8). They cover: completion to tau=40, error sizes at tau=10 and 40, orders between 64->128 and 128->256, the non-spherical signal against the truncation error, the constraints, and the 1 against 8 particles-per-cell check. Cost and memory per member are estimated from measured card throughput (core run core-20261119-144437-6718c76; A-20261119-144419-13d5601 bh_n256): N=256 needs about 1.3-1.6 s per step, 55-70 min and about 45 GB; the package needs about 1.0-1.2 card-hours.",
  "New scripts in tracks/A-emd-pbh/szekeres/scripts/ (all ran in an unregistered smoke test at N=16 on the processor): prep_code_files.py writes the field and particle files with 1 or 8 particles per cell, works in parallel, and saves the Szekeres and LTB labels and the predicted CIC deposit. run_cpu_members.py runs members on the processor. analyse_code_runs.py gives errors by region, orders, the Szekeres-minus-LTB signal, and four figures.",
  "Card deck inputs/szekeres_geodesic_card.athinput writes a restart every tau=10. Restart was checked on the processor in an unregistered N=16 smoke test: a run restarted from its tau=0 restart file gives a byte-identical final field dump, and the dump numbering continues.",
  "Run A-20261120-223422-8cc4241 (files of the series: eps=0.2, one particle per cell, N=32, 64, 128, 256) is registered and was still running in the background when I stopped."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/szekeres/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/szekeres/scripts/run_eps_choice.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/szekeres/scripts/prep_code_files.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/szekeres/scripts/run_cpu_members.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/szekeres/scripts/analyse_code_runs.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/szekeres/inputs/szekeres_geodesic_card.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261120-223422-8cc4241/manifest.json",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223422-8cc4241/"
 ],
 "commits": [
  "8cc42412 Szekeres: eps = 0.2 chosen (journal entry 7), predictions P16-P23 for the card series and the particle-number check; scripts for files, processor members, analysis; card deck with restart output",
  "bf107ea1 Szekeres journal entry 9: paused by the usage flag; file-preparation run A-20261120-223422-8cc4241 left running; next steps written",
  "pushed: track/A-emd-pbh bccf7d36..92f14e50 (the commit of run A-20261120-223422-8cc4241's manifest was made by nrpic-run submit)"
 ],
 "failed_or_open": [
  "paused: the flag /data/haiyangw/nrpic/locks/PAUSE was written at 14:33 PST (five-hour window at 97 per cent; resets in about 4.3 h). I checked the flag and submitted the run in one command, so file-preparation run A-20261120-223422-8cc4241 started one minute after the flag appeared. It was left to finish in the background (processors only, no account usage). It still needs `harness/bin/nrpic-run finish A-20261120-223422-8cc4241`.",
  "No card job was submitted. The three-resolution series (N=64, 128, 256 to tau=40) has not run: no card runs are pending, and no Slurm job id exists. The batch list lines and the submit command are written in JOURNAL entry 9.",
  "The particle-number check (8 against 1 particle per cell at N=32 to tau=2) has not run. Before it can, the 8-per-cell files must be prepared, and run_cpu_members.py needs a small change so that it accepts members from two preparation runs (NAME=DIR).",
  "The registered repeat of run_eps_choice.py --n 128 (P16) has not run, and fig_eps_choice is not in figures/ yet: the trial figure was removed because its run was not registered.",
  "The production-gauge variant (lapse_leak and Gamma-driver with core_gauge) was not prepared. Proper time per particle exists in the particle data as IPTAU (athenak/src/particles/particles.hpp line 36), so the planned comparison is possible.",
  "DESIGN.md sections 6-7 and the README results/Requests were not updated in this session; the requests below are unchanged from wave 3a.",
  "No outcomes for P16-P23 yet; no figures of this session were relied on except the smoke-test layout check."
 ],
 "requests": [
  "lead of A-emd-pbh: after the pause is lifted, give this package one card job of 00:58:00 and possibly a short continuation of N=256, 1.5 card-hours in all. The commands are in szekeres/JOURNAL.md entry 9.",
  "core (unchanged from wave 3a, README Requests): full K_ij and gamma_ij in the field dumps, for the eigenvalue test (KT uniform on a shell, KL not). Confirmed by reading: the particle's proper time is stored (IPTAU), so request (2) of wave 3a reduces to whether .trajmet.bin records carry it (coord/INTERFACES/diagnostics.md section 6).",
  "kb (unchanged): literature on the conformal flatness of the comoving Szekeres slice, and on its apparent horizon compared with R = 2M.",
  "Track B (unchanged): the same model, map and files (prep_code_files.py, now with --eps) serve its periodic set-up."
 ]
}

## A-emd-pbh:verify_bh

{
 "status": "partial",
 "established": [
  "Predictions P1-P5 for claims C1-C5 were written into tracks/A-emd-pbh/verify_bh/JOURNAL.md entry 1 and committed (99911b42) before any of my code ran.",
  "The .trajmet.bin records hold 17 float64 values, not 12. In the source this follows from athenak/src/particles/nrpic_io.cpp lines 811-814 and 917-927 and from NRM_NVAR = 10 in particles.hpp line 40. In the BH-1R and BH-1 M/8 files the length was also checked from file sizes against .traj.bin, by debug code only. docs/FORMATS.md line 122 is out of date. [VERIFIED from source; the file check is unregistered]",
  "The table line outputs lie at y = z = dx/2 of the local mesh level, not on the axis: CellCenterIndex in athenak/src/outputs/basetype_output.cpp lines 795-798. Analysis of these lines must use the offset radius. [VERIFIED from source]",
  "The source paper's horizon-mass numbers are final masses after excision at t = 60 M compared with the ADM mass: main.tex:945 gives an error up to about 1e-3, and main.tex:1484 gives RMS errors of 2.061e-3, 9.362e-4 and 7.347e-4. They are not errors of a newly formed horizon against the exact mass of its slice, so the comparison C3 asks for sets different quantities side by side. [VERIFIED from source text; JUDGEMENT on the comparison]",
  "Side observation, read from the files by unregistered debug code: lattice lat51 (used by BH-1 M/6) puts its sites at whole multiples of h = 1/6, which are cell faces and corners of the M/6 mesh, not cell centres. This contradicts the docstring of runs_ball/prep_bh.py. To be confirmed by the registered C2 run."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/vbio.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/ltb.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/partdata.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/vbpaths.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c1_exact.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c2_initial.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c3_horizon.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c4_lines.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c5_shells.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/figstyle.py"
 ],
 "commits": [
  "99911b42 verify_bh: predictions P1-P5 for C1-C5 (BH-1R first horizon, BH-1 no horizon), written before any verifier code ran",
  "bccf7d36 verify_bh: readers, LTB from the table, analysis scripts C1-C5 (debugged, no registered run yet); paused by the usage flag (pushed to origin/track/A-emd-pbh)"
 ],
 "failed_or_open": [
  "paused: the flag /data/haiyangw/nrpic/locks/PAUSE appeared at 14:33 PST (five-hour usage window at 97 per cent). I stopped at 14:34 PST; JOURNAL.md entry 2 records where.",
  "No registered run exists yet. Each of the five analysis scripts (c1_exact, c2_initial, c3_horizon bh_smr, c4_lines, c5_shells) still has to be submitted with harness/bin/nrpic-run submit --package tracks/A-emd-pbh/verify_bh and closed with nrpic-run finish. Each takes under 30 s on 2 cores. The exact commands are in JOURNAL.md entry 2.",
  "None of the claims C1-C5 has a verdict yet. The debug outputs in scratch/A-emd-pbh/tmp/verify_bh/dev/ are not evidence. They suggest four points the registered runs must settle: (a) C1 numbers agree to about 1e-6; (b) for BH-1R, the first finder detection at t = 10.875 has an irreducible mass about 2e-2 above the exact mass of its slice, against the claimed 3e-3, while the median over the first 4 M is about 5e-4; (c) on the BH-1 M/8 line the first trapped point depends on the difference stencil (t = 11.25 against the claimed 11.0), and the histories turn non-finite near t = 15.0-15.25 rather than 15.5; (d) the C5 largest core |eps| at tau = 3.37 is about 2.8e-3 in BH-1R (claimed below 1.5e-3) and about 5.3e-3 at M/8 (claimed below 2e-3).",
  "Not written: VERIFIER.md sections 1-3, README.md, and the figures in verify_bh/figs/ from registered runs. Section 4, the comparison with the runs_ball helper's entries 11-12, is not started. I have not read those entries.",
  "The card-run manifests A-20261119-164634-f1fe887 and A-20261119-144419-13d5601 in this worktree still have status 'submitted', although their outputs exist and the batch status files show rc=0. Whether the producer has closed them was not checked."
 ],
 "requests": [
  "To the lead of A-emd-pbh: restart this package from verify_bh/JOURNAL.md entry 2 once the pause flag is lifted. It needs 0 card-hours and roughly an hour of processor and writing time.",
  "To core (owner of docs/): bring docs/FORMATS.md line 122 in line with the .trajmet.bin record of 17 values (diagnostics.md section 6), as diagnostics.md section 11 item 3 already asks."
 ]
}

# Batch 1 of 2026-11-20 evening (A-emd-pbh)

## A-emd-pbh:g1close
{
 "status": "done",
 "established": [
  "Every correction in VERIFIER.md (run A-20261119-142905-c813c01) was checked at its source in run A-20261120-222454-d16dbc6, then applied or partly rebutted in commit 2c115cb1 (an earlier session of this package). Findings 1, 2, 3 and 5 are confirmed. Section 4 item 2 is right that the sentence is wrong, but its proposed replacement is too narrow: 9 of the 14 scan points lie in the +2.2e-4 to +6.3e-4 band, not 4. Finding 6 (SR-2 turnaround estimator) is handed to the runs_ball helper. Journal: tracks/A-emd-pbh/g1close/JOURNAL.md, entries 1-4.",
  "Wave-1 output integrity (finding 7): run A-20261120-222620-0304d9d lists sha256 for the 55 files in the 7 run directories that had no sha256sums.txt. The 8 directories that do have one verify with 0 mismatches. Nothing in the listed directories was changed. note/scripts/common.py now checks inputs against this listing, and the run is cited in stage/G1/EVIDENCE.md.",
  "Note v1 regenerated by two registered runs: A-20261120-223316-92c27f5, then A-20261121-030037-3f015fa (only the timeline differs; this second run is the committed copy). Both: 8 of 8 scripts ran cleanly, ledger 53 rows, 71 claims with the same 2 known differences, every input sha256 ok. Compiles to 12 pages with 0 undefined references or citations and 0 overfull boxes. check_manuscript.py --compile finds candidates only in the ledger appendix and the scripts. Every page was read (journal entries 6-7).",
  "Text fixes made after reading the pages (commits 3f015fa0, 8b7304f5). The abstract and Sec. IV E no longer say the verifier recomputed 'every number'; App. B names the rows it left aside. Sec. V says the second ball was evolved past the exact time of its first trapped sphere, instead of 'through trapping'. Run-id suffixes no longer break across lines, and 'set of' now reads 'set-up of'. The timeline figure now shows G0 passed and G1 at review. The data-flow schematic is Fig. 7 with a caption.",
  "Stage G1 package regenerated (commits 8f681d68, bcbe7f13). nrpic-stage collect kept 19 of 20 items. C11 is PASS. C18 is PASS on my judgement, limited to the scope the gate asked of the verifier; the rows no fresh verifier recomputed are listed. C7, C8, C16 and C17 evidence is updated, and the C8 band is corrected. C20 is FAIL because the owner's STATUS/JOURNAL/HANDOFF date from 2026-11-15. EVIDENCE.md names the close-out runs and the 38 hand-written manifests of waves 1-2. OPEN.md is rewritten.",
  "nrpic-stage verify --no-checksums on the clean export of 72ac63ce: 14 of 16 checks pass, including rerun 9/9, compare 14 files within tolerance and regenerate 14/14. Two checks fail because of other helpers' work in progress, explained in OPEN.md. clean: four uncommitted periodic_threshold files. runs: four manifests still open (A-20261119-164634-f1fe887, A-20261120-223310-a9ce31a, A-20261120-223123-f436c39, A-20261120-223422-8cc4241). nrpic-stage report gives verdict FAIL, on C20 plus those two checks.",
  "stage/G1/README.md now has a 'Close-out, wave 3' section listing each finding with its outcome and commit. Its line for the lead: ready for gate review once the lead has rewritten STATUS/JOURNAL/HANDOFF (C20) and decided C18. Branch pushed to origin/track/A-emd-pbh at cc032d70."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/g1close/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/g1close/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/g1close/scripts/check_findings.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/g1close/scripts/wave1_sha256.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/main.tex",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/main.pdf",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/scripts/schem_timeline.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/figures/schem_timeline.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/figures/schem_dataflow.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/note/tables/ledger.tex",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G1/CHECKLIST.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G1/EVIDENCE.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G1/OPEN.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G1/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G1/STAGE_REPORT.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G1/VERIFY_RESULTS.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-030037-3f015fa/manifest.json"
 ],
 "commits": [
  "b758edd8 g1close: entry 5, outcome of the note's run A-20261120-223316-92c27f5",
  "3f015fa0 Note v1: outputs of run A-20261120-223316-92c27f5 copied in; verifier scope stated exactly; run-id line breaks; timeline marks G0 passed and G1 at review",
  "297f171d / 91a793ba register and finish A-20261121-030037-3f015fa",
  "8b7304f5 Note v1 regenerated in run A-20261121-030037-3f015fa; compiled, 12 pages, 0 undefined references, 0 overfull boxes, every page read",
  "8f681d68 Stage G1: checklist recollected; C11 PASS, C18 PASS by judgement, C8 band corrected, C20 FAIL; EVIDENCE, OPEN, g1close README",
  "72ac63ce Merge branch 'main' into track/A-emd-pbh",
  "bcbe7f13 Stage G1 regenerated: verify --no-checksums 14 of 16, report; README close-out section; g1close entry 8",
  "cc032d70 g1close README: stage commits and verify outcome",
  "earlier session of this package: ac5c8530, d16dbc63, d34bcb87, 0304d9d9, f26e7f58, 2c115cb1"
 ],
 "failed_or_open": [
  "The full nrpic-stage verify, with output checksums, was not completed. My 900 s timeout stopped it while it was hashing about 80 GB of wave-2b card outputs (A-20261119-144419-13d5601: 60 GB; A-20261119-164634-f1fe887: 19 GB). Only the --no-checksums verify ran. The lead or the reviewer should rerun it without that flag when the worktree is quiet.",
  "The verify checks clean and runs fail because of other helpers' work in progress: uncommitted periodic_threshold files, and four unfinished manifests (A-20261119-164634-f1fe887, A-20261120-223310-a9ce31a, A-20261120-223123-f436c39, A-20261120-223422-8cc4241).",
  "C20 is FAIL until the lead rewrites the owner's STATUS.md, JOURNAL.md and HANDOFF.md, which helpers do not write.",
  "C18 is PASS on my judgement only, and the gate reviewer decides. Five Table IV rows added in note v1 were never recomputed by a fresh verifier: tracked-particle residuals, the constraint norm at t=20, two central-lapse rows, and the compactness on the axes. The predicted card-hours and the four cross-check differences were not recomputed either.",
  "The SR-2 turnaround estimator and the re-judgement of runs_ball R2 (VERIFIER.md finding 6) were not done here; they belong to the runs_ball helper.",
  "The prediction in journal entry 4 said '7 of 7 scripts'; the actual count is 8 of 8. The miscount is recorded in entry 5."
 ],
 "requests": [
  "Lead of A-emd-pbh: rewrite STATUS.md, HANDOFF.md and the JOURNAL entry (C20). The points to change: G0 passed on 2026-11-19. C11 and C18 are closed. Replace 'STATUS.md line 13: 14 scan points within 6.3e-4' with the 9-of-14 band (run A-20261120-222454-d16dbc6). Criteria stand at 41 of 41 with 4 diagnostics. Units are M_0. Name the criterion for each SR-1 breakdown time, and the same for RISKS.md row 2. The 'SR-2 fails R2' verdict depends on the estimator.",
  "Lead of A-emd-pbh: extend exception 1 of WRITING_GUIDE.md to scripts/schem_dataflow.py and Fig. 7, and add a data-flow row to its Figures table. Then decide C18, recheck this package, and call the gate reviewer for GATE_REVIEW.md.",
  "runs_ball helper: handle VERIFIER.md finding 6, weak point 1 and section 4 item 1 (the R2 verdict, using an estimator that does not depend on the fit window). Also finish the BH-1R manifest A-20261119-164634-f1fe887.",
  "core: docs/FORMATS.md line 122 says .trajmet.bin records have 12 values; the code (nrpic_io.cpp:811) and coord/INTERFACES/diagnostics.md section 6 write 17."
 ]
}


# Batch 2a of 2026-11-20 night (A-emd-pbh)

## A-emd-pbh:gate-G1
{
 "gate": "G1 of A-emd-pbh",
 "recommendation": "PASS WITH RESERVATIONS, to be signed only after the lead closes C20. No science item blocks the gate. The review is in tracks/A-emd-pbh/stage/G1/GATE_REVIEW.md: commit db43e4c0 on track/A-emd-pbh, pushed. If the orchestrator signs before C20 is closed, the tag should be provisional, with C20 as its condition.",
 "reasons": [
  "No tag stage/A-emd-pbh/G1-pass-* existed; only G0-pass-20261119.",
  "Track criteria. T1 (C6): I opened convergence.json of A-emd-pbh-20261115-130402-f5566fb and -122117-aa1c84d. The orders are 2.00/4.00 for the flat ball, 1.99/3.90 for the taper over all cells and 3.98/3.94 for the smoothed top hat. The figures show the h^2 and h^4 lines.",
  "T2 (C7): I opened results.json of -161813-6c820fb and -163358-9b2d048 and example_tables.txt of -120425-80492f8. With T2 taken from the repeat, 41 of 41 checks pass and 4 are diagnostics, as claimed.",
  "T3 (C8): met by decision 0013 on SCAN.md. The Newtonian-mode runs also exist, and I looked at their figures.",
  "Common criteria. Baseline without the NRPIC coupling (C1): data set 2t JSON, exact-shell and cross-check figures. Pipeline validated (C2): the verifier's fig_v_ball and my checks. Interface proposals (C3): 25 outbox messages.",
  "My own registered run A-20261121-064537-2bcf310 (2 cores, 5 s; predictions committed first, aa13c8f2) recomputed four of the five Table IV rows that no fresh verifier had recomputed. All four equal the ledger: SR-1 H_max at t=20 is 0.2428/0.05126/0.04007; SR-2 central lapse leaves the core scale factor by >10% at t = 6.5/6.625/6.625; the SR-2 maximum to t=15 is 0.3912; tracked-particle residuals are 8.22e-15 and 6.30e-12.",
  "The same run recounted the C8 band at 9 of 14 points. All 10 raw files it read matched their checksums. Its first attempt, A-20261121-064515-aa13c8f, failed on a wave-1 run with no checksum list; that failure is on record.",
  "I ran the full nrpic-stage verify with output checksums (2026-11-21T06:54Z, export 2ab02992): 12 PASS, 1 WARN, 3 FAIL. 163 of 167 run manifests verify, which finishes the checksum pass g1close could not complete. Note regeneration (14 of 14), comparison and rerun (9 of 9) pass.",
  "The 3 verify failures do not come from the G1 evidence. clean: four stranded periodic_threshold files. sync: a new orchestrator commit on main during the run. runs: four unfinished manifests of the runs_ball, periodic_threshold and szekeres packages.",
  "C17: I recompiled the committed note in scratch. It has 12 pages, 0 undefined references or citations and 0 overfull boxes. Checker candidates appear only in the appendix (5.5) and in scripts (5.8).",
  "C18: the verifier was fresh: its predictions were committed before its run, and it wrote sections 1-3 before reading the track's review. Its corrections were applied, or rebutted with evidence. The rebuttal 'only four points' is right; my check E confirms 9 of 14.",
  "C20 FAILs: the owner's STATUS.md, JOURNAL.md and HANDOFF.md were last changed on 2026-11-15. STATUS.md line 3 still says G0 is not passed, and line 13 still has '14 scan points within 6.3e-4' (corrected to 9 of 14).",
  "Failed predictions, null results (no horizon in any run) and failed runs are on record. Every ledger row carries a run id."
 ],
 "reservations": [
  "C20 must be closed before the sign-off: the lead rewrites the owner's STATUS/JOURNAL/HANDOFF; the sentences to change are listed in g1close/README.md.",
  "Before signing, rerun verify on a clean commit with main merged. For that, the periodic_threshold, runs_ball and szekeres packages must commit or close their stranded work: A-20261119-164634-f1fe887 and A-20261120-223310-a9ce31a are 'submitted' (Slurm 4748 has COMPLETED). A-20261120-223123-f436c39 and A-20261120-223422-8cc4241 are 'running' but have no live process. The alternative is that the orchestrator waives these four run ids.",
  "No apparent horizon yet in either set-up (carried from G0). The SR-2 lapse departs from the core's scale factor by more than 10% from t of about 6.5 at every resolution: it is a gauge effect, not a resolution effect.",
  "SR-2 turnaround depends on the estimator, and runs_ball still records 'R2 FAILS'. Re-judge it with the window-independent estimator of runs_ball entry 13 before G2.",
  "The dx = M/4 runs also halve the box. The fixed-box job A-20261120-223310-a9ce31a has run but is not yet analysed. The SR-1 constraint maximum falls only from 0.051 to 0.040 between M/2 and M/4; locate where it sits.",
  "Data set 2t has not been shown to converge as a whole over all cells. AthenaK's own t=0 constraint norms of the format-2 table have no resolution series.",
  "Rows nobody independent has recomputed: SR-2 compactness on the axes (0.34) and the horizon count, the predicted card-hours, and the four cross-check differences.",
  "Wave-1 outputs were checksummed only on 2026-11-20 (A-20261120-222620-0304d9d). Rerun their producers through nrpic-run before G2.",
  "The Newtonian energy drift at sub-cell crossings (1.1e-3 to 9.3e-3; spindle 3.0e-2) has no known cause.",
  "'41 of 41' criteria checks should always be quoted with its history: two bands were restated after they failed, two failures became diagnostics, and prediction F5 was partly refuted.",
  "The architecture schematic still names core-v0.3; redraw it against core-v0.4 or later.",
  "The G2 horizon-mass criterion may be unreachable as written (risk 17).",
  "The note's App. B cites A-20261119-164634-f1fe887, whose manifest is unfinished and has no checksums."
 ]
}


# Batch 2b of 2026-11-21 (A-emd-pbh)

## A-emd-pbh:conv_ball
{
 "status": "done",
 "established": [
  "Done: the G2 convergence series in tracks/A-emd-pbh/conv_ball ran in full. 14 card runs in 4 jobs, 3.50 card-hours of the 6 allowed, all with the core_gauge executable. Every member formed the horizon, first detected at t = 10.75-10.94, and every later search found it. Nothing is pending.",
  "Design (DESIGN.md; design run A-20261121-075131-2682bb0): nested static mesh with level boundaries fixed at 1, 2, 4 and 8 M and finest box [-1,1]^3. Finest cells M/16, M/32, M/64 (members A, B, C), 288 MeshBlocks with outer boundary 16 M, 344 with 32 M. Nested particle lattice, one particle per local cell. The lattice with 8 particles per cell on mesh h is the same as the lattice of mesh h/2, which gives a fixed-particle-number mesh sequence A-N64, B-N8, C.",
  "Data, all registered: data set 3 with the nested lattices, A-20261121-075356-1ad4c81; balls 1.25 and 1.35 times larger, A-20261121-075401-1412a08 and A-20261121-075404-ac51b7e. The larger balls keep the same exact core events; their largest 2m/R on the slice is 0.757 and 0.884.",
  "Processor smoke tests of all 6 decks pass (A-20261121-075916-0b98e86). The initial psi^4 on the line through the nested levels matches the exact slice to 4.8e-13 (figure run A-20261121-080727-e2f9074).",
  "Mesh triple A, B, C (final analysis A-20261121-120257-a2eb839). First-detection error 0.193, 0.068, 0.017 M (orders 1.51 then 2.02). Trapping error per particle 0.093, 0.022, 0.0077 M (orders 2.05, 1.53). Finder lag 0.43, 0.20, 0.09 (order 1.1). Core shell error at turnaround 8.1e-3, 3.1e-3, 1.1e-3 (order 1.4). Horizon-mass median error 7.4e-3, 2.1e-3, 2.1e-4; C is below the source paper's Oppenheimer-Snyder level of 1e-3 (main.tex:945) and below its best AMR particle RMS of 7.3e-4 (main.tex:1484).",
  "Turnaround time (cycloid fit) -0.0148, -0.0127, -0.0030 M: it does not converge from A to B, only from B to C (order 2.1). The prediction bounds G5 for the turnaround were refuted at every mesh; the other predictions G1-G4 and G6 held (JOURNAL entries 5, 8, 12).",
  "Particle-number leg (B-N8 analysis A-20261121-104359-4ce67d9, A-N64 analysis A-20261121-110025-e6aec8c). At mesh B the time errors do not depend on particle number: first-detection error +0.0705 against +0.0675 M. The horizon mass does: -2.1e-3 with 1 particle per cell, -3.0e-4 with 8. At a fixed 4969736 particles the mass error is +5.0e-4, -3.0e-4, -2.1e-4 on meshes A, B, C.",
  "Ball-radius leg (job-1 analysis A-20261121-085252-f4ed504 for A; job-3b analysis A-20261121-115055-4554451 for B). At A the time errors vary with the ball radius by more than the mesh step, which refutes that prediction at A. At B the spread shrinks (first-detection 0.093 to 0.042 M, trapping 0.064 to 0.015 M), so the B prediction holds. The horizon mass varies by less than 1e-3.",
  "Boundary leg: an outer boundary at 32 M gives the same results as 16 M, to 1e-7 at mesh A and 1e-11 at mesh B.",
  "Measured cost: particles cost about 2e-7 card-seconds per particle per step, three times the model; C ran at 1.88 s per cycle and peaked at 41.4 GB."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/DESIGN.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/analyse.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/converge.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/compare.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/common.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/turnaround.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/make_lists.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/make_decks.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/smoke.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/scripts/smoke_fig.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/decks/",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/conv_ball/lists/",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-120257-a2eb839/convergence.md",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-120257-a2eb839/fig_convergence.png"
 ],
 "commits": [
  "8a13936c DESIGN.md and predictions S and G, committed before any simulation",
  "0b98e869 card lists and the smoke-test script",
  "6bb1a8b0 smoke tests of all six decks pass",
  "7de4e48b outcomes of card job 1",
  "75aa3ef5 job 3 split into 3a and 3b, with predictions written before submission",
  "8164e35b interim C result for the turnaround leg",
  "c150ff26 B-N8 outcome",
  "47947064 A-N64 outcome",
  "6c47d207 job 3b outcome",
  "7a822157 mesh triple complete",
  "40f25259 final README; branch track/A-emd-pbh pushed (fast-forward, c13df175..40f25259)"
 ],
 "failed_or_open": [
  "The turnaround time does not converge between meshes A and B, only between B and C. Its prediction bounds (G5) were refuted at every mesh. The shell error at turnaround converges at order about 1.4.",
  "The ball-radius leg was run only on meshes A and B. A C-R1.25 member would need the nestC lattice of the 1.25 ball and a chain of about 2 card-hours; how to do it is in the README.",
  "The mass error at the first detection is not a usable measure: it reflects the exact-slice estimator at the moment the horizon forms (B gave 4.5e-2). Mass errors are judged on the median over detections.",
  "Not yet checked: the reading of the G2 criterion (JOURNAL entry 12) has not been checked by a second agent.",
  "Push: the helper instructions said 'Do not push' while the package brief and batch notes said to push. I pushed track/A-emd-pbh as a fast-forward; it also published other helpers' commits that were already on the branch.",
  "Journal timestamps of entries 8 and 10 are a few minutes ahead of the actual times."
 ],
 "requests": [
  "None to other owners."
 ]
}

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "Lead of A-emd-pbh, batch 2b (2026-11-20 23:47 to 2026-11-21 00:45 PST). Pushed at c13df175 (track/A-emd-pbh).\nESTABLISHED: I reran every package finished since 2026-11-15 from its registered outputs, and every rerun is bit-identical to the original. That covers the G1 verifier, szekeres, g1close and the gate reviewer's checks A-F (runs A-20261121-075605-351d611 and repeat -075933-338a6ff), and runs_ball, which finished during this session (A-20261121-082814-6fadb30). My predictions L1-L13 hold; L10 holds only on its values (details under FAILED). Review: tracks/A-emd-pbh/stage/REVIEW-wave3.md.\n- BH-1R (runs_ball, rechecked): the apparent horizon is persistent from t = 10.875 (41 of 41 later searches converge). Its mass is 2e-2 high at first detection and within 1e-3 of the exact slice mass after t ~ 11.7. This is one resolution and has no independent check yet.\n- Szekeres: the LTB limit, dipole order and error budget reproduce, and the 15 unit tests pass. The N=32 run goes non-finite at tau = 26 (my own reader).\n- Two cut runs had already finished with exit 0. I closed them: Szekeres file preparation A-20261120-223422-8cc4241 (rest mass converges to 2e-10) and periodic P0L data A-20261120-223123-f436c39 (the helper's prediction D3 holds).\n- New finding: every deck of the track sets the horizon finder's hmean_tol to 100, which core reports can stop the finder from searching. BH-1 at uniform M/8 never converged a search, so \"no finder detection\" there does not show there was no horizon.\nFAILED: three faults of my own, all on record. My first rerun's figure had an empty panel. My runs_ball rerun exited 1 because I sent the figure output into the run directory itself; the numbers were written first and are identical. I first judged the fixed-box job 4748 a failure; all its members actually ran to t = 24. L10 matched on every value but not on structure: compare.py gained three keys after the run. Helpers' refuted predictions are on record in their journals (runs_ball B1, B2, B5, S3).\nGATES: G0 was signed on 2026-11-19, and its one open item, C18, is now PASS at G1. G1 is complete for independent review and signature:\n- C20 is closed: STATUS, JOURNAL, HANDOFF and RISKS are rewritten.\n- C18 is PASS on my judgement; all 20 checklist items are PASS.\n- The reviewer's reservations are answered in REVIEW-wave3 section 5.\n- The full verify with checksums gives 13 PASS, 1 WARN and 2 FAIL (clean, runs). Neither failure comes from G1 evidence; each is explained in STAGE_REPORT.md.\nI do not pass the gate myself.\nCARD-HOURS: 0 used this session. G2 total so far is about 1.92 of 60.\nNEXT: (1) verify_bh resumes from its journal entry 2 to give BH-1R its independent check. (2) conv_ball analyses its card jobs 4776 and 4781, with hmean_tol_0 = 1e30 in new decks. (3) Resume the Szekeres card series and the periodic P0L run; the latter's four uncommitted files were left alone.\nREQUESTS TO ORCH: sign G1; waive A-20261121-064515-aa13c8f, the reviewer's failed first attempt, whose scratch script was later edited. No waiver is needed for the runs_ball manifests; both are closed.\nPENDING: Slurm 4776, run A-20261121-075926-d10c2c1, RUNNING (conv_ball card job 1). Slurm 4781, run A-20261121-083336-6a82131, PENDING (conv_ball member C chain). Outputs go to scratch/A-emd-pbh/&lt;run id&gt;/.",
 "gates_complete": [
  "G1"
 ],
 "failed": [
  "Lead's first re-check run A-20261121-075605-351d611: figure panel (a) empty (every difference exactly zero, below the axis floor); repeated as A-20261121-075933-338a6ff",
  "Lead's runs_ball re-check A-20261121-082814-6fadb30: L11 rerun exited 1 (SameFileError from the lead's own --figdir redirect, after the JSON outputs were written; numbers identical)",
  "Prediction L10 holds only on values: three keys added to compare.py (commit ebe70b41) after the registered run",
  "Lead's first judgement that fixed-box job 4748 failed early was wrong (all members rc=0 to t=24)",
  "Helper failed predictions on record: runs_ball B1, B2, B5 refuted, S3 second part refuted, R2 fails for the SR-2 local maximum (+0.035 M); szekeres P5, P7, P11, P14, P15",
  "Gate reviewer's run A-20261121-064515-aa13c8f (failed first attempt; waiver asked)"
 ],
 "next": [
  "verify_bh: resume from verify_bh/JOURNAL.md entry 2 (registered C1-C5, VERIFIER.md), the independent check of the BH-1R horizon",
  "conv_ball: analyse card job 1 (Slurm 4776) and member C chain (Slurm 4781) with converge.py; use hmean_tol_0 = 1e30 and finder diagnostics in new decks; report horizon time and mass errors versus N and dx",
  "Resume the Szekeres card series (files ready in A-20261120-223422-8cc4241; about 1.2 card-hours; K_ij via variable = adm) and the periodic P0L relaxed-lapse run (commit its four stranded files first)"
 ],
 "requests_to_orch": [
  "Sign off G1 of A-emd-pbh: package complete, C20 closed, all 20 items PASS, reviewer recommends PASS WITH RESERVATIONS (outbox 20261121T080815Z__to-orch__g1-sign-off-and-waivers, follow-up g1-no-waiver-needed)",
  "Waive A-20261121-064515-aa13c8f in coord/WAIVERS.md: the gate reviewer's failed first attempt, whose scratch script was edited for its rerun A-20261121-064537-2bcf310 (outbox waiver-reviewer-failed-attempt)"
 ],
 "runs_pending": [
  "A-20261121-075926-d10c2c1 (Slurm 4776, RUNNING): conv_ball card job 1, output scratch/A-emd-pbh/A-20261121-075926-d10c2c1/, read by conv_ball/scripts/analyse.py and converge.py",
  "A-20261121-083336-6a82131 (Slurm 4781, PENDING): conv_ball chain of member C (M/64), output scratch/A-emd-pbh/A-20261121-083336-6a82131/, read by conv_ball/scripts/analyse.py and converge.py"
 ]
}

## A-emd-pbh:runs_ball
{
 "status": "done",
 "established": [
  "Card runs closed with nrpic-run finish, all completed: A-20261119-144419-13d5601 (SR-1L and BH-1), A-20261119-164634-f1fe887 (BH-1R) and A-20261120-223310-a9ce31a (fixed-box SR-1L, Slurm 4748, 0.024 card-hours). Five registered analyses also completed: A-20261121-074923-d396d73, A-20261121-080558-02c3188, A-20261121-081153-b92c08c, A-20261121-081138-ebe70b4, A-20261121-081605-f95b10c.",
  "SR-1L (relaxed lapse on data set 2t), A-20261121-074923-d396d73. S1, S2, S5 and S6 hold. S3 holds on the lapse (it stays above the reference) but is refuted on the clock: central proper time at t=44 is 43.44 (dx=M/2) and 43.70 (dx=M), against a predicted 29.9-40. No horizon by t=44, about 1 M short of the first trapping time 44.35. S4: core error at tau=16.894 is 6.4e-4 (M/2, better than predicted), 1.52e-4 (M/4) and 1.38e-2 (M). Light speed alpha/sqrt(g_rr) on the line is at most 1.11 for t<=20 (A-20261121-081605-f95b10c). JOURNAL entries 11 and 19.",
  "BH-1 on uniform meshes (dx = M/4, M/6, M/8): B1 and B2 refuted, B3 holds only for the per-particle part, B4 undecided, B5 refuted, B6 holds. The finder (started at 3 M) found nothing in 64-65 searches. The first slice with a trapped sphere is at code time 10.33, 10.41 and 10.47. At M/8 the line shows a trapped sphere from t=11.0 at coordinate radius 0.44-0.47 M, with Misner-Sharp mass 0.694-0.716 against an exact 0.688-0.692. The fields stop being finite at t=14.31, 14.50 and 15.03 (first non-positive metric determinant); breakdown criteria in A-20261121-081153-b92c08c. JOURNAL entry 11.",
  "BH-1R (one refined level of M/16 cells): finite to t=16. The finder first detects the horizon at code time 10.875 (first trapped slice 10.54) and finds it in all 41 searches up to 15.875. At first detection the particles' clock at the horizon is 0.046 M short of the exact trapping time of their shell; from t=11.25 the difference stays within 0.012 M. Horizon mass against the exact mass of the same slice: +1.97e-2 at first detection, median -4.5e-4 over the first 4 M, and within 6.3e-4 from t=11.75 on. That is the same order as the source paper's level (main.tex lines 945 and 1484) after the formation transient, at one resolution only. Central lapse below 0.1 from t=12.98. Largest |H| about 5 inside the horizon, mean 3.5e-3. Entry 10 items: three hold, two refuted (mass at first detection; shell error 2.77e-3 at turnaround). Runs A-20261121-080558-02c3188 and A-20261121-081153-b92c08c; JOURNAL entry 12.",
  "Particle excision, A-20261121-081153-b92c08c (excision.py, prediction E in entry 16). The lapse criterion acts on the lapse interpolated at the particle. In BH-1 at dx=M/2, 515 particles were removed while every cell lapse was at least 0.484; their interpolated lapse was 0.096 (median), within 0.11 M of the origin. E1 refuted. In BH-1R, 325784 particles (rest mass 0.827) were removed inside the horizon from t=12.70, and 74208 of them before any cell lapse fell below 0.1. In BH-1 at M/4 to M/8 all particles were lost at the blow-up, because their states were no longer finite. JOURNAL entry 11.",
  "Window-free turnaround estimators, A-20261121-081138-ebe70b4 (turnaround.py; figure figs/fig_turnaround_windows.png). The GCV spline S reproduces the local maximum. The whole-record cycloid fit C is window independent only where the shell error has no secular drift (SR-1L at M/4; SR-2 at M/4 for windows of 4 M and more). Prediction T's refutation clause is met for SR-1. R2 for SR-2 at M/4 is re-judged: it holds for the secular turnaround (C = +0.0178 +- 0.0023, bound 0.02) and fails for the local maximum (V3 +0.031, S +0.035). SR-1 breakdown times with their criteria: first non-positive determinant 32.875 / 30.25; |H| above 1e10 at 33.0 / 30.75; first non-finite cstat record 33.125 / 31.0 (dx = M/2 / M). JOURNAL entry 18.",
  "Fixed box [-32,32]^3, A-20261121-081605-f95b10c. At fixed box and lattice the SR-1L core error falls 1.21e-2 -> 9.13e-4 -> 1.52e-4 (orders 3.73 and 2.59), so F1, F2, F3 and F5 hold. The box size does not matter: core error 6.399e-4 against 6.400e-4 for box half-widths 32 and 64. The lattice does matter, so F4 is refuted: with h=M/4 at dx=M/2 the core error is 43 percent larger and the turnaround moves by 0.019 M. The turnaround error changes sign between M/2 and M/4, so no order is claimed for it. JOURNAL entry 19.",
  "compare.py fixes, all backward compatible. The 2t gauge figure had drawn a(tau) as the 'reference'; it now draws the relaxed-lapse reference (the numbers were always right). New option --line-hmax, default 1 unchanged: the default cut all of BH-1R's line diagnostics after t=0. New output keys line_light_speed and finder_g2. JOURNAL entry 17."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/compare.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/excision.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/after_wave3.sh",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/turnaround.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs_ball/figs/",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-074923-d396d73/manifest.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-080558-02c3188/manifest.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-081153-b92c08c/manifest.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-081138-ebe70b4/manifest.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-081605-f95b10c/manifest.json"
 ],
 "commits": [
  "1ad4c812 prediction E and excision.py",
  "3c94b650 figures of A-20261121-074923-d396d73",
  "cb9df215 figures of BH-1R analysis A-20261121-080558-02c3188",
  "ebe70b41 compare.py gauge-figure fix, --line-hmax, light speed, finder_g2; after_wave3.sh part bh (entry 17)",
  "92b37ee9 entry 11 (S, B, excision)",
  "c94d6860 entry 12 (BH-1R, G2 items)",
  "1d3c88e6 entry 18 (outcome T, R2 re-judged, SR-1 breakdown criteria)",
  "a698d092 entry 19 (fixed box, S6) and figures",
  "c57776d6 README results table, how to rerun, requests",
  "d521a240 entry 20 (end-of-session state)"
 ],
 "failed_or_open": [
  "Not pushed: the helper rules of this batch say 'Do not push'; all commits are local on track/A-emd-pbh for the lead to push.",
  "Prediction B (BH-1 on uniform meshes up to M/8) is refuted: no finder detection and fields not finite before t=16. Entry 10 (BH-1R) is refuted on the mass at first detection (2e-2) and on the core shell error at turnaround (2.77e-3).",
  "The window-independence claim of prediction T is refuted for SR-1. R2 for SR-2 depends on the estimator.",
  "Convergence of horizon time and horizon mass is not shown: BH-1R exists at one resolution only, and its outer boundary at 16 M spoils the vacuum exterior (that is conv_ball's package).",
  "The cause of the lapse undershoot near MeshBlock corners is a hypothesis, not tested.",
  "The finder was not run on BH-1 at uniform M/8 with BH-1R's settings (start radius 1 M).",
  "The _box turnaround figures do not label the three M/2 runs apart (cosmetic; the numbers are in entry 19). fields.py found no field dumps in BH-1R.",
  "No card runs pending: no new card job was submitted in this session."
 ],
 "requests": [
  "core: excision near MeshBlock corners. The lapse interpolated at particles near the origin was 0.096 while no cell value was below 0.48 (BH-1 at dx=M/2), so the lapse criterion fired with no cell below 0.1. Please check the interpolant against the cell values and consider excising on the cell values. Please also record the removal code (lapse, horizon, non-finite) per particle.",
  "core: finder start radius. Started at 3 M, the finder missed a horizon of coordinate radius 0.45 M at dx=M/8; started at 1 M (BH-1R) it found it in every search. Please consider several start radii or a start from a trapped-surface probe.",
  "core: please confirm that bh.athinput and bh_smr.athinput (lapse_leak) run unchanged on core-v0.5, which has the z4c_guard stop for non-finite runs.",
  "lead of A-emd-pbh: run BH-1R at a second refined resolution with a larger box for the G2 horizon convergence. Use the cycloid estimator C, with V3 and S beside it, for the G2 turnaround criterion. Name the criterion with every breakdown time (entry 18 has the wording). Treat the lattice as a separate convergence leg (entry 19)."
 ]
}


# Batch 3 of 2026-11-21 morning (A-emd-pbh)

## A-emd-pbh:periodic_threshold
{
 "status": "partial",
 "established": [
  "Exact LTB reference R1, runs A-20261121-125808-7366ccd and A-20261121-130103-e007f42 (scripts/ltb_reference.py, scripts/ltbref.py; figure figures/fig_ltb_reference.png, checked by eye). [VERIFIED] The paper's profile (MDPBH.tex:573-743) at mu = 0.3 has every shell bound, crunch time increasing outward and no shell crossing up to tau = 3000. Central crunch at tau = 85.72 (8.82 t_H). The first marginally trapped sphere appears at the centre together with the central crunch, and the apparent horizon then grows outward from zero mass. So the exact solution does have trapped spheres before shell crossing; P0L keeps mu = 0.3.",
  "Reference B, the exact spherical future of the code's own P0L initial slice (same runs). It has the same structure but runs 1.5 times faster: central crunch at tau = 56.8 (5.87 t_H). At equal mass, turnaround, trapping and crunch come 16-17 per cent earlier (median for 0.8 < r0 < 3; up to 30 per cent in that range, 35 per cent at r0 = 0.3). The central shells are 13 per cent younger (age 0.577 against 0.667), so make_field's data at eps_i = 1 carry a decaying (bang-time) mode. The code's mu = 0.3 is therefore not the paper's mu = 0.3 [VERIFIED for spherical evolution]. Axes and diagonals agree to 4.7e-3 in M. Periodic images are negligible: zeta at the face is 5.8e-8 of mu, about 1e-29 at the nearest image, and the box mean of zeta is 3.07e-3 (included in B). Event table of B for the axis shells is in JOURNAL.md and DESIGN.md 7.1.",
  "Earlier session's P0L data run A-20261120-223123-f436c39: prediction D3 holds (residual 6e-12, c = 0.088, delta_N max 0.118, alpha_min 0.805), recorded in JOURNAL.md.",
  "Relaxed-lapse deck inputs/peak_leak.athinput for release core-v0.5. Settings: 1+log lapse with advection, lapse_leak = 20 (T = 0.05 by core's rule) and lapse_leak_alpha = 1; Gamma-driver shift (0.75, eta 2); cfl 1.0 with dt_lightspeed 0.25, so the Courant number of light stays at most 0.25; guard on; finder with hmean_tol_0 = 1e30 and diagnostics; region norms; restart output. Every overridden option is declared in the deck.",
  "Processor smoke test K, run A-20261121-130655-0e84f0d (release core-v0.5 processor build, 4 cycles each). P0L and S1L exit 0. The finder searches in the box. S1L reproduces S1's t = 0 constraints (Hr_max 0.0471379 in both). Prediction refuted on the first step: it was 6.68e-3 = 0.25 dx/c with c = 0.73 on the finest level, not my predicted 0.0049.",
  "Reader check, run A-20261121-131819-ed01cef (scripts/compare_ltb.py on the smoke output; figure checked by eye). At t = 0 the code's areal radius at the 316 tracked particles matches reference B to 2.4e-5, and the far lapse matches the homogeneous relaxed-lapse solution to 2e-4. No prediction was written for this check; the journal says so.",
  "Predictions P1-P4 (P0L against B: background lapse, shell radii, turnaround and trapping, horizon time and mass, health) and S1-S3 (S1L beyond 21.9 t_H = coordinate 212.8, horizon between 10 and 22 t_H) are in JOURNAL.md (entry 2026-11-21 13:20Z), committed before submission.",
  "Card job 1 submitted: run A-20261121-131600-02b5d41, Slurm 4799, release core-v0.5 card build, list lists/job1.list (P0L to t = 140 under -t 25 min, then S1L to t = 220 under -t 30 min), wall 00:58:00. Pending; Slurm's estimated start is 10:57 PST.",
  "analyse_scouting.py gained --gauge leak, which converts the relaxed-lapse time to t/t_H. DESIGN.md section 7.1 and the README (wave-3 results table, nrpic-run rerun commands, Requests) are updated. Every commit of this package is pushed to origin/track/A-emd-pbh (a7876154)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/DESIGN.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/scripts/ltbref.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/scripts/ltb_reference.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/scripts/compare_ltb.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/scripts/smoke_leak.sh",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/scripts/analyse_scouting.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/inputs/peak_leak.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/lists/job1.list",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/figures/fig_ltb_reference.png",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-130103-e007f42/ltb_reference.json",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-130103-e007f42/ltb_reference.npz",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-131819-ed01cef/fig_compare_ltb_smoke.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-131600-02b5d41/manifest.json"
 ],
 "commits": [
  "7366ccd3 D3 outcome recorded; LTB reference scripts and relaxed-lapse deck draft committed; prediction R1",
  "e007f42f ltb_reference.py measures the axis/diagonal anisotropy in ln M vs ln r0",
  "1217b990 exact LTB reference R1 (A-20261121-130103-e007f42): paper profile traps only with its central crunch (8.82 t_H); the code's slice crunches 1.5 times earlier (5.87 t_H)",
  "0e84f0d0 relaxed-lapse deck finished for release core-v0.5; smoke-test driver and prediction K",
  "02b5d41d smoke test K outcome (A-20261121-130655-0e84f0d); card job 1 list and predictions P and S",
  "ed01cefb compare_ltb.py; analyse_scouting.py --gauge leak",
  "318e0a75 DESIGN 7.1, README wave-3 results, rerun commands and requests; reader check A-20261121-131819-ed01cef",
  "a7876154 journal records the pending card job 1 and the steps to close it (pushed to origin/track/A-emd-pbh)"
 ],
 "failed_or_open": [
  "Card job 1 not yet run: run A-20261121-131600-02b5d41, Slurm 4799, PENDING (estimated start 2026-11-21 10:57 PST, after this session's window). So P0L against LTB (P1-P4) and S1L (S1-S3) are not judged, whether the relaxed lapse gets past 21.9 t_H is still unknown, and the README/DESIGN rows for it say pending. Closing steps are in JOURNAL.md (entry 13:25Z): nrpic-run finish; compare_ltb.py on P0L with --ref scratch/A-emd-pbh/A-20261121-130103-e007f42; analyse_scouting.py --gauge leak on S1L; read the figures; judge the predictions.",
  "Either member of job 1 may end on its wall limit (-t 25 or 30 min) before tlim. It then leaves a restart file, and continuing it needs a job of its own (card cap left: about 1.5 card-hours).",
  "Refuted predictions, all on record: B1 (the code's slice carries a 13 per cent bang-time mode at the centre); B2 at its 20 per cent bound (up to 30 per cent); B3 at 1e-3 (measured 4.7e-3); L (proper time runs 0.95 ahead of coordinate time at t = 86, not within 0.5); K's first step (6.7e-3, not 4.9e-3).",
  "The first R1 run reported a spurious 14 per cent axis/diagonal anisotropy from linear interpolation of M in r0. It was corrected in a rerun; every other JSON number is identical.",
  "Not done: the optional S1-8ppc run, which separates the deposit's share of the constraint violation from the gauge's. Not done: the adaptive-refinement job of step 6. The release core-v0.5 card build passed core's short card check, including the 32^3 peak_amr deck, but the package keeps one job in the queue, so step 6 waits for job 1. Also open: a P0L resolution pair for G2 convergence.",
  "Possible issue: cfl 1.0 with dt_lightspeed 0.25 keeps light's Courant number at most 0.25, but where the lapse has collapsed the 1+log gauge speed is sqrt(2/alpha) times the light speed. This is not tested beyond 4 cycles (request W1 to core).",
  "Push: the batch text for helpers says 'do not push', while the package rules and the batch's no-lead clause say push. I pushed origin/track/A-emd-pbh at a7876154 (fast-forward, no merge needed)."
 ],
 "requests": [
  "To the lead: send B-emd-gw the draft message in periodic_threshold/README.md (Requests, wave 3). It gives the spherical periodic test at mu = 0.3 (not 0.5: make_field does not solve 0.5), the deck peak_leak.athinput, the data in scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3, and the exact reference ltb_reference.{json,npz} in scratch/A-emd-pbh/A-20261121-130103-e007f42. It notes that TT and Psi_4 must vanish apart from box harmonics and the 4.7e-3 cubic anisotropy, and that the card run is A-20261121-131600-02b5d41.",
  "To core, W1: confirm that cfl_number = 1.0 with dt_lightspeed = 0.25 is a supported combination, and consider an option to include the 1+log and Gamma-driver gauge speeds in the step limit.",
  "To core, W2 (sharpens wave-2 request 1): build a generator of the paper's slice (gradient-expansion data at eps_i << 1 on the torus). make_field at eps_i = 1 gives data whose mu = 0.3 collapses 1.5 times earlier than the paper's mu = 0.3, with a 13 per cent bang-time mode at the centre (A-20261121-130103-e007f42).",
  "To core, W3 (minor): on a static mesh <mesh_refinement> max_nmb_per_rank prints 'not used by the code', while the core-v0.5 READY says the particle restart file is sized by it. Which holds for static meshes?",
  "Card run pending: A-20261121-131600-02b5d41, Slurm 4799 (P0L, S1L; 0.97 card-hours requested)."
 ]
}

## A-emd-pbh:verify_bh
{
 "status": "done",
 "established": [
  "C1 CONFIRMED (run A-20261121-125359-22858c4). The LTB solution rebuilt from the format-2 table gives: core turnaround 3.371611 with R_max/R_i = 1.162312; first trapped sphere at the core edge, R_i = 2.653061, tau_AH = 9.551092, m = 0.6865625, R_AH = 1.373125; crunch 10.630490; m_AH at tau_AH + 2, 4, 8 = 0.696098, 0.704369, 0.718042; no shell crossing up to 0.999 of the crunch.",
  "C2 CONFIRMED (A-20261121-125427-35117a2). On the x line at t = 0, psi^4 and gamma match the table to 4.7e-13 and K to 1.6e-12 in all four runs; this agreement also confirms that the line sits at y = z = dx/2. Total mass is 1.00046406. Rest mass: 1.1459385723 from the table, 1.1459385718 from the particles on lattices 34, 51, 68 and 136. New finding: in BH-1R the int_E column of the history at t = 0 is 7.9e-4 below sum_m, while the uniform runs agree to 1e-15.",
  "C3 (A-20261121-125512-6df0ee3, follow-up A-20261121-125921-9c96b3f): BH-1R's horizon is first found at t = 10.875 and in all 41 searches after that (CONFIRMED). The mass claim at first detection is WRONG: m_irr = 0.701055 against the exact slice mass 0.687585, an error of +1.96e-2. The error is within 3e-3 from t = 11.625 and within 6e-4 from 11.75 to 15.875. The median over the first 4 M is -4.6e-4 (CONFIRMED). The finder's area equals the areal radius from the metric at the particles to 8e-4. Christodoulou mass equals m_irr to 2e-12.",
  "C3 proper time at the horizon at first detection: tau_p - tau_AH = -0.024 M from bin medians at r_h, +0.024 M mean of the 14 nearby particles (range -0.10 to +0.13). Section 1 calls this CONFIRMED within scatter. Section 4 sides with the producer's stricter REFUTED (-0.046 M), since both values at r_h are negative.",
  "C3 comparison with the source paper is NOT CONFIRMED because the quantities differ. The paper reports final masses after excision at t = 60 M against M_ADM: <~1e-3 (refs/arxiv_2611.12831/src/main.tex:945) and RMS 2.061e-3, 9.362e-4, 7.347e-4 (main.tex:1484). BH-1R's error of 6e-4 or less after t = 11.75 is of that order [JUDGEMENT].",
  "C4 (A-20261121-125449-689b5ec, A-20261121-130002-56a4c88): the BH-1 finder gives no finite result at M/4, M/6 or M/8 (CONFIRMED). Trapped points on the M/8 line from t = 11.0 at r = 0.4463: CONFIRMED with a fourth-order stencil. The first trapped time shifts with how the line is read (stencil, offsets): 11.25 with second-order differences, 11.75 when the line is treated as the axis. Afterwards r = 0.32, 0.21, 0.11. 'Non-finite near 15.5' is WRONG: the histories turn non-finite at 15.031, the z4c history and line at 15.25. M/6 is trapped from 11.5 (11.25 at fourth order) and non-finite at 14.5; M/4 trapped from 12.0 (11.75) and non-finite at 14.375. On the BH-1R line all four readings give trapping from t = 11.0.",
  "C5 (A-20261121-125646-166ae06, A-20261121-125939-80054f8): WRONG if 'core' means all tracked core particles. BH-1R at tau = 3.37: largest error 2.77e-3, at the particle 0.002 M inside the edge; 9.7e-4 for particles more than 0.05 M inside. M/8 at tau = 3.37: 5.3e-3 overall, 1.45e-3 more than 0.2 M inside. M/8 at tau = 9.0: 5.7e-2 overall, 1.5e-2 more than 0.2 M inside. All of the excess sits at the core edge.",
  ".trajmet.bin records hold 17 float64 values in all four runs, checked from the file sizes. docs/FORMATS.md on main now also says 17.",
  "VERIFIER.md sections 1-3 were committed (c2fde301) before the producer's analysis was read. Section 4 compares with runs_ball entries 11-12: every recomputed number agrees where the methods match, and each difference is traced to a different method.",
  "G2 gaps (VERIFIER.md section 3): the horizon-formation time exists in one run only; particle number and mesh spacing always change together; there is one ball radius; no late-time final mass against M; turnaround offsets do not shrink from M/6 to M/8 (-1.1e-2 both); the edge band needs separate reporting; constraints were not checked by me."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c3b_firstdetect.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c4b_stencil.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/c5b_edge.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/scripts/ (vbio.py, ltb.py, partdata.py, vbpaths.py, c1_exact.py, c2_initial.py, c3_horizon.py, c4_lines.py, c5_shells.py, figstyle.py)",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/verify_bh/figs/ (fig_c1_exact, fig_c2_initial, fig_c3_horizon_bh_smr, fig_c3b_firstdetect, fig_c4_lines, fig_c4b_stencil, fig_c5_shells, fig_c5b_edge .png)",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261121-{125359-22858c4,125427-35117a2,125449-689b5ec,125512-6df0ee3,125646-166ae06,125921-9c96b3f,125939-80054f8,130002-56a4c88}/manifest.json",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/<run id>/ (json, png, pdf outputs of the eight runs)"
 ],
 "commits": [
  "99911b42 verify_bh: predictions P1-P5 (earlier session)",
  "bccf7d36 verify_bh: readers, LTB, analysis scripts (earlier session)",
  "9c96b3ff verify_bh: outcomes of C1-C5 runs; follow-up predictions and scripts",
  "c2fde301 verify_bh: VERIFIER sections 1-3",
  "384c77cc verify_bh: VERIFIER section 4, README with requests, figures",
  "nrpic-run manifest commits: 35117a21, 689b5ec9, 6df0ee32, 166ae06b, 87a4df86, c4e7cb70, 56a4c88d, 45eddac8",
  "pushed track/A-emd-pbh 40f25259..384c77cc"
 ],
 "failed_or_open": [
  "Open: is the first-detection excess (+2e-2) in the spacetime slice or in the finder? The line mass at the finder's radius agrees with the finder at t = 11.0 and 11.5 but not at 11.25 (+9.9e-3 against -3.4e-3), and it scatters by about 1e-2 near the core edge. The producer judges it to be in the slice; I keep it [TO VERIFY].",
  "Open: the cause of BH-1R's int_E deficit of 7.9e-4 at t = 0 (deposit, or the mesh integral across two refinement levels).",
  "Section 1 gives a lenient CONFIRMED for the C3 clock item; section 4 recommends the producer's stricter REFUTED (-0.046 M). Section 1 was left as committed, to preserve its independence.",
  "Not done: constraint histories (cstat.hst) not analysed; finder settings not examined.",
  "The C5 verdict depends on which particles 'core-shell errors' covers; this is stated in VERIFIER.md.",
  "No card time used; no pending runs."
 ],
 "requests": [
  "To the A-emd-pbh lead: decide the C3 clock item (section 4 recommends the producer's REFUTED). For the slice-or-finder question, evaluate the finder's expansion on the line at finder times 10.875-11.5, or write line outputs at those times. Have G2 tables state the particle selection for shell errors, or report the core-edge band separately.",
  "To core (through the lead): in BH-1R (statically refined mesh), int_E at t = 0 is 1.145039 against sum_m 1.145939, while the uniform runs agree to 1e-15 (run A-20261121-125427-35117a2). Is the deposit or the two-level mesh integral short at t = 0?"
 ]
}


# Batch 5 of 2026-11-21 afternoon (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "Lead, batch 5 (A-emd-pbh), 12:19 to 12:46 PST. The cards now hold this owner's long runs, registered and submitted one at a time by a sequencer. Branch track/A-emd-pbh is pushed at c681b6cf.\n\nEstablished:\n- New package tracks/A-emd-pbh/threshold_ball: the first scan across a black-hole threshold, on the expanding ball. The top-hat core always becomes trapped before it crunches. So in the spherical case the only threshold is the finite-duration one of scope/SCOPE.md section 3 [JUDGEMENT]. With t_end = 45 M, the exact core contrast at threshold lies in (0.40, 0.42], about 0.410. The exact core events (turnaround, first trapped time, crunch, horizon mass) come from design run A-20261121-202520-3164672 and data run A-20261121-202812-cae4436.\n- Decks are copies of conv_ball's with <fastflow> diagnostics declared. Processor smoke test A-20261121-203211-6d3ce73 exits 0.\n- Predictions T1-T6 were committed at 12:41:43 (c48bd33b), before the first submission at 12:41:49.\n- Queue (threshold_ball/queue.txt), 12 runs on the core-v0.6 card build:\n  - eight contrasts from 1.0 down to 0.2 on mesh B (finest cells M/32, outer boundary 32 M);\n  - the threshold pair (0.42, 0.40) on mesh A (M/16), and 0.42 on mesh C (M/64);\n  - conv_ball's missing ball-radius member C-R1.25, on core_gauge to match its series.\n- Card time: model 15 card-hours, 32.7 requested, against 50.6 left of the G2 allotment. Announced in STATUS.md and to orch.\n- Sequencer: pid 2666191, state in scratch/A-emd-pbh/sequencer_threshold/. To stop it, touch STOP in that directory.\n- Periodic job 4799 (A-20261121-131600-02b5d41) was read (reading run A-20261121-203120-eaba95f, figure checked). Both members were stopped by the core-v0.5 guard (conformal factor not positive), P0L at t = 4.8 and S1L at t = 15.1. In both, the Hamiltonian-constraint norm jumps about 1e4 at t = 2.5. So the periodic set-up cannot support a long run or a refinement run yet. Request posted to core.\n- verify_bh's open point, as far as it affects the next runs:\n  - Horizon masses are judged on the median over detections; the mass at first detection is not usable (+2e-2 in BH-1R, +4.5e-2 in conv_ball's mesh B).\n  - The verifier's open clock item (particle proper time at the horizon) is judged REFUTED (-0.046 M), as its section 4 recommends.\n  - Whether the first-detection excess comes from the slice or the finder stays [TO VERIFY]. The scan writes the field dumps and line outputs that answer it.\n- conv_ball's final numbers and figure were checked against the report (stage/REVIEW-wave3.md section 6).\n\nFailed:\n- Periodic predictions P3, P4, S1, S2 refuted.\n- Smoke test A-20261121-203156-d094c56 failed: conv_ball's decks do not declare <fastflow> diagnostics, so the command-line option was refused. Fixed with copies of the decks in the package.\n\nGates: G0 and G1 are signed; G2 is not ready for review.\nCard-hours used this session: 0 (two chains pending).\n\nPosts: to core periodic-relaxed-lapse-blowup and bh1r-inte-deficit-two-levels; to B periodic-spherical-test-status; to orch cards-loaded-threshold-scan. Two inbox messages acknowledged.\n\nStill running: chains A-20261121-204149-c48bd33 (Slurm 4838, contrast 0.42) and A-20261121-204250-0bf45c7 (Slurm 4845, contrast 0.40), both PENDING. Outputs in scratch/A-emd-pbh/<run id>/. Queue lines 5-13 wait for the sequencer.",
 "gates_complete": [],
 "failed": [
  "periodic_threshold card job 1 (A-20261121-131600-02b5d41, Slurm 4799) failed, exit 3: the guard stopped P0L at t = 4.815 and S1L at t = 15.076 (conformal factor not positive); constraint norm jumps ~1e4 at t = 2.506 in both members",
  "Periodic predictions P3 and P4 (P0L horizon by t = 140, no guard stop) refuted",
  "Periodic predictions S1 and S2 (S1L past 21.9 t_H, horizon between 10 and 22 t_H) refuted; P1, P2, S3 not judgeable",
  "Smoke test A-20261121-203156-d094c56 failed: conv_ball's decks do not declare <fastflow> diagnostics, so AthenaK refused it on the command line; fixed with package decks and rerun as A-20261121-203211-6d3ce73 (exit 0)",
  "verify_bh clock item at first detection judged REFUTED (-0.046 M), as its section 4 recommends"
 ],
 "next": [
  "As each threshold_ball chain ends: close it with nrpic-run finish, write and register threshold_ball/scripts/analyse.py around conv_ball's compare.py, judge T1-T6 (step time of the first mesh-B chain first), look at the figures, record entry 3 onward",
  "Once core answers periodic-relaxed-lapse-blowup: a periodic deck that runs past t = 10, then P0L against the LTB reference and S1L; only after that the periodic refinement run",
  "Before the G2 review: a second agent on conv_ball's G2 reading and on the threshold_ball outcomes; redraw the architecture schematic against core-v0.6; report the core-edge band separately in shell errors; add the Szekeres card series to the queue"
 ],
 "requests_to_orch": [
  "Noted: an unattended sequencer (pid 2666191, scratch/A-emd-pbh/sequencer_threshold/) submits A runs through nrpic-run under the two-job rule and commits their manifests on track/A-emd-pbh; stop it by touching STOP in that directory if needed (outbox cards-loaded-threshold-scan)",
  "Card-hours: the threshold_ball queue asks 32.7 in total (model 15), above the 8-hour mark of decision 0014; announced in STATUS.md; G2 allotment left 50.6 before these runs",
  "No gate review requested this batch: G2 is not ready"
 ],
 "runs_pending": [
  "A-20261121-204149-c48bd33 (Slurm 4838, PENDING): threshold_ball B-d0.42 chain to t = 51; output scratch/A-emd-pbh/A-20261121-204149-c48bd33/",
  "A-20261121-204250-0bf45c7 (Slurm 4845, PENDING): threshold_ball B-d0.40 chain to t = 54; output scratch/A-emd-pbh/A-20261121-204250-0bf45c7/",
  "threshold_ball/queue.txt lines 5-13, to be submitted by the sequencer: A-mesh batch (A-d0.42, A-d0.40), B-d0.45, B-d0.50, B-d1.00, B-d0.70, B-d0.35, B-d0.20, C-R1.25 (conv_ball leg, core_gauge), C-d0.42 (mesh C, about 8 card-hours); state in scratch/A-emd-pbh/sequencer_threshold/done.txt"
 ]
}


# Batch 6 of 2026-11-21 afternoon (A-emd-pbh)

## A-emd-pbh:periodic_diag
{
 "status": "done",
 "established": [
  "Cause of the t = 2.5 jump in card job 4799 (A-20261121-131600-02b5d41): the Gamma-driver shift becomes unstable at the grid scale once the step on the finest level passes dt/dx = 0.685. The deck runs cfl_number 1.0 with dt_lightspeed 0.25. The light-speed limit (z4c_newdt.cpp) uses alpha sqrt(chi gt^dd) + |beta|, about 0.3 in the expanding box, so the level-4 step grows to 0.83 dx. The Gamma-driver's coordinate speed is sqrt(4 shift_Gamma/3 gt^dd) = 1, whatever chi and alpha are. See tracks/A-emd-pbh/periodic_diag/README.md section Verdict.",
  "Test B (von Neumann stability analysis with the code's nghost=4 stencils, RK4 and Kreiss-Oliger diss 0.5), run A-20261121-212800-d7f31a4: the shift subsystem is unstable above dt/dx 0.685 on level 4 and 0.65 on the 64^3 root mesh (0.77 and 0.80 without Kreiss-Oliger), first at the 3D grid-scale corner. Light is stable to 1.2. The 1+log lapse with leak 20 is stable to 0.97 on level 4 but only to 0.405 on the root mesh. Figure: figures/fig_vonneumann.png.",
  "Test A (card outputs read again), run A-20261121-222539-c4e42fe: the level-4 step passed 0.685 at t = 1.70 (P0L) and t = 1.77 (S1L). The Test B amplification accumulated over the card's own steps reaches 10^8.4 and 10^9.1 at the first jump line, matching both the rise and S1L's later jump. The two members' steps agree to 1.8% up to t = 2.3. At t = 4 the grid-scale part of Gam^x sits on levels 2-4 and is absent on levels 0-1. Figure: figures/fig_card_onset.png.",
  "Uniform 64^3 mesh with the lapse frozen, runs A-20261121-212941-9e68be1 and A-20261121-220510-6c46032: the Gamma-driver at cfl 1.0 grows at the grid scale in beta^x and Gam^x (G0 at t = 8.1, G5 one cycle earlier). G1 (cfl 0.5), G2 (zero shift) and G6 (cfl 0.6, seeded with 1e-10 white noise) stay smooth to t = 10-12. Analysis A-20261121-222626-2cb28d0, figures/fig_uniform.png.",
  "R2, run A-20261121-212853-4a52dea: the card deck itself on the core-v0.6 threaded processor build, with the shift switched off and nothing else changed, runs to t = 3.0 without a jump. The level-4 step reaches 0.83-0.94 dx and H_max ends at 7.6e-3, against 179 in the card's P0L at t = 2.51. Analysis A-20261121-230816-3d85012, figures/fig_refined.png.",
  "Excluded as the cause: regrid (the mesh is static), the level boundaries (the instability also appears on a uniform mesh), the lapse relaxation (G0/G5 fail with a frozen lapse; on level 4 lapse_leak x dt <= 0.39), the 1+log lapse speed, the matter and the deposit (P0L and S1L fail at the same time; G1/G2 change only the step or the shift), shell crossing, outputs, and the guard (it fires after the jump).",
  "Separate finding, verified: the lapse_leak relaxation term is stiff on coarse meshes. U0 (with the Gamma-driver) and U8 (without it) both fail the same way: jump at t = 3.18, then the guard stops them. U9 with lapse_leak 5 runs smoothly to t = 12. Runs A-20261121-212150-20ffbb6 and A-20261121-223054-ae9af0c, analysis A-20261121-224448-b53226c, figures/fig_leak.png. The limit is lapse_leak x dt of about 2.5 at the grid scale (Test B).",
  "Lowering shift_Gamma alone does not fix it: Test B' with shift_Gamma 0.3 (run A-20261121-222713-efe9eb8) puts the threshold at 0.94 on level 4 and 0.90 on the root mesh, still below 1.",
  "What Track A can run now: peak_leak.athinput with cfl_number 0.5, everything else unchanged (step at most 0.5 dx, below the 0.685 threshold). That needs about 14,300 steps for P0L to t = 140, about 41 card-minutes. S1L to t = 220 needs about 65 minutes, i.e. two chain segments.",
  "scripts/cpu_run.sh exits with status 2 and writes no footer whenever athena itself returns 0. Cause: its footer awk uses `-v load=`, a gawk builtin name. Reproduced with ATHENA_EXE=/bin/true; recorded in JOURNAL entry 9.",
  "Minimal reproducing input for core: inputs/diag_uniform.athinput with `scripts/run_uniform.sh <outdir> 2 G0`, compared against G1 and G2. It takes about 10 minutes on 2 processor threads and needs no card."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/outbox_draft/20261121T2300Z__to-core__periodic-gamma-driver-step.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/inputs/diag_uniform.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/inputs/diag_uniform_seed.athinput",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/vonneumann.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/card_onset.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/analyse_runs.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/run_uniform.sh",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/run_uniform2.sh",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/run_refined.sh",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/figures/fig_vonneumann.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/figures/fig_card_onset.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/figures/fig_uniform.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/figures/fig_leak.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_diag/figures/fig_refined.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/ (16 manifests A-20261121-212150-20ffbb6 ... A-20261121-230816-3d85012)"
 ],
 "commits": [
  "20ffbb61 periodic_diag: candidates and predictions before any run",
  "d7f31a48 U0 fails through the stiff lapse relaxation; G/R predictions",
  "56872971 Test B and G0",
  "b7dd9cec README draft",
  "6c46032f G1/G2 stable; seeded deck",
  "4cb257c3 G5/G6; fix onset search",
  "c4e42fef level-split tolerance",
  "72ddd830 figure clipping",
  "2cb28d08 figure colours",
  "efe9eb8a Test A outcome; shift_Gamma 0.3 predictions",
  "76d2d3d2 Test B' (shift_Gamma 0.3 not sufficient)",
  "ed4b269e figures, draft message, cpu_run.sh exit-2 cause",
  "ae9af0c6 README verdict and requests; U8/U9 predictions",
  "f60a75b4 U8/U9 isolate the stiff lapse relaxation",
  "ef5a2b3b README/draft carry U8/U9",
  "41e835d6 R2 runs past the jump; verdict; draft request to core"
 ],
 "failed_or_open": [
  "Not run, because of processor cost: R0 (the card deck with the Gamma-driver reproduced on processors, about 1.7 h on 4 threads) and R1 (cfl 0.5 on the card deck, about 3.5 h). The remedy cfl_number 0.5 is tested on the uniform mesh only (G1, G6). The first card job of the corrected deck is its refined-mesh test.",
  "Not run: the uniform cases U1-U7 (they carry the coarse-mesh leak stiffness that U0 showed), G3/G4 (S1 data, TSC deposit), and G7 (shift_Gamma 0.3; made moot by Test B').",
  "Predictions refuted, all on record in JOURNAL.md: U0 as a reproduction of the card's mechanism; the G0 onset time and the claim that G0 grows from round-off; the Test B threshold band [0.70, 0.78] (actual 0.685); 'level 4 far above outside' at t = 4.0 (level 3 is larger by then); shift_Gamma 0.3 making cfl 1.0 safe; the time at which U8 leaves its relaxation track.",
  "Where the instability first appeared within the refined mesh is not shown by a run (card snapshots are only every 2.0 time units). Origin on level 4 is a judgement supported by the guard cells and by Test B.",
  "Run A-20261121-220411-b7dd9ce is recorded as 'completed' by nrpic-run but produced no result (noise_amp was not declared in the deck). The journal and README say so.",
  "Not pushed, per the helper instructions; the lead pushes. The draft message to core is in periodic_diag/outbox_draft/ because this package may not write tracks/A-emd-pbh/outbox/."
 ],
 "requests": [
  "To the lead of A-emd-pbh: post tracks/A-emd-pbh/periodic_diag/outbox_draft/20261121T2300Z__to-core__periodic-gamma-driver-step.md to core as an outbox request. It closes our request periodic-relaxed-lapse-blowup (20261121T204327Z).",
  "To the lead: set cfl_number = 0.5 in periodic_threshold/inputs/peak_leak.athinput before the next periodic card job (the header's 1+log-speed rationale is superseded). That job doubles as the refined-mesh test of the remedy: about 41 card-minutes for P0L to t = 140; S1L needs two chain segments.",
  "To core (in the draft): (i) a step limit that counts the gauge speeds (Gamma-driver sqrt(4 shift_Gamma/3 gt^dd), 1+log sqrt(2 alpha chi gt^dd)) with the RK4/KO threshold of 0.685, or at least the rule cfl_number <= 0.6 with a Gamma-driver in the dt_lightspeed interface text; (ii) a step limit or warning when lapse_leak x dt exceeds about 2.5; (iii) fix the scripts/cpu_run.sh footer, whose awk `-v load=` uses a gawk builtin name and yields exit 2 with no footer."
 ]
}


# Batch 7 of 2026-11-21 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "Batch 7, A-emd-pbh lead (short session, decision 0027 items 2 and 6). Three things only, all done and pushed (track/A-emd-pbh at d2200d74).\n(1) Posted periodic_diag's request to core: tracks/A-emd-pbh/outbox/20261121T231546Z__to-core__periodic-gamma-driver-step.md (commit 548bd5fd). It asks for a step limit that counts the gauge speeds, a limit for lapse_leak x dt, and a fix to the footer of cpu_run.sh. It closes our earlier request periodic-relaxed-lapse-blowup.\n(2) tracks/A-emd-pbh/periodic_threshold/inputs/peak_leak.athinput now runs cfl_number 0.5 (was 1.0), with a CORRECTION header giving the cause and run ids (A-20261121-131600-02b5d41, A-20261121-212800-d7f31a4). It is the only periodic deck of this owner with a Gamma-driver and a step above 0.6. The other decks run 0.25. The diag_uniform decks stay at 1.0 on purpose: they are core's reproducer.\n- Prediction written before queueing: periodic_threshold/JOURNAL.md entry 2026-11-21 23:15Z (commit aa254891).\n  - Q1: norm(H) never jumps more than 10x between history records in t 1.5-6, H_max stays below 0.1 to t = 5, the level-4 step stays at or below 0.5 dx, and there is no grid-scale pattern.\n  - Q2: no guard stop before t = 20.\n  - Q3: about 0.17 s per step.\n  - Refuted by a jump or guard stop like job 1's at a later time, or by grid-scale growth on level 4 or at a level boundary. A late failure where gt^xx exceeds 1.9 would refute the margin, not the remedy.\n  - The remedy has so far been tested on the uniform mesh only; this job is its test on the refined mesh.\n- Corrected job 2 queued as lines 14 (P0L, to t = 140) and 15 (S1L, to t = 220) of threshold_ball/queue.txt, behind the scan. Both are chains on release core-v0.6, under package periodic_threshold, with the data checksummed (same sha256 as job 1).\n  - Both members run on the refined mesh past their expected horizon (P0L coordinate 80-130, S1L 97-213), so the extra horizon run fits inside these two lines.\n  - Card-hours asked: 2.0 + 3.0 (model 1.8). Dry runs through nrpic-run passed.\n- The sequencer (pid 2666191) registers each line through nrpic-run when a slot frees.\n(3) HANDOFF.md has the exact commands that read job 2: run ids from done.txt, chain status, finish, card_onset.py (Q1) through a directory of links, compare_ltb.py (P1-P4), analyse_scouting.py (S1-S3). STATUS.md (card-hours announced) and JOURNAL.md are updated.\nMistake on record (no damage): I first inserted a comment line inside queue.txt. That shifts the line numbers done.txt keys on. I removed it within a minute, before any submission; the note now sits at the end and HAND",
 "gates_complete": [],
 "failed": [],
 "next": [
  "When lines 14-15 have run: judge Q1-Q3 first (the Gamma-driver remedy on the refined mesh) with the HANDOFF commands, then P1-P4 against the LTB reference and S1-S3, and post the Q1 outcome to core",
  "As the threshold_ball chains finish: nrpic-run finish, write threshold_ball/scripts/analyse.py around conv_ball's compare.py, judge T1-T6 with figures",
  "Before the G2 review: a second agent on conv_ball's G2 reading and threshold_ball's outcomes; schematic against core-v0.6"
 ],
 "requests_to_orch": [
  "None new. For the record: periodic job 2 (queue lines 14-15) adds 4.9 card-hours asked (model 1.8) to the queue of this owner; total asked 37.6 of 50.56 left in the G2 allotment"
 ],
 "runs_pending": [
  "A-20261121-204149-c48bd33 (Slurm 4838, threshold_ball B-d0.42 chain, PENDING; read by T1, T3)",
  "A-20261121-204250-0bf45c7 (Slurm 4845, threshold_ball B-d0.40 chain, PENDING; read by T2, T3)",
  "threshold_ball/queue.txt lines 5-13 (scan, C-R1.25, C-d0.42), waiting in sequencer pid 2666191",
  "threshold_ball/queue.txt line 14: periodic_threshold job 2 P0L (cfl 0.5, chain 2.0 card-h, to t = 140), not yet registered; read by Q1-Q3, P1-P4",
  "threshold_ball/queue.txt line 15: periodic_threshold job 2 S1L (cfl 0.5, chain 3.0 card-h, to t = 220), not yet registered; read by Q1-Q3, S1-S3"
 ]
}


# Batch 11 (first attempt, paused) of 2026-11-24 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": true,
 "summary": "PAUSED: the pause flag appeared at 06:18 PST (five-hour window at 80%). I started nothing after that. Everything is committed and pushed (track/A-emd-pbh at 2077982c).\n\nESTABLISHED\n- Threshold scan of the expanding ball (A-20261124-131120-5c974ce, figures read; threshold_ball/JOURNAL.md entries 3-10):\n  - T1-T3 hold. Every mesh-B member with delta_c >= 0.35 forms a persistent horizon, with |ddet| <= 0.14 M and |dmmed| <= 9.4e-3.\n  - The code's finite-duration threshold equals the exact one: 0.41033 on mesh B against exact 0.41026; 0.4083 on mesh A (A-20261124-140131-48c636c).\n  - The extra horizon mass at first detection is in the slice, not added by the finder: the finder agrees with the slice's own trapped sphere on the mesh line within 0.3-1.5%.\n- Periodic job 2 (P0L A-20261122-235305-4ea0aa5): the cfl_number 0.5 fix holds on the refined mesh to t = 140 (Q1a/c/d, Q2, Q3; A-20261124-130507-10510ac). Posted to core.\n- P0L found no horizon. The slice is trapped only from t = 132, at coordinate r ~ 0.075, under four finest cells (A-20261124-131430-d1a2ee6). From the restarts the finder converges from no start radius (A-20261124-131232-e7b58f8).\n- Mesh-A guard stop: the processor restart G1 repeats the card stop exactly. G2 (no lapse_leak) stops 0.5 M later, at another cell. G3 was still running at the pause.\n- Interim G2 package in stage/G2: 9 PASS, 10 OPEN, 1 FAIL (C3). Verify: every check passes except the runs check, which fails only on runs still open. REVIEW-wave3 section 7 is written; RISKS rows 31-35 are new. Inbox: 3 acknowledged. Outbox: 2 posts.\n\nFAILED: G2 is not met and nothing goes to review. The failed predictions and runs are in the failed list.\n\nCARD-HOURS: 0 started this session. The eleven scan runs plus P0L closed this session recorded 7.32. G2 total: 12.83 used, 30.45 left.\n\nGATES: G0 and G1 are signed. G2 is not met; still missing:\n- converging constraint norms (C3);\n- a P0L horizon and the Szekeres runs (C1);\n- mesh C at the threshold;\n- a fresh-context verifier;\n- the ladder schematic, a slice mosaic and the note's G2 sections.\n\nORCH: rule on the 0.1 constraint bound of SCOPE section 3 (outbox constraint-bound-ruling).",
 "gates_complete": [],
 "failed": [
  "T4 reason refuted: mesh A finds the horizon (3 searches) then stops at the guard 2.3 M later (run A-20261121-235851-d2200d7 failed, exit 3, both members)",
  "T5: C-R1.25 ddet +0.040 vs conv_ball C +0.017 (difference 0.024 > 0.02)",
  "T6: constraint ratio on the line 0.11-0.21 at t = 0 and 0.3-3 later (bound 0.1); A members guard-stopped",
  "Q1b as worded: H_max above 0.1 only in the first ~0.3 time units (the data's own 0.49 at t = 0)",
  "P2 in part (r0 = 1.21 turnaround 4.9% > 3%; central lapse below 0.3 at t = 91, not before 70), P3 (no horizon found), P4 in part (region norm 0.168 > 0.05 by t = 50)",
  "F1 in part: slice trapped only from t = 132, mass 4.5-5.0 not within 10% of M_B 3.14",
  "F2: the finder converges from no start radius on four levels",
  "D0 in part: the first step is 8.9e-4, against the predicted 1.7e-3",
  "K, K2, K3: constraint floor does not converge in mesh or particle number before t ~ 6 and is not localized at refinement boundaries or density jumps",
  "Cut chains (preemption, not failure): C-d0.42 at t = 42 and S1L at t = 66 closed FAILED with MAX_SEGMENTS; both continued in place"
 ],
 "next": [
  "When the pause lifts: close G3 (A-20261124-132016-ecf12c3) and run K4 (threshold_ball entry 10, start command there) to test whether the time step or the source extrapolation causes the constraint floor",
  "When C-d0.42 (Slurm 5150) and S1L (Slurm 5149) end: nrpic-run finish, then judge T4 on mesh C and S1-S3; then P0L6 (D1-D5) and C-d0.40 (T7) from sequencer_b11",
  "G2 package: a fresh-context verifier of the conv_ball and threshold_ball numbers (C18), ladder schematic, slice mosaic, note G2 sections, Szekeres card series"
 ],
 "requests_to_orch": [
  "Rule on the 0.1 constraint bound of SCOPE section 3. Every run fails it from t = 0, while the invariant results converge. Outbox 20261124T133627Z__to-orch__constraint-bound-ruling.md; no reply needed before K4 has run.",
  "Information: G2 for Track A is not ready for review. stage/G2/OPEN.md lists what is missing. A fresh-context verifier agent is needed for C18 (no agent tool in this session)."
 ],
 "runs_pending": [
  "A-20261122-173202-f98c79f C-d0.42 continued in place, Slurm 5150 PENDING, t = 40 to 51. Output scratch/A-emd-pbh/A-20261122-173202-f98c79f/. Read by threshold_ball/scripts/analyse.py --member C-d0.42 (T4).",
  "A-20261123-025907-97bab8d S1L continued in place, Slurm 5149 PENDING (Slurm estimates it starts 11-25 05:09), t = 50 to 220. Output scratch/A-emd-pbh/A-20261123-025907-97bab8d/. Read by job2_q.py and analyse_scouting.py (S1-S3).",
  "sequencer_b11 (pid 207327; state in scratch/A-emd-pbh/sequencer_b11/, queue periodic_threshold/queue_b11.txt) holds line 1 P0L6 (6 levels, 7 card-h asked, D1-D5) and line 2 C-d0.40 (14 asked, T7). It submits them when fewer than two A jobs are queued or running.",
  "A-20261124-132016-ecf12c3: G3 processor restart still running at the pause (~20 min left). Output scratch/A-emd-pbh/A-20261124-132016-ecf12c3/G3/. Manifest still open: close it with nrpic-run finish."
 ]
}


# Batch 12 of 2026-11-24 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh, batch 12 (short session, one aim): this owner's four waiting card runs are now in the shared queue. I merged main first. The pause flag was not set.\n\nCancelled jobs found. sacct from 11:30 shows two jobs of this owner cancelled at 11:57 PST while pending: 5177 (S1L, A-20261123-025907-97bab8d) and 5178 (C-d0.42, A-20261122-173202-f98c79f).\n- Both chains had already computed in jobs 5149 and 5150 (09:43 to 10:33 PST) up to their wall-clock stops: S1L at t = 198.7 of 220 (newest restart peak.00016.rst), C-d0.42 at t = 45.96 of 51 (ball.00020.rst).\n- So I closed neither run as stopped. Both are continued in place.\n- The sequencer (pid 207327) is gone and its done.txt is empty, so queue_b11 lines 1 (P0L6) and 2 (C-d0.40) were never submitted or registered.\n\nNew wrapper: tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS> [--dry-run].\n- It submits one job for the same registered run, with the same executable (checked byte-identical to the chain's copy), the same deck (checked against chain/input.athinput), the same arguments, and JOB_NAME = run id.\n- It refuses when called outside the dispatcher.\n- After submitting, it adds a line to the manifest's notes and commits that one file.\n- Tests: the dry runs on both chains printed the expected submit_chain.sh lines. The two refusals I tried (outside the dispatcher; no segment left) both fired. The notes writer, tried on a scratch copy of a manifest, left every other field unchanged.\n\nQueue entries added (none has run yet; Slurm held 4 of 5 jobs of the account at 13:07 PST):\n\n| id | label | priority | what | why |\n|---|---|---|---|---|\n| q0012 | a-cd042-cont | 2 | continue A-20261122-173202-f98c79f, MAX_SEGMENTS 21 (16 used) | G2 OPEN item 3, T4 |\n| q0013 | a-p0l6 | 2 | P0L6, run id given at dispatch | G2 OPEN item 2, D1-D5 |\n| q0014 | a-cd040 | 2 | C-d0.40, run id given at dispatch | G2 OPEN item 3, T7 |\n| q0015 | a-s1l-cont | 5 | continue A-20261123-025907-97bab8d, MAX_SEGMENTS 9 (5 used) | S1-S3, not a G2 item |\n\nNone needs another's output, so none uses --after. The predictions written before these runs stand.\n\nRecords: HANDOFF.md has the table of queue id, run and what reads each one, with the commands to continue a chain again. STATUS.md has one line on the card plan. JOURNAL.md has this session's entry. I acknowledged orch's two messages of 2026-11-24. Commits ff1d614c, b882c5bb and ab664a3f are pushed to track/A-emd-pbh, and the worktree is clean.\n\nWhat failed: no prediction or run failed this session. One loose end: the processor run A-20261124-132016-ecf12c3 (tests G1-G3) ended with exit 0 at 06:31 PST, but the run tool still lists it as running; it is not yet judged or closed.\n\nGates: G0 and G1 are signed. G2 is not ready for review (9 PASS, 10 OPEN, 1 FAIL in stage/G2; C3, the constraint item, fails).\n\nCard-hours used this session: 0. Requested by the entries if they run: 7 (P0L6), 14 (C-d0.40), and a few one-hour segments for the two continuations.",
 "gates_complete": [],
 "failed": [],
 "next": [
  "When q0012 (C-d0.42) and q0015 (S1L) end, read them with threshold_ball/scripts/analyse.py (T4 mesh C) and job2_q.py / analyse_scouting.py (S1-S3), then close each with nrpic-run finish; if a chain again stops at MAX_SEGMENTS, queue continue_chain.sh again with a higher value.",
  "Judge processor run A-20261124-132016-ecf12c3 (G2/G3 of threshold_ball entry 5) and close it; then run K4 (entry 10) on the constraint floor C3.",
  "When q0013 (P0L6) and q0014 (C-d0.40) have their run ids, read them against D1-D5 and T7 (C-d0.40 needs its MEMBERS line in analyse.py) and update stage/G2/OPEN.md items 2 and 3."
 ],
 "requests_to_orch": [
  "The dispatcher runs threshold_ball/scripts/continue_chain.sh for q0012 and q0015. After submitting, it commits one manifest file on track/A-emd-pbh (a path-limited commit of the notes line). Please confirm that a commit made from inside the dispatcher is acceptable; otherwise I will drop it and record continuations only in the journals."
 ],
 "runs_pending": [
  "q0012 a-cd042-cont: A-20261122-173202-f98c79f continued in place, output in scratch/A-emd-pbh/A-20261122-173202-f98c79f/",
  "q0013 a-p0l6: P0L6, a new run registered at dispatch (nrpic-queue show q0013), output in scratch/A-emd-pbh/<run id>/",
  "q0014 a-cd040: C-d0.40, a new run registered at dispatch (nrpic-queue show q0014), output in scratch/A-emd-pbh/<run id>/",
  "q0015 a-s1l-cont: A-20261123-025907-97bab8d continued in place, output in scratch/A-emd-pbh/A-20261123-025907-97bab8d/",
  "A-20261124-132016-ecf12c3: processor run that ended with exit 0 but is not yet closed in the run tool"
 ]
}


# Batch 17 of 2026-11-25 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 17 (2026-11-25, 03:46 to 04:20 PST). Branch track/A-emd-pbh is pushed (57ef516c6).\n\nWhat is established:\n- q0012 C-d0.42 (A-20261122-173202-f98c79f, mesh M/64) ended DONE at tlim 51. It forms a black hole by the rule fixed in entry 1: the horizon is found in all 163 searches from t = 45.906. tau_det is 43.705 (exact 43.656), below 45, so the upper end of the threshold bracket, A_c(45) <= 0.42, also holds on M/64. Analysis A-20261125-115027-17b419e; the figures were looked at.\n- Measured on times both meshes share after t = 46.75 (A-20261125-115550-fe60ff1): the line MOTS mass error is 2.1e-3 on C against 5.2e-3 on B, and the finder masses of C and B agree within 3.3e-3. This measurement was made after seeing the figures, so it is not a prediction that held. The slice measures halve: core trapping error -0.096 on C against -0.209 on B.\n- A-mesh guard stop (A-20261125-120158-b76bfe3, figure looked at): G1 repeats the card stop and G2 moves it by 0.5 M. G3 (alpha_exc 0.3) passes it and reaches t = 48.5. In no variant does the horizon persist on M/16. Run A-20261124-132016-ecf12c3 is closed.\n- Documents updated: threshold_ball/README.md, stage/G2 (CHECKLIST, OPEN with the queue entry for each item, VERIFY_RESULTS, STAGE_REPORT), REVIEW-wave3 section 8, STATUS, JOURNAL, HANDOFF, RISKS row 36. Eight inbox messages acknowledged.\n\nWhat failed:\n- T4 mesh-C half, refuted as written: ddet -0.0135 against the bound 0.0075, and dmmed +2.36e-2 against 1.4e-3. Both bounds were below what the measure can resolve: the search interval, and medians taken over windows that differ between meshes.\n- G3's expectation \"stops like G1\" was wrong.\n- The first t4_common run (A-20261125-115530-a4f7dcd) had a NaN defect; it was fixed and rerun, and the defective run stays on record.\n- C3 stays FAIL.\n\nGate status: G0 and G1 are signed. G2 is not met (9 PASS, 10 OPEN, 1 FAIL) and is not ready for review. Verify (--no-checksums) fails only on 4 runs not yet finished.\n\nQueue changes:\n- Removed q0014 (C-d0.40, 14 card-h): no G2 item needs it. T7 stays on record, untested.\n- Added q0040 and q0041, the Szekeres card series for C1 (iii), about 1.6 card-h, priority 2, v0.7 executable, predictions P17-P21.\n- Kept q0013 (P0L6, C1 ii) and q0015 (S1L, the triaxial phase-1 G2 criterion of SCOPE).\n\nCard-hours used this session: 0 new. C-d0.42's total will be written at finish, which is still running detached.\n\nRequests to orch: one outbox file (20261125T115950Z) holds two requests, against the one-request-per-file rule: whether A must run the oblate/prolate row (A2) for G2, and a C18 verifier session. The ruling on the 0.1 constraint bound asked on 2026-11-24 is still pending.\n\nRunning: K4 = A-20261125-120525-8fb946e (processors, 6 cores, detached), ending about 06:00 and 08:00 PST. The finish of C-d0.42 runs detached (log scratch/A-emd-pbh/tmp/finish_cd042.log); it commits the manifest itself, and the next session pushes it.",
 "gates_complete": [],
 "failed": [
  "T4 mesh-C half (threshold_ball entry 1) refuted as written: ddet(C) -0.0135 vs bound 0.0075; dmmed(C) +2.36e-2 vs bound 1.4e-3 (A-20261125-115027-17b419e); bounds were below the measure's resolution and medians covered unequal windows",
  "G3 of entry 5 ('stops like G1') refuted: alpha_exc 0.3 reaches tlim 48.5 without a guard stop (A-20261125-120158-b76bfe3)",
  "t4_common.py first run A-20261125-115530-a4f7dcd: NaN for C and wrong search interval (script defect, fixed, rerun A-20261125-115550-fe60ff1)",
  "C3 constraints still FAIL: ratio to 16 pi E up to 1.94 on M/64 (C-d0.42), above the 0.1 bound",
  "T7 (C-d0.40) untested: q0014 withdrawn"
 ],
 "next": [
  "Judge K4 (A-20261125-120525-8fb946e, ends ~06:00/08:00 PST) against K4a-K4c with k4_compare.py (registered, figure) for C3",
  "Read q0040/q0041 Szekeres series (P17-P21, analyse_code_runs.py) and q0013 P0L6 (D1-D5) when they end; close each with nrpic-run finish",
  "G2 package items without cards: VERIFY rerun list (C6), ladder schematic (C10), schematics on v0.7 (C16), note G2 sections (C17); push the C-d0.42 finish manifest"
 ],
 "requests_to_orch": [
  "Rule whether Track A must run the oblate/prolate row (SCOPE A2) for G2 or core's prolate test covers it (outbox 20261125T115950Z)",
  "Schedule a fresh-context C18 verifier for conv_ball and threshold_ball numbers (same outbox file)",
  "Ruling on the 0.1 constraint bound of SCOPE section 3 (asked 2026-11-24, outbox constraint-bound-ruling); C-d0.42 on M/64 also exceeds it (1.94)"
 ],
 "runs_pending": [
  "q0013 a-p0l6: A-20261125-044641-7d5bd16 (Slurm pending; output scratch/A-emd-pbh/A-20261125-044641-7d5bd16)",
  "q0015 a-s1l-cont: A-20261123-025907-97bab8d (waiting in shared queue)",
  "q0040 a-szk-n64-128 (waiting; run id at dispatch)",
  "q0041 a-szk-n256 (waiting; run id at dispatch)",
  "K4 processors A-20261125-120525-8fb946e (detached, scratch/A-emd-pbh/A-20261125-120525-8fb946e/run.log)",
  "nrpic-run finish A-20261122-173202-f98c79f running detached (scratch/A-emd-pbh/tmp/finish_cd042.log); commits the manifest itself"
 ]
}


# Batch 18 of 2026-11-25 (A-emd-pbh)

## A-emd-pbh:stage/G2/verifier-c18
{
 "status": "done",
 "established": [
  "[VERIFIED] My own LTB reference, built only from the format-2 tables, reproduces the packages' exact columns. It gives 3.371611 for the core turnaround, 9.551093 for the core-edge tau_AH and 0.686562 for m in data set 3, and tau_AH values of 15.386139 ... 114.574469 that match all eight threshold tables to every printed digit. The core edge is the first trapped shell in every table. The reference first passed a closed-FLRW analytic test to 2e-11. Runs: V0 tests A-20261125-131605-f9e71ee; fig_v0a looked at in A-20261125-130535-b79555d.",
  "conv_ball recomputed from the raw card outputs (A-20261125-131436-e9ef7fb; figures fig_vconv_orders and fig_vconv_mass looked at in A-20261125-130753-314837e). Reproduced: all first-detection times; ddet for A, B, C as 0.1924, 0.0675, 0.0166 using the literal interpolation (claimed 0.193, 0.068, 0.017); orders of 1.51 and 2.03; dtrap with orders 2.05 and 1.53; the particle-number leg; the fixed-N masses of 2-3e-4; the boundary leg to 1e-7 and 1e-11; and a mass error for C below 1e-3.",
  "conv_ball caveats. (1) The value of ddet depends on how the tracked particles are interpolated across the core edge: the spread is 0.01-0.04 M at A and B and 0.02 M at C, which moves the B->C order between 1.3 and 2.0. (2) The tracked set fixes the exact horizon mass only to a bracket 1.1-2.1e-3 wide, so C's value of -2.25e-4 lies below that width. (3) Not reproduced: the mass median of A (6.3e-3 against 7.4e-3) and ddet of A-R1.35 (0.175 against 0.164). The README says the ball radius changes the mass 'by under 1e-3'; this holds at B but not at A, where the README's own table spreads by 3.3e-3.",
  "threshold_ball recomputed (A-20261125-131745-5388fde; fig_vthresh_searches, fig_vthresh_summary and fig_vthresh_masses looked at; claim table A-20261125-131935-bbac6fd). Reproduced: which members form a black hole under the entry-1 rule, for all 12 members (A-d0.42 and A-d0.40 have 3 finds each, then stop at the guard), and the times from which each horizon persists; tau_det to the printed digits, except A-d0.42 (off by 0.004) and C-d0.42 (43.689 against 43.705); the bracket (0.40, 0.42] at t_end = 45, with interpolated thresholds of 0.41033 on mesh B, 0.40828 on mesh A and 0.41026 exact; and C-d0.42 forming a black hole below 45.",
  "Not reproduced in threshold_ball: the mass medians of B-d0.42, B-d0.40 and B-d0.35 (mine are -2.4e-3, -6.7e-3 and -1.0e-3 against the claimed +2.8e-3, +3.2e-4 and +2.4e-3, all outside my brackets), and the C-d0.42 median of +2.4e-2 (mine is +1.0e-3, or -1.5e-3 over the README's own window). The claimed size comes back only if the exact mass is taken at the last trapped tracked particle (+3.2e-2; run A-20261125-131954-8c80a3f).",
  "Criteria that fail as written. C3, the constraint bound: the ratio exceeds 0.1 at detection in every member (0.7-3.0 on the line with r^2 weighting), and at t = 0 it is already 0.105-0.22 on every mesh, including mesh C (0.105). The mesh-C half of T4: |ddet(C-d0.42)| is 0.0095, 0.030 or 0.062 M depending on the interpolation, against a bound of 0.0075. T5: 0.024 M against a bound of 0.02 M.",
  "The first-detection excess of 4-7 per cent is measured against the shell at the finder's coordinate radius. Against that shell I find +2.1 to +5.4 per cent on mesh B and +7.3 per cent for C-d0.42; against the outermost exactly trapped shell there is no excess on mesh B. The finder mass equals the core edge's mass to within 1.7 per cent on B (run A-20261125-132256-b73f108). My line reader confirms that the finder mass matches the line MOTS on mesh C (-0.6 per cent) but cannot check this on mesh B.",
  "Reader defects found and fixed (V0d v and vi; runs A-20261125-131148-99204e1 and A-20261125-131458-396f809 are kept on record with their rule outcomes withdrawn). The finder's summary file repeats the last success after a failed search, so finds must be read from horizon_status_0.txt. The summary prints time with six significant digits, so status lines must be matched to the nearest time.",
  "[JUDGEMENT] SCOPE section 3 measures time by the proper time of the envelope. Read literally with the code's slicing, B-d0.42 would be detected at 46.50 and the bracket would move to (0.42, 0.45]. The invariant measure chosen in DESIGN gives the exact bracket under either reading.",
  "VERIFIER-C18.md sections 1-6 were written and committed (0e38a43f) before any of the lead's verdicts were read; section 7, the comparison, was added afterwards (096dfc67)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/VERIFIER-C18.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/tables.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vread.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vref.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vmeasure.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vmembers.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vtests.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vconv.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vthresh.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vtable.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vwindow.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/vshell.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier-c18/scripts/figstyle.py",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261125-131935-bbac6fd/tables.md",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261125-131745-5388fde/fig_vthresh_masses.png",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261125-130753-314837e/fig_vconv_orders.png"
 ],
 "commits": [
  "a1594c7c9 readers, LTB reference and predictions V0a-V0f before their tests",
  "b79555d68 tests V0a-V0f (fourth-order table derivative, extrapolation to the break)",
  "5b607af1c V0 outcome, predictions P1-P5 for conv_ball",
  "314837e41 conv_ball recomputation script",
  "f16241424 conv_ball recomputed; predictions Q1-Q8 for threshold_ball",
  "99204e173 threshold_ball recomputation script",
  "1b00953e0 read finds from the finder's status file; journal entry 3a",
  "(fix) match status lines by nearest time; journal entry 3b",
  "5388fde87 threshold_ball recomputed; entry 4 prediction",
  "5c05a1ee0 mass time series of the threshold members",
  "bbac6fd07 claim tables script",
  "8c80a3f40 mass medians over the windows of threshold_ball entry 11",
  "0e38a43fb VERIFIER-C18.md sections 1-6 and README (before reading the lead's verdicts)",
  "b73f10834 script for the finder mass against the shell at the finder's radius",
  "096dfc674 VERIFIER-C18.md section 7, comparison with the lead's verdicts",
  "071a931e6 list the superseded V0 rerun in the report"
 ],
 "failed_or_open": [
  "Not pushed: helpers do not push, by instruction; the lead pushes.",
  "VERIFIER-C18.md is at tracks/A-emd-pbh/stage/G2/VERIFIER-C18.md, as the task names, which is outside the helper directory. It is committed there.",
  "Failed predictions on record in the journal: V0e (line MOTS 3.1e-3 off in location); P2 (the three interpolations of ddet differ by more than 0.005 M; A-R1.35 off by 0.011); P4 (A's mass median off by 1.1e-3); Q3 (masses near the threshold); Q5 at t = 0 (the constraint ratio is not far below 0.1); Q7 (line MOTS on mesh B not checkable); entry 4 (C-d0.42 reaches +7.8 per cent early).",
  "Not checked: the turnaround columns and eta of conv_ball; the guard-stop restarts G1-G3 and the constraint-floor tests K-K4 of threshold_ball; costs; the line MOTS on mesh B, whose 5 cells across the horizon are beyond my second-order reader. No card runs were made (0 card-hours)."
 ],
 "requests": [
  "To the lead of A-emd-pbh: read finder outcomes from horizon_status_0.txt, matching status lines by nearest time, never from the summary alone; the summary repeats the last success after a failed search.",
  "To the lead of A-emd-pbh: state the interpolation used for ddet and its spread near the core edge (VERIFIER-C18.md section 5e). Quote mass errors below about 3e-3 together with the bracket of the exact mass that the tracked set allows (5f), or add tracked particles or a line Misner-Sharp reference at the core edge.",
  "To the lead of A-emd-pbh: name the time measure of the threshold in the gate text (5g). Correct the README statement that the mass varies with ball radius by under 1e-3 at mesh A.",
  "None to other owners."
 ]
}


# Batch 19 of 2026-11-25 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh, lead of batch 19 (07:04-07:50 PST, 2026-11-25). Branch track/A-emd-pbh pushed (def3abff1). No card time used or queued.\n\nEstablished:\n- C18: each finding in stage/G2/VERIFIER-C18.md now has an answer from a registered analysis (threshold_ball/scripts/c18_answer.py, run A-20261125-151126-7f79a83; threshold_ball/JOURNAL.md entry 12). Every member's black-hole classification and every persistence time stands when re-read from horizon_status_0.txt. The verifier's mass numbers stand. The README medians for B-d0.42, B-d0.40, B-d0.35 and C-d0.42 lie outside the range the tracked particles allow for the exact horizon mass (the range runs from the shell of the outermost trapped tracked particle to the next particle out). Those medians were replaced by that range in conv_ball/README.md, threshold_ball/README.md and checklist items C2, C7 and C8. The two A-mesh medians (-3.8e-2, -4.6e-2) were built on repeated summary rows and are withdrawn. conv_ball's detection-time convergence orders become 1.2-1.5 and 1.75-2.1, because the time depends on how the core edge is interpolated. Checklist C1 now names the threshold's time measure: the proper time of the core edge (the synchronous time of the exact solution). C18 stays OPEN until the numbers still to come are verified.\n- K4 (run A-20261125-120525-8fb946e, analysis A-20261125-150851-5545f8e, fig_k4.png): K4a, K4b and K4c hold. The constraint floor does not depend on the time step (within 0.2%) or on source extrapolation (within 0.8%), and the card and processor runs agree to 1e-3. K4 is not the smoothed-edge test that decision 0039 item 2(c) refers to; that test has not run, so C3 stays FAILED.\n- A2: I decided that S1L (A-20261123-025907-97bab8d, 20 particle snapshots) serves as A2, with the prediction written before any snapshot was read. Results: A-20261125-151629-bb77171 and A-20261125-151715-66f198f (fig_a2_crossing.png).\n\nFailed:\n- Predictions: P12c (README medians not inside the tracked-particle range), P12d (interpolation spread up to 0.27 M), and the A2 timing: the first crossing comes along z as predicted, but at 6.1-6.4 t_H on every clock against the band [3.4, 5.0]. A2 therefore FAILED; cause not named.\n- Analysis runs: two first attempts of the C18 analysis failed (A-20261125-150848-401a271, A-20261125-150943-69ea256); they are kept on record.\n- Stage verify FAILS only because the two queued chains are not finished. I ran it without checksums after stopping the full checksum pass at 35 minutes (exit 143).\n\nGates: G0 and G1 are signed. G2 is not met: 9 PASS, 10 OPEN, 1 FAIL (C3). The package is not ready for review; stage/G2/OPEN.md lists what each item lacks.\n\nCard runs still in the queue:\n- q0013 P0L6 (A-20261125-044641-7d5bd16): at t = 138 of 140, Slurm job 5296 pending. Output in scratch/A-emd-pbh/<run id>.\n- q0040 and q0041 (Szekeres series): waiting.\n- q0015 S1L continuation: waiting; not needed for A2.\n\nRequests to orch: confirm how C3 is judged (outbox c3-smoothed-edge-test). An info post (c18-answered-k4-a2) reports the rest.",
 "gates_complete": [],
 "failed": [
  "P12c refuted: the README mass medians of conv_ball A, B-d0.42, B-d0.40, B-d0.35, C-d0.42 and both A members lie outside the range the tracked particles allow (A-20261125-151126-7f79a83)",
  "P12d refuted: the detection-time interpolation spread reaches 0.27 M on B and 0.12 M on C-d0.42, above the predicted 0.04 and 0.1",
  "A2 prediction refuted: S1L's first shell crossing (along z, as predicted) falls at 6.1-6.4 t_H on every clock against the Zel'dovich band [3.4, 5.0] (A-20261125-151715-66f198f)",
  "C18 analysis runs A-20261125-150848-401a271 (a member without a status file) and A-20261125-150943-69ea256 (figure) failed; rerun as A-20261125-151126-7f79a83",
  "Stage verify of G2 FAILS on the two queued chains only (A-20261125-044641-7d5bd16, A-20261123-025907-97bab8d); the full checksum pass was stopped after 35 min, so a --full pass is still owed before any review",
  "C3 stays FAILED as written; T4 and T5 stay failed"
 ],
 "next": [
  "Newtonian-mode control of S1L's particles on processors (pusher = newton, newton_poisson = fft), first crossing read with periodic_threshold/scripts/a2_crossing.py, prediction first: tells a relativistic lag from the initial velocities (RISKS 39)",
  "Smoothed-edge test for C3 on processors (prep_bh.py --edge-w on meshes A and B, the section-3 ratio at t = 0 and the norms to t = 5, prediction first) once orch confirms that C3 is judged after it",
  "Read P0L6 (q0013; a first find in the status file at t = 118.1 needs a critical reading) and the Szekeres series (q0040, q0041) when they end; then run nrpic-stage verify --full and write the note's G2 sections"
 ],
 "requests_to_orch": [
  "Confirm how C3 is judged: decision 0039 item 2(c) calls K4 the smoothed-edge test, but K4 varied the time step and source extrapolation on the unsmoothed top hat. The smoothed-edge test has not run; A proposes running it on processors next and judging C3 after it (outbox 20261125T151524Z c3-smoothed-edge-test)",
  "Note: A2 was decided by the lead under 0039 item 2(a): S1L serves and its prediction failed, so no oblate card member is queued; q0015 is not needed for A2 (outbox 20261125T151524Z c18-answered-k4-a2)",
  "The stage tool looks for VERIFIER.md, but A's verifier report is stage/G2/VERIFIER-C18.md: please accept that name or say how it should be filed"
 ],
 "runs_pending": [
  "q0013 a-p0l6: chain A-20261125-044641-7d5bd16 at t = 138 of 140, Slurm job 5296 pending; output in /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261125-044641-7d5bd16 (read with compare_ltb.py, job2_q.py, line_trapped.py; predictions D1-D5)",
  "q0040 a-szk-n64-128 (waiting, p2): Szekeres N = 64, 128; read with szekeres/scripts/analyse_code_runs.py, predictions P17-P21",
  "q0041 a-szk-n256 (waiting, p2): Szekeres N = 256 chain",
  "q0015 a-s1l-cont (waiting, p5): S1L A-20261123-025907-97bab8d continued from t = 198.7 to 220 (S1-S3; not needed for A2)"
 ]
}


# Batch 20 of 2026-11-25 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 20 (07:54-08:55 PST, processors only, no card time). Everything is pushed to track/A-emd-pbh (0ad9f291f).\n\nC3, the smoothed-edge test (threshold_ball entry 13; predictions written before the runs; every figure looked at):\n- `prep_bh.py --edge-w` cannot be used on data set 3: expball requires R2 <= R_b - w (run A-20261125-160221-b68396f failed). So the smoothed members use a different profile: S1 (smooth core) and S2 (smooth core plus a 0.8 M outer taper); data in A-20261125-160436-462452d.\n- t = 0 (A-20261125-160849-8c01b54): section-3 ratio for top hat / S1 / S2 is 0.278 / 0.185 / 0.134 on M/16 and 0.174 / 0.146 / 0.116 on M/32. Smoothing alone does not meet 0.1 (prediction (a) refuted). S2's momentum norm falls 60-fold from M/16 to M/32 (prediction (c) holds), so the momentum floor is the density jumps.\n- Test D (A-20261125-161039-cb046d7): the remaining Hamiltonian residual comes from the PCS deposit at the refinement boundaries. With CIC the ratio drops to 0.0064.\n- Test F1 (A-20261125-161248-eecc672): S2 with CIC gives 6.4e-3 on M/16 and 5.8e-4 on M/32, converging at about order 4.\n- Test F2 is refuted on M/16 (partial reading A-20261125-165215-e3fe168): with CIC the ratio reaches 0.129 at t = 1. The evolution rebuilds the floor, whatever the data and the cloud.\n- C3 stays FAILED as written. The M/32 leg (S2c-B, still running) decides whether the violation falls with the mesh. If it does not, the gate review decides with the failure on record.\n\nA2 (stays FAILED as written):\n- A second derivation confirms the reference: D = a, a_H = r_m^2 = 6, lambda_z = 0.063, first crossing 4.35 t_H.\n- N-z (the same positions in Newtonian mode with Zel'dovich velocities) crosses at 4.55 t_H and stays within 0.02 of the Zel'dovich line (A-20261125-162905-d0ef1d7, -162951-bb0fb26). AZ1 is narrowly refuted (band edge 4.5).\n- N-f (S1L's particle file as it is, run in Newtonian mode) crosses at 0.43 t_H (A-20261125-165125-1640161). AZ2 holds in direction; its band is refuted.\n- So S1L's 1.46-fold lag is not in the reference, the clock, the reader or the initial positions. It lies in the GR evolution or in its coordinates; which one is not named.\n\nP0L6 (q0013): the chain has not ended (Slurm 5296 pending), so its t = 118.1 find was not read.\n\nGate status: G0 and G1 are signed. G2 is not met: 9 PASS, 10 OPEN, 1 FAIL (C3); stage collect, verify (--no-checksums) and report are done, and verify fails only on the 5 unfinished runs. Records written: REVIEW-wave3 section 10, OPEN.md, STATUS, JOURNAL, HANDOFF, RISKS 39-41. Outbox: a question to core on the PCS deposit at refinement boundaries; to orch, the C3 result plus a follow-up (c3-f2-refuted). Inbox was empty.\n\nCard-hours used: 0.",
 "gates_complete": [],
 "failed": [
  "C3S (a): smoothed members do not meet 0.1 at t = 0 and do not converge with PCS (0.134 M/16, 0.116 M/32; A-20261125-160849-8c01b54)",
  "C3S (b) withdrawn untested: member W (--edge-w on data set 3) is not admissible (data run A-20261125-160221-b68396f failed; second attempt A-20261125-160306-280d150 failed on a print key)",
  "F2 refuted on M/16: S2 with CIC exceeds 0.1 at t = 1 (0.129; A-20261125-165215-e3fe168)",
  "AZ1 narrowly refuted: N-z crosses at 4.55 t_H, band [3.7, 4.5] (A-20261125-162905-d0ef1d7)",
  "AZ2 band refuted (direction holds): N-f crosses at 0.43 t_H against [2.5, 4.3] (A-20261125-165125-1640161)",
  "A2 stays FAILED as written (decision 0040 item 7); C3 stays FAILED as written",
  "S1-A and S2-B (PCS) evolutions stopped by hand (PIDs 2597153, 2597154) to keep six cores; on record in entry 13"
 ],
 "next": [
  "C3 mesh leg: read S2c-B (M/32, to t = 1; run A-20261125-161154-62ce3dc) against S2c-A with edge_compare.py, prediction first; then judge C3 per 0039 item 2(c) with orch's answer",
  "A2: read N-z128 (run A-20261125-160633-e38d321) with a2_compare.py; then a control that separates a relativistic lag from a coordinate (shift) effect in S1L: gauge-invariant crossing measure or a GR member with zero shift, prediction first",
  "Read q0013 (P0L6, horizon_status only) and q0040/q0041 (Szekeres) when they end; nrpic-stage verify G2 --full once cores are free"
 ],
 "requests_to_orch": [
  "C3: the smoothed-edge test's result and follow-up are in outbox 20261125T161356Z__to-orch__c3-smoothed-edge-result.md and c3-f2-refuted. The 'judge on smooth members if F2 holds' question is withdrawn. C3 is to be judged after the M/32 leg S2c-B, with the failure on record unless the violation falls with the mesh",
  "Core was asked (outbox pcs-deposit-refinement-boundary) whether the PCS spike at static refinement boundaries is a property of the scheme or a defect. Please route it if core's next session is not reading outboxes"
 ],
 "runs_pending": [
  "A-20261125-161154-62ce3dc (processors, detached, 3 cores): S2c-A to t = 5 (~10:00 PST), S2c-B to t = 1 (~11:30 PST); output scratch/A-emd-pbh/A-20261125-161154-62ce3dc/",
  "A-20261125-160633-594a474 (processors, detached, 2 cores): PCS twin S2-A to t = 5 (~09:00 PST); output scratch/A-emd-pbh/A-20261125-160633-594a474/",
  "A-20261125-160633-e38d321 (processors, detached, 1 core): N-z128 after N-f, then a2_crossing on all three members; output scratch/A-emd-pbh/A-20261125-160633-e38d321/",
  "q0013 a-p0l6: chain A-20261125-044641-7d5bd16, Slurm 5296 pending (t = 138 of 140)",
  "q0040 a-szk-n64-128, q0041 a-szk-n256: waiting in the shared queue (p2)",
  "q0015 a-s1l-cont: waiting (p5)"
 ]
}


# Batch 23 of 2026-11-25 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 23 (2026-11-25, 18:17-18:55 PST). Everything is committed and pushed (track/A-emd-pbh at f0e29456e). No card time used. Every run that ended was closed before it was read, and every outcome was judged against a prediction written before the run. Figures were looked at.\n\nWhat is established:\n- C3, mesh leg (threshold_ball entry 14; analysis A-20261126-022624-c663e0f). The smooth CIC member was run on M/16 and M/32. The constraint ratio falls at order 1.5 and 1.07 at t = 0.25 and 0.5, but only at order 0.34 and 0.36 at t = 0.75 and 1. On M/32 the ratio is 0.101 at t = 1. Prediction G is refuted and C3 stays FAILED as written. Under decision 0039 item 2(c) this is a defect still to be explained. Core answered the PCS question: the spikes at refinement boundaries are a property of the deposit rule, and CIC is exact at cell centres.\n- A2. S1L's late crossing is not a coordinate effect:\n  - The shift-invariant sign of det(dx/dq) changes between 6.19 and 7.21 t_H (A-20261126-022438-a08cc5f).\n  - The central particle stays at rest (|u_i| < 9e-13; A-20261126-023551-f800cf5) and is a vertex of the cells that cross first. Its proper time on the last uncrossed slice is at least 5.99 t_H (A-20261126-022545-5af99fb).\n  - The Newtonian control at 128^3 crosses at 3.62 t_H (A-20261126-022631-dafbb4f), so the GR lag is a factor of 1.65-1.9.\n- P0L6 (q0013, chain A-20261125-044641-7d5bd16; analysis A-20261126-022753-f9e9c40). D1 and D5 hold. The only \"found\" row, at t = 118.1, is a false acceptance. From t = 136 the finder stalls on a horizon resolved by 16-21 cells. Request sent to core.\n- Szekeres (q0040, q0041). N64 stops at the guard at tau 30.25 (P17 holds) and N128 at tau 37.47 (P17 refuted). N256 ran only one segment, to tau 21.2. P18 holds for N64 at tau 10 (szekeres entry 11).\n\nFailed predictions and runs:\n- Refuted: G, AZ1's 5 per cent clause, D2, D3, D4, P17 for N128.\n- A2X's dust-clock bound came out empty (three runs kept on record).\n- PC's offset clause failed, so the reading of the probe column (a fixed coordinate point, not a particle) is withdrawn.\n- Two Szekeres readers were stopped by hand because they were too slow.\n\nGate status: G0 and G1 are signed. G2 is NOT ready for its verifier. New failures need rulings (four asked), and the note sections, schematics, rerun list and slice mosaic follow those rulings. stage verify fails only on three unfinished runs. Checksums were not re-checked (--no-checksums).\n\nStill running: three processor runs and q0015 (all in runs_pending).",
 "gates_complete": [],
 "failed": [
  "C3 mesh leg, prediction G (threshold_ball entry 14): the order falls to about 0.35 from t = 0.75 (A-20261126-022624-c663e0f); C3 stays FAILED as written",
  "AZ1 second clause: N-z128 crosses at 3.62 t_H against N-z's 4.55, outside 5 per cent (A-20261126-022631-dafbb4f)",
  "A2X (ii) as written: the dust-clock bound from the snapshots is empty, since the crossing particles carry covariant |u_i| up to 7.3 (A-20261126-022220-99b7be8, -022338-0edc27c, -022438-a08cc5f)",
  "PC offset clause: the probe point is 1.73e-3 from the central particle; the (5.99, 6.80] t_H reading of the probe column is withdrawn (A-20261126-023551-f800cf5)",
  "P0L6 D2, D3, D4 refuted: the line is trapped only from t = 136; the finder makes a false acceptance at t = 118.1 and stalls on a resolved horizon; the inner shells are worse on six levels (A-20261126-022753-f9e9c40)",
  "Szekeres P17 refuted for N128 (non-finite at tau 37.47); batch A-20261125-213939-0ad9f29 closed failed (guard exit 3)",
  "Szekeres N256 A-20261125-231808-0784bc9 stopped at tau 21.2: the queue entry had no segment count (MAX_SEGMENTS = 1)",
  "PCS twin A-20261125-160633-594a474 closed failed (two members stopped by hand in batch 20)",
  "Szekeres readers A-20261126-022804-0bc68c2 and A-20261126-023242-f3f0578 stopped by hand (too slow at N >= 128)"
 ],
 "next": [
  "Read orch's rulings on the four G2 questions. Then write the G2 note sections, the schematics on core-v0.7, the rerun list stage/G2/VERIFY and a slice mosaic from the Szekeres N256 dumps; run stage collect/verify/report and ask for the verifier of the whole gate.",
  "Close and read the detached runs. Szekeres readers A-20261126-024724-425ed7f and A-20261126-023245-1dd80ad give P18-P21 (szekeres entry 12). The C3 particle-number leg A-20261126-024922-97a2f14 judges prediction H (threshold_ball entry 15).",
  "When core answers outbox finder-false-accept-and-stall-p0l6, rerun the finder on P0L6's restart files at t = 136 and 140 on processors."
 ],
 "requests_to_orch": [
  "Rulings asked in outbox g2-state-after-batch-23 (with correction a2x-probe-correction): (1) may G2 be completed with C3 FAILED on record (bound kept), or is the particle-number leg (running) needed first?",
  "(2) Can C1 (ii) be stated as: LTB shells verified to 1-4 per cent outside r0 = 1.5, horizon finder fails on P0L6 (failure on record)? Or wait for core's finder fix?",
  "(3) Continue Szekeres N256 to tau 40 (about 0.8 card-hour, priority 2), or judge the series at tau <= 20?",
  "(4) Is a half-amplitude GR member of S1L (about 2 card-hours; tests the nonlinear zeta-delta candidate) wanted before G2, or is it a G3 item with A2 failed on record?"
 ],
 "runs_pending": [
  "A-20261126-024724-425ed7f (processor, detached, 1 core): Szekeres reader N64/N128, about 1.5 h; output scratch/A-emd-pbh/A-20261126-024724-425ed7f/code_runs_n64n128.json and figures",
  "A-20261126-023245-1dd80ad (processor, detached, 1 core): Szekeres reader N128/N256, about 3-4 h; output scratch/A-emd-pbh/A-20261126-023245-1dd80ad/code_runs_n128n256.json",
  "A-20261126-024922-97a2f14 (processor, detached, 2 threads): C3 particle-number leg S2c-A8 (prediction H), several hours; output scratch/A-emd-pbh/A-20261126-024922-97a2f14/S2c-A80, S2c-A8",
  "q0015 a-s1l-cont (card, shared queue, waiting): S1L continuation 198.7 -> 220, run A-20261123-025907-97bab8d; for SCOPE section 7, not a G2 checklist item"
 ]
}


# Batch 24 of 2026-11-25 (A-emd-pbh, short)

{
 "paused": false,
 "summary": "Batch 24, A-emd-pbh lead (19:17-19:50 PST, short session). It had one aim: put the two card runs of decision 0043 item 1 into the shared queue. Both are queued at priority 2 and both are still waiting. No card time was used. Everything is pushed (track/A-emd-pbh at 2552b8092).\n\nPredictions were written and committed (f1060e7ad) before any run:\n- szekeres/JOURNAL.md entry 12:\n  - P17 for N256: finite fields to tau 40.\n  - New P24: shell rms |K - K_ex|/H in [0.004, 0.04] at tau 30 and above 0.03 at tau 40, so P18's tau-40 clause is expected to fail.\n- periodic_threshold/JOURNAL.md, 2026-11-25 19:25 PST (A2H, first crossing of the half-amplitude member):\n  - Linear relation with Newtonian dynamics: 10.2 t_H.\n  - First-order Zel'dovich: 12.3 t_H.\n  - The candidate (nonlinear zeta-delta relation, lag proportional to zeta): 12.9-14.9 t_H.\n  - A lag that does not depend on amplitude: 16.3-21.2 t_H.\n  - Rule: the candidate holds if the crossing falls in [12.5, 15.2] t_H; it is refuted above 15.6 or below 11.8.\n  - The literal factor e^(-2 zeta) is already contradicted by S1L itself (it predicts 8.8 t_H against S1L's 7.21 or less).\n\nQueued:\n- q0067 a-szk-n256-cont: chain A-20261125-231808-0784bc9 continued in place from rst/szk.00005.rst (tau 21.2) to tau 40, at most two more segments. About 0.8 card-hours expected, 2 at most. New dumps szk.field.00003 and 00004 will appear in scratch/A-emd-pbh/A-20261125-231808-0784bc9/.\n- q0068 a-s1l-half: S1L-h, the triaxial run at half amplitude. Same deck peak_leak.athinput (finder diagnostics already on) with tlim 220, snapshots every 5 and restarts every 30. Release build v0.7, two segments, cap 2.0 card-hours. The run id is assigned at dispatch.\n\nProcessor runs (registered, closed):\n- Data build A-20261126-032537-f1060e7 (mu 0.15): as predicted, except one clause. The change of the solve is c = 0.014, below the predicted 0.03-0.14.\n- Smoke test A-20261126-032800-48a3825: starts, stays finite, writes the finder status file. One clause failed: the first step is 2.83e-3 against the predicted 3.36e-3 within 5 per cent. My reading, not tested: the light speed alpha/psi^2 at the shallower peak is 1.21 times higher.\n\nChanges:\n- threshold_ball/scripts/continue_chain.sh now writes the manifest's `continuations` record that nrpic-run needs to close a continued run (decision 0039 item 5).\n- The ended Szekeres reader A-20261126-024724-425ed7f is closed. Its figures are committed but not yet looked at.\n- Two inbox messages acknowledged (B's note on particle masses, orch's note on finder diagnostics in continued runs).\n- HANDOFF.md, ST",
 "gates_complete": [],
 "failed": [
  "D-h clause: change of the solve c = 0.014, below the predicted [0.03, 0.14] (A-20261126-032537-f1060e7)",
  "SM-h clause: first step 2.83e-3 against the predicted 3.36e-3 within 5 per cent (A-20261126-032800-48a3825)"
 ],
 "next": [
  "When q0067 and q0068 have ended: close each run with nrpic-run finish, read it (analyse_code_runs.py on dumps 3-4; a2_invariant.py, a2_crossing.py and a2_probe_check.py on S1L-h), look at the figures, judge P17/P24 and A2H",
  "Read the Szekeres readers (N64/N128 figures committed, unread; close A-20261126-023245-1dd80ad when it ends): szekeres entry 13 for P18-P21; read the C3 particle-number leg A-20261126-024922-97a2f14 (prediction H)",
  "Assemble the G2 package as decision 0043 says (C1 (ii) as measured, note G2 sections, schematics, VERIFY, slice mosaic), then nrpic-stage collect/verify/report and ask for the verifier"
 ],
 "requests_to_orch": [
  "None new. Keep the dispatcher running overnight so that q0067 and q0068 (priority 2, decision 0043 items 1(c) and 1(d)) reach the cards"
 ],
 "runs_pending": [
  "q0067 a-szk-n256-cont (waiting): run A-20261125-231808-0784bc9 continued in place; output in scratch/A-emd-pbh/A-20261125-231808-0784bc9/ (szk.field.00003.bin, 00004.bin)",
  "q0068 a-s1l-half (waiting): S1L-h chain, run id assigned at dispatch, output in scratch/A-emd-pbh/<run id>/ (peak.part.*.bin every 5, peak.nrpic.hst, peak.horizon_status_0.txt)",
  "q0015 a-s1l-cont (waiting, older): S1L continuation 198.7 -> 220",
  "processor A-20261126-023245-1dd80ad (Szekeres reader N128/N256, 1 core)",
  "processor A-20261126-024922-97a2f14 (C3 particle-number leg, 2 threads)"
 ]
}


# Batch 28 of 2026-11-26 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "Track A, lead of batch 28 (13:19-14:17 PST). All work is committed and pushed to track/A-emd-pbh at a14c2b67c. Pause flag was never set.\n\nResults:\n- A2H holds. S1L-h, the triaxial peak run at half amplitude (A-20261126-125306-0653547, 1.18 card-hours), first crosses along z at the centre in (13.85, 14.36] t_H. The predicted band was [12.5, 15.2]. The central particle's proper time is at least 14.07 t_H, no horizon was found, and alpha_min was 0.92 (A-20261126-213147-f274b2e, -213150-1441107, -213153-563fb0a; periodic_threshold/JOURNAL.md \"Outcome A2H\"). The lag shrinks with amplitude, as an effect first order in the curvature perturbation would. A2 stays FAILED as ruled.\n- C3: H holds for the evolution. With eight particles per cell the line ratio at t = 1, 1.5 and 2 stays within 8, 2 and 4 per cent of the one-particle run (A-20261126-212340-4ea9fb2, threshold_ball entry 15), so particle sampling is excluded as the cause. No run has shown the cause, so the floor is stated as unexplained. stage/G2/OPEN.md records the retest after core fixes its two deposit defects at level faces (source session after 2026-11-27).\n- Szekeres (entries 13, 14): the 256-cell member reaches tau 40 with finite fields (A-20261125-231808-0784bc9). Orders from 128 to 256 are 3.2-5.2 at tau 10-30, and the error stays 79 to 1376 times below the non-spherical signal. P19 and P20 hold to tau 20, and P20 also at tau 30.\n- G2 package:\n  - Note v2 has a new section \"Verification of the code paths\" with a ladder schematic, a convergence figure, a slice mosaic and Table V. The architecture schematic now shows release core-v0.8 (runs A-20261126-213903-08eaf25, A-20261126-214059-b32377a). It compiles with 0 undefined references and 0 overfull boxes, and I read the new pages.\n  - Rerun list stage/G2/RERUN.md and stage/G2/VERIFY written.\n  - Checklist: 17 PASS, 2 FAIL (C1, C3), 1 OPEN (C18).\n  - nrpic-stage verify passes at 8a1c50997 (checksums from the cache; one --full pass is still needed before the gate review). nrpic-stage report gives FAIL, as expected from the failures on record and the missing verifier.\n- Three script defects found and fixed: edge_compare.py left the eight-particle members out of its figure; a2_invariant.py and a2_crossing.py drew S1L's band and labels for S1L-h. The first runs stay on record and the reruns are registered.\n\nFailed predictions (all on record): H's t = 0 clause (ratio rose 9.6-fold); P17's lapse clause on N128 and N256 (rounding drift of 1.4e-15 per cycle); P18 for N256 at tau 10 (better than predicted) and at tau 40; P19's second clause at tau 30; P21 at tau 20; P24 at tau 30 (0.00365, below [0.004, 0.04]). No run failed.\n\nGates: G2 is complete for review except the failures on record with their rulings (C3, A2, horizon part of C1 (ii)) and the fresh verifier (C18). I have not passed the gate myself.\n\nCard-hours: this session submitted nothing. The queue entries that ended used 1.18 (q0068) and 0.76 (q0067, second segment).\n\nRuns still going: none, and nothing of A is in the card queue.\n\nSmall item left: the tau 30/40 Szekeres rows are not yet in the note's Table V; this is listed in HANDOFF.md.\n\nMain files: tracks/A-emd-pbh/stage/G2/{STAGE_REPORT,CHECKLIST,OPEN,RERUN}.md, tracks/A-emd-pbh/stage/REVIEW-wave3.md section 12, tracks/A-emd-pbh/note/main.tex.",
 "gates_complete": [
  "G2"
 ],
 "failed": [
  "H (threshold_ball entry 15): the t = 0 clause was refuted; the ratio rose 9.6-fold from CIC smoothing inside the ball (A-20261126-212340-4ea9fb2); the evolution clause holds",
  "P17 (szekeres): the lapse clause 'alpha = 1 to 1e-12' was refuted on N128 (1.7e-12) and N256 (3.6e-12) by rounding drift; the completion clause holds for N256",
  "P18 (szekeres): refuted for N256 at tau 10 (2.8e-4, better than 1e-3) and at tau 40 (0.041)",
  "P19 (szekeres): second clause refuted at tau 30; the 128->256 order is 0.9 below 64->128, whose value at tau 30 is inflated because N64 was already blowing up",
  "P21 (szekeres): refuted at tau 20; the constraint order is 4.65 against 3.62 for K",
  "P24 (szekeres): refuted at tau 30 (0.00365, below [0.004, 0.04]); holds at tau 40",
  "C3 stays FAILED as written: cause unexplained; particle sampling excluded",
  "A2 stays FAILED as written (A2H itself holds)",
  "C1 (ii) horizon part stays FAILED on record (finder on P0L6)",
  "Script defects that produced misleading figures (runs kept): A-20261126-212216-967f547 (edge_compare figure without S2c-A8); A-20261126-213147-f274b2e and A-20261126-213150-1441107 (S1L's band and labels on S1L-h figures); fixed and rerun"
 ],
 "next": [
  "Fresh-context verifier of the whole G2 gate (C18): recompute the numbers added since VERIFIER-C18 (Szekeres readers, A2/A2H, P0L6, smoothed edge and its particle leg, note Table V) from stage/G2/RERUN.md; run nrpic-stage verify --full once before the gate review",
  "Note pass: add the Szekeres tau 30/40 rows (entry 14) to ledger_g2.py and Table V, then the registered run_all, compile and checker",
  "After core's source session that fixes the two deposit defects at level faces (after 2026-11-27): write the prediction first, then retest C3 with S2c-A (M/16) and S2c-B (M/32) to t = 1 on the fixed processor build; also rerun the P0L6 finder with polishing when core answers the finder request"
 ],
 "requests_to_orch": [
  "Outbox g2-package-batch-28 (tracks/A-emd-pbh/outbox/20261126T215535Z__to-orch__g2-package-batch-28.md): assign a fresh-context verifier for the whole G2 gate (C18), working from stage/G2/RERUN.md",
  "Same outbox: rule that G2 is judged with C3, A2 and the horizon part of C1 (ii) as failures on record (decisions 0039-0043), and that the C3 retest after core's deposit fixes is a G3 precondition rather than a G2 one"
 ],
 "runs_pending": []
}


# Batch 29 of 2026-11-26 (A-emd-pbh)

## A-emd-pbh:stage/G2/verifier
{
 "status": "done",
 "established": [
  "Szekeres series [VERIFIED, runs A-20261126-222856-952faf8 and A-20261126-224402-693c506]. I wrote my own exact reference: a closed form per fluid element for simultaneous-bang Szekeres. It matches the integrated dust equations to 2.1e-12, and it predicts the KL of the initial-data files to 2e-9 H_i in every cell. Table V's shell rms of |K-K_ex|/H is reproduced within 4 per cent: N64 0.0268/0.0599/1.078, N128 0.00442/0.0123/0.0443, N256 0.000281/0.00103 (0.00377 at tau 30, 0.0413 at tau 40). The orders are reproduced within 0.08: 64->128 gives 2.60/2.28/4.61, 128->256 gives 3.98/3.58/3.55. The H orders are 2.96/2.81/3.49 and 4.15/4.73.",
  "Szekeres stops: N64 at tau 30.25 and N128 at tau 37.47 (both guard stops). N256 reaches tau 40 with finite fields, but there its error (max 0.59) equals the non-spherical signal. P17's lapse clause fails (N256 max |alpha-1| 1.8e-12 at tau 20, growing with the step count). P21 fails at tau 20. P18 fails for N256 at tau 40 (0.041). P24 fails at tau 30 (0.00377).",
  "Szekeres non-spherical signal: Table V compares Szekeres and LTB at the same code cell, which includes the displaced shell centres. The invariant same-shell signal is 0.17-0.23 H, 3.5 to 15 times smaller. Against it, P20 fails for N256 at tau 30 (factor 5.1) and for N128 at tau 20 and 30. Against Table V's signal it holds. (verifier/JOURNAL.md entry 4)",
  "Triaxial runs [VERIFIED, run A-20261126-223151-8310871]. Zel'dovich tensor from snapshot 0: lambda = 0.06258/0.03935/0.01613, giving 4.346 t_H. The half-amplitude member S1L-h gives exactly half, 12.29 t_H. Sign of det(dx/dq): S1L crosses in (6.192, 7.213] t_H, S1L-h in (13.847, 14.358]. On the particles' own proper time: (5.99, 6.94] and (13.68, 14.17] t_H. Newtonian controls: N-z (4.52, 4.69], N-z128 (3.588, 3.734]. Test A2 FAILED as written ([3.4, 5.0]); the prediction for the half-amplitude member HELD ([12.5, 15.2]).",
  "New finding: the particle snapshots carry each particle's proper time (nrpic_io.cpp 1115-1117). The lead's statement that the dust-clock bound was 'not decidable' (A2X (ii)) is therefore wrong for these files.",
  "P0L6 [run A-20261126-223655-77df724; LTB crossing check A-20261126-224045-9d8fe53]. Shells with r0 > 1.5 follow LTB within 3.3 per cent up to turnaround. During collapse they depart by 4-42 per cent, so the note's 'through turnaround and collapse' is not reproduced. The exact LTB solution has no shell crossing before tau = 141.",
  "P0L6 finder, horizon part FAILED. The only accepted surface is at t = 118.1 (area mass 562, mean coordinate radius 18.2) and is not trapped: the first tracked shell trapped in the code appears at t = 122.2. Every search from t = 121.4 to t = 140 (172 searches) ends without convergence of the mass (reason 6). 14 tracked shells are trapped in the code from t = 122.2.",
  "Item C3 FAILED [run A-20261126-223246-89959bc]. Line ratio at t = 0: top hat 0.278 (mesh A) and 0.174 (mesh B); smoothed CIC member 0.00636 and 0.000578 (order 3.46). At t = 1: S2c 0.129 and 0.101, top hat 0.93 and 1.50. Orders A->B for S2c at t = 0.75-1: 0.34-0.36. The eight-particles-per-cell member over the one-particle member: 9.6 at t = 0, 1.08 at t = 1, 1.04 at t = 2, but up to 1.25 at t = 0.25-0.75. Table V's S2c rows are reproduced to 3 digits.",
  "Table V [run A-20261126-223909-6859df2]: all 24 rows have a completed manifest, and every printed value occurs in the run's output. The small-integer orders '1.5, 2' are weak matches, but they are consistent with the printed errors. Spot check of the earlier verifier's rows: the raw finder file of conv_ball member C matches the analysis exactly, and Delta t_det(C) recomputes to 0.01659.",
  "Report written: tracks/A-emd-pbh/stage/G2/VERIFIER.md. Sections 0-6 were written before reading the lead's verdicts; section 7 compares with stage/G2/CHECKLIST.md and stage/G2/OPEN.md. I agree with the lead on every failure (C3, A2, the horizon part of C1 (ii)) and on A2H holding."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/szk_verify.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/szk_hcon.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/a2_verify.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/p0l6_verify.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/ltb_crossing.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/c3_verify.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/table5_check.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/verifier/scripts/figstyle.py",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261126-222856-952faf8/fig_szk_verify.png",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261126-223151-8310871/fig_a2_verify.png",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261126-223655-77df724/fig_p0l6_verify.png",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261126-223246-89959bc/fig_c3_verify.png",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/tmp/stage-verify-full-verifier-20261126-141818.log"
 ],
 "commits": [
  "6665ddc7d A(stage G2 verifier): predictions V1-V5 before any recomputation; package skeleton",
  "68ea3ee24 A(stage G2 verifier): outcomes V2-V5",
  "be3d65610 A(stage G2 verifier): Szekeres outcomes",
  "db762aec6 A(stage G2): fresh verifier's report VERIFIER.md (C18)",
  "plus 27 other commits on track/A-emd-pbh since 3fcd428a5: readers, run manifests and finished runs (not pushed, as instructed)"
 ],
 "failed_or_open": [
  "The full stage verify (harness/bin/nrpic-stage verify A-emd-pbh G2 --full, pid 499738, started 14:18 PST) was still running after about 57 minutes, and its log is still empty (it is written at the end): scratch/A-emd-pbh/tmp/stage-verify-full-verifier-20261126-141818.log. It exported the branch tip of 14:18, before my commits.",
  "Independence caveat: while locating the A2 predictions I read the lead's A2/A2X/A2H outcome entries (periodic_threshold/JOURNAL.md lines 924-1207), and decision 0046 quotes the A2H bracket. My item-2 numbers come from my own reader, but my judgement there was not blind. This is disclosed in VERIFIER.md section 0.",
  "Not recomputed: the exact horizon times of the expanding ball (conv_ball; the earlier verifier did them); Delta t_trap(C) = -0.00775 was found in the output but not traced; the particle-number, radius and boundary legs of C1 (i), C2, C7 and C8; the Newtonian member N-f (prediction AZ2).",
  "Defective or failed runs, kept on record: A-20261126-223902-c94b32f (Table V checker stopped on an inf in an output) and A-20261126-223953-c6606f6 (LTB crossing check used one bang time for all shells).",
  "My own predictions that failed: V1.3 (my signal is a different quantity), V1.5 at tau 10 (0.14 against my 0.1 tolerance), V3.1 for the collapse phase, V4.2 (top-hat growth size)."
 ],
 "requests": [
  "To the lead of A-emd-pbh, note: state which non-spherical signal Table V uses (same code cell), add the invariant same-shell signal, or soften 'far below' at tau 30.",
  "To the lead of A-emd-pbh, note: replace 'through turnaround and collapse' for the P0L6 shells with 'within 3 per cent to turnaround', and give the collapse-phase departures (up to 42 per cent at r0 = 1.52).",
  "To the lead of A-emd-pbh: correct A2X (ii). The snapshots carry each particle's proper time, so the dust-clock bound can be read directly.",
  "To the lead of A-emd-pbh, note: Table V's detection-time orders '1.5, 2' should carry the corrected range from CHECKLIST C2 (1.2-1.5 and 1.75-2.1).",
  "To the lead of A-emd-pbh: add P18 for N256 at tau 40 and the first clause of AZ1 to OPEN.md's list of failed predictions. Date the finder's failures from t = 121.4.",
  "To the lead of A-emd-pbh: read the log of the full stage verify when it ends.",
  "To core: nothing new (the finder's false acceptance and stall are already requested by the lead, outbox finder-false-accept-and-stall-p0l6)."
 ]
}


# Batch 30 of 2026-11-26 (gate review of G2)

{
 "gate": "G2 of A-emd-pbh (verified capability). No stage/A-emd-pbh/G2-pass-* tag exists. Review written to /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/GATE_REVIEW.md. It was committed in effd159e7 and pushed on track/A-emd-pbh. The reviewer's run is A-20261126-232456-42c8c8f: processors only, one core, no card time. It had four checks (G1-G4), predictions were written before the run, and I looked at the figure.",
 "recommendation": "FAIL. G2 cannot be passed now, even with the failures stated. Only the spherical capability of the expanding ball is verified. Horizon formation time matches the exact solution and its error falls with the mesh. It does not depend on particle number or the outer boundary. The horizon mass error is of the order of the source paper's test. Two independent verifiers reproduce these numbers. The track's threshold is not verified in either set-up. Passing the gate 'for the ball' would reword it, so I do not recommend it. What would change the answer, each through a run that could have failed: (1) C3: the cause of the constraint floor is shown, and the SCOPE section-3 ratio falls below 0.1 at detection in ball members at the bracket, falling with the mesh at fixed particles per cell. To decision 0046: the retest after core's deposit fixes is a condition of G2, and it must run to the horizon. (2) The periodic finder (core-v0.8 polishing, or core's fix) finds the trapped surface on the existing restart files of P0L6 and S1L without a false acceptance. (3) The cause of the A2 lag is named within the class that A2H narrowed. (4) One triaxial phase-1 run reaches a found horizon with the bound met, as SCOPE section 7 requires. (5) The text and figure corrections listed in section 6 of the review. If the group signs anyway, items 1-4 should be conditions before any G3 production run. No threshold amplitude should be compared with arXiv:2609.14218 before item 3 is closed.",
 "reasons": [
  "C1 FAIL. Ball row (i) passes. LTB row (ii) fails beyond its horizon part: the finder accepts a surface that is not trapped at t = 118.1, then fails every search from t = 121.4 while tracked shells are trapped; the shells follow LTB within 3.3% only up to turnaround and depart by up to 42% during collapse; the inner shells are worse on the finer mesh (D4). Szekeres (iii) passes with a caveat on how its signal is defined. A2 (iv) fails as written: the triaxial first crossing lags Zel'dovich and Newton by a factor 1.65-1.9 and the cause is not named.",
  "C3 FAIL as ruled. My run adds: in all 11 threshold_ball members the line ratio ||H||/||16 pi E|| is above 0.1 at every sample after t = 0. At detection the bracket members B-d0.42 and B-d0.40 are at 1.11 and 1.44. So under the outcome rule of SCOPE section 3 (note section II.B) every ball run is UNDECIDED. The claim that the code's bracket (0.40, 0.42] equals the exact one holds only under the threshold_ball entry-1 rule, which leaves out the constraint clause.",
  "No periodic run has a found horizon. My run counted the finder status files: S1L 0 of 314 searches to t = 220 (22.5 t_H), S1L-h 0 of 288, P0L6 one false acceptance in 308. After trapping, every search ends without converging. Decision 0013 puts the threshold line in this box.",
  "The track's own G2 criteria written at G0 (SCOPE section 7) are not in the checklist and are not met: A3 (LTB) does not pass with three-way convergence, and no triaxial phase-1 run reaches horizon formation with the bound.",
  "Passes with reservations: C2 (time errors converge in mesh, particle number and boundary for the ball only; order 1.2-2.1 depending on interpolation), C7, C8 (source locators main.tex:945 and 1484 checked), C4, C6, C9, C10, C12, C13, C16, C20; C5, C11, C14, C15, C17, C18, C19 pass with reservations. My stage verify with the cache passed at 6d1d18ad9: 327 manifests, 11 of 11 reruns, 21 files compared, 20 figures regenerated."
 ],
 "reservations": [
  "The full checksum pass started at 14:18 PST (pid 499738) was still running at 15:29 PST and its log was empty. The lead reads it, and VERIFY_RESULTS.md, when it ends.",
  "Note Fig. 7(a) has its cell-size tick labels reversed (fig_g2_convergence.py line 41: the tick at h = 1/16 reads 1/64). Correct before any sign-off.",
  "Note text to correct: the bracket claim in section V.A holds only under the entry-1 rule; section V.D says the LTB shells follow through collapse, which holds only to turnaround; section V.B says the finest Szekeres member reaches the end of the test, which holds with finite fields only, and must state which signal is used; Table V orders should be ranges; section V.C should say 'from t = 1 on'; the G1-era text in section VI and the Summary is now stale.",
  "Unjudged predictions: S1-S3 of S1L card job 2. S2 is refuted as written: 0 of 314 searches found a horizon. OPEN.md also omits P18 at tau 40 and AZ1's first clause, though both are on record in the journals.",
  "The detection-time order depends on the ball radius: 0.63-0.69 per halving at 1.25 R0, against 1.51 and 2.02 at R0. T5 failed.",
  "Turnaround errors depend on the estimator at mesh C (-0.0006 to -0.0083 M, as large as the value itself). Neither verifier checked them.",
  "Horizon mass: the quantity compared differs from the source's (newly formed horizon against the exact slice, versus final mass against M_ADM). Mesh C's error is below what the tracked particles can resolve.",
  "The constraint floor does not depend on mesh, particle number, time step, source extrapolation, data or cloud, and it is not at the refinement faces (K3). Core's deposit fixes are one candidate, not a likely sole cause [JUDGEMENT]. Cheap processor tests are listed in the review.",
  "The finder stalls in all three periodic runs. The polishing option of core-v0.8 has not been tried on the existing restart files.",
  "STAGE_REPORT.md and EVIDENCE.md are stale and need regenerating. CHECKLIST C18 is still marked OPEN, and the six findings in VERIFIER.md section 4 are unanswered.",
  "Carried from G1: the Newtonian energy drift at sub-cell crossings has no established cause."
 ]
}


# Batch 31 of 2026-11-26 (A-emd-pbh lead after G2 not passed)

{
 "paused": false,
 "summary": "A-emd-pbh, lead of batch 31 (2026-11-26, 15:30-16:00 PST). Processors only, 0 card-hours. Branch track/A-emd-pbh pushed at 6d6a53994.\nGATE: G2 is NOT PASSED (coord/GATES.md, decision 0047, stage/G2/GATE_REVIEW.md). STATUS and HANDOFF say so plainly. G0 and G1 were signed earlier. The state of the five conditions of 0047 is in tracks/A-emd-pbh/stage/G2/OPEN.md.\nESTABLISHED:\n- Condition (b), the finder, is partly met on processors. The core-v0.8 processor build reads the v0.6 card restart files.\n  - P0L6 at t=140: the horizon is found from the deck's start radius when flow_iterations is 4000 (3444 iterations used). Area mass 6.309 at mean radius 0.104; the line reader gives 6.28 at 0.103.\n  - S1L at t=220: the horizon is found only when the search starts at r=0.16 (10.73 at 0.161). From the decks' start radii it does not converge in 4000 iterations.\n  - No surface was accepted where no round sphere is trapped. First trapped round spheres: P0L6 in t (130,140], S1L in (180,190].\n  - Polishing cannot cure reason 6; the card runs failed on the 400-iteration cap.\n  - Runs: A-20261126-233542-fd9f9f0, A-20261126-234232-84f3e98; figures redrawn in A-20261126-234818-3c83420.\n- Condition (a), the constraint floor:\n  - C3-F (A-20261126-234222-dbf8624, reader -234642-8a4784b): no jump in the first step. The early rise of H is the t=0 momentum residual, and it converges with the mesh.\n  - C3-G (A-20261126-235005-d58354f, readers -235421-58014f6, -235445-452a93a): with the gauge frozen and the particles at rest, the floor stays. Line ratio 0.21 at t=1, against 0.129 with the live gauge. So neither the gauge dynamics nor particle motion across cells causes it; the cause is still not named.\n- Condition (e), corrections: done.\n  - Note: V.A-V.D, VI, Summary, Fig. 7(a) ticks, Table V orders as ranges and the signal used. Run A-20261126-234358-f761d8d, compiled clean.\n  - CHECKLIST: C18 set to PASS; the SCOPE section 7 criteria added as C21-C23, open.\n  - READMEs, EVIDENCE and OPEN updated; S1-S3 of S1L judged (A-20261126-234332-ec02d47); A2X (ii) corrected; RISKS 45-47 added.\n- Stage verify (cached): PASS. The gate reviewer's full checksum pass, which read every byte (3fcd428), also PASS; kept beside it.\nFAILED: FP4 (P0L6 is found once given more iterations), FP6 (S1L traps earlier than predicted), CF1 as written (its normalization was wrong), G1 of C3-G (the floor got worse with the gauge frozen). Run A-20261126-234811-9e42dae failed on a script argument and is kept on record.\nCARD-HOURS: 0. No runs pending; nothing of A is in the queue.\nOUTBOX: to core, finder-slow-conver",
 "gates_complete": [],
 "failed": [
  "FP4 refuted for P0L6: the core-v0.8 finder FINDS the horizon at t=140 with 4000 flow iterations (A-20261126-233542-fd9f9f0)",
  "FP6 refuted: S1L's first trapped round sphere is in t (180,190], not (190,210] (A-20261126-234232-84f3e98)",
  "CF1 refuted as written: S_x = 0 on the x line at t=0, so the momentum-constraint ratio is undefined; normalization of the prediction wrong (A-20261126-234642-8a4784b)",
  "C3-G prediction G1 refuted: with the gauge frozen the line ratio at t=1 is 0.210, higher than 0.129 (A-20261126-235005-d58354f)",
  "Run A-20261126-234811-9e42dae failed (replot required --exe); fixed and rerun as A-20261126-234818-3c83420",
  "C3 (constraint floor) still FAILED, cause unnamed; S1L's horizon not found from the decks' start radii; the card run's false acceptance at t=118.1 untested (no restart file)"
 ],
 "next": [
  "C3, condition (a): on processors, run a smooth ball member with no refinement-level faces inside the matter and the gauge frozen (prediction first). After core's deposit fixes, rerun B-d0.42/B-d0.40 on two meshes to the horizon on cards at priority 2",
  "Finder, condition (b): when core answers finder-slow-convergence-box, rerun the S1L restart-file probe with core's setting. Change the G3 box decks to flow_iterations_0=4000 with polishing, and set the start radius from a round-sphere scan.",
  "Condition (c), A2: a run that could refute a named first-order cause of the triaxial lag (gate review section 5 item 3). No threshold amplitude is compared with arXiv:2609.14218 before this closes."
 ],
 "requests_to_orch": [
  "A processor session for the next C3 tests: a ball member with no level faces inside the matter (frozen gauge), then the review's offline-H check from a 3D dump on two meshes.",
  "After core's two deposit fixes at level faces: cards for the condition (a) retest at priority 2, about 2-3 card-hours, two meshes run to the horizon.",
  "Make sure core's first source session after the weekly reset takes finder-slow-convergence-box (S1L restart-file reproducer; the open false-acceptance question) alongside the deposit fixes (decision 0047 item 4).",
  "Limit the second G2 review to conditions (a)-(d); (e) is done in batch 31."
 ],
 "runs_pending": []
}


# Batch 34 of 2026-11-27 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "Track A, batch 34 lead (16:32-17:35 PST). Everything is committed and pushed to track/A-emd-pbh (last commit 5dc1163e0). I used no card-hours myself and have 4.2 capped in the queue. G2 is still NOT passed. G0 and G1 were already signed, and I assembled no stage package this session.\n\nWhat is established (runs are registered; figures looked at):\n- (b) The finder is met on the existing restart files (A-20261128-004123-bc1fcf8). With core's `flow = shear` and the new deck lines (periodic_threshold/inputs/peak_leak_f.athinput), it finds S1L at t=190.0 (m 7.6056), 198.7 (8.3362) and 220.0 (10.73958). It finds P0L6 at t=140 (6.303242). Every start radius gives the same mass to 1e-14 in fewer than 150 iterations, and nothing is found at P0L6 t=130. The false acceptance at t=118.1 cannot be retested because there is no restart file there.\n- (a) The cause is narrowed, and partly named (threshold_ball JOURNAL entry 18):\n  - The failing line ratio is dominated by the outermost cells next to the outflow faces (R-split, A-20261128-004947-8fc6ba9). Inside the matter it converges (0.059 to 0.016 at t=1).\n  - OB (A-20261128-004659-f512816): moving the faces from 16 to 32 cuts that part 300-fold.\n  - FR (A-20261128-011908-0e41713): core-v0.6's outer-face set cuts it 70-100-fold up to t=2.\n  - LF (A-20261128-005331-874ec88): a level face inside the matter keeps the interior residual 2.4 times higher at t=2.\n  - I withdrew batch 31's C3-G reading. With the particles held at rest the matter cannot follow the evolving geometry, so that test makes a violation whatever the cause. Decision 0047 item 6 quotes that reading.\n- (c) and (d) are designed, with predictions committed before any run. Both are on cards: q0089 (S1L at quarter amplitude, prediction A2Q) and q0090 (S1L on the new deck, predictions F1-F3).\n\nFailed predictions and runs:\n- Refuted: SM-q's start-up step clause (queued anyway, reason on record), OB's total clause at t=1, LF's null hypothesis, FR's second clause (on the good side).\n- OH (offline H from the line) is undecided: the reader is not accurate enough.\n- FD's t=180 clause was not tested because I mapped the restart files to the wrong times.\n- Failed runs: A-20261128-011804-365c88b (command-line overrides cannot create parameters) and A-20261128-011658-019b3f8 (a figure colour bug in my reader).\n\nGate status: none complete.\n\nCard runs still going (shared queue, priority 2, release card build v0.8):\n- q0089, run A-20261128-011607-3e2d530, job 5545, cap 2.6 card-hours.\n- q0090, run A-20261128-012211-c9cedc1, job 5549, cap 1.6 card-hours.\n- Output appears under scratch/A-emd-pbh/<run>/; how to read each is in HANDOFF.md.",
 "gates_complete": [],
 "failed": [
  "SM-q start-up step clause refuted: the first step falls with the amplitude (A-20261128-004246-89d4d0b); queued anyway, reason on record",
  "OB total clause refuted at t=1: 0.71x, not below 0.5x (A-20261128-004659-f512816)",
  "LF null refuted: a level face in the matter keeps the interior residual 2.4x higher at t=2 (A-20261128-005331-874ec88)",
  "FR second clause refuted on the good side: the face set comes within 3-6x of faces at 32 (A-20261128-011908-0e41713)",
  "OH agreement clause refuted and OH as a whole undecided: reader error too large (A-20261128-005454-eb7b26b)",
  "FD1 t=180 clause untested: restart-file mapping in the prediction was wrong",
  "Run failed: A-20261128-011804-365c88b (FR first start; command-line overrides cannot create z4c face parameters)",
  "Run failed: A-20261128-011658-019b3f8 (LF reader; fifth band colour), rerun as A-20261128-011717-7db1434",
  "Batch-31 C3-G reading withdrawn: frozen-matter test cannot separate causes"
 ],
 "next": [
  "Read q0090 (F1-F3: horizon first found in (178,195], bound at detection) and q0089 (A2Q: crossing in [32.0,35.5] t_H) when they end; scripts named in HANDOFF.md",
  "Condition (a): processor retest of S2c-A/B and LF with core's deposit-fix build plus the v0.6 face set and faces at 32, prediction first; then smooth CIC bracket members on two meshes to the horizon on cards",
  "Condition (d): a resolution pair of box region ratios (P0L four vs six levels): S1L's ratio outside r=0.6 is 0.43 at t=190, so the bound will fail in the box unless that violation falls with the mesh"
 ],
 "requests_to_orch": [
  "Hold the second review of condition (b) on the existing restart files (FD, A-20261128-004123-bc1fcf8). The t=118.1 event cannot be retested without a restart file.",
  "Record that the C3-G sentence of decision 0047 item 6 is withdrawn (threshold_ball entry 18); the test could not separate causes.",
  "Note that the non-converging part of the ball's constraint ratio is now named: it enters at the outer outflow faces (OB, FR). The SCOPE section-3 bound stays as written; the remedy is outer faces plus core's deposit fixes, not a narrower region."
 ],
 "runs_pending": [
  "q0089 a-s1l-quarter: run A-20261128-011607-3e2d530, Slurm job 5545, chain cap 2.6 card-hours; output in scratch/A-emd-pbh/A-20261128-011607-3e2d530/",
  "q0090 a-s1l-finder: run A-20261128-012211-c9cedc1, Slurm job 5549, chain cap 1.6 card-hours; output in scratch/A-emd-pbh/A-20261128-012211-c9cedc1/"
 ]
}


# Batch 40 of 2026-11-27 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh, lead of batch 40 (23:26-00:30 PST). Everything is committed and pushed (track/A-emd-pbh at 89549ee9a). G2 is still NOT PASSED (decision 0047). Not a gate review.\n\n(1) q0090 (S1L-F, condition (d)): its jobs completed (chain DONE, 9 segments). I closed it with nrpic-run finish (1.063 card-hours) and read it with a new registered reader, f_read.py (run A-20261128-073831-fce5805). I looked at fig_s1l_finder.png.\n- The finder finds S1L's horizon from t = 169.28, with mass rising 5.83 -> 9.12 by t = 205. 51 of the 57 later searches found it; 6 stopped at the iteration cap.\n- At detection the section-3 ratio outside the horizon is 0.514, against a bound of 0.1, so (d) is NOT met.\n- F1 failed: the horizon came before the predicted window of 178-195, and there were stalls. F2 held: the bound fails, as predicted. F3 failed: the history departs from S1L's by about 1e-3 at t = 50, which is S1L's restart point.\n\n(2) Condition (a), on processors, predictions written first (threshold_ball entry 19):\n- FC (run A-20261128-073120-9feebf2, reader A-20261128-080645-b3c9c7c, figure looked at): the part of the ratio that enters at the outer outflow faces does not shrink when every cell is halved. Coarse/fine ratios: 0.70-0.92 stock, 0.64-0.87 with core-v0.6's face set. The set lowers this part about 100-fold. FC0 and FC1 held; FC2 failed, toward no gain from refinement.\n- Consequence: a ratio taken over the whole line up to an outflow face can never \"fall with the mesh\". I asked orch to rule what the bound covers.\n- core-v0.9 is released. Retest RT2a (bracket member d0.42 on meshes A and B, faces at 32 plus the face set, region norms) passed a processor smoke test (A-20261128-075804-b2908e4) and is queued at priority 2 with predictions R1-R3 (threshold_ball entry 20). I predict it still misses the bound: ratio between 0.1 and 0.5 at detection.\n- RX (run A-20261128-074500-daf8285, reader A-20261128-082812-53d2583): a restarted run of the box deck matches the uninterrupted one to within 2.5e-15 on both processor builds (v0.6, v0.8). The 1e-3 jump in S1L's history at its card restart remains unexplained. A first RX attempt failed; I stopped it on cost.\n\n(3) stage/G2/OPEN.md is updated for (a)-(d): (b) met; (c) pending; (d) not met; (a) needs the ruling and RT2a. The second review should not be asked for yet: first RT2a and the ruling on (a), a run for (d) that meets the bound (or a ruling), and the q0089 reading for (c).\n\nOther records: REVIEW-wave3 section 15, CHECKLIST C23, STATUS, HANDOFF, JOURNAL, RISKS 52-54. Four inbox messages acknowledged; outbox messages sent to orch and core.\n\nCard-hours: none ran in this session; 1.063 closed (q0090); 1.7 newly capped in the queue.\n\nFailed predictions: F1, F3, FC2, the RX first attempt (failed run). RT2a smoke and the other new runs completed.\n\nNot done: the batch text also named Track B's second G2 review (decision 0050). That is not this owner's work and was not touched.",
 "gates_complete": [],
 "failed": [
  "F1 (periodic_threshold, q0090): first found horizon at t = 169.28, before the predicted window (178, 195]; 6 of 57 later searches stopped at the 4000-iteration cap (stall clause)",
  "F3 (q0090): alpha_min at t = 100 differs from S1L's by 2.3e-3, not within 1e-6; the departure is a step at t = 50, S1L's restart point",
  "Condition (d) of decision 0047 not met: S1L-F's section-3 ratio outside the found horizon is 0.514 at detection, against a bound of 0.1 (F2 had predicted this failure)",
  "FC2 (threshold_ball entry 19): with core-v0.6's face set the outer-face part still does not converge (coarse/fine 0.64-0.87)",
  "RX first attempt A-20261128-074045-15a6f1e: stopped by me on cost (exit -15), kept as failed",
  "RX: not bit-identical (the 'last digit' wording failed); held only as the 1e-14 bound (2.5e-15)"
 ],
 "next": [
  "Read q0108/q0109 (RT2a on core-v0.9, predictions R1-R3 in threshold_ball entry 20) and q0089 (A2Q) when they end; close each with nrpic-run finish; update OPEN.md (a) and (c)",
  "Condition (d): find the cause of the box violation with a resolution pair of region ratios on processors (P0L at four levels vs P0L6 at six, same times), prediction first, before any new card member for (d)",
  "Condition (a): after orch rules what the bound covers, either move the faces farther out or add a coarser outer level for the face part; read the top-hat matter part separately. Also run RX from S1L's own restart file at t = 50 on processors"
 ],
 "requests_to_orch": [
  "Rule on decision 0047 item 2(a): FC shows that the part of the ratio entering at an outflow face cannot converge with the mesh, with or without the face set. Should the 0.1 bound be read over the whole line to the outer face, over the matter and a shell inside the outer cells (e.g. r < 13), or outside the found horizon within a stated radius? (outbox 20261128T082906Z__to-orch__g2-after-batch-40-d-not-met-ruling-on-a)",
  "Note that condition (d) was measured and not met (0.514 at detection in S1L-F). The second review of A's G2 should not be scheduled until RT2a, the (a) ruling and a run for (d) are in",
  "This session did not do the batch's Track B second G2 review; it lies outside A-emd-pbh's ownership"
 ],
 "runs_pending": [
  "q0089 a-s1l-quarter: run A-20261128-011607-3e2d530 (chain at t = 133 of 410; Slurm job 5633 pending); output in /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-011607-3e2d530/; read with a2_invariant.py, a2_crossing.py, a2_probe_check.py",
  "q0108 a-rt2a-A: run A-20261128-081045-1e001cd (job 5648, submitted 00:10); output in /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-081045-1e001cd/; read with threshold_ball analyse.py, ratio_split.py and ball.region.hst",
  "q0109 a-rt2a-B: waiting in the shared queue (core-v0.9 card build, cap 1.2 card-hours); its run id is assigned at dispatch"
 ]
}


# Batch 41 of 2026-11-28 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 41 (07:58 to 08:20 PST). The pause flag was never set. Branch track/A-emd-pbh is pushed (9ce7b8aa7) and the worktree is clean.\n\nWhat is established:\n- Condition (c), run A2Q: the prediction held. The quarter-amplitude triaxial run (q0089, run A-20261128-011607-3e2d530) first crosses along z at the centre, between 34.77 and 35.28 t_H. That lies inside the band of 32.0 to 35.5 t_H written before the run. No horizon was found in 592 searches, and the central lapse stays at 0.964. Readers: A-20261128-160444-e6c646e, A-20261128-160447-c41d66a, A-20261128-160446-6c171f3.\n  - The lag grows linearly with the curvature amplitude over a factor 4, with c = ln(lag_a)/zeta of about 1.5 at all three amplitudes. The gradient-expansion version (c = 2) is refuted.\n  - Which first-order effect causes the lag is still not separated.\n- q0108 (run A-20261128-081045-1e001cd, coarse mesh A) was not a set-up error. The release-v0.9 run stopped at the non-finite-field guard at t = 48.140625, in MeshBlock 31 (level 4) at (-0.4375, -0.4375, -1.4375). That is inside the collapsing matter, not at the outer faces.\n  - It is the same cell where the v0.6 run stopped at t = 47.92, so this is the known coarse-mesh blow-up after collapse.\n  - It reproduces exactly on processors from the t = 48.0 restart file in 9 cycles, about 48 s (run A-20261128-160727-0d75d4e; script threshold_ball/scripts/ga_repro.sh). Sent to core as information.\n  - The stop comes after the reading time of 45.875, so the run's data are usable; the queue entry is marked done.\n- Constraint ratio of mesh A under decision 0051 item 4 (reader A-20261128-160831-6fd1da1): 0.907 over the exterior at the first record that holds the found horizon (t = 46.0).\n  - Parts: inside r = 4.25 0.890, 4.25 to 13 0.085, beyond 13 (outer faces) 0.150.\n  - 95 per cent of the matter term lies inside the horizon at that time, so the exterior ratio divides by a small number.\n  - The outer-face options cut the outer-face part 6 to 7 times over 45 M.\n- Condition (d), test DR (reader A-20261128-161728-cabd2c5): in the box, two more refinement levels with the same particles do not remove the violation. The four-level to six-level ratio is 0.94 at t = 100 and 1.75 at t = 130, so the cause is not mainly mesh resolution at the peak.\n\nFailed: run q0108 (guard stop). RA2 was refuted at t = 45.75 (factor 1.59 against the bound of 1.5). DR's 1.5 clause failed at t = 130. Both refutations are on record in the package journals.\n\nGates (G2 not passed): (a) not met; (b) met; (c) partly met, ruling asked; (d) not met. No gate package i",
 "gates_complete": [],
 "failed": [
  "Run q0108 a-rt2a-A (A-20261128-081045-1e001cd): chain FAILED at the NRPIC guard, t = 48.140625, MeshBlock 31 (level 4) at (-0.4375,-0.4375,-1.4375), inside the matter; reproduced on processors (A-2026",
  "RA2 (threshold_ball entry 21) refuted at t = 45.75: matter part of the v0.6 member is 1.59 times the v0.9 member's (bound 1.5); holds at t = 46.0",
  "DR (periodic_threshold, 08:22 PST) fails its within-1.5 clause at t = 130: P0L/P0L6 = 1.75; holds at t = 50 and 100; neither written refutation reached",
  "Condition (a) bound missed on mesh A: exterior ratio 0.907 at the first held horizon (bound 0.1)",
  "Condition (d) still not met: two more mesh levels do not lower the box violation"
 ],
 "next": [
  "Read q0109 (RT2a-B, mesh B) when it ends: rt2a_read.py with A-F and B-F plus analyse.py; judge R1-R3 of threshold_ball entry 20 and condition (a) under 0051 item 4 (inner part against the mesh, outer part against the face distance); then a domain-leg",
  "Condition (d): sampling leg at fixed mesh (P0L deck with 8x the particles, processors to t ~ 50 or one card member), prediction first, since DR showed two more levels at the same particles do not remove the box violation",
  "Condition (c): after orch's ruling, either nothing more or a run separating the data's zeta-delta relation from the dynamics; in either case the Newtonian quarter control N-z128 at mu = 0.075 on processors (~2 h) to replace the scaled premise of 28.7"
 ],
 "requests_to_orch": [
  "Ruling on condition (c) of decision 0047: does 'cause named within the class the half-amplitude run narrowed' mean (i) the first-order class confirmed with its coefficient measured (c ~ 1.5 at three amplitudes; c = 2 refuted, psi^4 factor disfavoured; A-20261128-011607-3e2d530), or (ii) a run separa",
  "For the record on (a) under 0051 item 4: at detection 95 per cent of the matter term (||16 pi E||) is inside the found horizon on mesh A, so the exterior ratio (0.907) divides by the matter still outside; the outer-face part is 0.0071 of the whole-box matter term, the same as before detection, but 0"
 ],
 "runs_pending": [
  "q0109 a-rt2a-B: waiting in the shared queue (priority 2; five jobs of other owners in Slurm at 08:20 PST); bracket member d0.42 on mesh B, deck threshold_ball/decks/nest32_L32_fr, release core-v0.9 card build, to t = 51, cap 1.2 card-hours; run id assigned at dispatch, output under /data/haiyangw/nrpic/scratch/A-emd-pbh/<run_id>/; read with threshold_ball/scripts/rt2a_read.py and analyse.py"
 ]
}


# Batch 44 of 2026-11-28 (A-emd-pbh)

## A-emd-pbh:lead
{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 44 (21:51-22:10 PST). Branch track/A-emd-pbh was pushed at bf98b8eca and the worktree is clean.\n\nWhat is established:\n- q0109 (RT2a-B, mesh B, release core-v0.9) completed. Its jobs were checked and the run was closed as A-20261128-164121-9ce7b8a (0.6172 card-hours).\n- The new reader rt2a_judge.py (A-20261129-055646-5ed9a78) produced fig_rt2a_judge.png, which I looked at. The predictions were committed before it ran (threshold_ball/JOURNAL.md entry 22).\n- Condition (a), judged as decision 0051 item 4 is written, is NOT MET:\n  - The ratio over the exterior at the persistent detection (t = 46.0) is 0.977.\n  - It stays 0.43-0.58 from t = 46.25 to 51, after the horizon has removed the matter. By then the exterior holds 50-97 per cent of the box E, so the small denominator no longer explains the value.\n  - Against the box E at the same time the ratio is 0.068 on mesh B and 0.043 on mesh A. Against the box E at t = 0 it is 0.373 at detection and 0.075-0.102 from t = 46.75 on.\n  - The inside part does not fall with the mesh at fixed sampling (B/A 0.66-1.14).\n  - The outer-face part does not fall with the mesh either (B/A 0.88).\n- Correction to a premise of 0051 item 4: the older bracket members also had their outer faces at 32. RT2a added the face options, not distance, so no run with faces at twice the distance exists yet.\n- Restart defect: the audit (restart_audit.py, A-20261129-060054-fa94406, figure looked at) shows these results rest on chains continued with deposit_adaptive on old builds:\n  - (b) and (d): S1L-F, and S1L's restart files;\n  - A2 (S1L from t = 50) and A2Q (S1L-q) of condition (c);\n  - the P0L6 half of the DR comparison.\n- Not touched by the defect: condition (a) (the ball decks do not use deposit_adaptive), A2H (it crossed before its only continuation at t = 160.3), P0L and Szekeres.\n- Three reruns are planned with predictions, about 3.8 card-hours in total: RR1 S1L-F to t = 205, RR2 S1L-q to t = 350, RR3 S1L to t = 75. None is queued; they wait for release core-v0.10.\n- Condition (c), on paper (periodic_threshold JOURNAL 22:05):\n  - The orchestrator's candidate, as derived, predicts exp(3 zeta/2) in time, which is c = 1 in the track's c. A2H refutes it: measured time lag (1.358, 1.408] against a predicted 1.248.\n  - Read instead as an exponent of a (c = 3/2) it fits all three amplitudes, but then it is not derived.\n  - The proposed constant-shift run would change nothing in this pipeline (make_peak_ic.py uses zeta only through its gradient and Laplacian), and in GR it is just a rescaling of coordinates.\n  - In its plac",
 "gates_complete": [],
 "failed": [
  "Condition (a) not met as written on mesh B (q0109, A-20261128-164121-9ce7b8a): 0.977 at detection, 0.43-0.58 after the matter was removed; the inside part does not fall with the mesh (RB6 refuted)",
  "R1 first-find clause refuted (first find 45.94, not near 43.69)",
  "R2 refuted: x-line ratio outside the finder radius 0.688, above the band (0.1, 0.5)",
  "R3 refuted on the x line, both clauses (matter part A/B 0.78-1.00; part 13-32 A/B 2.0-2.1)",
  "RB5 first clause refuted (the exterior norm in box-E units is higher on the finer mesh: 0.068 against 0.043)",
  "RB7 second clause refuted at the detection row (outer part 0.085 < 0.1 on mesh B)"
 ],
 "next": [
  "(c): write a2_newton_q.sh and run the Newtonian quarter pair N-q / N-q-psi from S1L-q's particle state on processors (predictions in periodic_threshold JOURNAL 2026-11-28 22:05)",
  "When core-v0.10 is on main: queue RR1 (S1L-F to 205), RR2 (S1L-q to 350), RR3 (S1L to 75) at priority 2; predictions already written",
  "(a): after orch's answer to R3, run the domain leg (faces at 64 + face options, mesh B) and/or a smooth-profile bracket pair on core-v0.10, prediction first"
 ],
 "requests_to_orch": [
  "R1: say whether c = 3/2 in decision 0052 item 2 is meant for the lag in a (the track's c) or in time; as derived it gives c = 1 in a, which A2H refutes",
  "R2: confirm that A2H counts as a gate result under 0055 item 3: its crossing data were written before its only continuation, at t = 160.3",
  "R3: for condition (a), approve the domain leg with faces at 64 (~0.8 card-hours) and/or a smooth-profile bracket pair (~0.9) on core-v0.10, or rule whether the ratio after the matter is removed (0.43-0.58) or the norm against the box E of t = 0 (0.075-0.102) is what the reviewer weighs",
  "R4: a fresh-context check of the condition (c) derivation (periodic_threshold JOURNAL 2026-11-28 22:05) before it enters the package",
  "Note: the premise in 0051 item 4 that the older bracket members had their faces at 16 is not right; they had them at 32 (decks nest16_L32, nest32_L32). Outbox: tracks/A-emd-pbh/outbox/20261129T060849Z__to-orch__b44-a-not-met-on-mesh-b-restart-list-c-candidate.md"
 ],
 "runs_pending": []
}


## batch 46 (2026-12-01), A-emd-pbh:lead

{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 46 (2026-12-01, 04:33 to 05:20 PST). Branch track/A-emd-pbh pushed (8b1bd90fb). G2 is still NOT PASSED: (a) not met, (b) waits on its rerun, (c) is half explained, (d) not met.\n\nEstablished:\n- Queued first, on the core-v0.10 card build at priority 2, each with its prediction written before it was queued. The finder in all four decks uses flow = shear, polishing and diagnostics, on the angular grid ntheta 16, lmax 8:\n  - RR1 = q0124 (run A-20261201-123639-06316f0, job 5995, pending)\n  - RR3 = q0125, RR2 = q0126 (waiting)\n  - DL, the ball on mesh B with the outer faces at 64, = q0130 (waiting)\n  None started: both cards were running another user's jobs. Card-hours used: 0. About 4.3 card-hours are queued.\n- DL smoke test DL0 held (A-20261201-123921-551e8f4). The new deck tracks/A-emd-pbh/threshold_ball/decks/nest64f_L32_fr.athinput matches mesh B inside |x| < 29 at t = 0.\n- tracks/A-emd-pbh/stage/G2/DERIVATION_C.md:\n  - The lag is first order in zeta, because GR and Newton agree at linear order for dust in an EdS background.\n  - In spherical symmetry the lag is set by the initial data alone: c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 = 1.02.\n  - At the members' amplitudes this gives c = 0.67-0.93 (c_sph.py, A-20261201-124915-6a23d9b; analytic and finite-difference values agree to 1e-4; figure looked at).\n  - The measured c is 1.06-1.78, so about half of the lag is explained.\n- FG held (A-20261201-125919-3034cec, reader A-20261201-131253-0e37274, figure looked at). From RT2a-B's restart file at t = 48, the ball's horizon mass on ntheta 32, lmax 16 is 2.3e-4 higher than on 16/8 (decision 0057 item 3, ball part).\n- Condition (a) is now reported in every normalisation on both meshes in stage/G2/OPEN.md.\n\nFailed:\n- P0X: predicted (50, 60], measured (80, 90] (A-20261201-125233-f505653, part 1). The spherical member P0L crosses at proper time 72-76. The exact evolution of its own spectral initial slice crunches at 56.8-61.5, so the code is 27-34 per cent late. In c-units that delay is 0.53-0.65, which together with the data map gives 1.2-1.3, inside S1L's measured range. The remainder of (c) may therefore be the code's own late collapse; the first suspect is the re-deposit of the particles on the mesh. This is a judgement, not a named cause.\n- FG first attempt failed (A-20261201-125540-b9fe3fd). I took the restart file at t = 40 instead of t = 48, stopped it by process id and reran from the right file.\n\nGate status: G0 and G1 signed. G2 not passed; the second review should not be asked for yet.\n\nStill running on processors (outputs under scratch/A-emd-pbh/<id>/):\n- N-q128, A-20261201-124942-504bda2, about 3-4 h\n- N-P0, part 2 of A-20261201-125233-f505653, about 80 min more\n\nNext three actions:\n1. Judge N-P0, N-q128, then RR3, RR1, DL and RR2 against their written predictions, including RR1's offline 32/16 finder repeat.\n2. For (c), compare the code's deposited central density at t = 0 with the spectral one, then run P0L's centre finer; predictions first.\n3. For (a), build the smooth-profile bracket pair on meshes A and B with a smoke test, and queue it once a slot in the four frees.\n\nRequest to orch: a fresh-context check of DERIVATION_C.md (outbox b46-derivation-c-fresh-check).",
 "gates_complete": [],
 "failed": [
  "P0X: P0L's spherical first crossing was predicted in (50, 60] and measured in (80, 90] coordinate time. On the dust clock that is 72-76 against the exact LTB crunch at 56.8-61.5 (A-20261201-125233-f505653).",
  "FG first attempt A-20261201-125540-b9fe3fd: wrong restart file (index 00012 is t = 40, not 48). Stopped by process id; rerun A-20261201-125919-3034cec held.",
  "c_sph.py was dry-run once before its prediction entry; recorded as such in the journal.",
  "Journal entry times were mistyped three times and corrected in separate commits."
 ],
 "next": [
  "Judge N-P0 and N-q128 (processors), then RR3, RR1, DL and RR2 (cards), against their written predictions, including RR1's offline finder repeat on ntheta 32, lmax 16",
  "Condition (c): compare the code's deposited central E at t = 0 with the spectral E of P0's data, then run P0L's centre on a finer mesh or with more particles (predictions first)",
  "Condition (a): build the smooth-profile bracket pair on meshes A and B (prep_bh smooth_tophat, smoke test, predictions) and queue it once one of the four entries ends"
 ],
 "requests_to_orch": [
  "Fresh-context check of tracks/A-emd-pbh/stage/G2/DERIVATION_C.md (decision 0056 item 1); section 8 lists what to redo (outbox 20261201T125938Z__to-orch__b46-derivation-c-fresh-check.md)"
 ],
 "runs_pending": [
  "q0124 a-rr1-s1lf: A-20261201-123639-06316f0, Slurm job 5995 pending, output scratch/A-emd-pbh/A-20261201-123639-06316f0/",
  "q0125 a-rr3-s1l: waiting in the shared queue (registered at dispatch)",
  "q0126 a-rr2-s1lq: waiting in the shared queue",
  "q0130 a-dl-faces64: waiting in the shared queue",
  "N-q128 A-20261201-124942-504bda2: processors, background, about 3-4 h, output scratch/A-emd-pbh/A-20261201-124942-504bda2/N-q128/",
  "N-P0, part 2 of A-20261201-125233-f505653: processors, background, about 80 min, output scratch/A-emd-pbh/A-20261201-125233-f505653/N-P0/"
 ]
}

## batch 48b (2026-12-01), A-emd-pbh:stage/G2/derivation_check

{
 "status": "done",
 "established": [
  "Part 1, DERIVATION_C.md sections 2-5: every step agrees. sympy gives c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 exactly (difference 0); finite differences give 1.01988; the cycloid crunch time matches a direct Raychaudhuri + continuity integration to 1.7e-12. Finite-amplitude c is 0.931/0.846/0.673 (same-amplitude Newton) and 0.692/0.766/0.673 (scaled Newton), against the document's 0.93/0.85/0.67 and 0.69/0.77/0.67 (run A-20261201-142451-ca57a5d; CHECK.md section 1).",
  "The central-shell closure of section 3 holds more generally than stated: cubic symmetry alone kills the shear on the central worldline, so the periodic box's image masses and lapse cannot change the central element's proper time to crunch [derivation].",
  "Two table entries of DERIVATION_C section 1/6 differ. From the printed numbers S1L gives c = 1.14-1.57; the document's lower end 1.06 cannot be reproduced. S1L-q's 1.45-1.78 uses the interpolated crossing 34.99; the printed bracket gives 1.39-1.86 (A-20261201-142451-ca57a5d).",
  "Clock: P0L's probe proper time equals the integral of alpha_probe dt to 4e-8 (71.949 at t = 80). Each tracked shell is compared on its own proper time (trajmet column 13) with the LTB proper time of the same shell (A-20261201-142506-b190f2d).",
  "Map to the exact solution: my own Misner-Sharp mass, LTB energy and crunch time, computed from fields.bin and the particle momenta, reproduce the lead's reference B. The r0 = 0.30 shell crunches at 56.83 and the r0 = 0.60 shell at 61.45. Bang times are -0.58 to -0.61 against the background's -2/3 (A-20261201-142506-b190f2d).",
  "Closed-Friedmann central crunch for three densities (A-20261201-142506-b190f2d): 49.05 for the continuum target 1.4763 rho_m (48.42 with the analytic velocity divergence); 58.70 for my re-deposit as the initial-data solve forms it, 1.4512 rho_m, which reproduces id.json to 1e-12; 62.01 for the code's own E at t = 0, 1.4442 rho_m. B is therefore already 16-17 per cent later than the continuum data, because psi was solved with the smoothed deposit.",
  "P0X lateness holds, with another number: 33.5 per cent. The first-crossing shell (r0 = 0.30) passes the centre at its own proper time 75.87 against its LTB crunch at 56.83. The central cell's Jacobian becomes non-positive between t = 90.125 and t = 90.281 (tau 75.870-75.915). The lower end of 27 per cent is an artefact of the 10-unit snapshot spacing (A-20261201-142506-b190f2d, A-20261201-142716-8307a10).",
  "The coordinate Jacobian's magnitude does not measure compression. At t = 80 the offset-1 shell had gamma_yy = 4286 and areal radius R = 2.50 R0 while its coordinate distance was 0.045 r0; at t = 60, R = 6.87 R0. The lead's 'compressed 1e4-fold' reading is wrong (A-20261201-142716-8307a10).",
  "The lateness is confined to the inner lattice spacings: 33.5 / 23.5 / 12.4 / 4.6 per cent for r0 = 0.30 / 0.60 / 0.91 / 1.21, and 0.2 per cent for r0 = 1.52 (time at which R = R0 on the way in). The inner shells feel 5-11 per cent less mass from tau ~ 5 on (felt mass -R^2 R'' / M: 0.89 for r0 = 0.30), and turn around later and larger (35.6 against 28.1; 9.04 R0 against 7.85 R0). Outer shells (r0 >= 2.1) turn around 1.7 per cent earlier than LTB (A-20261201-142506-b190f2d).",
  "Newtonian control N-P0 (the lead's run, read with my own snapshot reader): the central cell first crosses at eta in (6.3, 6.4], i.e. (4.863, 5.041] t_H. Against the continuum central collapse of its own data (3.716 t_H) that is 31-36 per cent late. This refutes the lead's N-P0 prediction [3.4, 4.2] t_H (A-20261201-142506-b190f2d).",
  "The code's spherical GR/Newton pair gives c_sph = 0.985-1.067, not the 1.2-1.3 the P0X addendum adds up. Decomposition: 0.672 continuum data map, plus 0.356 for B against the continuum (deposit smoothing in the GR initial-data solve), plus 0.643 for the GR code against B, minus 0.605-0.686 for the Newtonian code's own lateness (A-20261201-142506-b190f2d; CHECK.md section 2.5).",
  "Verdict [JUDGEMENT]: the cause is under-resolution of the peak by the particle lattice and its deposit, common to both codes, not the periodic box (no effect at the centre by symmetry; the resolved shells follow LTB; the outer shells err the other way) and not the lapse (all clocks compared are proper times). The cheapest refuting tests are named in CHECK.md section 2.6: GR initial data rebuilt at n = 128 without evolution; the Newtonian control at 2x particles; the Newtonian control in a 2L box.",
  "The code's deposited E at t = 0 (v0.6, deposit_adaptive) is below the initial-data solve's deposit at the peak (1.4442 against 1.4512 rho_m) and has steps of 2-3 per cent at the root-cell faces x = +-0.3125, +-0.625 (tab tmunu_E at t = 0; figures/fig_p0l_centre.png)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/CHECK.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/README.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/scripts/c1_check.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/scripts/p0l_check.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/figures/fig_c1_check.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/figures/fig_p0l_shells.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/derivation_check/figures/fig_p0l_centre.png",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261201-142451-ca57a5d/manifest.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261201-142506-b190f2d/manifest.json",
  "/data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261201-142716-8307a10/manifest.json",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261201-142451-ca57a5d/c1_check.json",
  "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261201-142716-8307a10/p0l_check.json"
 ],
 "commits": [
  "b06f587a7 derivation_check: predictions D1-D4 and Q1-Q5 before any registered run (decision 0059 item 4)",
  "ca57a5d97 derivation_check: readers c1_check.py and p0l_check.py (own code), figstyle copy; dry runs recorded",
  "8307a1029 derivation_check: p0l_check.py records coordinate distance and areal radius of each shell at fixed coordinate times",
  "15ee64851 derivation_check: DERIVATION_C agrees (c1 exact, finite amplitude reproduced); P0X lateness holds at 33.5 per cent for the first-crossing shell, confined to r0 < 1.2, and the Newtonian control is late by 31-36 per cent, so the code's spherical pair gives c = 0.99-1.07",
  "(nrpic-run register/finish commits for the three runs: d86d36278, b4a4978c1, d076a6c39, 1b1b2bebd and those of A-20261201-142451-ca57a5d)"
 ],
 "failed_or_open": [
  "Prediction Q3, clause 'continuum central crunch 48.4 +- 0.5', failed narrowly: 49.05 with the finite-difference velocity divergence, 48.42 with the analytic one. Recorded in JOURNAL.md.",
  "Prediction Q4, first clause ('code shells within 5 per cent of LTB up to tau ~ 30'), is refuted: the innermost shell is 6 per cent off at tau = 20 and 14 per cent off at tau = 30. The departure starts in the expansion phase.",
  "No new simulation was run (0 card-hours; scope about 90 minutes). The tests named in CHECK.md section 2.6 were not run: GR initial data rebuilt at n = 128 and B recomputed; the Newtonian control at 2x particles per direction; the Newtonian control in a 2L box; the GR P0L at 2x particles, which is a card run.",
  "No continuum LTB per shell was computed (mass from the target density rather than from psi); only the central element's continuum limit was.",
  "The early turnaround of the outer shells (r0 >= 2.1, 1.7-6 per cent earlier than LTB) is noted as a box-effect candidate and not tested.",
  "The anisotropic part of DERIVATION_C section 6 ((A) and (B)) was not addressed.",
  "The N-P0 run itself (deck, the code's Newtonian time conversion) was not re-checked beyond the snapshot reading and the conversion t_c = (2/3)(1 + eta/2)^3.",
  "Commits are not pushed (helper rule)."
 ],
 "requests": [
  "To the A-emd-pbh lead: correct the DERIVATION_C section 1/6 table. With the printed numbers S1L gives 1.14-1.57 (1.06 cannot be reproduced). For S1L-q, say that 1.45-1.78 uses the interpolated 34.99; the printed bracket gives 1.39-1.86.",
  "To the A-emd-pbh lead: correct P0X in the periodic_threshold JOURNAL (04:55 and 05:14 entries), DERIVATION_C section 7 and OPEN.md row (c). Use 33.5 per cent for the first-crossing shell (23.5 per cent for r0 = 0.60). Drop 'compressed 1e4-fold', since the coordinate Jacobian's magnitude is not compression. Replace '0.67 + 0.53-0.65 = 1.2-1.3' with the measured code pair 0.99-1.07. Record N-P0's crossing at (4.863, 5.041] t_H, which refutes the [3.4, 4.2] prediction. Note that B is 16-17 per cent later than the continuum data because of the initial-data deposit.",
  "To the A-emd-pbh lead, for condition (c): with the code's spherical pair at about 1.0, the triaxial excess left to explain is 0.1-0.5. About 0.36 of the spherical value is numerical (deposit smoothing in the GR initial-data solve). The cheapest test that can refute this is the GR initial data rebuilt at n = 128, with B recomputed and no evolution.",
  "To core, through the lead (decision 0059 item 4): in P0L (v0.6, deposit_adaptive, deposit_ppc 2) the deposited E at t = 0 is below the initial-data solve's deposit of the same particles (1.4442 against 1.4512 rho_m) and has 2-3 per cent steps at root-cell faces on the finer levels. Is this the level cap plus prolongation, and does core-v0.10 still do it?",
  "To core, through the lead: the late spherical collapse appears to be a resolution effect present in both codes. Whether the GR evolution converges to LTB needs P0L at 2x particles per direction, which is a card run and a matter for core's gate as well."
 ]
}

## batch 49 (2026-12-01), A-emd-pbh:lead

{
 "paused": false,
 "summary": "I applied the fresh check's corrections and queued what the cards need. The resolution tests show that the initial data are a large part of the spherical member's lateness. Whether the evolution adds its own delay is still open: the Newtonian runs and the P2p card member that decide it have not finished. G2 stays not passed; condition (c) is not judged (decision 0061 item 7).\n\nCard queue:\n- q0124 (RR1) stopped at its one-segment cap after reaching t = 166.56. I continued it in place as q0138 (3 segments) and marked q0124 done. continue_chain.sh now runs nrpic-queue check-dispatch first.\n- q0126 (RR2) and q0130 (DL) had too few segments. I re-queued them as q0139 (4 segments) and q0140 (3 segments).\n- P2p (spherical peak, twice the particles per direction, core-v0.10) is queued as q0144 at priority 2: about 1-1.5 card-hours, 10-30 GB on /data.\n\nCorrections:\n- DERIVATION_C.md: S1L's c is 1.14-1.57; the S1L-q entry now names the interpolated crossing.\n- P0X now reads 33.5 per cent late for the first-crossing shell and 23.5 for the next. The 27-34 range and the compression reading are withdrawn.\n- The code's own spherical pair gives c = 0.99-1.07, replacing the sum 1.2-1.3.\n- N-P0 refuted my prediction: [3.4, 4.2] t_H predicted, (4.863, 5.041] measured.\n\nEstablished (each with its run):\n- **N-q128** held: crossing at (29.28, 29.87] t_H, so S1L-q's c is 1.37-1.68 (A-20261201-124942-504bda2).\n- **RR3** held both predictions: S1L crosses at (6.19, 6.45] t_H, and no horizon was accepted to t = 75 (0 of 56 searches). S1L's c is now 1.14-1.32, so the unexplained triaxial part is 0.07-0.33 in c (A-20261201-154523-15ee648, reader A-20261201-175652-9864136).\n- **ID2** held both predictions: at twice the mesh the initial-data deposit at the peak is 1.4644 and the r0 = 0.30 shell's exact collapse comes at 53.28, against 56.83 before (A-20261201-182037-14dd0ae).\n- **P2p slice** refuted my prediction (i): at 8 particles per root cell on the same mesh the deposit reaches the continuum (1.4803), and the r0 = 0.30 shell collapses at 46.57 (A-20261201-180611-3441b3f). The exact reference's own 16-17 per cent lateness comes from using one particle per cell when building the initial data.\n- **Smoke test** (A-20261201-172832-0d02a5e): SM1 and SM2 held. v0.10's deposit at t = 0 is identical to v0.6's, so the 1-2 per cent steps at root-cell faces are still there. SM3 failed as written: the steps persist at 8 particles per root cell.\n- Core was asked about those steps, with a follow-up giving the smoke results; G2 OPEN.md, STATUS, HANDOFF, RISKS, REVIEW-wave3 section 19 and the journals are updated and pushed.\n\nFailed or withdrawn:\n- My predictions N-P0, P2p (i) and SM3.\n- I stopped res_id (A-20261201-172359-61173d5) myself once ID2's data were complete; nrpic-run records it as failed, but the data are complete.\n\nCard-hours: 0.38 this session (RR3); 0.83 of q0124's first segment ran before the session started.\n\nStill running on processors: NB (A-20261201-172403-ac06e1b) and N2 (A-20261201-182112-b4bcbab), several hours each; output under scratch/A-emd-pbh/<run_id>/.",
 "gates_complete": [],
 "failed": [
  "N-P0 prediction refuted: [3.4, 4.2] t_H predicted, (4.863, 5.041] measured (A-20261201-125233-f505653)",
  "P2p (i) refuted: slice crunch of the r0 = 0.30 shell 46.57, predicted 56.8 +- 1.5 (A-20261201-180611-3441b3f)",
  "SM3 failed as written: P2p's t = 0 deposit at the peak was 1.4795 against the predicted [1.446, 1.462], and the root-face steps did not fall (1.9 and 2.4 per cent)",
  "q0124 (RR1) stopped at its one-segment cap after reaching t = 166.56; continued in place as q0138",
  "res_id run A-20261201-172359-61173d5 stopped by me after its ID2 data were complete; nrpic-run records it as failed (exit -15)",
  "Withdrawn after the check: the P0X addendum's sum 1.2-1.3, the lower end of '27-34 per cent', the compression reading, and DERIVATION_C's S1L entry 1.06"
 ],
 "next": [
  "Judge NB (A-20261201-172403-ac06e1b), N2 (A-20261201-182112-b4bcbab) and P2p (q0144) against the predictions in periodic_threshold JOURNAL 09:22 and 10:06; then split the spherical lateness into its initial-data part (shown to converge) and its evolution part, and only then judge condition (c)",
  "Read RR1 (q0138: (i)-(iii), and (iv) as an offline finder repeat on 32/16 from the t = 180 restart file), RR2 (q0139) and DL (q0140) as they end",
  "Condition (a): build the smooth-profile bracket pair on meshes A and B, prediction first; act on core's answer about the deposit steps at root-cell faces"
 ],
 "requests_to_orch": [
  "Once N2 and P2p have ended, a fresh reader for the spherical-lateness reading: the ID2 and P2p slices, N2 and the P2p evolution, so that the cause named for (c) is checked by an agent that did not produce it",
  "For information: P2p was queued as q0144 under the approval of decision 0061 item 7 (about 1-1.5 card-hours, 10-30 GB on /data). RR2 and DL were re-queued with enough segments as q0139 and q0140, replacing q0126 and q0130"
 ],
 "runs_pending": [
  "q0138 a-rr1-s1lf-cont: RR1 continued in place, A-20261201-123639-06316f0, output scratch/A-emd-pbh/A-20261201-123639-06316f0/",
  "q0139 a-rr2-s1lq-4seg: RR2 S1L-q to t = 360, registered when dispatched",
  "q0140 a-dl-faces64-3seg: DL ball with outer faces at 64, registered when dispatched",
  "q0144 a-p2p-sph2x: P2p spherical member at twice the particles per direction, registered when dispatched",
  "processors: NB A-20261201-172403-ac06e1b (scratch/A-emd-pbh/A-20261201-172403-ac06e1b/NB/a2/)",
  "processors: N2 A-20261201-182112-b4bcbab (scratch/A-emd-pbh/A-20261201-182112-b4bcbab/N2/a2/)"
 ]
}

## batch 56 (2026-12-01 night)

{
 "paused": false,
 "summary": "Track A lead, batch 56 (21:34 to about 22:00 PST). Gate G2 is still not passed. Everything is committed and pushed to track/A-emd-pbh (f1882415c), and the worktree is clean.\n\nWhat is established:\n- RR1 (S1L-F rerun on core-v0.10, run A-20261201-123639-06316f0, 1.05 card-hours over jobs 5995 and 6041; reader A-20261202-054047-714cd8a): all four predictions (i)-(iv) hold.\n  - First horizon found at t = 169.28 with area mass 5.829. The section-3 ratio outside the horizon is 0.514 at detection.\n  - On the t = 180 restart file the mass is 6.679 on the 16/8 grid, 6.684 on 17/16 and 6.682 on 32/16 (within 0.07 per cent). Figures looked at.\n- NB holds (A-20261201-172403-ac06e1b): the box of twice the side gives the same bracket as N-P0, (4.863, 5.041] t_H, so there is no box effect.\n- N2 holds (A-20261201-182112-b4bcbab): (4.036, 4.193] t_H. The Newtonian spherical lateness falls from 32.4 to 12.5 per cent when particle spacing and mesh are halved together.\n  - My own reader (crossing_check.py, run A-20261202-053908-7d13e37) gives N2 the same bracket.\n- Effect on the judgement \"the spherical member is late because the peak is under-resolved\": verified for the Newtonian control, but particles and mesh are not yet separated (NP and NM do that). For the GR member only the initial-data part is shown; the evolution part waits for P2p. Condition (c) stays not judged.\n- Core's answer on the deposit steps (decision 0064 item 5) is in stage/G2/OPEN.md. Every periodic GR member deposits the peak at the root level at t = 0 (one particle per root cell). P2p has eight per root cell but stays at the root level below 4 rho_m.\n  - Gate results that depend on the steps: (a) no; (b) no (judgement); (c) in part; (d) possibly, not tested.\n- DISK.md (readings A-20261202-054122-c85e779 and A-20261202-054345-d4496b2): 946.7 GB in 399 run directories. 49 GB of whole directories are superseded or failed, and 600.6 GB of intermediate restart files could be thinned by rule. Nothing deleted.\n- Conditions: (a) not met; (b) partly met (the periodic-chain half rests on P0L6, continued under v0.6); (c) not judged; (d) not met (0.514 against the bound 0.1).\n\nWhat failed:\n- The checker's N2 figure (\"below about 10 per cent\") is not met as written: 12.5 per cent interpolated.\n- My own clause for the NB check failed. Measured as J = det(dx/dq), NB crosses one snapshot earlier than by axis separation. The Newtonian controls were read by separation and the GR members by J, so the two are not yet compared on the same measure (RISKS 70).\n- Three journal headings carried planned times instead of the time date printed; corrected in separate commits.\n\nCards: none of my entries were dispatched this session, so 0 card-hours were used. Track A has three chain entries waiting (q0139, q0140, q0144), so under decision 0064 item 6 nothing new is entered until two have ended. The first I would give up is RR2 (q0139).\n\nFresh-reader list: not written as final, because P2p has not run. HANDOFF.md holds a draft with the paths.",
 "gates_complete": [],
 "failed": [
  "Checker's N2 prediction 'lateness below ~10 per cent': not met as written (8.6-12.8, interpolated 12.5 per cent)",
  "My J clause of the NB own-reader check: J inverted one snapshot earlier (eta 6.3) than predicted; exposes a measure mismatch between Newtonian (separation) and GR (J) crossing readers",
  "Condition (d) not met on core-v0.10: ratio outside the found horizon 0.514 at detection (bound 0.1), RR1",
  "Three journal headings written with planned instead of printed times (corrected)"
 ],
 "next": [
  "Read P2p (q0144) against P2p (ii') of 10:06 and the root-level-cap clause of 21:46 when it runs; then name, or not, the cause of the GR spherical lateness, and only then judge (c)",
  "Close NP (A-20261202-054520-4963fc5) and NM (A-20261202-055650-2153618) against the 21:45 predictions; run crossing_check.py on N-P0, N-q128, NP and NM so that every Newtonian crossing is also stated in the J measure (RISKS 70)",
  "Condition (a): read DL (q0140) and build the smooth-profile bracket pair once a chain slot frees; add the detection-time restart files to DISK.md's keep list"
 ],
 "requests_to_orch": [
  "Chain limit: Track A holds three chain entries. Please dispatch q0144 (P2p) before q0139 (RR2), or remove q0139 if A must be within two now; RR2 is the one to give up first (outbox 20261202T055130Z__to-orch__b56-chains-b-disk.md)",
  "Condition (b): ruling needed on whether P0L6's restart files (chain continued under v0.6) must be redone on core-v0.10 (~5 card-hours), or whether RR1 on v0.10 plus FD's reading of P0L6 is enough",
  "Disk: tracks/A-emd-pbh/DISK.md lists 49.0 GB of whole directories that are superseded or failed (A-20261121-075916-0b98e86, A-20261128-074500-daf8285, A-20261121-235851-d2200d7), about 34 GB of S1L and S1L-F restart files and snapshots, and 600.6 GB of thinnable restart files (keep list still owed for detection-time files); nothing deleted"
 ],
 "runs_pending": [
  "q0144 a-p2p-sph2x (P2p chain, waiting; registered at dispatch; output scratch/A-emd-pbh/<run_id>/)",
  "q0139 a-rr2-s1lq-4seg (RR2 chain, waiting)",
  "q0140 a-dl-faces64-3seg (DL chain, waiting)",
  "A-20261202-054520-4963fc5 NP, processors, 3 threads; output /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261202-054520-4963fc5/NP/a2/a2.json",
  "A-20261202-055650-2153618 NM, processors, 3 threads; output /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261202-055650-2153618/NM/a2/a2.json"
 ]
}

## batch 62 (2026-12-02)

{
 "paused": false,
 "summary": "Lead of A-emd-pbh, batch 62 (2026-12-02 02:53 to 03:40 PST). Gate G2 is still NOT PASSED. The second review should not be asked for yet. Nothing ended on the cards; all the work was on processors.\n\nEstablished (all runs registered and closed, figures looked at):\n- Every Newtonian control is now stated in both crossing measures, so risk 70 is closed. In J (the minimum over the lattice, the measure the GR readers use), lateness against the continuum collapse at 3.716 t_H is: N64 64.3%, NP64 42.8%, N-P0 29.0%, NP 27.6%, N2 11.2%, NM -32.2% (early). Readers A-20261202-105640-a3215a1, -105929-b9e7a1b, -111003-bda1e6d, -113647-b9f7be5; summary A-20261202-113803-fdcfd09 (fig_newton_measures.png). Only N-P0 and NB move, one snapshot earlier in J. The triaxial references keep their brackets, so every c of S1L and S1L-q stands.\n- What the six spherical controls show: the lateness comes from resolution of the peak. It falls at about first order only when particles and mesh are refined together (64.3 -> 27.6% with mesh = particle spacing; 29.0 -> 11.2% with mesh = half the particle spacing). Neither alone cures it:\n  - more particles help only on the coarse mesh the root cap uses (64.3 -> 42.8%), not at mesh 0.156 (29.0 -> 27.6%);\n  - a finer mesh alone helps down to about half the particle spacing, then overshoots (NM is early).\n- For the GR members [judgement]: P0L's 55% against the GR continuum matches its Newtonian twin N64. P2p's twin NP64 is about a third less late.\n- RR2 (q0139, A-20261202-062750-f188241) has reached t = 343.9; segment 3 is pending as job 6075, so it is not read. None of its finder searches was accepted, but every one stopped early (reason 4, mean radius negative) before any test for a trapped surface, so \"no false acceptance\" only holds in that weak sense (RISKS 73).\n- Core's continuous spread of capped clouds (decision 0072 item 7): the test is ready, with predictions written in the journal at 03:04, plus spread_s0.sh for the processor stage. First member is P0S with its control P0C (P0's data, one batch entry, about 1.0 card-hours, priority 2): predicted tau 59-67 against P0L's 75.87. Then P2pS, then RR1 with the option for (d). Nothing is entered until core publishes the executables.\n- Also updated: OPEN.md (what (a)-(d) wait for, with queue ids, and the list for the fresh reader once P2p has run), review section 21, RISKS 70-74, DISK.md (981 GB, nothing deleted), STATUS, HANDOFF, JOURNAL. The G2 stage report was regenerated; verify fails only on runs still going. Five inbox messages acknowledged; everything is pushed.\n\nFailed predictions:\n- NP and NM (2026-12-01 21:45). The reading I attached to NM's clause (\"the mesh alone cures it\") is withdrawn: NM is 32% early.\n- NP64 (03:02 PST): it came four snapshots before N64, not within one. With it, my 03:02 reading \"the mesh, not the particles\" and my expectation that P2p fails its prediction (ii') are both withdrawn; (ii') stands as written.\n- Four journal headings carried planned times instead of the printed ones; all corrected.\n\nGates: none complete for review.\n\nCard-hours dispatched this session: 0.\n\nRequests to the orchestrator: approve P0S + P0C when core's executables exist (outbox 20261202T112417Z, corrected by 20261202T113922Z).\n\nStill going:\n- q0139 RR2: segment 3, job 6075 pending; output in scratch/A-emd-pbh/A-20261202-062750-f188241/.\n- q0140 DL: job 6072 pending; output in scratch/A-emd-pbh/A-20261202-102910-0e8d04c/.\n- q0144 P2p: waiting; its run id is assigned at dispatch.",
 "gates_complete": [],
 "failed": [
  "NP prediction of 2026-12-01 21:45 ([3.95, 4.45] t_H): measured (4.689, 4.863], refuted (A-20261202-054520-4963fc5)",
  "NM prediction of 2026-12-01 21:45 ([4.60, 5.10] t_H): measured (2.445, 2.558], early; the reading 'the mesh alone cures it' is withdrawn (A-20261202-055650-2153618)",
  "NP64 prediction of 03:02 (within one snapshot of N64): four snapshots earlier, 42.8 against 64.3 per cent (A-20261202-110312-33d57a0)",
  "My 03:02 reading 'the lateness comes from the mesh, not the particles' and my 03:02 expectation that P2p fails (ii') are both withdrawn after NP64",
  "Four journal headings carried planned times instead of the printed ones; corrected in separate commits",
  "No run failed"
 ],
 "next": [
  "P2p (q0144) when it runs: judge it against (ii') [47, 56] and the twin scaling (tau about 55-57), then give the fresh reader the list in stage/G2/OPEN.md",
  "When scratch/core/exe/core_tracks-acf/READY exists: run spread_s0.sh on processors (S0a-S0d), then enter P0S + P0C as one batch entry at priority 2 (about 1.0 card-hours)",
  "RR2 (q0139) when it ends: the crossing against (340, 345] and the no-acceptance clause (weak: every search stopped at reason 4); DL (q0140) for condition (a)"
 ],
 "requests_to_orch": [
  "Approve one batch entry at priority 2 for condition (c), P0S + P0C (about 1.0 card-hours), once core publishes the core/tracks-acf executables with the continuous spread of capped clouds (outbox 20261202T112417Z__to-orch__b62-newton-mesh-spread-test.md, items 1-2 corrected by 20261202T113922Z__to-orch__b62-correction-np64.md)"
 ],
 "runs_pending": [
  "q0139 RR2 A-20261202-062750-f188241: t = 343.9 reached; segment 3 queued as job 6075 (pending); output in scratch/A-emd-pbh/A-20261202-062750-f188241/",
  "q0140 DL A-20261202-102910-0e8d04c: job 6072 pending; output in scratch/A-emd-pbh/A-20261202-102910-0e8d04c/",
  "q0144 P2p: waiting in the shared queue (priority 2); run id assigned at dispatch"
 ]
}

## batch 63 (2026-12-02)

{
 "paused": false,
 "summary": "Track A, lead of batch 63 (2026-12-02, 04:22 to 04:40 PST). Pushed to track/A-emd-pbh at f42448f55. Worktree clean, nothing running locally.\n\nEstablished, on processors, from my own artefacts:\n- The cubic-cloud predictions were written before any run (periodic_threshold/JOURNAL.md, 04:25 PST). The 03:04 cic members are withdrawn but kept on record.\n- S0, run A-20261202-122719-9f59c46 on core/tracks-acf athena_cpu. I looked at deposit_t0/fig_deposit_t0.png.\n  - The cic uniform t = 0 tab of this build equals P0L's (v0.6) exactly.\n  - With pcs, the shape spread cuts the root-face steps from 1.14 to 0.069 per cent and from 2.03 to 0.26 per cent (16.6 and 7.8 times smaller). Core's numbers are reproduced in our own measure.\n- Not in core's text: the uniform spread is a sawtooth inside each root cell, and the shape spread puts 1.1 per cent more source at the peak (1.4607 against 1.4436 rho_m; continuum 1.4763). The spread pair therefore tests the sawtooth as a whole (steps and peak deficit together), not the steps alone (RISKS 75).\n- The filtered integral (nrpic.hst column 24) moves by 9.4e-6 with the spread; the raw integral agrees to 2.9e-12. Posted to core (outbox 2026-12-02T12:37Z).\n- Card predictions were restated after S0 and before the entry (journal 04:37):\n  - P0C: tau in 73.4 to 78.4.\n  - P0S: tau in 64 to 74 under the resolution reading. P0S at or before 60 refutes that reading in favour of the sawtooth. P0S within one snapshot of P0C refutes that the peak source matters.\n- Entered ONE batch entry: q0165 (a-spread-pair-pcs), priority 2, 1.0 card-hours (one 58-minute job), P0S then P0C, both pcs, on core/tracks-acf athena_gpu. It is scouting and gives no gate result before core's card check q0163.\n- Disk: DISK.md updated from reading A-20261202-122849-df10d2c: 1007.5 GB (GiB), nothing deleted.\n- Other records: OPEN.md, REVIEW-wave3.md section 22, STATUS, HANDOFF, RISKS 75-76 and the track journal are rewritten. Both inbox messages are acknowledged. The G2 stage report was regenerated; it FAILs on the two running chains and on one already-known changed input of a wave-1 run.\n\nFailed:\n- S0c' was refuted: the shape spread raised the peak source instead of keeping it near 1.4442.\n- S0b failed as written: 2.9e-12 against the 1e-12 I predicted. This is summation round-off.\n- The first S0 attempt, A-20261202-122611-49d79c6, failed: the new key must be in the deck on a fresh start, and I edited the script while it ran.\n- The premise of PS1 (04:25: P0S has P0L's smoothing, P0C 5/3 of it) proved wrong at the peak.\n\nCards: nothing ended since batch 62. q0140 (DL) is running segment 1. q0139 (RR2) segment 3 is pending (job 6075). q0144 (P2p) and q0165 are waiting. Card-hours used this session: 0.\n\nGates: G0 and G1 are signed. G2 is NOT met: (a) not met, (b) partly met, (c) not judged, (d) not met.",
 "gates_complete": [],
 "failed": [
  "S0c' (journal 04:25): the shape spread was predicted to keep E at the peak within 0.004 of 1.4442; it rose to 1.4607. P2p: 1.4582, against cic uniform's 1.4795 (run A-20261202-122719-9f59c46)",
  "S0b as written: shape against uniform int_E differs by 2.9e-12, not 1e-12 (round-off). Not predicted: the filtered integral moves by 9.4e-6",
  "First S0 attempt A-20261202-122611-49d79c6 failed: deposit_cap_spread given only on the command line is refused on a fresh start; my edit of the running script broke its tail",
  "The premise of the 04:25 card prediction PS1 (P0S has P0L's smoothing variance, P0C 5/3 of it) is wrong at the peak. Restated as PS1'/PS2' at 04:37 before the entry; the original stays on record"
 ],
 "next": [
  "Read q0165 when it ends against PS1'/PS2' (journal 2026-12-02 04:37): a2_invariant.py on P0S and P0C, deposit_t0.py on their t = 0 tabs, then nrpic-run finish. If a member is cut by its 27 minutes before its first J inversion, record how far it got and propose a continuation",
  "Read P2p (q0144) against (ii') and the cap clause, then give the fresh reader the list in OPEN.md; (c) cannot be judged before this (0061 item 7)",
  "Read DL (q0140) for condition (a) and RR2 (q0139) for its crossing (340, 345] and the no-acceptance clause. Then the triaxial spread member for (d), only after q0163 is judged"
 ],
 "requests_to_orch": [
  "q0165 gives each member 27 minutes of one 58-minute job (1.0 card-hours, as decision 0073 item 2(b) approves). If a member is cut before its crossing, one continuation from its restart file (about 0.5 card-hours) would be needed: approve it in advance, or say that a new ruling is required",
  "Note for the reviewer: the shape spread changes the peak source by +1.1 per cent as well as removing the steps (S0, A-20261202-122719-9f59c46). A gate statement can therefore name at most the uniform spread's sawtooth, not the steps alone"
 ],
 "runs_pending": [
  "q0165 a-spread-pair-pcs: waiting, priority 2; registered at dispatch; output scratch/A-emd-pbh/<run_id>/P0S and /P0C",
  "q0144 a-p2p-sph2x: waiting, priority 2; registered at dispatch",
  "q0140 a-dl-faces64-3seg: A-20261202-102910-0e8d04c, segment 1 running (job 6072); output scratch/A-emd-pbh/A-20261202-102910-0e8d04c",
  "q0139 a-rr2-s1lq-4seg: A-20261202-062750-f188241, segment 3 pending (job 6075); output scratch/A-emd-pbh/A-20261202-062750-f188241"
 ]
}

## batch 64 (2026-12-02) A-emd-pbh:lead

{
 "paused": false,
 "summary": "Track A lead, batch 64 (2026-12-02, 06:11 to 06:26 PST). Both chains are closed and read against the predictions written before they ran. Every figure was looked at. Everything is committed and pushed (track/A-emd-pbh at f56e42149).\n\nWhat was established:\n- **RR2** (q0139, run A-20261202-062750-f188241, 1.7525 card-hours, continued only under core-v0.10). First J crossing is in (340, 345] = (34.77, 35.28] t_H, the same snapshot pair as the old v0.8 chain (reader A-20261202-141539-0ec39e9). Prediction (i) holds. S1L-q's c = 1.37-1.68 is now a gate result. No number of conditions (b)-(d) rests on a chain continued under an older build any more; P0L6's restart files serve (b) only with their build stated (0069 item 5).\n- **RR2 finder record** (A-20261202-141735-b0c4680): 512 searches from t = 40 to 360, none accepted. Every search stopped at reason 4 after 2 iterations. In-run, the deck had trapped_tol and start_scan off, so this clause only shows that nothing was falsely accepted, not that a candidate was tested and rejected.\n- **RR2-F** (A-20261202-142005-3900379, processors, prediction written at 06:19 before the run). F1-F3 hold. The offline repeat reproduces the run's search. With start_scan and trapped_tol 0.05 the search ends at reason 8 (no trapped start sphere). Every round sphere from r = 0.01 to 0.3 has a positive expansion. So the clause holds in the strong form, but at t = 360 only; earlier slices were not probed.\n- **DL, faces at 64** (q0140, run A-20261202-102910-0e8d04c, 0.7003 card-hours; readers A-20261202-141538-e0e59ca and A-20261202-141656-539be16):\n  - DL1 holds: the outer part is 2.6-4.0 times smaller than with faces at 32 (0.0089 against 0.0323 of the box E at t = 0, at detection).\n  - DL2 holds: detection at 45.9375 on both, area mass equal to 1.4e-5, inner part equal to 1e-4.\n  - Condition (a) as written: 0.973 at detection, NOT met.\n  - Against the box E at the same time: 0.068. Against the box E at t = 0: 0.371 at detection, 0.077-0.097 after the matter is excised. The x-line ratio outside the finder: 0.679.\n  - The outer leg of 0051 item 4 now holds. The inner leg fails: the part inside r = 4.25 is the same on both domains (0.9723 at detection) and did not fall with the mesh earlier.\n\nGate status: G0 and G1 were already signed. G2 stays NOT passed. Of its conditions, (a) is NOT met, (b) is met as written, (c) is NOT JUDGED until P2p is read, and (d) is NOT met (0.514). The stage report says FAIL only because P2p is still running; C1 and C3 are failures on record.\n\nFailed: prediction DL3 at t = 20. The x-line violation between r = 13 and 32 is the same as with faces at 32 (ratio 1.007; predicted at least 2 times lower), so on that line it is made inside before the faces' signal arrives.\n\nCard-hours: 2.4528 closed this session; none dispatched.\n\nStill pending: q0144 P2p (A-20261202-125122-f42448f, job 6080) has been running since 06:16 PST. q0165 (the spread pair) is waiting at priority 2 behind core's card check q0163; if a member is cut before its crossing, decision 0074 item 9 already approves one continuation of at most 0.5 card-hours.",
 "gates_complete": [],
 "failed": [
  "DL3 refuted at t = 20: the x-line rms of con_H over 13 < |x| < 32 is equal with faces at 64 and at 32 (ratio 1.007). Predicted at least 2 times lower; at t = 30 the ratio is 1.49 (A-20261202-141656-539be16)",
  "Condition (a) as written is still not met on DL: 0.973 at detection, and the inner part (0.9723) is unchanged by the faces",
  "RR2 clause (ii): the crossing axis is not tested by a2_invariant.py, which gives the centre only",
  "Two journal headings were first written with planned rather than printed times; both corrected"
 ],
 "next": [
  "P2p (q0144, run A-20261202-125122-f42448f): when it ends, close it and read prediction (ii') and the cap clause with a2_invariant.py --n 128. Then hand the fresh reader the list in stage/G2/OPEN.md, which (c) needs (decision 0061 item 7)",
  "Spread pair q0165: when it ends, read PS1'/PS2' with a2_invariant.py and deposit_t0.py. Use the one continuation decision 0074 item 9 approves if a member is cut before its crossing. No gate use before core's card check q0163 is judged",
  "Inner leg of (a): build the smooth-profile bracket pair approved by decision 0056 item 3 (about 1.0 card-hours of its 1.7 remain after DL): smoothed-edge data, a mesh-B deck, a processor smoke test, and predictions in threshold_ball JOURNAL before the entry. One chain slot of A is free"
 ],
 "requests_to_orch": [
  "Condition (a): DL shows the outer leg of 0051 item 4 (the outer part falls 2.6-4.0 times when the faces move from 32 to 64). The inner part is the same on both domains and does not fall with the mesh. After excision, DL's ratio against the box E at t = 0 is 0.077-0.097, below 0.1. Please say which normalisation the second review will weigh, or confirm that the smooth-profile pair (0056 item 3) is still the route",
  "Condition (b): RR2's quarter-amplitude clause is now met as written, and in the strong form at t = 360 (RR2-F). Please confirm that no earlier slice has to be probed"
 ],
 "runs_pending": [
  "q0144 P2p, run A-20261202-125122-f42448f, job 6080, RUNNING since 06:16 PST (3 segments). Output in scratch/A-emd-pbh/A-20261202-125122-f42448f/; reader a2_invariant.py --n 128",
  "q0165 spread pair (P0S + P0C, one batch job, 1.0 card-hours), WAITING at priority 2 behind core's card check q0163. Run id assigned at dispatch; readers a2_invariant.py and deposit_t0.py"
 ]
}

## batch 68 (2026-12-02) A-emd-pbh:lead

{
 "paused": false,
 "summary": "Track A lead, batch 68 (12:05 to 12:20 PST). Everything is committed and pushed to track/A-emd-pbh (cbbdd1b32), and stage verify G2 passes.\n\nEstablished:\n- **P2p (q0144) is closed.** Run A-20261202-125122-f42448f: 0.8394 card-hours, release v0.10. Its one continuation at t = 104.47 starts after every snapshot the reading uses.\n  - First shell crossing (first J <= 0) on the probe proper time: (51.39, 54.10] (reader A-20261202-200859-69ca8b4, figure looked at). P0L's is (71.95, 76.00].\n  - Lateness against the GR continuum (48.3-49.1): P2p 4.7-12.0 per cent, P0L 46.5-57.3. Against each run's own initial slice: P2p 8.6-20.8, P0L 26.6-33.7 (pair reader A-20261202-201217-df7324a, p2p_pair.py, figure looked at). Prediction (ii') holds.\n- **What the GR pair and the six Newtonian controls show together.** In both theories the lateness of the spherical member is a resolution effect of the peak. In GR it falls from about half to about a tenth when the particles per root cell go from 1 to 8.\n  - P2p changed three things at once: the initial-data sampling, the particle spacing, and the source scale. Under deposit_adaptive the level cap moves with the particle count, so P2p's peak is deposited one level finer during the collapse.\n  - So the cause in GR is not separated. The split (about 16-17 points from the initial data; the evolution part falling 1.6-3 times, as in the Newtonian controls refined together) is JUDGEMENT.\n- **RR2-F2 (A-20261202-200938-c531c8c, processors, finder grids 16/8 and 17/16).** At t = 343.9, inside the crossing bracket, nothing is trapped: the deck rule reproduces the run, the start scan ends at reason 8, and every round sphere has a positive expansion. With RR2-F (t = 360) this covers every restart file after the crossing (decision 0075 item 8). Condition (b) is met as written.\n- **Fresh-reader request posted to orch** (outbox 20261202T201343Z): the artefacts, six things to compute, and claims R1-R6 with what would refute each. Condition (c) is not judged before that check.\n\nFailed (on record):\n- The P2p expectation of 03:02 ([56, 63]).\n- The basis of my 12:08 expectation: P2p does not follow its fixed-mesh Newtonian twin NP64 (40.6-45.6 per cent late).\n- The premise of the 2026-12-01 21:46 cap clause (withdrawn).\n- RR2-F2 G3's low-confidence clause: the sphere integrals are smaller at 343.9 than at 360.\n- Two journal headings were first written with planned times and corrected.\n\nGates: G0 and G1 are signed. G2 is not passed and I am not asking for the second review:\n- (a) not met; it stays as written (0075 item 8).\n- (b) met as written.\n- (c) not judged; it waits for the fresh reader.\n- (d) not met (0.514).\n\nCard-hours: 0.8394 closed this session, none dispatched, nothing entered. Pending: q0165 (spread pair P0S/P0C) is waiting at priority 2 behind core's card check q0163; no job of A is in Slurm and no local run is going. All five inbox messages are acknowledged. DISK.md is updated (+14.30 GB, nothing deleted).",
 "gates_complete": [],
 "failed": [
  "P2p expectation of 2026-12-02 03:02 (tau in [56, 63]): REFUTED, measured (51.39, 54.10]",
  "Basis of the 12:08 expectation (P2p follows its fixed-mesh Newtonian twin NP64): REFUTED, P2p 4.7-12.0 per cent against the continuum vs NP64 40.6-45.6",
  "Premise of the 2026-12-01 21:46 cap clause (P2p does not test the deposit scale): withdrawn, the adaptive cap is one level finer with 8 particles per root cell",
  "RR2-F2 G3 low-confidence clause (sphere expansion integrals at t = 343.9 at least those at 360): REFUTED, all smaller"
 ],
 "next": [
  "Have a fresh reader check the spherical-lateness reading (R1-R6 in the outbox request), then state condition (c) against its CHECK",
  "Read q0165 (P0S/P0C spread pair) against PS1'/PS2' when it runs, after core's card check q0163 is judged",
  "Build the approved smooth-profile bracket pair for the inner leg of condition (a); also cost an 8-particles-per-root-cell triaxial member for (c)/(d)"
 ],
 "requests_to_orch": [
  "Start a fresh reader (an agent that produced none of Track A's work), processors only, to check the spherical-lateness reading before condition (c) is judged: tracks/A-emd-pbh/outbox/20261202T201343Z__to-orch__b68-fresh-reader-spherical-lateness.md (artefacts, six items to compute, R1-R6 with refutations)"
 ],
 "runs_pending": [
  "q0165 a-spread-pair-pcs (P0S then P0C, one batch job of 1.0 card-hours, core/tracks-acf athena_gpu): waiting at priority 2 behind q0163; output under scratch/A-emd-pbh/<run id at dispatch>/, read with a2_invariant.py and deposit_t0.py"
 ]
}

## batch 72 (2026-12-02) A-emd-pbh:lead

{
 "paused": false,
 "summary": "A-emd-pbh lead, batch 72 (2026-12-02, 18:56 to about 19:10 PST). The work is committed and pushed: track/A-emd-pbh is at c67390c0c and the worktree is clean.\n\nEstablished:\n- The spread pair q0165 has been closed (run A-20261202-220619-cbbdd1b, job 6109, 0.90 card-hours). Both members were cut by their 27-minute wall before the first J inversion: P0S (shape spread) stopped at t = 32.27 and P0C (uniform spread) at t = 53.30. P0L's crossing lies at code time (80, 90], so PS1' cannot be judged yet. On the card a cycle cost 0.51 s for P0S and 0.29 s for P0C, against P0L's 0.17 s.\n- PS2' holds (A-20261203-030333-2d5bc06, figure looked at): the card t = 0 deposits equal the processor S0 deposits. P0S's face steps are 0.069 and 0.26 per cent (below 0.3), and its peak value is 1.4607.\n- PJ2 holds (A-20261203-030330-be45d4d, new script spread_partial.py, figure looked at). At equal code time P0S's minimum J is 0.3, 2.3 and 6.7 per cent below P0C's at t = 10, 20 and 30, so P0S is 0.94 code units ahead at t = 30 and the lead is still growing. The member readers are A-20261203-030111-216d84e (P0S) and A-20261203-030109-1da6b29 (P0C).\n- What the pair says about the two parts: removing the uniform spread's sawtooth advances the collapse at fixed particles and level cap, in the direction of the resolution reading. The sawtooth reading's size (a lead of 20 or more) is not seen.\n- What the pair does not say: whether the face steps or the peak deficit carries the lead (they change together here), how large the lead is at the crossing, or anything about P2p, whose cap is one level finer.\n- Conditions (a) to (d) in stage/G2/OPEN.md, as they stand: (a) not met, stays as written; (b) met as written; (c) not judged, waiting for the fresh reader after the usage reset (0079 item 7) and for q0172; (d) not met (0.514).\n\nFailed:\n- PJ1 is refuted. P0C's minimum J lies 4 to 41 per cent below P0L's at t = 10 to 50, so P0C is about 5 code units ahead by t = 45. P0C and P0L differ in the cloud (pcs against cic) and the build (v0.12 branch against v0.6); which one carries the difference is not separated. The 04:37 premise \"P0C is P0L redone\" therefore holds at t = 0 only, and the P2p-P0L comparison also crosses builds (RISKS 81).\n- The 27-minute wall of q0165 was too short for both members.\n\nGates: G0 and G1 are signed. G2 is not passed, and the second review should not yet be asked for.\n\nCard-hours: 0.90 closed; 0.5 entered as q0172, the one continuation approved by 0074 item 9. By the rule written before the reading (PJ1 failed), it continues P0C from its t = 53.30 restart file; prediction in the periodic_threshold JOURNAL at 19:04 PST.\n\nRecords: periodic_threshold/JOURNAL (18:59 and 19:04 PST), stage/G2/OPEN.md, REVIEW-wave3 section 25, STATUS, HANDOFF, JOURNAL, RISKS 81, a DISK line (+9.5 GB, nothing deleted), outbox request 20261203T030740Z, four inbox messages acknowledged.\n\nStill going: q0172 is waiting at priority 2. Its output will appear under scratch/A-emd-pbh/<run id registered at dispatch>/P0C_cont; the reader steps are in HANDOFF.",
 "gates_complete": [],
 "failed": [
  "PJ1 (periodic_threshold JOURNAL 2026-12-02 18:59 PST): P0C's minimum J within 2 per cent of P0L's at t = 10-50. Measured 4.0 to 41.0 per cent below, so P0C is about 5 code units ahead by t = 45 (A-20261203-030330-be45d4d).",
  "The batch-63 premise that P0C is P0L redone on this build holds at t = 0 only, not for the evolution.",
  "q0165 (A-20261202-220619-cbbdd1b): both members cut by the 27-minute wall before the crossing (P0S at t = 32.27, P0C at t = 53.30). The pcs cloud and the shape spread cost 1.7 and 3.0 times P0L's card step, which was not measured before the entry. PS1' is not judged."
 ],
 "next": [
  "When q0172 ends: close it, join P0C's snapshots 0-21 with the continuation's, and read P0C-cont (a2_invariant.py --n 64, then spread_partial.py) against the 19:04 PST prediction. Then estimate P0S's crossing as P0C's crossing minus P0S's lead (a judgement, extrapolated from t <= 30).",
  "The fresh reader's check of the spherical-lateness reading, scheduled after the usage reset (0079 item 7), with the q0165 reading and RISKS 81 (members compared only within one build). Condition (c) is judged only after it.",
  "Condition (a), inner leg: build the approved smooth-profile bracket pair (0056 item 3; about 1.0 card-hours left), with a processor smoke test and predictions before any entry."
 ],
 "requests_to_orch": [
  "Ruling: should P0S be run to its crossing? It needs about 1.1 card-hours from rst/peak.00003.rst at t = 32.27 (outbox 20261203T030740Z__to-orch__b72-spread-pair-cut-rulings.md).",
  "Ruling: is a cic-uniform twin of P0C on the same branch build wanted (to t = 97.5, about 0.5-0.6 card-hours)? It would separate the cloud from the build in the 5-unit lead of P0C over P0L.",
  "Give the fresh reader of 0079 item 7 the q0165 reading and RISKS 81: the P2p (v0.10) against P0L (v0.6) comparison crosses builds."
 ],
 "runs_pending": [
  "q0172 a-spread-p0c-cont: waiting, priority 2. One batch job, 0.5 card-hours, core/tracks-acf athena_gpu. Continues P0C of q0165 from scratch/A-emd-pbh/A-20261202-220619-cbbdd1b/P0C/rst/peak.00004.rst (t = 53.30) to tlim 97.5. Output under scratch/A-emd-pbh/<run id registered at dispatch>/P0C_cont; prediction in the periodic_threshold JOURNAL at 2026-12-02 19:04 PST."
 ]
}

## batch 74 (2026-12-03) A-emd-pbh:lead

{
 "paused": false,
 "summary": "Track A, lead session of batch 74 (2026-12-03, 14:14 to about 14:35 PST). Everything is committed and pushed on track/A-emd-pbh (last commit 2a002f816).\n\nWhat is established:\n- I closed q0172 (run A-20261203-181313-c67390c, job 6156, 0.36 card-hours). It continued P0C from t = 53.30 to 97.5 on the same core/tracks-acf card executable as its first part (q0165).\n- I joined the two parts of P0C and read them (reader A-20261203-221538-974ef8f). The first J <= 0 falls in code time (85.0, 87.5], probe proper time tau (74.49, 75.50]. Both lie inside P0L's brackets: code time (80, 90], tau (71.95, 76.00].\n- P0C leads P0L at equal min J by 4.5-5.1 code units at t = 35-55. The lead closes to 3.4 by t = 70-75 (pair reader A-20261203-221809-55ce82c). So at the crossing P0C is as late as P0L against the continuum, 53-55 per cent.\n- A processor smoke test (A-20261203-222124-75985a3) shows core-v0.13 gives exactly the bytes of core/tracks-acf on P0C's deck and on P0K's deck: 18 of 18 files each. Predictions SK1 and SU1 hold.\n- I looked at all three figures before relying on them.\n- I fixed a defect in spread_partial.py: P0L's J goes back above zero at t = 130, and the script had used that row, giving a false lead of 18.55 at t = 80. The first pair run, A-20261203-221746-24f56f6, is superseded.\n- Records: stage/G2/OPEN.md updated, review section 26 written, RISKS 81 updated and 82-83 added, DISK.md given a batch-74 line (+8.4 GB, nothing deleted), and the six inbox messages acknowledged.\n\nWhat failed:\n- Prediction P0C-cont (2026-12-02 19:04) failed by one snapshot on the late side: predicted code time (72.5, 85.0] and tau [64, 74]. The mid-time lead over P0L does not last to the crossing; I had subtracted it whole. PS1' for P0C, tau [73.4, 78.4], holds.\n- No run failed.\n\nGate status: G0 and G1 are signed. G2 is not passed. Condition (a) is not met, (b) is met as written, (c) is not judged (the fresh reader comes first), and (d) is not met (0.514). The second review should not be asked for yet.\n\nCard-hours: 0.36 closed this session (q0172). Two single jobs entered at priority 2 under decision 0083 item 6, approved at about 1.7 card-hours in all: q0174 requests 1.0, q0175 requests 0.92 with 0.5-0.8 expected.\n\nRuns pending:\n- q0174 (a-spread-p0s-cont): P0S continued from t = 32.27 on core/tracks-acf, the build its first part ran on. Output goes to scratch/A-emd-pbh/<run_id>/P0S_cont.\n- q0175 (a-spread-p0k): P0K, P0C's deck with the linear (cic) cloud, on the core-v0.13 card build. Output goes to scratch/A-emd-pbh/<run_id>/P0K.\n- Predictions PSc1, PSc2 and PK1 are in periodic_threshold/JOURNAL.md, entry 2026-12-03 14:21 PST.\n\nNext three actions:\n1. When q0174 and q0175 end, close and read them. If P0S is cut before its crossing, enter one more single job from its last restart file on the same executable (RISKS 82).\n2. The fresh reader's check of the spherical-lateness reading; only after it is condition (c) stated.\n3. Build the approved smooth-profile bracket pair for the inner leg of condition (a).\n\nRequest to the orchestrator: the fresh reader (decision 0085 item 4), with the update in outbox/20261203T222532Z__to-orch__b74-fresh-reader-spread-pair-risk81.md (the spread pair, risk 81, question vi).",
 "gates_complete": [],
 "failed": [
  "P0C-cont prediction (periodic_threshold JOURNAL 2026-12-02 19:04 PST): first J <= 0 predicted in code (72.5, 85.0] and probe tau [64, 74]; measured (85.0, 87.5] and (74.49, 75.50], one snapshot late, because the mid-time lead over P0L closes before the crossing",
  "First pair reading A-20261203-221746-24f56f6 superseded: spread_partial.py kept P0L's row at t = 130, where J is above zero again after its inversion, and produced a false lead of 18.55 at t = 80. Fixed and rerun as A-20261203-221809-55ce82c"
 ],
 "next": [
  "Close and read q0174 (P0S_cont) and q0175 (P0K) when they end: join P0S's two parts, run a2_invariant.py --n 64 and spread_partial.py, and judge PSc1, PSc2 and PK1. If q0174 is cut before its crossing, enter one more single job from its last restart file on the same core/tracks-acf executable, prediction first",
  "The fresh reader's check of the spherical-lateness reading (decision 0085 item 4), given OPEN.md's list, the batch-74 outbox update and RISKS 81; condition (c) is stated only after it",
  "Inner leg of condition (a): build the approved smooth-profile bracket pair (decision 0056 item 3, about 1.0 card-hours left): smoothed-edge data, deck, processor smoke test, predictions"
 ],
 "requests_to_orch": [
  "The fresh reader of the spherical-lateness reading (decision 0085 item 4). The request is updated with the spread pair (P0C joined to its crossing; P0S_cont and P0K waiting), risk 81 (members compared only within one build) and question (vi): tracks/A-emd-pbh/outbox/20261203T222532Z__to-orch__b74-fresh-reader-spread-pair-risk81.md"
 ],
 "runs_pending": [
  "q0174 a-spread-p0s-cont (priority 2, waiting): P0S continued from t = 32.27 on scratch/core/exe/core_tracks-acf/athena_gpu, the build of its first part; output in scratch/A-emd-pbh/<run_id>/P0S_cont; predictions PSc1 and PSc2",
  "q0175 a-spread-p0k (priority 2, waiting): P0K, P0C's twin with the cic cloud, on .work/build_gpu_v13/src/athena; output in scratch/A-emd-pbh/<run_id>/P0K; prediction PK1"
 ]
}

## Batch 75 (2026-12-04), A-emd-pbh:lead

**paused**: False

**summary**: I read q0174 (P0S, the shape-spread member) to its crossing. It lands 4 snapshots before P0C, on the same executable. q0175 (P0K) has not run yet: job 6192 is still pending. Condition (c) stays not judged and gate G2 stays not passed. All work is committed and pushed (track/A-emd-pbh at eec629445); nothing was run on Delta.

Established (registered runs, figures looked at):
- q0174 (A-20261204-012854-2a002f8, job 6176, 0.89 card-hours) ran from t = 32.27 to 97.5 in one job on the build of its first part (sha256 606aa112...). It was not cut, so the second job allowed by decision 0083 item 6 is not needed.
- I joined P0S's two parts the same way P0C was joined (reader A-20261204-115456-b8eca29). First J <= 0 is in code time (75.0, 77.5], probe tau (67.18, 68.33]. P0C's is (85.0, 87.5], (74.49, 75.50].
- Pair reader A-20261204-115545-4a29881: P0S's lead over P0C at equal min J is 0.94, 3.08 and 8.42 code units at t = 30, 50 and 70.
- Against the P0 slice's own crunch time (56.83), P0S is 18.2-20.2 per cent late and P0C 31.1-32.9. My reading is that the uniform spread's sawtooth carries about 13 of those points [JUDGEMENT: one member each, card scatter not measured].
- PS1' P0S (the resolution reading) HOLDS. PSc2 HOLDS: P0S is 8.3 and 10.2 per cent below P0C at t = 32.5 and 35, and the join is continuous.
- Delta memory, from the log footers: only ball members on mesh C (41-50 GB) and two early runs exceed 38 GB, and none of them is planned. Every planned run is 10.4-15.3 GB measured; the 27 and 64 particles-per-cell members are estimated at about 11.6 and 13.6 GiB.
- The spherical member at 8, 27 and 64 particles per root cell is now a run list for one 48-hour job: periodic_threshold/lists/delta_spherical_ppc.list. Costs come from measured runs (P0S 1.35, P0C 0.81, P2p 0.84 card-hours). The first six members are estimated at 12-40 card-hours on one build.

Failed:
- PSc1 failed early: I predicted code time (80, 87.5] and probe tau [72, 75.5]. I had extended the lead linearly, but it accelerates.
- q0175's first attempt (A-20261204-041718-91b75c0) was preempted after 24 minutes; closed as failed.
- Small defect, recorded but not fixed: the left title of fig_spread_partial.png still says "P0S cut at t = 32.27". The curve plotted is the joined P0S.

Updated records: stage/G2/OPEN.md item (c), STATUS.md (Delta section), HANDOFF.md, RISKS 82-84, review section 27, both journals and DISK.md (+14.2 GB, nothing deleted). Two inbox messages acknowledged; one request posted to orch.

Gates: G0 and G1 are already signed. G2 is not passed: (a) not met, (b) met as written, (c) not judged, (d) not met (0.514). No gate package is complete for review.

Card-hours closed this session: 0.89 (q0174) plus 0.41 (preempted q0175 attempt).

Pending: q0175 P0K, run A-20261204-062923-b2aaa21, Slurm job 6192. Its output goes to scratch/A-emd-pbh/A-20261204-062923-b2aaa21/P0K; HANDOFF.md says how to read it.

**gates_complete**

**failed**
- PSc1 (P0S first J <= 0 predicted in code (80.0, 87.5], probe tau [72.0, 75.5]; measured (75.0, 77.5], (67.18, 68.33]): linear extrapolation of an accelerating lead
- q0175 attempt 1, run A-20261204-041718-91b75c0 (job 6184), preempted after 24:36 and closed as failed; the dispatcher resubmitted it as job 6192
- Figure defect, recorded and not fixed: the left title of fig_spread_partial.png (A-20261204-115545-4a29881) is a fixed string that still says 'P0S cut at t = 32.27'

**next**
- When q0175 (P0K, job 6192) ends: close it with nrpic-run finish A-20261204-062923-b2aaa21, read it with a2_invariant.py --n 64 and spread_partial.py (P0K in the --p0l slot), judge PK1, and update OPEN.md item (c)
- Fresh reader of condition (c) (decision 0085 item 4) with OPEN.md's artefact list, which now includes P0S joined; only after that check is (c) stated
- Delta: once orch rules and the port tests D1, D2, D4, D6(a) and D8 (tracks_acf card list) hold, run the 8+ particles-per-cell list on one build. Predictions first, then the 27- and 64-ppc data in a cpu job, then a 20-minute timing job of P2S. In parallel on anta: build the smooth-profile bracket pair for (a), approved with about 1.0 card-hours left

**requests_to_orch**
- The fresh reader for condition (c) is still needed (outbox 20261202T201343Z, 20261203T222532Z, 20261204T120154Z); P0S's joined reader A-20261204-115456-b8eca29 and pair reader A-20261204-115545-4a29881 are now among its artefacts
- Rule whether periodic_threshold/lists/delta_spherical_ppc.list is A's first production step on Delta (HANDOFF-DELTA section 7, step 4): one 48-hour A100 job, 12-40 card-hours estimated for six members on one build, 10.4-13.6 GB on the card; outbox 20261204T120154Z

**runs_pending**
- q0175 a-spread-p0k: run A-20261204-062923-b2aaa21, Slurm job 6192 PENDING; output in /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261204-062923-b2aaa21/P0K; reader and prediction PK1 are in HANDOFF.md



## Batch 76 (2026-12-04), A-emd-pbh:stage/G2/fresh_reader

**status**: partial

**established**
- REPORT.md, first line (for the lead to place; the helper's Write tool refused report files): What does not follow from the artefacts: (1) the split of the spherical lateness into 'initial data' and 'evolution' points (R3's 16-17 points; batch 75's 'the uniform spread's sawtooth carries about 13 of the 31-33 points of evolution lateness'), because the 'own slice' reference moves by 4 to 7 units depending on which element and which deposit is used; (2) the continuum reference 48.3-49.1, which I do not reproduce from the data (my estimates are 50.6-50.9). The brackets, the Newtonian controls, the cap timing and the direction 'less late at 8 ppc' do follow.
- T0 (run A-20261204-133929-71c4886, fig panel a, looked at): own reader scripts/jreader.py tested on a planted Zel'dovich field. It returns the bracket (0.97, 1.04], which contains the exact crossing D = kh/sin(kh) = 1.00645. Its J equals the closed form to 1.3e-15. 20 cells come out undefined after 5 particles were removed, as planted. First attempt A-20261204-133921-42f276b FAILED on a bug in my own centre-site lookup; it is kept on record.
- R1 HOLDS (run A-20261204-134023-d789d1d). The first global J <= 0 is identical to the lead's for all four GR members, in probe tau: P0L (71.95, 76.00] (code 80-90, core-v0.6), P2p (51.39, 54.10] (code 55-60, core-v0.10), P0C joined (74.49, 75.50] (code 85-87.5), P0S joined (67.18, 68.33] (code 75-77.5; P0C and P0S on core/tracks-acf). The central cell crosses exactly one snapshot later in P0L (76.00, 78.61] and P2p (54.10, 56.25], and at the same snapshot in P0C and P0S. Caveat (fig_levels a, A-20261204-134535-312f2e9): in the 1-ppc members the central J ends in a slow tail. The first negative J is a sign flip at |J| < 1e-5. At J_c = 1e-3 the tau values are P0L 66.98, P0C 64.33, P0S 59.19, P2p 50.22, the same order.
- R2: brackets HOLD, continuum element NOT CONFIRMED (A-20261204-134255-bb11aec, A-20261204-134450-fc48d9c). Against 48.3-49.1 my brackets give exactly P0L 46.5-57.3, P2p 4.7-12.0, P0C 51.7-56.3 and P0S 36.8-41.5 per cent late. My central element is a closed Friedmann model with H = (-K + chi d_i u_i)/3 = 1.12625 at the centre (K = -3.53433 and chi = 0.71859 from the code's t=0 tab; the 4th-order particle divergence matches the analytic one). It gives 48.37 only with the lead's continuum density 1.4763 rho_m. From the data I get 1.4695 rho_m (id.json maxima, 1 + delta_N - 2 psi_N, no box-mean removal), which gives 50.63, and 1.4688 rho_m (Richardson extrapolation of the P0 and ID2 deposits), which gives 50.87. Both lie outside 48.3-49.1 by more than 1, so the continuum clause fails as written. The crunch moves by -3.5 per 0.01 rho_m. With 50.6-50.9 the latenesses become P0L 41.4-50.1 and P2p 1.0-6.9. The Richardson value is uncertain: P2p's deposit (1.4803) lies above ID2's (1.4644), so the deposits do not converge monotonically.
- R3 HOLDS within its stated tolerance of 1, but its decomposition does not follow (A-20261204-134255-bb11aec). My central element of the P0 slice with the ID-solve deposit gives 57.77 (lead: 56.83 from the shell at r0 = 0.30). P2p gives 47.08 (ID deposit) and 47.33 (code deposit) against the lead's 44.8-47.3; both are below the continuum. With each member's own t=0 deposit (code tab) the central crunch is 60.99 for P0L (1.4442 rho_m), 61.31 for P0C (1.4436) and 53.88 for P0S (1.4606). Measured against these as-started central elements the latenesses are P0L 18.0-24.6, P0C 21.5-23.1, P0S 24.7-26.8 and P2p 8.6-14.3 per cent [JUDGEMENT: model]. The 'about 16-17 points of initial data' is one choice among several that give 13 to 26 points.
- R4 HOLDS (from the tabs with the rule in nrpic.cpp; A-20261204-134255-bb11aec; fig panel d looked at). The central particle's cap leaves the root level in P2p between code t 12 and 14 (threshold 4.5 rho_m, m_c = 0.00103), in P0L and P0C between 48 and 50, and in P0S between 40 and 42 (threshold 34.3 rho_m, m_c = 0.00781). P2p reaches level 4 by t = 52, before its crossing at 55-60. At equal density P2p's cap is one level finer.
- R5 HOLDS (A-20261204-134023-d789d1d). All seven Newtonian brackets equal the lead's to the snapshot: N-P0, NB and NP (4.689, 4.863]; N2 (4.036, 4.193]; NM (2.445, 2.558]; N64 (5.996, 6.200]; NP64 (5.223, 5.410] t/t_H. My exact top-hat collapse of the Zel'dovich data at the peak gives 3.7188 t_H from N-P0's lattice and 3.7162 from N2's (h/2). This reproduces 3.716 (the linear criterion would give 3.586). No single-half refinement brings the lateness below 15 per cent without overshooting (NM is 31-34 per cent early). At a fixed mesh of 0.156, halving the particle spacing (N-P0 to NP) leaves the bracket unchanged. In Newton the source (mesh) scale controls the lateness, not the particle count.
- R6 and the resolution statement (A-20261204-134535-312f2e9, fig_levels b looked at). 'A resolution effect that decreases with particles per root cell' is supported in direction by ONE pair of members (P0L at 1 ppc, P2p at 8 ppc) on TWO executables (core-v0.6, core-v0.10). The pair differs at once in initial data (P2p's slice has its own psi, chi 0.6925 against 0.7186 at the centre), particle spacing and source scale. At fixed levels of the central J, P0L is later than P2p by 19 per cent at J_c = 0.1, 29 at 0.01 and 33 at 0.001, so the evolution adds lateness. Question (vi): P0C leads P0L by 3.9-5.1 code units at every level (build or cloud), against 5.6-18.7 for P2p, so the P2p-P0L statement survives that error. Cloud and build are not separated because P0K (q0175, job 6192) has not run. Particle count is not separated from source scale, since deposit_adaptive ties the two together. Carry-over to the triaxial members cannot be judged from what exists.
- P0S against P0C (same executable). The shape spread raises the t=0 central deposit from 1.4436 to 1.4606 rho_m, which alone moves the as-started central crunch by -7.4. The measured crossing moves by -7.2 (bracket midpoints 74.99 to 67.75). The cap leaves the root earlier (40-42 against 48-50). Against each member's as-started element P0S is not less late than P0C. The P0S-P0C difference is therefore consistent with a t=0 source difference, and the batch-75 attribution to evolution does not follow [JUDGEMENT; one member each; card scatter not measured].
- The single run that would test the statement best: P2p's 8-ppc data (A-20261201-172832-0d02a5e/P2p_mu0.3) on the SAME executable and deck as P0C (peak_leak_pcs.athinput, pcs, uniform spread, deposit_ppc 2). It gives a within-build ppc pair, removes RISKS 81 and has P0S beside it. As a follow-up, the same data with deposit_ppc = 16 (the cap P0C has at equal density) would separate particle count from source scale.
- Figures made by registered runs and looked at: scratch/A-emd-pbh/A-20261204-134450-fc48d9c/fig_fresh_reader.png (also figures/ in the package) and scratch/A-emd-pbh/A-20261204-134535-312f2e9/fig_levels.png; all panels read. No card time used. Processors only, at most 4 cores.

**files**
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/README.md
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/JOURNAL.md
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/fresh_reader.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/levels.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/figures/fig_fresh_reader.png
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/figures/fig_levels.png
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/figures/T0_check.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/jreader.py
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/read_all.sh
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/central.py
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/analyse.py
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/levels.py
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/figstyle.py
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261204-133921-42f276b/manifest.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261204-133929-71c4886/manifest.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261204-134023-d789d1d/manifest.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261204-134255-bb11aec/manifest.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261204-134450-fc48d9c/manifest.json
- /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/runs/A-20261204-134535-312f2e9/manifest.json

**commits**
- c843377d6 Fresh reader of the spherical lateness: predictions for R1-R6 and the analytic test, before any number
- 42f276b14 Fresh reader: own J reader (jreader.py) with a planted Zel'dovich test
- 71c488651 Fresh reader: fix the centre-site lookup of jreader.py (first test run failed on it)
- d789d1dd5 Fresh reader: tmin option, monotone history join, driver read_all.sh for the eleven members
- bb11aecf7 Fresh reader: central.py (central elements; level cap of the peak in time)
- fc48d9c4c Fresh reader: analyse.py (brackets, latenesses, references, figure) and vendored figstyle
- 312f2e95f Fresh reader: levels.py (lateness at fixed levels of the central J; P0C-P0L lead)
- e9e03dea6 Fresh reader of the spherical lateness: R1, R4, R5 hold; R3 holds within 1 but its decomposition does not follow; R2's continuum not reproduced from the data; R6 supported by one ppc pair on two executables
- plus the nrpic-run register/finish commits of the six runs (not pushed, as instructed)

**failed_or_open**
- REPORT.md was NOT written: the Write tool refused a report file from a helper session ('Subagents should return findings as text'). The report content is in 'established' (its first line first). The lead should place it at tracks/A-emd-pbh/stage/G2/fresh_reader/REPORT.md. The journal and README say so.
- Run A-20261204-133921-42f276b FAILED (a bug in my reader's centre-site lookup, fixed). It stays on record.
- Prediction failures, recorded in JOURNAL entry 2: (1) 'central J = global J' failed for P0L and P2p (one snapshot later); (2) 'continuum element within 1 of 48.3-49.1' failed (my estimates 50.6-50.9); (3) 'P0L leaves the root within about a snapshot of its crossing' failed (it leaves about 30-40 code units before).
- Not done: an independent rebuild of the analytic continuum profile (the box-mean convention of psi_N is not settled); LTB shell crunches (central elements only); c_sph restated in the global J (question 5 of the request; CHECK.md 2.5 not recomputed); card scatter of a single member. P0K (q0175, job 6192) is still in Slurm (state 'submitted'), so cloud and build are not separated.
- Condition (c) itself was not judged (the gate reviewer's). Not pushed (the orchestrator pushes).

**requests**
- To the A-emd-pbh lead: place the REPORT.md text from this summary into tracks/A-emd-pbh/stage/G2/fresh_reader/REPORT.md. The helper's tool refused to write it.
- To the A-emd-pbh lead: state, with a locator in the initial-data script, whether the continuum central density 1.4763 rho_m removes the box mean of psi_N, and why that is the right continuum. Without the removal it is 1.4695 rho_m and the continuum element is 50.6 instead of 48.4, which moves every lateness against the continuum by 4-7 points.
- To the A-emd-pbh lead: if an 'own slice' reference is kept, name which one (the shell at r0 = 0.30, the centre with the ID-solve deposit, or the centre with the member's own t=0 deposit) and carry the others as a bracket. For the P0 data across P0L, P0C and P0S they span 53.9-61.3.
- To orch (ruling, card time): the single run that best tests the resolution statement is P2p's 8-ppc data on P0C's executable and deck (pcs, uniform spread, deposit_ppc 2). Then the same data with deposit_ppc = 16 separates particle count from source scale. Neither was entered: this package had no card time.



## Batch 77 (2026-12-05), A-emd-pbh:lead

**paused**: False

**summary**: A-emd-pbh lead, batch 77 (2026-12-05, 08:03 to 08:59 PST). Everything is committed and pushed (track/A-emd-pbh at c7546e2ac) and the worktree is clean. This session used no new card time; closing q0175 accounted for 0.47 card-hours already spent.

Established:
- **Fresh reader's report.** It is placed unchanged in substance as section "Report" of stage/G2/fresh_reader/README.md. The lead's Write tool refused REPORT.md the same way the helper's did, and the guard was not worked around.
- **Continuum reference** (A-20261205-161711-036e9f1, continuum_ref.py, fig_continuum_ref.png looked at). Both 1.4763 and 1.4695 rho_m remove the box mean of psi_N (cosmo/ic/make_field.py:38-39 and 117-119). 1.4763 is the value at the peak; 1.4695 is the value at the nearest cell centre (r = 0.271), and it tends to 1.4763 as h^2. So the reader's explanation (box-mean removal) is wrong: the difference is where the density is evaluated.
- I name A = 1.4763 (crunch 48.36-49.05) as the reference; this is my judgement and a second reader has been asked for. Until then every lateness is a bracket over A and B (B crunch 50.63-51.36): P0L 40.1-57.1, P0K 44.6-55.4, P0C 45.0-56.1, P0S 30.8-41.3, P2p 0.0-11.9 per cent.
- **Withdrawn** from STATUS and OPEN: the split into "initial data" and "evolution" points, and the "about 13 points of sawtooth". The own-slice reference is named (the r0 = 0.30 shell) and the other two are carried as a bracket.
- **q0175 (P0K)** closed and read (A-20261205-161116-f2ce0d8, A-20261205-161846-7176a08; figures looked at). P0K equals P0L to 3e-13 at every P0L snapshot, two builds apart (v0.6 and v0.13), so P0C's mid-time lead over P0L comes from the cubic cloud, not the build. P0K's first J <= 0 is in code (85.0, 87.5], probe tau (74.25, 75.18].
- **P2C-a** (P2p's 8-particle data on P0C's executable and deck) is entered as ONE job at priority 2 (q0183), with predictions PC1 and PC2 committed first. Its processor smoke test (A-20261205-162138-0300b77) shows SC1 holds. The 8-ppc cost on the card is uncertain (0.46-1.8 s per cycle), so the job reaches somewhere between t ~16 and ~69.

Failed: PK1 as written (refuted in favour of the cloud); CR2's 1e-6 clause (off by 5.2e-4); SC2's card clause (processor pcs/cic ratio 1.07 at 1 ppc, against 1.7 on the card); my pre-run disk estimate for the smoke test (18 GB, not under 2 GB; corrected in DISK.md).

Gates: G0 and G1 are signed. G2 is NOT PASSED: (a) not met, (b) met as written, (c) not judged, (d) not met. The second review is not asked for.

Records updated: OPEN.md, STATUS (55 lines), HANDOFF, RISKS 81/84-86, review section 28, both journals, three inbox messages acknowledged, three outbox messages to orch.

Pending run: q0183, waiting at 08:59 PST. Its output will be scratch/A-emd-pbh/<run id>/P2C; read it with a2_invariant.py --n 128 against P2p's a2x.json.

**gates_complete**

**failed**
- PK1 (P0K within 5 per cent of P0C at t=10-50) failed as written: P0K is 4-70 per cent above P0C and equal to P0L to 3e-13; refuted in favour of the cloud
- CR2's 1e-6 clause: the central particle's density from the data file is 5.2e-4 below the spline value (the substantive clause holds)
- SC2's card clause: processor pcs/cic ratio at 1 ppc is 1.07, not within 30 per cent of the card's 1.7 (SC2 holds at 8 ppc: 1.69)
- My pre-run disk estimate for the smoke test (under 2 GB) was wrong: it wrote 18 GB; corrected in DISK.md
- REPORT.md could not be written: the Write tool refused it for the lead as for the helper; the text is in fresh_reader/README.md, section Report

**next**
- q0183 (P2C-a) when it ends: nrpic-run finish, a2_invariant.py --n 128, compare with P2p at equal code time; judge PC2, and PC1 if it reached t ~62.5; update OPEN.md (c)
- Act on orch's answers: the continuum reference A (quote A alone if accepted, otherwise keep the A/B bracket) and the P2C-a continuation on the same executable from its restart files
- Condition (a) inner leg: build the approved smooth-profile bracket pair (about 1.0 card-hours left); regenerate stage/G2/STAGE_REPORT.md before any second review

**requests_to_orch**
- Accept continuum reference A = 1.4763 rho_m at the peak, or assign a second reader (outbox 20261205T162503Z__to-orch__b77-continuum-reference.md). Both 1.4763 and 1.4695 remove the box mean of psi_N; 1.4695 is the value at the cell centre. Until then latenesses are quoted as the A/B bracket
- Approve continuing P2C-a (q0183) from its own restart files on core/tracks-acf athena_gpu: two or three single jobs or one chain with keep-rst 3, about 2.2 card-hours to t=62.5 and 3.2 to t=92.5, priority 2 (outbox 20261205T163137Z__to-orch__b77-p2c-continuation.md)
- Note: no session's Write tool can create REPORT.md (decision 0012). The fresh reader's report is in stage/G2/fresh_reader/README.md, section Report; orch may copy it if the file name matters

**runs_pending**
- q0183 a-p2c-8ppc-pcs (P2C-a, priority 2, one 1-hour card job on core/tracks-acf athena_gpu): waiting in the shared queue at 08:59 PST. Output goes to /data/haiyangw/nrpic/scratch/A-emd-pbh/<run id>/P2C (about 8 GB); read by a2_invariant.py --n 128 against P2p's reader A-20261202-200859-69ca8b4



## Batch 78 (2026-12-06), A-emd-pbh:lead

**paused**: False

**summary**: A-emd-pbh, lead of batch 78 (2026-12-06, 05:53 to 06:09 PST by date). Branch track/A-emd-pbh is pushed (113c0c818). The worktree is clean.

What was established (the figures were looked at):
- q0183 (P2C-a, run A-20261205-171255-c7546e2, job 6258) is closed. The wall cut it at t = 46.99. It cost 0.63 s per cycle on the card and wrote 16.08 GB in 231 files.
- The reader A-20261206-140044-af63d85 (a2_invariant --n 128) finds no J <= 0 up to t = 45; min J there is 0.0153.
- The comparison A-20261206-140412-4eab712 uses a new script, periodic_threshold/scripts/p2c_compare.py.
  - At 8 particles per root cell, P2C-a's min J is above P2p's by 20, 49, 100 and 252 per cent at t = 10, 20, 30 and 40.
  - At equal min J, P2C-a runs behind P2p by 8.5 code units at t = 45, and the gap is still growing.
  - At 1 ppc the cubic cloud runs ahead instead: P0C leads P0K by up to 5.1.
  - So the cloud's effect on the timing changes sign between 1 and 8 ppc. No cause is named; this is RISKS 87.
- There is now one continuum reference, the peak value 1.4763 rho_m (decision 0090 item 8). The cell-centre value 1.4695 is named once in OPEN.md, as such. Latenesses against the peak value:

| Member | Late against 1.4763 |
|---|---|
| P0L | 46.7-57.1 per cent |
| P0K | 51.4-55.4 per cent |
| P0C | 51.9-56.1 per cent |
| P0S | 37.0-41.3 per cent |
| P2p | 4.8-11.9 per cent |

  These come from run A-20261205-161711-036e9f1.
- stage/G2/OPEN.md has a new section on item (c), "Item (c) after batch 78", stating what is shown and what is not about the lateness against particle count and cloud. Condition (c) stays NOT JUDGED.
- STATUS, HANDOFF, JOURNAL, RISKS (85 resolved, 86 realized, 87 new), DISK and review section 29 are written. The orchestrator's message is acknowledged and an info note was posted to it.

What failed:
- PC2 is refuted at every time point: I carried the 1-ppc sign of the cloud effect over to 8 ppc.
- PC1 was not reached.
- The right-panel title of fig_p2c_compare.png is cut off at the edge (cosmetic, not rerun).
- The first push was rejected by the remote; the retry succeeded.

Gates: G0 and G1 are signed. G2 is not passed: (a) not met, (b) met as written, (c) not judged, (d) not met.

Card-hours: 0.93 closed (q0183). q0186 requested 1.0, inside the 3.2 approved.

**gates_complete**

**failed**
- PC2 (periodic_threshold JOURNAL 2026-12-05 08:21) refuted as written: P2C-a's min J lies 20-252 per cent ABOVE P2p's at t = 10-40 (prediction: 0-35 per cent below); runs A-20261206-140044-af63d85, A-20261206-140412-4eab712
- q0183 (A-20261205-171255-c7546e2) was cut by its wall at t = 46.99, before PC1's window (52.5, 62.5]; PC1 not judged (expected and recorded)
- Cosmetic: the right-panel title of fig_p2c_compare.png is cut at the edge (recorded, not rerun)
- First git push rejected by the remote (transient); retry succeeded

**next**
- When q0186 ends: nrpic-run finish A-20261206-140611-8a7d4a7; join its snapshots with q0183's (as P0C was joined); a2_invariant --n 128; p2c_compare.py; judge PC1 as written and PC1' (first J <= 0 in (62.5, 75.0]); quote the lateness against 1.4763
- Then ask orch for the deposit_ppc = 16 variant (0089 item 4). It separates particle count from source scale and can test the level-cap candidate for the sign change.
- (a) inner leg: build the approved smooth-profile bracket pair (0056 item 3, about 1.0 card-hours left). (d)'s 8-ppc triaxial member only after q0186 fixes the cloud choice (RISKS 87).

**requests_to_orch**
- None blocking. For information only (outbox 20261206T140855Z b78-p2c-read-and-continued): PC2 refuted, cloud effect changes sign between 1 and 8 ppc, q0186 entered under 0090 item 8 (one job, ~1 card-hour, ~10 GB). The Delta list's cubic members at 8+ ppc wait until q0186 is read.

**runs_pending**
- q0186 a-p2c-cont = run A-20261206-140611-8a7d4a7, Slurm job 6308 (PENDING at 06:09 PST). It continues P2C-a from scratch/A-emd-pbh/A-20261205-171255-c7546e2/P2C/rst/peak.00010.rst on scratch/core/exe/core_tracks-acf/athena_gpu to tlim 92.5. Output goes to scratch/A-emd-pbh/A-20261206-140611-8a7d4a7/P2C_cont/. Read by the next A lead per HANDOFF.md.

