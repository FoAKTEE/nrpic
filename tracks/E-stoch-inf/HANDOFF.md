# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, the tensor addendum G2T (first
order only) and G3 (a narrowed claim: tail shape of zeta in USR agrees with one-patch delta N, a null result of stated
precision; variance excluded; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), list in 0066 item 4.
Decision 0069: every statistic of zeta beyond first order depends on the second-order completion of the kicks.

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"

## Processes and card jobs of this owner (state 2026-12-02, end of batch 59 lead session)

- No local process of the lead runs. Two helpers of batch 59 may still run in this worktree: future/f7 (estimators of
  non-Gaussianity) and kick2/dn_pairs (scouting of the delta-N statistics with the consistent kick on and off). Their
  directories are theirs; the next lead reviews them from their artefacts (REVIEW-wave3 part S lists them as not
  reviewed). dn_pairs had an untracked file kick2/dn_pairs/scripts/dn_read.py at the lead's last look (left alone).
- Queue (shared): q0150 E-t128-mech (Slurm job 6077 pending): reader future/round2/scripts/mech.py RUNDIR OUT;
  predictions future/round2 entry 1. q0151 E-fs128-r1 (waiting): F6/F10 on Florio-Shellard, predictions round2
  entries 2 and 4; kb's units answer (kb outbox 20261202T124107Z): compare at equal sigma_h, not equal A.
  q0152-q0154 E-g3-mesh* (waiting): variance step 1 of G3, predictions g3/JOURNAL entry 24.
- Ended and read this session: q0147 (round1 entry 4, run E-20261202-124838-841cc95), q0148 (E-20261202-124940-fe973d0).

## Next, in order

1. Close and read whatever of q0150-q0154 has ended (nrpic-run finish; readers above; figures looked at).
2. Enter from future/QUEUE_ORDER.md section B, in its order, whenever fewer than four of this owner wait: first
   E-f1-mesh256s and E-f1-mesh256h (lists future/round1/inputs/f1_mesh256{s,h}.list, deck usr256_s.athinput with
   dump_vars, release .work/build_gpu_v12; production, --preregistered tracks/E-stoch-inf/future/round1/JOURNAL.md#entry-5;
   orch approval asked in the batch-59 outbox), then E-fs128-r2 (after q0151 is read; prediction first), then F4 S.
3. Review future/f7 and kick2/dn_pairs from their artefacts into stage/REVIEW-wave3.md (part T); accept or reject
   their PLAN.md amendments in a section 9; add their CARDS.md entries to QUEUE_ORDER.md (F7 slot #10).
4. Answers owed by others: core (f8 flat-well fault and slice residual, kick option variants, f4 kink velocity error),
   kb (STOLAS stop time, f_NL locators, zeta coarse-graining), orch (q0146 ruling; approval of the 256^3 F1 pair).
5. G4 preparation (0066 item 4): variance steps 2 and 3 on processors; the paired set of 0069 item 2(c) after core's
   card check of noise_kick_consistent; the note's G3 text unchanged unless checked against GATE_REVIEW section 3.
6. Owed housekeeping: harness/bin/nrpic-stage verify E-stoch-inf G3 (cached, >15 min) and report; AUDIT.md section 1
   rows that repro/gaps closed (its README Requests item 3).

## Where things are

- Card readings: future/round1 (JOURNAL entries 1-5; scripts f1pair.py, f1pair_fig.py, f3c_seeds.py), future/round2.
- Queue plan: future/QUEUE_ORDER.md; plan amendments future/PLAN.md sections 6-8.
- Helpers of batch 59: kick2/check (CHECK.md), repro/gaps (RESULTS.md, note/), future/f4, f8, f11, f12 (each with
  README, JOURNAL, CARDS.md); future/f7 and kick2/dn_pairs (running).
- Note: repro/note/manuscript (main.pdf 44 pages, R24 E-20261202-125600-2fb4d49; Sec. VIII "Beyond the two papers";
  ledger Table XX); journal repro/note/JOURNAL.md entries 41-42.
- G3: spec/scope/SCOPE.md 4d; g3/JOURNAL.md; stage/G3 (GATE_REVIEW, VERIFIER, OPEN). Tensor: tensor/check, stage/G2T.

## Traps

- Release dumps name the conformal metric gxx..gzz (not gt_xx); dump_vars decks hold only the named variables.
- The note PDF compiles to about 5.46 MB: shrink with ghostscript /default and -dDetectDuplicateImages=true (4.88 MB).
- ledger.py stops when a quoted line moves: do not edit lines it quotes (stage/G3/verifier/VERIFIER.md,
  stage/G2T/*, tensor/check/CHECK.md, kick2/check/CHECK.md lines 19, 20, 29, 30, 44, future/round1/JOURNAL.md lines
  91-107, future/f4/JOURNAL.md 333, future/f12/JOURNAL.md 89, 131) and keep repro/gaps/note/ledger_rows_gaps.csv.
- The signed G3 wording (GATE_REVIEW section 3) is in the note's abstract, intro (v), Sec. tails and summary (RISKS R58).
- A production entry needs --preregistered <path>#entry-N; nrpic-queue add checks with a dry run.
- zeta = -R^NR at first order; varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code (g3 entry 22).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
