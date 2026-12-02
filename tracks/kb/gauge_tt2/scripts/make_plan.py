#!/usr/bin/env python3
"""Writes plans/plan_claims.json of kb/gauge_tt2: claims read at their locators (fulltext,
each followed by a verify with the locator rows) and results of runs G and S (judgement).
    python3 make_plan.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EV = "read at the locators, kb/gauge_tt2 batch 59 (GAUGE.md, FORMULATIONS.md, TRACK_E.md)"
RUNG = "kb-20261202-092018-22535c4"
RUNS = "kb-20261202-092032-3a4a920"

F = [  # (track, kind, paper, locator, text)
    ("E-stoch-inf", "result", "1912.00785",
     "1912.00785v3:gw_TT.tex:L78; 1912.00785v3:gw_TT.tex:L191-203; 1912.00785v3:gw_TT.tex:L300",
     "Inomata-Terada find that for gravitational waves induced in a radiation era the late-time spectrum in the TT (synchronous, phi = B = 0) gauge equals the Newtonian-gauge one: the difference of x I between the gauges is 18/(u^2 v^2 x)(1 - sqrt3 sin(ux/sqrt3)/(ux))(1 - sqrt3 sin(vx/sqrt3)/(vx)), which decays as 1/x inside the horizon."),
    ("E-stoch-inf", "limitation", "1912.00785",
     "1912.00785v3:gw_TT.tex:L172-181",
     "The synchronous-gauge source used by Inomata-Terada contains only psi and the shear sigma = E' (transfer functions T_psi, T_sigma), not E itself; its printed T_sigma = (-3 sqrt3 + 9 sin(x/sqrt3))/x^2 lacks a factor x in the first term (the form consistent with their L307 and L314 is (-3 sqrt3 x + 9 sin(x/sqrt3))/x^2)."),
    ("E-stoch-inf", "result", "2012.14016",
     "2012.14016v2:almostgaugeindependentarxiv_revised_2.tex:L247-250; 2012.14016v2:almostgaugeindependentarxiv_revised_2.tex:L456-472",
     "Domenech-Sasaki: the source of induced tensor modes in the synchronous gauge contains terms in E that De Luca et al. and Inomata-Terada neglected; the synchronous gauge has a residual ambiguity T0(k); solved with sigma and E regular on super-horizon scales it gives a spectrum different from the Newtonian one, while a synchronous gauge fixed to be well behaved inside the horizon gives the Newtonian spectrum."),
    ("E-stoch-inf", "result", "2012.14016",
     "2012.14016v2:almostgaugeindependentarxiv_revised_2.tex:L202-210; 2012.14016v2:almostgaugeindependentarxiv_revised_2.tex:L254-262; 2012.14016v2:almostgaugeindependentarxiv_revised_2.tex:L360-362",
     "With the spatial metric a^2 e^{2 phi} Upsilon_ij, [ln Upsilon]_ij = h_ij + 2(d_i d_j - delta Delta/3)E, the tensor mode of the Newton gauge is h^N_ij = h_ij + TT[d_a sigma d_b sigma + d_a d^k E d_k d_b E] in any gauge (sigma = beta - E'), and h^G = h^N - TT[d T_G d T_G + d d L_G d d L_G] for gauge parameters T_G, L_G from the Newton gauge."),
    ("E-stoch-inf", "result", "2512.15704",
     "2512.15704v3:main.tex:L109; 2512.15704v3:main.tex:L236-248; 2512.15704v3:main.tex:L291-294",
     "Domenech-Pi-Wang compute the second-order strain measured by geodesic observers exchanging light signals and find it equals the Newton-gauge TT field h^N = h + TT[sigma_l sigma_k + E_,lm E_,mk], valid in every gauge, for scalar x scalar terms only; scalar x tensor terms are not covered and the GW energy density keeps a further ambiguity."),
    ("E-stoch-inf", "result", "2006.03450",
     "2006.03450v2:gauge_inv.tex:L112-115; 2006.03450v2:gauge_inv.tex:L611-642",
     "Lu et al.: earlier general-gauge formulas omitted the first-order E; including it, the synchronous-gauge kernel contains a growing ln(ux/sqrt3) ln(vx/sqrt3) term from the residual gauge (T_beta contains -ln(x/sqrt3)), which is a gauge mode; after removing it the synchronous and Newtonian energy densities agree, and the synchronous gauge is not a good choice for computing induced waves."),
    ("core", "method", "1911.09689",
     "1911.09689v3:Draft-v3.tex:L1501-1506; 1911.09689v3:Draft-v3.tex:L1533; 1911.09689v3:Draft-v3.tex:L1737-1797; 1911.09689v3:Draft-v3.tex:L842-844",
     "De Luca et al. give the general second-order gauge transformation of the tensor mode (Malik-Wands conventions, delta g_ij = 2 a^2 C_ij, C_ij contains h_ij/2, h = h1 + h2/2): h~_2ij = h_2ij + X_ij + non-local projections, X_ij quadratic in the first-order generator (alpha, xi^i) and fields; the generator from a synchronous to the Poisson gauge is alpha = B - E', beta = -E."),
    ("E-stoch-inf", "method", "1804.08577",
     "1804.08577v2:2ndOrderGW_rev.tex:L126-128",
     "Kohri-Terada write the induced-wave kernel in the longitudinal (conformal Newtonian) gauge with spatial metric a^2((1 - 2 Psi) delta_ij + h_ij/2), so their h_ij is twice the TT part of the second-order metric perturbation divided by a^2."),
    ("E-stoch-inf", "method", "2405.10692",
     "2405.10692v2:draft_JCAP.tex:L300; 2405.10692v2:draft_JCAP.tex:L310-311; 2405.10692v2:draft_JCAP.tex:L370; 2405.10692v2:draft_JCAP.tex:L445-451; 2405.10692v2:draft_JCAP.tex:L518; 2405.10692v2:draft_JCAP.tex:L538-547; 2405.10692v2:draft_JCAP.tex:L746",
     "STOLAS coarse-grains with a sharp k-space window at k_sigma = sigma a(N) H (H fixed at the start, sigma = 0.1), on N_L = 64 points per side with a(0) H L = 2 pi, injects noise in lattice shells |n - n_sigma| <= 1/2, n_sigma = k_sigma L/2 pi, and maps each grid point to zeta by classical delta N from the final flat-slice state to the end surface; the Starobinsky-linear run uses the same lattice set-up."),
    ("E-stoch-inf", "result", "2109.01398",
     "2109.01398v2:template_review.tex:L527; 2109.01398v2:template_review.tex:L679-688; 2109.01398v2:template_review.tex:L739; 2109.01398v2:template_review.tex:L999; 2109.01398v2:template_review.tex:L1011-1028",
     "The review 2109.01398 writes P_h with a factor 8 and P_Phi, an averaged kernel containing ((2b+3)/(b+2))^2 and the conversion P_Phi = ((b+2)/(2b+3))^2 P_R; its broken-power-law tail formulas are quoted from Atal et al. and written with A_R."),
    ("E-stoch-inf", "result", "2606.07467",
     "2606.07467v2:draft.tex:L1201-1209; 2606.07467v2:draft.tex:L1216-1223",
     "Launay et al. (stochastic scalar-tensor inflation): the first nonlinear NR of inflation beyond GR used GRFolres, resting on well-posedness results for classes of Horndeski theories in suitable gauges at weak coupling (and all polynomial vacuum EFTs beyond weak coupling, 2407.08775); the stochastic sources need only the prefactors of the scalar and graviton Mukhanov-Sasaki actions; beyond-Horndeski theories have higher time derivatives and are not treated."),
    ("E-stoch-inf", "result", "2003.04327",
     "2003.04327v2:scalar_tensor_letter.tex:L90; 2003.04327v2:scalar_tensor_letter.tex:L120-124; 2003.04327v2:scalar_tensor_letter.tex:L221-226",
     "Kovacs-Reall: GR plus a scalar with the leading 4-derivative EFT terms is strongly hyperbolic, hence well posed, in a new class of modified harmonic gauges at weak coupling; standard harmonic gauge fails even at weak coupling because the pure-gauge and gauge-violating characteristics are degenerate."),
    ("E-stoch-inf", "limitation", "2401.08530",
     "2401.08530v2:Stochastic_Inflation.tex:L895-896",
     "Paper A leaves open: modified and higher-energy gravity in the EFT of inflation, which need well-posed formulations first; non-quasi-de-Sitter spacetimes; and a derivation from a path integral in full GR (done only in fixed de Sitter) that would control coarse-graining and include quantum loops."),
]

J = [  # (track, kind, text, evidence)
    ("core", "result",
     "Equation (9.1) of core's kick_second_order.md (section 9) is right: an exact second-order coordinate change of a synchronous plane-wave metric reproduces its TT part to 1.9e-15 relative, every term contributes, three second-order generators agree to 1e-15, the first-order part is the Poisson gauge, and the exponential form TT[(ln gt)_2] + TT[a^2 dE' dE' + ddE ddE] + TT[-2 psi h - E'(a^2 h)' - dE.dh] + TT[hh]/2 agrees to 9e-16.",
     f"run {RUNG} (gauge_check.json, fig_gauge_check.png); GAUGE.md"),
    ("E-stoch-inf", "result",
     "In the radiation era the E'E' term of (9.1) alone reproduces Inomata-Terada's synchronous-Newtonian difference (L191) to 4e-11 ... 1e-7, while the terms of (9.1) containing E itself, with their residual-gauge choice D1 = 0, grow as 9 x [ln(x/sqrt3) + gamma - 1]^2 (6.1e6 at x = 1e4 against a GW level of 2.3 for u = v = 1) and fall to 1e-10 when the residual gauge makes E decay inside the horizon.",
     f"run {RUNG}; GAUGE.md item 3"),
    ("E-stoch-inf", "number",
     "STOLAS Starobinsky-linear run (2405.10692): with phi0 = 0 the kink mode has lattice index n0 = 1.424 and the predicted peak n* = 4.470 matches the published 4.47; the lattice covers 0.702 to 22.47 k0 along the axes (38.9 k0 at the corner); the linear lattice variance of zeta is 0.0954 for |n| <= 32 and reaches the published sigma_zeta = 0.095 at |n| = 31.",
     f"run {RUNS} (stolas_kt.json); TRACK_E.md"),
    ("E-stoch-inf", "result",
     "The broken-power-law tail formulas of review 2109.01398 (L1012, L1017-1028) are about 4 times Kohri-Terada with P_R: UV fit F(n_UV) / exact = 4.34, 4.18, 3.89, 3.82 for n_UV = 0.5, 1, 2, 3 and leading IR coefficient 12 against 16/5; the review's own chain with its conversion L739 equals Kohri-Terada exactly (kernel ratio 81/64). The factor is not (3/2)^4.",
     f"run {RUNS}; TRACK_E.md section 2"),
]


def main():
    acts = []
    for (tr, kind, paper, loc, text) in F:
        k = len(acts)
        acts.append({"do": "add", "label": "fulltext", "kind": kind, "track": tr, "text": text,
                     "evidence": EV, "paper": paper, "locator": loc, "origin": "tracks/kb/gauge_tt2"})
        acts.append({"do": "verify", "id": f"@{k}", "locator": loc, "evidence": "read at the locators"})
    for (tr, kind, text, ev) in J:
        acts.append({"do": "add", "label": "judgement", "kind": kind, "track": tr, "text": text,
                     "evidence": ev, "origin": "tracks/kb/gauge_tt2"})
    os.makedirs(os.path.join(HERE, "..", "plans"), exist_ok=True)
    with open(os.path.join(HERE, "..", "plans", "plan_claims.json"), "w") as f:
        json.dump({"by": "kb-gauge_tt2", "actions": acts}, f, indent=1)
    print(len(acts), "actions")


if __name__ == "__main__":
    main()
