# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) passed G0, G1, G2 (G1, G2 with reservations;
coord/GATES.md). G3 (tail statistics of zeta) has every item of A13 except the fresh verifier; its full checksum pass
is running. The future-work plan is reviewed and amended; its first round (four card entries) waits in the queue.

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch|q0136" &&
ps -p 2835876 -o etime= ; tail -20 /data/haiyangw/nrpic/scratch/E-stoch-inf/tmp/b48/verify_full_G3.log

## Processes and card jobs of this owner

- `nrpic-stage verify E-stoch-inf G3 --full`, PID 2835876, started 08:35 PST 2026-12-01 on an export of d8dd7af84;
  log `scratch/E-stoch-inf/tmp/b48/verify_full_G3.log` (empty until the end). Reads 3.5 TB at about 170 MB/s; expected
  end about 14:30 PST. It writes `stage/G3/VERIFY_RESULTS.md` and `.json`. When the process has ended and the log ends
  with PASS: commit those two files ("full checksum pass"), then `harness/bin/nrpic-stage report E-stoch-inf G3`.
  Expect its `runs` row to fail on q0137's card run only if the export saw it "submitted" (it was closed in batch 49,
  after the export): a cached verify on the final commit then clears that row. If it failed otherwise or was stopped:
  read the failing rows; rerun in a session that can wait. Never start a second --full while it runs.
- Queue (shared, priority 2; nine entries of other owners ahead; about three hours per entry today). All read by
  `future/round1/` (README, JOURNAL entry 1 holds the predictions; close each with `nrpic-run finish` first):
  - q0146 E-f1t-half128: SCOUTING, branch build `scratch/core/exe/core_noise-tensor/athena_gpu`; SR128Th, USR128Th
    (both sectors at noise_mode_scale 0.5); partners of q0137's SR128T/USR128T (E-20261201-153921-9bc2b1f).
  - q0147 E-f1-amp128: release `.work/build_gpu_v10`; SR128S, SR128Sh, USR128S, USR128Sh (F1-a1 amplitude pair).
  - q0148 E-f3c-seeds128: release; four USR seeds at 128^3 with 11 dumps (F3-c, reader `future/plan/f3/momsplit.py`).
  - q0149 E-f1-mesh256s: release; USR at 256^3 with nmax2 = 1024, s = 1 (F1-a3 mesh leg).
  - Next when one has left the queue (at most four at a time): E-f1-mesh256h with `future/round1/inputs/f1_mesh256h.list`
    (`--kind production --preregistered tracks/E-stoch-inf/future/round1/JOURNAL.md#entry-1`, 1.0 card-h).
  - The F1 pair reader (Q per shell, direction classes (n,0,0), (n,n,n), (n,n,0)) is still to write, from
    `tensor/check/tt_power.py`; write it and its analytic test before the entries end.
- core's q0136 (core-nt-card, job 6012) decides release core-v0.11; the gate result of G2T needs the release.

## Next, in order

1. G3: commit the full pass (above); give the fresh verifier `stage/G3/VERIFIER_LIST.md` (decision 0061 item 6).
2. G2T: when core-v0.11 exists, the fresh verifier with `stage/G2T/VERIFIER_LIST.md`; T9(a) needs a reader for the
   inflection deck (t8card.py knows only the quadratic background and basename sr); T9(c) M: a processor 128^3 twin
   and M_T - M_S against the divergence residual of the tensor At (R51).
3. Future work on processors (PLAN.md section 6, A-order): F3 256^3 reading of USF256/RSF256/AL2U/AL0U and the linear
   r_M reference; F1 reading of FL128h/FL256h with C128S/CL256S (check first that their dumps carry gt_ij); F4.1 deck
   (table potential, mode file, 32^3/64^3 tests); F8 design note `future/f8/DESIGN.md` and a 32^3 feasibility run;
   F11 uniform-phi reader with its linear test.
4. Several fields: independent check of `core/multi-field` (scouting executables `scratch/core/exe/core_multi-field/`)
   with the review's B5 tests (outbox multi-field-check-plan); derive core's slice (Psi from the comoving density)
   against SPEC_MULTIFIELD section 4 and amend the spec (dated) if it holds.
5. G3 schematics C9 (parameter-space sketch) and C15 (architecture and timeline), paperfig.

## Where things are

- G3: scope spec/scope/SCOPE.md 4d, 4d.9 (A13 = "G3 met"); g3/JOURNAL.md entries 2-23; package stage/G3 (EVIDENCE,
  CHECKLIST, OPEN, STAGE_REPORT, VERIFY_RESULTS, VERIFIER_LIST).
- Tensor: tensor/spec (SPEC, TESTS with dated amendments A1-A7, AUDIT), tensor/check (CHECK.md, tcheck.py, tt_power.py,
  t8card.py; JOURNAL entries 1-14), stage/G2T (CRITERIA, CHECK_VERDICTS, VERIFIER_LIST).
- Future work: future/PLAN.md (section 6 = amendments after the review), future/plan_review (the review), future/plan
  (F9, multi-field spec, F3 reading), future/round1 (first round).
- Note: repro/note/manuscript (R21 E-20261201-190515-3c07e93; Sec. VII tensor sources; journal entries 35-36).
- Reviews: stage/REVIEW-wave3.md part O (this batch); stage/review49 (lead's own checks of the plan review).

## Traps

- The track's run outputs hold 3.5 TB: a --full verify takes about six hours; a cached verify a few minutes.
- Release core-v0.10 refuses unknown parameter names: decks with tensor keys run only on the branch build
  (future/round1/inputs/*_s.athinput are the release decks).
- A production entry needs `--preregistered <path>#entry-N`; nrpic-queue add checks with a dry run.
- The note PDF: ghostscript /prepress makes it larger now; use /default with -dDetectDuplicateImages (4.8 MB).
- A wait on a local run must test for "completed" or "failed"; local manifests read "running", never "submitted".
- Paper B's real-space amplitudes: say only what ruling 0061 item 2 says; nothing about the authors' code.
- zeta = -R^NR at first order; varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code (g3 entry 22).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
