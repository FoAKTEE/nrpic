"""The one-parameter spherical family of the shape-dependent threshold (DESIGN 2.4, 2.5), built in full.

In the AREAL radial coordinate R (comoving, a = 1; R_m the maximum of C):

    C(R) = C_m (R/R_m)^2 exp[(1 - (R/R_m)^(2q)) / q] .

Its areal volume average inside R_m is (3/R_m^3) Int C R^2 dR = 3 C_m e^(1/q) Int_0^1 s^4 exp(-s^(2q)/q) ds,
an incomplete gamma function; setting it to 2/5 gives the delta_c(q) of analysis/threshold.py, which is how
the family and its coordinate are fixed here (collapse/JOURNAL.md entry 4 (i)); that simulations agree with
it is the literature statement K5. The zeta coordinate r follows from C = (2/3)[1 - (1 + r zeta')^2] and
R = r e^zeta, i.e. d ln R/d ln r = sqrt(1 - (3/2) C) (type I, C_m < 2/3):

    zeta(R) = Int_R^inf [(1 - (3/2) C)^(-1/2) - 1] dR'/R',      r = R e^(-zeta) .

`table(q, c_m)` returns the profile with lengths in units of r_m (the zeta-coordinate radius of the maximum).
"""
import numpy as np
from scipy.interpolate import CubicSpline


def c_areal(s, q, c_m):
    """C at areal radius s = R/R_m."""
    return c_m * s * s * np.exp((1.0 - s ** (2.0 * q)) / q)


def table(q, c_m, npts=40001, lmin=-14.0, smax=None):
    """dict(r, zeta, C, R, r_zeta'): r = zeta-coordinate radius / r_m, R = areal radius / r_m, on a
    logarithmic grid in R. zeta -> 0 at large r."""
    if c_m >= 2.0 / 3.0:
        raise ValueError("type II (C_m >= 2/3) is not covered by this branch")
    if smax is None:
        smax = max(6.0, (60.0 * q) ** (0.5 / q))            # exp(-s^(2q)/q) below e^-60
    lg = np.linspace(lmin, np.log(smax), npts)
    s = np.exp(lg)
    c = c_areal(s, q, c_m)
    f = 1.0 / np.sqrt(1.0 - 1.5 * c) - 1.0                  # integrand in d ln R
    # Simpson cumulative from the outer end inwards
    dl = lg[1] - lg[0]
    cum = np.zeros(npts)
    mid = 0.5 * (lg[1:] + lg[:-1])
    fm = 1.0 / np.sqrt(1.0 - 1.5 * c_areal(np.exp(mid), q, c_m)) - 1.0
    seg = dl * (f[:-1] + 4.0 * fm + f[1:]) / 6.0
    cum[:-1] = np.cumsum(seg[::-1])[::-1]
    zeta = cum
    r = s * np.exp(-zeta)
    rm = float(CubicSpline(s, r)(1.0))                      # zeta-coordinate radius of the maximum
    rzp = np.sqrt(1.0 - 1.5 * c) - 1.0                      # r zeta'
    return dict(q=q, c_m=c_m, r=r / rm, zeta=zeta, C=c, R=s / rm, rzp=rzp, R_m=1.0 / rm)


def averaged(q, c_m, n=200001):
    """Areal volume average of C inside R_m."""
    s = np.linspace(0.0, 1.0, n)
    y = c_areal(s, q, c_m) * s * s
    h = s[1] - s[0]
    return float(3.0 * h * (y[0] + y[-1] + 4.0 * y[1:-1:2].sum() + 2.0 * y[2:-1:2].sum()) / 3.0)


def zeta_on_mesh(tab, n, L, r_m, images=1):
    """The profile laid on the n^3 mesh x = i L/n, centre at the mesh point (n/2, n/2, n/2), with the
    periodic images out to +-images boxes summed (a smooth periodic field)."""
    spl = CubicSpline(tab["r"] * r_m, tab["zeta"])
    r_out = tab["r"][-1] * r_m
    x = (np.arange(n) - n // 2) * (L / n)
    out = np.zeros((n, n, n))
    for a in range(-images, images + 1):
        for b in range(-images, images + 1):
            for c in range(-images, images + 1):
                rr = np.sqrt((x[:, None, None] - a * L) ** 2 + (x[None, :, None] - b * L) ** 2
                             + (x[None, None, :] - c * L) ** 2)
                inside = rr < r_out
                out[inside] += spl(np.maximum(rr[inside], tab["r"][0] * r_m))
    return out
