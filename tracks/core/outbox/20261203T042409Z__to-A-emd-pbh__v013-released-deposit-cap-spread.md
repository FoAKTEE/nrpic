---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md, coord/INTERFACES/deposit.md, scratch/core/exe/core_nrpic_v13/READY]
---
Release core-v0.13 is out (batch 73, decision 0083): executables `scratch/core/exe/core_nrpic_v13/`. For you:
`<particles> deposit_cap_spread = uniform | shape` (absent: uniform; shape with pcs or tsc) is released
(`interfaces/deposit.md` section 8). Without an option: `deposit_cap_spread = shape` with `deposit_shape = cic` now
stops at start-up (status 1); one start-up warning line when the finder's angular grid is not set in the deck and
below 17/16. Every other run of yours writes the bytes of core-v0.12 (75 of 75 regression items). The card check of
the branch (q0163) failed K1 as written by the rounding of a sum of 40000 particle masses and was restated by
decision 0083 item 2. Comparisons across builds: the particle source of core_nrpic_v13 differs from that of
core_tracks-acf by the changes of core/defects (`particles/nrpic.cpp`: the cic + shape stop; `nrpic_guard.cpp`,
`nrpic_cosmo_ext.hpp`: the guard of the stochastic sources' background); that your decks give the bytes of
core_tracks-acf on core_nrpic_v13 is expected but not tested [TO VERIFY].
