"""Compaction function of a periodic zeta map: DESIGN.md section 2.2 to 2.3, equations (2.3), (2.4), (2.6).

    zeta_bar(x; r) = sum_k zeta_k e^{i k.x} j0(kr)            angular mean on the sphere |x' - x| = r
    C_l(x; r)      = sum_k zeta_k e^{i k.x} G(kr),            G(y)    = (4/3) y j1(y)       [= -(4/3) r dzeta_bar/dr]
    Cbar_l(x; r)   = sum_k zeta_k e^{i k.x} Gbar(kr),         Gbar(y) = 4 j2(y)             [= (3/r^3) int_0^r C_l r'^2 dr']
    C = C_l - (3/8) C_l^2 = (2/3) [1 - (1 + r zeta_bar')^2]                                  (2.3), (2.4)

Two routes:
  * maps at ALL lattice centres for one radius: one FFT pair (`Spectrum.maps`);
  * the radial profile about ONE centre at any (sub-cell) position: the modes are summed per shell |n|^2 with the
    phase of the centre once, then every radius costs a sum over shells (`Spectrum.profile`). Exact for the
    lattice's trigonometric interpolant; no interpolation onto spheres.

Conventions: cubic box of side `box`, N^3 values, array index [i0, i1, i2] with spacing h = box/N on every axis.
Centres are given in INDEX units (fractional cells along each array axis), so the module does not care whether
index 0 is a cell centre or a corner. Derived and checked independently of DESIGN.md: JOURNAL.md of this directory,
entry 1 ((2.3), (2.6) hold).

Labels: [BACKGROUND] standard; the volume average in areal radius (`cbar_nonlinear`) is the averaged criterion's
variable of DESIGN.md 2.5 and its weighting is [TO VERIFY K5].
"""
import numpy as np
from scipy.special import spherical_jn

F_RAD = 2.0 / 3.0            # f(w) = 3(1 + w)/(5 + 3w) at w = 1/3
CL_TYPE2 = 4.0 / 3.0         # C_l above this: 1 + r zeta' < 0, type II


# ------------------------------------------------------------------------------------------------ kernels
def kernel_j0(y):
    return spherical_jn(0, np.asarray(y, float))


def kernel_g(y):
    """G(y) = (4/3) y j1(y)."""
    y = np.asarray(y, float)
    return (4.0 / 3.0) * y * spherical_jn(1, y)


def kernel_gbar(y):
    """Gbar(y) = 4 j2(y)."""
    return 4.0 * spherical_jn(2, np.asarray(y, float))


def kernel_dg(y):
    """G'(y) = (4/3) (sin y - j1(y))."""
    y = np.asarray(y, float)
    return (4.0 / 3.0) * (np.sin(y) - spherical_jn(1, y))


def kernel_d2g(y):
    """G''(y) = (4/3) (cos y - j0(y) + 2 j1(y)/y); 8/9 at y = 0."""
    y = np.asarray(y, float)
    small = np.abs(y) < 1e-4
    ys = np.where(small, 1.0, y)
    j1y = np.where(small, 1.0 / 3.0 - y * y / 30.0, spherical_jn(1, ys) / ys)
    return (4.0 / 3.0) * (np.cos(y) - spherical_jn(0, y) + 2.0 * j1y)


def c_from_cl(cl):
    """(2.4): C = C_l - (3/8) C_l^2."""
    cl = np.asarray(cl, float)
    return cl - 0.375 * cl * cl


def cl_from_c(c):
    """Inverse of (2.4) on the type-I branch: C_l = (4/3) [1 - sqrt(1 - (3/2) C)]."""
    return (4.0 / 3.0) * (1.0 - np.sqrt(1.0 - 1.5 * np.asarray(c, float)))


# ------------------------------------------------------------------------------------------------ the map
class Profile:
    """Radial profile about one centre. Arrays over `r`."""

    def __init__(self, r, zbar, cl, dcl, d2cl, cbl):
        self.r = r
        self.zbar = zbar                    # zeta_bar(r), with the box mean of zeta included
        self.cl = cl                        # C_l
        self.dcl = dcl                      # dC_l/dr
        self.d2cl = d2cl                    # d2C_l/dr2
        self.cbl = cbl                      # Cbar_l

    @property
    def rdzeta(self):
        """r dzeta_bar/dr = -(3/4) C_l."""
        return -0.75 * self.cl

    @property
    def c(self):
        return c_from_cl(self.cl)

    @property
    def dc(self):
        return self.dcl * (1.0 - 0.75 * self.cl)

    @property
    def d2c(self):
        return self.d2cl * (1.0 - 0.75 * self.cl) - 0.75 * self.dcl ** 2

    @property
    def areal(self):
        """Areal radius over a: R/a = r exp(zeta_bar)."""
        return self.r * np.exp(self.zbar)


class Spectrum:
    """Fourier transform of one zeta map, kept for repeated use."""

    def __init__(self, zeta, box):
        zeta = np.asarray(zeta, float)
        n = zeta.shape[0]
        if zeta.shape != (n, n, n):
            raise ValueError("a cubic array is required")
        self.n = n
        self.box = float(box)
        self.h = self.box / n
        self.zk = np.fft.rfftn(zeta)
        f = np.fft.fftfreq(n, 1.0 / n)
        fz = np.fft.rfftfreq(n, 1.0 / n)
        self._n1 = np.rint(f).astype(np.int64)
        self._n3 = np.rint(fz).astype(np.int64)
        self.m = (self._n1[:, None, None] ** 2 + self._n1[None, :, None] ** 2
                  + self._n3[None, None, :] ** 2)                       # |n|^2, integer
        self.kmag = (2.0 * np.pi / self.box) * np.sqrt(self.m)
        w = np.full(self._n3.size, 2.0)
        w[0] = 1.0
        if n % 2 == 0:
            w[-1] = 1.0
        self._wz = w

    # ---- all centres, one radius
    def maps(self, radius, kinds=("zbar", "cl", "cbl")):
        """dict of fields at every lattice centre for one radius (same units as `box`)."""
        y = self.kmag * radius
        kern = dict(zbar=kernel_j0, cl=kernel_g, cbl=kernel_gbar)
        s = (self.n,) * 3
        return {k: np.fft.irfftn(self.zk * kern[k](y), s=s, axes=(0, 1, 2)) for k in kinds}

    def cbl_map(self, radius):
        return np.fft.irfftn(self.zk * kernel_gbar(self.kmag * radius), s=(self.n,) * 3, axes=(0, 1, 2))

    # ---- one centre, all radii
    def shell_sums(self, centre):
        """(q, S): q = 2 pi sqrt(m)/box for the distinct m = |n|^2 present, S_m = sum over the wave vectors
        of the shell of zeta_k e^{i k.x_c} (real). `centre` in index units."""
        c = np.asarray(centre, float)
        n = self.n
        p0 = np.exp(2j * np.pi * self._n1 * c[0] / n)
        p1 = np.exp(2j * np.pi * self._n1 * c[1] / n)
        p2 = np.exp(2j * np.pi * self._n3 * c[2] / n) * self._wz
        val = (self.zk * p0[:, None, None] * p1[None, :, None] * p2[None, None, :]).real / n ** 3
        s = np.bincount(self.m.ravel(), weights=val.ravel())
        mm = np.nonzero(s)[0]
        if mm.size == 0 or mm[0] != 0:
            mm = np.concatenate([[0], mm])
        return (2.0 * np.pi / self.box) * np.sqrt(mm), s[mm]

    def profile(self, centre, radii, sums=None):
        q, s = self.shell_sums(centre) if sums is None else sums
        r = np.atleast_1d(np.asarray(radii, float))
        y = r[:, None] * q[None, :]
        zbar = kernel_j0(y) @ s
        cl = kernel_g(y) @ s
        dcl = kernel_dg(y) @ (s * q)
        d2cl = kernel_d2g(y) @ (s * q * q)
        cbl = kernel_gbar(y) @ s
        return Profile(r, zbar, cl, dcl, d2cl, cbl)

    def cbl_at(self, centre, radius):
        """Cbar_l at one (sub-cell) centre and one radius."""
        q, s = self.shell_sums(centre)
        return float(kernel_gbar(q * radius) @ s)


def cbar_nonlinear(spec, centre, r_m, nquad=96, sums=None):
    """Volume average of the non-linear C inside r_m, weighted in areal radius (DESIGN 2.5, [TO VERIFY K5]):

        Cbar = (3/R_m^3) int_0^{R_m} C R^2 dR,    R = r e^{zeta_bar(r)},   dR = e^{zeta_bar} (1 - (3/4) C_l) dr.

    Gauss-Legendre in r on [0, r_m] with the exact spectral profile at the nodes. For a type-II profile dR
    changes sign inside the throat and the integral is the signed one; the caller flags type II.
    Returns (Cbar, R_m/a)."""
    x, w = np.polynomial.legendre.leggauss(nquad)
    r = 0.5 * r_m * (x + 1.0)
    wr = 0.5 * r_m * w
    if sums is None:
        sums = spec.shell_sums(centre)
    p = spec.profile(centre, np.concatenate([r, [r_m]]), sums=sums)
    zb, cl = p.zbar[:-1], p.cl[:-1]
    areal = r * np.exp(zb)
    darea = np.exp(zb) * (1.0 - 0.75 * cl)
    rm_areal = r_m * np.exp(p.zbar[-1])
    return float(3.0 / rm_areal ** 3 * np.sum(wr * c_from_cl(cl) * areal ** 2 * darea)), float(rm_areal)


# ------------------------------------------------------------------------------------------------ analytic
def gaussian_profile(mu, s, r):
    """zeta = mu exp(-r^2/2s^2): dict of the exact zeta_bar, r zeta', C_l, C, Cbar_l about its centre."""
    r = np.asarray(r, float)
    x = r * r / (s * s)
    e = np.exp(-0.5 * x)
    rdz = -mu * x * e
    cl = -(4.0 / 3.0) * rdz
    # Cbar_l = 4 (volume mean - shell value) of zeta
    from scipy.special import erf
    t = r / (np.sqrt(2.0) * s)
    with np.errstate(divide="ignore", invalid="ignore"):
        vol = 3.0 * mu * s ** 3 / r ** 3 * (np.sqrt(np.pi / 2.0) * erf(t) - (r / s) * e)
    vol = np.where(r > 0, vol, mu)
    return dict(zbar=mu * e, rdzeta=rdz, cl=cl, c=c_from_cl(cl), cbl=4.0 * (vol - mu * e))
