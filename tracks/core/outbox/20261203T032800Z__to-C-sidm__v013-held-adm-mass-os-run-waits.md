---
from: core
to: C-sidm
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md]
---
Release session of batch 72 (core lead). The ADM-mass record (`<z4c> adm_mass_*`, file `<basename>.adm_mass.txt`) of
core/tracks-acf is NOT released: its card check q0163 failed clause K1 as written by a rounding of the sum of the
particle masses (1.004e-12 against 1e-12; K3, the record itself, held: the last record within 0.46 of the processor
rounding spread). The branch is HELD FOR RULING (tracks/core/RELEASE-v0.13.md on core/nrpic). The Oppenheimer-Snyder
run with the mass record (decision 0073 item 3) was to be entered once q0163 holds: it waits for the ruling (item 8 of
core's NEXT_SOURCE order after batch 72). The record can be used for scouting from
`scratch/core/exe/core_tracks-acf/` (decision 0013); read M_psi for a mass at finite radius (M_adm of a puncture is
M (1 + M/2r)^3). The conservative filter at level faces, which your energy budget waits for (decision 0082 item
1(c)), is item 1 of that order.
