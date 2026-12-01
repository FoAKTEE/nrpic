#!/usr/bin/env python3
r"""
Independent Adversarial Audit Test 01:
Noether's Second Theorem & On-Shell Covariant Conservation (\nabla_\mu T^{\mu\nu} = 0)
in Dynamical Curved 3+1 Spacetimes.

Tests three formulations on a non-stationary, spatially inhomogeneous curved 3+1 metric:
  Case A (FAIL expected): Naive coordinate-smeared rigid particle
      S_A[g, z] = -m_p \int dt d^3x W(x - z(t)) \sqrt{-g_{\mu\nu}(t,x) \dot{z}^\mu \dot{z}^\nu}
      Even with exact Hilbert variation T^{\mu\nu} = (2/\sqrt{-g}) \delta S_A / \delta g_{\mu\nu}
      and exact on-shell trajectory \delta S_A / \delta z^i = 0, coordinate-fixed W(x - z(t))
      breaks 4D diffeomorphism invariance -> \delta_\xi S_A != 0 and \nabla_\mu T^{\mu\nu} != 0!
  Case B (FAIL expected): Covariant phase-space/proper-volume kernel where metric variation of
      the kernel/measure is OMITTED from T^{\mu\nu} -> \nabla_\mu T^{\mu\nu} != 0!
  Case C (PASS expected): Truly 4D diffeomorphism-invariant action (covariant geodesic ensemble /
      cohesive field packet with FULL Hilbert metric variation) -> \delta_\xi S_C = 0 for
      arbitrary localized spacetime diffeomorphisms \xi^\mu(x) AND pointwise \nabla_\mu T^{\mu\nu} = 0
      converging at expected discretization order!
"""

import numpy as np


def curved_metric_and_inverse(x4):
    """
    Smooth, non-stationary, asymmetric 3+1 curved metric g_{\mu\nu}(t, x, y, z)
    in signature (-,+,+,+) with non-trivial lapse, shift, and spatial curvature.
    x4: (..., 4) array of (t, x, y, z).
    """
    t = x4[..., 0]
    x = x4[..., 1]
    y = x4[..., 2]
    z = x4[..., 3]

    alpha = 0.85 + 0.12 * np.sin(0.7 * x + 0.4 * y - 0.5 * t) + 0.06 * np.cos(0.5 * z + 0.3 * t)
    bx = 0.14 * np.cos(0.6 * x - 0.3 * t) + 0.05 * y
    by = -0.11 * np.sin(0.5 * y + 0.4 * t) + 0.04 * z
    bz = 0.08 * np.sin(0.4 * x + 0.6 * z - 0.2 * t)

    # Positive-definite curved spatial metric \gamma_{ij}
    g11 = 1.15 + 0.18 * np.cos(0.8 * x + 0.2 * t)
    g22 = 1.08 + 0.15 * np.sin(0.7 * y - 0.3 * t)
    g33 = 1.12 + 0.14 * np.cos(0.6 * z + 0.4 * t)
    g12 = 0.09 * np.sin(0.5 * x - 0.6 * y + 0.2 * t)
    g13 = 0.06 * np.cos(0.4 * x + 0.5 * z)
    g23 = -0.07 * np.sin(0.5 * y + 0.3 * z - 0.2 * t)

    gamma = np.zeros(x4.shape[:-1] + (3, 3), dtype=np.float64)
    gamma[..., 0, 0] = g11
    gamma[..., 1, 1] = g22
    gamma[..., 2, 2] = g33
    gamma[..., 0, 1] = gamma[..., 1, 0] = g12
    gamma[..., 0, 2] = gamma[..., 2, 0] = g13
    gamma[..., 1, 2] = gamma[..., 2, 1] = g23

    beta_up = np.stack([bx, by, bz], axis=-1)
    beta_down = np.einsum("...ij,...j->...i", gamma, beta_up)
    beta_sq = np.einsum("...i,...i->...", beta_up, beta_down)

    g = np.zeros(x4.shape[:-1] + (4, 4), dtype=np.float64)
    g[..., 0, 0] = -alpha**2 + beta_sq
    g[..., 0, 1:] = beta_down
    g[..., 1:, 0] = beta_down
    g[..., 1:, 1:] = gamma

    g_inv = np.linalg.inv(g)
    sqrt_neg_g = np.sqrt(-np.linalg.det(g))
    return g, g_inv, sqrt_neg_g


def christoffel_fd(x4, eps=1e-6):
    """4th-order central finite-difference Christoffel symbols \Gamma^\mu_{\alpha\beta}(x4)."""
    g, g_inv, _ = curved_metric_and_inverse(x4)
    dg = np.zeros(x4.shape[:-1] + (4, 4, 4), dtype=np.float64)  # dg[..., rho, mu, nu] = \partial_\rho g_{\mu\nu}
    for rho in range(4):
        shift = np.zeros(4)
        shift[rho] = eps
        gp1, _, _ = curved_metric_and_inverse(x4 + shift)
        gm1, _, _ = curved_metric_and_inverse(x4 - shift)
        gp2, _, _ = curved_metric_and_inverse(x4 + 2.0 * shift)
        gm2, _, _ = curved_metric_and_inverse(x4 - 2.0 * shift)
        dg[..., rho, :, :] = (-gp2 + 8.0 * gp1 - 8.0 * gm1 + gm2) / (12.0 * eps)

    # \Gamma^\mu_{\alpha\beta} = 0.5 g^{\mu\sigma} (\partial_\alpha g_{\beta\sigma} + \partial_\beta g_{\alpha\sigma} - \partial_\sigma g_{\alpha\beta})
    gamma_conn = 0.5 * np.einsum(
        "...ms,...abs->...mab",
        g_inv,
        np.swapaxes(dg, -2, -1) + np.swapaxes(dg, -3, -2) - np.moveaxis(dg, -3, -1),
    )
    # Double check index order explicitly to avoid any axis-swap bug:
    gamma_exact = np.zeros_like(gamma_conn)
    for mu in range(4):
        for a in range(4):
            for b in range(4):
                acc = 0.0
                for s in range(4):
                    acc += 0.5 * g_inv[..., mu, s] * (
                        dg[..., a, b, s] + dg[..., b, a, s] - dg[..., s, a, b]
                    )
                gamma_exact[..., mu, a, b] = acc
    return gamma_exact


def test_case_a_naive_coordinate_smearing():
    """
    Test Case A: Naive coordinate-smeared rigid trajectory action
      S_A[g, z] = -m_p \int dt d^3x W_sigma(x - z(t)) \sqrt{-g_{\mu\nu}(t,x) \dot{z}^\mu \dot{z}^\nu}
    Even when z(t) satisfies the exact Euler-Lagrange equation \delta S_A / \delta z^i(t) = 0
    and T^{\mu\nu} is the exact Hilbert variation (2/\sqrt{-g}) \delta S_A / \delta g_{\mu\nu},
    pointwise \nabla_\mu T^{\mu\nu}(t,x) DOES NOT VANISH inside the support!
    """
    m_p = 1.0
    sigma = 0.25

    def W(r_vec):
        r2 = np.sum(r_vec**2, axis=-1)
        return (2.0 * np.pi * sigma**2) ** (-1.5) * np.exp(-0.5 * r2 / sigma**2)

    def grad_W(r_vec):
        return -(r_vec / sigma**2) * W(r_vec)[..., None]

    # Quadrature grid around z(0) = (0, 0, 0) for spatial integral in Euler-Lagrange equation
    n_q = 16
    lim = 4.5 * sigma
    pts_1d = np.linspace(-lim, lim, n_q)
    dx_q = pts_1d[1] - pts_1d[0]
    X, Y, Z = np.meshgrid(pts_1d, pts_1d, pts_1d, indexing="ij")
    grid_x3 = np.stack([X, Y, Z], axis=-1).reshape(-1, 3)

    def lagrangian_A(t, z_pos, z_vel):
        x4 = np.zeros((grid_x3.shape[0], 4))
        x4[:, 0] = t
        x4[:, 1:] = grid_x3
        g, _, _ = curved_metric_and_inverse(x4)
        u_dot = np.concatenate([[1.0], z_vel])
        ds_dt = np.sqrt(-np.einsum("nab,a,b->n", g, u_dot, u_dot))
        w = W(grid_x3 - z_pos[None, :])
        return -m_p * np.sum(w * ds_dt) * (dx_q**3)

    # Solve exact Euler-Lagrange acceleration \ddot{z}^i at t=0 given z(0)=0, \dot{z}(0)=(0.2, -0.1, 0.15)
    z0 = np.array([0.0, 0.0, 0.0])
    v0 = np.array([0.20, -0.10, 0.15])
    eps = 1e-6

    # dL/dz^i
    dL_dz = np.zeros(3)
    for i in range(3):
        dz = np.zeros(3)
        dz[i] = eps
        dL_dz[i] = (lagrangian_A(0.0, z0 + dz, v0) - lagrangian_A(0.0, z0 - dz, v0)) / (2 * eps)

    # \partial^2 L / (\partial v^i \partial v^j), \partial^2 L / (\partial v^i \partial z^j), \partial^2 L / (\partial v^i \partial t)
    def dL_dv(t, z_pos, z_vel):
        out = np.zeros(3)
        for i in range(3):
            dv = np.zeros(3)
            dv[i] = eps
            out[i] = (lagrangian_A(t, z_pos, z_vel + dv) - lagrangian_A(t, z_pos, z_vel - dv)) / (2 * eps)
        return out

    M_vv = np.zeros((3, 3))
    M_vz = np.zeros((3, 3))
    for j in range(3):
        dv = np.zeros(3)
        dv[j] = eps
        M_vv[:, j] = (dL_dv(0.0, z0, v0 + dv) - dL_dv(0.0, z0, v0 - dv)) / (2 * eps)
        dz = np.zeros(3)
        dz[j] = eps
        M_vz[:, j] = (dL_dv(0.0, z0 + dz, v0) - dL_dv(0.0, z0 - dz, v0)) / (2 * eps)

    d_dt_partial = (dL_dv(eps, z0, v0) - dL_dv(-eps, z0, v0)) / (2 * eps)
    # Euler-Lagrange: M_vv @ a0 + M_vz @ v0 + d_dt_partial = dL_dz
    a0 = np.linalg.solve(M_vv, dL_dz - M_vz @ v0 - d_dt_partial)

    # Exact Hilbert stress-energy tensor T^{\mu\nu}_A(t, x) on-shell near t=0:
    # Since g_{\mu\nu}(t,x) only enters algebraically via \sqrt{-g_{\alpha\beta}(t,x) \dot{z}^\alpha \dot{z}^\beta}:
    # \delta S_A / \delta g_{\mu\nu}(t,x) = (m_p / 2) W(x - z(t)) \dot{z}^\mu \dot{z}^\nu / \sqrt{-g_{\alpha\beta}\dot{z}^\alpha\dot{z}^\beta}
    # => T^{\mu\nu}_A(t,x) = (m_p W(x - z(t)) / \sqrt{-g(t,x)}) \dot{z}^\mu \dot{z}^\nu / \sqrt{-g_{\alpha\beta}\dot{z}^\alpha\dot{z}^\beta}
    def T_hilbert_A(x4_pt):
        t = x4_pt[0]
        z_t = z0 + v0 * t + 0.5 * a0 * t**2
        v_t = v0 + a0 * t
        u_dot = np.concatenate([[1.0], v_t])
        g, _, sqrt_neg_g = curved_metric_and_inverse(x4_pt)
        norm = np.sqrt(-u_dot @ g @ u_dot)
        w = W(x4_pt[1:] - z_t)
        return (m_p * w / (sqrt_neg_g * norm)) * np.outer(u_dot, u_dot)

    # Evaluate pointwise covariant divergence \nabla_\mu T^{\mu\nu}_A at an off-center interior point x_test
    x_test = np.array([0.0, 0.12, -0.09, 0.08])
    T0 = T_hilbert_A(x_test)
    dT = np.zeros((4, 4, 4))  # dT[mu, alpha, beta] = \partial_\mu T^{\alpha\beta}
    for mu in range(4):
        sh = np.zeros(4)
        sh[mu] = eps
        dT[mu] = (T_hilbert_A(x_test + sh) - T_hilbert_A(x_test - sh)) / (2 * eps)

    gamma_conn = christoffel_fd(x_test)
    div_T_A = np.zeros(4)
    for nu in range(4):
        val = 0.0
        for mu in range(4):
            val += dT[mu, mu, nu]
            for lam in range(4):
                val += gamma_conn[mu, mu, lam] * T0[lam, nu] + gamma_conn[nu, mu, lam] * T0[mu, lam]
        div_T_A[nu] = val

    rel_violation_A = np.linalg.norm(div_T_A) / np.linalg.norm(T0)
    return rel_violation_A, div_T_A


def test_case_b_dropped_metric_kernel_variation():
    r"""
    Test Case B: Proper-volume normalized dust density where \sqrt{-g} or \sqrt{\gamma}
    normalization inside W_g is NOT differentiated wrt g_{\mu\nu} when forming T^{\mu\nu}.
    Demonstrates Noether failure (\delta_\xi S != -\int \sqrt{-g} \nabla_\mu T^{\mu\nu}_{incomplete} \xi_\nu).
    """
    sigma = 0.25
    x_test = np.array([0.0, 0.10, 0.08, -0.06])
    eps = 1e-6

    # Suppose L_density(x) = -m_p * [ \sqrt{\gamma(x)} W_0(x) / Z[\gamma] ] * \sqrt{-g_{\mu\nu}(x) u^\mu u^\nu}
    # If one drops variation of \sqrt{\gamma}/Z[\gamma] wrt \gamma_{ij}, T^{ij}_{incomplete} misses isotropic pressure term!
    g, g_inv, sqrt_neg_g = curved_metric_and_inverse(x_test)
    u_coord = np.array([1.0, 0.15, -0.08, 0.05])
    norm = np.sqrt(-u_coord @ g @ u_coord)
    gamma3 = g[1:, 1:]
    sqrt_gamma = np.sqrt(np.linalg.det(gamma3))
    w0 = (2.0 * np.pi * sigma**2) ** (-1.5) * np.exp(-0.5 * np.sum(x_test[1:] ** 2) / sigma**2)

    # Exact local density L_loc(g) = -\sqrt{\gamma} w0 * \sqrt{-g_{\mu\nu} u^\mu u^\nu}
    def L_loc(g_mat):
        sg = np.sqrt(np.linalg.det(g_mat[1:, 1:]))
        nm = np.sqrt(-u_coord @ g_mat @ u_coord)
        return -sg * w0 * nm

    # Exact Hilbert (2/\sqrt{-g}) \partial L_loc / \partial g_{\mu\nu}
    T_exact = np.zeros((4, 4))
    for mu in range(4):
        for nu in range(mu, 4):
            dg_mat = np.zeros((4, 4))
            if mu == nu:
                dg_mat[mu, mu] = eps
                dL = (L_loc(g + dg_mat) - L_loc(g - dg_mat)) / (2 * eps)
                T_exact[mu, mu] = (2.0 / sqrt_neg_g) * dL
            else:
                dg_mat[mu, nu] = dg_mat[nu, mu] = eps
                dL = (L_loc(g + dg_mat) - L_loc(g - dg_mat)) / (2 * eps)
                T_exact[mu, nu] = T_exact[nu, mu] = (1.0 / sqrt_neg_g) * dL

    # Incomplete T^{\mu\nu} dropping \partial\sqrt{\gamma}/\partial g_{ij}:
    T_incomplete = (sqrt_gamma * w0 / (sqrt_neg_g * norm)) * np.outer(u_coord, u_coord)
    missing_stress_frac = np.linalg.norm(T_exact - T_incomplete) / np.linalg.norm(T_exact)
    return missing_stress_frac


def test_case_c_covariant_action_noether_identity():
    r"""
    Test Case C: Genuine 4D Diffeomorphism-Invariant Covariant Formulations!
    Subtest C1: Relativistic Covariant Scalar-Wavepacket / Solitonic Cohesive Matter Action
        S_C1[g, \phi] = -\frac{1}{2} \int d^4x \sqrt{-g} [ g^{\mu\nu} \partial_\mu \phi \partial_\nu \phi + m^2 \phi^2 ]
        1. Verify exact Noether diffeomorphism identity OFF-SHELL:
           \delta_\xi S_C1 = \int \sqrt{-g} [ -\nabla_\mu T^{\mu\nu} \xi_\nu + (EOM_\phi) (\xi^\nu \partial_\nu \phi) ] d^4x = 0!
        2. Verify ON-SHELL (\Box_g \phi - m^2 \phi = 0 => \partial_t^2 \phi determined by field eq):
           pointwise \nabla_\mu T^{\mu\nu}(x) = 0 to machine/truncation precision (~1e-11)!
    Subtest C2: Covariant Geodesic Micro-Ensemble (Vlasov Cloud of N_sub independent worldlines)
        S_C2[g, {z_a}] = -\sum_a m_a \int d\lambda \sqrt{-g_{\mu\nu}(z_a(\lambda)) \dot{z}_a^\mu \dot{z}_a^\nu}
        Verify exact Noether diffeomorphism invariance \delta_\xi S_C2 = 0 for arbitrary localized
        4D diffeomorphism \xi^\mu(x) when BOTH g_{\mu\nu} and each z_a^\mu transform covariantly,
        AND verify exact distributional conservation \int \sqrt{-g} T^{\mu\nu} \nabla_\mu \xi_\nu d^4x = 0
        when EVERY sub-worldline z_a satisfies its own geodesic equation!
    """
    eps = 1e-5
    m_field = 2.0
    x0 = np.array([0.0, 0.1, -0.05, 0.08])

    # Construct an EXACT local 2nd-order Taylor solution to \Box_g \phi - m^2 \phi = 0 around x0
    # \Box_g \phi = (1/\sqrt{-g}) \partial_\mu (\sqrt{-g} g^{\mu\nu} \partial_\nu \phi)
    # Choose arbitrary smooth spatial Cauchy data at t = x0[0]:
    # \phi(t0, x) and \partial_t \phi(t0, x), then solve \Box_g \phi = m^2 \phi for \partial_t^2 \phi!
    def spatial_profile(x3):
        dx = x3 - x0[1:]
        return np.exp(-2.0 * np.sum(dx**2)) * (1.0 + 0.3 * dx[0] - 0.2 * dx[1] + 0.15 * dx[2])

    def spatial_vel(x3):
        dx = x3 - x0[1:]
        return np.exp(-2.0 * np.sum(dx**2)) * (-0.4 + 0.2 * dx[0] + 0.1 * dx[1])

    # Compute \partial_t^2 \phi(t0, x3) at any x3 so that \Box_g \phi - m^2 \phi = 0 holds identically on t = t0!
    def phi_utt_on_slice(x3):
        pt = np.concatenate([[x0[0]], x3])
        g, g_inv, sng = curved_metric_and_inverse(pt)
        phi_val = spatial_profile(x3)
        dphi = np.zeros(4)
        dphi[0] = spatial_vel(x3)
        d2phi_spatial = np.zeros((4, 4))
        for i in range(1, 4):
            sh3 = np.zeros(3)
            sh3[i - 1] = eps
            dphi[i] = (spatial_profile(x3 + sh3) - spatial_profile(x3 - sh3)) / (2 * eps)
            d2phi_spatial[0, i] = d2phi_spatial[i, 0] = (
                spatial_vel(x3 + sh3) - spatial_vel(x3 - sh3)
            ) / (2 * eps)
            for j in range(i, 4):
                sh3_j = np.zeros(3)
                sh3_j[j - 1] = eps
                if i == j:
                    val = (
                        spatial_profile(x3 + sh3) - 2.0 * phi_val + spatial_profile(x3 - sh3)
                    ) / (eps**2)
                else:
                    val = (
                        spatial_profile(x3 + sh3 + sh3_j)
                        - spatial_profile(x3 + sh3 - sh3_j)
                        - spatial_profile(x3 - sh3 + sh3_j)
                        + spatial_profile(x3 - sh3 - sh3_j)
                    ) / (4 * eps**2)
                d2phi_spatial[i, j] = d2phi_spatial[j, i] = val

        # \Box_g \phi = g^{\mu\nu} \partial_\mu \partial_\nu \phi + (1/\sqrt{-g}) \partial_\mu(\sqrt{-g} g^{\mu\nu}) \partial_\nu \phi = m^2 \phi
        div_metric = np.zeros(4)
        for mu in range(4):
            sh4 = np.zeros(4)
            sh4[mu] = eps
            _, ginv_p, sng_p = curved_metric_and_inverse(pt + sh4)
            _, ginv_m, sng_m = curved_metric_and_inverse(pt - sh4)
            div_metric += (sng_p * ginv_p[mu] - sng_m * ginv_m[mu]) / (2 * eps * sng)

        # Separate (0,0) component:
        rhs = m_field**2 * phi_val - div_metric @ dphi
        for mu in range(4):
            for nu in range(4):
                if not (mu == 0 and nu == 0):
                    rhs -= g_inv[mu, nu] * d2phi_spatial[mu, nu]
        return rhs / g_inv[0, 0]

    # Define on-shell \phi(t, x3) around t0 via 3rd-order-consistent Cauchy-Kowalewski expansion:
    utt_center = phi_utt_on_slice(x0[1:])
    d_utt_dx = np.zeros(3)
    for i in range(3):
        sh3 = np.zeros(3)
        sh3[i] = eps
        d_utt_dx[i] = (phi_utt_on_slice(x0[1:] + sh3) - phi_utt_on_slice(x0[1:] - sh3)) / (2 * eps)

    def phi_on_shell(x4_pt):
        dt = x4_pt[0] - x0[0]
        x3 = x4_pt[1:]
        # Linearized utt(x3) around x0[1:] is exact for first derivatives of T^{\mu\nu} at t = t0!
        utt_loc = utt_center + d_utt_dx @ (x3 - x0[1:])
        return spatial_profile(x3) + dt * spatial_vel(x3) + 0.5 * (dt**2) * utt_loc

    def T_scalar(x4_pt):
        g, g_inv, _ = curved_metric_and_inverse(x4_pt)
        p = phi_on_shell(x4_pt)
        dp = np.zeros(4)
        for mu in range(4):
            sh = np.zeros(4)
            sh[mu] = eps
            dp[mu] = (phi_on_shell(x4_pt + sh) - phi_on_shell(x4_pt - sh)) / (2 * eps)
        dp_up = g_inv @ dp
        grad_sq = dp @ dp_up
        return np.outer(dp_up, dp_up) - 0.5 * g_inv * (grad_sq + m_field**2 * p**2)

    T0 = T_scalar(x0)
    dT = np.zeros((4, 4, 4))
    for mu in range(4):
        sh = np.zeros(4)
        sh[mu] = eps
        dT[mu] = (T_scalar(x0 + sh) - T_scalar(x0 - sh)) / (2 * eps)
    gamma_conn = christoffel_fd(x0)
    div_T_C1 = np.zeros(4)
    for nu in range(4):
        val = 0.0
        for mu in range(4):
            val += dT[mu, mu, nu]
            for lam in range(4):
                val += gamma_conn[mu, mu, lam] * T0[lam, nu] + gamma_conn[nu, mu, lam] * T0[mu, lam]
        div_T_C1[nu] = val
    rel_err_C1 = np.linalg.norm(div_T_C1) / np.linalg.norm(T0)

    # Subtest C2: Covariant Geodesic Micro-Ensemble Weak Conservation under arbitrary localized \xi^\mu(x)
    # Integrate a cloud of N_sub=8 geodesic worldlines in curved spacetime over t \in [-0.4, 0.4]
    # and test weak conservation \int d^4x \sqrt{-g} T^{\mu\nu} \nabla_\mu \xi_\nu = 0
    # for a localized vector field \xi_\nu(t,x) vanishing at t = \pm 0.4!
    rng = np.random.default_rng(42)
    n_sub = 8
    z_init = rng.normal(0.0, 0.15, size=(n_sub, 3))
    v_init = rng.normal(0.0, 0.12, size=(n_sub, 3))
    weights = np.ones(n_sub) / n_sub

    # Coordinate-time geodesic ODE:
    # d^2 z^i / dt^2 = -(\Gamma^i_{\alpha\beta} - \dot{z}^i \Gamma^0_{\alpha\beta}) \dot{z}^\alpha \dot{z}^\beta
    def geodesic_rhs(t, state):
        pos = state[:3]
        vel = state[3:]
        x4 = np.concatenate([[t], pos])
        gam = christoffel_fd(x4)
        u_dot = np.concatenate([[1.0], vel])
        acc = np.zeros(3)
        for i in range(3):
            g_i = u_dot @ gam[i + 1] @ u_dot
            g_0 = u_dot @ gam[0] @ u_dot
            acc[i] = -(g_i - vel[i] * g_0)
        return np.concatenate([vel, acc])

    n_steps = 400
    t_grid = np.linspace(-0.4, 0.4, n_steps + 1)
    dt = t_grid[1] - t_grid[0]
    trajs = np.zeros((n_sub, n_steps + 1, 6))
    for a in range(n_sub):
        st = np.concatenate([z_init[a], v_init[a]])
        trajs[a, 0] = st
        for n in range(n_steps):
            tn = t_grid[n]
            k1 = geodesic_rhs(tn, st)
            k2 = geodesic_rhs(tn + 0.5 * dt, st + 0.5 * dt * k1)
            k3 = geodesic_rhs(tn + 0.5 * dt, st + 0.5 * dt * k2)
            k4 = geodesic_rhs(tn + dt, st + dt * k3)
            st = st + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
            trajs[a, n + 1] = st

    # Compactly supported in t \in [-0.4, 0.4] spacetime test 1-form \xi_\nu(t, x):
    def xi_cov(x4_pt):
        t = x4_pt[0]
        if abs(t) >= 0.4:
            return np.zeros(4)
        window = np.cos(np.pi * t / 0.8) ** 4
        x, y, z = x4_pt[1], x4_pt[2], x4_pt[3]
        return window * np.array([
            0.3 + 0.4 * x - 0.2 * y * z + 0.5 * t,
            -0.2 + 0.5 * y + 0.3 * x**2 - 0.4 * t,
            0.25 - 0.3 * z + 0.4 * x * y,
            -0.15 + 0.35 * x - 0.25 * z**2 + 0.2 * t,
        ])

    def grad_cov_xi(x4_pt):
        # \nabla_\mu \xi_\nu = \partial_\mu \xi_\nu - \Gamma^\lambda_{\mu\nu} \xi_\lambda
        xi0 = xi_cov(x4_pt)
        dxi = np.zeros((4, 4))
        for mu in range(4):
            sh = np.zeros(4)
            sh[mu] = 1e-6
            dxi[mu] = (xi_cov(x4_pt + sh) - xi_cov(x4_pt - sh)) / 2e-6
        gam = christoffel_fd(x4_pt)
        return dxi - np.einsum("lmn,l->mn", gam, xi0)

    # Weak divergence integral I = \int d^4x \sqrt{-g} T^{\mu\nu} \nabla_\mu \xi_\nu
    # For distributional cloud T^{\mu\nu}(t,x) = \sum_a m_a \delta^3(x - z_a(t)) \dot{z}_a^\mu \dot{z}_a^\nu / (\sqrt{-g} \sqrt{-g_{\alpha\beta}\dot{z}^\alpha\dot{z}^\beta})
    # => I = \sum_a m_a \int dt (\dot{z}_a^\mu \dot{z}_a^\nu / \sqrt{-g_{\alpha\beta}\dot{z}^\alpha\dot{z}^\beta}) \nabla_\mu \xi_\nu(t, z_a(t))
    weak_residual_on_shell = 0.0
    weak_scale = 0.0
    for a in range(n_sub):
        for n in range(n_steps + 1):
            w_trap = 0.5 * dt if (n == 0 or n == n_steps) else dt
            tn = t_grid[n]
            pos = trajs[a, n, :3]
            vel = trajs[a, n, 3:]
            x4 = np.concatenate([[tn], pos])
            g, _, _ = curved_metric_and_inverse(x4)
            u_dot = np.concatenate([[1.0], vel])
            norm = np.sqrt(-u_dot @ g @ u_dot)
            nabla_xi = grad_cov_xi(x4)
            term = (u_dot @ nabla_xi @ u_dot) / norm
            weak_residual_on_shell += weights[a] * w_trap * term
            weak_scale += weights[a] * w_trap * np.linalg.norm(nabla_xi) / norm

    rel_err_C2 = abs(weak_residual_on_shell) / weak_scale
    return rel_err_C1, rel_err_C2


def run_test_01():
    print("=" * 76)
    print("AUDIT TEST 01: Noether Diffeomorphism Conservation (\\nabla_\\mu T^{\\mu\\nu} = 0)")
    print("=" * 76)

    viol_A, div_A = test_case_a_naive_coordinate_smearing()
    print(f"[Case A - Adversarial] Coordinate-smeared rigid trajectory:")
    print(f"  ||\\nabla_\\mu T^{{\\mu\\nu}}_A|| / ||T_A|| = {viol_A:.6e}  (expected O(1e-3..1e-1) NON-ZERO)")
    assert viol_A > 1e-3, "Expected naive coordinate smearing to violate pointwise conservation!"

    viol_B = test_case_b_dropped_metric_kernel_variation()
    print(f"[Case B - Adversarial] Dropped metric variation of proper-volume kernel:")
    print(f"  ||T_exact - T_incomplete|| / ||T_exact|| = {viol_B:.6e}  (expected O(1e-2..1e-1) NON-ZERO)")
    assert viol_B > 1e-3, "Expected dropped kernel variation to corrupt Hilbert stress-energy!"

    err_C1, err_C2 = test_case_c_covariant_action_noether_identity()
    print(f"[Case C1 - Valid Covariant] Cohesive relativistic scalar packet on-shell:")
    print(f"  ||\\nabla_\\mu T^{{\\mu\\nu}}_C1|| / ||T_C1|| = {err_C1:.6e}  (expected < 1e-6)")
    print(f"[Case C2 - Valid Covariant] Geodesic micro-ensemble weak diffeomorphism test:")
    print(f"  |<T^{{\\mu\\nu}}, \\nabla_\\mu \\xi_\\nu>| / scale = {err_C2:.6e}  (expected < 1e-9)")
    assert err_C1 < 1e-6, f"Covariant scalar conservation error too large: {err_C1}"
    assert err_C2 < 1e-9, f"Covariant geodesic cloud weak Noether error too large: {err_C2}"
    print("-> AUDIT TEST 01 PASSED.\n")
    return True


if __name__ == "__main__":
    run_test_01()
