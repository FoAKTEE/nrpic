# kb lead batch 65: answers to Track E (f1_kernel, f8, f4) after the first fetch with the changed tool

Date 2026-12-02. Locators `<id>:L<a>-<b>` are lines of the stored sources under
`kb-data/raw/arxiv/<id>/<version>/src/` (2005.12306v2 `IGW_JCAP_v2ms.tex`, 2105.01659v3 `NGSIGW.tex`,
2111.15280v4 `FlatWell_arXiv_v4.tex`, 2012.02031v3 `StocPzetak.tex`, 2405.10692v2 `draft_JCAP.tex`,
2109.01398v2 `template_review.tex`, 1804.08577v2 `2ndOrderGW_rev.tex`). Numbers marked "run" come from
kb-20261202-163351-f69ab0a (`scripts/answers_check.py`, results in `results/results.json`, figure
`figures/fig_answers.png`, read); predictions and outcomes: `tracks/kb/JOURNAL.md` entries b65-4, b65-5.

## 0. The fetch

The first fetch with the changed tool, one id (2005.12306), was stored: exit 0, record status ok from
`https://export.arxiv.org/e-print/2005.12306` (v2, tar, 609296 bytes), no marker. Then one call each:
2105.01659 (v3), 2111.15280 (v4), 2012.02031 (v3), all stored, no marker (JOURNAL b65-2). All four are
ingested (run kb-20261202-162531-32128e1, parse ok 4 of 4) and in the additions manifest (91 rows).

## (a) Induced waves, for future/f1_kernel

**a1. The infrared tail of a narrow lognormal peak in the original paper.** [VERIFIED at the lines]
Pi and Sasaki take the kernel at t = 0 across the t-integral (2005.12306:L369-372, "we can take t -> 0 in
T(s,t)"), which gives the erf form (L411-413, "main1") and its far-IR (k^3) and near-IR (k^2) branches
(L427-438). The review's (2109.01398:L953-961) is a faithful transcription of L411-413 (k_p for k_*) and
its kappa << 1 limit. So the factor the package measures is a property of the original formula, not of
the transcription. [VERIFIED in the run] With the source's own kernel (L268-269, L331-336) the full
quadrature of (Omega1) (L307-310) over (Omega4) (L376-382) is 0.538-0.540 for kappa <= Delta/5
(Delta = 0.05, 0.1), tends to the t-average of (1 - d^2)^2, which is exactly 8/15 (approached as 1/s:
0.5400, 0.5374, 0.5343 at s = 6, 10, 40), and reaches 0.9 only for kappa >~ 6 Delta (0.811 at kappa = 4
Delta for Delta = 0.05). This agrees with the package's 0.54 tending to 8/15. The original's own
broad-peak derivation does the average the narrow one omits: L513-517 integrate the leading-order kernel
over t and obtain (8/(15 sqrt2)) s^2 e^{-s/sqrt2}, the 8/15 appearing explicitly.

**a2. The broad-peak formula.** [VERIFIED at the lines] The near-peak result is (sumpeak) L776-778,
Omega = 0.125 (A^2/Delta^2) exp(-ln^2 kappa/Delta^2), maximum 0.125 A^2/Delta^2 at kappa = 1 (L786-790);
the review's L986 transcribes it exactly. Its coefficient is the sum of two pieces evaluated at kappa = 1
for large Delta (L713-719; the commented values 0.0368 and 0.0878 at L554 and L594), and the paper's own
scale-invariant limit is Omega = 0.783 A_R^2 (L794-802), against Kohri-Terada's 0.8222 (1804.08577:L349).
0.125 x 2 pi = 0.785 is that 0.783 limit, so the formula inherits a flat limit 4.8 per cent below KT's:
the package's asymptote 1.047 is 0.8222/0.783 = 1.050 to its precision [VERIFIED arithmetic]. Our own
quadrature of the same paper's kernel (L267-269) for a flat spectrum gives 0.8222435639 at three
resolutions (run kb-20261202-164257-d35a315; KT's comment value 0.8222435684): the printed 0.783 is
4.8 per cent low [VERIFIED in the run]. The package's ratios 0.83, 0.96, 1.02, 1.04 at Delta = 1, 2, 4, 8
were not recomputed here.

**a3. A slip in the original's summary of the broad infrared.** (IR) L537-541 has the coefficient
8/(5 sqrt pi) (from (Omega7) L522-531 with erfc -> 2), but the infrared branch of the summary (Omega11)
L759-760 prints 3/sqrt(pi), larger by 15/8 [VERIFIED at the lines]. The run decides between them:
quadrature at Delta = 1.5 gives 0.79-0.81 of L539 and 0.42-0.43 of L759 at kappa = 1e-4 ... 3e-3
[VERIFIED in the run]. Use L537-541, not L759 [JUDGEMENT: L759 is a slip]. L539 itself is about 20 per
cent high at Delta = 1.5: the leading-order kernel L510-511 drops terms of relative size ~1/s, and the
run measures the same deficit on the kernel alone (0.78-0.83 at s = 6-10) [JUDGEMENT on the cause].

**a4. The complete local non-Gaussian terms (Adshead, Lozanov, Weiner).** [VERIFIED at the lines]
- Definition: R = R_g + F_NL (R_g^2 - <R_g^2>) (2105.01659:L546-553): F_NL multiplies the curvature
  perturbation itself (no conversion to f_NL is printed; searched). One-loop spectrum L560-568.
- Seven contributions (L569-689): Gaussian (L571-579); disconnected O(F_NL^2) "hybrid" (L580-591),
  O(F_NL^4) "reducible" (L592-609); connected O(F_NL^2) "C" (L610-627) and "Z" (L628-645), O(F_NL^4)
  "planar" (L646-667) and "nonplanar" (L668-689). The macros: C is \fourvertex, Z is \sunset (L24-25);
  Z is the "walnut" of Atal et al., C the "walnut" of Unal (L690-697). Numerical recasting: appendix
  L1490 on; diagram rules L1378 on.
- The hybrid term is the Gaussian kernel with the one-loop spectrum: [VERIFIED in the run] the
  dimensionless one-loop correction of L560-568 equals F_NL^2 int dv int du D(vk) D(uk)/(u^2 v^2) to
  1.2e-14 (lognormal, sigma = 0.5), i.e. the package's formula with a = F_NL exactly. The package's
  [JUDGEMENT] that its coefficient is the curvature's a is right for ALW's convention.
- Sizes (L786-791, monochromatic; L892-947, lognormal sigma = 1/40 ... 1/5): "the connected terms
  clearly contribute as significantly as the disconnected ones", C and planar "substantially larger in
  the infrared" and comparable at the peaks; C, Z, nonplanar negative for some k, each order's sum
  positive. Numbers are only in figures (decision 0023 item 4: nothing read off).
- For Track E: the hybrid-only estimate (7.9e-4 at Omega's peak, 1.4e-3 at most) is not a bound on the
  O(F_NL^2) correction; C (a five-dimensional integral with I(k, q1) I(k, q2) at two momenta) can exceed
  it in the infrared [JUDGEMENT from L786-789]. With F_NL^2 A ~ 1e-4 ... 1e-5 here the whole O(F_NL^2)
  correction is still small unless C is two orders larger than the hybrid term, which the source does not
  suggest [JUDGEMENT; TO VERIFY by computing C and Z, ALW app. L1490 on].

## (b) zeta at a cell scale, for future/f8 [VERIFIED at the lines unless marked]

- Tada and Vennin (2111.15280:L363-390): for a scale R, split the e-folds at the "parent patch", the
  sigma-Hubble patch whose physical volume equals the region of size R, with field value Phi_*:
  zeta_R(x0) = N_{x0}[Phi_0 -> Phi_*(x0, R)] + <N[Phi_*(x0, R)]> - <N(Phi_0)> (L388). The second term is
  the conditional mean of the remaining e-folds from Phi_* (the replacement L372-378: sub-R fluctuations
  averaged out, equivalent to a top-hat in Fourier space). Phi_* is the field value N_bw(R) = ln(sigma H R)
  e-folds before the end (L397-403, H ~ const); its distribution is the backward probability (L405-413),
  and the one-point PDF of zeta_R is L418-425.
- In a flat well (x = phi/phi_w, end at x = 0, mu^2 = 24 pi^2 Mp^2 phi_w^2/V0, L663), the mean
  remaining e-folds are <N(x)> = (mu^2/2)[1 - (1 - x)^2] for x <= 1 and mu^2/2 + N_cl(1; x) above
  (L1002-1010); the PDF of zeta_R in the well is L723-733.
- STOLAS (2405.10692:L535-547) states the lattice version: the lattice runs on flat slices and stops when
  all cells are super-Hubble; then either every cell is evolved to the end surface with its own
  independent noise (delta N per cell, L538), or the coarse-grained zeta_cg(x) = <N(phi(x), varpi(x))>
  minus its grid mean (L541-544), which reduces to the classical e-folds only when every cell is on the
  slow-roll attractor (L545-547); a footnote mentions volume weighting (L544, a reference not in the
  corpus).
- Ando and Vennin (2012.02031:L345-374): the same split for the power spectrum, N_bw(r) = ln(r H_end)
  (L360-363) and P_zeta(k) = int dPhi_* dP_bw/dN_bw <delta N^2>(Phi_*) (L371-374).
- For F8 [JUDGEMENT]: when the box's noise ends with cells still in the diffusion-dominated well, take
  zeta_cell = (the cell's own e-folds from the initial flat slice to the end of noise) + <N(phi_cell,
  pi_cell)> - (the same at the box mean / reference), with <N> the mean first-passage e-folds (adjoint
  Fokker-Planck; in the flat well the closed form above, in a tilted well the f8 one-patch reference),
  not the classical N_cl, which is undefined or wrong in the well. The first term is common to all cells
  in STOLAS (flat slicing, N as time); in a Z4c run it differs cell to cell and must be kept. The
  sub-cell fluctuations are then averaged out by construction; their variance is <delta N^2>(phi_cell),
  available from the same adjoint equation if a one-point PDF with sub-cell scales is wanted.

## (c) STOLAS's Starobinsky run, for future/f4

- **When the noise stops (which shells got noise).** Not printed [VERIFIED by search of the source:
  no end time, Nyquist or stop condition beyond L535-536]. L535-536: stopped "well before the end of
  inflation for all grid points", when "the grid spacing is larger than the Hubble scale". The noise sits
  on the shell |n~ - n_sigma(N)| <= 1/2 (L448-451) with n_sigma = sigma e^N (L954; a(0)HL = 2 pi, L518).
  Noise reaches the sphere |n| <= 32 if the lattice runs to N >= ln(325) = 5.78 and every mode (|n| up
  to 32 sqrt3 = 55.4) if N >= ln(559) = 6.33; the grid spacing exceeds the Hubble scale already at
  N > ln(64/2 pi) = 2.32, so L535-536 do not fix it [VERIFIED arithmetic]. Evidence for |n| <= 32
  [JUDGEMENT]: the printed sigma_zeta = 0.095 (L760, a Gaussian fit, two digits) equals the linear
  lattice sum over 1 <= |n| <= 32 (0.0954, run) and is 3 per cent below all 64^3 modes (0.0979, run;
  both equal to f4's numbers). Two printed digits are weak evidence; it stays [TO VERIFY] from the
  STOLAS code (a repository, not an arXiv source; not fetched).
- **phi0.** Not printed [VERIFIED: the parameter list L745 gives H0, A_+, A_-, the initial condition and
  the end surface, not phi0; L683-692 only define it]. With the printed parameters the background puts
  the kink at N0 = 0.35417 for phi0 = 0, n_kink = 1.42424, and with the peak of (L748-756) at 3.138829
  k0, n_* = 4.4704, the printed 4.47 (L758); n_* rounds to 4.47 only for phi0 in [-5.6e-5, 6.7e-5] Mpl
  [VERIFIED in the run]. The initial value 1.93e-2 and end surface -1.87e-2 (L745) straddle 0. f4's
  phi0 = 0 can be cited as "consistent with the printed n_* to +-6e-5 Mpl", not as printed.
- **Do the bins include the lowest modes?** Yes. The estimator (L605) bins |m| in Delta ln n = 0.1
  (L670 caption, same setup for Starobinsky, L746). The figure (Fig_JCAP/power_Starobinsky.pdf, included
  at L728; looked at, not copied) plots points at n = 1, 1.41, 1.73, 2, 2.24, 2.45, 2.83, 3, ...: below
  n ~ 5 each integer shell |m|^2 is its own bin. They scatter off the formula (n = 1 near 3.5e-4, where the
  formula is below the plotted range; values read off a plot); the text: consistent "for n >~ 4" (L757),
  the low-n noise maps fail by lattice discreteness (L514, L520).

## What stays open

- C and Z (and O(F_NL^4)) terms for the runs' spectrum: to compute (ALW app. L1490 on); no number here.
- Which shells got noise in STOLAS: the code, not the paper, says it [TO VERIFY].
- STOLAS's volume-weighting reference (2405.10692:L544) and the curvaton/other originals of the batch-63
  list: not fetched (only what this task named).
