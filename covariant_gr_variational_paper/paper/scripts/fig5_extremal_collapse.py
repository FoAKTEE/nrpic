#!/usr/bin/env python3
"""Generate Figure 5: Extremal 1+log trumpet degeneracy vs GPG, coupled EMV convergence, Well-Balanced MP, and slowing down."""
import math
import sys
from pathlib import Path
import matplotlib as mpl
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, make_grid2x2_fig, no_minor_labels, save_pub_figure, use_style


def solve_1plog_rn_trumpet(q_over_m):
    m_bh = 1.0
    q_bh = q_over_m * m_bh
    if abs(q_over_m - 1.0) < 1e-15:
        return 1.0, 1.0, 0.0, 0.0
    eps_ext = math.sqrt(max(0.0, 1.0 - q_over_m * q_over_m))
    r_plus = m_bh * (1.0 + eps_ext)
    r_minus = m_bh * (1.0 - eps_ext)

    def f_rn(r):
        return 1.0 - 2.0 * m_bh / r + (q_bh * q_bh) / (r * r)

    def fp_rn(r):
        return 2.0 * m_bh / (r * r) - 2.0 * (q_bh * q_bh) / (r ** 3)

    def res(r):
        ac = 0.125 * r * fp_rn(r)
        return f_rn(r) - (ac * ac - 2.0 * ac)

    lo = max(r_minus + 1e-15, (q_bh * q_bh) / m_bh + 1e-15)
    hi = r_plus - 1e-15
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if res(lo) * res(mid) <= 0.0:
            hi = mid
        else:
            lo = mid
    r_c = 0.5 * (lo + hi)
    alpha_c = 0.125 * r_c * fp_rn(r_c)
    c_sq = 2.0 * alpha_c * (r_c ** 4) * math.exp(-alpha_c)
    return r_plus, r_c, alpha_c, math.sqrt(max(0.0, c_sq))


def compute_mp_throat_sweep():
    m_adm = 1.0
    q_s, m_s = 1.0, 1.0
    chis = np.array([0.50, 0.65, 0.75, 0.80, 0.88, 0.92, 0.95, 0.975, 0.99])
    a_max_list, f_naive_list, f_wb_list = [], [], []
    r_max = 40.0
    n_r = 2000
    r = np.linspace(1e-4, r_max, n_r)
    dr = r[1] - r[0]

    for chi_th in chis:
        b = (2.0 * m_adm) / (3.0 * math.sqrt(3.0) * chi_th)
        q_enc = m_adm * (r ** 3) / ((r * r + b * b) ** 1.5)
        m_ms = q_enc - 0.5 * (q_enc ** 2) / r
        a = 1.0 / np.sqrt(1.0 - 2.0 * m_ms / r)
        e_r = a * q_enc / (r * r)

        dln_a = 0.5 * (a * a - 1.0) / r - 0.5 * (a * a) * (q_enc ** 2) / (r ** 3)
        ln_a = np.zeros_like(r)
        ln_a[-1] = math.log(1.0 - q_enc[-1] / r_max)
        trap = 0.5 * dr * (dln_a[:-1] + dln_a[1:])
        ln_a[:-1] = ln_a[-1] - np.cumsum(trap[::-1])[::-1]
        alpha = np.exp(ln_a)

        da_fd = np.gradient(alpha, dr, edge_order=2)
        f_naive = -m_s * da_fd + q_s * alpha * e_r
        mp_def = 1.0 - (1.0 / a + q_enc / r) ** 2
        f_wb = alpha * ((q_s - m_s) * e_r - m_s * (0.5 * a * a / r) * mp_def)

        a_max_list.append(float(np.max(a)))
        f_naive_list.append(float(np.max(np.abs(f_naive[2:-2]))))
        f_wb_list.append(max(float(np.max(np.abs(f_wb[2:-2]))), 2e-16))

    return chis, np.array(a_max_list), np.array(f_naive_list), np.array(f_wb_list)


def compute_throat_slowing_sweep():
    m_bh = 1.0
    q_s, m_s = 1.25, 1.0
    eps_list = np.logspace(-2.35, -0.35, 14)
    lam_list, drb_list = [], []
    for eps_ext in eps_list:
        qm = math.sqrt(max(0.0, 1.0 - eps_ext * eps_ext))
        q_bh = qm * m_bh
        r_plus = m_bh * (1.0 + eps_ext)

        def e_eff(rv):
            f = 1.0 - 2.0 * m_bh / rv + (q_bh * q_bh) / (rv * rv)
            return math.sqrt(max(0.0, f)) * m_s + (q_s * q_bh) / rv

        r_hi = r_plus + max(6.0 * eps_ext, 0.35)
        r_scan = np.linspace(r_plus + 1e-5 * eps_ext, r_hi, 25000)
        f_arr = 1.0 - 2.0 * m_bh / r_scan + (q_bh * q_bh) / (r_scan * r_scan)
        e_vals = np.sqrt(np.maximum(0.0, f_arr)) * m_s + (q_s * q_bh) / r_scan
        r_b = float(r_scan[int(np.argmax(e_vals))])
        h = 1e-3 * eps_ext
        d2e = (e_eff(r_b + h) - 2.0 * e_eff(r_b) + e_eff(r_b - h)) / (h * h)
        f_b = 1.0 - 2.0 * m_bh / r_b + (q_bh * q_bh) / (r_b * r_b)
        lam = math.sqrt(max(0.0, -(f_b ** 1.5 / m_s) * d2e))
        lam_list.append(lam)
        drb_list.append(r_b - r_plus)
    return eps_list, np.array(lam_list), np.array(drb_list)


def main():
    use_style()
    mpl.rcParams["legend.frameon"] = False
    fig, axes = make_grid2x2_fig()

    # ---- Top-left: Bona-Masso 1+log trumpet degeneracy vs GPG extremal gauge ----
    ax = axes[0, 0]
    eps_vals = np.logspace(-3, 0, 22)
    eps_vals[-1] = 0.999999
    ac_arr, ctr_arr, alpha_ks_arr = [], [], []
    for ep in eps_vals:
        qm = math.sqrt(max(0.0, 1.0 - ep * ep))
        rp, _, ac, ctr = solve_1plog_rn_trumpet(qm)
        ac_arr.append(ac)
        ctr_arr.append(ctr)
        h_ks = (2.0 * rp - qm * qm) / (rp * rp)
        alpha_ks_arr.append(1.0 / math.sqrt(1.0 + h_ks))
    ac_arr = np.array(ac_arr)
    ctr_arr = np.array(ctr_arr)
    alpha_ks_arr = np.array(alpha_ks_arr)

    ax.loglog(eps_vals, np.ones_like(eps_vals), "-", color=PAL["red"], lw=1.6, label=r"GPG $\alpha(R_+)$")
    ax.loglog(eps_vals, alpha_ks_arr, "--", color=PAL["red"], lw=1.4, label=r"Kerr-Schild $\alpha(R_+)$")
    ax.loglog(eps_vals, ctr_arr, "-^", color=PAL["orange"], ms=3.8, markevery=3, label=r"$1+\log$ $C_{\rm tr}/M^2$")
    ax.loglog(eps_vals, ac_arr, "-o", color=PAL["blue"], ms=3.8, markevery=3, label=r"$1+\log$ $\alpha_c$")
    ax.loglog(eps_vals[:16], 0.5 * (eps_vals[:16] ** 2), ":", color="k", lw=1.2, label=r"$\frac{1}{2}\epsilon_{\rm ext}^2$ law")

    ax.set_xlim(1e-3, 1.0)
    ax.set_ylim(2e-7, 4.0)
    ax.set_xticks([1e-3, 1e-2, 1e-1, 1e0])
    ax.set_yticks([1e-6, 1e-4, 1e-2, 1e0])
    no_minor_labels(ax, "x")
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Extremality $\epsilon_{\rm ext} = \sqrt{1 - Q^2/M^2}$", labelpad=1)
    ax.set_ylabel(r"Horizon lapse / constant")
    ax.set_title(r"$1+\log$ freeze-out vs GPG")
    ax.legend(loc="lower right", fontsize=7.4, frameon=False, handlelength=1.5, labelspacing=0.20)

    # ---- Top-right: Self-consistent spherical GPG EMV convergence ----
    ax = axes[0, 1]
    nr_arr = np.array([200.0, 400.0, 800.0])
    ms_err = np.array([8.224047e-4, 2.118389e-4, 5.316911e-5])
    adm_err = np.array([8.91e-6, 2.21e-6, 5.444279e-7])
    q_err = np.array([2.220446e-16, 2.220446e-16, 2.220446e-16])

    nr_guide = np.array([180.0, 850.0])
    ax.loglog(nr_guide, ms_err[0] * ((200.0 / nr_guide) ** 2) * 1.45, **GUIDE, label=r"$\propto N_r^{-2}$")
    ax.loglog(nr_arr, ms_err, "-o", color=PAL["red"], ms=4.8, label=r"$\|m_{\rm MS}^{\rm evol} - m_{\rm MS}^{\rm Ham}\|_\infty$")
    ax.loglog(nr_arr, adm_err, "--s", color=PAL["blue"], ms=4.5, label=r"$|\Delta M|/M$")
    ax.loglog(nr_arr, q_err, ":^", color=PAL["green"], ms=4.8, label=r"$|\Delta Q|$ ($U(1)$)")

    ax.set_xlim(160.0, 1000.0)
    ax.set_ylim(5e-17, 1e-2)
    ax.set_xticks([200, 400, 800])
    ax.get_xaxis().set_major_formatter(mpl.ticker.ScalarFormatter())
    no_minor_labels(ax, "x")
    ax.set_yticks([1e-16, 1e-12, 1e-8, 1e-4])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Radial grid points $N_r$", labelpad=1)
    ax.set_ylabel(r"Conservation residual")
    ax.set_title(r"Coupled GPG EMV ($\nabla_\mu T^{\mu\nu}_{\rm tot} = 0$)")
    ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.44), fontsize=7.5, frameon=False, handlelength=1.6, labelspacing=0.24)

    # ---- Bottom-left: Well-Balanced Majumdar-Papapetrou extremal throat ----
    ax = axes[1, 0]
    chis, _, f_naive, f_wb = compute_mp_throat_sweep()

    ax.semilogy(chis, f_naive, "-o", color=PAL["blue"], ms=4.4, label=r"Centered FD ($-m_s\partial_r\alpha + q_s\alpha E_r$)")
    ax.semilogy(chis, f_wb, "-s", color=PAL["red"], ms=4.4, label=r"Well-Balanced MP split")

    ax.set_xlim(0.48, 1.01)
    ax.set_ylim(8e-17, 2e-2)
    ax.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    ax.set_yticks([1e-16, 1e-12, 1e-8, 1e-4])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Peak throat compactness $\chi_{\rm th} = \max(Q_{\rm enc}/r)$", labelpad=1)
    ax.set_ylabel(r"Static force residual $\|F_r\|_\infty$")
    ax.set_title("Majumdar-Papapetrou balance")
    ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.53), fontsize=7.5, frameon=False, handlelength=1.5, labelspacing=0.25)

    # ---- Bottom-right: Extremal critical slowing down ----
    ax = axes[1, 1]
    eps_s, lam_s, drb_s = compute_throat_slowing_sweep()

    ax.loglog(eps_s, 0.98 * eps_s, **GUIDE, label=r"$\propto \epsilon_{\rm ext} \propto \kappa_+$")
    ax.loglog(eps_s, drb_s, "--s", color=PAL["blue"], ms=4.0, markevery=2, label=r"Barrier offset $(r_b - R_+)/M$")
    ax.loglog(eps_s, lam_s, "-o", color=PAL["red"], ms=4.2, markevery=2, label=r"Lyapunov rate $\lambda_1 M$")

    ax.set_xlim(4e-3, 5e-1)
    ax.set_ylim(2e-3, 4.5)
    ax.set_xticks([1e-2, 1e-1])
    ax.set_yticks([1e-2, 1e-1, 1e0])
    no_minor_labels(ax, "x")
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Extremality $\epsilon_{\rm ext} = \sqrt{1 - Q^2/M^2}$", labelpad=1)
    ax.set_ylabel(r"Threshold scale / rate")
    ax.set_title("Extremal critical slowing down")
    ax.legend(loc="upper left", fontsize=7.6, frameon=False, handlelength=1.6, labelspacing=0.25)

    save_pub_figure(fig, "fig5_extremal_collapse")


if __name__ == "__main__":
    main()
