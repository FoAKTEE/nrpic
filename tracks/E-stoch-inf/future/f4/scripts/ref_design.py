#!/usr/bin/env python3
"""Registered reference run of F4.1 (JOURNAL entries 1 and 3): tests R1-R7 of the linear reference,
the slow-roll offset of the exact formula, the effect of the smoothed kink, the one-point variances over
STOLAS's range and over the boxes of the card plan, the per-shell sampling errors, and the figures.

    python3 ref_design.py OUTDIR [--workers 4]

Writes OUTDIR/ref_design.json, OUTDIR/fig_f4_spectrum.{pdf,png}, OUTDIR/fig_f4_design.{pdf,png}."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f4ref as F  # noqa: E402


def r1_identity():
    """R1: the paper's formula against my matching derivation: in double precision (where both
    cancel at small k) and at 60 digits with mpmath (the algebraic identity)."""
    import mpmath as mp
    k = np.logspace(-3, 2, 2001)
    rel_double = np.abs(F.p_paper(k)/F.p_matching(k) - 1.0)
    mp.mp.dps = 60
    lam = mp.mpf(1700)

    def paper(x):
        x = mp.mpf(x)
        t1 = 9*(lam - 1)**2/x**6*(mp.sin(x) - x*mp.cos(x))**4
        t2 = (3*(lam - 1)/(2*x**3)*((x*x - 1)*mp.sin(2*x) + 2*x*mp.cos(2*x)) + lam)**2
        return t1 + t2

    def matching(x):
        x = mp.mpf(x)
        tau0 = mp.mpf(-1)
        e = mp.exp(-1j*x*tau0)
        u = e*(1 - 1j/(x*tau0))/mp.sqrt(2*x)
        du = -1j*x*u + e*(1j/(x*tau0**2))/mp.sqrt(2*x)
        d = 3*(lam - 1)/(lam*tau0)
        m = mp.matrix([[u, mp.conj(u)], [du, mp.conj(du)]])
        sol = mp.lu_solve(m, mp.matrix([u, du + d*u]))
        return lam**2*abs(sol[0] - sol[1])**2

    kk = [1e-3, 3e-3, 0.0383, 0.1, 0.5, 1.0, 3.1388, 10.0, 30.0, 100.0]
    rel_mp = max(float(abs(paper(x)/matching(x) - 1)) for x in kk)
    return dict(max_rel_double=float(rel_double.max()),
                k_at_max_double=float(k[np.argmax(rel_double)]),
                max_rel_double_k_ge_0p05=float(rel_double[k >= 0.05].max()),
                max_rel_mpmath_60digits=rel_mp, k_mpmath=kk)


def r2_limits():
    small = [1e-3, 1e-2]
    return dict(p_minus1_small={str(x): float(F.p_paper(x) - 1.0) for x in small},
                expansion_minus_0p8_lam_minus1_k2={str(x): float(-0.8*(F.LAM - 1)*x*x) for x in small},
                p_over_lam2_minus1_large={str(x): float(F.p_paper(x)/F.LAM**2 - 1) for x in (30.0, 100.0)},
                three_over_k={str(x): 3.0/x for x in (30.0, 100.0)})


def main():
    out = sys.argv[1]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    res = dict(scenario=dict(H0=F.H0, P_IR=F.P_IR, Lambda=F.LAM, V0=F.V0, A_plus=F.A_P, A_minus=F.A_M,
                             phi0=F.PHI0, phi_i=F.PHI_I, varpi_i=F.VARPI_I, phi_end=F.PHI_END))
    res["R1"] = r1_identity()
    res["R2"] = r2_limits()
    res["R3"] = F.p_paper_extrema()
    res["R3"]["pmax_absolute"] = res["R3"]["pmax"]*F.P_IR
    res["R3"]["pdip_absolute"] = res["R3"]["pdip"]*F.P_IR
    # background (sharp kink) and R6
    ref = F.MSReference(F.Potential("sharp"))
    st, stk = ref.state(ref.n_star), ref.state(ref.n_kink)
    n_late = ref.n_star + 9.0
    res["background"] = dict(dn_kink=ref.n_kink - ref.n_star, h_star=ref.h_star,
                             dphidn_star=ref.dphidn_star, varpi_star=ref.dphidn_star*ref.h_star,
                             eps1_star=float(st["eps1"]), eps2_star=float(st["eps2"]),
                             dphidn_kink=float(stk["dphidn"]), H_kink=float(stk["H"]),
                             k0_code=float(ref.k_of_kappa(1.0)), phi_at_n_late=float(ref.state(n_late)["phi"]),
                             P_IR_at_Nstar=float(st["H"]**2/(8*np.pi**2*st["eps1"])))
    res["R6"] = dict(n0_stolas=float(np.exp(ref.n_kink - ref.n_star)),
                     n_star_pred=float(res["R3"]["kmax"]*np.exp(ref.n_kink - ref.n_star)),
                     n_star_paper=4.47)
    # R5: numerical MS (sharp kink) against the exact formula, frozen (N* + 9)
    kap = np.logspace(np.log10(0.01), np.log10(30.0), 121)
    ks = np.array([ref.k_of_kappa(x) for x in kap])
    p_ms = F.power_many("sharp", 0.0, ks, n_late, workers=workers)/F.P_IR
    p_ex = F.p_paper(kap)
    res["R5"] = dict(kap=kap.tolist(), p_ms=p_ms.tolist(), p_exact=p_ex.tolist(),
                     rel=(p_ms/p_ex - 1).tolist())
    sel = (kap >= 0.25)
    res["R5"]["max_abs_rel_kap_ge_0p25"] = float(np.abs(p_ms/p_ex - 1)[sel].max())
    sel2 = (kap >= 0.1)
    res["R5"]["max_abs_rel_kap_ge_0p1"] = float(np.abs(p_ms/p_ex - 1)[sel2].max())
    # freezing: P at N* + 6.5 and N* + 8.5 against N* + 9 at a few kap
    kf = np.array([1.0, 3.1388, 5.6, 11.2, 22.5])
    ksf = np.array([ref.k_of_kappa(x) for x in kf])
    res["freeze"] = dict(kap=kf.tolist())
    for dn in (5.0, 6.5, 8.5):
        pf = F.power_many("sharp", 0.0, ksf, ref.n_star + dn, workers=workers)
        pl = F.power_many("sharp", 0.0, ksf, n_late, workers=workers)
        res["freeze"][f"rel_at_Nstar_plus_{dn}"] = (pf/pl - 1).tolist()
    # R7: tanh-smoothed kink against the sharp one
    kap7 = np.logspace(np.log10(0.0625), np.log10(22.5), 31)
    ks7 = np.array([ref.k_of_kappa(x) for x in kap7])
    p_sh = F.power_many("sharp", 0.0, ks7, n_late, workers=workers)
    res["R7"] = dict(kap=kap7.tolist())
    for w in (0.005, 0.01, 0.02):
        pw = F.power_many("tanh", w*0.0545357, ks7, n_late, workers=workers)
        res["R7"][f"w{w}"] = (pw/p_sh - 1).tolist()
    # R4 and the card design: one-point variances
    k0n = res["R6"]["n0_stolas"]
    r4 = dict(continuum_0p0625_4=float(np.sqrt(F.sigma2_continuum(0.0625, 4.0))),
              continuum_stolas_n1_n32=float(np.sqrt(F.sigma2_continuum(1.0/k0n, 32.0/k0n))),
              continuum_stolas_n1_n55=float(np.sqrt(F.sigma2_continuum(1.0/k0n, 32*np.sqrt(3)/k0n))),
              lattice_sphere32=float(np.sqrt(F.sigma2_lattice(F.lattice_modes(64, "sphere"), k0n))),
              lattice_cube64=float(np.sqrt(F.sigma2_lattice(F.lattice_modes(64, "cube"), k0n))))
    from scipy.optimize import brentq
    r4["kmax_for_0p095_from_n1"] = float(brentq(
        lambda x: np.sqrt(F.sigma2_continuum(1.0/k0n, x)) - 0.095, 2.0, 500.0))
    r4["kmax_for_0p095_from_0p0625"] = float(brentq(
        lambda x: np.sqrt(F.sigma2_continuum(0.0625, x)) - 0.095, 2.0, 500.0))
    # boxes of the plan: |n| <= nmax sphere, kap = |n|/k0 in fundamentals
    boxes = {"S32 (k0 = 1.4242, |n| <= 8)": (k0n, 8), "S64 (|n| <= 16)": (k0n, 16),
             "S128 (|n| <= 32, STOLAS sphere)": (k0n, 32), "R256 (k0 = 16, |n| <= 64)": (16.0, 64),
             "R32 (k0 = 16, |n| <= 8)": (16.0, 8)}
    r4["boxes"] = {}
    for name, (k0b, nm) in boxes.items():
        q = F.lattice_modes(2*nm + 2, "sphere", nmax=nm)
        s2 = F.sigma2_lattice(q, k0b)
        # one realisation: sigma^2 = sum over hemisphere modes of 2 c_n |alpha_n|^2 with c_n = P/(4 pi |n|^3)
        # per lattice vector; Var |alpha|^2 = 1, so Var sigma^2 = sum_hemi 4 c_n^2 = 2 sum_all c_n^2
        cn = F.P_IR*F.p_paper(q/k0b)/(4.0*np.pi*q**3)
        sd_rel_sigma = 0.5*np.sqrt(2.0*np.sum(cn**2))/s2
        u, c = F.hemisphere_count(nm*nm)
        half = u <= (nm*nm)//4
        r4["boxes"][name] = dict(sigma_lin_lattice=float(np.sqrt(s2)), kap_min=1.0/k0b, kap_max=nm/k0b,
                                 sampling_sd_rel_sigma_one_seed=float(sd_rel_sigma),
                                 wmean_se_kmaxhalf_S1=float(1/np.sqrt(c[half].sum())),
                                 wmean_se_kmaxhalf_S4=float(1/np.sqrt(4*c[half].sum())),
                                 modes_kmaxhalf=int(c[half].sum()))
    res["R4"] = r4
    # sampling per shell: hemisphere counts M_n
    samp = {}
    for nx, nmax2 in ((32, 64), (64, 256), (128, 1024), (256, 4096)):
        u, c = F.hemisphere_count(nmax2)
        samp[str(nx)] = dict(n2=u.tolist(), M=c.tolist(),
                             tol_S1_kmaxhalf=float((0.01 + 3/np.sqrt(c[u <= nmax2//4])).max()),
                             tol_S4_median=float(np.median(0.01 + 3/np.sqrt(4*c))),
                             nshell=int(u.size), nmode=int(c.sum()))
    res["sampling"] = samp
    res["wall_s"] = time.time() - t0
    with open(os.path.join(out, "ref_design.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    figures(res, out)
    print(json.dumps({k: res[k] for k in ("R1", "R2", "R3", "R6", "background")}, indent=1))
    print(json.dumps(res["R4"], indent=1))
    print("R5 max |rel| kap>=0.25:", res["R5"]["max_abs_rel_kap_ge_0p25"], "kap>=0.1:",
          res["R5"]["max_abs_rel_kap_ge_0p1"])
    print("freeze", json.dumps(res["freeze"]))
    print("R7", {k: (min(v), max(v)) for k, v in res["R7"].items() if k != "kap"})


def figures(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    # spectrum figure
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 6.2))
    ax1 = fig.add_axes([0.10, 0.50, 0.86, 0.47])
    axb = fig.add_axes([0.10, 0.385, 0.86, 0.10])
    ax2 = fig.add_axes([0.10, 0.075, 0.86, 0.28])
    k = np.logspace(-2, np.log10(30), 2000)
    ax1.loglog(k, F.P_IR*F.p_paper(k), color=fs.PAL["blue"], label="exact formula (2405.10692 L748-754)")
    r5 = res["R5"]
    ax1.loglog(r5["kap"], F.P_IR*np.array(r5["p_ms"]), "o", ms=3, color=fs.PAL["red"],
               label="Mukhanov-Sasaki, real background, sharp kink (f4ref)")
    k0n = res["R6"]["n0_stolas"]
    bands = [("box R, 256^3: 0.0625-4 $k_0$", 0.0625, 4.0, fs.PAL["green"]),
             ("box S, 128^3 (STOLAS |n| <= 32): 0.70-22.5 $k_0$", 1/k0n, 32/k0n, fs.PAL["yellow"]),
             ("box S, 32^3: 0.70-5.6 $k_0$", 1/k0n, 8/k0n, fs.PAL["orange"])]
    for i, (lab, a, b, c) in enumerate(bands):
        y = 2.0 - i
        axb.plot([a, b], [y, y], color=c, lw=3, solid_capstyle="butt")
        axb.text(a/1.08, y, lab, va="center", ha="right", fontsize=7)
    axb.set_xscale("log")
    axb.set_xlim(1e-2, 30)
    axb.set_ylim(-0.6, 2.6)
    axb.set_yticks([])
    axb.set_xticklabels([])
    ax1.axvline(res["R3"]["kmax"], **fs.MASK_LINE)
    ax1.axvline(res["R3"]["kdip"], **fs.MASK_LINE)
    ax1.set_ylabel(r"$\mathcal{P}_\zeta$")
    ax1.set_xlim(1e-2, 30)
    ax1.set_ylim(1e-13, 2e-2)
    ax1.legend(loc="upper left", frameon=False)
    ax1.set_xticklabels([])
    rel = np.array(r5["rel"])
    ax2.semilogx(r5["kap"], rel, color=fs.PAL["red"], label="MS (real background)/exact - 1")
    r7 = res["R7"]
    for w, c in ((0.005, fs.PAL["green"]), (0.01, fs.PAL["orange"]), (0.02, fs.PAL["yellow"])):
        ax2.semilogx(r7["kap"], r7[f"w{w}"], color=c, ls="--", label=f"tanh kink, w = {w}: / sharp - 1")
    ax2.axhline(0.0, **fs.THIN)
    ax2.set_ylim(-0.03, 0.06)
    ax2.set_xlim(1e-2, 30)
    ax2.set_xlabel(r"$k/k_0$")
    ax2.set_ylabel("relative difference")
    ax2.legend(loc="upper right", frameon=False, ncol=2, fontsize=8)
    fs.save(fig, os.path.join(out, "fig_f4_spectrum"))
    plt.close(fig)
    # design figure: cumulative variance and sampling tolerance
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 3.2))
    ax1 = fig.add_axes([0.08, 0.15, 0.40, 0.80])
    ax2 = fig.add_axes([0.57, 0.15, 0.40, 0.80])
    km = np.logspace(np.log10(1.0/k0n) + 0.01, np.log10(60), 80)
    sig = [np.sqrt(F.sigma2_continuum(1.0/k0n, x, n=20001)) for x in km]
    ax1.semilogx(km, sig, color=fs.PAL["blue"], label=r"$\sigma_{\rm lin}$ from $n = 1$ ($0.70\,k_0$)")
    ax1.axhline(0.095, **fs.GUIDE)
    ax1.text(1.0, 0.097, "STOLAS 0.095 (L760)", fontsize=8)
    r4 = res["R4"]
    ax1.plot([32/k0n], [r4["lattice_sphere32"]], "s", color=fs.PAL["red"], label="lattice sum, |n| <= 32")
    ax1.plot([32*np.sqrt(3)/k0n], [r4["lattice_cube64"]], "^", color=fs.PAL["orange"],
             label="lattice sum, all of 64^3")
    ax1.set_xlabel(r"$k_{\max}/k_0$")
    ax1.set_ylabel(r"$\sigma_\zeta$ (linear)")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    s = res["sampling"]["256"]
    q = np.sqrt(np.array(s["n2"], float))
    m = np.array(s["M"], float)
    for S, c in ((1, fs.PAL["red"]), (4, fs.PAL["blue"])):
        ax2.loglog(q, 0.01 + 3/np.sqrt(S*m), ".", ms=1.5, color=c,
                   label=f"0.01 + 3/sqrt(S M_n), S = {S}")
    for nm, lab in ((8, "32^3"), (16, "64^3"), (32, "128^3"), (64, "256^3")):
        ax2.axvline(nm, **fs.MASK_LINE)
        ax2.text(nm*0.97, 2.2, lab, rotation=90, ha="right", va="top", fontsize=8)
    ax2.axhline(0.01, **fs.GUIDE)
    ax2.set_ylim(5e-3, 3)
    ax2.set_xlabel(r"$|n|$ (same shells on every mesh; nmax = N/4 marked)")
    ax2.set_ylabel("per-shell tolerance of F4-a")
    ax2.legend(loc="lower left", frameon=False, fontsize=8)
    fs.save(fig, os.path.join(out, "fig_f4_design"))
    plt.close(fig)


if __name__ == "__main__":
    main()
