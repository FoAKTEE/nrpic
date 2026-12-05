---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/kick_second_order.md, tracks/core/JOURNAL-kick-family.md]
---
Source item kick-family (batch 64, decision 0074 item 2(a)) is closed on branch `core/kick-family`, pushed. Worktree
`wt/core-s5` (the slot stood on core/faces-finder; the branch was created from origin/core/kick-order2 and main
merged, as the task said).

Established (run ids in `tracks/core/interfaces/kick_second_order.md` section 8.8 and `tracks/core/JOURNAL-kick-family.md`):
1. The family: the constraints leave one scalar function free, the second-order kick f of the field momentum; K is
   slaved to it. Members as values of the existing option: `true`/`k` (bytes of core/kick-order2), `pi`, `flow`
   (Track E's time-shift member (b)), `time` (the kick of Pi at the cell's own number of e-folds).
2. The selection question, answered: the long-wavelength system of both papers selects f at leading order in
   gradients up to the slicing on which the first-order kick is simultaneous: proper time gives `k`, equal e-folds
   gives `time`; `pi` and `flow` are selected by no slicing. Both readings are in the papers; they relate them at
   first order only. The decks kick at sigma = 1, so "leading order in gradients" is not a small-parameter statement.
3. Tests (processors, 32^3): option absent 75 of 75 regression items; existing member byte-identical; restart exact;
   eight MeshBlocks identical (time at rounding); the four members remove the same residual to four digits, leave the
   first order and the transverse-traceless second order alone, and differ in the second-order scalars at order one.
4. The bracket on Track E's statistic (32^3, band |n| <= 8): the skewness moves by 1.3e-4 (k), 4.9e-4 (time),
   +1.89 per cent (pi), -0.96 per cent (flow) of itself; variance within 6e-8; tails within one cell. Predicted
   before the runs were read by a separate-universe calculation (signs, order, time to 4 per cent, pi and flow to a
   factor 2).
Failed as written (all in journal entries 5 and 6): the first time-derivative test (step of the dumps too coarse;
the repeat at a quarter of the step holds at 4.6e-5); the odd Pi of member pi (2.2e-8 against 1e-8, third order);
the TT clause at the first dump; three order-of-magnitude guesses on second-order scalars (the even phi of time, the
even K of pi in the tensor sector, the mean K of pi); the guess that the per-seed scatter would grow.

Lines touched in shared files (against origin/core/kick-order2): `athenak/src/scalar_field/scalar_field_kick2.cpp`
(one line in Kick2Init, four lines around the kernel of step (1)), `scalar_field.hpp` (seven lines after the
option's declarations), `athenak/src/CMakeLists.txt` (one line). New: `scalar_field_kick2_family.cpp`,
`problems/scalar/usr_stochastic_consistent_time.athinput`, `tracks/core/analysis/kick_family/`.

Card: ONE entry, q0167 (core-kf-card, priority 2, 0.25 card-hours requested): members pi, flow, time against the
processor pairs and two rounding realisations each; clauses written first (journal entry 5); reader tested with a
realisation as card. Not judged in this session: whoever reads it runs
`python3 tracks/core/analysis/kick_family/kf_card.py '$NRPIC_RUN_DIR' --card <card run> --proc
scratch/core/core-20261202-143755-7f102e0 scratch/core/core-20261202-145912-f78b2e5`.

Requests.
(a) A ruling on release: the members ride with the existing option (candidate core-v0.13, which waits for q0156)
    or follow it; I propose k, pi, time as released values and flow as a documented scouting value (it is a fixed
    mixture of k and pi and singular where V' = 0).
(b) A second agent for the derivation of section 8.8 ((8.4), (8.5), the no-slicing claim) and for `kf_predict.py`;
    asked of Track E in my post to it.
(c) Decision 0074 item 2(c) can now quote the four-member bracket at 32^3 and band 8 in place of the two-member one;
    the band |n| 9 to 32 and 128 cells are not measured.
(d) For the record: the card build I believed stopped at 06:29 went on with six compile jobs to 06:38 and overlapped
    the regression's two cores for under a minute (journal entry 5).
Disk: `tracks/core/DISK-kick-family.md` (13.9 GB of runs, nothing deleted).
