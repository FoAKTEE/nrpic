"""Linear reference of several scalar fields in inflation (F12 first part, F7), for SPEC_MULTIFIELD.md.

Track E package future/plan. Units of the code: G = c = 1 (Mpl^2 = 1/(8 pi)), cosmic time t (lapse 1),
Pi_I = d phi_I/dt. Background and the flat-gauge perturbations Q_I (Sasaki-Stewart; the code's kicks
are written in them, SPEC_MULTIFIELD.md section 2):

    phi_I'' + 3 H phi_I' + V_I = 0,      H^2 = (8 pi/3)(sum Pi^2/2 + V),   dH/dt = -4 pi sum Pi^2,
    Q_I'' + 3 H Q_I' + (k/a)^2 Q_I + sum_J M_IJ Q_J = 0,
    M_IJ = V_IJ - (8 pi/a^3) d/dt(a^3 Pi_I Pi_J/H)
         = V_IJ - 8 pi [3 Pi_I Pi_J + (dPi_I Pi_J + Pi_I dPi_J)/H - Pi_I Pi_J dH/H^2].

Quantisation: Q_I = sum_alpha u_I^alpha a_alpha + h.c., n independent operators; Bunch-Davies start
u_I^alpha = delta_I^alpha exp(-i k tau)/(a sqrt(2k)) deep inside the horizon. Conserved Wronskian:
a^3 sum_I (u_I^a conj(du_I^b) - du_I^a conj(u_I^b)) = i delta^ab (M symmetric). Spectra
P_IJ = k^3/(2 pi^2) sum_a u_I^a conj(u_J^a); comoving curvature R = H sum_I Pi_I Q_I / sum_J Pi_J^2;
entropy s = (Pi_1 Q_2 - Pi_2 Q_1)/sqrt(sum Pi^2).

The integration variable is N = ln a (d/dt = H d/dN); scipy solve_ivp DOP853.
"""
import math

import numpy as np
from scipy.integrate import solve_ivp


class Model:
    """V(phi) of n fields given by callables V(p), dV(p) -> (n,), d2V(p) -> (n, n)."""

    def __init__(self, V, dV, d2V, n):
        self.V, self.dV, self.d2V, self.n = V, dV, d2V, n

    def hubble(self, p, pi):
        return math.sqrt((8*math.pi/3)*(0.5*np.dot(pi, pi) + self.V(p)))

    def mass_matrix(self, p, pi):
        H = self.hubble(p, pi)
        dpi = -3*H*pi - self.dV(p)
        dH = -4*math.pi*np.dot(pi, pi)
        PP = np.outer(pi, pi)
        return self.d2V(p) - 8*math.pi*(3*PP + (np.outer(dpi, pi) + np.outer(pi, dpi))/H - PP*dH/H**2)

    def bg_rhs(self, N, y):
        n = self.n
        p, pi = y[:n], y[n:2*n]
        H = self.hubble(p, pi)
        return np.concatenate([pi/H, (-3*H*pi - self.dV(p))/H])

    def background(self, p0, pi0, Nmax, stop_eps=1.0):
        n = self.n

        def end(N, y):
            p, pi = y[:n], y[n:]
            H = self.hubble(p, pi)
            return 4*math.pi*np.dot(pi, pi)/H**2 - stop_eps
        end.terminal = True
        sol = solve_ivp(self.bg_rhs, (0.0, Nmax), np.concatenate([p0, pi0]), method="DOP853",
                        rtol=1e-12, atol=1e-14, dense_output=True, events=end)
        return sol

    def modes(self, k, y0bg, N0, N1, Nout, a0=1.0, rtol=1e-10):
        """Mode matrix u_I^alpha and du/dt from a Bunch-Davies start at N0 to the times Nout.
        State: background (2n) + Re/Im of u (n x n) and du (n x n)."""
        n = self.n
        p0, pi0 = y0bg[:n], y0bg[n:]
        a = a0*math.exp(N0)
        H = self.hubble(p0, pi0)
        u = np.eye(n, dtype=complex)/(a*math.sqrt(2*k))
        du = (-1j*k/a - H)*u
        y = np.concatenate([p0, pi0, u.real.ravel(), u.imag.ravel(), du.real.ravel(), du.imag.ravel()])

        def rhs(N, y):
            p, pi = y[:n], y[n:2*n]
            H = self.hubble(p, pi)
            o = 2*n
            ur = y[o:o + n*n].reshape(n, n); ui = y[o + n*n:o + 2*n*n].reshape(n, n)
            vr = y[o + 2*n*n:o + 3*n*n].reshape(n, n); vi = y[o + 3*n*n:o + 4*n*n].reshape(n, n)
            M = self.mass_matrix(p, pi)
            aN = a0*math.exp(N)
            k2a2 = (k/aN)**2
            dvr = -3*H*vr - k2a2*ur - M @ ur
            dvi = -3*H*vi - k2a2*ui - M @ ui
            return np.concatenate([pi/H, (-3*H*pi - self.dV(p))/H,
                                   (vr/H).ravel(), (vi/H).ravel(), (dvr/H).ravel(), (dvi/H).ravel()])
        sol = solve_ivp(rhs, (N0, N1), y, method="DOP853", rtol=rtol, atol=1e-30, t_eval=Nout)
        out = []
        for j in range(sol.y.shape[1]):
            yy = sol.y[:, j]
            o = 2*n
            u = yy[o:o + n*n].reshape(n, n) + 1j*yy[o + n*n:o + 2*n*n].reshape(n, n)
            du = yy[o + 2*n*n:o + 3*n*n].reshape(n, n) + 1j*yy[o + 3*n*n:o + 4*n*n].reshape(n, n)
            out.append(dict(N=sol.t[j], p=yy[:n], pi=yy[n:2*n], u=u, du=du, a=a0*math.exp(sol.t[j])))
        return out


def spectra(k, st, model):
    """Field spectra, curvature and entropy spectra, Wronskian of one state record."""
    u, du, p, pi = st["u"], st["du"], st["p"], st["pi"]
    a = st["a"]
    H = model.hubble(p, pi)
    PIJ = k**3/(2*math.pi**2)*(u @ u.conj().T)
    s2 = np.dot(pi, pi)
    Rvec = H*(pi @ u)/s2                 # R^alpha
    PR = k**3/(2*math.pi**2)*float(np.sum(np.abs(Rvec)**2))
    out = dict(PIJ=PIJ, PR=PR, H=H)
    if model.n == 2:
        svec = (pi[0]*u[1] - pi[1]*u[0])/math.sqrt(s2)
        out["PS"] = k**3/(2*math.pi**2)*float(np.sum(np.abs(svec)**2))
        out["CRS"] = k**3/(2*math.pi**2)*complex(np.sum(Rvec*svec.conj()))
    W = a**3*(u.T @ du.conj() - du.T @ u.conj())    # W^{ab} = a^3 sum_I (u_I^a du_I^b* - du_I^a u_I^b*)
    out["wronskian_dev"] = float(np.max(np.abs(W - 1j*np.eye(model.n))))
    # the size of the terms that cancel in W: a^3 sum_I |u_I^a| |du_I^b| (times 2)
    scale = 2*a**3*float(np.max(np.abs(u).T @ np.abs(du)))
    out["wronskian_rel"] = out["wronskian_dev"]/scale
    return out


def kick_factors(pi, H, alpha_b=1.0):
    """Coefficients of the kicks per field (SPEC_MULTIFIELD.md section 3): d_t Pi_I += alpha_b I_Q_I,
    d_t Khat += c_K_I I_Q_I, d_t At_ij += c_A_I (delta_ij I/3 - T_ij)_Q_I."""
    pi = np.asarray(pi, float)
    return dict(c_Pi=alpha_b*np.ones_like(pi), c_K=-alpha_b*4*math.pi*pi/H, c_A=alpha_b*4*math.pi*pi/H)


def single_field_R(model1, k, y0bg, N0, N1, Nout):
    """Independent single-field check: R'' + (3H + 2 d ln(Pi/H)/dt) R' + (k/a)^2 R = 0 from the
    Bunch-Davies start of Q = (Pi/H) R; returns |R|^2 k^3/(2 pi^2) at Nout."""
    p0, pi0 = y0bg[0], y0bg[1]
    H0 = model1.hubble(np.array([p0]), np.array([pi0]))
    a = math.exp(N0)
    Q = 1/(a*math.sqrt(2*k))
    dQ = (-1j*k/a - H0)*Q
    f0 = pi0/H0
    dpi0 = -3*H0*pi0 - model1.dV(np.array([p0]))[0]
    dH0 = -4*math.pi*pi0**2
    df0 = dpi0/H0 - pi0*dH0/H0**2
    R = Q/f0
    dR = (dQ - df0*R)/f0

    def rhs(N, y):
        p, pi = y[0], y[1]
        H = model1.hubble(np.array([p]), np.array([pi]))
        dpi = -3*H*pi - model1.dV(np.array([p]))[0]
        dH = -4*math.pi*pi**2
        fric = 3*H + 2*(dpi/pi - dH/H)
        aN = math.exp(N)
        Rr, Ri, vr, vi = y[2:]
        return [pi/H, dpi/H, vr/H, vi/H, (-fric*vr - (k/aN)**2*Rr)/H, (-fric*vi - (k/aN)**2*Ri)/H]
    sol = solve_ivp(rhs, (N0, N1), [p0, pi0, R.real, R.imag, dR.real, dR.imag], method="DOP853",
                    rtol=1e-10, atol=1e-30, t_eval=Nout)
    return k**3/(2*math.pi**2)*(sol.y[2]**2 + sol.y[3]**2)
