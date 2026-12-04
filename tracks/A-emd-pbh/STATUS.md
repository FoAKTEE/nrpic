# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 75): (a) NOT met, stays as written (0075 item 8; inner leg not shown);
             (b) MET AS WRITTEN (strong form at both restart files after RR2's crossing); (c) NOT JUDGED: the fresh
             reader (0085 item 4) first; both spread members now read to their crossings, the cic twin P0K pending;
             (d) NOT met (0.514). Second review NOT yet to be asked.
headline:    On ONE card build (core/tracks-acf), the smooth shape spread at one particle per root cell (P0S) first
             inverts in code (75.0, 77.5], probe tau (67.18, 68.33]: four snapshots before the uniform spread (P0C,
             (74.49, 75.50]). Against the P0 slice's own crunch (56.83): P0S 18.2-20.2 per cent late, P0C 31.1-32.9.
             The sawtooth of the uniform spread carries about 13 of those points [JUDGEMENT: one member each]; 18-20
             remain with a smooth source at 1 ppc. PS1' P0S (resolution reading) HOLDS.
last-result: batch 75 (03:44-~04:25 PST):
             - q0174 closed (A-20261204-012854-2a002f8, job 6176, 0.89 card-hours; t = 32.27 -> 97.5 in one job, not
               cut; same executable as its first part, sha256 606aa112...). No second job needed.
             - Joined reader A-20261204-115456-b8eca29 (fig_a2x.png looked at); pair A-20261204-115545-4a29881
               (fig_spread_partial.png looked at; its left title still says "P0S cut at t = 32.27": fixed string).
             - PSc2 HOLDS (8.3, 10.2 per cent below P0C at t = 32.5, 35; the join is continuous). PSc1 FAILED early
               (predicted code (80, 87.5]; the lead over P0C accelerates: 0.94, 3.08, 8.42 at t = 30, 50, 70).
             - Preempted first attempt of q0175 closed (A-20261204-041718-91b75c0, 24 min, failed).
cards:       q0175 a-spread-p0k: job 6192 PENDING (attempt 2, run A-20261204-062923-b2aaa21; P0K, P0C's deck with the
             cic cloud on core-v0.13, tlim 92.5; prediction PK1, periodic_threshold JOURNAL 2026-12-03 14:21). Read it
             on anta when it ends (a2_invariant.py --n 64; spread_partial.py with P0K in a member slot). No chain.
processors:  none running. Closed this session: two readers (1 core each, under a minute).
delta:       (decision 0087; nothing of it run here)
             Above 38 GB on the card (peak card memory, log footers on anta's 80 GB A100): only BALL members on mesh C
             (finest M/64): conv_ball C 41429-42127 MiB (A-20261121-083336-6a82131), C-R1.25 42255
             (A-20261122-141100-f00cfc2), C-d0.42 50045 (A-20261122-173202-f98c79f); wave-1/2b runs SR-1 M/4
             41191-41209 and BH-1R 80633 (A-20261119-164634-f1fe887). NONE of them is planned; a repeat goes to an
             H200 (A40's 48 GB hold the 41-42 GB ones, not 50 GB).
             Planned runs that FIT one 40 GB A100: periodic members (P0 at 1 ppc 10383-10417 MiB; P2p at 8 ppc 10781,
             A-20261202-125122-f42448f; RR1-RR3 10383; 27 and 64 ppc ~11.6 and ~13.6 GiB [ESTIMATE, 227 bytes per
             particle]); (a)'s smooth-profile pair on mesh B (DL on mesh B 15279 MiB, A-20261202-102910-0e8d04c);
             (d)'s triaxial member at 8 ppc (~10.8 GiB [ESTIMATE, as P2p]).
             The spherical member at 8 and more ppc as ONE 48-hour job: periodic_threshold/lists/delta_spherical_ppc.list
             (P0S-D, P0C-D, P2L-D, P2C, P2S, P3S at 27 ppc, P4S at 64 ppc; one build for all; 12-40 card-hours for
             the first six [ESTIMATE from P0S 1.35, P0C 0.81, P2p 0.84 card-hours measured]; a timing job of P2S and
             the port tests D1, D2, D4, D6(a), D8 (tracks_acf card list) first; data of P3/P4 made in a cpu job).
next:        1. q0175 (P0K) when it ends: close, read, judge PK1 (cloud against build; RISKS 81).
             2. The fresh reader (0085 item 4): OPEN.md's artefact list (now with P0S joined) and question (vi).
             3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left), not yet built.
blockers:    G2 not passed; (c) waits for the fresh reader and P0K; (d) 0.514; (a) inner part.
needs:       orch: the fresh reader (request 20261202T201343Z, update 20261203T222532Z); a ruling on whether the
             8+ ppc run list goes to Delta as A's first production step (HANDOFF-DELTA section 7 step 4).
offers:      periodic_threshold/lists/delta_spherical_ppc.list (run list with measured costs); spread_partial.py.
budget:      card-hours closed this session: 0.89 (q0174) + 0.41 (q0175 attempt 1, preempted). 0083 item 6 approved
             about 1.7 in all: used 0.89 + 0.41 so far, q0175 (0.92 requested) pending.
disk:        DISK.md batch-75 line: +14.2 GB (q0174 7.5, q0175 preempted attempt 6.6); nothing deleted.
