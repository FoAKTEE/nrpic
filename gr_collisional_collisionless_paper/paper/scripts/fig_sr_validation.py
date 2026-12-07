#!/usr/bin/env python3
"""Special-relativistic verification: warm-wave convergence, boosted pairing, collisionless beams, and Taub shock."""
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
D1 = np.load(PAPER_DIR / "data" / "suite1_sr_flat.npz")
DH = np.load(PAPER_DIR / "data" / "hybrid_speed_accuracy.npz")
OUT = PAPER_DIR / "figures" / "fig_sr_validation"


def main():
    cz.use_style()
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 5.85))
    fig.subplots_adjust(left=0.135, right=0.98, bottom=0.09, top=0.955, wspace=0.28, hspace=0.33)

    # Top-Left: Warm-wave convergence under spatial refinement
    ax = axes[0, 0]
    h = D1["s1b_h"]
    err = D1["s1b_l1_D"]
    p_fit = float(D1["s1b_p_fit"])
    ax.loglog(h, err, "o-", color=cz.PAL["red"], ms=5.2, lw=1.65,
              label=rf"Warm wave $L_1(D)$ (slope {p_fit:.2f})")
    ax.loglog(h, err[0] * (h / h[0]) ** 2, label=r"$\propto h^2$ scaling", **cz.GUIDE)
    ax.set_xticks([1.0 / 16.0, 1.0 / 12.0, 1.0 / 8.0])
    ax.set_xticklabels(["1/16", "1/12", "1/8"])
    cz.no_minor_labels(ax, "x")
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_ylim(1.0e-5, 1.0e-4)
    ax.set_yticks([1.0e-5, 2.0e-5, 5.0e-5, 1.0e-4])
    ax.set_yticklabels([r"$10^{-5}$", r"$2\times 10^{-5}$", r"$5\times 10^{-5}$", r"$10^{-4}$"])
    cz.no_minor_labels(ax, "y")
    ax.set_xlabel(r"Element spacing $h$", labelpad=1)
    ax.set_ylabel(r"Density error $L_1(D - D_{\rm ref})$")
    ax.legend(loc="upper left", fontsize=7.6, frameon=False)

    # Top-Right: Oblique boosted two-stream pairing (covariant face-frame vs velocity-only)
    ax = axes[0, 1]
    u_boost = D1["boosts"]
    ax.axhline(1.0, **cz.GUIDE, label="Exact separation")
    ax.plot(u_boost, D1["s1a_sep_cov"], "o-", color=cz.PAL["red"], ms=5.2, lw=1.65,
            label=r"Covariant $C^{\rm eb}$ separation")
    ax.plot(u_boost, D1["s1a_sep_von"], "s--", color=cz.PAL["blue"], ms=5.0, lw=1.55,
            label=r"Unboosted $v$-only separation")
    ax.plot(u_boost, D1["s1a_trS_ratio_cov"], "^:", color=cz.PAL["green"], ms=4.8, lw=1.4,
            label=r"Covariant $\mathrm{Tr}\,\Sigma/\mathrm{Tr}\,\Sigma_0$")
    ax.set_xlim(0.65, 3.15)
    ax.set_ylim(0.84, 1.24)
    ax.set_xticks([0.8, 1.5, 3.0])
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_xlabel(r"Bulk stream boost $|\bar{\mathbf{u}}|$", labelpad=-1)
    ax.set_ylabel("Normalized stream metric")
    ax.legend(loc="upper left", fontsize=6.9, frameon=False)

    # Bottom-Left: Collisionless (sigma=0) 3D colliding beams at t = 0.55
    ax = axes[1, 0]
    xb = DH["s1d_xb_cent"]
    ex0 = DH["s1d_exact_colless_D_bin"]
    mfm0 = DH["s1d_mfm_sig0_D_bin"]
    scp0 = DH["s1d_hybrid_sig0_D_bin"]
    ax.plot(xb, ex0, color="k", ls="--", lw=1.4, label="Exact characteristic")
    ax.plot(xb, mfm0, ":", color=cz.PAL["orange"], lw=1.6, label=r"Continuum MFM ($2400$)")
    ax.plot(xb, scp0, "-", color=cz.PAL["red"], lw=1.65, label=r"Stroud packets ($33600$)")
    ax.set_xlim(0.08, 0.92)
    ax.set_ylim(-0.08, 3.45)
    ax.set_xlabel(r"Position $x$", labelpad=-1)
    ax.set_ylabel(r"Lab rest-mass density $D(x)$")
    ax.legend(loc="upper center", ncol=1, fontsize=7.2, frameon=False)

    # Bottom-Right: Optically thick relativistic shock (sigma/mu_p = 10^4) vs exact Taub jump
    ax = axes[1, 1]
    D2 = float(DH["s1d_taub_D2"])
    Vs = float(DH["s1d_taub_Vs"])
    t_end = 0.55
    x_lo = 0.5 - Vs * t_end
    x_hi = 0.5 + Vs * t_end
    xs_m = D1["s1d_xs_1e4"]
    Ds_m = D1["s1d_Ds_1e4"]
    order = np.argsort(xs_m)
    ax.plot(xs_m[order], Ds_m[order], ".", color=cz.PAL["orange"], ms=1.8, alpha=0.45,
            rasterized=True, label="Element samples")
    ax.plot(xb, DH["s1d_mfm_sig1e4_D_bin"], "-", color=cz.PAL["red"], lw=1.65,
            label="AP-MFM binned profile")
    ax.plot([0.22, x_lo, x_lo, x_hi, x_hi, 0.78], [1.0, 1.0, D2, D2, 1.0, 1.0],
            color="k", ls="--", lw=1.4, label="Exact Taub shock")
    ax.set_xlim(0.22, 0.78)
    ax.set_ylim(0.4, 5.85)
    ax.set_xlabel(r"Position $x$", labelpad=-1)
    ax.set_ylabel(r"Lab rest-mass density $D(x)$")
    ax.legend(loc="upper center", fontsize=7.2, frameon=False)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(f"{OUT}.{ext}", dpi=300)
    plt.close(fig)
    print(f"Saved {OUT}.{{pdf,png}}")


if __name__ == "__main__":
    main()
