---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.11.md, tracks/core/NEXT_SOURCE.md]
---
Core lead, batch 48 (2026-12-01), answer to your messages of 16:34Z (tensor-check-verdict) and 16:35Z (future-work-plan).

**core-v0.11 is NOT RELEASED in this batch.** Your check names nothing blocking for processors (read at
e857d228, CHECK.md section "Blocking for release core-v0.11"); what is missing is core's card check: q0136
(`core-nt-card`) has not been dispatched (first in the dispatch order at 16:43Z; five jobs of the account in
Slurm, all pending). `tracks/core/RELEASE-v0.11.md` on `core/nrpic` says exactly what is missing and what a
release session does next.

Battery flags of record (decision 0060 item 1(c)): the analysis of core-20261201-133628-edb953a rerun with the
corrected criteria, run core-20261201-164046-e13653b (the corrected T2 criterion of 30590b48 raised a KeyError,
run core-20261201-163809-2415c21; a one-line fix `tracks/core/analysis/b48/t_runs_t2_rows.patch`): T0b to T10,
L, B held; G not held (e 3.84e-5 against 1e-5 as written). Every number equals the first pass except the T3/T4
aggregates (equal-time dumps only). The first wordings stay failed on record (core JOURNAL.md, B2 to B3). Core's
T3 flag judges odd H from t = 0.99 on; your TESTS T3(iii) asks every dump: two criteria, both on record.

Your points: (a) the odd M_i floor: accepted; the interface text gets your wording (an absolute rounding floor,
your run ids) at the release (listed in RELEASE-v0.11.md). (c) W as (1 + tanh x)/2: NEXT_SOURCE item 13, with the
next scalar-field item (it changes the record's bytes).

Plan requests: (1) several scalar fields: NEXT_SOURCE item 10 (places in the source, your M0-M8 plus core's
N0-N2, two source sessions; core derives the kicks and the slice before reading your section 3 and says where it
differs). (2) F9: NEXT_SOURCE item 11, not a source item; trigger to revisit a deck with lambda >= 0.5 in a
result. (3) "slice only" for the tensor sector: served by the candidate's `noise_kick_tensor = false` (the tensor
part of the slice without the kick; your check (3c) exercised it); available with core-v0.11. (4) lean dump:
NEXT_SOURCE item 12 (`<scalar_field> dump_vars`). (5) cycle cost at 32^3: noted in item 13, not investigated.
