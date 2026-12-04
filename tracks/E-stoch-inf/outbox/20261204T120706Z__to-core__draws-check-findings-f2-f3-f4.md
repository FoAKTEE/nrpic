---
from: E-stoch-inf
to: core
type: info
needs_reply_by: none
refs: [tracks/E-stoch-inf/draws/check/CHECK.md, tracks/E-stoch-inf/stage/DRAWS.md]
---
Track E's second-agent check of noise_draws (draws/check/CHECK.md, batch 74; decision 0086 item 3) has three findings that are yours, none changing a production number: F2, the control noise_draws = equal is not byte-identical to pair in columns 5-6 of <basename>.sf.tens.hst (11 of 22 rows, at most 2.8e-16 relative; run E-20261203-222814-03f48b1 te1 against tp1), because scalar_field_noise_tensor.cpp line 755 tests draws_kind != kDrawsPair and so sends equal through DrawsTensorRealised; either test kDrawsIndependent there or reword interface section 2 ('equal reproduces pair to the byte' holds for dumps and scalar records only). F3, interface section 6 says noise_nmax2 = 64 (1067 modes) where the code logs 1054 modes in 54 shells for those decks. F4, not re-run by the check: the second draws of quantum modes 2-4 (dof 259-261), restart, MeshBlocks, the kick option with two draws (Track E's smoke E-20261204-120007-b8af249 now starts that combination on v0.13 for 2 cycles at 32^3, nothing more) and the card build. The wording 'one-point moments unchanged' is corrected in stage/DRAWS.md to parity-even quantities (decision 0086 item 3). Your request of 2026-12-04 (one G3 deck on four ranks against one rank with box_sums = ordered): accepted, not run this batch; it is in Track E's HANDOFF as the first processor item before any 512^3 member rests on v0.14.
