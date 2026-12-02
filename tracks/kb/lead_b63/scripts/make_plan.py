#!/usr/bin/env python3
"""Write plans/plan_claims.json: six claims for Track E's items 2-5 (kb lead b63), each added and then
verified against run kb-20261202-123256-f58e3a9 (tracks/kb/lead_b63/scripts/answers_check.py)."""
import json, os
RUN = "kb-20261202-123256-f58e3a9"
C = [
 dict(paper="2412.19731",
      text="Florio-Shellard write the Friedmann equation as H^2 = 8 pi rho/(3 m_pl^2), so their m_pl is the full (non-reduced) Planck mass, G = 1/m_pl^2; for V = m^2 phi^2/2 with phi0 = 4 m_pl and m = 1e-4 m_pl the slow-roll equations give H0 ~ 8.1934e-4 m_pl and phidot0 ~ -1.6273e-5 m_pl^2, and they state an initial slow-roll parameter eps_0 ~ 2e-3.",
      locator="2412.19731v1:cosmo-theory.tex:L75-78; 2412.19731v1:numerical-methods.tex:L38-47",
      ev=f"kb lead b63, run {RUN} (part F): H0 = 8.19339e-4, phidot0 = -1.62733e-5 reproduced with G = 1/m_pl^2 (the reduced reading gives H0 = 1.633e-4); eps_H = -Hdot/H^2 = 4.957e-3 and eps_V = 4.974e-3 from the same numbers, not 2e-3; the kinetic fraction phidot^2/(2 rho) = eps_H/3 = 1.652e-3 is the only quantity near the stated value [TO VERIFY which one is meant]"),
 dict(paper="2412.19731",
      text="Florio-Shellard window the initial tensor modes with W = (1/2)[1 - tanh(Delta_k (k - k*))], k* measured in units of 2 pi/L and Delta_k in units of L; the horizon-crossing case has N = 128, L = 3000 m_pl^-1, k_DC ~ 3.63e-3 m_pl, k_Nyq ~ 0.134 m_pl, k* = 3/4 k_Nyq ~ 0.101 m_pl and Delta_k = L/30 = 100 m_pl^-1; the super-horizon case has L = 16e4 m_pl^-1, k_aH ~ 2.57e-3 m_pl and Delta_k = L/30 ~ 5333 m_pl^-1.",
      locator="2412.19731v1:numerical-methods.tex:L146-151; 2412.19731v1:results.tex:L32-43; 2412.19731v1:results.tex:L133-154",
      ev=f"kb lead b63, run {RUN} (part F): Delta_k is a length in 1/m_pl; Delta_k (k - k*) = (2 pi/30)(n - n*), a width of 30/(2 pi) = 4.775 mode-index units at every L; k_DC = sqrt3 2 pi/L = 3.628e-3 (the |k| of the (1,1,1) mode), k_Nyq = pi N/L = 0.1340, k* = 0.1005 (n* = 48), k_aH = pi H0 = 2.574e-3"),
 dict(paper="2412.19731",
      text="Florio-Shellard draw each polarisation h_s(k) with a Rayleigh amplitude of scale sqrt(P_h), P_h = (1/(a^2 m_pl^2))(1/(2k) + (aH)^2/(2k^3)), from the mode function e^{-ik tau}/(m_pl sqrt(2k)) (1 - i/(k tau)) and with that mode function's phase, transform with FFTW rescaled by (2 pi/L)^3, and measure the amplitude by the lattice standard deviation sigma_h of h_s: sigma_h ~ 1e-5 at A = 1 (L = 3000 m_pl^-1, H0 ~ 8.2e-4 m_pl), ~ 1e-2 at A = 1000.",
      locator="2412.19731v1:cosmo-theory.tex:L208-217; 2412.19731v1:numerical-methods.tex:L63-95; 2412.19731v1:appendices.tex:L56-120; 2412.19731v1:results.tex:L246-249; 2412.19731v1:results.tex:L314; 2412.19731v1:results.tex:L391",
      ev=f"kb lead b63, run {RUN} (part F): under these stated conventions sigma_h = 2.30e-5 at A = 1 (window on the amplitude; 2.43e-5 on the power; 1.18e-5 if the indices 0..N-1 of appendices.tex L22 are taken as |k|; one realisation 2.29e-5); the physical Bunch-Davies value (16 pi/m_pl^2 per polarisation with h_ij = sum_s h_s e^s_ij, e:e = 2, measure 1/L^3) is 0.0765; ratio 3.011e-4 = (2 pi)^3/(L^1.5 sqrt(8 pi)), dimensionally L-dependent: their A = 1 is a convention, not the vacuum of their H"),
 dict(paper="1609.00381",
      text="PyTransport's double-quadratic example V = m_phi^2 phi^2/2 + m_chi^2 chi^2/2 evolves a fiducial background, computes the two- and three-point functions for the mode crossing the horizon 15 e-folds into the run, finds that the heavier field drops out of the dynamics at around 40 e-folds, after which zeta and its statistics are constant, and computes the power spectrum and n_s over roughly 30 e-folds of k.",
      locator="1609.00381v2:UserGuide2.tex:L403-406; 1609.00381v2:UserGuide2.tex:L490-501; 1609.00381v2:UserGuide2.tex:L566-572",
      ev=f"kb lead b63, run {RUN} (part T): parameters only in the screenshots (shot2b.png: p = (1e-5, 9e-5) with V = p0^2 f0^2/2 + p1^2 f1^2/2 of shot1c2.png, fields (12, 12), slow-roll velocities, reduced Planck units; shot6b.png: modes leaving at N_exit = 10 + 0.08 i, pivot N_exit = 10); our slow-roll delta N (N_i = phi_i/2, sum phi^2 = 288 - 4N to 2e-10) gives the heavy field's share of V below 1/2 at N = 37.5, |chi| < 0.1 at N = 40.0, P_zeta(N = 15) = 1.69e-7, n_s(15) = 0.936, and P/P_pivot = 0.163, 0.0077, 0.0039 at ln(k/k_pivot) = 20, 28, 37 against 0.17, 0.008, 0.0042 read off Pz.png"),
 dict(paper="2006.16182",
      text="For a quadratic curvaton with negligible couplings, analytic results in terms of r_decay are n_s - 1 = -2 eps + 2 m_sigma^2/(3 H*^2) and f_NL = 5/(4 r_decay) - 5/3 - 5 r_decay/6; the Planck bound |f_NL| <~ 10 requires r_decay >~ 0.2, so f_NL ~ -5/4 is a natural prediction of curvaton domination.",
      locator="2006.16182v2:main_journal.tex:L818-823; 2006.16182v2:main_journal.tex:L839-840",
      ev=f"kb lead b63, run {RUN} (part C): sympy expansion of the nonlinear sudden-decay relation (1 - Omega) e^(-4 zeta) + Omega e^(3(zeta_sigma - zeta)) = 1 with e^(3 zeta_sigma) = (1 + ds/s)^2 gives zeta_1 = r zeta_sigma,1 with r = 3 Omega/(4 - Omega) and f_NL = 5/(4r) - 5/3 - 5r/6 with residual 0; a root solve agrees within 1.4e-5 relative over Omega in [0.05, 0.999]; the original derivations (Lyth-Ungarelli-Wands, Sasaki-Valiviita-Wands) are not in the corpus"),
 dict(paper="2504.05937",
      text="Artigas et al. split the linear scalar momentum constraint (delta gamma_ij = M^1 delta gamma_1 + M^2 delta gamma_2, M^1 = delta/sqrt3, M^2 = sqrt(3/2)(khat khat - delta/3)) into an isotropic part delta D-bar = pi_phi delta phi - (M_p^2/sqrt3) a H delta gamma_1 - (2/sqrt3) a^2 delta pi_1 = a^3 (phidot delta phi + 2 M_p^2 delta H) and an anisotropic part delta D~ = (2 sqrt2/sqrt3)(M_p^2 a H delta gamma_2 - a^2 delta pi_2), which does not vanish in general on large scales; the Hamilton-Jacobi approach keeps only the isotropic part, which discards the non-adiabatic pressure; in the spatially flat gauge delta A^i_j = -(k^i k_j/k^2)(sqrt6/(a M_p^2)) delta pi_2 for i != j.",
      locator="2504.05937v2:main.tex:L246-252; 2504.05937v2:main.tex:L260-268; 2504.05937v2:main.tex:L325-381; 2504.05937v2:main.tex:L603-606; 2504.05937v2:main.tex:L694-700",
      ev=f"kb lead b63, run {RUN} (part A): sympy linear perturbation theory with the code's sign of K (K_ij = -(1/2 alpha)(d_t gamma_ij - L_beta gamma_ij)) and pi^ij = -(M_p^2/2) sqrt(gamma)(K^ij - gamma^ij K) (the sign the source's flat-gauge relation selects): delta D~ = a^3 M_p^2 khat^i khat^j delta At_ij identically for arbitrary A, B, psi, E (so in geodesic slicing, where khat khat delta At = (2/3) k^2 E'/a), i.e. i k_i delta D~ = a^3 M_p^2 d_j delta At_ji (scalar part); delta H of L362 equals -delta K/3; residuals 0"),
]
acts = []
for c in C:
    k = len(acts)
    acts.append({"do": "add", "label": "fulltext", "kind": "result", "track": "E-stoch-inf", "text": c["text"],
                 "evidence": "read at the locators, kb lead b63 (tracks/kb/lead_b63/TRACK_E_ANSWERS.md)",
                 "paper": c["paper"], "locator": c["locator"], "origin": "tracks/kb/lead_b63"})
    acts.append({"do": "verify", "id": f"@{k}", "locator": c["locator"], "evidence": c["ev"]})
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plans", "plan_claims.json")
json.dump({"by": "kb-lead-b63", "actions": acts}, open(out, "w"), indent=1)
print(len(acts), "actions")
