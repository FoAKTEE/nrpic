#!/usr/bin/env python3
"""Read the extracted members of the 2604.03628 data package for Track E (kb lead batch 69).

Reads ONLY text tables extracted by zenodo_archive.py into kb-data/raw/zenodo_19387301/members/ (nothing in
the package is executed or imported; np.loadtxt on plain numbers). Rows: Case I (Pot_Scan_Case_I '-3.',
data/caseI/-3.) and the large-NG model (Pot_Scan_Case_I_etaIII=-5 '-3', data/caseI_etaIII=-5/-3), i.e. the
tree-level peak 1e-3 (the file prefix is log10 of it, as the notebook's legend and liste show).

Outputs into --out: read_package.json and fig_package.{png,pdf}:
  - tree-level P_zeta (spectrum.txt: k/k_ref, P): peak height and position (log-parabola on the three
    samples around the maximum, as the notebook's peak_k_from_discrete, written here independently);
  - background: eps = phi_N^2/2 and eta_H = eps - phi_NN/phi_N from PhiP.txt (central differences); the
    anchor (first row of Phi.txt/PhiP.txt), V at the anchor (potential.txt holds log10 phi, log10 V), and a
    fit of the four-stage tanh template of Track E (levels 0, 8, -5, 0 and free levels; one width per join);
  - the lattice P_zeta at the last time: spectraN.dat column 3 times modes^3/(2 pi^2), k axis aligned as the
    notebook does (ratio of the peaks of the 1e-4 run, lattice over tree level);
  - the inflation-era tensor spectrum of the large-NG run: Omega = [(k/a)^2 P_h + P_h'] k^3/(2 pi^2)/(12 H^2)
    at the last time (a, H from sf.dat), the notebook's post-reheating formula applied to the inflation-era
    files, values at three wave numbers;
  - Track E's tree-level spectra (results.json of run E-20261202-185017-0407700): ratio to the package's.
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROWS = {
    "caseI": {"scan": "Pot_Scan_Case_I/-3._", "scan4": "Pot_Scan_Case_I/-4._",
              "run": "data/caseI/-3./results/", "run4": "data/caseI/-4./results/",
              "levels": [0.0, 3.5, -0.5], "E": "caseI"},
    "largeNG": {"scan": "Pot_Scan_Case_I_etaIII=-5/-3_", "scan4": "Pot_Scan_Case_I_etaIII=-5/-4_",
                "run": "data/caseI_etaIII=-5/-3/results/", "run4": "data/caseI_etaIII=-5/-4/results/",
                "levels": [0.0, 8.0, -5.0, 0.0], "E": "largeNG"},
}


def peak_logparabola(k, y):
    k = np.asarray(k, float)
    y = np.asarray(y, float)
    m = np.isfinite(k) & np.isfinite(y) & (k > 0) & (y > 0)
    k, y = k[m], y[m]
    i = int(np.argmax(y))
    if i == 0 or i == k.size - 1:
        return float(k[i]), float(y[i])
    x3, y3 = np.log(k[i - 1:i + 2]), np.log(y[i - 1:i + 2])
    a, b, c = np.polyfit(x3, y3, 2)
    if not np.isfinite(a) or a >= 0:
        return float(k[i]), float(y[i])
    xp = -b / (2 * a)
    if xp < x3[0] or xp > x3[2]:
        return float(k[i]), float(y[i])
    return float(np.exp(xp)), float(np.exp(a * xp * xp + b * xp + c))


def blocks(arr, n):
    return [arr[j:j + n, 2] for j in range(0, arr.shape[0], n)]


def template(N, levels, joins, widths):
    eta = np.full_like(N, levels[0])
    for j in range(len(joins)):
        eta += 0.5 * (levels[j + 1] - levels[j]) * (1 + np.tanh((N - joins[j]) / widths[j]))
    return eta


def fit_template(N, eta, levels0, free_levels):
    nj = len(levels0) - 1
    # first guesses: crossings of the half levels
    j0 = []
    for j in range(nj):
        half = 0.5 * (levels0[j] + levels0[j + 1])
        s = np.sign(levels0[j + 1] - levels0[j])
        idx = np.where(s * (eta - half) > 0)[0]
        idx = idx[idx > (np.searchsorted(N, j0[-1]) if j0 else 0)]
        j0.append(float(N[idx[0]]) if idx.size else float(N[len(N) // 2]))
    p0 = list(j0) + [0.2] * nj + (list(levels0) if free_levels else [])

    def unpack(p):
        joins, widths = p[:nj], np.abs(p[nj:2 * nj])
        lev = p[2 * nj:] if free_levels else levels0
        return lev, joins, widths

    def res(p):
        lev, joins, widths = unpack(p)
        return template(N, lev, joins, widths) - eta

    sel_lo, sel_hi = j0[0] - 3.0, j0[-1] + 3.0
    msk = (N > sel_lo) & (N < sel_hi)
    Nf, ef = N[msk], eta[msk]

    def resf(p):
        lev, joins, widths = unpack(p)
        return template(Nf, lev, joins, widths) - ef

    r = least_squares(resf, p0, x_scale="jac")
    lev, joins, widths = unpack(r.x)
    rms = float(np.sqrt(np.mean(r.fun ** 2)))
    return {"levels": [float(x) for x in lev], "joins": [float(x) for x in joins],
            "widths": [float(x) for x in widths], "rms": rms, "max_abs": float(np.max(np.abs(r.fun))),
            "window": [float(sel_lo), float(sel_hi)]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--members", required=True)
    p.add_argument("--erun", required=True, help="Track E run directory with results.json")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    M = a.members.rstrip("/") + "/"
    E = json.load(open(os.path.join(a.erun, "results.json")))
    out = {"members": M, "erun": a.erun, "rows": {}}
    figdata = {}
    for row, R in ROWS.items():
        o = {}
        sp = np.loadtxt(M + R["scan"] + "spectrum.txt")
        kp, pp = peak_logparabola(sp[:, 0], sp[:, 1])
        o["tree"] = {"file": R["scan"] + "spectrum.txt", "k_over_kref_range": [float(sp[0, 0]), float(sp[-1, 0])],
                     "n": int(sp.shape[0]), "peak_k_over_kref": kp, "peak_P": pp,
                     "argmax_k": float(sp[np.argmax(sp[:, 1]), 0]), "argmax_P": float(sp[:, 1].max())}
        # background
        ph = np.loadtxt(M + R["scan"] + "Phi.txt")
        pn = np.loadtxt(M + R["scan"] + "PhiP.txt")
        HN = np.loadtxt(M + R["scan"] + "H(N).txt")
        pot = np.loadtxt(M + R["scan"] + "potential.txt")
        N = pn[:, 0]
        phiN = pn[:, 1]
        eps = 0.5 * phiN ** 2
        phiNN = np.gradient(phiN, N)
        eta = eps - phiNN / phiN
        # anchor and potential at it
        phi_pot = 10 ** pot[:, 0]
        V_pot = 10 ** pot[:, 1]
        order = np.argsort(phi_pot)
        V_at_anchor = float(np.interp(ph[0, 1], phi_pot[order], V_pot[order]))
        # eta from H(N): eta_H = -(H_N^2 + H H_NN)/(2 H H_N)
        Hn = HN[:, 1]
        HN1 = np.gradient(Hn, HN[:, 0])
        HN2 = np.gradient(HN1, HN[:, 0])
        etaH = -(HN1 ** 2 + Hn * HN2) / (2 * Hn * HN1)
        o["background"] = {
            "Phi_N_range": [float(ph[0, 0]), float(ph[-1, 0])], "dN_Phi": float(ph[1, 0] - ph[0, 0]),
            "anchor": {"N": float(ph[0, 0]), "phi": float(ph[0, 1]), "phi_N": float(pn[0, 1]),
                       "eps": float(0.5 * pn[0, 1] ** 2), "V_from_potential_txt": V_at_anchor,
                       "H_from_HN_txt_first_row": float(HN[0, 1]), "HN_first_N": float(HN[0, 0])},
            "HN_N_range": [float(HN[0, 0]), float(HN[-1, 0])],
            "eta_max": float(eta.max()), "N_eta_max": float(N[np.argmax(eta)]),
            "eta_min": float(eta.min()), "N_eta_min": float(N[np.argmin(eta)]),
            "potential_rows": int(pot.shape[0]),
        }
        # offset between the H(N) clock and the Phi clock from the phi value: H^2 = V/(3 - eps)
        H_anchor = float(np.sqrt(V_at_anchor / (3 - 0.5 * pn[0, 1] ** 2)))
        o["background"]["anchor"]["H_from_V_and_eps"] = H_anchor
        # template fits
        o["fit_fixed_levels"] = fit_template(N, eta, R["levels"], free_levels=False)
        o["fit_free_levels"] = fit_template(N, eta, R["levels"], free_levels=True)
        Nin = o["fit_fixed_levels"]["joins"][0]
        o["background"]["N_in_from_fit"] = Nin
        o["background"]["anchor_to_N_in_efolds"] = Nin - float(ph[0, 0])
        o["background"]["phi_at_N_in"] = float(np.interp(Nin, ph[:, 0], ph[:, 1]))
        # lattice run
        info = open(M + R["run"] + "info.dat").read()
        o["lattice_info"] = [ln.strip() for ln in info.splitlines() if "=" in ln]
        modes = np.loadtxt(M + R["run"] + "modes.dat")
        sN = np.loadtxt(M + R["run"] + "spectraN.dat")
        Pl = blocks(sN, len(modes))[-1] * modes ** 3 / (2 * np.pi ** 2)
        modes4 = np.loadtxt(M + R["run4"] + "modes.dat")
        sN4 = np.loadtxt(M + R["run4"] + "spectraN.dat")
        Pl4 = blocks(sN4, len(modes4))[-1] * modes4 ** 3 / (2 * np.pi ** 2)
        sp4 = np.loadtxt(M + R["scan4"] + "spectrum.txt")
        kref = peak_logparabola(modes4, Pl4)[0] / peak_logparabola(sp4[:, 0], sp4[:, 1])[0]
        kl, plp = peak_logparabola(modes[1:-1] / kref, Pl[1:-1])
        o["lattice_Pzeta"] = {"kref_in_modes_units": kref, "k_over_kref_range": [float(modes[1] / kref), float(modes[-2] / kref)],
                              "peak_k_over_kref": kl, "peak_P": plp, "n_bins": int(len(modes))}
        # unit check: k_ref from the background and the box. The H(N) clock is the Phi clock shifted so that
        # its N = 0 is the anchor (checked: H(0) = sqrt(V/(3 - eps)) at the anchor, stored above).
        o["lattice_Pzeta"]["modes_first_bins"] = [float(x) for x in modes[:4]]
        kv = dict(ln.split("=", 1) for ln in o["lattice_info"] if ln.count("=") == 1)
        Lbox, mB, f0 = float(kv["L"]), float(kv["rescale_B"]), float(kv["f0"])
        N_start = float(np.interp(-f0, -ph[:, 1], ph[:, 0]))  # phi decreases with N
        H_in = float(np.interp(Nin - ph[0, 0], HN[:, 0], HN[:, 1]))
        kref_phys = float(np.exp(Nin - N_start) * H_in)
        kIR = 2 * np.pi * mB / Lbox
        o["lattice_Pzeta"]["units"] = {
            "N_start_lattice_in_Phi_clock": N_start, "N_in_minus_N_start": Nin - N_start, "H_in": H_in,
            "kref_physical_planck_a1_at_start": kref_phys, "kref_notebook_alignment": kref,
            "notebook_over_physical": kref / kref_phys, "k_IR_planck": kIR,
            "k_IR_over_kref_physical": kIR / kref_phys, "k_IR_over_kref_notebook": kIR / kref,
            "k_nyquist_axis_over_kref_physical": 256 * kIR / kref_phys,
            "k_last_bin_over_kref_physical": float(modes[-1] / kref_phys),
            "first_bin_over_kIR": float(modes[1] / kIR)}
        # E's tree-level spectrum against the package's
        e = E[R["E"]]
        ek, eP = np.array(e["spectrum"]["kappa"]), np.array(e["spectrum"]["P"])
        Ppk = np.exp(np.interp(np.log(ek), np.log(sp[:, 0]), np.log(sp[:, 1])))
        ratio = eP / Ppk
        band = (ek >= 0.3 * kp) & (ek <= 3 * kp)
        o["trackE"] = {"E_peak_k": e["peak"]["k_over_kref"], "E_peak_P": e["peak"]["pmax"],
                       "E_width": e.get("w"), "peak_k_ratio_E_over_pkg": e["peak"]["k_over_kref"] / kp,
                       "ratio_band_0.3_3_kpeak": [float(ratio[band].min()), float(ratio[band].max())],
                       "ratio_all_E_range": [float(ratio.min()), float(ratio.max())],
                       "E_kappa_range": [float(ek[0]), float(ek[-1])]}
        figdata[row] = dict(sp=sp, ek=ek, eP=eP, ratio=ratio, N=N, eta=eta, fit=o["fit_fixed_levels"],
                            levels=R["levels"], kref=kref, modes=modes, Pl=Pl, E=e, HN=HN, etaH=etaH)
        out["rows"][row] = o

    # inflation-era tensor spectrum, large NG -3
    R = ROWS["largeNG"]
    modes = figdata["largeNG"]["modes"]
    kref = figdata["largeNG"]["kref"]
    sf = np.loadtxt(M + R["run"] + "sf.dat")
    gw = np.loadtxt(M + R["run"] + "spectraGW.dat")
    gwd = np.loadtxt(M + R["run"] + "spectraGWdot.dat")
    Ph = blocks(gw, len(modes))[-1]
    Phd = blocks(gwd, len(modes))[-1]
    aend, Hend = sf[-1, 1], sf[-1, 2]
    grad = (modes / aend) ** 2 * Ph * modes ** 3 / (2 * np.pi ** 2) / (12 * Hend ** 2)
    vel = Phd * modes ** 3 / (2 * np.pi ** 2) / (12 * Hend ** 2)
    Om = grad + vel
    x = modes / kref
    kpk, Opk = peak_logparabola(x[1:-1], Om[1:-1])
    picks = {}
    for kk in (0.5, 2.0, 5.0, 10.0):
        picks[str(kk)] = {"Omega": float(np.exp(np.interp(np.log(kk), np.log(x[1:]), np.log(np.maximum(Om[1:], 1e-300))))),
                          "grad_part": float(np.exp(np.interp(np.log(kk), np.log(x[1:]), np.log(np.maximum(grad[1:], 1e-300))))),
                          "vel_part": float(np.exp(np.interp(np.log(kk), np.log(x[1:]), np.log(np.maximum(vel[1:], 1e-300))))),
                          "P_h_k3": float(np.exp(np.interp(np.log(kk), np.log(x[1:]), np.log(np.maximum((Ph * modes ** 3 / (2 * np.pi ** 2))[1:], 1e-300)))))}
    out["inflation_tensor_largeNG"] = {"files": [R["run"] + f for f in ("spectraGW.dat", "spectraGWdot.dat", "sf.dat")],
                                       "a_end": float(aend), "H_end": float(Hend), "t_end": float(sf[-1, 0]),
                                       "n_times": len(blocks(gw, len(modes))),
                                       "peak_k_over_kref": kpk, "peak_Omega": Opk,
                                       "at": picks, "k_over_kref_max": float(x[-1]),
                                       "nonzero_bins": int(np.count_nonzero(Ph))}
    # post-reheating Omega_GW (lattice and analytic, both rows) for the record
    for row, R in ROWS.items():
        modes_r = figdata[row]["modes"]
        sfp = np.loadtxt(M + R["run"] + "post_inflation/sf.dat") if os.path.exists(M + R["run"] + "post_inflation/sf.dat") else None
        og = np.loadtxt(M + R["scan"] + "Omega_GW.txt")
        kk, oo = peak_logparabola(og[:, 0], og[:, 1])
        out["rows"][row]["Omega_GW_analytic"] = {"file": R["scan"] + "Omega_GW.txt", "peak_k_over_kref": kk,
                                                 "peak_value_file": oo, "peak_today_x2.4e-5": 2.4e-5 * oo}
    json.dump(out, open(os.path.join(a.out, "read_package.json"), "w"), indent=1)

    # figure
    figstyle.use_style()
    C = figstyle.PAL
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 5.6))
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.09, top=0.97, wspace=0.28, hspace=0.30)
    ax = axs[0, 0]
    for row, col in (("caseI", C["blue"]), ("largeNG", C["red"])):
        d = figdata[row]
        ax.loglog(d["sp"][:, 0], d["sp"][:, 1], color=col, lw=1.2, label=f"{row}: package tree level")
        ax.loglog(d["ek"], d["eP"], color=col, lw=1.0, ls="--", label=f"{row}: Track E")
        ax.loglog(d["modes"][1:-1] / d["kref"], d["Pl"][1:-1], color=col, lw=0.8, ls=":", label=f"{row}: package lattice")
    ax.set_xlim(0.03, 120)
    ax.set_ylim(1e-10, 1e-2)
    ax.set_xlabel(r"$k/k_{\rm ref}$")
    ax.set_ylabel(r"$\mathcal{P}_\zeta$")
    ax.legend(fontsize=6.5, loc="lower center", frameon=False)
    ax = axs[0, 1]
    for row, col in (("caseI", C["blue"]), ("largeNG", C["red"])):
        d = figdata[row]
        ax.semilogx(d["ek"], d["ratio"], color=col, lw=1.2, label=row)
    ax.axhline(1, color="k", lw=0.6)
    ax.set_xlabel(r"$k/k_{\rm ref}$")
    ax.set_ylabel(r"Track E / package (tree level)")
    ax.legend(fontsize=7, frameon=False)
    ax = axs[1, 0]
    for row, col in (("caseI", C["blue"]), ("largeNG", C["red"])):
        d = figdata[row]
        Nin = d["fit"]["joins"][0]
        sel = (d["N"] > Nin - 1.5) & (d["N"] < Nin + 3.5)
        ax.plot(d["N"][sel] - Nin, d["eta"][sel], color=col, lw=1.2, label=f"{row}: package")
        ax.plot(d["N"][sel] - Nin, template(d["N"][sel], d["levels"], d["fit"]["joins"], d["fit"]["widths"]),
                color=col, lw=0.8, ls=":", label=f"{row}: tanh fit")
    dE = figdata["largeNG"]["E"]
    w = dE.get("w")
    dn = dE.get("delta_n")
    if w and dn:
        NN = np.linspace(-1.5, 3.5, 600)
        ax.plot(NN, template(NN, [0, 8, -5, 0], [0, dn, dn + 1], [w, w, w]), color=C["yellow"], lw=1.0, ls="--",
                label=f"Track E large NG, w = {w:.4f}")
    ax.set_xlabel(r"$N - N_{\rm in}$")
    ax.set_ylabel(r"$\eta_H$")
    ax.legend(fontsize=6.5, frameon=False)
    ax = axs[1, 1]
    ax.loglog(x[1:], Om[1:], color=C["red"], lw=1.2, label="grad + velocity")
    ax.loglog(x[1:], grad[1:], color=C["blue"], lw=0.8, ls="--", label="gradient part")
    ax.loglog(x[1:], vel[1:], color=C["green"], lw=0.8, ls=":", label="velocity part")
    ax.set_xlim(0.1, 20)
    ax.set_ylim(1e-25, 1e-15)
    ax.set_xlabel(r"$k/k_{\rm ref}$")
    ax.set_ylabel(r"$\Omega_{\rm GW}$, inflation era (large NG, $10^{-3}$)")
    ax.legend(fontsize=7, frameon=False)
    figstyle.save(fig, os.path.join(a.out, "fig_package"))
    print(json.dumps(out, indent=1)[:200])


if __name__ == "__main__":
    main()
