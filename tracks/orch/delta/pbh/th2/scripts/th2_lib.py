"""TH-2 library: background from eta_H(N), linear modes, and the tree-level in-in bispectrum of zeta.

Planck units (reduced Planck mass 1), a = e^N, comoving wave number k = kappa * H(N = 0) (M1's k_ref).
Conventions (techpaper 01): <zeta zeta> = (2 pi)^3 delta P, B = (6/5) f_NL (P1 P2 + P2 P3 + P3 P1).
eps = -dln H/dN, eta = eta_H = -phi_NN/phi_N + eps (so dln eps/dN = eps2 = 2 (eps - eta_H)), as m1/trackE/sigw_model.py.

Cubic action (Maldacena's form; chi = a^2 eps d^-2 zeta_dot), per unit N:
  L = a^3 eps^2 H zeta zeta_N^2 + (a eps^2/H) zeta (d zeta)^2 - 2 a^3 eps^2 H (1 - eps/4) zeta_N d_i zeta d_i d^-2 zeta_N
      + (a^3 eps H/2) eps2_N zeta^2 zeta_N + (a^3 eps^3 H/4) d^2 zeta (d d^-2 zeta_N)^2 + (redefinition)
  zeta = zeta_n + (eps2/4) zeta_n^2 + zeta_n zeta_n,N + (terms with gradients, dropped: O((k/aH)^2)).
In-in: <Q> = 2 Im int dN <L_I(N) Q(N0)>. With w_i(N) = u_i^*(N0) u_i(N) = R_i + i G_i, G_i the commutator function
integrated BACKWARDS from N0 (G = 0, G_N = -1/(4 a^3 eps H)), every vertex is 2 Im int g(N) [product of w, w_N].
"""
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "m1", "trackE")))
import sigw_model as S  # noqa: E402


class BG:
    """Background on a uniform grid of N. eta(n, seg), deta(n, seg): eta_H and its smooth derivative on segment
    `seg` (segments are separated by `breaks`, where eta_H may jump)."""

    def __init__(self, eta, deta, breaks=(), n_anchor=-2.0, eps_anchor=S.EPS_CMB, v_anchor=S.V_CMB,
                 nlo=-16.0, nhi=8.5, dn=2.5e-4, phi_anchor=S.PHI_CMB):
        self.nlo, self.dn = nlo, dn
        self.n = int(round((nhi - nlo)/dn)) + 1
        self.N = nlo + dn*np.arange(self.n)
        self.eta_fn, self.deta_fn = eta, deta
        self.ib = [int(round((b - nlo)/dn)) for b in breaks]
        ia = int(round((n_anchor - nlo)/dn))
        y = np.empty((3, self.n))
        ya = np.array([np.log(eps_anchor), 0.5*np.log(v_anchor/(3.0 - eps_anchor)), phi_anchor])
        y[:, ia] = ya
        edges = [0] + self.ib + [self.n - 1]
        kw = dict(method="DOP853", rtol=1e-12, atol=1e-14, max_step=0.02)
        # forward
        for s in range(len(edges) - 1):
            lo, hi = edges[s], edges[s + 1]
            if hi <= ia:
                continue
            lo2 = max(lo, ia)
            sol = solve_ivp(self._rhs, (self.N[lo2], self.N[hi]), y[:, lo2], t_eval=self.N[lo2:hi + 1], args=(s,), **kw)
            y[:, lo2:hi + 1] = sol.y
        for s in range(len(edges) - 2, -1, -1):
            lo, hi = edges[s], edges[s + 1]
            if lo >= ia:
                continue
            hi2 = min(hi, ia)
            sol = solve_ivp(self._rhs, (self.N[hi2], self.N[lo]), y[:, hi2], t_eval=self.N[lo:hi2 + 1][::-1], args=(s,), **kw)
            y[:, lo:hi2 + 1] = sol.y[:, ::-1]
        self.lne, self.lnh, self.phi = y
        self.eps, self.H = np.exp(y[0]), np.exp(y[1])
        seg = np.zeros(self.n, int)
        for b in self.ib:
            seg[b:] += 1                      # value at a break: right side
        self.seg = seg
        self.eta = np.array([eta(x, s) for x, s in zip(self.N, seg)]) if self.ib else eta(self.N, 0)
        self.deta = np.array([deta(x, s) for x, s in zip(self.N, seg)]) if self.ib else deta(self.N, 0)
        self.eps2 = 2.0*(self.eps - self.eta)
        self.eps2_N = 2.0*(self.eps*self.eps2 - self.deta)
        # jumps of eps2 at the breaks
        self.jump = [-2.0*(eta(self.N[b], k + 1) - eta(self.N[b], k)) for k, b in enumerate(self.ib)]
        self.i0 = int(round((0.0 - nlo)/dn))
        self.h_in = float(self.H[self.i0])
        self.a = np.exp(self.N)

    def _rhs(self, n, y, s):
        e = np.exp(y[0])
        et = self.eta_fn(n, s)
        return [2.0*(e - et), -e, -np.sqrt(2.0*e)]

    def idx(self, n):
        return int(round((n - self.nlo)/self.dn))

    def kah(self, kappa):
        return kappa*self.h_in*np.exp(-self.N)/self.H

    def _coef(self, n):
        t = (n - self.nlo)/self.dn
        i = min(max(int(t), 0), self.n - 2)
        f = t - i
        le = self.lne[i] + f*(self.lne[i + 1] - self.lne[i])
        lh = self.lnh[i] + f*(self.lnh[i + 1] - self.lnh[i])
        return np.exp(le), lh

    def segments(self, ia, ib_):
        """Index pairs (lo, hi, seg) covering [ia, ib_] split at the breaks."""
        edges = [ia] + [b for b in self.ib if ia < b < ib_] + [ib_]
        out = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            out.append((lo, hi, int(sum(1 for b in self.ib if b <= lo))))
        return out


def m1_bg(delta_n, v_cmb, **kw):
    m = S.Model("caseI", delta_n, 0.5)
    return BG(lambda n, s: m.eta(n), lambda n, s: m.deta(n), v_anchor=v_cmb, **kw)


def cai_bg(h, n_e=3.0, w=0.3, eps_anchor=1e-4, **kw):
    """Slow roll -> USR (eta_H = 3, tanh join of width w at N = 0) -> linear potential at N_e with
    h = 6 sqrt(2 eps_V)/pi_e (h < 0); r = h/6."""
    r = h/6.0

    def eta(n, s):
        if s == 0:
            return 1.5*(1.0 + np.tanh(n/w))
        e = (1.0 + r)*np.exp(-3.0*(n - n_e))
        return 3.0*e/(e - r)

    def deta(n, s):
        if s == 0:
            return 1.5/w/np.cosh(n/w)**2
        e = (1.0 + r)*np.exp(-3.0*(n - n_e))
        return 9.0*e*r/(e - r)**2

    return BG(eta, deta, breaks=(n_e,), eps_anchor=eps_anchor, **kw)


# ------------------------------------------------------------------------------------------------ modes
def _mrhs(n, y, bg, k, s):
    e, lh = bg._coef(n)
    x2 = (k*np.exp(-n - lh))**2
    fr = 3.0 + e - 2.0*bg.eta_fn(n, s)
    m = y.size//2
    return np.concatenate([y[m:], -fr*y[m:] - x2*y[:m]])


def mode_fwd(bg, kappa, kstart=1000.0, rtol=1e-10, i_end=None):
    """u, u_N on the grid (zero before the start index i0). Returns (i0, u, uN)."""
    x = bg.kah(kappa)
    i0 = int(np.argmax(x <= kstart))
    i_end = bg.n - 1 if i_end is None else i_end
    n_i = bg.N[i0]
    e, h, et = bg.eps[i0], bg.H[i0], bg.eta[i0]
    a = np.exp(n_i)
    k = kappa*bg.h_in
    ah = a*h
    tau = -1.0/((1.0 - e)*ah)
    ph = np.exp(-1j*k*tau)/np.sqrt(2.0*k)
    v = ph*(1.0 - 1j/(k*tau))
    dv = -1j*k*v + ph*1j/(k*tau*tau)
    z = a*np.sqrt(2.0*e)
    dz = ah*z*(1.0 + e - et)
    r0, d0 = v/z, (dv/z - v*dz/z**2)/ah
    u = np.zeros(bg.n, complex)
    un = np.zeros(bg.n, complex)
    y = np.array([r0.real, r0.imag, d0.real, d0.imag])
    for lo, hi, s in bg.segments(i0, i_end):
        sol = solve_ivp(_mrhs, (bg.N[lo], bg.N[hi]), y, method="DOP853", t_eval=bg.N[lo:hi + 1], rtol=rtol,
                        atol=1e-60, args=(bg, k, s))
        if sol.status != 0:
            raise RuntimeError(sol.message)
        u[lo:hi + 1] = sol.y[0] + 1j*sol.y[1]
        un[lo:hi + 1] = sol.y[2] + 1j*sol.y[3]
        y = sol.y[:, -1]
    return i0, u, un


def mode_bwd(bg, kappa, i0, ie, rtol=1e-10):
    """Commutator function G = Im[u^*(N_e) u(N)] on [i0, ie]: G(N_e) = 0, G_N(N_e) = -1/(4 a^3 eps H)."""
    k = kappa*bg.h_in
    g = np.zeros(bg.n)
    gn = np.zeros(bg.n)
    y = np.array([0.0, -1.0/(4.0*bg.a[ie]**3*bg.eps[ie]*bg.H[ie])])
    for lo, hi, s in bg.segments(i0, ie)[::-1]:
        if hi == lo:
            continue
        sol = solve_ivp(_mrhs, (bg.N[hi], bg.N[lo]), y, method="DOP853", t_eval=bg.N[lo:hi + 1][::-1], rtol=rtol,
                        atol=1e-60, args=(bg, k, s))
        if sol.status != 0:
            raise RuntimeError(sol.message)
        g[lo:hi + 1] = sol.y[0][::-1]
        gn[lo:hi + 1] = sol.y[1][::-1]
        y = sol.y[:, -1]
    return g, gn


def mode_w(bg, kappa, ie, kstart=1000.0, fwd=None):
    """dict(kappa, k, i0, w, wN, P, dP, wr_check) with w = u^*(N_e) u = R + i G on the grid up to ie."""
    i0, u, un = mode_fwd(bg, kappa, kstart, i_end=ie) if fwd is None else fwd
    g, gn = mode_bwd(bg, kappa, i0, ie)
    c = np.conj(u[ie])
    wf = c*u[:ie + 1]
    w = wf.real + 1j*g[:ie + 1]
    wn = (c*un[:ie + 1]).real + 1j*gn[:ie + 1]
    # diagnostic: forward imaginary part against the backward one where the forward one is reliable
    j = i0 + (ie - i0)//4
    chk = float(abs(wf.imag[j] - g[j])/(abs(g[j]) + 1e-300))
    return dict(kappa=kappa, k=kappa*bg.h_in, i0=i0, w=w, wN=wn, P=float(abs(u[ie])**2),
                dP=float(2.0*(c*un[ie]).real), chk=chk)


# ------------------------------------------------------------------------------------------------ in-in
def _trapz(f, dn):
    return dn*(f.sum() - 0.5*(f[0] + f[-1]))


def bispectrum(bg, m1, m2, m3, ie, delta=0.03, eps_terms=True):
    """Tree-level B(k1, k2, k3) of zeta at N_e = bg.N[ie]. Returns dict of f_NL contributions:
    f4 (eps2' vertex), fb (redefinition), f1, f2, f3, f5 (eps^2 and eps^3 vertices), f (total), fbulk = f - fb."""
    ms = (m1, m2, m3)
    lo = max(m["i0"] for m in ms)
    sl = slice(lo, ie + 1)
    w = [m["w"][sl] for m in ms]
    wn = [m["wN"][sl] for m in ms]
    k = [m["k"] for m in ms]
    P = [m["P"] for m in ms]
    dP = [m["dP"] for m in ms]
    a, e, H = bg.a[sl], bg.eps[sl], bg.H[sl]
    dn = bg.dn
    pp = P[0]*P[1] + P[1]*P[2] + P[2]*P[0]
    un_ = wn[0]*w[1]*w[2] + w[0]*wn[1]*w[2] + w[0]*w[1]*wn[2]
    g4 = 0.5*a**3*e*H*bg.eps2_N[sl]
    x4 = _trapz(g4*un_, dn)
    for b, dj in zip(bg.ib, bg.jump):
        if lo < b < ie:
            j = b - lo
            x4 += 0.5*a[j]**3*e[j]*H[j]*dj*un_[j]
    out = dict(f4=(5.0/6.0)*4.0*x4.imag/pp)
    dpp = dP[0]*(P[1] + P[2]) + dP[1]*(P[0] + P[2]) + dP[2]*(P[0] + P[1])
    out["fb_eps2"] = (5.0/6.0)*0.5*bg.eps2[ie]
    out["fb_dot"] = (5.0/6.0)*0.5*dpp/pp
    out["fb"] = out["fb_eps2"] + out["fb_dot"]
    if eps_terms:
        kt = k[0] + k[1] + k[2]
        damp = np.exp(-delta*kt/(a*H))
        g1 = a**3*e*e*H*damp
        x1 = _trapz(g1*2.0*(w[0]*wn[1]*wn[2] + w[1]*wn[0]*wn[2] + w[2]*wn[0]*wn[1]), dn)
        g2 = a*e*e/H*damp
        x2 = _trapz(g2*(k[0]**2 + k[1]**2 + k[2]**2)*w[0]*w[1]*w[2], dn)
        v3 = 0.0
        v5 = 0.0
        for (i, j, l) in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
            dot = 0.5*(k[i]**2 - k[j]**2 - k[l]**2)            # k_j . k_l
            v3 = v3 + (dot/k[l]**2)*wn[i]*w[j]*wn[l]
        for (i, j, l) in ((0, 1, 2), (1, 0, 2), (2, 0, 1)):
            dot = 0.5*(k[i]**2 - k[j]**2 - k[l]**2)
            v5 = v5 + 2.0*k[i]**2*dot/(k[j]**2*k[l]**2)*w[i]*wn[j]*wn[l]
        x3 = _trapz(-2.0*g1*(1.0 - 0.25*e)*v3, dn)
        x5 = _trapz(0.25*g1*e*v5, dn)
        for nm, x in (("f1", x1), ("f2", x2), ("f3", x3), ("f5", x5)):
            out[nm] = (5.0/6.0)*2.0*x.imag/pp
    else:
        out.update(f1=0.0, f2=0.0, f3=0.0, f5=0.0)
    out["feps"] = out["f1"] + out["f2"] + out["f3"] + out["f5"]
    out["fbulk"] = out["f4"] + out["feps"]
    out["f"] = out["fbulk"] + out["fb"]
    return out


def power_k(bg, kappas, ie):
    """Dimensionless power at N_e for the kappas (forward modes only)."""
    out = []
    for kap in kappas:
        _, u, _ = mode_fwd(bg, kap, i_end=ie)
        k = kap*bg.h_in
        out.append(k**3*abs(u[ie])**2/(2.0*np.pi**2))
    return np.array(out)
