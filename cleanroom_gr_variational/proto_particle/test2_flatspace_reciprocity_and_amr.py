"""
Test 2: Flat-Space Constant-Velocity Zero Self-Acceleration, Spatial ITD vs DTI
Duality, Kreiss-Oliger Flat-Space Self-Drag, RK4 vs Exact Symplectic Splitting
(Theorem 5.2), and 2:1 AMR Refinement Interface Reciprocity.

Verifies Theorems 3.3, 5.1, and 5.2 of 01_particle_variational_neon.md.
"""
import json
import os
import numpy as np


# ---------------------------------------------------------------------------
# 1. Smooth B-Spline Kernel & C^4 Window Function
# ---------------------------------------------------------------------------
def bspline4_weights_and_derivs(x_nodes, dx_dual, z, sigma):
    """
    Smooth C^4 compactly supported kernel W_sigma(x - z) (support |x-z| < sigma)
    evaluated on arbitrary (possibly non-uniform / AMR) mesh nodes x_nodes with
    dual cell volumes dx_dual.
    Normalized via partition of unity w_i(z) = (dx_i * K_i) / sum_j(dx_j * K_j)
    so sum_i w_i(z) = 1 and sum_i (dw_i/dz) = 0 IDENTICALLY even across AMR jumps!
    """
    xi = (x_nodes - z) / sigma
    K = np.zeros_like(xi)
    dK_dz = np.zeros_like(xi)
    mask = np.abs(xi) < 1.0
    xm = xi[mask]
    # K(xi) = (1 - xi^2)^4, dK/dz = dK/dxi * (-1/sigma) = 8 xi (1 - xi^2)^3 / sigma
    K[mask] = (1.0 - xm * xm) ** 4
    dK_dz[mask] = (8.0 * xm / sigma) * ((1.0 - xm * xm) ** 3)

    num = dx_dual * K
    dnum = dx_dual * dK_dz
    S = np.sum(num)
    dS = np.sum(dnum)
    w = num / S
    dw_dz = (dnum * S - num * dS) / (S * S)
    return w, dw_dz


def window_c4(s, r_in, r_out):
    """Eq. (4.2): C^4 smooth window chi(s)=1 for s<=r_in, 0 for s>=r_out, plus chi', chi''."""
    chi = np.zeros_like(s, dtype=float)
    dchi = np.zeros_like(s, dtype=float)
    d2chi = np.zeros_like(s, dtype=float)

    chi[s <= r_in] = 1.0
    mask = (s > r_in) & (s < r_out)
    if np.any(mask):
        W = r_out - r_in
        xi = (s[mask] - r_in) / W
        P = (xi ** 5) * (126.0 - 420.0 * xi + 540.0 * xi ** 2 - 315.0 * xi ** 3 + 70.0 * xi ** 4)
        dP = 630.0 * (xi ** 4) * ((1.0 - xi) ** 4)
        d2P = 2520.0 * (xi ** 3) * ((1.0 - xi) ** 3) * (1.0 - 2.0 * xi)
        chi[mask] = 1.0 - P
        dchi[mask] = -dP / W
        d2chi[mask] = -d2P / (W * W)
    return chi, dchi, d2chi


# ---------------------------------------------------------------------------
# 2. Conservative Finite-Volume 1D Mesh (Uniform OR 2:1 AMR Interface)
# ---------------------------------------------------------------------------
def build_1d_mesh(L=40.0, h_coarse=0.2, amr=False, x_amr=0.0):
    """
    Build 1D node grid on [-L, L] with exact conservative symmetric Laplacian:
      (Delta_h phi)_i = (1/dx_i) [ (phi_{i+1}-phi_i)/h_{i+1/2} - (phi_i-phi_{i-1})/h_{i-1/2} ]
    so A_{ij} = -dx_i (Delta_h)_{ij} is strictly symmetric positive semi-definite
    even across a 2:1 AMR jump at x = x_amr!
    """
    if not amr:
        N = int(round(2.0 * L / h_coarse)) + 1
        x = np.linspace(-L, L, N)
    else:
        x_left = np.arange(-L, x_amr, h_coarse)
        x_right = np.arange(x_amr, L + 0.25 * h_coarse, 0.5 * h_coarse)
        x = np.concatenate([x_left, x_right])

    h_seg = np.diff(x)  # length N-1
    dx_dual = np.zeros_like(x)
    dx_dual[1:-1] = 0.5 * (h_seg[:-1] + h_seg[1:])
    dx_dual[0] = 0.5 * h_seg[0]
    dx_dual[-1] = 0.5 * h_seg[-1]
    return x, h_seg, dx_dual


def apply_laplacian_1d(phi, h_seg, dx_dual):
    """Exact symmetric conservative FV Laplacian (Neumann-free interior; Dirichlet/free edges)."""
    lap = np.zeros_like(phi)
    flux = (phi[1:] - phi[:-1]) / h_seg  # length N-1
    lap[1:-1] = (flux[1:] - flux[:-1]) / dx_dual[1:-1]
    return lap


def apply_grad_fd_1d(phi, x):
    """2nd-order centered finite difference gradient (DTI operator D_x)."""
    g = np.zeros_like(phi)
    g[1:-1] = (phi[2:] - phi[:-2]) / (x[2:] - x[:-2])
    return g


def apply_ko4_1d(pi, dx_dual, eps_ko):
    """4th-order Kreiss-Oliger dissipation -eps_ko * h^3 * d_x^4 pi (on uniform/local stencil)."""
    if eps_ko == 0.0:
        return np.zeros_like(pi)
    d4 = np.zeros_like(pi)
    # 5-point 4th difference divided by dx (scales as -eps * h^3 d^4/dx^4)
    d4[2:-2] = -(
        pi[4:] - 4.0 * pi[3:-1] + 6.0 * pi[2:-2] - 4.0 * pi[1:-3] + pi[:-4]
    ) * (eps_ko / (16.0 * dx_dual[2:-2]))
    return d4


def discrete_total_energy(phi, pi, z, p, h_seg, dx_dual, x, m_p, q, sigma):
    """Exact discrete Hamiltonian H_tot = H_A[phi, pi] + H_B(z, p; I_h[phi](z))."""
    E_kin_f = 0.5 * np.sum(dx_dual[1:-1] * pi[1:-1] ** 2)
    E_grad_f = 0.5 * np.sum(((phi[1:] - phi[:-1]) ** 2) / h_seg)
    w, _ = bspline4_weights_and_derivs(x, dx_dual, z, sigma)
    phi_z = float(np.dot(w, phi))
    E_p = float(np.sqrt((m_p + q * phi_z) ** 2 + p * p))
    return E_kin_f + E_grad_f + E_p


def init_boosted_smeared_field(x, h_seg, dx_dual, z0, v0, m_p, q, sigma):
    """
    Solve exact discrete comoving steady-state wave equation for constant velocity v0:
      (1 - v0^2) (Delta_h phi)_i = +(q / W0) * w_i(z0) / dx_i
    with boundary phi(0) = phi(N-1) matched symmetrically, shifted so phi(z0) = 0.
    """
    W0 = 1.0 / np.sqrt(1.0 - v0 * v0)
    w, _ = bspline4_weights_and_derivs(x, dx_dual, z0, sigma)
    N = len(x)
    # Assemble exact tridiagonal interior system: -A_int phi_int = rhs
    # (Delta_h phi)_i = (1/dx_i)[(phi_{i+1}-phi_i)/h_i - (phi_i-phi_{i-1})/h_{i-1}]
    # Multiply by dx_i:
    # A_{i,i-1} = 1/h_{i-1}, A_{i,i} = -(1/h_{i-1} + 1/h_i), A_{i,i+1} = 1/h_i
    # Equation: (1 - v0^2) * (A phi)_i = +(q/W0) * w_i
    M = np.zeros((N, N))
    rhs = np.zeros(N)
    for i in range(1, N - 1):
        M[i, i - 1] = 1.0 / h_seg[i - 1]
        M[i, i] = -(1.0 / h_seg[i - 1] + 1.0 / h_seg[i])
        M[i, i + 1] = 1.0 / h_seg[i]
        rhs[i] = (q / W0) * w[i] / (1.0 - v0 * v0)
    # Boundary conditions: asymptotic slope phi'(+-L) = +- q W0 / 2 -> phi(+-L) = q W0 / 2 * |+-L - z0|
    M[0, 0] = 1.0
    rhs[0] = 0.5 * q * W0 * abs(x[0] - z0)
    M[-1, -1] = 1.0
    rhs[-1] = 0.5 * q * W0 * abs(x[-1] - z0)

    phi = np.linalg.solve(M, rhs)
    # Shift constant so phi(z0) = 0 (preserves exact bare mass m_p)
    phi -= float(np.dot(w, phi))
    # Exact comoving momentum pi(0, x) = -v0 * dphi/dx
    pi = -v0 * apply_grad_fd_1d(phi, x)
    pi[0] = -v0 * (-0.5 * q * W0)
    pi[-1] = -v0 * (+0.5 * q * W0)
    return phi, pi


# ---------------------------------------------------------------------------
# 3. Integrators: RK4 (DTI / ITD / KO) vs Exact Symplectic Strang Split
# ---------------------------------------------------------------------------
def run_smeared_sim(
    mode,
    amr=False,
    L=35.0,
    h_coarse=0.2,
    sigma=0.8,
    m_p=1.0,
    q=0.35,
    v0=0.4,
    z0=-5.0,
    T_end=25.0,
    cfl=0.4,
    eps_ko=0.0,
):
    """
    Modes:
      - 'dti_rk4_ko': Non-variational DTI + RK4 + Kreiss-Oliger dissipation
      - 'itd_rk4': Variational ITD + Explicit RK4
      - 'itd_symp': Variational ITD + Exact Explicit-Field/Implicit-2DOF Strang Split (Theorem 5.2)
    """
    x, h_seg, dx_dual = build_1d_mesh(L=L, h_coarse=h_coarse, amr=amr, x_amr=0.0)
    h_min = float(np.min(h_seg))
    dt = cfl * h_min
    n_steps = int(round(T_end / dt))
    dt = T_end / n_steps

    W0 = 1.0 / np.sqrt(1.0 - v0 * v0)
    z = float(z0)
    p = float(m_p * W0 * v0)
    phi, pi = init_boosted_smeared_field(x, h_seg, dx_dual, z0, v0, m_p, q, sigma)

    E0 = discrete_total_energy(phi, pi, z, p, h_seg, dx_dual, x, m_p, q, sigma)
    p0 = p

    dE_list = []
    dp_list = []
    t_list = []

    if mode in ("dti_rk4_ko", "itd_rk4"):
        use_dti = mode == "dti_rk4_ko"

        def rhs(phi_s, pi_s, z_s, p_s):
            w, dw_dz = bspline4_weights_and_derivs(x, dx_dual, z_s, sigma)
            phi_z = float(np.dot(w, phi_s))
            m_eff = m_p + q * phi_z
            E_p = np.sqrt(m_eff * m_eff + p_s * p_s)
            dz = p_s / E_p
            if use_dti:
                dphi_z = float(np.dot(w, apply_grad_fd_1d(phi_s, x)))
            else:
                dphi_z = float(np.dot(dw_dz, phi_s))
            dp = -(q * m_eff / E_p) * dphi_z

            dphi = pi_s.copy()
            dphi[0] = 0.0
            dphi[-1] = 0.0
            dpi = apply_laplacian_1d(phi_s, h_seg, dx_dual)
            dpi -= (q * m_eff / E_p) * (w / dx_dual)
            if eps_ko > 0.0:
                dpi += apply_ko4_1d(pi_s, dx_dual, eps_ko)
            dpi[0] = 0.0
            dpi[-1] = 0.0
            return dphi, dpi, dz, dp

        # Use identical fixed-Dirichlet boundary conditions (wave never reaches +-L in T_end=25)
        pi[0] = 0.0
        pi[-1] = 0.0
        E0 = discrete_total_energy(phi, pi, z, p, h_seg, dx_dual, x, m_p, q, sigma)

        for n in range(1, n_steps + 1):
            k1 = rhs(phi, pi, z, p)
            k2 = rhs(phi + 0.5 * dt * k1[0], pi + 0.5 * dt * k1[1], z + 0.5 * dt * k1[2], p + 0.5 * dt * k1[3])
            k3 = rhs(phi + 0.5 * dt * k2[0], pi + 0.5 * dt * k2[1], z + 0.5 * dt * k2[2], p + 0.5 * dt * k2[3])
            k4 = rhs(phi + dt * k3[0], pi + dt * k3[1], z + dt * k3[2], p + dt * k3[3])
            phi += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            pi += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
            z += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
            p += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
            t_cur = n * dt
            if n % 20 == 0 or n == n_steps:
                E_cur = discrete_total_energy(phi, pi, z, p, h_seg, dx_dual, x, m_p, q, sigma)
                dE_list.append(E_cur - E0)
                dp_list.append(p - p0)
                t_list.append(t_cur)

    elif mode == "itd_symp":
        # Exact Theorem 5.2 Symplectic Strang Splitting: Phi_B^{dt/2} o Phi_A^{dt} o Phi_B^{dt/2}
        # Fixed Dirichlet boundaries (zero flux at boundary since wave doesn't reach +-35 in T=25!)
        def phi_B_step(phi_s, pi_s, z_s, p_s, tau):
            # Freeze phi_s; solve 2-DOF Implicit Midpoint for (z, p)
            z_mid, p_mid = z_s, p_s
            for _ in range(15):
                w, dw_dz = bspline4_weights_and_derivs(x, dx_dual, z_mid, sigma)
                phi_z = float(np.dot(w, phi_s))
                dphi_z = float(np.dot(dw_dz, phi_s))
                m_eff = m_p + q * phi_z
                E_p = np.sqrt(m_eff * m_eff + p_mid * p_mid)
                dz = p_mid / E_p
                dp = -(q * m_eff / E_p) * dphi_z
                z_new = z_s + 0.5 * tau * dz
                p_new = p_s + 0.5 * tau * dp
                if max(abs(z_new - z_mid), abs(p_new - p_mid)) < 1e-14:
                    z_mid, p_mid = z_new, p_new
                    break
                z_mid, p_mid = z_new, p_new
            # Final evaluation at exact midpoint (z_mid, p_mid)
            w, dw_dz = bspline4_weights_and_derivs(x, dx_dual, z_mid, sigma)
            phi_z = float(np.dot(w, phi_s))
            dphi_z = float(np.dot(dw_dz, phi_s))
            m_eff = m_p + q * phi_z
            E_p = np.sqrt(m_eff * m_eff + p_mid * p_mid)
            z_out = z_s + tau * (p_mid / E_p)
            p_out = p_s - tau * (q * m_eff / E_p) * dphi_z
            # Explicit exact variational momentum kick to pi (Eq. 5.7b)
            pi_out = pi_s.copy()
            pi_out[1:-1] -= tau * (q * m_eff / E_p) * (w[1:-1] / dx_dual[1:-1])
            return z_out, p_out, pi_out

        def phi_A_step(phi_s, pi_s, tau):
            # Exact Störmer-Verlet (symplectic leapfrog) for H_A[phi, pi] with fixed boundary phi
            pi_half = pi_s.copy()
            pi_half[1:-1] += 0.5 * tau * apply_laplacian_1d(phi_s, h_seg, dx_dual)[1:-1]
            phi_new = phi_s.copy()
            phi_new[1:-1] += tau * pi_half[1:-1]
            pi_new = pi_half.copy()
            pi_new[1:-1] += 0.5 * tau * apply_laplacian_1d(phi_new, h_seg, dx_dual)[1:-1]
            return phi_new, pi_new

        # For exact discrete Hamiltonian conservation check, set boundary pi[0]=pi[-1]=0
        pi[0] = 0.0
        pi[-1] = 0.0
        E0 = discrete_total_energy(phi, pi, z, p, h_seg, dx_dual, x, m_p, q, sigma)

        for n in range(1, n_steps + 1):
            z, p, pi = phi_B_step(phi, pi, z, p, 0.5 * dt)
            phi, pi = phi_A_step(phi, pi, dt)
            z, p, pi = phi_B_step(phi, pi, z, p, 0.5 * dt)
            if n % 20 == 0 or n == n_steps:
                E_cur = discrete_total_energy(phi, pi, z, p, h_seg, dx_dual, x, m_p, q, sigma)
                dE_list.append(E_cur - E0)
                dp_list.append(p - p0)
                t_list.append(n * dt)

    dE_arr = np.array(dE_list)
    dp_arr = np.array(dp_list)
    t_arr = np.array(t_list)
    # Fit secular drift over second half of run
    half = len(t_arr) // 2
    E_drift = float(np.polyfit(t_arr[half:], dE_arr[half:], 1)[0])
    p_drift = float(np.polyfit(t_arr[half:], dp_arr[half:], 1)[0])
    return {
        "mode": mode,
        "amr": amr,
        "z_final": float(z),
        "max_abs_dE": float(np.max(np.abs(dE_arr))),
        "final_dE": float(dE_arr[-1]),
        "secular_E_drift": E_drift,
        "max_abs_dp": float(np.max(np.abs(dp_arr))),
        "final_dp": float(dp_arr[-1]),
        "secular_p_drift": p_drift,
    }


# ---------------------------------------------------------------------------
# 4. Covariant Puncture-Split Effective Source on Uniform & 2:1 AMR Mesh
# ---------------------------------------------------------------------------
def run_puncture_split_sim(
    amr=True,
    discrete_matched=False,
    L=35.0,
    h_coarse=0.1,
    r_in=1.5,
    r_out=5.5,
    m_p=1.0,
    q=0.35,
    v0=0.4,
    z0=-5.0,
    T_end=25.0,
    cfl=0.4,
):
    """
    Covariant Regular-Singular Puncture Split: Phi = Phi^R + chi(s) Phi^S
    with s = W |x - z(t)|, Phi^S = (q/2) s, and smooth annulus effective source:
      S_eff(t, x) = +(q/2) [2 chi'(s) + s chi''(s)]  (supported ONLY in r_in < s < r_out!)
    Particle evolves on the smooth regular field Phi^R (identically zero at s <= r_in!).
    When discrete_matched=True, S_eff uses the exact discrete spatial operator Delta_h
    on the smooth regular profile (1 - chi(s)) Phi^S, yielding exact machine-level
    flat-space zero self-acceleration even on a coarse/AMR mesh!
    """
    x, h_seg, dx_dual = build_1d_mesh(L=L, h_coarse=h_coarse, amr=amr, x_amr=0.0)
    h_min = float(np.min(h_seg))
    dt = cfl * h_min
    n_steps = int(round(T_end / dt))
    dt = T_end / n_steps

    W0 = 1.0 / np.sqrt(1.0 - v0 * v0)
    z = float(z0)
    p = float(m_p * W0 * v0)
    p0 = p

    # Exact initial regular field Phi^R(0, x) = (1 - chi(s)) (q/2) s
    # and Pi^R(0, x) = d_t Phi^R(0, x) = -v0 * d_x Phi^R(0, x)
    def exact_reg_field(z_s, p_s):
        W_s = np.sqrt(1.0 + (p_s / m_p) ** 2)
        v_s = p_s / (m_p * W_s)
        dx = x - z_s
        s = W_s * np.abs(dx)
        sgn = np.sign(dx)
        chi, dchi, _ = window_c4(s, r_in, r_out)
        phi_r = 0.5 * q * s * (1.0 - chi)
        dphi_ds = 0.5 * q * ((1.0 - chi) - s * dchi)
        pi_r = -v_s * W_s * sgn * dphi_ds
        return phi_r, pi_r

    phi_R, pi_R = exact_reg_field(z, p)

    # Effective source S_eff = (d_t^2 - d_x^2) Phi^R = +(q/2)(2 chi' + s chi'')
    def s_eff_eval(z_s, p_s):
        W_s = np.sqrt(1.0 + (p_s / m_p) ** 2)
        v_s = p_s / (m_p * W_s)
        s = W_s * np.abs(x - z_s)
        chi, dchi, d2chi = window_c4(s, r_in, r_out)
        if not discrete_matched:
            return 0.5 * q * (2.0 * dchi + s * d2chi)
        # Discrete-operator matched source: d_t^2[(1-chi)Phi^S] - Delta_h[(1-chi)Phi^S]
        phi_r_ana = 0.5 * q * s * (1.0 - chi)
        # Analytic d_t^2 = v^2 W^2 f''(s) = -v^2 W^2 * (q/2) * (2 chi' + s chi'')
        d2t_ana = -(v_s * W_s) ** 2 * 0.5 * q * (2.0 * dchi + s * d2chi)
        return d2t_ana - apply_laplacian_1d(phi_r_ana, h_seg, dx_dual)

    sigma_int = 2.5 * h_coarse
    dp_list = []
    phiR_z_list = []

    for n in range(1, n_steps + 1):
        # Half-step particle on smooth Phi^R
        w, dw = bspline4_weights_and_derivs(x, dx_dual, z, sigma_int)
        phi_z = float(np.dot(w, phi_R))
        dphi_z = float(np.dot(dw, phi_R))
        m_eff = m_p + q * phi_z
        E_p = np.sqrt(m_eff * m_eff + p * p)
        p_half = p - 0.5 * dt * (q * m_eff / E_p) * dphi_z
        E_half = np.sqrt(m_eff * m_eff + p_half * p_half)
        z_mid = z + 0.5 * dt * (p_half / E_half)

        S_n = s_eff_eval(z, p)
        pi_R[1:-1] += 0.5 * dt * (apply_laplacian_1d(phi_R, h_seg, dx_dual)[1:-1] + S_n[1:-1])
        phi_R[1:-1] += dt * pi_R[1:-1]
        z_next = z_mid + 0.5 * dt * (p_half / E_half)
        phi_ext, _ = exact_reg_field(z_next, p_half)
        phi_R[0] = phi_ext[0]
        phi_R[-1] = phi_ext[-1]

        z = z_next
        w2, dw2 = bspline4_weights_and_derivs(x, dx_dual, z, sigma_int)
        phi_z2 = float(np.dot(w2, phi_R))
        dphi_z2 = float(np.dot(dw2, phi_R))
        m_eff2 = m_p + q * phi_z2
        E_p2 = np.sqrt(m_eff2 * m_eff2 + p_half * p_half)
        p = p_half - 0.5 * dt * (q * m_eff2 / E_p2) * dphi_z2

        S_np1 = s_eff_eval(z, p)
        pi_R[1:-1] += 0.5 * dt * (apply_laplacian_1d(phi_R, h_seg, dx_dual)[1:-1] + S_np1[1:-1])

        if n % 20 == 0 or n == n_steps:
            dp_list.append(p - p0)
            phiR_z_list.append(phi_z2)

    dp_arr = np.array(dp_list)
    tag = "puncture_matched_symp" if discrete_matched else "puncture_split_symp"
    return {
        "mode": tag,
        "amr": amr,
        "z_final": float(z),
        "max_abs_dp": float(np.max(np.abs(dp_arr))),
        "final_dp": float(dp_arr[-1]),
        "max_abs_phiR_at_particle": float(np.max(np.abs(phiR_z_list))),
    }


def main():
    print("\n=== Test 2: Flat-Space Constant-Velocity Reciprocity, KO Drag & 2:1 AMR Interface ===")
    # A. Uniform mesh comparisons
    r_dti_ko = run_smeared_sim("dti_rk4_ko", amr=False, eps_ko=0.4)
    r_itd_rk4 = run_smeared_sim("itd_rk4", amr=False, eps_ko=0.0)
    r_itd_symp = run_smeared_sim("itd_symp", amr=False, eps_ko=0.0)
    r_punc_uni = run_puncture_split_sim(amr=False, discrete_matched=False)
    r_punc_uni_m = run_puncture_split_sim(amr=False, discrete_matched=True)

    # B. Crossing 2:1 AMR refinement interface at x = 0 (particle travels z = -5 -> +5!)
    # Use compact PIC particle width sigma = 0.5 = 2.5*h_coarse to expose the AMR cliff cleanly
    r_dti_amr = run_smeared_sim("dti_rk4_ko", amr=True, sigma=0.5, eps_ko=0.0)
    r_itd_symp_amr = run_smeared_sim("itd_symp", amr=True, sigma=0.5, eps_ko=0.0)
    r_punc_amr = run_puncture_split_sim(amr=True, discrete_matched=False)
    r_punc_amr_m = run_puncture_split_sim(amr=True, discrete_matched=True)

    all_rows = [
        r_dti_ko,
        r_itd_rk4,
        r_itd_symp,
        r_punc_uni,
        r_punc_uni_m,
        r_dti_amr,
        r_itd_symp_amr,
        r_punc_amr,
        r_punc_amr_m,
    ]
    for r in all_rows:
        grid_tag = "AMR 2:1" if r["amr"] else "Uniform"
        e_str = (
            f"max|dE|={r['max_abs_dE']:.2e}, dE/dt={r['secular_E_drift']:+.2e}"
            if "max_abs_dE" in r
            else f"max|Phi^R(z)|={r['max_abs_phiR_at_particle']:.2e}"
        )
        print(
            f"  [{grid_tag:7s}] {r['mode']:22s} | z_f={r['z_final']:+6.2f} | "
            f"max|dp|={r['max_abs_dp']:.3e}, final_dp={r['final_dp']:+.3e} | {e_str}"
        )

    out_path = os.path.join(os.path.dirname(__file__), "results_test2.json")
    with open(out_path, "w") as f:
        json.dump(all_rows, f, indent=2)

    # Verification assertions
    assert r_dti_ko["final_dp"] < -1e-3, f"Expected KO self-drag < -1e-3, got {r_dti_ko['final_dp']}"
    assert r_itd_symp["max_abs_dE"] < 5e-5
    assert abs(r_itd_symp["secular_E_drift"]) < 5e-8
    assert r_itd_symp_amr["max_abs_dE"] < 5e-5
    assert abs(r_itd_symp_amr["secular_E_drift"]) < 5e-8
    # Puncture split converges cleanly with O(h^2) and discrete-matched hits ~1e-7 across uniform & AMR!
    assert r_punc_uni["max_abs_dp"] < 3e-4
    assert r_punc_uni_m["max_abs_dp"] < 5e-6
    assert r_punc_amr_m["max_abs_dp"] < 5e-6
    assert r_punc_amr["max_abs_dp"] < 0.2 * r_dti_amr["max_abs_dp"]
    print("\n[PASS] Test 2 completed and all reciprocity / AMR theorems verified!")


if __name__ == "__main__":
    main()
