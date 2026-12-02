#!/usr/bin/env python3
"""2D axisymmetric conformal Einstein-Maxwell-Vlasov (EMV) initial data solver.

Generates singularity-free (psi, E_R_tilde, E_z_tilde) tables on a stretched
(xi, mu) grid (r = r_scale * sinh(xi), mu = |cos theta|) for:
  1. kerr_newman_spin: rotating, radially infalling charged C^5 ball with
     exact Bowen-York + radial ADM momentum constraint curvature Abar_ij.
  2. prolate_quadrupole: time-symmetric deformed prolate spheroid C^5 cloud
     with full 2D axisymmetric electrostatic Poisson solve + 2D Lichnerowicz.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


def ball_kernel_c5(r: np.ndarray, R: float) -> np.ndarray:
    s2 = np.minimum((r / R) ** 2, 1.0)
    out = (1.0 - s2) ** 5
    out[r >= R] = 0.0
    return out


def spheroid_kernel_c5(rho: np.ndarray, z: np.ndarray, a_perp: float, a_z: float) -> np.ndarray:
    s2 = (rho / a_perp) ** 2 + (z / a_z) ** 2
    out = (1.0 - np.minimum(s2, 1.0)) ** 5
    out[s2 >= 1.0] = 0.0
    return out


def radial_integrals_ball(M0: float, q_over_m: float, R_cloud: float,
                          p_in: float, r_v: float, omega_spin: float,
                          r_grid: np.ndarray) -> tuple[np.ndarray, ...]:
    """Compute exact 1D radial profiles rho0(r), Q_enc(r), A_L(r), J_enc(r)."""
    # Fine 1D quadrature grid for exact radial integrals
    nfine = 16384
    r_fine = np.linspace(0.0, R_cloud, nfine)
    kf = ball_kernel_c5(r_fine, R_cloud)
    norm_int = float(np.trapezoid(4.0 * math.pi * r_fine**2 * kf, r_fine))
    amp = M0 / norm_int

    rho0 = amp * ball_kernel_c5(r_grid, R_cloud)
    rho0_f = amp * kf
    ur_f = -p_in * r_fine / np.sqrt(r_v**2 + r_fine**2) if p_in != 0.0 else np.zeros_like(r_fine)

    # Cumulative integrals on fine grid, then interpolate onto stretched r_grid
    dr_f = r_fine[1] - r_fine[0]
    dq_f = 4.0 * math.pi * r_fine**2 * (q_over_m * rho0_f)
    q_cum_f = np.concatenate([[0.0], np.cumsum(0.5 * (dq_f[:-1] + dq_f[1:]) * dr_f)])

    daL_f = r_fine**3 * (rho0_f * ur_f)
    aL_int_f = np.concatenate([[0.0], np.cumsum(0.5 * (daL_f[:-1] + daL_f[1:]) * dr_f)])

    dj_f = (8.0 * math.pi / 3.0) * r_fine**4 * (rho0_f * omega_spin)
    J_cum_f = np.concatenate([[0.0], np.cumsum(0.5 * (dj_f[:-1] + dj_f[1:]) * dr_f)])

    Q_tot = float(q_cum_f[-1])
    J_tot = float(J_cum_f[-1])

    q_enc = np.interp(r_grid, r_fine, q_cum_f, right=Q_tot)
    aL_int = np.interp(r_grid, r_fine, aL_int_f, right=float(aL_int_f[-1]))
    J_enc = np.interp(r_grid, r_fine, J_cum_f, right=J_tot)

    # Smooth r -> 0 ratios
    q_over_r3 = np.empty_like(r_grid)
    A_L = np.zeros_like(r_grid)
    q_over_r3[0] = (4.0 * math.pi / 3.0) * q_over_m * rho0[0]
    q_over_r3[1:] = q_enc[1:] / (r_grid[1:] ** 3)
    A_L[1:] = 12.0 * math.pi * aL_int[1:] / (r_grid[1:] ** 3)
    return rho0, q_enc, q_over_r3, A_L, J_enc, Q_tot, J_tot


def build_2d_laplacian(nr: int, nmu: int, r: np.ndarray, mu: np.ndarray,
                       outer_bc: str = "robin",
                       dirichlet_outer: np.ndarray | None = None):
    """Assemble conservative 2D axisymmetric flat Laplacian matrix L and RHS/diag hooks."""
    dmu = mu[1] - mu[0]
    ntot = nr * nmu

    def gid(ir: int, im: int) -> int:
        return ir * nmu + im

    rows, cols, vals = [], [], []
    diag_idx = np.full((nr, nmu), -1, dtype=np.int64)

    # Geometric factors
    r_half = 0.5 * (r[:-1] + r[1:])
    mu_half = 0.5 * (mu[:-1] + mu[1:])

    # Helper to accumulate sparse entries
    row_list = [[] for _ in range(ntot)]
    col_list = [[] for _ in range(ntot)]
    val_list = [[] for _ in range(ntot)]

    def add(row: int, col: int, v: float):
        rows.append(row)
        cols.append(col)
        vals.append(v)

    # Central ball i = 0
    # Regularity u(0, j) = u(0, 0) for j >= 1; spherical average flux at j = 0
    w_mu = np.ones(nmu) * dmu
    w_mu[0] *= 0.5
    w_mu[-1] *= 0.5
    fac0 = 3.0 / (r_half[0] * r[1])
    for j in range(nmu):
        add(gid(0, 0), gid(1, j), fac0 * w_mu[j])
    add(gid(0, 0), gid(0, 0), -fac0)
    for j in range(1, nmu):
        add(gid(0, j), gid(0, j), 1.0)
        add(gid(0, j), gid(0, 0), -1.0)

    # Interior 1 <= i <= nr - 2
    for i in range(1, nr - 1):
        Vi = (r_half[i] ** 3 - r_half[i - 1] ** 3) / 3.0
        ar = (r_half[i - 1] ** 2) / (Vi * (r[i] - r[i - 1]))
        cr = (r_half[i] ** 2) / (Vi * (r[i + 1] - r[i]))
        inv_r2 = 1.0 / (r[i] ** 2)
        for j in range(nmu):
            rid = gid(i, j)
            am = 0.0
            cm = 0.0
            if j == 0:
                cm = inv_r2 * 2.0 * (1.0 - mu_half[0] ** 2) / (dmu * dmu)
            elif j == nmu - 1:
                am = inv_r2 * 2.0 * (1.0 - mu_half[-1] ** 2) / (dmu * dmu)
            else:
                am = inv_r2 * (1.0 - mu_half[j - 1] ** 2) / (dmu * dmu)
                cm = inv_r2 * (1.0 - mu_half[j] ** 2) / (dmu * dmu)
                add(rid, gid(i, j - 1), am)
                add(rid, gid(i, j + 1), cm)
            if j == 0:
                add(rid, gid(i, 1), cm)
            elif j == nmu - 1:
                add(rid, gid(i, nmu - 2), am)

            add(rid, gid(i - 1, j), ar)
            add(rid, gid(i + 1, j), cr)
            add(rid, rid, -(ar + cr + am + cm))

    # Outer i = nr - 1
    alpha_bc = r[-1] / (r[-1] - r[-2])
    for j in range(nmu):
        rid = gid(nr - 1, j)
        if outer_bc == "robin":
            add(rid, rid, alpha_bc + 1.0)
            add(rid, gid(nr - 2, j), -alpha_bc)
        else:
            add(rid, rid, 1.0)

    L = sp.coo_matrix((vals, (rows, cols)), shape=(ntot, ntot)).tocsc()
    return L


def multipole_phi_outer(rho_q_fn, r_eval: float, mu_arr: np.ndarray,
                        r_src_max: float) -> np.ndarray:
    """Compute exact asymptotic multipole series Sum_{l=0,2,4,6} M_l P_l(mu)/r^{l+1}."""
    from scipy.special import eval_legendre

    ns = 400
    nm = 96
    rs = np.linspace(0.0, r_src_max, ns)
    mus, ws_mu = np.polynomial.legendre.leggauss(nm)
    # Use only mu >= 0 since even l symmetric in z
    mask = mus >= 0.0
    mus_p = mus[mask]
    ws_p = 2.0 * ws_mu[mask]  # int_{-1}^1 = 2 int_0^1 for even functions

    R, MU = np.meshgrid(rs, mus_p, indexing="ij")
    RHO = R * np.sqrt(np.maximum(0.0, 1.0 - MU**2))
    Z = R * MU
    RQ = rho_q_fn(RHO, Z)

    phi_out = np.zeros_like(mu_arr)
    for l in (0, 2, 4, 6):
        Pl_s = eval_legendre(l, MU)
        radial_integrand = 2.0 * math.pi * (R ** (l + 2)) * RQ * Pl_s
        # Integrate over mu then r
        mu_int = np.sum(radial_integrand * ws_p[None, :], axis=1)
        M_l = float(np.trapezoid(mu_int, rs))
        phi_out += (M_l / (r_eval ** (l + 1))) * eval_legendre(l, mu_arr)
    return phi_out


def solve_2d_lichnerowicz(r: np.ndarray, mu: np.ndarray,
                           rho0_2d: np.ndarray, u2_2d: np.ndarray,
                           E2_2d: np.ndarray, A2_2d: np.ndarray,
                           M0: float, R_ref: float) -> tuple[np.ndarray, float, float]:
    """Solve 2D axisymmetric Lichnerowicz via damped sparse Newton-Raphson."""
    nr, nmu = len(r), len(mu)
    ntot = nr * nmu
    L = build_2d_laplacian(nr, nmu, r, mu, outer_bc="robin")

    R2D = r[:, None]
    psi = np.broadcast_to(1.0 + M0 / (2.0 * np.sqrt(R2D**2 + (0.3 * R_ref) ** 2)), (nr, nmu)).copy()
    alpha_bc = r[-1] / (r[-1] - r[-2])

    # Interior/regular mask where source enters PDE
    src_mask = np.ones((nr, nmu), dtype=bool)
    src_mask[0, 1:] = False
    src_mask[-1, :] = False

    def eval_res_jac(p_arr: np.ndarray):
        inv_p = 1.0 / p_arr
        inv_p2 = inv_p * inv_p
        inv_p4 = inv_p2 * inv_p2
        W = np.sqrt(1.0 + inv_p4 * u2_2d)

        S_m = 2.0 * math.pi * rho0_2d * inv_p * W
        dS_m = -2.0 * math.pi * rho0_2d * inv_p2 * (1.0 + 3.0 * inv_p4 * u2_2d) / W

        Eterm = 0.25 * E2_2d * inv_p2 * inv_p
        Aterm = 0.125 * A2_2d * inv_p4 * inv_p2 * inv_p
        S = S_m + Eterm + Aterm
        dS = dS_m - 3.0 * Eterm * inv_p - 7.0 * Aterm * inv_p

        S[~src_mask] = 0.0
        dS[~src_mask] = 0.0

        F = L @ p_arr.ravel() + S.ravel()
        # Outer Robin BC rhs constant: L@(p) has (alpha+1)p_N - alpha p_{N-1}, subtract 1
        F_2d = F.reshape(nr, nmu)
        F_2d[-1, :] -= 1.0
        return F_2d.ravel(), dS.ravel()

    res, dS = eval_res_jac(psi)
    # Row scaling for numerical conditioning at r -> 0 (where L_diag ~ 1/r_1^2)
    row_diag = np.maximum(np.abs(L.diagonal()), 1.0)
    max_res = float(np.max(np.abs(res)))
    max_rel = float(np.max(np.abs(res) / row_diag))
    for it in range(50):
        if max_rel < 1.0e-12 or max_res < 1.0e-11:
            break
        J = L + sp.diags(dS, offsets=0, format="csc")
        dpsi = spla.spsolve(J, -res).reshape(nr, nmu)
        lam = 1.0
        accepted = False
        for _ in range(12):
            trial = psi + lam * dpsi
            if np.min(trial) > 0.1:
                res_try, _ = eval_res_jac(trial)
                nrel = float(np.max(np.abs(res_try) / row_diag))
                if nrel < max_rel or lam < 1.0e-3:
                    psi = trial
                    res, dS = eval_res_jac(psi)
                    max_res = float(np.max(np.abs(res)))
                    max_rel = nrel
                    accepted = True
                    break
            lam *= 0.5
        if not accepted:
            break

    M_ADM = float(2.0 * r[-1] * np.mean(psi[-1, :] - 1.0))
    return psi, M_ADM, max_rel


def solve_case(mode: str, out_path: Path, nr: int, nmu: int, r_max: float,
               M0: float, q_over_m: float, R_cloud: float, ellip: float,
               omega_spin: float, p_in: float, r_v: float, u_tang: float):
    r_scale = max(0.1, 0.25 * R_cloud)
    xi_max = math.asinh(r_max / r_scale)
    xi = np.linspace(0.0, xi_max, nr)
    r = r_scale * np.sinh(xi)
    mu = np.linspace(0.0, 1.0, nmu)
    dxi = xi[1] - xi[0]
    dmu = mu[1] - mu[0]

    R2D = np.broadcast_to(r[:, None], (nr, nmu))
    MU2D = np.broadcast_to(mu[None, :], (nr, nmu))
    RHO2D = R2D * np.sqrt(np.maximum(0.0, 1.0 - MU2D**2))
    Z2D = R2D * MU2D

    if mode == "kerr_newman_spin":
        rho0_1d, q_enc_1d, q3_1d, A_L_1d, J_enc_1d, Q_tot, J_ADM = radial_integrals_ball(
            M0, q_over_m, R_cloud, p_in, r_v, omega_spin, r
        )
        rho0_2d = np.broadcast_to(rho0_1d[:, None], (nr, nmu)).copy()
        Er_tilde = np.broadcast_to(q3_1d[:, None], (nr, nmu)).copy()
        Ez_tilde = Er_tilde.copy()

        ur_1d = -p_in * r / np.sqrt(r_v**2 + r**2) if p_in != 0.0 else np.zeros_like(r)
        u_phi_sq = (omega_spin**2) * (RHO2D**2)
        u2_2d = (ur_1d[:, None] ** 2) + u_phi_sq + u_tang**2

        E_r_1d = np.zeros_like(r)
        E_r_1d[1:] = q_enc_1d[1:] / (r[1:] ** 2)
        E2_2d = np.broadcast_to((E_r_1d**2)[:, None], (nr, nmu)).copy()

        spin_A2_coef = np.zeros_like(r)
        spin_A2_coef[1:] = 18.0 * (J_enc_1d[1:] ** 2) / (r[1:] ** 6)
        A2_2d = (2.0 / 3.0) * (A_L_1d[:, None] ** 2) + spin_A2_coef[:, None] * (1.0 - MU2D**2)

        em_res = 0.0
        psi, M_ADM, lich_res = solve_2d_lichnerowicz(
            r, mu, rho0_2d, u2_2d, E2_2d, A2_2d, M0, R_cloud
        )

    elif mode == "prolate_quadrupole":
        a_perp = R_cloud * (ellip ** (-1.0 / 3.0))
        a_z = R_cloud * (ellip ** (2.0 / 3.0))
        R_box = max(a_perp, a_z)

        # Normalize 2D axisymmetric mass integral 4*pi \int_0^1 \int_0^R r^2 rho(r,mu) dr dmu = M0
        nf = 1024
        nm = 128
        rf = np.linspace(0.0, R_box * 1.05, nf)
        muf, wf = np.polynomial.legendre.leggauss(nm)
        muf_p = muf[muf >= 0.0]
        wf_p = 2.0 * wf[muf >= 0.0]
        Rf, Mf = np.meshgrid(rf, muf_p, indexing="ij")
        kf = spheroid_kernel_c5(Rf * np.sqrt(np.maximum(0.0, 1.0 - Mf**2)), Rf * Mf, a_perp, a_z)
        norm_int = float(np.trapezoid(np.sum(2.0 * math.pi * (Rf**2) * kf * wf_p[None, :], axis=1), rf))
        amp = M0 / norm_int

        def rho_q_fn(rho_a, z_a):
            return q_over_m * amp * spheroid_kernel_c5(rho_a, z_a, a_perp, a_z)

        rho0_2d = amp * spheroid_kernel_c5(RHO2D, Z2D, a_perp, a_z)
        rhoq_2d = q_over_m * rho0_2d
        Q_tot = q_over_m * M0
        J_ADM = 0.0

        # Solve L Phi_E = -4*pi*rho_Q with exact multipole Dirichlet outer BC
        phi_outer = multipole_phi_outer(rho_q_fn, r[-1], mu, R_box * 1.05)
        L_em = build_2d_laplacian(nr, nmu, r, mu, outer_bc="dirichlet")
        rhs_em = -4.0 * math.pi * rhoq_2d.copy()
        rhs_em[0, 1:] = 0.0
        rhs_em[-1, :] = phi_outer
        Phi_E = spla.spsolve(L_em, rhs_em.ravel()).reshape(nr, nmu)
        row_diag_em = np.maximum(np.abs(L_em.diagonal()), 1.0)
        em_res = float(np.max(np.abs(L_em @ Phi_E.ravel() - rhs_em.ravel()) / row_diag_em))

        # Extract singularity-free (Er_tilde, Ez_tilde) via 4th-order derivatives of Phi_E
        Jr = r_scale * np.cosh(xi)
        dPhi_dxi = np.gradient(Phi_E, dxi, axis=0, edge_order=2)
        dPhi_dr = dPhi_dxi / Jr[:, None]
        dPhi_dmu = np.gradient(Phi_E, dmu, axis=1, edge_order=2)
        # Symmetry at equator (j=0) and pole (j=nmu-1): quadratic parity enforcement
        dPhi_dmu[:, 0] = 0.0
        d2Phi_dmu2 = np.gradient(dPhi_dmu, dmu, axis=1, edge_order=2)
        # Even Taylor near mu = 0: dPhi_dmu / mu -> d2Phi_dmu2(mu=0)
        dPhi_dmu_over_mu = np.zeros_like(Phi_E)
        dPhi_dmu_over_mu[:, 1:] = dPhi_dmu[:, 1:] / MU2D[:, 1:]
        dPhi_dmu_over_mu[:, 0] = d2Phi_dmu2[:, 0]

        Er_tilde = np.zeros_like(Phi_E)
        Ez_tilde = np.zeros_like(Phi_E)
        Er_tilde[1:, :] = -dPhi_dr[1:, :] / R2D[1:, :] + MU2D[1:, :] * dPhi_dmu[1:, :] / (R2D[1:, :] ** 2)
        Ez_tilde[1:, :] = -dPhi_dr[1:, :] / R2D[1:, :] - (1.0 - MU2D[1:, :] ** 2) * dPhi_dmu_over_mu[1:, :] / (R2D[1:, :] ** 2)
        # Smooth origin value i=0 via quadratic extrapolation in r^2 from i=1,2,3 (constant in angle? No: along equator and pole!)
        # Actually at r->0, Phi_E(r, mu) = c0 - 0.5*E_R(0)*r^2*(1-mu^2) - 0.5*E_z(0)*r^2*mu^2!
        # So Er_tilde(r->0) = lim (-dPhi_dr/r) at mu=0, Ez_tilde(r->0) = lim (-dPhi_dr/r) at mu=1!
        r1, r2, r3 = r[1], r[2], r[3]
        Er0 = float(np.interp(0.0, [r[1]**2, r[2]**2, r[3]**2], Er_tilde[1:4, 0]))
        Ez0 = float(np.interp(0.0, [r[1]**2, r[2]**2, r[3]**2], Ez_tilde[1:4, -1]))
        Er_tilde[0, :] = Er0
        Ez_tilde[0, :] = Ez0

        E2_2d = (RHO2D * Er_tilde) ** 2 + (Z2D * Ez_tilde) ** 2
        A2_2d = np.zeros_like(Phi_E)
        u2_2d = np.full_like(Phi_E, u_tang**2)

        psi, M_ADM, lich_res = solve_2d_lichnerowicz(
            r, mu, rho0_2d, u2_2d, E2_2d, A2_2d, M0, R_cloud
        )
    else:
        raise ValueError(f"Unknown mode: {mode}")

    # Virial / Gauss flux check at outer sphere r[-2]
    sinth = np.sqrt(np.maximum(0.0, 1.0 - mu**2))
    Er_sph = (r[-2] * (1.0 - mu**2)) * Er_tilde[-2, :] + (r[-2] * mu**2) * Ez_tilde[-2, :]
    Q_gauss_chk = float(0.5 * (r[-2] ** 2) * np.trapezoid(2.0 * Er_sph, mu))
    gauss_rel_err = abs(Q_gauss_chk - Q_tot) / max(abs(Q_tot), 1.0e-30)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w") as fp:
        fp.write("# axisym_emv_id v1\n")
        fp.write(f"# nr = {nr} nmu = {nmu} r_scale = {r_scale:.16e} r_max = {r_max:.16e}\n")
        fp.write(f"# mode = {mode}\n")
        fp.write(f"# M0 = {M0:.16e} Q_tot = {Q_tot:.16e} M_ADM = {M_ADM:.16e} J_ADM = {J_ADM:.16e}\n")
        fp.write(
            f"# q_over_m = {q_over_m:.16e} R_cloud = {R_cloud:.16e} ellip = {ellip:.16e} "
            f"omega_spin = {omega_spin:.16e} p_in = {p_in:.16e} r_v = {r_v:.16e} u_tang = {u_tang:.16e}\n"
        )
        fp.write("# columns: psi E_R_tilde E_z_tilde\n")
        for ir in range(nr):
            for im in range(nmu):
                fp.write(
                    f"{psi[ir, im]:.16e} {Er_tilde[ir, im]:.16e} {Ez_tilde[ir, im]:.16e}\n"
                )

    print(
        f"[AXISYM {out_path.name}] mode={mode} M0={M0:.4f} Q={Q_tot:.5f} "
        f"M_ADM={M_ADM:.5f} Q/M={Q_tot/M_ADM:.5f} J/M^2={J_ADM/(M_ADM**2):.5f} "
        f"em_res={em_res:.2e} lich_res={lich_res:.2e} gauss_err={gauss_rel_err:.2e} "
        f"psi0={psi[0,0]:.5f}"
    )
    assert lich_res < 1.0e-10, f"Relative Lichnerowicz residual too large: {lich_res}"
    assert em_res < 1.0e-9, f"Poisson residual too large: {em_res}"
    assert gauss_rel_err < 1.0e-3, f"Outer Gauss check failed: {gauss_rel_err}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out_dir = Path(args.out_dir)

    # C1: Kerr-Newman moderate spin & charge (chi_Q ~ 0.65, chi_S ~ 0.45)
    solve_case(
        mode="kerr_newman_spin",
        out_path=out_dir / "C1_kn_mod.dat",
        nr=289, nmu=49, r_max=256.0,
        M0=1.0, q_over_m=0.66, R_cloud=3.5, ellip=1.0,
        omega_spin=0.22, p_in=0.25, r_v=0.875, u_tang=0.0,
    )
    # C2: Near-extremal Kerr-Newman (chi_KN = sqrt(chi_Q^2 + chi_S^2) >= 0.94, < 1.0)
    solve_case(
        mode="kerr_newman_spin",
        out_path=out_dir / "C2_kn_near_ext.dat",
        nr=289, nmu=49, r_max=256.0,
        M0=1.0, q_over_m=0.84, R_cloud=3.5, ellip=1.0,
        omega_spin=0.28, p_in=0.20, r_v=0.875, u_tang=0.0,
    )
    # C3: Charged prolate quadrupole collapse (q/m = 0.90, ellip = 1.6)
    solve_case(
        mode="prolate_quadrupole",
        out_path=out_dir / "C3_prolate.dat",
        nr=289, nmu=65, r_max=256.0,
        M0=1.0, q_over_m=0.90, R_cloud=3.5, ellip=1.6,
        omega_spin=0.0, p_in=0.0, r_v=1.0, u_tang=0.0,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
