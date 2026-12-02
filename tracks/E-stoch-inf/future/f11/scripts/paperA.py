"""Paper A's plateau-plus-cubic scenario (arXiv:2401.08530v2, Stochastic_Inflation.tex L842,
L847, caption of Fig. 1) in the units of the code, for F11 (Track E, future/f11).

Paper A, reduced Planck units M = 1 (judgement of repro/langevin/README.md L48-55, from the
consistency of V0 with H* = 1e-5): V = V0 for phi > phi_c = 9.056, V0 [3 x^2 - 2 x^3]
(x = phi/phi_c) below; phi* = 10, dphi/dN* = -2.0001 at N_b = 0; V0 from the Friedmann
constraint with H* = 1e-5.  Our backgrounds (repro/langevin/README.md L56-61, L154-159):
the printed velocity crosses phi_c only with a forward-Euler step of 0.01; the converged
background crosses at N_b = 3.045 with dphi/dN* = -2.00817706015478 ('tuned', run
E-20261123-021043-d00a314, results/simulate_summary.json).  A lattice evolves the converged
equations, so F11 uses the tuned background.

Code units (as usr/scripts/usr_reference.py L28-33): G = c = 1, time unit 1/H_u with
H_u = H(N_b = N_start) of the tuned background, a = 1 at N_start; and the field FLIPPED,
phi_c(code) = -phi(A)/sqrt(8 pi), so that Pi > 0 as in every tested deck (the code's kicks
are sign-safe, scalar_field.md section 7.3, but no deck with Pi < 0 has run).  Then
V_code(phi_code) = V_A(-sqrt(8 pi) phi_code)/(8 pi H_u^2).  The piecewise cubic is
represented exactly by the code's table potential (cubic Hermite between equally spaced
rows, athenak/src/scalar_field/scalar_field.hpp L95-115) when phi_c is a node.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

SQ8PI = np.sqrt(8.0 * np.pi)
PHI_C_A = 9.056
PHI0_A = 10.0
U0_PRINTED = -2.0001
U0_TUNED = -2.0081770601547833        # repro/langevin run E-20261123-021043-d00a314
H0_A = 1.0e-5
N_START = 2.0                         # paper A: noise on from 2 e-folds (L842)


def V0_of(u0):
    return H0_A ** 2 * (3.0 - 0.5 * u0 ** 2)


def VA(phi, V0):
    x = np.asarray(phi, float) / PHI_C_A
    return V0 * np.where(x >= 1.0, 1.0, 3 * x ** 2 - 2 * x ** 3)


def dVA(phi, V0):
    x = np.asarray(phi, float) / PHI_C_A
    return V0 * np.where(x >= 1.0, 0.0, (6 * x - 6 * x ** 2) / PHI_C_A)


def background_A(u0=U0_TUNED, Nend=8.0, rtol=1e-12, atol=1e-16):
    """Background in e-folds (A units): y = (phi, u = dphi/dN, ln H); dense in N.
    phi'' = -(3 - eps1)(u + V'/V), eps1 = u^2/2, H^2 = V/(3 - eps1).  The kink of V'' at
    phi_c is crossed with an event so the integrator does not step over it."""
    V0 = V0_of(u0)

    def rhs(N, y):
        phi, u = y[0], y[1]
        e1 = 0.5 * u * u
        du = -(3.0 - e1) * (u + dVA(phi, V0) / VA(phi, V0))
        return [u, du, -e1]

    def ev(N, y):
        return y[0] - PHI_C_A
    ev.terminal = True
    y0 = [PHI0_A, u0, np.log(H0_A)]
    s1 = solve_ivp(rhs, (0.0, Nend), y0, method="DOP853", rtol=rtol, atol=atol,
                   dense_output=True, events=ev)
    segs = [s1]
    if s1.status == 1:
        Nc = float(s1.t_events[0][0])
        s2 = solve_ivp(rhs, (Nc, Nend), s1.y_events[0][0], method="DOP853", rtol=rtol,
                       atol=atol, dense_output=True)
        segs.append(s2)
    else:
        Nc = None

    def at(N):
        N = np.atleast_1d(np.asarray(N, float))
        out = np.empty((3, N.size))
        for i, n in enumerate(N):
            s = segs[0] if (Nc is None or n <= Nc) else segs[1]
            out[:, i] = s.sol(n)
        return out
    return dict(V0=V0, u0=u0, N_cross=Nc, at=at)


class CodeUnits:
    """Paper A's scenario in code units from N_b = N_start (t = 0, a = 1)."""

    def __init__(self, u0=U0_TUNED, n_start=N_START):
        self.bgA = background_A(u0)
        self.n_start = n_start
        phi, u, lnH = self.bgA["at"](n_start)[:, 0]
        self.H_u = float(np.exp(lnH))
        self.V0 = self.bgA["V0"]
        self.phi0 = float(-phi / SQ8PI)                        # flipped
        self.pi0 = float(-u * self.H_u / (SQ8PI * self.H_u))   # = -u/sqrt(8 pi): dphi_c/dt_c
        self.phic = float(-PHI_C_A / SQ8PI)

    def V(self, p):
        return VA(-SQ8PI * np.asarray(p, float), self.V0) / (8.0 * np.pi * self.H_u ** 2)

    def dV(self, p):
        return -SQ8PI * dVA(-SQ8PI * np.asarray(p, float), self.V0) / (8.0 * np.pi * self.H_u ** 2)

    def background(self, tend, t_eval=None, rtol=1e-12, atol=1e-15):
        """phi, Pi, ln a in code time with H^2 = (8 pi/3)(Pi^2/2 + V); dense output."""
        def rhs(t, y):
            p, q, la = y
            H = np.sqrt(PI8_3 * (0.5 * q * q + self.V(p)))
            return [q, -3.0 * H * q - self.dV(p), H]

        def ev(t, y):
            return y[0] - self.phic
        sol = []
        y0 = [self.phi0, self.pi0, 0.0]
        t0 = 0.0
        while True:
            s = solve_ivp(rhs, (t0, tend), y0, method="DOP853", rtol=rtol, atol=atol,
                          dense_output=True, events=ev)
            sol.append(s)
            if s.status == 1 and s.t_events[0][0] < tend and len(sol) == 1:
                t0 = float(s.t_events[0][0])
                y0 = s.y_events[0][0]
                y0[0] = self.phic + 1e-15
                continue
            break
        self._segs = sol
        return sol

    def bg_at(self, t):
        t = np.atleast_1d(np.asarray(t, float))
        out = np.empty((3, t.size))
        for i, tt in enumerate(t):
            s = self._segs[0]
            if len(self._segs) > 1 and tt > self._segs[1].t[0]:
                s = self._segs[1]
            out[:, i] = s.sol(tt)
        return out

    def hubble(self, p, q):
        return np.sqrt(PI8_3 * (0.5 * q * q + self.V(p)))

    def t_of_phi(self, phistar, tmax):
        return brentq(lambda tt: self.bg_at(tt)[0, 0] - phistar, 0.0, tmax, xtol=1e-14)

    def write_table(self, path, n=4001, span_A=(8.5, 10.5)):
        """Rows 'phi V dV/dphi' equally spaced in phi_code with phi_c a node."""
        lo_c, hi_c = -span_A[1] / SQ8PI, -span_A[0] / SQ8PI
        h = (hi_c - lo_c) / (n - 1)
        m = int(round((self.phic - lo_c) / h))
        lo = self.phic - m * h
        p = lo + h * np.arange(n)
        p[m] = self.phic
        with open(path, "w") as fp:
            fp.write("# paper A plateau + cubic (arXiv:2401.08530 L847), code units, field flipped\n")
            fp.write(f"# V0_A = {self.V0:.17e}  H_u = {self.H_u:.17e}  phi_c(code) = {self.phic:.17e}  node {m}\n")
            fp.write("# phi  V  dV/dphi\n")
            for x in p:
                fp.write(f"{x:.17e} {float(self.V(x)):.17e} {float(self.dV(x)):.17e}\n")
        return dict(n=n, h=h, node=m, lo=float(lo))


PI8_3 = 8.0 * np.pi / 3.0
