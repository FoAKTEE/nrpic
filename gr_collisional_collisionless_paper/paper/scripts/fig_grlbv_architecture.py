#!/usr/bin/env python3
"""Schematic diagram of the general-relativistic Lagrangian-basis and hybrid packet-BGK architecture."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
import czstyle as cz  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures" / "fig_grlbv_architecture"
INK = "0.15"


def tint(color: str, f: float):
    c = to_rgb(color)
    return tuple(1.0 - f * (1.0 - x) for x in c)


def draw_box(ax, x, y, w, h, title, sub, color, dashed=False, fs_t=7.7, fs_s=6.5):
    ax.add_patch(
        FancyBboxPatch(
            (x - 0.5 * w, y - 0.5 * h),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.09",
            fc=tint(color, 0.12),
            ec=color,
            lw=1.05,
            ls="--" if dashed else "-",
            zorder=2,
        )
    )
    if sub:
        ax.text(x, y + 0.18 * h, title, ha="center", va="center",
                fontsize=fs_t, color=color, weight="bold", zorder=3)
        ax.text(x, y - 0.18 * h, sub, ha="center", va="center",
                fontsize=fs_s, color=INK, linespacing=1.14, zorder=3)
    else:
        ax.text(x, y, title, ha="center", va="center",
                fontsize=fs_t, color=color, weight="bold", zorder=3)


def draw_arrow(ax, x0, y0, x1, y1, color=INK, rad=0.0, dashed=False):
    ax.add_patch(
        FancyArrowPatch(
            (x0, y0), (x1, y1),
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=4.5,head_width=2.3",
            lw=1.0, color=color, ls="--" if dashed else "-",
            shrinkA=1.5, shrinkB=1.5, zorder=2,
        )
    )


def main():
    cz.use_style()
    blue, red, orange, green = cz.PAL["blue"], cz.PAL["red"], cz.PAL["orange"], cz.PAL["green"]

    fig = plt.figure(figsize=(8.0, 5.15))
    ax_flow = cz.inch_axes(fig, 0.14, 0.30, 4.22, 4.55)
    ax_blend = cz.inch_axes(fig, 4.95, 2.95, 2.90, 1.85)
    ax_reg = cz.inch_axes(fig, 4.95, 0.45, 2.90, 1.85)

    # ------------------------------------------------------------------
    # Left panel: Dual-Lagrangian Strang-split 6+1D cycle coupled to Z4c
    # ------------------------------------------------------------------
    ax = ax_flow
    ax.set_xlim(-0.4, 10.0)
    ax.set_ylim(0.0, 10.6)
    ax.axis("off")
    ax.set_title("General-relativistic 6+1D dual-Lagrangian cycle", fontsize=9.8, pad=6)

    draw_box(ax, 5.2, 9.55, 8.6, 1.35,
             "Dynamical 3+1 Z4c spacetime & Darboux coordinates",
             r"ADM fields $(\alpha,\beta^i,\gamma_{ij})$ on AMR mesh; flat measure $\mathrm{d}^3x\,\mathrm{d}^3u$",
             blue)

    draw_box(ax, 5.2, 7.55, 8.6, 1.30,
             r"Geodesic half-kick $\mathcal{K}(\Delta t/2)$ via positive-weight cubature",
             r"Push $\mathbf{u}_q = \bar{\mathbf{u}}_{a,\nu}+\mathbf{L}_{a,\nu}\xi_q$ at fixed $\mathbf{x}_a$; manifestly SPD $\Sigma_{a,\nu}$",
             red)

    draw_box(ax, 2.85, 4.85, 4.35, 2.45,
             "Continuum AP-MFM branch",
             r"Face triad $\hat{e}_{(m)}^i$, speed $\beta_F$" "\n"
             r"1D-sliced vacuum flux $\mathbf{F}^{\rm kin}$" "\n"
             r"Boosted pairing $C^{\rm eb}_{\nu\lambda}$" "\n"
             r"Synge HLLC + Noh blend $w_c$",
             orange, fs_t=7.3, fs_s=6.25)

    draw_box(ax, 7.55, 4.85, 4.35, 2.45,
             "Persistent packet branch",
             r"Stroud degree-5 packets ($Q=14$)" "\n"
             r"Free streaming (zero shear diff.)" "\n"
             r"Cell-BGK Gamma majorant" "\n"
             r"Convex $4$-momentum projection",
             green, fs_t=7.3, fs_s=6.25)

    draw_box(ax, 5.2, 2.25, 8.6, 1.30,
             r"Intra-cell Synge relaxation $\mathcal{C}(\Delta t)$ & half-kick $\mathcal{K}(\Delta t/2)$",
             r"Exact $(m_a, P_{a,i}, \mathcal{E}_a)$ conservation across all optical depths $\sigma/\mu_p \geq 0$",
             red)

    draw_box(ax, 5.2, 0.65, 8.6, 1.05,
             "Conservative B-spline deposition onto Z4c leaf mesh",
             r"Deposits $(E, S_i, S_{ij})$ satisfying energy conditions; horizon/lapse excision",
             blue)

    draw_arrow(ax, 5.2, 8.88, 5.2, 8.22, blue)
    draw_arrow(ax, 3.8, 6.90, 2.85, 6.10, orange)
    draw_arrow(ax, 6.6, 6.90, 7.55, 6.10, green)
    draw_arrow(ax, 2.85, 3.60, 3.8, 2.92, orange)
    draw_arrow(ax, 7.55, 3.60, 6.6, 2.92, green)
    draw_arrow(ax, 5.2, 1.60, 5.2, 1.18, red)
    ax.plot([0.90, 0.20, 0.20], [0.65, 0.65, 9.55], color=blue, lw=1.0, zorder=2)
    draw_arrow(ax, 0.20, 9.55, 0.90, 9.55, blue, rad=0.0)
    ax.text(-0.14, 5.10, r"Feedback $T_{\mu\nu}$", rotation=90, ha="center", va="center",
            fontsize=6.8, color=blue)

    # ------------------------------------------------------------------
    # Top-Right panel: Asymptotic-preserving optical-depth blend weight
    # ------------------------------------------------------------------
    ax = ax_blend
    tau = np.logspace(-3, 2, 300)
    wc = np.exp(-tau)
    pcoll = 1.0 - np.exp(-tau)
    ax.semilogx(tau, wc, "-", color=orange, lw=1.7, label=r"Kinetic weight $w_c = e^{-\tau}$")
    ax.semilogx(tau, pcoll, "--", color=green, lw=1.7, label=r"Collisional / BGK $1 - e^{-\tau}$")
    ax.axvline(1.0, **cz.GUIDE)
    ax.set_xlim(1e-3, 1e2)
    ax.set_ylim(-0.04, 1.12)
    cz.no_minor_labels(ax, "x")
    ax.set_xlabel(r"Cell optical depth $\tau = \Delta x_{\rm prop}/\lambda_{\rm mfp}$", labelpad=-1, fontsize=8.4)
    ax.set_ylabel("Channel weight", fontsize=8.4)
    ax.set_title("Asymptotic-preserving bridge", fontsize=9.4, pad=5)
    ax.legend(loc="center left", fontsize=6.6, frameon=False)

    # ------------------------------------------------------------------
    # Bottom-Right panel: Exact 1D-sliced cutoff geometry on moving face
    # ------------------------------------------------------------------
    ax = ax_reg
    u_perp = np.linspace(0.0, 2.4, 200)
    m_perp = np.sqrt(1.0 + u_perp ** 2)
    for bf, col, ls, lbl in [
        (0.0, blue, ":", r"$\beta_F = 0$"),
        (0.5, orange, "--", r"$\beta_F = 0.5$"),
        (0.85, red, "-", r"$\beta_F = 0.85$"),
    ]:
        gf = 1.0 / np.sqrt(1.0 - bf ** 2)
        ustar = gf * bf * m_perp
        ax.plot(u_perp, ustar, color=col, ls=ls, lw=1.6, label=lbl)
    gf05 = 1.0 / np.sqrt(1.0 - 0.5 ** 2)
    u_cut = gf05 * 0.5 * m_perp
    ax.fill_between(u_perp, u_cut, 4.6, color=orange, alpha=0.10)
    ax.text(1.42, 3.92, r"Outgoing $a \to b$" "\n" r"$u_{(1)} > u_{(1)}^\star$",
            ha="center", va="center", fontsize=6.7, color="0.22")
    ax.set_xlim(0.0, 2.4)
    ax.set_ylim(-0.2, 4.75)
    ax.set_xlabel(r"Transverse momentum $|\mathbf{u}_\perp|$", labelpad=-1, fontsize=8.4)
    ax.set_ylabel(r"Cutoff $u_{(1)}^\star = \Gamma_F\beta_F m_\perp$", fontsize=8.4)
    ax.set_title("Face-triad causal cutoff", fontsize=9.4, pad=5)
    ax.legend(loc="upper left", fontsize=6.8, frameon=False)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(f"{OUT}.{ext}", dpi=300)
    plt.close(fig)
    print(f"Saved {OUT}.{{pdf,png}}")


if __name__ == "__main__":
    main()
