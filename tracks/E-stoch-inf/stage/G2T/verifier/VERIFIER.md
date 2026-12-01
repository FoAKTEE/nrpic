# VERIFIER: fresh verification of G2T, the tensor stochastic sources of release core-v0.11

Helper stage/G2T/verifier of E-stoch-inf, batch 52, 2026-12-01. Release under test: core-v0.11 (tag on 01202bb7),
processor executable `scratch/core/exe/core_nrpic_v11/athena_cpu` (sha256 3f168be7...). I produced nothing of what I
check. My readers and references (`scripts/vlib.py`, `v1lin.py`) import nothing of Track E or of `python/nrpic` and
were tested on analytic fields first (run E-20261201-211525-7b1cb05, all six tests held). Independence is partial:
VERIFIER_LIST.md asked that the verifier not be given CHECK_VERDICTS.md and CHECK.md; my task named CHECK.md and I
read both before my predictions (JOURNAL entry 0). Every number below carries its run id; predictions and outcomes,
including my failed predictions, are in `JOURNAL.md` entries 1-9.

Verdict words: **reproduced** (my number from my reader agrees with the lead's within what the criterion resolves),
**reproduced with another number** (the verdict stands, my number differs and I say why), **not reproduced**,
**not recomputed**.

SECTION_1

## 2. The amendments A1-A7 (TESTS.md, dated 2026-12-01, written after the results)

Question per amendment: could the amended criterion still fail, and does the earlier wording stand recorded as
failed? The record: TESTS.md keeps every criterion as written and says every failure as written stays on record;
CHECK.md (column "Verdict") and CRITERIA.md (column "State") carry "failed as written" for each one below
[VERIFIED by reading]. Details and numbers: JOURNAL entry 7.

| Amendment | Can it still fail? | Earlier wording on record as failed | My assessment |
|---|---|---|---|
| A1 diagonal gt <= 4 ulp(1) | yes: a first-order defect of the diagonal is of order h = 1e-6; measured 4.4e-16 (2 ulp), margin 2 | yes | sound: the written bound (2.5e-18 absolute) lies below the spacing of doubles near 1 and could not be met by any double-precision code |
| A2 odd M (and odd divergence after t = 0) within 2 x the s = 1e-3 floor | yes, on any part proportional to s above the floor; but its power falls from 1.6e-9 (t = 0) to 1.8e-4 (t = 8.5) of rms(qh At) because At decays and the floor does not | yes | acceptable with two caveats: the factor 2 was set after a measured 1.76 (I measure 1.763 on the same runs), and single-pair floors scatter 0.6-1.8, so another seed can fail it by chance; rms(qh At) is not defined in TESTS.md, so the t = 0 clause depends on the scale chosen (mine 1.3e-11, the checker's 9.6e-13; the first-order part is below 1.6e-14 by the s = 1e-3 pair) |
| A3 odd H minus R_lin <= 1e-3 rms + 2 F_H | yes where odd H is far above the floor (1 <= t <= 6); vacuous where it is within a few floors (t >= 7.5) | yes | sound: R_lin was predicted in SPEC 6.3 before the implementation and I confirm it with factor 1.0000 (run 211941) |
| A4 even parts after subtracting s = 0, at dumps above 10 floors | yes, and it does: E[M] at t = 5.25 fails (0.2797) on my numbers too | yes; the 20-floor variant was explicitly not adopted and the failing dump stays a failure | the most defensible amendment: the written test could not hold for H, whose even part is dominated by the homogeneous run's own violation |
| A5 control after t = 0 | a control, not a criterion on the code; it still shows the test can fail from t = 0.79 | yes | harmless; not recomputed by me |
| A6 even part of the R^NR change <= 1e-6 (was 1e-8) | only on a gross second-order error (margin 17 over 5.8e-8); an even part cannot show a first-order defect; the s^2 pair it calls for was not run | yes | weak; the claim it supports ("scalar statistics unchanged at second order") rests on T5(b)'s odd change and T9(b), not on A6. Not recomputed |
| A7 M record within 3 x; H with R_lin removed | H part: yes (sound, predicted R_lin). M part: set at 3 after seeing 2.06 on 32^3, no mechanism named, and it fails on the card (9.26) | yes, both wordings, for M | the M part is a bound without a mechanism; section 3 gives the mechanism and the scaling that an amended M criterion would need |


SECTION_3

## 4. What the addendum G2T may claim, and what it may not

May claim (each with the evidence I recomputed or reran):
1. The tensor initial slice and the tensor kick are the specified fields: At and T^h equal an independent synthesis
   (own Philox, own polarisation rule, mode file, window) to 3e-15 of their rms; gt to 2 ulp (run 211941).
2. The tensor sector is transverse-traceless to rounding with the stencil vector at first order: det, trace, TT
   fraction at 1e-15; odd momentum constraint at an amplitude-independent rounding floor (run 211941).
3. The Hamiltonian diagnostic carries the predicted first-order stencil term R_lin (factor 1.0000); the evolution
   itself has no first-order tensor violation (run 211941).
4. Linear tensor power on the mesh: per mode within e = SEE_V1 of the own lattice reference on 32^3, and the card's
   128^3 spectrum within 1.6e-4 per shell of the realisation's linear spectrum for k <= k_max/2 (runs V1_RUN, 212509);
   the box variance equals the realisation's lattice sum within 4.5e-5 (run 212203) and lies 0.84 sd above its
   expectation.
5. The tensor-to-scalar ratio of the quadratic deck: SEE_R.
6. Normalisation: the mode files equal my own Bunch-Davies integration within 1e-6 (run 212203), so P_t = 2 (H/Mpl)^2/pi^2
   at crossing as in de Sitter, with H*/Mpl of the mode-file header.

May not claim:
1. Local (level-2) coefficients for the tensor sector: at `noise_level = 2` the tensor modes run with uniform
   coefficients (interface 3.3, 9); no run of mine or of the checker tests a tensor mode equation with local
   coefficients, because none exists.
2. Several MPI ranks or refined meshes: the option stops there (interface 9, not exercised by any run).
3. Constraint preservation at second order with tensors: SEE_M (section 3). The factor-1.5 and factor-3 bounds on the
   momentum record of the inflection deck fail; any statement at second order in the tensor amplitude (scalar-induced
   tensors, tensor-scalar cross-correlations, the TT part of a scalar-only run) is made at the same order as the
   constraint residual and needs its own test.
4. The tensor power per shell during a run (read from dumps only), `slice_window = false` and `noise_level2_background =
   friedmann` with tensors (run by nobody), the card build's restart, lattice mode equation and kick-off options (not
   on the card).
5. T10 "within 1e-4 of the realisation's own sum" without saying which mode functions: with the lattice ones it holds
   (4.5e-5), with the continuum record it does not (1.8e-4; the stencil dispersion of the top shells).
6. That the T9(c) M failure is understood beyond what section 3 measured.


SECTION_5
