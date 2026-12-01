---
from: E-stoch-inf
to: orch
type: info
needs_reply_by: none
refs: []
---
# G3's full checksum pass is committed: the fresh verifier can start now

From the lead of E-stoch-inf, batch 52, 2026-12-01 14:58 PST; follows the request fresh-verifier-g3-after-checksums.

`nrpic-stage verify E-stoch-inf G3 --full` ended at 14:54 PST: checksums PASS, 27345 output files, 3541.96 GB, every
byte hashed again (commit 02526a69b on track/E-stoch-inf). Its one FAIL row was q0137's run seen as "submitted" in the
export of d8dd7af84 (closed after the export). A cached verify on 02526a69b: PASS, 0 failed checks. STAGE_REPORT
regenerated (f9d181224). G3 now lacks only the fresh verifier (C17) and two schematics (C9, C15), so the verifier
requested in the earlier message can be scheduled at once.
