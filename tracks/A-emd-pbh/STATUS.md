# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 62): (a) NOT met (DL q0140 pending); (b) PARTLY (only RR2's quarter clause left;
             0069 item 5: no rerun of P0L6); (c) NOT JUDGED (0061 item 7; P2p q0144 waiting); (d) NOT met (0.514).
             Second review NOT yet to be asked for.
headline:    The Newtonian spherical lateness is a resolution effect that converges (about first order) only when
             particles and mesh are refined TOGETHER; neither alone cures it. J measure, against 3.716 t_H: N64 64.3,
             NP64 (particles halved) 42.8, N-P0 29.0, NP 27.6, N2 11.2, NM -32.2 (mesh alone, early) per cent
             (summary A-20261202-113803-fdcfd09). P0L's 55 per cent against the GR continuum fits its twin N64
             [JUDGEMENT]; P2p's twin NP64 is a third less late.
last-result: batch 62 (02:53-~03:50 PST):
             - NP REFUTED as predicted at 21:45 ((4.689, 4.863] t_H, as N-P0 in J); NM REFUTED as written ((2.445,
               2.558], early). N64 HOLDS ([5.4, 6.7]: 6.104). NP64 REFUTED (four snapshots before N64, not one).
             - Risk 70 closed: every Newtonian control in both measures; every c of S1L/S1L-q stands; c_sph may move
               up by ~0.08 (checker read the central cell's J; TO VERIFY).
             - P2p expectation of 03:02 ((ii') fails) lost its basis with NP64; (ii') [47, 56] stands as written.
             - Spread test of core's option (0072 item 7) written with predictions: P0S/P0C first (~1.0 card-hours,
               priority 2), then P2pS, then RR1 + option for (d); nothing entered.
cards:       q0139 RR2 (A-20261202-062750-f188241): t = 343.9 after segment 2; segment 3 job 6075 pending; no
             search accepted, all reason 4. q0140 DL submitted, job 6072 pending. q0144 P2p waiting (priority 2).
processors:  none running. Closed this session: NP, NM, N64, NP64 and six reader/summary runs.
next:        1. P2p (q0144) when it runs, against (ii') and the 03:02 expectation; NP64 against its prediction; then
                the fresh reader (list in OPEN.md).
             2. When scratch/core/exe/core_tracks-acf/READY exists: S0 on processors, then enter P0S + P0C (priority 2).
             3. RR2 (q0139) when it ends: crossing (340, 345] and the no-acceptance clause; DL (q0140) for (a).
blockers:    G2 not passed; (c) waits for P2p and, for the GR cause, core's spread option; (d) 0.514; (a) inner part.
needs:       none from the orchestrator this session (0069 item 5 answered the P0L6 question).
offers:      periodic_threshold/scripts/newton_measures.py (all controls in both crossing measures),
             crossing_check.py, res_newton.sh modes N64/NP64.
budget:      card-hours dispatched this session: 0 (RR2's segment 2, job 6066, belongs to q0139 of batch 56).
             Processors: J readers 4 cores ~1 min; N64 3 threads 7 min; NP64 3 threads 33 min.
