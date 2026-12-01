# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047). Second review limited to (a)-(d); state in stage/G2/OPEN.md: (a) NOT met,
             (b) not yet (RR1 continuing), (c) NOT JUDGED (decision 0061 item 7: the spherical members are a third
             late), (d) NOT met. Second review NOT yet to be asked for.
headline:    The fresh-context check (stage/G2/derivation_check/CHECK.md) holds the derivation of DERIVATION_C.md step
             by step (c1 = 1.02 exact) and corrects it: measured c is 1.14-1.57 / 1.38-1.54 / 1.37-1.68 at zeta 0.296 /
             0.148 / 0.074 (the quarter now against the MEASURED Newtonian control N-q128, (29.28, 29.87] t_H,
             A-20261201-124942-504bda2); the code's own spherical pair gives c = 0.99-1.07, so the unexplained triaxial
             part is 0.1-0.5. Both spherical members are late against the exact collapse of their own data: GR 33.5 per
             cent (first-crossing shell), Newton 31-36 per cent (N-P0, A-20261201-125233-f505653). Judged by the check:
             under-resolution of the peak by the particle lattice and its deposit - being tested now.
last-result: batch 49 (09:15-~10:40 PST):
             - N-q128 HOLDS ([29.0, 30.6] predicted); N-P0 REFUTED ([3.4, 4.2] predicted, 4.863-5.041 measured).
             - DERIVATION_C.md corrected (two table entries, "about half" and "1.2-1.3" withdrawn, P0X 33.5/23.5).
             - Resolution tests started with predictions (periodic_threshold JOURNAL 09:22, 09:27): ID2 + P2p data
               (A-20261201-172359-61173d5), NB (A-20261201-172403-ac06e1b), P2p data + smoke (A-20261201-172832-0d02a5e);
               N2 and the card member P2p follow (HANDOFF).
             - core asked whether the 1-2 per cent jumps of the t = 0 deposit at root-cell faces are the level cap
               with prolongation and whether v0.10 has them (outbox b49-deposit-steps-at-root-faces).
cards:       q0138 (RR1 continued in place, 3 segments), q0125 RR3 job 6007 pending, q0139 RR2 (4 segments), q0140 DL
             (3 segments); P2p to be queued after SM1 (5 segments). See HANDOFF for ids and readers.
processors:  background runs above (outputs under scratch/A-emd-pbh/<run_id>/ only; close with nrpic-run finish).
next:        1. Judge ID2, NB, N2, SM1-SM3 and P2p against the 09:22/09:27 predictions; only then name a cause of the
                spherical lateness and judge (c).
             2. RR1-RR3 and DL as they end (RR1 (iv): offline finder 32/16 on the t = 180 restart file).
             3. (a): the smooth-profile bracket pair (prep_bh smooth_tophat, meshes A and B), prediction first.
blockers:    G2 not passed; (c) not judged until the lateness is explained; (a) inner part does not converge on the top
             hat; (d) box violation in the matter.
needs:       core: answer to b49-deposit-steps-at-root-faces.
offers:      periodic_threshold/scripts/id_slice.py (LTB crunch of every tracked shell from any slice),
             deposit_t0.py (code's t = 0 deposit along x), continue_chain.sh with check-dispatch.
budget:      card-hours run during this session: 0; since the last session 0.83 (q0124's first segment, job 5995,
             05:39-06:29 PST).
             Queued: RR1 rest <= 2 segments, RR3 <= 1, RR2 <= 4, DL <= 3, P2p <= 5 (estimate 2-4 card-hours).
