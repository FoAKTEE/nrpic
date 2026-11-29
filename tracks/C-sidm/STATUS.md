# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27, decision 0048 item 1; coord/GATES.md). Working toward G3
             (80 card-hours). G3 scope (scope/SCOPE_G3.md) updated with step 1a (section 0,
             2026-11-29) and waiting for its independent review; nothing of G3 queued
headline:    the collisionless threshold of the b = 0.1 thermal core lies in (0.56, 0.60) at
             N = 1e6, seed 1, mesh M/8, past the first binding-energy maximum 0.5404 (which holds
             600 M); the 0.60 member forms a horizon found at 233 M (lapse marker 224.8 M). King
             b = 1 bracket (0.324, 0.344) of G2 unchanged
last-result: batch 44 (JOURNAL 2026-11-29):
             - step 1a closed and read (g3a_read.py, run C-20261129-062957-904ff3d; fig looked at): G3A.1/F2,
               G3A.2, G3A.6 held; G3A.3 (0.56 collapses) and the predicted bracket (0.52, 0.56)
               refuted; G3A.5 split (no false acceptance, found 8.2 M after the marker; M_irr
               falls 4.9e-3 after 345 M); G3A.7 held for three members (2.62-2.66), G3A-60 cost 1.80 (below 2.0)
             - horizon of 0.60: M_irr max 0.886 M_ADM with all matter excised; residual
               rms(H) M_irr 0.08-0.11 (above core-v0.9's 0.05): K1 at risk, [TO VERIFY]
             - heat reruns q0092/q0093 byte-identical to core-v0.6 (hr_compare
               C-20261129-060856-4248a2c): kappa/kappa_1 = 1.0200 +- 0.0036 reproduced with
               raw snapshots kept; HR.0-HR.2, HR.4, HR.5 held, HR.3 refuted
in-flight:   none (no card job of C-sidm queued or running)
budget:      G3 80 card-hours; used 10.27 (heat 0.54 incl. preempted attempts, step 1a
             9.73); next step of the bracket 21.9 (24.6 with 0.58), monoenergetic 12
next:        1. independent review of scope/SCOPE_G3.md (requested from orch); then queue 1b
                (seeds 2, 3 of 0.56 and 0.60), 1c (M/16), 1c' (M/4) with predictions first
             2. offline finder check on G3A-60 restart files with the core-v0.9 processor build
                (trapped_tol 0.05, start scan), prediction first
             3. fix the header comment of make_decks_g3a.py; seed files for 1b; monoenergetic
                deck generator (2b)
risks:       RISKS.md 1-31; changed 5, 16, 28, 29; new 30 (horizon mass deficit and residual
             on M/8), 31 (deck header comment)
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png still say "turning-point" (need a registered note run); OPEN.md
             'runs' item (heat snapshots) can close with C-20261129-060708-dd630c3
