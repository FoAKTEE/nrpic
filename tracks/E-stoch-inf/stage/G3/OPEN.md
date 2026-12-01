# G3 of Track E: what is open (batch 47, 2026-12-01 06:00 PST)

G3 is NOT yet ready for its fresh verifier: one item of A13 (A4) has not been computed. Scope: spec/scope/SCOPE.md 4d with
4d.9 A1-A14; "G3 met" is A13. Reading of this batch: g3/JOURNAL.md entries 20-21; stage/REVIEW-wave3.md part M.

Done (each with its registered run):
- Reference (A1, A9, A10) and the zeta reader (Z0-Z2); table map (entry 12).
- G3-C (4d.4 + A6) PASSES (E-20261126-115943-32970f2); G3-R (4d.5 + A7) PASSES (E-20261126-120438-9d48377).
- All 128 mirrored baseline pairs and all 16 level-2 pairs ran and were read (every card run closed; entry 21).
- 4d.1 on 128 pairs (E-20261201-134431-f4001b0): (T) agrees on every item; (V) FAILED as written (+0.30 +- 0.06 per cent,
  5.0 combined s.e., against sigma = 0.01); A5 even part a_zeta = 6.647e-3; mirroring gain 40.
- R39, the sigma-paired reference (E-20261201-131547-dad2014): the one-patch variance rises by 0.315 +- 0.018 per cent from
  sigma = 0.01 to 0.1, the size of the NR excess; by the rule fixed beforehand (entry 20 (b)) the failure of (V) lies within
  the coarse-graining dependence of the reference. The skewness moves by -0.00016 +- 0.00045 (A10's bound 0.0027 met).
- 4d.7 level 2 reported (16 pairs): F_pm(3) moved by at most 1.1 per cent per pair, the skewness by 1.8e-4.

Open, in the order they close:
1. A4 (SCOPE 4d.9): the box's d phi and d Pi at N_f against the reference's state at N_f (`state_Nf` of the reference json:
   variances, skewness, correlation). Needs one pass over the 256 final dumps (phi, Pi), a small reader beside
   read_pilot.py; processors, about 40 minutes at 3 cores. Prediction first in g3/JOURNAL.md.
2. A8 record of the kdriver members k000, k001 (E-20261128-213607-27374c8): rms(alpha - 1) at N_f and rms of
   H int (alpha - 1) dt in units of sigma_lin (for the record only; the slicing limitation stays stated).
3. Note section V and its ledger rows: rerun the note's run_all registered with the pair run E-20261201-134431-f4001b0
   (the manuscript text of section V was updated this batch where it states numbers; see REVIEW part M).
4. EVIDENCE.md of the package (C13) and the fresh verifier (decision 0016): it recomputes (V), (T), A5, level 2 and the R39
   reading from the dumps and the reference samples with its own reader; repeats the table check on a second member.
5. Full checksums: `nrpic-stage verify E-stoch-inf G3 --full` was not run this batch (the card runs hold about 300 GB);
   the batch ran the cached verify (VERIFY_RESULTS.md). Run --full in a session that can wait for it.
6. Reservations carried: geodesic slicing only (A8); U-A4'(a) of G2 stays FAILED as written (answered by G3-C);
   the comparison of the variance at a fixed coarse-graining is limited by the reference's own sigma dependence (R39).
