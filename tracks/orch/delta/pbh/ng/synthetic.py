"""Synthetic fields on the box's mode set (techpaper Sec. 6): Gaussian with a given spectrum per |n|^2, and the
local model zeta = g + (3/5) f_NL (g^2 - <g^2>) (+ (9/25) g_NL g^3), in the conventions of estimators.py."""
import numpy as np


def n2_grid(n):
    f = np.rint(np.fft.fftfreq(n, 1.0 / n)).astype(np.int64)
    return f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2


def gaussian_field(n, box, pfine, rng, n2=None):
    """Real Gaussian field [n, n, n] with <|zt_n|^2> = L^3 P(|n|^2), P = pfine[|n|^2] for 0 < |n|^2 < len(pfine),
    zero elsewhere. White noise in real space is coloured in Fourier space, so the Hermitian symmetry is exact."""
    if n2 is None:
        n2 = n2_grid(n)
    p = np.zeros(n2.shape)
    sel = (n2 > 0) & (n2 < len(pfine))
    p[sel] = np.nan_to_num(pfine)[n2[sel]]
    w = np.fft.fftn(rng.standard_normal((n, n, n)))            # <|w|^2> = n^3
    zt = w * np.sqrt(box ** 3 * p / n ** 3)
    return np.fft.ifftn(zt).real * (n / box) ** 3


def local_map(g, fnl, gnl=0.0):
    out = g + 0.6 * fnl * (g * g - np.mean(g * g))
    if gnl:
        out = out + 0.36 * gnl * g ** 3
    return out


def local_onepoint_exact(sigma2, fnl):
    """Exact variance, S3 = kappa3/var^2 and S4 = kappa4/var^3 of g + a (g^2 - s^2), a = 3 f_NL/5, g Gaussian of
    variance s^2: var = s^2 + 2 a^2 s^4, kappa3 = 6 a s^4 + 8 a^3 s^6, kappa4 = 48 a^2 s^6 + 48 a^4 s^8."""
    a, s2 = 0.6 * fnl, sigma2
    var = s2 + 2 * a * a * s2 ** 2
    k3 = 6 * a * s2 ** 2 + 8 * a ** 3 * s2 ** 3
    k4 = 48 * a * a * s2 ** 3 + 48 * a ** 4 * s2 ** 4
    return var, k3 / var ** 2, k4 / var ** 3


def caseI_like_spectrum(nmax2, n_p=4.0, calp_max=1e-2, box=2 * np.pi):
    """Smooth broken power law calP = calp_max * 2 / ((q/q_p)^-4 + (q/q_p)^1): k^4 below, k^-1 above the peak
    region (an idealisation of the M1 tree-level spectrum; the registered runs use the M1 shell factors)."""
    n2 = np.arange(nmax2 + 1, dtype=float)
    q = np.sqrt(np.maximum(n2, 1e-30)) / n_p
    calp = calp_max * 2.0 / (q ** -4 + q)
    k = 2 * np.pi * np.sqrt(np.maximum(n2, 1e-30)) / box
    p = 2 * np.pi ** 2 * calp / k ** 3
    p[0] = 0.0
    return p
