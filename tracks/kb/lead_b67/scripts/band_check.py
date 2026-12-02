#!/usr/bin/env python3
"""kb lead batch 67, check B: what lattice band the USR-lattice papers state, read against their own
effective-momentum rule.

Sources (read as text, locators in tracks/kb/lead_b67/TRACK_E_ANSWERS.md):
  2410.23942v3 L475-480: N_pts = 512, box chosen so that 0.22 k_ref <= k = omega_kappa <= 45 k_ref,
                         start at N = -2, end around N = 5;
  2410.23942v3 L465-468 and 2506.11797v2 L170: k_eff = (2 N_pts / L) sqrt(sum_i sin^2(pi m_i / N_pts));
  2506.11797v2 L313: spectra bins carry the binned mean of k_eff;
  2506.11797v2 L481: k_IR = 2 pi / L, k_UV = 2 sqrt3 N_pts / L; L384, L494: a_f = 2 N_pts by default.

Assumption under test (prediction P-B1, JOURNAL b67-1): L k_ref = 2 pi / 0.22, and the quoted upper end
45 k_ref is the binned mean k_eff of the shell |m| = N_pts/2 (unit-width shells in |m|).
P-B2: k/(aH) of the box mode at N = -2 and of the top shell at N = 5, with aH = k_ref e^N (H constant;
epsilon <= 0.006 changes H by at most a few per cent over 7 e-folds [JUDGEMENT]).
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def shell_means(N, L):
    """Binned mean of k_eff and of the continuum |kappa| over unit-width shells round(|m|)."""
    m1 = np.fft.fftfreq(N, d=1.0 / N)  # integers -N/2..N/2-1
    s2 = np.sin(np.pi * m1 / N) ** 2
    my, mz = np.meshgrid(m1, m1, indexing="ij")
    sy, sz = np.meshgrid(s2, s2, indexing="ij")
    nb = int(np.ceil(np.sqrt(3) * N / 2)) + 2
    cnt = np.zeros(nb)
    sum_eff = np.zeros(nb)
    sum_cont = np.zeros(nb)
    kmin_eff = np.full(nb, np.inf)
    kmax_eff = np.zeros(nb)
    for ix in range(N):
        mm = np.sqrt(m1[ix] ** 2 + my ** 2 + mz ** 2)
        b = np.rint(mm).astype(np.int64).ravel()
        keff = (2.0 * N / L) * np.sqrt(s2[ix] + sy + sz).ravel()
        kc = (2.0 * np.pi / L) * mm.ravel()
        cnt += np.bincount(b, minlength=nb)
        sum_eff += np.bincount(b, weights=keff, minlength=nb)
        sum_cont += np.bincount(b, weights=kc, minlength=nb)
        np.minimum.at(kmin_eff, b, keff)
        np.maximum.at(kmax_eff, b, keff)
    ok = cnt > 0
    shells = np.arange(nb)[ok]
    return shells, cnt[ok], sum_eff[ok] / cnt[ok], sum_cont[ok] / cnt[ok], kmin_eff[ok], kmax_eff[ok]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--N", type=int, default=512)
    ap.add_argument("--kir", type=float, default=0.22, help="first-shell k in k_ref (2410.23942 L478)")
    ap.add_argument("--kquoted", type=float, default=45.0, help="quoted upper end in k_ref (L478)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    N = a.N
    L = 2.0 * np.pi / a.kir  # in 1/k_ref
    shells, cnt, keff, kcont, kmn, kmx = shell_means(N, L)

    first = (2.0 * N / L) * np.sin(np.pi / N)
    axis_nyq = 2.0 * N / L
    corner = 2.0 * np.sqrt(3.0) * N / L
    i_half = int(np.where(shells == N // 2)[0][0])
    half_mean = float(keff[i_half])
    i_close = int(np.argmin(np.abs(keff - a.kquoted)))
    # where the top shell would have to sit for each reading of "45"
    res = {
        "N_pts": N,
        "L_kref": L,
        "first_shell_keff_kref": float(first),
        "axis_nyquist_2N_over_L": float(axis_nyq),
        "corner_2sqrt3N_over_L": float(corner),
        "shell_half_N": {"m": N // 2, "count": int(cnt[i_half]), "mean_keff": half_mean,
                          "min_keff": float(kmn[i_half]), "max_keff": float(kmx[i_half]),
                          "mean_continuum": float(kcont[i_half])},
        "shell_closest_to_quoted": {"m": int(shells[i_close]), "mean_keff": float(keff[i_close])},
        "top_shell": {"m": int(shells[-1]), "mean_keff": float(keff[-1])},
        "ratio_kUV_kIR_InflationEasy": float(np.sqrt(3.0) * N / np.pi),
        "ratio_quoted": a.kquoted / a.kir,
    }
    # P-B2: horizon crossing with aH = k_ref e^N
    res["box_mode_over_aH_at_N=-2"] = float(first / np.exp(-2.0))
    res["half_shell_over_aH_at_N=5"] = float(half_mean / np.exp(5.0))
    res["corner_over_aH_at_N=5"] = float(corner / np.exp(5.0))
    res["dx_times_aH_at_N=5"] = float((L / N) * np.exp(5.0))
    res["N_where_dx_equals_1_over_aH"] = float(np.log(N / L))
    res["ln_2N_pts"] = float(np.log(2.0 * N))
    res["P_B1_holds"] = bool(43.5 <= half_mean <= 46.5)
    res["P_B2_holds"] = bool(res["box_mode_over_aH_at_N=-2"] > 1.0 and res["half_shell_over_aH_at_N=5"] < 0.5)
    with open(os.path.join(a.out, "band_check.json"), "w") as f:
        json.dump(res, f, indent=1)
    np.savetxt(os.path.join(a.out, "shells.txt"), np.column_stack([shells, cnt, keff, kcont, kmn, kmx]),
               header="m_shell count mean_keff[k_ref] mean_continuum[k_ref] min_keff max_keff "
                      f"(N={N}, L k_ref = 2pi/{a.kir})")

    # figure
    figstyle.use_style()
    C = figstyle.PAL
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.8))
    ax = axs[0]
    ax.plot(shells, kcont, color=C["gray"] if "gray" in C else "0.5", lw=1.0, label=r"continuum $2\pi|m|/L$")
    ax.plot(shells, keff, color=C["blue"], lw=1.4, label=r"shell mean of $k_{\rm eff}$")
    ax.fill_between(shells, kmn, kmx, color=C["blue"], alpha=0.18, lw=0, label=r"shell range of $k_{\rm eff}$")
    ax.axhline(a.kquoted, color=C["red"], lw=0.9, ls="--", label=r"quoted $45\,k_{\rm ref}$")
    ax.axvline(N // 2, color="0.3", lw=0.7, ls=":")
    ax.text(N // 2 + 4, 5, r"$|m|=N/2$", fontsize=7)
    ax.set_xlabel(r"shell $|m|$")
    ax.set_ylabel(r"$k/k_{\rm ref}$")
    ax.set_xlim(0, shells[-1] + 5)
    ax.set_ylim(0, 1.1 * max(kcont[-1], corner))
    ax.legend(fontsize=6.5, loc="upper left", frameon=False)
    ax.set_title(r"$N_{\rm pts}=512$, $L\,k_{\rm ref}=2\pi/0.22$", fontsize=8)

    ax = axs[1]
    Ne = np.linspace(-2.0, 5.0, 200)
    aH = np.exp(Ne)
    ax.semilogy(Ne, first / aH, color=C["blue"], lw=1.3, label=r"box mode $0.22\,k_{\rm ref}$")
    ax.semilogy(Ne, half_mean / aH, color=C["red"], lw=1.3, label=r"shell $|m|=N/2$")
    ax.semilogy(Ne, corner / aH, color=C["orange"] if "orange" in C else "C1", lw=1.0, ls="--",
                label=r"cube corner $2\sqrt{3}N/L$")
    ax.axhline(1.0, color="0.3", lw=0.7, ls=":")
    ax.set_xlabel(r"$N$ (e-folds, $N_{\rm in}=0$)")
    ax.set_ylabel(r"$k/(aH)$, $aH=k_{\rm ref}e^{N}$")
    ax.legend(fontsize=6.5, loc="upper right", frameon=False)
    ax.set_title("start $N=-2$, end $N=5$ (2410.23942 L480)", fontsize=8)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_band"))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
