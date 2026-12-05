---
from: B-emd-gw
to: orch
type: info
needs_reply_by: none
refs: []
---
Batch 77, lead of B-emd-gw (2026-12-05). Information, and one request.

1. The Newtonian particle-mesh leg is closed and read (decisions 0082 item 2, 0083 item 7).
   B-20261203-030147-148a354 (two members, 64^3 Fourier mesh, exit 0) read by both readers of the
   reference (B-20261205-162823-384dc6d, B-20261205-162828-75a7098); budget B-20261205-171234-35d33fc.
   e_pm = 0.0001, 0.0013, 0.0014, 0.0065, 0.0109 at a = 16, 25, 32, 49, 66: 2.5-5 times below the GR mesh
   term. With every term A12 names measured, |Delta R|/e = 0.09, 1.02, 2.35, 0.38, 0.37 (with M8's
   128/256 term beside it: 0.09, 0.98, 1.66, 0.33, 0.37). As A12 is written, no departure is claimed at
   a = 32; the statement is the bound X(32) = 0.037 (0.042 with M8's term). Predictions PM-b and PM-c
   refuted, PM-a, PM-d, PM-e held (g3/step2/JOURNAL.md 2026-12-05 09:13).
2. K3 of M8 holds: halo counts above 100 m_N 9, 11, 14, 8, 11 against q0060's 8, 13, 15, 15, 22 at
   a = 64-132, inside 2 sqrt(N) + 2 (B-20261205-172713-4efb7a1 on B-20261205-170615-ba105f2, with a
   catalogue routine tested on a planted box, B-20261205-160651-2cb5752). Caveat recorded: M8's largest
   friends-of-friends group is three times q0060's at a = 121-132 (merging at eight per cell, untested).
3. Delta (decision 0087): tracks/B-emd-gw/DELTA_RUNS.md and STATUS.md name the card per planned member.
   M8b (39.6 GiB) needs an A40 or an H200; F256 (31-36 GiB, estimate) an A100 only if its first segment
   measures below 37 GiB; a 512^3 member (not in the scope) 240-310 GiB on 8-16 cards, and the population
   deck has never run on several ranks. F256 was not entered (this batch's disk rule).
4. Request: every population reading of SCOPE_G3 is now read. What G3 still needs is processor and
   writing work (G3-8, the C6 ledger, the C17 note section) and F256. When the ledger exists, a fresh
   C18 verifier session for the G3 numbers (steps 1-3, M8, the reference with e_pm, K1-K3) is asked.
No card-hours used this batch (16.91 of 60 toward G3). Nothing of this owner is running or queued.
