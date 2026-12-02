# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) passed G0, G1, G2 and the tensor addendum G2T (G1, G2,
G2T with reservations; G2T first order only; coord/GATES.md). G3 (tail statistics of zeta in ultra slow roll against
one-patch delta N) is corrected after its fresh verifier and waits for its gate review (decision 0065 item 4(d)).

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"

## Processes and card jobs of this owner

- No process of this owner runs. No chain (decision 0064 item 6 is not touched).
- Queue (shared, all priority 2, all batches, none started at 16:20 PST):
  - q0152 E-g3-mesh160, q0153 E-g3-mesh192a, q0154 E-g3-mesh192b: the paired mesh set of decision 0065 item 4(b)
    (lists g3/inputs/mesh160.list, mesh192a.list, mesh192b.list; build .work/build_gpu_v07, the baseline's).
    Predictions g3/JOURNAL.md entry-24 (P24-1..4). Reader to write: per member var(zeta) over its own lockstep lattice
    sum at N_f; start from stage/G3/verifier/resolution_amp.py (verifier's, uses vlib.py) or g3/zeta_table.py; the
    128^3 partners are b000-b003 (pilot) and m000-m003 (base00), the seed-0 160^3 partners r_p1, r_m1 of G3-R
    (E-20261126-041110-0a78c93). About 1.9 card-hours, about 63 GB.
  - q0150 E-t128-mech (G2T A10 and A6's s^2 pair; reader future/round2/scripts/mech.py RUNDIR OUT, predictions
    future/round2 entry 1); q0151 E-fs128-r1 (F6/F10, future/round2 entry 2); q0147 E-f1-amp128 (reader
    future/round1/scripts/f1pair.py); q0148 E-f3c-seeds128 (future/round1 entry 1).

## Next, in order

1. G3 gate review (orch): give the reviewer stage/G3 (STAGE_REPORT, EVIDENCE, OPEN with the batch-54 update,
   CHECKLIST, VERIFIER.md = verifier/VERIFIER.md) and the note (Sec. VI, Table XVII). The variance is excluded from
   what can be signed (0065 item 4(a)).
2. G3 C9 and C15: draw the parameter-space sketch and update the architecture and timeline schematics (paperfig;
   note scripts schem_architecture.py, schem_timeline.py), registered run_all, recompile; the harness report then
   leaves FAIL.
3. Variance steps (OPEN.md batch 54): read q0152-q0154 against entry-24; the reference at sigma = 0.01, 0.005, 0.0025
   with the same random numbers and dN halved (processors, g3/r39_paired.py as a start); account of each side's
   deviation from the common lattice sum. No variance statement before all three.
4. G2T carried items (stage/G2T/OPEN.md): T9(a) reading from q0137's USR128T dumps; T6 second clause against
   tensor/spec/ref/; points (c), (e) of 0065 item 3; read core's derivation against U32TO when it comes.
5. Future work on processors: F3 256^3 reading, F4.1 deck, F8 design note, F11 reader (future/PLAN.md).

## Where things are

- G3: spec/scope/SCOPE.md 4d, 4d.9; g3/JOURNAL.md entries 2-24; stage/G3 (EVIDENCE, CHECKLIST, OPEN, STAGE_REPORT,
  VERIFY_RESULTS, VERIFIER.md, verifier/); review stage/REVIEW-wave3.md part Q.
- Tensor: tensor/spec (SPEC, TESTS A1-A10), tensor/check (CHECK.md), stage/G2T (CRITERIA with the claim list after the
  review, CHECK_VERDICTS, GATE_REVIEW, OPEN, verifier/).
- Note: repro/note/manuscript (main.pdf 39 pages, R22 E-20261201-235704-62008b5); journal repro/note/JOURNAL.md 37-38.
- Future work: future/PLAN.md, future/round1, future/round2. Disk: DISK.md (nothing deleted).

## Traps

- The track's run outputs hold about 3.3 TB: a --full verify takes about six hours; a cached one minutes.
- The note PDF compiles to 5.36 MB: shrink with ghostscript /default and -dDetectDuplicateImages=true (4.81 MB)
  before committing (hook limit 5 MB).
- ledger.py stops when a verifier line moves: do not edit stage/G3/verifier/VERIFIER.md, stage/G2T/GATE_REVIEW.md,
  stage/G2T/verifier/VERIFIER.md or tensor/check/CHECK.md lines that the ledger quotes.
- `noise_tensor` keys exist only from core-v0.11; Track E's tensor card runs use scratch/core/exe/core_nrpic_v11/athena_gpu.
  G3 runs use .work/build_gpu_v07 (the baseline's build): keep it for any G3 pairing.
- A production entry needs `--preregistered <path>#entry-N`; nrpic-queue add checks with a dry run.
- zeta = -R^NR at first order; varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code (g3 entry 22).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
