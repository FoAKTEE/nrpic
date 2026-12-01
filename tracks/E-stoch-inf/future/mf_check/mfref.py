"""Track E's own linear reference for the check of core's several scalar fields (future/mf_check).

Helper mf_check of E-stoch-inf, 2026-12-01. Extends `../plan/mf/twofield_ref.py` (the specification's
reference; its Model class is imported) to what the check needs: quadratic-form potentials with bilinear
couplings, the background in code units (H(t*) = 1, a(t*) = 1), Bunch-Davies mode matrices per shell written
in core's mode-file format, an independent integration of the mode matrix in cosmic time after t*, the
window, the synthesis of fields on the mesh from draws of Track E's Philox re-implementation, the two
candidate initial slices (comoving density = core's; adiabatic R = the specification's section 4 reading,
DERIVATION.md section 4) and the linearised constraints (H1), (M1) of DERIVATION.md. Nothing of core's
python/nrpic/ is imported.

Units of the code: G = c = 1, time unit 1/H*, a(t*) = 1, box L = 2 pi so k = |n|. The quantum amplitude
carries hbar_code = Hs^2 (Hs = H* in G = 1 units): u_code = Hs * (Bunch-Davies function with hbar = 1).
"""
import math
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "future", "plan", "mf"))
sys.path.insert(0, os.path.join(TRK, "noise", "ref"))
sys.path.insert(0, os.path.join(TRK, "tensor", "check"))
sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
import twofield_ref as T  # noqa: E402

L = 2.0 * math.pi


# ------------------------------------------------------------------ potential: V = phi^T M2 phi / 2
def quad_model(M2):
    M2 = np.array(M2, float)
    n = M2.shape[0]
    return T.Model(lambda p: 0.5 * float(p @ M2 @ p), lambda p: M2 @ p, lambda p: M2.copy(), n), M2


def turn_rate(model, p, pi):
    """|Pi'_perp|/(|Pi| H): turn rate in units of H."""
    H = model.hubble(p, pi)
    dpi = -3 * H * pi - model.dV(p)
    P2 = float(pi @ pi)
    perp = dpi - pi * float(pi @ dpi) / P2
    return float(np.linalg.norm(perp) / math.sqrt(P2) / H)


# ------------------------------------------------------------------ background in code units
class CodeCase:
    """A case in code units: M2 (mass matrix, code units), background (phi*, Pi*) with H* = 1, Hs (hbar scale),
    and the background history before t* (N relative to N*, a = e^N) for the Bunch-Davies start."""

    def __init__(self, M2_model, p_start, N_star, Hs, nmax2, Nback=None):
        mod, M2 = quad_model(M2_model)
        n = mod.n
        p_start = np.array(p_start, float)
        H0 = mod.hubble(p_start, np.zeros(n))
        pi_start = -mod.dV(p_start) / (3 * H0)            # slow-roll start
        bg = mod.background(p_start, pi_start, N_star + 5.0, stop_eps=1.0)
        y = bg.sol(N_star)
        Hm = mod.hubble(y[:n], y[n:])                    # H* in model units
        self.Hm = Hm
        self.M2 = M2 / Hm ** 2                           # code units: t -> t Hm
        self.model, _ = quad_model(self.M2)
        self.n = n
        self.phi = y[:n].copy()
        self.pi = y[n:] / Hm
        self.Hs = Hs
        self.nmax2 = nmax2
        self.N_star_model = N_star
        self.bg_model = bg
        assert abs(self.model.hubble(self.phi, self.pi) - 1.0) < 1e-12

    def eps1(self):
        return 4 * math.pi * float(self.pi @ self.pi)

    def turn(self):
        return turn_rate(self.model, self.phi, self.pi)

    def state_at(self, dN):
        """Background (phi, Pi) in code units at N* + dN (dN <= 0 uses the model history)."""
        y = self.bg_model.sol(self.N_star_model + dN)
        return y[:self.n], y[self.n:] / self.Hm

    # -------------------------------------------------------------- Bunch-Davies mode matrix at t*
    def modes_at_star(self, ratio=200.0, rtol=1e-11):
        """Per |n|^2 <= nmax2: (u, du) at t* (n x n, field I row, quantum mode alpha column), du = du/dt."""
        out = {}
        for n2 in range(1, self.nmax2 + 1):
            if not representable(n2):
                continue
            k = math.sqrt(n2)
            # start where k/(aH) = ratio, with a = e^N (N relative to N*)
            def f(dN):
                p, pi = self.state_at(dN)
                return k / (math.exp(dN) * self.model.hubble(p, pi)) - ratio
            dN0 = brentq(f, -40.0, 0.0)
            p0, pi0 = self.state_at(dN0)
            st = self.model.modes(k, np.concatenate([p0, pi0]), dN0, 0.0, np.array([0.0]), a0=1.0, rtol=rtol)
            s = st[-1]
            out[n2] = (s["u"] * self.Hs, s["du"] * self.Hs)
        return out


def representable(n2):
    m = int(math.isqrt(n2))
    for a in range(m + 1):
        for b in range(a, m + 1):
            c2 = n2 - a * a - b * b
            if c2 < b * b:
                break
            c = int(math.isqrt(c2))
            if c * c == c2:
                return True
    return False


def write_mode_file(path, modes, header):
    with open(path, "w") as fp:
        for line in header:
            fp.write("# " + line + "\n")
        fp.write("# n2  I  alpha  Re_u  Im_u  Re_du  Im_du   (du = du/dt at t* = 0, a = 1; Track E mf_check/mfref.py)\n")
        for n2 in sorted(modes):
            u, du = modes[n2]
            n = u.shape[0]
            for I in range(n):
                for al in range(n):
                    fp.write(f"{n2} {I + 1} {al + 1} {u[I, al].real:.17e} {u[I, al].imag:.17e} "
                             f"{du[I, al].real:.17e} {du[I, al].imag:.17e}\n")


def read_mode_file(path, n):
    rows = np.loadtxt(path, comments="#")
    out = {}
    for r in rows:
        n2, I, al = int(r[0]), int(r[1]) - 1, int(r[2]) - 1
        if n2 not in out:
            out[n2] = (np.zeros((n, n), complex), np.zeros((n, n), complex))
        out[n2][0][I, al] = complex(r[3], r[4])
        out[n2][1][I, al] = complex(r[5], r[6])
    return out


# ------------------------------------------------------------------ evolution after t* in cosmic time
def evolve_after(M2, phi0, pi0, modes, t_out, rtol=1e-11, offdiag_zero=False):
    """Independent integration (DOP853) of the background and every shell's mode matrix from t* = 0 with the
    values of `modes` (the mode file). Returns dict t -> (phi, pi, lna, {n2: (u, du)}). offdiag_zero: the
    control of review item B5 (the off-diagonal elements of M_IJ set to zero: a code without the coupling)."""
    mod, _ = quad_model(M2)
    n = mod.n
    shells = sorted(modes)
    S = len(shells)
    k2 = np.array(shells, float)
    U0 = np.array([modes[s][0] for s in shells])
    D0 = np.array([modes[s][1] for s in shells])
    y0 = np.concatenate([phi0, pi0, [0.0], U0.real.ravel(), U0.imag.ravel(), D0.real.ravel(), D0.imag.ravel()])
    nn = S * n * n

    def rhs(t, y):
        p, pi, lna = y[:n], y[n:2 * n], y[2 * n]
        H = mod.hubble(p, pi)
        M = mod.mass_matrix(p, pi)
        if offdiag_zero:
            M = np.diag(np.diag(M))
        o = 2 * n + 1
        ur = y[o:o + nn].reshape(S, n, n); ui = y[o + nn:o + 2 * nn].reshape(S, n, n)
        vr = y[o + 2 * nn:o + 3 * nn].reshape(S, n, n); vi = y[o + 3 * nn:o + 4 * nn].reshape(S, n, n)
        ka = (k2 * math.exp(-2 * lna))[:, None, None]
        dvr = -3 * H * vr - ka * ur - np.einsum("ij,sjk->sik", M, ur)
        dvi = -3 * H * vi - ka * ui - np.einsum("ij,sjk->sik", M, ui)
        return np.concatenate([pi, -3 * H * pi - mod.dV(p), [H], vr.ravel(), vi.ravel(), dvr.ravel(), dvi.ravel()])
    t_out = np.atleast_1d(np.array(t_out, float))
    sol = solve_ivp(rhs, (0.0, float(t_out.max())), y0, method="DOP853", rtol=rtol, atol=1e-40,
                    t_eval=t_out, dense_output=False)
    res = {}
    for j, t in enumerate(sol.t):
        y = sol.y[:, j]
        o = 2 * n + 1
        U = (y[o:o + nn] + 1j * y[o + nn:o + 2 * nn]).reshape(S, n, n)
        D = (y[o + 2 * nn:o + 3 * nn] + 1j * y[o + 3 * nn:o + 4 * nn]).reshape(S, n, n)
        res[float(t)] = (y[:n].copy(), y[n:2 * n].copy(), float(y[2 * n]), {s: (U[i], D[i]) for i, s in enumerate(shells)})
    return res


# ------------------------------------------------------------------ window (code's form (1 + tanh x)/2)
def window(k, H, a, e1, e2, s=5.0, sigma=1.0):
    """W, W' and W'' (cosmic time) of W = (1 + tanh[s ln(sigma a H/k)])/2 (scalar_field_2.md section 2);
    e2 = -d ln eps1/dN. Cancellation-free form as in tensor/check/tcheck.py."""
    x = s * np.log(sigma * a * H / k)
    E = np.exp(-2.0 * x)
    W = 1.0 / (1.0 + E)
    Wc = E / (1.0 + E)
    th = (1.0 - E) / (1.0 + E)
    sech2 = 4.0 * W * Wc
    Wd = 0.5 * s * sech2 * H * (1.0 - e1)
    Wdd = 0.5 * s * sech2 * (-2.0 * s * th * H * H * (1.0 - e1) ** 2 + H * H * e1 * (e2 - 1.0 + e1))
    return W, Wd, Wdd


def bg_quantities(M2, phi, pi):
    mod, _ = quad_model(M2)
    H = mod.hubble(phi, pi)
    dV = mod.dV(phi)
    dpi = -3 * H * pi - dV
    P2 = float(pi @ pi)
    e1 = 4 * math.pi * P2 / H ** 2
    e2 = 6 + 2 * float(dV @ pi) / (H * P2) - 2 * e1
    return dict(H=H, dV=dV, dpi=dpi, P2=P2, e1=e1, e2=e2)


# ------------------------------------------------------------------ hemisphere, draws, placement
def hemisphere(nmax2):
    m = int(math.isqrt(nmax2))
    r = np.arange(-m, m + 1)
    g = np.stack(np.meshgrid(r, r, r, indexing="ij"), -1).reshape(-1, 3)
    n2 = (g * g).sum(1)
    hemi = (g[:, 0] > 0) | ((g[:, 0] == 0) & (g[:, 1] > 0)) | ((g[:, 0] == 0) & (g[:, 1] == 0) & (g[:, 2] > 0))
    return g[hemi & (n2 > 0) & (n2 <= nmax2)]


def draws(seed, nlist, nq):
    """a_n^alpha, alpha = 1..nq: dof 0 for alpha = 1, dof 1 + alpha for alpha >= 2 (SPEC 0 item 3, rng.md 6.2)."""
    from philox_ref import mode_alpha
    out = []
    for al in range(1, nq + 1):
        dof = 0 if al == 1 else 1 + al
        out.append(mode_alpha(seed, dof, 0, nlist))
    return np.array(out).T          # (M, nq)


def place(N, nlist, c):
    """Real field f[ix,iy,iz] = L^-1.5 sum_H 2 Re[c(n) e^{i k.(x - x0)}], cell centres (j + 1/2) dx."""
    dx = L / N
    k = nlist.astype(float)
    ph = np.exp(1j * k.sum(1) * 0.5 * dx)
    F = np.zeros((N, N, N), complex)
    i0, i1, i2 = (nlist[:, d] % N for d in range(3))
    j0, j1, j2 = ((-nlist[:, d]) % N for d in range(3))
    F[i0, i1, i2] = c * ph
    F[j0, j1, j2] = np.conj(c * ph)
    return np.real(np.fft.ifftn(F)) * N ** 3 / L ** 1.5


def coeffs(f, nlist):
    """Inverse of `place`: c(n) at the hemisphere vectors from a real field f[ix,iy,iz]."""
    N = f.shape[0]
    dx = L / N
    ph = np.exp(1j * nlist.astype(float).sum(1) * 0.5 * dx)
    idx = tuple(nlist[:, d] % N for d in range(3))
    return np.fft.fftn(f)[idx] * L ** 1.5 / N ** 3 / ph


def stencil_k2(nlist, N, order=6):
    """Symbol of the centred second difference (sum over axes) of order 2, 4 or 6 (h = L/N)."""
    h = L / N
    th = nlist.astype(float) * h
    if order == 2:
        s = (2 - 2 * np.cos(th))
    elif order == 4:
        s = (-np.cos(2 * th) / 6 + 8 * np.cos(th) / 3 - 2.5)
        s = -s
    elif order == 6:
        s = -(np.cos(3 * th) / 45 - 0.3 * np.cos(2 * th) + 3 * np.cos(th) - 49 / 18)
    else:
        raise ValueError(order)
    return s.sum(1) / h ** 2


# ------------------------------------------------------------------ the two candidate slices per mode
def slice_coeffs(M2, phi, pi, k, A, B, kind="core", k2=None):
    """Per mode (arrays over modes): A (M, n) = W Q_I, B (M, n) = (W Q_I)'. Returns dict of the slice's
    coefficient arrays: Psi, dphi (M, n), dPi (M, n), dK, and rho_m. kind = core: Psi from the comoving
    density; spec: Psi = -eps1 H a^2 (W R)'/k^2 with R = H sum Pi Q/P2 (DERIVATION.md section 4)."""
    b = bg_quantities(M2, phi, pi)
    H, dpi, P2, e1 = b["H"], b["dpi"], b["P2"], b["e1"]
    k2 = k * k if k2 is None else k2
    rho_m = B @ pi - A @ (dpi + e1 * H * pi)
    if kind == "core":
        Psi = -(4 * math.pi / k2) * rho_m
    elif kind == "spec":
        WR = H * (A @ pi) / P2
        dP2 = 2 * float(pi @ dpi)
        dWR = (-4 * math.pi * P2) * (A @ pi) / P2 + H * (B @ pi + A @ dpi) / P2 - H * (A @ pi) * dP2 / P2 ** 2
        Psi = -e1 * H * dWR / k2
        _ = WR
    else:
        raise ValueError(kind)
    dphi = A - np.outer(Psi, pi / H)
    dPi = B - np.outer(Psi, dpi / H) - np.outer(A @ pi, 4 * math.pi * pi / H)
    dK = 12 * math.pi * (dphi @ pi)
    return dict(Psi=Psi, dphi=dphi, dPi=dPi, dK=dK, rho_m=rho_m)


def lin_constraints(M2, phi, pi, k2, Psi, dphi, dPi, dK, sigma=None):
    """Linear (H1) and (M1) per mode (DERIVATION.md section 1) for conformally flat data with A_ij = sigma = 0:
    returns H residual, its three terms, and the scalar momentum residual m = (2/3)(-dK) + 8 pi sum Pi dphi."""
    b = bg_quantities(M2, phi, pi)
    H = b["H"]
    tR = -4 * k2 * Psi
    tK = -4 * H * dK
    tE = -16 * math.pi * (dPi @ pi + dphi @ b["dV"])
    m = -(2.0 / 3.0) * dK + 8 * math.pi * (dphi @ pi)
    return dict(H=tR + tK + tE, tR=tR, tK=tK, tE=tE, M=m)
