# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, G2T (first order only) and G3 (a
narrowed claim; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), not started: stage/G4/PLAN.md. The
second-order TT field of sign pairs is verified (decisions 0074, 0075); the second-order kick is bracketed (0076 item 2).

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"

## Processes and card jobs of this owner (state 2026-12-02 ~18:05 UTC, end of batch 66 lead session)

- No local process of the lead runs. The helper package repro/seeds (fifty USR seeds at 64^3 on 6 cores, registered by
  its own session, `nrpic-run submit ... --wait 3600`) may still run beside this worktree: its directory is its own;
  review it from its artefacts (README, JOURNAL entry 1 predictions) when it has finished.
- Queue: q0154 E-g3-mesh192b (job 6087, running at 17:21 UTC; run E-20261202-145133-438f4f2): close it with
  `harness/bin/nrpic-run finish E-20261202-145133-438f4f2`, then rerun `g3/mesh_read.py OUT --q0154 <rundir>` (registered,
  preregistered g3/JOURNAL.md#entry-24) and judge P24-3, P24-4 on four seeds (g3 entry 25 has two).
- Queue: q0169 E-f1-pair256p, q0170 E-f1-pair256m (waiting, priority 2): the 256^3 SIGN PAIR (round1 entry 6
  predictions (a)-(d)); read with the even/odd TT shell power against the 128^3 s = 1 member of q0147
  (E-20261202-052337-ff9c6f1) at the last dump; no reader written yet (f1pair.py computes Q, not even/odd: write
  pair256.py from sf_tensor.tt_power on E = (h+ + h-)/2 and O = (h+ - h-)/2).

## Next, in order

1. Close and read q0154 (above); then the 256^3 pair when it ends.
2. Orchestrator's ruling on future/plan/sigw/SPEC.md (asked in the outbox); kb fetch of arXiv:2506.11797 (asked).
3. After core's card check q0156 is judged: the 128-cell paired on/off set (kick2/dn_pairs/CARDS.md, 0.75 card-h, prio 5).
4. E-fs128-r2 only after core answers the slice-energy request (outbox 2026-12-02 to core, item 1).
5. q0150's P7 (A6, even part of dR^NR) is not read: a reader on the five members' R^NR (g3/read_seed.r_nr).
6. G4 minimum set (stage/G4/PLAN.md): variance steps 2-3, independent one-patch integrator, slicing statement.
7. F4: box-R retest outcome in future/f4 JOURNAL entry 15 (written this session if the run ended before the last
   commit; else read E-20261202-173834-d890fdc/R32b_w02_c05 with f4_read.py against entry 14).

## Where things are

- Card readings this session: future/round2 JOURNAL entry 5 (q0150, q0151; readers scripts/mech.py, scripts/fs_read.py),
  g3/JOURNAL entry 25 (q0152, q0153; reader g3/mesh_read.py), round1 entry 6 (256^3 sign-pair prediction).
- Review: stage/REVIEW-wave3.md part U (five helpers, kb b63/b65, record of 0065 item 3, bracket, amended f1_kernel
  sentence); one-number recompute stage/review_b66.py (run E-20261202-173722-bc6682d).
- Scope: future/plan/sigw/SPEC.md. Plan amendments: future/PLAN.md section 9. G4: stage/G4/PLAN.md.
- Note: repro/note/manuscript (main.pdf 44 pages, R25 E-20261202-174330-e583209 + compile E-20261202-174558-701fd79);
  journal repro/note/JOURNAL.md entries 43-44; section "Beyond the two papers" carries 0074-0076.

## Traps

- Release dumps name the conformal metric gxx..gzz and the curvature Axx..Azz; dump_vars decks hold only the named variables.
- 128^3 decks dump no magnitudes (mech.py made Mmag optional).
- fs_read's h_+ is the fixed-basis (h^TT_xx - h^TT_yy)/2; the code's sigma_+ is sqrt(<gtTF gtTF>/4) (tens.hst column 3).
- The note PDF compiles to 5.46 MB: ghostscript /default with -dDetectDuplicateImages=true (4.89 MB).
- ledger.py stops when a quoted line moves: do not edit the quoted lines (stage/G3/verifier/VERIFIER.md, stage/G2T/*,
  tensor/check/CHECK.md, kick2/check/CHECK.md 19, 20, 29, 30, 44, kick2/family_check/CHECK.md 29, 197,
  tt2/check/CHECK.md 137, future/f1_kernel/README.md 45, 96, 127, future/round1/JOURNAL.md 91-107,
  future/f4/JOURNAL.md 333, future/f12/JOURNAL.md 89, 131).
- Two nrpic-run processes at once can race on the git index; run registered jobs one after another when possible.
- A production entry needs --preregistered <path>#entry-N; nrpic-queue add checks with a dry run.
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
