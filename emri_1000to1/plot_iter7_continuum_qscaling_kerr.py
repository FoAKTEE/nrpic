#!/usr/bin/env python3
"""
Generate Cyclic-Zoom publication figure for the Iteration 7 EMRI campaign:
  Row 1:
    (0,0) 5-point sigma -> 0 continuum convergence of remnant spin a_f/(q M_f) & recoil v_BH
    (0,1) Remnant spin a_f/(q M_f)(t - t_exc) across resolution (M/8 -> M/32) & formulation (BSSN/Z4c)
    (0,2) 4-point mass-ratio scaling across 20x (500:1 -> 1000:1 -> 2000:1 -> 10000:1)
  Row 2:
    (1,0) Spinning Kerr (chi = +0.6 prograde, 0 Schwarzschild, -0.6 retrograde) merger-ringdown waveforms
    (1,1) Kerr (2, +-2, 0) QNM frequency spectrum vs exact Leaver (1985) continued-fraction theory
    (1,2) 45-deg inclined 3D Lense-Thirring precessing Kerr (chi = +0.6) multi-mode hierarchy (2,2)+(2,1)+(3,3)+(3,2)
"""
import os
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

CZ_DIR = "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources"
if os.path.isdir(CZ_DIR) and CZ_DIR not in sys.path:
    sys.path.insert(0, CZ_DIR)
import czstyle as cz

from plot_iter6_converged_merger import fit_two_mode_qnm, load_stitched_run, mode_at_r

OUT = "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/4711f0ad-d16f-4545-9162-7447383807b1/fig_iter7_continuum_qscaling_kerr.png"

# Exact Leaver (1985) continued-fraction Kerr (l=2, m=+-2, n=0) QNM table (signed spin j in [-0.9, +0.9])
LEAVER_J = np.array([-0.9, -0.8, -0.7, -0.6, -0.5, -0.4, -0.2, 0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
LEAVER_W = np.array([
    0.297244, 0.303313, 0.309808, 0.316784, 0.324307, 0.332458, 0.351053,
    0.373672, 0.402145, 0.439842, 0.464123, 0.494045, 0.532600, 0.586017, 0.671614,
])
LEAVER_G = np.array([
    0.088281, 0.088512, 0.088717, 0.088892, 0.089032, 0.089131, 0.089183,
    0.088962, 0.088311, 0.086882, 0.085639, 0.083765, 0.080793, 0.075630, 0.064869,
])


def remnant_metrics(run):
    hs = run["hs"]
    co = run["co"]
    q = run["q"]
    tp = float(run["t"][-1])
    m_end = float(hs[-1, 2])
    m_pre = float(np.interp(max(hs[0, 1], tp - 20.0), hs[:, 1], hs[:, 2]))
    af_q = float(hs[-1, 5]) / (m_end * m_end * q)
    lz = float(run["Lz"][-1])
    mpost = co[:, 1] >= tp + 15.0
    vbh = float(np.hypot(
        np.polyfit(co[mpost, 1], co[mpost, 2], 1)[0],
        np.polyfit(co[mpost, 1], co[mpost, 3], 1)[0],
    )) if np.sum(mpost) > 5 else np.nan
    return m_end, (m_end - m_pre) / q, af_q, lz, vbh


def best_qnm(run, w_init=0.374, g_init=0.089, prefer=(38.0, 27.0, 20.0)):
    tp = float(run["t"][-1])
    for rad in prefer:
        if rad not in run["sp_clean"]:
            continue
        u, z = mode_at_r(run, 2, 2, rad)
        mp = u > tp - 35.0
        if not np.any(mp):
            continue
        ipk = np.where(mp)[0][np.argmax(np.abs(z[mp]))]
        upk = float(u[ipk])
        if u[-1] > upk + 22.0:
            w, g, coef, rms = fit_two_mode_qnm(u, z, upk + 8.0, min(upk + 44.0, float(u[-1])), w_init=w_init, g_init=g_init)
            return rad, u, z, ipk, upk, w, g, coef, rms
    return None


def main():
    cz.use_style()

    # Load continuum ladder runs
    p7 = load_stitched_run(["P7_iter6_M8_bssn_uy1002_600", "P7_iter6_M8_bssn_uy1002_780", "P7_iter6_M8_bssn_uy1002_920_exc030"], "P7_iter6_M8_bssn_uy1002_600", 1e-3, "K15_iter6_M8_bssn_q0_vac920")
    p8 = load_stitched_run(["P8_iter6_M16_bssn_ecc2_450", "P8_iter6_M16_bssn_ecc2_600_exc030"], "P8_iter6_M16_bssn_ecc2_450", 1e-3, "P2_iter6_M16_bssn_vac_780")
    p8_105 = load_stitched_run(["P8_it7_s105_base64_250"], "P8_it7_s105_base64_250", 1e-3, "P2_iter6_M16_bssn_vac_780")
    p8_085 = load_stitched_run(["P8_it7_s085_base64_250"], "P8_it7_s085_base64_250", 1e-3, "P2_iter6_M16_bssn_vac_780")
    p10 = load_stitched_run(["P10_it7_M32_base64_250"], "P10_it7_M32_base64_250", 1e-3, "P10_it7_M32_vac_250")
    p11 = load_stitched_run(["P11_it7_M32_s0645_200"], "P11_it7_M32_s0645_200", 1e-3, "P10_it7_M32_vac_250")
    p9 = load_stitched_run(["P9_iter6_M16_z4c_ecc2_450", "P9_iter6_M16_z4c_ecc2_650_exc030"], "P9_iter6_M16_z4c_ecc2_450", 1e-3, "P5_iter6_M16_z4c_vac_880")
    p9_085 = load_stitched_run(["P9_it7_s085_z4c_base64_250"], "P9_it7_s085_z4c_base64_250", 1e-3, "P5_iter6_M16_z4c_vac_880")

    # Mass-ratio ladder
    p6 = load_stitched_run(["P6_it7_q2e3_plunge_250"], "P6_it7_q2e3_plunge_250", 2e-3, "P2_iter6_M16_bssn_vac_780")
    p12 = load_stitched_run(["P12_it7_q5e4_plunge_250"], "P12_it7_q5e4_plunge_250", 5e-4, "P2_iter6_M16_bssn_vac_780")
    p13 = load_stitched_run(["P13_it7_q1e4_plunge_250"], "P13_it7_q1e4_plunge_250", 1e-4, "P2_iter6_M16_bssn_vac_780")

    # Spinning Kerr suite
    p14 = load_stitched_run(["P14_it7_kerr_a06_pro_250"], "P14_it7_kerr_a06_pro_250", 1e-3, "P14_it7_kerr_a06_vac_250")
    p15 = load_stitched_run(["P15_it7_kerr_a06_ret_250"], "P15_it7_kerr_a06_ret_250", 1e-3, "P14_it7_kerr_a06_vac_250")
    p16 = load_stitched_run(["P16_it7_kerr_a06_inc45_250"], "P16_it7_kerr_a06_inc45_250", 1e-3, "P14_it7_kerr_a06_vac_250")

    fig, axes = plt.subplots(2, 3, figsize=(13.4, 7.6))
    fig.subplots_adjust(left=0.060, right=0.980, bottom=0.080, top=0.905, wspace=0.29, hspace=0.36)

    # --- (0,0) 5-point sigma -> 0 continuum convergence ---
    ax = axes[0, 0]
    bssn_pts = [
        (0.223, p7, "M/8"),
        (0.129, p8, "M/16"),
        (0.105, p8_105, "M/16"),
        (0.085, p8_085, "M/16"),
        (0.085, p10, "M/32"),
        (0.0645, p11, "M/32"),
    ]
    z4c_pts = [(0.129, p9), (0.085, p9_085)]
    s2_m16, ex_m16, s2_m32, ex_m32, s2_all, v_all = [], [], [], [], [], []
    for sig, run, tag in bssn_pts:
        _, _, af_q, lz, vbh = remnant_metrics(run)
        s2_all.append(sig * sig)
        v_all.append(vbh)
        if tag == "M/32":
            s2_m32.append(sig * sig); ex_m32.append(af_q - lz)
        else:
            s2_m16.append(sig * sig); ex_m16.append(af_q - lz)
    s2_z4, ex_z4 = [], []
    for sig, run in z4c_pts:
        _, _, af_q, lz, _ = remnant_metrics(run)
        s2_z4.append(sig * sig); ex_z4.append(af_q - lz)

    # Fit exact O(sigma^2) line on sigma <= 0.129 (N=5 runs)
    s2_fit = np.array([0.129**2, 0.105**2, 0.085**2, 0.085**2, 0.0645**2])
    ex_fit = np.array([ex_m16[1], ex_m16[2], ex_m16[3], ex_m32[0], ex_m32[1]])
    slope, icept = np.polyfit(s2_fit, ex_fit, 1)
    xg = np.linspace(0.0, 0.022, 100)
    ax.plot(1e2 * xg, icept + slope * xg, color="k", lw=1.35, ls="--",
            label=rf"$O(\sigma^2)$ fit (int. ${icept:+.3f}$)")
    ax.axhline(0.0, color="grey", lw=0.9, ls=":", alpha=0.8)
    ax.plot(1e2 * np.array(s2_m16[1:]), ex_m16[1:], "o", color=cz.PAL["red"], ms=6.2, zorder=5, label=r"BSSN $M/16$")
    ax.plot(1e2 * np.array(s2_m32), ex_m32, "s", color=cz.PAL["blue"], ms=6.2, zorder=6, label=r"BSSN $M/32$")
    ax.plot(1e2 * np.array(s2_z4), ex_z4, "^", color=cz.PAL["green"], ms=6.0, zorder=6, label=r"Z4c $M/16$")
    # Also plot recoil 500 * v_BH on same axes (clearly labeled)
    idx_s = np.argsort(s2_all[1:])
    s2_v = np.array(s2_all[1:])[idx_s]
    vv = np.array(v_all[1:])[idx_s]
    ax.plot(1e2 * s2_v, 500.0 * vv, "D--", color=cz.PAL["orange"], ms=4.5, lw=1.1, label=r"$500\,v_{\rm BH}/c$")
    ax.set_xlim(-0.08, 1.85)
    ax.set_xticks([0.0, 0.4, 0.8, 1.2, 1.6])
    ax.set_ylim(-0.04, 0.48)
    ax.set_title(r"Bug 13 Continuum Convergence ($\sigma \to 0$)")
    ax.set_xlabel(r"Cloud variance $10^2\,\sigma^2\,[M^2]$", labelpad=-1)
    ax.set_ylabel(r"Spin excess $a_f/(q M_f) - L_z$, $500\,v_{\rm BH}/c$")
    ax.legend(frameon=False, fontsize=6.6, ncol=2, loc="upper left", columnspacing=0.6, handlelength=1.2)
    ax.text(0.97, 0.11, r"$M/8$ ($\sigma=0.223$): $+1.54$" + "\n" + rf"$M/32$ ($\sigma=0.0645$): ${ex_m32[1]:+.3f}$",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.8)

    # --- (0,1) Remnant spin a_f/(q M_f)(t - t_exc) across sigma & formulation ---
    ax = axes[0, 1]
    ax.axhline(3.41, color="k", lw=1.2, ls="--", label=r"Exact GR $L_z(t_{\rm exc})\approx 3.41$")
    ax.axvline(0.0, color="grey", lw=0.8, ls="-.", alpha=0.5)
    for run, col, ls, lw, lbl in [
        (p7,     cz.PAL["orange"], ":",  1.25, r"P7 $M/8$ ($\sigma=0.223$)"),
        (p8,     cz.PAL["red"],    "-",  1.35, r"P8 $M/16$ ($\sigma=0.129$)"),
        (p8_105, cz.PAL["yellow"], "-",  1.35, r"P8 $M/16$ ($\sigma=0.105$)"),
        (p8_085, cz.PAL["blue"],   "-",  1.45, r"P8 $M/16$ ($\sigma=0.085$)"),
        (p9_085, cz.PAL["green"],  "--", 1.35, r"P9 Z4c ($\sigma=0.085$)"),
        (p11,    "k",              "-",  1.80, r"P11 $M/32$ ($\sigma=0.0645$)"),
    ]:
        hs = run["hs"]
        tp = float(run["t"][-1])
        af_q = (hs[:, 5] / (hs[:, 2] ** 2)) / run["q"]
        ax.plot(hs[:, 1] - tp, af_q, color=col, ls=ls, lw=lw, label=lbl)
    ax.set_xlim(-25, 85)
    ax.set_ylim(-0.2, 5.25)
    ax.set_title(r"Remnant Kerr Spin $a_f/(q M_f)$ Ladder")
    ax.set_xlabel(r"Time relative to horizon entry $t - t_{\rm exc}\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Normalized remnant spin $a_f/(q M_f)$")
    ax.legend(frameon=False, fontsize=6.2, ncol=2, loc="lower right", columnspacing=0.45, handlelength=1.2)

    # --- (0,2) 4-point Mass-Ratio Scaling (500:1 -> 10,000:1) ---
    ax = axes[0, 2]
    for run, col, ls, lw, lbl in [
        (p6,  cz.PAL["orange"], "-",  1.5, r"500:1 ($q=2\times 10^{-3}$)"),
        (p8,  cz.PAL["red"],    "-",  1.5, r"1000:1 ($q=10^{-3}$)"),
        (p12, cz.PAL["blue"],   "--", 1.4, r"2000:1 ($q=5\times 10^{-4}$)"),
        (p13, cz.PAL["green"],  ":",  1.5, r"10000:1 ($q=10^{-4}$)"),
    ]:
        rad = 38.0 if 38.0 in run["sp_clean"] else 27.0
        u, z = mode_at_r(run, 2, 2, rad)
        tp = float(run["t"][-1])
        mp = u > tp - 35.0
        ipk = np.where(mp)[0][np.argmax(np.abs(z[mp]))]
        upk = float(u[ipk])
        phi0 = np.angle(z[ipk])
        du = u - upk
        mz = (du >= -45.0) & (du <= 50.0)
        ax.plot(du[mz], np.real(z[mz] * np.exp(-1j * phi0)) / run["q"], color=col, ls=ls, lw=lw, label=lbl)
    ax.set_xlim(-45.0, 50.0)
    ax.set_ylim(-0.185, 0.185)
    ax.set_title(r"Mass-Ratio Scaling Across $20\times$ ($r=38\,M$)")
    ax.set_xlabel(r"Retarded time $u - u_{\rm pk}\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Phase-aligned $\mathrm{Re}[r\Psi_4^{22}]/q\;[M^{-1}]$")
    ax.legend(frameon=False, fontsize=6.5, ncol=1, loc="upper right", handlelength=1.3)
    ax.text(0.03, 0.05, r"$a_f/q - L_z = 0.391\text{–}0.401$" + "\n" + r"$v_{\rm BH}\propto q$, $H_{\rm pk}\propto q^2$",
            transform=ax.transAxes, fontsize=6.8)

    # --- (1,0) Spinning Kerr (+0.6 prograde & 45-deg inclined) vs Schwarzschild ---
    ax = axes[1, 0]
    for run, rad_use, col, ls, lw, lbl in [
        (p14,    27.0, cz.PAL["red"],    "-",  1.55, r"Kerr $\chi=+0.6$ pro. ($r=27\,M$)"),
        (p16,    20.0, cz.PAL["orange"], "-.", 1.35, r"Kerr $\chi=+0.6$, $i=45^\circ$ ($r=20\,M$)"),
        (p8_085, 27.0, "k",              "--", 1.45, r"Schwarzschild $\chi=0$ ($r=27\,M$)"),
    ]:
        u, z = mode_at_r(run, 2, 2, rad_use)
        tp = float(run["t"][-1])
        mp = u > tp - 35.0
        if not np.any(mp):
            continue
        ipk = np.where(mp)[0][np.argmax(np.abs(z[mp]))]
        upk = float(u[ipk])
        phi0 = np.angle(z[ipk])
        du = u - upk
        mz = (du >= -38.0) & (du <= 35.0)
        ax.plot(du[mz], np.real(z[mz] * np.exp(-1j * phi0)) / run["q"], color=col, ls=ls, lw=lw, label=lbl)
    ax.set_xlim(-38.0, 35.0)
    ax.set_ylim(-0.34, 0.36)
    ax.set_title(r"Spinning Kerr ($\chi = +0.6$) vs Schwarzschild")
    ax.set_xlabel(r"Retarded time $u - u_{\rm pk}\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Phase-aligned $\mathrm{Re}[r\Psi_4^{22}]/q\;[M^{-1}]$")
    ax.legend(frameon=False, fontsize=6.3, ncol=1, loc="upper left", handlelength=1.3)
    ax.text(0.97, 0.94, r"$2.0\times$ prograde boost" + "\n" + r"($0.153 \to 0.301\,M^{-1}$)",
            transform=ax.transAxes, ha="right", va="top", fontsize=6.7)

    # --- (1,1) Kerr QNM Spectrum vs Exact Leaver Theory ---
    ax = axes[1, 1]
    ax.plot(LEAVER_J, LEAVER_W, color="k", lw=1.6, label=r"Leaver $M\omega_{2,\pm 2,0}(\chi)$")
    ax.plot(LEAVER_J, 4.0 * LEAVER_G, color="0.45", lw=1.25, ls="--", label=r"Leaver $4\,M/\tau_{2,\pm 2,0}(\chi)$")
    for run, chi_eff, dx_off, w0, g0, prefer, col, mk, lbl in [
        (p8_085, 0.0, -0.025, 0.374, 0.089, (38.0, 27.0), cz.PAL["green"],  "o", r"P8 $\sigma=0.085$ ($+0.3\%$)"),
        (p9_085, 0.0,  0.000, 0.374, 0.089, (38.0, 27.0), cz.PAL["blue"],   "^", r"P9 Z4c $\sigma=0.085$ ($+0.5\%$)"),
        (p11,    0.0, +0.025, 0.374, 0.089, (38.0, 27.0), "k",              "s", r"P11 $M/32$ ($+0.3\%$)"),
        (p13,    0.0, +0.050, 0.374, 0.089, (38.0, 27.0), cz.PAL["orange"], "D", r"P13 $10^4\!:\!1$ ($+1.8\%$)"),
        (p14,   +0.6,  0.000, 0.494, 0.084, (20.0, 27.0), cz.PAL["red"],    "o", r"P14 Kerr $\chi=+0.6$ pro."),
    ]:
        res = best_qnm(run, w_init=w0, g_init=g0, prefer=prefer)
        if res is not None:
            rad, _, _, _, _, w, g, _, rms = res
            Mf = float(run["hs"][-1, 2])
            Mw, Mg = w * Mf, g * Mf
            print(f"QNM {lbl} (r={rad:.0f}M): Mw={Mw:.4f}, Mg={Mg:.4f}, rms={rms:.3f}")
            ax.plot(chi_eff + dx_off, Mw, mk, color=col, ms=6.4, zorder=6, label=lbl)
            ax.plot(chi_eff + dx_off, 4.0 * Mg, mk, mfc="none", mec=col, ms=5.8, mew=1.25, zorder=6)
    ax.set_xlim(-0.75, 0.85)
    ax.set_ylim(0.24, 0.68)
    ax.set_title(r"Kerr $(2,\pm 2,0)$ QNM Spectrum vs Leaver")
    ax.set_xlabel(r"Effective primary spin $\chi = \pm a/M$", labelpad=-1)
    ax.set_ylabel(r"$M\omega_{220}$ (filled), $4\,M/\tau_{220}$ (open)")
    ax.legend(frameon=False, fontsize=6.1, ncol=2, loc="upper left", columnspacing=0.4, handlelength=1.15)

    # --- (1,2) 45-deg Inclined 3D Precessing Kerr Multi-Mode Hierarchy ---
    ax = axes[1, 2]
    rad16 = 20.0
    u16, z22_16 = mode_at_r(p16, 2, 2, rad16)
    _, z21_16 = mode_at_r(p16, 2, 1, rad16)
    rat21 = float(np.max(np.abs(z21_16)) / max(np.max(np.abs(z22_16)), 1e-30))
    for (l, m), col, ls, lbl in [
        ((2, 2), cz.PAL["red"],    "-",  r"$(2,2)$"),
        ((2, 1), cz.PAL["blue"],   "-",  r"$(2,1)$ [inclined]"),
        ((3, 3), cz.PAL["green"],  "--", r"$(3,3)$"),
        ((3, 2), cz.PAL["orange"], ":",  r"$(3,2)$ [inclined]"),
    ]:
        um, zm = mode_at_r(p16, l, m, rad16)
        ax.semilogy(um, np.maximum(np.abs(zm) / p16["q"], 1e-5), color=col, ls=ls, lw=1.40, label=lbl)
    ax.set_xlim(44.0, float(u16[-1]))
    ax.set_ylim(2e-3, 5e-1)
    cz.no_minor_labels(ax, "y")
    zmax16 = float(np.max(np.abs(p16["xr"][:, 2])))
    ax.set_title(r"3D Precessing $i=45^\circ$ Kerr ($\chi=+0.6$) Modes")
    ax.set_xlabel(r"Retarded time $u\,[M]$ ($r=20\,M$)", labelpad=-1)
    ax.set_ylabel(r"$|r\Psi_4^{\ell m}|/q\;[M^{-1}]$")
    ax.legend(frameon=False, fontsize=6.6, ncol=2, loc="upper left", columnspacing=0.5, handlelength=1.2)
    ax.text(0.97, 0.05, rf"$\max|z|={zmax16:.2f}\,M$" + "\n" + rf"$\max|(2,1)/(2,2)|={rat21:.2f}$",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.9)

    fig.suptitle(r"Iteration 7 Variational GR-PIC EMRI Suite — Continuum Limit, $20\times$ Mass-Ratio Scaling & Spinning Kerr ($\chi = +0.6$)",
                 fontsize=11.0, y=0.970)
    fig.savefig(OUT, dpi=300)
    plt.close(fig)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
