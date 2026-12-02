"""Several scalar fields with their stochastic sources: reference tools for
athenak/src/scalar_field/scalar_field_multi.cpp (<scalar_field> nfields > 1).

Units of the code: G = c = 1, K = -3H, Pi = n.d phi.  Derivation:
tracks/core/JOURNAL-multi-field.md, entry 1; interface:
tracks/core/interfaces/multi_field.md.

Contents: the potential of n fields and its derivatives; the homogeneous background and
the n x n mode matrices of the flat-gauge perturbations, integrated with SciPy
independently of the code (continuum k, or any k^2 per mode); exact mode functions in de
Sitter space; the writer of the mode file and the reader of the `.modes` record; the
amplitudes of the quantum modes; the linear field of a realisation on the lattice.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import hankel1

from . import rng
from . import scalar_field as sf


def field_dof(alpha):
    """Degree of freedom of quantum mode alpha (1-based): 0 for alpha = 1, 1 + alpha for
    the others (twin of rng::StochasticFieldDof, utils/rng_mesh.hpp)."""
    return 0 if alpha == 1 else alpha + 1


class Potential:
    """V = sum_I V_I(phi_I) + V_int.  fields: list of (kind, parameters) in the names of
    scalar_field.potential; vint: None, 'bilinear' (sum_{I<J} g_IJ phi_I phi_J) or
    'biquadratic' (sum_{I<J} (g_IJ/2) phi_I^2 phi_J^2); g: dict {(I, J): value}, 1-based."""

    def __init__(self, fields, vint=None, g=None):
        self.n = len(fields)
        self.single = [sf.potential(k, **p) for k, p in fields]
        self.single_d2 = [sf.potential_d2(k, **p) for k, p in fields]
        self.vint = vint
        self.g = np.zeros((self.n, self.n))
        for (i, j), val in (g or {}).items():
            self.g[i-1, j-1] = self.g[j-1, i-1] = val

    def v(self, phi):
        out = sum(self.single[f][0](phi[f]) for f in range(self.n))
        for f in range(self.n):
            for g in range(f + 1, self.n):
                if self.vint == "bilinear":
                    out = out + self.g[f, g]*phi[f]*phi[g]
                elif self.vint == "biquadratic":
                    out = out + 0.5*self.g[f, g]*phi[f]**2*phi[g]**2
        return out

    def dv(self, phi):
        out = np.array([self.single[f][1](phi[f]) for f in range(self.n)], dtype=float)
        for f in range(self.n):
            for g in range(self.n):
                if f == g:
                    continue
                if self.vint == "bilinear":
                    out[f] += self.g[f, g]*phi[g]
                elif self.vint == "biquadratic":
                    out[f] += self.g[f, g]*phi[f]*phi[g]**2
        return out

    def d2v(self, phi):
        out = np.zeros((self.n, self.n))
        for f in range(self.n):
            out[f, f] = self.single_d2[f](phi[f])
            for g in range(self.n):
                if f == g:
                    continue
                if self.vint == "bilinear":
                    out[f, g] += self.g[f, g]
                elif self.vint == "biquadratic":
                    out[f, f] += self.g[f, g]*phi[g]**2
                    out[f, g] += 2.0*self.g[f, g]*phi[f]*phi[g]
        return out


def hubble(pot, phi, pi):
    return np.sqrt((8.0*np.pi/3.0)*(0.5*np.dot(pi, pi) + pot.v(phi)))


def slow_roll(pot, phi, pi):
    """H, eps1, eps2 of the n-field background (journal entry 1.1)."""
    h = hubble(pot, phi, pi)
    p2 = np.dot(pi, pi)
    e1 = 4.0*np.pi*p2/h**2
    e2 = 6.0 + 2.0*np.dot(pot.dv(phi), pi)/(h*p2) - 2.0*e1 if p2 != 0.0 else 0.0
    return h, e1, e2


def mass_matrix(pot, phi, pi):
    """M_IJ = V_IJ + 8 pi [(3 - eps1) Pi_I Pi_J + (V_I Pi_J + Pi_I V_J)/H]."""
    h, e1, _ = slow_roll(pot, phi, pi)
    dv = pot.dv(phi)
    return pot.d2v(phi) + 8.0*np.pi*((3.0 - e1)*np.outer(pi, pi)
                                     + (np.outer(dv, pi) + np.outer(pi, dv))/h)


def background(pot, phi0, pi0, t_span, t_eval=None, lna0=0.0, rtol=1e-12, atol=1e-18,
               dense=False):
    """phi_I, Pi_I, ln a in proper time from (phi0, pi0, lna0) at t_span[0] (either
    direction).  Returns the SciPy solution with y = (phi, Pi, ln a)."""
    n = pot.n

    def rhs(t, y):
        phi, pi = y[:n], y[n:2*n]
        h = hubble(pot, phi, pi)
        return np.concatenate([pi, -3.0*h*pi - pot.dv(phi), [h]])
    y0 = np.concatenate([np.asarray(phi0, float), np.asarray(pi0, float), [lna0]])
    return solve_ivp(rhs, t_span, y0, t_eval=t_eval, method="DOP853", rtol=rtol,
                     atol=atol, dense_output=dense)


def modes(pot, phi0, pi0, k2, u0, du0, t_eval, lna0=0.0, rtol=1e-11, atol=1e-30,
          t0=0.0):
    """Mode matrix of one k^2 from the start values u0, du0 (n x n complex, [I, alpha]) at
    t0 with the background (phi0, pi0, lna0) there: u'' + 3 H u' + (k2/a^2 + M) u = 0.
    Returns u, du of shape (len(t_eval), n, n) and the background rows (phi, Pi, ln a)."""
    n = pot.n
    nn = n*n

    def rhs(t, y):
        phi, pi, lna = y[:n], y[n:2*n], y[2*n]
        h = hubble(pot, phi, pi)
        mm = mass_matrix(pot, phi, pi)
        u = (y[2*n+1:2*n+1+nn] + 1j*y[2*n+1+nn:2*n+1+2*nn]).reshape(n, n)
        du = (y[2*n+1+2*nn:2*n+1+3*nn] + 1j*y[2*n+1+3*nn:]).reshape(n, n)
        ddu = -3.0*h*du - k2*np.exp(-2.0*lna)*u - mm @ u
        return np.concatenate([pi, -3.0*h*pi - pot.dv(phi), [h], du.real.ravel(),
                               du.imag.ravel(), ddu.real.ravel(), ddu.imag.ravel()])
    u0 = np.asarray(u0, complex)
    du0 = np.asarray(du0, complex)
    y0 = np.concatenate([np.asarray(phi0, float), np.asarray(pi0, float), [lna0],
                         u0.real.ravel(), u0.imag.ravel(), du0.real.ravel(),
                         du0.imag.ravel()])
    t_eval = np.atleast_1d(np.asarray(t_eval, float))
    sol = solve_ivp(rhs, (t0, t_eval[-1]), y0, t_eval=t_eval, method="DOP853", rtol=rtol,
                    atol=atol)
    y = sol.y
    u = (y[2*n+1:2*n+1+nn] + 1j*y[2*n+1+nn:2*n+1+2*nn]).T.reshape(-1, n, n)
    du = (y[2*n+1+2*nn:2*n+1+3*nn] + 1j*y[2*n+1+3*nn:]).T.reshape(-1, n, n)
    return u, du, y[:2*n+1].T


def bunch_davies_start(pot, sol_bg, k, kstart=100.0):
    """Start of the mode matrix of wave number k on the background sol_bg (dense, reaching
    back to early times): the time t_i < 0 at which k = kstart a H, and u = 1
    exp(0)/(a sqrt(2k)), u' = (-i k/a - H) u there (the phase of each column is free)."""
    n = pot.n
    lo, hi = sol_bg.t.min(), sol_bg.t.max()

    def ratio(t):
        y = sol_bg.sol(t)
        return k*np.exp(-y[2*n])/hubble(pot, y[:n], y[n:2*n]) - kstart
    a, b = lo, hi
    if ratio(a) < 0.0:
        raise ValueError("the background does not reach back to k = kstart a H")
    for _ in range(200):
        m = 0.5*(a + b)
        if ratio(m) > 0.0:
            a = m
        else:
            b = m
    ti = 0.5*(a + b)
    y = sol_bg.sol(ti)
    aa = np.exp(y[2*n])
    h = hubble(pot, y[:n], y[n:2*n])
    u = np.eye(n, dtype=complex)/(aa*np.sqrt(2.0*k))
    du = (-1j*k/aa - h)*u
    return ti, y, u, du


def code_modes(pot, phi_i, pi_i, t_i, n2, length, kstart=100.0, amp=1.0):
    """Mode matrices at t = 0 of the shells n2 for a background given at the early time
    t_i < 0 (a = 1 at t = 0 by construction): returns (phi0, pi0) at t = 0 and u, du of
    shape (len(n2), n, n) times amp."""
    n = pot.n
    fwd = background(pot, phi_i, pi_i, (t_i, 0.0), dense=True)
    lna_end = fwd.y[2*n, -1]
    # shift ln a so that a(0) = 1
    sol = background(pot, phi_i, pi_i, (t_i, 0.0), lna0=-lna_end, dense=True)
    phi0, pi0 = sol.y[:n, -1], sol.y[n:2*n, -1]
    kk = 2.0*np.pi*np.sqrt(np.asarray(n2, float))/length
    u = np.zeros((len(kk), n, n), complex)
    du = np.zeros_like(u)
    for s, k in enumerate(kk):
        ti, y, ui, dui = bunch_davies_start(pot, sol, k, kstart)
        us, dus, _ = modes(pot, y[:n], y[n:2*n], k*k, ui, dui, [0.0], lna0=y[2*n], t0=ti)
        u[s], du[s] = us[0], dus[0]
    return phi0, pi0, amp*u, amp*du


def desitter_mode(k, a, hub, m2=0.0):
    """Exact mode function and its proper-time derivative of a field of mass^2 m2 in de
    Sitter space with Bunch-Davies normalisation: a^3 (u du* - du u*) = i."""
    k = np.asarray(k, float)
    x = k/(a*hub)                         # -k tau_c
    if m2 > 2.25*hub*hub:
        raise ValueError("desitter_mode: mass^2 above 9 H^2/4 (imaginary order)")
    nu = np.sqrt(2.25 - m2/hub**2)
    ph = np.exp(0.5j*np.pi*(nu + 0.5))
    pre = 0.5*np.sqrt(np.pi)*ph*hub/k**1.5
    h = hankel1(nu, x)
    dh = hankel1(nu - 1.0, x) - nu/x*h    # d/dx H_nu
    u = pre*x**1.5*h
    dudx = pre*(1.5*np.sqrt(x)*h + x**1.5*dh)
    return u, dudx*(-hub*x)               # dx/dtau = -H x


def write_mode_file(fname, n2, u, du, header=""):
    """Mode file of several fields: rows n2 I alpha Re_u Im_u Re_du Im_du."""
    n = u.shape[1]
    with open(fname, "w") as fp:
        for line in header.splitlines():
            fp.write("# " + line + "\n")
        fp.write("# n2  I  alpha  Re_u  Im_u  Re_du  Im_du\n")
        for s, q in enumerate(n2):
            for i in range(n):
                for al in range(n):
                    fp.write(f"{int(q)} {i+1} {al+1} {u[s, i, al].real:.17e} "
                             f"{u[s, i, al].imag:.17e} {du[s, i, al].real:.17e} "
                             f"{du[s, i, al].imag:.17e}\n")


def read_mode_file(fname):
    """(n2, u, du) of a mode file of several fields."""
    d = np.atleast_2d(np.loadtxt(fname))
    n = int(d[:, 1].max())
    n2 = np.unique(d[:, 0].astype(int))
    idx = {q: s for s, q in enumerate(n2)}
    u = np.zeros((len(n2), n, n), complex)
    du = np.zeros_like(u)
    for row in d:
        s, i, al = idx[int(row[0])], int(row[1]) - 1, int(row[2]) - 1
        u[s, i, al] = row[3] + 1j*row[4]
        du[s, i, al] = row[5] + 1j*row[6]
    return n2, u, du


def read_modes(fname):
    """The record <basename>.sf.NNNNN.modes of a run with several fields: header dict
    (time, lockstep time, H, a, eps1, eps2, kick factors, background lists) and n2, u,
    du, src of shape (shells, n, n) with [I, alpha]."""
    head = {}
    with open(fname) as fp:
        for line in fp:
            if not line.startswith("#"):
                break
            tok = line[1:].split()
            if tok[:1] == ["ln_a"]:
                head["ln_a"] = float(tok[1])
                vals = [float(x) for x in tok[tok.index("field:") + 1:]]
                head["phi_b"] = np.array(vals[0::2])
                head["Pi_b"] = np.array(vals[1::2])
                continue
            if tok[:1] == ["time"]:
                head["time"], head["lockstep"] = float(tok[1]), float(tok[4])
                head["nfields"] = int(tok[-1])
                continue
            for a, b in zip(tok[:-1], tok[1:]):
                try:
                    head[a] = float(b)
                except ValueError:
                    pass
            if tok[:2] == ["kick", "factors:"]:
                head["kick_Pi"], head["kick_Khat"], head["kick_At"] = (
                    float(tok[3]), float(tok[5]), float(tok[7]))
    d = np.atleast_2d(np.loadtxt(fname))
    n = int(d[:, 1].max())
    n2 = np.unique(d[:, 0].astype(int))
    idx = {q: s for s, q in enumerate(n2)}
    u = np.zeros((len(n2), n, n), complex)
    du = np.zeros_like(u)
    src = np.zeros_like(u)
    for row in d:
        s, i, al = idx[int(row[0])], int(row[1]) - 1, int(row[2]) - 1
        u[s, i, al] = row[3] + 1j*row[4]
        du[s, i, al] = row[5] + 1j*row[6]
        src[s, i, al] = row[7] + 1j*row[8]
    return head, n2, u, du, src


def window(k, a, hub, eps1, eps2, sigma=1.0, sharpness=5.0):
    """W, W', W'' (proper time) of the window of the code at wave number k."""
    x = sharpness*np.log(sigma*a*hub/k)
    sech2 = 1.0/np.cosh(x)**2
    dl = hub*(1.0 - eps1)
    d2l = hub*hub*eps1*(eps2 - 1.0 + eps1)
    w = 0.5*(1.0 + np.tanh(x))
    w1 = 0.5*sharpness*sech2*dl
    w2 = 0.5*sech2*(sharpness*d2l - 2.0*sharpness**2*np.tanh(x)*dl*dl)
    return w, w1, w2


def amplitudes(seed, n, nfields):
    """a_n^alpha of the wave vectors n (M, 3): array (nfields, M), row alpha - 1."""
    return np.array([sf.mode_alpha(seed, field_dof(al + 1), 0, n)
                     for al in range(nfields)])


def lattice_response(pot, phi0, pi0, k, k2_lat, u0, du0, t_eval, sigma=1.0,
                     sharpness=5.0, rtol=1e-11, atol=1e-30, kick=True):
    """Linear mesh field of one wave vector as a matrix Phi[I, alpha] (to be contracted
    with a_n^alpha L^(-3/2)): the continuum mode matrix u of wave number k (start values
    u0, du0 at t = 0) gives the source S = u W'' + (2 u' + 3 H u) W', and Phi obeys
        Phi'' + 3 H Phi' + (k2_lat/a^2 + M) Phi = S,  Phi(0) = W u, Phi'(0) = (W u)'
    with k2_lat the k^2 of the mesh operator.  Valid as the mesh field itself for fields
    without background momentum (Pi_b = 0: no metric perturbation at first order).
    Returns Phi, dPhi (len(t_eval), n, n) and W u, the continuum coarse-grained field."""
    n = pot.n
    nn = n*n
    phi0 = np.asarray(phi0, float)
    pi0 = np.asarray(pi0, float)
    h0, e10, e20 = slow_roll(pot, phi0, pi0)
    w, w1, _ = window(k, 1.0, h0, e10, e20, sigma, sharpness)
    u0 = np.asarray(u0, complex)
    du0 = np.asarray(du0, complex)
    p0, dp0 = w*u0, w1*u0 + w*du0

    def unpack(z):
        return (z[:nn] + 1j*z[nn:2*nn]).reshape(n, n)

    def rhs(t, y):
        phi, pi, lna = y[:n], y[n:2*n], y[2*n]
        h, e1, e2 = slow_roll(pot, phi, pi)
        mm = mass_matrix(pot, phi, pi)
        o = 2*n + 1
        u, du = unpack(y[o:o+2*nn]), unpack(y[o+2*nn:o+4*nn])
        p, dp = unpack(y[o+4*nn:o+6*nn]), unpack(y[o+6*nn:o+8*nn])
        a2 = np.exp(-2.0*lna)
        ddu = -3.0*h*du - k*k*a2*u - mm @ u
        _, ww1, ww2 = window(k, np.exp(lna), h, e1, e2, sigma, sharpness)
        src = u*ww2 + (2.0*du + 3.0*h*u)*ww1 if kick else 0.0*u
        ddp = -3.0*h*dp - k2_lat*a2*p - mm @ p + src
        out = [pi, -3.0*h*pi - pot.dv(phi), [h]]
        for z in (du, ddu, dp, ddp):
            out += [z.real.ravel(), z.imag.ravel()]
        return np.concatenate(out)
    y0 = [phi0, pi0, [0.0]]
    for z in (u0, du0, p0, dp0):
        y0 += [z.real.ravel(), z.imag.ravel()]
    t_eval = np.atleast_1d(np.asarray(t_eval, float))
    sol = solve_ivp(rhs, (0.0, t_eval[-1]), np.concatenate(y0), t_eval=t_eval,
                    method="DOP853", rtol=rtol, atol=atol)
    o = 2*n + 1
    y = sol.y

    def col(a, b):
        return (y[a:a+nn] + 1j*y[a+nn:b]).T.reshape(-1, n, n)
    u = col(o, o + 2*nn)
    p = col(o + 4*nn, o + 6*nn)
    dp = col(o + 6*nn, o + 8*nn)
    wu = np.empty_like(u)
    for it in range(len(t_eval)):
        phi, pi, lna = y[:n, it], y[n:2*n, it], y[2*n, it]
        h, e1, e2 = slow_roll(pot, phi, pi)
        wu[it] = window(k, np.exp(lna), h, e1, e2, sigma, sharpness)[0]*u[it]
    return p, dp, wu
