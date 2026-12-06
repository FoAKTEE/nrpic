# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-78 lead session of
2026-12-06 (13:53Z to about 14:20Z). It continued the cut chain q0182 (N/2) as q0185, closed and read q0181
(N/4), judged prediction PPC and the law L1 of scope 0h, ran the offline horizon of N/4, wrote the G3 table into
stage/G3/OPEN.md and the note section sec:g3, and posted requests A and B to the orchestrator.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3 open (decision 0082): t_c of the 0.56 member on mesh A against N.
   37.96 of 80 G3 card-hours used; q0182 (about 2.5) and q0185 (about 0.2) not yet closed.
2. Table: N/8 t_c 278.61 M; N/4 t_c 300.54 M (t_H 310.0); N/2 no collapse to 783 M (PARTIAL); N none to 600 M
   (two seeds). L1 REFUTED (needs t_c(N/4) >= 385.8 M). Scope 0i states it.
3. Decision 0090 item 9: G3 goes to review when q0182 is read. Still lacking: N/2 to 800 M, the G3 harness files
   (CHECKLIST/EVIDENCE/STAGE_REPORT), an independent check (stage/G3/OPEN.md, "What the package still lacks").

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Card runs of this owner (shared queue)

- q0185 G3A-56-N2-cont: `--cmd tracks/C-sidm/longruns/scripts/continue_chain.sh C-20261205-162440-7a2af1e 4`,
  dispatched as job 6307 (pending at 14:09Z). Continues run C-20261205-162440-7a2af1e (deck
  `longruns/inputs/G3A_tmb01_Z0p5600_N500k_s1_kin.athinput`, release card build core-v0.10) from cc.00081.rst
  (783.19 M) to tlim 800 M: one segment (261.6 M per 50-min segment measured). Prediction CONT82 (JOURNAL
  13:54Z): STATUS DONE, no found search in 783-800 M. Output: scratch/C-sidm/C-20261205-162440-7a2af1e/.
- q0182 is marked done in the queue (its chain was cut by MAX_SEGMENTS=3, not failed); q0181 done and closed.
- What reads q0185 when it ends: `ionice -c2 -n7 nice harness/bin/nrpic-run finish C-20261205-162440-7a2af1e`
  (20 min or more), then the two readers as in runs C-20261206-140312-6d89973 and -140330-242cde1 with the label
  `G3A-56-N2` instead of `G3A-56-N2-PARTIAL`; judge CONT82, PPC.2 and L1's third clause; if it collapsed, the
  offline horizon at t_H + 100 (`offline_grid.sh ... 32 "32 32n65"`, restart times by
  `python3 scratch/C-sidm/tmp/rst_times.py <rundir>`); then set common.RUNS["g3_read"] in
  `note/scripts/common.py` to the new reader run, rerun `fig_g3_ppc.py` registered with `--package
  tracks/C-sidm/note` (commit the note first), copy figures/ and tables/ outputs into note/, recompile, read pages.

## Local runs

- None running. This session's: readers C-20261206-140312-6d89973 (g3a_read), -140330-242cde1 (cd_read);
  offline horizon -140233-9bfe1fb and figure -140940-cbc1c53; note figure -140638-d24e24b (superseded, its table
  overflowed) and -140704-d2e4349 (in note/).

## Key files of this session

- JOURNAL 2026-12-06 entries 13:54Z (CONT82), 13:56Z (OF56N4, CD4, FL4), 14:04Z (PPC outcomes), 14:09Z (OF56N4),
  session entry. scope/SCOPE_G3.md 0i. stage/G3/OPEN.md (table, lacks). stage/REVIEW-wave3.md section 28.
  RISKS 42 (updated), 44 (new). note/main.tex sec:g3, note/scripts/fig_g3_ppc.py, note/tables/ledger_g3.tex.
- outbox 20261206T141018Z (to orch): request A (N/2 to 1000 M? its tlim falls in a second compression), request B
  (independent check of the table; harness files for G3 or OPEN.md alone).

## Next, in order

1. q0185 ends: the reading above; update the table in stage/G3/OPEN.md and the note.
2. Answers to requests A and B; then `harness/bin/nrpic-stage collect C-sidm G3`, fill CHECKLIST with evidence,
   `verify`, `report` (no file named REPORT.md).
3. B1(c) (S9) waits for core's conservative filter. G2 leftovers (bracket-leg constraint figure, schem_ladder
   labels, OPEN.md 'runs').

## Traps

- The filter ratio swings by up to 1 after a collapse; read it before t_c - 10 M (cd_read.py prints both).
- Never edit a shell script while a registered run executes it; commit the note before a `--package` run.
- A shell `tail -1 $f` with an empty $f waits on stdin and hangs the call: test the variable first.
- Restart file numbers drift from t/10; read times with rst_times.py. A found search writes `ah_found_a0_0 =
  true` into later restart files; offline_grid.sh clears it.
- Journal times from `date -u` when writing (one header of this session was first estimated, then corrected).
  Commit with explicit paths. nrpic-run and the continuation wrapper commit manifests themselves. Never kill by
  pattern. At most 6 cores (load about 45 at 13:56Z). Temporary files in scratch/C-sidm/tmp/.
