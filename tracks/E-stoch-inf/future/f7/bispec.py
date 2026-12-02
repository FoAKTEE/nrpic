"""Estimators of non-Gaussianity for lattice fields of Track E (package future/f7, item F7 of decision 0058).

Analysis code only (decision 0010). Conventions (journal entry 1):
  box L = 2 pi, N^3 cells, integer wave vectors n, k = n; F(n) = sum_x f(x) exp(-i n.x) (numpy's fftn);
  discrete power P_d(n) = <|F(n)|^2> / N^3; for a field on the rfft half grid every function of |n| is
  Hermitian-consistent, so irfftn of F * mask is the real field filtered to the mask.
Scalar bispectrum (binned, the lattice's own closed triangles n1 + n2 + n3 = 0 mod N):
  B(b1,b2,b3) = sum_x Z1 Z2 Z3 / sum_x I1 I2 I3 = < F(n1) F(n2) F(n3) >_triangles.
Local model zeta = g + b (g^2 - <g^2>), b = (3/5) f_NL: E[B] = b T with
  T = 2 N^3 sum_x (Q1 Q2 I3 + Q1 I2 Q3 + I1 Q2 Q3) / sum_x I1 I2 I3,  Q_b = irfftn(P_d 1_b).
Gaussian variance: Var B = s N^3 sum_x Q1 Q2 Q3 / (sum_x I1 I2 I3)^2, s = 1, 2, 6 for 0, 2, 3 equal bins.
Tensor: h_ij -> Lambda h (Lambda_ij,lm = P_il P_jm - P_ij P_lm / 2, P = 1 - khat khat; the projector of
tensor/check/tt_power.py); S_hhh = sum_x tr(H1 H2 H3); mixed S_zzh = sum_x H3_ij d_i Z1 d_j Z2 (spectral d).
Mixed template for h = c TT[d_i z d_j z]: E[S_zzh] / sum_x I1 I2 I3 = c N^3 < P1 P2 |k1_perp|^4 >_triangles,
|k1_perp|^4 = X^2 / (16 k3^4), X = 2(a2 b2 + b2 c2 + c2 a2) - a2^2 - b2^2 - c2^2 (Heron; a2 = k1^2 ...).
"""
import itertools
import math
import os

import numpy as np
from scipy import fft as sfft

WORKERS = int(os.environ.get("F7_WORKERS", "4"))


def rfft(a):
    return sfft.rfftn(a, workers=WORKERS)


def irfft(F, N):
    return sfft.irfftn(F, s=(N, N, N), workers=WORKERS)


class Grid:
    """Integer wave vectors of an N^3 box on the rfft half grid [z, y, x(half)]."""

    def __init__(self, N):
        self.N = int(N)
        n = np.fft.fftfreq(N, 1.0 / N)
        self.kz = n[:, None, None]
        self.ky = n[None, :, None]
        self.kx = np.arange(N // 2 + 1, dtype=float)[None, None, :]
        self.k2 = self.kz ** 2 + self.ky ** 2 + self.kx ** 2
        self.kmag = np.sqrt(self.k2)
        self.kvec = (self.kx, self.ky, self.kz)        # component order x, y, z
        # multiplicity of half-grid cells in the full grid (for shell sums of |F|^2)
        w = np.full(self.k2.shape, 2.0)
        w[:, :, 0] = 1.0
        if N % 2 == 0:
            w[:, :, -1] = 1.0
        self.wt = w

    def shell_power(self, F):
        """P_d per integer |n|^2 shell: returns (n2 values, P_d, mode count) from one transform F."""
        n2 = np.rint(self.k2).astype(np.int64).ravel()
        p = (np.abs(F) ** 2).ravel() * self.wt.ravel() / self.N ** 3
        c = self.wt.ravel()
        mx = n2.max() + 1
        s = np.bincount(n2, weights=p, minlength=mx)
        m = np.bincount(n2, weights=c, minlength=mx)
        return s, m

    def power_from_table(self, table):
        """P_d on the half grid from a table indexed by integer |n|^2."""
        n2 = np.rint(self.k2).astype(np.int64)
        t = np.zeros(max(n2.max() + 1, len(table)))
        t[:len(table)] = table
        P = t[n2]
        P[0, 0, 0] = 0.0
        return P


# ----------------------------------------------------------------------------- bins and configurations
def make_bins(grid, edges):
    masks = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        masks.append((grid.kmag >= lo) & (grid.kmag < hi))
    centres = [0.5 * (lo + hi) for lo, hi in zip(edges[:-1], edges[1:])]
    return masks, centres


def configurations(edges):
    """Bin triples b1 <= b2 <= b3 that can close a triangle."""
    nb = len(edges) - 1
    out = []
    for b1, b2, b3 in itertools.combinations_with_replacement(range(nb), 3):
        # some k1 in b1, k2 in b2, k3 in b3 with k3 <= k1 + k2: need lo3 < hi1 + hi2
        if edges[b3] < edges[b1 + 1] + edges[b2 + 1]:
            out.append((b1, b2, b3))
    return out


def sym_factor(c):
    b1, b2, b3 = c
    if b1 == b2 == b3:
        return 6.0
    if b1 == b2 or b2 == b3:
        return 2.0
    return 1.0


class ScalarBispectrum:
    """Binned bispectrum with the local template and Gaussian errors for a given discrete power P_d."""

    def __init__(self, N, edges, P_half=None):
        self.g = Grid(N)
        self.N = N
        self.edges = list(edges)
        self.masks, self.centres = make_bins(self.g, edges)
        self.I = [irfft(m.astype(float), N) for m in self.masks]
        cfg = configurations(edges)
        self.III = {}
        for c in cfg:
            self.III[c] = float(np.dot((self.I[c[0]] * self.I[c[1]]).ravel(), self.I[c[2]].ravel()))
        self.cfg = [c for c in cfg if self.III[c] > 0.5 / N ** 6]
        self.ntri = {c: self.III[c] * N ** 6 for c in self.cfg}
        self.T = None
        if P_half is not None:
            self.set_power(P_half)

    def set_power(self, P_half):
        N = self.N
        Q = [irfft(P_half * m, N) for m in self.masks]
        self.T, self.var = {}, {}
        for c in self.cfg:
            i1, i2, i3 = c
            qqi = np.dot((Q[i1] * Q[i2]).ravel(), self.I[i3].ravel())
            qiq = np.dot((Q[i1] * self.I[i2]).ravel(), Q[i3].ravel())
            iqq = np.dot((self.I[i1] * Q[i2]).ravel(), Q[i3].ravel())
            qqq = np.dot((Q[i1] * Q[i2]).ravel(), Q[i3].ravel())
            self.T[c] = 2.0 * N ** 3 * (qqi + qiq + iqq) / self.III[c]
            self.var[c] = sym_factor(c) * N ** 3 * qqq / self.III[c] ** 2
        self.sig_b = {c: math.sqrt(self.var[c]) / self.T[c] for c in self.cfg}

    def filtered(self, f):
        F = rfft(f)
        F[0, 0, 0] = 0.0
        return [irfft(F * m, self.N) for m in self.masks], F

    def measure(self, f=None, Z=None):
        """B per configuration (dict) of a real field f (or of filtered fields Z)."""
        if Z is None:
            Z, _ = self.filtered(f)
        out = {}
        cache = {}
        for c in self.cfg:
            key = (c[0], c[1])
            if key not in cache:
                cache.clear()
                cache[key] = (Z[c[0]] * Z[c[1]]).ravel()
            out[c] = float(np.dot(cache[key], Z[c[2]].ravel())) / self.III[c]
        return out

    def b_hat(self, B):
        return {c: B[c] / self.T[c] for c in self.cfg}

    # ---------------------------------------------------------------- subsets and combination
    def subset(self, name):
        e = self.edges
        cen = self.centres
        if name == "all":
            return list(self.cfg)
        if name == "equilateral":
            return [c for c in self.cfg if c[0] == c[1] == c[2]]
        if name == "squeezed":
            return [c for c in self.cfg if cen[c[0]] / cen[c[2]] <= 0.25 and c[1] >= c[2] - 1]
        if name.startswith("min>="):
            lo = float(name[5:])
            return [c for c in self.cfg if e[c[0]] >= lo]
        raise ValueError(name)

    def combine(self, bh, cfgs):
        w = np.array([1.0 / self.sig_b[c] ** 2 for c in cfgs])
        v = np.array([bh[c] for c in cfgs])
        return float(np.sum(w * v) / np.sum(w)), float(1.0 / math.sqrt(np.sum(w)))


def one_point(f):
    c = f - f.mean()
    m2 = float(np.mean(c * c))
    m3 = float(np.mean(c ** 3))
    m4 = float(np.mean(c ** 4))
    S3 = m3 / m2 ** 2
    S4 = (m4 - 3.0 * m2 ** 2) / m2 ** 3
    f1 = 5.0 / 18.0 * S3                       # 2604.00978v3 main.tex L745-750
    g1 = 25.0 / 216.0 * S4 - 2.0 * f1 ** 2
    return dict(var=m2, skew=m3 / m2 ** 1.5, S3=S3, S4=S4, fnl_1pt=f1, gnl_1pt=g1)


def pair_regression(zp, zm):
    """a of E = a (O^2 - <O^2>) as g3/pairs_g3.py even_part."""
    O = 0.5 * (zp - zm)
    E = 0.5 * (zp + zm)
    E = E - E.mean()
    O2 = O * O - np.mean(O * O)
    return float(np.sum(E * O2) / np.sum(O2 * O2))


# ----------------------------------------------------------------------------- Gaussian maps
def gaussian_field(grid, P_half, rng):
    N = grid.N
    w = rng.standard_normal((N, N, N))
    W = rfft(w)                       # <|W|^2> = N^3
    F = W * np.sqrt(P_half)
    F[0, 0, 0] = 0.0
    return irfft(F, N)


def local_map(g, b):
    return g + b * (g * g - np.mean(g * g))


def gradient_map(grid, g, c, kstar):
    G = rfft(g)
    s = np.zeros_like(g)
    for kc in grid.kvec:
        d = irfft(1j * kc * G, grid.N)
        s += d * d
    s -= s.mean()
    return g + c * s / kstar ** 2


# ----------------------------------------------------------------------------- tensors
COMP = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


def qh(theta, ng):
    """Symbol of the centred first difference of nghost ng (tensor/check/tt_power.py)."""
    if ng == 2:
        return np.sin(theta)
    if ng == 3:
        return 4.0 / 3.0 * np.sin(theta) - np.sin(2.0 * theta) / 6.0
    if ng == 4:
        return 1.5 * np.sin(theta) - 0.3 * np.sin(2.0 * theta) + np.sin(3.0 * theta) / 30.0
    raise ValueError(ng)


def projector_k(grid, projector="continuum", ng=4):
    N = grid.N
    if projector == "continuum":
        return grid.kvec
    dx = 2.0 * math.pi / N
    return tuple(qh(k * dx, ng) / dx for k in grid.kvec)


def tt_project_half(Hc, kap):
    """Hc: dict (i,j) -> complex half-grid array of a symmetric tensor; returns the TT part (same form)."""
    kx, ky, kz = kap
    kk = [kx, ky, kz]
    k2 = kx * kx + ky * ky + kz * kz
    with np.errstate(invalid="ignore", divide="ignore"):
        kh = [np.where(k2 > 0, c / np.sqrt(np.where(k2 > 0, k2, 1.0)), 0.0) for c in kk]
    P = [[(1.0 if i == j else 0.0) - kh[i] * kh[j] for j in range(3)] for i in range(3)]

    def h(i, j):
        return Hc[(i, j)] if (i, j) in Hc else Hc[(j, i)]

    tr = sum(P[l][m] * h(l, m) for l in range(3) for m in range(3))
    out = {}
    for (i, j) in COMP:
        s = 0.0
        for l in range(3):
            for m in range(3):
                s = s + P[i][l] * P[j][m] * h(l, m)
        out[(i, j)] = s - 0.5 * P[i][j] * tr
        out[(i, j)][0, 0, 0] = 0.0
    return out


def tensor_from_fields(h6, grid, projector="continuum", ng=4):
    """h6: dict (i,j) -> real array (h_ij = gt_ij - delta_ij); returns half-grid TT transforms."""
    Hc = {c: rfft(h6[c]) for c in COMP}
    return tt_project_half(Hc, projector_k(grid, projector, ng))


def phase_randomise(Fdict, grid, rng):
    """Multiply every mode by exp(i theta(n)) with theta(-n) = -theta(n) (via a real white field)."""
    N = grid.N
    w = rfft(rng.standard_normal((N, N, N)))
    ph = w / np.maximum(np.abs(w), 1e-300)
    ph[0, 0, 0] = 1.0
    return {c: F * ph for c, F in Fdict.items()}


class TensorEstimators:
    """Binned S_hhh = sum_x tr(H1 H2 H3) and S_zzh = sum_x H3_ij d_i Z1 d_j Z2, normalised by sum_x I1 I2 I3."""

    def __init__(self, N, edges):
        self.sb = ScalarBispectrum(N, edges)
        self.g = self.sb.g
        self.N = N
        self.edges = list(edges)
        self.masks = self.sb.masks
        nb = len(edges) - 1
        self.cfg_hhh = list(self.sb.cfg)
        self.cfg_zzh = []
        for b1 in range(nb):
            for b2 in range(b1, nb):
                for b3 in range(nb):
                    self.cfg_zzh.append((b1, b2, b3))      # kept if it closes a triangle (III > 0)
        self.III = {}
        I = self.sb.I
        for c in set(self.cfg_hhh) | set(self.cfg_zzh):
            self.III[c] = float(np.dot((I[c[0]] * I[c[1]]).ravel(), I[c[2]].ravel()))
        self.cfg_zzh = [c for c in self.cfg_zzh if self.III[c] > 0.5 / N ** 6]

    def filt_tensor(self, Hh):
        out = []
        for m in self.masks:
            out.append({c: irfft(Hh[c] * m, self.N) for c in COMP})
        return out

    def filt_grad(self, Zh):
        out = []
        for m in self.masks:
            out.append([irfft(1j * kc * Zh * m, self.N) for kc in self.g.kvec])
        return out

    @staticmethod
    def _m(H, i, j):
        return H[(i, j)] if (i, j) in H else H[(j, i)]

    def hhh(self, Hf, Bf=None, Cf=None):
        """S_hhh per configuration; with Bf, Cf the legs 2 and 3 come from other fields (linear response)."""
        Bf = Hf if Bf is None else Bf
        Cf = Hf if Cf is None else Cf
        out = {}
        for c in self.cfg_hhh:
            A, B, C = Hf[c[0]], Bf[c[1]], Cf[c[2]]
            s = 0.0
            for i in range(3):
                for j in range(3):
                    ab = 0.0
                    for l in range(3):
                        ab = ab + self._m(B, j, l) * self._m(C, l, i)
                    s += float(np.dot(self._m(A, i, j).ravel(), ab.ravel()))
            out[c] = s / self.III[c]
        return out

    def zzh(self, Gf, Hf):
        out = {}
        for c in self.cfg_zzh:
            U, V, H = Gf[c[0]], Gf[c[1]], Hf[c[2]]
            s = 0.0
            for i in range(3):
                for j in range(3):
                    s += float(np.dot((U[i] * V[j]).ravel(), self._m(H, i, j).ravel()))
            out[c] = s / self.III[c]
        return out

    def zzh_template(self, P_half):
        """c = 1 expectation of zzh for h = TT[d z d z] with z of discrete power P_half (Heron, exact)."""
        N = self.N
        k2 = self.g.k2
        # X = 2(a b + b c + c a) - a^2 - b^2 - c^2 in a = k1^2, b = k2^2, c = k3^2; X^2 as {(p,q,r): coeff}
        X = {(1, 1, 0): 2.0, (0, 1, 1): 2.0, (1, 0, 1): 2.0, (2, 0, 0): -1.0, (0, 2, 0): -1.0, (0, 0, 2): -1.0}
        X2 = {}
        for (p1, q1, r1), a1 in X.items():
            for (p2, q2, r2), a2 in X.items():
                key = (p1 + p2, q1 + q2, r1 + r2)
                X2[key] = X2.get(key, 0.0) + a1 * a2
        safe = np.where(k2 > 0, k2, 1.0)
        Qp, Rr = {}, {}
        out = {}
        for c in self.cfg_zzh:
            b1, b2, b3 = c
            s = 0.0
            for (p, q, r), co in X2.items():
                if co == 0.0:
                    continue
                for b, e in ((b1, p), (b2, q)):
                    if (b, e) not in Qp:
                        Qp[(b, e)] = irfft(P_half * k2 ** e * self.masks[b], N)
                if (b3, r) not in Rr:
                    f = np.where(k2 > 0, safe ** (r - 2), 0.0)
                    Rr[(b3, r)] = irfft(f * self.masks[b3], N)
                s += co * float(np.dot((Qp[(b1, p)] * Qp[(b2, q)]).ravel(), Rr[(b3, r)].ravel()))
            out[c] = N ** 3 * s / 16.0 / self.III[c]
        return out


def planted_tt_quadratic_scalar(grid, z):
    """TT[d_i z d_j z] as half-grid transforms (continuum projector, spectral derivatives)."""
    Z = rfft(z)
    d = [irfft(1j * kc * Z, grid.N) for kc in grid.kvec]
    w = {(i, j): rfft(d[i] * d[j]) for (i, j) in COMP}
    return tt_project_half(w, grid.kvec)


def gaussian_tt(grid, Pt_half, rng):
    """Gaussian TT field: TT projection of a white symmetric tensor shaped by sqrt(Pt)."""
    N = grid.N
    Hc = {}
    for c in COMP:
        W = rfft(rng.standard_normal((N, N, N)))
        Hc[c] = W * np.sqrt(Pt_half)
    return tt_project_half(Hc, grid.kvec)


def half_to_real(Hh, N):
    return {c: irfft(Hh[c], N) for c in COMP}


def matrix_square_tt(grid, Hreal):
    """TT[(h h)_ij] = TT[h_ik h_kj] as half-grid transforms."""
    m = lambda i, j: Hreal[(i, j)] if (i, j) in Hreal else Hreal[(j, i)]  # noqa: E731
    w = {}
    for (i, j) in COMP:
        s = 0.0
        for k in range(3):
            s = s + m(i, k) * m(k, j)
        w[(i, j)] = rfft(s)
    return tt_project_half(w, grid.kvec)
