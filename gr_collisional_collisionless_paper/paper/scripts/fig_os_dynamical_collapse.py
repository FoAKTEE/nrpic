#!/usr/bin/env python3
"""Dynamical 3+1 Oppenheimer-Snyder dust collapse and fifty-cycle strong scaling."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
import czstyle as cz  # noqa: E402
from nrpic import oppenheimer_snyder as _osn  # noqa: E402

HERE = Path(__file__).resolve().parent
PAPER_DIR = HERE.parent
D3 = np.load(PAPER_DIR / "data" / "suite3_os_collapse.npz")
DH = np.load(PAPER_DIR / "data" / "hybrid_speed_accuracy.npz")
OUT = PAPER_DIR / "figures" / "fig_os_dynamical_collapse"


def main():
    cz.use_style()
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 5.85))
    fig.subplots_adjust(left=0.10, right=0.925, bottom=0.09, top=0.955, wspace=0.33, hspace=0.33)

    # Top-Left: Central lapse alpha_c(tau_c) vs Staley moving-puncture lower bound
    ax = axes[0, 0]
    tau_col = float(D3["tau_collapse"])
    tau_hyb = DH["s3_hyb_n26_tau_probe"]
    tt = np.linspace(0.0, min(float(np.max(tau_hyb)), 0.99 * tau_col), 350)
    a_ll = np.array([float(_osn.staley_lower_bound(x_t)) for x_t in tt])

    ax.plot(D3["s3_grlbv_n20_tau_probe"], D3["s3_grlbv_n20_alp_probe"], "-.", lw=1.35,
            color=cz.PAL["green"], label=r"MFM ($4160$)")
    ax.plot(DH["s3_opt_n26_tau_probe"], DH["s3_opt_n26_alp_probe"], ":", lw=1.65,
            color=cz.PAL["orange"], label=r"MFM ($9328$)")
    ax.plot(DH["s3_nrp_n26_tau_probe"], DH["s3_nrp_n26_alp_probe"], "--", lw=1.55,
            color=cz.PAL["blue"], label=r"MC PIC ($9328$)")
    ax.plot(tau_hyb, DH["s3_hyb_n26_alp_probe"], "-", lw=1.55,
            color=cz.PAL["red"], label=r"Cold packets ($9328$)")
    ax.plot(tt, a_ll, label=r"Staley $1+\log$ bound", **cz.GUIDE)
    ax.set_xlim(0.0, 12.6)
    ax.set_ylim(-0.02, 1.06)
    ax.set_xlabel(r"Central proper time $\tau_c\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Central lapse $\alpha_c$")
    ax.legend(loc="upper right", fontsize=7.0, frameon=False)

    # Top-Right: Apparent-horizon mass M_AH(t) & excised rest-mass fraction
    ax = axes[0, 1]
    M_rest = float(D3["M_rest"])
    h_tr = []
    h_tr.append(ax.plot(DH["s3_opt_n26_ah_t"], DH["s3_opt_n26_ah_M"], ":", lw=1.7,
                        color=cz.PAL["orange"], label=r"MFM $M_{\rm AH}$")[0])
    h_tr.append(ax.plot(DH["s3_nrp_n26_ah_t"], DH["s3_nrp_n26_ah_M"], "--", lw=1.55,
                        color=cz.PAL["blue"], label=r"MC PIC $M_{\rm AH}$")[0])
    h_tr.append(ax.plot(DH["s3_hyb_n26_ah_t"], DH["s3_hyb_n26_ah_M"], "-", lw=1.55,
                        color=cz.PAL["red"], label=r"Packets $M_{\rm AH}$")[0])
    ax.axhline(1.0, **cz.GUIDE)
    ax.set_xlim(14.0, 25.0)
    ax.set_ylim(0.996, 1.003)
    ax.set_xlabel(r"Coordinate time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Horizon mass $M_{\rm AH}\,[M]$")

    ax2 = ax.twinx()
    h_tr.append(ax2.plot(DH["s3_opt_n26_t_nrp"], DH["s3_opt_n26_m_excised"] / M_rest, "-.",
                         lw=1.35, color=cz.PAL["green"], label=r"$M_{\rm exc}/M_0$ (right)")[0])
    ax2.set_ylim(-0.04, 1.08)
    ax2.tick_params(which="both", direction="in", labelcolor=cz.PAL["green"])
    ax2.set_ylabel(r"Excised mass fraction $M_{\rm exc}/M_0$", color=cz.PAL["green"])
    ax.legend(handles=h_tr, loc="lower left", fontsize=6.7, frameon=False)

    # Bottom-Left: Z4c Hamiltonian and momentum constraint norms
    ax = axes[1, 0]
    ax.semilogy(DH["s3_opt_n26_t_z4c"], np.maximum(DH["s3_opt_n26_H_l2"], 1.0e-8), ":", lw=1.7,
                color=cz.PAL["orange"], label=r"MFM $\|\mathcal{H}\|_2$")
    ax.semilogy(DH["s3_hyb_n26_t_z4c"], np.maximum(DH["s3_hyb_n26_H_l2"], 1.0e-8), "-", lw=1.55,
                color=cz.PAL["red"], label=r"Packets $\|\mathcal{H}\|_2$")
    ax.semilogy(DH["s3_opt_n26_t_z4c"], np.maximum(DH["s3_opt_n26_M_l2"], 1.0e-8), "-.", lw=1.45,
                color=cz.PAL["blue"], label=r"MFM $\|\mathcal{M}\|_2$")
    ax.semilogy(DH["s3_hyb_n26_t_z4c"], np.maximum(DH["s3_hyb_n26_M_l2"], 1.0e-8), "--", lw=1.4,
                color=cz.PAL["green"], label=r"Packets $\|\mathcal{M}\|_2$")
    ax.axvline(float(DH["s3_hyb_n26_t_AH"]), **cz.GUIDE)
    ax.text(float(DH["s3_hyb_n26_t_AH"]) - 0.5, 4.5, r"$t_{\rm AH}$", ha="right", va="top",
            fontsize=7.2, color="0.25")
    ax.set_xlim(0.0, 25.0)
    ax.set_ylim(2.0e-4, 1.5e1)
    cz.no_minor_labels(ax, "y")
    ax.set_xlabel(r"Coordinate time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Z4c constraint $L_2$ norm")
    ax.legend(loc="lower right", ncol=2, columnspacing=0.65, fontsize=6.6, frameon=False)

    # Bottom-Right: Fifty-cycle Kerr strong scaling (dimensionless compute ratio)
    ax = axes[1, 1]
    nlat = DH["sc_ncubes"]
    t_norm = float(DH["sc_mfm_comp_s"][0])
    r_mfm = DH["sc_mfm_comp_s"] / t_norm
    r_hyb = DH["sc_hyb_comp_s"] / t_norm
    r_mc = DH["sc_mc_comp_s"] / t_norm
    ax.semilogy(nlat, r_mfm, "s-", color=cz.PAL["orange"], ms=5.2, lw=1.6,
                label=r"Continuum MFM ($N_{\rm lat}^3$)")
    ax.semilogy(nlat, r_hyb, "o-", color=cz.PAL["red"], ms=5.2, lw=1.65,
                label=r"Stroud packets ($Q=14$)")
    ax.semilogy(nlat, r_mc, "^:", color=cz.PAL["blue"], ms=5.0, lw=1.45,
                label=r"MC PIC (matched $N$)")
    spd = float(r_mfm[-1] / r_hyb[-1])
    ax.annotate("", xy=(30.0, r_hyb[-1] * 1.35), xytext=(30.0, r_mfm[-1] * 0.74),
                arrowprops=dict(arrowstyle="<->", color="0.35", lw=1.0))
    ax.text(29.0, float(np.sqrt(r_mfm[-1] * r_hyb[-1])), rf"{spd:.0f}$\times$ faster",
            ha="right", va="center", fontsize=7.6, color="0.20")
    ax.set_xticks(nlat)
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_xlim(8.5, 31.8)
    ax.set_ylim(0.03, 18.0)
    cz.no_minor_labels(ax, "y")
    ax.set_xlabel(r"Initialization lattice $N_{\rm lat}$", labelpad=-1)
    ax.set_ylabel(r"Normalized cost $T_{50}/T_{\rm MFM}(10)$")
    ax.legend(loc="lower left", bbox_to_anchor=(0.02, 0.28), fontsize=7.0, frameon=False)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(f"{OUT}.{ext}", dpi=300)
    plt.close(fig)
    print(f"Saved {OUT}.{{pdf,png}}")


if __name__ == "__main__":
    main()
