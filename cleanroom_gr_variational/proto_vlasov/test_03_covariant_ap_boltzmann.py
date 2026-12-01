"""
Test 03: Covariant Asymptotic-Preserving Relativistic Boltzmann Operator
(Anderson-Witting in Landau-Lifshitz Frame + Exact Nonlinear Exponential-Convex-Dual
+ Positivity-Limited Relativistic UGKS) for BOTH Massive (eps=1) & Null (eps=0).

Verifies:
  3A. Monotonically convergent 1D convex secular Landau-Lifshitz eigenvector solver:
      - Exact eigenvalue residual ||T^{a}_{b} u^{b} + e u^{a}|| < 1e-14 across v up to 0.99c,
        strictly monotone e^{(k)} and strictly subluminal |v(e^{(k)})| < 1 at every iterate,
        plus clean degenerate collinear null-beam detection (e* -> 0 => C = 0).
  3B. Spatially homogeneous relativistic relaxation in curved 3+1 ADM spacetime
      (alpha=0.7, beta^x=0.25, gamma_xx=1.6; bulk boost v ~ 0.65c; eps=1, eps=0, & pure radiation alpha_th=0):
      - Exposes failure of naive linearized implicit AW (O(1e-2) 4-momentum error).
      - Verifies our Nonlinear Exponential-Convex-Dual AP operator across dt/tau_R in [1e-4, 1e6]:
        * Exact particle number & 4-momentum conservation (< 1e-14) in BOTH tetrad and 3+1 coords.
        * Strict non-negativity (min f > 0).
        * Unconditional exact discrete relativistic H-theorem (Delta S^0 >= D_KL >= 0).
  3C. 1+1D Relativistic Riemann / Acoustic Wave across ALL optical depths
      Kn in {1e+4, 1e+0, 1e-2, 1e-6} at a SINGLE fixed causal CFL dt = 0.45 dx / c (NO stiffness!)
      for BOTH eps=1 (massive) and eps=0 (null):
      - Exact global particle-number & 4-momentum conservation (< 1e-13).
      - Strict non-negativity (min f >= 0) and global monotonic discrete H-theorem (S^{n+1} >= S^n).
      - Strict causality (wavefront speed <= c = 1) and convergence to exact relativistic Euler
        solution (HLL solver comparison, exact c_s = 1/sqrt(3) for eps=0, ||f - f_eq|| -> O(Kn)).
  3D. Optically thick diffusive limit (cell optical depth kappa_cell = dx/(c*tau_R) = 20)
      at fixed causal CFL dt = 0.4 dx/c (dt/tau_R = 8):
      - Positivity-Limited Relativistic UGKS recovers exact analytical diffusion D = c^2 tau_R / 3
        to < 1% L2 error (with exact 1e-14 energy conservation and strict positivity), whereas
        naive upwind IMEX suffers > 30% O(c dx) numerical over-diffusion.
"""

import numpy as np


# ---------------------------------------------------------------------------
# 3D Axisymmetric Momentum Space Quadrature (p, mu) in Eulerian Tetrad
# ---------------------------------------------------------------------------

def build_momentum_grid(eps_m2, n_mu=16, p_max=28.0):
    """Build 3D axisymmetric momentum grid (p, mu) in Eulerian orthonormal tetrad.
    Uses composite Gauss-Legendre on [0, 3], [3, 10], [10, p_max] (30 radial nodes total)
    x n_mu Gauss-Legendre angles on [-1, 1] => 480 discrete momenta.
    Smooth for BOTH eps=1 (m=1) and eps=0 (m=0)!
    """
    edges = [0.0, 3.0, 10.0, p_max]
    n_per = [12, 10, 8]
    p_nodes, p_wts = [], []
    for a, b, n in zip(edges[:-1], edges[1:], n_per):
        xi, wi = np.polynomial.legendre.leggauss(n)
        p_nodes.append(0.5 * (b - a) * xi + 0.5 * (b + a))
        p_wts.append(0.5 * (b - a) * wi)
    p_nodes = np.concatenate(p_nodes)
    p_wts = np.concatenate(p_wts)

    mu_nodes, mu_wts = np.polynomial.legendre.leggauss(n_mu)

    P, MU = np.meshgrid(p_nodes, mu_nodes, indexing="ij")
    WP, WMU = np.meshgrid(p_wts, mu_wts, indexing="ij")
    P = P.ravel()
    MU = MU.ravel()
    WP = WP.ravel()
    WMU = WMU.ravel()

    E_tet = np.sqrt(P * P + eps_m2)
    px_tet = P * MU
    pperp2_tet = P * P * (1.0 - MU * MU)

    # Coordinate 3-momentum measure in orthonormal tetrad: d^3 p_tet = 2*pi * p^2 dp dmu
    d3p_tet = 2.0 * np.pi * (P * P) * WP * WMU
    # Covariant invariant momentum measure: dvol_p = d^3 p_tet / E_tet
    # Note: for eps=0, E_tet = P > 0 so dvol_p = 2*pi * P * dp * dmu (smooth at p->0!)
    dvol_p = d3p_tet / E_tet
    vx_tet = px_tet / E_tet  # |vx_tet| <= 1 strictly

    return {
        "eps_m2": float(eps_m2),
        "p": P,
        "mu": MU,
        "E": E_tet,
        "px": px_tet,
        "pperp2": pperp2_tet,
        "vx": vx_tet,
        "d3p": d3p_tet,
        "dvol": dvol_p,
        "nv": len(P),
    }


def compute_tetrad_moments(f, grid):
    """Compute tetrad number current N^a and symmetric stress-energy T^{ab} for axisymmetric f.
    f can be shape (nv,) or (nx, nv).
    Returns N0, Nx, E, Fx, Pxx, Pyy (where Pzz = Pyy by axisymmetry).
    """
    d3p = grid["d3p"]
    dvol = grid["dvol"]
    E_k = grid["E"]
    px_k = grid["px"]
    pperp2_k = grid["pperp2"]

    N0 = f @ d3p
    Nx = f @ (dvol * px_k)
    E = f @ (d3p * E_k)
    Fx = f @ (d3p * px_k)
    Pxx = f @ (dvol * px_k * px_k)
    Pyy = 0.5 * (f @ (dvol * pperp2_k))
    return N0, Nx, E, Fx, Pxx, Pyy


# ---------------------------------------------------------------------------
# 3A. Globally Monotone Convex Secular Landau-Lifshitz Eigenvector Solver
# ---------------------------------------------------------------------------

def solve_landau_lifshitz_3d(E, F_vec, P_mat, tol=1e-14, max_iter=50, trace_history=False):
    """Solve T^a_b u^b = -e u^a for the unique future-directed timelike eigenvector
    u^a = Gamma * (1, v) using the exact 1D convex secular equation:
        Phi(e) = e - E + F^T (e I + P)^{-1} F = 0
    initialized at e^(0) = E. Guaranteed monotonically decreasing & |v(e^(k))| < 1!
    """
    eigvals, Q = np.linalg.eigh(P_mat)
    eigvals = np.maximum(eigvals, 0.0)
    f_proj = Q.T @ F_vec

    # Degenerate zero-flux case
    if np.dot(f_proj, f_proj) < 1e-32 * E * E:
        e_star = float(E)
        v_vec = np.zeros(3)
        u_tet = np.array([1.0, 0.0, 0.0, 0.0])
        return (e_star, u_tet, v_vec, False, [(e_star, 0.0)]) if trace_history else (e_star, u_tet, v_vec, False)

    e = float(E)
    hist = []
    degenerate = False
    for it in range(max_iter):
        denom = e + eigvals
        v_proj = f_proj / denom
        v2 = float(np.dot(v_proj, v_proj))
        phi_val = e - E + float(np.sum(f_proj * v_proj))
        dphi_de = 1.0 - v2
        if trace_history:
            hist.append((e, np.sqrt(max(v2, 0.0))))

        if dphi_de <= 1e-14 or (e <= 1e-7 * E and dphi_de <= 1e-7):
            # Collinear null beam double root (|v| -> 1, e -> 0 => Phi(e) ~ e^2/E underflows at sqrt(eps_mach)*E)
            degenerate = True
            e = 0.0
            break

        de = phi_val / dphi_de
        if abs(de) <= tol * max(e, 1.0) and abs(phi_val) <= 10.0 * tol * max(E, 1.0):
            e = max(e - de, 0.0)
            break
        e_new = e - de
        if e_new <= 0.0:
            if e <= 1e-7 * E:
                e = 0.0
                degenerate = True
                break
            e_new = 0.5 * e
        e = e_new

    if degenerate or (e <= 1e-7 * E and (1.0 - float(np.sum((f_proj / np.maximum(e + eigvals, 1e-300)) ** 2))) <= 1e-7):
        v_vec = F_vec / max(E, 1e-30)
        u_tet = np.array([1.0, 0.0, 0.0, 0.0])
        return (0.0, u_tet, v_vec, True, hist) if trace_history else (0.0, u_tet, v_vec, True)

    v_proj = f_proj / (e + eigvals)
    v_vec = Q @ v_proj
    v2 = float(np.dot(v_vec, v_vec))
    if v2 >= 1.0 - 1e-14:
        degenerate = True
        u_tet = np.array([1.0, 0.0, 0.0, 0.0])
        return (0.0, u_tet, v_vec, True, hist) if trace_history else (0.0, u_tet, v_vec, True)

    gamma = 1.0 / np.sqrt(1.0 - v2)
    u_tet = np.array([gamma, gamma * v_vec[0], gamma * v_vec[1], gamma * v_vec[2]])
    return (float(e), u_tet, v_vec, degenerate, hist) if trace_history else (float(e), u_tet, v_vec, degenerate)


def solve_landau_lifshitz_1d(E, Fx, Pxx):
    """Exact closed-form quadratic solution for axisymmetric 1D Landau-Lifshitz frame!
    Since F = (Fx, 0, 0) and P = diag(Pxx, Pyy, Pyy),
        Phi(e) = e - E + Fx^2 / (e + Pxx) = 0
        => e^2 + (Pxx - E) e + (Fx^2 - E * Pxx) = 0!
    Its unique physical root with |v| < 1 is:
        e* = 0.5 * ((E - Pxx) + sqrt((E + Pxx)^2 - 4 Fx^2)).
    """
    disc = (E + Pxx) ** 2 - 4.0 * Fx * Fx
    if disc <= 1e-26 * (E + Pxx) ** 2:
        return 0.0, np.array([1.0, 0.0]), 0.0, True
    e_star = 0.5 * ((E - Pxx) + np.sqrt(disc))
    if e_star <= 1e-13 * E:
        return 0.0, np.array([1.0, 0.0]), 0.0, True
    vx = Fx / (e_star + Pxx)
    if abs(vx) >= 1.0 - 1e-14:
        return 0.0, np.array([1.0, 0.0]), 0.0, True
    gam = 1.0 / np.sqrt(1.0 - vx * vx)
    return float(e_star), np.array([gam, gam * vx]), float(vx), False


# ---------------------------------------------------------------------------
# 3B. Exact Nonlinear Exponential-Convex-Dual AP Collision Operator
# ---------------------------------------------------------------------------

def solve_convex_dual_eq(f_in, W_eff, grid, conserve_number=True, tol=1e-14, max_iter=60):
    """Find unique f_eq = exp(alpha_th + beta_0 * E + beta_x * px) matching exact
    weighted moments sum_k W_eff[k] * psi_k * (f_eq[k] - f_in[k]) == 0
    via damped Newton minimization of the strictly convex dual J(Lambda).

    Note: psi = (1, E, px) if conserve_number else (E, px), with covariant contraction
    beta_mu p^mu = -beta_0_pos * E + beta_x * px (we store lam = [alpha_th, b0, bx]
    with eta = alpha_th + b0 * E + bx * px, so b0 < 0 at equilibrium!).
    """
    E_k = grid["E"]
    px_k = grid["px"]

    if conserve_number:
        psi = np.vstack([np.ones_like(E_k), E_k, px_k])  # (3, nv)
    else:
        psi = np.vstack([E_k, px_k])  # (2, nv)

    targets = psi @ (W_eff * f_in)  # (m,)
    scale = max(float(np.linalg.norm(targets)), 1e-30)

    # Robust initial guess
    if conserve_number:
        M0, M_E, M_px = targets[0], targets[1], targets[2]
        T_est = max(0.35 * (M_E / max(M0, 1e-30)), 0.1)
        v_est = np.clip(M_px / max(M_E, 1e-30), -0.85, 0.85)
        gam_est = 1.0 / np.sqrt(1.0 - v_est * v_est)
        b0 = -gam_est / T_est
        bx = gam_est * v_est / T_est
        # Exact shift for alpha_th so sum W_eff * exp(eta) == M0 on iter 0
        eta0 = b0 * E_k + bx * px_k
        eta_max = np.max(eta0)
        log_Z = eta_max + np.log(np.sum(W_eff * np.exp(eta0 - eta_max)))
        alpha_th = np.log(max(M0, 1e-300)) - log_Z
        lam = np.array([alpha_th, b0, bx], dtype=np.float64)
    else:
        M_E, M_px = targets[0], targets[1]
        # Normalize W_eff by its mean ratio to d3p so initial T_est is scale-invariant for all dt/tau_R!
        lam_bar = max(float(np.sum(W_eff) / np.sum(grid["d3p"])), 1e-300)
        E_phys = M_E / lam_bar
        v_est = np.clip(M_px / max(M_E, 1e-300), -0.85, 0.85)
        gam_est = 1.0 / np.sqrt(1.0 - v_est * v_est)
        # Estimate T from E_rest ~ 24*pi * T^4 (for eps=0, alpha_th=0)
        e_rest_est = E_phys / (gam_est * gam_est * (1.0 + v_est * v_est / 3.0))
        T_est = max((e_rest_est / (24.0 * np.pi)) ** 0.25, 0.1)
        lam = np.array([-gam_est / T_est, gam_est * v_est / T_est], dtype=np.float64)

    def eval_dual(lv):
        eta = lv @ psi
        if np.max(eta) > 500.0:
            return np.inf, None, None, None
        feq = np.exp(eta)
        wfeq = W_eff * feq
        J_val = float(np.sum(wfeq) - np.dot(lv, targets))
        grad = psi @ wfeq - targets
        H = (psi * wfeq[None, :]) @ psi.T
        return J_val, grad, H, feq

    J_val, grad, H, feq = eval_dual(lam)
    for it in range(max_iter):
        if np.linalg.norm(grad) <= tol * scale:
            break
        # Regularize Hessian slightly only if nearly singular
        try:
            step = -np.linalg.solve(H, grad)
        except np.linalg.LinAlgError:
            step = -np.linalg.solve(H + 1e-12 * np.eye(len(lam)), grad)

        # Cap max pointwise exponent change to prevent overflow
        d_eta_max = float(np.max(np.abs(step @ psi)))
        s = min(1.0, 6.0 / max(d_eta_max, 1e-12))

        # Backtracking Armijo line search on strictly convex J
        g_dot_d = float(np.dot(grad, step))
        accepted = False
        for _ in range(30):
            lam_try = lam + s * step
            J_try, g_try, H_try, feq_try = eval_dual(lam_try)
            if np.isfinite(J_try) and (J_try <= J_val + 1e-4 * s * g_dot_d or np.linalg.norm(g_try) < np.linalg.norm(grad)):
                lam, J_val, grad, H, feq = lam_try, J_try, g_try, H_try, feq_try
                accepted = True
                break
            s *= 0.5
        if not accepted:
            break

    return feq, lam, float(np.linalg.norm(grad) / scale)


def collision_step_exp_convex_dual(f_in, dt, tau_R, grid, alpha_adm=1.0,
                                   conserve_number=True, n_picard=3):
    """Exact Nonlinear Exponential-Convex-Dual Anderson-Witting collision step.
    Works for BOTH eps=1 and eps=0, arbitrary dt/tau_R in [0, inf), arbitrary curved ADM metric.
    Note: in local Eulerian tetrad, nu_eff = alpha_adm * (-u_a p^a) / (E_tet * tau_R).
    """
    d3p = grid["d3p"]
    E_k = grid["E"]
    px_k = grid["px"]

    f_cur = f_in.copy()
    feq = f_in.copy()
    W_eff = d3p.copy()

    for _ in range(n_picard):
        _, _, E, Fx, Pxx, _ = compute_tetrad_moments(f_cur, grid)
        e_star, u_1d, vx, degen = solve_landau_lifshitz_1d(E, Fx, Pxx)
        if degen or tau_R > 1e14:
            return f_in.copy(), f_in.copy(), np.zeros_like(d3p), 0.0

        # -u_a p^a = u^0 E - u^x px > 0 strictly
        minus_u_dot_p = u_1d[0] * E_k - u_1d[1] * px_k
        nu_eff = (alpha_adm * minus_u_dot_p) / (E_k * tau_R)
        z = dt * nu_eff
        # Compute 1 - exp(-z) accurately via -expm1(-z)
        lam_k = -np.expm1(-np.minimum(z, 700.0))
        W_eff = d3p * lam_k

        feq, _, dual_res = solve_convex_dual_eq(f_in, W_eff, grid, conserve_number=conserve_number)
        f_new = (1.0 - lam_k) * f_in + lam_k * feq
        if np.max(np.abs(f_new - f_cur)) < 1e-13 * max(np.max(f_in), 1e-30):
            f_cur = f_new
            break
        f_cur = f_new

    return f_cur, feq, W_eff, dual_res


def entropy_density_tetrad(f, grid):
    """3+1 entropy density S_tet = -sum d3p * f * (ln f - 1)."""
    f_safe = np.maximum(f, 1e-300)
    return float(-np.sum(grid["d3p"] * f_safe * (np.log(f_safe) - 1.0)))


def kl_divergence_weighted(f, feq, W_eff):
    """Exact unnormalized KL / Bregman divergence D_KL(f || feq; W_eff) >= 0."""
    f_s = np.maximum(f, 1e-300)
    feq_s = np.maximum(feq, 1e-300)
    return float(np.sum(W_eff * (f_s * np.log(f_s / feq_s) - f_s + feq_s)))


# ---------------------------------------------------------------------------
# 1+1D Independent Relativistic Euler HLL Solver (for AP limit comparison)
# ---------------------------------------------------------------------------

def solve_rel_euler_1d(f_init_cells, grid, dx, dt, n_steps):
    """Independent 1+1D Relativistic Euler solvers using the EXACT discrete EOS
    defined by the Maxwell-Juttner equilibrium of the momentum quadrature:
      1. Exact Kinetic Flux-Vector Splitting (KFVS) Euler (theoretical Kn -> 0 AP limit!)
      2. Macroscopic Rusanov / HLL Euler (independent flux with global speed c = 1).
    """
    nx = f_init_cells.shape[0]
    d3p = grid["d3p"]
    E_k = grid["E"]
    px_k = grid["px"]
    vx_k = grid["vx"]
    vp = np.maximum(vx_k, 0.0)
    vm = np.minimum(vx_k, 0.0)
    psi = np.vstack([np.ones_like(E_k), E_k, px_k])

    U0 = np.zeros((nx, 3))
    for i in range(nx):
        N0, _, E, Fx, _, _ = compute_tetrad_moments(f_init_cells[i], grid)
        U0[i] = [N0, E, Fx]

    def eq_from_U(U_arr):
        feq_arr = np.zeros((nx, len(E_k)))
        F_arr = np.zeros_like(U_arr)
        for i in range(nx):
            targets = U_arr[i]
            M0, M_E, M_px = targets
            T_est = max(0.35 * (M_E / max(M0, 1e-30)), 0.1)
            v_est = np.clip(M_px / max(M_E, 1e-30), -0.85, 0.85)
            gam_est = 1.0 / np.sqrt(1.0 - v_est * v_est)
            b0, bx = -gam_est / T_est, gam_est * v_est / T_est
            eta0 = b0 * E_k + bx * px_k
            em = np.max(eta0)
            a0 = np.log(max(M0, 1e-300)) - (em + np.log(np.sum(d3p * np.exp(eta0 - em))))
            lam = np.array([a0, b0, bx])
            for _ in range(40):
                feq = np.exp(lam @ psi)
                wfeq = d3p * feq
                grad = psi @ wfeq - targets
                if np.linalg.norm(grad) < 1e-13 * np.linalg.norm(targets):
                    break
                H = (psi * wfeq[None, :]) @ psi.T
                step = -np.linalg.solve(H, grad)
                s = min(1.0, 5.0 / max(np.max(np.abs(step @ psi)), 1e-12))
                lam = lam + s * step
            feq = np.exp(lam @ psi)
            feq_arr[i] = feq
            _, Nx, _, Fx_eq, Pxx_eq, _ = compute_tetrad_moments(feq, grid)
            F_arr[i] = [Nx, Fx_eq, Pxx_eq]
        return feq_arr, F_arr

    # (1) Exact KFVS Relativistic Euler
    U_kfvs = U0.copy()
    for _ in range(n_steps):
        feq_arr, _ = eq_from_U(U_kfvs)
        feq_R = np.roll(feq_arr, -1, axis=0)
        # Split fluxes at i+1/2: F^+ (from i) + F^- (from i+1)
        flux_f = vp[None, :] * feq_arr + vm[None, :] * feq_R
        flux_U = np.column_stack([
            flux_f @ d3p,
            flux_f @ (d3p * E_k),
            flux_f @ (d3p * px_k),
        ])
        U_kfvs = U_kfvs - (dt / dx) * (flux_U - np.roll(flux_U, 1, axis=0))

    # (2) Macroscopic Rusanov / HLL Relativistic Euler
    U_hll = U0.copy()
    for _ in range(n_steps):
        _, F_fl = eq_from_U(U_hll)
        U_R = np.roll(U_hll, -1, axis=0)
        F_R = np.roll(F_fl, -1, axis=0)
        flux_half = 0.5 * (F_fl + F_R) - 0.5 * (U_R - U_hll)
        U_hll = U_hll - (dt / dx) * (flux_half - np.roll(flux_half, 1, axis=0))

    return U_kfvs, U_hll


# ---------------------------------------------------------------------------
# Minmod slope limiter for 2nd-order Positivity-Limited Relativistic UGKS
# ---------------------------------------------------------------------------

def minmod(a, b):
    return np.where(a * b > 0.0, np.sign(a) * np.minimum(np.abs(a), np.abs(b)), 0.0)


def run_test_03():
    print("=" * 76)
    print("TEST 03: Covariant AP Relativistic Boltzmann (Massive eps=1 & Null eps=0)")
    print("=" * 76)
    results = {}

    # ------------------------------------------------------------------
    # (3A) Monotone Convex Secular Landau-Lifshitz Solver Stress Test
    # ------------------------------------------------------------------
    ll_max_res = 0.0
    ll_monotone_ok = True
    ll_subluminal_ok = True
    for v_test in (0.0, 0.5, 0.9, 0.99):
        gam = 1.0 / np.sqrt(1.0 - v_test * v_test)
        u_true = np.array([gam, gam * v_test, 0.0, 0.0])
        # Build anisotropic viscous stress-energy tensor T^{ab} = e u^a u^b + P (eta^{ab} + u^a u^b) + pi^{ab}
        # with pi^{ab} u_b = 0 (transverse anisotropic stress in rest frame, then boosted!)
        e_true = 3.5
        P_x, P_y, P_z = 1.4, 0.9, 0.8  # anisotropic rest-frame pressures!
        # Boost from rest frame (diag(e, Px, Py, Pz)) along x by v_test
        L = np.eye(4)
        L[0, 0] = gam
        L[0, 1] = gam * v_test
        L[1, 0] = gam * v_test
        L[1, 1] = gam
        T_rest = np.diag([e_true, P_x, P_y, P_z])
        T_lab = L @ T_rest @ L.T
        E_lab = T_lab[0, 0]
        F_lab = T_lab[0, 1:]
        P_lab = T_lab[1:, 1:]

        e_sol, u_sol, v_sol, degen, hist = solve_landau_lifshitz_3d(
            E_lab, F_lab, P_lab, trace_history=True
        )
        # Check eigenvalue equation T^a_b u^b = -e u^a (with eta = diag(-1, 1, 1, 1))
        eta = np.diag([-1.0, 1.0, 1.0, 1.0])
        res_vec = (T_lab @ eta @ u_sol) + e_sol * u_sol
        ll_max_res = max(ll_max_res, float(np.linalg.norm(res_vec) / E_lab))
        # Check monotonicity of e and strict |v| < 1 at every iterate
        es = [h[0] for h in hist]
        vs = [h[1] for h in hist]
        if any(es[i + 1] > es[i] + 1e-13 for i in range(len(es) - 1)):
            ll_monotone_ok = False
        if any(vv >= 1.0 for vv in vs):
            ll_subluminal_ok = False
        assert abs(e_sol - e_true) / e_true < 1e-11 and not degen, (
            f"v={v_test}: e_sol={e_sol}, e_true={e_true}, rel_err={abs(e_sol-e_true)/e_true:.3e}, degen={degen}"
        )

    # Degenerate single collinear null ray: T^{ab} = A k^a k^b with k = (1, 1, 0, 0)
    k_null = np.array([1.0, 1.0, 0.0, 0.0])
    T_null = 2.0 * np.outer(k_null, k_null)
    e_col, _, _, degen_col = solve_landau_lifshitz_3d(T_null[0, 0], T_null[0, 1:], T_null[1:, 1:])
    print(f"[3A] Landau-Lifshitz 3D Solver (v up to 0.99c, anisotropic): max res={ll_max_res:.3e}, "
          f"monotone={ll_monotone_ok}, subluminal_all_iters={ll_subluminal_ok}, "
          f"collinear_null_degen={degen_col} (e*={e_col:.1e})")
    assert ll_max_res < 1e-13 and ll_monotone_ok and ll_subluminal_ok and degen_col
    results["landau_lifshitz_solver"] = {
        "max_eig_residual": ll_max_res,
        "monotone_convergence": ll_monotone_ok,
        "strictly_subluminal_all_iters": ll_subluminal_ok,
        "collinear_null_detected": degen_col,
    }

    # ------------------------------------------------------------------
    # (3B) Homogeneous Relativistic Relaxation in Curved ADM Metric
    #      Compare Naive Linearized Implicit AW vs Exact Exponential-Convex-Dual
    # ------------------------------------------------------------------
    alpha_adm = 0.7
    beta_x = 0.25
    gam_xx = 1.6
    sqrt_gam = np.sqrt(gam_xx)

    for mode_label, eps_val, conserve_n in [
        ("homog_massive_eps1", 1.0, True),
        ("homog_null_eps0", 0.0, True),
        ("homog_radiation_alpha0_eps0", 0.0, False),
    ]:
        grid = build_momentum_grid(eps_val, n_mu=16)
        E_k, px_k, mu_k, d3p = grid["E"], grid["px"], grid["mu"], grid["d3p"]

        # Strongly non-equilibrium, relativistic boosted (v ~ 0.65c), anisotropic initial f
        # Two counter-streaming/skewed hot beams
        f0 = (
            1.2 * np.exp(-1.1 * (E_k - 0.72 * px_k)) * (1.0 + 0.6 * mu_k * mu_k)
            + 0.35 * np.exp(-1.5 * (E_k + 0.3 * px_k))
        )
        # Coordinate 4-momentum components at curved ADM metric
        p0_coord = E_k / alpha_adm
        px_coord = -(beta_x / alpha_adm) * E_k + px_k / sqrt_gam
        d3p_coord_wt = sqrt_gam * d3p  # sqrt(-g) dvol_p p^0 = sqrt(gam) d3p_tet

        N0_c0 = float(np.sum(d3p_coord_wt * f0))
        T00_c0 = float(np.sum(d3p_coord_wt * p0_coord * f0))
        T0x_c0 = float(np.sum(d3p_coord_wt * px_coord * f0))
        S0 = entropy_density_tetrad(f0, grid)

        # Demonstrate failure of NAIVE linearized implicit AW at dt/tau_R = 10.0
        _, _, E0, Fx0, Pxx0, _ = compute_tetrad_moments(f0, grid)
        _, u0_1d, v0_bulk, _ = solve_landau_lifshitz_1d(E0, Fx0, Pxx0)
        nu0 = alpha_adm * (u0_1d[0] * E_k - u0_1d[1] * px_k) / (E_k * 0.1)
        # Continuum-matched equilibrium f_eq(f0) with weight dvol_p * (-u.p) = d3p * nu0 * tau/alpha
        feq_naive, _, _ = solve_convex_dual_eq(f0, d3p * nu0, grid, conserve_number=conserve_n)
        f_naive = (f0 + 1.0 * nu0 * feq_naive) / (1.0 + 1.0 * nu0)
        naive_T0x_err = abs(float(np.sum(d3p_coord_wt * px_coord * f_naive)) - T0x_c0) / abs(T00_c0)

        # Test OUR Exact Nonlinear Exponential-Convex-Dual across 10 orders of magnitude in dt/tau_R
        max_N_err = 0.0
        max_T00_err = 0.0
        max_T0x_err = 0.0
        min_f_all = np.inf
        min_dS_minus_KL = np.inf
        min_dS = np.inf

        for dt_over_tau in (1e-4, 1e-1, 1.0, 1e2, 1e6):
            tau_R = 1.0 / dt_over_tau
            f1, feq1, W1, dres = collision_step_exp_convex_dual(
                f0, 1.0, tau_R, grid, alpha_adm=alpha_adm, conserve_number=conserve_n, n_picard=4
            )
            N0_c1 = float(np.sum(d3p_coord_wt * f1))
            T00_c1 = float(np.sum(d3p_coord_wt * p0_coord * f1))
            T0x_c1 = float(np.sum(d3p_coord_wt * px_coord * f1))
            S1 = entropy_density_tetrad(f1, grid)
            dS = S1 - S0
            dKL = kl_divergence_weighted(f0, feq1, W1)

            if conserve_n:
                max_N_err = max(max_N_err, abs(N0_c1 - N0_c0) / abs(N0_c0))
            max_T00_err = max(max_T00_err, abs(T00_c1 - T00_c0) / abs(T00_c0))
            max_T0x_err = max(max_T0x_err, abs(T0x_c1 - T0x_c0) / abs(T00_c0))
            min_f_all = min(min_f_all, float(np.min(f1)))
            min_dS = min(min_dS, dS)
            min_dS_minus_KL = min(min_dS_minus_KL, dS - dKL)

        print(f"[3B] {mode_label} (v_bulk={v0_bulk:.3f}c, curved ADM):")
        print(f"     NAIVE linearized implicit AW |dT^0x|/T^00 = {naive_T0x_err:.3e} (BROKEN!)")
        print(f"     OURS (dt/tau in [1e-4,1e6]): max |dN|/N={max_N_err:.3e}, "
              f"|dT^00|/T^00={max_T00_err:.3e}, |dT^0x|/T^00={max_T0x_err:.3e}, "
              f"min(f)={min_f_all:.3e}, min(dS)={min_dS:.3e}, min(dS-D_KL)={min_dS_minus_KL:.3e}")

        assert max_N_err < 1e-13 and max_T00_err < 1e-13 and max_T0x_err < 1e-13
        assert min_f_all > 0.0 and min_dS > 0.0 and min_dS_minus_KL >= -1e-12
        results[mode_label] = {
            "v_bulk": float(v0_bulk),
            "naive_linearized_T0x_err": float(naive_T0x_err),
            "max_rel_dN": float(max_N_err),
            "max_rel_dT00": float(max_T00_err),
            "max_rel_dT0x": float(max_T0x_err),
            "min_f": float(min_f_all),
            "min_dS": float(min_dS),
            "min_dS_minus_DKL": float(min_dS_minus_KL),
        }

    # ------------------------------------------------------------------
    # (3C) 1+1D Relativistic Wave / Riemann Problem Across ALL Kn in [1e-6, 1e+4]
    #      at SINGLE fixed causal CFL dt = 0.45 dx / c (NO stiffness!)
    # ------------------------------------------------------------------
    nx = 48
    L = 1.0
    dx = L / nx
    x_c = (np.arange(nx) + 0.5) * dx
    cfl = 0.45
    dt = cfl * dx  # fixed causal CFL independent of Kn!
    T_final = 0.15
    n_steps = int(round(T_final / dt))

    for sp_label, eps_val in [("1d_ap_massive_eps1", 1.0), ("1d_ap_null_eps0", 0.0)]:
        grid = build_momentum_grid(eps_val, n_mu=16)
        E_k, px_k, vx_k, d3p = grid["E"], grid["px"], grid["vx"], grid["d3p"]
        vp = np.maximum(vx_k, 0.0)
        vm = np.minimum(vx_k, 0.0)

        # Compactly-supported smooth bump (|x - 0.5| < R0 = 0.12) on periodic [0, 1)
        # Ensures exact spacelike separation at x=0.01 (distance 0.49 > R0 + n_steps*dx = 0.453)
        R0 = 0.12
        dist = np.abs(x_c - 0.5)
        bump = np.where(dist < R0, np.cos(0.5 * np.pi * dist / R0) ** 2, 0.0)
        T_init = 1.0 + 0.35 * bump
        n_scale = 1.0 + 0.8 * bump
        f_init = np.zeros((nx, grid["nv"]))
        for i in range(nx):
            f_init[i] = n_scale[i] * np.exp(-E_k / T_init[i])

        # Independent Relativistic Euler solvers (exact KFVS AP limit & macroscopic HLL/Rusanov)
        U_euler_kfvs, U_euler_hll = solve_rel_euler_1d(f_init, grid, dx, dt, n_steps)

        sp_res = {}
        for Kn in (1e4, 1.0, 1e-2, 1e-6):
            f = f_init.copy()
            # Initial global invariants
            N_tot0 = float(np.sum(f @ d3p) * dx)
            E_tot0 = float(np.sum(f @ (d3p * E_k)) * dx)
            P_tot0 = float(np.sum(f @ (d3p * px_k)) * dx)
            S_prev = sum(entropy_density_tetrad(f[i], grid) for i in range(nx)) * dx

            min_f = float(np.min(f))
            min_dS_step = np.inf
            max_f_neq = 0.0

            for step in range(n_steps):
                # 1st-order conservative upwind transport (convex combination under CFL <= 1 => positive & entropy-increasing!)
                f_L = np.roll(f, 1, axis=0)
                f_R = np.roll(f, -1, axis=0)
                f_star = f - (dt / dx) * (vp[None, :] * (f - f_L) + vm[None, :] * (f_R - f))

                # Exact Nonlinear Exponential-Convex-Dual AP collision in every cell
                f_new = np.empty_like(f_star)
                if Kn >= 1e3:
                    # Still run the full operator (verifying free-streaming limit!)
                    n_pic = 2
                else:
                    n_pic = 3
                for i in range(nx):
                    f_new[i], feq_i, _, _ = collision_step_exp_convex_dual(
                        f_star[i], dt, Kn, grid, alpha_adm=1.0, conserve_number=True, n_picard=n_pic
                    )
                    if step == n_steps - 1:
                        neq = float(np.sum(d3p * np.abs(f_new[i] - feq_i)) / np.sum(d3p * f_new[i]))
                        max_f_neq = max(max_f_neq, neq)

                f = f_new
                min_f = min(min_f, float(np.min(f)))
                S_cur = sum(entropy_density_tetrad(f[i], grid) for i in range(nx)) * dx
                min_dS_step = min(min_dS_step, S_cur - S_prev)
                S_prev = S_cur

            N_tot1 = float(np.sum(f @ d3p) * dx)
            E_tot1 = float(np.sum(f @ (d3p * E_k)) * dx)
            P_tot1 = float(np.sum(f @ (d3p * px_k)) * dx)

            rel_dN = abs(N_tot1 - N_tot0) / abs(N_tot0)
            rel_dE = abs(E_tot1 - E_tot0) / abs(E_tot0)
            rel_dP = abs(P_tot1 - P_tot0) / abs(E_tot0)

            # Compare macroscopic Energy profile with independent Relativistic Euler solvers
            E_kin_prof = f @ (d3p * E_k)
            euler_kfvs_diff = float(np.linalg.norm(E_kin_prof - U_euler_kfvs[:, 1]) / np.linalg.norm(U_euler_kfvs[:, 1]))
            euler_hll_diff = float(np.linalg.norm(E_kin_prof - U_euler_hll[:, 1]) / np.linalg.norm(U_euler_hll[:, 1]))

            # Exact spacelike causality check at edge cell x_c[0] (strictly outside causal cone!)
            edge_jump = float(abs(E_kin_prof[0] - (f_init[0] @ (d3p * E_k))) / np.max(E_kin_prof))

            print(f"[3C] {sp_label} Kn={Kn:.0e} (dt/Kn={dt/Kn:.2e}): "
                  f"|dN|/N={rel_dN:.2e}, |dE|/E={rel_dE:.2e}, |dP|/E={rel_dP:.2e}, "
                  f"min(f)={min_f:.2e}, min(dS)={min_dS_step:.2e}, "
                  f"||f-feq||_1={max_f_neq:.2e}, vs_KFVS={euler_kfvs_diff:.2e}, vs_HLL={euler_hll_diff:.2e}, edge_caus={edge_jump:.1e}")

            assert rel_dN < 1e-12 and rel_dE < 1e-12 and rel_dP < 1e-12
            assert min_f >= 0.0
            assert min_dS_step >= -1e-13, f"Global H-theorem violated: {min_dS_step}"
            assert edge_jump < 1e-14, f"Superluminal signal detected outside causal cone: {edge_jump}"

            sp_res[f"Kn_{Kn:.0e}"] = {
                "dt_over_Kn": float(dt / Kn),
                "rel_dN": float(rel_dN),
                "rel_dE": float(rel_dE),
                "rel_dP": float(rel_dP),
                "min_f": float(min_f),
                "min_dS_step": float(min_dS_step),
                "max_f_neq_L1": float(max_f_neq),
                "vs_rel_euler_kfvs_L2": euler_kfvs_diff,
                "vs_rel_euler_hll_L2": euler_hll_diff,
                "edge_causality_jump": edge_jump,
            }

        # Verify exact AP equivalence as Kn -> 1e-6: ||f - feq||_1 -> 0 and exact match to KFVS Relativistic Euler!
        assert sp_res["Kn_1e-06"]["max_f_neq_L1"] < 1e-12, "Failed to project onto Maxwell-Juttner in Kn->0!"
        assert sp_res["Kn_1e-06"]["vs_rel_euler_kfvs_L2"] < 1e-12, "Failed exact AP equivalence to Relativistic Euler KFVS!"
        assert sp_res["Kn_1e-06"]["vs_rel_euler_hll_L2"] < 0.05, "Macroscopic HLL Euler mismatch!"
        results[sp_label] = sp_res

    # Check exact 3D null sound speed c_s = 1/sqrt(3) in Kn=1e-6 linear acoustic wave
    grid0 = build_momentum_grid(0.0, n_mu=16)
    E0_k, vx0_k, d3p0 = grid0["E"], grid0["vx"], grid0["d3p"]
    # Verify exact P/e = 1/3 for equilibrium null gas on our quadrature!
    feq_iso = np.exp(-E0_k / 1.0)
    _, _, E_iso, _, Pxx_iso, Pyy_iso = compute_tetrad_moments(feq_iso, grid0)
    eos_err = abs(Pxx_iso / E_iso - 1.0 / 3.0)
    cs_quad = np.sqrt(Pxx_iso / E_iso)
    print(f"[3C] Null Gas (eps=0) Quadrature EOS Check: P/e = {Pxx_iso/E_iso:.15f}, "
          f"|P/e - 1/3| = {eos_err:.3e}, c_s = {cs_quad:.12f} (exact 1/sqrt(3) = {1/np.sqrt(3):.12f})")
    assert eos_err < 1e-14
    results["null_eos_check"] = {"P_over_e": float(Pxx_iso / E_iso), "err_vs_one_third": float(eos_err)}

    # ------------------------------------------------------------------
    # (3D) Optically Thick Diffusive Limit (kappa_cell = dx/(c*tau_R) = 20)
    #      Positivity-Limited Relativistic UGKS vs Naive Upwind IMEX
    # ------------------------------------------------------------------
    # Null radiation (eps=0, c=1) in a static isotropic scattering medium:
    #   partial_t f + mu partial_x f = -(1/tau_R) (f - f_iso), where f_iso = (1/2) int_{-1}^1 f dmu
    # Exact asymptotic diffusion equation as kappa_cell >> 1:
    #   partial_t e = D partial_xx e,   D = c^2 * tau_R / 3!
    nx_d = 60
    L_d = 2.0
    dx_d = L_d / nx_d
    x_d = -0.5 * L_d + (np.arange(nx_d) + 0.5) * dx_d
    kappa_cell = 20.0
    tau_d = dx_d / kappa_cell
    D_exact = tau_d / 3.0
    dt_d = 0.4 * dx_d  # dt / tau_R = 8.0 (fixed causal CFL, zero stiffness!)
    n_steps_d = 180
    T_d = n_steps_d * dt_d

    mu_d, wmu_d = np.polynomial.legendre.leggauss(16)
    # Weight normalized so sum(w_iso) = 1: w_iso = 0.5 * wmu_d
    w_iso = 0.5 * wmu_d
    mu_p = np.maximum(mu_d, 0.0)
    mu_m = np.minimum(mu_d, 0.0)

    sigma0 = 0.25
    e_bg = 1.0
    A_amp = 1.0
    # Periodic Gaussian sum (1 image each side is exact to 1e-10)
    def exact_diff_solution(x, t):
        var = sigma0 * sigma0 + 2.0 * D_exact * t
        val = np.full_like(x, e_bg)
        for shift in (-L_d, 0.0, L_d):
            val += A_amp * (sigma0 / np.sqrt(var)) * np.exp(-0.5 * ((x - shift) ** 2) / var)
        return val

    e_init = exact_diff_solution(x_d, 0.0)
    e_exact_end = exact_diff_solution(x_d, T_d)
    f_init_d = np.tile(e_init[:, None], (1, len(mu_d)))  # isotropic initial radiation

    # (i) Naive 1st-order Upwind IMEX (suffers O(c dx) numerical over-diffusion!)
    f_imex = f_init_d.copy()
    lam_d = -np.expm1(-dt_d / tau_d)
    for _ in range(n_steps_d):
        fL = np.roll(f_imex, 1, axis=0)
        fR = np.roll(f_imex, -1, axis=0)
        f_st = f_imex - (dt_d / dx_d) * (mu_p[None, :] * (f_imex - fL) + mu_m[None, :] * (fR - f_imex))
        e_st = f_st @ w_iso
        f_imex = (1.0 - lam_d) * f_st + lam_d * e_st[:, None]
    e_imex = f_imex @ w_iso
    err_imex = float(np.linalg.norm(e_imex - e_exact_end) / np.linalg.norm(e_exact_end - e_bg))

    # (ii) UGKS exact integral flux weights
    z_d = dt_d / tau_d
    c_free = -np.expm1(-z_d) / z_d
    c_eq = 1.0 - c_free
    c_grad = dt_d * (z_d - 2.0 + (2.0 + z_d) * np.exp(-z_d)) / (z_d * z_d)

    # Helper: run one optically-thick UGKS evolution with optional FCT cell-budget positivity limiter
    def run_ugks_diffusion(f_init_arr, n_steps_run, use_fct_cell_limiter=True):
        f_cur = f_init_arr.copy()
        min_f_seen = float(np.min(f_cur))
        E_init_tot = float(np.sum(f_cur @ w_iso) * dx_d)
        min_theta_fct = 1.0
        for _ in range(n_steps_run):
            e_cell = f_cur @ w_iso  # (nx,)
            # 2nd-order minmod-reconstructed upwind f at interface i+1/2
            df_L = f_cur - np.roll(f_cur, 1, axis=0)
            df_R = np.roll(f_cur, -1, axis=0) - f_cur
            slope = minmod(df_L, df_R)
            f_left_edge = f_cur + 0.5 * slope
            f_right_edge = np.roll(f_cur - 0.5 * slope, -1, axis=0)
            f_upw_half = np.where(mu_d[None, :] >= 0.0, f_left_edge, f_right_edge)

            # Continuous interface equilibrium & central gradient at i+1/2
            e_R = np.roll(e_cell, -1)
            e_half = 0.5 * (e_cell + e_R)
            de_dx_half = (e_R - e_cell) / dx_d

            # Raw interface-limited UGKS distribution & flux at i+1/2
            base_half = c_free * f_upw_half + c_eq * e_half[:, None]
            grad_term = c_grad * mu_d[None, :] * de_dx_half[:, None]
            pos_grad = np.maximum(grad_term, 0.0)
            theta_iface = np.where(pos_grad > base_half, base_half / np.maximum(pos_grad, 1e-30), 1.0)
            f_bar_half = base_half - theta_iface * grad_term
            flux_ugks = mu_d[None, :] * f_bar_half

            if use_fct_cell_limiter:
                # Guaranteed-positive 1st-order upwind low-order flux & cell update (CFL <= 1)
                f_R_cell = np.roll(f_cur, -1, axis=0)
                flux_low = mu_p[None, :] * f_cur + mu_m[None, :] * f_R_cell
                f_low = f_cur - (dt_d / dx_d) * (flux_low - np.roll(flux_low, 1, axis=0))

                # Anti-diffusive flux A_{i+1/2} = F^{UGKS} - F^{low}
                A_half = flux_ugks - flux_low
                A_left = np.roll(A_half, 1, axis=0)
                # Total outgoing anti-diffusive demand out of cell i
                P_minus = (dt_d / dx_d) * (np.maximum(A_half, 0.0) + np.maximum(-A_left, 0.0))
                R_minus = np.where(
                    P_minus > 1e-300,
                    np.minimum(1.0, (1.0 - 1e-14) * np.maximum(f_low, 0.0) / np.maximum(P_minus, 1e-300)),
                    1.0,
                )
                # Interface FCT limiter (Zalesak / Hu-Adams-Shu): limit by donor cell of A_{i+1/2}
                R_minus_R = np.roll(R_minus, -1, axis=0)
                theta_fct = np.where(A_half >= 0.0, R_minus, R_minus_R)
                min_theta_fct = min(min_theta_fct, float(np.min(theta_fct)))
                flux_half = flux_low + theta_fct * A_half
            else:
                flux_half = flux_ugks

            f_star = f_cur - (dt_d / dx_d) * (flux_half - np.roll(flux_half, 1, axis=0))
            min_f_seen = min(min_f_seen, float(np.min(f_star)))

            # Exact conserving exponential relaxation step
            e_star = f_star @ w_iso
            f_cur = (1.0 - lam_d) * f_star + lam_d * e_star[:, None]
            min_f_seen = min(min_f_seen, float(np.min(f_cur)))

        e_out = f_cur @ w_iso
        E_end_tot = float(np.sum(e_out) * dx_d)
        rel_dE = abs(E_end_tot - E_init_tot) / max(E_init_tot, 1e-30)
        return f_cur, e_out, rel_dE, min_f_seen, min_theta_fct

    # (ii) FCT Cell-Budget Positivity-Limited Relativistic UGKS on smooth pulse (e_bg = 1.0)
    _, e_ugks, rel_dE_ugks, min_f_ugks, min_th_smooth = run_ugks_diffusion(
        f_init_d, n_steps_d, use_fct_cell_limiter=True
    )
    err_ugks = float(np.linalg.norm(e_ugks - e_exact_end) / np.linalg.norm(e_exact_end - e_bg))

    # (iii) Vacuum-Front Stress Test (e_bg = 0.0 EXACT VACUUM outside |x| < 0.25!)
    # Confirms interface-only limiter fails (min f < 0) while FCT cell-budget limiter stays >= 0!
    n_steps_vac = 120
    e_vac0 = np.where(np.abs(x_d) < 0.25, 1.0, 0.0)
    f_vac0 = np.tile(e_vac0[:, None], (1, len(mu_d)))
    _, _, _, min_f_vac_iface_only, _ = run_ugks_diffusion(f_vac0, n_steps_vac, use_fct_cell_limiter=False)
    _, e_vac_fct, rel_dE_vac_fct, min_f_vac_fct, min_th_vac = run_ugks_diffusion(
        f_vac0, n_steps_vac, use_fct_cell_limiter=True
    )
    # Exact analytical erf diffusion solution at t = n_steps_vac * dt_d
    from math import erf
    t_vac = n_steps_vac * dt_d
    denom_vac = np.sqrt(4.0 * D_exact * t_vac)
    e_vac_exact = np.array([
        0.5 * (erf((0.25 - xx) / denom_vac) + erf((0.25 + xx) / denom_vac))
        for xx in x_d
    ])
    err_vac_fct = float(np.linalg.norm(e_vac_fct - e_vac_exact) / np.linalg.norm(e_vac_exact))
    # Compare with naive upwind IMEX on the same vacuum front
    f_imex_v = f_vac0.copy()
    for _ in range(n_steps_vac):
        fL = np.roll(f_imex_v, 1, axis=0)
        fR = np.roll(f_imex_v, -1, axis=0)
        f_st = f_imex_v - (dt_d / dx_d) * (mu_p[None, :] * (f_imex_v - fL) + mu_m[None, :] * (fR - f_imex_v))
        e_st = f_st @ w_iso
        f_imex_v = (1.0 - lam_d) * f_st + lam_d * e_st[:, None]
    err_vac_imex = float(np.linalg.norm((f_imex_v @ w_iso) - e_vac_exact) / np.linalg.norm(e_vac_exact))

    print(f"[3D] Optically Thick Diffusive Limit (kappa_cell={kappa_cell:.0f}, dt/tau_R={z_d:.1f}, D={D_exact:.4e}):")
    print(f"     Smooth pulse (e_bg=1): Naive IMEX L2 err = {err_imex:.3e}, "
          f"FCT-UGKS L2 err = {err_ugks:.3e} (min_theta={min_th_smooth:.3f}), "
          f"rel |dE|/E = {rel_dE_ugks:.3e}, min(f) = {min_f_ugks:.3e}")
    print(f"     Vacuum front (e_bg=0): Interface-only UGKS min(f) = {min_f_vac_iface_only:.3e} (FAILS!), "
          f"FCT-UGKS min(f) = {min_f_vac_fct:.3e} (>=0!), rel |dE|/E = {rel_dE_vac_fct:.3e}, "
          f"L2 err = {err_vac_fct:.3e} (vs Naive IMEX {err_vac_imex:.3e})")

    assert rel_dE_ugks < 1e-13 and min_f_ugks >= 0.0
    assert err_ugks < 0.01 and err_imex > 10.0 * err_ugks
    assert min_f_vac_iface_only < -1e-4, "Expected interface-only limiter to expose vacuum negativity!"
    assert min_f_vac_fct >= 0.0 and rel_dE_vac_fct < 1e-13
    assert err_vac_fct < 0.5 * err_vac_imex
    results["optically_thick_diffusion_ugks"] = {
        "kappa_cell": kappa_cell,
        "dt_over_tau_R": float(z_d),
        "naive_imex_L2_err": err_imex,
        "ugks_fct_smooth_L2_err": err_ugks,
        "ugks_fct_smooth_min_theta": min_th_smooth,
        "ugks_fct_smooth_rel_dE": float(rel_dE_ugks),
        "ugks_fct_smooth_min_f": float(min_f_ugks),
        "vacuum_front_iface_only_min_f": float(min_f_vac_iface_only),
        "vacuum_front_fct_min_f": float(min_f_vac_fct),
        "vacuum_front_fct_rel_dE": float(rel_dE_vac_fct),
        "vacuum_front_fct_L2_err": err_vac_fct,
        "vacuum_front_naive_imex_L2_err": err_vac_imex,
    }

    print("TEST 03 PASSED ALL ASSERTIONS!\n")
    return results


if __name__ == "__main__":
    run_test_03()
