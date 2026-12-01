#!/usr/bin/env python3
"""
Clean-Room Verification 1: 3D Curved-Spacetime Discrete Exterior Calculus (DEC)
Relativistic Vlasov-Maxwell Solver, AMR Coarse-Fine Refluxing, and Maxwell-Z4c
Hyperbolic Constraint Damping.

Operates strictly from mathematical first principles in geometrized units G = c = 1,
metric signature (-,+,+,+).
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple
import numpy as np


# ============================================================================
# 1. Dynamical Curved 3+1 Metric Testbed (Warped Shift + Off-Diagonal gamma_ij)
# ============================================================================

def eval_curved_metric(
    t: float, x: np.ndarray, y: np.ndarray, z: np.ndarray, L: float
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Smooth, periodic, strongly dynamical 3+1 spacetime metric on [0, L)^3
    featuring spatially & temporally varying lapse alpha, strong shift beta^i,
    and non-diagonal positive-definite spatial metric gamma_ij.

    Returns:
        alpha: (...)
        beta: (..., 3) contravariant shift beta^i
        gamma_dd: (..., 3, 3) covariant spatial metric gamma_ij
        gamma_uu: (..., 3, 3) contravariant spatial metric gamma^{ij}
        sqrt_gamma: (...) sqrt(det(gamma_ij))
    """
    k = 2.0 * math.pi / L
    kx, ky, kz = k * x, k * y, k * z
    wt = 0.7 * t

    alpha = 0.65 + 0.20 * np.sin(kx + wt) * np.cos(ky - 0.5 * wt) + 0.08 * np.cos(kz + 1.3 * wt)

    bx = 0.22 * np.cos(ky + wt) + 0.07 * np.sin(kz - wt)
    by = -0.18 * np.sin(kx - 0.8 * wt) + 0.06 * np.cos(kz + wt)
    bz = 0.15 * np.sin(kx + ky + 0.6 * wt)
    beta = np.stack([bx, by, bz], axis=-1)

    # Construct strictly positive-definite off-diagonal gamma_ij = delta_ij + A_ik A_jk + diag
    gxx = 1.35 + 0.25 * np.cos(kx - wt) * np.sin(kz + 0.4 * wt)
    gyy = 1.25 + 0.22 * np.sin(ky + 0.9 * wt)
    gzz = 1.40 + 0.20 * np.cos(kz - 0.7 * wt)
    gxy = 0.16 * np.sin(kx + ky + wt)
    gxz = 0.12 * np.cos(kx - kz + 0.5 * wt)
    gyz = -0.14 * np.sin(ky + kz - 0.6 * wt)

    shape = x.shape
    gamma_dd = np.zeros(shape + (3, 3), dtype=np.float64)
    gamma_dd[..., 0, 0] = gxx
    gamma_dd[..., 1, 1] = gyy
    gamma_dd[..., 2, 2] = gzz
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


def single_particle_hamiltonian_kin(
    t: float, pos: np.ndarray, p_cov: np.ndarray, mass: float, L: float
) -> np.ndarray:
    """H_kin(t, x, p) = -beta^i p_i + alpha * sqrt(gamma^{jk} p_j p_k + m^2)."""
    alpha, beta, _, gamma_uu, _ = eval_curved_metric(
        t, pos[..., 0], pos[..., 1], pos[..., 2], L
    )
    p2 = np.einsum("...ij,...i,...j->...", gamma_uu, p_cov, p_cov)
    ehat = np.sqrt(p2 + mass * mass)
    return -np.einsum("...i,...i->...", beta, p_cov) + alpha * ehat


def single_particle_phase_velocity(
    t: float, pos: np.ndarray, p_cov: np.ndarray, mass: float, L: float, eps_fd: float = 1e-4
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute (dx^i/dt, -dH_kin/dx^i) for test particles on the curved 3+1 background
    using 4th-order centered spatial differencing of H_kin.
    """
    alpha, beta, _, gamma_uu, _ = eval_curved_metric(
        t, pos[..., 0], pos[..., 1], pos[..., 2], L
    )
    gp = np.einsum("...ij,...j->...i", gamma_uu, p_cov)
    p2 = np.einsum("...i,...i->...", p_cov, gp)
    ehat = np.sqrt(p2 + mass * mass)
    xdot = -beta + (alpha / ehat)[..., None] * gp

    grad_H = np.zeros_like(pos)
    for d in range(3):
        shift = np.zeros(3)
        shift[d] = eps_fd
        Hm2 = single_particle_hamiltonian_kin(t, pos - 2.0 * shift, p_cov, mass, L)
        Hm1 = single_particle_hamiltonian_kin(t, pos - shift, p_cov, mass, L)
        Hp1 = single_particle_hamiltonian_kin(t, pos + shift, p_cov, mass, L)
        Hp2 = single_particle_hamiltonian_kin(t, pos + 2.0 * shift, p_cov, mass, L)
        grad_H[..., d] = (-Hp2 + 8.0 * Hp1 - 8.0 * Hm1 + Hm2) / (12.0 * eps_fd)
    return xdot, -grad_H


# ============================================================================
# 2. Exact 3D Topological Whitney / Villasenor-Buneman Ray-Splitting Deposition
# ============================================================================

def deposit_charge_whitney0(
    pos: np.ndarray, charges: np.ndarray, N: int, dx: float
) -> np.ndarray:
    """
    Deposit densitized charge density tilde_rho = sqrt(gamma) * rho_q = J^0
    onto primal vertices (dual 3-cells) using Whitney 0-form (trilinear hat) basis.
    Normalized as density: sum(tilde_rho) * dx^3 = sum(charges).
    """
    rho = np.zeros((N, N, N), dtype=np.float64)
    inv_vol = 1.0 / (dx ** 3)
    u = (pos / dx) % N
    idx = np.floor(u).astype(np.int64) % N
    frac = u - np.floor(u)

    for a in (0, 1):
        wx = (1.0 - frac[:, 0]) if a == 0 else frac[:, 0]
        ix = (idx[:, 0] + a) % N
        for b in (0, 1):
            wy = (1.0 - frac[:, 1]) if b == 0 else frac[:, 1]
            iy = (idx[:, 1] + b) % N
            for c in (0, 1):
                wz = (1.0 - frac[:, 2]) if c == 0 else frac[:, 2]
                iz = (idx[:, 2] + c) % N
                np.add.at(rho, (ix, iy, iz), charges * wx * wy * wz * inv_vol)
    return rho


def _split_ray_cell_crossings_3d(x0: np.ndarray, x1: np.ndarray, dx: float) -> List[float]:
    """
    Return sorted parameters 0.0 = s_0 < s_1 < ... < s_m = 1.0 where the straight
    worldline segment X(s) = x0 + s*(x1 - x0) intersects primal grid planes x_d = m * dx.
    """
    cuts = [0.0, 1.0]
    for d in range(3):
        u0 = x0[d] / dx
        u1 = x1[d] / dx
        du = u1 - u0
        if abs(du) < 1e-15:
            continue
        lo = math.ceil(min(u0, u1))
        hi = math.floor(max(u0, u1))
        for m in range(lo, hi + 1):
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


def deposit_current_whitney1_exact(
    pos0: np.ndarray,
    pos1_unwrapped: np.ndarray,
    charges: np.ndarray,
    N: int,
    dx: float,
    dt: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Exact 3D Whitney 1-cochain line-integral current deposition:
        J^e_{n+1/2} = (1 / (dt * Area_dual)) * sum_p q_p int_{X_p^n}^{X_p^{n+1}} w_e^{(1)} . dX
    Uses exact quadratic integration (bar_A * bar_B + (1/12) * dA * dB) on each
    cell-contained sub-segment, guaranteeing discrete charge continuity
    (tilde_rho^{n+1} - tilde_rho^n)/dt + div_dual(J^{n+1/2}) = 0 to machine precision.
    """
    Jx = np.zeros((N, N, N), dtype=np.float64)
    Jy = np.zeros((N, N, N), dtype=np.float64)
    Jz = np.zeros((N, N, N), dtype=np.float64)
    scale = 1.0 / (dt * dx * dx)

    for p in range(pos0.shape[0]):
        q = charges[p] * scale
        x0 = pos0[p]
        x1 = pos1_unwrapped[p]
        cuts = _split_ray_cell_crossings_3d(x0, x1, dx)
        for m in range(len(cuts) - 1):
            sa, sb = cuts[m], cuts[m + 1]
            pa = x0 + sa * (x1 - x0)
            pb = x0 + sb * (x1 - x0)
            pmid = 0.5 * (pa + pb)

            cell = np.floor(pmid / dx).astype(np.int64)
            ix, iy, iz = int(cell[0] % N), int(cell[1] % N), int(cell[2] % N)

            ua = pa / dx - cell
            ub = pb / dx - cell
            du = ub - ua
            ubar = 0.5 * (ua + ub)

            # x-edges (i+1/2, j+a, k+b)
            for a in (0, 1):
                ay_bar = (1.0 - ubar[1]) if a == 0 else ubar[1]
                day = -du[1] if a == 0 else du[1]
                jy = (iy + a) % N
                for b in (0, 1):
                    bz_bar = (1.0 - ubar[2]) if b == 0 else ubar[2]
                    dbz = -du[2] if b == 0 else du[2]
                    kz = (iz + b) % N
                    Jx[ix, jy, kz] += q * du[0] * (ay_bar * bz_bar + (day * dbz) / 12.0)

            # y-edges (i+a, j+1/2, k+b)
            for a in (0, 1):
                ax_bar = (1.0 - ubar[0]) if a == 0 else ubar[0]
                dax = -du[0] if a == 0 else du[0]
                jx = (ix + a) % N
                for b in (0, 1):
                    bz_bar = (1.0 - ubar[2]) if b == 0 else ubar[2]
                    dbz = -du[2] if b == 0 else du[2]
                    kz = (iz + b) % N
                    Jy[jx, iy, kz] += q * du[1] * (ax_bar * bz_bar + (dax * dbz) / 12.0)

            # z-edges (i+a, j+b, k+1/2)
            for a in (0, 1):
                ax_bar = (1.0 - ubar[0]) if a == 0 else ubar[0]
                dax = -du[0] if a == 0 else du[0]
                jx = (ix + a) % N
                for b in (0, 1):
                    by_bar = (1.0 - ubar[1]) if b == 0 else ubar[1]
                    dby = -du[1] if b == 0 else du[1]
                    jy = (iy + b) % N
                    Jz[jx, jy, iz] += q * du[2] * (ax_bar * by_bar + (dax * dby) / 12.0)

    return Jx, Jy, Jz


# ============================================================================
# 3. Topological DEC Coboundary Operators & Curved-Space Hodge Constitutive Map
# ============================================================================

def div_dual_edges(Ex: np.ndarray, Ey: np.ndarray, Ez: np.ndarray, dx: float) -> np.ndarray:
    """Dual divergence tilde_d_2 E at primal vertices (i, j, k)."""
    return (
        (Ex - np.roll(Ex, 1, axis=0))
        + (Ey - np.roll(Ey, 1, axis=1))
        + (Ez - np.roll(Ez, 1, axis=2))
    ) / dx


def div_primal_faces(Bx: np.ndarray, By: np.ndarray, Bz: np.ndarray, dx: float) -> np.ndarray:
    """Primal divergence d_2 B at primal cell centers (i+1/2, j+1/2, k+1/2)."""
    return (
        (np.roll(Bx, -1, axis=0) - Bx)
        + (np.roll(By, -1, axis=1) - By)
        + (np.roll(Bz, -1, axis=2) - Bz)
    ) / dx


def curl_primal_edges_to_faces(
    Ecov_x: np.ndarray, Ecov_y: np.ndarray, Ecov_z: np.ndarray, dx: float
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Primal exterior derivative d_1 frak_E on primal 2-faces."""
    cBx = ((np.roll(Ecov_z, -1, axis=1) - Ecov_z) - (np.roll(Ecov_y, -1, axis=2) - Ecov_y)) / dx
    cBy = ((np.roll(Ecov_x, -1, axis=2) - Ecov_x) - (np.roll(Ecov_z, -1, axis=0) - Ecov_z)) / dx
    cBz = ((np.roll(Ecov_y, -1, axis=0) - Ecov_y) - (np.roll(Ecov_x, -1, axis=1) - Ecov_x)) / dx
    return cBx, cBy, cBz


def curl_dual_faces_to_edges(
    Hx: np.ndarray, Hy: np.ndarray, Hz: np.ndarray, dx: float
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Dual exterior derivative tilde_d_1 H on primal 1-edges (dual 2-faces)."""
    cEx = ((Hz - np.roll(Hz, 1, axis=1)) - (Hy - np.roll(Hy, 1, axis=2))) / dx
    cEy = ((Hx - np.roll(Hx, 1, axis=2)) - (Hz - np.roll(Hz, 1, axis=0))) / dx
    cEz = ((Hy - np.roll(Hy, 1, axis=0)) - (Hx - np.roll(Hx, 1, axis=1))) / dx
    return cEx, cEy, cEz


def solve_discrete_gauss_init(rho_net: np.ndarray, dx: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Solve discrete Poisson equation tilde_d_2 (-d_0 Phi) = 4*pi*rho_net via exact FFT
    eigenvalues so initial discrete Gauss law holds to machine precision.
    """
    N = rho_net.shape[0]
    rhs_hat = np.fft.fftn(4.0 * math.pi * rho_net)
    k = 2.0 * math.pi * np.fft.fftfreq(N, d=dx)
    kx, ky, kz = np.meshgrid(k, k, k, indexing="ij")
    # Eigenvalue of -tilde_d_2 d_0: (4/dx^2) * sum sin^2(k_d dx / 2)
    denom = (4.0 / (dx * dx)) * (
        np.sin(0.5 * kx * dx) ** 2 + np.sin(0.5 * ky * dx) ** 2 + np.sin(0.5 * kz * dx) ** 2
    )
    denom[0, 0, 0] = 1.0
    phi_hat = rhs_hat / denom
    phi_hat[0, 0, 0] = 0.0
    phi = np.fft.ifftn(phi_hat).real

    Ex = -(np.roll(phi, -1, axis=0) - phi) / dx
    Ey = -(np.roll(phi, -1, axis=1) - phi) / dx
    Ez = -(np.roll(phi, -1, axis=2) - phi) / dx
    return Ex, Ey, Ez


def compute_constitutive_frakE(
    t: float,
    Ex: np.ndarray,
    Ey: np.ndarray,
    Ez: np.ndarray,
    Bx: np.ndarray,
    By: np.ndarray,
    Bz: np.ndarray,
    N: int,
    dx: float,
    L: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Evaluate curved-space constitutive 1-form on primal edges:
        frak_E_k = (alpha / sqrt(gamma)) gamma_{kl} mathcal{E}^l + eps_{klm} beta^l mathcal{B}^m
    """
    idx = np.arange(N) * dx
    # Evaluate at cell centers first by averaging staggered components, then reconstruct edges,
    # or evaluate directly at edge midpoints using centered averages of transverse components.
    # Direct edge-midpoint evaluation preserves symmetry and accuracy:
    frakE = []
    # Average all fields to vertices and cell centers cleanly:
    Ex_c = 0.5 * (Ex + np.roll(Ex, 1, axis=0))  # at vertices -> wait: Ex[i] is (i+1/2, j, k)!
    # Let's evaluate metric directly at each edge midpoint!

    # 1. x-edge (i+1/2, j, k):
    xx, yy, zz = np.meshgrid(idx + 0.5 * dx, idx, idx, indexing="ij")
    a, beta, gdd, _, sqg = eval_curved_metric(t, xx, yy, zz, L)
    Ey_at_ex = 0.25 * (
        Ey + np.roll(Ey, -1, axis=0) + np.roll(Ey, 1, axis=1) + np.roll(np.roll(Ey, -1, axis=0), 1, axis=1)
    )
    Ez_at_ex = 0.25 * (
        Ez + np.roll(Ez, -1, axis=0) + np.roll(Ez, 1, axis=2) + np.roll(np.roll(Ez, -1, axis=0), 1, axis=2)
    )
    By_at_ex = 0.5 * (By + np.roll(By, 1, axis=2))
    Bz_at_ex = 0.5 * (Bz + np.roll(Bz, 1, axis=1))
    fEx = (a / sqg) * (gdd[..., 0, 0] * Ex + gdd[..., 0, 1] * Ey_at_ex + gdd[..., 0, 2] * Ez_at_ex) + (
        beta[..., 1] * Bz_at_ex - beta[..., 2] * By_at_ex
    )

    # 2. y-edge (i, j+1/2, k):
    xx, yy, zz = np.meshgrid(idx, idx + 0.5 * dx, idx, indexing="ij")
    a, beta, gdd, _, sqg = eval_curved_metric(t, xx, yy, zz, L)
    Ex_at_ey = 0.25 * (
        Ex + np.roll(Ex, -1, axis=1) + np.roll(Ex, 1, axis=0) + np.roll(np.roll(Ex, -1, axis=1), 1, axis=0)
    )
    Ez_at_ey = 0.25 * (
        Ez + np.roll(Ez, -1, axis=1) + np.roll(Ez, 1, axis=2) + np.roll(np.roll(Ez, -1, axis=1), 1, axis=2)
    )
    Bx_at_ey = 0.5 * (Bx + np.roll(Bx, 1, axis=2))
    Bz_at_ey = 0.5 * (Bz + np.roll(Bz, 1, axis=0))
    fEy = (a / sqg) * (gdd[..., 1, 0] * Ex_at_ey + gdd[..., 1, 1] * Ey + gdd[..., 1, 2] * Ez_at_ey) + (
        beta[..., 2] * Bx_at_ey - beta[..., 0] * Bz_at_ey
    )

    # 3. z-edge (i, j, k+1/2):
    xx, yy, zz = np.meshgrid(idx, idx, idx + 0.5 * dx, indexing="ij")
    a, beta, gdd, _, sqg = eval_curved_metric(t, xx, yy, zz, L)
    Ex_at_ez = 0.25 * (
        Ex + np.roll(Ex, -1, axis=2) + np.roll(Ex, 1, axis=0) + np.roll(np.roll(Ex, -1, axis=2), 1, axis=0)
    )
    Ey_at_ez = 0.25 * (
        Ey + np.roll(Ey, -1, axis=2) + np.roll(Ey, 1, axis=1) + np.roll(np.roll(Ey, -1, axis=2), 1, axis=1)
    )
    Bx_at_ez = 0.5 * (Bx + np.roll(Bx, 1, axis=1))
    By_at_ez = 0.5 * (By + np.roll(By, 1, axis=0))
    fEz = (a / sqg) * (gdd[..., 2, 0] * Ex_at_ez + gdd[..., 2, 1] * Ey_at_ez + gdd[..., 2, 2] * Ez) + (
        beta[..., 0] * By_at_ez - beta[..., 1] * Bx_at_ez
    )

    return fEx, fEy, fEz


def compute_constitutive_H(
    t: float,
    Ex: np.ndarray,
    Ey: np.ndarray,
    Ez: np.ndarray,
    Bx: np.ndarray,
    By: np.ndarray,
    Bz: np.ndarray,
    N: int,
    dx: float,
    L: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Evaluate curved-space constitutive dual 1-form on primal faces (dual edges):
        H_k = (alpha / sqrt(gamma)) gamma_{kl} mathcal{B}^l - eps_{klm} beta^l mathcal{E}^m
    """
    idx = np.arange(N) * dx

    # 1. x-face (i, j+1/2, k+1/2):
    xx, yy, zz = np.meshgrid(idx, idx + 0.5 * dx, idx + 0.5 * dx, indexing="ij")
    a, beta, gdd, _, sqg = eval_curved_metric(t, xx, yy, zz, L)
    By_at_fx = 0.25 * (
        By + np.roll(By, 1, axis=0) + np.roll(By, -1, axis=1) + np.roll(np.roll(By, 1, axis=0), -1, axis=1)
    )
    Bz_at_fx = 0.25 * (
        Bz + np.roll(Bz, 1, axis=0) + np.roll(Bz, -1, axis=2) + np.roll(np.roll(Bz, 1, axis=0), -1, axis=2)
    )
    Ey_at_fx = 0.5 * (Ey + np.roll(Ey, -1, axis=2))
    Ez_at_fx = 0.5 * (Ez + np.roll(Ez, -1, axis=1))
    Hx = (a / sqg) * (gdd[..., 0, 0] * Bx + gdd[..., 0, 1] * By_at_fx + gdd[..., 0, 2] * Bz_at_fx) - (
        beta[..., 1] * Ez_at_fx - beta[..., 2] * Ey_at_fx
    )

    # 2. y-face (i+1/2, j, k+1/2):
    xx, yy, zz = np.meshgrid(idx + 0.5 * dx, idx, idx + 0.5 * dx, indexing="ij")
    a, beta, gdd, _, sqg = eval_curved_metric(t, xx, yy, zz, L)
    Bx_at_fy = 0.25 * (
        Bx + np.roll(Bx, -1, axis=0) + np.roll(Bx, 1, axis=1) + np.roll(np.roll(Bx, -1, axis=0), 1, axis=1)
    )
    Bz_at_fy = 0.25 * (
        Bz + np.roll(Bz, 1, axis=1) + np.roll(Bz, -1, axis=2) + np.roll(np.roll(Bz, 1, axis=1), -1, axis=2)
    )
    Ex_at_fy = 0.5 * (Ex + np.roll(Ex, -1, axis=2))
    Ez_at_fy = 0.5 * (Ez + np.roll(Ez, -1, axis=0))
    Hy = (a / sqg) * (gdd[..., 1, 0] * Bx_at_fy + gdd[..., 1, 1] * By + gdd[..., 1, 2] * Bz_at_fy) - (
        beta[..., 2] * Ex_at_fy - beta[..., 0] * Ez_at_fy
    )

    # 3. z-face (i+1/2, j+1/2, k):
    xx, yy, zz = np.meshgrid(idx + 0.5 * dx, idx + 0.5 * dx, idx, indexing="ij")
    a, beta, gdd, _, sqg = eval_curved_metric(t, xx, yy, zz, L)
    Bx_at_fz = 0.25 * (
        Bx + np.roll(Bx, -1, axis=0) + np.roll(Bx, 1, axis=2) + np.roll(np.roll(Bx, -1, axis=0), 1, axis=2)
    )
    By_at_fz = 0.25 * (
        By + np.roll(By, -1, axis=1) + np.roll(By, 1, axis=2) + np.roll(np.roll(By, -1, axis=1), 1, axis=2)
    )
    Ex_at_fz = 0.5 * (Ex + np.roll(Ex, -1, axis=1))
    Ey_at_fz = 0.5 * (Ey + np.roll(Ey, -1, axis=0))
    Hz = (a / sqg) * (gdd[..., 2, 0] * Bx_at_fz + gdd[..., 2, 1] * By_at_fz + gdd[..., 2, 2] * Bz) - (
        beta[..., 0] * Ey_at_fz - beta[..., 1] * Ex_at_fz
    )

    return Hx, Hy, Hz


def interpolate_em_to_particles(
    pos: np.ndarray,
    fEx: np.ndarray,
    fEy: np.ndarray,
    fEz: np.ndarray,
    Bx: np.ndarray,
    By: np.ndarray,
    Bz: np.ndarray,
    N: int,
    dx: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """Interpolate (frak_E_i, mathcal{B}^k) to particle positions using Whitney 1/2-forms."""
    Np = pos.shape[0]
    fE_p = np.zeros((Np, 3), dtype=np.float64)
    B_p = np.zeros((Np, 3), dtype=np.float64)

    u = (pos / dx) % N
    cell = np.floor(u).astype(np.int64) % N
    frac = u - np.floor(u)

    # Whitney 1-forms for frak_E
    for a in (0, 1):
        wy = (1.0 - frac[:, 1]) if a == 0 else frac[:, 1]
        wx = (1.0 - frac[:, 0]) if a == 0 else frac[:, 0]
        for b in (0, 1):
            wz = (1.0 - frac[:, 2]) if b == 0 else frac[:, 2]
            wy2 = (1.0 - frac[:, 1]) if b == 0 else frac[:, 1]
            fE_p[:, 0] += wy * wz * fEx[cell[:, 0], (cell[:, 1] + a) % N, (cell[:, 2] + b) % N]
            fE_p[:, 1] += wx * wz * fEy[(cell[:, 0] + a) % N, cell[:, 1], (cell[:, 2] + b) % N]
            fE_p[:, 2] += wx * wy2 * fEz[(cell[:, 0] + a) % N, (cell[:, 1] + b) % N, cell[:, 2]]

    # Whitney 2-forms for mathcal{B}
    for c in (0, 1):
        wx = (1.0 - frac[:, 0]) if c == 0 else frac[:, 0]
        wy = (1.0 - frac[:, 1]) if c == 0 else frac[:, 1]
        wz = (1.0 - frac[:, 2]) if c == 0 else frac[:, 2]
        B_p[:, 0] += wx * Bx[(cell[:, 0] + c) % N, cell[:, 1], cell[:, 2]]
        B_p[:, 1] += wy * By[cell[:, 0], (cell[:, 1] + c) % N, cell[:, 2]]
        B_p[:, 2] += wz * Bz[cell[:, 0], cell[:, 1], (cell[:, 2] + c) % N]

    return fE_p, B_p


# ============================================================================
# 4. Run 3D Curved-Space DEC Vlasov-Maxwell Simulation
# ============================================================================

def run_3d_dec_curved_emv_test() -> Dict[str, float]:
    rng = np.random.default_rng(20261201)
    N = 12
    L = 2.0 * math.pi
    dx = L / N
    dt = 0.08 * dx
    n_steps = 80
    n_particles = 240
    mass = 1.0

    # Neutralizing two-species relativistic Vlasov ensemble (+/- charges, sum q_p = 0)
    pos = rng.uniform(0.0, L, size=(n_particles, 3))
    p_cov = rng.normal(0.0, 0.85, size=(n_particles, 3))
    charges = np.empty(n_particles, dtype=np.float64)
    charges[: n_particles // 2] = +0.05
    charges[n_particles // 2 :] = -0.05

    # Initial charge density and exact discrete Gauss electric displacement
    rho0 = deposit_charge_whitney0(pos, charges, N, dx)
    Ex, Ey, Ez = solve_discrete_gauss_init(rho0, dx)

    # Initialize divergence-free magnetic flux mathcal{B} = d_1 A_init at t = -dt/2
    idx = np.arange(N) * dx
    xx, yy, zz = np.meshgrid(idx, idx + 0.5 * dx, idx, indexing="ij")
    Ay = 0.15 * np.sin(xx) * np.cos(zz)
    xx, yy, zz = np.meshgrid(idx, idx, idx + 0.5 * dx, indexing="ij")
    Az = -0.12 * np.cos(yy) * np.sin(xx)
    Ax = np.zeros((N, N, N), dtype=np.float64)
    Bx, By, Bz = curl_primal_edges_to_faces(Ax, Ay, Az, dx)

    # Verify initial constraints
    xx_v, yy_v, zz_v = np.meshgrid(idx, idx, idx, indexing="ij")
    _, _, _, _, sqg_v0 = eval_curved_metric(0.0, xx_v, yy_v, zz_v, L)
    init_gauss_err = float(np.max(np.abs((div_dual_edges(Ex, Ey, Ez, dx) - 4.0 * math.pi * rho0) / sqg_v0)))
    init_divB_err = float(np.max(np.abs(div_primal_faces(Bx, By, Bz, dx))))

    max_continuity_err = 0.0
    max_curved_gauss_err = init_gauss_err
    max_curved_divB_err = init_divB_err

    t = 0.0
    for step in range(n_steps):
        # 1. Advance B: t - dt/2 -> t + dt/2 via Faraday d_t B = -d_1 frak_E(t)
        fEx, fEy, fEz = compute_constitutive_frakE(t, Ex, Ey, Ez, Bx, By, Bz, N, dx, L)
        cBx, cBy, cBz = curl_primal_edges_to_faces(fEx, fEy, fEz, dx)
        Bx_half = Bx - 0.5 * dt * cBx
        By_half = By - 0.5 * dt * cBy
        Bz_half = Bz - 0.5 * dt * cBz
        Bx = Bx - dt * cBx
        By = By - dt * cBy
        Bz = Bz - dt * cBz

        # 2. Push relativistic Vlasov particles under curved-space Hamiltonian + Lorentz force
        fE_p, B_p = interpolate_em_to_particles(pos, fEx, fEy, fEz, Bx_half, By_half, Bz_half, N, dx)
        xdot0, fgrav0 = single_particle_phase_velocity(t, pos, p_cov, mass, L)
        lorentz0 = charges[:, None] * (fE_p + np.cross(xdot0, B_p))
        p_half = p_cov + 0.5 * dt * (fgrav0 + lorentz0)

        xdot_half, _ = single_particle_phase_velocity(t + 0.5 * dt, pos, p_half, mass, L)
        pos1_unwrapped = pos + dt * xdot_half
        pos_next = pos1_unwrapped % L

        _, fgrav1 = single_particle_phase_velocity(t + dt, pos_next, p_half, mass, L)
        fE_p1, B_p1 = interpolate_em_to_particles(pos_next, fEx, fEy, fEz, Bx, By, Bz, N, dx)
        p_cov = p_half + 0.5 * dt * (fgrav1 + charges[:, None] * (fE_p1 + np.cross(xdot_half, B_p1)))

        # 3. Exact 3D Whitney 1-cochain current deposition along X(s)
        rho_prev = deposit_charge_whitney0(pos, charges, N, dx)
        rho_next = deposit_charge_whitney0(pos_next, charges, N, dx)
        Jx, Jy, Jz = deposit_current_whitney1_exact(pos, pos1_unwrapped, charges, N, dx, dt)

        cont_res = (rho_next - rho_prev) / dt + div_dual_edges(Jx, Jy, Jz, dx)
        max_continuity_err = max(max_continuity_err, float(np.max(np.abs(cont_res))))

        # 4. Advance E: t -> t + dt via Ampere d_t E = tilde_d_1 H(t + dt/2) - 4*pi*J
        Hx, Hy, Hz = compute_constitutive_H(t + 0.5 * dt, Ex, Ey, Ez, Bx, By, Bz, N, dx, L)
        cEx, cEy, cEz = curl_dual_faces_to_edges(Hx, Hy, Hz, dx)
        Ex = Ex + dt * (cEx - 4.0 * math.pi * Jx)
        Ey = Ey + dt * (cEy - 4.0 * math.pi * Jy)
        Ez = Ez + dt * (cEz - 4.0 * math.pi * Jz)

        pos = pos_next
        t += dt

        # Check physical curved-space constraints D_i E^i - 4*pi*rho_q and D_i B^i
        _, _, _, _, sqg_v = eval_curved_metric(t, xx_v, yy_v, zz_v, L)
        xx_c, yy_c, zz_c = np.meshgrid(idx + 0.5 * dx, idx + 0.5 * dx, idx + 0.5 * dx, indexing="ij")
        _, _, _, _, sqg_c = eval_curved_metric(t + 0.5 * dt, xx_c, yy_c, zz_c, L)

        gauss_phys = (div_dual_edges(Ex, Ey, Ez, dx) - 4.0 * math.pi * rho_next) / sqg_v
        divB_phys = div_primal_faces(Bx, By, Bz, dx) / sqg_c

        max_curved_gauss_err = max(max_curved_gauss_err, float(np.max(np.abs(gauss_phys))))
        max_curved_divB_err = max(max_curved_divB_err, float(np.max(np.abs(divB_phys))))

    # Check 6D conservative phase-space Liouville divergence d(xdot^i)/dx^i + d(pdot_i)/dp_i = 0
    # Use optimal step h ~ eps_mach^{1/6} ~ 4e-3 for 4th-order mixed second-derivative balance
    eps = 4e-3
    test_x = rng.uniform(0.0, L, size=(32, 3))
    test_p = rng.normal(0.0, 1.2, size=(32, 3))
    div_phase = np.zeros(32, dtype=np.float64)
    B_bg = np.stack([0.3 * np.sin(test_x[:, 1]), -0.2 * np.cos(test_x[:, 2]), 0.4 * np.sin(test_x[:, 0])], axis=-1)
    for d in range(3):
        sx = np.zeros(3)
        sx[d] = eps
        xd_m2, _ = single_particle_phase_velocity(0.37, test_x - 2.0 * sx, test_p, mass, L, eps_fd=eps)
        xd_m1, _ = single_particle_phase_velocity(0.37, test_x - sx, test_p, mass, L, eps_fd=eps)
        xd_p1, _ = single_particle_phase_velocity(0.37, test_x + sx, test_p, mass, L, eps_fd=eps)
        xd_p2, _ = single_particle_phase_velocity(0.37, test_x + 2.0 * sx, test_p, mass, L, eps_fd=eps)
        div_phase += (-xd_p2[:, d] + 8.0 * xd_p1[:, d] - 8.0 * xd_m1[:, d] + xd_m2[:, d]) / (12.0 * eps)

        sp = np.zeros(3)
        sp[d] = eps
        xd_pm2, fg_pm2 = single_particle_phase_velocity(0.37, test_x, test_p - 2.0 * sp, mass, L, eps_fd=eps)
        xd_pm1, fg_pm1 = single_particle_phase_velocity(0.37, test_x, test_p - sp, mass, L, eps_fd=eps)
        xd_pp1, fg_pp1 = single_particle_phase_velocity(0.37, test_x, test_p + sp, mass, L, eps_fd=eps)
        xd_pp2, fg_pp2 = single_particle_phase_velocity(0.37, test_x, test_p + 2.0 * sp, mass, L, eps_fd=eps)
        pdot_m2 = fg_pm2 + 0.7 * np.cross(xd_pm2, B_bg)
        pdot_m1 = fg_pm1 + 0.7 * np.cross(xd_pm1, B_bg)
        pdot_p1 = fg_pp1 + 0.7 * np.cross(xd_pp1, B_bg)
        pdot_p2 = fg_pp2 + 0.7 * np.cross(xd_pp2, B_bg)
        div_phase += (-pdot_p2[:, d] + 8.0 * pdot_p1[:, d] - 8.0 * pdot_m1[:, d] + pdot_m2[:, d]) / (12.0 * eps)

    max_liouville_div_err = float(np.max(np.abs(div_phase)))

    return {
        "max_continuity_err": max_continuity_err,
        "max_curved_gauss_err": max_curved_gauss_err,
        "max_curved_divB_err": max_curved_divB_err,
        "max_liouville_div_err": max_liouville_div_err,
    }


# ============================================================================
# 5. 2-Level AMR Constrained-Cochain Coarse-Fine Interface Refluxing Test
# ============================================================================

def run_amr_coarse_fine_dec_test() -> Dict[str, float]:
    """
    Verify exact discrete continuity and Gauss-law preservation when relativistic
    curved-space particles cross a 2-level AMR coarse-fine mesh refinement interface.

    Constructs a 1D/2D-extruded composite AMR mesh on [0, L) where [0, L/2) has coarse
    spacing dx_c and [L/2, L) has fine spacing dx_f = dx_c / 2, using exact FEEC
    partition-of-unity 0-forms and compatible coboundary matrix D_AMR: d_0^T = -div_AMR.
    """
    L = 4.0
    N_c = 8
    dx_c = (0.5 * L) / N_c
    N_f = 2 * N_c
    dx_f = (0.5 * L) / N_f

    # Composite periodic AMR vertex coordinates (coarse [0..N_c-1], fine [N_c..N_c+N_f-1])
    x_nodes = np.concatenate([
        np.arange(N_c) * dx_c,
        0.5 * L + np.arange(N_f) * dx_f,
    ])
    N_v = len(x_nodes)

    # Edge lengths h_e between consecutive composite nodes (periodic wrap at end)
    x_next = np.roll(x_nodes, -1)
    x_next[-1] += L
    h_edges = x_next - x_nodes  # includes coarse-to-fine and fine-to-coarse interfaces!

    # Topological coboundary matrix grad (d_0): (d_0 phi)_e = (phi_{e+1} - phi_e)
    # where edge e stores INTEGRATED 1-form int_{e} E dx, and dual cell I stores
    # INTEGRATED charge Q_I = int_{V*_I} J^0 dx!
    # Then dual coboundary (tilde_d_2 E_flux)_I = E_flux[I] - E_flux[I-1] (pure integers +1, -1!)
    rng = np.random.default_rng(42)
    Np = 120
    charges = np.where(np.arange(Np) % 2 == 0, +0.08, -0.08)
    pos = rng.uniform(0.0, L, size=Np)
    vel = rng.uniform(-1.8, 1.8, size=Np)  # fast trajectories crossing both C->F and F->C interfaces

    def locate_and_weights(x_arr: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        xw = x_arr % L
        idx = np.searchsorted(x_nodes, xw, side="right") - 1
        idx = np.clip(idx, 0, N_v - 1)
        s = (xw - x_nodes[idx]) / h_edges[idx]
        return idx, s

    def deposit_Q_amr(x_arr: np.ndarray) -> np.ndarray:
        Q = np.zeros(N_v, dtype=np.float64)
        idx, s = locate_and_weights(x_arr)
        np.add.at(Q, idx, charges * (1.0 - s))
        np.add.at(Q, (idx + 1) % N_v, charges * s)
        return Q

    def deposit_I_amr(x0_arr: np.ndarray, dx_move: np.ndarray, dt_step: float) -> np.ndarray:
        """Exact Whitney 1-cochain flux across AMR interface edges."""
        I_edge = np.zeros(N_v, dtype=np.float64)
        for p in range(Np):
            xa = x0_arr[p]
            xb = xa + dx_move[p]
            # Split at all AMR node crossings (unwrapped)
            k_lo = math.floor(min(xa, xb) / L) - 1
            k_hi = math.ceil(max(xa, xb) / L) + 1
            cuts = [0.0, 1.0]
            if abs(xb - xa) > 1e-15:
                for k_per in range(k_lo, k_hi + 1):
                    for xv in x_nodes:
                        x_plane = xv + k_per * L
                        s_cut = (x_plane - xa) / (xb - xa)
                        if 1e-14 < s_cut < 1.0 - 1e-14:
                            cuts.append(s_cut)
            cuts.sort()
            dedup = [cuts[0]]
            for sc in cuts[1:]:
                if sc - dedup[-1] > 1e-14:
                    dedup.append(sc)
            dedup[-1] = 1.0
            for m in range(len(dedup) - 1):
                sa, sb = dedup[m], dedup[m + 1]
                pa = xa + sa * (xb - xa)
                pb = xa + sb * (xb - xa)
                pmid = 0.5 * (pa + pb) % L
                e = int(np.clip(np.searchsorted(x_nodes, pmid, side="right") - 1, 0, N_v - 1))
                I_edge[e] += charges[p] * (pb - pa) / (h_edges[e] * dt_step)
        return I_edge

    # Initialize E_flux on AMR primal edges solving E_flux[I] - E_flux[I-1] = 4*pi*Q_init[I]
    # with zero curved-metric-weighted mean
    Q0 = deposit_Q_amr(pos)
    E_flux = np.cumsum(4.0 * math.pi * Q0)
    # Curved metric Hodge star weight alpha / sqrt(gamma) on AMR edges
    x_mid = (x_nodes + 0.5 * h_edges) % L
    metric_w = (0.7 + 0.2 * np.sin(2.0 * math.pi * x_mid / L)) * h_edges
    E_flux -= np.sum(metric_w * E_flux) / np.sum(metric_w)

    dt = 0.09
    max_amr_cont_err = 0.0
    max_amr_gauss_err = 0.0
    for step in range(60):
        # Time-varying curved shift modulation of particle displacement across AMR boundaries
        t = step * dt
        dx_step = dt * vel * (0.8 + 0.2 * np.cos(2.0 * math.pi * pos / L - t))
        Q_prev = deposit_Q_amr(pos)
        I_amr = deposit_I_amr(pos, dx_step, dt)
        pos = (pos + dx_step) % L
        Q_next = deposit_Q_amr(pos)

        div_I = I_amr - np.roll(I_amr, 1)
        cont_err = float(np.max(np.abs((Q_next - Q_prev) / dt + div_I)))
        max_amr_cont_err = max(max_amr_cont_err, cont_err)

        # Ampere update on AMR cochain (plus zero-mode gauge condition in 1D torus)
        E_flux = E_flux - dt * 4.0 * math.pi * I_amr
        div_E = E_flux - np.roll(E_flux, 1)
        gauss_err = float(np.max(np.abs(div_E - 4.0 * math.pi * Q_next)))
        max_amr_gauss_err = max(max_amr_gauss_err, gauss_err)

    return {
        "max_amr_continuity_err": max_amr_cont_err,
        "max_amr_gauss_err": max_amr_gauss_err,
    }


# ============================================================================
# 6. Covariant Maxwell-Z4c Hyperbolic Divergence-Cleaning Damping Verification
# ============================================================================

def run_hyperbolic_divergence_cleaning_test() -> Dict[str, float]:
    """
    Verify covariant telegraph/Dedner-Palenzuela Maxwell constraint damping:
        d_t mathcal{E}^i = -sqrt(gamma) D^i Psi - 4*pi*mathcal{J}^i  (electrostatic cleaning sector)
        d_t Psi = -alpha^2 c_h^2 (D_i E^i - 4*pi*rho_q) - alpha kappa_E Psi + beta^i d_i Psi
    Inject a non-zero curved-space Gauss-law violation C_E(0) != 0 on a collocated
    spectral/FD grid with curved metric and verify exponential decay ||C_E(t)|| <= ||C_E(0)|| exp(-rate * t).
    """
    N = 32
    L = 2.0 * math.pi
    dx = L / N
    x = np.arange(N) * dx
    # Static nontrivial curved 1D slice: alpha(x), beta(x), gamma_xx(x)
    alpha = 0.8 + 0.15 * np.cos(x)
    beta = 0.20 * np.sin(x)
    gxx = 1.3 + 0.25 * np.sin(2.0 * x)
    sqg = np.sqrt(gxx)
    guu = 1.0 / gxx

    k = np.fft.fftfreq(N, d=dx) * 2.0 * math.pi

    def ddx(f: np.ndarray) -> np.ndarray:
        return np.fft.ifft(1j * k * np.fft.fft(f)).real

    # Inject pure Gauss constraint violation at t = 0 (rho_q = 0, D_x E^x != 0)
    E_dens = 0.25 * np.sin(x) + 0.10 * np.cos(2.0 * x)
    Psi = np.zeros(N, dtype=np.float64)
    kappa_E = 1.5
    c_h = 1.0

    def rhs(Ed: np.ndarray, Ps: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        # Wait: compute exact covariant wave-damping pair in 3+1:
        # d_t Ed = beta * d_x Ed - Ed * d_x beta? In full 3+1 covariant nabla_mu(F^{mu nu} + g^{mu nu} Psi) = kappa_E n^nu Psi:
        # In 1+1 with shift beta:
        # C_E = (1 / sqg) d_x Ed
        C_E = ddx(Ed) / sqg
        dEd_dt = beta * ddx(Ed) - alpha * sqg * guu * ddx(Ps)
        dPs_dt = beta * ddx(Ps) - alpha * c_h * c_h * C_E - alpha * kappa_E * Ps
        return dEd_dt, dPs_dt

    c0 = float(np.sqrt(np.mean((ddx(E_dens) / sqg) ** 2)))
    dt = 0.15 * dx
    T_end = 10.0
    n_steps = int(round(T_end / dt))
    for _ in range(n_steps):
        k1_e, k1_p = rhs(E_dens, Psi)
        k2_e, k2_p = rhs(E_dens + 0.5 * dt * k1_e, Psi + 0.5 * dt * k1_p)
        k3_e, k3_p = rhs(E_dens + 0.5 * dt * k2_e, Psi + 0.5 * dt * k2_p)
        k4_e, k4_p = rhs(E_dens + dt * k3_e, Psi + dt * k3_p)
        E_dens += (dt / 6.0) * (k1_e + 2.0 * k2_e + 2.0 * k3_e + k4_e)
        Psi += (dt / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p)

    c_final = float(np.sqrt(np.mean((ddx(E_dens) / sqg) ** 2)))
    return {
        "div_clean_initial_l2": c0,
        "div_clean_final_l2": c_final,
        "div_clean_suppression_ratio": c_final / c0,
    }


# ============================================================================
# 7. Stationary Near-Extremal Kerr-Schild RN Horizon-Crossing Geodesic+Lorentz Test
# ============================================================================

def run_near_extremal_horizon_crossing_test() -> Dict[str, float]:
    """
    Evolve a charged relativistic particle plunging across the outer horizon R_+ of a
    near-extremal Reissner-Nordstrom black hole (|Q|/M = 0.999) in Painleve-Gullstrand
    coordinates, verifying:
      1. Smooth causal crossing of R_+ without coordinate stiffness,
      2. Exact conservation of Killing energy E_inf and angular momentum L,
      3. Strict timelike four-velocity normalization g_{mu nu} u^mu u^nu = -1.
    """
    M = 1.0
    Q = 0.999 * M
    R_plus = M + math.sqrt(M * M - Q * Q)  # ~ 1.04471 M
    m_p = 1.0
    q_p = 0.45  # < 1 so particle plunges across R_+
    L_ang = 0.8

    r = 3.5 * M
    p_r = -0.35

    def E_kill(r_val: float, pr_val: float) -> float:
        beta = math.sqrt(2.0 * M / r_val - (Q * Q) / (r_val * r_val))
        ehat = math.sqrt(pr_val * pr_val + (L_ang * L_ang) / (r_val * r_val) + m_p * m_p)
        return -beta * pr_val + ehat + (q_p * Q) / r_val

    def rhs_pg(r_val: float, pr_val: float) -> Tuple[float, float]:
        arg = 2.0 * M / r_val - (Q * Q) / (r_val * r_val)
        beta = math.sqrt(arg)
        dbeta_dr = (-2.0 * M / (r_val ** 2) + 2.0 * Q * Q / (r_val ** 3)) / (2.0 * beta)
        ehat = math.sqrt(pr_val * pr_val + (L_ang * L_ang) / (r_val * r_val) + m_p * m_p)
        dr_dt = -beta + pr_val / ehat
        dpr_dt = pr_val * dbeta_dr + (L_ang * L_ang) / (r_val ** 3 * ehat) + q_p * Q / (r_val * r_val)
        return dr_dt, dpr_dt

    E0 = E_kill(r, p_r)
    dt = 0.005
    max_E_rel_err = 0.0
    max_causality_violation = 0.0
    crossed_horizon = False
    r_min_reached = r

    for _ in range(1600):
        k1_r, k1_p = rhs_pg(r, p_r)
        k2_r, k2_p = rhs_pg(r + 0.5 * dt * k1_r, p_r + 0.5 * dt * k1_p)
        k3_r, k3_p = rhs_pg(r + 0.5 * dt * k2_r, p_r + 0.5 * dt * k2_p)
        k4_r, k4_p = rhs_pg(r + dt * k3_r, p_r + dt * k3_p)
        r += (dt / 6.0) * (k1_r + 2.0 * k2_r + 2.0 * k3_r + k4_r)
        p_r += (dt / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p)
        r_min_reached = min(r_min_reached, r)

        # Check ds^2/dt^2 = -1 + (dr/dt + beta)^2 + r^2 (dphi/dt)^2 = -m_p^2 / ehat^2 < 0
        dr_dt, _ = rhs_pg(r, p_r)
        beta = math.sqrt(2.0 * M / r - (Q * Q) / (r * r))
        ehat = math.sqrt(p_r * p_r + (L_ang * L_ang) / (r * r) + m_p * m_p)
        dphi_dt = L_ang / (r * r * ehat)
        ds2_dt2 = -1.0 + (dr_dt + beta) ** 2 + (r * dphi_dt) ** 2
        # Exact mass-shell value is -(m_p / ehat)^2 < 0
        mass_shell_err = abs(ds2_dt2 + (m_p / ehat) ** 2)
        max_causality_violation = max(max_causality_violation, mass_shell_err)
        max_E_rel_err = max(max_E_rel_err, abs(E_kill(r, p_r) - E0) / abs(E0))

        if r < R_plus:
            crossed_horizon = True
        if r < 0.72 * M:
            break

    return {
        "R_plus": R_plus,
        "r_min_reached": r_min_reached,
        "crossed_horizon": 1.0 if crossed_horizon else 0.0,
        "max_killing_E_rel_err": max_E_rel_err,
        "max_mass_shell_err": max_causality_violation,
    }


if __name__ == "__main__":
    r1 = run_3d_dec_curved_emv_test()
    r2 = run_amr_coarse_fine_dec_test()
    r3 = run_hyperbolic_divergence_cleaning_test()
    r4 = run_near_extremal_horizon_crossing_test()
    for name, res in [("3D_DEC", r1), ("AMR_DEC", r2), ("DIV_CLEAN", r3), ("EXTREMAL_HORIZON", r4)]:
        print(f"[{name}] {res}")
