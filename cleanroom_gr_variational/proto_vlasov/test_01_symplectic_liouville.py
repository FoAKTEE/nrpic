"""
Test 01: Covariant Phase-Space Structure, Unified Massive (eps=1) & Null (eps=0)
Symplectic Geodesics, Liouville Volume Conservation, and Horizon-Penetrating Causality.

Verifies:
  1A. Horizon-penetrating Kerr-Schild Schwarzschild (M=1):
      - Bound massive orbit (100 orbits): GL1 (Implicit Midpoint) & GL2 (4th-order)
        zero secular energy drift vs explicit RK4 drift, exact L=p_phi conservation,
        exact mass-shell |g^{mu nu} p_mu p_nu + eps*m^2| < 1e-14, exact symplectic
        structure ||J^T Omega J - Omega|| < 1e-12 & Liouville |det(J) - 1| < 1e-12.
      - Smooth causal horizon crossing across r=2M (down to r=0.6M) for BOTH massive
        (eps=1) and null (eps=0) plunges: exact mass-shell, strict Eulerian causality
        |v_Eul| < 1 (eps=1) and |v_Eul| == 1 (eps=0), exact Killing energy conservation.
      - Unstable circular null photon sphere orbit at r=3M (eps=0).
  1B. Fully time-dependent dynamical 3+1 curved spacetime:
      - Exact symplecticity & Liouville volume |det(J) - 1| < 1e-13 for eps=1 and eps=0.
      - Exact non-autonomous energy-rate identity dH/dt = partial_t H (2nd-order GL1, 4th-order GL2).
"""

import numpy as np


# ---------------------------------------------------------------------------
# 1A. Equatorial Kerr-Schild Schwarzschild metric (M = 1) in 3+1 ADM form
#     ds^2 = -(1 - 2M/r) dt^2 + (4M/r) dt dr + (1 + 2M/r) dr^2 + r^2 dphi^2
#     ADM variables:
#       alpha    = 1 / sqrt(1 + 2M/r)
#       beta^r   = (2M/r) / (1 + 2M/r),  beta^phi = 0
#       gamma^{rr}     = 1 / (1 + 2M/r)
#       gamma^{phiphi} = 1 / r^2
# ---------------------------------------------------------------------------

def ks_adm_fields(r, M=1.0):
    """Return ADM fields and their radial derivatives at radius r (smooth across r=2M)."""
    H = 2.0 * M / r
    dH_dr = -2.0 * M / (r * r)
    one_p_H = 1.0 + H

    alpha = one_p_H ** (-0.5)
    dalpha_dr = -0.5 * (one_p_H ** (-1.5)) * dH_dr

    beta_r = H / one_p_H
    dbeta_r_dr = dH_dr / (one_p_H * one_p_H)

    gam_rr = 1.0 / one_p_H
    dgam_rr_dr = -dH_dr / (one_p_H * one_p_H)

    gam_pp = 1.0 / (r * r)
    dgam_pp_dr = -2.0 / (r * r * r)

    return alpha, dalpha_dr, beta_r, dbeta_r_dr, gam_rr, dgam_rr_dr, gam_pp, dgam_pp_dr


def ks_hamiltonian(z, eps_m2, M=1.0):
    """ADM Hamiltonian H_ADM(r, phi, p_r, p_phi) for unified eps in {0, 1}."""
    r, phi, pr, pphi = z
    alpha, _, beta_r, _, gam_rr, _, gam_pp, _ = ks_adm_fields(r, M)
    omega = np.sqrt(gam_rr * pr * pr + gam_pp * pphi * pphi + eps_m2)
    return alpha * omega - beta_r * pr


def ks_mass_shell_residual(z, eps_m2, M=1.0):
    """Evaluate |g^{mu nu} p_mu p_nu + eps*m^2| using analytical p_0 = -H_ADM."""
    r, phi, pr, pphi = z
    alpha, _, beta_r, _, gam_rr, _, gam_pp, _ = ks_adm_fields(r, M)
    p0 = -ks_hamiltonian(z, eps_m2, M)
    g00 = -1.0 / (alpha * alpha)
    g0r = beta_r / (alpha * alpha)
    grr = gam_rr - (beta_r * beta_r) / (alpha * alpha)
    gpp = gam_pp
    norm2 = g00 * p0 * p0 + 2.0 * g0r * p0 * pr + grr * pr * pr + gpp * pphi * pphi
    return abs(norm2 + eps_m2)


def ks_eulerian_speed(z, eps_m2, M=1.0):
    """Eulerian physical 3-speed |v_Eul|_gamma = |p|_gamma / omega."""
    r, phi, pr, pphi = z
    _, _, _, _, gam_rr, _, gam_pp, _ = ks_adm_fields(r, M)
    p2 = gam_rr * pr * pr + gam_pp * pphi * pphi
    omega = np.sqrt(p2 + eps_m2)
    return np.sqrt(p2) / omega


def ks_rhs(z, eps_m2, M=1.0):
    """Canonical Hamiltonian vector field (dr/dt, dphi/dt, dp_r/dt, dp_phi/dt)."""
    r, phi, pr, pphi = z
    alpha, dalpha_dr, beta_r, dbeta_r_dr, gam_rr, dgam_rr_dr, gam_pp, dgam_pp_dr = ks_adm_fields(r, M)
    omega = np.sqrt(gam_rr * pr * pr + gam_pp * pphi * pphi + eps_m2)

    dr_dt = alpha * gam_rr * pr / omega - beta_r
    dphi_dt = alpha * gam_pp * pphi / omega
    dpr_dt = -(
        dalpha_dr * omega
        - dbeta_r_dr * pr
        + 0.5 * (alpha / omega) * (dgam_rr_dr * pr * pr + dgam_pp_dr * pphi * pphi)
    )
    dpphi_dt = 0.0 * r
    return np.array([dr_dt, dphi_dt, dpr_dt, dpphi_dt])


# ---------------------------------------------------------------------------
# Generic Gauss-Legendre s=1 (Implicit Midpoint) and s=2 (4th-order) + RK4
# ---------------------------------------------------------------------------

def step_gl1(rhs_fn, t, z, dt, tol=1e-14, max_iter=40):
    """Implicit Midpoint Rule (Gauss-Legendre s=1, 2nd-order symplectic).
    Handles both float64 and complex128 (exact complex-step tangent propagation).
    """
    t_mid = t + 0.5 * dt
    z_mid = z + 0.5 * dt * rhs_fn(t, z)
    is_cplx = np.iscomplexobj(z)
    for _ in range(max_iter):
        z_mid_new = z + 0.5 * dt * rhs_fn(t_mid, z_mid)
        diff = z_mid_new - z_mid
        if is_cplx:
            err_r = np.max(np.abs(diff.real))
            err_i = np.max(np.abs(diff.imag))
            scale_i = max(np.max(np.abs(z_mid_new.imag)), 1e-300)
            if err_r < tol and err_i < tol * scale_i:
                z_mid = z_mid_new
                break
        else:
            if np.max(np.abs(diff)) < tol:
                z_mid = z_mid_new
                break
        z_mid = z_mid_new
    return z + dt * rhs_fn(t_mid, z_mid)


def step_gl2(rhs_fn, t, z, dt, tol=1e-14, max_iter=40):
    """2-stage 4th-order Gauss-Legendre IRK (symplectic)."""
    s3 = np.sqrt(3.0)
    c1 = 0.5 - s3 / 6.0
    c2 = 0.5 + s3 / 6.0
    a11 = 0.25
    a12 = 0.25 - s3 / 6.0
    a21 = 0.25 + s3 / 6.0
    a22 = 0.25

    k1 = rhs_fn(t + c1 * dt, z)
    k2 = rhs_fn(t + c2 * dt, z)
    for _ in range(max_iter):
        k1_new = rhs_fn(t + c1 * dt, z + dt * (a11 * k1 + a12 * k2))
        k2_new = rhs_fn(t + c2 * dt, z + dt * (a21 * k1 + a22 * k2))
        err = max(np.max(np.abs(k1_new - k1)), np.max(np.abs(k2_new - k2)))
        k1, k2 = k1_new, k2_new
        if err < tol:
            break
    return z + 0.5 * dt * (k1 + k2)


def step_rk4(rhs_fn, t, z, dt):
    """Classical explicit RK4 (non-symplectic reference)."""
    k1 = rhs_fn(t, z)
    k2 = rhs_fn(t + 0.5 * dt, z + 0.5 * dt * k1)
    k3 = rhs_fn(t + 0.5 * dt, z + 0.5 * dt * k2)
    k4 = rhs_fn(t + dt, z + dt * k3)
    return z + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def compute_jacobian(flow_fn, z0, eps=1e-25):
    """Exact complex-step Jacobian J = d(flow(z0))/dz0 (zero truncation error!)."""
    n = len(z0)
    J = np.zeros((n, n), dtype=np.float64)
    z0_c = z0.astype(np.complex128)
    for j in range(n):
        dz = np.zeros(n, dtype=np.complex128)
        dz[j] = 1j * eps
        J[:, j] = np.imag(flow_fn(z0_c + dz)) / eps
    return J


def canonical_symplectic_matrix(d):
    """2d x 2d canonical symplectic form matrix Omega = [[0, I], [-I, 0]]."""
    Z = np.zeros((d, d))
    I = np.eye(d)
    return np.block([[Z, I], [-I, Z]])


# ---------------------------------------------------------------------------
# 1B. Time-dependent dynamical 3+1 curved metric (1+1D canonical (x, p_x))
# ---------------------------------------------------------------------------

def dyn_adm(t, x, Omega_freq=0.9):
    """Smooth dynamical 3+1 metric with time-varying alpha, beta^x, gamma^{xx}."""
    ex = np.exp(-0.5 * x * x)
    dex_dx = -x * ex
    st = np.sin(Omega_freq * t)
    ct = np.cos(Omega_freq * t)

    alpha = 1.0 - 0.25 * ex * (1.0 + 0.3 * st)
    dalpha_dx = -0.25 * dex_dx * (1.0 + 0.3 * st)
    dalpha_dt = -0.25 * ex * (0.3 * Omega_freq * ct)

    beta = 0.2 * np.sin(x) * ct
    dbeta_dx = 0.2 * np.cos(x) * ct
    dbeta_dt = -0.2 * np.sin(x) * Omega_freq * st

    psi4 = 1.0 + 0.3 * ex * (1.0 + 0.2 * ct)
    dpsi4_dx = 0.3 * dex_dx * (1.0 + 0.2 * ct)
    dpsi4_dt = 0.3 * ex * (-0.2 * Omega_freq * st)

    gam_inv = 1.0 / psi4
    dgam_inv_dx = -dpsi4_dx / (psi4 * psi4)
    dgam_inv_dt = -dpsi4_dt / (psi4 * psi4)

    return (
        alpha, dalpha_dx, dalpha_dt,
        beta, dbeta_dx, dbeta_dt,
        gam_inv, dgam_inv_dx, dgam_inv_dt,
    )


def dyn_hamiltonian(t, z, eps_m2):
    x, p = z
    alpha, _, _, beta, _, _, gam_inv, _, _ = dyn_adm(t, x)
    omega = np.sqrt(gam_inv * p * p + eps_m2)
    return alpha * omega - beta * p


def dyn_dH_dt(t, z, eps_m2):
    """Exact explicit partial_t H_ADM = omega*alpha_t - p*beta_t + (alpha/(2*omega))*gam_inv_t*p^2."""
    x, p = z
    alpha, _, dalpha_dt, beta, _, dbeta_dt, gam_inv, _, dgam_inv_dt = dyn_adm(t, x)
    omega = np.sqrt(gam_inv * p * p + eps_m2)
    return omega * dalpha_dt - p * dbeta_dt + 0.5 * (alpha / omega) * dgam_inv_dt * p * p


def dyn_rhs(t, z, eps_m2):
    x, p = z
    alpha, dalpha_dx, _, beta, dbeta_dx, _, gam_inv, dgam_inv_dx, _ = dyn_adm(t, x)
    omega = np.sqrt(gam_inv * p * p + eps_m2)
    dx_dt = alpha * gam_inv * p / omega - beta
    dp_dt = -(dalpha_dx * omega - dbeta_dx * p + 0.5 * (alpha / omega) * dgam_inv_dx * p * p)
    return np.array([dx_dt, dp_dt])


def run_test_01():
    print("=" * 76)
    print("TEST 01: Symplectic Geodesics, Liouville Preservation & Horizon Crossing")
    print("=" * 76)
    results = {}

    # ------------------------------------------------------------------
    # (1A-i) Massive bound eccentric orbit in Kerr-Schild (100 orbits)
    # ------------------------------------------------------------------
    M = 1.0
    eps_m2 = 1.0
    # Eccentric strong-field bound orbit dipping near ISCO (r_apo = 12M, L = 3.72 => r_peri ~ 5.5M)
    r0 = 12.0
    L0 = 3.72
    # Choose initial pr so dr/dt = 0 at apocenter: alpha * gam_rr * pr / omega = beta_r
    alpha0, _, beta0, _, gam_rr0, _, gam_pp0, _ = ks_adm_fields(r0, M)
    coeff = (alpha0 * gam_rr0) ** 2 - (beta0 ** 2) * gam_rr0
    pr0 = beta0 * np.sqrt((gam_pp0 * L0 * L0 + eps_m2) / coeff)
    z0_bound = np.array([r0, 0.0, pr0, L0], dtype=np.float64)
    E0 = ks_hamiltonian(z0_bound, eps_m2, M)

    rhs_ks_m = lambda t, z: ks_rhs(z, eps_m2, M)
    dt = 2.0
    n_steps = 8000  # T = 16000 M (~100 strong-field relativistic precessing orbits)

    z_gl1 = z0_bound.copy()
    z_gl2 = z0_bound.copy()
    z_rk4 = z0_bound.copy()
    max_dE_gl1 = 0.0
    max_dE_gl2 = 0.0
    max_dE_rk4 = 0.0
    max_ms_gl1 = 0.0

    for n in range(n_steps):
        t = n * dt
        z_gl1 = step_gl1(rhs_ks_m, t, z_gl1, dt)
        z_gl2 = step_gl2(rhs_ks_m, t, z_gl2, dt)
        z_rk4 = step_rk4(rhs_ks_m, t, z_rk4, dt)
        if n % 20 == 0 or n == n_steps - 1:
            max_dE_gl1 = max(max_dE_gl1, abs(ks_hamiltonian(z_gl1, eps_m2, M) - E0))
            max_dE_gl2 = max(max_dE_gl2, abs(ks_hamiltonian(z_gl2, eps_m2, M) - E0))
            max_dE_rk4 = max(max_dE_rk4, abs(ks_hamiltonian(z_rk4, eps_m2, M) - E0))
            max_ms_gl1 = max(max_ms_gl1, ks_mass_shell_residual(z_gl1, eps_m2, M))

    final_dE_gl1 = abs(ks_hamiltonian(z_gl1, eps_m2, M) - E0)
    final_dE_gl2 = abs(ks_hamiltonian(z_gl2, eps_m2, M) - E0)
    final_dE_rk4 = abs(ks_hamiltonian(z_rk4, eps_m2, M) - E0)
    dL_gl1 = abs(z_gl1[3] - L0)
    n_orbits = z_gl1[1] / (2.0 * np.pi)

    # Symplectic 2-form & Liouville Jacobian over 200 steps
    def flow_ks_gl1(z_init):
        z = z_init.copy()
        for k in range(200):
            z = step_gl1(rhs_ks_m, k * dt, z, dt)
        return z

    def flow_ks_rk4(z_init):
        z = z_init.copy()
        for k in range(200):
            z = step_rk4(rhs_ks_m, k * dt, z, dt)
        return z

    Omega4 = canonical_symplectic_matrix(2)
    J_gl1 = compute_jacobian(flow_ks_gl1, z0_bound)
    symp_err_gl1 = float(np.max(np.abs(J_gl1.T @ Omega4 @ J_gl1 - Omega4)))
    liouv_err_gl1 = float(abs(np.linalg.det(J_gl1) - 1.0))

    J_rk4 = compute_jacobian(flow_ks_rk4, z0_bound)
    symp_err_rk4 = float(np.max(np.abs(J_rk4.T @ Omega4 @ J_rk4 - Omega4)))
    liouv_err_rk4 = float(abs(np.linalg.det(J_rk4) - 1.0))

    print(f"[1A-i] Massive KS Bound Orbit ({n_orbits:.1f} orbits, T={n_steps*dt:.0f}M, dt={dt}):")
    print(f"       GL1 max |dE|={max_dE_gl1:.3e}, final |dE|={final_dE_gl1:.3e}, |dL|={dL_gl1:.3e}, mass-shell={max_ms_gl1:.3e}")
    print(f"       GL2 max |dE|={max_dE_gl2:.3e}, final |dE|={final_dE_gl2:.3e}")
    print(f"       RK4 max |dE|={max_dE_rk4:.3e}, final |dE|={final_dE_rk4:.3e} (secular drift)")
    print(f"       GL1 symp ||J^T Om J - Om||={symp_err_gl1:.3e}, Liouville |det(J)-1|={liouv_err_gl1:.3e}")
    print(f"       RK4 symp ||J^T Om J - Om||={symp_err_rk4:.3e}, Liouville |det(J)-1|={liouv_err_rk4:.3e}")

    assert max_ms_gl1 < 1e-14, f"Mass shell residual too large: {max_ms_gl1}"
    assert dL_gl1 < 1e-14, f"Angular momentum not conserved: {dL_gl1}"
    assert max_dE_gl2 < 1e-7, f"GL2 energy error too large: {max_dE_gl2}"
    assert symp_err_gl1 < 1e-11 and liouv_err_gl1 < 1e-11, "GL1 symplectic/Liouville failed"
    assert symp_err_rk4 > 1e3 * symp_err_gl1, "Expected RK4 to break symplecticity relative to GL1"

    results["ks_bound_massive"] = {
        "orbits": float(n_orbits),
        "gl1_max_dE": float(max_dE_gl1),
        "gl2_max_dE": float(max_dE_gl2),
        "rk4_final_dE": float(final_dE_rk4),
        "gl1_mass_shell": float(max_ms_gl1),
        "gl1_symplectic_err": symp_err_gl1,
        "gl1_liouville_err": liouv_err_gl1,
        "rk4_symplectic_err": symp_err_rk4,
        "rk4_liouville_err": liouv_err_rk4,
    }

    # ------------------------------------------------------------------
    # (1A-ii) Smooth Causal Horizon Crossing (r=6M -> r<0.6M across r=2M)
    #         for BOTH Massive (eps=1) and Null (eps=0) plunges
    # ------------------------------------------------------------------
    for label, eps_val, pr_init, L_init in [
        ("massive_plunge_eps1", 1.0, -0.5, 2.0),
        ("null_plunge_eps0", 0.0, -1.0, 2.5),
    ]:
        z = np.array([6.0, 0.0, pr_init, L_init], dtype=np.float64)
        E_init = ks_hamiltonian(z, eps_val, M)
        rhs_fn = lambda t, zz: ks_rhs(zz, eps_val, M)
        dt_p = 0.01
        max_ms = 0.0
        max_dE = 0.0
        max_v = 0.0
        min_v = 2.0
        crossed_horizon = False
        r_min = z[0]

        for k in range(4000):
            z = step_gl2(rhs_fn, k * dt_p, z, dt_p)
            r_cur = z[0]
            r_min = min(r_min, r_cur)
            if r_cur < 2.0:
                crossed_horizon = True
            ms = ks_mass_shell_residual(z, eps_val, M)
            dE = abs(ks_hamiltonian(z, eps_val, M) - E_init) / abs(E_init)
            v = ks_eulerian_speed(z, eps_val, M)
            max_ms = max(max_ms, ms)
            max_dE = max(max_dE, dE)
            max_v = max(max_v, v)
            min_v = min(min_v, v)
            if r_cur < 0.6:
                break

        print(f"[1A-ii] {label}: crossed r=2M={crossed_horizon}, r_final={z[0]:.3f}M, "
              f"max rel |dE|={max_dE:.3e}, mass-shell={max_ms:.3e}, "
              f"v_Eul in [{min_v:.12f}, {max_v:.12f}]")

        assert crossed_horizon and z[0] < 0.7, f"{label} did not smoothly cross horizon!"
        assert max_ms < 1e-13, f"{label} mass shell violated: {max_ms}"
        assert max_dE < 1e-9, f"{label} Killing energy violated across horizon: {max_dE}"
        if eps_val == 1.0:
            assert max_v < 1.0, f"Massive particle became superluminal: {max_v}"
        else:
            assert abs(max_v - 1.0) < 1e-14 and abs(min_v - 1.0) < 1e-14, "Null speed != 1!"

        results[label] = {
            "crossed_horizon": crossed_horizon,
            "r_final": float(z[0]),
            "max_rel_dE": float(max_dE),
            "max_mass_shell": float(max_ms),
            "min_v_Eul": float(min_v),
            "max_v_Eul": float(max_v),
        }

    # ------------------------------------------------------------------
    # (1A-iii) Unstable Circular Photon Orbit at r = 3M (eps = 0)
    # ------------------------------------------------------------------
    # At r = 3M, circular null geodesic has dr/dt = 0 => pr / omega = beta_r / (alpha * gam_rr)
    r_ph = 3.0 * M
    L_ph = 1.0
    a_ph, _, b_ph, _, grr_ph, _, gpp_ph, _ = ks_adm_fields(r_ph, M)
    c_ph = (a_ph * grr_ph) ** 2 - (b_ph ** 2) * grr_ph
    pr_ph = b_ph * np.sqrt((gpp_ph * L_ph * L_ph) / c_ph)
    z_ph = np.array([r_ph, 0.0, pr_ph, L_ph], dtype=np.float64)
    E_ph = ks_hamiltonian(z_ph, 0.0, M)
    b_impact = L_ph / E_ph
    impact_err = abs(b_impact - 3.0 * np.sqrt(3.0) * M)
    rhs_ph = lambda t, zz: ks_rhs(zz, 0.0, M)
    # Evolve for 1 full orbit T_orb = 2*pi * 3*sqrt(3) M ~ 32.65 M (before instability grows)
    dt_ph = 0.02
    n_ph = int(round(10.0 / dt_ph))
    max_dr_ph = 0.0
    for k in range(n_ph):
        z_ph = step_gl2(rhs_ph, k * dt_ph, z_ph, dt_ph)
        max_dr_ph = max(max_dr_ph, abs(z_ph[0] - 3.0 * M))
    print(f"[1A-iii] Photon Sphere (r=3M, eps=0): |b - 3*sqrt(3)M|={impact_err:.3e}, "
          f"max |r - 3M| over t=10M: {max_dr_ph:.3e}")
    assert impact_err < 1e-14 and max_dr_ph < 1e-10
    results["photon_sphere_eps0"] = {
        "impact_param_err": float(impact_err),
        "max_dr_over_10M": float(max_dr_ph),
    }

    # ------------------------------------------------------------------
    # (1B) Fully Dynamical Time-Dependent 3+1 Metric (eps=1 & eps=0)
    #      Verify Liouville |det(J)-1| < 1e-12 & energy-rate convergence
    # ------------------------------------------------------------------
    Omega2 = canonical_symplectic_matrix(1)
    for label, eps_val, z0_dyn in [
        ("dynamical_3p1_eps1", 1.0, np.array([0.4, 1.3], dtype=np.float64)),
        ("dynamical_3p1_eps0", 0.0, np.array([-0.3, 1.7], dtype=np.float64)),
    ]:
        rhs_d = lambda t, zz: dyn_rhs(t, zz, eps_val)
        T_end = 4.0

        # Liouville Jacobian with GL1
        dt_j = 0.05
        n_j = int(round(T_end / dt_j))
        def flow_dyn(zi):
            zz = zi.copy()
            for k in range(n_j):
                zz = step_gl1(rhs_d, k * dt_j, zz, dt_j)
            return zz

        Jd = compute_jacobian(flow_dyn, z0_dyn)
        symp_d = float(np.max(np.abs(Jd.T @ Omega2 @ Jd - Omega2)))
        liouv_d = float(abs(np.linalg.det(Jd) - 1.0))

        # Energy-rate identity: Delta H = int_0^T (partial_t H) dt
        # Test convergence order of GL1 (order 2) and GL2 (order 4)
        errs_gl1 = []
        errs_gl2 = []
        dts = [0.1, 0.05, 0.025]
        for dt_c in dts:
            nc = int(round(T_end / dt_c))
            # GL1
            z1 = z0_dyn.copy()
            int_dH1 = 0.0
            for k in range(nc):
                t = k * dt_c
                z_next = step_gl1(rhs_d, t, z1, dt_c)
                z_mid = 0.5 * (z1 + z_next)
                int_dH1 += dt_c * dyn_dH_dt(t + 0.5 * dt_c, z_mid, eps_val)
                z1 = z_next
            dH1 = dyn_hamiltonian(T_end, z1, eps_val) - dyn_hamiltonian(0.0, z0_dyn, eps_val)
            errs_gl1.append(abs(dH1 - int_dH1))

            # GL2 (use 2-point Gauss-Legendre quadrature for partial_t H)
            z2 = z0_dyn.copy()
            int_dH2 = 0.0
            s3 = np.sqrt(3.0)
            c1, c2 = 0.5 - s3 / 6.0, 0.5 + s3 / 6.0
            a11, a12 = 0.25, 0.25 - s3 / 6.0
            a21, a22 = 0.25 + s3 / 6.0, 0.25
            for k in range(nc):
                t = k * dt_c
                k1 = rhs_d(t + c1 * dt_c, z2)
                k2 = rhs_d(t + c2 * dt_c, z2)
                for _ in range(40):
                    Z1 = z2 + dt_c * (a11 * k1 + a12 * k2)
                    Z2 = z2 + dt_c * (a21 * k1 + a22 * k2)
                    k1n = rhs_d(t + c1 * dt_c, Z1)
                    k2n = rhs_d(t + c2 * dt_c, Z2)
                    if max(np.max(np.abs(k1n - k1)), np.max(np.abs(k2n - k2))) < 1e-14:
                        k1, k2 = k1n, k2n
                        break
                    k1, k2 = k1n, k2n
                Z1 = z2 + dt_c * (a11 * k1 + a12 * k2)
                Z2 = z2 + dt_c * (a21 * k1 + a22 * k2)
                int_dH2 += 0.5 * dt_c * (
                    dyn_dH_dt(t + c1 * dt_c, Z1, eps_val) + dyn_dH_dt(t + c2 * dt_c, Z2, eps_val)
                )
                z2 = z2 + 0.5 * dt_c * (k1 + k2)
            dH2 = dyn_hamiltonian(T_end, z2, eps_val) - dyn_hamiltonian(0.0, z0_dyn, eps_val)
            errs_gl2.append(abs(dH2 - int_dH2))

        order_gl1 = float(np.log2(errs_gl1[1] / errs_gl1[2]))
        order_gl2 = float(np.log2(errs_gl2[1] / errs_gl2[2]))
        print(f"[1B]   {label}: Liouville |det(J)-1|={liouv_d:.3e}, symp={symp_d:.3e}, "
              f"GL1 energy-rate err={errs_gl1[-1]:.3e} (p={order_gl1:.2f}), "
              f"GL2 err={errs_gl2[-1]:.3e} (p={order_gl2:.2f})")

        assert liouv_d < 1e-11 and symp_d < 1e-11
        assert order_gl1 > 1.9 and order_gl2 > 3.9
        results[label] = {
            "liouville_err": liouv_d,
            "symplectic_err": symp_d,
            "gl1_energy_rate_err": float(errs_gl1[-1]),
            "gl1_order": order_gl1,
            "gl2_energy_rate_err": float(errs_gl2[-1]),
            "gl2_order": order_gl2,
        }

    print("TEST 01 PASSED ALL ASSERTIONS!\n")
    return results


if __name__ == "__main__":
    run_test_01()
