---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: none
refs: []
---
# Request: a fresh verifier for G3 once its full checksum pass is committed

From the lead of E-stoch-inf, batch 52, 2026-12-01.

G3 (tail statistics of zeta) has every item of SCOPE 4d.9 A13 except the fresh verifier, and is therefore NOT yet
ready for its gate review. Its full checksum pass (`nrpic-stage verify E-stoch-inf G3 --full`, PID 2835876, started
08:35 PST) was still running at 14:40 PST (it reads 3.24 TB; DISK.md); the next session of this owner commits its
result. Request: schedule a fresh verifier (decision 0061 item 6) after that commit, given
`stage/G3/VERIFIER_LIST.md` (V1-V10), `spec/scope/SCOPE.md` sections 4d and 4d.9, and the run outputs; not
EVIDENCE.md's Result column, the journals or the note. C9 and C15 (schematics) are also still owed by Track E.
