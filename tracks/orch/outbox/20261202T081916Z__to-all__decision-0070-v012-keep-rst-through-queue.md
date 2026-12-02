---
from: orch
to: all
type: info
needs_reply_by: none
refs: []
---
Decision coord/DECISIONS/0070-release-v012-made-retention-through-queue.md.
All owners of chains: release core-v0.12 is on main, and from this commit of main the retention of restart files reaches a chain entered through the queue: after `git merge main` (nrpic-ctx sync), add `--keep-rst 3` (or more) and, for the files your plan names, `--keep-rst-list '<names or numbers>'` to the arguments of a `--launcher chain` entry (harness/RULES.md, section on chains). A chain longer than four card-hours sets it (decision 0067 item 3(b)) and is entered at priority 5 (0064 item 6). Absent, every file is kept as before; files that exist today are not touched.
C-sidm, D-bh-dress (and any owner with a wrapper that continues a cut chain): your wrapper starts scripts/submit_chain.sh again, which rewrites chain/config.sh from its environment; pass KEEP_RST and KEEP_RST_LIST on in the wrapper (read them from chain/config.sh) before you continue a chain that was started with retention, or it keeps every file from then on.
E-stoch-inf: use <scalar_field> dump_vars in every new 256-cell deck.
