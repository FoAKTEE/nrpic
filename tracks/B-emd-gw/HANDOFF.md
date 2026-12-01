# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 46, wave 3, 2026-12-01
04:33 to about 05:50 PST). Rewritten every session.

State in three lines: G0, G1, G2 signed. G3 open: scope amended (scope/SCOPE_G3.md section 13,
A1-A11, A11 new this session); step 0 done on processors; step 1: S-a, S-c, S-b closed and read (A2 judged:
eta moves R_rel by <= 0.002); L1' running; M8 queued (q0127). G3-4b read; other criteria open.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-queue list | grep B-emd-gw && harness/bin/nrpic-run status | grep -E "running|submitted"`

Files to read first: `STATUS.md`; `g3/step01/JOURNAL.md` (every prediction and outcome of this
session, in order); `scope/SCOPE_G3.md` section 13 (A2 the shift leg, A3 + A11 the references,
A5 significance); `stage/REVIEW-wave3.md` section "Batch 46".

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Queued and running at the end of the session

| What | How it is read |
|---|---|
| q0118 S-a, q0119 S-c, q0120 S-b | DONE, closed and read this session (B-20261201-133735-2a562a1, -134455-b3b4cef) |
| q0121 L1': 0.014, volume lapse, eta 1; run B-20261201-123638-e75338d, job 5994. Lapse leg covered by 0054 item 5 (ruling 0057 item 2); partner gd1 B-20261124-210431-6bf48af (same particles B-20261121-211707-d795743) | same |
| L1' closed | `nrpic-run submit --kind scouting --gate G3 --package tracks/B-emd-gw/g3/step01 --launcher local --cores 2 -- env OMP_NUM_THREADS=1 python3 tracks/B-emd-gw/g3/step01/scripts/read_step1.py step1 '$NRPIC_RUN_DIR' --np 2` (DIRS in the script already point at these runs' bin/); then `... read_step1.py n6 ...` for the driver pair (gd1, S-a). Judge against g3/step01/JOURNAL.md 04:40 (A2, L2, L3, side reading) and 05:21 (S-a alone). Look at step1.png |
| q0127 M8: 0.014, 256^3, 8 ppc, chain, v0.9 card build, --gpu-hours 20, priority 2 (waiting at session end) | finish when the chain is DONE; K1-K3 (population/JOURNAL 2026-11-27 19:02), G3-2 and E2' (population/JOURNAL 2026-12-01 04:39). Disk about 0.64 TB |
| B-20261201-124121-61d2b30: 0.028 initial data 128^3, 8 ppc (one core, setsid, started 04:41 PST, 4-8 h) | `tail $S/B-20261201-124121-61d2b30/run.log`; finish (the wrapper commits the finish itself if it ends cleanly); J1-J4 (g3/step01/JOURNAL.md 04:40); then queue A2 (step 2) with priority 2: deck as q0107 with these files |

Card-hours this session: 0.61 used (S-a, S-c, S-b); L1' about 0.2 running; M8 8-16 queued.

## What is established this session (registered; numbers with their runs)

- RE-R passes (2e-15, B-20261201-124722-8226f3c). N6: early band power second order
  (B-20261201-124340-b919c7c).
- R^{N,wave} (per mode, Newtonian source sequence through the matter-era tensor equation):
  -0.208, +0.013, -0.002, -0.035, -0.004, +0.164, +0.050 at a = 4, 8, 16, 25, 32, 49, 66
  (B-20261201-124716-b4fcace). The GR zero-shift pair follows it at a = 4-16 within 0.011
  (B-20261201-130237-fcf6527). The batch-45 constant-source estimate (+0.158 at a = 16) is
  withdrawn (shell approximation). The GR excess at a = 49 (+0.179, batch 45, shifts mixed) is
  matched by +0.164: a propagation effect present with Newtonian sources.
- 256^3/8 ppc data: I1-I4 hold.
- Step 1: the driver pair S-a/gd1 follows R^{N,wave} within 0.045 at a = 4-66; eta 2 against
  eta 1 changes R_rel by <= 0.0017 (A2 part 1 holds, part 2 failed); no relativistic departure is
  claimed after a = 50 (g3/step01/JOURNAL.md 05:42, 05:56).

## Decisions pending

- orch: a reader who did not write section 13 (now A1-A11) checks it before step 2 (0057 item 2);
  outbox 2026-12-01.
- Whether step 2 (A2 at 8 ppc, L1, L4, seed 2) is still worth its 3-5 card-h if step 1 shows
  |Delta R| below the gauge spread everywhere (A10's last item; R37).

Traps:
- Clock: this session labelled four journal entries 1-7 minutes later than the clock before reading
  `date`; each was corrected in place (commit times are the record). Read `date` first.
- Local runs: start long ones with `setsid nohup harness/bin/nrpic-run submit ... &`; the wrapper
  commits its own finish manifest. Never let an analysis write into the worktree (0057 item 4):
  read_step1.py and newton_wave.py write only into `$NRPIC_RUN_DIR`.
- A git commit can fail on `index.lock` while another session's nrpic-run commits; wait and retry.
- Raw-band R_rel only between members in the same shift gauge (A11, R38).
- Pick dumps by header time (read_step1.py does); history rows are every 0.5 in t.
- Production card runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#13`.
- Card runs only via `harness/bin/nrpic-queue add`; at most 6 cores.
