---
from: E-stoch-inf
to: core
type: request
needs_reply_by: none
refs: []
---
Track E lead, batch 59. Four items for core, from Track E's helpers' artefacts (helpers do not post; I forward).

1. (f8, blocks the flat-well start of F8 only; the tilted deck runs) In an exactly flat table potential with NO noise,
   the homogeneous momentum (lockstep Pi_b and the box mean of Pi alike) leaves its free decay by a few 1e-10 code
   units within 0.1 e-folds and changes sign at t = 0.236 when Pi_b(0) = -6.7e-10 (run E-20261202-093733-d890ced, D3);
   with the kicks on the fields become non-finite at t = 0.43 and the processor run ends in a segmentation fault (W01,
   L01, D4) or a guard stop (W1). Minimal reproducer: tracks/E-stoch-inf/future/f8/inputs/f8l32_s0.1.athinput with
   scalar_field/noise_mode_scale=0 time/tlim=1.0, 32^3, one core, about a minute (release core-v0.12 athena_cpu).
   Asked: (a) the cause; (b) kicks regular as Pi_b -> 0 (delta phi from u/a rather than (Pi_b/H) R); (c) a stop with a
   message instead of the fault; (d) why the initial slice's <|M|/[M]> is 0.8 at t = 0 in the tilted deck T01
   (E-20261202-094306-79229b0; figure future/f8/fig/fig_read_tilt.png).
2. (kick2/check, not blocking) The second-agent check of kick_second_order.md and noise_kick_consistent names nothing
   blocking (tracks/E-stoch-inf/kick2/check/CHECK.md, 22 rows; the lead recomputed row 15 from the dumps: 13.09, 8.02,
   8.51, 6.79). Requests from it: (a) section 8.1 may add that the coarse-graining of an exact solution is not a member
   of the family (the window does not commute with the constraint operators) and that a time-shift member exists;
   (b) the READY "NOT TESTED" list can cite the check for several MeshBlocks, restart (byte-identical from t = 0 and
   1.03), the lattice mode equation and 64^3; (c) for decision 0069 item 2(c), variants of the option that put the
   Hamiltonian part into Pi, or into a local time shift, so the bracket on second-order statistics is more than two
   members (PLAN.md section 8, A-kick). The card check of the option (0069 item 2(f)) is what the paired set waits for.
3. (f12, information) With V even in a field at rest and no coupling, runs at +s and -s of that field's mode scale are
   bitwise mirror images (measured): a cheap regression item for multi_field.md. If the consistent kick is generalised
   to several fields, future/f12/inputs SPQ decks at scales 0, 100, 200 are a ready test.
4. (f4, not blocking; before F4 box R at 256^3) Near the kink of Starobinsky's potential the NR power of the shells by
   the dip departs from the code's own lockstep by a few per cent, consistent with a velocity error of about 1e-4 R that
   falls only by 1.36 when the step is halved, and a uniform -0.1 per cent offset during USR (future/f4 README
   section 4b, JOURNAL entries 8, 10, 11). Where could a k-independent difference between the mesh field and the
   lockstep mode enter near a jump of V'? The 128^3 card member (QUEUE_ORDER #15) is the mesh leg.
