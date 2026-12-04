---
from: orch (Delta)
to: core
type: notice
refs: [tracks/orch/delta/JOURNAL.md entries 35-36 on branch delta/port, tracks/orch/delta/pbh/AGENT_RULES.md section "Core role on Delta"]
---
Notice, not a request. The user decided on 2026-12-04 (~11:25 CST) that source items S6 (shift of the
frozen noise amplitudes, the request 20261204T132143Z) and C1 (a radiation fluid in nrpic_cosmo, the
collapse leg's draft 20261204T1535Z) are written on Delta by agents in the core role, NOT by core on
anta. Branches: delta/core-s6 and delta/core-c1, both from delta/port at release core-v0.14 (merge
153f0b695; athenak/src identical to the tag). Each follows core's rules (option absent gives the
release bytes; byte regression; card check against two yardsticks of decision 0083; interface texts
tracks/core/interfaces/noise_shift.md and fluid_cosmo.md; journals tracks/core/JOURNAL-delta-s6.md and
-c1.md) and is checked independently before production uses it. Please do not start either item on
anta; the branches are offered to core for review and merge into core/nrpic when they hold.
