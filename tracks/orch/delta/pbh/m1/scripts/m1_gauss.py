"""Linear (Gaussian) statistics of the compaction function on the lattice band of an M1 deck
(DESIGN.md sections 2.3, 3.2, 4): variances of zeta, C_l and Cbar_l as lattice sums over the
shells, the mean profile around a point conditioned on Cbar_l(0; r0) = nu sigma, and the
Gaussian nu_c of the shell and of the averaged criterion on that profile.

Conventions: box L = 2 pi (code units, a* H* = 1), k = |n|; a first-order field is
L^(-3/2) sum_H 2 Re[c_n e^{ik.x}] with E|c_n|^2 = |X_q|^2 (two draws), so the covariance of two
linear functionals with kernels K1(k), K2(k) is L^-3 sum_{all n} |X_q|^2 K1 K2
(DESIGN (3.1): L^-3 sum_H 2 Gbar^2 |X_q|^2).  Kernels (2.6): zeta_bar j0(kr),
C_l G = (4/3) kr j1(kr), Cbar_l Gbar = 4 j2(kr).  Non-linear map (2.4): C = C_l - (3/8) C_l^2.
A local map zeta = F(zeta_G) may be given (fmap: (F, F')); then zeta_bar -> F(zeta_bar_G) and
C_l -> F'(zeta_bar_G) C_l,G on the mean profile [an estimate: the angular mean of F is taken
as F of the angular mean].
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import spherical_jn

L3 = (2.0*np.pi)**3
CLC = {0.4: (4.0/3.0)*(1 - np.sqrt(1 - 1.5*0.4)),
       0.5: (4.0/3.0)*(1 - np.sqrt(1 - 1.5*0.5)),
       0.587: (4.0/3.0)*(1 - np.sqrt(1 - 1.5*0.587))}


def shell_counts(nmax2):
    """Distinct |n|^2 in (0, nmax2] and the number of lattice vectors (full sphere) of each."""
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    r = np.arange(-nmax, nmax + 1)
    n2 = (r[:, None, None]**2 + r[None, :, None]**2 + r[None, None, :]**2).ravel()
    n2 = n2[(n2 >= 1) & (n2 <= nmax2)]
    return np.unique(n2, return_counts=True)


def k_j0(y):
    return spherical_jn(0, y)


def k_g(y):
    return (4.0/3.0)*y*spherical_jn(1, y)


def k_gbar(y):
    return 4.0*spherical_jn(2, y)


class Band:
    """Shells n2 with multiplicity m and late-time shell factor power x2 = |X_q|^2 (code units)."""

    def __init__(self, n2, m, x2):
        self.k = np.sqrt(np.asarray(n2, float))
        self.w = np.asarray(m, float)*np.asarray(x2, float)/L3     # variance of zeta per shell

    def var_zeta(self):
        return float(self.w.sum())

    def var(self, kern, r):
        r = np.atleast_1d(r)
        return np.array([np.sum(self.w*kern(self.k*x)**2) for x in r])

    def cov(self, kern1, r1, kern2, r2):
        """Covariance of the functional kern1 at radius r1 with kern2 at the radii r2."""
        r2 = np.atleast_1d(r2)
        a = self.w*kern1(self.k*r1)
        return np.array([np.sum(a*kern2(self.k*x)) for x in r2])

    def argmax_var(self, kern, lo, hi, n=400):
        r = np.linspace(lo, hi, n)
        v = self.var(kern, r)
        i = int(np.argmax(v))
        if 0 < i < n - 1:       # parabola through the three points
            d = (v[i + 1] - v[i - 1])/(2*(2*v[i] - v[i + 1] - v[i - 1]))*(r[1] - r[0])
            rr = r[i] + d
            return float(rr), float(self.var(kern, rr)[0])
        return float(r[i]), float(v[i])


def mean_profile(band, r0, rgrid):
    """Covariances with Y = Cbar_l(0; r0): of zeta_bar(r) and of C_l(r), and sigma_Y."""
    sy = np.sqrt(band.var(k_gbar, r0)[0])
    c0 = band.cov(k_gbar, r0, k_j0, rgrid)
    cg = band.cov(k_gbar, r0, k_g, rgrid)
    return sy, c0, cg


def delta_c_q(q):
    """Shape-dependent threshold of the shell criterion as written in DESIGN 2.5 [TO VERIFY K5]:
    delta_c(q) = (4/15) e^{-1/q} q^{1 - 5/(2q)} / [Gamma(5/2q) - Gamma(5/2q, 1/q)]; 2/5 for q -> 0, 2/3 for
    q -> infinity."""
    from scipy.special import gammainc, gammaln
    q = float(q)
    if not np.isfinite(q) or q > 1e4:
        return 2.0/3.0
    if q < 0.02:
        return 0.4
    a = 2.5/q
    lg = np.log(gammainc(a, 1.0/q)) + gammaln(a)          # lower incomplete gamma
    return float((4.0/15.0)*np.exp(-1.0/q + (1.0 - a)*np.log(q) - lg))


def profile_at(nu, sy, c0, cg, rgrid, fmap=None):
    """Mean profile at height nu: zeta_bar(r), C_l(r), C(r), r_m (first maximum of C_l),
    Cbar(r_m) (areal-volume average of C inside r_m, DESIGN 2.5) and the type flag."""
    zg = nu*c0/sy
    clg = nu*cg/sy
    if fmap is None:
        z, cl = zg, clg
    else:
        f, fp = fmap
        z, cl = f(zg), fp(zg)*clg
    c = cl - 0.375*cl*cl
    # first local maximum of C_l
    i = 1
    while i < len(rgrid) - 1 and not (cl[i] >= cl[i - 1] and cl[i] > cl[i + 1]):
        i += 1
    if i >= len(rgrid) - 1:
        return None
    big_r = rgrid*np.exp(z)
    drdr = np.exp(z)*(1.0 - 0.75*cl)          # dR/dr = e^zeta (1 + r zeta') = e^zeta (1 - 3 C_l/4)
    integ = c*big_r**2*drdr
    num = np.trapezoid(integ[:i + 1], rgrid[:i + 1]) + 0.0
    # the grid starts at r > 0: add the missing piece (C ~ r^2 near 0, negligible) by nothing
    cbar = 3.0*num/big_r[i]**3
    h = rgrid[1] - rgrid[0]
    c2 = (c[i + 1] - 2*c[i] + c[i - 1])/h**2
    den = 4.0*c[i]*(1.0 - 1.5*c[i])
    q = -rgrid[i]**2*c2/den if den > 0 else np.inf
    return dict(i_m=i, r_m=float(rgrid[i]), cl_m=float(cl[i]), c_m=float(c[i]), cbar=float(cbar),
                type2=bool(cl[i] > 4.0/3.0), zeta0=float(z[0]), q=float(q), delta_c_q=delta_c_q(q),
                zeta=z, cl=cl, c=c)


def nu_c_profile(band, r0, rgrid, fmap=None, cbar_c=0.4, clc=CLC[0.587], nu_hi=60.0):
    """nu at which the mean profile conditioned on Cbar_l(0; r0) = nu sigma reaches the averaged
    criterion Cbar(r_m) = cbar_c, and the shell criterion C_l(r_m) = clc."""
    sy, c0, cg = mean_profile(band, r0, rgrid)

    def g_avg(nu):
        p = profile_at(nu, sy, c0, cg, rgrid, fmap)
        return p["cbar"] - cbar_c

    def g_shell(nu):
        p = profile_at(nu, sy, c0, cg, rgrid, fmap)
        return p["cl_m"] - clc

    def g_shellq(nu):
        p = profile_at(nu, sy, c0, cg, rgrid, fmap)
        return p["c_m"] - p["delta_c_q"] if not p["type2"] else 1.0

    out = dict(sigma_y=float(sy), r0=float(r0))
    for name, g in (("avg", g_avg), ("shell", g_shell), ("shellq", g_shellq)):
        nus = np.linspace(0.2, nu_hi, 300)
        val = []
        for x in nus:
            try:
                val.append(g(x))
            except Exception:
                val.append(np.nan)
        val = np.array(val)
        j = np.nonzero((val[:-1] < 0) & (val[1:] >= 0))[0]
        if j.size == 0:
            out["nu_c_" + name] = None
            continue
        nu = brentq(g, nus[j[0]], nus[j[0] + 1], xtol=1e-10)
        p = profile_at(nu, sy, c0, cg, rgrid, fmap)
        out["nu_c_" + name] = float(nu)
        out[name] = {k: p[k] for k in ("r_m", "cl_m", "c_m", "cbar", "type2", "zeta0", "q", "delta_c_q")}
    return out


def qgauss(nu):
    from scipy.special import erfc
    return 0.5*erfc(nu/np.sqrt(2.0))
