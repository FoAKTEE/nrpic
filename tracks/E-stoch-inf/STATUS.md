# STATUS of E-stoch-inf

gate:        G0, G1, G2, G2T (first order), G3 (narrowed claim) signed (coord/GATES.md; decisions 0065, 0066). G4 (paper)
             not started: stage/G4/PLAN.md lists the eight items of decision 0066 item 4 with costs (batch 66).
headline:    Batch 78 (2026-12-06, decision 0090): (1) U1 read: the odd TT part of the 256^3 sign pairs on the low
             shells and the axis/body classes has NO order in the amplitude. At half amplitude it keeps its size
             (R_O median 1.027 over 80 class-shells; first order would be 0.25) and its shape (per-vector cosine
             0.9996); it follows the sign of noise_mode_scale, at 1.7e-3 of the even power (median). Prediction (first
             order) refuted; K1, K2 refuted as written (same term), K3 held (even part second order to 0.4 per cent).
             Origin untested; one 32^3 processor sextet locates it (round1 entry 12). (2) Band rule applied:
             stage/BANDS.md (eleven deck families); the note carries a qualifying paragraph. (3) future/delta: P1-128
             (0.50 of Nyquist) replaced by P1-192 (0.33); P1 now 54.9 card-h, 0.52 TB.
last-result: Lead batch 78 (13:53- UTC, alone):
             - q0179/q0180 closed (E-20261205-161035-ef2ab3d, E-20261205-161037-c720b39; 17.92 GB each).
             - u1read.py self-test E-20261206-135942-a883df2 held (all checks below 1.3e-12 / 5.1e-12).
             - U1 read E-20261206-140329-b2a0172 (figure looked at): (a) holds, (P1) refuted, (K1), (K2) refuted,
               (K3) holds; P(h3)/P(h1) = 0.339 = the 16/49 of a pure amplitude-independent field.
             - Note: U1 sentence answered, band paragraph in the Discussion, eight ledger rows (R29
               E-20261206-141004-1857c89), compile E-20261206-141255-59f60f2 (45 pages, 0 undefined), pages 21-22 read.
             - Delta lists regenerated (gen_lists.py: p1_192_{one,two}_{a,b}, 48 members each); smoke test of one
               changed line at 192^3 (E-20261206-140514-eda1958): rc 0, 17 names, 962593192 bytes, 9.34 GiB, 25.8 min.
cards:       No card job of this owner queued or running. No card entry this session (task: none).
delta:       future/delta/PLAN.md (amended). Runnable on Delta's A100 40 GB: P1-192 (192 members, 8.6 GiB each, 36.3
             card-h), P1-256 (32 members, 18.8 GiB + kick arrays, 18.6 card-h), P4 (10080 boxes at 128^3, 3.3 GiB,
             one-point statistics only: the band rule does not touch it). Not runnable: P1-512 (143 GiB, consistent
             kicks stop on several ranks). HANDOFF-DELTA.md step 2 still shows the old P1 numbers (posted to orch).
open:        U1 origin (32^3 processor sextet, prediction first); core's three slice checks (batch-78 stage-2 second
             agent, not this session); core's four-rank byte check of one G3 deck (box_sums = ordered); 24 more draws
             seeds per ensemble (approved); slice question (repro/seeds entry 6); (V) steps 2-3; G4.
card-hours:  this session: 0 used, 0 entered. Processor: 5 registered runs (self-test, read, R29, compile, smoke at
             192^3 one core), at most 4 cores, about 0.6 core-hours.
