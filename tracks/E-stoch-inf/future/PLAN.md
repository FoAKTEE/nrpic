# Plan of the future-work programme F1 to F13 (decision 0058 item 3)

Track E (E-stoch-inf), written 2026-12-01 by the helper of package `future/plan` for the lead and for
the independent reader who reviews it before production (decision 0058 item 3). Everything a number
rests on is named by a run id of `tracks/E-stoch-inf/runs/`, a file of this repository, or a locator
`<arXiv id>v<k>:<file>:L<lines>` in the fetched sources under `kb-data/raw/arxiv/` (read-only, never
committed). Labels: [VERIFIED] read at the locator or computed in a named run; [BACKGROUND] standard
result; [JUDGEMENT] our choice; [TO VERIFY] open. Paper A = arXiv:2401.08530v2
(`Stochastic_Inflation.tex`), paper B = arXiv:2512.14649v2 (`PRD_v2.tex`); kb survey =
`git show origin/kb/main:tracks/kb/future_work/SURVEY.md`; kb tensor survey =
`git show origin/kb/main:tracks/kb/tensor_sota/SOTA_TENSOR.md`.

Supporting work of this package (all in `tracks/E-stoch-inf/future/plan/`, README there):
the F9 measurement and specification (`f9/SPEC_F9.md`), the specification of several scalar fields
(`mf/SPEC_MULTIFIELD.md`), the F3 reading from existing dumps (`f3/`), their predictions and
outcomes (`JOURNAL.md`).

## 0. The plan in one screen

| Item | Kind of result | First scenario | Waits for | Card-h (this gate) | Round |
|---|---|---|---|---|---|
| F1 TT projection, SIGW from a Bunch-Davies vacuum | new (leakage-separated upper bound or measured SIGW) + exact checks | SR, USR of paper B, tensor off | nothing for the scalar-only part; F2 for the rest | 4.4 | A (processors), C |
| F2 tensor sources | reproduction of exact linear limits | SR, USR | core-v0.11 (branch `core/noise-tensor`) | 0.9 (T8, T9) | B |
| F3 isotropic vs anisotropic K; momentum constraint in USR | reproduction (paper B Fig. specAK, done) + new quantitative split | SR, USR | nothing (first reading done today) | 0.2 | A |
| F4 other histories | reproduction (exact linear spectrum) + comparison with a published lattice (STOLAS) | Starobinsky linear (kink) | nothing (`potential = table` exists) | 3.0 | A, C |
| F5 non-perturbative USR, PBH, debates | new (convergence is part of the result) | inflection at raised amplitude | nothing | 8.0 | C |
| F6 non-linear PGWs, scalar-induced included | comparison with a published simulation (Florio-Shellard, initial-data tensors) + new | FS quadratic set-up; USR with both sectors | F2 (+ one option, section 4) | 10.3 | B, C |
| F7 non-Gaussianity of a new kind | estimator verified on a known map; USR f_NL vs exact limit; extra field: new | local-f_NL map; inflection; spectator | estimator (Track E); several fields (core) | 0 now; 3 later | A, D |
| F8 diffusion-dominated regimes | comparison with exact separate-universe tails; differences new | flat well with mu about 1 | nothing (`potential = table`) | 5.4 | A, C |
| F9 stochastic integrator | measured (runs E-20261201-144554-f7a5540, -155005-5e56879): fourth order kept at the papers' sharpness (lambda = s H dt = 0.031-0.061), lost above about 0.5-1; scheme specified for sharp and white-noise cases | paper B SR, USR at 32^3 | nothing (no source item now, decision 0060 item 7) | 0 | done |
| F10 tensor DOF non-perturbatively | new (with sources); like-for-like with FS without sources | tensor-only, amplitude ladder | F2 | in F6 | B, C |
| F11 uniform-field-gauge Langevin without the long-wavelength constraint | comparison with paper A's published Langevin statistics (reproduced in `repro/langevin`); differences new | paper A plateau + cubic | uniform-phi slice reader (Track E) | 2.1 | A, C |
| F12 several fields; modified gravity, EFT, non-dS | several fields: reproduction of linear/delta-N limits then new; the rest: no run | spectator; double quadratic turn | several fields (core, `mf/SPEC_MULTIFIELD.md`) | 2.9 | D |
| F13 path integral, loops | theory, not a run | - | - | 0 | - |
| reserve (preemption, reruns: about 40 per cent of the 37 above) | | | | 15 | |
| **total** | | | | **about 52 of 120** | |

Card-hours: Track E has 120 to the next gate (decision 0058); about 11.2 are used by G3
(`STATUS.md`, "G3 about 11.2"). This plan asks for about 52 including the reserve; the rest stays
unallocated until the first results are read. Cost basis [VERIFIED]: a 256^3 paper-design run costs
0.52-0.71 card-hours at level 0 and 1.04-1.16 at level 2 (`repro/figs/CARD_COSTS.md`, runs
E-20261123-021204-2f573ec, -040126-2d0323c, -040327-ccae634, -153146-d965002); a 128^3 G3 box about
0.04 (11.2 card-hours over 288 boxes, `STATUS.md`). Disk [VERIFIED]: one 256^3 dump with the metric
is 3.6 GB (`usr.sf.00010.dump` of E-20261123-021204-2f573ec, 3 623 879 240 bytes), the 41 dumps of
that run 162 GB; /data is 94 per cent full. Every new 256^3 run in this plan writes at most 8 dumps
with the metric (about 29 GB) unless stated; nothing is deleted.

## 1. Definitions shared by all items

### 1.1 The two scenarios of paper B [VERIFIED, PRD_v2.tex L400-424, L505-519]

| | Quadratic (slow roll, "SR") | Higgs-like inflection (USR) |
|---|---|---|
| Potential | V = m^2 phi^2/2 | V = Lambda v^4 phi^2 (3 phi^2 + 2 sqrt2 phi v + 6 v^2) / (3 (3 phi^2 + 2 v^2)^2) |
| Parameters | eps1 = 0.01, eps2 = -0.02 (eps2 = -d ln eps1/dN), H0 = 1e-5 Mpl | Lambda = 1.86e-6, v = 0.198 Mpl, phi0 = -1.2 Mpl |
| Span | N* - N0 ~ 5, N_f - N* ~ 8 | N* - N0 ~ 3, N_f - N* ~ 10 |
| Window | W = (1 + tanh[s ln(k_sigma/k)])/2, s = 5, sigma = 1 (L509-512) | same |
| Lattice | N = 256, k_max = N k_sigma*/4, Mpl = 100 program units, geodesic gauge | same |

Our decks: `tracks/E-stoch-inf/repro/scope/inputs/sr_paper.athinput` and `usr_paper.athinput`
(code units G = c = 1, time unit 1/H*, a* = 1, box 2 pi/sigma; derivation and audit
`repro/scope/SETUP_AUDIT.md`). Every item that uses "SR" or "USR" means these decks with the
overrides it names.

### 1.2 What "reproduction", "comparison" and "new" commit us to

- Reproduction: a reference (exact limit or published number with locator) exists; the criterion is
  a tolerance fixed below, judged on the run's own numbers.
- Comparison with a published simulation: we state what a like-for-like run needs, build only that,
  and report differences with their cause tested, not assumed.
- New (no reference): the result is stated only with its convergence in mesh (two meshes at fixed
  box and k range; three where the order is to be read), box (k_max/dk changed at fixed resolution),
  step (cfl halved) and realisations (mean and standard error over at least 4 seeds, or the number a
  tail statistic needs), and every capability it uses has passed a test against a known answer first
  (decision 0058 item 2).

### 1.3 Standard measurements

Per-shell spectra from dumps with the readers of `repro/figs` and `g3/` (zeta map by delta N on the
end surface: `g3/zeta_verify/`); TT projection with `tensor/check/tt_power.py` (cleared on analytic
fields A1-A8, run E-20261201-132521-7ac322a); momentum-constraint split with
`future/plan/f3/momsplit.py` (this package). Constraint norms from the `.sf.con.hst` records.

## 2. Items

### F1. Transverse projection of the anisotropic sector; scalar-induced GWs from a Bunch-Davies vacuum (B L562)

- Kind: new. No inflation-era TT spectrum from stochastic NR is published (kb survey F1 [VERIFIED
  there]). Exact checks only: (i) the projector on analytic fields (done, see 1.3); (ii) the TT
  power of a tensor-on run equals the linear tensor power (F2); (iii) after inflation the radiation
  era Omega_GW from a Gaussian P_zeta through the Kohri-Terada kernel (1804.08577v2:2ndOrderGW_rev.tex
  L154, L207-209, L300-301; flat P = A gives 0.8222 A^2, L349; reproduced by kb run
  kb-20261201-133140-7d6c2c8). The review's tail formula (2109.01398) is NOT used: its normalisation
  is unresolved (kb survey F1, factor 4-5).
- Scenarios: SR and USR with tensor sources off (scalar-induced only), then on (after F2).
- Criteria fixed now:
  - F1-a (leakage or signal): in the scalar-only runs, the ratio of TT power at fixed k <= k_max/2
    between the 128^3 and 256^3 members of the k_max/dk = 8 pair (C128S/CL256S, existing) decides:
    ratio 64 (sixth-order stencil leakage, 2^6) within a factor 1.5 means leakage-dominated and only
    an upper bound on the scalar-induced power is stated; ratio within 1 +- 0.1 means a
    [AMENDED 2026-12-01 (lead, batch 49), section 6, A-B1: this rule is withdrawn; the amplitude pair decides]
    resolution-independent signal, reported as new with the convergence of 1.2. Expected size of the
    physical SR signal (H/(2 pi Mpl))^4 ~ 5e-24 (`tensor/spec/AUDIT.md` R10, order of magnitude), far
    below the leakage [JUDGEMENT], so SR gives a bound; USR is where a signal can exceed it.
  - F1-b (post-inflation reading, reproduction): Omega_GW^RD from the NR P_zeta of the USR run through
    the KT kernel (Gaussian) agrees with the same kernel applied to the linear MS spectrum within
    2 per cent at every k with Omega above 1e-3 of its peak (the NR spectrum is within 5e-3 of linear
    per shell, `repro/figs/RESULTS.md` Fig. 5). The non-Gaussian correction is outside this criterion
    (new, F6).
- Runs: (1) existing dumps, processors: RSF256, USF256, C128S/CL256S, AL2S/AL2U through
  `tt_power.py dump` (AUDIT section 5 item 2), 0 card-h, about 2 processor-hours, no new disk beyond
  json. (2) USR tensor-off at 256^3 x 4 seeds with 8 metric dumps (2.8 card-h, 4 x 29 GB) and the
  same 4 seeds at 128^3 (0.16), one member at cfl 0.125 (1.4): 4.4 card-h, about 130 GB.
- Order: after F3's 256^3 reading (same dumps, one pass).

### F2. Tensor (graviton) stochastic sources (B L693, A L734-781)

- Kind: reproduction of exact linear limits: P_T = 2 H_c^2/(pi^2 Mpl^2) per polarisation pair at
  crossing (Tasinato 2201.10333 L1271-1281 per the kb tensor survey row 1), next order
  x (1 - 0.541 eps), r = 16 eps at leading order, n_T = -2 eps (rows 1-3).
- Capability: branch `core/noise-tensor` (source commit 01202bb7, decision 0060 item 1), candidate
  for core-v0.11; release needs the card check (q0136), Track E's independent check, and the corrected
  processor battery (decision 0060 item 1). Track E's specification and fixed tests:
  `tensor/spec/SPEC.md`, `tensor/spec/TESTS.md` (T0-T10), criteria `stage/G2T/CRITERIA.md`.
- Criteria: those of TESTS.md and CRITERIA.md, unchanged here (decision 0060 item 4 for the ones core
  reports as not holding as written).
- Runs: T0-T7, T10 processors (package `tensor/check`, in progress); T8, T9 at 256^3, 0.9 card-h
  (queue entry by that package). Not repeated in this plan's budget beyond those 0.9.

### F3. Isotropic vs anisotropic extrinsic curvature; the anisotropic part of the momentum constraint in USR (B L572)

- Kind: reproduction of paper B Fig. specAK (done: REPRODUCED as a figure, statement S26 in part,
  `repro/figs/RESULTS.md` Fig. 6) and new: the quantitative comparison paper B leaves open.
- Done today (this package, JOURNAL entry 3): the momentum-constraint split per shell,
  r_M = sum|d_j At_ij|^2 / sum|(2/3) d_i K|^2, on all dumps of the existing 64^3 paper-design runs
  M64S and M64U (run E-20261123-020704-2b99463), registered as E-20261201-144726-86d8701 (reading) and
  E-20261201-145203-e0fe3ef (figure `fig_f3_momsplit.png`, judgements). Results [VERIFIED by those
  runs]: the linear identity r_M = 1.5 P_Kt/P_K holds to 7.6e-6 below k_max/2; slow roll: median
  r_M at most 1.1e-5 for N >= 5, 5.0e-10 at N = 8.1; USR: median r_M at least 0.52 for 0 < N < 5,
  0.5-1 on super-Hubble shells (k < 0.1 aH) from N = 3.5 to 7, falling after the USR phase (1.1e-4 at
  N = 10); the momentum constraint closes to 7.7e-5 of |I|^2 with S_i = -Pi d_i phi.
- Reference for the next step: the linear prediction of r_M(k, N) on the same background
  (first-order perturbations in the code's geodesic gauge, from the MS solutions per shell), and the
  linear non-adiabatic pressure of Artigas et al. (2504.05937v2:main.tex L375-381, L575, L620 per the
  kb survey) mapped to r_M [TO VERIFY: the mapping between their D~ and our D_i is not derived yet].
- Criteria fixed now: F3-a, per shell and dump with r_M > 1e-6, NR r_M within 1 per cent of the
  linear prediction (the difference second order: it changes by a factor 4 +- 20 per cent between
  `noise_mode_scale` 1 and 0.5 at 64^3); F3-b, the median r_M on super-Hubble shells at
  N = 4, 5, 6 changes by less than 5 per cent from 64^3 to 256^3 (USF256, RSF256: existing dumps with
  the metric) and from level 0 to level 2 (AL2U/AL0U, existing); F3-c, scatter over realisations:
  4 seeds of USR at 128^3, standard error of the median r_M per dump below 10 per cent of it.
- Runs: 256^3 reading of USF256, RSF256, AL2U, AL0U (existing; processors, about 2 h, 3 cores,
  reading about 400 GB sequentially); linear reference script (Track E, processors); 4 USR seeds at
  128^3 (0.16 card-h, 8 dumps each, 4 x 3.6 GB) and the half-amplitude 64^3 pair (processors).

### F4. Other inflationary histories (B L520)

- Kind: reproduction of an exact linear spectrum, then comparison with a published lattice
  stochastic-delta-N statistic. Ordering from the kb survey F4 (cheapest first) [JUDGEMENT there].
- F4.1 Starobinsky's linear potential [VERIFIED, 2405.10692v2:draft_JCAP.tex L683-692, L745-760]:
  V = V0 + A_+ (phi - phi0) for phi > phi0, V0 + A_- (phi - phi0) below; H0 = 1e-5 Mpl,
  A_+ = sqrt(9 H0^6/(4 pi^2 x 8.5e-10)), A_- = A_+/1700; (phi_i, pi_i) = (1.93e-2 Mpl, -5.45e-7 Mpl^2);
  delta-N end surface phi = -1.87e-2 Mpl; exact linear spectrum
  P_zeta/P_IR = 9 (Lambda-1)^2 (sin k - k cos k)^4 / k^6 + [3 (Lambda-1)/(2k^3) ((k^2-1) sin 2k +
  2k cos 2k) + Lambda]^2 with Lambda = 1700, P_IR = 8.5e-10, k in units of the mode at the kink
  (L748-754); lattice delta-N one-point PDF fitted by a Gaussian of sigma_zeta = 0.095 (L760), peak at
  n_* = 4.47 (L758). kb run kb-20261201-133140-7d6c2c8: dip at 0.038 k0, maximum 6.40e-3 at 3.07 k0,
  plateau 2.43e-3 (a semi-analytic reference, not a published number). Three-slope variant with
  f_NL^(1pt) -> 5/2 (2604.00978v3:main.tex L939-944, L1074-1078) as F4.1b.
- Deck: SR deck family with `potential = table` (exists in the release, `scalar_field.cpp` L106-139:
  rows phi, V, dV/dphi, equally spaced), the kink smoothed over a width delta_phi and the dependence
  on delta_phi measured (two widths); mode file from our MS reference with the same table; start
  N* so that the 256^3 window covers 0.06 k0 to 4 k0 (4.2 e-folds: the k^4 rise and the first maximum;
  the dip at 0.038 k0 lies outside one box and needs a second box shifted by ln 2).
- [AMENDED 2026-12-01, section 6, A-B2: F4-a's exact-formula leg gets a sampling tolerance; F4-c compares
  NR/linear ratios over the same k range; STOLAS peak at 3.14 k0]
- Criteria fixed now: F4-a, NR per-shell power after freeze within 1 per cent of the exact formula
  (evaluated at the shell's k, Lambda and P_IR of the deck) for k <= k_max/2, and within 2 per cent
  of the realisation's own linear power (MS reference with the smoothed kink) at every shell;
  F4-b, the change from the kink width delta_phi to delta_phi/2 below 0.5 per cent per shell;
  F4-c (comparison with STOLAS, like-for-like): the one-point standard deviation of zeta coarse-grained
  at the same scale as STOLAS's lattice [TO VERIFY: their cell size and window from the source] on the
  end surface phi = -1.87e-2 within 2 standard errors over 4 seeds of 0.095, the remaining difference
  reported with its cause tested (gradients, coarse-graining).
- Runs: processors 32^3, 64^3 (deck, slice, smoothing pair); 256^3 x 4 seeds (2.8 card-h, 8 dumps,
  about 120 GB) + 128^3 x 4 (0.16): 3.0 card-h. F4.1b later (3.0).
- F4.2 is paper B's inflection (done). F4.3 transient USR of Caravano et al. (2410.23942) and F4.5
  the Gaussian bump (1911.00057) need tabulated potentials and long backgrounds; F4.4 is paper A's
  plateau + cubic (F11); F4.6 constant-roll hilltop (2606.09690) has a Fokker-Planck reference only;
  F4.7 the resonance (2502.06783) is expensive in the step. These follow F4.1 if it holds.

### F5. Non-perturbative experiments; USR and PBH production; the debates (B L543, L587)

- Kind: new (no full-GR reference with gradients); exact separate-universe limits and published
  stochastic-delta-N statistics for comparison (kb survey F5). Track E's G3 (tail statistics of zeta,
  128 pairs) is its first part.
- Scenario: the USR deck with the amplitude raised by `noise_mode_scale` = A in {1, 3, 10} (power x
  A^2: peak Delta[R] from about 1 to about 100 times larger, `repro/figs/RESULTS.md` Fig. 5), a
  scan towards the non-perturbative regime.
- Criteria fixed now (judged per amplitude): F5-a, at A = 1 the G3 statistics reproduced within their
  errors (consistency); F5-b, the departure of the per-shell spectrum from linear, (P_NR - P_lin)/P_lin,
  scales as A^2 at small A (second order) - the amplitude at which it exceeds 10 per cent is the
  result, with its mesh (128/256) and box (k_max/dk 8/16) dependence below 20 per cent; F5-c, the
  one-point PDF of zeta at N_f: skewness and the tail fractions F_pm(3), F_pm(4) with standard errors
  over at least 32 seeds per amplitude at 128^3; the comparison with the separate-universe result of
  the same potential (our one-patch reference `langevin/scripts/ref_spec.py`, paired streams) is
  reported as a difference with its convergence, never as a reproduction; F5-d, the debate on the
  separate universe at sudden transitions (2311.03281v2 L147 vs 2408.09964v2 L73-76): the per-patch
  delta N of the box against the NR zeta on the same patches, reported at two meshes.
- Runs: 3 amplitudes x 32 seeds x 128^3 (96 x 0.04 = 3.8 card-h; 2 metric dumps each at 0.45 GB:
  86 GB); 256^3 x 4 seeds at A = 10 (2.8 card-h, 8 dumps each: 116 GB) and one level-2 member (1.2):
  about 8 card-h, about 0.2 TB.
- Order: after the G3 review (decision 0060 item 3), so that the G3 conventions are fixed.

### F6. Fully non-linear primordial GWs, scalar-induced included (B L587)

- Kind: comparison with a published simulation (Florio and Shellard, 2412.19731: all tensor modes in
  the initial data, no sources) and new (with sources, and scalar-induced during inflation).
- Like-for-like with Florio-Shellard [VERIFIED there, kb tensor survey rows 9-10]: quadratic,
  m = 1e-4 m_pl, phi0 = 4 m_pl with G = m_pl^-2 (so our G = 1 units directly), H0 about 8.1934e-4,
  N = 128, L = 3000 m_pl^-1, geodesic gauge, tanh window at k* = 3/4 k_Nyq with Delta_k = L/30
  [TO VERIFY the units of Delta_k], tensor Gaussian field with the MS spectrum and phase, scalar field
  homogeneous. What our code needs: the tensor part of the stochastic initial slice with the window
  chosen so that every mode below the cut-off is in the slice at t* and none enters later: the slice
  window at t* is (1 + tanh[s ln(sigma a*H*/k)])/2, so sigma a*H* = (3/4) k_Nyq puts the cut where
  FS put it, but the later kicks must be off for the tensor sector while its slice is on - an option
  the candidate does not have (`noise_tensor_scale` scales both): request to core, section 4. [Correction,
  2026-12-01, lead of E: the candidate has it: `noise_kick_tensor = false` keeps the tensor part of the slice
  and drops the later kicks; tensor/check item 3c ran it (KF, E-20261201-150610-66f7645: t = 0 dump identical
  to the kicked run, then the no-kick reference within 1.5e-6); core's answer of 16:45Z. No request needed.] With it:
  F6-a, binned P_h+ follows the MS evolution over 7 e-folds for all bins but the first within the
  scatter FS show (FS results L176-195 [TO VERIFY the percentage they quote]); F6-b, Hamiltonian and
  momentum constraint norms of order sigma_h^2 and not growing at N = 64, 128, 256 (FS L313-316);
  F6-c, convergence of the power at a high bin at the order of our stencil/step or better (FS find
  second order, L342-348); F6-d, skewness and kurtosis of h+, hx against the amplitude factor
  A = 1 ... 1000 with 8 seeds: no change below A = 100 (FS L391-407).
- With sources (new): tensor-on SR and USR at 256^3, 4 seeds each; the TT power against F2's exact
  linear value in SR (reproduction) and its departure in USR (new) with the convergence of 1.2.
- Runs: FS set-up at 128^3: dt = 0.25 x 3000/128 = 5.9, H dt = 4.8e-3, about 1460 steps for 7
  e-folds, about 0.084 card-h by scaling the G3 128^3 boxes (692 steps for 0.04 card-h) [JUDGEMENT];
  5 amplitudes x 8 seeds = 3.4 card-h, plus 64^3 (0.01) and 256^3 (about 1.3) single seeds: 4.7;
  tensor-on 256^3 SR x 2 + USR x 4 (4.2) + 128^3 partners (0.24): 4.4; one level-2 member 1.2.
  Total about 10.3 card-h; disk: tensor runs dump At and the conformal metric only at 8 times (request
  4.3 to core), about 0.2 TB.

### F7. Non-Gaussianity of a new kind: additional scalars or the tensor sector (B L587)

- Kind: estimator verification against an exact map (reproduction); USR squeezed f_NL against the
  exact limit 5/2 for modes exiting in USR (2604.00978v3:main.tex L1074-1078; their one-point
  estimator f_NL^(1pt) = (5/18) S_3, L745-750, is a diagnostic, not a bispectrum, L752); with an extra
  field or tensors: new (Maldacena's tree-level shapes, astro-ph/0210603v5:main.tex L534-547,
  L1934-1954, L2005-2071, as limits).
- Criteria fixed now: F7-a, a binned FFT bispectrum estimator (Track E, Python) recovers f_NL of a
  local map zeta_G + (3/5) f_NL zeta_G^2 on 128^3 for f_NL in {2.5, 10, 50} within 2 standard
  errors over 16 maps; F7-b, the same estimator on the G3 zeta maps of the inflection deck (128
  pairs, existing): the squeezed f_NL for k_long, k_short both exiting during USR, reported with its
  error; compared with 5/2 only where the modes exit in USR (the inflection deck's history decides
  which shells qualify; listed before reading); F7-c, extra scalar (after F12): a curvaton-like
  spectator whose delta-N f_NL is known analytically [TO VERIFY the case and locator; request to kb];
  F7-d, tensor sector: the expected <zeta zeta gamma> in SR is about P_T^2 ~ 4e-22 in shape units
  (kb survey F7 [JUDGEMENT there]), far below the lattice noise; only USR or extra-field cases are
  attempted, as new.
- Runs: F7-a, F7-b processors (existing dumps); F7-c after F12 (3 card-h later); F7-d inside F6's
  runs.

### F8. Regimes where quantum diffusion dominates (B L587)

- Kind: comparison with exact separate-universe limits (flat well: P(zeta) ~ exp[-pi^2 zeta/(4
  mu^2)], mu^2 = Delta phi_well^2/(v0 Mpl^2), 1707.00537v3:PBH.tex L572-576, L164, L630; USR well,
  decay rate pi^2/(4 mu^2) with mu = 2 sqrt2 pi Delta phi_well/H, 2101.05741v3:USRStochastic.tex L234,
  L521, L641 [VERIFIED in the kb survey]); every difference from them is new (gradients, full GR).
- [AMENDED 2026-12-01, section 6, A-B3: no card run before a design note and a 32^3 feasibility run]
- Scenario: a flat plateau of width Delta phi with mu about 1 (Delta phi about H/(2 sqrt2 pi), about
  1e-6 Mpl for H = 1e-5 Mpl) between slow-roll segments, `potential = table`, the box window placed
  so that the plateau is crossed while the box's modes enter.
- Criteria fixed now: F8-a, without gradients (one-patch reference, our Langevin code
  `langevin/scripts/ref_spec.py` with the table potential) the tail rate within 5 per cent of
  pi^2/(4 mu^2) (a test of the reference); F8-b, the box's one-point PDF of coarse-grained zeta on
  the end surface: tail rate fitted between 3 and 6 standard deviations, with its error over seeds,
  reported against F8-a as a difference with mesh (128/256) and box (k_max/dk 8/16) dependence; the
  box holds about (k_max/k_min)^3 = 64^3 patches, so tails are followed to probability about 1e-5
  without importance sampling (kb survey F8 [JUDGEMENT there]).
- Runs: 128^3 x 64 seeds (2.6 card-h, 1 end dump each, 29 GB) + 256^3 x 4 (2.8): 5.4 card-h.

### F9. A stochastic integration scheme of proper order (B L711)

- Measured first (decision 0060 item 7): scan E-20261201-144554-f7a5540 (release core-v0.10,
  processors, 24 members) and reading E-20261201-155005-5e56879 (`fig_f9_order.png`, looked at);
  `future/plan/f9/SPEC_F9.md` section 1, JOURNAL entries 1 and 6. Result [VERIFIED by those runs]:
  the release evaluates the frozen-draw sources at every RK stage, and the step order is 4.00-4.08 in
  every field at paper B's s = 5 (SR and USR), pre-asymptotic above 4 for s = 20 at lambda <= 0.5, and
  lost with errors above the signal for lambda = s H dt >= 1-2 (s = 80, 320). The papers' set-ups
  have lambda = 0.031 (paper B at 256^3, our cfl) and 0.061 (our G3 decks): nothing to fix; no source
  item now. Failed predictions on record: the kicks-off control hit a round-off floor (P1), and the
  error did not scale as s^4 at small lambda (P3, part).
- Specified for later (SPEC_F9.md sections 3-4): order conditions C1-C9 for additive white noise,
  derived here (the tableau printed in the paper that paper B cites violates C7: strong order 1 for
  time-dependent noise), the RK4-SRA scheme (strong order 1.5-2 with a fourth-order drift, tests
  R1-R3), a step limit or event splitting for sharp windows. Criteria for an implementation: R1-R4
  reproduced with the code's generator and the scan of section 1 rerun.
- Kind: reproduction of exact limits (the window-forcing identity X = W R; linear SDE with exact
  solution) [VERIFIED in runs E-20261201-145013-421cae9, -145207-75c14e8].
- Runs: none on cards.

### F10. Tensor degrees of freedom in a non-perturbative framework (A L780)

- Kind: new with sources; like-for-like with Florio-Shellard without sources (F6-a to F6-d).
- Criteria: F10-a, the tensor-only run (scalar sources off, `noise_mode_scale = 0`) at
  `noise_tensor_scale` = A in {1, 10, 100, 300}: P_T per shell equal to F2's linear value at A = 1
  (TESTS.md T2), and the A-dependence of skewness/kurtosis of h+ reported against F6-d's
  initial-data curve; the onset amplitude is the result, with mesh (64/128/256) and step (cfl
  0.25/0.125) dependence.
- Runs: inside F6's budget (the amplitude ladder at 128^3 shares the FS deck).

### F11. Langevin equations in the uniform-field gauge without the long-wavelength Hamiltonian constraint (A L800)

- Kind: comparison with paper A's published Langevin statistics of the approximated system
  [VERIFIED, A L836-847]: V = V0 for phi > phi_c = 9.056, V0 [3 (phi/phi_c)^2 - 2 (phi/phi_c)^3]
  below, phi_b* = 10, e-fold velocity pi_b* = d phi_b/dN_b = -2.0001, V0 from the Friedmann constraint
  with H* = 1e-5, "M_Pl = c = 1 units" (A L847), USR from 2 e-folds on, slope reached at about 3.04
  e-folds, noise on between 2 and 6 e-folds, 50 000 paths, 0.01 e-fold steps, Stratonovich evolver; which `repro/langevin` reproduces (Figs. 1, 3, 4 REPRODUCED;
  Fig. 2 with the Ito reading; `tensor/spec/AUDIT.md` section 2, `repro/langevin/README.md` L106-126);
  the full system (the mesh with all constraints) is new.
- Like-for-like: the mesh run of the same potential and noise interval (reduced Planck units: `repro/langevin/README.md` L51 takes
  V0 = 9.998e-11, which is 3 H*^2 (1 - eps1/3) with eps1 = pi_b*^2/2 = 2.0001, i.e. M_Pl reduced, and
  reproduces Figs. 1, 3, 4 with it [JUDGEMENT from that consistency]), with the e-fold number N and the lapse read on uniform-phi
  slices from the dumps (a reader to write, Track E, from the G3 delta-N reader); compare the PDF
  histories (skewness, kurtosis of N and alpha) with the Langevin reference at the same coarse-graining.
- [AMENDED 2026-12-01, section 6, A-B4: like-for-like at 256^3 or against the Langevin reference with the box's
  interval; the three causes of a difference named]
- Criteria fixed now: F11-a, the mesh's one-point PDF of N on the uniform-phi surface agrees with the
  Langevin reference where the long-wavelength approximation holds (scales well outside the window
  at the end: variance within 2 per cent); F11-b, the difference of skewness and kurtosis histories
  reported with mesh (128/256), box and realisation (16 seeds) dependence (new).
- Runs: 128^3 x 16 (0.64) + 256^3 x 2 (1.4): 2.1 card-h.

### F12. Several fields with their anisotropic sources; modified gravity and the EFT of inflation; spacetimes far from de Sitter (A L895)

- Several fields: specification `future/plan/mf/SPEC_MULTIFIELD.md` (equations in the code's
  variables, the noise of each field and their correlation through the n x n mode matrix, the kicks,
  the constraints to first order, tests M0-M8), linear reference `mf/twofield_ref.py` with tests
  MF1-MF5 [VERIFIED, runs E-20261201-145608-053a3e5, E-20261201-145630-9e270d5; first run
  E-20261201-145534-0ee1eea failed MF1 as written, JOURNAL entry 4]. Kind: reproduction of the linear
  and delta-N limits (spectator power (H_k/2 pi)^2, zero cross-correlation, the turn's growth and the
  delta-N value), then new (turning USR, extra-field NG for F7).
- Runs: M0-M7 processors; M8 128^3 (0.1 card-h); double-quadratic turn at 256^3 x 4 seeds (2.8).
- Modified gravity, EFT of inflation, non-quasi-de-Sitter: no implementation starts (decision 0058
  item 1(c)); the kb survey F12 names the candidate well-posed formulations (modified harmonic gauge
  for 4-derivative scalar-tensor EFT, 2003.04327v2 L89-91; regularised higher-derivative EFT,
  2407.08775v1 L72-74) and states that the unitary-gauge EFT of inflation has no 3+1 well-posed form.
  The working note says so plainly.

### F13. Derivation from a path integral; quantum loops (A L896)

Theory, not a run: the kb survey F13 lists the published pieces (open EFT 2605.11096, beyond-linear
stochastic inflation 2611.15050, loops of super-long modes 2311.17644). No card-hours; the note
states that no derivation including all metric degrees of freedom exists.

## 3. Order

- [AMENDED 2026-12-01, section 6, A-order: the first round as queued after the review]
- Round A (now; release core-v0.10; processors only; no card-hours): F3 256^3 reading and the linear
  r_M reference; F1 TT projection of existing scalar-only dumps (one pass with F3); F7-a estimator on
  synthetic maps, then F7-b on G3 maps; F4.1 deck, table potential, mode file and 32^3/64^3 tests;
  F8 plateau deck and its one-patch reference; F11 uniform-phi reader and deck.
- Round B (after core-v0.11, i.e. after q0136 and Track E's tensor check): F2 T8/T9 (queued by
  `tensor/check`); F6 FS like-for-like (needs request 4.1); F10 amplitude ladder; F1 tensor-on.
- Round C (cards, release decks, after the independent review of this plan): F4.1 256^3, F5 amplitude
  ladder, F8, F11, F3-c; priorities 5 unless a gate package waits.
- Round D (after the several-fields source item): F12 M-tests and the turn; F7-c.
- Not scheduled: F12 modified gravity/EFT/non-dS, F13.

Dependencies: F6, F10 need F2; F1 tensor-on needs F2; F7-c needs F12; F5 waits for the G3 review;
F9 needs nothing more (section F9).

## 4. Requests to other owners (also in `future/plan/README.md`, Requests)

1. core: a "slice only" switch for the tensor sector (tensor part of the initial slice on, later
   tensor kicks off) for F6's like-for-like with Florio-Shellard [served by `noise_kick_tensor = false`,
   see the correction in F6]; and the same for the scalar sector
   (`noise_kick_* = false` exists).
2. core: several scalar fields per `mf/SPEC_MULTIFIELD.md` (decision 0060 item 7: next source item
   after v0.11). F9: no source item now (section F9 / SPEC_F9.md).
3. core: a choice of dumped variables (or a lean dump with At_ij, the conformal metric, K, phi, Pi
   only) to keep 256^3 dumps below 3.6 GB; /data is at 94 per cent.
4. kb: (a) STOLAS's coarse-graining (cell size, window) for F4-c; (b) a published two-field spectrum
   with parameters (double inflation or a code paper's example) for F12; (c) a spectator/curvaton case
   with an analytic delta-N f_NL for F7-c; (d) the units of paper A's phi_b* and of FS's Delta_k;
   (e) the mapping of Artigas et al.'s anisotropic momentum-constraint variable to ours (F3);
   (f) the kb survey's statement that AthenaK holds the Mukhanov-Sasaki source over the stages
   (SURVEY.md F9 line 309-310) is true only of the `power` model: the `mukhanov_sasaki` model
   evaluates it at every stage (`scalar_field_noise.cpp` L43-69, L769-794).
5. orch: the independent reader of this plan (decision 0058 item 3) before any Round C entry.

## 5. For the independent reader: how to check this plan

- Every locator above can be opened in `kb-data/raw/arxiv/<id>/<version>/src/` (do not copy).
- Rerun the package's runs from `future/plan/README.md` and compare the numbers quoted in F3, F9,
  F12 with the run outputs.
- Check that each criterion is a number fixed before the run and that each "new" result has the four
  convergence legs of 1.2.
- Check the budget arithmetic (section 0) against `CARD_COSTS.md` and `STATUS.md`.

## 6. Amendments after the independent review (2026-12-01, lead of E, batch 49)

The review `future/plan_review/REVIEW.md` (runs E-20261201-172622-d5abb35, -172723-dd0d08d) found five blocking
items. Its numbers for B1-B4 were recomputed by the lead with code of its own (`stage/review49/lead_check49.py`, run
E-20261201-185650-d54361a, LR49-1 to LR49-5 held; one predicted digit of mine failed: the STOLAS maximum lies at
3.14 k0, not the 3.07 k0 quoted in F4.1 from the kb run). The text above is kept; where it and this section differ,
this section governs.

**A-B1 (F1-a, replaces the "ratio 64" rule).** The rule of F1-a is withdrawn: AthenaK's Hessian has Dxx on the
diagonal and Dx Dx off it, whose symbols differ by 7/560 theta^8 (LR49-1), so a static leak's power falls by 2^12 per
mesh doubling, and the evolved leak of tensor/check (3b) follows neither 2^6 nor 2^12. New rule, fixed before any F1
run:
- F1-a1 (the decision): per shell at a dump, the ratio Q = P_TT(s = 1)/P_TT(s = 1/2) of the scalar-only pair at the
  same seed (`noise_mode_scale` 1 and 0.5). Q in [15, 17] (the induced, second-order part dominates; tensor/check
  measured 16.0) means "induced": the shell's TT power is reported as the TT part of the geodesic-gauge metric at
  second order, with its value. Q in [3.8, 4.2] (first-order leak dominates; measured 4.01) means "leak": the shell is
  stated as leak-dominated and no induced value is reported for it. Q between the two: the induced part
  is solved from the pair as P_ind(1) = (16/12)(P(1) - 4 P(1/2)) and reported with the error that the two-term
  model leaves (stated as [JUDGEMENT] until a third amplitude, s = 1/4, confirms the model on that shell).
- F1-a2 (direction classes): (n,0,0) and (n,n,n) shells reported separately (the static leak vanishes there to
  rounding); (n,n,0) and generic shells reported as a second set.
- F1-a3 (mesh leg, convergence only): the induced part of a shell at 128^3 and at 256^3 (same nmax2 = 1024, same box)
  agree within 10 per cent where both are "induced" by F1-a1; failure is reported, not used to choose a rule.
- F1-a4 (gauge): the quantity is "the TT part of the conformal metric gt_ij - delta_ij in geodesic slicing with zero
  shift, at second order in the scalar sources"; it is never called the scalar-induced GW spectrum without that
  qualifier (kb survey F1 L63-64; 1912.00785 and 2111.09163 [TO VERIFY]).
- Existing data: FL128h/FL256h with C128S/CL256S (SR) give the pair at both meshes if their dumps carry gt_ij [TO
  VERIFY on a dump header before use]; for USR there is no half-amplitude member: queued (section 6, A-order).
- Expected sizes: SR (H/(2 pi Mpl))^4 = 6.4e-24 for the vacuum part; tensor/check (3b) measured an induced part at
  |n|^2 <= 4 that is resolution independent (64^3/32^3 = 0.98-1.02): F1 in SR is a measurement at those shells,
  not only a bound (the earlier sentence "SR gives a bound" is withdrawn).

**A-B2 (F4-a, F4-c).**
- F4-a, exact-formula leg: per shell |P_NR/P_exact - 1| <= 0.01 + 3/sqrt(S M_n) (M_n independent modes of the
  shell, S seeds), and, as a single number, chi^2 over the shells k <= k_max/2 with the per-shell variance
  1/(S M_n) below the 99th percentile of chi^2 with that many degrees of freedom. The leg against the realisation's
  own linear field (paired, sampling-free) keeps 2 per cent at every shell and becomes 1 per cent for k <= k_max/2.
- F4-c: first read STOLAS's k range and coarse-graining (kb request 4a; its lattice N_L = 64, 2405.10692v2 L370).
  The comparison is of NR/linear ratios: sigma_NR/sigma_lin in our box against sigma_STOLAS/sigma_lin over STOLAS's
  range, with sigma_lin computed for each range (0.0685 over 0.0625-4 k0; 0.095 needs k_max = 21.8 k0, LR49-3).
  Matching 0.095 itself needs a second box placed near 0.34-22 k0: a second deck, about 3 card-hours, budgeted
  under F4 only after the first box has run.
- F4.1 text: "maximum 6.40e-3 at 3.07 k0" reads "maximum 6.41e-3 at 3.14 k0" (LR49-3).
- F4 in this gate is F4.1 only (S9); F4.1b, F4.3-F4.7 are named, not budgeted.

**A-B3 (F8).** Round A's "F8 plateau deck" is replaced by:
- a design note `future/f8/DESIGN.md` that fixes the entry velocity by y = pi_in/(3 Delta phi) slightly above 1
  (the box background exits the well; the coasting distance over the well is 4.2e4, 419, 13 for eps_in = 1e-2,
  1e-6, 1e-9, and 1 only at eps_in = 5.7e-12, where P_zeta = 0.22, LR49-4), states whether the release's noise
  factor (Pi_b/H) stays regular there, and names the one-patch reference with the same noise interval and window
  (s = 5) as the box;
- a 32^3 processor feasibility run with predictions in the journal before it.
No card-hours are spent on F8 before both exist. The window of F8 and of F11 is the papers' smooth one (s = 5,
frozen draws): SPEC_F9's conclusion covers it (review N1); a Heaviside or Markovian window would bring F9 back.

**A-B4 (F11).** A 128^3 box holds ln 32 = 3.47 e-folds of modes, a 256^3 box 4.16 (LR49-5): paper A's noise interval
of 4 e-folds (2 to 6) does not fit. The like-for-like is (a) the Langevin reference rerun with the box's interval and
its lattice of crossings (the lattice sum of T10), at 128^3, or (b) 256^3 members only. We take (a) for the 16
members and keep 2 members at 256^3. A difference in F11-b is stated as the sum of three causes (gradients and the
long-wavelength constraint; the gauge of the noise, geodesic vs uniform-field; the window, smooth vs Heaviside and
white) and is attributed to the long-wavelength approximation only with a control that separates them. F11-a's
2 per cent is safe only where the variance is dominated by the peak (0.2 per cent sampling sd for a k^4 rise,
2.2 per cent for a flat spectrum); the comparison is made against the paired lattice sum. The uniform-phi reader is
tested first on a known answer (linear delta N on uniform-phi slices against the MS zeta per mode, review S8), and
the plan says plainly that F11 reads the full mesh on uniform-phi slices and does not solve a Langevin system with
gradient terms (decision 0058's "Needs" column: reference code plus mesh comparison).

**A-B5 (multi-field, blocks slot 8, not Round A).** `mf/SPEC_MULTIFIELD.md` gets before core starts slot 8: (i) a
direct test of the noise of both fields at a dump of the M4 deck against sum_alpha S_I^alpha a^alpha from the
reference with the same keys, relative 1e-8 (as tensor T1); (ii) the run of `twofield_ref.py` with the off-diagonal
u_I^alpha zeroed, with the change of P_R per shell reported, to show whether M4 can see a missing correlation;
(iii) M5 run on M4's deck with each field's scale doubled separately, and the negative control of paper B (one
contribution's sign flipped, PRD_v2.tex L541); (iv) M3 judged by chi^2 over shells (or 1 + 2 per cent of shells
allowed); (v) M7 against the realisation's own lattice sum (1e-4, as T10). This is posted to core (outbox) because
q0145 (core-mf-card) is already in the queue.

**Should-change items S1-S9.**
- S1: F1-b is renamed "derived from the scalar spectrum" and is not called a reproduction; the edge shells where the
  KT kernel reaches beyond the box's k range are marked.
- S2: the convergence legs missing from run lists are added when the item's card round is queued, or the waived leg
  is named with its reason in that round's journal entry; no "new" result is stated without all four legs.
- S3: F5 says that it narrows paper B L587 (no PBH measure in this gate; debate 3 not addressable in a box; the
  amplitude scan by `noise_mode_scale` is a numerical rescaling, not a model); F5 waits for the G3 review.
- S4: F6-a, F6-d, F10-a get numerical thresholds before Round B is queued (skewness change above 3 sampling standard
  errors; F10's ladder extended to 1000).
- S5: F7-b's expected standard error of f_NL for the 128 G3 pairs is computed before reading; F7-a's synthetic maps
  at the amplitude of the G3 maps.
- S6: F3-a uses r_M of the realisation's own modes; the comparison with Artigas et al. is not a reproduction until
  the mapping exists.
- S7: the tensor sources' cost: q0137 took 115 s for SR128T (a shorter deck), 138 s for USR128T and 129 s for its
  scalar-only twin USR128S (job 6006 status file), so the tensor sector adds about 7 per cent at 128^3 [VERIFIED from batch.list.status of
  E-20261201-153921-9bc2b1f]. Disk total of the plan: about 1.1 TB, no run above 0.23 TB.
- S8: as A-B4.
- S9: as A-B2.

**A-order (the first round, queued 2026-12-01 by the lead; predictions in `future/round1/JOURNAL.md`).**
- On release core-v0.10 (gate-capable): F1 amplitude pair at 128^3 (SR and USR, s = 1 and 1/2, scalar only); F1
  mesh leg at 256^3 (USR, nmax2 = 1024, s = 1, then s = 1/2 when it has run); F3-c, four USR seeds at 128^3.
- On the branch executables of core/noise-tensor (scouting only, decision 0061 item 1; to be repeated on the
  release for a gate result): F1 tensor-on at half scalar amplitude (USR and SR, 128^3), the partner of q0137's
  SR128T/USR128T.
- Processors: F3 256^3 reading of existing dumps and the linear r_M reference; F1 reading of existing SR pairs
  (FL128h/FL256h vs C128S/CL256S) after the dump-header check; F4.1 deck, table potential, mode file and 32^3/64^3
  tests; F8 design note and 32^3 feasibility run; F11 reader test. F4's and F8's card members wait for these.

## 7. Amendments of Round B (2026-12-01, lead of E, batch 52; future/round2 JOURNAL entries 1-2)

The text above is kept; where it and this section differ, this section governs.
- **A-F6 (amplitude of the like-for-like).** The published set-up's A = 1 is defined by its lattice measure
  sigma_h ~ 1e-5 at the initial slice (2412.19731 results.tex L314, L391), not by the physical vacuum of its H*/M_Pl:
  the physical vacuum up to 3/4 k_Nyq carries rho_gw/rho_b = 13.8 at 128^3 (run E-20261201-223300-a81991d). F6's
  amplitudes are therefore noise_tensor_scale = A x 1.3028e-4 at 128^3 (sigma_+ = A x 1e-5); the normalisation
  difference of the published mode function is stated as [TO VERIFY], not assumed. S4's thresholds for F6-a, F6-d
  are those of round2 entry 2 (Q3: 2 per cent per shell against the lockstep record; Q6: |Delta S3| above 1e-4 at a
  fixed seed), to be sharpened to "3 sampling standard errors" when the 8-seed set runs.
- **A-F10 (deck and ladder).** F10 runs on the same deck with the kicks on at horizon crossing (sigma = 1, s = 5,
  nmax2 = 48^2), at the scales of F6 (so F6 and F10 share the end-state linear spectrum) and at the physical scale 1;
  the ladder A in {1, 10, 100, 300, 1000} of F10-a is read as these scales (first round: A = 1, 1000 and scale 1,
  entry q0151; A = 10, 100, 300 and the extension to scale 10 follow when q0151 has been read).
- **A-order (Round B as queued).** q0150 E-t128-mech (A10 of the tensor tests, card), q0151 E-fs128-r1 (F6/F10 first
  round). The repeat of q0146 on the release is not queued: its binary is the release's card executable (sha256;
  ruling requested). q0149 (F1-a3 mesh leg at 256^3) removed from the queue to keep four entries waiting; it returns
  with its s = 1/2 partner as one entry when the disk and the queue allow (decision 0063 item 5).

## 8. Amendments of batch 59 (2026-12-02, lead of E; helpers' proposals judged in stage/REVIEW-wave3.md part S)

The text above is kept; where it and this section differ, this section governs. Each item says ACCEPTED or REJECTED.
- **A-F1 (q0147 read, round1 entry 4).** ACCEPTED: the F1-a1 clause "USR: Q in [15, 17] on 80 per cent of the shells
  |n|^2 <= 256" failed as written (33 per cent); F1's induced part at 128^3 is read only on |n| <~ 8 and on the axis
  and body-diagonal classes. The 256^3 pair (F1-a3) is re-entered as E-f1-mesh256s/h with the new deck
  `future/round1/inputs/usr256_s.athinput` (dump_vars; smoke E-20261202-125132-2e6eadc), release core-v0.12. Its
  criterion is restated before entry (round1 entry 5): the crossover shell |n|_x (first face/generic shell with Q < 8)
  moves outward by a factor 2 from 128^3 to 256^3 if it is the stencil leak.
- **A-F3 (q0148 read).** ACCEPTED: F3-c's standard-error clause is withdrawn (r_M is a ratio of linear responses and is
  seed independent to 1e-3, run E-20261202-124940-fe973d0); F3's statement is per time, not per seed, and the N = 6
  value (1.83, above the bound 1.2) stands as a failed prediction.
- **A-F4 (future/f4).** ACCEPTED: F4.1 is boxes S (128^3, four seeds, step and 64^3 legs; 1.7 card-hours, inside
  F4.1's 3.0) and R (128^3 mesh partner before 256^3; 4.9 card-hours more, outside the budget and entered only by a
  later lead decision after S is read). The F4-c reader uses the deck's table potential (f4_zeta.TablePot).
- **A-F8 (future/f8).** ACCEPTED with a condition: F8's card budget falls from 5.4 to 1.2 card-hours (tilted-well deck,
  candidate (b)); the precondition P1 (64^3 processor rehearsal) holds before any entry. Candidate (a), the flat well
  entered at rest, is held until core answers the fault of the flat-well start (outbox to core, this session).
- **A-F11 (future/f11).** ACCEPTED: entries 1-6 of future/f11/CARDS.md (0.38 card-hours, 76 GB) replace F11's 2.1
  card-hours; entry 7 only if F11-B128 shows a paired skewness difference above its four-box spread. F11's skewness
  results carry the decision-0069 qualifier and the completion spread of future/f11/COMPARE.md 7.4.
- **A-F12 (future/f12).** ACCEPTED: the two amendments of `future/plan/mf/SPEC_MULTIFIELD.md` (M11's bound scales as
  3e-4 (|n|_max/6)^4 at cfl 0.25, the deviation being the RK4 step error, which fell by 15.6-16.7 at half the step;
  the "all shells" bounds of M2 and M12 apply to shells with k h <= 1.2). REJECTED for now: any F7 f_NL run of the
  turn at physical amplitude (delta-N f_NL 0.014, one-point skewness 3.4e-6 against a sampling sd of 0.157 at 32^3).
- **A-kick (kick2/check).** ACCEPTED: the paired production set of decision 0069 item 2(c) uses each member twice
  (option absent and present, same seed and deck, dump_vars with at least phi, Pi, chi, K, Mx, My, Mz) after core's card
  check of the option; members (a) and (b) of kick2/check CHECK.md part 5 (Hamiltonian part into Pi; a local time
  shift) are requested from core as variants so that the bracket is more than two members.
- **A-order.** The order of card entries is `future/QUEUE_ORDER.md` (2026-12-02): tensor and published-lattice entries
  first, then F4, F12, F7, F8, F11.

## 9. Amendments of batch 66 (2026-12-02, lead of E; decisions 0074-0076; review part U)

1. F1 (tensor, non-linear): the 256^3 member runs as a SIGN PAIR with Axx..Azz in the lean dump (round1 entry 6;
   q0169, q0170, priority 2, 2.0 card-hours, 21.5 GB). The amplitude pair of entry 5 is withdrawn unrun.
2. Second-order completion: every statistic of zeta beyond first order is quoted with the bracket of review part U
   (three numbers and their conditions); "leading order in gradients" is not used as a premise (11-16 per cent).
3. F6/F10 (published lattice, FS): compared at equal field width only. E-fs128-r2 is NOT entered until the initial
   slice includes the tensor energy (request to core): F6A1000 violates the Hamiltonian constraint at 19-36 per cent.
4. The induced-wave comparison is rescoped by `future/plan/sigw/SPEC.md` (decision 0076 item 4): target the
   inflation-era flat-gauge P_h of arXiv:2604.03628's large-NG model and its post-reheating Omega_GW by analysis of our
   zeta maps; nothing entered before the orchestrator rules. A box on the peak of paper B's model: proposed AGAINST.
5. Table decks (F4, F8, F11): until the repair (core/defects) is released, tabulate V - V0 with v_offset; the box-R
   retest on the repair build is future/f4 entry 14 (scouting).
6. G3 (V): the 128 -> 160 change of the excess is seed-independent (-5.45e-4); the order and remainder wait for q0154.
