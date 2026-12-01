#!/usr/bin/env python3
"""Predictions R5b-R8, R10 of tensor/spec JOURNAL entry 1 and the tensor mode files.

For both decks (sr: quadratic, usr: inflection) and every shell |n|^2 <= 4096:
tensor h_q and scalar R_q from Bunch-Davies (own integration, tensor_ref.py), then
  - tensor mode files (SPEC 4.4) for nmax2 = 4096 and 64;
  - R5b: own scalar R_q at t* against Track E's scalar mode files (normalisation cross-check);
  - R6/R7: tensor-to-scalar ratio per shell after freezing, against 16 eps1 at crossing and the
    next-order slow-roll value;
  - coarse-grained lattice tensor power against time with the sampling error of the finite
    mode set; the per-shell TT spectrum the code must show;
  - R8: tensor contribution to Delta[At] (P1 Fig. 6 middle panel) against the scalar medians
    measured by repro/figs (fig6a/fig6b json), in P1's units (Mpl = 100);
  - R10: order of magnitude of the second-order scalar-induced tensor power.

Usage: python3 -I predictions.py OUTDIR [--procs 5]
"""
import argparse
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tensor_ref as tr  # noqa: E402
import figstyle  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # tracks/E-stoch-inf
SCALAR_MODEFILES = {"sr": os.path.join(ROOT, "ladder/inputs/modes_n4096.txt"),
                    "usr": os.path.join(ROOT, "usr/inputs/modes_usr_n4096.txt")}
FIG6_JSON = {"sr": os.path.join(ROOT, "repro/figs/fig/fig6a_sr_Kspec.json"),
             "usr": os.path.join(ROOT, "repro/figs/fig/fig6b_usr_Kspec.json")}
NEND = {"sr": None, "usr": None}
_BG = {}


def _init(case):
    _BG[case] = tr.Background(case)


def _solve(args):
    case, q2, Ngrid = args
    bg = _BG[case]
    ms = tr.ModeSolver(bg, tr.DECKS[case]["hstar_mpl"])
    k = math.sqrt(q2)
    h, hN = ms.solve(k, Ngrid, "t")
    R, RN = ms.solve(k, Ngrid, "s")
    return h, hN, R, RN


def n_cross(bg, k):
    """N where k = a H."""
    N = math.log(k)
    for _ in range(60):
        H, e1, _ = bg.fast(N)
        g = math.log(k) - N - math.log(H)
        dN = g / (1.0 - e1)
        N += dN
        if abs(dN) < 1e-13:
            break
    return N


def run_case(case, procs, outdir):
    bg = tr.Background(case)
    amp = tr.DECKS[case]["hstar_mpl"]
    Nend = float(bg.N_of_t(tr.DECKS[case]["tlim"])[0])
    with open(FIG6_JSON[case]) as fh:
        f6 = json.load(fh)
    Nd = [float(c["N"]) for c in f6["plotted_medians"]]
    Ngrid = np.unique(np.concatenate([np.arange(0.0, Nend, 0.025), [Nend], np.clip(Nd, 0, Nend)]))
    q2, cnt = tr.shells(4096)
    with Pool(procs, initializer=_init, initargs=(case,)) as pool:
        res = pool.map(_solve, [(case, int(q), Ngrid) for q in q2], chunksize=8)
    h = np.array([r[0] for r in res])
    hN = np.array([r[1] for r in res])
    R = np.array([r[2] for r in res])
    RN = np.array([r[3] for r in res])
    np.savez_compressed(os.path.join(outdir, "modes_%s.npz" % case), q2=q2, cnt=cnt, N=Ngrid,
                        h=h, hN=hN, R=R, RN=RN)
    out = dict(case=case, Nend=Nend, nshell=int(len(q2)), nmode_hemisphere=int(cnt.sum()))
    H = np.array([bg.fast(N)[0] for N in Ngrid])
    e1 = np.array([bg.fast(N)[1] for N in Ngrid])
    k = np.sqrt(q2.astype(float))

    # tensor mode files (N = 0 is Ngrid[0])
    H0 = bg.fast(0.0)[0]
    for nmax2 in (4096, 64):
        path = os.path.join(outdir, "modes_tensor_%s_n%d.txt" % (case, nmax2))
        with open(path, "w") as fh:
            fh.write("# tensor mode file (tensor/spec SPEC 4.4): one polarisation, eps:eps = 2; "
                     "written by tensor/spec/ref/predictions.py\n")
            fh.write("# n2  Re_h  Im_h  Re_dh/dtau  Im_dh/dtau  (code units, tau = code time, h_k H*^(3/2)) at N*\n")
            fh.write("# case = %s  H*/Mpl = %.10e  Bunch-Davies at k/(aH) = 200  H(t*) code = %.15f\n"
                     % (case, amp, H0))
            for i, q in enumerate(q2):
                if q > nmax2:
                    break
                hd = hN[i, 0] * H0
                fh.write("%d %.17e %.17e %.17e %.17e\n" % (q, h[i, 0].real, h[i, 0].imag, hd.real, hd.imag))

    # R5b: own scalar against Track E's scalar mode file
    sc = np.loadtxt(SCALAR_MODEFILES[case])
    m = {int(r[0]): r for r in sc}
    rel, reld = [], []
    for i, q in enumerate(q2):
        if int(q) in m:
            r = m[int(q)]
            Rf = r[1] + 1j * r[2]
            Rdf = r[3] + 1j * r[4]
            rel.append(abs(abs(R[i, 0]) / abs(Rf) - 1))
            reld.append(abs(abs(RN[i, 0] * H0) / abs(Rdf) - 1))
    out["R5b_scalar_vs_trackE_modefile"] = dict(shells=len(rel), max_rel_absR=float(max(rel)),
                                                median_rel_absR=float(np.median(rel)),
                                                max_rel_absRdot=float(max(reld)))

    # R6/R7: ratio per shell at the end
    Pt = 2 * k**3 / math.pi**2 * np.abs(h[:, -1]) ** 2
    PR = k**3 / (2 * math.pi**2) * np.abs(R[:, -1]) ** 2
    r = Pt / PR
    Nc = np.array([n_cross(bg, kk) for kk in k])
    Hc = np.array([bg.fast(N)[0] for N in Nc])
    e1c = np.array([bg.fast(N)[1] for N in Nc])
    e2c = np.array([bg.fast(N)[2] for N in Nc])
    C = 0.5772156649 + math.log(2) - 2
    r_lo = 16 * e1c
    r_no = 16 * e1c * (1 + C * (-e2c))
    Pt_lo = 2 * (Hc * amp) ** 2 / math.pi**2
    out["R6_R7"] = dict(
        r_over_16eps1_min=float((r / r_lo).min()), r_over_16eps1_max=float((r / r_lo).max()),
        r_over_next_order_min=float((r / r_no).min()), r_over_next_order_max=float((r / r_no).max()),
        Pt_over_2Hc2_min=float((Pt / Pt_lo).min()), Pt_over_2Hc2_max=float((Pt / Pt_lo).max()),
        r_at_kmin=float(r[0]), r_at_kmax=float(r[-1]),
        Ncross_kmin=float(Nc[0]), Ncross_kmax=float(Nc[-1]))
    if case == "usr":
        early = Nc < 2.5
        out["R6_R7"]["r_over_16eps1_max_crossing_before_N2.5"] = float((r / r_lo)[early].max())
        out["R6_R7"]["r_over_16eps1_min_crossing_before_N2.5"] = float((r / r_lo)[early].min())

    # window, coarse-grained power
    W = np.empty_like(h.real)
    Wd = np.empty_like(h.real)
    for j, N in enumerate(Ngrid):
        for i, kk in enumerate(k):
            W[i, j], Wd[i, j], _ = tr.window_fast(kk, N, bg)
    hdot = hN * H[None, :]
    L3 = (2 * math.pi) ** 3
    w = (W * np.abs(h)) ** 2  # per hemisphere mode and polarisation: |W h|^2
    sig2 = (8.0 / L3) * (cnt[:, None] * w).sum(axis=0)        # <h_ij h_ij> expected
    sig2_sd = (4.0 / L3) * np.sqrt((2 * cnt[:, None] * w * w).sum(axis=0))  # sampling sd
    Pt_inj_full = (4.0 / L3) * (2 * cnt[:, None] * np.abs(h) ** 2).sum(axis=0)
    out["power"] = dict(sig2_end=float(sig2[-1]), sig2_rel_sd_end=float(sig2_sd[-1] / sig2[-1]),
                        sig2_over_unwindowed_end=float(sig2[-1] / Pt_inj_full[-1]))
    # Delta[At] tensor part per shell and its median over the injected shells (k <= k_max)
    dAt = k[:, None] ** 3 / (2 * math.pi**2) * np.abs(Wd * h + W * hdot) ** 2
    p1 = (100.0 * amp) ** 2  # code -> P1 units (Mpl = 100) for a quantity with dimension H^2
    med = np.median(dAt, axis=0) * p1
    scal = [(float(c["N"]), float(c["Kt_p1"]), float(c["K_p1"])) for c in f6["plotted_medians"]]
    comp = []
    for Ns, kt, kk in scal:
        j = int(np.argmin(np.abs(Ngrid - Ns)))
        comp.append(dict(N=Ns, scalar_Kt_median_p1=kt, scalar_K_median_p1=kk,
                         tensor_At_median_p1=float(med[j]),
                         ratio=(float(med[j] / kt) if kt > 0 else None)))
    out["R8_aniso"] = comp
    out["R10_sigw"] = dict(
        H_over_2piMpl_4=float((amp / (2 * math.pi)) ** 4),
        Pt_star=float(2 * amp**2 / math.pi**2),
        estimate_range=[float((amp / (2 * math.pi)) ** 4), float(10 * (amp / (2 * math.pi)) ** 4)],
        ratio_to_Pt_upper=float(10 * (amp / (2 * math.pi)) ** 4 / (2 * amp**2 / math.pi**2)))
    return out, dict(Ngrid=Ngrid, k=k, h=h, R=R, W=W, sig2=sig2, sig2_sd=sig2_sd, Pt=Pt, PR=PR,
                     r=r, r_lo=r_lo, r_no=r_no, Pt_lo=Pt_lo, Nc=Nc, med=med, scal=scal, dAt=dAt,
                     p1=p1, e1=e1, H=H)


def figures(outdir, data):
    figstyle.use_style()
    # modes
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4))
    for ax, case in zip(axs, ("sr", "usr")):
        d = data[case]
        for i, col in zip((0, 60, 400, len(d["k"]) - 1), ("C0", "C1", "C2", "C3")):
            ax.semilogy(d["Ngrid"], np.abs(d["h"][i]), color=col, label=r"$|h_k|$, $|n|=%.3g$" % d["k"][i])
            ax.semilogy(d["Ngrid"], np.abs(d["W"][i] * d["h"][i]), color=col, ls=":")
            ax.semilogy(d["Ngrid"], np.abs(d["R"][i]), color=col, ls="--", lw=0.8)
        ax.set_xlabel(r"$N-N_*$")
        ax.set_title("%s: tensor $|h_k|$ (solid), $|W h_k|$ (dotted), $|\\mathcal{R}_k|$ (dashed)" % case,
                     fontsize=8)
        ax.legend(frameon=False, fontsize=6.5)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_modes"))
    plt.close(fig)
    # ratio
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4))
    d = data["sr"]
    ax = axs[0]
    ax.plot(d["k"], d["r"] / d["r_lo"], label=r"$r/(16\varepsilon_1)$ at crossing")
    ax.plot(d["k"], d["r_no"] / d["r_lo"], ls="--", label=r"$1 + C\,\varepsilon_2^{\rm std}$")
    ax.plot(d["k"], d["Pt"] / d["Pt_lo"], ls=":", label=r"$P_t/(2H_c^2/\pi^2M^2)$")
    ax.set_xscale("log")
    ax.set_xlabel(r"$k/k_{\rm min}$")
    ax.set_title("quadratic deck, after freezing", fontsize=9)
    ax.legend(frameon=False, fontsize=7)
    d = data["usr"]
    ax = axs[1]
    ax.loglog(d["k"], d["r"], label=r"$r = P_t/P_\mathcal{R}$")
    ax.loglog(d["k"], d["r_lo"], ls="--", label=r"$16\varepsilon_1$ at crossing")
    ax.loglog(d["k"], d["Pt"] / d["Pt_lo"], ls=":", label=r"$P_t/(2H_c^2/\pi^2M^2)$")
    ax.set_xlabel(r"$k/k_{\rm min}$")
    ax.set_title("inflection deck, end of run", fontsize=9)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_ratio"))
    plt.close(fig)
    # power and aniso
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4))
    ax = axs[0]
    for case, col in (("sr", "C0"), ("usr", "C3")):
        d = data[case]
        ax.semilogy(d["Ngrid"], d["sig2"], color=col, label=r"%s $\langle h_{ij}h_{ij}\rangle$" % case)
        ax.fill_between(d["Ngrid"], d["sig2"] - 3 * d["sig2_sd"], d["sig2"] + 3 * d["sig2_sd"],
                        color=col, alpha=0.25, lw=0)
    ax.set_xlabel(r"$N-N_*$")
    ax.set_title(r"coarse-grained lattice tensor variance ($\pm 3$ sd of the draw)", fontsize=8)
    ax.legend(frameon=False, fontsize=7)
    ax = axs[1]
    for case, col in (("sr", "C0"), ("usr", "C3")):
        d = data[case]
        ax.semilogy(d["Ngrid"], d["med"], color=col, label=r"%s tensor $\Delta[\tilde K]$ (pred.)" % case)
        sN = [s[0] for s in d["scal"] if s[1] > 0]
        sv = [s[1] for s in d["scal"] if s[1] > 0]
        ax.semilogy(sN, sv, "o", color=col, ms=3, mfc="none", label=r"%s scalar $\Delta[\tilde K]$ (measured)" % case)
    ax.set_xlabel(r"$N-N_*$")
    ax.set_title(r"median over shells, $M_{\rm Pl}=100$ units (P1 Fig. 6)", fontsize=8)
    ax.legend(frameon=False, fontsize=6.5)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_power_aniso"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--procs", type=int, default=5)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    res, data = {}, {}
    for case in ("sr", "usr"):
        res[case], data[case] = run_case(case, a.procs, a.outdir)
        print(case, json.dumps({k: v for k, v in res[case].items() if k != "R8_aniso"}))
        print(case, "R8", json.dumps(res[case]["R8_aniso"]))
    figures(a.outdir, data)
    with open(os.path.join(a.outdir, "predictions.json"), "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
