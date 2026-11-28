# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 42, wave 3, 2026-11-28
10:25 to about 11:15 PST). Rewritten every session.

State in three lines: G0, G1 and G2 are signed (G2 pass with reservations, coord/GATES.md
2026-11-28, decision 0051). The G3 scope is written (scope/SCOPE_G3.md) and awaits an independent
review (outbox 20261128T185849Z); nothing of the production set may be queued before it.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-run status | grep -E "running|submitted"`

Files to read first: `STATUS.md`; `scope/SCOPE_G3.md` (whole; items 7, 9, 10 are the plan);
`population/JOURNAL.md` entries 2026-11-28 10:30 (predictions W5c, C1, C2), 10:33 (C1, C2), 10:40
(prediction L0), 10:58 (W5c), 11:00 (L0 restart); `stage/REVIEW-wave3.md` section "Batch 42";
`coord/DECISIONS/0051-*.md` item 1; `stage/G2/GATE_REVIEW.md` part 2 (P4, P5).

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Running at the end of the session (both detached; neither to be killed)

| What | How it is read |
|---|---|
| B-20261128-185816-4861ad2 L0: volume lapse (`lapse_volume = 1/3`, `lapse_harmonic = 0`) with the Gamma driver, 64^3, 8 ppc, sigma1 = 0.014, threaded v0.9 build, five threads, to t = 21.916; started 18:58 UTC. Pace at five threads about 11 s per cycle (cycle 16 at 19:01 UTC), 794 cycles: expect the end near 21:30 UTC (13:30 PST) | `tail $S/B-20261128-185816-4861ad2/athena.log`; when run.log has `# exit=`: `harness/bin/nrpic-run finish <id>` if not finished; judge L0 (exit 0, no pop.guard.txt, t = 21.916) and L0b (<alpha>_V against a at t = 8; minimum lapse at t = 21 against q0070 B-20261127-232258-37c6773, indicative only) with a registered reader and a figure (read_constraints.py is a model: cstat columns 1, 12, 16; nrpic.hst column 16 is alpha_min) |
| B-20261128-030420-33ccdca initial data 256^3, 8 ppc (one core, since 03:04 UTC, 30-55 h) | `tail $S/B-20261128-030420-33ccdca/run.log`; finish; I1-I4 (population/JOURNAL 2026-11-27 19:02); then M8 is step 4 of SCOPE_G3 item 9 (after the review; priority 2) |

No card job of this owner is queued or running. Card-hours this session: 0.

## What is established this session (registered; numbers with their runs)

- W5c (B-20261128-182958-99fdfb5; judge B-20261128-185702-62d5af1, figure looked at): 256^3/128^3
  of the Weyl statistics, Gamma driver, 1 ppc, dumps by header time: I_B 2.00, 1.80, 2.10, 2.19 at
  a = 49, 64, 100, 132 (unresolved, excluded from G3); median 1.003, 1.009, 1.005, 1.035
  (admitted); larger-lapse half 1.004-1.065 (excluded). (i), (ii) hold; (iii) failed, not refuted.
- Constraints (B-20261128-183000-6803658): Mr at 8 ppc, Gamma driver, 0.0075, 0.0173, 0.0427,
  0.0568 at a = 49, 64, 100, 132; C1 failed, not refuted; C2 held; G8b's constraint part holds.
- G2 corrections of both reviews closed; C2 marked PASS (CHECKLIST.md); stage report regenerated
  (harness FAIL only on 'runs', the 256^3 initial data running by design).

## Decisions pending

- The independent review of scope/SCOPE_G3.md (orch). Then queue step 1 (L1) and step 2 (A2) at
  priority 5 with `harness/bin/nrpic-queue add` (commit first), at most two entries of this owner.
- A2 needs initial data at 128^3, 8 ppc, sigma1 = 0.028 (`population/scripts/run_gr_ic.sh 128 8
  --nc 3.2 --sigma1 0.028 --seed 1 --ppc 2 --outer 36`, processors, one core; started detached
  with setsid; the 0.028 data needed more outer iterations before, DESIGN.md section 9).

Traps:
- Local runs die with the session that started them (both batch-40 analyses, exit -15): start
  long runs with `setsid nohup harness/bin/nrpic-run submit ... &`. `nrpic-run stop` signals the
  wrapper only: a detached athena child must then be ended by its process id.
- Pick dumps by the time in their header (`weyl_gauge.find_dump`), never by index.
- 256^3 Weyl statistics need 25-30 GB per worker and took 1500-1600 s each on a loaded disk.
- GR particle files carry the rest-mass weight (R25): `--equal-mass` for halos.
- Card runs only via `harness/bin/nrpic-queue add`; at most 6 cores (the 256^3 initial data hold one).
