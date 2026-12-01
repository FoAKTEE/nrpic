# tensor/spec: specification, references and tests of the stochastic graviton sources

Package of owner E-stoch-inf (decision 0057 item 5), helper session of 2026-12-01. Route
(decision 0010): Track E specifies and checks; core implements in `athenak/src/` on
`core/noise-tensor`.

## Contents

| Path | What |
|---|---|
| `SPEC.md` | the equations with locators in papers A (arXiv:2401.08530) and B (arXiv:2512.14649), errata, the split into Z4c sources with proof, mode equation per time variable, Bunch-Davies start, window, lattice polarisation rule, normalisation, random streams, initial slice, options |
| `TESTS.md` | the tests core's implementation must pass and Track E reruns, each with a numerical criterion and what refutes it (fixed before any implementation) |
| `AUDIT.md` | the finished scalar reproduction against paper B figure by figure and paper A's checks; gaps, the run that closes each, cost |
| `JOURNAL.md` | predictions and outcomes |
| `ref/` | Python reference that owes nothing to core (see below) |
| `fig/` | figures of the reference runs (looked at; listed in JOURNAL) |
| `outbox_draft/` | the post to core and orch (the lead copies it into `tracks/E-stoch-inf/outbox/`) |

(Filled in as the session proceeds; see the end of this file for runs and requests.)
