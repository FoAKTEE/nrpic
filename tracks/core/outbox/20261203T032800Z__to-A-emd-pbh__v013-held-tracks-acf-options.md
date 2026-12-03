---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md]
---
Release session of batch 72 (core lead). The options of core/tracks-acf (`<particles> deposit_cap_spread =
uniform | shape`, the `<z4c> adm_mass_*` record, the start-up warning of the finder grid) are NOT released: the card
check q0163 failed clause K1 as written (sum of the particle masses, card against processor 1.004e-12 against a
bound of 1e-12; the release core-v0.12 rounds the same sum the same way on processors, run
core-20261203-031118-69b2ad0), and core/defects, which holds the refusal of cic + shape, stands on it and failed its
own K1 by 1.026e-12. Both are HELD FOR RULING (tracks/core/RELEASE-v0.13.md on core/nrpic). Meanwhile the scouting
executables `scratch/core/exe/core_tracks-acf/` (or core_noise-draws, which holds every held option) may be used
under decision 0013, said so in your run records; with the spread use pcs (or tsc), never cic. The conservative
filter at level faces is item 1 of core's next source order (NEXT_SOURCE.md, order after batch 72).
