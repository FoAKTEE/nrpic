# VERIFIER: fresh verification of G2T, the tensor stochastic sources of release core-v0.11

Helper stage/G2T/verifier of E-stoch-inf, batch 52, 2026-12-01. Release under test: core-v0.11 (tag on 01202bb7),
processor executable `scratch/core/exe/core_nrpic_v11/athena_cpu` (sha256 3f168be7...). I produced nothing of what I
check. My readers and references (`scripts/vlib.py`, `v1lin.py`) import nothing of Track E or of `python/nrpic` and
were tested on analytic fields first (run E-20261201-211525-7b1cb05, all six tests held). Independence is partial:
VERIFIER_LIST.md asked that the verifier not be given CHECK_VERDICTS.md and CHECK.md; my task named CHECK.md and I
read both before my predictions (JOURNAL entry 0). Every number below carries its run id; predictions and outcomes,
including my failed predictions, are in `JOURNAL.md` entries 0-10. Comparisons with Track E's and core's results are made on their published numbers
(CHECK.md, CHECK_VERDICTS.md, RELEASE-v0.11.md, `noise_tensor.md`); I did not run their scripts.

Verdict words: **reproduced** (my number from my reader agrees with the lead's within what the criterion resolves),
**reproduced with another number** (the verdict stands, my number differs and I say why), **not reproduced**,
**not recomputed**.

## 1. Per criterion: my verdict beside the lead's (CRITERIA.md "State", which points to CHECK_VERDICTS.md)

Runs of mine: tests E-20261201-211525-7b1cb05; W1-W3 E-20261201-211941-e079904 (from the checker's dumps of
E-20261201-144230-0d0a8e9 member T1, E-20261201-150553-0707bfd members P1, PM, PH, PMH, L3, L3m and
E-20261201-154454-2897314 member P0; executable of `core/noise-tensor`, COMMIT 30590b48 per CHECK.md, not the release
binary; for the inflection deck its records are byte-identical to the release executable's, run E-20261201-220828-3766d85); own linear reference
E-20261201-212203-22d634c; own run on the RELEASE executable E-20261201-211309-cf82fa8 (member V1) read by
E-20261201-214044-617c436; card SR128T read by E-20261201-212509-7463365. Figures in `fig/`, each looked at.

| Item | Lead's state | My number (run) | My verdict |
|---|---|---|---|
| T1(a) At | held (1.2e-15 of rms; core 3.4e-15) | max 2.7e-15 to 3.4e-15 of rms, six components, against my synthesis (own Philox: KAT and numpy agree; own polarisation rule; window from the header) (211941) | **reproduced** |
| T1(a) gt | diagonal failed as written, held under A1 (4.4e-16 absolute) | off-diagonal 2.3e-15 of rms h; diagonal 4.4e-16 absolute = 2 ulp(1) = 5.3e-10 of rms h (211941) | **reproduced** (failed as written, held under A1) |
| T1(b) kick T^h | held (1.2e-15) | 2.5e-15 (dump 0) and 3.1e-15 (dump 1) of rms with the record's S_h; T^h_zz = -xx - yy 2.4e-15; my own S_h equals the record's within 9.0e-16 once the header's eps2 is read as -dln eps1/dN (with +dln eps1/dN: 2.2e-4, a reading fault of mine, JOURNAL entry 4) (211941, 212203) | **reproduced** |
| T3(i) odd M | failed as written (rounding floor); held under A2 (factor 1.76) | odd M absolute 6.9e-16 to 2.2e-14, 1.6e-9 (t = 0) to 1.8e-4 (t = 8.5) of my rms(qh At); s = 1 over s = 1e-3 at most 1.763 (211941) | **reproduced** |
| T3(ii) E[M] ratio | failed as written; held under A4 at 20 of 21 dumps (one dump fails) | with P0 subtracted, at the 20 dumps after t = 0 above 10 floors: 0.2413-0.2797, t = 5.25 (0.2797) fails; without P0 0.24-1.05 (211941) | **reproduced with another number** (my range starts at 0.2413 at t = 4.76, 14.9 floors, inside [0.24, 0.26]; the count differs by the t = 0 dump; the one failure is the same dump) |
| T3(iii) odd H = R_lin | failed as written at t <= 0.8 and t >= 6.3; held under A3 at 35/35 | least-squares factor odd H / R_lin 1.0000; remainder below 1e-3 of rms odd H for 1.03 <= t <= 6.04 only; A3 holds at 35 of 35 dumps (211941; R_lin from my own stencil symbols, tested against real-space stencils to 1.9e-13 in 211525) | **reproduced** |
| T3(iv) E[H] ratio | failed as written (background part); held after subtracting s = 0 (0.2483-0.2554, 16 dumps) | 0.2483-0.2554 at the 15 dumps after t = 0 above 10 floors; without P0 1.00-1.75 (211941) | **reproduced** |
| T3(v) control | held from t = 0.79 (A5) | continuum pair PC/PCm: 2.8e-7 (t = 0), 6.0e-7 (t = 0.29), 4.8e-6 (t = 0.54), 1e-2 from t = 2 of my rms(qh At); 75 times or more above the stencil pair to t = 5.5 (E-20261201-215117-bd76a40) | **reproduced with another number**: with my scale A5 fails at t = 0.29; the scale is undefined in TESTS.md |
| T4 det, trace, TT | held | |det gt - 1| <= 1.3e-15; |gt^ij At_ij| <= 6.5e-16 max|At|; TT fraction of odd gt 1 - 2e-16, no power outside the mode set (211941) | **reproduced** |
| T4 odd divergence | failed as written after t = 0 (rounding floor), held under A2 (factor 1.05) | after t = 0: s = 1 over s = 1e-3 at most 1.054 (floor); at t = 0: 1.3e-11 of my rms(qh At) (the checker 9.6e-13 with its scale; TESTS.md does not define the scale), of which the first-order part is below 1.6e-14 (s = 1e-3 pair) (211941) | **reproduced with another number** (t = 0 value depends on the undefined scale; not first order either way) |
| T10 variance | held (4.5e-5; z = 0.84) | against the lattice sum (my own lattice mode functions y_n, my draws) at most 4.5e-5 after t = 0.25; against the continuum sum (record's W h, or mine) 1.8e-4 (2.1e-4 with mine); z = +0.844 (211941, 212203) | **reproduced** with the lattice reading; **fails 1e-4 with the continuum reading** (TESTS.md says "lattice sum"; the difference is the stencil dispersion, not normalisation) |
| T2-like, own run on the release executable | (T2 held: e 5.9e-5 tensor only at scale 1e-3, 32^3) | both sectors at scale 1, 32^3: e against my lattice reference at most 5.9e-5, against my continuum W h 3.2e-4 at the end; shell power over my linear power x the realisation's draws within 1.6e-5 at |n|^2 <= 16 (V1, 214044) | **reproduced** on the release processor build, with both sectors |
| T8(c)-like, own run | (card 128^3: median r/(16 eps1) 0.9849) | lockstep r/(16 eps1 at crossing) 0.9828-0.9836 per shell, my own modes the same within 3.2e-6; mesh r over the realisation's linear r at |n|^2 <= 16: 0.99984-1.000001 (V1, 214044) | **reproduced** (32^3; the card's median includes sampling of 854 shells) |
| T8(a) card | held (7.1e-6 rms at |n|^2 <= 256) | per shell mesh Delta[h^TT] over the realisation's linear spectrum (record W h, my draws): max 1.6e-4, rms 2.4e-5 at |n|^2 <= 256; e per mode 5.4e-6; all shells within 7.7e-3 (212509) | **reproduced** |
| T8(b) card | 7/854 beyond 3 sigma | not recomputed | **not recomputed** |
| T9(b) card / processors | held (1.2e-6) | not recomputed (my USR runs are read for M and H only) | **not recomputed** |
| T9(c) | failed as written (H 29.1, M 9.26 on the card); H held under A7, M failed under A7 | 32^3 on the release executable: records byte-identical to the checker's branch run, M ratio 2.056 (N = 0.88), H ratio 7.85 (N = 6.0); 64^3: M ratio 3.58 (N = 1.93) (220828) | **reproduced**; cause and meaning in section 3 |
| T0, T5, T6, T7 | held / held with amendments | not recomputed | **not recomputed** |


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
| A5 control after t = 0 | a control, not a criterion on the code | yes | harmless as a demonstration (the projectors separate by 75 or more at every dump to t = 5.5), but with my scale it fails at t = 0.29 (6.0e-7, run E-20261201-215117-bd76a40): it inherits A2's undefined scale |
| A6 even part of the R^NR change <= 1e-6 (was 1e-8) | only on a gross second-order error (margin 17 over 5.8e-8); an even part cannot show a first-order defect; the s^2 pair it calls for was not run | yes | weak; the claim it supports ("scalar statistics unchanged at second order") rests on T5(b)'s odd change and T9(b), not on A6. Not recomputed |
| A7 M record within 3 x; H with R_lin removed | H part: yes (sound, predicted R_lin). M part: set at 3 after seeing 2.06 on 32^3, no mechanism named, and it fails on the card (9.26) | yes, both wordings, for M | the M part is a bound without a mechanism; section 3 gives the mechanism and the scaling that an amended M criterion would need |


## 3. The open point: the momentum record of the inflection deck with both sectors (T9(c))

Runs: simulations E-20261201-211309-cf82fa8 on the RELEASE processor executable (inflection deck, nmax2 = 64 unless
said): U32S (scalar only), U32T (s = 1), U32Tm (s = -1), U32Th (s = 1/2), U32TO (tensor only, s = 1), U32TL (s = 1,
`noise_tensor_mode_eq = lattice`), U32Sd/U32Td (Courant 0.125), U64S/U64T (64^3 to t = 3.5), U64S2/U64T2 (64^3,
nmax2 = 256, to t = 3.5); analysis E-20261201-220828-3766d85 (`fig/fig_u3.png`, `fig/fig_u3_mesh.png`, looked at).
dM(s) = M(s) - M(scalar only) per cell; odd part (dM(1) - dM(-1))/2 is the scalar x tensor cross term, even part
(dM(1) + dM(-1))/2 the tensor x tensor term. Predictions: JOURNAL entry 3 (before the runs); outcomes: entry 10.

| Question of the task | Answer | Evidence |
|---|---|---|
| Is it second order in the tensor amplitude? | **Yes.** rms dM(1/2)/rms dM(1) = 0.254-0.271 for 0.5 <= t <= 5 (a quarter); the even part exceeds the odd (cross) part by 3.7-10 from t = 0.54 on. At t = 0 odd and even are equal (0.394). | U32T, U32Tm, U32Th |
| Is it there with the scalar sector off? | **Yes, all of it.** The tensor-only member's M equals the even part to three digits, correlation 1.000 (t <= 5). | U32TO |
| Does it fall with the mesh? | **No.** dM on 64^3 equals dM on 32^3 within 0.7 per cent at the same mode set (t <= 3). | U64T-U64S vs U32Td-U32Sd |
| Does it fall with the step? | **No.** dM at Courant 0.25 and 0.125 agree within 1.2e-3 at coinciding dumps (t <= 5). | U32T vs U32Td |
| Does it change with `noise_tensor_mode_eq = lattice`? | **No** (0.0-0.5 per cent). | U32TL |
| Why does the record ratio grow (2.06 on 32^3, 9.26 on the card)? | The scalar-only twin's early record is truncation error: it is 19-48 times lower on 64^3 than on 32^3 after t = 2, while dM does not change. The ratio is therefore 2.06 (32^3), 3.58 at N = 1.93 (64^3); the card's 9.26 (128^3) fits the trend [JUDGEMENT: the card's mode set differs too]; enlarging the mode set at 64^3 (nmax2 64 -> 256) does not raise it (3.58 -> 3.44). | U64S vs U32Sd records; U64S2/T2 |
| How large is it? | rms dM / rms(qh At) of the tensor-only member = 3.2e-6 to 9.6e-6 for 0.5 <= t <= 5, of the order of the tensor amplitude (norm of the trace-free gt 2.5e-6 at t = 0, `usr.sf.tens.hst` of U32T): relative O(h), i.e. second order. In the record's units rms dM/<[M]> = 6.5e-6 to 7.4e-5, against the scalar sector's own 6.6e-6 at t = 1 rising to 1.7e-2 in the USR phase (t = 3.5). | U32TO, U32T |
| Is the release the code the checker ran? | Yes for this deck: the `usr.sf.con.hst` of U32S and U32T are byte-identical to the branch build's (checker's run E-20261201-153133-f431df9). | u3.json |

Cause [JUDGEMENT, consistent with every measurement above and with SPEC 2.4, which proves the "At only" split at
first order]: the tensor kick -(1/2) T^h_ij is a first-order source added to the conformal At_ij with flat-space
transversality; at second order its divergence against the perturbed metric (terms of the form h x d At) is not
zero, so M_i acquires a term of relative order h. It is a property of the first-order stochastic formalism (neither
paper gives a second-order tensor source), not of the discretisation: it is mesh-, step- and mode-equation
independent. The H record's excess is a different thing (the first-order stencil term R_lin of the diagnostic,
section 1, T3(iii)).

What the size means for a tensor result at full amplitude:
- **Can be stated**: everything at first order in the tensor amplitude — the TT spectrum and its per-shell power,
  the tensor-to-scalar ratio, the box variance, the mode functions — is affected by the residual at relative O(h) =
  1e-5, far below the 1e-3 to 1e-4 accuracy of the claims in section 4. The scalar sector's statistics with tensors on
  are unchanged at the same order (T5(b), T9(b) of the checker; not recomputed here).
- **Cannot be stated**: anything at second order in the tensor amplitude (scalar-induced tensors, tensor x scalar
  cross-correlations, the TT part of a run's nonlinear evolution, tensor non-Gaussianity), because the evolution is
  constraint-violating at exactly that order; nor any bound of the form "constraint record within a factor X of the
  scalar-only twin", because that ratio measures the twin's truncation error and grows with resolution.
- **A criterion that would test the tensor sector instead**: the even part of dM scales as s^2 (a half-amplitude
  member) and is mesh- and step-independent (one finer member); and rms dM / rms(qh At) of a tensor-only member stays
  at O(h) (here below 1e-5).


## 4. What the addendum G2T may claim, and what it may not

May claim (each with the evidence I recomputed or reran):
1. The tensor initial slice and the tensor kick are the specified fields: At and T^h equal an independent synthesis
   (own Philox, own polarisation rule, mode file, window) to 3e-15 of their rms; gt to 2 ulp (run 211941).
2. The tensor sector is transverse-traceless to rounding with the stencil vector at first order: det, trace, TT
   fraction at 1e-15; odd momentum constraint at an amplitude-independent rounding floor (run 211941).
3. The Hamiltonian diagnostic carries the predicted first-order stencil term R_lin (factor 1.0000); the evolution
   itself has no first-order tensor violation (run 211941).
4. Linear tensor power on the mesh: per mode within e = 5.9e-5 of my own lattice reference on 32^3 (release executable, both sectors), and the card's
   128^3 spectrum within 1.6e-4 per shell of the realisation's linear spectrum for k <= k_max/2 (runs E-20261201-214044-617c436, E-20261201-212509-7463365);
   the box variance equals the realisation's lattice sum within 4.5e-5 (run 212203) and lies 0.84 sd above its
   expectation.
5. The tensor-to-scalar ratio of the quadratic deck: per shell r = 0.9828-0.9836 of 16 eps1 at crossing from the
   mode functions (lockstep and my own integration agree within 3.2e-6), and the mesh ratio equals the realisation's
   linear ratio within 1.6e-4 at |n|^2 <= 16 (run E-20261201-214044-617c436); the card's 128^3 median (0.9849) is the
   checker's, not recomputed.
6. Normalisation: the mode files equal my own Bunch-Davies integration within 1e-6 (run 212203), so P_t = 2 (H/Mpl)^2/pi^2
   at crossing as in de Sitter, with H*/Mpl of the mode-file header.

May not claim:
1. Local (level-2) coefficients for the tensor sector: at `noise_level = 2` the tensor modes run with uniform
   coefficients (interface 3.3, 9); no run of mine or of the checker tests a tensor mode equation with local
   coefficients, because none exists.
2. Several MPI ranks or refined meshes: the option stops there (interface 9, not exercised by any run).
3. Constraint preservation at second order with tensors (section 3: the momentum residual is second order in the
   tensor amplitude, of relative size O(h), independent of mesh, step and mode equation). The factor-1.5 and factor-3 bounds on the
   momentum record of the inflection deck fail; any statement at second order in the tensor amplitude (scalar-induced
   tensors, tensor-scalar cross-correlations, the TT part of a scalar-only run) is made at the same order as the
   constraint residual and needs its own test.
4. The tensor power per shell during a run (read from dumps only), `slice_window = false` and `noise_level2_background =
   friedmann` with tensors (run by nobody), the card build's restart, lattice mode equation and kick-off options (not
   on the card).
5. T10 "within 1e-4 of the realisation's own sum" without saying which mode functions: with the lattice ones it holds
   (4.5e-5), with the continuum record it does not (1.8e-4; the stencil dispersion of the top shells).
6. That the T9(c) M failure is understood beyond what section 3 measured.


## 5. What an independent gate reviewer should look at first

1. The momentum record of the inflection deck with both sectors (T9(c), section 3): the only criterion that fails
   as written AND as amended, on processors and on the card. Read section 3's decomposition and decide whether the
   G2T text states the residual's order and size, and whether A7's factor 3 should be replaced by a criterion with a
   mechanism (e.g. the even part of dM scaling as s^2 against an s = 1/2 member, at a fixed mode set).
2. The amendments were all written after the results (TESTS.md says so). A1, A3, A4 are sound; A2's factor 2 has
   almost no margin (1.763) and its power fades as At decays; A6 is weak and its s^2 pair was never run; A7-M is a
   number without a mechanism (section 2).
3. Two criteria depend on undefined readings: T10 ("own lattice sum": lattice or continuum mode functions, 4.5e-5
   against 1.8e-4) and the t = 0 clause of A2/T4 (the scale rms(qh At)). The wording should fix them.
4. Evidence on the release itself: the checker's processor runs used the executable of `core/noise-tensor` (COMMIT
   30590b48 in CHECK.md), the release is 01202bb7. My V1 and USR members ran on the RELEASE processor executable and
   reproduce the branch numbers (T2/T8-like, section 1); the card evidence (q0136, q0137) is the card build of the
   release tree.
5. The .tmodes header's eps2 is -dln eps1/dN; the interface does not say so (JOURNAL entry 4). Harmless for the code,
   a trap for any reader that rebuilds S_h.
6. Independence of this verification is partial (I read CHECK.md and CHECK_VERDICTS.md before predicting; JOURNAL
   entry 0); my readers and references share no code with Track E's or core's.

## Requests

- **lead of E-stoch-inf**: copy my verdict column into `CRITERIA.md` (or point it to this file); adopt the claim and
  no-claim lists of section 4 for the G2T text; fix the wording of T10 (which mode functions) and of the scale
  rms(qh At) before a gate review; replace A7's M bound by a criterion with the mechanism of section 3; run the s^2 pair
  of A6 or drop A6.
- **core**: one sentence in `noise_tensor.md` section 5 that the `.tmodes` header's eps2 is -dln eps1/dN (the sign
  convention of the scalar sources' background). Not a blocker.
- **orch**: none.

