# STATUS of E-stoch-inf

gate:        G0, G1, G2, G2T (first order), G3 (narrowed claim) signed (coord/GATES.md; decisions 0065, 0066). G4 (paper)
             not started: stage/G4/PLAN.md lists the eight items of decision 0066 item 4 with costs (batch 66).
headline:    Batch 75 (2026-12-04, day of the Delta handoff, decision 0087): (1) the 256^3 sign pair (q0169/q0170)
             holds every prediction of round1 entry 6: the even TT part on |n|^2 <= 4 equals the 128^3 induced power
             to 4e-4, the first-order leak falls by 465-2637 in power per halving of the spacing, the even/odd
             crossover moves from about 11 to 23.5 (E-20261204-115347-ede0262). (2) stage/DRAWS.md carries the second
             agent's check (2.2 derived s.e., p = 0.026; "one-point moments unchanged" for parity-even quantities only)
             and cites the prior work of F1; the note cites that of F2 (decision 0086 items 3-4). (3) future/delta/:
             run lists of programs P1 and P4 for Delta, decks smoke-tested, memory fit from four meshes.
last-result: Lead batch 75 (11:44-12:30 UTC, alone, 0 new card entries):
             - q0169/q0170 closed; pair256.py tested on synthetic dumps (E-20261204-115336-33314b7, 4e-14) and read
               (round1 entries 7-8); recomputed independently (stage/review_b75.py, E-20261204-120607-ee229ba).
             - Note: F2 prior-work sentence and seven references; compiled 45 pages, 0 undefined
               (E-20261204-115606-a0fb88c); page 21 looked at.
             - Delta: smoke of the P1 deck with every draws x consistent-kick combination on v0.13 processors, never
               run before: rc 0 for 7 of 7 (E-20261204-120007-b8af249); lists for any clone root, 10304 lines, all
               paths present, P4 deck starts (E-20261204-120301-f804cc1); memory fit 1057 MiB + 1139 B/cell
               (E-20261204-120352-9b9e4da, residuals within 2.4 per cent).
delta:       future/delta/PLAN.md. Runnable on Delta's A100 40 GB: P1-128 (192 members, 3.3 GiB each, 7.3 card-h),
             P1-256 (32 members, 18.8 GiB measured + kick arrays, 18.6 card-h), P4 (10080 boxes, 3.3 GiB, 354 card-h),
             card-hours at anta's speed until port test D10. MORE THAN 38 GB ON THE CARD: P1-512 (4 members, about
             143 GiB: fits no single Delta card, not even an H200; consistent kicks stop on several ranks: not
             runnable, request to core) and every planned 384^3+ box (61 GiB at 384^3), i.e. P2 and P3 at 512^3.
             Peak card memory measured: 128^3 3255 MiB, 160^3 5517, 192^3 8851, 256^3 19243 (athena.log footers).
cards:       none of this owner in Slurm or the queue. q0169 and q0170 done (1.07 card-hours together).
open:        second agent's read of the 256^3 pair before a note cites it; the note sentence "256^3 sign pair ...
             queued" to replace (ledger row first); core's request: one G3 deck on 4 ranks vs 1 with box_sums =
             ordered (processors, before any 512^3 member rests on v0.14); 24 more draws seeds per ensemble (approved);
             isotropic late M residual (core list item 7); slice question (repro/seeds entry 6); (V) steps 2-3; G4.
card-hours:  this session 0 new (q0169/q0170 ran before it: 1.07). Processor: 7 registered runs, at most 2 cores at a
             time, under 0.3 core-hours.
