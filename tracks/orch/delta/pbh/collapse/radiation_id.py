"""Radiation-era initial data from a zeta map on a torus (collapse/README.md section 3, (C.1) to (C.5)).

    data = radiation_id(zeta, L, H, order="full")        zeta[i, j, k] on n^3 points x = i L/n, periodic

Units G = c = 1, scale factor 1 on the initial slice, Hubble rate H there (K = -3H), background energy
density rho_b = 3 H^2 / (8 pi). The geometry is chosen from the gradient expansion and the fluid is then
read off the two constraints, so that the data satisfy them identically (no elliptic solve):

    P_ij     = -(d_i d_j zeta - d_i zeta d_j zeta)^TF                 traceless Ricci tensor of e^{2 zeta} delta
    h_ij     = -e^{-2 zeta} P_ij / (3 H^2)        (orders "h" and "full";  0 for "cf", conformally flat)
    zeta_tot = zeta - delta_CMC/4,  delta_CMC = -e^{-2 zeta} (2 lap zeta + |grad zeta|^2) / (3 H^2)
               (order "full" only: the trace part of the O(eps^2) metric, JOURNAL entry 5; else zeta_tot = zeta)
    gt_ij    = (delta + h)_ij / det(delta + h)^(1/3),    gamma_ij = e^{2 zeta_tot} gt_ij
    A_ij     = P_ij / (3H), made traceless with gamma;   K_ij = A_ij - H gamma_ij
    E        = (R[gamma] + (2/3) K^2 - A_ij A^ij) / (16 pi),    S_i = D^j A_ij / (8 pi)
    rho      = -E + sqrt(4 E^2 - 3 S^2),   v_i = S_i / (E + rho/3),   W^2 = (3E + rho)/(4 rho),   u_i = W v_i

All derivatives are spectral. `constraints` recomputes both constraints from the OUTPUT fields along a
different algebraic path (conformal variables psi, gt_ij, Ahat_ij and the fluid rho, u_i), with spectral or
finite-difference derivatives; its residual is the aliasing (or truncation) error, not zero by construction.

WHAT SOURCE ITEM C1 MUST READ (layout open; these are the fields, each n^3 doubles at the points above):
    psi        conformal factor, gamma_ij = psi^4 gt_ij           (= e^{zeta_tot/2} here)
    gt_ij      6 components, unit determinant                     (delta_ij for order="cf")
    K          trace of the extrinsic curvature                   (uniform, -3H)
    Ahat_ij    6 components, K_ij = psi^-2 Ahat_ij + (1/3) psi^4 gt_ij K     (as nrpic_cosmo's NRCOSMO1)
    alpha      lapse                                              (1; the shift is zero)
    rho        energy density in the fluid frame, pressure rho/3
    u_i        3 components, covariant spatial part of the four-velocity (W v_i)
19 arrays (3 + 6 + 6 + 1 + 3; an earlier version of this line and the C1 draft said 20, a miscount);
13 if the conformally flat form is all C1 accepts (gt_ij dropped). File writer: collapse/nrcosmo2.py.
For the ideal gas of the code with a tracer rest mass: `tracer(rho, rho_b, s)` gives the number density
and temperature (m_b = 1) such that n (1 + 3T) = rho exactly and the entropy per tracer is uniform.
"""
import numpy as np
import scipy.fft as sfft

PI = np.pi
SYM = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


def _three(v, typ):
    """A scalar or a triple as a tuple of three."""
    return tuple(typ(x) for x in v) if np.ndim(v) else (typ(v),) * 3


class Spectral:
    """Derivatives on the torus by FFT. The Nyquist mode is dropped from odd derivatives."""

    def __init__(self, n, L, workers=8):
        n, L = _three(n, int), _three(L, float)             # (n1, n2, n3) cells, box lengths
        self.n, self.L, self.workers = n, L, workers
        self.k, self.kd = [], []
        for ax in range(3):
            f = np.fft.rfftfreq if ax == 2 else np.fft.fftfreq
            k1 = 2 * PI * f(n[ax], L[ax] / n[ax])
            kd = k1.copy()
            if n[ax] % 2 == 0:
                kd[n[ax] // 2] = 0.0
            sh = [1, 1, 1]
            sh[ax] = -1
            self.k.append(k1.reshape(sh))
            self.kd.append(kd.reshape(sh))

    def fwd(self, f):
        return sfft.rfftn(f, workers=self.workers)

    def inv(self, fk):
        return sfft.irfftn(fk, s=self.n, workers=self.workers)

    def d(self, f, i):
        return self.inv(1j * self.kd[i] * self.fwd(f))

    def grad(self, f):
        fk = self.fwd(f)
        return [self.inv(1j * self.kd[i] * fk) for i in range(3)]

    def grad_hess(self, f):
        fk = self.fwd(f)
        g = [self.inv(1j * self.kd[i] * fk) for i in range(3)]
        h = np.empty((3, 3) + f.shape)
        for i, j in SYM:
            fac = -(self.k[i] ** 2) if i == j else -(self.kd[i] * self.kd[j])
            h[i, j] = h[j, i] = self.inv(fac * fk)
        return g, h


class FiniteDifference:
    """Centred differences of order 4 (or 2, 6) on the same torus: what a finite-difference code sees."""
    COEF = {2: [0.5], 4: [2.0 / 3.0, -1.0 / 12.0], 6: [0.75, -0.15, 1.0 / 60.0]}

    def __init__(self, n, L, order=4):
        n, L = _three(n, int), _three(L, float)
        self.n, self.L, self.h, self.c = n, L, [L[a] / n[a] for a in range(3)], self.COEF[order]

    def d(self, f, i):
        out = np.zeros_like(f)
        for m, c in enumerate(self.c, start=1):
            out += c * (np.roll(f, -m, axis=i) - np.roll(f, m, axis=i))
        return out / self.h[i]

    def grad(self, f):
        return [self.d(f, i) for i in range(3)]

    def grad_hess(self, f):
        g = self.grad(f)
        h = np.empty((3, 3) + f.shape)
        for i, j in SYM:
            h[i, j] = h[j, i] = self.d(g[i], j)
        return g, h


def inv3(g):
    """Inverse and determinant of a symmetric 3x3 field g[i, j, ...]."""
    c00 = g[1, 1] * g[2, 2] - g[1, 2] * g[1, 2]
    c01 = g[0, 2] * g[1, 2] - g[0, 1] * g[2, 2]
    c02 = g[0, 1] * g[1, 2] - g[0, 2] * g[1, 1]
    det = g[0, 0] * c00 + g[0, 1] * c01 + g[0, 2] * c02
    gi = np.empty_like(g)
    gi[0, 0] = c00 / det
    gi[0, 1] = gi[1, 0] = c01 / det
    gi[0, 2] = gi[2, 0] = c02 / det
    gi[1, 1] = (g[0, 0] * g[2, 2] - g[0, 2] * g[0, 2]) / det
    gi[1, 2] = gi[2, 1] = (g[0, 1] * g[0, 2] - g[0, 0] * g[1, 2]) / det
    gi[2, 2] = (g[0, 0] * g[1, 1] - g[0, 1] * g[0, 1]) / det
    return gi, det


def christoffel(g, gi, D):
    """Gamma^k_ij of the metric g (array [k, i, j, ...])."""
    dg = np.empty((3, 3, 3) + g.shape[2:])          # dg[k, i, j] = d_k g_ij
    for i, j in SYM:
        gr = D.grad(g[i, j])
        for k in range(3):
            dg[k, i, j] = dg[k, j, i] = gr[k]
    low = 0.5 * (np.einsum("ilj...->lij...", dg) + np.einsum("jli...->lij...", dg) - dg)   # Gamma_l,ij
    return np.einsum("kl...,lij...->kij...", gi, low)


def ricci_scalar(g, D):
    """R, Gamma^k_ij and the inverse metric of a general 3-metric g[i, j, ...]."""
    gi, _ = inv3(g)
    gam = christoffel(g, gi, D)
    tr = np.einsum("kik...->i...", gam)             # Gamma^k_ik
    ric = np.zeros_like(g)
    for i, j in SYM:
        r = -D.d(tr[i], j)
        for k in range(3):
            r += D.d(gam[k, i, j], k)
        r += np.einsum("l...,l...->...", tr, gam[:, i, j]) - np.einsum("kl...,lk...->...", gam[:, j], gam[:, i])
        ric[i, j] = ric[j, i] = r
    return np.einsum("ij...,ij...->...", gi, ric), gam, gi


def radiation_id(zeta, L, H, order="full", workers=8):
    """The data of the module docstring. Returns a dict of arrays and scalars."""
    n = zeta.shape                                  # (n1, n2, n3); L a length or three
    D = Spectral(n, L, workers)
    eye = np.eye(3)[:, :, None, None, None]
    z1, z2 = D.grad_hess(zeta)
    P = -(z2 - np.einsum("i...,j...->ij...", np.array(z1), np.array(z1)))
    P = P - eye * (P[0, 0] + P[1, 1] + P[2, 2]) / 3.0
    if order not in ("cf", "h", "full"):
        raise ValueError(order)
    lap = z2[0, 0] + z2[1, 1] + z2[2, 2]
    grad2 = z1[0] ** 2 + z1[1] ** 2 + z1[2] ** 2
    delta_cmc = -np.exp(-2.0 * zeta) * (2.0 * lap + grad2) / (3.0 * H * H)       # (C.3), leading order
    hij = np.zeros_like(P) if order == "cf" else -P / (3.0 * H * H) / np.exp(2.0 * zeta)
    zt = zeta - 0.25 * delta_cmc if order == "full" else zeta                 # (C.2b)
    e2z = np.exp(2.0 * zt)
    m = eye + hij
    _, det = inv3(m)
    gt = m / np.cbrt(det)
    gamma = e2z * gt
    R, gam, gi = ricci_scalar(gamma, D)
    A = P / (3.0 * H)
    A = A - gamma * np.einsum("ij...,ij...->...", gi, A) / 3.0
    Aup = np.einsum("ik...,jl...,kl...->ij...", gi, gi, A)
    AA = np.einsum("ij...,ij...->...", Aup, A)
    K = -3.0 * H
    E = (R + (2.0 / 3.0) * K * K - AA) / (16.0 * PI)
    # S_i = gamma^{jk} (d_k A_ij - Gamma^l_ki A_lj - Gamma^l_kj A_il) / (8 pi)
    dA = np.empty((3, 3, 3) + zeta.shape)           # dA[k, i, j]
    for i, j in SYM:
        gr = D.grad(A[i, j])
        for k in range(3):
            dA[k, i, j] = dA[k, j, i] = gr[k]
    cov = dA - np.einsum("lki...,lj...->kij...", gam, A) - np.einsum("lkj...,il...->kij...", gam, A)
    S = np.einsum("jk...,kij...->i...", gi, cov) / (8.0 * PI)
    S2 = np.einsum("ij...,i...,j...->...", gi, S, S)
    rho = -E + np.sqrt(4.0 * E * E - 3.0 * S2)
    v = S / (E + rho / 3.0)
    W = np.sqrt((3.0 * E + rho) / (4.0 * rho))
    psi = np.exp(0.5 * zt)
    return dict(n=n, L=L, H=H, order=order, rho_b=3.0 * H * H / (8.0 * PI),
                psi=psi, gt=gt, K=K, Ahat=psi ** 2 * A, alpha=np.ones_like(zeta), rho=rho, u=W * v,
                gamma=gamma, Kdd=A - H * gamma, delta_cmc=delta_cmc, zeta_tot=zt, E=E, S=S, S2=S2, W=W, h=hij, det_h=det, R=R)


def tracer(rho, rho_b, s):
    """Number density and temperature of the code's ideal gas (gamma = 4/3, m_b = 1): n (1 + 3T) = rho,
    p = nT, with n = s rho_b (rho/rho_b)^(3/4) (s = tracer rest-mass fraction of the background)."""
    nd = s * rho_b * (rho / rho_b) ** 0.75
    return nd, (rho / nd - 1.0) / 3.0


def constraints(data, D=None):
    """Hamiltonian and momentum residuals from the output fields psi, gt, K, Ahat, rho, u (conformal path):

        R   = psi^-4 [Rt - 8 (Dt^2 phi + |Dt phi|^2)],  phi = ln psi,
        Rt  = gt^ij d_k Gt^k_ij - gt^ij Gt^k_il Gt^l_jk            (unit determinant: Gt^k_kj = 0)
        Ham = R + (2/3) K^2 - psi^-12 Ahat_ij Ahat^ij - 16 pi rho (4 W^2 - 1)/3,     W^2 = 1 + gamma^ij u_i u_j
        Mom_i = psi^-6 gt_ik (d_j Ahat^kj + Gt^k_jl Ahat^jl) - (2/3) d_i K - 8 pi (4/3) rho W u_i

    Returns the residual fields and norms relative to the perturbation: rms(Ham)/rms(16 pi (E - rho_b)),
    rms(|Mom|)/rms(8 pi |S|), with the fluid's own E and S."""
    n, L = data["n"], data["L"]
    if D is None:
        D = Spectral(n, L)
    psi, gt, K, Ah, rho, u = (data[k] for k in ("psi", "gt", "K", "Ahat", "rho", "u"))
    gti, _ = inv3(gt)
    gam = christoffel(gt, gti, D)
    Rt = np.zeros_like(psi)
    for i, j in SYM:
        w = 1.0 if i == j else 2.0
        acc = np.zeros_like(psi)
        for k in range(3):
            acc += D.d(gam[k, i, j], k)
        acc -= np.einsum("kl...,lk...->...", gam[:, i], gam[:, j])
        Rt += w * gti[i, j] * acc
    phi = np.log(psi)
    p1, p2 = D.grad_hess(phi)
    p1 = np.array(p1)
    lap = np.einsum("ij...,ij...->...", gti, p2) - np.einsum("ij...,kij...,k...->...", gti, gam, p1)
    sq = np.einsum("ij...,i...,j...->...", gti, p1, p1)
    R = (Rt - 8.0 * (lap + sq)) / psi ** 4
    Aup = np.einsum("ik...,jl...,kl...->ij...", gti, gti, Ah)
    AA = np.einsum("ij...,ij...->...", Aup, Ah) / psi ** 12
    W2 = 1.0 + np.einsum("ij...,i...,j...->...", gti, u, u) / psi ** 4
    Ef = rho * (4.0 * W2 - 1.0) / 3.0
    Sf = (4.0 / 3.0) * rho * np.sqrt(W2) * u
    Kf = K if np.ndim(K) else K * np.ones_like(psi)
    ham = R + (2.0 / 3.0) * Kf * Kf - AA - 16.0 * PI * Ef
    div = np.zeros((3,) + psi.shape)
    for k in range(3):
        for j in range(3):
            div[k] += D.d(Aup[k, j], j)
    div += np.einsum("kjl...,jl...->k...", gam, Aup)
    mom = np.einsum("ik...,k...->i...", gt, div) / psi ** 6 - 8.0 * PI * Sf
    if np.ndim(K):
        mom -= (2.0 / 3.0) * np.array(D.grad(Kf))
    rb = data["rho_b"]
    hs = np.sqrt(np.mean((16.0 * PI * (Ef - rb)) ** 2))
    ms = np.sqrt(np.mean(np.sum((8.0 * PI * Sf) ** 2, axis=0)))
    return dict(ham=ham, mom=mom, ham_rel=float(np.sqrt(np.mean(ham ** 2)) / hs),
                mom_rel=float(np.sqrt(np.mean(np.sum(mom ** 2, axis=0))) / ms),
                ham_max_rel=float(np.abs(ham).max() / hs), ham_scale=float(hs), mom_scale=float(ms),
                ham_rel_total=float(np.sqrt(np.mean(ham ** 2)) / (16.0 * PI * rb)))


def fourier_resample(f, m, workers=8):
    """A band-limited periodic field on n^3 points, evaluated on m^3 points (zero padding or truncation).
    The Nyquist plane of the smaller mesh is dropped."""
    n = f.shape[0]
    fk = sfft.fftn(f, workers=workers)
    out = np.zeros((m, m, m), complex)
    c = min(n, m) // 2
    c = c - 1 if min(n, m) % 2 == 0 else c          # keep |index| <= c
    idx_s = np.r_[0:c + 1, n - c:n]
    idx_d = np.r_[0:c + 1, m - c:m]
    out[np.ix_(idx_d, idx_d, idx_d)] = fk[np.ix_(idx_s, idx_s, idx_s)]
    return sfft.ifftn(out, workers=workers).real * (m / n) ** 3


def lowpass(f, nmax, workers=8):
    """Keep the modes with integer wave vector |n| <= nmax."""
    n = f.shape[0]
    k1 = np.fft.fftfreq(n, 1.0 / n)
    n2 = k1[:, None, None] ** 2 + k1[None, :, None] ** 2 + k1[None, None, :] ** 2
    fk = sfft.fftn(f, workers=workers)
    fk[n2 > nmax * nmax] = 0.0
    return sfft.ifftn(fk, workers=workers).real
