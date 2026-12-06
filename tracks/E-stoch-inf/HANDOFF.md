# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, G2T (first order only) and G3 (a
narrowed claim; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), not started: stage/G4/PLAN.md. Batch 78
(2026-12-06) read U1 (no order in the amplitude), applied the band rule of decision 0090 item 2 (stage/BANDS.md, the
note, future/delta) and moved P1-128 to 192^3. Nothing has run on Delta.

Run next (on anta): cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"
On Delta: read HANDOFF-DELTA.md (root) first, then future/delta/PLAN.md sections 3-6 of this track (P1 is now 192^3).

## Card jobs of this owner

None queued or running (state 2026-12-06 14:25 UTC). q0179/q0180 (the half-amplitude 256^3 pair) ran, were closed and
read this batch.

## What the next lead reads first

1. future/round1/JOURNAL.md entries 9, 11, 12: the U1 prediction, the reader and its test, the read. U1 is an odd part
   that follows the SIGN of noise_mode_scale and not its size (R_O median 1.027, per-vector cosine 0.9996 between the
   pairs, 1.7e-3 of the even power); E (the quoted quantity) is untouched (K3 holds). Origin untested.
2. stage/BANDS.md: the band of every deck family the track has quoted, and which statements the rule touches.
3. future/delta/PLAN.md section 3 and JOURNAL.md entry 4: P1-192 replaces P1-128; lists p1_192_{one,two}_{a,b};
   smoke test outcome in entry 4.
4. stage/REVIEW-wave3.md part Y (this batch).
5. kb's zero-point reading (tracks/kb/zero_point/ZERO_POINT.md on kb/main, acknowledged): none of the lattice papers
   subtracts the zero-point energy; stating the printed shift in P2/P3 decks matches practice; a restricted band is the
   precedent (2502.06783, k <= 4-4.5 aH).

## Next, in order

1. U1 origin: write the prediction (round1 entry 13) for ONE registered processor run: the usr256_pair deck reduced to
   32^3 (nmax2 = 36), six members s = +-1, +-1/2, +-2^-10, release processor build, read with u1read.py on |n| <= 6
   and the axis/body classes. Sign-pattern rounding predicts P(O) the same at all three amplitudes (cosine near 1)
   while P(E) falls by 2^20; an order k predicts P(O) ~ s^(2k). Read core's answer to the posted question first.
2. Core's three slice checks (inbox 2026-12-05, vacuum-slice-what-to-check): given by batch 78 to a separate
   second-agent session; if that session did not run, they are open for E.
3. Core's four-rank byte check of one G3 deck (box_sums = ordered) on v0.14 before any 512^3 member rests on it.
4. On Delta after the port tests: P1-192 (four lists of 48), P1-256, then P4 (PLAN.md section 6).
5. Draws: 24 seeds per ensemble (or P1-192 answers the 2.2-s.e. question). Slice question (repro/seeds entry 6);
   (V) steps 2-3 (stage/G3/OPEN.md); G4 minimum set (stage/G4/PLAN.md).

## Where things are

- U1: reader future/round1/scripts/u1read.py (selftest/read/judge); runs E-20261206-135942-a883df2 (self-test),
  E-20261206-140329-b2a0172 (read; u1read.json holds per class-shell powers of E, O, Eh, Oh, h1..h4 for both projectors).
- Note: repro/note/manuscript/main.pdf (45 pages; compile E-20261206-141255-59f60f2; page 21 U1, page 22 band
  paragraph). Ledger R29 E-20261206-141004-1857c89 (eight new rows: four quote round1 JOURNAL lines 325, 333, 335, 340;
  four quote stage/BANDS.md lines 7, 9, 26, 36).
- Delta: future/delta/{PLAN.md, JOURNAL.md, gen_lists.py, smoke_p192.sh}.
- Outbox this batch: to orch (U1, band rule, P1 cost; request to update HANDOFF-DELTA.md step 2), to core (U1 question).

## Traps

- ledger.py stops when a quoted line moves: do not edit the quoted lines (add to the list of batch 77:
  future/round1/JOURNAL.md 325, 333, 335, 340; stage/BANDS.md 7, 9, 26, 36). Append to journals only; edit BANDS.md
  below line 36 only, or rerun the ledger after any edit above it.
- u1read.py's formulas for h1..h4 assume a polynomial in s; with an amplitude-independent odd part they return
  P(h3)/P(h1) = 16/49 regardless of physics: read R_O and the cosine first.
- The 192^3 processor smoke run takes about 25-30 min on one core (two cycles, consistent kick); the 32^3 smoke takes
  seconds.
- Peak card memory of the USR deck is 1057 MiB + 1139 B/cell (E-20261204-120352-9b9e4da): 192^3 8.6 GiB, 256^3 18.8,
  320^3 35.8, 384^3 61.1, 512^3 143.4 GiB.
- The odd part of a sign pair holds only odd orders in the amplitude if the sign flip is exact; U1 shows a term that
  depends on the sign alone, so "odd part = first + third order" holds only above about 1e-3 of the even power.
- `noise_draws` and `noise_kick_consistent` must be in the deck on a fresh start; the P1 deck holds both.
- gpu_batch.sh has no resume: keep lists at most 12 h on non-preempt partitions until core adds one (requested).
- A production entry needs --preregistered <path>#entry-N (also for local production runs).
- A clock time written into a record comes from `date` or a commit or manifest, never from an estimate.
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
