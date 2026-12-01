#!/usr/bin/env python3
"""Reference for the stochastic graviton (tensor) sources of SPEC.md (tensor/spec).

Written for Track E (E-stoch-inf), 2026-12-01. Owes nothing to core: no import from athenak/ or
python/nrpic/. Everything is in the code units of the decks (G = c = 1, time and length in 1/H*,
a* = 1 at t* = 0, box L = 2 pi/sigma), except `table1_background`, which works with Mpl = 1.

Contents
  Background           Friedmann + Klein-Gordon in e-folds N (N = 0 at t*), both directions
  DeSitter             exact de Sitter background (for the unit tests)
  window(...)          W, dW/dtau, d2W/dtau2 of SPEC section 5 (= scalar SPEC section 3)
  ModeSolver           tensor h_k and scalar R_k per shell from Bunch-Davies (SPEC 4.2)
  shells(nmax2)        lattice shells |n|^2 with hemisphere counts
  hemisphere(nmax2)    all wave vectors n of the hemisphere H
  stencil symbols      qh (centred first difference), qq^2 (second difference) per nghost
  polarisations(...)   eps^+, eps^x of SPEC 6.2
  write_modefile(...)  tensor mode file of SPEC 4.4

Command line:  python3 -I tensor_ref.py modefile --case sr|usr --nmax2 4096 --out FILE
"""
import argparse
import math
import sys

import numpy as np
from scipy.integrate import solve_ivp

FOUR_PI = 4.0 * math.pi
EIGHT_PI = 8.0 * math.pi

# The decks of Track E (repro/scope/inputs/{sr,usr}_paper.athinput; header of the scalar mode
# files ladder/inputs/modes_n4096.txt and usr/inputs/modes_usr_n4096.txt for H*/Mpl).
DECKS = {
    "sr": dict(potential="quadratic", mass=1.82877655899024605e-01,
               phi0=-2.66679478988261254e+00, pi0=2.97300406808996935e-02,
               hstar_mpl=9.4869151038e-06, tlim=8.5),
    "usr": dict(potential="inflection", lam=5.33317648526340374e+05,
                vev=3.94952857597418439e-02,
                phi0=-1.64328188347202975e-01, pi0=3.23658652791244811e-02,
                hstar_mpl=9.362318773880681e-06, tlim=10.437508874065651),
}


# ------------------------------------------------------------------------------------------
# potentials (code units)
def potential(case_or_params):
    p = DECKS[case_or_params] if isinstance(case_or_params, str) else case_or_params
    if p["potential"] == "quadratic":
        m2 = p["mass"] ** 2

        def V(f):
            return 0.5 * m2 * f * f

        def dV(f):
            return m2 * f
        return V, dV
    lam, v = p["lam"], p["vev"]
    s2 = math.sqrt(2.0)

    def V(f):
        num = lam * v**4 * f * f * (3 * f * f + 2 * s2 * f * v + 6 * v * v)
        den = 3.0 * (3 * f * f + 2 * v * v) ** 2
        return num / den

    def dV(f):
        # derivative of V by the quotient rule
        g = lam * v**4 * (3 * f**4 + 2 * s2 * f**3 * v + 6 * f * f * v * v)
        dg = lam * v**4 * (12 * f**3 + 6 * s2 * f * f * v + 12 * f * v * v)
        d = 3.0 * (3 * f * f + 2 * v * v) ** 2
        dd = 3.0 * 2 * (3 * f * f + 2 * v * v) * 6 * f
        return (dg * d - g * dd) / (d * d)
    return V, dV


# ------------------------------------------------------------------------------------------
class Background:
    """Homogeneous universe of a deck, in e-folds N (N = 0 at t*), code units.

    y = (phi, phi_N, t, ln a = N): H^2 = 8 pi V / (3 - 4 pi phi_N^2), eps1 = 4 pi phi_N^2,
    phi_NN = -(3 - eps1) phi_N - V'/H^2, dt/dN = 1/H.  eps2 = -d ln eps1/dN (Launay's sign).
    """

    def __init__(self, case, nmin=-7.0, nmax=None, rtol=1e-12):
        self.case = case
        p = DECKS[case]
        self.p = p
        self.V, self.dV = potential(case)
        H0 = math.sqrt(EIGHT_PI / 3.0 * (0.5 * p["pi0"] ** 2 + self.V(p["phi0"])))
        self.H0 = H0  # should be 1 in code units
        phiN0 = p["pi0"] / H0
        if nmax is None:
            nmax = 11.0
        y0 = [p["phi0"], phiN0, 0.0]
        f = self._rhs
        fw = solve_ivp(f, (0.0, nmax), y0, method="DOP853", rtol=rtol, atol=1e-14,
                       dense_output=True)
        bw = solve_ivp(f, (0.0, nmin), y0, method="DOP853", rtol=rtol, atol=1e-14,
                       dense_output=True)
        if not (fw.success and bw.success):
            raise RuntimeError("background integration failed")
        self._fw, self._bw = fw.sol, bw.sol
        self.nmin, self.nmax = nmin, nmax
        # tables for fast scalar evaluation (linear interpolation, dN = 1e-4)
        self._dN = 1e-4
        grid = np.arange(nmin, nmax + 0.5 * self._dN, self._dN)
        self._g0 = grid[0]
        st = self.state(grid)
        phi, phiN = st[0], st[1]
        e1 = FOUR_PI * phiN**2
        H2 = EIGHT_PI * self.V(phi) / (3.0 - e1)
        phiNN = -(3.0 - e1) * phiN - self.dV(phi) / H2
        self._tabH = np.sqrt(H2)
        self._tabe1 = e1
        self._tabe2 = -2.0 * phiNN / phiN
        self._ntab = len(grid)

    def fast(self, N):
        """(H, eps1, eps2) at a scalar N by linear interpolation of the tables."""
        u = (N - self._g0) / self._dN
        i = int(u)
        if i < 0:
            i = 0
        elif i > self._ntab - 2:
            i = self._ntab - 2
        w = u - i
        H = self._tabH[i] * (1 - w) + self._tabH[i + 1] * w
        e1 = self._tabe1[i] * (1 - w) + self._tabe1[i + 1] * w
        e2 = self._tabe2[i] * (1 - w) + self._tabe2[i + 1] * w
        return H, e1, e2

    def _rhs(self, N, y):
        phi, phiN, _t = y
        e1 = FOUR_PI * phiN * phiN
        H2 = EIGHT_PI * self.V(phi) / (3.0 - e1)
        return [phiN, -(3.0 - e1) * phiN - self.dV(phi) / H2, 1.0 / math.sqrt(H2)]

    def state(self, N):
        N = np.asarray(N, dtype=float)
        out = np.empty((3,) + N.shape)
        m = N >= 0
        if np.any(m):
            out[:, m] = self._fw(N[m])
        if np.any(~m):
            out[:, ~m] = self._bw(N[~m])
        return out

    def H(self, N):
        phi, phiN, _ = self.state(N)
        e1 = FOUR_PI * phiN**2
        return np.sqrt(EIGHT_PI * self.V(phi) / (3.0 - e1))

    def eps1(self, N):
        _, phiN, _ = self.state(N)
        return FOUR_PI * phiN**2

    def eps2(self, N):
        """Launay's eps2 = -d ln eps1/dN = -2 phi_NN/phi_N."""
        phi, phiN, _ = self.state(N)
        e1 = FOUR_PI * phiN**2
        H2 = EIGHT_PI * self.V(phi) / (3.0 - e1)
        phiNN = -(3.0 - e1) * phiN - self.dV(phi) / H2
        return -2.0 * phiNN / phiN

    def t(self, N):
        return self.state(N)[2]

    def N_of_t(self, t):
        """Inverse of t(N) on the forward branch (bisection on the dense output)."""
        t = np.atleast_1d(np.asarray(t, dtype=float))
        lo = np.zeros_like(t)
        hi = np.full_like(t, self.nmax)
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            tm = self.t(mid)
            lo = np.where(tm < t, mid, lo)
            hi = np.where(tm < t, hi, mid)
        return 0.5 * (lo + hi)


class DeSitter:
    """Exact de Sitter with H = 1 (code units), a = e^N, eps1 = eps2 = 0."""
    case = "desitter"
    H0 = 1.0

    def H(self, N):
        return np.ones_like(np.asarray(N, dtype=float))

    def eps1(self, N):
        return np.zeros_like(np.asarray(N, dtype=float))

    def eps2(self, N):
        return np.zeros_like(np.asarray(N, dtype=float))

    def t(self, N):
        return np.asarray(N, dtype=float)

    def fast(self, N):
        return 1.0, 0.0, 0.0


# ------------------------------------------------------------------------------------------
def window(k, N, bg, s=5.0, sigma=1.0):
    """W, dW/dtau, d2W/dtau2 (tau = proper time of the background), SPEC section 5."""
    H = bg.H(N)
    e1 = bg.eps1(N)
    e2 = bg.eps2(N)
    a = np.exp(N)
    x = s * np.log(sigma * a * H / k)
    th = np.tanh(x)
    sech2 = 1.0 - th * th
    W = 0.5 * (1.0 + th)
    Wd = 0.5 * s * sech2 * H * (1.0 - e1)
    Wdd = 0.5 * s * sech2 * (-2.0 * s * th * H * H * (1.0 - e1) ** 2
                             + H * H * e1 * (e2 - 1.0 + e1))
    return W, Wd, Wdd


def window_fast(k, N, bg, s=5.0, sigma=1.0):
    """Scalar version of window() using bg.fast."""
    H, e1, e2 = bg.fast(N)
    x = s * math.log(sigma * math.exp(N) * H / k)
    th = math.tanh(x)
    sech2 = 1.0 - th * th
    return (0.5 * (1.0 + th), 0.5 * s * sech2 * H * (1.0 - e1),
            0.5 * s * sech2 * (-2.0 * s * th * H * H * (1.0 - e1) ** 2 + H * H * e1 * (e2 - 1.0 + e1)))


# ------------------------------------------------------------------------------------------
class ModeSolver:
    """Tensor (spin 2, one polarisation) and scalar (comoving curvature) mode functions.

    Variable: N. Tensor:  h_NN + (3 - eps1) h_N + (k/(aH))^2 h = 0.
                Scalar:  R_NN + (3 - eps1 - eps2) R_N + (k/(aH))^2 R = 0   (Launay eps2).
    Start at k/(aH) = x_start with the de Sitter Bunch-Davies form (SPEC 4.2):
      v = e^(-i k eta)/sqrt(2k) (1 - i aH/k), dv/deta = -i k v - (aH)^2/k * e^(-ik eta)/sqrt(2k) * (... )
    implemented through the exact de Sitter mode u(eta) = (1 + i k eta) e^(-i k eta)/sqrt(2 k^3)
    of h a/(sqrt2 amp) ... (see _bd).  Normalisation (SPEC 4.3): h = sqrt2 * amp * v/a,
    R = amp * v/(a sqrt(2 eps1)), amp = H*/Mpl, code units.
    """

    def __init__(self, bg, amp, x_start=200.0, rtol=1e-11):
        self.bg, self.amp, self.x_start, self.rtol = bg, amp, x_start, rtol

    def n_start(self, k):
        """N at which k/(aH) = x_start (Newton iteration on ln k - N - ln H(N) = ln x_start)."""
        N = math.log(k / self.x_start)
        for _ in range(50):
            H, e1, _e2 = self.bg.fast(N)
            g = math.log(k) - N - math.log(H) - math.log(self.x_start)
            dg = -1.0 + e1  # d/dN of (-N - ln H) = -1 + eps1
            dN = -g / dg
            N += dN
            if abs(dN) < 1e-14:
                break
        return N

    def _bd(self, k, N, kind):
        """Bunch-Davies data (h or R, d/dN) at N in the de Sitter WKB form, quasi-dS corrected
        by the local aH: the canonical u = v/(a) ... with x = k/(aH):
        v = e^{i x} /sqrt(2k) (1 + i/x)  (eta = -1/(aH) locally), and for the tensor
        h = sqrt2 amp v/a; dh/dN from the exact de Sitter derivative of v/a with the local H.
        """
        H, e1, e2 = self.bg.fast(N)
        a = math.exp(N)
        x = k / (a * H)
        # de Sitter: v/a = (H/sqrt(2k^3)) (1 + i k eta) e^{-i k eta}... with eta = -1/(aH):
        # -k eta = x, so v/a = H/sqrt(2 k^3) (1 - i x) e^{i x}, and d/dN (v/a) = H/sqrt(2k^3) * x^2 e^{ix}
        # (from d/dN = -x d/dx at fixed H; d/dx[(1 - i x) e^{ix}] = x e^{ix}).
        pref = H / math.sqrt(2.0 * k**3)
        va = pref * (1.0 - 1j * x) * np.exp(1j * x)
        va_N = -pref * x * x * np.exp(1j * x)
        if kind == "t":
            return math.sqrt(2.0) * self.amp * va, math.sqrt(2.0) * self.amp * va_N
        z = math.sqrt(2.0 * e1)
        # R = amp (v/a)/sqrt(2 eps1); d ln sqrt(2 eps1)/dN = -eps2/2 (Launay sign)
        R = self.amp * va / z
        R_N = self.amp * va_N / z + 0.5 * e2 * R
        return R, R_N

    def _rhs(self, k, kind):
        bg = self.bg

        def f(N, y):
            H, e1, e2 = bg.fast(N)
            fric = 3.0 - e1
            if kind == "s":
                fric -= e2
            x2 = (k / (math.exp(N) * H)) ** 2
            return [y[2], y[3], -fric * y[2] - x2 * y[0], -fric * y[3] - x2 * y[1]]
        return f

    def solve(self, k, N_out, kind="t", N0=None):
        """Mode at the e-folds N_out (sorted). Returns complex h(N_out), dh/dN(N_out)."""
        if N0 is None:
            N0 = self.n_start(k)
        h0, hN0 = self._bd(k, N0, kind)
        y0 = [h0.real, h0.imag, hN0.real, hN0.imag]
        N_out = np.asarray(N_out, dtype=float)
        if N_out[0] < N0:
            raise ValueError("output before the start")
        sc = abs(h0)
        sol = solve_ivp(self._rhs(k, kind), (N0, float(N_out[-1])), y0, method="DOP853",
                        rtol=self.rtol, atol=1e-6 * self.rtol * sc, t_eval=N_out)
        if not sol.success:
            raise RuntimeError(sol.message)
        y = sol.y
        return y[0] + 1j * y[1], y[2] + 1j * y[3]


# ------------------------------------------------------------------------------------------
def hemisphere(nmax2):
    """All n of the half space H with 0 < |n|^2 <= nmax2 (scalar_field.md 7.1)."""
    m = int(math.isqrt(nmax2))
    r = np.arange(-m, m + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing="ij")
    nx, ny, nz = nx.ravel(), ny.ravel(), nz.ravel()
    n2 = nx * nx + ny * ny + nz * nz
    inH = (nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))
    sel = inH & (n2 > 0) & (n2 <= nmax2)
    return np.stack([nx[sel], ny[sel], nz[sel]], axis=1)


def shells(nmax2):
    """Distinct |n|^2 of the hemisphere and the number of hemisphere modes per shell."""
    n = hemisphere(nmax2)
    n2 = (n * n).sum(axis=1)
    q2, cnt = np.unique(n2, return_counts=True)
    return q2, cnt


# stencil symbols (dimensionless, theta = k dx); utils/finite_diff.hpp
def qh_symbol(theta, ng):
    if ng == 2:
        return np.sin(theta)
    if ng == 3:
        return (4.0 / 3.0) * np.sin(theta) - (1.0 / 6.0) * np.sin(2 * theta)
    return 1.5 * np.sin(theta) - 0.3 * np.sin(2 * theta) + np.sin(3 * theta) / 30.0


def qq2_symbol(theta, ng):
    """minus the symbol of the second difference Dxx (positive), finite_diff.hpp."""
    if ng == 2:
        c = [-2.0, 1.0]
    elif ng == 3:
        c = [-5.0 / 2.0, 4.0 / 3.0, -1.0 / 12.0]
    else:
        c = [-49.0 / 18.0, 3.0 / 2.0, -3.0 / 20.0, 1.0 / 90.0]
    s = c[0] + sum(2.0 * c[m] * np.cos(m * theta) for m in range(1, len(c)))
    return -s


def polarisations(kappa, n):
    """eps^+ and eps^x (shape (M,3,3) each) by the rule of SPEC 6.2.

    kappa: (M,3) wave vectors (qh or k_n), n: (M,3) integer vectors of the hemisphere.
    """
    kappa = np.asarray(kappa, dtype=float)
    kn = np.linalg.norm(kappa, axis=1)
    khat = kappa / kn[:, None]
    axis = (n[:, 0] == 0) & (n[:, 1] == 0)
    e1 = np.zeros_like(khat)
    rho = np.sqrt(kappa[:, 0] ** 2 + kappa[:, 1] ** 2)
    with np.errstate(invalid="ignore", divide="ignore"):
        e1[:, 0] = np.where(axis, 1.0, -kappa[:, 1] / rho)
        e1[:, 1] = np.where(axis, 0.0, kappa[:, 0] / rho)
    e1[:, 2] = 0.0
    e2 = np.cross(khat, e1)
    e2[axis] = np.array([0.0, 1.0, 0.0])
    ep = np.einsum("mi,mj->mij", e1, e1) - np.einsum("mi,mj->mij", e2, e2)
    ex = np.einsum("mi,mj->mij", e1, e2) + np.einsum("mi,mj->mij", e2, e1)
    return ep, ex, khat, e1, e2


def kappa_of(n, N, ng, projector="stencil"):
    """Wave vector of SPEC 6.1 for a periodic box L = 2 pi (code units, sigma = 1): k = n."""
    L = 2.0 * math.pi
    dx = L / N
    k = 2.0 * math.pi * np.asarray(n, dtype=float) / L
    if projector == "continuum":
        return k
    return qh_symbol(k * dx, ng) / dx


# ------------------------------------------------------------------------------------------
def write_modefile(case, nmax2, path, x_start=200.0):
    bg = Background(case)
    amp = DECKS[case]["hstar_mpl"]
    ms = ModeSolver(bg, amp, x_start=x_start)
    q2, _cnt = shells(nmax2)
    H0 = float(bg.H(0.0))
    with open(path, "w") as fh:
        fh.write("# tensor mode file (SPEC section 4.4, tensor/spec of E-stoch-inf): one polarisation, "
                 "eps:eps = 2 convention\n")
        fh.write("# n2  Re_h  Im_h  Re_dh/dtau  Im_dh/dtau   (code units, tau = code time, h_k H*^(3/2))\n")
        fh.write("# case = %s  H*/Mpl = %.10e  Bunch-Davies at k/(aH) = %g  H(t*) code = %.15f\n"
                 % (case, amp, x_start, H0))
        for n2 in q2:
            k = math.sqrt(float(n2))
            h, hN = ms.solve(k, [0.0], "t")
            hd = hN[0] * H0  # dh/dtau = H dh/dN
            fh.write("%d %.17e %.17e %.17e %.17e\n" % (n2, h[0].real, h[0].imag, hd.real, hd.imag))
    return len(q2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("modefile")
    m.add_argument("--case", choices=["sr", "usr"], required=True)
    m.add_argument("--nmax2", type=int, default=4096)
    m.add_argument("--xstart", type=float, default=200.0)
    m.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "modefile":
        n = write_modefile(a.case, a.nmax2, a.out, a.xstart)
        print("wrote %d shells to %s" % (n, a.out))


if __name__ == "__main__":
    sys.exit(main())
