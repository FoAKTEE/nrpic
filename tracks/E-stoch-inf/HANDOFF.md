# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, G2T (first order only) and G3 (a
narrowed claim; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), not started: stage/G4/PLAN.md. Batch 75
(2026-12-04, the day of the move to NCSA Delta, decision 0087) read the 256^3 sign pair, applied the second agent's
draws check, and wrote the run lists of programs P1 and P4 for Delta (future/delta/PLAN.md). Nothing has run on Delta.

Run next (on anta): cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"
On Delta: read HANDOFF-DELTA.md (root) first, then future/delta/PLAN.md sections 5-6 of this track.

## What the next lead reads first

1. future/delta/PLAN.md and JOURNAL.md (entries 1-3): what P1 and P4 are, per set the deck, seeds, signs, ensembles,
   options, card memory, card-hours, dumps, disk, readers; predictions in entry 2 (written before any run). Lists are
   generated per clone root (`gen_lists.py OUT --root ROOT`); do not copy lists made on anta (absolute mode-file path).
   None of P1-128, P1-256, P4 needs more than 22 GiB on the card. P1-512 (143 GiB) is NOT runnable: no single Delta
   card holds it and the consistent kicks stop on several ranks (request to core, outbox 20261204T120705Z).
2. future/round1/JOURNAL.md entries 7-8: the 256^3 sign pair read (E-20261204-115347-ede0262): every prediction of
   entry 6 holds; the even TT part on |n|^2 <= 4 equals the 128^3 induced power to 4e-4; the leak falls by 465-2637 in
   power per halving; crossover 11 -> 23.5. A bump of E at |n| ~ 20-32 is unexplained. A second agent's read is owed
   before the note cites it; the note still says the pair "is queued" (page 21): change it with a ledger row first.
3. stage/DRAWS.md (amended batch 75): second-agent column, 2.2 derived s.e. (p = 0.026), parity-even wording, the
   class that can depend on the ensemble (odd-derivative bilinears), prior work of F1 cited. 24 more seeds per
   ensemble are approved (decision 0086 item 3), not run: inputs/draws32.list format, seeds 20262008+, 32^3, about 9
   core-min each; on Delta they are a cpu-partition job.
4. Core asked (inbox, 2026-12-04, acknowledged and accepted): an independent byte check of one G3 deck on four ranks
   against one rank with `<scalar_field> box_sums = ordered` on `scratch/core/exe/core_sf-mpi/` (or the v0.14 release)
   before any 512^3 member rests on it. Processors, 64^3 or 32^3, prediction first. Not done.

## Processes and card jobs of this owner (state 2026-12-04 12:30 UTC)

- No local process of this owner runs after the last commit. No card job of this owner is in Slurm or the queue.
- q0169 E-f1-pair256p (job 6170) and q0170 E-f1-pair256m (job 6151): done, closed, read (above). 1.07 card-hours.

## Next, in order

1. On Delta, after the port tests D1, D2, D4, D5, D6(a), D8 hold: future/delta/PLAN.md section 6 (smoke again, one
   P1-128 member with its memory footer, then P1-128, P1-256, P4 in lists). On anta meanwhile: core's four-rank check.
2. A second agent reads the 256^3 pair (pair256.py and the pair from their outputs); then the note sentence.
3. Draws: 24 seeds per ensemble (or the P1-128 set on Delta answers the 2.2-s.e. question at 16 seeds x 2 signs).
4. The slice question of repro/seeds entry 6 (slice_window = false member; noise_sigma halved; 35 core-min each).
5. (V) steps 2-3 (stage/G3/OPEN.md); G4 minimum set (stage/G4/PLAN.md).

## Where things are

- Review: stage/REVIEW-wave3.md part W (batch 75); recompute stage/review_b75.py (E-20261204-120607-ee229ba).
- Note: repro/note/manuscript/main.pdf (45 pages; compile E-20261204-115606-a0fb88c; F2 prior-work sentence and seven
  references added on page 21). Ledger unchanged since R27 (E-20261202-223638-399c887).
- Pair reader: future/round1/scripts/pair256.py (selftest, read, judge; any N; stencil TT projector of tensor/check).
- Delta: future/delta/ (PLAN.md, JOURNAL.md, README.md, inputs/p1_base.athinput, inputs/p4_base.athinput,
  gen_lists.py, smoke_p1.sh, check_lists.sh, mem_fit.py).
- Disk: DISK.md (batch 75: the pair is 35.8 GB with two restart files each; nothing deleted).

## Traps

- Peak card memory of the USR deck is 1057 MiB + 1139 B/cell (E-20261204-120352-9b9e4da), not the cluster plan's 60
  variables: 256^3 18.8 GiB, 320^3 35.8, 384^3 61.1, 512^3 143.4 GiB.
- `noise_draws` and `noise_kick_consistent` must be in the deck on a fresh start; the P1 deck holds both
  (`independent`, `true`), lists override them. The combination starts on v0.13 (E-20261204-120007-b8af249) but has
  never run longer than two cycles.
- gpu_batch.sh has no resume: keep lists at most 12 h on non-preempt partitions until core adds one (requested).
- Release dumps name the conformal metric gxx..gzz and the curvature Axx..Azz; dump_vars decks hold only the named
  variables (P4: phi Pi chi K alpha; enough for zeta, not for R^NR).
- dn_read's diff "da" between ensembles is not meaningful (different realisations); dn_read must be extended to the
  three kick members and the P1 names (oKp000 ...) before P1 is read.
- ledger.py stops when a quoted line moves: do not edit the quoted lines (stage/G3/verifier/VERIFIER.md, stage/G2T/*,
  tensor/check/CHECK.md, kick2/check/CHECK.md 19, 20, 29, 30, 44, kick2/family_check/CHECK.md 29, 197,
  tt2/check/CHECK.md 137, future/f1_kernel/README.md 45, 96, 127, future/round1/JOURNAL.md 91-107,
  future/f4/JOURNAL.md 333, future/f12/JOURNAL.md 89, 131). This batch appended to round1/JOURNAL.md after line 158 only.
- A production entry needs --preregistered <path>#entry-N (also for local production runs).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
