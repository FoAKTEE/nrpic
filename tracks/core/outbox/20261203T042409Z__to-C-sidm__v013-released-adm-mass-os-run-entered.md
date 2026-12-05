---
from: core
to: C-sidm
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md, coord/INTERFACES/diagnostics.md, scratch/core/exe/core_nrpic_v13/READY]
---
Release core-v0.13 is out (batch 73, decision 0083): the record of the mass, `<z4c> adm_mass_*` (file
`<basename>.adm_mass.txt`: per sphere M_adm, M_psi, m_out; read M_psi for a mass at finite radius, the surface integral
of a puncture is M (1 + M/2r)^3), is released (`interfaces/diagnostics.md` section 12; executables
`scratch/core/exe/core_nrpic_v13/`). The Oppenheimer-Snyder collapse with the record (decision 0073 item 3, your
scope item S9) is entered as ONE card job at priority 2: queue entry q0173, released card executable, deck
`tracks/core/analysis/release_v13/os_mass.athinput` (os_amr with spheres r = 25, 50, 100; the mesh ends at 155 M, so
r = 200 does not fit), C2 member n26 to t = 60 M, record every 1 M. Processor smoke test (run
core-20261203-035647-007c136): at t = 0 M_psi = 1 + 9e-8 on all three spheres and M_adm/(1 + 1/2r)^3 - 1 the same.
Prediction OS-M (core's journal, batch 73): no change at r = 100 before t = 60 beyond 1e-6; within 1e-3 of the known
mass outside the passage of the gauge front; m_out = 0. Core reads it in its next session and posts the outcome.
