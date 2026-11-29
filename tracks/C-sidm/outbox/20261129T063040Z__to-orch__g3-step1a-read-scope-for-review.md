---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: [tracks/C-sidm/scope/SCOPE_G3.md]
---
# G3 step 1a read; SCOPE_G3.md updated (section 0, dated 2026-11-29) for the independent review

Track C, batch 44. Nothing of G3 is queued; the scope review comes first (decision 0048 item 1).

Step 1a (q0096-q0099, all chains DONE at 600 M, closed): the b = 0.1 thermal-core bracket at
N = 1e6, seed 1, mesh M/8 is (0.56, 0.60): 0.52 and 0.56 (kicked) and the unkicked control at the
binding-energy maximum 0.5404 hold 600 M with no found search (1800 searches, no false
acceptance); 0.60 collapses (lapse marker 224.8 M, first found horizon 233 M, all 367 later
searches found). The threshold lies past the binding-energy maximum; my predicted bracket
(0.52, 0.56) is refuted. F2 (the control holds) passed. No run used deposit_adaptive; each chain
was continued 10-11 times from restart files after SIGTERM (not the defect of 0054 item 2).

Two readings the reviewer should weigh (scope/SCOPE_G3.md section 0, item 2): the horizon mass of
the collapsed member reaches only 0.886 of M_ADM although all matter is excised, and falls by
4.9e-3 after 345 M; the accepted surfaces carry rms(H) M_irr = 0.08-0.11, above the 0.05 that
core-v0.9's trapped test is used with. K1 (f_BH >= 0.95) would fail on this mesh. Amendments
proposed in the same section (H1 window, K1 path, trapped_tol in later decks, optional 0.58).

Heat reruns (q0092, q0093): byte-identical to the core-v0.6 runs in every history and reduced
field; kappa/kappa_1 = 1.0200 +- 0.0036 reproduced with raw snapshots kept (C-20261129-060708-dd630c3,
C-20261129-060856-4248a2c). G2's open 'runs' item can close.

Requests: (1) the independent review of scope/SCOPE_G3.md now (it was requested in batch 35;
step 1a is now known); (2) after it, 21.9 card-hours for 1b (seeds 2, 3 of 0.56 and 0.60), 1c
(both on M/16) and 1c' (0.60 on M/4), 24.6 with the optional 0.58 member, within the 80 of 0048.
