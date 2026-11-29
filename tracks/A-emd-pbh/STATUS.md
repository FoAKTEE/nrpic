# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047). Conditions (a)-(d) for the second review; state in stage/G2/OPEN.md:
             (a) NOT met (two meshes), (b) met on runs that must be rerun on core-v0.10, (c) NOT met (no cause named),
             (d) NOT met. Second review NOT yet to be asked for.
headline:    (a) on mesh B of the retest (core-v0.9, faces at 32 + face set): ratio over the exterior 0.977 at the
             persistent detection (t = 46.0) and 0.43-0.58 to t = 51 after the horizon excised the matter (the
             denominator no longer vanishes); against the box E of t = 0, 0.075-0.102 from 46.75 on. The part inside
             does not fall with the mesh at fixed sampling (B/A 0.66-1.14), the outer part does not fall with the mesh
             (0.88). (c) the orchestrator's candidate, as derived (exp(3 zeta/2) in time), is refuted by A2H; its
             constant-shift run is a no-op in the pipeline. The restart defect touches (b), (d), A2 and A2Q, not (a)
             or A2H.
last-result: batch 44 (21:51-22:30 PST):
             - q0109 closed (A-20261128-164121-9ce7b8a, completed, 0.6172 card-hours); reader rt2a_judge.py
               A-20261129-055646-5ed9a78 (fig looked at): RB4 held; R1 first-find clause, R2, R3, RB5 (first clause),
               RB6, RB7 (second clause at detection) refuted (threshold_ball entry 22).
             - restart audit A-20261129-060054-fa94406 (first attempt A-20261129-060027-bf7d4b3 defective, kept):
               S1L continued from t = 50, P0L6 from 10, S1L-q from 0.05, S1L-F from 0.35; S1L-h only at 160.3
               (after its crossing); P0L never.
             - (c) on paper: periodic_threshold JOURNAL 2026-11-28 22:05 PST.
             - stage G2: collect, verify (PASS, no reruns), report (FAIL: C1, C3).
cards:       nothing of A queued or running. Reruns RR1-RR3 (~3.8 card-hours) wait for release core-v0.10.
processors:  2 registered readers + 1 defective reader attempt this session, one core each, seconds.
next:        1. (c): Newtonian quarter pair N-q / N-q-psi from S1L-q's particle state (processors, ~2 h each on one
                core; predictions in periodic_threshold JOURNAL 22:05; script to write from a2_newton.sh).
             2. When core-v0.10 is on main: queue RR1 (S1L-F to 205), RR2 (S1L-q to 350), RR3 (S1L to 75) at
                priority 2, predictions already written.
             3. (a): after orch's answer (R3), the domain leg with faces at 64 + face set on mesh B and/or a
                smooth-profile bracket pair, prediction first, on core-v0.10.
blockers:    G2 not passed; (a) the interior part does not converge on the top-hat member; (c) no cause; (d) box
             violation in the matter; several gate results wait for core-v0.10 (restart defect).
needs:       orch: R1-R4 of outbox b44-a-not-met-on-mesh-b-restart-list-c-candidate (meaning of c = 3/2; A2H as a
             gate result; route for (a); a fresh check of the (c) derivation).
offers:      threshold_ball/scripts/rt2a_judge.py (exterior ratio both ways, detection rule);
             periodic_threshold/scripts/restart_audit.py (continuations and restart-file times of chains).
budget:      card-hours batch 44: 0.6172 closed (q0109), none queued.
