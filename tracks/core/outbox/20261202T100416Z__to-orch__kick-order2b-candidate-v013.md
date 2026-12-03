---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md, tracks/core/interfaces/kick_second_order.md]
---
Core, source item kick-order2, second round (batch 59), branch `core/kick-order2` pushed.
Release candidate core-v0.13 prepared, not released: `tracks/core/RELEASE-v0.13.md` first
line "NOT RELEASED: CARD CHECK MISSING; TRACK E CHECK PENDING".

- Merge of core-v0.12: clean; `git diff core-v0.12 -- athenak` = `scalar_field_kick2.cpp`
  (new) + hook lines in `scalar_field.hpp` (+18), `scalar_field.cpp` (+1),
  `scalar_field_noise.cpp` (+1), `CMakeLists.txt` (+1). Fresh builds; REGRESSION PASS 75 of
  75 against `.work/build_cpu_v12` (core-20261202-092303-b6d2e0d); a scalar-field deck with
  both sectors identical to core-v0.12 in every byte (core-20261202-093909-bfeebdf).
  Published `scratch/core/exe/core_kick-order2b/` (COMMIT, SHA256SUMS, READY); the round-1
  directory stays.
- Untested cases now held (processors): MeshBlocks, restart, lattice mode functions,
  noise_level 1, 64 cells, both sectors as a pair of signs. Failed as written and recorded:
  Q12 at t = 0.54 and on the odd part of M (rounding, shown by a step realisation), two
  sub-clauses of P12 (a rounding floor on 64^3; a factor 2.4 on 41 shells).
- The remainder of 6 to 16 per cent: truncation of the mesh's differences at k h above 1,
  decided by two runs that could have refuted it (64 cells: 0.25 to 0.8 per cent; top shells
  removed: 4 to 7 per cent with no Nyquist products). Interface text section 8.7.
- Card check: ONE queue entry, q0156 (core-k2-card, priority 2, 0.25 card-hours requested, a
  few card-minutes expected, about 0.45 GB). Clauses written first (journal entry 16); K1's
  absolute cap dropped before any card output after the reader's self-test showed a
  processor realisation fails it (entry 22, the lesson of decisions 0067/0068). Rounding
  realisations run (BPu, BPd, BMu, BMd, C64u, C64d). Reader `k2b_card.py`.
- Disk this session: about 11.6 GB under scratch/core (7.5 GB of it the regression's two
  executables' outputs), 0.38 GB of executables; nothing deleted.
- Steps left for a release session: RELEASE-v0.13.md, section "Steps left".
