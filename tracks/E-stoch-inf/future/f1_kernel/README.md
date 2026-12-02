# future/f1_kernel: the radiation-era induced-wave kernel applied to the runs' curvature spectrum

Helper package of Track E, batch 64 (2026-12-02), processors only, 0 card-hours, no new simulation. Decision 0074
item 4(d): "Track E feeds the runs' curvature spectrum into the radiation-era kernel now (analysis, no run)". What is
computed here is the gravitational-wave spectrum that the curvature spectrum of the runs would induce after inflation
in a radiation era, at second order, for a Gaussian curvature perturbation (Kohri-Terada). It is derived from the
scalar spectrum; it is not the second-order transverse-traceless field of the runs (that field is in geodesic slicing
during inflation, decision 0074 item 4(b)), and it is not a reproduction of anything (PLAN.md section 6, S1).

Predictions and outcomes: `JOURNAL.md` (entries 1-2 predictions written and committed before any run, a30148957;
entry 3 outcomes of the kernel tests and predictions of the follow-up tests; entry 4 outcomes). Locators
`<arXiv id>:L<lines>` are lines of the fetched sources under `kb-data/raw/arxiv/<id>/<version>/src/` read by this package.

## Files

| Path | What |
|---|---|
| `scripts/kt.py` | the kernel, written from 1804.08577v2 (KT) L126-128, L154, L203, L233, L300-306: x^2 bar I^2 in (u, v) and in (t, s), the same from 2604.03628:L261-273, the geometric factor, Omega of a monochromatic spectrum (L322-323); Gauss-Legendre quadrature in (t, s) with grading towards the singular line t = sqrt3 - 1; spectra (flat, power law, lognormal, broken power law, table with band cut); the hybrid non-Gaussian term |
| `scripts/tests.py`, `scripts/tests2.py` | tests T0-T6 and follow-ups T7a-T7d against the closed forms at their locators |
| `scripts/usr_linear.py` | the linear (Mukhanov-Sasaki) spectrum of paper B's inflection potential over k = 0.05 ... 3e4 a*H*, with the track's mode integration (`usr/scripts/usr_reference.py`: Bunch-Davies data and MS equation) and an own background that starts earlier and runs to the end of inflation; check S1 against `usr/results/usr_spectrum_Nf.csv` |
| `scripts/g3spec.py` | shell power of the 256 saved G3 maps (R^NR and zeta, 128^3) and of USF256 (256^3) from its registered dump pass |
| `scripts/apply.py` | Omega_GW from the whole linear spectrum, from the band-truncated one (boxes 1-64 and 1-32), from the runs' spectra; band scan at Omega's peak; hybrid term at the measured f_NL |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `results/*.json`, `results/usr_linear_spectrum.csv` | copied unchanged from the registered runs below |
| `fig/*.png` | the figures (PDFs stay in the run directories), each looked at |

## Runs (all processors, 1 core each; outputs in `scratch/E-stoch-inf/<run id>/`)

| Run | What | State |
|---|---|---|
| E-20261202-142626-553e0f9 | tests | failed (syntax error), kept on record |
| E-20261202-142634-09db7a2 | tests | failed (numpy booleans in json), kept on record |
| E-20261202-142856-06c30ea | tests | stopped: log(0) next to the singular line (fixed in `kt.py`) |
| E-20261202-143122-191faa9 | tests T0-T6 | completed |
| E-20261202-143744-b488b63 | tests T7a-T7d | completed |
| E-20261202-142856-7921c7a | linear spectrum, S1 | completed |
| E-20261202-142906-b9fe50c | shell spectra of the G3 maps and USF256 | completed |
| E-20261202-143650-ccf76da | applications A1-A4 | completed |

## Results

**(1) The kernel and its tests.** [VERIFIED in the runs named; failures stated]
- Transcriptions: KT's (u, v) and (t, s) forms and 2604.03628's agree to 7e-14 and 2e-13; the geometric factors to
  1.6e-12 (T0 failed its 1e-12 bound by rounding at the triangle edges). Monochromatic spectrum: the kernel at
  u = v = 1/k~ equals the closed form of L322-323 to 5.6e-13 (T1a).
- Flat spectrum: Q(1) = Omega/A^2 = 0.8222435635 (three grids agree to 5e-8, two of them to 4e-10) against KT's printed
  0.8222 (L349; the source comment on L349 has 0.8222435684, 6e-9 away); x^2 P_h = 24 Q = 19.7338 against 19.73 (L348).
- Power laws (Table L377-379): every printed digit reproduced at n_s = 0.4, 0.6, 1.0-2.2 and Q(0.9655) = 0.8149
  (L367), except n_s = 0.8, where mine is 0.795859 against the printed 0.7956; my Q(n_s) is smooth there (quartic
  through the neighbours misses it by 5e-7), so the printed entry is 2.6e-4 off the curve of the others [JUDGEMENT:
  a slip in KT's table]. n_s = 2.4: 708.31 against 708.2 (its tail beyond t = 1e12 added analytically).
- Infrared slope of a narrow peak: for a lognormal of width Delta the ratio to the erf form of the review
  (2109.01398:L954-961, after Pi-Sasaki) is 0.54 for k << Delta k_p, not 1, and I showed why: the erf form carries the
  kernel's value at u = v across the whole triangle, while the true integrand varies across it; the measured ratio
  equals the s-average of the kernel to 0.08-0.45 per cent (T7b), which tends to 8/15 = 0.533. The k^3 law itself
  holds (local slope 2.66 at k~ = 2e-3, the ln^2 of the delta result accounting for 3 - 0.31). Near k~ = sqrt(2/3),
  where the delta result vanishes, any width fills the zero; the excess scales as Delta^2 (factor 4.003 for a halved
  Delta, T7a).
- Broken power law (2109.01398:L1003-1012, n_IR = 4, n_UV = 2): the infrared coefficient is 2.71, 2.60, 2.46 at
  k/k_p = 1e-4, 1e-3, 1e-2, equal to the kb's independent run kb-20261202-092032-3a4a920 to 3e-4 and 4.4-4.9 times
  below the review's 12: the kb's finding that the review's tail formulas are about four times off stands.
- Broad lognormal (2109.01398:L986, "0.125 A^2/Delta^2"): mine over it is 0.83, 0.96, 1.02, 1.04 at Delta = 1, 2, 4, 8,
  tending to Q(1)/(2 pi 0.125) = 1.047: L986 carries KT's normalisation (not the factor 4); its accuracy at Delta = 1-2
  is 4-18 per cent.

**(2a) The linear spectrum of paper B's inflection potential, whole range.** [VERIFIED in run E-20261202-142856-7921c7a
and E-20261202-143650-ccf76da] With the reference's own start my background reproduces the track's mode file
spectrum on all 3414 shells to 3.9e-8 (S1). Delta_zeta has a dip (5e-15 at k = 0.059 a*H*), rises as about k^4 through the
box (1.0e-5 at k = 1, 0.53 at 32, 1.02 at 64), peaks at k = 170 with 1.150, and then stays on a plateau that falls
slowly (1.107 at k = 1000, 1.009 at 2.9e4): after the ultra-slow-roll phase the field sits at the inflection with
eps1 ~ 1e-12, and inflation lasts another 155 e-folds. The induced spectrum peaks at k = 207 = 1.22 k_peak with
Omega_GW = 1.07 = 0.81 Delta_peak^2 and stays near that on the plateau. An Omega_GW of order one is not a physical
prediction: a curvature spectrum of order one is far outside the perturbative regime of this kernel (and of the
second-order expansion itself); only ratios are meaningful here, and absolute values are quoted per Delta_peak^2.
[JUDGEMENT]

**(2b) The runs' spectra inside their bands.** [VERIFIED in runs E-20261202-142906-b9fe50c and E-20261202-143650-ccf76da]
Runs used: USF256 (256^3, band |n| <= 64, card run E-20261123-021204-2f573ec; shell powers at N_f from its registered
dump pass E-20261124-130628-6790851) and the 256 maps of the 128 mirrored G3 pairs (128^3, band |n| <= 32; maps
written by the G3 readings that run E-20261202-142906-b9fe50c's manifest lists). The 128-cell rung C128U (band |n| <= 8)
was not used. Since Omega is a positive bilinear form in P, a spectrum within a fraction e of another gives an Omega
within 2e + e^2: a bound, not a forecast.
- USF256, run against the same realisation's linear field (paired, no sampling noise): Omega higher by 5e-4 to 9e-4
  at every k in the band (1.9e-3 at most up to 64), against the bound 1.5e-2 (per-shell maximum 7.5e-3 over 3414
  shells); positive at every k: the run's power sits above its linear field by a few 1e-4 once kernel-weighted.
- USF256 against the ensemble MS spectrum: -5.6e-3 to -2e-3, almost all of it the realisation itself (its linear field
  against MS: -6.1e-3 to -2.7e-3).
- G3 ensemble: R^NR against MS within 1.4e-3 to 3.6e-3 (2.8e-3 at most in the band); zeta against R^NR +3.2e-4 at
  every k, a k-independent power ratio [JUDGEMENT: the zeta map's linear coefficient, not non-Gaussianity].
- What was predicted (entry 2): agreement at the 1e-3 level, a surprise only above the bound or as a systematic sign.
  No surprise. The difference between the run and linear theory inside the band is two orders below the band
  effect of (3).

**(3) The band problem.** [VERIFIED in run E-20261202-143650-ccf76da] Omega from the linear spectrum cut to the band,
over Omega from the whole spectrum, at k inside the band:
- 256^3 band (1-64): 0.79, 0.78, 0.75, 0.69, 0.55, 0.40, 0.53, 0.24 at k = 1, 2, 4, 8, 16, 32, 48, 64.
- 128^3 band (1-32): 0.34, 0.32, 0.28, 0.20, 0.07, 0.11 at k = 1, 2, 4, 8, 16, 32.
- So a box misses 21-76 per cent (256^3) or 66-93 per cent (128^3) of the induced spectrum at the wave numbers it
  covers, and Omega's own peak (k = 207) lies outside both boxes. My prediction (entry 2: <= 0.5 at k <= 16 for 256^3)
  failed: the kernel weight falls as u^-4 at large u, so the top shells (Delta 0.86-1.02) carry most of it.
- Band needed for Omega at its peak (scan of [k_lo, k_hi] on a grid of factor 1.36): 10 per cent with
  [0.40, 3.4] k_pk = [82, 708] a*H* (a factor 8.6 in k), 1 per cent with [0.215, 8.6] k_pk = [44, 1780] (factor 40).
  With injected modes up to a quarter of the cells per side, as now (nmax = N/4), that is about 35 cells per side (64^3 in
  practice) for 10 per cent and 160^3 (192^3 or 256^3) for 1 per cent, with the fundamental mode at k_lo, i.e. a box
  82 (10 per cent) or 44 (1 per cent) times smaller than the present one and a run that starts about ln 82 = 4.4
  (ln 44 = 3.8) e-folds after N* [JUDGEMENT: whether the initial slice at that time is still the code's Bunch-Davies slice for
  the box's modes is for the track to decide; the modes 82-708 cross during the ultra-slow-roll phase].

**(4) What this can be compared with.** No published induced-wave spectrum exists in the corpus for paper A's
(2401.08530) or paper B's (2512.14649) potentials, nor for the potential of the published lattice run 2405.10692:
paper B names the transverse projection and the scalar-induced power as future work (PRD_v2.tex L562), paper A
mentions scalar-induced tensors qualitatively (Stochastic_Inflation.tex L735), 2405.10692 mentions scalar-induced
waves only as a motivation for PBH studies (draft_JCAP.tex L776) [VERIFIED by search of those sources; "no published spectrum" bounded by the
corpus and kb `tensor_sota/SOTA_TENSOR.md` rows 12-13]. The nearest published case is Caravano, Franciolini and
Renaux-Petel, 2604.03628: single-field USR toy models with eta_H = 3.5, 3, 4.5 during USR and -0.5 after, the USR
duration set by the peak amplitude (Table, L395-419), whose "dotted curves" are exactly this package's operation (the
post-reheating KT kernel fed with the lattice curvature spectrum, L466, L472); they find agreement with the linear
semi-analytic result at small amplitude and order-one deviations at large amplitude (L472), with non-Gaussianity giving
order-one corrections except near P_max ~ 1 (L480-484). Their numbers are only in figures, so nothing is compared
here (decision 0023 item 4). Our model differs in kind: a plateau of Delta ~ 1 rather than a peak.

**(5) Non-Gaussianity.** The kernel assumes Gaussian zeta (1804.08577:L197). For local zeta = zeta_g + a zeta_g^2,
a = 3 f_NL/5 (2109.01398:L556), the "hybrid" term (L571-574) is a redefinition of the spectrum (L585-588); my own
derivation gives Delta_NL(q) = Delta(q) + a^2 int dv int du Delta(qv) Delta(qu)/(u^2 v^2), the form of L586 with F -> a
(with L564's F_NL, defined for Phi, the coefficient would be (3/2)^2 larger in radiation; [JUDGEMENT] that L586 means
the curvature's a). With the G3 maps' f_NL = 0.011074 (`future/f7/README.md`, run E-20261202-130356-ab71a7a) this term
changes Delta by 3.3e-4 at its peak and Omega by 7.9e-4 at Omega's peak (1.4e-3 at most for 0.3 <= k <= 1000) [VERIFIED
in run E-20261202-143650-ccf76da]. The "C" and "Z" terms (L575-583) were not computed; they are of the same order,
a^2 times Delta times order-one integrals [JUDGEMENT]. The review's criterion for non-Gaussianity to dominate,
A F_NL^2 > O(1) (L1112), is 5e-5 here. Two cautions: the f_NL measured on the maps depends on the second-order
completion of the kicks only through its state part (4.5 per cent, decision 0074 item 7); and the sharp-end USR
value f_NL = 5/2 quoted by f7 would give a^2 Delta ~ 2.6, outside the perturbative expansion.

**What the simulation adds, and what it does not.** [JUDGEMENT] It adds the curvature spectrum after the nonlinear,
stochastic and relativistic evolution inside the band, which changes Omega by less than 2e-3 against linear theory, and
a measured local non-Gaussianity that changes it by less than 1e-3. It does not add the modes outside the box, which
here carry 21-93 per cent of Omega inside the band and all of its peak; nor the radiation era, the reheating transfer,
the second-order terms beyond the Gaussian kernel (third order is not small at Delta ~ 1), or the gauge issue of the
late-time tensor (the kernel is the Poisson gauge with h_ij/2, kb `gauge_tt2/GAUGE.md` item 2).

## Paragraph for the working note (within decision 0074 item 4(b))

> To connect the runs with published induced-wave calculations we feed their curvature spectrum, not their
> second-order tensor field, into the radiation-era kernel of Kohri and Terada, which assumes a Gaussian curvature
> perturbation entering in radiation domination; our implementation reproduces the kernel's closed forms (the
> monochromatic spectrum to 6e-13, the flat-spectrum coefficient 0.82224 and the power-law table to its printed
> digits but one) [runs E-20261202-143122-191faa9, E-20261202-143744-b488b63]. Inside the band of a box the spectrum
> of the 256^3 inflection run and the ensemble spectrum of the 128^3 G3 members give an induced spectrum within
> 2e-3 and 3e-3 of linear theory, and the measured local non-Gaussianity changes it by less than 1e-3
> [E-20261202-143650-ccf76da]. The band itself is the larger effect: the modes a box does not hold supply 21-76
> per cent of the induced spectrum at the wave numbers of a 256^3 box and 66-93 per cent for a 128^3 box, and the
> induced spectrum peaks at 1.2 times the peak of the curvature spectrum, outside both. This derived spectrum is
> not the scalar-induced gravitational-wave spectrum of the simulation, and with a curvature spectrum of order one it
> lies outside the perturbative regime of the kernel; it is a check of the runs' scalar output against the
> standard post-inflationary calculation, quoted per squared peak amplitude.

## How to rerun

From the worktree root, with the track's `.venv`, one core each:

```
P=tracks/E-stoch-inf/future/f1_kernel; S=/data/haiyangw/nrpic/scratch/E-stoch-inf
harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --package $P --cores 1 --purpose "..." \
  -- bash -c 'OMP_NUM_THREADS=1 MPLBACKEND=Agg python3 tracks/E-stoch-inf/future/f1_kernel/scripts/tests.py "$NRPIC_RUN_DIR"'
# tests2.py the same; usr_linear.py the same (about 6 min);
# g3spec.py "$NRPIC_RUN_DIR" --read <each G3 reading dir, as in run E-20261202-142906-b9fe50c's manifest> \
#   --usf256 $S/E-20261124-130628-6790851/USF256/d00040.npz --nmax2 1024           (30 s)
# apply.py "$NRPIC_RUN_DIR" --linear $S/E-20261202-142856-7921c7a --spectra $S/E-20261202-142906-b9fe50c   (3.5 min)
```

The exact commands are in `tracks/E-stoch-inf/runs/<run id>/manifest.json`.

## Not done

- The C and Z non-Gaussian terms (2109.01398:L575-583) and the O(F^4) terms; the hybrid term on the runs' own spectra.
- Pi-Sasaki's paper (the source of L954 and L986) is not in the corpus: the 0.54 infrared factor is shown against the
  review's transcription only.
- No second agent has checked this package (decision 0009: a result that matters is checked by a second agent).
- The band scan is on a coarse grid (factor 1.36 per step); the box design of (3) is a judgement, not a tested deck.

## Requests

- kb: fetch Pi and Sasaki, arXiv:2005.12306 (lognormal peak; source of 2109.01398:L954 and L986) and Adshead, Lozanov,
  Weiner, arXiv:2105.01659 (complete local-NG terms), so that the 0.54 infrared factor and the C and Z terms can be
  checked at their own locators (ids from the review's bibliography, 2109.01398v2 template_review.bbl L532-537 and
  L595-598).
- lead of E: a second agent to check `scripts/kt.py` against the tests and `apply.py`'s band numbers (decision 0009);
  whether a box placed on the induced peak (64^3 at L/82, starting about 4.4 e-folds after N*) is wanted (cost not
  estimated here).
- core: none.
