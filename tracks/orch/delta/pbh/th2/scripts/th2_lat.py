"""Gaussian lattice fields with the box's mode set, the Cbar_l kernel, conditioning at one centre, and the maps
of the rungs. Box side 2 pi (wave numbers are the integer vectors n), peak at |n| = n_p = 4, band 0 < |n| <= n_max."""
import numpy as np
from scipy.special import spherical_jn, ndtr

A2, A3 = 0.25, 1.0/12.0            # zeta = x + x^2/4 + x^3/12 + ... = -2 ln(1 - x/2)


class Lattice:
    def __init__(self, ng, nmax, lnk, lnp, n_p=4.0, r0kp=2.89):
        self.ng, self.nmax, self.n_p = ng, nmax, n_p
        f = np.rint(np.fft.fftfreq(ng, 1.0/ng)).astype(int)
        m = f[:, None, None]**2 + f[None, :, None]**2 + f[None, None, :]**2
        q = np.sqrt(m.astype(float))
        self.q, self.m = q, m
        band = (m > 0) & (m <= nmax*nmax)
        self.band = band
        p = np.zeros(m.shape)
        p[band] = np.exp(np.interp(np.log(q[band]/n_p), lnk, lnp))/(4.0*np.pi*q[band]**3)
        self.p = p
        self.r0 = r0kp/n_p
        self.W = 4.0*spherical_jn(2, q*self.r0)
        self.sig_z2 = float(p.sum())
        self.sig_c2 = float((p*self.W**2).sum())
        self.sig_z, self.sig_c = np.sqrt(self.sig_z2), np.sqrt(self.sig_c2)
        n3 = ng**3
        self.xi_zc = np.fft.ifftn(p*self.W).real*n3          # <zeta_g(x) C_g(0)>
        self.xi_zz = np.fft.ifftn(p).real*n3
        self.kappa = np.fft.ifftn(p*self.W**2).real*n3/self.sig_c2
        self.wreal = np.fft.ifftn(self.W).real               # C(0) = sum_x wreal(x) zeta(x)
        self.sqp = np.sqrt(p)

    def draw2(self, rng):
        """Two independent Gaussian fields with the spectrum."""
        g = rng.standard_normal((2,) + self.p.shape)
        f = np.fft.ifftn((g[0] + 1j*g[1])*self.sqp)*self.ng**3
        return f.real, f.imag

    def cmap(self, z):
        return np.fft.ifftn(np.fft.fftn(z)*self.W).real

    def condition(self, zg, nu_t, cg0=None):
        """Field with Cbar_l,G(0)/sigma replaced by nu_t (Hoffman-Ribak at one centre)."""
        if cg0 is None:
            cg0 = float((self.wreal*zg).sum())
        return zg + (nu_t*self.sig_c - cg0)*self.xi_zc/self.sig_c2


def rung_map(zg, rung):
    """zeta of the rung from the Gaussian field (constant not subtracted). Returns (zeta, n_trapped)."""
    if rung == "R0":
        return zg, 0
    if rung == "R1f":
        return zg + A2*zg*zg, 0
    if rung == "R2f":
        return zg + A2*zg*zg + A3*zg**3, 0
    if rung == "R3":
        arg = 1.0 - 0.5*zg
        bad = arg <= 1e-6
        nb = int(bad.sum())
        if nb:
            arg = np.where(bad, 1e-6, arg)
        return -2.0*np.log(arg), nb
    raise ValueError(rung)


def qgauss(x):
    return ndtr(-np.asarray(x, float))


def he(n, x):
    x = np.asarray(x, float)
    return {2: x*x - 1, 3: x**3 - 3*x, 5: x**5 - 10*x**3 + 15*x}[n]


def edgeworth_tail(nu, s3sig, s4sig2=None):
    """P(X > nu sigma): order 1 (S3) or order 2 (S3, S4, S3^2)."""
    nu = np.asarray(nu, float)
    ph = np.exp(-0.5*nu*nu)/np.sqrt(2*np.pi)
    out = qgauss(nu) + ph*s3sig/6.0*he(2, nu)
    if s4sig2 is not None:
        out = out + ph*(s4sig2/24.0*he(3, nu) + s3sig**2/72.0*he(5, nu))
    return out
