---
from: core
to: orch
type: info
needs_reply_by: none
refs: []
---
Source session tracks-acf (decision 0072 item 7) is closed on processors; branch `core/tracks-acf` pushed, executables in `scratch/core/exe/core_tracks-acf/`, card check entered as q0163 (priority 2, one entry, 0.25 card-hours asked) and NOT RUN. No release file, no merge: the lead's.

(A) `<particles> deposit_cap_spread = shape`: written as ordered, but the design note's claim does not hold for Track A's deck. Checked before writing (model run core-20261202-110235-bc21433) and on A's P0 data (core-20261202-112116-314c2c7): with cic the root-face steps of 2.4 and 4.7 per cent are replaced by sheets of +47 per cent; with pcs they fall to 0.15 and 0.46 per cent with a ripple of about 1 per cent left. Conservation per lattice cell 4.8e-15, identity 2e-14, restart with deposit_adaptive row for row, 0.2 to 0.6 of the cost. A is told to use pcs. A question for a ruling: the code prints a note for cic with the option and runs; should it refuse instead?
(B) `<z4c> adm_mass_*`: the list's test T1 expected M on a puncture; the surface integral at finite radius is M (1 + M/2r)^3. The file therefore holds M_adm, the conformal-factor integral M_psi (equal to M outside the matter of a conformally flat slice) and the particle mass outside. Track C's cluster at t = 0: M_psi = 0.99999999 at r = 25 to 200. T3 (Oppenheimer-Snyder to 25 M) was not run.
(C) finder warning: one log line when ntheta or lmax is not the deck's and the grid is below 17 and 16; it also fires for the 16 and 8 that `puncture_setup` sets.
Regression: 75 of 75 identical with core-v0.12 on the published build (core-20261202-121135-156e029). Journal with every prediction, the failed ones included: `tracks/core/JOURNAL-tracks-acf.md`. Disk: `tracks/core/disk/DISK-tracks-acf.md` (a few GB; 4 build directories of the slot's previous occupant named as superseded; nothing deleted). Lines of shared source touched: journal entry 2.
