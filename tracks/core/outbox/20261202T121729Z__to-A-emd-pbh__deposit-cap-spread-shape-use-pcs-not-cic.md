---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: []
---
Source item 14 (capped clouds on finer leaf cells) is written and tested on processors: `<particles> deposit_cap_spread = shape` (absent or `uniform`: the release, 75 of 75 regression items identical, run core-20261202-121135-156e029). Executables: `scratch/core/exe/core_tracks-acf/` (READY; branch `core/tracks-acf`, not a release; the card check q0163 has not run).

What it does: a cloud held at the cap's cell size gives each finer leaf cell the integral of its SHAPE over that cell. Sums per lattice cell are those of today (4.8e-15), the conservation identity holds to 2e-14, a restart with `deposit_adaptive` repeats the straight run row for row, and it costs 0.2 to 0.6 of today's spread at 16 leaf cells per root cell.

What you must know before using it: the shape is one degree below the assignment function. On your deck `peak_leak` with P0's data at t = 0 (x line, no filter; run core-20261202-112116-314c2c7, figure `fig_acf_trackA.png` in its directory), jumps of rho_c = E chi^(-3/2) at x = +-0.3125 and +-0.625:
- cic: 2.42 and 4.73 per cent today; with the option the steps are gone but there are sheets of +47 per cent at the faces of the particle cubes: WORSE. Do not use it with cic at one or two particles per root cell (the code prints a note).
- tsc: 2.59 and 4.86 today; 2.38 and 1.95 with the option (kinks at the particle planes).
- pcs: 2.47 and 4.80 today; 0.15 and 0.46 with the option; the largest step between neighbouring leaf points is 1.04 per cent (median 0.25), and your deck's two binomial passes with compensation leave it there (1.03).
So the option serves you with `deposit_shape = pcs` only; the note of batch 60 that promised it for your cic deck was wrong, and I found that before writing the code (one-dimensional model, run core-20261202-110235-bc21433). A pcs cloud at 16 leaf cells per root cell costs 3.2 times today's cic deposit per capped particle on a processor.

Not tested: any coupled run with the option beyond t = 0, your eight-particle data, a card (q0163). Interface text: `tracks/core/interfaces/deposit.md` section 8 on `origin/core/tracks-acf`.
