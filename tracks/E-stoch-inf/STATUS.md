# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24; coord/GATES.md). G3: every item of A13 exists except the fresh verifier; the full
             checksum pass runs (stage/G3/OPEN.md). G2T (tensor sources): Track E's check on processors done,
             nothing blocking; card rows T8/T9 wait for q0137.
headline:    The lattice's state at the end of USR is 0.30 per cent wider than one-patch delta N at sigma = 0.01,
             in field and momentum alike, while every tail-shape statistic agrees; the one-patch state itself
             widens by the same amount with its coarse-graining.
last-result: Lead batch 48 (2026-12-01 08:32-09:05 PST, processors only):
             - A4 (E-20261201-164232-8de7071; g3 entries 22-23): unit map written first and verified (box means
               to 2e-10); var(d phi) +0.303 +- 0.060 per cent, var(d varpi) +0.288 +- 0.060 over the one-patch
               state; skewness within 0.22 s.e.; so (V)'s excess is in the state, not the map. A8 record:
               rms(alpha - 1) 2.8e-6, end state moved 5e-5 sigma_lin. Every prediction of entry 22 held.
             - Note R18 (E-20261201-164829-b4a0d53), R20 (E-20261201-170730-6636364, ladder Fig. 16 no longer
               "queued"): Table XVII on 128 pairs with A4, A8, R39, level 2;
               amplitude factor stated with the cited recipe's printed prefactor (2 pi)^(3/4) after the second
               check, without claims about the authors' code; 37 pages, 5.16 MB.
             - Review of tensor/check, future/plan, audit_check (REVIEW-wave3 part N; lead checks
               E-20261201-164343-354fb19: T7 78/78, T9(c) 7.85/2.06, T2 14.91 reproduced).
             - TESTS.md amendments A1-A7 accepted as dated, post hoc; AUDIT section 3 narrowed; G2T state filled.
             - EVIDENCE.md for G3; five outbox posts; five inbox messages acknowledged.
open:        G3: verify --full (running, ~6 h), fresh verifier, C9/C15 schematics. G2T: T8/T9 card rows
             (q0137), fresh verifier of T1, T3, T10. Future work: independent reader of future/PLAN.md
             (orch), several fields (core NEXT_SOURCE 10).
queue:       q0137 (E-tcheck-t8t9, job 6006) pending in Slurm; reads tensor/check (tcheck.py lin/t9).
card-hours:  G3 about 11.2 of 60; nothing new run this batch; q0137 requests 0.6.
risks:       RISKS.md R39, R45 (variance and coarse-graining), R49 (full checksum time), R50 (amplitude wording).
