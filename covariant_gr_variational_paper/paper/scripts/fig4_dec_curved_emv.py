#!/usr/bin/env python3
"""Generate Figure 4: 3D warped curved-space DEC Gauss/divB conservation, 2:1 AMR refluxing, and Maxwell-Z4c cleaning."""
import math
import sys
from pathlib import Path
import matplotlib as mpl
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import PAL, make_row3_fig, no_minor_labels, save_pub_figure, use_style


# ---- Panel 1: 3D dynamically warping curved spacetime DEC vs naive schemes ----
def eval_curved_metric(t, x, y, z, box_l):
    k = 2.0 * math.pi / box_l
    kx, ky, kz = k * x, k * y, k * z
    wt = 0.7 * t
    alpha = 0.65 + 0.20 * np.sin(kx + wt) * np.cos(ky - 0.5 * wt) + 0.08 * np.cos(kz + 1.3 * wt)
    bx = 0.22 * np.cos(ky + wt) + 0.07 * np.sin(kz - wt)
    by = -0.18 * np.sin(kx - 0.8 * wt) + 0.06 * np.cos(kz + wt)
    bz = 0.15 * np.sin(kx + ky + 0.6 * wt)
    beta = np.stack([bx, by, bz], axis=-1)

    gxx = 1.35 + 0.25 * np.cos(kx - wt) * np.sin(kz + 0.4 * wt)
    gyy = 1.25 + 0.22 * np.sin(ky + 0.9 * wt)
    gzz = 1.40 + 0.20 * np.cos(kz - 0.7 * wt)
    gxy = 0.16 * np.sin(kx + ky + wt)
    gxz = 0.12 * np.cos(kx - kz + 0.5 * wt)
    gyz = -0.14 * np.sin(ky + kz - 0.6 * wt)

    gamma_dd = np.zeros(x.shape + (3, 3), dtype=np.float64)
    gamma_dd[..., 0, 0], gamma_dd[..., 1, 1], gamma_dd[..., 2, 2] = gxx, gyy, gzz
    gamma_dd[..., 0, 1] = gamma_dd[..., 1, 0] = gxy
    gamma_dd[..., 0, 2] = gamma_dd[..., 2, 0] = gxz
    gamma_dd[..., 1, 2] = gamma_dd[..., 2, 1] = gyz

    det_g = (
        gxx * (gyy * gzz - gyz * gyz)
        - gxy * (gxy * gzz - gxz * gyz)
        + gxz * (gxy * gyz - gxz * gyy)
    )
    sqrt_gamma = np.sqrt(det_g)
    gamma_uu = np.linalg.inv(gamma_dd)
    return alpha, beta, gamma_dd, gamma_uu, sqrt_gamma


def deposit_charge_w0(pos, charges, n_grid, dx):
    rho = np.zeros((n_grid, n_grid, n_grid), dtype=np.float64)
    inv_vol = 1.0 / (dx ** 3)
    u = (pos / dx) % n_grid
    idx = np.floor(u).astype(np.int64) % n_grid
    frac = u - np.floor(u)
    for a in (0, 1):
        wx = (1.0 - frac[:, 0]) if a == 0 else frac[:, 0]
        ix = (idx[:, 0] + a) % n_grid
        for b in (0, 1):
            wy = (1.0 - frac[:, 1]) if b == 0 else frac[:, 1]
            iy = (idx[:, 1] + b) % n_grid
            for c in (0, 1):
                wz = (1.0 - frac[:, 2]) if c == 0 else frac[:, 2]
                iz = (idx[:, 2] + c) % n_grid
                np.add.at(rho, (ix, iy, iz), charges * wx * wy * wz * inv_vol)
    return rho


def split_ray_3d(x0, x1, dx):
    cuts = [0.0, 1.0]
    for d in range(3):
        u0, u1 = x0[d] / dx, x1[d] / dx
        du = u1 - u0
        if abs(du) < 1e-15:
            continue
        for m in range(math.ceil(min(u0, u1)), math.floor(max(u0, u1)) + 1):
            s = (m - u0) / du
            if 1e-14 < s < 1.0 - 1e-14:
                cuts.append(s)
    cuts.sort()
    dedup = [cuts[0]]
    for s in cuts[1:]:
        if s - dedup[-1] > 1e-14:
            dedup.append(s)
    dedup[-1] = 1.0
    return dedup


def deposit_current_w1(pos0, pos1_unw, charges, n_grid, dx, dt, cell_split=True):
    jx = np.zeros((n_grid, n_grid, n_grid), dtype=np.float64)
    jy = np.zeros((n_grid, n_grid, n_grid), dtype=np.float64)
    jz = np.zeros((n_grid, n_grid, n_grid), dtype=np.float64)
    scale = 1.0 / (dt * dx * dx)
    for p in range(pos0.shape[0]):
        q = charges[p] * scale
        x0, x1 = pos0[p], pos1_unw[p]
        cuts = split_ray_3d(x0, x1, dx) if cell_split else [0.0, 1.0]
        for m in range(len(cuts) - 1):
            pa = x0 + cuts[m] * (x1 - x0)
            pb = x0 + cuts[m + 1] * (x1 - x0)
            pmid = 0.5 * (pa + pb)
            cell = np.floor(pmid / dx).astype(np.int64)
            ix, iy, iz = int(cell[0] % n_grid), int(cell[1] % n_grid), int(cell[2] % n_grid)
            ua, ub = pa / dx - cell, pb / dx - cell
            du = ub - ua
            ubr = 0.5 * (ua + ub)
            corr = 1.0 / 12.0
            for a in (0, 1):
                ay_b = (1.0 - ubr[1]) if a == 0 else ubr[1]
                day = -du[1] if a == 0 else du[1]
                j_y = (iy + a) % n_grid
                for b in (0, 1):
                    bz_b = (1.0 - ubr[2]) if b == 0 else ubr[2]
                    dbz = -du[2] if b == 0 else du[2]
                    jx[ix, j_y, (iz + b) % n_grid] += q * du[0] * (ay_b * bz_b + corr * day * dbz)
            for a in (0, 1):
                ax_b = (1.0 - ubr[0]) if a == 0 else ubr[0]
                dax = -du[0] if a == 0 else du[0]
                j_x = (ix + a) % n_grid
                for b in (0, 1):
                    bz_b = (1.0 - ubr[2]) if b == 0 else ubr[2]
                    dbz = -du[2] if b == 0 else du[2]
                    jy[j_x, iy, (iz + b) % n_grid] += q * du[1] * (ax_b * bz_b + corr * dax * dbz)
            for a in (0, 1):
                ax_b = (1.0 - ubr[0]) if a == 0 else ubr[0]
                dax = -du[0] if a == 0 else du[0]
                j_x = (ix + a) % n_grid
                for b in (0, 1):
                    by_b = (1.0 - ubr[1]) if b == 0 else ubr[1]
                    dby = -du[1] if b == 0 else du[1]
                    jz[j_x, (iy + b) % n_grid, iz] += q * du[2] * (ax_b * by_b + corr * dax * dby)
    return jx, jy, jz


def compute_3d_warped_dec_histories():
    rng = np.random.default_rng(20261201)
    n_g = 10
    box_l = 2.0 * math.pi
    dx = box_l / n_g
    dt = 0.08 * dx
    n_steps = 70
    n_p = 180

    pos = rng.uniform(0.0, box_l, size=(n_p, 3))
    vel = rng.uniform(-0.55, 0.55, size=(n_p, 3))
    charges = np.where(np.arange(n_p) < n_p // 2, 0.05, -0.05)

    def div_dual(ex, ey, ez):
        return ((ex - np.roll(ex, 1, axis=0)) + (ey - np.roll(ey, 1, axis=1)) + (ez - np.roll(ez, 1, axis=2))) / dx

    def div_prim(bx, by, bz):
        return ((np.roll(bx, -1, axis=0) - bx) + (np.roll(by, -1, axis=1) - by) + (np.roll(bz, -1, axis=2) - bz)) / dx

    def curl_prim(ex, ey, ez):
        return (
            ((np.roll(ez, -1, axis=1) - ez) - (np.roll(ey, -1, axis=2) - ey)) / dx,
            ((np.roll(ex, -1, axis=2) - ex) - (np.roll(ez, -1, axis=0) - ez)) / dx,
            ((np.roll(ey, -1, axis=0) - ey) - (np.roll(ex, -1, axis=1) - ex)) / dx,
        )

    def curl_dual(hx, hy, hz):
        return (
            ((hz - np.roll(hz, 1, axis=1)) - (hy - np.roll(hy, 1, axis=2))) / dx,
            ((hx - np.roll(hx, 1, axis=2)) - (hz - np.roll(hz, 1, axis=0))) / dx,
            ((hy - np.roll(hy, 1, axis=0)) - (hx - np.roll(hx, 1, axis=1))) / dx,
        )

    rho0 = deposit_charge_w0(pos, charges, n_g, dx)
    k = 2.0 * math.pi * np.fft.fftfreq(n_g, d=dx)
    kx, ky, kz = np.meshgrid(k, k, k, indexing="ij")
    denom = (4.0 / (dx * dx)) * (np.sin(0.5 * kx * dx) ** 2 + np.sin(0.5 * ky * dx) ** 2 + np.sin(0.5 * kz * dx) ** 2)
    denom[0, 0, 0] = 1.0
    phi_hat = np.fft.fftn(4.0 * math.pi * rho0) / denom
    phi_hat[0, 0, 0] = 0.0
    phi0 = np.fft.ifftn(phi_hat).real
    ex = -(np.roll(phi0, -1, axis=0) - phi0) / dx
    ey = -(np.roll(phi0, -1, axis=1) - phi0) / dx
    ez = -(np.roll(phi0, -1, axis=2) - phi0) / dx

    idx = np.arange(n_g) * dx
    xx_v, yy_v, zz_v = np.meshgrid(idx, idx, idx, indexing="ij")
    xx_c, yy_c, zz_c = np.meshgrid(idx + 0.5 * dx, idx + 0.5 * dx, idx + 0.5 * dx, indexing="ij")
    xx_ex, yy_ex, zz_ex = np.meshgrid(idx + 0.5 * dx, idx, idx, indexing="ij")
    xx_ey, yy_ey, zz_ey = np.meshgrid(idx, idx + 0.5 * dx, idx, indexing="ij")
    xx_ez, yy_ez, zz_ez = np.meshgrid(idx, idx, idx + 0.5 * dx, indexing="ij")

    _, _, _, _, sqg_ex0 = eval_curved_metric(0.0, xx_ex, yy_ex, zz_ex, box_l)
    _, _, _, _, sqg_ey0 = eval_curved_metric(0.0, xx_ey, yy_ey, zz_ey, box_l)
    _, _, _, _, sqg_ez0 = eval_curved_metric(0.0, xx_ez, yy_ez, zz_ez, box_l)

    # Track: (a) DEC + exact cell-split ray, (b) DEC + naive midpoint current, (c) non-densitized E^i
    ex_mid, ey_mid, ez_mid = ex.copy(), ey.copy(), ez.copy()
    ex_nd, ey_nd, ez_nd = ex / sqg_ex0, ey / sqg_ey0, ez / sqg_ez0

    ay = 0.15 * np.sin(xx_ey) * np.cos(zz_ey)
    az = -0.12 * np.cos(yy_ez) * np.sin(xx_ez)
    bx, by, bz = curl_prim(np.zeros_like(ay), ay, az)

    t_hist, g_dec_h, g_mid_h, g_nd_h, divb_h = [], [], [], [], []
    t = 0.0
    for step in range(n_steps):
        a_v, _, _, _, _ = eval_curved_metric(t, xx_v, yy_v, zz_v, box_l)
        cbx, cby, cbz = curl_prim(a_v * ex, a_v * ey, a_v * ez)
        bx = bx - dt * cbx
        by = by - dt * cby
        bz = bz - dt * cbz

        disp = dt * (vel + 0.12 * np.column_stack([np.sin(t + pos[:, 1]), np.cos(t - pos[:, 2]), np.sin(t + pos[:, 0])]))
        pos_unw = pos + disp
        pos_next = pos_unw % box_l
        rho_next = deposit_charge_w0(pos_next, charges, n_g, dx)

        jx, jy, jz = deposit_current_w1(pos, pos_unw, charges, n_g, dx, dt, cell_split=True)
        jx_m, jy_m, jz_m = deposit_current_w1(pos, pos_unw, charges, n_g, dx, dt, cell_split=False)

        t_h = t + 0.5 * dt
        a_c, _, _, _, sqg_c = eval_curved_metric(t_h, xx_c, yy_c, zz_c, box_l)
        fac_h = a_c / sqg_c
        cex, cey, cez = curl_dual(fac_h * bx, fac_h * by, fac_h * bz)

        ex = ex + dt * (cex - 4.0 * math.pi * jx)
        ey = ey + dt * (cey - 4.0 * math.pi * jy)
        ez = ez + dt * (cez - 4.0 * math.pi * jz)

        ex_mid = ex_mid + dt * (cex - 4.0 * math.pi * jx_m)
        ey_mid = ey_mid + dt * (cey - 4.0 * math.pi * jy_m)
        ez_mid = ez_mid + dt * (cez - 4.0 * math.pi * jz_m)

        _, _, _, _, sqg_exh = eval_curved_metric(t_h, xx_ex, yy_ex, zz_ex, box_l)
        _, _, _, _, sqg_eyh = eval_curved_metric(t_h, xx_ey, yy_ey, zz_ey, box_l)
        _, _, _, _, sqg_ezh = eval_curved_metric(t_h, xx_ez, yy_ez, zz_ez, box_l)
        ex_nd = ex_nd + dt * (cex - 4.0 * math.pi * jx) / sqg_exh
        ey_nd = ey_nd + dt * (cey - 4.0 * math.pi * jy) / sqg_eyh
        ez_nd = ez_nd + dt * (cez - 4.0 * math.pi * jz) / sqg_ezh

        pos = pos_next
        t += dt
        _, _, _, _, sqg_vn = eval_curved_metric(t, xx_v, yy_v, zz_v, box_l)
        _, _, _, _, sqg_exn = eval_curved_metric(t, xx_ex, yy_ex, zz_ex, box_l)
        _, _, _, _, sqg_eyn = eval_curved_metric(t, xx_ey, yy_ey, zz_ey, box_l)
        _, _, _, _, sqg_ezn = eval_curved_metric(t, xx_ez, yy_ez, zz_ez, box_l)

        g_dec = np.max(np.abs((div_dual(ex, ey, ez) - 4.0 * math.pi * rho_next) / sqg_vn))
        g_mid = np.max(np.abs((div_dual(ex_mid, ey_mid, ez_mid) - 4.0 * math.pi * rho_next) / sqg_vn))
        g_nd = np.max(np.abs((div_dual(sqg_exn * ex_nd, sqg_eyn * ey_nd, sqg_ezn * ez_nd) - 4.0 * math.pi * rho_next) / sqg_vn))
        db = np.max(np.abs(div_prim(bx, by, bz) / sqg_c))

        t_hist.append(t / box_l)
        g_dec_h.append(max(float(g_dec), 1e-16))
        g_mid_h.append(max(float(g_mid), 1e-16))
        g_nd_h.append(max(float(g_nd), 1e-16))
        divb_h.append(max(float(db), 1e-16))

    return np.array(t_hist), np.array(g_nd_h), np.array(g_mid_h), np.array(g_dec_h), np.array(divb_h)


# ---- Panel 2: 2:1 AMR coarse-fine DEC refluxing ----
def compute_amr_dec_histories():
    box_l = 4.0
    n_c = 8
    dx_c = (0.5 * box_l) / n_c
    n_f = 2 * n_c
    dx_f = (0.5 * box_l) / n_f
    x_nodes = np.concatenate([np.arange(n_c) * dx_c, 0.5 * box_l + np.arange(n_f) * dx_f])
    n_v = len(x_nodes)
    x_next = np.roll(x_nodes, -1)
    x_next[-1] += box_l
    h_edges = x_next - x_nodes

    rng = np.random.default_rng(42)
    n_p = 120
    charges = np.where(np.arange(n_p) % 2 == 0, 0.08, -0.08)
    pos = rng.uniform(0.0, box_l, size=n_p)
    vel = rng.uniform(-1.8, 1.8, size=n_p)

    def dep_q(x_arr):
        q_nodal = np.zeros(n_v)
        xw = x_arr % box_l
        idx = np.clip(np.searchsorted(x_nodes, xw, side="right") - 1, 0, n_v - 1)
        s = (xw - x_nodes[idx]) / h_edges[idx]
        np.add.at(q_nodal, idx, charges * (1.0 - s))
        np.add.at(q_nodal, (idx + 1) % n_v, charges * s)
        return q_nodal

    def dep_i(x0_arr, dx_move, dt_s, split_cells=True):
        i_edge = np.zeros(n_v)
        for p in range(n_p):
            xa, xb = x0_arr[p], x0_arr[p] + dx_move[p]
            if not split_cells:
                pmid = 0.5 * (xa + xb) % box_l
                e = int(np.clip(np.searchsorted(x_nodes, pmid, side="right") - 1, 0, n_v - 1))
                i_edge[e] += charges[p] * dx_move[p] / (h_edges[e] * dt_s)
                continue
            k_lo = math.floor(min(xa, xb) / box_l) - 1
            k_hi = math.ceil(max(xa, xb) / box_l) + 1
            cuts = [0.0, 1.0]
            if abs(xb - xa) > 1e-15:
                for kp in range(k_lo, k_hi + 1):
                    for xv in x_nodes:
                        sc = (xv + kp * box_l - xa) / (xb - xa)
                        if 1e-14 < sc < 1.0 - 1e-14:
                            cuts.append(sc)
            cuts.sort()
            dedup = [cuts[0]]
            for sc in cuts[1:]:
                if sc - dedup[-1] > 1e-14:
                    dedup.append(sc)
            dedup[-1] = 1.0
            for m in range(len(dedup) - 1):
                pa = xa + dedup[m] * (xb - xa)
                pb = xa + dedup[m + 1] * (xb - xa)
                pmid = 0.5 * (pa + pb) % box_l
                e = int(np.clip(np.searchsorted(x_nodes, pmid, side="right") - 1, 0, n_v - 1))
                i_edge[e] += charges[p] * (pb - pa) / (h_edges[e] * dt_s)
        return i_edge

    q0 = dep_q(pos)
    e_split = np.cumsum(4.0 * math.pi * q0)
    x_mid = (x_nodes + 0.5 * h_edges) % box_l
    mw = (0.7 + 0.2 * np.sin(2.0 * math.pi * x_mid / box_l)) * h_edges
    e_split -= np.sum(mw * e_split) / np.sum(mw)
    e_unsplit = e_split.copy()

    dt = 0.09
    t_h, g_sp_h, g_un_h, cont_h = [], [], [], []
    for step in range(60):
        t = step * dt
        dx_step = dt * vel * (0.8 + 0.2 * np.cos(2.0 * math.pi * pos / box_l - t))
        q_prev = dep_q(pos)
        i_sp = dep_i(pos, dx_step, dt, split_cells=True)
        i_un = dep_i(pos, dx_step, dt, split_cells=False)
        pos = (pos + dx_step) % box_l
        q_next = dep_q(pos)

        e_split = e_split - dt * 4.0 * math.pi * i_sp
        e_unsplit = e_unsplit - dt * 4.0 * math.pi * i_un

        t_h.append((step + 1) * dt / box_l)
        g_sp_h.append(max(float(np.max(np.abs((e_split - np.roll(e_split, 1)) - 4.0 * math.pi * q_next))), 1e-16))
        g_un_h.append(max(float(np.max(np.abs((e_unsplit - np.roll(e_unsplit, 1)) - 4.0 * math.pi * q_next))), 1e-16))
        cont_h.append(max(float(np.max(np.abs((q_next - q_prev) / dt + (i_sp - np.roll(i_sp, 1))))), 1e-16))

    return np.array(t_h), np.array(g_un_h), np.array(g_sp_h), np.array(cont_h)


# ---- Panel 3: Collocated Maxwell-Z4c divergence cleaning ----
def compute_div_cleaning_histories():
    n_x = 32
    box_l = 2.0 * math.pi
    dx = box_l / n_x
    x = np.arange(n_x) * dx
    alpha = 0.8 + 0.15 * np.cos(x)
    beta = 0.20 * np.sin(x)
    gxx = 1.3 + 0.25 * np.sin(2.0 * x)
    sqg = np.sqrt(gxx)
    guu = 1.0 / gxx
    k = np.fft.fftfreq(n_x, d=dx) * 2.0 * math.pi

    def ddx(f_arr):
        return np.fft.ifft(1j * k * np.fft.fft(f_arr)).real

    dt = 0.15 * dx
    t_end = 10.0
    n_steps = int(round(t_end / dt))
    curves = {}
    t_arr = None
    for kap in (0.0, 0.5, 1.5):
        ed = 0.25 * np.sin(x) + 0.10 * np.cos(2.0 * x)
        ps = np.zeros(n_x)

        def rhs(e_cur, p_cur):
            ce = ddx(e_cur) / sqg
            return beta * ddx(e_cur) - alpha * sqg * guu * ddx(p_cur), beta * ddx(p_cur) - alpha * ce - alpha * kap * p_cur

        hist, ts = [], []
        for s in range(n_steps + 1):
            if s % 4 == 0:
                hist.append(float(np.sqrt(np.mean((ddx(ed) / sqg) ** 2))))
                ts.append(s * dt)
            if s < n_steps:
                k1e, k1p = rhs(ed, ps)
                k2e, k2p = rhs(ed + 0.5 * dt * k1e, ps + 0.5 * dt * k1p)
                k3e, k3p = rhs(ed + 0.5 * dt * k2e, ps + 0.5 * dt * k2p)
                k4e, k4p = rhs(ed + dt * k3e, ps + dt * k3p)
                ed += (dt / 6.0) * (k1e + 2 * k2e + 2 * k3e + k4e)
                ps += (dt / 6.0) * (k1p + 2 * k2p + 2 * k3p + k4p)
        curves[kap] = np.array(hist)
        t_arr = np.array(ts)
    return t_arr, curves


def main():
    use_style()
    mpl.rcParams["legend.frameon"] = False
    fig, axes = make_row3_fig()

    # ---- Left panel: 3D warped curved-space DEC ----
    ax = axes[0]
    t3, g_nd, g_mid, g_dec, divb = compute_3d_warped_dec_histories()

    ax.semilogy(t3, g_nd, "-", color=PAL["blue"], lw=1.5, label=r"Non-densitized $E^i$")
    ax.semilogy(t3, g_mid, "--", color=PAL["orange"], lw=1.4, label=r"Unsplit midpoint $\mathcal{J}^i$")
    ax.semilogy(t3, g_dec, "-", color=PAL["red"], lw=1.6, label=r"Twisted DEC Gauss")
    ax.semilogy(t3, divb, ":", color="k", lw=1.4, label=r"Twisted DEC $|D_i B^i|$")

    ax.set_xlim(0.0, float(t3[-1]))
    ax.set_ylim(2e-17, 1e1)
    ax.set_yticks([1e-16, 1e-12, 1e-8, 1e-4, 1e0])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Time $t\,[L]$", labelpad=1)
    ax.set_ylabel(r"Constraint residual $\|\mathcal{C}\|_\infty$")
    ax.set_title("3D warped DEC constraints")
    ax.legend(loc="center right", bbox_to_anchor=(0.99, 0.45), fontsize=7.5, frameon=False, handlelength=1.5, labelspacing=0.23)

    # ---- Center panel: 2:1 AMR coarse-fine DEC refluxing ----
    ax = axes[1]
    t_amr, g_un, g_sp, cont_sp = compute_amr_dec_histories()

    ax.semilogy(t_amr, g_un, "-", color=PAL["blue"], lw=1.5, label=r"Unsplit AMR current")
    ax.semilogy(t_amr, g_sp, "-", color=PAL["red"], lw=1.6, label=r"Ray-split DEC Gauss")
    ax.semilogy(t_amr, cont_sp, "--", color=PAL["green"], lw=1.4, label=r"Ray-split continuity")

    ax.set_xlim(0.0, float(t_amr[-1]))
    ax.set_ylim(2e-17, 1e1)
    ax.set_yticks([1e-16, 1e-12, 1e-8, 1e-4, 1e0])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Time $t\,[L]$", labelpad=1)
    ax.set_ylabel(r"AMR constraint residual")
    ax.set_title(r"$2\!:\!1$ AMR DEC refluxing")
    ax.legend(loc="center right", bbox_to_anchor=(0.99, 0.50), fontsize=7.6, frameon=False, handlelength=1.5, labelspacing=0.25)

    # ---- Right panel: Collocated Maxwell-Z4c hyperbolic divergence cleaning ----
    ax = axes[2]
    t_cl, cl_curves = compute_div_cleaning_histories()
    env_theory = cl_curves[1.5][0] * np.exp(-0.5 * 0.8 * 1.5 * t_cl)

    ax.semilogy(t_cl, cl_curves[0.0], "--", color=PAL["blue"], lw=1.4, label=r"$\kappa_\Psi = 0$")
    ax.semilogy(t_cl, cl_curves[0.5], "-", color=PAL["orange"], lw=1.5, label=r"$\kappa_\Psi = 0.5$")
    ax.semilogy(t_cl, cl_curves[1.5], "-", color=PAL["red"], lw=1.6, label=r"$\kappa_\Psi = 1.5$")
    ax.semilogy(t_cl, env_theory, ":", color="k", lw=1.2, label=r"$\propto \mathrm{e}^{-\bar{\alpha}\kappa_\Psi t/2}$")

    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(2e-4, 5e-1)
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_yticks([1e-3, 1e-2, 1e-1])
    no_minor_labels(ax, "y")
    ax.set_xlabel(r"Time $t\,[L]$", labelpad=1)
    ax.set_ylabel(r"Gauss violation $\|D_i E^i\|_{L^2}$")
    ax.set_title("Maxwell-Z4c damping")
    ax.legend(loc="lower left", fontsize=7.6, frameon=False, handlelength=1.5, labelspacing=0.22)

    save_pub_figure(fig, "fig4_dec_curved_emv")


if __name__ == "__main__":
    main()
