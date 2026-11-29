# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 44 (wave 3), 2026-11-28 ~22:30 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047); the second review is limited to
conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met on two meshes, (b) met but on runs to be rerun on
core-v0.10, (c) NOT met (no cause; the orchestrator's candidate refuted as derived), (d) NOT met.

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md`; `threshold_ball/JOURNAL.md` entry 22 (RT2a-B outcomes);
`periodic_threshold/JOURNAL.md` from "2026-11-28 22:05 PST" (restart audit, (c) on paper, predictions of RR1-RR3 and
N-q / N-q-psi); `stage/REVIEW-wave3.md` section 17; `coord/DECISIONS/0051`-`0055`; outbox
`20261129T060849Z__to-orch__b44-a-not-met-on-mesh-b-restart-list-c-candidate.md` (requests R1-R4).

## Card runs of A

None queued or running. Closed this session: q0109 (a-rt2a-B, A-20261128-164121-9ce7b8a, completed, 0.6172 card-hours).

Planned, NOT queued (wait for release core-v0.10 on main; core's candidate card build is untested until q0115):
| label | what | deck | cost (v0.8 measure) | prediction |
|---|---|---|---|---|
| RR1 | S1L-F from t = 0 to 205: (b) and (d) | periodic_threshold/inputs/peak_leak_f.athinput as A-20261128-012211-c9cedc1 | ~1.1 card-h | first persistent find within 1 of 169.28; ratio at detection within 10 per cent of 0.514 |
| RR2 | S1L-q to t = 350: A2Q | peak_leak.athinput as A-20261128-011607-3e2d530 | ~2.0 | crossing bracket (34.77, 35.28] t_H or one snapshot later |
| RR3 | S1L to t = 75: A2's crossing | peak_leak.athinput as A-20261123-025907-97bab8d | ~0.5 | crossing within the v0.6 run's bracket |
Copy each queue entry's argv from the manifest of the run it repeats (nrpic-queue add ... -- <args>), with the
core-v0.10 card executable, priority 2, prediction already in the journal.

## Processor runs

None running. This session: rt2a_judge A-20261129-055646-5ed9a78; restart_audit A-20261129-060054-fa94406 (and the
defective first attempt A-20261129-060027-bf7d4b3, kept). At most 6 cores per session.

## Next, in order

1. (c): write `periodic_threshold/scripts/a2_newton_q.sh` from a2_newton.sh: source = S1L-q's particle file (the
   input of A-20261128-011607-3e2d530, see its manifest), Newtonian deck a2_newton.athinput with tlim for a crossing at
   ~29 t_H (eta scaled x2 against N-z128), members N-q (positions and velocities as they are) and N-q-psi (positions
   mapped to proper distance with the data's conformal factor on the t = 0 slice, velocities scaled alike; needs a
   small mapping script). Release v0.9 processor build. Predictions are already written (22:05 entry). ~2 h per member
   on one core: run them in the background and say so.
2. RR1-RR3 when core-v0.10 is on main (table above).
3. (a): after orch's answer to R3: domain leg (faces at 64 + face set; deck from nest32_L32_fr with one more coarse
   level; prediction: outer part in box-E(0) units 0.032 -> <= 0.016) and/or a smooth-profile bracket pair; smoke-test
   on processors first.
4. (d): the sampling leg at fixed mesh (peak_leak with 8x the particles), on core-v0.10, prediction first.

## Packages

| Package | State | What remains |
|---|---|---|
| `threshold_ball/` | entry 22 (RT2a-B) judged | domain leg / smooth bracket per orch's answer |
| `periodic_threshold/` | restart audit and (c) on paper done | N-q / N-q-psi; RR1-RR3; sampling leg |
| `conv_ball/` | unchanged | turnaround columns and A-R1.35 unchecked by any verifier |
| `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- The ball's exterior ratio at detection divides by the E outside the found horizon (4.7 per cent of the box on mesh A,
  7.0 on B): read every part also in box-E units at the same time and at t = 0 (rt2a_judge.py writes both). After the
  horizon excises the matter (B: t > 47.1) the box E itself falls to 0.2-0.4 of its t = 0 value.
- Every bracket member of the ball (v0.6 and RT2a) had its outer faces at 32; faces at 16 were conv_ball's S2c members.
- Restart files: AthenaK's header has RegionIndcs of 19 ints (time at byte 232 after "<par_end>\n"); restart_audit.py
  reads it. Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).
- In make_peak_ic.py zeta enters only through its gradient and Laplacian (lines 119-121): a constant shift of zeta is
  a no-op.
- Region rows hold a horizon only where the latest finder search found one. Mesh A stops at the guard at 48.14.
- A whole-line section-3 ratio to an outflow face never converges with the mesh (FC); split it by region.
- History files of chains continued from restart files hold repeated time ranges: later rows win.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`.
