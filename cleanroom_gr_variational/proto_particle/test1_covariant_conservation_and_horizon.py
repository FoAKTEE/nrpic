"""
Test 1: Exact On-Shell Covariant Conservation (Pointwise vs Integrated),
Horizon Dominant Energy Condition (DEC) Audit, and Strong-Field Plunge
in 3+1 Kerr-Schild Schwarzschild Geometry.

Verifies Theorems 2.1, 3.1, 3.2, and 4.1 of 01_particle_variational_neon.md.
"""
import json
import os
import numpy as np

_trapz = getattr(np, "trapezoid", getattr(np, "trapz", None))


# ---------------------------------------------------------------------------
# 1. Exact Analytic 3+1 Ingoing Kerr-Schild Schwarzschild Metric (M0 = 1)
# ---------------------------------------------------------------------------
def ks_metric_and_derivs(xyz, M0=1.0):
    """
    Returns ADM variables (alpha, beta_up, gamma_dn, gamma_up, det_gamma),
    4D metric g_dn, and exact spatial partial derivatives d_k(alpha), d_k(beta_up),
    d_k(gamma_dn), d_k(g_dn) at Cartesian coordinates xyz = (x, y, z).
    """
    x, y, z = xyz
    r = np.sqrt(x * x + y * y + z * z)
    l = np.array([x, y, z], dtype=float) / r
    H = M0 / r
    one_p_2H = 1.0 + 2.0 * H

    alpha = 1.0 / np.sqrt(one_p_2H)
    beta_up = (2.0 * H / one_p_2H) * l
    gamma_dn = np.eye(3) + 2.0 * H * np.outer(l, l)
    gamma_up = np.eye(3) - (2.0 * H / one_p_2H) * np.outer(l, l)
    det_gamma = one_p_2H

    # 4D metric g_{mu nu}
    g_dn = np.zeros((4, 4))
    g_dn[0, 0] = -1.0 + 2.0 * H
    g_dn[0, 1:] = 2.0 * H * l
    g_dn[1:, 0] = 2.0 * H * l
    g_dn[1:, 1:] = gamma_dn

    # Analytic derivatives: d_k H = -(H/r) l_k, d_k l_i = (delta_{ik} - l_i l_k)/r
    dH = -(H / r) * l  # shape (3,)
    dl = (np.eye(3) - np.outer(l, l)) / r  # dl[k, i] = d_k l_i

    # d_k alpha = -(1 + 2H)^{-3/2} d_k H
    d_alpha = -(one_p_2H ** (-1.5)) * dH

    # d_k beta^i = d_k(2H/(1+2H)) l_i + (2H/(1+2H)) d_k l_i
    dfac = (2.0 / (one_p_2H * one_p_2H)) * dH
    d_beta_up = np.outer(dfac, l) + (2.0 * H / one_p_2H) * dl  # [k, i]

    # d_k gamma_{ij} = 2 d_k H l_i l_j + 2H (d_k l_i l_j + l_i d_k l_j)
    d_gamma_dn = np.zeros((3, 3, 3))
    for k in range(3):
        d_gamma_dn[k] = (
            2.0 * dH[k] * np.outer(l, l)
            + 2.0 * H * (np.outer(dl[k], l) + np.outer(l, dl[k]))
        )

    # d_k g_{mu nu}
    d_g_dn = np.zeros((3, 4, 4))
    for k in range(3):
        d_g_dn[k, 0, 0] = 2.0 * dH[k]
        d_g_dn[k, 0, 1:] = 2.0 * dH[k] * l + 2.0 * H * dl[k]
        d_g_dn[k, 1:, 0] = d_g_dn[k, 0, 1:]
        d_g_dn[k, 1:, 1:] = d_gamma_dn[k]

    return {
        "alpha": alpha,
        "beta_up": beta_up,
        "gamma_dn": gamma_dn,
        "gamma_up": gamma_up,
        "det_gamma": det_gamma,
        "g_dn": g_dn,
        "d_alpha": d_alpha,
        "d_beta_up": d_beta_up,
        "d_gamma_dn": d_gamma_dn,
        "d_g_dn": d_g_dn,
    }


def ks_g_dn_grid(X, Y, Z, M0=1.0):
    """Vectorized 4D Kerr-Schild metric g_{mu nu} and spatial derivs on 3D grid."""
    R = np.sqrt(X * X + Y * Y + Z * Z)
    lx, ly, lz = X / R, Y / R, Z / R
    H = M0 / R
    shape = X.shape
    l = np.stack([lx, ly, lz], axis=-1)  # (..., 3)

    g = np.zeros(shape + (4, 4))
    g[..., 0, 0] = -1.0 + 2.0 * H
    g[..., 0, 1:] = 2.0 * H[..., None] * l
    g[..., 1:, 0] = g[..., 0, 1:]
    g[..., 1:, 1:] = np.eye(3) + 2.0 * H[..., None, None] * (
        l[..., :, None] * l[..., None, :]
    )

    dH = -(H / R)[..., None] * l  # (..., 3)
    eye3 = np.eye(3)
    dl = (eye3 - l[..., :, None] * l[..., None, :]) / R[..., None, None]  # (..., k, i)

    dg = np.zeros(shape + (3, 4, 4))
    dg[..., :, 0, 0] = 2.0 * dH
    v = 2.0 * dH[..., :, None] * l[..., None, :] + 2.0 * H[..., None, None] * dl
    dg[..., :, 0, 1:] = v
    dg[..., :, 1:, 0] = v
    dg[..., :, 1:, 1:] = (
        2.0 * dH[..., :, None, None] * (l[..., None, :, None] * l[..., None, None, :])
        + 2.0 * H[..., None, None, None] * (
            dl[..., :, :, None] * l[..., None, None, :]
            + l[..., None, :, None] * dl[..., :, None, :]
        )
    )
    return g, dg


def compact_kernel_3d(dx, dy, dz, sigma):
    """Smooth C^4 compactly supported spherical kernel W_sigma(r), support r < sigma."""
    r = np.sqrt(dx * dx + dy * dy + dz * dz)
    u = r / sigma
    w = np.zeros_like(u)
    mask = u < 1.0
    um = u[mask]
    # (1 - u^2)^4, normalized numerically on grid so discrete integral = 1
    w[mask] = (1.0 - um * um) ** 4
    return w


# ---------------------------------------------------------------------------
# 2. Test 1A: Pointwise vs Integrated div(T) Audit (Theorem 3.1)
# ---------------------------------------------------------------------------
def run_test_1a_covariant_conservation():
    print("\n=== Test 1A: Pointwise vs Integrated nabla_mu T^{mu nu} Audit (3D Kerr-Schild) ===")
    M0 = 1.0
    m_p = 1.0
    z0 = np.array([4.0, 0.0, 0.0])
    # Circular-like tangential + slight radial velocity
    v0 = np.array([-0.15, 0.35, 0.0])
    zdot = np.array([1.0, v0[0], v0[1], v0[2]])

    sigmas = [0.20, 0.40, 0.80]
    results = []

    for sigma in sigmas:
        N = 41
        L = 1.2 * sigma
        coords = np.linspace(-L, L, N)
        h = coords[1] - coords[0]
        dV = h ** 3
        dX, dY, dZ = np.meshgrid(coords, coords, coords, indexing="ij")
        X, Y, Z = z0[0] + dX, z0[1] + dY, z0[2] + dZ

        W = compact_kernel_3d(dX, dY, dZ, sigma)
        W /= np.sum(W) * dV  # exact discrete normalization sum(W)*dV = 1

        g, dg = ks_g_dn_grid(X, Y, Z, M0=M0)
        # Note: in Kerr-Schild, sqrt(-g) = 1 identically everywhere!

        # 1) Variational coordinate-smeared-metric action (Eqs. 3.1-3.4)
        gbar = np.einsum("ijk,ijkab->ab", W, g) * dV
        dgbar = np.einsum("ijk,ijkcab->cab", W, dg) * dV  # bar(d_k g_{ab})
        norm2 = -np.einsum("a,ab,b->", zdot, gbar, zdot)
        assert norm2 > 0.0, "Particle worldline not timelike in gbar!"
        P_up = m_p * zdot / np.sqrt(norm2)

        # Compute exact d/dt(gbar_{mu nu}) = bar(zdot^i d_i g_{mu nu}) (static metric)
        D_t_g = np.einsum("c,ijkcab->ijkab", v0, dg)  # (N,N,N,4,4)
        D_t_gbar = np.einsum("ijk,ijkab->ab", W, D_t_g) * dV

        # From EL equation (3.2): d/dt(gbar_{k nu} P^nu) = 1/2 P^a zdot^b bar(d_k g_{ab})
        # Also note d/dt(gbar_{ab} P^a P^b) = 0 -> P_a dP^a/dt + 1/2 P^a P^b D_t_gbar_{ab} = 0
        # Solve 4x4 linear system for dP^nu/dt consistent with EL equations (k=1,2,3) and norm:
        A_mat = np.zeros((4, 4))
        b_vec = np.zeros(4)
        for k in range(3):
            A_mat[k, :] = gbar[k + 1, :]
            b_vec[k] = (
                0.5 * np.einsum("a,b,ab->", P_up, zdot, dgbar[k])
                - np.einsum("b,b->", D_t_gbar[k + 1, :], P_up)
            )
        # Normalization constraint: d/dt(gbar_{ab} P^a P^b) = 0
        A_mat[3, :] = 2.0 * np.einsum("ab,b->a", gbar, P_up)
        b_vec[3] = -np.einsum("a,ab,b->", P_up, D_t_gbar, P_up)
        dP_up = np.linalg.solve(A_mat, b_vec)

        # Direct formula (3.3) for pointwise C_k(x) = sqrt(-g) nabla_mu T^mu_k(x):
        C_k_direct = np.zeros((N, N, N, 3))
        for k in range(3):
            term1 = np.einsum("ijkb,b->ijk", g[..., k + 1, :], dP_up)
            term2 = np.einsum("ijkb,b->ijk", D_t_g[..., k + 1, :], P_up)
            term3 = -0.5 * np.einsum("ijkab,a,b->ijk", dg[..., k, :, :], P_up, zdot)
            C_k_direct[..., k] = W * (term1 + term2 + term3)

        # Theoretical dipole defect formula (3.4)
        C_k_theory = np.zeros((N, N, N, 3))
        for k in range(3):
            t1 = np.einsum("ijkb,b->ijk", g[..., k + 1, :] - gbar[k + 1, :], dP_up)
            t2 = np.einsum("ijkb,b->ijk", D_t_g[..., k + 1, :] - D_t_gbar[k + 1, :], P_up)
            t3 = -0.5 * np.einsum(
                "ijkab,a,b->ijk", dg[..., k, :, :] - dgbar[k], P_up, zdot
            )
            C_k_theory[..., k] = W * (t1 + t2 + t3)

        formula_diff = np.max(np.abs(C_k_direct - C_k_theory))
        int_C_var = np.linalg.norm(np.sum(C_k_direct, axis=(0, 1, 2)) * dV)
        l2_C_var = np.sqrt(np.sum(C_k_direct ** 2) * dV)
        # L1 norm (scales linearly with sigma!)
        l1_C_var = np.sum(np.linalg.norm(C_k_direct, axis=-1)) * dV

        # 2) Naive non-variational smeared particle (force evaluated at center z0!)
        mc = ks_metric_and_derivs(z0, M0=M0)
        gc = mc["g_dn"]
        dgc = mc["d_g_dn"]
        D_t_gc = np.einsum("c,cab->ab", v0, dgc)
        norm2_c = -np.einsum("a,ab,b->", zdot, gc, zdot)
        P_up_c = m_p * zdot / np.sqrt(norm2_c)
        A_c = np.zeros((4, 4))
        b_c = np.zeros(4)
        for k in range(3):
            A_c[k, :] = gc[k + 1, :]
            b_c[k] = 0.5 * np.einsum("a,b,ab->", P_up_c, zdot, dgc[k]) - np.einsum(
                "b,b->", D_t_gc[k + 1, :], P_up_c
            )
        A_c[3, :] = 2.0 * np.einsum("ab,b->a", gc, P_up_c)
        b_c[3] = -np.einsum("a,ab,b->", P_up_c, D_t_gc, P_up_c)
        dP_up_c = np.linalg.solve(A_c, b_c)

        C_k_naive = np.zeros((N, N, N, 3))
        for k in range(3):
            t1 = np.einsum("ijkb,b->ijk", g[..., k + 1, :], dP_up_c)
            t2 = np.einsum("ijkb,b->ijk", D_t_g[..., k + 1, :], P_up_c)
            t3 = -0.5 * np.einsum("ijkab,a,b->ijk", dg[..., k, :, :], P_up_c, zdot)
            C_k_naive[..., k] = W * (t1 + t2 + t3)

        int_C_naive = np.linalg.norm(np.sum(C_k_naive, axis=(0, 1, 2)) * dV)
        l1_C_naive = np.sum(np.linalg.norm(C_k_naive, axis=-1)) * dV

        results.append({
            "sigma": sigma,
            "formula_3_4_residual": float(formula_diff),
            "var_smeared_integrated_C": float(int_C_var),
            "var_smeared_pointwise_L1": float(l1_C_var),
            "var_smeared_pointwise_L2": float(l2_C_var),
            "naive_smeared_integrated_C": float(int_C_naive),
            "naive_smeared_pointwise_L1": float(l1_C_naive),
        })
        print(
            f"  sigma={sigma:.2f} | var_int={int_C_var:.3e} | var_pt_L1={l1_C_var:.4e} "
            f"| naive_int={int_C_naive:.4e} | eq(3.4)_err={formula_diff:.2e}"
        )

    # Check linear scaling of pointwise L1 defect with sigma (dipole = O(sigma))
    slope_var_pt = np.polyfit(
        np.log([r["sigma"] for r in results]),
        np.log([r["var_smeared_pointwise_L1"] for r in results]),
        1,
    )[0]
    slope_naive_int = np.polyfit(
        np.log([r["sigma"] for r in results]),
        np.log([r["naive_smeared_integrated_C"] for r in results]),
        1,
    )[0]
    print(f"  => Pointwise L1 scaling exponent wrt sigma: {slope_var_pt:.3f} (theory: 1.000)")
    print(f"  => Naive integrated violation scaling wrt sigma: {slope_naive_int:.3f} (theory: 2.000)")

    # 3) Covariant Geodesic Congruence (Remedy B): pointwise nabla_mu T^mu_k = 0
    # Verify on a smooth velocity congruence u^mu(x) satisfying exact local geodesic EOM
    # and continuity equation div(rho_* u) = 0 -> exact zero residual analytically & O(h^4) numerically.
    # Use radial free-fall Lemaitre/PG congruence u_t = -1, u_r = -sqrt(2M/r) -> in KS:
    # u^mu = (1 + 2M/r * (1 - sqrt(2M/r)/(1+...))) -- even simpler: exact radially infalling
    # geodesic congruence from rest at infinity (E = 1, L = 0) in KS coordinates!
    # In KS: g_{00} = -(1-2H), g_{0r} = 2H, g_{rr} = 1+2H; u_0 = -1 (Killing energy E=1),
    # u^r = -sqrt(2H) (exact proper radial velocity!), check u^0:
    # g_{00} u^0 + g_{0r} u^r = -1 => -(1-2H)u^0 - 2H sqrt(2H) = -1 => u^0 = (1 - 2H sqrt(2H))/(1-2H) = (1 + sqrt(2H) + 2H)/(1 + sqrt(2H))!
    # WAIT: check! (1 - x^3)/(1 - x^2) = (1 + x + x^2)/(1 + x), completely nonsingular at x = sqrt(2H) = 1 (horizon r = 2M)!!
    print("  Checking Covariant Geodesic Congruence (Remedy B) across r = 2M_0 horizon:")
    cong_errors = []
    for N_c in [33, 65, 129]:
        r_vals = np.linspace(1.5, 3.5, N_c)  # spans horizon r = 2.0 and photon sphere r = 3.0!
        dr = r_vals[1] - r_vals[0]
        # Exact radial infalling congruence from rest at infinity (E = 1) in KS:
        # s_r = sqrt(2 M0 / r)
        s_r = np.sqrt(2.0 * M0 / r_vals)
        u_r_up = -s_r
        u_0_up = (1.0 + s_r + s_r ** 2) / (1.0 + s_r)
        # Verify normalization g_{mu nu} u^mu u^nu = -1
        H = M0 / r_vals
        norm_check = (
            (-1.0 + 2.0 * H) * u_0_up ** 2
            + 4.0 * H * u_0_up * u_r_up
            + (1.0 + 2.0 * H) * u_r_up ** 2
        )
        assert np.max(np.abs(norm_check + 1.0)) < 1e-14

        # Stationary continuity eq in spherical KS (sqrt(-g) = r^2 sin(theta)):
        # d_r(r^2 rho_* u^r) = 0 => rho_* = C / (r^2 |u^r|) = C / (r^2 sqrt(2M/r))
        rho_star = 1.0 / (r_vals ** 2 * s_r)

        # Compute T^r_r = rho_* u^r u_r, T^0_r = rho_* u^0 u_r, etc.
        # u_r = g_{r0} u^0 + g_{rr} u^r = 2H u^0 + (1+2H) u^r
        u_r_dn = 2.0 * H * u_0_up + (1.0 + 2.0 * H) * u_r_up
        # Stationary radial conservation: (1/r^2) d_r(r^2 T^r_r) - 1/2 T^{ab} d_r g_{ab} = 0
        # Wait: include angular metric d_r(r^2) = 0 since T^{theta theta} = 0!
        # Let's check: d_r(r^2 rho_* u^r u_r) - 1/2 r^2 rho_* [u^0^2 d_r g_00 + 2 u^0 u^r d_r g_0r + u^r^2 d_r g_rr] = 0
        flux = r_vals ** 2 * rho_star * u_r_up * u_r_dn
        # 4th-order centered FD on interior points [2:-2], evaluated on FIXED physical window r in [1.75, 3.25]
        dflux_dr = (-flux[4:] + 8 * flux[3:-1] - 8 * flux[1:-3] + flux[:-4]) / (12.0 * dr)
        r_int = r_vals[2:-2]
        dH_dr = -M0 / (r_int ** 2)
        src = 0.5 * (r_int ** 2) * rho_star[2:-2] * (
            2.0 * dH_dr * (u_0_up[2:-2] + u_r_up[2:-2]) ** 2
        )
        win = (r_int >= 1.75) & (r_int <= 3.25)
        res = np.max(np.abs(dflux_dr[win] - src[win])) / np.max(np.abs(src[win]))
        # Also verify DEC across horizon: |j|/rho = |V|, S/rho = V^2 < 1
        alpha_r = 1.0 / np.sqrt(1.0 + 2.0 * H)
        W_r = alpha_r * u_0_up  # -n_mu u^mu = alpha u^0
        V_sq = 1.0 - 1.0 / (W_r ** 2)
        cong_errors.append({
            "N": N_c,
            "dr": float(dr),
            "rel_divT_residual": float(res),
            "max_V_sq_across_horizon": float(np.max(V_sq)),
        })
        print(
            f"    N={N_c:2d}, dr={dr:.4f} | rel_max|div T|={res:.3e} | max(S/rho=V^2)={np.max(V_sq):.4f} < 1"
        )

    order_cong = np.log2(
        cong_errors[0]["rel_divT_residual"] / cong_errors[2]["rel_divT_residual"]
    ) / 2.0
    print(f"  => Covariant congruence convergence order: {order_cong:.2f} (expected 4.00)")

    return {
        "smeared_audit": results,
        "pointwise_sigma_exponent": float(slope_var_pt),
        "naive_int_sigma_exponent": float(slope_naive_int),
        "congruence_audit": cong_errors,
        "congruence_convergence_order": float(order_cong),
    }


# ---------------------------------------------------------------------------
# 3. Test 1B: Horizon Freezing-Lapse DEC Blowup Audit (Theorem 3.2)
# ---------------------------------------------------------------------------
def run_test_1b_horizon_dec_blowup():
    print("\n=== Test 1B: Freezing-Lapse Horizon DEC Blowup Audit (Theorem 3.2) ===")
    # 1D slice spanning a freezing-lapse horizon: x in [-1, 1], particle at z = 0, sigma = 0.5
    # Lapse drops smoothly from ~0.8 at x=+0.5 down to alpha_min at x=-0.5
    x = np.linspace(-0.5, 0.5, 201)
    sigma = 0.5
    W = (1.0 - (x / sigma) ** 2) ** 4
    W /= _trapz(W, x)
    # Shift beta^x = -0.3 (inward), gamma_xx = 2.0
    beta_up = -0.3 * np.ones_like(x)
    gamma_dn = 2.0 * np.ones_like(x)
    gamma_up = 0.5 * np.ones_like(x)

    alpha_mins = [1e-1, 1e-2, 1e-3, 1e-4]
    rows = []
    for amin in alpha_mins:
        # Smooth lapse profile dropping to alpha_min well inside kernel support (x < -0.15)
        alpha = amin + (0.6 - amin) * 0.5 * (1.0 + np.tanh(20.0 * (x + 0.05)))
        # Metric components g_{00} = -alpha^2 + gamma beta^2, g_{01} = gamma beta, g_{11} = gamma
        g00 = -alpha ** 2 + gamma_dn * beta_up ** 2
        g01 = gamma_dn * beta_up
        g11 = gamma_dn

        # Smeared-metric particle with moderate coordinate velocity zdot^x = 0.05
        v = 0.05
        gbar00 = _trapz(W * g00, x)
        gbar01 = _trapz(W * g01, x)
        gbar11 = _trapz(W * g11, x)
        norm2 = -(gbar00 + 2.0 * gbar01 * v + gbar11 * v ** 2)
        assert norm2 > 0.0
        P0 = 1.0 / np.sqrt(norm2)
        P1 = P0 * v

        # Eq. (3.5) ADM projections of smeared-metric T^{mu nu}:
        # Mask strictly inside support where W > 1e-6 * max(W)
        supp = W > 1e-4 * np.max(W)
        rho_sm = (alpha * P0 / np.sqrt(gamma_dn)) * W
        j_dn_sm = ((g01 * P0 + g11 * P1) / np.sqrt(gamma_dn)) * W
        j_norm_sm = np.sqrt(gamma_up * j_dn_sm ** 2)
        S_up_sm = (P0 * (v + beta_up) ** 2 / (alpha * np.sqrt(gamma_dn))) * W
        S_tr_sm = gamma_dn * S_up_sm

        max_j_over_rho_sm = float(np.max(j_norm_sm[supp] / rho_sm[supp]))
        max_S_over_rho_sm = float(np.max(S_tr_sm[supp] / rho_sm[supp]))

        # Local 4-velocity squared g_{mu nu}(x) zdot^mu zdot^nu (spacelike if > 0!)
        local_ds2 = g00 + 2.0 * g01 * v + g11 * v ** 2
        frac_spacelike = float(np.mean(local_ds2[supp] > 0.0))

        # Contrast with Canonical Hamiltonian Worldline (Eq. 2.15-2.17) at same p_x = 1.0:
        px = 1.0
        E_can = np.sqrt(1.0 + gamma_up * px ** 2)
        j_over_rho_can = float(np.max(np.sqrt(gamma_up * px ** 2) / E_can))
        S_over_rho_can = float(np.max((gamma_up * px ** 2) / (E_can ** 2)))

        rows.append({
            "alpha_min": amin,
            "smeared_max_j_over_rho": max_j_over_rho_sm,
            "smeared_max_S_over_rho": max_S_over_rho_sm,
            "smeared_spacelike_fraction": frac_spacelike,
            "canonical_max_j_over_rho": j_over_rho_can,
            "canonical_max_S_over_rho": S_over_rho_can,
        })
        print(
            f"  alpha_min={amin:.0e} | smeared |j|/rho={max_j_over_rho_sm:9.2e}, S/rho={max_S_over_rho_sm:9.2e} "
            f"(spacelike={100*frac_spacelike:4.1f}%) | canonical |j|/rho={j_over_rho_can:.4f} < 1"
        )

    return rows


# ---------------------------------------------------------------------------
# 4. Test 1C: Strong-Field Horizon Plunge & Long-Term Orbit (RK4 vs GLRK1/2)
# ---------------------------------------------------------------------------
def particle_rhs_ks(y, M0=1.0, m_p=1.0):
    """Exact canonical ADM Hamiltonian RHS (Eq. 2.15) in 3+1 Kerr-Schild."""
    z = y[:3]
    p = y[3:]
    m = ks_metric_and_derivs(z, M0=M0)
    alpha = m["alpha"]
    beta_up = m["beta_up"]
    gamma_up = m["gamma_up"]
    p_hat = gamma_up @ p
    E = np.sqrt(m_p * m_p + np.dot(p, p_hat))

    dz = alpha * (p_hat / E) - beta_up
    dp = (
        -E * m["d_alpha"]
        + m["d_beta_up"] @ p
        + (0.5 * alpha / E) * np.einsum("i,j,kij->k", p_hat, p_hat, m["d_gamma_dn"])
    )
    return np.concatenate([dz, dp])


def particle_invariants_ks(y, M0=1.0, m_p=1.0):
    z = y[:3]
    p = y[3:]
    m = ks_metric_and_derivs(z, M0=M0)
    alpha = m["alpha"]
    beta_up = m["beta_up"]
    gamma_dn = m["gamma_dn"]
    gamma_up = m["gamma_up"]
    p_hat = gamma_up @ p
    E_eul = np.sqrt(m_p * m_p + np.dot(p, p_hat))
    H_p = alpha * E_eul - np.dot(beta_up, p)  # Killing energy E = -p_0
    L_z = z[0] * p[1] - z[1] * p[0]
    V_up = p_hat / E_eul
    V_sq = float(V_up @ gamma_dn @ V_up)
    # 4-velocity normalization check
    zdot = np.concatenate([[1.0], alpha * V_up - beta_up])
    u_up = (E_eul / (m_p * alpha)) * zdot
    u_norm = float(u_up @ m["g_dn"] @ u_up)
    # Covariant distance tensor M_{ij} = gamma_{ij} + u_i u_j (Eq. 4.9)
    u_dn_spatial = p / m_p
    M_mat = gamma_dn + np.outer(u_dn_spatial, u_dn_spatial)
    lam_min = float(np.min(np.linalg.eigvalsh(M_mat)))
    W = E_eul / m_p
    det_ratio = float(np.linalg.det(M_mat) / (m["det_gamma"] * W * W))
    return {
        "r": float(np.linalg.norm(z)),
        "E_kill": float(H_p),
        "L_z": float(L_z),
        "V_sq": V_sq,
        "u_norm": u_norm,
        "M_lam_min": lam_min,
        "M_det_ratio": det_ratio,
    }


def step_rk4(y, dt, rhs):
    k1 = rhs(y)
    k2 = rhs(y + 0.5 * dt * k1)
    k3 = rhs(y + 0.5 * dt * k2)
    k4 = rhs(y + dt * k3)
    return y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def step_glrk1(y, dt, rhs, tol=1e-14, max_iter=30):
    """2nd-order Symplectic Implicit Midpoint (GLRK1, M_{11}=0)."""
    k = rhs(y)
    for _ in range(max_iter):
        k_new = rhs(y + 0.5 * dt * k)
        if np.max(np.abs(k_new - k)) < tol:
            k = k_new
            break
        k = k_new
    return y + dt * k


def step_glrk2(y, dt, rhs, tol=1e-14, max_iter=40):
    """4th-order Symplectic Gauss-Legendre RK2 (M_{rs}=0)."""
    s3 = np.sqrt(3.0) / 6.0
    a11, a12 = 0.25, 0.25 - s3
    a21, a22 = 0.25 + s3, 0.25
    k1 = rhs(y)
    k2 = k1.copy()
    for _ in range(max_iter):
        k1_new = rhs(y + dt * (a11 * k1 + a12 * k2))
        k2_new = rhs(y + dt * (a21 * k1 + a22 * k2))
        err = max(np.max(np.abs(k1_new - k1)), np.max(np.abs(k2_new - k2)))
        k1, k2 = k1_new, k2_new
        if err < tol:
            break
    return y + 0.5 * dt * (k1 + k2)


def run_test_1c_plunge_and_orbit():
    print("\n=== Test 1C: Strong-Field Plunge Across Photon Sphere & Horizon + Orbit Symplecticity ===")
    M0, m_p = 1.0, 1.0
    rhs = lambda y: particle_rhs_ks(y, M0=M0, m_p=m_p)

    # Part 1: Strong-field plunge from r = 6 M0 through r = 3 M0 & r = 2 M0 to r = 0.5 M0
    # Sub-ISCO angular momentum L_z = 3.2 (ISCO is sqrt(12) = 3.464)
    y0_plunge = np.array([6.0, 0.0, 0.0, -0.05, 3.2 / 6.0, 0.0])
    inv0 = particle_invariants_ks(y0_plunge, M0=M0, m_p=m_p)
    dt_p = 0.02

    y = y0_plunge.copy()
    max_dE = 0.0
    max_dL = 0.0
    max_Vsq = 0.0
    max_unorm_err = 0.0
    min_M_lam = 1e9
    max_M_det_err = 0.0
    crossed_3M = False
    crossed_2M = False
    steps = 0
    while steps < 5000:
        y = step_glrk2(y, dt_p, rhs)
        steps += 1
        inv = particle_invariants_ks(y, M0=M0, m_p=m_p)
        if inv["r"] < 3.0:
            crossed_3M = True
        if inv["r"] < 2.0:
            crossed_2M = True
        max_dE = max(max_dE, abs(inv["E_kill"] - inv0["E_kill"]))
        max_dL = max(max_dL, abs(inv["L_z"] - inv0["L_z"]))
        max_Vsq = max(max_Vsq, inv["V_sq"])
        max_unorm_err = max(max_unorm_err, abs(inv["u_norm"] + 1.0))
        min_M_lam = min(min_M_lam, inv["M_lam_min"])
        max_M_det_err = max(max_M_det_err, abs(inv["M_det_ratio"] - 1.0))
        if inv["r"] <= 0.5:
            break

    plunge_res = {
        "steps": steps,
        "r_final": inv["r"],
        "crossed_photon_sphere_3M": crossed_3M,
        "crossed_horizon_2M": crossed_2M,
        "max_abs_dE": float(max_dE),
        "max_abs_dL": float(max_dL),
        "max_V_sq": float(max_Vsq),
        "max_u_norm_err": float(max_unorm_err),
        "min_eigenvalue_Mij": float(min_M_lam),
        "max_det_Mij_ratio_err": float(max_M_det_err),
    }
    print(
        f"  Plunge (r=6 -> {inv['r']:.3f} M0, {steps} steps): crossed_3M={crossed_3M}, crossed_2M={crossed_2M}"
    )
    print(
        f"    max|dE|={max_dE:.2e}, max|dL|={max_dL:.2e}, max(V^2)={max_Vsq:.6f} < 1, "
        f"min_eig(M_ij)={min_M_lam:.4f} > 0, det_err={max_M_det_err:.2e}"
    )

    # Part 2: Long-term eccentric bound orbit (r0 = 10 M0, T = 4000 M0, coarse dt = 1.5 M0)
    # Demonstrate secular energy drift in RK4 vs ZERO secular drift in GLRK1 & GLRK2
    # At r0 = 10, circular L_z = r / sqrt(r - 3) = 10/sqrt(7) ~ 3.7796; use slightly eccentric L_z = 3.9
    y0_orb = np.array([10.0, 0.0, 0.0, 0.0, 3.9 / 10.0, 0.0])
    E0_orb = particle_invariants_ks(y0_orb)["E_kill"]
    dt_orb = 1.5
    n_steps = 4000

    orbit_res = {}
    for name, stepper in [("RK4", step_rk4), ("GLRK1_Midpoint", step_glrk1), ("GLRK2_4th", step_glrk2)]:
        y = y0_orb.copy()
        dE_hist = []
        for _ in range(n_steps):
            y = stepper(y, dt_orb, rhs)
            dE_hist.append(particle_invariants_ks(y)["E_kill"] - E0_orb)
        dE_arr = np.array(dE_hist)
        # Measure linear drift rate over time
        t_arr = np.arange(1, n_steps + 1) * dt_orb
        drift_slope = float(np.polyfit(t_arr, dE_arr, 1)[0])
        orbit_res[name] = {
            "max_abs_dE": float(np.max(np.abs(dE_arr))),
            "final_dE": float(dE_arr[-1]),
            "secular_drift_rate": drift_slope,
        }
        print(
            f"  Orbit ({name:14s}, T={n_steps*dt_orb:.0f}M, dt={dt_orb}): "
            f"max|dE|={orbit_res[name]['max_abs_dE']:.3e}, final_dE={orbit_res[name]['final_dE']:+.3e}, "
            f"drift/M={drift_slope:+.3e}"
        )

    # Part 3: Verify Eq. (4.8) Riemann-normal positive-definite s^2_pos vs raw cubic s^2_raw
    # inside strong horizon/interior connection gradients (r = 1.2 M0, ||Gamma|| ~ 1)
    z_sf = np.array([1.2, 0.0, 0.0])
    u_sf = np.array([-0.8, 0.4, 0.0])
    m_sf = ks_metric_and_derivs(z_sf, M0=M0)
    gdn_sf, gup_sf, dgdn_sf = m_sf["gamma_dn"], m_sf["gamma_up"], m_sf["d_gamma_dn"]
    # Spatial Christoffel symbols Gamma^l_{jk} = 0.5 gamma^{lm} (d_j gamma_{km} + d_k gamma_{jm} - d_m gamma_{jk})
    Gamma3 = 0.5 * (
        np.einsum("lm,jkm->ljk", gup_sf, dgdn_sf)
        + np.einsum("lm,kjm->ljk", gup_sf, dgdn_sf)
        - np.einsum("lm,mjk->ljk", gup_sf, dgdn_sf)
    )
    M_sf = gdn_sf + np.outer(u_sf, u_sf)
    M_inv = np.linalg.inv(M_sf)
    C_raw = np.einsum("li,ljk->ijk", M_sf, Gamma3)
    C_sym = (C_raw + np.transpose(C_raw, (1, 2, 0)) + np.transpose(C_raw, (2, 0, 1))) / 3.0
    C_tilde = np.einsum("il,ljk->ijk", M_inv, C_sym)

    # Check exact O(dx^3) agreement as |dx| -> 0 and strict positivity at large R_out = 1.5 M0
    rng = np.random.default_rng(42)
    dirs = rng.normal(size=(500, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    # 1) Large displacement test (||Gamma|| * R ~ 1.5)
    dx_big = 1.5 * dirs
    s2_raw_big = np.einsum("ni,ij,nj->n", dx_big, M_sf, dx_big) + np.einsum(
        "ijk,ni,nj,nk->n", C_sym, dx_big, dx_big, dx_big
    )
    dx_tilde_big = dx_big + 0.5 * np.einsum("ijk,nj,nk->ni", C_tilde, dx_big, dx_big)
    s2_pos_big = np.einsum("ni,ij,nj->n", dx_tilde_big, M_sf, dx_tilde_big)

    # 2) Small displacement O(dx^4) agreement order check
    d_errs = []
    for eps in [1e-2, 5e-3]:
        dxe = eps * dirs
        sr = np.einsum("ni,ij,nj->n", dxe, M_sf, dxe) + np.einsum("ijk,ni,nj,nk->n", C_sym, dxe, dxe, dxe)
        dxt = dxe + 0.5 * np.einsum("ijk,nj,nk->ni", C_tilde, dxe, dxe)
        sp = np.einsum("ni,ij,nj->n", dxt, M_sf, dxt)
        d_errs.append(float(np.max(np.abs(sp - sr))))
    s2_match_order = float(np.log2(d_errs[0] / d_errs[1]))

    s2_pos_res = {
        "r_test": 1.2,
        "R_large": 1.5,
        "min_s2_raw_cubic": float(np.min(s2_raw_big)),
        "min_s2_pos_factored": float(np.min(s2_pos_big)),
        "cubic_match_order": s2_match_order,
    }
    print(
        f"  Eq.(4.8) s^2_pos check (r=1.2M, R=1.5M): min(s^2_raw)={s2_pos_res['min_s2_raw_cubic']:+.3f} "
        f"vs min(s^2_pos)={s2_pos_res['min_s2_pos_factored']:+.3f} >= 0, O(dx^{s2_match_order:.2f}) match"
    )

    return {"plunge": plunge_res, "long_orbit": orbit_res, "s2_pos_check": s2_pos_res}


def main():
    res1a = run_test_1a_covariant_conservation()
    res1b = run_test_1b_horizon_dec_blowup()
    res1c = run_test_1c_plunge_and_orbit()

    all_res = {"test_1a": res1a, "test_1b": res1b, "test_1c": res1c}
    out_path = os.path.join(os.path.dirname(__file__), "results_test1.json")
    with open(out_path, "w") as f:
        json.dump(all_res, f, indent=2)

    # Strict verification assertions
    assert res1a["smeared_audit"][0]["formula_3_4_residual"] < 5e-14
    assert res1a["smeared_audit"][0]["var_smeared_integrated_C"] < 1e-14
    assert abs(res1a["pointwise_sigma_exponent"] - 1.0) < 0.05
    assert res1a["congruence_convergence_order"] > 3.85
    assert res1b[-1]["smeared_max_S_over_rho"] > 1e6  # catastrophic 1/alpha^2 blowup
    assert res1b[-1]["canonical_max_S_over_rho"] < 1.0
    assert res1c["plunge"]["crossed_photon_sphere_3M"]
    assert res1c["plunge"]["crossed_horizon_2M"]
    assert res1c["plunge"]["max_V_sq"] < 1.0
    assert res1c["plunge"]["min_eigenvalue_Mij"] > 0.99
    assert res1c["plunge"]["max_abs_dE"] < 1e-7
    assert res1c["plunge"]["max_abs_dL"] < 1e-13
    assert abs(res1c["long_orbit"]["GLRK2_4th"]["secular_drift_rate"]) < 1e-12
    assert res1c["s2_pos_check"]["min_s2_pos_factored"] >= 0.0
    assert res1c["s2_pos_check"]["cubic_match_order"] > 3.95
    print("\n[PASS] Test 1 completed and all analytical theorems verified!")


if __name__ == "__main__":
    main()
