# Independent review of the future-work plan (`../PLAN.md`) before its first round

Track E, helper package `future/plan_review`, 2026-12-01 (decisions 0058 item 3, 0061 item 5). I did
not write `../PLAN.md`, `../plan/mf/SPEC_MULTIFIELD.md` or `../plan/f9/SPEC_F9.md`. I read the plan,
both specifications, the papers at the plan's locators (paper B = 2512.14649v2 `PRD_v2.tex`, paper A =
2401.08530v2 `Stochastic_Inflation.tex`), the kb survey (`origin/kb/main:tracks/kb/future_work/SURVEY.md`,
sections F1, F4, F5, F8, F11-F13 and its table), STOLAS (2405.10692v2 `draft_JCAP.tex` L370,
L740-762), `tensor/check/CHECK.md`, `tensor/spec/AUDIT.md` L95-120, `repro/figs/CARD_COSTS.md`,
`floor/README.md` and the stencils in `athenak/src/utils/finite_diff.hpp`. My own numbers come from
the registered runs **E-20261201-172622-d5abb35** and **E-20261201-172723-dd0d08d** (same numbers;
the second has the readable figure, `fig_review.png`, which I looked at). The predictions were
committed before them (`JOURNAL.md` entry 1, commit ef8889520); outcomes, with the three that failed,
in entry 2. Labels: [VERIFIED] read at a locator or computed in those runs; [JUDGEMENT] my reading;
[TO VERIFY] open.

**Verdict.** Round A may not be queued as written: not before amendments B1 (F1-a), B2 (F4-a, F4-c)
and B3 (F8) are dated into `../PLAN.md` (text only, no run needed). The F3 reading and its linear
reference, F7-a and the F11 reader are not affected and may start at once. Round C (cards) also needs
B4 for its F11 entry and S1-S9 for the items it queues. B5 concerns the multi-field specification and
must be settled before core starts slot 8 (decision 0061 item 4). Round B depends on the release
`core-v0.11`, as the plan says.

## 1. Blocking

**B1. F1-a's decision rule is wrong, and the plan's expectation for slow roll is contradicted by Track
E's own measurement.**
- The rule "TT-power ratio 64 (sixth-order stencil leakage, 2^6) within a factor 1.5 between 128^3 and
  256^3 means leakage" treats an amplitude order as a power ratio. AthenaK's Hessian on the mesh uses
  the dedicated sixth-order `Dxx` on the diagonal and the product `Dx Dx` off it (`finite_diff.hpp`
  L14-65, L182-242, L377-; used in `z4c_calcrhs.cpp` L336-360). Their symbols differ at O((kh)^8)
  ((d2 - d1^2)/theta^8 = 0.0125), so the leaked TT amplitude is O((kh)^6) and its power O((kh)^12).
  At fixed k the leaked power falls by 3900-4080 per mesh doubling for kh <= 0.4, which is 2^12 and
  not 2^6 (Fig. b; runs above) [VERIFIED].
- Neither number describes an evolved run. tensor/check (3b) measured the leak in scalar-only runs
  falling by 20-30 (box) and 1.4-1000 (per shell) from 32^3 to 64^3. The static symbol predicts 1892
  even at the top shell of a 32^3 box, so the mechanism of the measured leak is not the static
  Hessian alone (my prediction P-A3 failed; I name no cause). A mesh rule built on any fixed order
  will mislabel shells. As written, the rule also leaves every ratio outside [43, 96] and
  [0.9, 1.1] undecided.
- The plan says the SR signal, (H/(2 pi Mpl))^4 = 6.4e-24 (reproduced), lies "far below the leakage",
  so SR gives only a bound. tensor/check (3b) found the opposite at low shells: an induced part that
  scales as amplitude^4 (TT power ratio 16.0 for scalar amplitude 1 vs 1/2), is resolution independent
  (64^3/32^3 = 0.98-1.02 at |n|^2 <= 8 and on the axis and diagonal shells), and dominates early and
  at |n|^2 <= 4. F1 in SR can therefore be a measurement at those shells, not only a bound.
- Amendment. Separate induced from leaked power by the amplitude pair, which tensor/check has
  shown to work: TT power ratio at scale 1 and 1/2 equal to 16 (second order) or 4 (first order),
  with tolerances fixed from its measured 16.0 and 4.01. Use the mesh pair as a convergence leg only.
  Report separately the shells (n,0,0) and (n,n,n), where the static leak vanishes to rounding (at
  most 2.2e-33; the (n,n,0) shells do leak) [VERIFIED]. For existing dumps, the floor package's
  half-amplitude twins FL128h/FL256h of C128S/CL256S (`floor/README.md` L14-15) give the amplitude
  pair at both meshes without a new card run [TO VERIFY: that they dump At_ij and the conformal metric
  with the same draws].
- Also required: name the gauge of the reported TT quantity (geodesic slicing, zero shift; TT of
  gt_ij or of At_ij). During inflation a second-order tensor is gauge dependent while its source acts
  (kb survey F1 L63-64 names 1912.00785 and the covariant projection 2111.09163, both [TO VERIFY]).
  The result is "the TT part of the geodesic-gauge metric at second order", and it is not called
  scalar-induced GW power without that qualifier.

**B2. F4-a's exact-formula leg fails from sampling alone, and F4-c compares different k ranges.**
- F4-a asks for NR per-shell power "within 1 per cent of the exact formula" for k <= k_max/2. At 256^3
  with 4 seeds, 19 of the 32 shells have a sampling standard deviation above 1 per cent (2.6 per cent
  at n = 8, 0.63 at n = 32). Even if NR were exactly right in expectation, the chance that all 32
  shells pass is 8.7e-12 (Fig. c) [VERIFIED]. Keep the leg against the realisation's own linear field
  (the second half of F4-a, which is paired and sampling-free). Judge the leg against the exact
  formula with a tolerance of 1 per cent added to 3/sqrt(S M_n), where M_n is the number of
  independent modes of the shell and S the number of seeds, or with a chi-square over shells fixed now.
- F4-c compares with STOLAS's sigma_zeta = 0.095 (2405.10692v2 L760). The linear sigma over the
  plan's 256^3 box (0.0625-4 k0) is 0.0685. It is 0.032 to 2 k0 and 0.081 to 8 k0, and 0.095 is
  reached only at k_max = 22 k0 [VERIFIED; peak P = 6.41e-3, the kb run's 6.40e-3 reproduced]. STOLAS
  reports its PDF as Gaussian (f_NL = (-1.44 +- 2.77)e-3, L760), so F4-c as written tests the k range
  and not non-linear physics, and it would fail. Amendment: read STOLAS's range first (the plan's own
  [TO VERIFY]; its lattice is N_L = 64, L370). Compute the linear sigma over STOLAS's range and over
  ours, and compare NR/linear ratios. Matching 0.095 needs a box placed near 0.34-22 k0 (the
  cumulative sigma of Fig. d is still near 0 at 0.34 k0 [JUDGEMENT from the figure]), which leaves
  out the rise that F4-a needs, so state that two placements (two decks) are needed and add the cost
  of the second (about 3 card-hours at the plan's unit costs).

**B3. F8's scenario cannot reach diffusion domination as written.**
- A flat well with mu = 1 has Delta phi = H/(2 sqrt2 pi) = 1.13e-6 Mpl at H = 1e-5 Mpl. Entered
  "between slow-roll segments", the field's USR coasting distance pi_in/3 exceeds the well by
  4.2e4 (eps_in = 1e-2), 419 (1e-6) and 13 (1e-9) [VERIFIED]. The well is crossed classically in
  about 8e-6 e-folds at eps_in = 1e-2. Diffusion can dominate only for eps_in below 5.7e-12, where the
  modes entering the box already have P_zeta = 0.22.
- In that regime the box's mean background either stops in the well (coasting distance below the
  well width: no end surface for delta N, and the release's R-based noise factor Pi_b/H goes to 0)
  or only just crosses it. The sources then sit far outside the perturbative regime under which
  paper B expects its scheme to hold (PRD_v2.tex L711) [JUDGEMENT].
- The plan says F8 "waits for nothing". Amendment: replace Round A's "F8 plateau deck" by a short
  design note. It fixes the entry velocity relative to the critical one, y = pi_in/(3 Delta phi)
  slightly above 1 so that the box background exits (kb survey F5: the tail rate of 2101.05741 L641
  does not depend on the entry velocity, but the tail's weight does). It states whether the release's
  formulation is regular there, uses a one-patch reference with the same noise interval and window as
  the box, and adds a 32^3 processor feasibility run with predictions. Only then are cards spent.

**B4. F11's like-for-like is impossible at 128^3 as planned (blocks only the Round C entry of F11).**
- Paper A switches the noise on between 2 and 6 e-folds (A L836-847 via the plan). A 128^3 box holds
  ln 32 = 3.47 e-folds of modes, a 256^3 box 4.16 [VERIFIED]. So the 16 members at 128^3 (of the 18
  planned) cannot carry paper A's noise interval.
- Amendment: either run the Langevin reference (`repro/langevin`) with the box's interval and its
  lattice of crossings (the lattice sum of tensor/check T10), or use 256^3 for the like-for-like.
- State also that the box's noise is coarse-grained in geodesic gauge with a smooth (s = 5,
  non-Markovian) window, while paper A's is uniform-field gauge with a Heaviside window and white
  noise. A difference in F11-b therefore mixes three causes: gradients and the long-wavelength
  constraint, the gauge of the noise, and the window. It is "new" and is not attributed to the
  long-wavelength approximation unless a control separates them.
- Sampling check of F11-a's 2 per cent: the standard deviation of a box variance over 16 boxes at 128^3
  is 2.2 per cent for a flat spectrum and 0.2 per cent for a k^4 rise to a peak at n_max/4 [VERIFIED]
  (my prediction P-B2 overstated both). Paper A's USR-peaked spectrum makes 2 per cent safe if the
  variance is dominated by the peak; say so, or compare with the paired lattice sum.

**B5. SPEC_MULTIFIELD tests M0-M8 would neither catch a wrong noise correlation nor fix a wrong
anisotropic source reliably, and two of them fail by chance (blocks slot 8, not Round A).**
- Wrong correlation. M1-M3 use a decoupled spectator with Pi_chi = chi_b = 0, for which the
  off-diagonal mode matrix and C_12 vanish (SPEC section 2). An implementation that draws independent
  noise per field passes M1-M3 exactly. Only M4 (the turn) has coupling, and whether its 1e-2
  tolerance sees a missing off-diagonal u_I^alpha (O(eps) at crossing) is not shown [TO VERIFY: run
  `twofield_ref.py` with the off-diagonal elements zeroed and report the change of P_R per shell].
  Add a direct test, like tensor T1: the per-mode noise output of both fields at a dump of the M4
  deck against sum_alpha S_I^alpha a^alpha from the reference with the same keys, at relative 1e-8.
- Wrong anisotropic source. M1 catches a spurious metric kick of a field with Pi_b = 0. A wrong
  weight or sign for a field with Pi_b != 0 shows only in M5, and M5's deck is not stated: on M1's
  deck field 2 has no metric source and M5 cannot see it. Run M5 on M4's deck with each field's scale
  doubled separately. Add the negative control paper B used (flip the sign of one contribution: a
  first-order violation, PRD_v2.tex L541) to show that the test is sensitive.
- M3 ("|r| < 3/sqrt(count) at 99 per cent of the shells") fails by chance 7.9 per cent of the time at
  32^3 (54 |n|^2 shells, none may exceed) and 1.0 per cent at 64^3 [VERIFIED, Monte Carlo in the run].
  Use a chi-square over shells or allow 1 + 2 per cent of shells.
- M7 ("within 3/sqrt(independent modes)") is 0.67 standard deviations at 32^3 and 0.31 at 64^3 of the
  true scatter of a flat spectator's box variance (13.7 and 10.6 per cent per box), so it fails by
  chance 50 and 76 per cent of the time [VERIFIED]. Compare with the realisation's own lattice sum
  (as T10, 1e-4) and with the expectation at sqrt(sum P^2)/sum P over half the modes.

## 2. Should change (before the card round that contains the item)

- **S1. F1-b is not a reproduction.** It passes the NR scalar spectrum through the KT kernel and
  compares it with the same kernel applied to the linear spectrum. Given the known per-shell agreement
  of 5e-3 it cannot fail, and it tests nothing of the TT sector. The kernel also integrates P_zeta
  beyond the box's k range, so the edge shells are incomplete. Call it "derived from the scalar
  spectrum" or drop it. The kb survey says the same (F1, L70-75).
- **S2. Not every "new" result has the four convergence legs of section 1.2 in its run list.**
  - F5: no k_max/dk = 16 member and no halved-cfl member, although F5-b asks for the box leg.
  - F8: no box or step member.
  - F10: no box member.
  - F6 with sources: no box or step member.
  - F11: no step member.
  - F1: the new runs have no box member.
  Add them to the budget or state which leg is waived and why.
- **S3. F5 narrows paper B's L587 without saying so.**
  - PBH production is named in L587, but no PBH measure is planned (compaction function or
    threshold on the end surface).
  - Debate 2 of the kb survey (the non-linear 5-20 per cent correction at P = 1e-3 to 1e-2 of
    2410.23942 L83) needs the like-for-like F4.3, which is named but not budgeted.
  - Debate 3 (one-loop corrections to CMB scales) is not addressable in a box. Say so.
  - Label the amplitude scan by `noise_mode_scale` (power times A^2 at a fixed background) as a
    numerical rescaling, not a different inflation model.
  - F5 waits for the G3 review (the plan's own dependency; decision 0061 item 6: fresh verifiers
    first), so it cannot be in the first Round C entries.
- **S4. Criteria not yet numerical: F6-a, F6-d, F10-a.** F6-a uses "within the scatter FS show"
  [TO VERIFY], F6-d "no change below A = 100", and F10-a's "onset amplitude" is not defined. F10's
  ladder stops at 300 while F6-d goes to 1000, where FS see the change. Fix the thresholds (for
  example skewness change above 3 standard deviations of its sampling error) before Round B is queued.
- **S5. F7-b has no tolerance and no detectability estimate.** Compute the expected standard error of
  f_NL for the 128 G3 pairs and the listed shells before reading, and state "consistent with 5/2" as
  a number. Build F7-a's synthetic maps at the amplitude of the G3 maps, so the estimator is verified
  in the regime where it is used.
- **S6. F3.**
  - Evaluate the linear r_M on the realisation's own modes, or show that its variation across a
    shell is below 1e-3. Otherwise the 1 per cent of F3-a carries shell-width scatter.
  - Until the mapping to Artigas et al. is derived (the plan's [TO VERIFY]), the comparison with them
    is not a reproduction.
- **S7. Costs and order.**
  - The budget arithmetic holds: 36.83 card-hours from the plan's own unit costs against the printed
    37.2, which is item-wise rounding up; 51.8 with the reserve. The FS step count (1458) and 0.084
    card-hours per 128^3 member are reproduced [VERIFIED].
  - The plan prices the tensor-on runs (F1 tensor-on, F6 with sources, 4.4 card-hours) at the
    scalar-only rate. Measure the cost per cycle of the tensor sources on processors from tensor/check's
    runs, or from q0137 when it has run, before Round B.
  - The 40 per cent reserve is consistent with the preemption overruns of AL2S/AL2U (1.04 and 1.16
    against about 0.6 card-hours, `CARD_COSTS.md`).
  - Disk: with 8 metric dumps per run where the plan does not say otherwise, about 1.1 TB in all
    (largest F5, 0.23 TB). No single run approaches 1 TB, and the total fits in the 7 TB free. State
    the total in the plan.
  - Round B cannot start before `core-v0.11` (q0136 not run, decision 0061 item 1). Branch
    executables are allowed for scouting only.
- **S8. Silent reinterpretation of F11.** Decision 0058's F11 is "the complete numerical study of the
  Langevin equations ... without the long-wavelength approximation". The plan studies the full mesh
  read on uniform-phi slices and plans no solution of the Langevin system with gradient terms. That is
  a defensible reading (the decision's "Needs" column says reference code plus mesh comparison), but
  the plan should say it. The uniform-phi reader is a new capability: test it against a known answer
  before use (decision 0058 item 2), for example the linear delta N on uniform-phi slices against
  the MS zeta per mode.
- **S9. F4.3-F4.7 are named, and only F4.1 (and F4.1b, 3 card-hours "later") is budgeted.**
  Decision 0058 does not require all of them; say in section 0 that F4 is F4.1 only in this gate.

## 3. Notes

- **N1. SPEC_F9, "no source item", is supported at the papers' sharpness.**
  - I read `f9_order.json` of E-20261201-155005-5e56879. In SR at s = 5 the step-pair differences of
    phi at t = pi/2 are 1.44e-5, 8.8e-7 and 5.5e-8 (successive ratios 16.4 and 16.0, so fourth order)
    for lambda = 0.245 to 0.031, and paper B's lambda = 0.031 is the finest member [VERIFIED].
  - The kicks-off control floor (9.3e-9) is a factor 6 below the finest kicks-on difference, so the
    last order is near the floor, as the spec says.
  - I re-expanded the noise output of the scheme class of section 3. Its terms in b, b' h, b dZ/h and
    b' dZ give C4-C7 directly, and the printed tableau as kb read it gives sum beta2 c1 = +1, against
    the required -1 [VERIFIED by my derivation; the tableau itself not read by me].
  - The conclusion covers frozen draws with a smooth window only. If F8 or F11 is changed to a
    Heaviside window or `noise_scheme = markov`, or to s >= 80 at 256^3, section 4 of the spec applies.
    PLAN.md should state the window of F8 and F11.
- **N2. The scalar-only TT leak has an unknown mesh order.** My static symbol (P-A3 failed) shows
  that the leak of evolved runs does not follow (kh)^12. Whoever runs F1 should rely on the amplitude
  pair and the direction classes, not on an order in h.
- **N3. Items not dropped.** I found no item of decision 0058's table F1-F13 that the plan drops
  without saying so. F12's modified gravity, EFT and non-de-Sitter parts and F13 are stated as "no
  run", as decision 0058 item 1(c) requires. The narrowings are S3 (F5: PBH, debates 2 and 3), S8
  (F11) and S9 (F4).
- **N4. Results that would be called reproduction without a reference: F1-b (S1).** F3's comparison
  with Artigas et al. also qualifies until the mapping exists (S6). Everything else labelled
  reproduction has an exact limit or a published number at a locator.
- **N5. Numbers of the plan I reproduced.** (H/(2 pi Mpl))^4 = 6.4e-24, the FS deck (dt = 5.86,
  1458 steps, 0.084 card-hours), the card-hour sum and the disk figures per item. Numbers I did not
  check: F3's r_M values (from runs E-20261201-144726-86d8701 and -145203-e0fe3ef), MF1-MF5, and the
  STOLAS cell size.
