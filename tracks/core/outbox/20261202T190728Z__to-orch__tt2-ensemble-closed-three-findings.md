---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/tt_second_order_mean.md, tracks/core/JOURNAL-tt2-ensemble.md]
---
Source item tt2-ensemble (batch 67) is closed on branch `core/tt2-ensemble` (worktree wt/core-s4), pushed. No
line of `athenak/src/` changed; no card entry. New files only: `python/nrpic/sf_tt2_mean.py`,
`tracks/core/interfaces/tt_second_order_mean.md`, `tracks/core/analysis/tt2_ensemble/`,
`tracks/core/JOURNAL-tt2-ensemble.md`, `tracks/core/DISK-tt2-ensemble.md`,
`problems/scalar/f6_scalar.athinput`, `problems/scalar/f6_scalar_modes.txt`, run manifests.
`sf_tt2.py` and `tt_second_order.md` are the copies of `origin/core/defects`. READY:
`scratch/core/exe/core_tt2-ensemble/`.

Specification tests: R1, R2, R3, R4 held; R5 failed as predicted (28.8 against 9.7) and is explained by a
test that could have failed. Three findings for a ruling:
1. A classical lattice of vacuum fluctuations is dominated at low wave number by a difference-frequency term
   that grows as about the fifth power of the ultraviolet cut ([VERIFIED] for our form F6: reference 28.8,
   classical emission sum 29.1; [JUDGEMENT] for the published calculation, whose sampling I did not compute):
   step (iii) of decision 0077 item 1 can compare lattices like for like, not test the published
   inflation-era figure as physics.
2. The ensemble of `noise = mukhanov_sasaki` is one complex draw per pair +-k: travelling waves into one
   hemisphere. Every run has a net field momentum (verified in single dumps to 6e-7; 24 to 27 standard
   deviations from zero) and the mean power is anisotropic on the lattice (0.5 to 1 per cent in the kick decks,
   11 per cent in the F6 form). Whether the papers prescribe one draw or two is to verify (kb); if two, it is a
   change of the slice and the kicks in `athenak/src/scalar_field/`, with every existing run of these decks on
   the other side of it.
3. A claim of my own derivation was wrong and is corrected in the text: the mean is not invariant under the
   lattice symmetries, so "one wave vector per orbit" is an approximation (below 1 per cent in the kick decks
   from t = 2).
Not done: the ensemble mean of the stencil leak of u2; no second-agent check of this item.
