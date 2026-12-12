#!/usr/bin/env python3
"""Tests F3 and F4 of source item C1: a plane wave of zeta against the linear table.

    f3_analyse.py OUT TABLE LABEL=RUNDIR [LABEL=RUNDIR ...]

RUNDIR holds the table outputs along x of the deck f3_wave.athinput (tab/<base>.mhd_w.*,
.z4c.*, .con.*) and the history files. Per output time and run: the Fourier amplitudes
along x (cosine and sine about x = 0, harmonics 1 to 8, cells weighted with their width,
so refined stretches are handled) of
    delta = rho/<rho> - 1,  rho = dens + press/(gamma - 1),
    phi   = -(1/2) ln chi,
    A     = alpha/<alpha> - 1,
    H     = the Hamiltonian constraint (and its mean),
divided by zeta = 1e-3, against the columns of TABLE (x = k/(aH), a, t, delta, phi, A, ..)
at t. Writes OUT/f3.json, OUT/f3.png and prints the numbers of the predictions.
"""
import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hst  # noqa: E402

ZETA = 1.0e-3
LAM = 2.0*math.pi/0.05
K = 0.05
GM1 = 1.0/3.0


def read_tab(path):
    with open(path) as f:
        l1 = f.readline()
        l2 = f.readline()
    t = float(l1.split("time=")[1].split()[0])
    names = l2.replace("#", " ").split()
    a = np.loadtxt(path, ndmin=2)
    d = {n: a[:, i] for i, n in enumerate(names)}
    # cell widths: uniform within a MeshBlock
    x, gid = d["x1v"], d["gid"]
    w = np.empty_like(x)
    for g in np.unique(gid):
        s = gid == g
        xs = np.sort(x[s])
        w[s] = xs[1] - xs[0]
    d["w"] = w
    return t, d


def amps(x, w, f, nh=8):
    mean = np.sum(w*f)/np.sum(w)
    g = f - mean
    c = [2.0*np.sum(w*g*np.cos(m*K*x))/np.sum(w) for m in range(1, nh + 1)]
    s = [2.0*np.sum(w*g*np.sin(m*K*x))/np.sum(w) for m in range(1, nh + 1)]
    return mean, np.array(c), np.array(s)


def one(run):
    r = {k: [] for k in ("t", "delta", "delta_s", "phi", "A", "dh", "ph", "H_mean", "H_c1",
                         "H_rms_inh", "rho_mean", "ncell", "a_code")}
    fw = sorted(glob.glob(os.path.join(run, "tab", "*.mhd_w.*.tab")))
    fz = sorted(glob.glob(os.path.join(run, "tab", "*.z4c.*.tab")))
    fc = sorted(glob.glob(os.path.join(run, "tab", "*.con.*.tab")))
    for a, b, c in zip(fw, fz, fc):
        t, w = read_tab(a)
        _, z = read_tab(b)
        _, q = read_tab(c)
        x, wt = w["x1v"], w["w"]
        rho = w["dens"] + w["press"]/GM1
        m, cc, ss = amps(x, wt, rho)
        r["t"].append(t)
        r["rho_mean"].append(m)
        r["delta"].append(cc[0]/m/ZETA)
        r["delta_s"].append(ss[0]/m/ZETA)
        r["dh"].append(np.sqrt(np.sum(cc[1:]**2 + ss[1:]**2))/m/ZETA)
        cm, _, _ = amps(z["x1v"], z["w"], z["z4c_chi"])
        r["a_code"].append(1.0/math.sqrt(cm))
        _, pc, ps = amps(z["x1v"], z["w"], -0.5*np.log(z["z4c_chi"]))
        r["phi"].append(pc[0]/ZETA)
        r["ph"].append(np.sqrt(np.sum(pc[1:]**2 + ps[1:]**2))/ZETA)
        am, ac, _ = amps(z["x1v"], z["w"], z["z4c_alpha"])
        r["A"].append(ac[0]/am/ZETA)
        hm, hc, hs = amps(q["x1v"], q["w"], q["con_H"])
        r["H_mean"].append(hm)
        r["H_c1"].append(hc[0])
        r["H_rms_inh"].append(math.sqrt(np.sum(q["w"]*(q["con_H"] - hm)**2)/np.sum(q["w"])))
        r["ncell"].append(len(x))
    r = {k: np.array(v) for k, v in r.items()}
    z = hst.read(hst.find(run, "z4c"))
    r["hst_t"] = z["time"]
    r["hst_H"] = np.sqrt(np.abs(z["H-norm2"])/z["Volume"])
    r["hst_M"] = np.sqrt(np.abs(z["M-norm2"])/z["Volume"])
    return r


def main():
    out, table = sys.argv[1], sys.argv[2]
    runs = [a.split("=", 1) for a in sys.argv[3:]]
    os.makedirs(out, exist_ok=True)
    tb = np.loadtxt(table)
    res, rs = {}, {}
    for lab, run in runs:
        r = one(run)
        rs[lab] = r
        t = r["t"]
        xx = K*(1.0 + t)
        dt_ = np.interp(t, tb[:, 2], tb[:, 3])
        pt_ = np.interp(t, tb[:, 2], tb[:, 4])
        at_ = np.interp(t, tb[:, 2], tb[:, 5])
        r["x"], r["delta_tab"], r["phi_tab"], r["A_tab"] = xx, dt_, pt_, at_
        rel = r["delta"]/dt_ - 1.0
        # the same against the table at the code's own scale factor a = <chi>^(-1/2): this takes
        # out the error of the background's time integration (the lapse lags the exact a = 1 + t)
        xa = K*r["a_code"]
        da_ = np.interp(r["a_code"], tb[:, 1], tb[:, 3])
        pa_ = np.interp(r["a_code"], tb[:, 1], tb[:, 4])
        r["xa"], r["delta_tab_a"], r["phi_tab_a"] = xa, da_, pa_
        rela = r["delta"]/da_ - 1.0
        s = {"records": int(len(t)), "t_end": float(t[-1]), "x_end": float(xx[-1]),
             "cells_along_x": int(r["ncell"][0])}
        for lo, hi in ((0.05, 0.3), (0.3, 1.0), (1.0, 3.0), (3.0, 6.1), (0.1, 6.1)):
            sel = (xx >= lo) & (xx <= hi)
            if np.any(sel):
                s["delta_rel_max_%g_%g" % (lo, hi)] = float(np.max(np.abs(rel[sel])))
                s["phi_absdiff_max_%g_%g" % (lo, hi)] = float(np.max(np.abs(r["phi"][sel] - pt_[sel])))
                s["A_absdiff_max_%g_%g" % (lo, hi)] = float(np.max(np.abs(r["A"][sel] - at_[sel])))
        for lo, hi in ((0.05, 0.3), (0.3, 1.0), (1.0, 3.0), (3.0, 6.1), (0.1, 6.1)):
            sel = (xa >= lo) & (xa <= hi)
            if np.any(sel):
                s["at_code_a_delta_rel_max_%g_%g" % (lo, hi)] = float(np.max(np.abs(rela[sel])))
                s["at_code_a_phi_absdiff_max_%g_%g" % (lo, hi)] = float(np.max(np.abs(r["phi"][sel] - pa_[sel])))
        s["a_code_over_1_plus_t_end"] = float(r["a_code"][-1]/(1.0 + t[-1]))
        s["delta_start"] = float(r["delta"][0])
        s["delta_tab_start"] = float(dt_[0])
        s["delta_end"] = float(r["delta"][-1])
        s["delta_tab_end"] = float(dt_[-1])
        s["sine_over_cosine_max"] = float(np.max(np.abs(r["delta_s"]/r["delta"])))
        s["higher_harmonics_over_fundamental_max"] = float(np.max(r["dh"]/np.abs(r["delta"])))
        i3 = int(np.argmin(np.abs(xx - 0.3)))
        s["x_near_0.3"] = float(xx[i3])
        s["phi_rel_change_near_0.3"] = float(r["phi"][i3]/r["phi"][0] - 1.0)
        s["phi_tab_rel_change_near_0.3"] = float(pt_[i3]/pt_[0] - 1.0)
        s["phi_start"] = float(r["phi"][0])
        s["hst_H_rms_cycle0"] = float(r["hst_H"][0])
        s["hst_M_rms_cycle0"] = float(r["hst_M"][0])
        s["hst_H_rms_max"] = float(np.max(r["hst_H"]))
        s["hst_H_rms_end"] = float(r["hst_H"][-1])
        s["H_rms_inhomogeneous_cycle0"] = float(r["H_rms_inh"][0])
        s["H_rms_inhomogeneous_max"] = float(np.max(r["H_rms_inh"]))
        s["H_mean_maxabs"] = float(np.max(np.abs(r["H_mean"])))
        res[lab] = s
        print(lab)
        for k in sorted(s):
            print("   %-42s %.6e" % (k, s[k]))
    labs = [l for l, _ in runs]
    if len(labs) > 1:
        a = rs[labs[0]]
        for lab in labs[1:]:
            b = rs[lab]
            n = min(len(a["t"]), len(b["t"]))
            d = {"delta_diff_over_delta_max": float(np.max(np.abs(b["delta"][:n]/a["delta"][:n] - 1.0))),
                 "phi_diff_max": float(np.max(np.abs(b["phi"][:n] - a["phi"][:n]))),
                 "H_rms_inh_cycle0_ratio": float(a["H_rms_inh"][0]/max(b["H_rms_inh"][0], 1e-300)),
                 "hst_H_cycle0_ratio": float(a["hst_H"][0]/max(b["hst_H"][0], 1e-300)),
                 "hst_M_cycle0_ratio": float(a["hst_M"][0]/max(b["hst_M"][0], 1e-300))}
            res["%s_vs_%s" % (lab, labs[0])] = d
            print("%s against %s" % (lab, labs[0]))
            for k in sorted(d):
                print("   %-42s %.6e" % (k, d[k]))
    with open(os.path.join(out, "f3.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    xt = tb[:, 0]
    sel = xt <= 6.2
    ax[0, 0].plot(xt[sel], tb[sel, 3], "k-", lw=2.5, alpha=0.4, label="table (linear)")
    ax[1, 0].plot(xt[sel], tb[sel, 4], "k-", lw=2.5, alpha=0.4, label="table (linear)")
    for i, lab in enumerate(labs):
        r = rs[lab]
        c = "C%d" % i
        ax[0, 0].plot(r["x"], r["delta"], c + "-", lw=1, label=lab)
        ax[0, 1].semilogy(r["x"], np.abs(r["delta"]/r["delta_tab"] - 1.0) + 1e-12, c + "-", label=lab + ", at the code's time")
        ax[0, 1].semilogy(r["xa"], np.abs(r["delta"]/r["delta_tab_a"] - 1.0) + 1e-12, c + "--", label=lab + ", at the code's scale factor")
        ax[1, 0].plot(r["x"], r["phi"], c + "-", lw=1, label=lab)
        ax[1, 1].semilogy(r["x"], np.abs(r["phi"] - r["phi_tab"]) + 1e-12, c + "-", label=lab + ": phi")
        ax[1, 1].semilogy(r["x"], np.abs(r["A"] - r["A_tab"]) + 1e-12, c + "--", label=lab + ": lapse")
        ax[0, 2].semilogy(K*(1.0 + r["hst_t"]), r["hst_H"] + 1e-30, c + "-", label=lab + ": H rms (history)")
        ax[0, 2].semilogy(r["x"], r["H_rms_inh"] + 1e-30, c + ":", label=lab + ": H minus its mean, along x")
        ax[1, 2].semilogy(r["x"], r["dh"]/np.abs(r["delta"]) + 1e-12, c + "-", label=lab + ": harmonics 2-8 / fundamental")
        ax[1, 2].semilogy(r["x"], np.abs(r["delta_s"]/r["delta"]) + 1e-12, c + ":", label=lab + ": sine / cosine")
    ax[0, 1].axhline(0.01, color="k", ls=":")
    ax[0, 0].set_title("density contrast at k, per unit zeta")
    ax[0, 1].set_title("|code/table - 1| of the density contrast (dotted: 1 per cent)")
    ax[1, 0].set_title("phi = -(1/2) ln chi at k, per unit zeta")
    ax[1, 1].set_title("|code - table| of phi and of the lapse perturbation (units of zeta)")
    ax[0, 2].set_title("Hamiltonian constraint")
    ax[1, 2].set_title("content that is not the wave")
    for a_ in ax.flat:
        a_.set_xlabel("k/(aH)")
        a_.legend(fontsize=6)
        a_.grid(alpha=0.3)
    fig.suptitle("plane wave of zeta = 1e-3 in a radiation universe")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "f3.png"), dpi=110)


if __name__ == "__main__":
    main()
