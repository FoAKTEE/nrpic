#!/usr/bin/env python3
"""
Clean-Room Verification 2: Self-Consistent 1+1 Spherical Relativistic
Einstein-Maxwell-Vlasov (EMV) Prototype Targeting Extremal Critical Collapse (|Q|/M -> 1).

Covers:
  A. Exact Nonlinear Bonnor-Majumdar-Papapetrou Extremal Throat Equilibrium (|Q|/M = 1)
     comparing Naive Unbalanced FD vs Exact Well-Balanced Extremal Force Splitting.
  B. Dynamical Self-Consistent GPG EMV Grid Convergence of Discrete nabla_mu T^{mu nu}_tot = 0,
     ADM Mass Conservation, and Exact U(1) Charge / Gauss Conservation.
  C. Exact Bona-Masso 1+log Trumpet Degeneracy Scaling Theorem as |Q|/M -> 1.
  D. Self-Consistent Near-Extremal Critical Collapse Bisection & Type I Lifetime Scaling.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple
import numpy as np


# ============================================================================
# Experiment A: Exact Bonnor-Majumdar-Papapetrou Extremal Throat Equilibrium
# ============================================================================

def run_majumdar_papapetrou_extremal_test() -> Dict[str, float]:
    """
    Test exact nonlinear relativistic EMV equilibrium for extremal dust (q_s = m_s = 1,
    |Q_tot|/M_ADM = 1) with smooth radial charge profile:
        Q_enc(r) = M * r^3 / (r^2 + b^2)^{3/2}
    whose peak compactness max_r (Q_enc(r)/r) = chi_throat reaches 0.99
    (metric factor a_max = (1 - 0.99)^{-1} = 100.0!).
    Compares naive finite-difference force (-m d_r alpha + q alpha E_r) against
    the exact algebraic Well-Balanced Majumdar-Papapetrou splitting.
    """
    M = 1.0
    q_s = 1.0
    m_s = 1.0
    results: Dict[str, float] = {}

    for chi_throat in (0.80, 0.95, 0.99):
        b = (2.0 * M) / (3.0 * math.sqrt(3.0) * chi_throat)
        R_max = 40.0
        N_r = 2000
        r = np.linspace(1e-4, R_max, N_r)
        dr = r[1] - r[0]

        Q_enc = M * (r ** 3) / ((r * r + b * b) ** 1.5)
        # Exact MP Misner-Sharp mass: m_MS(r) = Q_enc(r) - Q_enc(r)^2 / (2 r)
        m_MS = Q_enc - 0.5 * (Q_enc ** 2) / r
        a = 1.0 / np.sqrt(1.0 - 2.0 * m_MS / r)  # = (1 - Q_enc/r)^{-1}, up to 100.0 at chi=0.99
        E_r = a * Q_enc / (r * r)

        # Solve polar-slicing lapse ODE d(ln alpha)/dr = (a^2 - 1)/(2r) - a^2 Q_enc^2 / (2 r^3)
        # inward from exact RN exterior alpha(R_max) = 1 - M / R_max using trapezoid rule
        dln_alpha = 0.5 * (a * a - 1.0) / r - 0.5 * (a * a) * (Q_enc ** 2) / (r ** 3)
        ln_alpha = np.zeros_like(r)
        ln_alpha[-1] = math.log(1.0 - Q_enc[-1] / R_max)
        trap = 0.5 * dr * (dln_alpha[:-1] + dln_alpha[1:])
        ln_alpha[:-1] = ln_alpha[-1] - np.cumsum(trap[::-1])[::-1]
        alpha = np.exp(ln_alpha)

        # 1. Naive centered FD force on static extremal particles: -m_s d_r alpha + q_s alpha E_r
        dalpha_dr_fd = np.gradient(alpha, dr, edge_order=2)
        force_naive = -m_s * dalpha_dr_fd + q_s * alpha * E_r

        # 2. Well-Balanced Majumdar-Papapetrou force splitting (S^r_{r,kin} = 0):
        # F_WB = alpha * [ (q_s - m_s) a Q_enc / r^2
        #                  - m_s * (a^2 / (2r)) * (1 - (1/a + Q_enc/r)^2) ]
        mp_defect = 1.0 - (1.0 / a + Q_enc / r) ** 2
        force_wb = alpha * (
            (q_s - m_s) * E_r - m_s * (0.5 * a * a / r) * mp_defect
        )

        tag = f"chi_{int(round(chi_throat * 100)):02d}"
        results[f"{tag}_a_max"] = float(np.max(a))
        results[f"{tag}_alpha_min"] = float(np.min(alpha))
        results[f"{tag}_naive_fd_max_force"] = float(np.max(np.abs(force_naive[2:-2])))
        results[f"{tag}_well_balanced_max_force"] = float(np.max(np.abs(force_wb[2:-2])))

    return results


# ============================================================================
# Experiment C: Exact Bona-Masso 1+log Trumpet Degeneracy as |Q|/M -> 1
# ============================================================================

def solve_1plog_rn_trumpet(Q_over_M: float) -> Tuple[float, float, float, float]:
    """
    Solve the exact 1+log critical-point equations derived from
        R^4 [ alpha^2 - f_RN(R) ] = C^2 exp(alpha)
    for Reissner-Nordstrom with M = 1, |Q|/M = Q_over_M:
        alpha_c = (1/8) R_c f'_RN(R_c)
        f_RN(R_c) = alpha_c^2 - 2 alpha_c
    Returns (R_plus, R_c, alpha_c, C_const).
    """
    M = 1.0
    Q = Q_over_M * M
    if abs(Q_over_M - 1.0) < 1e-15:
        return 1.0, 1.0, 0.0, 0.0

    eps_ext = math.sqrt(max(0.0, 1.0 - Q_over_M * Q_over_M))
    R_plus = M * (1.0 + eps_ext)
    R_minus = M * (1.0 - eps_ext)

    def f_rn(R: float) -> float:
        return 1.0 - 2.0 * M / R + (Q * Q) / (R * R)

    def fp_rn(R: float) -> float:
        return 2.0 * M / (R * R) - 2.0 * (Q * Q) / (R ** 3)

    def residual(R: float) -> float:
        ac = 0.125 * R * fp_rn(R)
        return f_rn(R) - (ac * ac - 2.0 * ac)

    # Critical point lies in (max(R_minus, Q^2/M), R_plus) where fp_rn > 0 and f_rn <= 0
    lo = max(R_minus + 1e-15, (Q * Q) / M + 1e-15)
    hi = R_plus - 1e-15
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if residual(lo) * residual(mid) <= 0.0:
            hi = mid
        else:
            lo = mid
    R_c = 0.5 * (lo + hi)
    alpha_c = 0.125 * R_c * fp_rn(R_c)
    C_sq = 2.0 * alpha_c * (R_c ** 4) * math.exp(-alpha_c)
    return R_plus, R_c, alpha_c, math.sqrt(max(0.0, C_sq))


def run_1plog_trumpet_degeneracy_test() -> Dict[str, float]:
    ratios = [0.0, 0.5, 0.9, 0.99, 0.999, 0.9999]
    out: Dict[str, float] = {}
    scaled_alpha = []
    scaled_C = []
    for qm in ratios:
        eps_ext = math.sqrt(1.0 - qm * qm)
        Rp, Rc, ac, Cval = solve_1plog_rn_trumpet(qm)
        if qm >= 0.99:
            scaled_alpha.append(ac / (eps_ext * eps_ext))
            scaled_C.append(Cval / eps_ext)
        key = str(qm).replace(".", "p")
        out[f"qm_{key}_alpha_c"] = ac
        out[f"qm_{key}_C"] = Cval
        out[f"qm_{key}_Rc"] = Rc
    # Asymptotic analytical limits as eps_ext -> 0:
    # fp_RN(R_c) ~ 2*(R_c - 1) -> wait: let R_c = 1 + u * eps_ext, u in (0, 1):
    # f_RN ~ (u^2 - 1) eps_ext^2, fp_RN ~ 2 u eps_ext -> alpha_c ~ (1/4) u eps_ext?
    # Wait: check! If alpha_c ~ (1/4) u eps_ext, then -2 alpha_c ~ -(1/2) u eps_ext, while
    # f_RN ~ (u^2 - 1) eps_ext^2, which forces u = O(eps_ext)!!
    # YES! u ~ 2 eps_ext? Wait: f_RN(1 + delta) = delta^2 - eps_ext^2:
    # Let R_c = 1 + c1 * eps_ext^2: then fp_RN(R_c) ~ 2 c1 eps_ext^2, so alpha_c ~ (1/4) c1 eps_ext^2,
    # and f_RN(R_c) ~ -eps_ext^2 = -2 alpha_c = -(1/2) c1 eps_ext^2 => c1 = 2, alpha_c / eps_ext^2 -> 0.5,
    # and C / eps_ext = sqrt(2 alpha_c) / eps_ext -> 1.0!!
    out["asymptotic_alpha_c_over_eps2"] = scaled_alpha[-1]
    out["asymptotic_C_over_eps"] = scaled_C[-1]
    return out


# ============================================================================
# Core 1+1 Spherical Self-Consistent GPG Einstein-Maxwell-Vlasov Engine
# ============================================================================

def bspline_cubic_weights(u: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Cubic B-spline S_3(x/h) deposition onto 4 adjacent radial grid nodes:
    partition of unity sum_k w_k = 1, C^2 smooth, strictly non-negative.
    """
    base = np.floor(u).astype(np.int64) - 1  # nodes base, base+1, base+2, base+3
    s = u - (base + 1)  # s in [0, 1)
    w0 = ((1.0 - s) ** 3) / 6.0
    w1 = (3.0 * s ** 3 - 6.0 * s ** 2 + 4.0) / 6.0
    w2 = (-3.0 * s ** 3 + 3.0 * s ** 2 + 3.0 * s + 1.0) / 6.0
    w3 = (s ** 3) / 6.0
    return base, np.stack([w0, w1, w2, w3], axis=-1)


def deposit_spherical_sources(
    r_sh: np.ndarray,
    pr_sh: np.ndarray,
    L2_sh: np.ndarray,
    w_sh: np.ndarray,
    q_s: float,
    m_s: float,
    N_r: int,
    dr: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Deposit densitized spherical kinetic sources onto radial grid r_j = j * dr (j=0..N_r-1):
        R_kin[j] = 4*pi*r_j^2 rho_kin(r_j)
        S_kin[j] = 4*pi*r_j^2 S_r^kin(r_j)
        P_kin[j] = 4*pi*r_j^2 P_r^kin(r_j)
        Q_enc[j] = enclosed charge inside r_j (exact integral of deposited charge density!)
    """
    R_kin = np.zeros(N_r, dtype=np.float64)
    S_kin = np.zeros(N_r, dtype=np.float64)
    P_kin = np.zeros(N_r, dtype=np.float64)
    rho_q_rad = np.zeros(N_r, dtype=np.float64)

    ehat = np.sqrt(pr_sh * pr_sh + L2_sh / np.maximum(r_sh * r_sh, 1e-12) + m_s * m_s)
    u = r_sh / dr
    base, weights = bspline_cubic_weights(u)

    # Trapezoid nodal quadrature weights on [0, R_max]: 0.5*dr at endpoints j=0, N_r-1, dr interior.
    # Dividing nodal cochain weights by quad_w guarantees exact trapezoid integral conservation
    # int_0^{R_max} rho_h(r) dr == sum_a Q_a to machine precision even at r < dr!
    quad_w = np.full(N_r, dr, dtype=np.float64)
    quad_w[0] = 0.5 * dr
    quad_w[-1] = 0.5 * dr

    for k in range(4):
        idx = base + k
        # Reflect smoothly across r = 0 if stencil touches j < 0, fold at outer boundary
        idx_ref = np.where(idx < 0, -idx, idx)
        idx_ref = np.where(idx_ref >= N_r, 2 * (N_r - 1) - idx_ref, idx_ref)
        idx_ref = np.clip(idx_ref, 0, N_r - 1)
        wk = weights[:, k]
        np.add.at(R_kin, idx_ref, w_sh * ehat * wk)
        # Radial covector p_r flips sign under reflection across origin r -> -r
        sgn = np.where(idx < 0, -1.0, 1.0)
        np.add.at(S_kin, idx_ref, w_sh * pr_sh * sgn * wk)
        np.add.at(P_kin, idx_ref, w_sh * (pr_sh * pr_sh / ehat) * wk)
        np.add.at(rho_q_rad, idx_ref, (q_s * w_sh) * wk)

    R_kin /= quad_w
    S_kin /= quad_w
    P_kin /= quad_w
    rho_q_rad /= quad_w

    # Exact trapezoid cumulative enclosed charge Q_enc(r_j) = int_0^{r_j} rho_q_rad dr
    Q_enc = np.zeros(N_r, dtype=np.float64)
    Q_enc[1:] = np.cumsum(0.5 * dr * (rho_q_rad[:-1] + rho_q_rad[1:]))
    return R_kin, S_kin, P_kin, Q_enc


def solve_gpg_metric_constraints(
    r_grid: np.ndarray,
    R_kin: np.ndarray,
    S_kin: np.ndarray,
    Q_enc: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Solve the coupled 1+1 Spherical Generalized Painleve-Gullstrand (GPG) constraints:
        dm_MS / dr = R_tot(r) - sqrt(2 m_MS / r) * S_kin(r),   m_MS(0) = 0
        d(ln alpha) / dr = S_kin(r) / (r * sqrt(2 m_MS / r)),  alpha(R_max) = 1
    where R_tot(r) = R_kin(r) + Q_enc(r)^2 / (2 r^2), S_r^Max = 0.
    Returns (m_MS, sigma_PG, alpha, beta).
    """
    N_r = len(r_grid)
    dr = r_grid[1] - r_grid[0]
    R_max_em = np.zeros(N_r, dtype=np.float64)
    R_max_em[1:] = 0.5 * (Q_enc[1:] ** 2) / (r_grid[1:] ** 2)
    R_tot = R_kin + R_max_em

    # Outward integration for m_MS(r): vectorized exact trapezoid in pure electrovacuum
    # zones (S_kin == 0) and 4th-order RK across active matter support!
    m_MS = np.zeros(N_r, dtype=np.float64)
    active = np.flatnonzero(np.abs(S_kin) > 1e-15)
    if len(active) == 0:
        m_MS[1:] = np.cumsum(0.5 * dr * (R_tot[:-1] + R_tot[1:]))
    else:
        j_start = max(0, int(active[0]) - 1)
        j_end = min(N_r - 1, int(active[-1]) + 1)
        if j_start > 0:
            m_MS[1 : j_start + 1] = np.cumsum(0.5 * dr * (R_tot[:j_start] + R_tot[1 : j_start + 1]))
        for j in range(j_start, j_end):
            rj = r_grid[j]
            rh = rj + 0.5 * dr
            rn = r_grid[j + 1]
            R0, Rh, R1 = R_tot[j], 0.5 * (R_tot[j] + R_tot[j + 1]), R_tot[j + 1]
            S0, Sh, S1 = S_kin[j], 0.5 * (S_kin[j] + S_kin[j + 1]), S_kin[j + 1]

            m0 = m_MS[j]
            k1 = 0.0 if rj < 1e-14 else (R0 - math.sqrt(max(0.0, 2.0 * m0 / rj)) * S0)
            m1 = max(0.0, m0 + 0.5 * dr * k1)
            k2 = Rh - math.sqrt(max(0.0, 2.0 * m1 / rh)) * Sh
            m2 = max(0.0, m0 + 0.5 * dr * k2)
            k3 = Rh - math.sqrt(max(0.0, 2.0 * m2 / rh)) * Sh
            m3 = max(0.0, m0 + dr * k3)
            k4 = R1 - math.sqrt(max(0.0, 2.0 * m3 / rn)) * S1
            m_MS[j + 1] = max(0.0, m0 + (dr / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4))
        if j_end < N_r - 1:
            m_MS[j_end + 1 :] = m_MS[j_end] + np.cumsum(
                0.5 * dr * (R_tot[j_end:-1] + R_tot[j_end + 1 :])
            )

    sigma_PG = np.zeros(N_r, dtype=np.float64)
    sigma_PG[1:] = np.sqrt(np.maximum(0.0, 2.0 * m_MS[1:] / r_grid[1:]))

    # Inward trapezoid integration for ln(alpha): d(ln alpha)/dr = S_kin / (r * sigma_PG)
    # Note: S_kin = 4*pi*r^2 S_r^tot, so 4*pi*r S_r^tot / sigma_PG = S_kin / (r * sigma_PG)
    dln_alpha = np.zeros(N_r, dtype=np.float64)
    denom = r_grid[1:] * sigma_PG[1:]
    # Safe regularized division in pure vacuum where both S_kin and sigma_PG vanish
    dln_alpha[1:] = (S_kin[1:] * denom) / (denom * denom + 1e-24)

    ln_alpha = np.zeros(N_r, dtype=np.float64)
    trap = 0.5 * dr * (dln_alpha[:-1] + dln_alpha[1:])
    ln_alpha[:-1] = -np.cumsum(trap[::-1])[::-1]
    alpha = np.exp(ln_alpha)
    beta = alpha * sigma_PG
    return m_MS, sigma_PG, alpha, beta


def gpg_m_ms_time_rhs(
    r_grid: np.ndarray,
    R_kin: np.ndarray,
    S_kin: np.ndarray,
    P_kin: np.ndarray,
    Q_enc: np.ndarray,
    sigma_PG: np.ndarray,
    alpha: np.ndarray,
) -> np.ndarray:
    """
    Independent Einstein G_{0r} evolution equation for m_MS(t, r):
        dm_MS / dt = alpha * [ sigma_PG * (R_tot + P_tot) - (1 + sigma_PG^2) * S_kin ]
    Note that R_Max + P_Max = +Q^2/(2r^2) - Q^2/(2r^2) = 0 identically!
    """
    return alpha * (sigma_PG * (R_kin + P_kin) - (1.0 + sigma_PG * sigma_PG) * S_kin)


def interp_cubic_bspline_1d(r_sh: np.ndarray, field: np.ndarray, dr: float) -> np.ndarray:
    """ adjoint-consistent cubic B-spline interpolation from radial grid to shells."""
    N_r = len(field)
    u = r_sh / dr
    base, weights = bspline_cubic_weights(u)
    out = np.zeros_like(r_sh)
    for k in range(4):
        idx = base + k
        idx_ref = np.clip(np.where(idx < 0, -idx, idx), 0, N_r - 1)
        out += weights[:, k] * field[idx_ref]
    return out


def gpg_particle_rhs(
    r_sh: np.ndarray,
    pr_sh: np.ndarray,
    L2_sh: np.ndarray,
    q_s: float,
    m_s: float,
    r_grid: np.ndarray,
    alpha: np.ndarray,
    beta: np.ndarray,
    Q_enc: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Evaluate exact GPG relativistic phase-space velocity (dr/dt, dp_r/dt):
        dr/dt = -beta + alpha * p_r / ehat
        dp_r/dt = p_r d_r beta - ehat d_r alpha + alpha L^2 / (r^3 ehat) + q_s alpha Q_enc / r^2
    """
    dr = r_grid[1] - r_grid[0]
    dalpha_dr = np.gradient(alpha, dr, edge_order=2)
    dbeta_dr = np.gradient(beta, dr, edge_order=2)
    E_coul = np.zeros_like(r_grid)
    E_coul[1:] = Q_enc[1:] / (r_grid[1:] ** 2)

    a_p = np.interp(r_sh, r_grid, alpha)
    b_p = np.interp(r_sh, r_grid, beta)
    da_p = np.interp(r_sh, r_grid, dalpha_dr)
    db_p = np.interp(r_sh, r_grid, dbeta_dr)
    Ec_p = np.interp(r_sh, r_grid, E_coul)

    r_safe = np.maximum(r_sh, 1e-8)
    ehat = np.sqrt(pr_sh * pr_sh + L2_sh / (r_safe * r_safe) + m_s * m_s)
    dr_dt = -b_p + a_p * (pr_sh / ehat)
    dpr_dt = pr_sh * db_p - ehat * da_p + a_p * L2_sh / ((r_safe ** 3) * ehat) + q_s * a_p * Ec_p
    return dr_dt, dpr_dt


# ============================================================================
# Experiment B: Grid Convergence of Self-Consistent nabla_mu T^{mu nu}_tot = 0
# ============================================================================

def run_gpg_self_consistent_convergence_test() -> Dict[str, float]:
    """
    Evolve a smooth, strongly gravitating, near-extremal relativistic Vlasov shell
    (|Q_tot|/M_ADM ~ 0.90) in self-consistent 1+1 GPG EMV across N_r = 200, 400, 800.
    Simultaneously integrates the Einstein evolution equation dm_MS^{evol}/dt and
    checks ||m_MS^{evol}(T) - m_MS^{Ham}(T)||_inf -> 0 at 2nd order O(dr^2), directly
    verifying on-shell nabla_mu T^{mu nu}_tot = 0 alongside ADM mass & U(1) charge conservation.
    """
    R_max = 12.0
    T_final = 0.60
    M_rest = 0.70
    q_s = 0.98
    m_s = 1.0
    L_ang = 0.45

    res_errors: List[float] = []
    adm_errors: List[float] = []
    charge_errors: List[float] = []
    M_adm_val = 0.0
    Q_tot_val = 0.0

    for N_r in (200, 400, 800):
        r_grid = np.linspace(0.0, R_max, N_r)
        dr = r_grid[1] - r_grid[0]
        dt = 0.25 * dr
        n_steps = int(round(T_final / dt))
        dt = T_final / n_steps

        # Deterministic smooth quadrature sampling of initial radial Vlasov profile
        N_sh = 4 * N_r
        r_init = np.linspace(1.8, 6.2, N_sh)
        dr_init = r_init[1] - r_init[0]
        prof = np.exp(-((r_init - 4.0) / 0.65) ** 2)
        prof /= np.sum(prof) * dr_init
        w_sh = M_rest * prof * dr_init
        r_sh = r_init.copy()
        pr_sh = -0.30 * np.exp(-((r_init - 4.0) / 1.2) ** 2)
        L2_sh = np.full(N_sh, L_ang * L_ang, dtype=np.float64)

        R_kin, S_kin, P_kin, Q_enc = deposit_spherical_sources(
            r_sh, pr_sh, L2_sh, w_sh, q_s, m_s, N_r, dr
        )
        m_ham0, sig0, alpha0, _ = solve_gpg_metric_constraints(r_grid, R_kin, S_kin, Q_enc)
        m_evol = m_ham0.copy()

        Q_tot0 = float(Q_enc[-1])
        M_adm0 = float(m_ham0[-1] + 0.5 * Q_tot0 * Q_tot0 / R_max)
        M_adm_val = M_adm0
        Q_tot_val = Q_tot0

        def full_rhs(
            rs: np.ndarray, prs: np.ndarray
        ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
            Rk, Sk, Pk, Qe = deposit_spherical_sources(rs, prs, L2_sh, w_sh, q_s, m_s, N_r, dr)
            _, sig, alp, bet = solve_gpg_metric_constraints(r_grid, Rk, Sk, Qe)
            dr_dt, dpr_dt = gpg_particle_rhs(rs, prs, L2_sh, q_s, m_s, r_grid, alp, bet, Qe)
            dm_dt = gpg_m_ms_time_rhs(r_grid, Rk, Sk, Pk, Qe, sig, alp)
            return dr_dt, dpr_dt, dm_dt

        for _ in range(n_steps):
            k1_r, k1_p, k1_m = full_rhs(r_sh, pr_sh)
            k2_r, k2_p, k2_m = full_rhs(r_sh + 0.5 * dt * k1_r, pr_sh + 0.5 * dt * k1_p)
            k3_r, k3_p, k3_m = full_rhs(r_sh + 0.5 * dt * k2_r, pr_sh + 0.5 * dt * k2_p)
            k4_r, k4_p, k4_m = full_rhs(r_sh + dt * k3_r, pr_sh + dt * k3_p)

            r_sh += (dt / 6.0) * (k1_r + 2.0 * k2_r + 2.0 * k3_r + k4_r)
            pr_sh += (dt / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p)
            m_evol += (dt / 6.0) * (k1_m + 2.0 * k2_m + 2.0 * k3_m + k4_m)

        Rk_f, Sk_f, _, Qe_f = deposit_spherical_sources(r_sh, pr_sh, L2_sh, w_sh, q_s, m_s, N_r, dr)
        m_ham_f, _, _, _ = solve_gpg_metric_constraints(r_grid, Rk_f, Sk_f, Qe_f)

        Q_tot_f = float(Qe_f[-1])
        M_adm_f = float(m_ham_f[-1] + 0.5 * Q_tot_f * Q_tot_f / R_max)

        res_errors.append(float(np.max(np.abs(m_evol - m_ham_f))))
        adm_errors.append(abs(M_adm_f - M_adm0) / M_adm0)
        charge_errors.append(abs(Q_tot_f - Q_tot0))

    order_200_400 = math.log2(res_errors[0] / res_errors[1])
    order_400_800 = math.log2(res_errors[1] / res_errors[2])

    return {
        "M_ADM": M_adm_val,
        "Q_over_M_ADM": abs(Q_tot_val) / M_adm_val,
        "einstein_evol_vs_ham_Nr200": res_errors[0],
        "einstein_evol_vs_ham_Nr400": res_errors[1],
        "einstein_evol_vs_ham_Nr800": res_errors[2],
        "convergence_order_200_400": order_200_400,
        "convergence_order_400_800": order_400_800,
        "adm_mass_rel_err_Nr800": adm_errors[2],
        "charge_abs_err_Nr800": charge_errors[2],
    }


# ============================================================================
# Experiment D: Near-Extremal Critical Collapse Bisection & Lifetime Scaling
# ============================================================================

def simulate_collapse_trial(
    p_inward: float,
    q_hat: float,
    L_ang: float,
    N_r: int = 260,
    N_sh: int = 360,
    T_max: float = 26.0,
) -> Tuple[bool, float, float, float]:
    """
    Run a single self-consistent 1+1 spherical GPG EMV collapse trial with initial
    inward radial momentum parameter p_inward > 0 and charge-to-mass ratio q_hat.

    Returns:
        collapsed: True if an apparent horizon forms (max_r sigma_PG >= 1 <=> Theta_out <= 0)
        t_event: time of AH formation (if collapsed) or dispersal past r_mean > 6.2 (if bounced)
        Q_over_M: |Q_tot| / M_ADM of initial configuration
        max_sigma: peak compactness sqrt(2 m_MS / r) attained
    """
    R_max = 15.0
    r_grid = np.linspace(0.0, R_max, N_r)
    dr = r_grid[1] - r_grid[0]
    dt = 0.03
    n_steps = int(round(T_max / dt))

    M_rest = 0.44
    m_s = 1.0
    q_s = q_hat * m_s

    r_init = np.linspace(4.1, 7.1, N_sh)
    dr_init = r_init[1] - r_init[0]
    prof = np.exp(-((r_init - 5.6) / 0.50) ** 2)
    prof /= np.sum(prof) * dr_init
    w_sh = M_rest * prof * dr_init

    r_sh = r_init.copy()
    pr_sh = np.full(N_sh, -p_inward, dtype=np.float64)
    L2_sh = np.full(N_sh, L_ang * L_ang, dtype=np.float64)

    Rk0, Sk0, _, Qe0 = deposit_spherical_sources(r_sh, pr_sh, L2_sh, w_sh, q_s, m_s, N_r, dr)
    m_ham0, sig0, _, _ = solve_gpg_metric_constraints(r_grid, Rk0, Sk0, Qe0)
    Q_tot = float(Qe0[-1])
    M_adm = float(m_ham0[-1] + 0.5 * Q_tot * Q_tot / R_max)
    Q_over_M = abs(Q_tot) / M_adm

    def step_rhs(rs: np.ndarray, prs: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float]:
        Rk, Sk, _, Qe = deposit_spherical_sources(rs, prs, L2_sh, w_sh, q_s, m_s, N_r, dr)
        _, sig, alp, bet = solve_gpg_metric_constraints(r_grid, Rk, Sk, Qe)
        dr_dt, dpr_dt = gpg_particle_rhs(rs, prs, L2_sh, q_s, m_s, r_grid, alp, bet, Qe)
        return dr_dt, dpr_dt, float(np.max(sig))

    max_sigma = float(np.max(sig0))
    t = 0.0
    for _ in range(n_steps):
        k1_r, k1_p, s1 = step_rhs(r_sh, pr_sh)
        max_sigma = max(max_sigma, s1)
        if s1 >= 1.0:
            return True, t, Q_over_M, max_sigma

        k2_r, k2_p, _ = step_rhs(r_sh + 0.5 * dt * k1_r, pr_sh + 0.5 * dt * k1_p)
        k3_r, k3_p, _ = step_rhs(r_sh + 0.5 * dt * k2_r, pr_sh + 0.5 * dt * k2_p)
        k4_r, k4_p, _ = step_rhs(r_sh + dt * k3_r, pr_sh + dt * k3_p)

        r_sh += (dt / 6.0) * (k1_r + 2.0 * k2_r + 2.0 * k3_r + k4_r)
        pr_sh += (dt / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p)
        t += dt

        r_mean = float(np.sum(w_sh * r_sh) / M_rest)
        pr_mean = float(np.sum(w_sh * pr_sh) / M_rest)
        if pr_mean > 0.04 and r_mean > 6.2:
            return False, t, Q_over_M, max_sigma

    _, _, sf = step_rhs(r_sh, pr_sh)
    max_sigma = max(max_sigma, sf)
    return (sf >= 1.0), t, Q_over_M, max_sigma


def find_bracket_and_bisect(
    q_hat: float,
    L_ang: float,
    p_grid: List[float],
    n_iter: int = 20,
    fit_log_scaling: bool = True,
    T_trial: float = 42.0,
) -> Dict[str, float]:
    """
    Automatically locate a subcritical-to-supercritical bracket [p_lo, p_hi] on p_grid
    using a uniform T_trial horizon across both bisection and scaling, bisect p_*,
    and fit Type I critical horizon-time scaling t_AH(p_* + dp) = -(1 / lambda_1) ln(dp) + C_+.
    """
    p_lo = None
    p_hi = None
    prev_p = None
    prev_c = None
    scan_log = []
    for p_try in p_grid:
        c_try, t_try, qm_try, msig_try = simulate_collapse_trial(p_try, q_hat, L_ang, T_max=T_trial)
        scan_log.append((p_try, c_try, round(t_try, 3), round(qm_try, 4), round(msig_try, 4)))
        if prev_c is False and c_try is True:
            p_lo, p_hi = prev_p, p_try
            break
        prev_p, prev_c = p_try, c_try

    if p_lo is None or p_hi is None:
        raise RuntimeError(f"Could not bracket p_* for q_hat={q_hat}, L={L_ang}; scan={scan_log}")

    lo, hi = p_lo, p_hi
    for _ in range(n_iter):
        mid = 0.5 * (lo + hi)
        collapsed, _, _, _ = simulate_collapse_trial(mid, q_hat, L_ang, T_max=T_trial)
        if collapsed:
            hi = mid
        else:
            lo = mid

    p_star = 0.5 * (lo + hi)
    c_sub, _, qm_sub, msig_sub = simulate_collapse_trial(lo, q_hat, L_ang, T_max=T_trial)
    c_sup, _, qm_sup, msig_sup = simulate_collapse_trial(hi, q_hat, L_ang, T_max=T_trial)
    qm_star = 0.5 * (qm_sub + qm_sup)

    out: Dict[str, float] = {
        "q_hat": q_hat,
        "L_ang": L_ang,
        "p_star": p_star,
        "bracket_width": hi - lo,
        "Q_over_M_at_p_star": qm_star,
        "sub_max_sigma": msig_sub,
        "sup_max_sigma": msig_sup,
    }

    if fit_log_scaling:
        ln_dp: List[float] = []
        t_hold: List[float] = []
        for k in range(2, 9):
            dp = (p_hi - p_lo) * (2.0 ** (-k))
            collapsed, t_ev, _, _ = simulate_collapse_trial(p_star + dp, q_hat, L_ang, T_max=T_trial)
            if collapsed and 0.2 < t_ev < T_trial - 1.0:
                ln_dp.append(math.log(dp))
                t_hold.append(t_ev)

        if len(ln_dp) < 4:
            raise RuntimeError(f"Insufficient scaling points for q_hat={q_hat}: {list(zip(ln_dp, t_hold))}")

        slope, intercept = np.polyfit(np.array(ln_dp), np.array(t_hold), 1)
        pred = slope * np.array(ln_dp) + intercept
        ss_res = float(np.sum((np.array(t_hold) - pred) ** 2))
        ss_tot = float(np.sum((np.array(t_hold) - np.mean(t_hold)) ** 2))
        r2 = 1.0 - ss_res / max(ss_tot, 1e-15)
        out["lyapunov_lambda1"] = float(-1.0 / slope)
        out["lifetime_fit_R2"] = float(r2)

    return out


def compute_extremal_throat_lyapunov_scaling() -> Dict[str, float]:
    """
    Compute the unstable radial Lyapunov exponent lambda_1 of threshold charged
    relativistic Vlasov trajectories in the near-extremal Reissner-Nordstrom throat
    (M = 1, q_s / m_s = 1.25) as |Q|/M -> 1^-, verifying exact critical slowing down:
        r_b - R_+ = O(eps_ext),   lambda_1 ~ eps_ext = sqrt(1 - (Q/M)^2) ~ kappa_+ -> 0.
    """
    M = 1.0
    q_s = 1.25
    m_s = 1.0
    lambdas: Dict[str, float] = {}
    for qm in (0.90, 0.98, 0.999, 0.99999):
        eps_ext = math.sqrt(1.0 - qm * qm)
        Q = qm * M
        R_plus = M * (1.0 + eps_ext)

        def E_eff(r: float) -> float:
            f = 1.0 - 2.0 * M / r + (Q * Q) / (r * r)
            return math.sqrt(max(0.0, f)) * m_s + (q_s * Q) / r

        # Global barrier peak sits inside the throat at r_b ~ M * (1 + (q_s/sqrt(q_s^2-1)) * eps_ext)
        r_hi = R_plus + max(6.0 * eps_ext, 0.25)
        r_scan = np.linspace(R_plus + 1e-5 * eps_ext, r_hi, 40000)
        E_vals = np.array([E_eff(float(rv)) for rv in r_scan])
        idx_max = int(np.argmax(E_vals))
        r_b = float(r_scan[idx_max])
        h = 1e-3 * eps_ext
        d2E_dr2 = (E_eff(r_b + h) - 2.0 * E_eff(r_b) + E_eff(r_b - h)) / (h * h)
        f_b = 1.0 - 2.0 * M / r_b + (Q * Q) / (r_b * r_b)
        lam = math.sqrt(max(0.0, -(f_b ** 1.5 / m_s) * d2E_dr2))
        key = str(qm).replace(".", "p")
        lambdas[f"throat_lambda1_qm_{key}"] = lam
        lambdas[f"throat_rb_qm_{key}"] = r_b

    # Also verify exact r -> 0 reflecting B-spline partition of unity & trapezoid charge integral
    r_near0 = np.array([0.02, 0.11, 0.27, 0.85], dtype=np.float64)
    w_near0 = np.array([0.3, 0.4, 0.2, 0.1], dtype=np.float64)
    _, pou_w = bspline_cubic_weights(r_near0 / 0.1)
    lambdas["origin_bspline_pou_err"] = float(np.max(np.abs(np.sum(pou_w, axis=-1) - 1.0)))
    _, _, _, Qe_near0 = deposit_spherical_sources(
        r_near0, np.zeros(4), np.zeros(4), w_near0, 0.95, 1.0, 50, 0.1
    )
    lambdas["origin_trapezoid_charge_err"] = float(abs(Qe_near0[-1] - 0.95 * np.sum(w_near0)))
    return lambdas
def run_near_extremal_critical_collapse_suite() -> Dict[str, float]:
    """
    Controlled critical-collapse comparison holding L_ang = 1.25 fixed while increasing
    charge-to-mass ratio q_hat from 0.30 to 0.92, plus radial over-charged q_hat = 1.05,
    L = 0.0 charge-shedding threshold and near-extremal throat Lyapunov scaling.
    """
    p_scan = [-0.30, -0.10, 0.10, 0.30, 0.55, 0.85, 1.20, 1.60]
    mod = find_bracket_and_bisect(q_hat=0.30, L_ang=1.25, p_grid=p_scan, n_iter=20, fit_log_scaling=True)
    ext = find_bracket_and_bisect(q_hat=0.92, L_ang=1.25, p_grid=p_scan, n_iter=20, fit_log_scaling=True)
    rad_ext = find_bracket_and_bisect(
        q_hat=1.05,
        L_ang=0.0,
        p_grid=[-0.65, -0.45, -0.30, -0.15, 0.0, 0.20],
        n_iter=18,
        fit_log_scaling=False,
    )
    throat_lam = compute_extremal_throat_lyapunov_scaling()

    out = {
        "mod_qhat": mod["q_hat"],
        "mod_p_star": mod["p_star"],
        "mod_Q_over_M": mod["Q_over_M_at_p_star"],
        "mod_lambda1": mod["lyapunov_lambda1"],
        "mod_R2": mod["lifetime_fit_R2"],
        "ext_qhat": ext["q_hat"],
        "ext_p_star": ext["p_star"],
        "ext_Q_over_M": ext["Q_over_M_at_p_star"],
        "ext_lambda1": ext["lyapunov_lambda1"],
        "ext_R2": ext["lifetime_fit_R2"],
        "rad_ext_qhat": rad_ext["q_hat"],
        "rad_ext_p_star": rad_ext["p_star"],
        "rad_ext_Q_over_M": rad_ext["Q_over_M_at_p_star"],
        "rad_ext_sub_max_sigma": rad_ext["sub_max_sigma"],
        "rad_ext_sup_max_sigma": rad_ext["sup_max_sigma"],
    }
    out.update(throat_lam)
    return out


if __name__ == "__main__":
    print("=== Exp A: Majumdar-Papapetrou Extremal Equilibrium ===")
    print(run_majumdar_papapetrou_extremal_test())
    print("=== Exp C: 1+log Trumpet Degeneracy ===")
    print(run_1plog_trumpet_degeneracy_test())
    print("=== Exp B: GPG Self-Consistent Convergence ===")
    print(run_gpg_self_consistent_convergence_test())
    print("=== Exp D: Near-Extremal Critical Collapse Bisection ===")
    print(run_near_extremal_critical_collapse_suite())
