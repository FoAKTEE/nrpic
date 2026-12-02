# F8 design: a regime in which quantum diffusion dominates, that a box can hold

Track E, package `future/f8`, batch 59 (2026-12-02). Answers PLAN.md item F8 as amended by section 6
(A-B3) and the review's blocking item B3 (`../plan_review/REVIEW.md` L78-93). Predictions and
outcomes: `JOURNAL.md` (entries 1-5); every number below names its run or locator. Labels:
[VERIFIED] read at the locator or computed in the named run; [BACKGROUND] standard result;
[JUDGEMENT] my reading; [TO VERIFY] open. P17 = 1707.00537v3 `PBH.tex`, P21 = 2101.05741v3
`USRStochastic.tex`, P1 = 2512.14649v2 `PRD_v2.tex` (paper B), all under `kb-data/raw/arxiv/`
(read-only, never committed). Code units as in `python/nrpic/sf_inflation.py` (G = c = 1, time 1/H*,
a* = 1); physics in reduced Planck units, H = 1e-5 Mpl.

## 0. Verdict in one screen

1. Diffusion domination costs a large curvature spectrum, always. In slow roll the kick-to-drift ratio
   per e-fold is sqrt(P_zeta) (P17 L106-108); in an ultra-slow-roll approach the coasting modes have
   P_zeta = 2/(9 mu_rem^2) whatever the entry slope (P21 L374, with y - x fixed on the classical path),
   and the well itself gives (2/3) mu^2 (1 - x)^2 (P17 L645-647). The larger of the two is at least
   2/(3 sqrt3) = 0.385 [VERIFIED algebra, run E-20261202-091135-4c05fc0]. So no scenario is both
   diffusion dominated and perturbative in zeta; the box can hold it only by starting the box inside
   the well (the entry modes are then longer than the box) and by keeping mu of order 1.
2. The metric of such a box stays perturbative although zeta = dN is of order 0.2-1: on slices of
   constant time a diffusion-dominated phase has delta rho/rho <~ (H/2 pi Mpl)^2 = 2.5e-12, and after
   the exit, on a slope with eps_after, delta rho/rho ~ 2 eps_after zeta (1e-8 for the deck) [JUDGEMENT,
   derived in section 2; not yet measured because the box runs failed, section 6]. Consequence: in this
   regime full GR adds nothing measurable to a lattice of test-field patches; what a box can add over
   the one-patch reference is the gradient coupling at the coarse-graining scale and the spatial
   statistics of first passage.
3. The box's noise is not the Markovian noise of the exact results. With paper B's window (s = 5,
   frozen draws) the patch is a smooth Gaussian process on scales below about 0.2 e-folds, and the
   first passage through a mu = 1 well is slower than the white-noise one by a factor of 2.9 in the
   late decay rate (0.86 against 2.47; T7 of run E-20261202-092042-92d134e); with s = 20 the box-like
   patch is within a factor 1.5 of the white survival down to S ~ 1e-3. At sigma = 1 the separate-
   universe patch carries 30-47 per cent more variance than the lattice (gradients at the coarse-
   graining scale, T5); at sigma = 0.1, 0.35 per cent. So the like-for-like reference of a box is the
   lattice-noise one-patch reference of this package (`scripts/onepatch.py`, R1/R2), not the exact
   formulas, unless sigma <= 0.1 and s >= 20.
4. The release cannot run the flat-well start (candidate a), but runs the tilted well (candidate b).
   All three flat-start 32^3 processor runs on core-v0.12 failed (run E-20261202-092234-1e045ef): the
   homogeneous momentum (lockstep and box mean alike, with or without noise) leaves its free decay by an
   absolute few 1e-10 code units and changes sign within 0.22 e-folds when it starts at 6.7e-10, and
   with the kicks on the fields become non-finite at t = 0.43 (diagnostics E-20261202-093733-d890ced).
   That answers the review's question ("whether the release's noise factor Pi_b/H stays regular
   there"): not for a background momentum near 1e-9 code units, which a USR flat well always reaches.
   The tilted well keeps Pi_b = 6.7e-8 while the background is in the well: its 32^3 run is finite, its
   metric stays perturbative (rms delta K/K <= 4.6e-9) and its exits follow the one-patch reference
   within 0.013 (runs E-20261202-094306-79229b0, E-20261202-100138-68ca4b2).
5. Decision 0069: in this regime the scalar kicks on K and At_ij are proportional to eps1 of the
   background (6e-18 at N* in the deck), so the second-order residual of the metric kicks is negligible
   and the first-order kick of delta phi is exact for a free massless field; the one-point statistics of
   zeta would be nearly independent of the second-order completion. This is a prediction to be tested
   by the paired run of decision 0069 item 2(c), not a result.
6. Verdict: **feasible as candidate (b), the tilted well (mu = 1, v = 0.3, sigma = 0.1, s = 5), after
   one more processor step (a 64^3 rehearsal, CARDS.md P1)**; not feasible as the flat-well start (a)
   or the USR approach (c) on core-v0.12 (section 6, request in section 9). Card entries: `CARDS.md`,
   1.2 card-hours in all (16 seeds at 128^3 and one at 256^3), replacing PLAN.md's 5.4, with the
   criteria of section 8. What it can show: a null test of GR and gradients at stated precision (the
   metric is perturbative by construction) and the spatial statistics of first passage; it cannot
   show a GR effect on the tail, and its tail rate is that of the box's coloured noise, not the
   Markovian pi^2/(4 mu^2).

## 1. What "diffusion dominated" requires (the numbers of the review's B3, rechecked)

| Quantity | Formula (locator) | mu = 1, H = 1e-5 Mpl |
|---|---|---|
| well width | Dphi = mu H/(2 sqrt2 pi) (P21 L234-237) | 1.125e-6 Mpl (2.245e-7 code) |
| critical entry velocity | dphi/dN = 3 Dphi (P21 L215-218) | eps_crit = 5.70e-12 |
| P_zeta of the modes leaving at entry y | 2/(9 mu^2 y^2) (P21 L374 with x = 0... y) | 0.222 at y = 1 |
| coasting distance / well | y_in = sqrt(2 eps_in)/(3 Dphi) | 4.2e4, 419, 13 for eps_in = 1e-2, 1e-6, 1e-9 |
| mean passage from x | mu^2 x (1 - x/2) (P17 L640) | 0.5 from x = 1 |
| variance | (2 + x(x - 2)) mu^2 <N>/3 (P21 L504) | 1/6 from x = 1, sigma_zeta = 0.41 |
| tail rate | pi^2/(4 mu^2) (P17 L574-577; P21 L521, L641) | 2.467 per e-fold |
| survival at the end of the noise | (4/pi) exp(-pi^2 DN/(4 mu^2)) (leading term) | 7.5e-3, 1.4e-3, 2.5e-4, 4.4e-5 for 32^3, 64^3, 128^3, 256^3 |

All [VERIFIED] in run E-20261202-091135-4c05fc0 (`results/design.json`, `fig/fig_design.png`). The
box's noise interval is ln(N/4) e-folds of modes (2.08, 2.77, 3.47, 4.16 for N = 32-256): for a
first passage that ends inside it (S < 1e-3 with white noise) mu^2 < 0.72, 0.96, 1.19, 1.44.

## 2. The three candidates

(a) **Start inside the flat well** (the stochastic initial slice at x* = 1 with a small velocity).
The entry modes are longer than the box, so the box holds only the well's modes, P_zeta <= (2/3) mu^2.
Drift per e-fold 3 y e^{-3N} against noise sqrt2/mu (x units, P21 L228-232): diffusion dominated for
y* << 1/mu. Observable: the first-passage time per cell (the fraction of cells past x = 0 against
time) and the one-point PDF of zeta per cell from the cells' (phi, Pi) after the exit (all exited
cells follow one trajectory on the slope, so zeta is the delay of the exit). Reference: P17's flat
well (exact for white noise) and this package's lattice-noise one-patch R1/R2 (same noise interval,
window, sigma and initial slice). Box: mu^2 = 0.5-1 at 128^3 or 256^3 (section 1). Constraint found
here: the release's level-0 background has Pi_b = 3 y* Dphi e^{-3N}, 6.7e-10 code units at y* = 1e-3,
and fails there (section 6).

(b) **A flat or gently tilted section between two walls** (`potential = table`). A tilt v (x per
e-fold) gives the background a slow-roll velocity v Dphi, the box background an exit after 1/v
e-folds, and cells left in the well when the noise ends an exit by drift (no stuck cells). Exact
reference: D k0^2 + v^2/(4D), tan k0 = -2 D k0/v, D = 1/mu^2 (derivation below; checked by T4 of run
E-20261202-092042-92d134e: Monte Carlo 2.936 +- 0.151 against 3.005; mean 0.4265 against 0.4261).
Diffusion dominated while the Peclet number v mu^2 < 1. The classical slow-roll P_zeta of the tilt is
2/(v^2 mu^2) (> 1 by construction). Background momentum v Dphi_code ~ 7e-8 code units at v = 0.3,
constant while the background is in the well: the release runs it (T01, section 6).

(c) **A plateau approached through a decaying USR phase** from a slow-roll segment with eps_in. The
coasting lasts (1/3) ln[sqrt(2 eps_in)/(3 Dphi_rem)] e-folds: 3.55 at eps_in = 1e-2 (does not fit in
3.47 or 4.16 e-folds of modes together with a diffusion phase), 0.86 at 1e-9 (fits) [VERIFIED, run
E-20261202-091135-4c05fc0]; its modes have P_zeta = 2/(9 mu_rem^2) = 0.22 for mu_rem = 1 whatever
eps_in, so (c) is (a) with the coasting modes inside the box, and its background momentum passes
through the same small values as (a). It adds the transition, where the separate-universe picture is
disputed (kb survey F5 debate 1), but it is no more feasible than (a).

Tilted-well formula [BACKGROUND, derived here]: the adjoint Fokker-Planck operator D d2/dx2 - v d/dx
with absorbing x = 0 and reflecting x = 1 has eigenfunctions e^{v x/(2D)} sin(k x) with eigenvalue
Lambda = D k^2 + v^2/(4D); f'(1) = 0 gives tan k = -2 D k/v, k0 in (pi/2, pi); v -> 0 gives pi^2 D/4.
The mean passage time is x/v - (D/v^2) e^{-v/D} (e^{v x/D} - 1), which tends to mu^2 x (1 - x/2).

Density contrast during diffusion domination [JUDGEMENT, derived]: diffusion dominates when the drift
per e-fold V'/(3H^2) <= H/(2 pi) (Mpl = 1); the density difference of two patches a field distance
dphi apart on a constant-time slice is V' dphi + Pi dPi, so delta rho/rho <= V' (H/2 pi)/(3 H^2) <=
H^2/(4 pi^2) = 2.5e-12. The large zeta is a delay of the end of inflation, converted into density only
after the exit; on the deck's slope (beta = 1e-4 Mpl^-1, eps_after = 5e-9) it is 2 eps_after zeta =
1e-8 zeta.

## 3. Exact references (one patch)

`scripts/onepatch.py`: P17's series PDF, survival and moments of the flat well; the tilted-well rate;
a white-noise phase-space Langevin (P21 L228-232, Euler-Maruyama with the Brownian-bridge test at the
absorbing end, reflection at x = 1). Tests (run E-20261202-092042-92d134e, `results/onepatch_tests.json`,
`fig/fig_onepatch_tests.png`): T1 closed forms to 1e-14; T2 mean +0.28 per cent, variance +1.1 per
cent, tail rate 2.499 +- 0.129 against 2.467 (+1.3 per cent: the plan's F8-a, 5 per cent, holds for
the reference), binned chi^2 2.4 per bin (failed as written, not located); T3 the tail rate at y_in =
0.5 is 2.454 (-0.6 per cent; P21 L641 reproduced); T4 tilted well as above.

## 4. The one-patch reference with the box's noise

`box_like()` drives a patch (x, dx/dN) with the box's own noise: the shells 0 < |n|^2 <= nmax2 with
their multiplicities M_s, the massless de Sitter mode function, the window W = (1 + tanh[s ln(sigma a
H/k)])/2, frozen draws (one circular complex Gaussian per shell and patch: for one-point statistics
of one patch the sum over the vectors of a shell is exactly one such variable), the box's initial
slice (the IR field W dphi and its derivative at N*), on the deck's potential (flat well, C2 edges of
width Dphi/4, slopes beta = gamma = 1e-4 Mpl^-1). R1 = separate universe (kicks W' dphi on x and
W' dphi_N on dx/dN, no gradient term); R2 = R1 plus the per-shell gradient term, so that a free field
is exactly sum W dphi (what the lattice holds). Findings (same run):
- T5 free field, 128^3 mode set: R2 at the end of the noise is 1.09 times the continuum (2/mu^2) ln 32
  (lattice shells, window tails); R1/R2 = 1.47 at sigma = 1 and 1.0035 at sigma = 0.1.
- T6/T7 deck potential, mu = 1, 128^3 mode set: the survival is far from the white one at s = 5
  (median 0.292 against 0.378; S(1) = 0.270 against 0.108; late rate 0.86 against 2.47; 4.2 per cent
  of the patches still in the well when the noise ends) and approaches it at s = 20 (S(1) = 0.089,
  late rate 3.1) and s = 100 (S(1) = 0.062).
- Reason [JUDGEMENT, consistent with T7]: frozen draws with a smooth window make the patch a smooth
  process below about 1/s e-folds, and the box's first e-fold is carried by the few lowest shells
  (|n|^2 <= 7, one of 6 vectors carries 0.24 of Var x at N* already); a smooth process crosses a level
  less often than Brownian motion of the same variance (no "cross and return" paths).

## 5. What a lattice of coupled patches adds

- Gradients at the coarse-graining scale: a measured effect, 30-47 per cent of the linear variance at
  sigma = 1 (T5); at sigma = 0.1 below 0.4 per cent. A box at sigma = 1 differs from any separate-
  universe reference for this reason alone; that difference is real (gradients) but is a property of
  coarse-graining at the horizon, not of diffusion domination.
- Spatial statistics: the box gives the field of first-passage times (where the late exits sit, their
  sizes and profiles), which a one-patch reference cannot; with the delta-N map this is the input of a
  compaction-function statistic (decision 0066 item 4) [JUDGEMENT].
- The constraints: in this regime they carry nothing beyond (H/Mpl)^2 (section 2); the Hamiltonian and
  momentum records are a check of the code, not of physics.

## 6. The 32^3 feasibility runs on the release (processors)

Decks `inputs/f8w32_s0.1.athinput` (W01), `f8l32_s0.1` (L01, flat table: a free massless field),
`f8w32_s1` (W1), made by `scripts/make_deck.py` (mu = 1, x* = 1, y* = 1e-3, beta = gamma = 1e-4 Mpl^-1,
edge width Dphi/4 so the edge curvature is m = 44.7 H and m dt = 0.88, nmax2 = 64, dt = 0.0196, mode
functions massless de Sitter at N*). Run E-20261202-092234-1e045ef (core-v0.12 processor build, 1
core, `scripts/run32.sh`):
- W01 and L01: segmentation fault at t = 0.75 after the fields became non-finite; rms phi and Pi
  followed the expected sizes to t = 0.39 and jumped by four decades between t = 0.39 and 0.43.
- W1 (sigma = 1): guard stop (exit 3) at t = 0.49 (rms phi 1.4e8 Dphi_code).
- In all three the lockstep momentum Pi_b of level 0 leaves -6.73e-10 e^{-3t} within 0.06 e-folds
  (-6.01e-10 at t = 0.059 against -5.64e-10) and changes sign at t = 0.22, although V' = 0 exactly at
  the lockstep's position (both tables) [VERIFIED from `<case>/f8.sf.hst` columns 19-20].
- Diagnostics (run E-20261202-093733-d890ced; reading E-20261202-094701-877c307,
  `results/read_diag.json`, `fig/fig_read_diag.png`, looked at): D1 (kicks off) finite, D2 (Pi_b 100
  times larger, y* = 0.1) finite with Pi_b within 0.4 per cent of the free decay for t < 0.1 and 2.6 per
  cent at t = 0.77, D3 (no noise at all, homogeneous box) finite but its lockstep Pi_b AND its box-mean
  Pi depart together, D4 (noise_level = 1) fails like L01. In W01, L01, D1, D3 and D4 the departure is
  the same deterministic zig-zag (largest relative departure 0.23 before t = 0.1, first sign change at
  t = 0.236); at sigma = 1 (box 2 pi instead of 20 pi) it is larger (0.63). So: (i) the homogeneous
  momentum of the release departs from Pi_0 e^{-3t} by an absolute few 1e-10 code units within 0.1-0.2
  e-folds, without noise, in an exactly flat table (V' = 0 there; the code's Hermite formula evaluated
  on the file gives 0.0); cause not found [TO VERIFY by core]; (ii) the runaway needs the kicks and a
  background momentum at that floor (D1 and D2 survive; L01 and D4 do not). Any F8 deck must keep
  |Pi_b| far above a few 1e-10 code units: the flat-well start (6.7e-10 at y* = 1e-3, and e^{-3N} below
  any starting value after a few e-folds) cannot; the tilted well (6.7e-8, constant while in the well)
  can if T01 holds (entry 5).
- Tilted well T01 (candidate b; deck `inputs/tilt/f8t32_s0.1.athinput`, tilt V'/V0 = 3.376e-7 Mpl^-1,
  i.e. drift v = 0.3 per e-fold, Peclet 0.3; background on the tilt's attractor, Pi_b = -6.73e-8; table
  V - V0 with `v_offset`): run E-20261202-094306-79229b0 finite to t = 5; reading E-20261202-100138-68ca4b2
  (`results/read_tilt.json`, `fig/fig_read_tilt.png`): the fraction of cells past the exit follows the
  tilted box-like reference R1 within 0.013 at every dump (0.768 against 0.756 at N = 1, 0.959 against
  0.946 at N = 3, 0.997 against 0.992 at N = 5; one realisation); the lockstep Pi_b stays within 3.5 per
  cent of its attractor value until the background exits at t ~ 3.4; rms delta K/K <= 4.6e-9 and
  <|H|/[H]> <= 1.5e-11 throughout (design D2 confirmed: the metric stays perturbative although the field
  fills the well and leaves it); <|M|/[M]> is 0.80 at t = 0 and falls to 0.0085 at t = 5 (the initial
  slice's momentum constraint, not small against its own tiny magnitudes here; not examined).

## 7. Decision 0069: what could and could not be claimed

Could, with the tilted deck (sections 6, 8): (i) the fraction of cells past the exit against time and the
one-point PDF of zeta per cell, compared with the lattice-noise one-patch reference R1 at the same
s, sigma, mode set and slice, at a stated precision (a null result of GR and gradients if they agree,
as G3 was); (ii) the tail rate fitted between 3 and 6 standard deviations against R1's, and against
the exact pi^2/(4 mu^2) only at s >= 20 and sigma <= 0.1 where T7 shows the box-like reference near
the white one; (iii) the spatial statistics of exit times. Each comes with the statement of decision
0069 item 2(c): it depends on the second-order completion of the kicks only through the metric kicks,
which scale with eps1 of the background (6e-18 here) and are therefore predicted negligible, to be
shown by the paired run (option on and off at the same draws) when the option is released.
Could not: any statement about primordial black holes (the box ends before the end of inflation;
the conversion of zeta into density happens later); anything about a regime with a non-perturbative
metric (none exists inside a diffusion-dominated box, section 2); anything at sigma = 1 called a
comparison with stochastic delta N without the gradient caveat of T5; the "eternal" regime mu >> 1
(it does not fit in a box: S(DN) ~ 1 for mu^2 >> 1.4).

## 8. Criteria fixed now (for the day the release can run it)

- F8-a (reference): white-noise tail rate within 5 per cent of pi^2/(4 mu^2): HELD (2.499 +- 0.129
  against 2.467, run E-20261202-092042-92d134e).
- F8-b0 (box sanity, processors, before any card run): finite to t = 5; lockstep Pi_b within 5 per cent
  of its attractor while the background is in the well (T01: 3.5 per cent); rms (K - <K>)/<K> below 1e-7
  (T01: 4.6e-9); exit fraction within 0.05 of the tilted R1 at every dump (T01: 0.013). HELD at 32^3 for
  the tilted deck (entry 7); to be repeated at 64^3 (CARDS.md P1).
- F8-b1 (exits): per dump, |f_box - f_R1| below 3 combined standard errors, the box's error from the
  scatter over seeds (16 at 128^3), R1 with 1e5 patches; at sigma = 0.1 and s = 5.
- F8-b2 (tail): the decay rate of the cells' exit-time survival between S = 1e-2 and 1e-4, box against
  R1 at the same s, within 3 combined standard errors; reported with the white-noise rate beside it.
- F8-b3 (metric, decision 0069): rms delta K/K <= 1e-7 and |H|/[H] <= 1e-6 throughout; if larger, the
  run is outside the regime this design claims and nothing of it is stated.

## 9. What is needed before any card time (requests)

- core (defect, minimal reproducer): `inputs/f8l32_s0.1.athinput` with `scalar_field/noise_mode_scale=0`
  and `time/tlim=1.0` (32^3, one core, about a minute; run D3 of E-20261202-093733-d890ced): a homogeneous
  box in an exactly flat table (V' = 0) with `pi0` = -6.7e-10 code units; the box mean of Pi and the
  lockstep Pi_b both leave Pi_0 e^{-3t} by a step-to-step zig-zag of a few 1e-10 and change sign at
  t = 0.236, larger at sigma = 1 (box 2 pi) than at sigma = 0.1 (box 20 pi). With the kicks on (L01,
  W01, W1, D4) the fields become non-finite and the processor run ends in a segmentation fault. Asked:
  the cause; whether the kicks can be built regular as Pi_b -> 0 (delta phi from u/a rather than
  (Pi_b/H) R, singular where z = a Pi_b/H vanishes); a stop with a message instead of the fault; and
  why the initial slice's <|M|/[M]> is 0.8 at t = 0 in the tilted deck (T01).
- kb: the coarse-graining prescription of zeta in stochastic delta N for a cell scale (the
  conditional mean of the remaining e-folds given the state when the scale leaves the window) with
  its locator (Tada and Vennin 2111.15280, or Ando and Vennin 2012.02031) [TO VERIFY], needed for
  cells still in the well when the box's noise ends.
