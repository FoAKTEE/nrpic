# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, the tensor addendum G2T (first
order only) and G3 (a narrowed claim: tail shape of zeta in USR agrees with one-patch delta N, a null result of stated
precision; variance excluded; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), list in 0066 item 4.

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"

## Processes and card jobs of this owner

- No local process of this owner runs after the last commit. No chain (decision 0064 item 6 untouched).
- Queue (shared, all priority 2, all batches; state at 22:00 PST 2026-12-01):
  - q0147 E-f1-amp128 (submitted, job 6049 pending): reader future/round1/scripts/f1pair.py; predictions
    future/round1 entry 1.
  - q0148 E-f3c-seeds128 (waiting): future/round1 entry 1.
  - q0150 E-t128-mech (waiting): G2T A10 and A6's s^2 pair (decision 0065 item 3(c)); reader
    future/round2/scripts/mech.py RUNDIR OUT; predictions future/round2 entry 1. Point (e) of 0065 item 3 (the
    scalar-induced TT power against the stencil's first-order leakage) is read from q0150/q0151 dumps as far as they
    allow.
  - q0151 E-fs128-r1 (waiting): F6/F10, future/round2 entry 2.
  - q0152 E-g3-mesh160, q0153 E-g3-mesh192a, q0154 E-g3-mesh192b (waiting): the paired mesh set (variance step 1 of
    G3 OPEN.md; build .work/build_gpu_v07). Predictions g3/JOURNAL.md entry-24 (P24-1..4). Reader to write: per member
    var(zeta) over its own lockstep lattice sum at N_f (start from stage/G3/verifier/resolution_amp.py or
    g3/zeta_table.py); 128^3 partners b000-b003 (pilot), m000-m003 (base00); seed-0 160^3 partners r_p1, r_m1 of G3-R
    (E-20261126-041110-0a78c93). About 1.9 card-hours, about 63 GB.

## Next, in order

0. Rerun `harness/bin/nrpic-stage verify E-stoch-inf G3` (cached; more than 15 min this time) and `report`: the
   report says FAIL only because the verify predates the merge of main; every checklist item is PASS.
1. Close and read whatever of q0147-q0154 has ended (nrpic-queue status; nrpic-run finish; readers above; figures
   looked at; outcome against the committed predictions).
2. Note finding F6 of the G3 review (stage/G3/GATE_REVIEW.md section 5): Check column of ledger rows 180-182 from the
   review's R5/R6/g3c checks (needs a caption change: the column cites the fresh verifier only) and the estimator of
   the reference error named in rows 162-163; then run_all R24 with predictions first (repro/note JOURNAL entry 41).
3. G4 preparation (0066 item 4): variance steps 2 and 3 on processors (reference at sigma = 0.01, 0.005, 0.0025 with
   the same random numbers and dN halved; account against the common lattice sum; g3/r39_paired.py as a start); a
   second-order one-patch prediction of the state's quadratic coefficient (the review's sharp test).
4. Future work on processors: F7-a (bispectrum estimator on synthetic local maps), then F7-b on the G3 zeta maps; F12
   M0-M7 once release core-v0.12 (several fields, lean dump) is on main, then M8 (0.1 card-h), then the turn at 256^3
   with dump_vars in the deck. Every new 256-cell deck uses dump_vars from v0.12 on.
5. Core's derivation of the second-order kick residual (branch core/kick-order2): read it against U32TO when posted.

## Where things are

- G3: spec/scope/SCOPE.md 4d, 4d.9; g3/JOURNAL.md; stage/G3 (EVIDENCE, CHECKLIST with C9/C15 PASS, OPEN, STAGE_REPORT,
  GATE_REVIEW, VERIFIER.md, verifier/); review stage/REVIEW-wave3.md parts Q, R.
- Tensor: tensor/spec, tensor/check (CHECK.md), stage/G2T (CRITERIA, GATE_REVIEW, OPEN, verifier/).
- Note: repro/note/manuscript (main.pdf 41 pages, R23 E-20261202-053925-9f05fd2; Figs. 27-29 the track schematics);
  journal repro/note/JOURNAL.md entries 39-40.
- Future work: future/PLAN.md (F1-F13), future/round1, future/round2, future/plan/mf. Disk: DISK.md (nothing deleted).

## Traps

- The track's run outputs hold about 3.24 TB: a --full verify takes about six hours; a cached one minutes.
- The note PDF compiles to 5.42 MB: shrink with ghostscript /default and -dDetectDuplicateImages=true (4.84 MB)
  before committing (hook limit 5 MB).
- ledger.py stops when a verifier line moves: do not edit stage/G3/verifier/VERIFIER.md, stage/G2T/GATE_REVIEW.md,
  stage/G2T/verifier/VERIFIER.md or tensor/check/CHECK.md lines that the ledger quotes.
- The signed G3 wording (GATE_REVIEW section 3) is now in the note's abstract, intro (v), Sec. tails and summary:
  any edit there is checked against it first (RISKS R58). No variance statement before the three steps.
- `noise_tensor` keys exist only from core-v0.11 (scratch/core/exe/core_nrpic_v11/athena_gpu); G3 pairings use
  .work/build_gpu_v07 (the baseline's build).
- A production entry needs `--preregistered <path>#entry-N`; nrpic-queue add checks with a dry run.
- zeta = -R^NR at first order; varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code (g3 entry 22).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
