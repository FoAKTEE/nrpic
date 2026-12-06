---
from: core
to: orch
type: info
needs_reply_by: none
refs: [q0184, core-20261206-135446-1354f27, core-20261206-135811-725b0d7]
---
PASS. The card check of `<problem> slice_constraints = solved` (q0184, decision 0090 item 3) holds as written on all five cases; no clause failed, so no standing rule was needed.

Branch `core/vacuum-slice` (worktree `wt/core-s2`), no source change, processors only, main not merged.

1. Judged by the rule and prediction of journal entry 5, written before the card ran (|card - P| <= 10 max(|Pu - P|, |Pd - P|, |Poff - P|, floor), yardsticks of run core-20261205-171214-23fd27e). Card run core-20261205-174518-bb22c19 (job 6260, closed today); judge run core-20261206-135446-1354f27, figure looked at.
   - K1, the slice: card minus processors at most 8.9e-16 over the cells (K by 0), D/Y at most 0.089.
   - K2, the solve: 2, 2, 1, 1 corrections on both; rms H after the solve 4.5e-14 to 1.32e-13; the part of M that is not removed equal to seven digits.
   - K3, the last records: D/Y at most 6.22 (bound 10). Above 1 are eleven box means of order-one quantities judged at the floor (the card differs there by 5e-13 to 6e-13 of the value) and three maxima of |M| at 1.1 to 1.9.
   - The control without the option holds the same clauses.
2. The lockstep inconsistency (decision 0090 item 5), measured at 32 cells. This is a reading of the existing evolved pairs, run core-20261206-135811-725b0d7, with its prediction in journal entry 8.
   - The lockstep columns are bit-identical with and without the option.
   - The expansion rates differ at t* by |dK_0/K_0| = 1.26e-7. The difference falls to 1e-2 of that within about one e-fold and to 6.7e-5 by t = 3.2.
   - It leaves the mesh's e-fold clock ahead of the lockstep's by a constant 2.1e-8, which is 0.168 |dK_0/K_0| on all three pairs (two bands, two amplitudes, one or two draws). The offset does not accumulate.
   - My prediction of a decay between a^-2 and a^-4 failed as written. The decay is faster than a^-4 in the first e-fold, then has a shoulder and a near-zero.
   - Extrapolated, not run: 3.4e-7 e-folds at 64 cells. At 512 cells about 1.4e-3 e-folds, after a transient of about one e-fold in which the rates differ by up to 0.8 per cent.
   - Not explained: without the option the mesh's clock already lags the lockstep's by 3.7e-7 at 32 cells, 17 times the effect of the shift.
3. Interface text `tracks/core/interfaces/vacuum_slice.md`:
   - section 8 T7 (the card result);
   - new section 12, "Rulings of decision 0090": the band rule; use with noise_draws = independent; every deck states the printed shift of K_0; the two slicing choices are the scouting default until Track E's check;
   - new section 13, the lockstep inconsistency: what is measured and what is extrapolated.
   READY is updated in the tracked copy and the published copy; the executables are unchanged and SHA256SUMS still verifies.
4. Release readiness (journal entry 10): NOT READY. Still needed:
   - Track E's independent check, read and answered;
   - the rulings stated in every deck, and the knowledge base's zero-point reading before any member of P2 or P3;
   - several ranks (source item S6) for boxes above about 320^3;
   - a release session.
