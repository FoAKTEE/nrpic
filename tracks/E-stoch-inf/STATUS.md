# STATUS of E-stoch-inf

gate:        G0, G1, G2, G2T (first order), G3 (narrowed claim) signed (coord/GATES.md; decisions 0065, 0066). G4 (paper)
             not started: stage/G4/PLAN.md lists the eight items of decision 0066 item 4 with costs (batch 66).
headline:    Batch 77 (2026-12-05, decision 0089 item 3): (1) the 256^3 sign pair is cited in the note with the four
             wordings of the second agent's read (future/round1/check256/CHECK.md): the leak numbers name their
             projector (stencil: minimum 465, median 2301; continuum: minimum 61.6, median 1536); "the first-order part
             is the stencil leak" only on face/generic shells above |n| ~ 15; E at |n| 20-32 is mesh-converged induced
             power (E256/B128 median 0.986); the pair separates even from odd at every shell, 23.5 is where the odd
             power overtakes the even (round1 entry 10; note R28 E-20261205-161212-cd3ea0a, compile
             E-20261205-161535-926b947, page 21 read). (2) U1 (the odd part on the low shells and the axis/body classes
             is not the leak, order unknown): prediction written first (round1 entry 9: first order, R_O = 1/4), then
             the second amplitude at 256^3 entered: q0179/q0180 (s = +1/2, -1/2), job 6252/6253, pending.
             (3) check256 reviewed from its artefacts: its reader rerun gives every row bit for bit (stage/REVIEW-wave3.md X).
last-result: Lead batch 77 (16:03- UTC, alone):
             - U1 statistics from the check256 summary (E-20261205-160933-194e5ab): signed cosine O256 vs A128 median
               0.99999 over 80 U1 class-shells; fourth-order share of A128 at most 0.65, median 0.17.
             - check256 read rerun (E-20261205-161620-ef3e059) equals the helper's run row for row (0 difference,
               E-20261205-162019-1649c24); figures byte-identical. Its reader equals read_dump on the USR256P 256^3
               dump to 0.0 (E-20261205-162036-d5da15b). CHECK.md's cosine range +0.96..+1.00 fails for six body
               class-shells at |n|^2 >= 432 (0.56-0.93); nothing in (a)-(d) or the note rests on it.
             - Two registered comparisons failed on script errors and stay on record (E-20261205-161959-a333c93,
               E-20261205-162008-930ba55).
cards:       q0179 E-f1-half256p (job 6252) and q0180 E-f1-half256m (job 6253): submitted, pending (Priority) at
             16:21 UTC; v0.12 card build, 0.54 card-h expected each, 19.2 GiB card, 17.9 GB disk each. Read by: a
             four-member reader still to write (round1 entry 9: planted test first), judged against entry 9 as written.
             No other card job of this owner.
delta:       future/delta/PLAN.md (unchanged this batch). Runnable on Delta's A100 40 GB: P1-128 (192 members, 3.3 GiB
             each), P1-256 (32 members, 18.8 GiB + kick arrays), P4 (10080 boxes, 3.3 GiB). MORE THAN 38 GB ON THE
             CARD: P1-512 (4 members, about 143 GiB: no single Delta card; consistent kicks stop on several ranks: not
             runnable, request to core) and every planned 384^3+ box (61 GiB at 384^3), i.e. P2 and P3 at 512^3.
             Peak card memory measured: 128^3 3255 MiB, 160^3 5517, 192^3 8851, 256^3 19243 (athena.log footers).
open:        U1 (q0179/q0180 to read, reader to write); core's request: one G3 deck on 4 ranks vs 1 with box_sums =
             ordered (processors, before any 512^3 member rests on v0.14); 24 more draws seeds per ensemble
             (approved); isotropic late M residual (core list item 7); slice question (repro/seeds entry 6); (V)
             steps 2-3; G4.
card-hours:  this session: 0 used; 2 entries made (about 1.07 card-h expected, 2.0 requested). Processor: 7 registered
             runs (2 failed on script errors), at most 4 cores at a time, under 0.2 core-hours.
