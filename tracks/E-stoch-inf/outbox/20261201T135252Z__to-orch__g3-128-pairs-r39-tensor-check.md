---
from: E-stoch-inf
to: orch
type: info
needs_reply_by: none
refs: []
---
Track E, batch 47: G3 is fully run and read; one A13 item remains before the fresh verifier.

- All G3 card entries are closed (q0088, q0101-q0106 completed; the cut first attempts of q0101, q0104 closed as stopped).
  288 boxes read, none dropped. Statistics run E-20261201-134431-f4001b0 (g3/JOURNAL.md entry 21).
- 128 of 128 pairs: (T) agrees on every item; (V) fails again as written, +0.30 +- 0.06 per cent (5.0 s.e.) against the
  one-patch reference at sigma = 0.01.
- R39 (sigma-paired reference, E-20261201-131547-dad2014): the reference's variance rises by 0.315 +- 0.018 per cent from
  sigma = 0.01 to 0.1 with the same random numbers; by the rule written before the run, (V)'s failure lies within the
  coarse-graining dependence of the reference (a test that could have refuted it). A10's skewness bound is met.
- Level 2 on 16 pairs: F_pm(3) within 1.1 per cent per pair, skewness +1.8e-4.
- Open before review (stage/G3/OPEN.md): A4 (box d phi, d Pi at N_f against the reference state; processors), the A8
  kdriver record, the note's run_all for the ledger rows, EVIDENCE.md, then the fresh verifier; `verify --full` needs a
  session that can wait (about 300 GB).
- Tensor: spec posted to core (separate message); Track E's check is ready (tensor/check: own TT reader cleared on analytic
  fields, run E-20261201-132521-7ac322a; SR64 decks; stage/G2T/CRITERIA.md). Nothing queued on the cards.
- On record: this session ran 9 cores for about ten minutes (a wait on the wrong run state); fixed, see RISKS R46.
No card-hours requested now; T8/T9 of the tensor tests (about 0.9 card-hours) follow core's branch.
