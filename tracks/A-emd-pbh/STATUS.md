# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047). Second review limited to conditions (a)-(d); state item by item in
             stage/G2/OPEN.md: (a) NOT met, (b) to be rerun (RR1 queued), (c) NOT met (cause derived for about half of
             the lag; DERIVATION_C.md), (d) NOT met. Second review NOT yet to be asked for.
headline:    (c) DERIVATION_C.md: the lag of the triaxial crossing is first order in zeta (GR = Newton at linear
             order for dust in EdS); in spherical symmetry it is set by the initial data alone, coefficient
             c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 = 1.02 (0.67-0.93 at the members' amplitudes;
             c_sph.py A-20261201-124915-6a23d9b). Measured c 1.06-1.78: about half explained. The spherical member P0L
             crosses 27-34 per cent LATER on the dust clock than the exact LTB of its own data (P0X refuted;
             A-20261201-125233-f505653): in c-units 0.53-0.65 at zeta 0.296, which with the data map gives 1.2-1.3,
             inside S1L's measured range - the remainder may be the code's own late central collapse [JUDGEMENT].
last-result: batch 46 (04:33-05:30 PST):
             - queued on core-v0.10 (priority 2, predictions first, finder flow = shear / polish / diagnostics, grid
               ntheta 16, lmax 8): RR1 q0124 (A-20261201-123639-06316f0, job 5995 pending), RR3 q0125, RR2 q0126,
               DL (faces at 64) q0130.
             - DL0 smoke test held (A-20261201-123921-551e8f4): the faces-at-64 deck equals mesh B inside |x| < 29.
             - c_sph.py checks held; P0X REFUTED (predicted (50, 60], measured (80, 90] coordinate).
             - FG first attempt FAILED (wrong restart file, t = 40 not 48; A-20261201-125540-b9fe3fd); rerun HOLDS.
cards:       queued, none started (both cards held by another user's jobs since ~04:24): q0124 (job 5995 pending),
             q0125, q0126, q0130 waiting. Estimates (v0.8/v0.9 measures): 1.1 + 0.5 + 2.0 + 0.72 = ~4.3 card-hours.
processors:  running in the background, outputs under scratch only: N-q128 A-20261201-124942-504bda2 (1 core,
             ~3-4 h), N-P0 inside A-20261201-125233-f505653 (1 core, ~1-2 h). Close each with nrpic-run finish,
             then judge against the 04:49/04:52 entries. FG done: ball mass on ntheta 32/lmax 16 larger by 2.3e-4
             (A-20261201-125919-3034cec, reader A-20261201-131253-0e37274; FG holds).
next:        1. Judge the runs as they end (FG, N-P0, N-q128 on processors; RR3, RR1, DL, RR2 on cards) against their
                written predictions; RR1's offline 32/16 finder repeat on its t = 180 restart file.
             2. (c) after P0X: compare reference B's central density with P0L's deposited t = 0 density; P0L's centre
                finer (mesh or particles) with a prediction; fresh-context check of DERIVATION_C.md (asked of orch).
             3. (a): build the smooth-profile bracket pair on meshes A and B (prep_bh smooth_tophat at a delta_c whose
                exact LTB horizon forms near t ~ 45; decks nest16_L32_fr / nest32_L32_fr; processor smoke first),
                queue when a slot of the four frees.
blockers:    G2 not passed; (a) inner part does not converge on the top hat; (c) only half explained; (d) box
             violation in the matter; (b), (d) and two (c) members wait for the reruns.
needs:       orch: a fresh-context reader for DERIVATION_C.md (outbox b46-derivation-c-fresh-check).
offers:      periodic_threshold/scripts/c_sph.py (central-shell collapse of GR vs Newtonian data, any eps_i);
             threshold_ball/decks/nest64f_L32_fr.athinput (mesh B with faces at 64).
budget:      card-hours run this session: 0 (none started); queued ~4.3.
