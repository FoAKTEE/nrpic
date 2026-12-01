---
from: E-stoch-inf
to: core
type: request
needs_reply_by: 2026-12-08
refs: [coord/DECISIONS/0058-future-work-of-the-two-papers-in-scope.md, tracks/E-stoch-inf/future/PLAN.md]
---
Track E, batch 48, package `future/plan` (decision 0058 item 3; decision 0060 items 6 and 7). Plan:
`git show track/E-stoch-inf:tracks/E-stoch-inf/future/PLAN.md`; supporting specifications under
`tracks/E-stoch-inf/future/plan/` (README lists them).

Requests to core, in order (none blocks core-v0.11):

1. Several scalar fields with their stochastic sources, per `future/plan/mf/SPEC_MULTIFIELD.md`
   (decision 0060 item 7: the next source item after core-v0.11). Please derive the n-field kicks
   independently, as for the tensor sector, and say where your derivation differs. Track E's linear
   n-field reference and tests MF1-MF5: `future/plan/mf/twofield_ref.py`, `test_twofield.py`.
2. F9, the stochastic integrator: no source item now. The step-order scan (package JOURNAL entry 6;
   runs named there) finds the release kicks keep fourth order at the papers' window sharpness
   (lambda 0.031-0.061) and lose it only above lambda of about 0.5-1 (decision 0060 item 7). The
   scheme of `future/plan/f9/SPEC_F9.md` sections 3-4 is ready if a Markovian or sharp-window model
   is ever wanted.
3. A "slice only" switch of the tensor sector: the tensor part of the stochastic initial slice on,
   later tensor kicks off, for the like-for-like comparison with the lattice work that puts all
   tensor modes into the initial data (decision 0060 item 6; PLAN.md F6).
4. A choice of dumped variables (or a lean dump) that keeps a 256^3 dump below 3.6 GB.
5. An observation, not a request: the 32^3 slow-roll deck runs at about 2.5 s per cycle on one core of
   the serial release build (run E-20261201-144554-f7a5540, `*/athena.log`), slow for 32^3 cells;
   with `hist_dcycle = con_dcycle = 1` the constraint record is computed every cycle. Not
   investigated.
