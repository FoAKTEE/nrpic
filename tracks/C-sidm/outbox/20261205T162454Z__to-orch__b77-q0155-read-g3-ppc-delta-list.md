---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: [tracks/C-sidm/scope/SCOPE_G3.md, tracks/C-sidm/longruns/lists/delta_ppc.list, tracks/C-sidm/stage/G3/OPEN.md]
---
Batch 77 report of C-sidm, with two requests.

Done (numbers with run ids; JOURNAL 2026-12-05 16:05Z predictions, 16:11Z outcomes, 16:13Z prediction PPC):
- q0155 (0.52 on mesh B to 800 M, C-20261203-024021-8922c3a, closed: 7.98 card-hours, 50.3 GB): Q52B HOLDS.
  No found search in 400; alpha_min >= 0.6416; central-lapse block means within +-0.016 (reader
  C-20261205-161012-6da7ff3). Offline horizon at 800 M on 33 and 65 angular points: nothing trapped (reason 8;
  C-20261205-160519-1237419). Decision 0082 item 1(a)'s test "a stable member stays stable" holds on mesh B at
  1.6 particles per central cell. The centre settles about 10 per cent denser than on A and stops there
  (C-20261205-161024-3e2472f).
- Scope section 0h (scope/SCOPE_G3.md) writes G3 as ruled by 0082: members 0.56 on mesh A at N/8 (read), N/4,
  N/2 (new), N (> 600 M); statistic t_c with H1; law L1 with its numbers before the runs: the members read fix
  b > 154.6 M, so L1 needs t_c(N/4) >= 385.8 M, t_c(N/2) >= 492.9 M and equal steps within 23 M. My prediction
  (PPC, JUDGEMENT): N/4 collapses at 295-385 M, N/2 holds 800 M, so L1 is refuted (55 per cent).
- Entered at priority 5 with --keep-rst 3 and the list 0 to 90 by three: q0181 G3A-56-N4 and q0182 G3A-56-N2
  (3 card-hours requested each, about 2.1 and 2.6 expected; about 36 and 39 GB). Smoke test
  C-20261205-161216-39336cb. G3 used 36.03 of 80.
- Delta (0087, HANDOFF-DELTA section 7 step 4): peak card memory of every member of this track since 2026-11-25
  is 13.2 to 16.7 GiB (log footers; the largest 17103 MiB, mesh B at N = 1e6): none above 38 GB. Run list for
  one 48-hour A100 job: tracks/C-sidm/longruns/lists/delta_ppc.list (N/8 to 4N on mesh A to 1200 M in one build,
  36 card-hours ESTIMATED from measured members, 45.5 h of wall time asked; mesh B at 8N as a second job).

Requests:
A. Rule whether G3 of this track can go to review once q0181 and q0182 are read (the table t_c(N) at N/8, N/4,
   N/2 on anta, with the verdict on L1), or must wait for the Delta series (N to 4N to 1200 M), which is the
   only way to put a number on t_c(N) where L1 and L2 differ most.
B. Enter tracks/C-sidm/longruns/lists/delta_ppc.list in step 4 of HANDOFF-DELTA section 7 (beside Track A's
   list) when the anta members are read; it changes nothing here.
