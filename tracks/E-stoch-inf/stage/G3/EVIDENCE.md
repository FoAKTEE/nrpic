# EVIDENCE of E-stoch-inf at G3 (lead of batch 48, 2026-12-01)

Scope and criteria: `spec/scope/SCOPE.md` 4d with the dated amendments 4d.9 A1-A14 (fixed before production);
"G3 met" is A13. Predictions and outcomes: `g3/JOURNAL.md` entries 1-23 (predictions 2, 4, 5, 6, 10, 15, 19, 20, 22;
outcomes 9, 13, 17, 21, 23). Card build: release core-v0.7 (`.work/build_gpu_v07`) for the baseline, level 2 and
kdriver members; release core-v0.10 processor build for the processor checks. Review of each batch:
`stage/REVIEW-wave3.md` parts H to N.

| A13 item | Runs | Result | Status |
|---|---|---|---|
| Reference variance gate (A1); reference proper (A10: lattice variant, sigma = 0.01, 4e6 paths, twice) | E-20261125-152832-c301e92, E-20261125-163825-ca2ebaa | pooled 8e6; var 0.99855 +- 0.0005 of the lattice sum (g3 entry 21) | passes (2.9 s.e. from 1, entry 17) |
| nu = 4 by importance sampling (A9 with A14 (a)) | E-20261125-160658-855db8c (tilt) | relative error of F(4) 0.11 per cent per side (A9's 2 per cent met); validation at nu = 3 failed by a hair on side + with the A9 shift, held after A14 (a) (REVIEW-wave3 part I; g3/amend entry 12) | judged, with the A14 change on record |
| Coarse-graining bound of the reference (A10, sigma = 0.1) | E-20261125-160722-a6d1f26; paired R39 E-20261201-131547-dad2014 | skewness change 0.01 -> 0.1: -0.00016 +- 0.00045 (bound 0.0027); variance change +0.00315 +- 0.00018 of the lattice sum | bound met; variance dependence measured |
| zeta reader Z0-Z2 (A3) and the table map | `zeta/` package runs (README), table rule g3 entries 12-13: E-20261126-120434-5dda273 | Z1 recorded as a failure of the reference integrator (verifier, part J); table spot check <= 5.9e-9 (bar 1e-8) on every member | passes as amended |
| G3-C, constraints with three amplitudes (4d.4 + A6) | card E-20261126-030044-6933f21; reading E-20261126-115943-32970f2 | every judged factor within 4 +- 1e-3 (H, M; 5-8 dumps each); model test at 10 of 10 dumps | PASS |
| G3-R, resolution 128/160 (4d.5 + A7) | card E-20261126-041110-0a78c93; reading E-20261126-120438-9d48377 | max D^L factor 3.12, median 2.63, sign agreement 100 per cent | PASS |
| Baseline: 128 mirrored pairs (A5), 256 boxes at 128^3 | pilot E-20261126-002413-65295f3 and the card runs read by E-20261127-232843-3bf1357 ... E-20261128-000310-cd9ad64 (8 readings), E-20261201-131800-0dc17a7, E-20261201-132556-0445852 (g3 entry 21 lists the card runs) | 256 of 256 boxes healthy (entry 15 rules); no pair dropped | complete |
| (V) variance of zeta (A2) | statistics E-20261201-134431-f4001b0 (`pairs/pairs.json`) | sigma^2_NR/var_ref - 1 = +0.00303 +- 0.00060 (5.0 combined s.e.); NR over the lattice sum 1.00157 +- 0.00033 | FAILED as written (first clause); second clause (below 0.01) holds. Beside it (decision 0060 item 3): the reference itself moves by +0.00315 +- 0.00018 from sigma = 0.01 to 0.1 (R39), and the NR value lies within that dependence |
| (T) tail shape (A2) | same | skewness 0.019713 +- 0.000007 vs 0.01985 +- 0.00088; F_pm(3), F_pm(4), A(3), A(4), kurtosis all within 3 combined s.e. | agrees on every item |
| A4, state at N_f | E-20261201-164232-8de7071 (g3 entries 22-23) | var(d phi) +0.00303 +- 0.00060, var(d varpi) +0.00288 +- 0.00060 over the one-patch state; skewness within 0.22 combined s.e. for both; corr 0.999997 in both; unit map verified on the box means (2e-10) | stated with errors; the (V) excess is in the state, not in the map |
| A5 even part | E-20261201-134431-f4001b0 | a_zeta = 6.647e-3, a_R = 3.0e-4; mirroring gain 40 | reported |
| 4d.7 level 2 (A11), 16 pairs | card runs of entry 21; E-20261201-134431-f4001b0 (`level2/`) | variance +2.6e-4 relative; skewness +1.8e-4 +- 1.7e-6; F_pm(3) at most 1.1 per cent per pair | reported |
| A8 slicing limitation and record | k000, k001 of E-20261128-213607-27374c8 against b000, b001; E-20261201-164232-8de7071 | rms(alpha - 1) 2.8e-6, 2.5e-6; H int(alpha - 1)dt 5.0e-5, 4.3e-5 sigma_lin | limitation stated: geodesic slicing only |
| Working note, G3 section and ledger (C5, C6, C10-C12, C16) | run_all R18 E-20261201-164829-b4a0d53; R20 E-20261201-170730-6636364 (Fig. 16 redrawn, ledger equal) | repro/note/manuscript/main.pdf section "Tail statistics"; ledger table "Tail statistics" from the runs above | repro/note entry 30-31 |
| Fresh verifier recomputing the statistic from the dumps (A13, C17) | - | not yet sent; what it recomputes: `VERIFIER_LIST.md` (batch 49) | OPEN |
| Full checksum pass | `nrpic-stage verify E-stoch-inf G3 --full` (PID 2835876, started 08:35 PST on d8dd7af84; still reading at 11:15 PST, 2 h 40 min in; expected end about 14:30) | - | running; its VERIFY_RESULTS is committed by the next session |

Failed predictions and failed criteria on record (none hidden): (V) of entry 4 (twice: 71 and 128 pairs); P5-3 (table
steps, entry 13); entry 4's "both skewnesses below 0.005" for d varpi (entry 23); TB-1 (entry 11); the first reading
runs stopped (entry 7); the process faults of batch 47 (REVIEW part M.4).
