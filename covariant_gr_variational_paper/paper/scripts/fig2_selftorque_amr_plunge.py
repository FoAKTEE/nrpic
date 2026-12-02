#!/usr/bin/env python3
"""Generate Figure 2: Weak-field self-torque elimination, 2:1 AMR crossing, 80-orbit symplecticity, and plunge QNMs."""
import math
import sys
from pathlib import Path
import matplotlib as mpl
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, MASK_LINE, PAL, make_grid2x2_fig, no_minor_labels, save_pub_figure, use_style

try:
    from scipy.special import sph_harm_y as _sph_harm_y

    def eval_ylm(l_val, m_val, theta, phi):
        return _sph_harm_y(l_val, m_val, theta, phi)
except ImportError:
    from scipy.special import sph_harm as _sph_harm

    def eval_ylm(l_val, m_val, theta, phi):
        return _sph_harm(m_val, l_val, phi, theta)


def cubic_bspline(u):
    au = np.abs(u)
    out = np.zeros_like(au, dtype=float)
    m1 = au < 1.0
    m2 = (au >= 1.0) & (au < 2.0)
    out[m1] = (2.0 / 3.0) - au[m1] ** 2 + 0.5 * au[m1] ** 3
    out[m2] = ((2.0 - au[m2]) ** 3) / 6.0
    return out


def cubic_bspline_deriv(u):
    au = np.abs(u)
    sg = np.sign(u)
    out = np.zeros_like(au, dtype=float)
    m1 = au < 1.0
    m2 = (au >= 1.0) & (au < 2.0)
    out[m1] = (-2.0 * au[m1] + 1.5 * au[m1] ** 2) * sg[m1]
    out[m2] = -0.5 * ((2.0 - au[m2]) ** 2) * sg[m2]
    return out


def compute_amr_interface_profile():
    n_f = 80
    dx_f = 0.1
    x_f = np.arange(n_f) * dx_f
    n_c = 40
    mu_screen = 0.8
    q_coup = 1e-2

    p_c = np.zeros((n_f, n_c))
    mask_ref = {-2: 0.125, -1: 0.5, 0: 0.75, 1: 0.5, 2: 0.125}
    for ic in range(n_c):
        if_center = 2 * ic
        for k, val in mask_ref.items():
            p_c[(if_center + k) % n_f, ic] += val

    coarse_cols = p_c[:, :20]
    fine_rem_weights = np.sum(p_c[:, 20:], axis=1)
    active_fine_idx = np.where(fine_rem_weights > 1e-12)[0]
    fine_cols = np.zeros((n_f, len(active_fine_idx)))
    for col_k, f_idx in enumerate(active_fine_idx):
        fine_cols[f_idx, col_k] = fine_rem_weights[f_idx]

    p_amr = np.hstack([coarse_cols, fine_cols])
    l_neg_f = np.zeros((n_f, n_f))
    for i in range(n_f):
        l_neg_f[i, i] = 2.0 / (dx_f ** 2) + mu_screen ** 2
        l_neg_f[i, (i - 1) % n_f] = -1.0 / (dx_f ** 2)
        l_neg_f[i, (i + 1) % n_f] = -1.0 / (dx_f ** 2)

    a_f = dx_f * l_neg_f
    a_amr = p_amr.T @ a_f @ p_amr

    z_scan = np.linspace(2.6, 5.4, 141)
    f_unsub = np.zeros_like(z_scan)
    f_split = np.zeros_like(z_scan)
    for idx, z in enumerate(z_scan):
        dist = (x_f - z + 4.0) % 8.0 - 4.0
        u_bs = dist / dx_f
        w_bs = cubic_bspline(u_bs)
        dw_bs = cubic_bspline_deriv(u_bs) / dx_f

        b_leaf = q_coup * w_bs
        phi_unsub = p_amr @ np.linalg.solve(a_amr, p_amr.T @ b_leaf)
        f_unsub[idx] = max(abs(q_coup * float(phi_unsub @ dw_bs)), 1e-20)

        phi_loc = np.linalg.solve(a_f, b_leaf)
        b_eff = p_amr.T @ (b_leaf - a_f @ phi_loc)
        phi_tilde = p_amr @ np.linalg.solve(a_amr, b_eff)
        f_split[idx] = max(abs(q_coup * float(phi_tilde @ dw_bs)), 1e-20)

    return z_scan - 4.0, f_unsub, f_split


def compute_80orbit_temporal_histories():
    m_bh = 1.0
    m_p = 1e-2
    r0 = 8.0 * m_bh
    r_iso0 = 0.5 * ((r0 - m_bh) + math.sqrt((r0 - m_bh) ** 2 - m_bh ** 2))
    u_m0 = m_bh / (2.0 * r_iso0)
    psi0 = 1.0 + u_m0
    alpha0 = (1.0 - u_m0) / psi0
    p_y0 = m_p * r0 / (r_iso0 * math.sqrt(r0 / m_bh - 3.0))
    omega_w = 0.16

    def grad_h(q_vec, p_vec, z_vec, pi_vec):
        if (
            not (np.all(np.isfinite(q_vec)) and np.all(np.isfinite(p_vec)) and np.all(np.isfinite(z_vec)) and np.all(np.isfinite(pi_vec)))
            or float(np.max(np.abs(q_vec))) > 1e6
            or float(np.max(np.abs(p_vec))) > 1e6
            or float(np.max(np.abs(z_vec))) > 1e6
            or float(np.max(np.abs(pi_vec))) > 1e6
        ):
            z2 = np.full(2, np.nan)
            return z2, z2, z2, z2
        r_iso = max(math.hypot(float(q_vec[0]), float(q_vec[1])), 1e-8)
        u_m = m_bh / (2.0 * r_iso)
        psi = 1.0 + u_m
        alpha = (1.0 - u_m) / psi
        dpsi_dr = -u_m / r_iso
        dalpha_dr = (2.0 * u_m / r_iso) / (psi ** 2)
        p2 = float(p_vec[0] * p_vec[0] + p_vec[1] * p_vec[1])
        gam_n = math.sqrt(m_p ** 2 + p2 / (psi ** 4))
        dq = (alpha / (psi ** 4 * gam_n)) * p_vec
        dginv_dr = -4.0 * (psi ** (-5)) * dpsi_dr
        dh_dr = dalpha_dr * gam_n + (alpha / (2.0 * gam_n)) * p2 * dginv_dr
        dp = -(dh_dr * (q_vec / r_iso) + m_p * (omega_w ** 2) * (q_vec - z_vec))
        dz = pi_vec / m_p
        dpi = m_p * (omega_w ** 2) * (q_vec - z_vec)
        return dq, dp, dz, dpi

    v_orb0 = (alpha0 / (psi0 ** 4 * math.sqrt(m_p ** 2 + p_y0 ** 2 / psi0 ** 4))) * p_y0
    omega_c = v_orb0 / r_iso0
    q_init = np.array([r_iso0, 0.0])
    p_init = np.array([0.0, p_y0])
    z_init = np.array([r_iso0, 0.0])
    pi_init = np.array([0.0, m_p * r_iso0 * omega_c])
    j0 = (q_init[0] * p_init[1] - q_init[1] * p_init[0]) + (z_init[0] * pi_init[1] - z_init[1] * pi_init[0])

    dt_c = 0.35
    t_orb = 2.0 * math.pi / omega_c
    n_steps = int(round(80.0 * t_orb / dt_c))
    stride = 80

    # Asynchronous Lie split
    q_s, p_s, z_s, pi_s = q_init.copy(), p_init.copy(), z_init.copy(), pi_init.copy()
    orb_async, err_async = [], []
    for step_idx in range(n_steps):
        dq1, dp1, _, _ = grad_h(q_s, p_s, z_s, pi_s)
        dq2, dp2, _, _ = grad_h(q_s + 0.5 * dt_c * dq1, p_s + 0.5 * dt_c * dp1, z_s, pi_s)
        dq3, dp3, _, _ = grad_h(q_s + 0.5 * dt_c * dq2, p_s + 0.5 * dt_c * dp2, z_s, pi_s)
        dq4, dp4, _, _ = grad_h(q_s + dt_c * dq3, p_s + dt_c * dp3, z_s, pi_s)
        qn = q_s + (dt_c / 6.0) * (dq1 + 2 * dq2 + 2 * dq3 + dq4)
        pn = p_s + (dt_c / 6.0) * (dp1 + 2 * dp2 + 2 * dp3 + dp4)
        _, _, dz1, dpi1 = grad_h(q_s, p_s, z_s, pi_s)
        _, _, dz2, dpi2 = grad_h(q_s, p_s, z_s + 0.5 * dt_c * dz1, pi_s + 0.5 * dt_c * dpi1)
        _, _, dz3, dpi3 = grad_h(q_s, p_s, z_s + 0.5 * dt_c * dz2, pi_s + 0.5 * dt_c * dpi2)
        _, _, dz4, dpi4 = grad_h(q_s, p_s, z_s + dt_c * dz3, pi_s + dt_c * dpi3)
        zn = z_s + (dt_c / 6.0) * (dz1 + 2 * dz2 + 2 * dz3 + dz4)
        pin = pi_s + (dt_c / 6.0) * (dpi1 + 2 * dpi2 + 2 * dpi3 + dpi4)
        if not (np.all(np.isfinite(qn)) and math.hypot(float(qn[0]), float(qn[1])) <= 1e3):
            break
        q_s, p_s, z_s, pi_s = qn, pn, zn, pin
        if step_idx % 25 == 0:
            jc = (q_s[0] * p_s[1] - q_s[1] * p_s[0]) + (z_s[0] * pi_s[1] - z_s[1] * pi_s[0])
            val = max(abs(jc - j0) / abs(j0), 1e-16)
            if val <= 10.0:
                orb_async.append((step_idx + 1) * dt_c / t_orb)
                err_async.append(val)

    # Synchronous RK4
    q_r, p_r, z_r, pi_r = q_init.copy(), p_init.copy(), z_init.copy(), pi_init.copy()
    orb_rk, err_rk = [], []
    for step_idx in range(n_steps):
        dq1, dp1, dz1, dpi1 = grad_h(q_r, p_r, z_r, pi_r)
        dq2, dp2, dz2, dpi2 = grad_h(
            q_r + 0.5 * dt_c * dq1, p_r + 0.5 * dt_c * dp1, z_r + 0.5 * dt_c * dz1, pi_r + 0.5 * dt_c * dpi1
        )
        dq3, dp3, dz3, dpi3 = grad_h(
            q_r + 0.5 * dt_c * dq2, p_r + 0.5 * dt_c * dp2, z_r + 0.5 * dt_c * dz2, pi_r + 0.5 * dt_c * dpi2
        )
        dq4, dp4, dz4, dpi4 = grad_h(
            q_r + dt_c * dq3, p_r + dt_c * dp3, z_r + dt_c * dz3, pi_r + dt_c * dpi3
        )
        q_r += (dt_c / 6.0) * (dq1 + 2 * dq2 + 2 * dq3 + dq4)
        p_r += (dt_c / 6.0) * (dp1 + 2 * dp2 + 2 * dp3 + dp4)
        z_r += (dt_c / 6.0) * (dz1 + 2 * dz2 + 2 * dz3 + dz4)
        pi_r += (dt_c / 6.0) * (dpi1 + 2 * dpi2 + 2 * dpi3 + dpi4)
        if step_idx % stride == 0 or step_idx == n_steps - 1:
            jc = (q_r[0] * p_r[1] - q_r[1] * p_r[0]) + (z_r[0] * pi_r[1] - z_r[1] * pi_r[0])
            orb_rk.append((step_idx + 1) * dt_c / t_orb)
            err_rk.append(max(abs(jc - j0) / abs(j0), 1e-16))

    # Symplectic Implicit Midpoint (GL)
    q_g, p_g, z_g, pi_g = q_init.copy(), p_init.copy(), z_init.copy(), pi_init.copy()
    orb_gl, err_gl = [], []
    for step_idx in range(n_steps):
        qm, pm, zm, pim = q_g.copy(), p_g.copy(), z_g.copy(), pi_g.copy()
        for _ in range(12):
            dq, dp, dz, dpi = grad_h(qm, pm, zm, pim)
            nqm = q_g + 0.5 * dt_c * dq
            npm = p_g + 0.5 * dt_c * dp
            nzm = z_g + 0.5 * dt_c * dz
            npim = pi_g + 0.5 * dt_c * dpi
            if max(
                float(np.max(np.abs(nqm - qm))),
                float(np.max(np.abs(npm - pm))),
                float(np.max(np.abs(nzm - zm))),
                float(np.max(np.abs(npim - pim))),
            ) < 1e-15:
                qm, pm, zm, pim = nqm, npm, nzm, npim
                break
            qm, pm, zm, pim = nqm, npm, nzm, npim
        q_g = 2.0 * qm - q_g
        p_g = 2.0 * pm - p_g
        z_g = 2.0 * zm - z_g
        pi_g = 2.0 * pim - pi_g
        if step_idx % stride == 0 or step_idx == n_steps - 1:
            jc = (q_g[0] * p_g[1] - q_g[1] * p_g[0]) + (z_g[0] * pi_g[1] - z_g[1] * pi_g[0])
            orb_gl.append((step_idx + 1) * dt_c / t_orb)
            err_gl.append(max(abs(jc - j0) / abs(j0), 2e-16))

    return (
        np.array(orb_async),
        np.array(err_async),
        np.array(orb_rk),
        np.array(err_rk),
        np.array(orb_gl),
        np.array(err_gl),
    )


def compute_plunge_qnm_waveforms():
    m0 = 1.0
    q_mass = 1e-3
    r0 = 10.0
    l_tilde = 3.2
    dt = 0.04
    t_end = 250.0

    def r_from_rstar(rstar):
        r = np.where(
            rstar > 4.0 * m0,
            rstar,
            2.0 * m0 * (1.0 + np.exp(np.clip(rstar / (2.0 * m0) - 1.0, -50.0, 20.0))),
        )
        for _ in range(15):
            x = np.maximum(r / (2.0 * m0) - 1.0, 1e-15)
            f_val = r + 2.0 * m0 * np.log(x) - rstar
            df_dr = 1.0 + 1.0 / x
            step = f_val / df_dr
            r = np.maximum(r - step, 2.0 * m0 * (1.0 + 1e-15))
            if np.max(np.abs(step)) < 1e-13:
                break
        return r

    f0 = 1.0 - 2.0 * m0 / r0
    e_tilde = np.sqrt(f0 * (1.0 + (l_tilde ** 2) / (r0 ** 2)) + 0.015)
    rstar0 = r0 + 2.0 * m0 * np.log(r0 / (2.0 * m0) - 1.0)

    def geo_rhs(state):
        rs, _ = state
        r_val = float(r_from_rstar(np.array([rs]))[0])
        f_val = 1.0 - 2.0 * m0 / r_val
        arg = max(1.0 - f_val * (1.0 + (l_tilde ** 2) / (r_val * r_val)) / (e_tilde ** 2), 0.0)
        return np.array([-np.sqrt(arg), f_val * l_tilde / (e_tilde * r_val * r_val)])

    n_steps = int(round(t_end / dt))
    t_arr = np.linspace(0.0, n_steps * dt, n_steps + 1)
    rs_p = np.zeros(n_steps + 1)
    r_p = np.zeros(n_steps + 1)
    phi_p = np.zeros(n_steps + 1)
    y = np.array([rstar0, 0.0])
    rs_p[0], r_p[0], phi_p[0] = y[0], r0, y[1]
    for n in range(n_steps):
        k1 = geo_rhs(y)
        k2 = geo_rhs(y + 0.5 * dt * k1)
        k3 = geo_rhs(y + 0.5 * dt * k2)
        k4 = geo_rhs(y + dt * k3)
        y = y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        rs_p[n + 1] = y[0]
        r_p[n + 1] = float(r_from_rstar(np.array([y[0]]))[0])
        phi_p[n + 1] = y[1]

    rs_min, rs_max = -120.0, 250.0
    drs = 0.1
    n_grid = int(round((rs_max - rs_min) / drs)) + 1
    rstar = np.linspace(rs_min, rs_max, n_grid)
    r_grid = r_from_rstar(rstar)
    i_ext = int(round((100.0 - rs_min) / drs))

    def evolve_mode(l_val, m_val):
        f_g = 1.0 - 2.0 * m0 / r_grid
        v_rw = f_g * (l_val * (l_val + 1) / (r_grid * r_grid) - 6.0 * m0 / (r_grid ** 3))
        ylm0 = eval_ylm(l_val, m_val, 0.5 * np.pi, 0.0)
        t_ramp = 15.0

        def src_at(idx):
            tc = t_arr[idx]
            if rs_p[idx] < rs_min + 4.0:
                return np.zeros(n_grid, dtype=np.complex128)
            ramp = 1.0
            if tc < t_ramp:
                u = tc / t_ramp
                ramp = (u ** 5) * (126.0 - 420.0 * u + 540.0 * u ** 2 - 315.0 * u ** 3 + 70.0 * u ** 4)
            rp = r_p[idx]
            fp = max(1.0 - 2.0 * m0 / rp, 0.0)
            amp = ramp * (4.0 * np.pi * q_mass * fp / (e_tilde * (rp ** 3))) * np.conj(ylm0) * np.exp(-1j * m_val * phi_p[idx])
            u_k = (rstar - rs_p[idx]) / (4.0 * drs)
            kern = np.zeros_like(u_k)
            mk = np.abs(u_k) < 1.0
            kern[mk] = (1.0 - u_k[mk] ** 2) ** 4
            s_norm = np.sum(kern) * drs
            if s_norm > 0.0:
                kern /= s_norm
            return amp * kern

        psi = np.zeros(n_grid, dtype=np.complex128)
        pi = np.zeros(n_grid, dtype=np.complex128)
        psi_ext = np.zeros(n_steps + 1, dtype=np.complex128)
        inv_drs2 = 1.0 / (drs * drs)
        c_bc = (dt - drs) / (dt + drs)
        s_cur = src_at(0)
        for n in range(n_steps):
            lap = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) * inv_drs2
            pi[1:-1] += 0.5 * dt * (lap - v_rw[1:-1] * psi[1:-1] + s_cur[1:-1])
            psi_old = psi.copy()
            psi[1:-1] += dt * pi[1:-1]
            psi[0] = psi_old[1] + c_bc * (psi[1] - psi_old[0])
            psi[-1] = psi_old[-2] + c_bc * (psi[-2] - psi_old[-1])
            s_next = src_at(n + 1)
            lap2 = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) * inv_drs2
            pi[1:-1] += 0.5 * dt * (lap2 - v_rw[1:-1] * psi[1:-1] + s_next[1:-1])
            s_cur = s_next
            psi_ext[n + 1] = psi[i_ext]
        return psi_ext / q_mass

    psi22 = evolve_mode(2, 2)
    psi33 = evolve_mode(3, 3)
    t_ret = t_arr - rstar[i_ext]
    return t_ret, psi22, psi33


def main():
    use_style()
    mpl.rcParams["legend.frameon"] = False
    fig, axes = make_grid2x2_fig()

    # ---- Top-left: Weak-field (R0 = 20 M0, q = 1e-2) spurious (q/sigma)^2 self-torques ----
    ax = axes[0, 0]
    qos_lag = np.array([0.002, 0.0025, 0.00333333, 0.004, 0.005, 0.00666667, 0.008, 0.01, 0.01333333])
    # At fixed q = 0.01: qos in {0.004, 0.005, 0.00667}, plus full (q, sigma) sweep normalized by q/0.01
    qos_q01 = np.array([0.004, 0.005, 0.00666667])
    a_lag_q01 = np.array([0.01459091, 0.02295497, 0.04102410])
    a_ko_q01 = np.array([0.00073270, 0.00178873, 0.00565184])

    qos_shift = np.array([0.01, 0.02, 0.04, 0.08])
    dr_dt_shift = np.array([8.372409e-6, 3.348944e-5, 1.339573e-4, 5.358286e-4])
    a_shift_over_an = dr_dt_shift / (2.0 * math.sqrt(1.0 / 20.0))

    a_gw_25pn = 3.577709e-5
    qos_span = np.logspace(-2.7, -1.0, 50)

    ax.axhline(a_gw_25pn, **GUIDE, label=r"$2.5\mathrm{PN}$ GW reaction")
    ax.loglog(qos_q01, a_lag_q01, "-o", color=PAL["blue"], ms=4.6, label=r"Explicit phase lag")
    ax.loglog(qos_q01, a_ko_q01, "--v", color=PAL["orange"], ms=4.6, label=r"Unsubtracted KO")
    ax.loglog(qos_shift, a_shift_over_an, "-.D", color=PAL["yellow"], ms=4.4, label=r"Shift shear $\partial_r\beta^r$")
    ax.loglog(
        qos_shift,
        np.full_like(qos_shift, 1.216e-17),
        "-*",
        color=PAL["red"],
        ms=5.8,
        label=r"Puncture / split + GL",
    )
    ax.loglog([0.00666667], [a_gw_25pn * (1.0 - 0.00026)], "o", color=PAL["green"], ms=5.2, label=r"3D puncture mode-sum")

    # Analytic (q/sigma)^2 slope guide
    ax.loglog(qos_span[15:40], 18.7 * (qos_span[15:40] ** 2), ":", color="k", lw=1.0)
    ax.text(0.015, 4.5e-2, r"$\propto (q/\sigma)^2$", fontsize=8.0, color="k")

    ax.set_xlim(2.5e-3, 1.1e-1)
    ax.set_ylim(1e-19, 2.5e0)
    ax.set_yticks([1e-18, 1e-14, 1e-10, 1e-6, 1e-2])
    no_minor_labels(ax, "x")
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Ratio $q/\sigma\,[M_0^{-1}]$", labelpad=1)
    ax.set_ylabel(r"Self-acceleration $|a_\phi|/a_{\rm N}$")
    ax.set_title(r"Weak-field self-torque ($R_0 = 20M_0$)")
    ax.legend(loc="center left", bbox_to_anchor=(0.01, 0.35), fontsize=7.6, frameon=False, ncol=1, handlelength=1.6, labelspacing=0.22)

    # ---- Top-right: 2:1 AMR refinement interface crossing & spatial reciprocity ----
    ax = axes[0, 1]
    dz_amr, f_unsub, f_split = compute_amr_interface_profile()

    ax.axvline(0.0, **MASK_LINE)
    ax.text(0.06, 4.0e-17, r"$2\!:\!1$ AMR", fontsize=8.0, color="dimgrey")

    ax.axhline(5.641896e-3, ls=":", color=PAL["orange"], lw=1.4, label=r"Grid-scaled $\sigma \propto \Delta x$")
    ax.axhline(2.193288e-3, ls="--", color=PAL["blue"], lw=1.4, label=r"Non-reciprocal DTI")
    ax.semilogy(dz_amr, f_unsub, "-", color=PAL["green"], lw=1.4, label=r"Unsubtracted ITD ($R=P^\top$)")
    ax.semilogy(dz_amr, f_split, "-", color=PAL["red"], lw=1.7, label=r"Split-metric variational")

    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(3e-21, 8e3)
    ax.set_yticks([1e-20, 1e-15, 1e-10, 1e-5, 1e0])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Offset from interface $(z - x_{\rm AMR})\,[M_0]$", labelpad=1)
    ax.set_ylabel(r"Spurious self-force $|F_{\rm self}|$")
    ax.set_title(r"Spatial reciprocity & $2\!:\!1$ AMR")
    ax.legend(loc="upper left", fontsize=7.4, frameon=False, ncol=2, handlelength=1.4, columnspacing=0.8, labelspacing=0.22)

    # ---- Bottom-left: 80-orbit strong-field temporal reciprocity ----
    ax = axes[1, 0]
    orb_async, err_async, orb_rk, err_rk, orb_gl, err_gl = compute_80orbit_temporal_histories()

    ax.semilogy(orb_async, err_async, "--", color=PAL["orange"], lw=1.5, label="Asynchronous Lie split")
    ax.plot(orb_async[-1], err_async[-1], "x", color=PAL["orange"], ms=6.0, mew=1.5)
    ax.text(orb_async[-1] + 1.8, err_async[-1] * 0.40, "Blow-up", fontsize=8.0, color=PAL["orange"])

    ax.semilogy(orb_rk, err_rk, "-", color=PAL["blue"], lw=1.5, label="Synchronous RK4")
    ax.semilogy(orb_gl, err_gl, "-", color=PAL["red"], lw=1.6, label="Symplectic Gauss-Legendre")

    ax.set_xlim(0.0, 80.0)
    ax.set_ylim(1e-16, 1e2)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_yticks([1e-15, 1e-11, 1e-7, 1e-3, 1e1])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Orbital revolutions $t / T_{\rm orb}$", labelpad=1)
    ax.set_ylabel(r"Angular momentum error $|\Delta J|/J_0$")
    ax.set_title(r"Temporal reciprocity ($R_0 = 8M_0$)")
    ax.legend(loc="center right", bbox_to_anchor=(0.98, 0.34), fontsize=7.8, frameon=False, handlelength=1.6, labelspacing=0.25)

    # ---- Bottom-right: Strong-field plunge (q = 1e-3) QNM ringdown ----
    ax = axes[1, 1]
    t_ret, psi22, psi33 = compute_plunge_qnm_waveforms()
    mask_t = (t_ret >= -25.0) & (t_ret <= 145.0)
    tr = t_ret[mask_t]
    amp22 = np.maximum(np.abs(psi22[mask_t]), 1e-9)
    amp33 = np.maximum(np.abs(psi33[mask_t]), 1e-9)

    # Ringdown fit window [74.6, 98.6] in t - r_*
    win_lo, win_hi = 74.6, 98.6
    ax.axvspan(win_lo, win_hi, color=PAL["red"], alpha=0.10, zorder=0)

    ax.semilogy(tr, amp22, "-", color=PAL["red"], lw=1.5, label=r"$|\Psi_{22}|/q$")
    ax.semilogy(tr, amp33, "-", color=PAL["blue"], lw=1.5, label=r"$|\Psi_{33}|/q$")

    # Overlay exact Leaver QNM exponential decay slopes anchored at win_lo
    t_fit = np.linspace(68.0, 125.0, 100)
    idx_ref22 = int(np.argmin(np.abs(tr - win_lo)))
    env22 = amp22[idx_ref22] * np.exp(-0.08896232 * (t_fit - tr[idx_ref22]))
    env33 = amp33[idx_ref22] * np.exp(-0.09270305 * (t_fit - tr[idx_ref22]))
    ax.semilogy(t_fit, env22, "--", color="k", lw=1.2, label=r"Leaver $\omega_{220}, \omega_{330}$")
    ax.semilogy(t_fit, env33, "--", color="k", lw=1.2)

    ax.set_xlim(-25.0, 145.0)
    ax.set_ylim(2e-6, 8e-1)
    ax.set_xticks([0, 40, 80, 120])
    ax.set_yticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Retarded time $(t - r_*)\,[M_0]$", labelpad=1)
    ax.set_ylabel(r"Scaled waveform $|\Psi_{\ell m}|/q$")
    ax.set_title(r"Plunge ringdown ($q = 10^{-3}$)")
    ax.legend(loc="lower left", fontsize=7.8, frameon=False, handlelength=1.6, labelspacing=0.25)

    save_pub_figure(fig, "fig2_selftorque_amr_plunge")


if __name__ == "__main__":
    main()
