# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, G2T (first order only) and G3 (a
narrowed claim; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), not started: stage/G4/PLAN.md. Batch 77
(2026-12-05, decision 0089 item 3) put the second agent's four wordings of the 256^3 sign pair into the journal and
the note, and entered the second amplitude at 256^3 for U1 after writing its prediction. Nothing has run on Delta.

Run next (on anta): cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"
On Delta: read HANDOFF-DELTA.md (root) first, then future/delta/PLAN.md sections 5-6 of this track.

## Card jobs of this owner (state 2026-12-05 16:21 UTC)

- q0179 E-f1-half256p (s = +0.5), run E-20261205-161035-ef2ab3d, job 6252; q0180 E-f1-half256m (s = -0.5), run
  E-20261205-161037-c720b39, job 6253. Both pending (Priority) behind another owner's running job. Deck
  future/round1/inputs/usr256_pair.athinput, lists inputs/f1_half256p.list and f1_half256m.list, .work/build_gpu_v12
  (the build of the s = +-1 pair q0169/q0170: one build for the comparison). Expected 0.54 card-h, 19.2 GiB card,
  17.9 GB disk each; outputs scratch/E-stoch-inf/<run>/USR256HP and USR256HM (five lean dumps usr.sf.0000[0-4].dump).
- What reads them: future/round1/JOURNAL.md entry 9 (written and committed BEFORE the entry): the odd part on the U1 set
  (all classes |n|^2 <= 40; axis and body classes to |n|^2 = 1024) has R_O = P(Oh)/P(O) median in [0.20, 0.30]
  (first order predicted), controls K1 (face/generic 16 < |n| <= 32: [0.23, 0.27]), K2 (32 < |n| <= 40: [0.012,
  0.022]), K3 (R_E on |n|^2 <= 16 in [0.058, 0.067]). The reader does not exist yet: write it from check256.py's
  NRSFDMP2 reader (continuum projector) and pair256.py's stencil projector, test it first on four synthetic members
  with planted h1..h4 (recover to 1e-10), register, then read and judge as written. Close the runs before reading.

## What the next lead reads first

1. future/round1/JOURNAL.md entries 8-10 and check256/CHECK.md: the pair, the second agent's read, the four wordings
   (entry 10 supersedes entry 8's sentences; entry 8 itself is not edited), and the U1 prediction (entry 9).
2. stage/REVIEW-wave3.md part X (this batch): check256 reviewed from artefacts (reader rerun bit for bit).
3. future/delta/PLAN.md and JOURNAL.md (entries 1-3): programs P1 and P4 for Delta; memory per member; lists are
   generated per clone root (`gen_lists.py OUT --root ROOT`). P1-512 (143 GiB) is NOT runnable (request to core).
4. stage/DRAWS.md (batch 75; it does not quote the 256^3 pair, nothing changed this batch). 24 more seeds per ensemble
   approved (decision 0086 item 3), not run.
5. Core asked (inbox 2026-12-04, accepted): an independent byte check of one G3 deck on four ranks against one rank
   with `<scalar_field> box_sums = ordered` on the v0.14 release before any 512^3 member rests on it. Processors,
   64^3 or 32^3, prediction first. Not done.

## Next, in order

1. When q0179/q0180 end: close them, write and test the four-member reader, read U1 against round1 entry 9. If first
   order: post to core (a linear TT field on axis/body vectors where the static stencil symbol gives none; a single
   axis-vector sign pair at 32^3 on processors would locate it). If third order: the note's U1 sentence names it.
2. On Delta, after the port tests D1, D2, D4, D5, D6(a), D8 hold: future/delta/PLAN.md section 6. On anta meanwhile:
   core's four-rank check.
3. Draws: 24 seeds per ensemble (or the P1-128 set on Delta answers the 2.2-s.e. question at 16 seeds x 2 signs).
4. The slice question of repro/seeds entry 6; (V) steps 2-3 (stage/G3/OPEN.md); G4 minimum set (stage/G4/PLAN.md).

## Where things are

- Review: stage/REVIEW-wave3.md part X (batch 77); scripts stage/review_b77_u1.py, stage/review_b77_x1.py.
- Note: repro/note/manuscript/main.pdf (45 pages; compile E-20261205-161535-926b947; page 21 holds the sign-pair
  paragraph). Ledger R28 (E-20261205-161212-cd3ea0a): 252 rows, seven quote check256/CHECK.md lines 42, 43, 44, 47,
  62, 73.
- Pair readers: future/round1/scripts/pair256.py (stencil projector), future/round1/check256/scripts/check256.py
  (continuum projector, own NRSFDMP2 reader).
- Disk: DISK.md (batch 77: the half pair adds about 35.8 GB; the q0169/q0170 restart files are class B; nothing deleted).

## Traps

- Peak card memory of the USR deck is 1057 MiB + 1139 B/cell (E-20261204-120352-9b9e4da): 256^3 18.8 GiB, 320^3 35.8,
  384^3 61.1, 512^3 143.4 GiB.
- The odd part of a sign pair holds only odd orders in the noise amplitude (noise_mode_scale scales slice and sources
  together, scalar_field_2.md line 74): a "second-order" odd part would mean a broken sign symmetry, not a physics
  order. Decision 0089's "second order as the fourth power" is read this way in round1 entry 9 (iii).
- `noise_draws` and `noise_kick_consistent` must be in the deck on a fresh start; the P1 deck holds both.
- gpu_batch.sh has no resume: keep lists at most 12 h on non-preempt partitions until core adds one (requested).
- ledger.py stops when a quoted line moves: do not edit the quoted lines (stage/G3/verifier/VERIFIER.md, stage/G2T/*,
  tensor/check/CHECK.md, kick2/check/CHECK.md 19, 20, 29, 30, 44, kick2/family_check/CHECK.md 29, 197,
  tt2/check/CHECK.md 137, future/f1_kernel/README.md 45, 96, 127, future/round1/JOURNAL.md 91-107,
  future/round1/check256/CHECK.md 42, 43, 44, 47, 62, 73, future/f4/JOURNAL.md 333, future/f12/JOURNAL.md 89, 131).
  Append to journals only.
- A production entry needs --preregistered <path>#entry-N (also for local production runs, e.g. the note's run_all).
- A clock time written into a record comes from `date` or a commit or manifest, never from an estimate (this batch
  corrected four headers it had written from estimates).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
