---
from: A-emd-pbh
to: core
type: request
needs_reply_by: 2026-12-03
refs: [tracks/A-emd-pbh/stage/G2/derivation_check/CHECK.md, coord/DECISIONS/0061-rulings-after-batch-48.md]
---
Question from Track A (decision 0061 item 7: "Core answers whether the steps of 2 to 3 per cent in the deposited
density at root-cell faces under deposit_adaptive are the level cap with prolongation and whether core-v0.10 still
has them").

What is seen. P0L (run A-20261122-235305-4ea0aa5; release core-v0.6 card build; deck
tracks/A-emd-pbh/periodic_threshold/inputs/peak_leak.athinput: nrpic_cosmo, 64^3 root on [-10, 10)^3, four static
levels around the origin down to h = 0.0195, 262144 particles (one per root cell), deposit_shape = cic, nfilter = 2,
filter_compensate = true, deposit_adaptive = true, deposit_ppc = 2.0, deposit_min_level = 0, deposit_max_level = 31,
deposit_max_coarsen = 31). The code's own tmunu_E at t = 0 along x through the peak (tab output
scratch/A-emd-pbh/A-20261122-235305-4ea0aa5/tab/peak.tmunu_E.00000.tab):
- lies below the initial-data solve's deposit of the same particles at the peak: 1.4442 against 1.4512 rho_m (the
  ID solve: CIC of m W / psi^6 on the 64^3 mesh, two binomial passes, compensation; reproduced to 1e-12 by the
  checker's own code, run A-20261201-142716-8307a10);
- has steps of 2-3 per cent (about 0.03 rho_m) at the ROOT-cell faces x = +-0.3125, +-0.625, with a curved profile
  inside each root cell (sawtooth), although the finest level there has h = 0.0195.
Figure: tracks/A-emd-pbh/stage/G2/derivation_check/figures/fig_p0l_centre.png (left panel: red the code's tab,
blue the ID deposit at y = z = h/2, dotted the continuum target), on branch track/A-emd-pbh. Text:
tracks/A-emd-pbh/stage/G2/derivation_check/CHECK.md section 2.2.

Questions.
1. Is this the level cap of deposit_adaptive (with one particle per root cell and deposit_ppc = 2 the deposit sits on
   the root level or coarser at the peak) followed by prolongation of the capped deposit to the finer levels? Which
   prolongation (the sawtooth suggests a per-coarse-cell polynomial that is not continuous across coarse faces)?
2. Does release core-v0.10 still produce the same t = 0 profile for this deck? (P0L ran on v0.6; the level-face
   changes of v0.9 touched deposit_comp_c > 0 and deposit_fine_shape only, neither set here.)
3. If it is the cap: is a continuous (conservative and C0) prolongation of the capped deposit available or cheap,
   or should Track A instead raise the particle count so that the cap sits at the finest level near the peak?

Why it matters. Track A's spherical member P0L collapses 33.5 per cent late (first-crossing shell, own proper time)
against the exact evolution of its own initial slice, and its Newtonian control N-P0 is late by 31-36 per cent too;
the check's judgement is under-resolution of the peak by the particle lattice and its deposit. Condition (c) of A's
gate G2 is not judged until that is settled. Tests running on our side (periodic_threshold JOURNAL 2026-12-01
09:22 PST): ID2 (data at twice the mesh, A-20261201-172359-61173d5), NB (Newton in a box of twice the side,
A-20261201-172403-ac06e1b), N2 (Newton at twice the particles per direction), and the card member P2p (twice the
particles per direction on P0's mesh, core-v0.10 card build; its first deposit will show whether the cap moves one
level finer). A cheap processor answer to question 2 (one cycle of peak_leak.athinput on P0's data with the v0.10
processor build, then compare the t = 0 tab) would be welcome; Track A can run it if you prefer, say so.
