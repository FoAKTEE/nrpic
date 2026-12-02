"""Radiation-era kernel of the scalar-induced tensor spectrum (Kohri-Terada), own implementation.

Source read at the lines (kb-data/raw/arxiv/1804.08577/v2/src/2ndOrderGW_rev.tex):
  L126-128  metric of the Poisson gauge, (1 - 2 Psi) delta_ij + h_ij/2 (so h_ij is twice the TT metric part)
  L148      <h h> = delta 2 pi^2/k^3 P_h per polarisation
  L154      Omega_GW = (1/24) (k/(a H))^2 bar P_h, both polarisations
  L203      bar P_h = 4 int dv int du [(4v^2 - (1+v^2-u^2)^2)/(4uv)]^2 bar I^2 P(kv) P(ku)
  L233      the same in t = u+v-1, s = u-v (Jacobian 1/2): 2 int_0^inf dt int_-1^1 ds G(t,s) bar I^2 P P
  L300-301  x^2 bar I^2 (u, v) at late times;  L305-306 the same in (t, s)
  L322-323  Omega of a monochromatic P = A delta(ln k/k*)
The same kernel is 2604.03628v2 main.tex L247-273 (I_A, I_B, I_C).

In radiation domination a H = 1/eta, so (k/aH)^2 = x^2 and
    Omega(k) = (1/12) int_0^inf dt int_-1^1 ds G(t,s) [x^2 bar I^2](t,s) P(k u) P(k v)
             = (1/6)  int_0^inf dt int_0^1  ds ...      (the integrand is even in s).

Quadrature: composite Gauss-Legendre. t: panels uniform in z = ln t on [tmin, tmax], plus [0, tmin], with a
breakpoint at the singular line t = sqrt3 - 1 (log^2 singularity and the step of Theta, the same t for every s)
and geometric grading towards it from both sides. s: uniform panels on [0, 1].
"""
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import erf

SQ3 = np.sqrt(3.0)
T0 = SQ3 - 1.0


# ----------------------------------------------------------------------------- the kernel, three transcriptions
def x2I2_uv(u, v):
    """x^2 bar I^2 of 1804.08577:L300-301."""
    a = u * u + v * v - 3.0
    pref = 0.5 * (3.0 * a / (4.0 * u ** 3 * v ** 3)) ** 2
    # 3 - (u+v)^2 = (sqrt3 - u - v)(sqrt3 + u + v): no cancellation next to the singular line u + v = sqrt3
    lg = np.log(np.abs((SQ3 - u - v) * (SQ3 + u + v) / (3.0 - (u - v) ** 2)))
    return pref * ((-4.0 * u * v + a * lg) ** 2 + np.pi ** 2 * a ** 2 * ((u + v) > SQ3))


def x2I2_ts(t, s):
    """x^2 bar I^2 of 1804.08577:L305-306."""
    A = -5.0 + s * s + t * (2.0 + t)
    pref = 288.0 * A ** 2 / ((1.0 - s + t) ** 6 * (1.0 + s + t) ** 6)
    # -2 + t(2 + t) = (t - T0)(t + 1 + sqrt3): no cancellation next to t = T0
    lg = np.log(np.abs((t - T0) * (t + 1.0 + SQ3) / (3.0 - s * s)))
    return pref * (np.pi ** 2 / 4.0 * A ** 2 * (t > T0) + (-(t - s + 1.0) * (t + s + 1.0) + 0.5 * A * lg) ** 2)


def x2I2_cfr(u, v):
    """x^2 bar I^2 of 2604.03628:L261-273: (1/2) I_A^2 (I_B^2 + I_C^2)."""
    IA = 3.0 * (u * u + v * v - 3.0) / (4.0 * u ** 3 * v ** 3)
    IB = -4.0 * u * v + (u * u + v * v - 3.0) * np.log(np.abs((3.0 - (u + v) ** 2) / (3.0 - (u - v) ** 2)))
    IC = np.pi * (u * u + v * v - 3.0) * ((u + v) > SQ3)
    return 0.5 * IA ** 2 * (IB ** 2 + IC ** 2)


def geom_uv(u, v):
    """[(4 v^2 - (1 + v^2 - u^2)^2)/(4 u v)]^2 of L203."""
    return ((4.0 * v * v - (1.0 + v * v - u * u) ** 2) / (4.0 * u * v)) ** 2


def geom_ts(t, s):
    """[t (2 + t)(s^2 - 1)/((1 - s + t)(1 + s + t))]^2 of L233."""
    return (t * (2.0 + t) * (s * s - 1.0) / ((1.0 - s + t) * (1.0 + s + t))) ** 2


def J_uv(u, v):
    return geom_uv(u, v) * x2I2_uv(u, v)


def omega_delta(kt):
    """Omega/A^2 of a monochromatic spectrum, 1804.08577:L322-323 (k~ = k/k*)."""
    kt = np.asarray(kt, float)
    c = 3.0 * kt * kt - 2.0
    with np.errstate(divide="ignore", invalid="ignore"):
        lg = np.log(np.abs(1.0 - 4.0 / (3.0 * kt * kt)))
    br = np.pi ** 2 * c ** 2 * (2.0 * SQ3 - 3.0 * kt > 0) + (4.0 + c * lg) ** 2
    out = 3.0 / 64.0 * ((4.0 - kt * kt) / 4.0) ** 2 * kt * kt * c ** 2 * br
    return np.where(kt < 2.0, out, 0.0)


def omega_delta_from_kernel(kt):
    """The same from the (u, v) integrand: P(kv) = A delta(ln v + ln k~) gives (1/6) A^2 u0 v0 J(u0, v0)."""
    u0 = 1.0 / np.asarray(kt, float)
    return np.where(kt < 2.0, J_uv(u0, u0) * u0 * u0 / 6.0, 0.0)


# ----------------------------------------------------------------------------- quadrature grid
class Grid:
    """Gauss-Legendre nodes and weights in t (0 .. tmax) and s (0 .. 1)."""

    def __init__(self, tmin=1e-6, tmax=1e6, dz=0.02, s_panels=64, order=8, grade=36):
        x, w = leggauss(order)
        z = np.arange(np.log(tmin), np.log(tmax) + 0.5 * dz, dz)
        edges = np.concatenate([[0.0], np.exp(z)])
        # breakpoint at T0 with geometric grading from both sides
        i = np.searchsorted(edges, T0)
        lo, hi = edges[i - 1], edges[i]
        dl, dh = T0 - lo, hi - T0
        left = T0 - dl * 0.5 ** np.arange(0, grade)
        right = T0 + dh * 0.5 ** np.arange(0, grade)
        edges = np.unique(np.concatenate([edges, left, right, [T0]]))
        a, b = edges[:-1], edges[1:]
        self.t = (0.5 * (b - a)[:, None] * x[None, :] + 0.5 * (a + b)[:, None]).ravel()
        self.wt = (0.5 * (b - a)[:, None] * w[None, :]).ravel()
        se = np.linspace(0.0, 1.0, s_panels + 1)
        a, b = se[:-1], se[1:]
        self.s = (0.5 * (b - a)[:, None] * x[None, :] + 0.5 * (a + b)[:, None]).ravel()
        self.ws = (0.5 * (b - a)[:, None] * w[None, :]).ravel()
        self.desc = dict(tmin=tmin, tmax=tmax, dz=dz, s_panels=s_panels, order=order, grade=grade,
                         nt=int(self.t.size), ns=int(self.s.size))

    def chunks(self, size=600):
        for i in range(0, self.t.size, size):
            t = self.t[i:i + size, None]
            s = self.s[None, :]
            yield t, s, self.wt[i:i + size, None] * self.ws[None, :]


def omega(k, pfun, grid, kernel_cache=None, support=None):
    """Omega_GW(k) for the curvature spectrum pfun(q) (dimensionless Delta_zeta), array k.
    support = (qmin, qmax): pfun vanishes outside; chunks of t where both u, v lie outside are skipped
    (u, v lie in [t/2, t/2 + 1] for s in [0, 1])."""
    k = np.atleast_1d(np.asarray(k, float))
    out = np.zeros(k.size)
    for ci, (t, s, w) in enumerate(grid.chunks()):
        if kernel_cache is not None and ci in kernel_cache:
            K, u, v = kernel_cache[ci]
        else:
            K = geom_ts(t, s) * x2I2_ts(t, s) * w
            u = 0.5 * (t + s + 1.0)
            v = 0.5 * (t - s + 1.0)
            if kernel_cache is not None:
                kernel_cache[ci] = (K, u, v)
        tlo, thi = float(t[0, 0]), float(t[-1, 0])
        for j, kk in enumerate(k):
            if support is not None and (kk * 0.5 * tlo > support[1] or kk * (0.5 * thi + 1.0) < support[0]):
                continue
            out[j] += np.sum(K * pfun(kk * u) * pfun(kk * v))
    return out / 6.0


def hybrid_correction(q, pfun, grid):
    """Delta_NL(q) - Delta(q) for zeta = zeta_g + a zeta_g^2, divided by a^2 (own derivation, JOURNAL entry 3):
    int_0^inf dv int_|1-v|^{1+v} du Delta(qv) Delta(qu)/(u^2 v^2), in (t, s): (1/2) dt ds, even in s -> dt ds_0^1."""
    q = np.atleast_1d(np.asarray(q, float))
    out = np.zeros(q.size)
    for t, s, w in grid.chunks():
        u = 0.5 * (t + s + 1.0)
        v = 0.5 * (t - s + 1.0)
        K = w / (u * u * v * v)
        for j, qq in enumerate(q):
            out[j] += np.sum(K * pfun(qq * u) * pfun(qq * v))
    return out


# ----------------------------------------------------------------------------- spectra
def flat(q):
    return np.ones_like(q)


def power_law(ns):
    return lambda q: q ** (ns - 1.0)


def lognormal(delta, kp=1.0, amp=1.0):
    """2109.01398:L948: A/(sqrt(2 pi) Delta) exp(-ln^2(k/k_p)/(2 Delta^2)), int dln k = A."""
    c = amp / (np.sqrt(2.0 * np.pi) * delta)
    return lambda q: c * np.exp(-np.log(q / kp) ** 2 / (2.0 * delta * delta))


def broken_power_law(n_ir, n_uv, kp=1.0, amp=1.0):
    """2109.01398:L1003-1008."""
    return lambda q: amp * np.where(q <= kp, (q / kp) ** n_ir, (q / kp) ** (-n_uv))


def table(k, p, kmin=None, kmax=None):
    """ln P linear in ln k on the table; zero outside [kmin, kmax] (default: the table's range)."""
    lk = np.log(np.asarray(k, float))
    lp = np.log(np.asarray(p, float))
    a = lk[0] if kmin is None else np.log(kmin)
    b = lk[-1] if kmax is None else np.log(kmax)

    def f(q):
        lq = np.log(q)
        val = np.exp(np.interp(lq, lk, lp))
        return np.where((lq >= a) & (lq <= b), val, 0.0)
    return f


def erf_factor(kt, delta):
    """2109.01398:L954: Omega_Delta/Omega_delta = erf(asinh(k/(2 k_p))/Delta) for Delta << 1."""
    return erf(np.arcsinh(np.asarray(kt, float) / 2.0) / delta)
