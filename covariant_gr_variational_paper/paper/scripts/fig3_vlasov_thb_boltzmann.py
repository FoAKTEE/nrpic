#!/usr/bin/env python3
"""Generate Figure 3: Kerr-Schild massive/null plunges, 2:1 AMR THB-splines, AP Boltzmann H-theorem, and FCT-UGKS."""
from math import erf
import sys
from pathlib import Path
import matplotlib as mpl
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, MASK_LINE, PAL, make_grid2x2_fig, no_minor_labels, save_pub_figure, use_style


# ---- Part 1: Kerr-Schild cotangent massive & null horizon plunges ----
def ks_adm_fields(r, m_bh=1.0):
    h = 2.0 * m_bh / r
    dh_dr = -2.0 * m_bh / (r * r)
    one_p_h = 1.0 + h
    alpha = one_p_h ** (-0.5)
    dalpha_dr = -0.5 * (one_p_h ** (-1.5)) * dh_dr
    beta_r = h / one_p_h
    dbeta_r_dr = dh_dr / (one_p_h * one_p_h)
    gam_rr = 1.0 / one_p_h
    dgam_rr_dr = -dh_dr / (one_p_h * one_p_h)
    gam_pp = 1.0 / (r * r)
    dgam_pp_dr = -2.0 / (r * r * r)
    return alpha, dalpha_dr, beta_r, dbeta_r_dr, gam_rr, dgam_rr_dr, gam_pp, dgam_pp_dr


def ks_rhs(z, eps_m2, m_bh=1.0):
    r, _, pr, pphi = z
    alpha, dalpha_dr, beta_r, dbeta_r_dr, gam_rr, dgam_rr_dr, gam_pp, dgam_pp_dr = ks_adm_fields(r, m_bh)
    w_s = np.sqrt(gam_rr * pr * pr + gam_pp * pphi * pphi + eps_m2)
    dr_dt = alpha * gam_rr * pr / w_s - beta_r
    dphi_dt = alpha * gam_pp * pphi / w_s
    dpr_dt = -(
        dalpha_dr * w_s
        - dbeta_r_dr * pr
        + 0.5 * (alpha / w_s) * (dgam_rr_dr * pr * pr + dgam_pp_dr * pphi * pphi)
    )
    return np.array([dr_dt, dphi_dt, dpr_dt, 0.0])


def step_gl2(rhs_fn, z, dt):
    s3 = np.sqrt(3.0)
    a11, a12 = 0.25, 0.25 - s3 / 6.0
    a21, a22 = 0.25 + s3 / 6.0, 0.25
    k1 = rhs_fn(z)
    k2 = k1.copy()
    for _ in range(35):
        k1_n = rhs_fn(z + dt * (a11 * k1 + a12 * k2))
        k2_n = rhs_fn(z + dt * (a21 * k1 + a22 * k2))
        if max(np.max(np.abs(k1_n - k1)), np.max(np.abs(k2_n - k2))) < 1e-14:
            k1, k2 = k1_n, k2_n
            break
        k1, k2 = k1_n, k2_n
    return z + 0.5 * dt * (k1 + k2)


def compute_ks_plunge(eps_val, pr0, l0):
    z = np.array([6.0, 0.0, pr0, l0], dtype=float)
    dt = 0.01
    r_hist, v_eul_hist, vin_hist = [], [], []
    rhs_fn = lambda zz: ks_rhs(zz, eps_val, 1.0)
    for _ in range(4000):
        r_c, _, pr_c, pphi_c = z
        _, _, _, _, gam_rr, _, gam_pp, _ = ks_adm_fields(r_c, 1.0)
        p2 = gam_rr * pr_c * pr_c + gam_pp * pphi_c * pphi_c
        w_s = np.sqrt(p2 + eps_val)
        v_eul = np.sqrt(p2) / w_s
        dr_dt = ks_rhs(z, eps_val, 1.0)[0]
        r_hist.append(r_c)
        v_eul_hist.append(v_eul)
        vin_hist.append(-dr_dt)
        if r_c <= 0.60:
            break
        z = step_gl2(rhs_fn, z, dt)
    return np.array(r_hist), np.array(v_eul_hist), np.array(vin_hist)


# ---- Part 2: Coupled 2:1 AMR Quadratic THB-spline Field-Vlasov conservation ----
def bspline2_val_deriv(u):
    u = np.asarray(u, dtype=float)
    val = np.zeros_like(u)
    der = np.zeros_like(u)
    m1 = (u >= 0.0) & (u < 1.0)
    val[m1] = 0.5 * u[m1] ** 2
    der[m1] = u[m1]
    m2 = (u >= 1.0) & (u < 2.0)
    s = u[m2] - 1.5
    val[m2] = 0.75 - s * s
    der[m2] = -2.0 * s
    m3 = (u >= 2.0) & (u < 3.0)
    t = 3.0 - u[m3]
    val[m3] = 0.5 * t * t
    der[m3] = -t
    return val, der


def eval_thb1d(x, n_coarse, box_l, active_fine):
    n_fine = 2 * n_coarse
    h_fine = box_l / n_fine
    mask_ref = np.array([0.25, 0.75, 0.75, 0.25])
    p_mat = np.zeros((n_coarse, n_fine))
    for i in range(n_coarse):
        for k, c in enumerate(mask_ref):
            p_mat[i, (2 * i + k) % n_fine] += c
    rows = []
    for i in range(n_coarse):
        row = p_mat[i].copy()
        row[active_fine] = 0.0
        if np.any(row > 0.0):
            rows.append(row)
    for j in active_fine:
        row = np.zeros(n_fine)
        row[j] = 1.0
        rows.append(row)
    t_mat = np.array(rows)

    u_x = (np.asarray(x, dtype=float) % box_l) / h_fine
    m_pts = len(u_x)
    bf = np.zeros((m_pts, n_fine))
    dbf = np.zeros((m_pts, n_fine))
    i_base = np.floor(u_x).astype(int)
    for sh in (-2, -1, 0):
        idx = (i_base + sh) % n_fine
        u_loc = (u_x - idx) % n_fine
        v, dv = bspline2_val_deriv(u_loc)
        bf[np.arange(m_pts), idx] += v
        dbf[np.arange(m_pts), idx] += dv / h_fine
    return bf @ t_mat.T, dbf @ t_mat.T, t_mat.shape[0], h_fine, n_fine


def compute_thb_coupled_history():
    box_l = 16.0
    n_coarse = 16
    active_f = list(range(10, 22))
    _, _, n_act, h_fine, n_fine = eval_thb1d(np.array([0.0]), n_coarse, box_l, active_f)

    gl_xi = np.array([-np.sqrt(3.0 / 5.0), 0.0, np.sqrt(3.0 / 5.0)])
    gl_w = np.array([5.0 / 9.0, 8.0 / 9.0, 5.0 / 9.0])
    q_pts = np.concatenate([(j + 0.5) * h_fine + 0.5 * h_fine * gl_xi for j in range(n_fine)])
    q_wts = np.concatenate([0.5 * h_fine * gl_w for _ in range(n_fine)])
    phi_q, dphi_q, _, _, _ = eval_thb1d(q_pts, n_coarse, box_l, active_f)
    m_mat = (phi_q * q_wts[:, None]).T @ phi_q
    k_mat = (dphi_q * q_wts[:, None]).T @ dphi_q
    m_inv = np.linalg.inv(m_mat)
    k_eff = k_mat + 0.25 * m_mat
    g_c = 0.15

    n_p = 40
    x0 = np.linspace(0.5, box_l - 0.5, n_p)
    p0 = 0.9 * np.sin(2.0 * np.pi * x0 / box_l) + 0.7
    w0 = np.full(n_p, 0.03)
    eps_arr = np.array([1.0 if i % 2 == 0 else 0.0 for i in range(n_p)])
    phi0 = 0.1 * np.cos(2.0 * np.pi * np.arange(n_act) / n_act)
    pi0 = np.zeros(n_act)
    state = np.concatenate([phi0, pi0, x0, p0])

    def unpack(st):
        return st[:n_act], st[n_act:2 * n_act], st[2 * n_act:2 * n_act + n_p], st[2 * n_act + n_p:]

    def energies(st):
        ph, pi, xv, pv = unpack(st)
        hf = 0.5 * float(pi @ (m_inv @ pi) + ph @ (k_eff @ ph))
        px, _, _, _, _ = eval_thb1d(xv, n_coarse, box_l, active_f)
        ah = px @ (1.0 + g_c * ph)
        gh = px @ (1.0 - 2.0 * g_c * ph)
        om = np.sqrt(gh * pv * pv + eps_arr)
        hm = float(np.sum(w0 * ah * om))
        return hf, hm

    def rhs(st):
        ph, pi, xv, pv = unpack(st)
        px, dpx, _, _, _ = eval_thb1d(xv, n_coarse, box_l, active_f)
        a_cur = 1.0 + g_c * ph
        g_cur = 1.0 - 2.0 * g_c * ph
        ah = px @ a_cur
        gh = px @ g_cur
        om = np.sqrt(gh * pv * pv + eps_arr)
        qe = px.T @ (w0 * om)
        qas = px.T @ (w0 * ah * pv * pv / om)
        dph = m_inv @ pi
        dpi = -(k_eff @ ph) - g_c * (qe - qas)
        dx = ah * gh * pv / om
        dp = -((dpx @ a_cur) * om + 0.5 * (ah / om) * (dpx @ g_cur) * pv * pv)
        return np.concatenate([dph, dpi, dx, dp])

    hf0, hm0 = energies(state)
    htot0 = hf0 + hm0
    dt = 0.05
    n_steps = 320
    t_hist, dhm_hist, dhtot_hist, recip_hist = [], [], [], []
    for step in range(n_steps):
        sm = state + 0.5 * dt * rhs(state)
        for _ in range(25):
            sn = state + 0.5 * dt * rhs(sm)
            if np.max(np.abs(sn - sm)) < 1e-14:
                sm = sn
                break
            sm = sn
        rm = rhs(sm)
        state = state + dt * rm
        state[2 * n_act:2 * n_act + n_p] %= box_l
        if step % 4 == 0:
            hf, hm = energies(state)
            ph_m, pi_m, xm, pm = unpack(sm)
            dph_m, dpi_m, _, _ = unpack(rm)
            pxm, _, _, _, _ = eval_thb1d(xm, n_coarse, box_l, active_f)
            ahm = pxm @ (1.0 + g_c * ph_m)
            ghm = pxm @ (1.0 - 2.0 * g_c * ph_m)
            omm = np.sqrt(ghm * pm * pm + eps_arr)
            qem = pxm.T @ (w0 * omm)
            qasm = pxm.T @ (w0 * ahm * pm * pm / omm)
            p_f2m = float(np.dot(g_c * dph_m, qem) - np.dot(g_c * dph_m, qasm))
            dhf_dt = float(np.dot(dpi_m, m_inv @ pi_m) + np.dot(dph_m, k_eff @ ph_m))
            t_hist.append((step + 1) * dt)
            dhm_hist.append(max(abs(hm - hm0) / htot0, 1e-18))
            dhtot_hist.append(max(abs((hf + hm) - htot0) / htot0, 1e-18))
            recip_hist.append(max(abs(p_f2m + dhf_dt), 1e-18))

    return np.array(t_hist), np.array(dhm_hist), np.array(dhtot_hist), np.array(recip_hist)


# ---- Part 3: Exponential-Convex-Dual AP Boltzmann sweep ----
def build_mom_grid(eps_m2):
    edges = [0.0, 3.0, 10.0, 28.0]
    n_per = [12, 10, 8]
    p_nodes, p_wts = [], []
    for a, b, n in zip(edges[:-1], edges[1:], n_per):
        xi, wi = np.polynomial.legendre.leggauss(n)
        p_nodes.append(0.5 * (b - a) * xi + 0.5 * (b + a))
        p_wts.append(0.5 * (b - a) * wi)
    p_nodes = np.concatenate(p_nodes)
    p_wts = np.concatenate(p_wts)
    mu_n, mu_w = np.polynomial.legendre.leggauss(16)
    p_g, mu_g = np.meshgrid(p_nodes, mu_n, indexing="ij")
    wp_g, wmu_g = np.meshgrid(p_wts, mu_w, indexing="ij")
    p_v = p_g.ravel()
    mu_v = mu_g.ravel()
    e_v = np.sqrt(p_v * p_v + eps_m2)
    px_v = p_v * mu_v
    d3p = 2.0 * np.pi * (p_v * p_v) * wp_g.ravel() * wmu_g.ravel()
    dvol = d3p / e_v
    return {"E": e_v, "px": px_v, "mu": mu_v, "d3p": d3p, "dvol": dvol}


def solve_dual_projection(f_in, w_eff, grid):
    e_k, px_k = grid["E"], grid["px"]
    psi = np.vstack([np.ones_like(e_k), e_k, px_k])
    targets = psi @ (w_eff * f_in)
    scale = max(float(np.linalg.norm(targets)), 1e-30)
    m0, me, mpx = targets
    t_est = max(0.35 * (me / max(m0, 1e-30)), 0.1)
    v_est = np.clip(mpx / max(me, 1e-30), -0.85, 0.85)
    gam = 1.0 / np.sqrt(1.0 - v_est * v_est)
    b0, bx = -gam / t_est, gam * v_est / t_est
    eta0 = b0 * e_k + bx * px_k
    em = np.max(eta0)
    a_th = np.log(max(m0, 1e-300)) - (em + np.log(np.sum(w_eff * np.exp(eta0 - em))))
    lam = np.array([a_th, b0, bx])
    for _ in range(50):
        feq = np.exp(lam @ psi)
        wfeq = w_eff * feq
        grad = psi @ wfeq - targets
        if np.linalg.norm(grad) <= 1e-14 * scale:
            break
        h_mat = (psi * wfeq[None, :]) @ psi.T
        step = -np.linalg.solve(h_mat + 1e-14 * np.eye(3), grad)
        s = min(1.0, 5.0 / max(float(np.max(np.abs(step @ psi))), 1e-12))
        lam = lam + s * step
    return np.exp(lam @ psi)


def compute_ap_boltzmann_sweep():
    alpha_adm, beta_x, gam_xx = 0.7, 0.25, 1.6
    sqrt_gam = np.sqrt(gam_xx)
    ratios = np.logspace(-3, 5, 9)
    out = {}
    for eps_val, key in [(1.0, "eps1"), (0.0, "eps0")]:
        grid = build_mom_grid(eps_val)
        e_k, px_k, mu_k, d3p, dvol = grid["E"], grid["px"], grid["mu"], grid["d3p"], grid["dvol"]
        f0 = (
            1.2 * np.exp(-1.1 * (e_k - 0.72 * px_k)) * (1.0 + 0.6 * mu_k * mu_k)
            + 0.35 * np.exp(-1.5 * (e_k + 0.3 * px_k))
        )
        p0_c = e_k / alpha_adm
        px_c = -(beta_x / alpha_adm) * e_k + px_k / sqrt_gam
        wt_c = sqrt_gam * d3p
        t00_0 = float(np.sum(wt_c * p0_c * f0))
        t0x_0 = float(np.sum(wt_c * px_c * f0))
        s0 = float(-np.sum(d3p * f0 * (np.log(f0) - 1.0)))

        # Landau-Lifshitz 1D frame of f0
        e_m = float(f0 @ (d3p * e_k))
        fx_m = float(f0 @ (d3p * px_k))
        pxx_m = float(f0 @ (dvol * px_k * px_k))
        e_star = 0.5 * ((e_m - pxx_m) + np.sqrt((e_m + pxx_m) ** 2 - 4.0 * fx_m * fx_m))
        vx = fx_m / (e_star + pxx_m)
        gam = 1.0 / np.sqrt(1.0 - vx * vx)
        u0, ux = gam, gam * vx

        err_naive, err_dual, ds_dual = [], [], []
        for z_rat in ratios:
            tau_r = 1.0 / z_rat
            nu_k = alpha_adm * (u0 * e_k - ux * px_k) / (e_k * tau_r)
            feq_lin = solve_dual_projection(f0, d3p * nu_k, grid)
            f_lin = (f0 + nu_k * feq_lin) / (1.0 + nu_k)
            err_naive.append(max(abs(float(np.sum(wt_c * px_c * f_lin)) - t0x_0) / abs(t00_0), 1e-16))

            lam_k = -np.expm1(-np.minimum(nu_k, 700.0))
            feq_d = solve_dual_projection(f0, d3p * lam_k, grid)
            f_d = (1.0 - lam_k) * f0 + lam_k * feq_d
            err_dual.append(max(abs(float(np.sum(wt_c * px_c * f_d)) - t0x_0) / abs(t00_0), 1.5e-16))
            s1 = float(-np.sum(d3p * f_d * (np.log(np.maximum(f_d, 1e-300)) - 1.0)))
            ds_dual.append(max(s1 - s0, 1e-16))
        out[key] = (np.array(err_naive), np.array(err_dual), np.array(ds_dual))
    return ratios, out


# ---- Part 4: Optically thick FCT-UGKS vacuum front ----
def minmod(a, b):
    return np.where(a * b > 0.0, np.sign(a) * np.minimum(np.abs(a), np.abs(b)), 0.0)


def compute_ugks_vacuum_front():
    nx_d = 60
    l_d = 2.0
    dx_d = l_d / nx_d
    x_d = -0.5 * l_d + (np.arange(nx_d) + 0.5) * dx_d
    kappa_cell = 20.0
    tau_d = dx_d / kappa_cell
    d_exact = tau_d / 3.0
    dt_d = 0.4 * dx_d
    n_steps = 120
    t_vac = n_steps * dt_d

    mu_d, wmu_d = np.polynomial.legendre.leggauss(16)
    w_iso = 0.5 * wmu_d
    mu_p = np.maximum(mu_d, 0.0)
    mu_m = np.minimum(mu_d, 0.0)
    lam_d = -np.expm1(-dt_d / tau_d)
    z_d = dt_d / tau_d
    c_free = -np.expm1(-z_d) / z_d
    c_eq = 1.0 - c_free
    c_grad = dt_d * (z_d - 2.0 + (2.0 + z_d) * np.exp(-z_d)) / (z_d * z_d)

    e_vac0 = np.where(np.abs(x_d) < 0.25, 1.0, 0.0)
    f0 = np.tile(e_vac0[:, None], (1, len(mu_d)))

    def run_ugks(use_fct):
        fc = f0.copy()
        min_f_cell = np.min(fc, axis=1)
        for _ in range(n_steps):
            ec = fc @ w_iso
            slope = minmod(fc - np.roll(fc, 1, axis=0), np.roll(fc, -1, axis=0) - fc)
            fl = fc + 0.5 * slope
            fr = np.roll(fc - 0.5 * slope, -1, axis=0)
            f_up = np.where(mu_d[None, :] >= 0.0, fl, fr)
            er = np.roll(ec, -1)
            eh = 0.5 * (ec + er)
            dedx = (er - ec) / dx_d
            base = c_free * f_up + c_eq * eh[:, None]
            g_term = c_grad * mu_d[None, :] * dedx[:, None]
            pg = np.maximum(g_term, 0.0)
            th_if = np.where(pg > base, base / np.maximum(pg, 1e-30), 1.0)
            flux_u = mu_d[None, :] * (base - th_if * g_term)

            if use_fct:
                frc = np.roll(fc, -1, axis=0)
                flux_lo = mu_p[None, :] * fc + mu_m[None, :] * frc
                f_lo = fc - (dt_d / dx_d) * (flux_lo - np.roll(flux_lo, 1, axis=0))
                a_h = flux_u - flux_lo
                a_l = np.roll(a_h, 1, axis=0)
                p_min = (dt_d / dx_d) * (np.maximum(a_h, 0.0) + np.maximum(-a_l, 0.0))
                r_min = np.where(
                    p_min > 1e-300,
                    np.minimum(1.0, (1.0 - 1e-14) * np.maximum(f_lo, 0.0) / np.maximum(p_min, 1e-300)),
                    1.0,
                )
                th_fct = np.where(a_h >= 0.0, r_min, np.roll(r_min, -1, axis=0))
                flux_h = flux_lo + th_fct * a_h
            else:
                flux_h = flux_u

            f_st = fc - (dt_d / dx_d) * (flux_h - np.roll(flux_h, 1, axis=0))
            min_f_cell = np.minimum(min_f_cell, np.min(f_st, axis=1))
            est = f_st @ w_iso
            fc = (1.0 - lam_d) * f_st + lam_d * est[:, None]
            min_f_cell = np.minimum(min_f_cell, np.min(fc, axis=1))
        return fc @ w_iso, min_f_cell

    e_fct, min_fct = run_ugks(True)
    _, min_no_fct = run_ugks(False)

    f_im = f0.copy()
    for _ in range(n_steps):
        fl = np.roll(f_im, 1, axis=0)
        fr = np.roll(f_im, -1, axis=0)
        fst = f_im - (dt_d / dx_d) * (mu_p[None, :] * (f_im - fl) + mu_m[None, :] * (fr - f_im))
        est = fst @ w_iso
        f_im = (1.0 - lam_d) * fst + lam_d * est[:, None]
    e_imex = f_im @ w_iso

    denom = np.sqrt(4.0 * d_exact * t_vac)
    e_exact = np.array([0.5 * (erf((0.25 - xx) / denom) + erf((0.25 + xx) / denom)) for xx in x_d])
    return x_d, e_exact, e_fct, e_imex, min_no_fct, min_fct


def main():
    use_style()
    mpl.rcParams["legend.frameon"] = False
    fig, axes = make_grid2x2_fig()

    # ---- Top-left: Massive (eps=1) & null (eps=0) Kerr-Schild horizon plunges ----
    ax = axes[0, 0]
    r_m, ve_m, vin_m = compute_ks_plunge(1.0, -0.5, 2.0)
    r_n, ve_n, vin_n = compute_ks_plunge(0.0, -1.0, 2.5)

    ax.axvline(2.0, **MASK_LINE)
    ax.axvline(3.0, color="grey", lw=1.0, ls=":", alpha=0.5)
    ax.text(2.06, 0.14, r"$r = 2M_0$", fontsize=8.0, color="dimgrey")
    ax.text(3.06, 0.14, r"$3M_0$", fontsize=8.0, color="dimgrey")

    ax.plot(r_n, ve_n, "-", color=PAL["blue"], lw=1.6, label=r"Null $|v_n|_\gamma$ ($\varepsilon=0$)")
    ax.plot(r_m, ve_m, "-", color=PAL["red"], lw=1.6, label=r"Massive $|v_n|_\gamma$ ($\varepsilon=1$)")
    ax.plot(r_n, vin_n, "--", color=PAL["blue"], lw=1.4, label=r"Null $-\mathrm{d}r/\mathrm{d}t$")
    ax.plot(r_m, vin_m, "--", color=PAL["red"], lw=1.4, label=r"Massive $-\mathrm{d}r/\mathrm{d}t$")

    ax.set_xlim(0.6, 6.0)
    ax.set_ylim(0.0, 1.56)
    ax.set_xticks([1, 2, 3, 4, 5, 6])
    ax.set_yticks([0.0, 0.5, 1.0, 1.5])
    ax.set_xlabel(r"Radius $r\,[M_0]$", labelpad=1)
    ax.set_ylabel(r"Velocity magnitude")
    ax.set_title("Kerr-Schild cotangent plunge")
    ax.legend(loc="upper center", fontsize=7.3, frameon=False, ncol=2, handlelength=1.4, columnspacing=0.8, labelspacing=0.22)

    # ---- Top-right: Coupled 2:1 AMR THB-spline conservation & reciprocity ----
    ax = axes[0, 1]
    t_thb, dhm, dhtot, recip = compute_thb_coupled_history()

    ax.axhline(1.25e-2, ls=":", color=PAL["orange"], lw=1.4, label=r"Naive AMR width jump")
    ax.semilogy(t_thb, dhm, "--", color=PAL["blue"], lw=1.4, label=r"Exchange $|\Delta H_{\rm mat}|/H_0$")
    ax.semilogy(t_thb, dhtot, "-", color=PAL["red"], lw=1.6, label=r"Total $|\Delta H_{\rm tot}|/H_0$")
    ax.semilogy(t_thb, recip, "-", color=PAL["green"], lw=1.4, label=r"Reciprocity $|\dot{H}_{\rm mat}+\dot{H}_{\rm fld}|$")

    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(3e-19, 1e-1)
    ax.set_xticks([0, 4, 8, 12, 16])
    ax.set_yticks([1e-18, 1e-14, 1e-10, 1e-6, 1e-2])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Time $t\,[L]$", labelpad=1)
    ax.set_ylabel(r"Normalized residual")
    ax.set_title(r"$2\!:\!1$ AMR THB-spline coupling")
    ax.legend(loc="center right", bbox_to_anchor=(0.99, 0.34), fontsize=7.5, frameon=False, handlelength=1.6, labelspacing=0.22)

    # ---- Bottom-left: Exponential-convex-dual AP Boltzmann across dt/tau_R ----
    ax = axes[1, 0]
    ratios, ap_out = compute_ap_boltzmann_sweep()
    err_lin_1, err_du_1, ds_1 = ap_out["eps1"]
    _, err_du_0, ds_0 = ap_out["eps0"]

    ax.loglog(ratios, ds_1, "-.^", color=PAL["green"], ms=4.2, label=r"Entropy gain $\Delta\mathcal{S}_H$ ($\varepsilon=1$)")
    ax.loglog(ratios, err_lin_1, "--o", color=PAL["blue"], ms=4.2, label=r"Linearized AW $|\Delta T^{0x}|/T^{00}$")
    ax.loglog(ratios, err_du_1, "-s", color=PAL["red"], ms=4.4, label=r"Exp.-dual $|\Delta T^{0x}|/T^{00}$ ($\varepsilon=1$)")
    ax.loglog(ratios, err_du_0, ":d", color=PAL["orange"], ms=4.4, label=r"Exp.-dual $|\Delta T^{0x}|/T^{00}$ ($\varepsilon=0$)")

    ax.set_xlim(1e-3, 1e5)
    ax.set_ylim(5e-17, 2e0)
    ax.set_xticks([1e-3, 1e-1, 1e1, 1e3, 1e5])
    ax.set_yticks([1e-16, 1e-12, 1e-8, 1e-4, 1e0])
    no_minor_labels(ax, "x")
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Collisional stiffness $\Delta t / \tau_R$", labelpad=1)
    ax.set_ylabel(r"Conservation / entropy metric")
    ax.set_title("Max-entropy AP Boltzmann")
    ax.legend(loc="center right", bbox_to_anchor=(0.99, 0.42), fontsize=7.3, frameon=False, handlelength=1.5, labelspacing=0.22)

    # ---- Bottom-right: Vacuum-front FCT-UGKS diffusion (kappa_cell = 20) ----
    ax = axes[1, 1]
    x_d, e_ex, e_fct, e_imex, min_no_fct, _ = compute_ugks_vacuum_front()

    ax.axhline(0.0, color="grey", lw=0.9, alpha=0.5, zorder=0)
    ax.plot(x_d, e_ex, "--", color="k", lw=1.4, label="Exact diffusion")
    ax.plot(x_d, e_fct, "-", color=PAL["red"], lw=1.6, label=r"FCT-UGKS $e(x)$")
    ax.plot(x_d, e_imex, ":", color=PAL["orange"], lw=1.6, label=r"Upwind IMEX $e(x)$")
    ax.plot(x_d, min_no_fct, "-.", color=PAL["blue"], lw=1.4, label=r"Unpatched $\min_\mu f_s$")

    ax.set_xlim(-0.80, 0.80)
    ax.set_ylim(-0.24, 1.48)
    ax.set_xticks([-0.6, -0.3, 0.0, 0.3, 0.6])
    ax.set_yticks([0.0, 0.5, 1.0])
    ax.set_xlabel(r"Position $x\,[L]$", labelpad=1)
    ax.set_ylabel(r"Energy $e$ / phase minimum")
    ax.set_title(r"Vacuum diffusion ($\kappa_{\rm cell} = 20$)")
    ax.legend(loc="upper center", fontsize=7.4, frameon=False, ncol=2, handlelength=1.4, columnspacing=0.9, labelspacing=0.22)

    save_pub_figure(fig, "fig3_vlasov_thb_boltzmann")


if __name__ == "__main__":
    main()
