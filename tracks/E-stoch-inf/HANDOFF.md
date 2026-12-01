# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) passed G0, G1, G2 (G1, G2 with reservations;
coord/GATES.md). G2T (tensor sources, release core-v0.11) is ready for its gate review; G3 (tail statistics of zeta)
waits for its full checksum pass and then a fresh verifier. Round B of the future-work plan has started on the release.

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch|q0145" &&
(ps -p 2835876 -o etime= || echo ended); ls -la tracks/E-stoch-inf/stage/G3/VERIFY_RESULTS.md

## Processes and card jobs of this owner

- `nrpic-stage verify E-stoch-inf G3 --full`, PID 2835876, started 08:35 PST 2026-12-01 on an export of d8dd7af84;
  log `scratch/E-stoch-inf/tmp/b48/verify_full_G3.log` (empty until the end). It rewrites `stage/G3/VERIFY_RESULTS.md`
  and `.json` (the committed ones are of 09:02). When the process has ended: if the log ends with PASS, commit those two
  files ("full checksum pass"), then `harness/bin/nrpic-stage report E-stoch-inf G3`; a cached verify on the final
  commit then clears runs registered after d8dd7af84. If it failed or was stopped: read the failing rows; rerun in a
  session that can wait about six hours. Never start a second --full while it runs. An uncommitted VERIFY_RESULTS
  makes every queue entry of this owner wait on "worktree not clean": commit it first.
- Queue (shared, priority 2):
  - q0146 E-f1t-half128: DONE (job 6024, 4 min 14 s, 5.4 GB; run E-20261201-210218-c5e2b57 closed). Ran the file
    df1e1dae... = `scratch/core/exe/core_nrpic_v11/athena_gpu` (release card executable by sha256); ruling requested
    (outbox ruling-q0146-on-release-binary). SR128Th read: see future/round1 JOURNAL entry 2.
  - q0147 E-f1-amp128, q0148 E-f3c-seeds128: waiting (future/round1 entry 1 predictions). q0149 E-f1-mesh256s was
    REMOVED at 14:35 PST to keep four entries waiting; it returns with its s = 1/2 partner (lists
    future/round1/inputs/f1_mesh256{s,h}.list) as one entry when disk and queue allow.
  - q0151 E-fs128-r1: waiting; release card executable; F6 (no kicks) at A = 1, 1000 and F10 (kicks at crossing) at
    A = 1, 1000 and scale 1 on the 2412.19731 set-up at 128^3 (future/round2 entry 2: predictions Q1-Q6). Readers to
    write: shell powers from `fs.sf.tens.hst` (columns 9-12, mesh against lockstep) and h_+ skewness from dumps.
  - q0150 E-t128-mech: waiting; release card executable; inflection deck both sectors at 128^3 with s = 1, -1, 1/2,
    tensor only, scalar only (future/round2 entry 1: predictions P1-P7, A10 of tensor/spec/TESTS.md).
  - Readers: q0150 with `stage/G2T/verifier/scripts/u3.py`-like decomposition (write `future/round2/scripts/mech.py`
    from it, reading the 128^3 dumps); q0147 with the F1 pair reader (still to write, from tensor/check/tt_power.py).

## Next, in order

1. G3: commit the full pass (above); give the fresh verifier `stage/G3/VERIFIER_LIST.md` with SCOPE 4d/4d.9 and the
   run outputs, not EVIDENCE's results (decision 0061 item 6). Then C9/C15 schematics.
2. G2T gate review: give the reviewer `stage/G2T/CRITERIA.md`, `CHECK_VERDICTS.md`, `verifier/VERIFIER.md`,
   `tensor/spec/TESTS.md` (A1-A10, dated), `tensor/check/CHECK.md`, and the run ids; the open items are T9(c) M
   (A10 on the card, q0150) and T9(a), (d) (256^3, not run).
3. Round B: read q0150 (A10) and q0151 (F6/F10) when they end, against round2 entries 1-2; then the F10 ladder
   (A = 10, 100, 300, scale 10) and F6's 8 seeds. The published normalisation of sigma_h stays [TO VERIFY] (R54).
4. Processor work: the F1 pair reader; F3 256^3 reading; F4.1 deck; F8 design note; F11 reader; mf_check Q_1 per
   shell at t = 0 (REVIEW-wave3 P.2).

## Where things are

- G3: spec/scope/SCOPE.md 4d, 4d.9; g3/JOURNAL.md entries 2-23; stage/G3 (EVIDENCE, CHECKLIST, OPEN, STAGE_REPORT,
  VERIFY_RESULTS, VERIFIER_LIST).
- Tensor: tensor/spec (SPEC, TESTS with A1-A10), tensor/check (CHECK.md, readers), stage/G2T (CRITERIA with the
  verifier's verdicts and the claim lists, CHECK_VERDICTS, VERIFIER_LIST, verifier/).
- Future work: future/PLAN.md (section 6), future/plan (F9, multi-field spec with section 8 amendments, F3),
  future/mf_check (CHECK.md), future/round1, future/round2 (Round B: FS deck, mechanism entry).
- Disk: DISK.md (superseded and read-and-recorded directories with sizes; nothing deleted).
- Reviews: stage/REVIEW-wave3.md part P (this batch).

## Traps

- The track's run outputs hold 3.24 TB (DISK.md): a --full verify takes about six hours; a cached one minutes.
- `noise_tensor` keys exist only from core-v0.11; the release card executable used by Track E is
  `scratch/core/exe/core_nrpic_v11/athena_gpu` (card-checked; .work/build_gpu_v11 is another binary of the same
  source, not card-checked).
- A production entry needs `--preregistered <path>#entry-N`; nrpic-queue add checks with a dry run.
- At most four entries of this owner waiting at a time; uncommitted files block all of them.
- The FS deck (future/round2/inputs/fs128_tensor.athinput) at noise_tensor_scale = 1 puts physical vacuum
  gravitons up to 3/4 k_Nyq into the slice: their energy is of the order of the background's at 128^3 (RISKS R54);
  never run it at scale 1 without kicks.
- A wait on a local run must test for "completed" or "failed"; local manifests read "running", never "submitted".
- zeta = -R^NR at first order; varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code (g3 entry 22).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
