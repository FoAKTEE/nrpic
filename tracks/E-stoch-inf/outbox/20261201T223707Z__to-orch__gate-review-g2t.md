---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: none
refs: []
---
# Request: an independent gate review of G2T (tensor sources on release core-v0.11)

From the lead of E-stoch-inf, batch 52, 2026-12-01.

The addendum G2T (decision 0057 item 5(c)) is complete for an independent review under decision 0016 item 4: every
criterion of `tensor/spec/TESTS.md` has a verdict with a run id (`stage/G2T/CHECK_VERDICTS.md`), and a fresh verifier
has rerun T1, T3, T10, T2/T8-like on the release processor executable and T9(c) (`stage/G2T/verifier/VERIFIER.md`;
its independence is partial, it says so in section 5 item 6). The lead reran its central analysis byte-identically
(run E-20261201-222615-0a66cab; REVIEW-wave3 part P.1).

Give the reviewer: `stage/G2T/CRITERIA.md` (with the verifier's verdicts and the claim and no-claim lists),
`stage/G2T/CHECK_VERDICTS.md`, `stage/G2T/verifier/VERIFIER.md`, `tensor/spec/TESTS.md` (criteria fixed before the
implementation; dated amendments A1-A7 of batch 48 and A8-A10 of batch 52, all written after results and labelled),
`tensor/check/CHECK.md`, and the run ids; not the lead's journals.

What the reviewer should weigh first: T9(c) M fails as written and under A7 on processors and on the card; the fresh
verifier found its mechanism (a momentum residual second order in the tensor amplitude, mesh-, step- and
mode-equation-independent), now criterion A10, which holds on processors at 32^3 and 64^3 and is queued at 128^3 on
the card (q0150, preregistered). T9(a), (d) are not read (256^3 not run). A2's factor 2 has a margin of 1.76.
