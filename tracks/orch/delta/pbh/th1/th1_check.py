#!/usr/bin/env python3
"""Theory-only checks of the linear rung (no simulation): th1_check.py OUT [case ...]

Per case (sr, m0, m1): (1) the closed form of th1_lib.closed_form against core's linear
twin with continuum symbols; (2) mesh symbols against continuum; (3) the gauge numbers of
techpaper Sec. 4: zeta_S against the gauge-invariant R, the law zeta_S = -R + H tau_0 +
k^2 L/3, the threading term, uniform-density against comoving zeta, the dependence of
each variable on the window; (4) the first-order reader.  Writes OUT/th1_check.json and
figures OUT/fig_gauge_<case>.png.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import th1_lib as tl   # noqa: E402

ROOT = tl.ROOT
M1 = os.path.join(ROOT, "tracks/orch/delta/pbh/m1/inputs")
CASES = {
    "sr": (os.path.join(ROOT, "problems/scalar/sr_stochastic_draws.athinput"),
           ["time/tlim=8.44"]),
    "m0": (os.path.join(ROOT, "problems/scalar/usr_stochastic_draws.athinput"), []),
    "m1": (os.path.join(M1, "pbh_caseI_p1e-3_n128.athinput"),
           ["mesh/nx1=64", "mesh/nx2=64", "mesh/nx3=64", "scalar_field/noise_nmax2=256"]),
}


def relmax(a, b, floor):
    return float(np.max(np.abs(a - b)/np.maximum(np.abs(b), floor)))


def run_case(name, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    deck, ov = CASES[name]
    case = tl.case_from_deck(deck, ov)
    nt = 41
    t = np.linspace(0.0, case["tlim"], nt)
    res = dict(case=name, deck=os.path.relpath(deck, ROOT), overrides=ov,
               nroot=case["nroot"], nmax2=case["nmax2"])
    # axis and diagonal modes: one per shell is enough for the continuum comparison
    qmax = int(np.sqrt(case["nmax2"]))
    nvec = np.array([[q, 0, 0] for q in range(1, qmax + 1)]
                    + [[q, q, 0] for q in range(1, int(qmax/np.sqrt(2)) + 1)]
                    + [[q, q, q] for q in range(1, int(qmax/np.sqrt(3)) + 1)])
    n2 = (nvec**2).sum(axis=1)
    cf = tl.closed_form(case, n2, t)
    from nrpic import sf_lattice as sl

    def twin(scheme, sigma=None, s=None):
        tw = sl.Twin(nvec, case["nroot"], case["length"], case["v"], case["dv"],
                     case["d2v"], case["phi0"], case["pi0"], case["n2_shell"], case["r0"],
                     case["dr0"], nghost=case["nghost"], scheme=scheme,
                     sigma=case["sigma"] if sigma is None else sigma,
                     sharpness=case["sharpness"] if s is None else s,
                     z4c=case["use_z4c"] and scheme == "mesh",   # continuum: Theta = 0 exactly
                     projector="stencil" if scheme == "mesh" else "continuum",
                     slice_k2="stencil" if scheme == "mesh" else "continuum")
        sol = tw.integrate(t, rtol=1e-11, atol=1e-9*float(np.min(np.abs(tw.r0)))*tw.norm)
        dg = tw.diagnostics(sol)
        y = sol["y"]
        d = dict(phi=y[:, :, 0], Pi=y[:, :, 1], zetaS=-0.5*y[:, :, 2],
                 K=y[:, :, 3] + 2.0*y[:, :, 4], R=dg["rnr"], dH=dg["dH"], sol=sol)
        d["zeta1"] = d["zetaS"] - (sol["H"]/sol["Pi"])[:, None]*d["phi"]
        return d
    tc = twin("continuum")
    # (1) closed form against the twin, continuum.  Floor: 1e-6 of the largest value of
    # the field on the shell over the run (zero crossings of oscillating modes).
    res["closed_vs_twin"] = {}
    for k in ("phi", "zetaS", "K", "R"):
        floor = 1e-3*np.max(np.abs(tc[k]), axis=0, keepdims=True)
        res["closed_vs_twin"][k] = relmax(cf[k][1:], tc[k][1:], floor)
    res["closed_vs_twin"]["zeta1_identity"] = relmax(-cf["zeta1"][1:], cf["R"][1:] - cf["k2L3"][1:],
                                                     1e-3*np.max(np.abs(cf["R"]), axis=0, keepdims=True))
    res["closed_vs_twin"]["zetaS_integral_identity"] = relmax(cf["zetaS_int"][1:], cf["zetaS"][1:],
                                                              1e-3*np.max(np.abs(cf["zetaS"]), axis=0, keepdims=True))
    res["twin_constraint_dH_over_terms"] = float(np.max(np.abs(tc["dH"][1:]))/np.max(np.abs(tc["K"][1:])))
    # (2) mesh against continuum, on the axis modes (largest stencil error)
    tm = twin("mesh")
    ax = slice(0, qmax)
    res["mesh_vs_continuum"] = {
        k: [float(x) for x in np.abs(np.abs(tm[k][-1, ax])/np.abs(tc[k][-1, ax]) - 1.0)]
        for k in ("phi", "zetaS", "zeta1")}
    # (3) gauge numbers
    lna, hub = cf["ln_a"], cf["H"]
    kah = cf["k"][None, :]/(np.exp(lna)*hub)[:, None]
    rat = np.abs(cf["zetaS"])/np.abs(cf["R"])
    res["N_f"] = float(lna[-1])
    res["H_f_over_H_star"] = float(hub[-1]/hub[0])
    res["eps1_start_end"] = [float(cf["eps1"][0]), float(cf["eps1"][-1])]
    res["zetaS_over_R_at_Nf"] = [float(x) for x in rat[-1, ax]]
    res["k2L3_over_R_at_Nf"] = [float(x) for x in (np.abs(cf["k2L3"])/np.abs(cf["R"]))[-1, ax]]
    # tau_0 = (zeta_S + R - k^2 L/3)/H = dphi/Pi_b: constancy over the last e-fold
    tau = cf["phi"]/cf["Pi_b"][:, None]
    last = lna >= lna[-1] - 1.0
    res["tau0_drift_last_efold"] = [float(x) for x in
                                    (np.abs(tau[last][0] - tau[-1])/np.abs(tau[-1]))[ax]]
    res["H_tau0_over_R_at_Nf"] = [float(x) for x in (np.abs(hub[-1]*tau[-1])/np.abs(cf["R"][-1]))[ax]]
    # uniform-density against comoving: zeta_ud = -psi + (Pi dPi + V' dphi)/(3 Pi^2)
    sol = tc["sol"]
    psi = tc["R"] - (sol["H"]/sol["Pi"])[:, None]*tc["phi"]
    vp = case["dv"](sol["phi"])
    zud = -psi + (sol["Pi"][:, None]*tc["Pi"] + vp[:, None]*tc["phi"])/(3.0*sol["Pi"][:, None]**2)
    dud = np.abs(zud + tc["R"])/np.abs(tc["R"])
    # log slope against k/aH over the times with k/aH < 0.1 (mode 0 = fundamental)
    slopes = []
    for j in range(qmax):
        m = (kah[:, j] < 0.1) & (kah[:, j] > 1e-3) & (dud[:, j] > 1e-13)
        if m.sum() >= 4:
            slopes.append(float(np.polyfit(np.log(kah[m, j]), np.log(dud[m, j]), 1)[0]))
    res["zeta_ud_minus_comoving_slope_in_k_over_aH"] = slopes
    res["zeta_ud_minus_comoving_over_R_at_Nf"] = [float(x) for x in dud[-1, ax]]
    # window dependence at N_f (continuum closed form)
    res["window"] = {}
    for lab, kw in (("s10", dict(sharpness=10.0)), ("sigma2", dict(sigma=2.0)),
                    ("sigma0.5", dict(sigma=0.5))):
        c2 = tl.closed_form(case, n2, t[[0, -1]], **kw)
        res["window"][lab] = {k: [float(x) for x in
                                  (np.abs(c2[k][-1] - cf[k][-1])/np.abs(cf[k][-1]))[ax]]
                              for k in ("phi", "zetaS", "K", "zeta1", "R")}
    # (4) the reader at N_f and one e-fold before
    res["reader"] = {}
    for lab, tt in (("N_f", t[-1]), ("N_f-1", float(np.interp(lna[-1] - 1.0, lna, t)))):
        rd = tl.reader_derivatives(case, tt)
        it = int(np.argmin(np.abs(t - tt)))
        rd2 = tl.reader_derivatives(case, t[it])
        tz = tc["zetaS"][it] + rd2["N_phi"]*tc["phi"][it] + rd2["N_Pi"]*tc["Pi"][it] + rd2["N_K"]*tc["K"][it]
        res["reader"][lab] = dict(
            N_phi_over_attractor=float(rd["N_phi"]/rd["attractor"]),
            N_y=float(rd["N_y"]), y=float(rd["y"]),
            reader_plus_R_over_R=[float(x) for x in (np.abs(tz + tc["R"][it])/np.abs(tc["R"][it]))[ax]],
            reader_power_over_R_power=[float(x) for x in (np.abs(tz)**2/np.abs(tc["R"][it])**2)[ax]],
            momentum_part_over_zeta=[float(x) for x in (np.abs(rd2["N_Pi"]*tc["Pi"][it] + rd2["N_K"]*tc["K"][it])/np.abs(tz))[ax]])
    # figure: the variables of the simulation for three shells
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
    w = 4.0*np.pi*n2.astype(float)**1.5
    pick = [0, min(3, qmax - 1), qmax - 1]
    for a, j in zip(axs, pick):
        for k, lab, st in (("R", r"$\mathcal{R}^>$ (gauge invariant)", "k-"),
                           ("zetaS", r"$\zeta_{\rm S}$", "C0-"),
                           ("k2L3", r"$k^2L/3$ (threading)", "C0:"),
                           ("psiS", r"$\psi_{\rm S}$", "C2--"),
                           ("phi", r"$(H/\Pi_b)\,\delta\phi$", "C1-"),
                           ("K", r"$\delta K/3H$", "C3-")):
            y = cf[k].copy()
            if k == "phi":
                y = y*(hub/cf["Pi_b"])[:, None]
            if k == "K":
                y = y/(3.0*hub)[:, None]
            a.semilogy(lna, w[j]*np.abs(y[:, j])**2, st, label=lab)
        a.set_title(f"{name}: |n| = {int(np.sqrt(n2[j]))}")
        a.set_xlabel(r"$N - N_*$")
        lo = w[j]*np.abs(cf["R"][-1, j])**2
        a.set_ylim(lo*1e-12, lo*30)
    axs[0].set_ylabel(r"$\Delta^2(k,N)$")
    axs[0].legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"fig_gauge_{name}.png"), dpi=130)
    plt.close(fig)
    return res


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(CASES)
    allres = {}
    for nm in names:
        allres[nm] = run_case(nm, out)
        r = allres[nm]
        print(nm, "closed form vs twin:", r["closed_vs_twin"])
        print("  zetaS/R at N_f (|n|=1, last):", r["zetaS_over_R_at_Nf"][0], r["zetaS_over_R_at_Nf"][-1])
        print("  k2L/3 / R at N_f:", r["k2L3_over_R_at_Nf"][0], r["k2L3_over_R_at_Nf"][-1])
        print("  tau0 drift:", max(r["tau0_drift_last_efold"]), " ud-comoving slopes:", r["zeta_ud_minus_comoving_slope_in_k_over_aH"][:3])
        print("  reader N_f:", r["reader"]["N_f"]["N_phi_over_attractor"], max(r["reader"]["N_f"]["reader_plus_R_over_R"]))
        json.dump(allres, open(os.path.join(out, "th1_check.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
