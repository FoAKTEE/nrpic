"""Linear transfer functions of a radiation universe in the code's cosmological gauge (JOURNAL entry 9 (i)).

Gauge: zero shift, d_t alpha = -(1/3) alpha^2 K - mu alpha_ref alpha (K - K_ref)
(`<z4c> lapse_oplog = 0, lapse_harmonic = 1/3, lapse_kdriver = mu`); mu = 0 is the conformal-time lapse.
Start: the writer's slice (K uniform, alpha = 1) at x_i = k/(a_i H_i), growing mode with the writer's own
linear limit. All amplitudes per unit zeta (the conserved curvature perturbation of the plane wave).

    ode(x_i, xs, mu)       direct integration of the five linear equations: columns phi, A, kappa, delta, Theta
    analytic(x_i, xs)      mu = 0 only: delta from the conformal-Newtonian solution by a change of slicing
"""
import numpy as np
from scipy.integrate import solve_ivp

S3 = np.sqrt(3.0)


def ode(x_i, xs, mu=0.0, order="full"):
    def rhs(x, w):
        phi, A, kap, dl, th = w
        dphi = (A + kap) / x
        return [dphi, dphi + 3.0 * mu * kap / x, -(x / 3.0) * A - 2.0 * A / x - dl / x,
                -(4.0 / 3.0) * th - 4.0 * dphi, dl / 4.0 + A]
    x2 = x_i * x_i
    if order == "full":
        w0 = [1.0 - x2 / 6.0, 0.0, 0.0, (2.0 / 3.0) * x2 * (1.0 - x2 / 9.0), -x_i ** 3 / 18.0]
    elif order == "cf":
        w0 = [1.0, 0.0, 0.0, (2.0 / 3.0) * x2, -x_i ** 3 / 18.0]
    else:
        raise ValueError(order)
    sol = solve_ivp(rhs, (x_i, xs[-1]), w0, t_eval=xs, method="DOP853", rtol=1e-11, atol=1e-14)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y            # rows phi, A, kappa, delta, Theta


def _phi(y):
    """Phi/Phi_p and dPhi/dy / Phi_p."""
    if y < 0.3:
        f = 1 - y**2 / 10 + y**4 / 280 - y**6 / 15120 + y**8 / 1330560
        g = (-y**2 / 5 + y**4 / 70 - y**6 / 2520 + y**8 / 166320) / y
    else:
        f = 3 * (np.sin(y) - y * np.cos(y)) / y**3
        g = 3 * ((y * y - 3) * np.sin(y) + 3 * y * np.cos(y)) / y**4
    return f, g


def analytic(x_i, xs):
    """delta/zeta for mu = 0 from Phi = 3 Phi_p (sin y - y cos y)/y^3, Phi_p = -2/3, and the time shift
    That'' + That = 2 Phi_y started on the uniform-expansion slice with A = 0."""
    pp = -2.0 / 3.0

    def rhs(y, w):
        return [w[1], -w[0] + 2.0 * pp * _phi(y)[1]]
    yi = x_i / S3
    f, g = _phi(yi)
    t0 = pp * yi * (f + yi * g) / (2.0 + yi * yi)
    sol = solve_ivp(rhs, (yi, xs[-1] / S3), [t0, pp * f - t0 / yi], t_eval=xs / S3, method="DOP853",
                    rtol=1e-11, atol=1e-14)
    out = np.empty(len(xs))
    for i, y in enumerate(xs / S3):
        f, g = _phi(y)
        out[i] = pp * (-2 * y * y * f - 2 * y * g - 2 * f) + 4.0 * sol.y[0, i] / y
    return out
