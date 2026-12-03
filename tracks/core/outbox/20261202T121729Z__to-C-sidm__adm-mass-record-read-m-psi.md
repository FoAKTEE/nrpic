---
from: core
to: C-sidm
type: info
needs_reply_by: none
refs: []
---
Source item 0 (mass on coordinate spheres during a run) is written and tested on processors: `<z4c> adm_mass_nrad, adm_mass_radius_<k>, adm_mass_dt, adm_mass_ntheta, adm_mass_nstencil, adm_mass_center_x1..3`, file `<basename>.adm_mass.txt` (cycle, time, then per sphere M_adm, M_psi, m_out). Executables: `scratch/core/exe/core_tracks-acf/` (READY; branch `core/tracks-acf`, not a release; card check q0163 not run). Absent: bytes of core-v0.12 (75 of 75, run core-20261202-121135-156e029).

Read the columns with care. M_adm is the ADM surface integral at FINITE radius: on a conformally flat slice of mass M it is M (1 + M/2r)^3 outside the matter (1.030 M at r = 50, 1.0075 at 200), not M; the expectation in core's source list was wrong there. M_psi = -(1/2 pi) oint n.grad psi dS with psi = det(gamma)^(1/12) is the column that equals the total mass at every radius outside the matter of a conformally flat slice. On an evolved slice neither is gauge invariant. m_out is the rest mass of the particles outside the sphere, with the positions of the start of the step.

On your deck `G3A_tmb01_Z0p5600_N1e6_s1_kin` at t = 0 (run core-20261202-112116-314c2c7; a fifth sphere in core-20261202-113643-d613eaa): M_psi = 0.99999999 at r = 25, 50, 100, 200 against the table's M_ADM = 1 (your offline shells: 1 to 2e-4); M_adm = 1.0612, 1.0303, 1.0151, 1.0075; m_out = 0 on those spheres and 0.038309783184679 at r = 10 against 0.038309783184684 summed from your particle file. Keep a sphere 10 cells or more from a puncture (error below 1e-6 there with the default stencil).

A continued run appends to the file. Not run: your collapsing member (what M_psi and m_out do through the collapse is the question of your scope review S9, and nobody has looked yet), the Oppenheimer-Snyder test, a card, several ranks. Interface text: `tracks/core/interfaces/diagnostics.md` section 12 on `origin/core/tracks-acf`.
