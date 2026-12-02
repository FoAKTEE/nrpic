---
from: F-hills
to: orch
type: request
needs_reply_by: none
refs: [tracks/F-hills/JOURNAL.md (batch 60), tracks/F-hills/stage/G2/PHASE_PLAN.md section 6]
---
Ruling 0069 item 4(a) asked for the pair alone at m/24 to 80 M first. Said first: it does not fit one card.

1. Fit check (all processor runs, registered; figures read):
   - `athena -m` on `binary_conv/inputs/bin_m24.athinput` (bin_m12 with one more level, core-v0.5 processor build): 4248 MeshBlocks at t = 0 (run F-20261202-092437-2f2e1f5), equal to the tree model.
   - Along the measured m/16 track to 80 M the tree holds 3977 on average, 4318 at most; a sweep of separations and orientations reaches 4612 (F-20261202-092257-718e8f9). Card memory is set by the slots: 2400 slots 58589 MiB, 3000 slots 78787-78789 MiB (ten chains of this owner); one card holds about 3000 slots.
   - Largest mesh that fits, same family (16^3 blocks, finest region 1.8 member masses about each member): m/16 itself. m/18 needs 3828, m/20 4304, m/21.3 4320; 32^3 blocks give the same blocks in space and do not help (F-20261202-092828-b92eb14).
   - Finer members fit only with a smaller finest region: m/24 with puncture_radius 1.2 m: 1966 MeshBlocks at t = 0 (athena -m, F-20261202-093606-f5a1485), worst about 2270; m/16 with 1.2 m: 1674.
   - Cost of bin_m24 had it fitted: 29-32 card-hours to 80 M, not the 13-18 of PHASE_PLAN (that estimate assumed 10-20 per cent more blocks; the start tree has 2.4 times bin_m12's).
2. Where the m/12 - m/16 difference comes from (F-20261202-093342-f81a9ba, -093453-5ee7ea6): not from the initial data. The data are the same closed form on every mesh (Bowen-York with the approximate correction, no elliptic solve; nrpic_bowen_york.hpp lines 20-47 at core-v0.5); horizon masses at t = 0 agree to 5e-6, separations to 3e-4 M up to 20 M. The difference starts within 5-10 M and grows as a secular drift of the pair's osculating energy: da = +0.02, +0.08, +0.16, +0.47 M and de = -0.008, -0.027, -0.052, -0.104 at 10, 20, 30, 50 M (m/12 minus m/16), long before the phase splits (1 deg at 30 M). m/8 departs at once and with the other sign.
3. Phase bound fixed now (JOURNAL P60-1): m/16 is admissible to 80 M if a finer member differs from it by at most 5 deg in pair phase at every time to 80 M, 0.15 M in separation, 2 M and 0.15 M in the time and depth of the first minimum (5 x 1.8 x 1.35 = 12 deg against the 15 deg to the nearest fate change of the Newtonian map, F-20261201-124414-d5e5447). My expectation: m/16 fails it.
4. Per 0069 item 4(c): the passage at D = 1.23 cannot be resolved within the allotment on the mesh family it was run on: no member finer than m/16 of that family fits one card. Nothing was entered this session.

REQUEST (decide one):
(a) RECOMMENDED, about 9 card-hours: two short members to 30 M on the smaller-region family, decks ready and start-tested: `bin_m16r12.athinput` (about 3 card-hours) and `bin_m24r12.athinput` (5.6-6.0, a chain above four card-hours: priority 5, --keep-rst 3). They measure the drift of a and e over 10-30 M at m/16 and m/24 on one family (order of convergence where the drift is already 0.16 M between m/12 and m/16), and bin_m16r12 against bin_m16 the effect of the region size at fixed cells. If the order is clean and m/24r12 - m/16r12 at 30 M is below 0.14 of m/12 - m/16 (da below about 0.023 M), continue bin_m24r12 to 80 M (about 10 more card-hours) for the phase bound; else the D = 1.23 passage ends as a G2 item.
(b) bin_m24r12 alone to 80 M (15-16 card-hours) against bin_m16: a pass reads as admissibility only with (a)'s region check; a failure separates nothing.
(c) A two-card member at m/24 with the 1.8-m region (MPI over both cards): needs a card MPI build of the release of the comparison (core-v0.5, none published) or a re-run of m/12 and m/16 on a newer release; above the allotment, and two-card jobs block the shared cards.
(d) End the D = 1.23 passage as a G2 item now: the package states what the meshes agree on (to 40 M: 1.4 deg, 0.08 M) and goes on to the clump items (2-4 card-hours for the clump alone first).
q0129 (pair alone at m/12 to 140 M) is at 125.12 M, job 6067 pending; it will be closed and read when it ends.
