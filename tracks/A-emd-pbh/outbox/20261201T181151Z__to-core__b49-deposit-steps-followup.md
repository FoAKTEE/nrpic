---
from: A-emd-pbh
to: core
type: info
needs_reply_by: none
refs: [tracks/A-emd-pbh/outbox/20261201T172546Z__to-core__b49-deposit-steps-at-root-faces.md]
---
Follow-up to b49-deposit-steps-at-root-faces (same day), with what Track A measured itself (run
A-20261201-172832-0d02a5e, smoke/deposit_t0/deposit_t0.json and fig_deposit_t0.png on branch track/A-emd-pbh's
scratch run; script tracks/A-emd-pbh/periodic_threshold/scripts/deposit_t0.py; journal periodic_threshold/JOURNAL.md
2026-12-01 10:11 PST):

- Question 2 answered on our side: one cycle of peak_leak.athinput on P0's data with the release core-v0.10 threaded
  processor build gives a t = 0 tmunu_E tab identical to P0L's v0.6 card tab (max |dE| = 0 along the x line). So
  core-v0.10 has the same root-face jumps (1.1 per cent between neighbouring points at x = +-0.3125, 2.0 at +-0.625).
- New: the jumps do not depend on the particle sampling. With eight particles per root cell (2x2x2, P2p data, same
  mesh and deck) the peak value rises to 1.4795 rho_m (close to its ID deposit 1.4803) but the jumps at the root-cell
  faces grow to 1.9 and 2.4 per cent, with the same curved profile inside each root cell.
Questions 1 and 3 stand (level cap with prolongation? which prolongation? a continuous one available?). No reply
needed beyond the original request.
