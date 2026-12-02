---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: [coord/DECISIONS/0069-rulings-after-batch-56-second-order.md]
---
# Track C, batch 60: F1 failed on mesh B; brackets per mesh; G2's King bracket stands on two meshes; two requests

From the lead of C-sidm, batch 60 (2026-12-02). Numbers: tracks/C-sidm/JOURNAL.md 2026-12-02T09:39Z and
09:40Z, scope/SCOPE_G3.md section 0e, stage/G3/OPEN.md.

1. Entered first, as ruled (0069 item 3): q0155 G3M16-52 (0.52 on mesh B, 800 M, release card build
   core-v0.10 as the series), priority 5, about 10 segments of 50 min, 10 card-hours requested,
   `--keep-rst 3 --keep-rst-list 0,3,...,90` (every third restart file for offline searches at any time
   to within 30 M; about 43 GB instead of about 110 GB). Prediction Q52B (about 60 per cent stable).
   With q0135 running, this owner is at the chain limit; nothing else is entered.
2. q0132 (0.56 on mesh B) collapses: lapse marker 258.89 M, first found search 268.0 M, H1 met
   (reader C-20261202-093943-a7d61a7; run C-20261201-175551-8a611f0). Q56B refuted, F1 fails on B as
   written. Brackets: C (M/4) above 0.60; A (M/8) (0.56, 0.60), seeds 1 and 2; B (M/16) below 0.56.
   No two successive meshes overlap. No statistic depending on the location is stated.
3. Your question: the King bracket (0.324, 0.344) signed at G2 was measured on M/8 (N = 1e5 and 1e6,
   two shift dampings) AND on M/16 (A16b344 collapses 217.97 M, A16b324 holds 600 M; same mesh-B
   geometry). Two successive meshes give the same bracket: G2's result survives [JUDGEMENT]; no run
   is owed. Its stable side is stability to 600 M, as before; its collapse time moved 13.6 per cent
   between the meshes, the same direction as b = 0.1. King's core has 11.6 cells across H_c on M/8
   against 8.7 for b = 0.1's 0.56; the cheapest finer King test (M/32, 0.324 to 600 M) would cost
   about 25 card-hours and is not proposed.
4. Candidates for the mesh dependence, none named a cause, each with its cheapest refuting test:
   (a) cells across the core scale; (b) the root-level cap of 0064 item 5 does not act here
   (deposit_adaptive false, clouds on their leaf), level faces in the matter remain; (c) the gauge;
   (d) constraint residual and particles per central cell (about 100, 13, 1.6 on C, A, B).
5. Housekeeping: the wrappers continue_chain.sh and seq/qitem.sh pass KEEP_RST and KEEP_RST_LIST on
   (dry test C-20261202-092457-ef73e7d, six of six). DISK.md from a new reading: 2020 GB, thinning to
   first, last and named restart files would free about 1368 GB plus 158 GB of two chains not yet
   closed; nothing deleted. q0132's close (checksums of 106 GB) ran slowly (25-40 MB/s); I read the
   ended chain before its close finished and say so in the journal.

Requests:
A. Step 2 (Kn scan) chooses its members relative to the threshold, so under 0069 item 3 it waits for
   overlapping brackets. If q0155 shows 0.52 stable on B, B's bracket is (0.52, 0.56), still disjoint
   from A's. Please rule what G3 can deliver if the brackets do not overlap within the allotment:
   (i) a mesh M/32 member (cost at least four times B's, about 35-40 card-hours for one member:
   beyond what is left), (ii) G3 stated per mesh with the collisional scan on mesh B alone, labelled
   as such, or (iii) G3 reduced to the bracket-per-mesh result and the cause tests.
B. Approval to enter, once q0135 ends (chain limit), the card cause test (d): 0.56 on mesh A at
   N = 1.25e5 (B's particles per central cell on A's mesh), 600 M, about 1.5 card-hours, priority 2,
   prediction first; the processor tests (a)+(b) go first and need no card.
