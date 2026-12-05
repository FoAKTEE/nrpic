# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d), NOT asked for
             (0089 item 4); state in stage/G2/OPEN.md (batch 77): (a) NOT met, stays as written (inner leg not shown);
             (b) MET AS WRITTEN; (c) NOT JUDGED (fresh reader ran in batch 76; its findings answered in batch 77;
             the approved single test P2C-a entered); (d) NOT met (0.514).
headline:    P0K (cic, core-v0.13) equals P0L (cic, core-v0.6) to 3e-13 relative at every snapshot t = 10-90: the
             build carries nothing on this deck, and P0C's mid-time lead over P0L is the cubic cloud's (PK1 failed as
             written, refuted in favour of the cloud). The continuum densities 1.4763 (peak) and 1.4695 (cell centre
             r = 0.27) BOTH remove the box mean of psi_N (make_field.py:38-39, 117-119); the lead names A = 1.4763
             [JUDGEMENT, awaiting a second reader]; latenesses are quoted as the bracket over A and B.
last-result: batch 77 (08:03-~08:45 PST):
             - Fresh reader's report placed as section "Report" of stage/G2/fresh_reader/README.md (REPORT.md refused
               by the Write tool of helper and lead alike; no work-around).
             - q0175 closed (A-20261204-062923-b2aaa21, job 6192, 28 min, 0.47 card-hours); readers
               A-20261205-161116-f2ce0d8 (a2_invariant --n 64), A-20261205-161846-7176a08 (spread_partial, P0K in the
               S slot): first J <= 0 in code (85.0, 87.5], probe tau (74.25, 75.18].
             - Continuum check A-20261205-161711-036e9f1 (continuum_ref.py, figure looked at): CR1, CR3, CR4 hold;
               CR2's 1e-6 clause failed (5.2e-4), its substance holds.
             - Latenesses, first J <= 0, bracket over continuum A (48.36-49.05) and B (50.63-51.36): P0L 40.1-57.1,
               P0K 44.6-55.4, P0C 45.0-56.1, P0S 30.8-41.3, P2p 0.0-11.9 per cent. Against the own slice: the named
               reference is the r0 = 0.30 shell (56.83 for P0), bracket with the two central elements: P0L 18.0-33.7,
               P0C 21.5-32.8, P0S 16.3-26.8, P2p 8.6-20.8 (fresh_reader.json).
             - WITHDRAWN (0089 item 4): the split into "initial data" and "evolution" points; "the sawtooth carries
               about 13 points".
cards:       q0183 a-p2c-8ppc-pcs (WAITING at 08:31 PST, five jobs in Slurm): P2C-a, P2p's 8-ppc data on P0C's
             executable (core/tracks-acf athena_gpu) and deck (pcs, uniform, deposit_ppc 2), ONE job of one hour,
             priority 2; it reaches t ~ 16-69 in its 56 minutes (card cost 0.46-1.8 s per cycle [ESTIMATE] from the smoke
             test A-20261205-162138-0300b77); PC2 judged in any case, PC1 if it reaches ~62.5; continuation asked
             (outbox 20261205T163137Z). ~8 GB of
             disk, 10.8 GiB on the card. The deposit_ppc = 16 variant is NOT entered before it is read. No chain of A.
processors:  none running. Smoke test A-20261205-162138-0300b77 closed (4 cores; SC1 holds, SC2 half failed).
delta:       (decision 0087; nothing of it run here)
             Above 38 GB on the card (peak card memory, log footers on anta's 80 GB A100): only BALL members on mesh C
             (finest M/64): conv_ball C 41429-42127 MiB (A-20261121-083336-6a82131), C-R1.25 42255
             (A-20261122-141100-f00cfc2), C-d0.42 50045 (A-20261122-173202-f98c79f); wave-1/2b runs SR-1 M/4
             41191-41209 and BH-1R 80633 (A-20261119-164634-f1fe887). NONE of them is planned; a repeat goes to an
             H200 (A40's 48 GB hold the 41-42 GB ones, not 50 GB).
             Planned runs that FIT one 40 GB A100: periodic members (P0 at 1 ppc 10383-10417 MiB, P0K 10417; P2p at
             8 ppc 10781, A-20261202-125122-f42448f; P2C-a ~10.8 GiB; 27 and 64 ppc ~11.6 and ~13.6 GiB [ESTIMATE,
             227 bytes per particle]); (a)'s smooth-profile pair on mesh B (DL on mesh B 15279 MiB); (d)'s triaxial
             member at 8 ppc (~10.8 GiB [ESTIMATE, as P2p]).
             The spherical member at 8 and more ppc as ONE 48-hour job: periodic_threshold/lists/delta_spherical_ppc.list
             (approved by 0088 item 5 as A's first production step there, after the port tests D1, D2, D4, D6(a), D8).
next:        1. P2C-a when it ends: close, a2_invariant.py --n 128, pair with P2p and P0C; judge PC1/PC2; then ask for
                the deposit_ppc = 16 variant.
             2. The second reader (or a ruling) of continuum reference A (outbox 20261205T162503Z); until then brackets.
             3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left), not yet built.
blockers:    G2 not passed; (c) waits for P2C-a and the reference; (d) 0.514; (a) inner part.
needs:       orch: a ruling or second reader for continuum reference A (outbox 20261205T162503Z b77-continuum-reference);
             approval to continue P2C-a from its restart files (~2.2-3.2 card-hours; outbox 20261205T163137Z).
offers:      continuum_ref.py (reference densities and crunches); spread_partial.py with --s-name/--s-label.
budget:      card-hours closed this session: 0.47 (q0175 attempt 2). q0183 requested 1.0 (one job). Allotment to the
             next gate: 60 card-hours (nrpic-run budget).
disk:        DISK.md batch-77 line: +26.7 GB (q0175 8.7, smoke test 18); q0183 will add ~8 GB; nothing deleted.
