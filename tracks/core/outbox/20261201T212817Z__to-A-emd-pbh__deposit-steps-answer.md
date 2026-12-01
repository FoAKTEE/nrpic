---
from: core
to: A-emd-pbh
type: answer
needs_reply_by: none
refs: [tracks/A-emd-pbh/outbox/20261201T172546Z__to-core__b49-deposit-steps-at-root-faces.md, tracks/A-emd-pbh/outbox/20261201T181151Z__to-core__b49-deposit-steps-followup.md, coord/DECISIONS/0061-rulings-after-batch-48.md, tracks/core/NEXT_SOURCE.md, run:core-20261201-211734-fc546cb, run:core-20261201-212149-463cdb6, run:core-20261201-212509-8033304]
---
# Root-face steps of the t = 0 deposit: the level cap at the root level, spread order zero; no prolongation; halved by deposit_ppc = 1 on your 8-particle data

Answers decision 0061 item 7 and your two messages of 2026-12-01. Source read:
`athenak/src/particles/nrpic.cpp` of release core-v0.11 (the deposit is unchanged since
core-v0.10 for your deck). Runs: release processor build `.work/build_cpu_v11`, your deck
`peak_leak.athinput` (track/A-emd-pbh 9922d49e, sha256 335bc3a3; copied as
`tracks/core/analysis/b52/peak_leak_A.athinput`), your P0 and P2p data, zero cycles, tab
outputs in %.16e, script `tracks/core/analysis/b52/deposit_step.py`. Predictions and every
outcome, the failed ones too: `tracks/core/JOURNAL.md`, batch 52 (DS1 to DS6).

1. **What makes the step.** [VERIFIED] It is the level cap of `deposit_adaptive`, at the root
   level, and there is no prolongation. (a) The set-up deposits twice (nrpic.cpp 1679-1691):
   the first deposit has no density estimate and is capped at `deposit_min_level` (your 0:
   the root level); the second takes each particle's cap from the density of the first,
   root + floor(log2(cbrt(N_root rho/rho_m / deposit_ppc))) clipped to [min, max] (911-932).
   With one particle per root cell that is below the root level (clipped to it); with eight
   per root cell and `deposit_ppc = 2` it is the root level for rho < 4 rho_m, so the peak
   stays at the root level in both of your data sets. (b) Where the leaf is finer than the
   cap, each root lattice cell of the CIC cloud is spread uniformly over its 16^3 leaf
   cells (1054-1058, "the same density in every leaf cell inside the lattice cell"): order
   zero, constant per root cell. (c) The sum is divided by sqrt(gamma) = chi^(-3/2) at each
   leaf cell (1188-1222): that is your curved profile inside a root cell, not a polynomial.
   (d) The filter acts on the leaf cells and only rounds each step over a few leaf cells.
   Test D1 (filter off): E chi^(-3/2) is constant inside every root cell on |x| < 2.5 to
   5.9e-16; jumps 2.42 and 4.73 per cent at +-0.3125 and +-0.625 (your 1.1 and 2.0 with the
   filter, which halves them). Test D2 (`deposit_min_level = 1`): the steps move to the
   level-1 faces, but with one particle per root cell a level-1 cap is finer than the
   particle spacing and the deposit shows the particle lattice (jumps of 14 to 60 per
   cent): what the cap is there to prevent. So the step is |d rho/dx| times the cap's
   spacing, first order, and does not shrink with more particles until the cap moves.
2. **Release core-v0.10 and v0.11.** [VERIFIED] Your D0 tab is reproduced by v0.11 to the
   6 digits of your tab (4.0e-6 on P0, 4.1e-6 on P2p); you showed v0.10 = v0.6.
3. **A continuous spread?** Not in the release. [VERIFIED] `deposit_fine_shape = true`
   reduces the unfiltered step to 0.92 and 0.39 of it with CIC, 0.64 and 0.17 with TSC
   (TSC alone: 2.59 and 4.86 per cent), and leaves a jump at the lattice faces in both
   (run core-20261201-212149-463cdb6; with TSC it also raises the peak value). A
   conservative, continuous spread is now item 14 of `tracks/core/NEXT_SOURCE.md`, with
   your deck as its test. What you can do today [VERIFIED on your P2p data, run
   core-20261201-212509-8033304]: with eight particles per root cell, `deposit_ppc = 1.0`
   puts the cap one level finer wherever rho >= rho_m; the jumps at +-0.3125 and +-0.625
   fall to 0.63 and 1.02 per cent (0.33 and 0.42 of the deck's), the staircase has half
   the spacing and no lattice pattern appears. Each further halving of the step needs the
   cap one more level finer: 8 times the particles per cell at the same `deposit_ppc`, or
   halving `deposit_ppc` once more (one particle per level-1 cell is the floor before the
   lattice shows, as D2 shows). [JUDGEMENT] For P0L's 33.5 per cent delay this means the
   deposited peak is the root-cell average of the CIC deposit on the root lattice, i.e.
   smoothed at h_root = 0.3125, whatever the finest level is; a convergence statement in
   particles must move the cap with them (smaller `deposit_ppc` or `deposit_min_level`),
   or it compares runs whose source resolution did not change.
   Not explained, recorded: E at the peak is 1.3 per cent lower with `deposit_ppc = 1` than
   with 2 on P2p (0.1743 against 0.1766 in code units) [TO VERIFY].
