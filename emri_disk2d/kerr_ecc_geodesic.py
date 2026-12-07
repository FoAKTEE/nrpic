#!/usr/bin/env python3
"""
Exact equatorial bound eccentric Kerr geodesic engine in ingoing Kerr-Schild
coordinates (Python mirror of athenak/src/pgen/dyn_grmhd/kerr_ecc_geodesic.hpp),
plus exact 2x2 relativistic secular evolution rates (pdot, edot, adot) and
Newtonian benchmark comparisons.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np


class _Dual1:
    """Minimal 1D forward-mode dual number for exact analytical derivatives."""

    __slots__ = ("v", "d")

    def __init__(self, v: float, d: float = 0.0):
        self.v = float(v)
        self.d = float(d)

    def __add__(self, o):
        if isinstance(o, _Dual1):
            return _Dual1(self.v + o.v, self.d + o.d)
        return _Dual1(self.v + o, self.d)

    __radd__ = __add__

    def __sub__(self, o):
        if isinstance(o, _Dual1):
            return _Dual1(self.v - o.v, self.d - o.d)
        return _Dual1(self.v - o, self.d)

    def __rsub__(self, o):
        return _Dual1(o - self.v, -self.d)

    def __mul__(self, o):
        if isinstance(o, _Dual1):
            return _Dual1(self.v * o.v, self.d * o.v + self.v * o.d)
        return _Dual1(self.v * o, self.d * o)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, _Dual1):
            ib = 1.0 / o.v
            return _Dual1(self.v * ib, (self.d * o.v - self.v * o.d) * ib * ib)
        ib = 1.0 / o
        return _Dual1(self.v * ib, self.d * ib)

    def __rtruediv__(self, o):
        return _Dual1(o) / self

    def sqrt(self) -> "_Dual1":
        s = math.sqrt(max(self.v, 1.0e-300))
        isq = (0.5 / s) if self.v > 1.0e-300 else 0.0
        return _Dual1(s, self.d * isq)


def _constants_dual(p_d: _Dual1, e_d: _Dual1, a1: float):
    if p_d.v <= 0.0 or e_d.v < 0.0 or e_d.v >= 1.0 or abs(a1) >= 1.0:
        raise ValueError(f"Invalid (p={p_d.v}, e={e_d.v}, a1={a1}) for bound Kerr geodesic")
    e2 = e_d * e_d
    ome2 = 1.0 - e2
    p2 = p_d * p_d
    p3 = p2 * p_d
    a2 = a1 * a1

    pm3 = p_d - 3.0 - e2
    A_X = (p_d * pm3 * pm3 - 4.0 * a2 * ome2 * ome2) / p3
    B_X = (p_d * pm3 + a2 * (p_d + 1.0 + 3.0 * e2)) / p_d
    pm_a2 = p_d - a2
    C_X = pm_a2 * pm_a2
    # Cancellation-free exact factorization: B_X^2 - A_X C_X = (4 a1^2 / p^3) * disc_core
    pm1pe2 = p_d - 1.0 + e2
    disc_core = (
        p2 * pm3 * pm1pe2
        + 2.0 * p_d * a2 * (1.0 + e2) * pm1pe2
        + ome2 * ome2 * pm_a2 * pm_a2
    )

    if B_X.v <= 0.0 or (a1 < 0.0 and A_X.v <= 0.0) or disc_core.v < 0.0:
        raise ValueError(f"No real bound Kerr geodesic for (p={p_d.v}, e={e_d.v}, a1={a1})")
    sdisc = (
        (2.0 * abs(a1)) * (disc_core / p3).sqrt()
        if abs(a1) > 0.0
        else _Dual1(0.0, 0.0)
    )
    X = (C_X / (B_X + sdisc)) if a1 >= 0.0 else ((B_X + sdisc) / A_X)
    if X.v <= 0.0:
        raise ValueError("Non-positive X = (L - a1 E)^2")

    J_peri = p_d.v - (X.v / p_d.v) * (3.0 - e2.v + 2.0 * e_d.v)
    if J_peri <= 1.0e-10:
        raise ValueError(
            f"Orbit on/inside Kerr eccentric separatrix: J(0)={J_peri:.3e} <= 0"
        )
    E2 = 1.0 - (ome2 / p_d) * (1.0 - (ome2 / p2) * X)
    if E2.v <= 0.0 or E2.v >= 1.0:
        raise ValueError(f"Geodesic E^2={E2.v} outside (0, 1)")
    E = E2.sqrt()
    L = X.sqrt() + a1 * E
    return E, L, X


@dataclass
class KerrEccGeodesic:
    """Exact equatorial bound eccentric Kerr geodesic in ingoing Kerr-Schild coords."""

    p: float
    ecc: float
    a1: float = 0.0
    m_geo: float = 1.0
    phi0: float = 0.0
    chi0: float = 0.0
    n_modes: int = 48
    n_dft: int = 256

    def __post_init__(self):
        self.p_orb = self.p * self.m_geo
        self.r_peri = self.p_orb / (1.0 + self.ecc)
        self.r_apo = self.p_orb / (1.0 - self.ecc)
        self.a_semi = self.p_orb / (1.0 - self.ecc * self.ecc)

        E_d, L_d, X_d = _constants_dual(_Dual1(self.p), _Dual1(self.ecc), self.a1)
        self.geo_E = E_d.v
        self.geo_L = L_d.v
        self.geo_x2 = X_d.v

        # 256-point trapezoidal DFT of dt_KS/dchi and dphi_KS/dchi
        chi_grid = np.linspace(0.0, 2.0 * math.pi, self.n_dft, endpoint=False)
        f_dt = np.empty(self.n_dft, dtype=np.float64)
        f_dp = np.empty(self.n_dft, dtype=np.float64)
        for n, chi in enumerate(chi_grid):
            _, _, _, dt_v, _, dp_v, _ = self.derivs_dchi(float(chi))
            if dt_v <= 0.0 or not math.isfinite(dt_v) or not math.isfinite(dp_v):
                raise ValueError(f"Non-positive/non-finite dt_KS/dchi={dt_v} at chi={chi}")
            f_dt[n] = dt_v
            f_dp[n] = dp_v

        a0_t = float(np.mean(f_dt))
        a0_p = float(np.mean(f_dp))
        self.t_rad = 2.0 * math.pi * a0_t
        self.dphi_rad = 2.0 * math.pi * a0_p
        self.omega_rad = 2.0 * math.pi / self.t_rad
        self.omega_phi = self.dphi_rad / self.t_rad
        self.t_phi = 2.0 * math.pi / self.omega_phi
        self.omega_prec = self.omega_phi - self.omega_rad

        ks = np.arange(1, self.n_modes + 1, dtype=np.float64)
        ang = np.outer(ks, chi_grid)
        ca = np.cos(ang)
        sa = np.sin(ang)
        norm = 2.0 / self.n_dft
        ak_t = norm * (ca @ f_dt)
        bk_t = norm * (sa @ f_dt)
        ak_p = norm * (ca @ f_dp)
        bk_p = norm * (sa @ f_dp)

        self.dt_cos = -bk_t / ks
        self.dt_sin = +ak_t / ks
        self.dphi_cos = -bk_p / ks
        self.dphi_sin = +ak_p / ks
        self.dt_c0 = float(-np.sum(self.dt_cos))
        self.dphi_c0 = float(-np.sum(self.dphi_cos))

        # Verify spectral derivative accuracy across 64 half-grid phases
        max_rel_err = 0.0
        for n in range(64):
            chi = 2.0 * math.pi * (n + 0.37) / 64.0
            _, dt_f = self._eval_fourier_t(chi)
            _, _, _, dt_ex, _, _, _ = self.derivs_dchi(chi)
            rel = abs(dt_f - dt_ex) / max(abs(dt_ex), 1.0e-30)
            if rel > max_rel_err:
                max_rel_err = rel
        self.max_fourier_err = max_rel_err
        if max_rel_err > 1.0e-10:
            raise ValueError(
                f"Spectral Fourier table error {max_rel_err:.3e} > 1e-10 (ecc too high)"
            )

        # Offset for initial (chi0, phi0)
        n0 = math.floor(self.chi0 / (2.0 * math.pi))
        chi0_mod = self.chi0 - n0 * 2.0 * math.pi
        t0_mod, _ = self._eval_fourier_t(chi0_mod)
        self.t0_offset = n0 * self.t_rad + t0_mod
        self.phi0_offset = self.phi0 - (n0 * self.dphi_rad + self._eval_fourier_phi(chi0_mod))

    def derivs_dchi(self, chi: float):
        c = math.cos(chi)
        s = math.sin(chi)
        cos_d = _Dual1(c, -s)
        sin_d = _Dual1(s, c)
        D1 = 1.0 + self.ecc * cos_d
        D1_2 = D1 * D1
        r_tilde = self.p / D1
        dr_tilde = (self.p * self.ecc * sin_d) / D1_2
        J_chi = self.p - (self.geo_x2 / self.p) * (
            3.0 - self.ecc * self.ecc + 2.0 * self.ecc * cos_d
        )
        dchi_dtau = (D1_2 / (self.p * self.p)) * J_chi.sqrt()

        a2 = self.a1 * self.a1
        r2 = r_tilde * r_tilde
        Delta_t = r2 - 2.0 * r_tilde + a2
        inv_r = 1.0 / r_tilde
        inv_Delta = 1.0 / Delta_t

        dt_bl_dtau = inv_Delta * (
            (r2 + a2 + 2.0 * a2 * inv_r) * self.geo_E - 2.0 * self.a1 * self.geo_L * inv_r
        )
        dphi_bl_dtau = inv_Delta * (
            (1.0 - 2.0 * inv_r) * self.geo_L + 2.0 * self.a1 * self.geo_E * inv_r
        )
        dt_ks = self.m_geo * (
            dt_bl_dtau / dchi_dtau + (2.0 * r_tilde * inv_Delta) * dr_tilde
        )
        dphi_ks = dphi_bl_dtau / dchi_dtau + (self.a1 * inv_Delta) * dr_tilde
        return (
            self.m_geo * r_tilde.v,
            self.m_geo * dr_tilde.v,
            self.m_geo * dr_tilde.d,
            dt_ks.v,
            dt_ks.d,
            dphi_ks.v,
            dphi_ks.d,
        )

    def _eval_fourier_t(self, chi: float):
        ks = np.arange(1, self.n_modes + 1, dtype=np.float64)
        ck = np.cos(ks * chi)
        sk = np.sin(ks * chi)
        a0 = self.t_rad / (2.0 * math.pi)
        t_val = a0 * chi + self.dt_c0 + float(np.dot(self.dt_cos, ck) + np.dot(self.dt_sin, sk))
        dt_val = a0 + float(np.dot(ks * self.dt_sin, ck) - np.dot(ks * self.dt_cos, sk))
        return t_val, dt_val

    def _eval_fourier_phi(self, chi: float) -> float:
        ks = np.arange(1, self.n_modes + 1, dtype=np.float64)
        ck = np.cos(ks * chi)
        sk = np.sin(ks * chi)
        a0 = self.dphi_rad / (2.0 * math.pi)
        return a0 * chi + self.dphi_c0 + float(
            np.dot(self.dphi_cos, ck) + np.dot(self.dphi_sin, sk)
        )

    def state_at_time(self, t: float) -> dict:
        t_tot = t + self.t0_offset
        n_rad = math.floor(t_tot / self.t_rad)
        t_mod = min(max(t_tot - n_rad * self.t_rad, 0.0), self.t_rad)

        lo, hi = 0.0, 2.0 * math.pi
        chi_mod = (2.0 * math.pi / self.t_rad) * t_mod
        tol_t = 1.0e-14 * self.t_rad
        for _ in range(24):
            t_f, dt_f = self._eval_fourier_t(chi_mod)
            f = t_f - t_mod
            if f < 0.0:
                lo = chi_mod
            else:
                hi = chi_mod
            if abs(f) <= tol_t:
                break
            chi_new = (chi_mod - f / dt_f) if dt_f > 0.0 else (0.5 * (lo + hi))
            if chi_new <= lo or chi_new >= hi:
                chi_new = 0.5 * (lo + hi)
            step = abs(chi_new - chi_mod)
            chi_mod = chi_new
            if step <= 1.0e-15:
                break

        chi_unwrap = 2.0 * math.pi * n_rad + chi_mod
        phi = self.phi0_offset + n_rad * self.dphi_rad + self._eval_fourier_phi(chi_mod)
        r_v, dr_dc, d2r_dc2, dt_dc, d2t_dc2, dp_dc, d2p_dc2 = self.derivs_dchi(chi_mod)

        chi_dot = 1.0 / dt_dc
        chi_dot2 = chi_dot * chi_dot
        chi_ddot = -d2t_dc2 * chi_dot2 * chi_dot

        dr_dt = dr_dc * chi_dot
        d2r_dt2 = d2r_dc2 * chi_dot2 + dr_dc * chi_ddot
        dphi_dt = dp_dc * chi_dot
        d2phi_dt2 = d2p_dc2 * chi_dot2 + dp_dc * chi_ddot

        a_dim = self.a1 * self.m_geo
        cp, sp = math.cos(phi), math.sin(phi)
        x_rel = r_v * cp - a_dim * sp
        y_rel = r_v * sp + a_dim * cp
        vx_rel = dr_dt * cp - y_rel * dphi_dt
        vy_rel = dr_dt * sp + x_rel * dphi_dt
        ax_rel = d2r_dt2 * cp - (dr_dt * sp + vy_rel) * dphi_dt - y_rel * d2phi_dt2
        ay_rel = d2r_dt2 * sp + (dr_dt * cp + vx_rel) * dphi_dt + x_rel * d2phi_dt2

        return {
            "r": r_v,
            "dr_dt": dr_dt,
            "d2r_dt2": d2r_dt2,
            "phi": phi,
            "dphi_dt": dphi_dt,
            "d2phi_dt2": d2phi_dt2,
            "chi": chi_unwrap,
            "x_rel": x_rel,
            "y_rel": y_rel,
            "vx_rel": vx_rel,
            "vy_rel": vy_rel,
            "ax_rel": ax_rel,
            "ay_rel": ay_rel,
        }

    def jacobian(self) -> dict:
        """Return exact analytical partial derivatives d(E, L_tilde)/d(p, e) and J_geo."""
        Ed_p, Ld_p, _ = _constants_dual(_Dual1(self.p, 1.0), _Dual1(self.ecc, 0.0), self.a1)
        Ed_e, Ld_e, _ = _constants_dual(_Dual1(self.p, 0.0), _Dual1(self.ecc, 1.0), self.a1)
        J_geo = Ed_p.d * Ld_e.d - Ed_e.d * Ld_p.d
        return {
            "E": Ed_p.v,
            "L": Ld_p.v,
            "dE_dp": Ed_p.d,
            "dE_de": Ed_e.d,
            "dL_dp": Ld_p.d,
            "dL_de": Ld_e.d,
            "J_geo": J_geo,
        }

    def secular_rates(self, P_tot_gr: float, T_tot_gr: float, m2: float, m1: float | None = None,
                      P_tot_newt: float | None = None, T_tot_newt: float | None = None) -> dict:
        """Invert relative-orbit Killing rates (P_tot, T_tot) into relativistic (pdot, edot, adot)
        and Newtonian benchmarks using consistent reduced mass mu = m1*m2/M and total mass M.
        Note: for total mass M = m_geo and mass ratio q = 1/Q, m1 = M/(1+q), m2 = M*q/(1+q).
        """
        if m1 is None:
            m1 = self.m_geo - m2
        mu = (m1 * m2) / self.m_geo
        jac = self.jacobian()
        Edot_gr = P_tot_gr / mu
        Ldot_gr = T_tot_gr / (mu * self.m_geo)
        if self.ecc <= 0.0:
            pdot_gr = Ldot_gr / jac["dL_dp"]
            edot_gr = 0.0
            adot_gr = self.m_geo * pdot_gr
            J = 0.0
        else:
            J = jac["J_geo"]
            pdot_gr = (jac["dL_de"] * Edot_gr - jac["dE_de"] * Ldot_gr) / J
            edot_gr = (-jac["dL_dp"] * Edot_gr + jac["dE_dp"] * Ldot_gr) / J
            ome2 = 1.0 - self.ecc * self.ecc
            adot_gr = self.m_geo * (pdot_gr / ome2 + 2.0 * self.p * self.ecc * edot_gr / (ome2 * ome2))

        out = {
            "mu": mu,
            "Edot_gr": Edot_gr,
            "Ldot_gr": Ldot_gr,
            "pdot_gr": pdot_gr,
            "edot_gr": edot_gr,
            "adot_gr": adot_gr,
            "J_geo": J,
        }
        if P_tot_newt is not None and T_tot_newt is not None:
            Edot_nw = P_tot_newt / mu
            Ldot_nw = T_tot_newt / (mu * self.m_geo)
            pdot_nw = 2.0 * math.sqrt(self.p) * Ldot_nw
            if self.ecc <= 0.0:
                edot_nw = 0.0
                adot_nw = self.m_geo * pdot_nw
            else:
                ome2 = 1.0 - self.ecc * self.ecc
                edot_nw = (self.p / self.ecc) * Edot_nw - (ome2 / (self.ecc * math.sqrt(self.p))) * Ldot_nw
                adot_nw = self.m_geo * (pdot_nw / ome2 + 2.0 * self.p * self.ecc * edot_nw / (ome2 * ome2))
            out.update({
                "Edot_newt": Edot_nw,
                "Ldot_newt": Ldot_nw,
                "pdot_newt": pdot_nw,
                "edot_newt": edot_nw,
                "adot_newt": adot_nw,
            })
        return out
