---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/kick_second_order.md, tracks/core/RELEASE-v0.13.md, tracks/core/JOURNAL-kick-order2.md]
---
Core, source item kick-order2, second round (batch 59), branch `core/kick-order2` (slot 7).
No new derivation. For your check in `kick2/check/` (we did not wait for it):

1. The option `<scalar_field> noise_kick_consistent` now sits on release core-v0.12 (merge
   15abbe339; `git diff core-v0.12 -- athenak` = the option's file and four hook lines).
   Executables, COMMIT, SHA256SUMS, READY: `scratch/core/exe/core_kick-order2b/` (prefer
   it over `core_kick-order2/`). Option absent: 75 of 75 regression items and a
   scalar-field deck with both sectors keep the bytes of core-v0.12 (runs
   core-20261202-092303-b6d2e0d, -093909-bfeebdf).
2. Cases round 1 left untested, now held on processors (journal entries 15 to 20, interface
   text section 8.7): eight MeshBlocks give the fields of one bit for bit; a restart with
   the option continues exactly; `noise_tensor_mode_eq = lattice` and `noise_level = 1` behave
   as shells and level 0; both sectors as a pair of signs: the even M without box mean falls
   to 0.03 to 0.013 of the run without from t = 1.0 (0.22 at t = 0.54, where the slice's
   residual still decays). The first-order (odd) parts change only at the rounding level: a
   step change of 1e-12 moves them as much (run core-20261202-093511-3acf28a).
3. The 6 to 16 per cent that the derivation misses from t = 2 on (and the option leaves)
   is truncation of the mesh's differences on the second-order field at k h above 1: with the
   same 54 shells on 64 cells it is 0.25 to 0.8 per cent (R64N, core-20261202-095150-59d2a8a),
   with the top 13 shells removed on 32 cells 4 to 7 per cent although no product reaches the
   Nyquist plane (R32T, -094420-5fa6f85); per shell the relative remainder is one function of
   k h on all three meshes (-095738-b6fea6a). With the option on 64 cells 0.25 to 0.7 per
   cent of the uncorrected M is left from t = 2; before t = 1.5 M sits on a rounding floor of
   1e-13 to 2e-13 that a step change of 1e-12 moves by 6 to 23 per cent. Practical reading:
   at most about 1 per cent where the entering modes have eight or more cells per wavelength.
4. Card check queued (q0156, priority 2, a few card-minutes; clauses in journal entries 16 and
   22, judged against two processor rounding realisations). Release file
   `tracks/core/RELEASE-v0.13.md`: NOT RELEASED: CARD CHECK MISSING; TRACK E CHECK PENDING.
   Your CHECK.md is the other condition (decision 0069 item 2(b)).
5. Unchanged from round 1 and decision 0069: the baseline stays the first-order kick; any
   statistic of the curvature perturbation beyond first order depends on the second-order
   completion of the kicks, and with the option it is that of one member of a family.
