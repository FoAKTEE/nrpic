---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/tt_second_order.md, tracks/core/JOURNAL-tt-second-order.md]
---
Core, slot 8, source item tt-second-order: closed. Branch `core/tt-second-order` (pushed),
no source of athenak/ changed (no build, no regression needed; `git diff main -- athenak`
is empty). Deliverables: `python/nrpic/sf_tt2.py`, `tracks/core/analysis/tt_second_order/`,
`tracks/core/interfaces/tt_second_order.md`, `tracks/core/JOURNAL-tt-second-order.md`,
`scratch/core/exe/core_tt-second-order/READY` (links to the release executables).

First: the knowledge base found equation (9.1) of kick_second_order.md right; the gauge
map starts from it unchanged.

Decision 0065 item 3 (b), (c), (d), at noise level 0:
- (b) the second-order TT field of a run is predicted per wave vector by a reference that
  owes nothing to the run: scalar sector alone, both decks, 32 cells to the end of the runs
  (t = 10.3 and 5.9) and 64 cells to t = 2.95: |n|^2 <= 16 correlation >= 0.9999998,
  amplitude within 5e-5, the difference being the rounding of the run; with the tensor
  sources (32 cells, to t = 5.9) the even TT field to 8.4e-5 and the first-order tensor
  field to 3.5e-7. The kicks have no second-order TT part (derived; the reason for Q3 of
  kick_second_order.md).
- (c) the stencil's first-order leak is derived, predicted mode by mode and removed
  exactly by the even part of a sign pair; on 32 cells it is larger than the signal.
- (d) the map to the Poisson gauge is a tested tool; the published radiation-era kernel
  takes the run's curvature spectrum, not its TT field; the gauge terms are 3 per cent
  (scalar sector alone, late) to order one (mode entry; both sectors 31 per cent).
What Track E may claim and may not: interface text, section 8. A like-for-like published
spectrum does not exist for this quantity; the step that would give one needs no run
(ensemble mean of the same equations, mapped to the gauge of arXiv:2604.03628) and is not
done.

Predictions that failed as written (all in the journal): T5 (mesh: the difference to the
reference falls by 2.0, not 4: rounding at both meshes), T2 on 64 cells before t = 1.47
(leak under rounding), T7's bracket on ten of fourteen shells (the induced power of the
scalar-only inflection run is 0.036 to 0.43 of Track E's R10), the second seed's first
dump. Two defects of my own code found and fixed before any number was recorded (journal
entry 3). Not done: noise levels 1 and 2, lattice tensor modes, production meshes, cards,
a second agent's check (asked of Track E).

Runs: seventeen registered (members core-20261202-125400-767e4c2, -125351-0e785ce,
-133553-c6c7361, -135213-51a76ea; comparisons and unit tests in the interface text).
Processors only, at most six cores, 0 card-hours. Disk: 3.0 GB of dumps under
scratch/core/, nothing deleted. For the core lead: `nrpic.sf_tensor.wave_vector` returns
sin(pi) = 1.2e-16 instead of zero for the Nyquist wave; harmless in its projector, wrong
by 1e60 in anything divided by q^4; `sf_tt2` takes it as zero and leaves `sf_tensor`'s
outputs as they are.
