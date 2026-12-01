#!/usr/bin/env python3
"""Write plans/plan_claims.json of kb/future_work: one "add" per claim and, for fulltext claims,
the "verify" at the same locators (read by this package). Run once; apply with scripts/apply.py."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
B = "2512.14649v2:PRD_v2.tex"
A = "2401.08530v2:Stochastic_Inflation.tex"
CG = "2107.12735v2:Stochastic_PRD.tex"
KT = "1804.08577v2:2ndOrderGW_rev.tex"
DOM = "2109.01398v2:template_review.tex"
TH = "2610.32592v1"
RUN = "run kb-20261201-133140-7d6c2c8 (results/results.json, figures/fig_future_refs.png, looked at)"

C = []   # (label, kind, paper, track, locator, text, evidence)


def full(kind, paper, loc, text, track="E-stoch-inf"):
    C.append(("fulltext", kind, paper, track, loc, text, "read at the locators, future_work batch 48a"))


full("limitation", "2512.14649",
     f"{B}:L520; {B}:L543; {B}:L562; {B}:L587",
     "arXiv:2512.14649 leaves to future work: other inflationary histories than its quadratic and inflection "
     "scenarios (L520), non-perturbative and non-linear experiments without analytical results (L543), the transverse "
     "projection of the anisotropic sector to extract scalar-induced gravitational-wave power (L562), and ultra slow roll "
     "with primordial-black-hole production, fully non-linear primordial gravitational waves including scalar-induced "
     "ones, non-Gaussianity from additional scalars or the tensor sector, and regimes dominated by quantum diffusion (L587).")
full("method", "2512.14649", f"{B}:L489-497; {B}:L698-711",
     "In arXiv:2512.14649 (ISTORIz on GRTeclyn) the stochastic input of each RK4 step is built by Fourier transforming R "
     "and dR/dt, integrating the sources S over [t, t+dt], transforming back and adding the result to every right-hand "
     "side; the paper notes that RK4 applied to the stochastic part converges like Euler-Maruyama (citing Burrage et al. "
     "2006), that a proper scheme such as Roessler's (as used by Cruces and Germani) would need edits of the AMReX core, "
     "and that little impact is expected while the sources stay perturbative.", track="core")
full("method", "2107.12735", f"{CG}:L793-801; {CG}:L822-830; {CG}:L845-855; {CG}:L857",
     "arXiv:2107.12735 (Cruces and Germani) integrates its additive, fully correlated noise with a three-stage "
     "stochastic Runge-Kutta step of Roessler's type, called strong order 1.5: c0 = (0, 1, 1/2), A0 rows (), (1), "
     "(1/4, 1/4), B0 rows (), (0), (1, 1/2), c1 = (1, 0, 0), alpha = (1/6, 1/6, 2/3), beta1 = (1, 0, 0), "
     "beta2 = (1, -1, 0), with I_(1) = U1 sqrt(h) and I_(1,0) = h^(3/2) (U1 + U2/sqrt3)/2; it states that a naive "
     "stochastic extension of deterministic Runge-Kutta gives Euler-Maruyama precision.", track="core")
C.append(("judgement", "result", "2107.12735", "core", f"{CG}:L822-830; {CG}:L845; {CG}:L853",
          "Run kb-20261201-133140-7d6c2c8: for dX = -2X dt + b(t) dW with b(t) = 0.5(1 + 0.5 sin 2 pi t) and an exact "
          "reference, the fitted strong orders are 1.00 (Euler-Maruyama), 1.00 (RK4 with the increment held over the "
          "stages), 1.02 (the SRK step as printed in arXiv:2107.12735) and 2.00 (the same step with beta2 = (-1, 1, 0)); "
          "with constant b both SRK variants give 2.00; with drift -2x - x^3 the printed step gives 1.02 and the reversed "
          "one 1.93. The printed beta2 sign therefore loses the order for any time-dependent noise amplitude, and the "
          "printed variance E(I_(1)^2) = h_n^2 (L845) is a misprint for h_n (sampling rule L853).", RUN))
full("result", "1804.08577", f"{KT}:L154; {KT}:L207-209; {KT}:L300-301; {KT}:L320-327; {KT}:L349",
     "arXiv:1804.08577 (Kohri and Terada) gives the radiation-era induced tensor power P_h = 4 int dv int du "
     "[(4v^2-(1+v^2-u^2)^2)/(4vu)]^2 I^2 P_zeta(kv) P_zeta(ku) with a closed late-time average of I^2_RD, "
     "Omega_GW = (1/24)(k/aH)^2 Pbar_h; a delta peak in P_zeta gives a closed-form Omega_GW with a logarithmic resonance at "
     "k = 2k_*/sqrt3 and a cutoff at 2k_*; a scale-invariant P_zeta = A gives Omega_GW = 0.8222 A^2.")
C.append(("judgement", "number", None, "E-stoch-inf", None,
          "Run kb-20261201-133140-7d6c2c8: the Kohri-Terada kernel coded independently reproduces their delta-peak closed "
          "form to 6.7e-14 and gives 0.82224356 A^2 for a flat spectrum; for Starobinsky's linear potential with "
          "Lambda = 1700 and P_IR = 8.5e-10 the analytic linear spectrum has a dip at 0.038 k0, a local growth up to k^4.5, "
          "a maximum 6.40e-3 at 3.07 k0 and a plateau 2.43e-3, and its radiation-era Omega_GW peaks at 1.72e-5 at 3.46 k0 and "
          "tends to 0.8222 P_UV^2; the broken-power-law tail formulas and the broad log-normal peak value of arXiv:2109.01398 "
          "come out at 0.21 (IR), 0.26 (UV) and 0.83 of the formulas when applied with P_R, with the tail shapes confirmed.",
          RUN))
full("result", "2109.01398", f"{DOM}:L721-722; {DOM}:L985-988; {DOM}:L1011-1014; {DOM}:L1017-1028",
     "The scalar-induced GW review arXiv:2109.01398 writes the subhorizon induced tensor power with P_Phi "
     "(L721-722) and quotes, for a broken power law with n_IR > 3/2, an IR tail 12 A^2 [1/(2n_IR-3) + 1/(2n_UV+3)] "
     "(k/k_p)^3 ln^2(k/k_p), for 0 < n_UV < 4 a UV tail (1/12) A^2 F(n_UV) (k/k_p)^(-2 n_UV) with the fit "
     "F ~ 41 + 16 n_UV^2/sqrt(16 - n_UV^2), and for a broad log-normal (Delta > 1) a peak 0.125 A^2/Delta^2 from Pi and Sasaki.")
full("result", "1811.11158", "1811.11158v3:USR_draft_181211.tex:L111; 1811.11158v3:USR_draft_181211.tex:L165",
     "arXiv:1811.11158 derives that the steepest growth of the primordial curvature power spectrum "
     "in single-field inflation is n_s - 1 = 4 once transients have died down, by multi-phase matching (a constant-eta "
     "phase alone gives k^3), and that a rise from slow roll is preceded by a dip.")
full("result", "2504.05937",
     "2504.05937v2:main.tex:L188-191; 2504.05937v2:main.tex:L375-381; 2504.05937v2:main.tex:L575; "
     "2504.05937v2:main.tex:L620; 2504.05937v2:main.tex:L639",
     "arXiv:2504.05937 (Artigas, Frion, Miranda, Vennin, Wands): the Hamilton-Jacobi momentum constraint d_i H = "
     "-(1/2M^2) phi_dot d_i phi is only the isotropic part of the momentum constraint; on large scales the anisotropic "
     "part does not vanish in general; in the spatially flat gauge the isotropic part is proportional to the "
     "non-adiabatic pressure, which decays on large scales in slow roll but is a growing mode (dP_nad = -2 V_phi) in "
     "ultra slow roll, so the Hamilton-Jacobi approach may fail beyond slow roll.")
full("result", "2107.12735", f"{CG}:L339-343",
     "arXiv:2107.12735 (Cruces and Germani): discarding the momentum constraint in stochastic inflation introduces an "
     "error at next-to-next-to-leading order in eps_1 during slow roll but at leading order in any other regime.")
full("result", "2311.03281", "2311.03281v2:main.tex:L147",
     "arXiv:2311.03281 (Jackson et al.) shows that the separate-universe approach fails on a finite range of super-Hubble "
     "scales at a sudden transition from slow roll to ultra slow roll, works piecewise before and after, and needs a "
     "discontinuity of the homogeneous solution at the transition; delta N and stochastic inflation inherit the issue.")
full("result", "2408.09964", "2408.09964v2:main2025-05-21.tex:L73-76",
     "arXiv:2408.09964 (Artigas, Pi, Tanaka) extends the delta N formalism by giving each FLRW patch a homogeneous "
     "spatial curvature that encodes the gradient corrections, and finds that it describes the large-scale evolution of "
     "zeta in ultra slow roll correctly from horizon exit.")
full("result", "2509.05124", "2509.05124v2:main.tex:L68",
     "arXiv:2509.05124 (Briaud, Kawaguchi, Vennin) adds gradient interactions to stochastic inflation through a "
     "higher-dimensional set of Langevin equations, recovers the gradient corrections of perturbation theory in the "
     "classical limit, and finds a pullback effect that damps the tails of first-passage-time distributions.")
full("result", "2405.10692", "2405.10692v2:draft_JCAP.tex:L683-692; 2405.10692v2:draft_JCAP.tex:L745-760",
     "arXiv:2405.10692 (STOLAS) simulates Starobinsky's linear potential V = V0 + A_+-(phi - phi0) with H0 = 1e-5 M_Pl, "
     "A_+ = sqrt(9 H0^6/(4 pi^2 x 8.5e-10)), A_- = A_+/1700, initial (phi, pi) = (1.93e-2, -5.45e-7) and end surface "
     "phi = -1.87e-2; its lattice stochastic-delta-N power spectrum agrees with the analytic linear spectrum "
     "(Lambda = 1700, P_IR = 8.5e-10) around the peak at n_* = 4.47, and the one-point PDF of zeta is fitted by a Gaussian "
     "with sigma_zeta = 0.095.")
full("result", "2604.00978",
     "2604.00978v3:main.tex:L735-750; 2604.00978v3:main.tex:L939-944; 2604.00978v3:main.tex:L1074-1078",
     "arXiv:2604.00978 (nonlinear shear-free locally FLRW lattice) runs a three-slope Starobinsky potential with "
     "H0 = 1e-5 M_Pl, slopes v1 = sqrt(9 H0^2/(4 pi^2 x 8.5e-10)), v1/850, v1/2, breaks at phi = 0 and -0.018 and "
     "phi0 = 0.0193, and finds the one-point estimator f_NL^(1pt) = (5/18) S_3 frozen near 5/2 for modes exiting during "
     "ultra slow roll, as analytic USR results predict.")
full("result", "2410.23942",
     "2410.23942v3:main.tex:L83; 2410.23942v3:main.tex:L146-158; 2410.23942v3:main.tex:L189-220; "
     "2410.23942v3:main.tex:L475; 2410.23942v3:main.tex:L745",
     "arXiv:2410.23942 (Caravano, Franciolini, Renaux-Petel) simulates transient ultra slow roll defined by a tanh "
     "profile of eta(N) (eta_II = 3.5, 3, 4.5; eta_III = -0.5; width 0.5; duration fixed by the peak power) on a 512^3 "
     "lattice without metric perturbations, and finds 5-20 per cent nonlinear corrections at peak power 1e-3 to 1e-2, "
     "larger beyond, with phi_dot = phi_dot_tree (1 + sqrt(P_max)) at the end of USR; it calls the one-loop debate "
     "unresolved and outside its range of scales.")
full("result", "2606.14853", "2606.14853v2:Manuscript.tex:L122; 2606.14853v2:Manuscript.tex:L151-155; "
     "2606.14853v2:Manuscript.tex:L250-254; 2606.14853v2:Manuscript.tex:L277",
     "arXiv:2606.14853 shows that inflationary lattice simulations on an exact FLRW background without metric "
     "perturbations do not freeze super-Hubble modes: the curvature power decays as H^4 in slow roll and the deviation "
     "is stronger in ultra slow roll, distorting the USR power spectrum; first-order metric perturbations restore "
     "agreement with the Mukhanov-Sasaki result.")
full("result", "1707.00537", "1707.00537v3:PBH.tex:L164; 1707.00537v3:PBH.tex:L572-576; 1707.00537v3:PBH.tex:L630; "
     "1707.00537v3:PBH.tex:L784",
     "arXiv:1707.00537: in a flat quantum well of width Delta phi_well the "
     "coarse-grained curvature perturbation has an exponential tail P ~ exp[-pi^2 zeta/(4 mu^2)], "
     "mu^2 = Delta phi_well^2/(v0 M^2), v = V/(24 pi^2 M^4); the power spectrum and the inverse log of the PBH mass "
     "fraction are of order mu^2, so no more than about one e-fold may be spent in diffusion-dominated regions.")
full("result", "2101.05741", "2101.05741v3:USRStochastic.tex:L234; 2101.05741v3:USRStochastic.tex:L521; "
     "2101.05741v3:USRStochastic.tex:L641",
     "arXiv:2101.05741 (USR with quantum diffusion): with mu = 2 sqrt2 pi Delta phi_well/H the tail of "
     "the e-fold distribution decays as exp(-Lambda_0 N), Lambda_0 = pi^2/(4 mu^2), independent of the initial velocity; "
     "a finite velocity only adds poles shifted by 3.")
full("result", "2012.06551", "2012.06551v3:stoc_letter_arXiv_v3.tex:L100",
     "arXiv:2012.06551: the first stochastic computation of P(R) during ultra slow roll with the "
     "coarse-grained background and the mode evolution solved together (non-Markovian) finds a highly non-Gaussian tail "
     "and a PBH abundance about 1e5 times the Gaussian estimate in a viable model.")
full("result", "2111.07437", "2111.07437v3:stoc_arxiv_v3.tex:L151",
     "arXiv:2111.07437: in USR potentials fitting the CMB, stochastic effects raise the PBH abundance "
     "by O(10) to O(1e8) depending on the PBH mass; non-Markovian effects are subleading; noise depending only on the "
     "Hubble rate under- or over-estimates the abundance by orders of magnitude depending on the potential.")
full("result", "2510.09303", "2510.09303v2:coll_arxiv_v2.tex:L163; 2312.12911v2:coll_letter_arxiv_v2.tex:L111",
     "arXiv:2510.09303 (with the letter arXiv:2312.12911): compaction functions built from stochastic patches in viable "
     "USR models are very spiky; with collapse thresholds of smooth profiles the PBH abundance rises by up to 1e9 "
     "(letter) and up to 36 orders of magnitude depending on mass and criterion, the mass function shifts and widens, "
     "and convergence issues of the mass function remain.")
full("result", "astro-ph/0210603",
     "astro-ph/0210603v5:main.tex:L534-547; astro-ph/0210603v5:main.tex:L1934-1954; "
     "astro-ph/0210603v5:main.tex:L2005-2030; astro-ph/0210603v5:main.tex:L2058-2071",
     "Maldacena (astro-ph/0210603) gives the tree-level single-field three-point functions with tensors: "
     "<gamma zeta zeta> and <zeta zeta zeta> scale as (H^4/M^4)/eps, <zeta gamma gamma> and <gamma gamma gamma> as "
     "H^4/M^4; explicit shapes use I = -k_t + sum_{i>j} k_i k_j/k_t + k1 k2 k3/k_t^2, eps^s_ij eps^s'_ij = 2 delta_ss', "
     "<zeta gamma gamma> ~ [-k1^3/4 + k1(k2^2+k3^2)/2 + 4 k2^2 k3^2/k_t] eps.eps with squeezed limit -n_t <zeta zeta>"
     "<gamma gamma>, and <gamma gamma gamma> = (-4) eps eps eps t t I with t_ijl = k2^i delta_jl + k3^j delta_il + "
     "k1^l delta_ij.")
full("limitation", "2412.19731",
     "2412.19731v1:results.tex:L364-367; 2412.19731v1:results.tex:L409; 2412.19731v1:summary.tex:L19-22",
     "arXiv:2412.19731 (Florio and Shellard) measures only skewness and kurtosis of h_+ and h_x as a proxy for tensor "
     "bispectra and trispectra; a direct tensor bispectrum and mixed bispectra such as <zeta zeta gamma> combined with "
     "the MODAL pipeline are left to future work.")
full("result", "2401.08530", f"{A}:L798-808; {A}:L836-847; {A}:L871-879",
     "arXiv:2401.08530, section V: in the uniform-field gauge (phi = phi_b, beta = 0) with the long-wavelength "
     "Hamiltonian constraint, the e-folds and the lapse obey coupled Langevin equations with noise amplitude "
     "(1/sqrt(2 eps1))(3/2pi) H/M_Pl; 50 000 paths at one point (Mathematica Stratonovich evolver, 0.01 e-fold steps) on a "
     "plateau-plus-cubic potential give exponential tails and persistent non-Gaussianity; the paper stresses that this "
     "SUA treatment is valid far from crossing and that a full NR code is needed.")
full("result", TH.split("v")[0], f"{TH}:chap_SIGR.tex:L589-598; {TH}:chap_SIGR.tex:L634",
     "Launay's thesis (arXiv:2610.32592) repeats the uniform-field-gauge Langevin study with the same long-wavelength "
     "approximation of the Hamiltonian constraint and notes that Ito and Stratonovich readings of the lapse equation "
     "differ by a drift of order alpha^5 <S^2>, negligible there; no study without the approximation is given.")
full("result", TH.split("v")[0], f"{TH}:chap_SINR.tex:L304-306; {TH}:chap_SIbeyondGR.tex:L990-996; "
     f"{TH}:conclusion.tex:L20-22",
     "Launay's thesis (arXiv:2610.32592) has a preliminary, unpublished section on diffusion-dominated quasi-de Sitter "
     "regimes and eternal inflation, sketches the coarse-graining of multifield general relativity with a field-space "
     "metric, and states that stochastic Horndeski inflation is accessible at the level of the equations but not yet "
     "simulated.")
full("result", "2606.07467", "2606.07467v2:draft.tex:L61-66",
     "arXiv:2606.07467 (stochastic scalar-tensor inflation) derives stochastic sources for a wide class of fully "
     "nonlinear scalar-tensor theories by applying the gauge-agnostic coarse-graining to the linear equations of the "
     "associated effective field theory and mapping each theory through its coefficients.")
full("result", "2003.04327", "2003.04327v2:scalar_tensor_letter.tex:L89-91",
     "arXiv:2003.04327 introduces modified harmonic gauges in which gravity coupled to a scalar with "
     "the leading four-derivative effective-field-theory corrections is strongly hyperbolic at weak coupling, so the "
     "initial value problem is well posed.", track="core")
full("result", "2407.08775", "2407.08775v1:Letter.tex:L72-74",
     "arXiv:2407.08775 proves that all polynomial higher-derivative effective field theories of vacuum gravity admit a "
     "well-posed initial value formulation when augmented by regularising terms (fiducial massive modes heavier than the "
     "cutoff), not limited to weak coupling.", track="core")
full("result", "2611.15050", "2611.15050v1:v5.tex:L106-112",
     "arXiv:2611.15050 extends stochastic inflation with non-Markovian infrared-ultraviolet terms and noise quadratic "
     "in ultraviolet fluctuations, reproduces the in-in three-point functions of a spectator in de Sitter and of a "
     "slow-roll inflaton with metric perturbations, and concludes that both additions are needed for quantitative accuracy.")
full("result", "2605.11096", "2605.11096v2:main.tex:L183-190",
     "arXiv:2605.11096 derives the effective field theory of long-wavelength modes from the reduced density matrix (an "
     "open EFT with dissipative and diffusive operators, reproducing the Fokker-Planck equation at leading order with "
     "computable corrections) and a Polchinski-type renormalisation-group flow in the coarse-graining scale.")
full("result", "2411.12465", "2411.12465v3:main.tex:L518",
     "arXiv:2411.12465: in the full non-Markovian stochastic system, where the noise depends on mode functions "
     "evolved from the vacuum, the Ito and Stratonovich steps agree to O(dN) and give equivalent evolutions as dN -> 0.",
     track="core")
C.append(("judgement", "open_question", None, "E-stoch-inf", None,
          "No well-posed 3+1 formulation of stochastic inflation exists for the unitary-gauge effective field theory of "
          "inflation, for modified gravity beyond weakly coupled scalar-tensor theories, or for spacetimes far from "
          "quasi-de Sitter, and no path-integral derivation with all metric degrees of freedom is published; a route for "
          "modified gravity is a covariant weakly coupled scalar-tensor theory in modified harmonic gauge with sources "
          "from its linear EFT coefficients (arXiv:2003.04327, 2606.07467); for quantum loops, a Schwinger-Keldysh "
          "influence functional split at the coarse-graining scale (pieces in 2605.11096, 2611.15050).",
          "future_work SURVEY.md sections F12, F13 (reading of the cited papers at their abstract lines)"))

actions = []
for (label, kind, paper, track, loc, text, ev) in C:
    k = len(actions)
    act = {"do": "add", "label": label, "kind": kind, "track": track, "text": text, "evidence": ev}
    if paper:
        act["paper"] = paper
    if loc:
        act["locator"] = loc
    actions.append(act)
    if label == "fulltext":
        actions.append({"do": "verify", "id": f"@{k}", "locator": loc, "evidence": "read at the locators"})
os.makedirs(os.path.join(HERE, "..", "plans"), exist_ok=True)
out = os.path.join(HERE, "..", "plans", "plan_claims.json")
with open(out, "w") as f:
    json.dump({"by": "kb-future_work", "actions": actions}, f, indent=1)
print(f"{len(C)} claims, {len(actions)} actions -> {out}")
