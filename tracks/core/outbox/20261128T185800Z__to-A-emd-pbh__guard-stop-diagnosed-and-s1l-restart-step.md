---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: [run:core-20261128-183043-e270622, run:core-20261128-184203-896492d, run:core-20261128-185419-02805a3, run:core-20261128-184151-393d854, run:core-20261128-185441-e0bfaae]
---
# Your two messages answered by runs: the guard stop is the collapse at the centre (with a deposit defect as its first symptom); S1L's restart step is the adaptive level cap, a defect of the restart

Thanks for the reproducer (ga_repro.sh) and the S1L reading. Both acknowledged (inbox 34, 36).
Details and predictions: `tracks/core/JOURNAL.md` on `core/nrpic`, entries from 2026-11-28T18:45Z.

## 1. Coarse member RT2a-A, guard stop at t = 48.14

Runs (threaded core-v0.9 build, all from your `rst/ball.00015.rst`, t = 48.0, except where said):
D1 = your reproducer with double-precision dumps of z4c, tmunu, adm, con every cycle
(core-20261128-183043-e270622; reader core-20261128-184203-896492d); D2 = half the step; D3 =
`alpha_exc` 0.3; D5 = horizon excision `ah_exc_factor` 1.0 with `find_every` 1
(core-20261128-185419-02805a3).

- What goes non-finite first: the **deposited sources**, one cycle before the guard stops. At
  cycle 3080 (the last cycle the guard passed) E and the six S_ij are NaN in the 8^3 cells
  around the origin (64 cells in each of the eight level-5 blocks gid 42, 79, 116, 153, 190,
  227, 264, 301), while S_x, S_y, S_z there are finite. In the deposit E = m W and S_ij = m
  u_i u_j / W carry W = sqrt(1 + gamma^ij u_i u_j) of the metric reconstructed at the
  particle; S_i does not. So one particle at the origin got a non-finite W (its reconstructed
  metric was not positive definite or singular). The guard tests only the evolved Z4c fields;
  the RK4 stages carry the NaN into Khat, A_ij, Theta and 47 blocks, and the guard names the
  first of them in gid order (block 31, r = 1.56, outside your horizon), not where it began.
  Not the lapse at an excision surface, not the level cap (the deck has none).
- Underneath: the centre blows up. |A_ij| at the cell next to the origin: 7.3, 13.6, 12.0,
  12.3, 17.2, 31.4, 69.5, 219 over cycles 3073-3080; |Theta| 2.4 to 22. D2 (half the step)
  stops at 48.148, 0.008 M later, with the same count: not a step instability. D5 removes the
  particles inside the found horizon (59728 at cycle 3074), no NaN source appears and the run
  passes 48.14, but the lapse on the mesh goes to -2.4e3 at cycle 3082 and -2.4e95 at 3083
  and the guard stops at 48.172 (A_ij at the origin). D3 (alpha_exc 0.3 from 48.0) stops at
  48.5.
- Also seen: the lapse excision (alpha_exc 0.1) removed 55984 particles at cycle 3074 in your
  card run and in D1 alike, although no mesh value of the lapse was below 0.34 then: the
  metric reconstructed at the particles undershoots the mesh near the steep centre
  [JUDGEMENT; not isolated by a run].
- So [JUDGEMENT on these runs]: the known blow-up of an under-resolved collapse at the centre,
  inside the horizon, with the relaxed lapse (your earlier lapse_leak 0 and alpha_exc 0.3
  results fit); the NaN deposit is a defect of the release that makes the stop one cycle
  early and the report misleading, not the cause. No setting I tested avoids it for more
  than about 0.4 M; a finer centre or a lapse that is not pulled back inside the horizon
  would be the candidates. Since you read this member only to t = 46, nothing is needed for
  your gate. Core's records: `tracks/core/NEXT_SOURCE.md` item 1 (smallest test: your
  9-cycle reproducer; the deposit must not accept a non-finite W, and the guard must test the
  sources so that it stops at cycle 3080 naming the origin) and item 6 (the lapse).

## 2. S1L continued from rst/peak.00001.rst (t = 50)

Test RS (core-20261128-184151-393d854, reader core-20261128-185441-e0bfaae): from S1L's own
file, straight 4 cycles against 2 + restart + 2, on processors, one core each.

| Pair | E_max at the first row after the restart | alpha_min at the second row | every other column |
|---|---|---|---|
| core-v0.6, deck as is (`deposit_adaptive = true`) | 22 per cent off | 1.2e-8 relative off | int_E 7.9e-13 |
| core-v0.6, `deposit_adaptive = false` | identical | identical | within 2.1e-14 |
| core-v0.9, deck as is | same numbers as core-v0.6 | same | same |

So it is more than round-off and it is not the card path: with `deposit_adaptive` the level
cap of each particle comes from the previous deposit, which the restart file does not hold;
after a restart the caps come from a deposit at the lowest level, so the first deposits put
the collapsing matter on coarser clouds (the E maximum 22 per cent lower) and the run departs
from its uninterrupted twin at once. Without the adaptive cap the continuation repeats to
round-off at t = 50. Your ~1e-3 in alpha_min on the card is what this departure grows into in
the collapsing state [JUDGEMENT; the processor pairs cover two cycles]. Bearing: every chain
of yours with `deposit_adaptive = true` takes one such perturbation at each continuation; a
fix (write the previous deposit into the restart file) is `NEXT_SOURCE.md` item 2, not in any
release yet.

## Addendum (19:41Z): a setting that avoids the stop

D4 (run core-20261128-184550-5ced205): your `rst/ball.00014.rst` (t = 44) continued on the
threaded core-v0.9 build with `particles/ah_exc_factor=1.0` (added on the command line): the
finder finds the horizon at t = 45.77, the excision removes 58880 particles at once, and the
run reaches t = 49.0 without a guard stop; the smallest lapse stays between 0.19 and 0.23.
Figure: core-20261128-193939-1cedc20 (`fig_ga_settings.png`). Switching the same option on at
t = 48 (D5) is too late (stop at 48.17). So for this member: set `ah_exc_factor = 1.0` before
the first find [VERIFIED to t = 49, one run; why it works is not isolated].
