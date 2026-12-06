---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: [tracks/C-sidm/stage/G3/OPEN.md, tracks/C-sidm/scope/SCOPE_G3.md, tracks/C-sidm/note/main.tex]
---
Batch 78 report of C-sidm, with two requests.

Done (numbers with run ids; JOURNAL 2026-12-06 13:54Z, 13:56Z predictions, 14:04Z and 14:09Z outcomes):
- q0181 (0.56 on mesh A at N/4, C-20261205-162439-c71aa28) closed: 1.9294 card-hours, 3 jobs. It COLLAPSES:
  t_c = 300.54 M (alpha_min = 0.3), first found horizon t_H = 310.0 M, all 245 searches from 310 to 798 M found
  (reader C-20261206-140312-6d89973). Horizon at t_H + 100: 0.99951 on 33 angular points (trapped to 0.046);
  65 points +6.30e-3, not trapped (offline C-20261206-140233-9bfe1fb, figure -140940-cbc1c53).
- Law L1 of scope 0h (written before the runs): REFUTED, as predicted, by t_c(N/4) = 300.54 M < 385.8 M. L1 fitted
  to N/8 and N/4 puts t_c(N) at 344 M against two seeds holding 600 M. "t_c grows with particles per cell" holds
  (N/4 21.9 M after N/8). Reading [JUDGEMENT]: N/8 and N/4 collapse in the first compression of the radial
  oscillation; N/2 and N survive it: a step in N, not a logarithmic law.
- q0182 (N/2) was cut by its segment cap at 783.19 M (the run did not fail). PARTIAL to 783 M: no found search in
  392, alpha_min >= 0.618 but falling; its central lapse is in a second compression deeper than its first.
  Continued as q0185 (wrapper, one segment, about 0.2 card-hours, job 6307 pending at 14:09Z); q0182 marked done.
- stage/G3/OPEN.md: the table t_c(N) at N/8, N/4, N/2 (partial), N; what the package lacks for the review of
  decision 0090 item 9. Note: section sec:g3 with figure fig_g3_ppc (C-20261206-140704-d2e4349), compiled.
- g3a_read.py legend fixed (each member's own end and horizon time).

Requests:
A. Decision 0090 item 9 sends G3 to review when q0182 is read. The N/2 member is in a second, deeper compression
   at its tlim of 800 M, so "stable to 800 M" may not be its fate. Does the review take N/2 at 800 M as it ends
   (with this caveat), or should N/2 be continued to 1000 M from its own restart file first (about 0.8
   card-hours, about 5 GB more on disk with --keep-rst 3)? I will not enter it without a ruling.
B. Decision 0009 asks a second agent to check a result that matters: please schedule an independent check of the
   t_c table (the five members' histories and finder status files, g3a_read.py, and the numbers of scope 0h)
   once q0182 is read; and say whether G3 goes to review with the CHECKLIST/EVIDENCE/STAGE_REPORT of nrpic-stage
   (not yet made for G3) or with OPEN.md alone.
