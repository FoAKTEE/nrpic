#!/usr/bin/env python3
"""Generate Figure 1: Noether obstruction, freezing-lapse horizon causality, and covariant regularizations."""
import sys
from pathlib import Path
import matplotlib as mpl
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, MASK_LINE, PAL, make_row3_fig, no_minor_labels, save_pub_figure, use_style


def wendland_c4_1d(xi):
    s = np.abs(xi)
    q = np.maximum(0.0, 1.0 - s)
    return 1.5 * (q ** 5) * (8.0 * s ** 2 + 5.0 * s + 1.0)


def window_c4(s, r_in, r_out):
    chi = np.zeros_like(s, dtype=float)
    chi[s <= r_in] = 1.0
    mask = (s > r_in) & (s < r_out)
    if np.any(mask):
        w = r_out - r_in
        xi = (s[mask] - r_in) / w
        poly = (xi ** 5) * (126.0 - 420.0 * xi + 540.0 * xi ** 2 - 315.0 * xi ** 3 + 70.0 * xi ** 4)
        chi[mask] = 1.0 - poly
    return chi


def compute_horizon_dec_sweep():
    x = np.linspace(-0.5, 0.5, 201)
    sigma = 0.5
    w_kern = (1.0 - (x / sigma) ** 2) ** 4
    trap_fn = getattr(np, "trapezoid", getattr(np, "trapz", None))
    w_kern /= trap_fn(w_kern, x)
    beta_up = -0.3 * np.ones_like(x)
    gamma_dn = 2.0 * np.ones_like(x)
    gamma_up = 0.5 * np.ones_like(x)
    v_coord = 0.05

    alpha_mins = np.logspace(-4, -1, 16)
    sm_j = []
    sm_s = []
    can_j = []
    can_s = []
    supp = w_kern > 1e-4 * np.max(w_kern)

    for amin in alpha_mins:
        alpha = amin + (0.6 - amin) * 0.5 * (1.0 + np.tanh(20.0 * (x + 0.05)))
        g00 = -alpha ** 2 + gamma_dn * beta_up ** 2
        g01 = gamma_dn * beta_up
        g11 = gamma_dn

        gbar00 = trap_fn(w_kern * g00, x)
        gbar01 = trap_fn(w_kern * g01, x)
        gbar11 = trap_fn(w_kern * g11, x)
        norm2 = -(gbar00 + 2.0 * gbar01 * v_coord + gbar11 * v_coord ** 2)
        p0_up = 1.0 / np.sqrt(norm2)
        p1_up = p0_up * v_coord

        rho_sm = (alpha * p0_up / np.sqrt(gamma_dn)) * w_kern
        j_dn_sm = ((g01 * p0_up + g11 * p1_up) / np.sqrt(gamma_dn)) * w_kern
        j_norm_sm = np.sqrt(gamma_up * j_dn_sm ** 2)
        s_tr_sm = gamma_dn * (p0_up * (v_coord + beta_up) ** 2 / (alpha * np.sqrt(gamma_dn))) * w_kern

        sm_j.append(float(np.max(j_norm_sm[supp] / rho_sm[supp])))
        sm_s.append(float(np.max(s_tr_sm[supp] / rho_sm[supp])))

        px_cov = 1.0
        w_eul = np.sqrt(1.0 + gamma_up * px_cov ** 2)
        can_j.append(float(np.max(np.sqrt(gamma_up * px_cov ** 2) / w_eul)))
        can_s.append(float(np.max((gamma_up * px_cov ** 2) / (w_eul ** 2))))

    return alpha_mins, np.array(sm_s), np.array(sm_j), np.array(can_s), np.array(can_j)


def main():
    use_style()
    mpl.rcParams["legend.frameon"] = False
    fig, axes = make_row3_fig()

    # ---- Left panel: Noether's 2nd theorem pointwise vs integrated conservation ----
    ax = axes[0]
    sigmas = np.array([0.05, 0.10, 0.20, 0.40])
    coord_pt_l1 = np.array([1.843901e-3, 3.689253e-3, 7.387336e-3, 1.484242e-2])
    naive_pt_l1 = np.array([1.456492e-3, 2.914730e-3, 5.842995e-3, 1.179584e-2])
    coord_int = np.array([1.488920e-10, 1.446737e-9, 1.432806e-9, 4.697688e-9])
    tube_pt_l1 = np.array([2.424805e-8, 9.513329e-9, 5.760662e-9, 5.342904e-9])

    sig_guide = np.array([0.05, 0.40])
    ax.loglog(
        sig_guide,
        0.052 * sig_guide,
        color="k",
        lw=1.1,
        ls="--",
        label=r"$\propto \sigma$",
    )
    ax.loglog(
        sigmas,
        coord_pt_l1,
        "-o",
        color=PAL["blue"],
        ms=4.5,
        label=r"Smeared ($\|\nabla\cdot T\|_{L^1}$)",
    )
    ax.loglog(
        sigmas,
        naive_pt_l1,
        "--s",
        color=PAL["orange"],
        ms=4.2,
        label=r"Center-eval. ($\|\nabla\cdot T\|_{L^1}$)",
    )
    ax.loglog(
        sigmas,
        tube_pt_l1,
        "-^",
        color=PAL["red"],
        ms=4.8,
        label=r"4D worldtube ($\|\nabla\cdot T\|_{L^1}$)",
    )
    ax.loglog(
        sigmas,
        coord_int,
        ":o",
        color=PAL["blue"],
        mfc="white",
        ms=4.5,
        label=r"Smeared ($|\int\nabla\cdot T|$)",
    )

    ax.set_xlim(0.04, 0.50)
    ax.set_ylim(3e-11, 2e-1)
    ax.set_xticks([0.05, 0.1, 0.2, 0.4])
    ax.get_xaxis().set_major_formatter(mpl.ticker.ScalarFormatter())
    no_minor_labels(ax, "x")
    ax.set_yticks([1e-10, 1e-8, 1e-6, 1e-4, 1e-2])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Smoothing width $\sigma\,[M_0]$", labelpad=1)
    ax.set_ylabel(r"Divergence residual $\|\nabla_\mu T^\mu{}_\nu\|$")
    ax.set_title("Noether conservation audit")
    ax.legend(loc="center left", bbox_to_anchor=(0.01, 0.48), fontsize=7.6, frameon=False, handlelength=1.6, labelspacing=0.25)

    # ---- Center panel: Freezing-lapse horizon DEC blowup vs canonical regularity ----
    ax = axes[1]
    alpha_mins, sm_s, sm_j, can_s, can_j = compute_horizon_dec_sweep()

    ax.axhspan(1.0, 1e8, color="grey", alpha=0.10, zorder=0)
    ax.axhline(1.0, color="k", lw=1.0, ls=":", zorder=1)
    ax.text(1.4e-4, 1.55, "DEC bound", fontsize=8.0, color="k")

    ax.loglog(
        alpha_mins,
        sm_s,
        "-",
        color=PAL["blue"],
        lw=1.6,
        label=r"Smeared $S/\rho_H$",
    )
    ax.loglog(
        alpha_mins,
        sm_j,
        "--",
        color=PAL["blue"],
        lw=1.5,
        label=r"Smeared $\|S_i\|/\rho_H$",
    )
    ax.loglog(
        alpha_mins,
        can_j,
        "--",
        color=PAL["red"],
        lw=1.6,
        label=r"Darboux $\|S_i\|/\rho_H$",
    )
    ax.loglog(
        alpha_mins,
        can_s,
        "-",
        color=PAL["red"],
        lw=1.6,
        label=r"Darboux $S/\rho_H$",
    )

    ax.set_xlim(1e-4, 1e-1)
    ax.set_ylim(1e-1, 4e7)
    ax.set_xticks([1e-4, 1e-3, 1e-2, 1e-1])
    ax.set_yticks([1e-1, 1e1, 1e3, 1e5, 1e7])
    no_minor_labels(ax, "x")
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Minimum horizon lapse $\alpha_{\min}$", labelpad=1)
    ax.set_ylabel(r"Eulerian source ratio")
    ax.set_title("Freezing-lapse causality")
    ax.legend(loc="upper right", fontsize=7.8, frameon=False, handlelength=1.6, labelspacing=0.25)

    # ---- Right panel: Nonlinear puncture split & compact horizon support ----
    ax = axes[2]
    # Compact body inside apparent horizon r = 2 M0 (center at r_p = 1.60 M0)
    r_p = 1.60
    r_grid = np.linspace(0.60, 2.60, 500)
    dx_r = r_grid - r_p

    # Factored Riemann-normal distance s_pos >= 0 across r = 1.60 M0 in Kerr-Schild
    h_ks = 1.0 / r_p
    gamma_rr = 1.0 + 2.0 * h_ks
    u_r_cov = -0.85
    m_rr = gamma_rr + u_r_cov ** 2
    gamma_rrr = -h_ks / (r_p * gamma_rr)
    dx_tilde = dx_r + 0.5 * gamma_rrr * (dx_r ** 2)
    s_pos = np.sqrt(m_rr * (dx_tilde ** 2))

    r_in, r_out = 0.25, 0.75
    chi_w = window_c4(s_pos, r_in, r_out)
    # Cusp-like self-potential profile matching outside R_out and flat inside R_in
    phi_tot = 1.0 / (1.0 + 1.8 * s_pos)
    phi_reg = (1.0 - chi_w) * phi_tot

    sigma_tube = 0.30
    w_tube = wendland_c4_1d(dx_r / sigma_tube) / 1.5  # peak = 1.0 at center
    w_gauss = np.exp(-0.5 * (dx_r / (0.5 * sigma_tube)) ** 2)

    ax.axvline(2.0, **MASK_LINE)
    ax.axvspan(2.0, 2.60, color=PAL["orange"], alpha=0.10, zorder=0)
    ax.text(2.04, 1.34, r"$r = 2M_0$", fontsize=8.0, color="dimgrey")
    ax.text(2.04, 1.16, "Exterior", fontsize=7.8, color="dimgrey")

    ax.plot(r_grid, phi_tot, ":", color=PAL["blue"], lw=1.6, label=r"Full cusp $\Phi$")
    ax.plot(r_grid, phi_reg, "-", color=PAL["red"], lw=1.7, label=r"Regular $\Phi^{\mathcal{R}}$")
    ax.plot(r_grid, w_tube, "-", color=PAL["green"], lw=1.5, label=r"Wendland $w(\xi)$")
    ax.plot(r_grid, w_gauss, "--", color=PAL["orange"], lw=1.4, label=r"Gaussian tail")

    ax.set_xlim(0.60, 2.60)
    ax.set_ylim(-0.06, 1.54)
    ax.set_xticks([0.8, 1.2, 1.6, 2.0, 2.4])
    ax.set_yticks([0.0, 0.5, 1.0, 1.5])
    ax.set_xlabel(r"Radius $r\,[M_0]$", labelpad=1)
    ax.set_ylabel(r"Normalized profile")
    ax.set_title("Puncture & horizon")
    ax.legend(loc="upper left", fontsize=7.6, frameon=False, handlelength=1.5, labelspacing=0.22)

    save_pub_figure(fig, "fig1_noether_worldtube_horizon")


if __name__ == "__main__":
    main()
