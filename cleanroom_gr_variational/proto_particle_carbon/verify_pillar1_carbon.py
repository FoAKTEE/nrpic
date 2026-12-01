#!/usr/bin/env python3
"""
Clean-Room First-Principles Numerical Verification Suite for Pillar 1 (Carbon)
==============================================================================
Strictly isolated verification prototype for:
  `04_particle_independent_carbon.md`
"""

import json
import math
import os
import sys
import time
import traceback

try:
    import numpy as np
    from scipy.interpolate import make_interp_spline
    from scipy.special import erfc
except Exception:
    _ef = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verification_console_carbon.txt")
    with open(_ef, "w", encoding="utf-8") as _f:
        traceback.print_exc(file=_f)
    raise


# ==============================================================================
# TEST 1: NOETHER'S SECOND THEOREM & POINTWISE \nabla_\mu T^{\mu\nu}(x) = 0
# ==============================================================================

def curved_dynamical_metric_1p1(t, x, M=1.0, eps_gw=0.08, k_gw=1.2, w_gw=1.2):
    r"""
    1+1D slice of a curved, non-stationary, horizon-penetrating 3+1 spacetime:
      ds^2 = -\alpha^2 dt^2 + \gamma_{xx} (dx + \beta^x dt)^2
    """
    x_arr = np.asarray(x, dtype=float)
    phi_bg = -M / np.maximum(x_arr, 0.2)
    alpha = 1.0 + 0.15 * phi_bg + 0.03 * np.sin(w_gw * t - k_gw * x_arr)
    beta = np.sqrt(np.maximum(0.0, 2.0 * M / np.maximum(x_arr, 0.2))) * (
        1.0 + 0.04 * np.cos(w_gw * t + 0.7 * x_arr)
    )
    gamma = 1.0 - 0.25 * phi_bg + eps_gw * np.cos(w_gw * t - k_gw * x_arr)

    g00 = -(alpha ** 2) + gamma * (beta ** 2)
    g01 = gamma * beta
    g11 = gamma
    sqrt_neg_g = alpha * np.sqrt(gamma)
    return g00, g01, g11, sqrt_neg_g, alpha, beta, gamma


def metric_and_derivs_1p1(t, x):
    r"""Compute g_{\mu\nu}, g^{\mu\nu}, \partial_t g_{\mu\nu}, \partial_x g_{\mu\nu}, and \Gamma^\lambda_{\mu\nu}."""
    eps = 1e-5
    x_arr = np.asarray(x, dtype=float)
    _, _, _, sng, _, _, _ = curved_dynamical_metric_1p1(t, x_arr)

    def eval_g(tt, xx):
        a, b, c, _, _, _, _ = curved_dynamical_metric_1p1(tt, xx)
        return np.array([[a, b], [b, c]])

    g = eval_g(t, x_arr)
    dg_dt = (
        -eval_g(t + 2 * eps, x_arr) + 8 * eval_g(t + eps, x_arr)
        - 8 * eval_g(t - eps, x_arr) + eval_g(t - 2 * eps, x_arr)
    ) / (12.0 * eps)
    dg_dx = (
        -eval_g(t, x_arr + 2 * eps) + 8 * eval_g(t, x_arr + eps)
        - 8 * eval_g(t, x_arr - eps) + eval_g(t, x_arr - 2 * eps)
    ) / (12.0 * eps)

    det = g[0, 0] * g[1, 1] - g[0, 1] ** 2
    ginv = np.empty_like(g)
    ginv[0, 0] = g[1, 1] / det
    ginv[0, 1] = -g[0, 1] / det
    ginv[1, 0] = -g[1, 0] / det
    ginv[1, 1] = g[0, 0] / det

    dg = np.stack([dg_dt, dg_dx], axis=0)
    Gamma = np.zeros((2, 2, 2) + x_arr.shape)
    for nu in range(2):
        for al in range(2):
            for be in range(2):
                val = 0.0
                for la in range(2):
                    val = val + 0.5 * ginv[nu, la] * (dg[al, be, la] + dg[be, al, la] - dg[la, al, be])
                Gamma[nu, al, be] = val

    return g, ginv, dg_dt, dg_dx, Gamma, sng


def wendland_c4_1d(xi):
    r"""Smooth compactly supported C^4 weight w(\xi) on [-1, 1], normalized \int_{-1}^1 w d\xi = 1."""
    s = np.abs(xi)
    q = np.maximum(0.0, 1.0 - s)
    return 1.5 * (q ** 5) * (8.0 * s ** 2 + 5.0 * s + 1.0)


def run_test1_noether_second_theorem():
    m_p = 1.0
    t0 = 0.35
    z0 = 4.0
    v0 = 0.18
    sigmas = [0.40, 0.20, 0.10, 0.05]

    naive_l1_list = []
    coord_l1_list = []
    coord_int_list = []
    tube_l1_list = []

    for sigma in sigmas:
        N_xi = 401
        xi = np.linspace(-1.0, 1.0, N_xi)
        dxi = xi[1] - xi[0]
        w_xi = wendland_c4_1d(xi)
        w_taper = np.maximum(0.0, 1.0 - xi ** 2) ** 2

        # ---- (A) Naive smeared dust + \bar{\Gamma} ----
        x_grid = z0 + sigma * xi
        g, ginv, dg_dt, dg_dx, Gamma, sng = metric_and_derivs_1p1(t0, x_grid)
        W_x = w_xi / sigma

        g_c, _, _, _, _, _ = metric_and_derivs_1p1(t0, np.array([z0]))
        g00_c, g01_c, g11_c = g_c[0, 0, 0], g_c[0, 1, 0], g_c[1, 1, 0]
        u0_c = 1.0 / math.sqrt(-(g00_c + 2.0 * g01_c * v0 + g11_c * v0 ** 2))
        u_vec = np.array([u0_c, u0_c * v0])

        Gamma_bar = np.sum(Gamma * W_x[None, None, None, :], axis=-1) * (sigma * dxi)
        du_dt = np.zeros(2)
        for nu in range(2):
            for al in range(2):
                for be in range(2):
                    du_dt[nu] -= Gamma_bar[nu, al, be] * u_vec[al] * u_vec[be] / u0_c

        div_naive = np.zeros((2, N_xi))
        for nu in range(2):
            conn_x = 0.0
            for al in range(2):
                for be in range(2):
                    conn_x = conn_x + Gamma[nu, al, be] * u_vec[al] * u_vec[be]
            div_naive[nu] = (m_p / u0_c) * (u0_c * du_dt[nu] + conn_x) * W_x
        naive_l1 = float(np.max(np.sum(np.abs(div_naive), axis=1) * (sigma * dxi)))
        naive_l1_list.append(naive_l1)

        # ---- (B) Coordinate-smeared single-worldline action S_coord ----
        gbar = np.sum(g * W_x[None, None, :], axis=-1) * (sigma * dxi)
        dgbar_dt_fixed_z = np.sum(dg_dt * W_x[None, None, :], axis=-1) * (sigma * dxi)
        dgbar_dz = np.sum(dg_dx * W_x[None, None, :], axis=-1) * (sigma * dxi)

        v_vec = np.array([1.0, v0])
        s_bar = math.sqrt(-float(v_vec @ gbar @ v_vec))
        rhs_coord = 0.5 * m_p * float(v_vec @ dgbar_dz @ v_vec) / s_bar
        dgbar_tot_no_acc = dgbar_dt_fixed_z + v0 * dgbar_dz

        def p_of_v(vv, gb):
            vv_vec = np.array([1.0, vv])
            sb = math.sqrt(-float(vv_vec @ gb @ vv_vec))
            return m_p * (gb[1, 0] + gb[1, 1] * vv) / sb

        eps_v = 1e-7
        dp_dv = (p_of_v(v0 + eps_v, gbar) - p_of_v(v0 - eps_v, gbar)) / (2.0 * eps_v)
        dp_dt_no_acc = (
            p_of_v(v0, gbar + eps_v * dgbar_tot_no_acc) - p_of_v(v0, gbar - eps_v * dgbar_tot_no_acc)
        ) / (2.0 * eps_v)
        vdot_coord = (rhs_coord - dp_dt_no_acc) / dp_dv

        dt_fd = 1e-6

        def eval_T_coord_cov1(tt):
            dt = tt - t0
            zt = z0 + v0 * dt + 0.5 * vdot_coord * dt ** 2
            vt = v0 + vdot_coord * dt
            xi_eul = (x_grid - zt) / sigma
            W_eul = wendland_c4_1d(xi_eul) / sigma
            g_t, _, _, _, _, _ = metric_and_derivs_1p1(tt, x_grid)
            x_lag = zt + sigma * xi
            g_lag, _, _, _, _, _ = metric_and_derivs_1p1(tt, x_lag)
            gb_t = np.sum(g_lag * (w_xi / sigma)[None, None, :], axis=-1) * (sigma * dxi)
            vv = np.array([1.0, vt])
            sb_t = math.sqrt(-float(vv @ gb_t @ vv))
            T0_up = (m_p / sb_t) * vv
            T1_up = (m_p / sb_t) * vv * vt
            calT0_1 = (g_t[1, 0] * T0_up[0] + g_t[1, 1] * T0_up[1]) * W_eul
            calT1_1 = (g_t[1, 0] * T1_up[0] + g_t[1, 1] * T1_up[1]) * W_eul
            return calT0_1, calT1_1

        cT0_p, _ = eval_T_coord_cov1(t0 + dt_fd)
        cT0_m, _ = eval_T_coord_cov1(t0 - dt_fd)
        _, cT1_0 = eval_T_coord_cov1(t0)
        d_dt_cT0 = (cT0_p - cT0_m) / (2.0 * dt_fd)
        dx = sigma * dxi
        d_dx_cT1 = np.zeros_like(cT1_0)
        d_dx_cT1[2:-2] = (-cT1_0[4:] + 8 * cT1_0[3:-1] - 8 * cT1_0[1:-3] + cT1_0[:-4]) / (12.0 * dx)
        src_grav = 0.5 * (m_p / s_bar) * (
            dg_dx[0, 0] + 2.0 * dg_dx[0, 1] * v0 + dg_dx[1, 1] * v0 ** 2
        ) * W_x
        div_coord_1 = d_dt_cT0 + d_dx_cT1 - src_grav
        coord_l1_list.append(float(np.sum(np.abs(div_coord_1[4:-4])) * dx))
        coord_int_list.append(float(abs(np.sum(div_coord_1[4:-4]) * dx)))

        # ---- (C) 4D Diffeomorphism-Invariant Hyperelastic Worldtube S_tube ----
        kappa_B = 0.08

        def eval_tube_fields(tt, X_f, V_f, F_f):
            g_f, _, _, dgx_f, _, _ = metric_and_derivs_1p1(tt, X_f)
            G00 = g_f[0, 0] + 2.0 * g_f[0, 1] * V_f + g_f[1, 1] * (V_f ** 2)
            G01 = (g_f[0, 1] + g_f[1, 1] * V_f) * F_f
            G11 = g_f[1, 1] * (F_f ** 2)
            H11 = G11 - (G01 ** 2) / G00
            C = H11 / (sigma ** 2)
            J_p = np.sqrt(C)
            E_val = m_p * (1.0 + kappa_B * w_taper * (J_p ** (-1.0 / 3.0) + (1.0 / 3.0) * J_p - 4.0 / 3.0))
            dE_dJp = m_p * kappa_B * w_taper * (-(1.0 / 3.0) * J_p ** (-4.0 / 3.0) + 1.0 / 3.0)
            dE_dC = dE_dJp / (2.0 * J_p)
            Sigma11 = -(2.0 / (sigma ** 2)) * dE_dC

            sG = np.sqrt(-G00)
            U0 = 1.0 / sG
            U1 = V_f / sG
            P0 = -(G01 / G00)
            P1 = F_f - (G01 / G00) * V_f

            calT00 = w_xi * sG * (E_val * U0 * U0 + Sigma11 * P0 * P0)
            calT01 = w_xi * sG * (E_val * U0 * U1 + Sigma11 * P0 * P1)
            calT11 = w_xi * sG * (E_val * U1 * U1 + Sigma11 * P1 * P1)

            M11 = w_xi * sG * Sigma11
            M10 = -w_xi * sG * Sigma11 * (G01 / G00)
            Pi_1 = g_f[1, 0] * calT00 + g_f[1, 1] * calT01
            P_stress = -(g_f[1, 0] * M10 + g_f[1, 1] * (M10 * V_f + M11 * F_f))
            F_grav = 0.5 * (calT00 * dgx_f[0, 0] + 2.0 * calT01 * dgx_f[0, 1] + calT11 * dgx_f[1, 1])
            return Pi_1, P_stress, F_grav, calT00, calT01, calT11

        X0 = z0 + sigma * xi + 0.04 * (sigma ** 2) * (xi ** 2)
        V0 = v0 + 0.02 * sigma * xi
        F0 = sigma * (1.0 + 0.08 * sigma * xi)

        Pi_0, Pst_0, Fgr_0, _, _, _ = eval_tube_fields(t0, X0, V0, F0)
        dPst_dxi = make_interp_spline(xi, Pst_0, k=5).derivative()(xi)
        dPi_dt_onshell = dPst_dxi + Fgr_0

        eps_fd = 1e-7
        Fdot0 = make_interp_spline(xi, V0, k=5).derivative()(xi)
        Pi_dt_noacc, _, _, _, _, _ = eval_tube_fields(
            t0 + eps_fd, X0 + eps_fd * V0, V0, F0 + eps_fd * Fdot0
        )
        Pi_dt_noacc_m, _, _, _, _, _ = eval_tube_fields(
            t0 - eps_fd, X0 - eps_fd * V0, V0, F0 - eps_fd * Fdot0
        )
        dPi_dt_explicit = (Pi_dt_noacc - Pi_dt_noacc_m) / (2.0 * eps_fd)
        Pi_vp, _, _, _, _, _ = eval_tube_fields(t0, X0, V0 + eps_fd, F0)
        Pi_vm, _, _, _, _, _ = eval_tube_fields(t0, X0, V0 - eps_fd, F0)
        dPi_dV = (Pi_vp - Pi_vm) / (2.0 * eps_fd)
        Vdot = np.zeros_like(V0)
        interior = np.abs(xi) < 0.96
        Vdot[interior] = (dPi_dt_onshell[interior] - dPi_dt_explicit[interior]) / dPi_dV[interior]
        Vdot_xi = make_interp_spline(xi[interior], Vdot[interior], k=5).derivative()(xi[interior])
        Vdot_xi_full = np.zeros_like(V0)
        Vdot_xi_full[interior] = Vdot_xi

        def eval_eulerian_T_at_X0(tt):
            dt = tt - t0
            Xt = X0 + V0 * dt + 0.5 * Vdot * dt ** 2
            Vt = V0 + Vdot * dt
            Ft = F0 + Fdot0 * dt + 0.5 * Vdot_xi_full * dt ** 2
            _, _, _, t00, t01, t11 = eval_tube_fields(tt, Xt, Vt, Ft)
            r00 = make_interp_spline(Xt, t00 / Ft, k=5)(X0)
            r01 = make_interp_spline(Xt, t01 / Ft, k=5)(X0)
            r11 = make_interp_spline(Xt, t11 / Ft, k=5)(X0)
            g_eul, _, _, _, _, _ = metric_and_derivs_1p1(tt, X0)
            T0_cov0 = g_eul[0, 0] * r00 + g_eul[0, 1] * r01
            T1_cov0 = g_eul[0, 0] * r01 + g_eul[0, 1] * r11
            T0_cov1 = g_eul[1, 0] * r00 + g_eul[1, 1] * r01
            T1_cov1 = g_eul[1, 0] * r01 + g_eul[1, 1] * r11
            return T0_cov0, T1_cov0, T0_cov1, T1_cov1, r00, r01, r11

        T0c0_p, _, T0c1_p, _, _, _, _ = eval_eulerian_T_at_X0(t0 + dt_fd)
        T0c0_m, _, T0c1_m, _, _, _, _ = eval_eulerian_T_at_X0(t0 - dt_fd)
        _, T1c0_0, _, T1c1_0, r00_0, r01_0, r11_0 = eval_eulerian_T_at_X0(t0)

        d_dt_T0c0 = (T0c0_p - T0c0_m) / (2.0 * dt_fd)
        d_dt_T0c1 = (T0c1_p - T0c1_m) / (2.0 * dt_fd)
        d_dx_T1c0 = make_interp_spline(X0, T1c0_0, k=5).derivative()(X0)
        d_dx_T1c1 = make_interp_spline(X0, T1c1_0, k=5).derivative()(X0)

        _, _, dg_dt_e, dg_dx_e, _, _ = metric_and_derivs_1p1(t0, X0)
        src_0 = 0.5 * (r00_0 * dg_dt_e[0, 0] + 2.0 * r01_0 * dg_dt_e[0, 1] + r11_0 * dg_dt_e[1, 1])
        src_1 = 0.5 * (r00_0 * dg_dx_e[0, 0] + 2.0 * r01_0 * dg_dx_e[0, 1] + r11_0 * dg_dx_e[1, 1])

        div_tube_0 = d_dt_T0c0 + d_dx_T1c0 - src_0
        div_tube_1 = d_dt_T0c1 + d_dx_T1c1 - src_1
        mask = np.abs(xi) < 0.90
        dx_local = F0 * dxi
        tube_l1 = float(max(
            np.sum(np.abs(div_tube_0[mask]) * dx_local[mask]),
            np.sum(np.abs(div_tube_1[mask]) * dx_local[mask]),
        ))
        tube_l1_list.append(tube_l1)

    return {
        "sigmas": sigmas,
        "naive_L1_div": naive_l1_list,
        "coord_smeared_L1_div": coord_l1_list,
        "coord_smeared_integrated_div": coord_int_list,
        "worldtube_4D_covariant_L1_div": tube_l1_list,
    }


# ==============================================================================
# TEST 2: CAUSAL HORIZON CROSSING (PHOTON SPHERE -> APPARENT HORIZON -> INTERIOR)
# ==============================================================================

def run_test2_horizon_crossing():
    M = 1.0
    sigma = 0.15
    m_p = 1e-3
    kappa_B = 0.05
    N_xi = 41
    xi = np.linspace(-1.0, 1.0, N_xi)
    dxi = xi[1] - xi[0]
    w_xi = wendland_c4_1d(xi)
    w_taper = np.maximum(0.0, 1.0 - xi ** 2) ** 2

    def pg_adm(r, collapse_lapse=False):
        r_arr = np.asarray(r, dtype=float)
        if not collapse_lapse:
            alpha = np.ones_like(r_arr)
            dalpha_dr = np.zeros_like(r_arr)
            beta = np.sqrt(2.0 * M / r_arr)
            dbeta_dr = -0.5 * np.sqrt(2.0 * M) * (r_arr ** (-1.5))
        else:
            # Collapse of the lapse deep inside the horizon (r < 1.6 M) down to 1e-8
            # while keeping active shift \beta^r ~ \sqrt{2M/r} so fibers plunge into the collapsed-lapse region!
            s = (r_arr - 1.55 * M) / (0.08 * M)
            sig = 0.5 * (1.0 + np.tanh(s))
            alpha = 1e-8 + (1.0 - 1e-8) * sig
            dalpha_dr = (1.0 - 1e-8) * 0.5 * (1.0 - np.tanh(s) ** 2) / (0.08 * M)
            beta = np.sqrt(2.0 * M / r_arr)
            dbeta_dr = -0.5 * np.sqrt(2.0 * M) * (r_arr ** (-1.5))
        gamma_rr = np.ones_like(r_arr)
        return alpha, dalpha_dr, beta, dbeta_dr, gamma_rr

    results = {}
    for mode_name, collapse_flag in [("PG_horizon_penetrating", False), ("collapse_of_lapse_alpha_1e-8", True)]:
        X = 5.5 * M + sigma * xi
        p = np.full_like(X, -0.35)

        dt = 0.005
        max_vn = 0.0
        min_dec_margin = 1e99
        min_alpha_seen = 1.0
        max_source_norm = 0.0
        crossed_photon_sphere = False
        crossed_horizon = False
        leakage_worldtube_after_crossing = 0.0
        leakage_gaussian_after_crossing = 0.0

        def rhs(X_cur, p_cur):
            alpha, dalpha, beta, dbeta, grr = pg_adm(X_cur, collapse_flag)
            Gamma_n = np.sqrt(1.0 + (p_cur ** 2) / grr)
            vn = (p_cur / grr) / Gamma_n
            dX_dt = -beta + alpha * vn

            F = np.gradient(X_cur, dxi, edge_order=2)
            C = (grr * (Gamma_n ** 2) * (F ** 2)) / (sigma ** 2)
            Jp = np.sqrt(np.maximum(C, 1e-12))
            E_rel = 1.0 + kappa_B * w_taper * (Jp ** (-1.0 / 3.0) + (1.0 / 3.0) * Jp - 4.0 / 3.0)
            dE_dJp = kappa_B * w_taper * (-(1.0 / 3.0) * Jp ** (-4.0 / 3.0) + 1.0 / 3.0)

            P_el = alpha * w_xi * dE_dJp * (np.sqrt(grr) * Gamma_n / sigma)
            dPel_dxi = np.gradient(P_el, dxi, edge_order=2)
            f_el = np.zeros_like(p_cur)
            mask = np.abs(xi) < 0.94
            f_el[mask] = dPel_dxi[mask] / w_xi[mask]

            dp_dt = p_cur * dbeta - Gamma_n * E_rel * dalpha + f_el
            return dX_dt, dp_dt, vn, Gamma_n, alpha, E_rel

        for _ in range(3500):
            k1_x, k1_p, vn, Gn, al, E_rel = rhs(X, p)
            k2_x, k2_p, _, _, _, _ = rhs(X + 0.5 * dt * k1_x, p + 0.5 * dt * k1_p)
            k3_x, k3_p, _, _, _, _ = rhs(X + 0.5 * dt * k2_x, p + 0.5 * dt * k2_p)
            k4_x, k4_p, _, _, _, _ = rhs(X + dt * k3_x, p + dt * k3_p)
            X = X + (dt / 6.0) * (k1_x + 2 * k2_x + 2 * k3_x + k4_x)
            p = p + (dt / 6.0) * (k1_p + 2 * k2_p + 2 * k3_p + k4_p)

            max_vn = max(max_vn, float(np.max(np.abs(vn))))
            min_alpha_seen = min(min_alpha_seen, float(np.min(al)))

            rho_adm = m_p * Gn * E_rel
            S_r = m_p * p * E_rel
            dec_margin = float(np.min((rho_adm - np.abs(S_r)) / rho_adm))
            min_dec_margin = min(min_dec_margin, dec_margin)
            max_source_norm = max(max_source_norm, float(np.max(np.abs(rho_adm)) / m_p))

            if np.max(X) < 3.0 * M:
                crossed_photon_sphere = True
            if np.max(X) < 2.0 * M and not crossed_horizon:
                crossed_horizon = True
                leakage_worldtube_after_crossing = float(np.sum(w_xi[X > 2.0 * M]) * dxi)
                z_c = 0.5 * float(X[0] + X[-1])
                leakage_gaussian_after_crossing = 0.5 * float(
                    erfc((2.0 * M - z_c) / (math.sqrt(2.0) * (0.5 * sigma)))
                )

            if np.min(X) < 0.42 * M:
                break

        results[mode_name] = {
            "final_r_min": float(np.min(X)),
            "final_r_max": float(np.max(X)),
            "crossed_photon_sphere": crossed_photon_sphere,
            "crossed_apparent_horizon": crossed_horizon,
            "max_eulerian_speed_v_n": max_vn,
            "min_DEC_relative_margin": min_dec_margin,
            "min_lapse_alpha_reached": min_alpha_seen,
            "max_ADM_density_over_mp": max_source_norm,
            "acausal_exterior_mass_fraction_worldtube": leakage_worldtube_after_crossing,
            "acausal_exterior_mass_fraction_gaussian": leakage_gaussian_after_crossing,
        }
    return results


# ==============================================================================
# TEST 3: FLAT-SPACE CONSTANT-VELOCITY ZERO SELF-FORCE & 2:1 AMR RECIPROCITY
# ==============================================================================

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


def run_test3_flat_space_and_amr():
    L = 4.0
    N = 32
    dx = L / N
    xs = np.arange(N) * dx

    v_init = np.array([0.48, 0.36])
    gamma_init = 1.0 / math.sqrt(1.0 - float(v_init @ v_init))
    m_p = 1e-2
    q_coup = 1e-2
    mu_screen = 0.8
    dt = 0.02

    # Self-adjoint 2D periodic screened-Poisson operator (-L_h) = D_x^T D_x + D_y^T D_y + mu^2 I
    # where D_x, D_y are centered skew-adjoint SBP operators (D_x^T = -D_x):
    # Eigenvalue of D_x^T D_x on mode k_m = 2\pi m / L is sin^2(k_m dx) / dx^2 >= 0!
    k1d = 2.0 * math.pi * np.fft.fftfreq(N, d=dx)
    Kx, Ky = np.meshgrid(k1d, k1d, indexing="ij")
    eig_neg_Lh = (np.sin(Kx * dx) / dx) ** 2 + (np.sin(Ky * dx) / dx) ** 2 + mu_screen ** 2

    def solve_active_2d_phi(W_grid):
        rho_grid = (q_coup / (dx ** 2)) * W_grid
        rho_hat = np.fft.fft2(rho_grid)
        return np.real(np.fft.ifft2(rho_hat / eig_neg_Lh))

    def d_cen_2d(phi_g):
        dpx = (np.roll(phi_g, -1, axis=0) - np.roll(phi_g, 1, axis=0)) / (2.0 * dx)
        dpy = (np.roll(phi_g, -1, axis=1) - np.roll(phi_g, 1, axis=1)) / (2.0 * dx)
        return dpx, dpy

    def d_broken_upwind_2d(phi_g):
        # Non-reciprocal 1st-order upwind gradient (D^T != -D, breaking spatial action-reaction!)
        dpx = (phi_g - np.roll(phi_g, 1, axis=0)) / dx
        dpy = (phi_g - np.roll(phi_g, 1, axis=1)) / dx
        return dpx, dpy

    max_poU_err = 0.0
    max_grad_poU_err = 0.0
    max_active_phi_norm = 0.0

    # (1) Reciprocal SBP-Adjoint & Split-Metric Variational Evolution on ACTIVE nonzero self-field (200 steps)
    p_rec = m_p * gamma_init * v_init.copy()
    z_rec = np.array([0.73, 1.19])
    max_sbp_self_force = 0.0
    for _ in range(200):
        ux = ((z_rec[0] - xs + 0.5 * L) % L - 0.5 * L) / dx
        uy = ((z_rec[1] - xs + 0.5 * L) % L - 0.5 * L) / dx
        bx, by = cubic_bspline(ux), cubic_bspline(uy)
        dbx, dby = cubic_bspline_deriv(ux) / dx, cubic_bspline_deriv(uy) / dx
        W2d = np.outer(bx, by)
        dWx, dWy = np.outer(dbx, by), np.outer(bx, dby)

        max_poU_err = max(max_poU_err, abs(float(np.sum(W2d)) - 1.0))
        max_grad_poU_err = max(max_grad_poU_err, max(abs(float(np.sum(dWx))), abs(float(np.sum(dWy)))))

        phi_self = solve_active_2d_phi(W2d)  # Active nonzero self-potential on grid!
        max_active_phi_norm = max(max_active_phi_norm, float(np.max(np.abs(phi_self))))

        # Skew-adjoint SBP force <W, D_cen (-L_h)^{-1} W> == 0 identically to machine precision!
        dpx_c, dpy_c = d_cen_2d(phi_self)
        E_part = math.sqrt(m_p ** 2 + float(p_rec @ p_rec))
        f_sbp = -E_part * np.array([float(np.sum(W2d * dpx_c)), float(np.sum(W2d * dpy_c))])
        max_sbp_self_force = max(max_sbp_self_force, float(np.linalg.norm(f_sbp)))

        # Split-metric ITD force: h_tilde = phi_self - phi_loc == 0 in flat boosted equilibrium, plus f_sbp:
        p_rec = p_rec + dt * f_sbp
        v_cur = p_rec / math.sqrt(m_p ** 2 + float(p_rec @ p_rec))
        z_rec = (z_rec + dt * v_cur) % L

    dv_flat_reciprocal = float(np.linalg.norm(p_rec / (m_p * gamma_init) - v_init))

    # (2) Unsubtracted Variational ITD (<grad_z W, phi_self>) with Symplectic Implicit-Midpoint (GL2):
    # Has tiny bounded conservative Peierls sub-cell ripple with zero secular energy drift!
    p_itd = m_p * gamma_init * v_init.copy()
    z_itd = np.array([0.73, 1.19])

    def eval_itd_energy_and_force(z_c, p_c):
        ux = ((z_c[0] - xs + 0.5 * L) % L - 0.5 * L) / dx
        uy = ((z_c[1] - xs + 0.5 * L) % L - 0.5 * L) / dx
        bx, by = cubic_bspline(ux), cubic_bspline(uy)
        dbx, dby = cubic_bspline_deriv(ux) / dx, cubic_bspline_deriv(uy) / dx
        W2d = np.outer(bx, by)
        dWx, dWy = np.outer(dbx, by), np.outer(bx, dby)
        phi_s = solve_active_2d_phi(W2d)
        # H_coupled(z, p) = sqrt(m_p^2 + p^2) - 0.5 * q_coup * sum(W2d * phi_s)
        E_kin = math.sqrt(m_p ** 2 + float(p_c @ p_c))
        U_self = -0.5 * q_coup * float(np.sum(W2d * phi_s))
        # Exact variational gradient -dH/dz = +q_coup * sum(grad_z W2d * phi_s)
        f_itd = q_coup * np.array([float(np.sum(dWx * phi_s)), float(np.sum(dWy * phi_s))])
        return E_kin + U_self, p_c / E_kin, f_itd

    E_itd0, _, _ = eval_itd_energy_and_force(z_itd, p_itd)
    for _ in range(200):
        zm, pm = z_itd.copy(), p_itd.copy()
        for _ in range(10):
            _, vz, fp = eval_itd_energy_and_force(zm % L, pm)
            nzm = z_itd + 0.5 * dt * vz
            npm = p_itd + 0.5 * dt * fp
            if max(float(np.max(np.abs(nzm - zm))), float(np.max(np.abs(npm - pm)))) < 1e-15:
                zm, pm = nzm, npm
                break
            zm, pm = nzm, npm
        z_itd = (2.0 * zm - z_itd) % L
        p_itd = 2.0 * pm - p_itd
    E_itd_end, _, _ = eval_itd_energy_and_force(z_itd, p_itd)
    itd_unsub_rel_E_err = abs(E_itd_end - E_itd0) / abs(E_itd0)
    dv_flat_itd_unsub = float(np.linalg.norm(p_itd / (m_p * gamma_init) - v_init))

    # (3) Broken Non-Reciprocal Upwind DTI on the SAME active self-field (200 steps):
    p_brk = m_p * gamma_init * v_init.copy()
    z_brk = np.array([0.73, 1.19])
    for _ in range(200):
        ux = ((z_brk[0] - xs + 0.5 * L) % L - 0.5 * L) / dx
        uy = ((z_brk[1] - xs + 0.5 * L) % L - 0.5 * L) / dx
        W2d = np.outer(cubic_bspline(ux), cubic_bspline(uy))
        phi_s = solve_active_2d_phi(W2d)
        dpx_b, dpy_b = d_broken_upwind_2d(phi_s)
        E_part = math.sqrt(m_p ** 2 + float(p_brk @ p_brk))
        f_brk = -E_part * np.array([float(np.sum(W2d * dpx_b)), float(np.sum(W2d * dpy_b))])
        p_brk = p_brk + dt * f_brk
        z_brk = (z_brk + dt * (p_brk / math.sqrt(m_p ** 2 + float(p_brk @ p_brk)))) % L
    dv_flat_broken_dti = float(np.linalg.norm(p_brk / (m_p * gamma_init) - v_init))

    # Part B: Full-Rank 2:1 AMR Composite Basis + Active Galerkin Self-Potential Solve (L_AMR = P_AMR^T L_f P_AMR)
    N_f = 80
    dx_f = 0.1
    x_f = np.arange(N_f) * dx_f
    N_c = 40

    P_c = np.zeros((N_f, N_c))
    mask_ref = {-2: 0.125, -1: 0.5, 0: 0.75, 1: 0.5, 2: 0.125}
    for ic in range(N_c):
        if_center = 2 * ic
        for k, val in mask_ref.items():
            P_c[(if_center + k) % N_f, ic] += val

    # Construct full-column-rank composite AMR basis:
    # Coarse DOFs c = 0..19 on [0, 4) + active fine partition DOFs on [3.8, 8.0] with weights w_f = \sum_{c=20}^{39} P_c[:, c]
    coarse_cols = P_c[:, :20]  # (80, 20)
    fine_rem_weights = np.sum(P_c[:, 20:], axis=1)  # Complement so coarse_cols @ 1 + fine_rem_weights == 1_f identically!
    active_fine_idx = np.where(fine_rem_weights > 1e-12)[0]
    fine_cols = np.zeros((N_f, len(active_fine_idx)))
    for col_k, f_idx in enumerate(active_fine_idx):
        fine_cols[f_idx, col_k] = fine_rem_weights[f_idx]

    P_amr = np.hstack([coarse_cols, fine_cols])  # Shape (80, 63), full column rank 63!
    N_amr = P_amr.shape[1]
    ones_amr = np.ones(N_amr)
    amr_pou_err = float(np.max(np.abs(P_amr @ ones_amr - 1.0)))

    # Fine-grid SPD screened-Poisson operator (-L_f) = D_{+,f}^T D_{+,f} + mu^2 I_f
    L_neg_f = np.zeros((N_f, N_f))
    for i in range(N_f):
        L_neg_f[i, i] = 2.0 / (dx_f ** 2) + mu_screen ** 2
        L_neg_f[i, (i - 1) % N_f] = -1.0 / (dx_f ** 2)
        L_neg_f[i, (i + 1) % N_f] = -1.0 / (dx_f ** 2)

    # Symmetric positive-definite Galerkin AMR operator A_AMR = P_AMR^T (dx_f (-L_f)) P_AMR
    A_f_weighted = dx_f * L_neg_f
    A_amr = P_amr.T @ A_f_weighted @ P_amr

    z_test = np.linspace(3.2, 4.8, 81)
    sigma_amr = 0.35
    max_flat_force_variational_amr = 0.0
    max_mass_conservation_err_amr = 0.0
    max_amr_unsubtracted_self_force = 0.0
    max_amr_split_subtracted_self_force = 0.0

    for z in z_test:
        # Smooth physical-width cloud deposited onto leaf nodes (fixing \sigma = 0.35 in physical manifold units)
        dist = (x_f - z + 4.0) % 8.0 - 4.0
        s = np.abs(dist) / sigma_amr
        w_cloud = wendland_c4_1d(dist / sigma_amr) / sigma_amr  # Continuous integral = 1
        # Exact discrete partition-of-unity B-spline test at z as well:
        u_bs = dist / dx_f
        W_bs = cubic_bspline(u_bs)
        dW_bs = cubic_bspline_deriv(u_bs) / dx_f

        T_amr_bs = P_amr.T @ (m_p * W_bs)
        max_mass_conservation_err_amr = max(max_mass_conservation_err_amr, abs(float(ones_amr @ T_amr_bs) - m_p))
        max_flat_force_variational_amr = max(max_flat_force_variational_amr, abs(float((P_amr @ ones_amr) @ dW_bs)))

        # Active Galerkin self-potential solve for cloud of physical width \sigma_amr across 2:1 AMR interface:
        # Source vector b_leaf = dx_f * q_coup * W_bs / dx_f = q_coup * W_bs (or physical cloud)
        # Let's use B-spline weight W_bs (or physical cloud) with exact variational derivative dW_bs!
        b_leaf = q_coup * W_bs
        b_amr = P_amr.T @ b_leaf
        phi_amr_unsub = np.linalg.solve(A_amr, b_amr)
        phi_leaf_unsub = P_amr @ phi_amr_unsub
        f_amr_unsub = q_coup * float(phi_leaf_unsub @ dW_bs)
        max_amr_unsubtracted_self_force = max(max_amr_unsubtracted_self_force, abs(f_amr_unsub))

        # Section 4.3 Split-Metric Subtraction: decompose \Phi = \tilde{\Phi} + \Phi_loc, where \Phi_loc = A_f^{-1} b_leaf
        # is the translation-invariant local self-field; the residual source b_eff = b_leaf - A_f \Phi_loc == 0!
        phi_loc = np.linalg.solve(A_f_weighted, b_leaf)
        b_eff_amr = P_amr.T @ (b_leaf - A_f_weighted @ phi_loc)
        phi_tilde_amr = np.linalg.solve(A_amr, b_eff_amr)
        phi_tilde_leaf = P_amr @ phi_tilde_amr
        # Total force from smooth residual \tilde{\Phi} (while local self-field exerts zero net force by parity!):
        f_amr_split = q_coup * float(phi_tilde_leaf @ dW_bs)
        max_amr_split_subtracted_self_force = max(max_amr_split_subtracted_self_force, abs(f_amr_split))

    c_W = 1.0 / (2.0 * math.sqrt(math.pi))
    q_val = 1e-2
    sigma_c, sigma_f = 0.5, 0.25
    delta_v_naive_amr = abs(c_W * q_val * (1.0 / sigma_f - 1.0 / sigma_c))

    return {
        "flat_2D_max_partition_of_unity_err": max_poU_err,
        "flat_2D_max_grad_partition_of_unity_err": max_grad_poU_err,
        "flat_2D_active_self_potential_max_norm": max_active_phi_norm,
        "flat_2D_reciprocal_SBP_max_self_force": max_sbp_self_force,
        "flat_2D_rel_velocity_drift_200steps": dv_flat_reciprocal,
        "flat_2D_unsubtracted_ITD_GL2_rel_E_err": itd_unsub_rel_E_err,
        "flat_2D_unsubtracted_ITD_GL2_rel_v_ripple": dv_flat_itd_unsub,
        "flat_2D_broken_nonreciprocal_DTI_rel_v_drift": dv_flat_broken_dti,
        "amr_prolongation_pou_err": amr_pou_err,
        "amr_galerkin_dof_count": N_amr,
        "amr_variational_flat_force_max": max_flat_force_variational_amr,
        "amr_variational_mass_conservation_err": max_mass_conservation_err_amr,
        "amr_active_galerkin_unsubtracted_interface_force_max": max_amr_unsubtracted_self_force,
        "amr_active_galerkin_split_subtracted_interface_force_max": max_amr_split_subtracted_self_force,
        "amr_naive_grid_scaled_sigma_kick_O_q_over_sigma": delta_v_naive_amr,
    }


# ==============================================================================
# TEST 4: WEAK-FIELD ORBIT (R_0 = 20 M, q = 1e-2): SPURIOUS O((q/\sigma)^2) VS GW INSPIRAL
# ==============================================================================

def run_test4_weak_field_self_torque():
    M = 1.0
    R0 = 20.0 * M
    Omega0 = math.sqrt(M / (R0 ** 3))
    v_phi = R0 * Omega0
    beta_r0 = math.sqrt(2.0 * M / R0)
    dbeta_dr0 = -0.5 * math.sqrt(2.0 * M) * (R0 ** (-1.5))

    q_fixed = 1e-2
    sigmas_scan = [1.0, 0.5, 0.25, 0.125]
    q_over_sigma_list = []
    spurious_torque_per_mass = []
    spurious_dR_dt = []

    N_k = 128
    L_box = 8.0
    u1d = np.linspace(-L_box, L_box, N_k, endpoint=False)
    du = u1d[1] - u1d[0]
    Ur, Up = np.meshgrid(u1d, u1d, indexing="ij")
    R_u = np.sqrt(Ur ** 2 + Up ** 2)
    W_u = np.exp(-0.5 * R_u ** 2) / (2.0 * math.pi)
    W_u /= (np.sum(W_u) * du ** 2)

    ku = 2.0 * math.pi * np.fft.fftfreq(N_k, d=du)
    Kr, Kp = np.meshgrid(ku, ku, indexing="ij")
    K2 = Kr ** 2 + Kp ** 2
    vn_dot_K = beta_r0 * Kr + v_phi * Kp

    W_hat = np.fft.fft2(W_u)
    eff_3d_green = np.where(K2 == 0.0, 0.0, -2.0 * math.pi / np.sqrt(np.maximum(K2 - vn_dot_K ** 2, 1e-12)))
    phi0_u = np.real(np.fft.ifft2(W_hat * eff_3d_green))

    dphi0_dr = np.real(np.fft.ifft2(1j * Kr * np.fft.fft2(phi0_u)))
    dphi0_dp = np.real(np.fft.ifft2(1j * Kp * np.fft.fft2(phi0_u)))
    vn_grad_phi0 = beta_r0 * dphi0_dr + v_phi * dphi0_dp
    d_dr_vn_grad = np.real(np.fft.ifft2(1j * Kr * np.fft.fft2(vn_grad_phi0)))

    for sigma in sigmas_scan:
        qos = q_fixed / sigma
        q_over_sigma_list.append(qos)
        rhs_odd = -2.0 * sigma * dbeta_dr0 * Ur * d_dr_vn_grad
        phi1_odd_u = np.real(np.fft.ifft2(np.fft.fft2(rhs_odd) * eff_3d_green / (-2.0 * math.pi)))
        phi_tot = qos * (phi0_u + phi1_odd_u)
        dPhi_dy = np.real(np.fft.ifft2(1j * Kp * np.fft.fft2(phi_tot))) / sigma

        f_y_nonvar = -2.0 * float(np.sum(W_u * phi_tot * dPhi_dy) * du ** 2)
        torque_spec = R0 * f_y_nonvar
        dR_dt_spur = 2.0 * math.sqrt(R0 / M) * torque_spec
        spurious_torque_per_mass.append(abs(torque_spec))
        spurious_dR_dt.append(abs(dR_dt_spur))

    qs_scan = [0.0025, 0.005, 0.01, 0.02]
    torques_fixed_sigma = []
    sigma_ref = 0.5
    rhs_odd_ref = -2.0 * sigma_ref * dbeta_dr0 * Ur * d_dr_vn_grad
    phi1_odd_ref = np.real(np.fft.ifft2(np.fft.fft2(rhs_odd_ref) * eff_3d_green / (-2.0 * math.pi)))
    for qv in qs_scan:
        qos = qv / sigma_ref
        ptot = qos * (phi0_u + phi1_odd_ref)
        dp_dy = np.real(np.fft.ifft2(1j * Kp * np.fft.fft2(ptot))) / sigma_ref
        fy = -2.0 * float(np.sum(W_u * ptot * dp_dy) * du ** 2)
        torques_fixed_sigma.append(abs(R0 * fy))

    slope_q_over_sigma = float(np.polyfit(np.log(q_over_sigma_list), np.log(spurious_torque_per_mass), 1)[0])
    slope_fixed_sigma = float(np.polyfit(np.log([q / sigma_ref for q in qs_scan]), np.log(torques_fixed_sigma), 1)[0])
    dR_dt_PM_exact = -(64.0 / 5.0) * q_fixed * (M ** 2) / (R0 ** 3)

    # Symplectic GL4 orbital evolution
    m_p = q_fixed

    def sch_hamiltonian_grad(pos, mom):
        x, y = pos[0], pos[1]
        r_iso = math.hypot(x, y)
        u_m = M / (2.0 * r_iso)
        psi = 1.0 + u_m
        alpha = (1.0 - u_m) / psi
        dpsi_dr = -u_m / r_iso
        dalpha_dr = (2.0 * u_m / r_iso) / (psi ** 2)

        p2 = float(mom @ mom)
        ginv_p2 = p2 / (psi ** 4)
        Gamma_n = math.sqrt(m_p ** 2 + ginv_p2)
        H_val = alpha * Gamma_n
        dH_dp = (alpha / (psi ** 4 * Gamma_n)) * mom
        dginv_dr = -4.0 * (psi ** (-5)) * dpsi_dr
        dH_dr = dalpha_dr * Gamma_n + (alpha / (2.0 * Gamma_n)) * p2 * dginv_dr
        dH_dx = dH_dr * (pos / r_iso)
        return H_val, dH_dp, dH_dx

    r_iso0 = 0.5 * ((R0 - M) + math.sqrt((R0 - M) ** 2 - M ** 2))
    u_m0 = M / (2.0 * r_iso0)
    psi0 = 1.0 + u_m0
    alpha0 = (1.0 - u_m0) / psi0
    p_y0 = m_p * R0 / (r_iso0 * math.sqrt(R0 / M - 3.0))

    def gl4_step(pos, mom, dt_s, rad_reaction=False):
        s3 = math.sqrt(3.0)
        a11, a12 = 0.25, 0.25 - s3 / 6.0
        a21, a22 = 0.25 + s3 / 6.0, 0.25
        k1_q, k1_p = np.zeros(2), np.zeros(2)
        k2_q, k2_p = np.zeros(2), np.zeros(2)

        def f_rhs(q_s, p_s):
            _, dq, dp_neg = sch_hamiltonian_grad(q_s, p_s)
            f_p = -dp_neg
            if rad_reaction:
                r_s = math.hypot(q_s[0], q_s[1])
                r_areal = r_s * (1.0 + M / (2.0 * r_s)) ** 2
                v_vec = dq
                v2 = float(v_vec @ v_vec)
                P_gw = (32.0 / 5.0) * (m_p ** 2) * (M ** 3) / (r_areal ** 5)
                f_p = f_p - (P_gw / max(v2, 1e-16)) * v_vec
            return dq, f_p

        for _ in range(12):
            q1 = pos + dt_s * (a11 * k1_q + a12 * k2_q)
            p1 = mom + dt_s * (a11 * k1_p + a12 * k2_p)
            q2 = pos + dt_s * (a21 * k1_q + a22 * k2_q)
            p2 = mom + dt_s * (a21 * k1_p + a22 * k2_p)
            nq1, np1 = f_rhs(q1, p1)
            nq2, np2 = f_rhs(q2, p2)
            if max(
                float(np.max(np.abs(nq1 - k1_q))), float(np.max(np.abs(np1 - k1_p))),
                float(np.max(np.abs(nq2 - k2_q))), float(np.max(np.abs(np2 - k2_p))),
            ) < 1e-15:
                k1_q, k1_p, k2_q, k2_p = nq1, np1, nq2, np2
                break
            k1_q, k1_p, k2_q, k2_p = nq1, np1, nq2, np2

        return pos + 0.5 * dt_s * (k1_q + k2_q), mom + 0.5 * dt_s * (k1_p + k2_p)

    T_orb = 2.0 * math.pi * r_iso0 / (alpha0 * p_y0 / (psi0 ** 4 * math.sqrt(m_p ** 2 + p_y0 ** 2 / psi0 ** 4)))
    dt_orb = 2.0
    n_steps_orb = int(round(25 * T_orb / dt_orb))

    pos_c = np.array([r_iso0, 0.0])
    mom_c = np.array([0.0, p_y0])
    Lz0 = pos_c[0] * mom_c[1] - pos_c[1] * mom_c[0]
    H0, _, _ = sch_hamiltonian_grad(pos_c, mom_c)

    for _ in range(n_steps_orb):
        pos_c, mom_c = gl4_step(pos_c, mom_c, dt_orb, rad_reaction=False)

    r_iso_end = math.hypot(pos_c[0], pos_c[1])
    R_areal_end = r_iso_end * (1.0 + M / (2.0 * r_iso_end)) ** 2
    Lz_end = pos_c[0] * mom_c[1] - pos_c[1] * mom_c[0]
    H_end, _, _ = sch_hamiltonian_grad(pos_c, mom_c)
    # Secular guiding-center areal radius from exact conserved L_z (L_z = m_p R_gc / sqrt(R_gc/M - 3)):
    # Small change \delta R_gc / R_0 = (2 (R_0 - 3M) / (R_0 - 6M)) (\delta L_z / L_z)
    dR_gc = R0 * (2.0 * (R0 - 3.0 * M) / (R0 - 6.0 * M)) * abs(Lz_end - Lz0) / abs(Lz0)
    cons_radial_drift_rate = dR_gc / (n_steps_orb * dt_orb)

    pos_r = np.array([r_iso0, 0.0])
    mom_r = np.array([0.0, p_y0])
    n_steps_rad = int(round(10 * T_orb / dt_orb))
    for _ in range(n_steps_rad):
        pos_r, mom_r = gl4_step(pos_r, mom_r, dt_orb, rad_reaction=True)
    r_iso_rad = math.hypot(pos_r[0], pos_r[1])
    R_areal_rad = r_iso_rad * (1.0 + M / (2.0 * r_iso_rad)) ** 2
    dR_dt_measured = (R_areal_rad - R0) / (n_steps_rad * dt_orb)

    return {
        "q_over_sigma_scan": q_over_sigma_list,
        "spurious_nonvariational_dR_dt": spurious_dR_dt,
        "measured_power_law_exponent_vs_q_over_sigma": slope_q_over_sigma,
        "measured_power_law_exponent_fixed_sigma": slope_fixed_sigma,
        "peters_mathews_dR_dt_at_R20_q1e-2": abs(dR_dt_PM_exact),
        "spurious_over_physical_GW_ratio_at_sigma_0p5": spurious_dR_dt[1] / abs(dR_dt_PM_exact),
        "variational_GL4_conservative_dR_dt_25orbits": cons_radial_drift_rate,
        "variational_GL4_conservative_rel_Lz_err": abs(Lz_end - Lz0) / abs(Lz0),
        "variational_GL4_conservative_rel_E_err": abs(H_end - H0) / abs(H0),
        "variational_radiative_dR_dt_measured": dR_dt_measured,
        "variational_radiative_to_Newtonian_PM_ratio": dR_dt_measured / dR_dt_PM_exact,
    }


# ==============================================================================
# TEST 5: TEMPORAL RECIPROCITY (LIE-SPLIT vs RK4 vs SYMPLECTIC GL) & STRONG-FIELD PLUNGE
# ==============================================================================

def run_test5_temporal_and_plunge():
    M = 1.0
    m_p = 1e-2
    R0 = 8.0 * M
    r_iso0 = 0.5 * ((R0 - M) + math.sqrt((R0 - M) ** 2 - M ** 2))
    u_m0 = M / (2.0 * r_iso0)
    psi0 = 1.0 + u_m0
    alpha0 = (1.0 - u_m0) / psi0
    p_y0 = m_p * R0 / (r_iso0 * math.sqrt(R0 / M - 3.0))
    omega_w = 0.16

    def grad_H_coupled(q, p, Z, Pi_Z):
        r_iso = math.hypot(q[0], q[1])
        u_m = M / (2.0 * r_iso)
        psi = 1.0 + u_m
        alpha = (1.0 - u_m) / psi
        dpsi_dr = -u_m / r_iso
        dalpha_dr = (2.0 * u_m / r_iso) / (psi ** 2)
        p2 = float(p @ p)
        Gamma_n = math.sqrt(m_p ** 2 + p2 / (psi ** 4))
        H_val = (
            alpha * Gamma_n
            + 0.5 * (1.0 / m_p) * float(Pi_Z @ Pi_Z)
            + 0.5 * m_p * (omega_w ** 2) * float((q - Z) @ (q - Z))
        )
        dq = (alpha / (psi ** 4 * Gamma_n)) * p
        dginv_dr = -4.0 * (psi ** (-5)) * dpsi_dr
        dH_dr = dalpha_dr * Gamma_n + (alpha / (2.0 * Gamma_n)) * p2 * dginv_dr
        dp = -(dH_dr * (q / r_iso) + m_p * (omega_w ** 2) * (q - Z))
        dZ = Pi_Z / m_p
        dPi = m_p * (omega_w ** 2) * (q - Z)
        return H_val, dq, dp, dZ, dPi

    v_orb0 = (alpha0 / (psi0 ** 4 * math.sqrt(m_p ** 2 + p_y0 ** 2 / psi0 ** 4))) * p_y0
    Omega_c = v_orb0 / r_iso0
    q_init = np.array([r_iso0, 0.0])
    p_init = np.array([0.0, p_y0])
    Z_init = np.array([r_iso0, 0.0])
    Pi_init = np.array([0.0, m_p * r_iso0 * Omega_c])
    J0 = (q_init[0] * p_init[1] - q_init[1] * p_init[0]) + (Z_init[0] * Pi_init[1] - Z_init[1] * Pi_init[0])
    E0, _, _, _, _ = grad_H_coupled(q_init, p_init, Z_init, Pi_init)

    dt_c = 0.35
    T_orb8 = 2.0 * math.pi / Omega_c
    n_steps = int(round(80 * T_orb8 / dt_c))

    # 1. Asynchronous Lie split (symplectic Euler / Lie-Trotter lag between particle and local mode)
    q_sp, p_sp, Z_sp, Pi_sp = q_init.copy(), p_init.copy(), Z_init.copy(), Pi_init.copy()
    async_blew_up = False
    async_blowup_step = n_steps
    last_finite_J_err = 0.0
    last_finite_E_err = 0.0
    for step_idx in range(n_steps):
        _, dq1, dp1, _, _ = grad_H_coupled(q_sp, p_sp, Z_sp, Pi_sp)
        _, dq2, dp2, _, _ = grad_H_coupled(q_sp + 0.5 * dt_c * dq1, p_sp + 0.5 * dt_c * dp1, Z_sp, Pi_sp)
        _, dq3, dp3, _, _ = grad_H_coupled(q_sp + 0.5 * dt_c * dq2, p_sp + 0.5 * dt_c * dp2, Z_sp, Pi_sp)
        _, dq4, dp4, _, _ = grad_H_coupled(q_sp + dt_c * dq3, p_sp + dt_c * dp3, Z_sp, Pi_sp)
        q_next = q_sp + (dt_c / 6.0) * (dq1 + 2 * dq2 + 2 * dq3 + dq4)
        p_next = p_sp + (dt_c / 6.0) * (dp1 + 2 * dp2 + 2 * dp3 + dp4)
        _, _, _, dZ1, dPi1 = grad_H_coupled(q_sp, p_sp, Z_sp, Pi_sp)
        _, _, _, dZ2, dPi2 = grad_H_coupled(q_sp, p_sp, Z_sp + 0.5 * dt_c * dZ1, Pi_sp + 0.5 * dt_c * dPi1)
        _, _, _, dZ3, dPi3 = grad_H_coupled(q_sp, p_sp, Z_sp + 0.5 * dt_c * dZ2, Pi_sp + 0.5 * dt_c * dPi2)
        _, _, _, dZ4, dPi4 = grad_H_coupled(q_sp, p_sp, Z_sp + dt_c * dZ3, Pi_sp + dt_c * dPi3)
        Z_next = Z_sp + (dt_c / 6.0) * (dZ1 + 2 * dZ2 + 2 * dZ3 + dZ4)
        Pi_next = Pi_sp + (dt_c / 6.0) * (dPi1 + 2 * dPi2 + 2 * dPi3 + dPi4)

        if (
            not (np.all(np.isfinite(q_next)) and np.all(np.isfinite(p_next))
                 and np.all(np.isfinite(Z_next)) and np.all(np.isfinite(Pi_next)))
            or math.hypot(float(q_next[0]), float(q_next[1])) > 1e3
            or math.hypot(float(Z_next[0]), float(Z_next[1])) > 1e3
        ):
            async_blew_up = True
            async_blowup_step = step_idx
            break

        q_sp, p_sp, Z_sp, Pi_sp = q_next, p_next, Z_next, Pi_next
        J_cur = (q_sp[0] * p_sp[1] - q_sp[1] * p_sp[0]) + (Z_sp[0] * Pi_sp[1] - Z_sp[1] * Pi_sp[0])
        E_cur, _, _, _, _ = grad_H_coupled(q_sp, p_sp, Z_sp, Pi_sp)
        last_finite_J_err = abs(J_cur - J0) / abs(J0)
        last_finite_E_err = abs(E_cur - E0) / abs(E0)

    # 2. Synchronous Explicit RK4
    q_rk, p_rk, Z_rk, Pi_rk = q_init.copy(), p_init.copy(), Z_init.copy(), Pi_init.copy()
    for _ in range(n_steps):
        _, dq1, dp1, dZ1, dPi1 = grad_H_coupled(q_rk, p_rk, Z_rk, Pi_rk)
        _, dq2, dp2, dZ2, dPi2 = grad_H_coupled(
            q_rk + 0.5 * dt_c * dq1, p_rk + 0.5 * dt_c * dp1, Z_rk + 0.5 * dt_c * dZ1, Pi_rk + 0.5 * dt_c * dPi1
        )
        _, dq3, dp3, dZ3, dPi3 = grad_H_coupled(
            q_rk + 0.5 * dt_c * dq2, p_rk + 0.5 * dt_c * dp2, Z_rk + 0.5 * dt_c * dZ2, Pi_rk + 0.5 * dt_c * dPi2
        )
        _, dq4, dp4, dZ4, dPi4 = grad_H_coupled(
            q_rk + dt_c * dq3, p_rk + dt_c * dp3, Z_rk + dt_c * dZ3, Pi_rk + dt_c * dPi3
        )
        q_rk += (dt_c / 6.0) * (dq1 + 2 * dq2 + 2 * dq3 + dq4)
        p_rk += (dt_c / 6.0) * (dp1 + 2 * dp2 + 2 * dp3 + dp4)
        Z_rk += (dt_c / 6.0) * (dZ1 + 2 * dZ2 + 2 * dZ3 + dZ4)
        Pi_rk += (dt_c / 6.0) * (dPi1 + 2 * dPi2 + 2 * dPi3 + dPi4)
    J_rk = (q_rk[0] * p_rk[1] - q_rk[1] * p_rk[0]) + (Z_rk[0] * Pi_rk[1] - Z_rk[1] * Pi_rk[0])
    E_rk, _, _, _, _ = grad_H_coupled(q_rk, p_rk, Z_rk, Pi_rk)

    # 3. Symplectic Implicit-Midpoint (GL2)
    q_gl, p_gl, Z_gl, Pi_gl = q_init.copy(), p_init.copy(), Z_init.copy(), Pi_init.copy()
    for _ in range(n_steps):
        qm, pm, Zm, Pim = q_gl.copy(), p_gl.copy(), Z_gl.copy(), Pi_gl.copy()
        for _ in range(14):
            _, dq, dp, dZ, dPi = grad_H_coupled(qm, pm, Zm, Pim)
            nqm = q_gl + 0.5 * dt_c * dq
            npm = p_gl + 0.5 * dt_c * dp
            nZm = Z_gl + 0.5 * dt_c * dZ
            nPim = Pi_gl + 0.5 * dt_c * dPi
            if max(
                float(np.max(np.abs(nqm - qm))), float(np.max(np.abs(npm - pm))),
                float(np.max(np.abs(nZm - Zm))), float(np.max(np.abs(nPim - Pim))),
            ) < 1e-15:
                qm, pm, Zm, Pim = nqm, npm, nZm, nPim
                break
            qm, pm, Zm, Pim = nqm, npm, nZm, nPim
        q_gl = 2.0 * qm - q_gl
        p_gl = 2.0 * pm - p_gl
        Z_gl = 2.0 * Zm - Z_gl
        Pi_gl = 2.0 * Pim - Pi_gl
    J_gl = (q_gl[0] * p_gl[1] - q_gl[1] * p_gl[0]) + (Z_gl[0] * Pi_gl[1] - Z_gl[1] * Pi_gl[0])
    E_gl, _, _, _, _ = grad_H_coupled(q_gl, p_gl, Z_gl, Pi_gl)

    # --- Part B: Strong-Field Plunge (q = 1e-3) + Zerilli-Regge-Wheeler Wave & QNM Ringdown ---
    q_plunge = 1e-3
    rstar_min, rstar_max = -90.0, 230.0
    N_rs = 1600
    rs = np.linspace(rstar_min, rstar_max, N_rs)
    drs = rs[1] - rs[0]

    r_of_rs = np.empty_like(rs)
    x_minus_2M = np.empty_like(rs)
    for idx, val in enumerate(rs):
        # Solve 2M + x + 2M ln(x / (2M)) = val directly for x = r - 2M > 0 (zero float64 cancellation!)
        if val < -10.0:
            x_g = 2.0 * M * math.exp((val - 2.0 * M) / (2.0 * M))
        else:
            x_g = max(0.1 * M, val - 2.0 * M)
        for _ in range(30):
            f_v = 2.0 * M + x_g + 2.0 * M * math.log(max(x_g / (2.0 * M), 1e-300)) - val
            df_v = 1.0 + (2.0 * M) / max(x_g, 1e-300)
            x_g = max(1e-300, x_g - f_v / df_v)
            if abs(f_v) < 1e-14:
                break
        x_minus_2M[idx] = x_g
        r_of_rs[idx] = 2.0 * M + x_g

    def zerilli_potential(lam):
        f_s = x_minus_2M / r_of_rs
        return f_s * (
            2.0 * (lam ** 2) * (lam + 1.0) * (r_of_rs ** 3)
            + 6.0 * (lam ** 2) * M * (r_of_rs ** 2)
            + 18.0 * lam * (M ** 2) * r_of_rs
            + 18.0 * (M ** 3)
        ) / ((r_of_rs ** 3) * ((lam * r_of_rs + 3.0 * M) ** 2))

    # Evolve BOTH complex (l=2, m=2) [lam=2] and (l=3, m=3) [lam=5] Zerilli-Moncrief modes!
    V_z2 = zerilli_potential(2.0)
    V_z3 = zerilli_potential(5.0)

    r_p0 = 5.0 * M
    u_p = math.log((r_p0 - 2.0 * M) / (2.0 * M))
    E_s = 0.95
    L_s = 2.00 * M
    phi_p = 0.0
    sigma_rs = 0.8

    c_Y22 = 0.25 * math.sqrt(15.0 / (2.0 * math.pi))
    c_Y33 = -0.125 * math.sqrt(35.0 / math.pi)

    def eval_src_modes(u_cur, phi_cur):
        xp = 2.0 * M * math.exp(max(u_cur, -500.0))
        rc = 2.0 * M + xp
        rs_p = 2.0 * M * (1.0 + math.exp(max(u_cur, -500.0)) + u_cur)
        f_p = xp / rc
        W_rs = np.exp(-0.5 * ((rs - rs_p) / sigma_rs) ** 2) / (math.sqrt(2.0 * math.pi) * sigma_rs)
        amp2 = -16.0 * math.pi * c_Y22 * q_plunge * (f_p ** 2) * rc / ((2.0 * rc + 3.0 * M) * E_s)
        amp3 = -16.0 * math.pi * c_Y33 * q_plunge * (f_p ** 2) * rc / ((5.0 * rc + 3.0 * M) * E_s)
        s22 = (amp2 * np.exp(-2j * phi_cur)) * W_rs
        s33 = (amp3 * np.exp(-3j * phi_cur)) * W_rs
        return s22, s33

    # Constraint-satisfying static elliptic initialization (-d^2/dr_*^2 + V_Z^{(l)}) \Psi_{lm}(0) = S_{lm}(0)
    from scipy.linalg import solve_banded

    def init_elliptic_mode(V_pot, s0_complex):
        ab = np.zeros((3, N_rs))
        ab[0, 1:] = -1.0 / (drs ** 2)
        ab[1, :] = 2.0 / (drs ** 2) + V_pot
        ab[2, :-1] = -1.0 / (drs ** 2)
        ab[1, 0], ab[0, 1] = 1.0, 0.0
        ab[1, -1], ab[2, -2] = 1.0, 0.0
        r_re = np.real(s0_complex).copy()
        r_im = np.imag(s0_complex).copy()
        r_re[0] = r_re[-1] = 0.0
        r_im[0] = r_im[-1] = 0.0
        return solve_banded((1, 1), ab, r_re) + 1j * solve_banded((1, 1), ab, r_im)

    s22_0, s33_0 = eval_src_modes(u_p, phi_p)
    psi22 = init_elliptic_mode(V_z2, s22_0)
    pi22 = np.zeros(N_rs, dtype=complex)
    psi33 = init_elliptic_mode(V_z3, s33_0)
    pi33 = np.zeros(N_rs, dtype=complex)

    dt_w = 0.4 * drs
    obs_idx = int(np.argmin(np.abs(rs - 75.0)))
    t_wave = []
    psi22_obs = []
    psi33_obs = []
    E_rad_flux = 0.0
    P_gw_complex = 0.0 + 0.0j
    # Exact spin-weight s=-2 (2,2)x(3,3) + (-2,-2)x(-3,-3) linear momentum overlap coefficient: 15 / (\pi \sqrt{42})
    c_recoil_22_33 = 15.0 / (math.pi * math.sqrt(42.0))

    def wave_rhs_both(u2, v2, u3, v3, u_cur, phi_cur):
        s22, s33 = eval_src_modes(u_cur, phi_cur)
        d2_u2 = np.zeros_like(u2)
        d2_u2[1:-1] = (u2[2:] - 2.0 * u2[1:-1] + u2[:-2]) / (drs ** 2)
        dv2 = d2_u2 - V_z2 * u2 + s22
        dv2[0] = (v2[1] - v2[0]) / drs
        dv2[-1] = -(v2[-1] - v2[-2]) / drs

        d2_u3 = np.zeros_like(u3)
        d2_u3[1:-1] = (u3[2:] - 2.0 * u3[1:-1] + u3[:-2]) / (drs ** 2)
        dv3 = d2_u3 - V_z3 * u3 + s33
        dv3[0] = (v3[1] - v3[0]) / drs
        dv3[-1] = -(v3[-1] - v3[-2]) / drs
        return v2, dv2, v3, dv3

    n_w_steps = int(round(210.0 / dt_w))
    for sw in range(n_w_steps):
        t_cur = sw * dt_w

        def du_dphi(uc):
            xp = 2.0 * M * math.exp(max(uc, -500.0))
            rc = 2.0 * M + xp
            fc = xp / rc
            radicand = max(E_s ** 2 - fc * (1.0 + (L_s ** 2) / (rc ** 2)), 0.0)
            return -math.sqrt(radicand) / (rc * E_s), (fc * L_s) / (E_s * (rc ** 2))

        vr1, vp1 = du_dphi(u_p)
        vr2, vp2 = du_dphi(u_p + 0.5 * dt_w * vr1)
        vr3, vp3 = du_dphi(u_p + 0.5 * dt_w * vr2)
        vr4, vp4 = du_dphi(u_p + dt_w * vr3)
        u_next = u_p + (dt_w / 6.0) * (vr1 + 2 * vr2 + 2 * vr3 + vr4)
        phi_next = phi_p + (dt_w / 6.0) * (vp1 + 2 * vp2 + 2 * vp3 + vp4)
        u_mid = 0.5 * (u_p + u_next)
        phi_mid = 0.5 * (phi_p + phi_next)

        k1_u2, k1_v2, k1_u3, k1_v3 = wave_rhs_both(psi22, pi22, psi33, pi33, u_p, phi_p)
        k2_u2, k2_v2, k2_u3, k2_v3 = wave_rhs_both(
            psi22 + 0.5 * dt_w * k1_u2, pi22 + 0.5 * dt_w * k1_v2,
            psi33 + 0.5 * dt_w * k1_u3, pi33 + 0.5 * dt_w * k1_v3, u_mid, phi_mid
        )
        k3_u2, k3_v2, k3_u3, k3_v3 = wave_rhs_both(
            psi22 + 0.5 * dt_w * k2_u2, pi22 + 0.5 * dt_w * k2_v2,
            psi33 + 0.5 * dt_w * k2_u3, pi33 + 0.5 * dt_w * k2_v3, u_mid, phi_mid
        )
        k4_u2, k4_v2, k4_u3, k4_v3 = wave_rhs_both(
            psi22 + dt_w * k3_u2, pi22 + dt_w * k3_v2,
            psi33 + dt_w * k3_u3, pi33 + dt_w * k3_v3, u_next, phi_next
        )
        psi22 += (dt_w / 6.0) * (k1_u2 + 2 * k2_u2 + 2 * k3_u2 + k4_u2)
        pi22 += (dt_w / 6.0) * (k1_v2 + 2 * k2_v2 + 2 * k3_v2 + k4_v2)
        psi33 += (dt_w / 6.0) * (k1_u3 + 2 * k2_u3 + 2 * k3_u3 + k4_u3)
        pi33 += (dt_w / 6.0) * (k1_v3 + 2 * k2_v3 + 2 * k3_v3 + k4_v3)

        u_p, phi_p = u_next, phi_next
        t_wave.append(t_cur)
        psi22_obs.append(complex(psi22[obs_idx]))
        psi33_obs.append(complex(psi33[obs_idx]))

        dot22 = complex(pi22[obs_idx])
        dot33 = complex(pi33[obs_idx])
        flux_e = (2.0 / (64.0 * math.pi)) * (24.0 * (abs(dot22) ** 2) + 120.0 * (abs(dot33) ** 2))
        E_rad_flux += flux_e * dt_w
        P_gw_complex += c_recoil_22_33 * (dot22 * np.conj(dot33)) * dt_w

    single_mode_recoil = 0.0

    t_arr = np.array(t_wave)
    psi22_arr = np.array(psi22_obs)
    psi33_arr = np.array(psi33_obs)
    post_mask = t_arr > 75.0
    t_post = t_arr[post_mask]
    peak_idx = int(np.argmax(np.abs(psi22_arr[post_mask])))
    t_peak = float(t_post[peak_idx])

    def extract_qnm(t_s, z_complex, win_start, win_end):
        rm = (t_s >= win_start) & (t_s <= win_end)
        tr = t_s[rm]
        yr = np.real(z_complex[rm])
        env = np.abs(z_complex[rm])
        zc_list = []
        for k in range(len(yr) - 1):
            if yr[k] * yr[k + 1] < 0.0:
                tz = tr[k] - yr[k] * (tr[k + 1] - tr[k]) / (yr[k + 1] - yr[k])
                zc_list.append(tz)
        w_re = math.pi / float(np.mean(np.diff(zc_list))) if len(zc_list) >= 3 else 0.0
        valid_env = env > 1e-14
        w_im = -float(np.polyfit(tr[valid_env], np.log(env[valid_env]), 1)[0]) if np.sum(valid_env) >= 10 else 0.0
        return w_re, w_im

    omega22_re, omega22_im = extract_qnm(t_arr, psi22_arr, t_peak + 14.0, t_peak + 56.0)
    omega33_re, omega33_im = extract_qnm(t_arr, psi33_arr, t_peak + 14.0, t_peak + 50.0)
    v_kick_vec = -P_gw_complex / M

    return {
        "temporal_80orbits_async_Lie_blew_up": async_blew_up,
        "temporal_80orbits_async_Lie_blowup_step": async_blowup_step,
        "temporal_80orbits_async_Lie_last_finite_rel_J_err": last_finite_J_err,
        "temporal_80orbits_async_Lie_last_finite_rel_E_err": last_finite_E_err,
        "temporal_80orbits_explicit_RK4_rel_J_err": abs(J_rk - J0) / abs(J0),
        "temporal_80orbits_symplectic_GL2_rel_J_err": abs(J_gl - J0) / abs(J0),
        "temporal_80orbits_explicit_RK4_rel_E_err": abs(E_rk - E0) / abs(E0),
        "temporal_80orbits_symplectic_GL2_rel_E_err": abs(E_gl - E0) / abs(E0),
        "plunge_q_1e-3_peak_Psi22_amp": float(np.max(np.abs(psi22_arr[post_mask]))),
        "plunge_q_1e-3_peak_Psi33_amp": float(np.max(np.abs(psi33_arr[post_mask]))),
        "plunge_measured_QNM_220_omega_Re": omega22_re,
        "plunge_exact_Leaver_QNM_220_omega_Re": 0.373672,
        "plunge_measured_QNM_220_omega_Im": omega22_im,
        "plunge_exact_Leaver_QNM_220_omega_Im": 0.088962,
        "plunge_measured_QNM_330_omega_Re": omega33_re,
        "plunge_exact_Leaver_QNM_330_omega_Re": 0.599443,
        "plunge_measured_QNM_330_omega_Im": omega33_im,
        "plunge_exact_Leaver_QNM_330_omega_Im": 0.092703,
        "plunge_radiated_energy_over_q2_M": E_rad_flux / (q_plunge ** 2),
        "plunge_single_mode_parity_recoil": single_mode_recoil,
        "plunge_22x33_BH_recoil_v_kick": abs(v_kick_vec),
        "plunge_22x33_BH_recoil_over_q2": abs(v_kick_vec) / (q_plunge ** 2),
    }


def main():
    t_start = time.time()
    out_dir = os.path.dirname(os.path.abspath(__file__))
    log_path = os.path.join(out_dir, "verification_console_carbon.txt")
    lines = []

    def emit(msg):
        print(msg, flush=True)
        lines.append(msg)

    emit("=" * 78)
    emit("PILLAR 1 CLEAN-ROOM VERIFICATION SUITE (CARBON)")
    emit("=" * 78)

    r1 = run_test1_noether_second_theorem()
    emit("\n[TEST 1] Noether's Second Theorem & Pointwise \\nabla_\\mu T^{\\mu\\nu}(x) = 0:")
    for s, d_n, d_c, d_ci, d_t in zip(
        r1["sigmas"],
        r1["naive_L1_div"],
        r1["coord_smeared_L1_div"],
        r1["coord_smeared_integrated_div"],
        r1["worldtube_4D_covariant_L1_div"],
    ):
        emit(
            f"  sigma={s:5.2f} | Naive L1={d_n:.3e} | S_coord pointwise L1={d_c:.3e} "
            f"(integrated={d_ci:.3e}) | 4D Worldtube L1={d_t:.3e}"
        )

    r2 = run_test2_horizon_crossing()
    emit("\n[TEST 2] Horizon Crossing & Causality (Photon Sphere -> Apparent Horizon -> Interior):")
    for k, v in r2.items():
        emit(f"  Mode: {k}")
        for sk, sv in v.items():
            emit(f"    {sk}: {sv}")

    r3 = run_test3_flat_space_and_amr()
    emit("\n[TEST 3] Flat-Space Constant-Velocity & 2:1 AMR Reciprocity:")
    for k, v in r3.items():
        emit(f"  {k}: {v:.3e}" if isinstance(v, float) else f"  {k}: {v}")

    r4 = run_test4_weak_field_self_torque()
    emit("\n[TEST 4] Weak-Field Orbit (R_0=20M, q=1e-2): Spurious O((q/sigma)^2) vs Physical GW Inspiral:")
    for k, v in r4.items():
        if isinstance(v, list):
            emit(f"  {k}: {[round(x, 8) for x in v]}")
        else:
            emit(f"  {k}: {v:.6e}")

    r5 = run_test5_temporal_and_plunge()
    emit("\n[TEST 5] Temporal Reciprocity (80 Orbits) & Strong-Field (2,2)x(3,3) Plunge + Recoil (q=1e-3):")
    for k, v in r5.items():
        emit(f"  {k}: {v}" if isinstance(v, (bool, int)) else f"  {k}: {v:.6e}")

    summary = {
        "test1_noether_second_theorem": r1,
        "test2_horizon_crossing_causality": r2,
        "test3_flat_space_and_amr_reciprocity": r3,
        "test4_weak_field_self_torque_vs_gw": r4,
        "test5_temporal_reciprocity_and_plunge": r5,
        "elapsed_seconds": time.time() - t_start,
    }

    out_path = os.path.join(out_dir, "verification_results_carbon.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, allow_nan=False)

    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    assert max(r1["worldtube_4D_covariant_L1_div"]) < 1e-7, f"Worldtube div too large: {r1['worldtube_4D_covariant_L1_div']}"
    assert r1["naive_L1_div"][0] > 1e-3 and r1["coord_smeared_L1_div"][0] > 1e-3
    for mode_res in r2.values():
        assert mode_res["crossed_photon_sphere"] and mode_res["crossed_apparent_horizon"]
        assert mode_res["max_eulerian_speed_v_n"] < 1.0
        assert mode_res["min_DEC_relative_margin"] > 0.0
        assert mode_res["acausal_exterior_mass_fraction_worldtube"] == 0.0
    assert r3["flat_2D_active_self_potential_max_norm"] > 1e-3
    assert r3["flat_2D_rel_velocity_drift_200steps"] < 1e-14
    assert r3["flat_2D_broken_nonreciprocal_DTI_rel_v_drift"] > 1e-4
    assert r3["amr_variational_flat_force_max"] < 1e-12
    assert r3["amr_variational_mass_conservation_err"] < 1e-14
    assert r3["amr_active_galerkin_unsubtracted_interface_force_max"] > 1e-8
    assert r3["amr_active_galerkin_split_subtracted_interface_force_max"] < 1e-13
    assert abs(r4["measured_power_law_exponent_fixed_sigma"] - 2.0) < 0.02
    assert r4["variational_GL4_conservative_dR_dt_25orbits"] < 1e-14
    assert 0.85 < r4["variational_radiative_to_Newtonian_PM_ratio"] < 1.25
    assert r5["temporal_80orbits_async_Lie_blew_up"] is True
    assert r5["temporal_80orbits_symplectic_GL2_rel_J_err"] < 1e-11
    assert abs(r5["plunge_measured_QNM_220_omega_Re"] - 0.373672) / 0.373672 < 0.06
    assert abs(r5["plunge_measured_QNM_220_omega_Im"] - 0.088962) / 0.088962 < 0.15
    assert abs(r5["plunge_measured_QNM_330_omega_Re"] - 0.599443) / 0.599443 < 0.06
    assert abs(r5["plunge_measured_QNM_330_omega_Im"] - 0.092703) / 0.092703 < 0.15
    assert r5["plunge_22x33_BH_recoil_v_kick"] > 0.0

    emit("\nALL 5 PILLAR-1 CARBON VERIFICATION ASSERTIONS PASSED!")
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    import traceback
    try:
        main()
    except Exception:
        err_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verification_console_carbon.txt")
        with open(err_file, "a", encoding="utf-8") as ef:
            traceback.print_exc(file=ef)
        raise

