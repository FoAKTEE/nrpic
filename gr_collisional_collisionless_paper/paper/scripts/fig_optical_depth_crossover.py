#!/usr/bin/env python3
"""Four-decade relativistic optical-depth crossover: density, energy, step cost, and energy conservation."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
import czstyle as cz  # noqa: E402

HERE = Path(__file__).resolve().parent
PAPER_DIR = HERE.parent
DP = np.load(PAPER_DIR / "data" / "pbgk_crossover.npz")
OUT = PAPER_DIR / "figures" / "fig_optical_depth_crossover"


def main():
    cz.use_style()
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 5.85))
    fig.subplots_adjust(left=0.105, right=0.98, bottom=0.09, top=0.955, wspace=0.28, hspace=0.33)

    x = DP["xb_cent"]
    D2_w = float(DP["warm_taub_D2"])
    e2_w = float(DP["warm_taub_e2"])
    Vs_w = float(DP["warm_taub_Vs"])
    t_end = 0.65
    x_lo = 0.5 - Vs_w * t_end
    x_hi = 0.5 + Vs_w * t_end
    x_taub = np.array([0.22, x_lo, x_lo, x_hi, x_hi, 0.78])

    # Top-Left: Rest-mass density D(x) across four decades of optical depth
    ax = axes[0, 0]
    ax.plot(x, DP["pbgk_sig0_D_bin"], "-", lw=1.6, color=cz.PAL["blue"], label=r"Cell-BGK ($\sigma/\mu_p=0$)")
    ax.plot(x, DP["mfm_sig0_D_bin"], ":", lw=1.35, color=cz.PAL["blue"], label=r"AP-MFM ($\sigma/\mu_p=0$)")
    ax.plot(x, DP["pbgk_sig2_D_bin"], "-", lw=1.45, color=cz.PAL["orange"], label=r"Cell-BGK ($\sigma/\mu_p=2$)")
    ax.plot(x, DP["pbgk_sig15_D_bin"], "-", lw=1.45, color=cz.PAL["green"], label=r"Cell-BGK ($\sigma/\mu_p=15$)")
    ax.plot(x, DP["pbgk_sig1e4_D_bin"], "-", lw=1.65, color=cz.PAL["red"], label=r"Cell-BGK ($\sigma/\mu_p=10^4$)")
    ax.plot(x, DP["mfm_sig1e4_D_bin"], "-.", lw=1.2, color="0.40", label=r"AP-MFM ($\sigma/\mu_p=10^4$)")
    ax.plot(x_taub, [1.0, 1.0, D2_w, D2_w, 1.0, 1.0], color="k", ls="--", lw=1.25, label="Exact Taub")
    ax.set_xlim(0.22, 0.78)
    ax.set_ylim(0.55, 6.25)
    ax.set_xlabel(r"Position $x$", labelpad=-1)
    ax.set_ylabel(r"Lab rest-mass density $D(x)$")
    ax.legend(ncol=2, loc="upper center", fontsize=6.4, columnspacing=0.65, handlelength=1.35, frameon=False)

    # Top-Right: Lab energy density e(x) across the same four optical depths
    ax = axes[0, 1]
    e_pre = float(np.median(DP["pbgk_sig1e4_e_bin"][(x > 0.23) & (x < 0.34)]))
    ax.plot(x, DP["pbgk_sig0_e_bin"], "-", lw=1.6, color=cz.PAL["blue"], label=r"Cell-BGK ($0$)")
    ax.plot(x, DP["pbgk_sig2_e_bin"], "-", lw=1.45, color=cz.PAL["orange"], label=r"Cell-BGK ($2$)")
    ax.plot(x, DP["pbgk_sig15_e_bin"], "-", lw=1.45, color=cz.PAL["green"], label=r"Cell-BGK ($15$)")
    ax.plot(x, DP["pbgk_sig1e4_e_bin"], "-", lw=1.65, color=cz.PAL["red"], label=r"Cell-BGK ($10^4$)")
    ax.plot(x, DP["mfm_sig1e4_e_bin"], "-.", lw=1.2, color="0.40", label=r"AP-MFM ($10^4$)")
    ax.plot(x_taub, [e_pre, e_pre, e2_w, e2_w, e_pre, e_pre], color="k", ls="--", lw=1.25, label="Exact Taub")
    ax.set_xlim(0.22, 0.78)
    ax.set_ylim(0.75, 6.85)
    ax.set_xlabel(r"Position $x$", labelpad=-1)
    ax.set_ylabel(r"Lab energy density $e(x)$")
    ax.legend(ncol=2, loc="upper center", fontsize=6.6, columnspacing=0.75, handlelength=1.4, frameon=False)

    # Bottom-Left: Normalized compute cost vs optical depth
    ax = axes[1, 0]
    cats = np.arange(4)
    c_ref = float(DP["nrpic_comp_s"][0])
    c_pbgk = DP["pbgk_comp_s"] / c_ref
    c_mfm = DP["mfm_comp_s"] / c_ref
    c_mc = DP["nrpic_comp_s"] / c_ref

    ax.plot(cats, c_pbgk, "o-", color=cz.PAL["red"], ms=5.2, lw=1.6, label="Cell-BGK")
    ax.plot(cats, c_mfm, "s--", color=cz.PAL["orange"], ms=4.8, lw=1.45, label="AP-MFM")
    ax.plot(cats[:3], c_mc[:3], "^:", color=cz.PAL["blue"], ms=5.2, lw=1.45, label="MC PIC")
    ax.plot(cats[2:], c_mc[2:], ":", color=cz.PAL["blue"], lw=1.35)
    ax.plot([cats[3]], [c_mc[3]], "^", color=cz.PAL["blue"], mfc="white", ms=5.8, mew=1.3,
            label="MC (projected)")
    ax.annotate("", xy=(3.0, c_pbgk[3] * 1.45), xytext=(3.0, c_mc[3] * 0.72),
                arrowprops=dict(arrowstyle="<->", color="0.35", lw=1.0))
    speedup = float(c_mc[3] / c_pbgk[3])
    ax.text(2.86, 10.5, rf"{speedup:.0f}$\times$ faster",
            ha="right", va="center", fontsize=7.8, color="0.20")

    ax.set_yscale("log")
    ax.set_xticks(cats)
    ax.set_xticklabels([r"$0$", r"$2$", r"$15$", r"$10^4$"])
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_xlim(-0.35, 3.35)
    ax.set_ylim(0.75, 420.0)
    cz.no_minor_labels(ax, "y")
    ax.set_xlabel(r"Reduced cross section $\sigma/\mu_p$", labelpad=-1)
    ax.set_ylabel(r"Normalized cost $T_{\rm step}/T_{\rm MC}(0)$")
    ax.legend(loc="upper left", fontsize=7.5, frameon=False)

    # Bottom-Right: Global energy conservation error across optical depths
    ax = axes[1, 1]
    floor = 1.0e-16
    e_pbgk = np.maximum(DP["pbgk_de"], floor)
    e_mfm = np.maximum(DP["mfm_de"], floor)
    e_mc = np.maximum(DP["nrpic_de"][:3], floor)

    ax.plot(cats, e_pbgk, "o-", color=cz.PAL["red"], ms=5.2, lw=1.6, label="Cell-BGK")
    ax.plot(cats, e_mfm, "s--", color=cz.PAL["orange"], ms=4.8, lw=1.45, label="AP-MFM")
    ax.plot(cats[:3], e_mc, "^:", color=cz.PAL["blue"], ms=5.2, lw=1.45, label="MC PIC")
    ax.axhline(floor, color="grey", lw=0.9, ls="--", alpha=0.55)
    ax.text(2.15, 2.2e-16, "rounding floor", fontsize=7.0, color="0.35", va="bottom", ha="left")
    ax.set_yscale("log")
    ax.set_xticks(cats)
    ax.set_xticklabels([r"$0$", r"$2$", r"$15$", r"$10^4$"])
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_xlim(-0.35, 3.35)
    ax.set_ylim(3.0e-17, 4.0e-2)
    cz.no_minor_labels(ax, "y")
    ax.set_xlabel(r"Reduced cross section $\sigma/\mu_p$", labelpad=-1)
    ax.set_ylabel(r"Global energy drift $|\Delta E/E_0|$")
    ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.44), fontsize=7.5, frameon=False)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(f"{OUT}.{ext}", dpi=300)
    plt.close(fig)
    print(f"Saved {OUT}.{{pdf,png}}")


if __name__ == "__main__":
    main()
