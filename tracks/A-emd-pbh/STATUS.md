# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 64): (a) NOT met (outer leg now shown by DL, inner leg not); (b) met as written
             (RR2: no acceptance; strong form at t = 360 by RR2-F); (c) NOT JUDGED (0061 item 7; P2p q0144
             RUNNING; spread pair q0165 waiting behind q0163); (d) NOT met (0.514). Second review NOT yet to be asked.
headline:    RR2 (S1L-q on core-v0.10, never continued with the restart defect) crosses in the SAME snapshot pair as
             the v0.8 chain, (340, 345] = (34.77, 35.28] t_H: S1L-q's c = 1.37-1.68 stands as a gate result, and no
             number of (b)-(d) now rests on a chain continued under an older build. DL (faces at 64) cuts the outer
             part of the ball's exterior ratio 2.6-4.0 times; the inner part is unchanged (0.9723 at detection).
last-result: batch 64 (06:11-06:22 PST):
             - RR2 (A-20261202-062750-f188241; reader A-20261202-141539-0ec39e9): (i) HOLDS (340, 345]; (iii) holds
               as written in the weak sense: 512 searches t = 40-360, found 0, reason 4 after 2 iterations in all
               (A-20261202-141735-b0c4680); (ii)'s axis not tested by this reader.
             - DL (A-20261202-102910-0e8d04c; readers A-20261202-141538-e0e59ca, A-20261202-141656-539be16): DL1
               HOLDS (outer part 0.0084-0.0110 of box E(0) at t = 40-48, against 0.029-0.034 with faces at 32); DL2
               HOLDS (detection 45.9375 on both, area mass to 1.4e-5, inner part to 1e-4); DL3 REFUTED at t = 20 (x
               line 13-32 equal within 0.7 per cent: made inside before the faces' signal). (a) as written 0.973.
             - RR2-F (A-20261202-142005-3900379, processors): F1-F3 HOLD: at t = 360 the scan finds no trapped round
               sphere (reason 8) and every sphere r = 0.01-0.3 has positive expansion: (iii) strong at that slice.
cards:       q0144 P2p RUNNING (A-20261202-125122-f42448f, job 6080, since 06:16 PST, 3 segments); q0165 spread pair
             WAITING (priority 2; behind core's card check q0163). No chain of A in Slurm besides P2p.
processors:  none running. Closed this session: four readers, RR2-F (3 cores, 49 s per probe set).
next:        1. P2p (q0144) when it ends: (ii') and the cap clause (a2_invariant.py --n 128); then the fresh reader.
             2. q0165 when it ends: PS1'/PS2'; if a member is cut before its crossing, ONE continuation of at most
                0.5 card-hours is approved in advance (decision 0074 item 9).
             3. (a) inner leg: build the smooth-profile bracket pair (approved, 0056 item 3; ~1.0 card-hours left),
                predictions and smoke test first; one chain slot is free.
blockers:    G2 not passed; (c) waits for P2p and the spread pair; (d) 0.514; (a) inner part.
needs:       core: answer on the filtered integral (outbox 2026-12-02T12:37Z); q0163 judged before any gate use of
             the spread pair. orch: none new (outbox batch 64 is info).
offers:      threshold_ball/scripts/dl_judge.py, dl_line_rms.py; periodic_threshold/scripts/finder_probe_box.py set
             RR2 (start_scan + trapped_tol probes on any box restart file).
budget:      card-hours closed this session: 2.4528 (RR2 1.7525, DL 0.7003); dispatched by this session: 0.
             Processors: readers 1 core each, under a minute; RR2-F 3 cores.
disk:        DISK.md batch 63 (1007.5 GB). Sizes changed only by the end of RR2 (17.38 GB hashed) and DL (21.35 GB):
             not re-measured (DL and RR2 were counted as running chains in batch 63).
