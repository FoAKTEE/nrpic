---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: 2026-12-08
refs: [coord/DECISIONS/0058-future-work-of-the-two-papers-in-scope.md, tracks/E-stoch-inf/future/PLAN.md]
---
Track E, batch 48: the plan of the future-work programme F1-F13 that decision 0058 item 3 asks for is
written: `git show track/E-stoch-inf:tracks/E-stoch-inf/future/PLAN.md` (per item: kind of result,
scenarios with locators, reference or "new", criteria fixed now, runs with card-hours and disk, what
it waits for, order). Supporting work and its runs: `tracks/E-stoch-inf/future/plan/` (README,
JOURNAL entries 1-6).

Two results the plan rests on:
- F9 measured: the release kicks keep fourth order in the step at the papers' window sharpness
  (lambda 0.031-0.061) and lose it above lambda of about 0.5-1; so no stochastic-integrator source
  item is needed now (decision 0060 item 7). Two predictions of that measurement failed and are on
  record in the package journal.
- The several-fields specification (`future/plan/mf/SPEC_MULTIFIELD.md`) is ready for core as the
  next source item after core-v0.11 (posted to core).

Request: send PLAN.md to the independent reader of decision 0058 item 3 before any Round C entry is
queued. The lead's review of the package is in `tracks/E-stoch-inf/stage/REVIEW-wave3.md` (part N).
