# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 78 (wave 3), 2026-12-06 ~06:10 (date printed 06:09:00 at the close) PST (clock times from `date`).

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d) and is NOT asked for (0089 item 4). State in stage/G2/OPEN.md: (a) NOT met (inner leg),
(b) MET AS WRITTEN, (c) NOT JUDGED (P2C-a read to t = 45; its continuation q0186 in the queue), (d) NOT met (0.514).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh` (on anta).
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue show q0186 | grep '"state"'; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (sections "Latenesses against the references" and "Item (c) after
batch 78"); `periodic_threshold/JOURNAL.md` from "2026-12-06 06:00 PST" to the end (the outcome of PC2 and the
prediction of the continuation); review section 29.

## What batch 78 established (runs closed, figures looked at)

- Continuum reference fixed by decision 0090 item 8: the density at the PEAK, 1.4763 rho_m, crunch 48.36-49.05
  (A-20261205-161711-036e9f1). Quote every lateness against it. The cell-centre value 1.4695 (r = 0.27) is named once,
  as such, in OPEN.md; it is a mesh property, not a reference. Latenesses (probe tau of the first J <= 0): P0L 46.7-57.1,
  P0K 51.4-55.4, P0C 51.9-56.1, P0S 37.0-41.3, P2p 4.8-11.9 per cent.
- q0183 = P2C-a (A-20261205-171255-c7546e2) closed: cut by its wall at t = 46.99; 0.63 s per cycle on the card.
  Reader A-20261206-140044-af63d85 (a2_invariant --n 128): no J <= 0 to t = 45. Comparison A-20261206-140412-4eab712
  (periodic_threshold/scripts/p2c_compare.py): P2C-a (pcs, 8 ppc) LAGS P2p (cic, 8 ppc) by 8.5 code units at equal min J
  at t = 45 and the lag grows; at 1 ppc pcs LEADS cic (P0C over P0K, up to 5.1). PC2 FAILED (refuted at every time).
  Cause of the sign change NOT named (RISKS 87).

## Card runs of A (shared queue)

| queue | label | what | prediction | reader when it ends |
|---|---|---|---|---|
| q0186 | a-p2c-cont | P2C-a continued from `scratch/A-emd-pbh/A-20261205-171255-c7546e2/P2C/rst/peak.00010.rst` (t = 46.99) on the SAME executable `scratch/core/exe/core_tracks-acf/athena_gpu` (sha256 606aa112...), list `periodic_threshold/lists/spread_p2c_cont.list` (output7/dt = 9.0), tlim 92.5 as stored; ONE job, wall 1 h, athena -t 00:56:00, priority 2. Submitted 06:07 PST as run A-20261206-140611-8a7d4a7, job 6308 (PENDING). ~49 min to t = 92.5 [ESTIMATE], ~10 GB | periodic_threshold JOURNAL 2026-12-06 06:06: PC1 as written (first J <= 0 in code (52.5, 62.5] holds; at or after 80 refutes; between is a split), expected to FAIL as a split; PC1' first J <= 0 in (62.5, 75.0], refuted at or before 62.5 or after 77.5; lateness against 1.4763 ~20-45 per cent | `nrpic-run finish A-20261206-140611-8a7d4a7`; join the parts as P0C was joined (manifest of A-20261203-221538-974ef8f: symlink q0183's `P2C/peak.part.00000-00018.bin` and q0186's `P2C_cont/peak.part.000{19..}.bin` into one directory, cat both `peak.nrpic.hst`); `a2_invariant.py --run <joined> --n 128 --reference 4.638 --band 4.865 5.783 --label P2C-a-joined`; `p2c_compare.py --p2c <its a2x.json> --p2p .../A-20261202-200859-69ca8b4/a2x.json --p0c .../A-20261203-221538-974ef8f/a2x.json --p0k .../A-20261205-161116-f2ce0d8/a2x.json`; lateness against 1.4763 from the probe tau (continuum_ref.py's formula) |

If q0186 is preempted the dispatcher retries it at most twice; if it is cut before its crossing, ONE more single job
from its newest restart file on the same executable (inside 3.2 card-hours of 0090 item 8; 0.93 used by q0183).
Never continue across builds. No chain of A is running.

## Processor runs

None running. Closed this session: A-20261206-140044-af63d85, A-20261206-140412-4eab712 (1 core each).

## Next, in order

1. q0186 when it ends: close, join, read (PC1 as written, PC1'), journal outcome, OPEN.md (c), STATUS lateness row.
2. Then ask orch for the deposit_ppc = 16 variant (0089 item 4) with the sign change in hand; it separates particle
   count from source scale and may test the level-cap candidate of the sign change.
3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left), not built.
4. (d): an 8-ppc triaxial member only after P2C-a's crossing (RISKS 79, 84, 87: it must pick a cloud).
5. Regenerate stage/G2/STAGE_REPORT.md (last in batch 64) before the second review is asked for.
6. Delta (0088 item 5): lists/delta_spherical_ppc.list's cubic members at 8+ ppc are re-read after q0186 (RISKS 87).

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | P2C-a read to t = 45 (PC2 refuted); p2c_compare.py; continuation q0186 entered | q0186's reading |
| `threshold_ball/` | entry 24 | smooth-profile bracket pair (approved, not built) |
| `stage/G2/fresh_reader/`, `stage/G2/derivation_check/` | finished | c_sph in the global J (RISKS 74) |
| `DISK.md` | batch-78 line (q0183 16.08 GB; q0186 ~10 GB) | nothing deleted |

## Traps

- REPORT.md cannot be written by any agent session's Write tool here (decision 0012): place report texts in a README.
- A member is never continued across builds. P0K showed v0.6 and v0.13 agree to 3e-13 on the cic deck; nothing is shown
  for v0.10 or for pcs decks across builds.
- The cloud's effect reverses sign between 1 and 8 ppc: never carry a 1-ppc cloud result to 8 ppc (PC2's failure).
- pcs at 8 ppc costs 0.63 s per cycle on an A100 (P2p's cic 0.27); restart files 1.19 GB each, snapshots 151 MB.
- Waiting on a background process with `pgrep -f <pattern>` matches the waiting shell itself; wait on a file.
- Journal entry times: run `date` FIRST and write what it prints (batch 78 corrected one header written ahead).
- Never edit a script while a registered run executes it; nrpic-run refuses to start when the package is not committed.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`.

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
Failed criteria and predictions on record: OPEN.md last section and the journals (batch 78: PC2).
