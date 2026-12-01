# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) passed G0, G1, G2 (G1, G2 with reservations;
coord/GATES.md). G3 (tail statistics of zeta, SCOPE 4d + 4d.9) has every item of A13 except the fresh verifier; the
full checksum pass is running (about six hours). The tensor sector (G2T) is checked on processors (nothing blocking);
its card rows T8/T9 wait for queue entry q0137.

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "q0136|q0137" &&
tail -20 /data/haiyangw/nrpic/scratch/E-stoch-inf/tmp/b48/verify_full_G3.log

## Processes and card jobs of this owner

- `nrpic-stage verify E-stoch-inf G3 --full`, PID 2835876, started 08:35 PST 2026-12-01 on an export of d8dd7af84; log
  `scratch/E-stoch-inf/tmp/b48/verify_full_G3.log`. Reads 3.5 TB at about 170 MB/s; expected end about 14:30 PST. It
  writes `stage/G3/VERIFY_RESULTS.md` and `.json` (overwriting the cached verify of batch 48 on the final commit).
  If the files changed after 09:05 and the log ends with PASS: commit them ("full checksum pass"), then
  `harness/bin/nrpic-stage report E-stoch-inf G3`. Expect its `runs` row to FAIL on one run only: q0137's card run
  E-20261201-153921-9bc2b1f was "submitted" in the export it read (the cached verify of fe8e01e67 fails on that row
  alone); the `checksums` row is what the full pass is for. After q0137 is closed, a cached verify on the final commit
  clears that row and hashes the runs registered after d8dd7af84 (R19 E-20261201-170354-cb45f84, R20
  E-20261201-170730-6636364; about 70 MB).
  If it failed otherwise or was stopped: read the failing rows; rerun in a session that can wait. Do not start a
  second --full while it runs.
- q0137 (label E-tcheck-t8t9, job 6006, run E-20261201-153921-9bc2b1f): SR128T, USR128T, USR128S on the card build of
  `core/noise-tensor`; pending in Slurm at 09:00. Read it only after core's q0136 (core-nt-card) is judged. Reader:
  `tensor/check/tcheck.py lin` (per-mode tensor amplitudes against the lattice reference, T8(a)), the R6 values of
  `tensor/spec/fig/predictions.json` (T8(b, c)), `tcheck.py t9` (twin, T9(b, c) as written and as amended A7).
  Predictions: tensor/check/JOURNAL.md entry 5. Close it with `nrpic-run finish` first.

## Next, in order

1. The full checksum pass (above), then `nrpic-stage report E-stoch-inf G3`; then G3 is ready for its fresh verifier
   (decision 0016): (V), (T), A4, A5, level 2 and the R39 reading from the dumps and reference samples with its own
   reader; the table check on a second member; Table XVII of the note. Give it EVIDENCE.md's runs, not the conclusions.
2. q0137 when it has run: T8, T9(a-c) at 128^3; fill stage/G2T/CHECK_VERDICTS.md and CRITERIA.md; post to core (the
   card build's release condition 0060 item 1(b) is Track E's; (a) is core's q0136).
3. G3 schematics C9 (parameter-space sketch) and C15 (architecture and timeline updated for G3), paperfig.
4. Future work (decision 0058): PLAN.md waits for its independent reader (posted to orch); then Round A items on
   processors (F1 scalar-only TT, F3, F4, F8, F11 references) as PLAN.md section 3 orders them.

## Where things are

- G3: scope spec/scope/SCOPE.md 4d, 4d.9 (A13 = "G3 met"); predictions/outcomes g3/JOURNAL.md entries 2-23; readers
  g3/read_pilot.py, g3/pairs_g3.py, g3/level2_pairs.py, g3/r39_paired.py, g3/a4_state.py; package stage/G3/ (EVIDENCE,
  CHECKLIST, OPEN, STAGE_REPORT, VERIFY_RESULTS). Results: E-20261201-134431-f4001b0 (pairs, level 2, R39),
  E-20261201-164232-8de7071 (A4, A8). Note: repro/note/manuscript (R20 E-20261201-170730-6636364; ledger as R18
  E-20261201-164829-b4a0d53, only Fig. 16 changed).
- Tensor: tensor/spec (SPEC, TESTS with dated amendments A1-A7, AUDIT with the section-3 amendment), tensor/check
  (CHECK.md, tcheck.py, tt_power.py), tensor/audit_check (CHECK.md), stage/G2T.
- Future work: future/PLAN.md (F1-F13), future/plan/ (F9 measurement, multi-field spec, F3 reading).
- Reviews: stage/REVIEW-wave3.md part N (this batch); stage/review48 (lead's own checks).

## Traps

- The track's run outputs hold 3.5 TB: a --full verify takes about six hours; a cached verify a few minutes.
- A wait on a local run must test for "completed" or "failed"; local manifests read "running", never "submitted".
- The note PDF is near the 5 MB hook: ghostscript /prepress after every rebuild (5.16 MB now).
- `nrpic-run submit` needs the package directory clean (`--package`); commit scripts before submitting.
- Paper B's real-space amplitudes: say only what the texts and our runs show (R50, decision 0060 item 5).
- zeta = -R^NR at first order; varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code (g3 entry 22).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
