# Track E's open questions: STOLAS like-for-like (F4) and the review's normalisation (F1)

kb/gauge_tt2, batch 59. Run S = kb-20261202-092032-3a4a920 (`scratch/kb/<run id>/stolas_kt.json`,
figure `fig_stolas_kt.png`, looked at). Locators are lines of the fetched sources.

## 1. The published lattice run with Starobinsky's linear potential (arXiv:2405.10692v2)

Read at draft_JCAP.tex L296-460, L511-547, L600-640, L680-770. [VERIFIED at the lines unless marked]
- Lattice: N_L = 64 points per side (L370, L639, "same lattice setup" for this model L746),
  Fourier modes 2 pi n / L with n_i in {-31, ..., 32} (L393-409). Box: a(N=0) H L = 2 pi at the
  start of the simulation, N = 0 at the initial condition (L518).
- Coarse-graining: sharp (Heaviside) window in k at k_sigma = sigma a(N) H with H fixed by the
  global Hubble rate at the start, sigma = 0.1 (L300, L310-311, L639); noise injected per lattice
  shell |n - n_sigma(N)| <= 1/2 with n_sigma = k_sigma L/(2 pi) = sigma e^N (L445-451, L518);
  Euler-Maruyama in N (L372-386); field noise only, momentum noise neglected (L351); noise
  amplitude after the kink from the analytic MS solution (L697-725); flat slicing during the
  lattice phase (L535).
- zeta: per grid point, delta N with classical e-folds from the final lattice state to the
  uniform-inflaton surface phi = -1.87e-2 (L538-547, L745); "coarse-grained over all the smaller
  scales than the grid spacing" (L539); power spectrum with Delta ln n = 0.1 bins (L605, L670);
  1000 realisations (L640, chaotic; same set-up for this model, L746).
- Model: H0 = 1e-5, A_+ = sqrt(9 H0^6/(4 pi^2 8.5e-10)), A_- = A_+/1700, (phi_i, pi_i) =
  (1.93e-2, -5.45e-7) (L745); exact linear spectrum with k in units of the kink mode (L748-754);
  sigma_zeta = 0.095 from a Gaussian fit of the PDF (L760); peak n* = 4.47 (L758).
- Derived in run S [VERIFIED in run S; phi0 = 0 an inference]: the kink is crossed at N0 =
  0.354 if phi0 = 0, so the kink mode has n0 = e^N0 = 1.424; with the exact spectrum's maximum at
  3.139 k0 this predicts n* = 4.470, the published 4.47 - so phi0 = 0 and a(0) H L = 2 pi hold
  for this run. In units of k0: the lattice covers 0.702 k0 (n = 1) to 22.47 k0 (n = 32, axis
  Nyquist), 38.9 k0 at the cube corner; the dip (0.0383 k0) is outside the box. The comoving box
  is L = 2 pi n0 / k0 = 8.95 / k0.
- One-point variance: the linear lattice sum (each mode P(k)/(4 pi |n|^3), from L595 and
  L599-605) is 0.0954 for |n| <= 32, 0.0950 for |n| <= 31.0, 0.0979 for all modes; the continuum
  integral from n = 1 to 32 gives 0.0953. So the published 0.095 equals the linear variance of the
  modes inside the Nyquist sphere: the noise stops when n_sigma reaches about 32 (N = 5.77)
  [JUDGEMENT: the end time of the lattice phase is not stated in the text read; this agreement is
  the evidence], and the STOLAS PDF agrees with linear theory to the precision a Gaussian fit
  reports.
- Like for like for F4-c: compute sigma_zeta at the grid points of a 64^3 coarse-graining of the
  NR zeta map whose modes cover 0.70-22.5 k0 (box L = 8.95/k0, axis Nyquist sphere), on the
  surface phi = -1.87e-2; or, in Track E's own box, compare the NR/linear ratio with STOLAS's
  0.095/0.0954 = 0.996 over the same k range. The window is sharp in k (theirs) against the
  smooth window of papers A/B (s = 5, Track E's plan A-B3): the noise statistics differ, the
  linear variance over a fixed set of modes does not. [JUDGEMENT]

## 2. The factor 4-5 between the review 2109.01398 and Kohri-Terada

[VERIFIED in run S and at the lines]
- The review's own chain - P_h with factor 8 and P_Phi (template_review.tex L527), Omega =
  k^2/(12 a^2 H^2) sum_lambda P_h (L227), the averaged RD kernel L679-688 (with Olver's
  calligraphic Q, L1980-2000) and P_Phi = ((b+2)/(2b+3))^2 P_R = (4/9) P_R in RD (L739) - equals
  Kohri-Terada exactly: the review's kernel is (9/8)^2 = 81/64 times KT's on every (u, v) sample
  (to 6e-12), and 4 x 81/64 x (4/9)^2 = 1.
- The tail formulas (IR L1012, UV L1017-1028; "results of Ref. Atal:2021jyo", L999) are about 4
  times KT, not (3/2)^4 = 5.06 times: the exact F(n_UV) of KT with P_R is 9.68, 10.80, 15.31, 24.96
  for n_UV = 0.5, 1, 2, 3 (9.87 at n -> 0) and the review's fit is 4.34, 4.18, 3.89, 3.82 (4.16)
  times these; the leading IR coefficient of KT is 16/5 (derived: (1/6)(16/15)(18); run S
  approaches it logarithmically, 2.46, 2.60, 2.71 at k/k_p = 1e-2, 1e-3, 1e-4) against 12 in L1012,
  a factor 3.75. At the k/k_p = 1e-3 ... 3e-2 of run R the ratio is 4.6-5.0 because the IR
  asymptote is reached only logarithmically.
- A factor 4 is what a P_h computed in the (1/2) h_ij convention (KT, 1804.08577:L126-128)
  inserted into the review's Omega of the h_ij convention gives (the review flags that
  convention difference, L213) [JUDGEMENT; Atal et al. is not in the corpus, TO VERIFY there].
  The SURVEY's suggestion that (2/3)^4 = 0.198 accounts for it is refuted (journal entry 2, P9).
- Use: KT (or the review's chain with L739) for amplitudes; the review's tail formulas only
  divided by 4 and as order-of-magnitude shapes.
