# 0092 The system volume is full: the usage guard is down, no round starts; the dispatcher is stopped

Status: ACCEPTED · 2026-12-09 (04:58 PST) · orchestrator (decision 0017)

The allotments stand.

1. What happened. Between 2026-12-06 07:00 PST (the end of batch 78, decision 0091) and
   2026-12-09 04:56 PST no session of this program ran. At 04:56 PST on 2026-12-09 the
   usage watcher (`harness/bin/nrpic-usage watch`, the guard of the user's rule "pause at
   95 per cent of the weekly usage") ended with exit status 1: the system volume `/`
   (1.8 TB; it holds `/tmp` and `/home`) has 0 bytes free for users. Its last reading,
   at 04:56 PST: 40 per cent of the week on the account whose window ends Thursday
   2026-12-10 14:00 PST (the readings of 2026-12-06 were of another account; the session
   is back on the first).

2. Consequences, in force until the volume has room again and the watcher runs:
   NO workflow and NO session of this program is started (the guard must run beside every
   workflow); nothing of this program is running or queued (173 entries done, none waiting,
   no job in Slurm); every worktree is clean and pushed. A shell command of the
   orchestrator can no longer return its output through the temporary directory: state is
   read by writing it to a file under `scratch/orch/tmp/` on `/data`.

3. Nothing is deleted by this program to make room (the user's rule). For the user's
   decision, what this login holds on that volume: 45.2 GB in `/tmp` (186220 files; among
   them `/tmp/claude-1000/blp_gpu_outputs` 2.2 GB, 59 files `/tmp/jl_*.ptx` 2.5 GB,
   `/tmp/trx/rstres.npy` 0.5 GB, `/tmp/w3-article/article_read_aloud.wav` 0.4 GB; none of
   these is this program's) and 19 GB in `~/.claude` (5 GB of it this program's session
   records; this session's own task outputs in `/tmp` are 14 MB). Other logins hold the
   rest of the 1.7 TB.

4. The dispatcher of the shared queue is stopped (`harness/bin/nrpic-queue stop`): `/data`
   has 2015 GiB free, below the 3000 GiB of decision 0090 item 12. It is started again by
   the orchestrator with the start line `nrpic-queue status` prints, when `/data` is
   above 3000 GiB.

5. The queue alert of 2026-12-07 12:21 to 14:19 UTC: up to 22 jobs of the account were in
   Slurm, all of them the user's own (none of this program's entries); the cap keeper
   reported and cancelled nothing, as decision 0037 item 6 says. No action.

6. When the volume has room: restart the watcher and the resume timer first
   (`coord/RUNBOOK.md`), then the round of decision 0091 item 11 (release core-v0.15; the
   checks owed to Track D; the second readers; the leads that read q0185 and q0186).

7. What else the full volume blocks on the orchestrator's side, so that a successor knows:
   its task list and its memory notes live on that volume and cannot be written (this file
   and `HANDOFF-DELTA.md` carry the state instead); the Drive copy of
   `coord/PLAN-cluster-stochastic-inflation.md` is the version of 2026-12-05 (the
   connector's session expired on 2026-12-06), the newer one is on `main`: re-sync it when
   the connector answers again. The watcher's command line:
   `python3 -u harness/bin/nrpic-usage watch --threshold 95 --five-hour-threshold 80
   --interval 600 --near 88 --near-interval 600`; the resume timer (`nrpic-usage resume
   --near 60`) was still running at 04:57 PST.
