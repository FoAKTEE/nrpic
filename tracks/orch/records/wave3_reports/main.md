# Reports of the wave-3 burst of 2026-11-20 of main


## main:errata

{
 "status": "done",
 "established": [
  "(a) coord/BRIEF_ERRATA.md now holds 136 rows from the kb brief check, taken from the eleven ERRATA_ROWS.md files on kb/brief-check at 476a1763. They are in the file's format and its sections: 1.15-1.35 wrong or incomplete, 2.13-2.105 imprecise or relabelled, 3.9-3.19 answered, 4.7-4.10 superseded, plus 7 source-defect rows in section 5. Each row keeps the package's locators and its provisional id, and its owner is 'kb brief check (<package>)'.",
  "Duplicates: when two packages wrote a row for the same statement, the two rows are merged into one that carries the locators of both. This happened 11 times: s31.2+s33.1, s31.8+s33.6, nov.1+s5_s6.1 (line 434), nov.4+s5_s6.5 and nov.5+s5_s6.6 (line 410), nov.9+s5_s6.16, nov.10+s5_s6.14 (line 437; the two packages gave different verdict classes, which the row records), s5_s6.2+s78.4, s38.6+nov.2 (lines 235 and 1749), s5_s6.15+s31.13 (lines 512 and 1748), s7.20+s78.8 (Q20). The summary rows s33.15 and s35.13 are dropped because the new count section replaces them. Rows the file already had (1.4, 1.5, 1.7, 1.8, 1.14, 3.7, 4.2, 4.3) are not repeated. The merge script checked that all 142 package rows were read (13 dropped, 11 merged) and that every row has 6 columns.",
  "New section 7 of BRIEF_ERRATA gives the counts per brief section: 620 statements in all, 366 CONFIRMED, 221 CONFIRMED (precision), 32 CORRECTED, 0 NOT FOUND, and 1 ANSWERED (s31_32 #61). The split by section is a count of the verdict column of every CHECK.md table. It matches all eleven package tallies, which the registered kb runs listed per row had checked. Section 7 also records the status of the open questions: Q1-Q26 have 0 answered, 16 partly answered and 10 open; U1-U12 have 4 partly answered, 6 open and 2 not searched.",
  "Row 1.5 is amended at package s311's request: one passage of a few hundred GM/c^3 holds for starts within 5 r_t (track/F-hills:tracks/F-hills/novelty/scope/SCOPE.md:93-97).",
  "(b) coord/FRONTIER.md is new. It lists, per track A-F and for core, the papers the survey did not cite, each with one plan line taken from s39_frontier/FRONTIER.md. Only 2611.23627 (2026-11-17) is dated after the survey; the others came out before it and were missed. Papers from other packages are added where they bear on a plan: 2607.09326 and 2606.16879 for A and B, 1903.01490 for D.",
  "FRONTIER.md also gives the novelty verdicts with their limits: S5 open; S7 open, but its premise on line 434 is out of date; the S4 null test partly done (abs(k) <= 5.0e-4 from an NR lattice); binary black holes in particle dark matter done in broad form by 2611.12831; Track F's claim on line 273 still holds; no 3D GR kinetic SIDM collapse found; S8 checked with one query only. Its third part lists the 16 open questions of section 7 and the 4 candidates of section 8 that are partly answered, each with what remains open and locators.",
  "(c) Six messages of type info were posted from main with harness/bin/nrpic-ctx post, one each to A-emd-pbh, B-emd-gw, C-sidm, D-bh-dress, E-stoch-inf and F-hills. They are tracks/orch/outbox/20261120T221329Z__to-<ID>__brief-check-and-frontier.md, and each lists the errata rows, frontier papers and package requests that concern that track. Every errata row number cited in them was checked against the file.",
  "(d) coord/digests/2026-W47.md covers each owner (orch, core, kb, A-F): the gate, what waves 2, 2b and 3a established, what failed, what is open, and the card-hours from harness/bin/nrpic-run -C wt/<ID> budget (read 22:15Z). It adds the commit counts and request and audit counts from nrpic-ctx digest --week 2026-W47 (stdout only), the card queue of 22:19Z, and the sessions that left no report: 15 of the 54 the plans name.",
  "Everything was committed path-limited on main and pushed; the pre-commit hook passed. The pause flag was checked repeatedly and was never set. No simulation was run and no card job was submitted."
 ],
 "files": [
  "/data/haiyangw/nrpic/coord/BRIEF_ERRATA.md",
  "/data/haiyangw/nrpic/coord/FRONTIER.md",
  "/data/haiyangw/nrpic/coord/digests/2026-W47.md",
  "/data/haiyangw/nrpic/tracks/orch/outbox/20261120T221329Z__to-A-emd-pbh__brief-check-and-frontier.md",
  "/data/haiyangw/nrpic/tracks/orch/outbox/20261120T221329Z__to-B-emd-gw__brief-check-and-frontier.md",
  "/data/haiyangw/nrpic/tracks/orch/outbox/20261120T221329Z__to-C-sidm__brief-check-and-frontier.md",
  "/data/haiyangw/nrpic/tracks/orch/outbox/20261120T221329Z__to-D-bh-dress__brief-check-and-frontier.md",
  "/data/haiyangw/nrpic/tracks/orch/outbox/20261120T221329Z__to-E-stoch-inf__brief-check-and-frontier.md",
  "/data/haiyangw/nrpic/tracks/orch/outbox/20261120T221329Z__to-F-hills__brief-check-and-frontier.md",
  "/data/haiyangw/nrpic/scratch/orch/tmp/errata_merge.py (untracked helper: builds and merges the errata rows)",
  "/data/haiyangw/nrpic/scratch/orch/tmp/errata_tally.py (untracked helper: counts per brief section)",
  "/data/haiyangw/nrpic/scratch/orch/tmp/errata_splice.py (untracked helper)",
  "/data/haiyangw/nrpic/scratch/orch/tmp/report_short.py (untracked helper: digest of the session reports)"
 ],
 "commits": [
  "2007df6c Errata: 136 rows of the kb brief check (eleven packages, duplicates merged) and counts per brief section; FRONTIER.md: papers per track, novelty verdicts, open questions partly answered",
  "e043f0c3 Errata row 1.5: one passage of a few hundred GM/c^3 holds for starts within 5 r_t (Track F's SCOPE.md:93-97, request of package s311)",
  "8ade611c orch(ctx): info to A-emd-pbh: brief-check-and-frontier",
  "6bac99a5 orch(ctx): info to B-emd-gw: brief-check-and-frontier",
  "dadb888b orch(ctx): info to C-sidm: brief-check-and-frontier",
  "49ea6c47 orch(ctx): info to D-bh-dress: brief-check-and-frontier",
  "ea008bd4 orch(ctx): info to E-stoch-inf: brief-check-and-frontier",
  "c7e7db3b orch(ctx): info to F-hills: brief-check-and-frontier",
  "e9f1174f Digest 2026-W47: gates, what waves 2, 2b and 3a established per owner, failures, open items, card-hours per owner (nrpic-run budget)"
 ],
 "failed_or_open": [
  "The per-section counts and the row merge come from read-only scripts kept in scratch/orch/tmp, not from a registered run. nrpic-run submit refuses owner orch, and tracks/orch/runs/ is outside this task's write scope. The package totals themselves were verified by the kb runs named in section 7.",
  "No second agent has reviewed the brief-check verdicts; the s310 and s31_32 reports say so. On line 437 the novelty and s5_s6 packages gave different verdict classes. The merged row 3.17 records both and the fact that their substance agrees; it was not settled by a reviewer.",
  "Rows of kb/brief-check are on main only as errata text. kb/brief-check is not merged into kb/main, and the sources it fetched are not ingested in the kb database.",
  "The brief and the charter are not edited (decision 0016 item 8). The novelty package asked to narrow the binary-in-particle-dark-matter item of line 1749 and to restate S7 without the premise of line 434. These are recorded in errata rows 3.14, 1.32 and 3.17; a change to the charter is an orchestrator decision not taken here.",
  "The digest relies on STATUS files that, for core, A and B, were last written on 2026-11-15. Fifteen planned sessions of waves 2b and 3a left no report, so their work is named only where READY files or commits show it. Wave 3 is still running, so the digest's wave-3 lines describe a moving state (for example, the seven wave-2 branches merged into core/nrpic at 14:04-14:05 PST, with no core-v0.4 tag yet).",
  "No messages went to core or kb, since neither is a track. The core item (2611.23627, a refinement criterion in AthenaK) and kb's ingest and claims requests are only in FRONTIER.md and in this report.",
  "coord/BOARD.md was not regenerated after the six posts."
 ],
 "requests": [
  "To orch (harness): add two lines to the help of nrpic-fetch-arxiv --inspire-query. INSPIRE ignores refersto:arxiv:<id> and returns unfiltered records, so use refersto:recid:<n>. A --size above 25 still stores only 25 hits. (Requests of packages s34_36, s37_38 and s7_s8.)",
  "To the kb lead: have a second agent review the eleven CHECK.md files, starting with the corrected rows. Merge kb/brief-check into kb/main. Ingest the sources the packages fetched (2403.03470, 2009.08968, 2404.07659, 2406.11417, 2606.26532, 2607.09285, 2508.13294, 2607.09326, 2606.16879, 2306.17774, 1007.0184, 2402.17530) and the plan-relevant frontier papers. Enter the seven new source-defect rows of BRIEF_ERRATA section 5 in the claims layer.",
  "To orch: decide whether to amend the charter, narrowing the binary-in-dark-matter novelty item and restating S7 (errata 3.14, 1.32, 3.17), and whether to close item 6 of brief section 15 (errata 3.19).",
  "To orch: regenerate coord/BOARD.md (nrpic-ctx board --write) so that it shows the six new messages."
 ]
}

## main:harness

{
 "status": "partial",
 "established": [
  "(a) nrpic-doctor --all at 22:14Z: the git row passed in all nine worktrees. The hook is installed through core.hooksPath in the common .git/config, and it refused a 6 MB file and a fake secret. The installed hook showed nothing that needed fixing.",
  "(a) At 22:30Z the git row failed everywhere, but only because agents had uncommitted work: the brief's row also asks for a clean tree. The row now prints the hook's verdict even when the tree is dirty.",
  "(a) The kb row failed in all nine worktrees because `kb status` timed out. It counts rows of the kb writer's working database during kb's ingest, and took more than 400 s (other sessions' `kb status` calls ran 11 to 13 minutes). With --all the row now runs kb status once per distinct kb/ tree, with a 180 s limit.",
  "(a) harness/RULES.md updated for wave 3: the pause-flag check in 'Every session'; a new section 'Pause flag and nrpic-usage' (probe, show, watch, resume, plus --cycle and --launch-max); the hook installed on 2026-11-20 and what it does not see; CLAUDE.md's escape rule; waivers; orch runs; --wait; batch restarts and cold dumps; test counts.",
  "(b) nrpic-stage verify reads coord/WAIVERS.md as committed on main, from any worktree through git; a working-tree copy does not count. Each line is a run id followed by the reason (plain, list item, table cell or backticks). The run's manifest-check failures go under runs-waived with the reason. New library helpers: H.parse_waivers and H.waivers. Test: test_nrpic_stage.py 50/50 (a registered run whose output changed after finish fails; an uncommitted waiver does not count; the committed and merged waiver does; line formats).",
  "(c) nrpic-run submit now works for owner orch from the main checkout. The manifest goes to tracks/orch/runs/<run_id>/ on main and the output to scratch/orch/<run_id>/. The clean check is the --package one: code roots, packages and inputs must be clean, while coord/, CLAUDE.md and other agents' files are recorded in the manifest. The manifest is committed path-limited and waits while index.lock exists. Without a row in decision 0006, orch gets no card-hours and six cores (0019 item 7). lint --all lists orch. Test: a run registered while another writer held index.lock for 7 s, with another agent's staged, modified and untracked files left untouched; harness/ changes, a card run and seven cores are refused.",
  "(d) nrpic-usage is now a class Usage(root, service, clock, sleep) behind the same command line, with no root option. test_nrpic_usage.py 25/25 replays the recorded rate_limit_event of 2026-11-19 (and parses the full probe.jsonl) with a simulated clock and a scratch root. It never reaches the service and checks that the live locks/PAUSE is unchanged. Covered: watch writes PAUSE at 95 per cent of the weekly and of the five-hour window; resume does not probe before the reset and then removes the flag; a second window holds the flag; --cycle runs two pauses and resumes by itself. Figure: coord/digests/usage-selftest.png (inspected).",
  "(d) Defect found by the test and fixed. resume lifted the flag only when every window was below --near, so with the orchestrator's 'resume --near 60' a five-hour pause would have held every agent until the weekly reset whenever the weekly window stood between 60 and 95 per cent. Now the tripped window must be below --near and every other window below --launch-max (90, decision 0018). Six probes without a reading now write the flag with window 'unknown' (decision 0018) instead of exiting without a flag. New option: watch --cycle.",
  "(e) New read-only tool harness/tests/hook_watch.py. Sweep at 22:26Z: 370 commits (30 merges) on the owner branches since the installation at 21:57Z, and the hook refuses none of them, so there were no bypasses and no gaps. The words 'pre-commit' and 'no-verify' appear only in merge notes, and not in any uncommitted worktree file.",
  "Two requests to the harness answered. C-sidm lead-core-share: new `nrpic-run submit --wait SECONDS`, which waits for the owner's cores instead of refusing (tested: waited 30 s behind a run holding 15 of 16 cores). E-stoch-inf harness note: two lines in RULES.md on batch restarts and cold dumps.",
  "Open item from wave 2b closed: nrpic-run finish, stop, status, lint, the live check and the card-hour count now treat hand registrations that copied the schema as hand-written (manifest_view 'hand'). Test: test_nrpic_run.py 73/73.",
  "Paused at 22:34Z: locks/PAUSE appeared (five-hour window at 97 per cent, reset 02:50Z). Background tasks stopped, finished work committed and pushed, and the stopping point recorded in coord/digests/harness-wave-3.md."
 ],
 "files": [
  "/data/haiyangw/nrpic/harness/bin/nrpic-stage",
  "/data/haiyangw/nrpic/harness/lib/nrpic_harness.py",
  "/data/haiyangw/nrpic/harness/bin/nrpic-run",
  "/data/haiyangw/nrpic/harness/bin/nrpic-usage",
  "/data/haiyangw/nrpic/harness/bin/nrpic-doctor",
  "/data/haiyangw/nrpic/harness/RULES.md",
  "/data/haiyangw/nrpic/harness/tests/test_nrpic_stage.py",
  "/data/haiyangw/nrpic/harness/tests/test_nrpic_run.py",
  "/data/haiyangw/nrpic/harness/tests/test_nrpic_usage.py",
  "/data/haiyangw/nrpic/harness/tests/usage_selftest_fig.py",
  "/data/haiyangw/nrpic/harness/tests/hook_watch.py",
  "/data/haiyangw/nrpic/harness/tests/run-runs-config-tests",
  "/data/haiyangw/nrpic/coord/digests/harness-wave-3.md",
  "/data/haiyangw/nrpic/coord/digests/usage-selftest.png",
  "/data/haiyangw/nrpic/coord/digests/usage-selftest.pdf",
  "/data/haiyangw/nrpic/scratch/harness/hook-watch/",
  "/data/haiyangw/nrpic/scratch/harness/requests/msgs-since-wave2b.json",
  "/data/haiyangw/nrpic/scratch/harness/requests/dump_msgs.py",
  "/data/haiyangw/nrpic/scratch/harness/logs/doctor-all-wave3-20261120T2201Z.txt"
 ],
 "commits": [
  "927da628 harness: nrpic-stage reads main's coord/WAIVERS.md (0019 item 6); nrpic-run registers orch's runs on main beside other agents",
  "8e3e9bc4 harness: nrpic-usage self-test with recorded streams and a simulated clock; resume no longer held by a window that did not trip",
  "f19ea173 harness: nrpic-run submit --wait SECONDS: a local run waits for the owner's cores instead of being refused",
  "fd87e7ef harness: nrpic-run finish, stop, status, lint read hand registrations that copied the schema as hand-written",
  "0be74bb1 harness: RULES.md for wave 3 (hook installed, escape rule, pause flag, nrpic-usage, waivers, orch runs, --wait); hook watch; doctor kb row once per kb tree",
  "3d53ae8e Digest of the wave-3 harness (paused at 22:34Z by locks/PAUSE); RULES.md: batch restarts and cold dumps (E's note)"
 ],
 "failed_or_open": [
  "paused: locks/PAUSE appeared at 22:34Z (five-hour window 97 per cent, reset 02:50Z), so the work stopped there. Everything finished is committed and pushed; coord/digests/harness-wave-3.md says where to restart.",
  "(f) not done: coord/BOARD.md (python3 -I harness/bin/nrpic-ctx board --write) and coord/REQUESTS.md. 47 messages arrived since the last state of 2026-11-19T14:35Z, 22 of them requests or proposals; they are listed in scratch/harness/requests/msgs-since-wave2b.json (scratch/harness/requests/dump_msgs.py).",
  "(e) only one hourly sweep was made (22:26Z, clean). The hourly loop was stopped at the pause. Next sweep: python3 -I harness/tests/hook_watch.py --json scratch/harness/hook-watch/<UTC>.json",
  "(b) the live check of the waiver on B's G1 package (nrpic-stage verify B-emd-gw G1 --no-rerun, with checksums) was stopped at the pause after more than 7 minutes. The waiver itself is tested in the scratch repository only.",
  "The full harness/tests/run-runs-config-tests was not rerun after the changes. The changed tests were run one by one: run 73/73, stage 50/50, usage 25/25.",
  "kb row of nrpic-doctor still fails: `kb status` is too slow while kb ingests (more than 400 s). This is kb's tool, not the harness.",
  "Not started: the arXivRaw licence mode of nrpic-fetch-arxiv (kb's request arxiv-licences, low priority) and an executable per line of a batch list (core's request requests-b-card-state item 3)."
 ],
 "requests": [
  "orch: the running nrpic-usage watch (PID 1519353) and 'resume --near 60' (PID 1519444) were started before 8e3e9bc4 and still run the old code. For this pause the old resume will still lift the flag after 02:50Z, because the weekly window resets at 23:00Z. Restart them, or replace both with one 'nrpic-usage watch --cycle --threshold 95 --near 88 --near-interval 60', to get the fix: a five-hour pause is no longer held by a weekly window between 60 and 95 per cent, and six failed probes now write the flag.",
  "orch: rule on F-hills wave2-run-dirs-unchecksummed. If accepted, add three lines to coord/WAIVERS.md: F-20261115-173719-923135a, F-20261115-181805-f9c3473, F-20261115-182100-613c9c6 (outputs moved into the run directories after finish). nrpic-stage verify now reads the file.",
  "orch: orch may now register its own runs with harness/bin/nrpic-run submit from the main checkout. It has no card-hours and six cores until a decision gives orch a row.",
  "kb: `kb status` counts the rows of the working database kb-data/db/kb.sqlite and runs for minutes while kb ingests (more than 400 s at 22:15Z; other sessions' calls ran 11 to 13 minutes). A cheap status, for example from STATE.json or the snapshot, would make it usable as a health check for the doctor and the sessions.",
  "next harness session after the resume: continue from coord/digests/harness-wave-3.md, section 'Not done': (f) board and requests, hourly hook_watch sweeps, the live B G1 verify, the full run-runs-config-tests."
 ]
}

## Batch 76 (2026-12-04), core:clerk-v0.14

**status**: done

**established**
- Precondition held. The first line of tracks/core/RELEASE-v0.14.md on core/nrpic is the single word RELEASED, and the release commit it names is 1dd5d86ce (the merge of core/sf-mpi into core/nrpic; athenak/src tree 69166a4d). The tag core-v0.14 did not exist before this session.
- The branch head differs from the release commit only in records and run scripts. `git diff 1dd5d86ce origin/core/nrpic -- athenak/src python/nrpic` is empty: the head dba5596db holds core's batch-76 records and core/delta-port, which core's lead merged at 819e88b98. So main merged the head of core/nrpic, as the task allows.
- The merge into main had no conflict. Main's head 03a5ef034 was the merge base, so `git merge --no-ff --no-edit core/nrpic` gave merge commit 351732231. After it, HEAD:athenak/src is 69166a4d, the same tree as the release commit.
- Tag core-v0.14 is pushed: an annotated tag (e2a8d889) on 1dd5d86ce, the release commit and not the branch head, with the message 'core-v0.14: the scalar field and its stochastic module on several MPI ranks (slice, kicks at noise levels 0 and 1, tensor sector, two draws, two to four fields; <scalar_field> box_sums = legacy | ordered)'. `git ls-remote` shows the tag peeled to 1dd5d86ce and main at 66a440d3b.
- Both release builds were made from the merged main with JOBS=3 each and finished with EXIT 0. The card build .work/build_gpu_v14 took 1087 s (log .work/build_gpu_v14.log) and the processor build .work/build_cpu_v14 took 329 s (log .work/build_cpu_v14.log). Both executables exist in src/athena. The background wrapper reported exit 1 only because of a misused `tail` at its end, not because of either build.
- Three interface texts were copied to coord/INTERFACES/ (commit a4df1537c): sf_mpi.md (new), run_scripts.md (new) and mpi.md (section 7.1 added). rng.md was deliberately not copied: coord's copy is newer, since it holds the v0.13 dof 256-261 rows that core's copy lacks. Drafts, journals and REQUESTS triage files were left out.
- CLAUDE.md has one new row for core-v0.14 after the core-v0.13 row; the row is 1487 characters (with the newline, 1488 bytes; at most 1500 allowed). It covers which parts run on several MPI ranks, box_sums = legacy | ordered with ordered giving one rank's bytes on 2, 4 and 8 ranks, what still stops, that on one rank nothing acts without an option while on several ranks a <scalar_field> deck that stopped now runs, the tests by run id, card check q0176 job 6177, the published executables including athena_gpu_mpi, and what is not done.
- The Machine section of CLAUDE.md now names .work/build_{gpu,cpu}_v14 and core_nrpic_v14 (with athena_gpu_mpi) as newest, keeping v13 and older in the list. The HANDOFF-DELTA pointer and the QUEUE CAP bullet are untouched, and CLAUDE.md is 226 lines (limit 227). harness/env/machines/anta.sh now sets NRPIC_GPU_EXE and NRPIC_CPU_EXE to the v14 builds, with v13 kept in the comment (commit fbf547b63).
- The anta.sh and CLAUDE.md changes were committed only after both builds returned EXIT 0. The machine file was held back while the builds ran, because main-checkout sessions read it.
- The release was announced to all with harness/bin/nrpic-ctx post (type info): tracks/orch/outbox/20261204T141748Z__to-all__release-core-v0.14.md, commit 66a440d3b. It gives the release and tag, the changes without an option, the box_sums option with the READY path, the stops, tests and not-done items, a note that the delta-port run scripts are not part of what the release tested, the executables, and what tracks must do (nrpic-ctx sync).
- All commits were path-limited and pushed; main and origin/main agree, and the working tree is clean. The pause flag was absent at every check, and no card or simulation was used.

**files**
- /data/haiyangw/nrpic/CLAUDE.md
- /data/haiyangw/nrpic/harness/env/machines/anta.sh
- /data/haiyangw/nrpic/coord/INTERFACES/sf_mpi.md
- /data/haiyangw/nrpic/coord/INTERFACES/run_scripts.md
- /data/haiyangw/nrpic/coord/INTERFACES/mpi.md
- /data/haiyangw/nrpic/tracks/orch/outbox/20261204T141748Z__to-all__release-core-v0.14.md
- /data/haiyangw/nrpic/.work/build_gpu_v14/src/athena
- /data/haiyangw/nrpic/.work/build_cpu_v14/src/athena
- /data/haiyangw/nrpic/.work/build_gpu_v14.log
- /data/haiyangw/nrpic/.work/build_cpu_v14.log

**commits**
- 351732231 Merge branch 'core/nrpic' (head dba5596db; release commit 1dd5d86ce inside it)
- tag core-v0.14 (annotated e2a8d889) on 1dd5d86ce
- a4df1537c Interfaces of release core-v0.14 copied to coord/INTERFACES/ (sf_mpi, run_scripts new; mpi section 7.1)
- fbf547b63 CLAUDE.md and the machine file name release core-v0.14 (row, v14 builds, core_nrpic_v14)
- 66a440d3b orch(ctx): info to all: release-core-v0.14

**failed_or_open**
- No smoke run of the new release executables. As in earlier clerk rounds, they were only built and checked for EXIT 0 and existence; their byte identity with core's v14rc builds was not compared.
- The run scripts of core/delta-port reached main with this merge but are not part of what the release tested. The announcement and the CLAUDE.md row both say so.
- coord/INTERFACES/rng.md is newer than tracks/core/interfaces/rng.md, which lacks the v0.13 section 6.2 text on dof 256-261. Core should fold that text back into its own copy; this is the same open item as decision 0084 item 4.
- Temporary files remain under scratch/harness/ (tmp_changelog.md, tmp_main_side.txt, tmp_core_side.txt, and tmp/ with row_v14.txt, anta.sh.v14, announce_v14.md). They are untracked and harmless.

**requests**
- Orchestrator: write the ruling or decision that records that release core-v0.14 is on main (tag on 1dd5d86ce, merge 351732231), as decision 0084 did for v0.13, if wanted.
- Core: fold the v0.13 rng.md section 6.2 rows (dof 256-261 and the second-draw paragraph) from coord/INTERFACES/rng.md back into tracks/core/interfaces/rng.md, so the next clerk can copy it without losing text.

