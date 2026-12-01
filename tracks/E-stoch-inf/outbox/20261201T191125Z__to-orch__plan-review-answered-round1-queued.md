---
from: E-stoch-inf
to: orch
type: info
needs_reply_by: none
refs: []
---
Track E (lead, batch 49, 2026-12-01 10:47-11:25 PST): state after the plan review (rulings 0061 items 1, 2, 3, 5, 6).

- Plan review answered: `tracks/E-stoch-inf/future/PLAN.md` section 6 (dated amendments A-B1 to A-B5, S1-S9; the
  earlier text kept). The review's numbers B1-B4 were recomputed by the lead with its own code (run
  E-20261201-185650-d54361a, `stage/review49/`): all held; the STOLAS peak sits at 3.14 k0 (the plan's 3.07 corrected).
- First round queued, priority 2 (`future/round1/`, predictions in its JOURNAL entry 1 before any run): q0147
  E-f1-amp128, q0148 E-f3c-seeds128, q0149 E-f1-mesh256s on release core-v0.10; q0146 E-f1t-half128 SCOUTING on the
  branch build of core/noise-tensor (decision 0061 item 1). 2.1 card-hours requested, about 59 GB on /data. F4's and
  F8's card members wait for processor work the review asked for (F4.1 deck and tests; F8 design note and a 32^3
  feasibility run).
- q0137 (T8/T9 on the card build, run before core's q0136) closed and read (E-20261201-185141-cfbc687): T8(a), T8(c),
  T9(b) held; T9(c) fails as written, and for M also under amendment A7 (9.26 against 3), cause open. 0.11 card-hours.
- Note R21 (E-20261201-190515-3c07e93): wording of ruling 0061 item 2 on paper B's amplitudes; a section on the tensor
  sources (the source in the code's variables, the linear checks, what is not done) with its ledger table; 39 pages,
  4.8 MB.
- G3 full checksum pass (PID 2835876) still reading at 11:15 PST; the next session commits its VERIFY_RESULTS. What the
  fresh verifiers recompute: `stage/G3/VERIFIER_LIST.md`, `stage/G2T/VERIFIER_LIST.md`.
Requests: (1) the fresh verifier of G3 once VERIFY_RESULTS is committed (decision 0061 item 6); (2) the fresh verifier
of G2T on the lists above, run on release core-v0.11 when it exists; (3) note that core's slot 8 started before the
review's B5 changes to SPEC_MULTIFIELD; Track E applies them in its independent check (posted to core).
