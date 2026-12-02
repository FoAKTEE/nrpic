"""kick2/check library: own dump reader, stencils, synthesis, the code's ADM constraints in numpy.

Helper kick2/check of E-stoch-inf, 2026-12-02. Written for this package; nothing of core's
python/nrpic/ (in particular not sf_kick2.py) is imported. Borrowed from Track E's G2T verifier
(stage/G2T/verifier/scripts/vlib.py, written independently of core from rng.md): the Philox
draws (`beta`) and the polarisation rule (`polarisations`) only. Arrays are indexed [i, j, k] = (x, y, z).
"""
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "stage", "G2T", "verifier", "scripts"))
import vlib  # noqa: E402  (Philox draws and polarisations of Track E's verifier)

COMP = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


# ------------------------------------------------------------------------------ reader
def read_dump(path, want=None):
    """NRSFDMP2 (or NRSFDMP1) dump -> (time, cycle, {name: array[i,j,k]}). One level of MeshBlocks."""
    with open(path, "rb") as fh:
        buf = fh.read()
    magic = buf[:8].decode()
    nmb, nx1, nx2, nx3, nvar, cycle, nnoise = struct.unpack_from("<7q", buf, 8)
    time = struct.unpack_from("<d", buf, 64)[0]
    off = 72
    if magic == "NRSFDMP2":
        names = [buf[off + 16 * v: off + 16 * (v + 1)].split(b"\0")[0].decode() for v in range(nvar)]
        off += 16 * nvar
    else:
        names = ["phi", "Pi", "chi", "K", "alpha", "H", "Mx", "My", "Mz", "E"] + [
            "noise%d" % i for i in range(nnoise)]
    ncell = nx1 * nx2 * nx3
    blocks = []
    for _ in range(nmb):
        lx = struct.unpack_from("<4q", buf, off)
        off += 32 + 48
        data = np.frombuffer(buf, dtype="<f8", count=nvar * ncell, offset=off).reshape(nvar, nx3, nx2, nx1)
        off += 8 * nvar * ncell
        blocks.append((lx, data))
    assert off == len(buf), "dump size mismatch"
    m1 = max(b[0][1] for b in blocks) + 1
    m2 = max(b[0][2] for b in blocks) + 1
    m3 = max(b[0][3] for b in blocks) + 1
    out = {}
    for v, nm in enumerate(names):
        if want is not None and nm not in want:
            continue
        arr = np.empty((m1 * nx1, m2 * nx2, m3 * nx3))
        for (lev, a, b, c), data in blocks:
            arr[a * nx1:(a + 1) * nx1, b * nx2:(b + 1) * nx2, c * nx3:(c + 1) * nx3] = data[v].transpose(2, 1, 0)
        out[nm] = arr
    return time, cycle, out


# ------------------------------------------------------------------------------ stencils (sixth order, nghost 4)
C1 = ((1, 0.75), (2, -0.15), (3, 1.0 / 60.0))
C2 = ((1, 1.5), (2, -0.15), (3, 1.0 / 90.0))


def D1(u, ax, dx):
    return sum(c * (np.roll(u, -m, ax) - np.roll(u, m, ax)) for m, c in C1) / dx


def D2(u, ax, dx):
    return (-49.0 / 18.0 * u + sum(c * (np.roll(u, -m, ax) + np.roll(u, m, ax)) for m, c in C2)) / dx ** 2


def Dab(u, a, b, dx):
    return D2(u, a, dx) if a == b else D1(D1(u, a, dx), b, dx)


def sym1(n, N):
    t = 2.0 * np.pi * np.asarray(n, float) / N
    return 1.5 * np.sin(t) - 0.3 * np.sin(2 * t) + np.sin(3 * t) / 30.0   # times 1/dx


def sym2(n, N):
    t = 2.0 * np.pi * np.asarray(n, float) / N
    return 49.0 / 18.0 - 3.0 * np.cos(t) + 0.3 * np.cos(2 * t) - np.cos(3 * t) / 45.0   # times 1/dx^2


# ------------------------------------------------------------------------------ hemisphere, draws, synthesis
def hemisphere(nmax2):
    m = int(math.floor(math.sqrt(nmax2)))
    out = []
    for nx in range(0, m + 1):
        for ny in range(-m, m + 1):
            for nz in range(-m, m + 1):
                n2 = nx * nx + ny * ny + nz * nz
                if n2 == 0 or n2 > nmax2:
                    continue
                if nx > 0 or (nx == 0 and ny > 0) or (nx == 0 and ny == 0 and nz > 0):
                    out.append((nx, ny, nz))
    return out


def tensor_pols(modes, N, seed):
    """pol_n = beta+ eps+ + betax epsx (3x3 complex) for every hemisphere vector (dof 1, 2 of stream 3)."""
    P = np.zeros((len(modes), 3, 3), complex)
    for q, n in enumerate(modes):
        ep, ex, kh = vlib.polarisations(n, N, "stencil", 4)
        P[q] = vlib.beta(seed, n, 1) * ep + vlib.beta(seed, n, 2) * ex
    return P


class Synth:
    """real fields L^-1.5 sum_H 2 Re[c_n e^{i k.(x - x0)}] on cell centres, by inverse FFT."""

    def __init__(self, modes, N, L):
        self.N, self.L = N, L
        n = np.array(modes)
        self.ip = tuple(n[:, d] % N for d in range(3))
        self.im = tuple((-n[:, d]) % N for d in range(3))
        self.ph = np.exp(1j * np.pi * n.sum(1) / N) * N ** 3 * L ** -1.5

    def field(self, c):
        F = np.zeros((self.N,) * 3, complex)
        cc = c * self.ph
        np.add.at(F, self.ip, cc)
        np.add.at(F, self.im, np.conj(cc))
        return np.fft.ifftn(F).real

    def tensor(self, u, P):
        """u: (nmode,) complex amplitudes; P: (nmode,3,3) -> 3x3 array of fields [a,b,i,j,k]"""
        T = np.zeros((3, 3) + (self.N,) * 3)
        for a, b in COMP:
            T[a, b] = self.field(u * P[:, a, b])
            T[b, a] = T[a, b]
        return T


# ------------------------------------------------------------------------------ the code's ADM constraints
def inv3(g):
    gi = np.linalg.inv(np.moveaxis(g, (0, 1), (-2, -1)))
    return np.moveaxis(gi, (-2, -1), (0, 1))


def christoffel(g, dx):
    """dg[c,a,b] = d_c g_ab; G1[c,a,b] = Gamma_{c a b} (first index lowered); G2[c,a,b] = Gamma^c_{ab}."""
    dg = np.array([[[D1(g[a, b], c, dx) for b in range(3)] for a in range(3)] for c in range(3)])
    G1 = np.empty_like(dg)
    for c in range(3):
        for a in range(3):
            for b in range(3):
                G1[c, a, b] = 0.5 * (dg[a, b, c] + dg[b, a, c] - dg[c, a, b])
    gi = inv3(g)
    G2 = np.einsum("cd...,dab...->cab...", gi, G1)
    return dg, G1, G2, gi


def momentum_lin(g, Kdd, dx, chi=None, dK=None):
    """covariant M_a = g^cd D_d K_ac - g^bc D_a K_bc (- (2/3)... not included) of z4c_adm.cpp for the
    PHYSICAL metric g and curvature Kdd (any part; linear in Kdd for fixed g)."""
    dg, G1, G2, gi = christoffel(g, dx)
    dK_ = np.array([[[D1(Kdd[a, b], c, dx) for b in range(3)] for a in range(3)] for c in range(3)])
    # DK[d,b,c] = D_d K_bc
    DK = dK_ - np.einsum("fdb...,fc...->dbc...", G2, Kdd) - np.einsum("fdc...,bf...->dbc...", G2, Kdd)
    M = np.einsum("cd...,dac...->a...", gi, DK) - np.einsum("bc...,abc...->a...", gi, DK)
    return M


def ricci_scalar(g, dx):
    """R of z4c_adm.cpp lines 413-436 for the physical metric g."""
    dg, G1, G2, gi = christoffel(g, dx)
    ddg = np.empty((3, 3, 3, 3) + g.shape[2:])
    for a in range(3):
        for b in range(a, 3):
            for c in range(3):
                for d in range(c, 3):
                    v = Dab(g[c, d], a, b, dx)
                    ddg[a, b, c, d] = ddg[b, a, c, d] = ddg[a, b, d, c] = ddg[b, a, d, c] = v
    R = np.zeros(g.shape[2:])
    for a in range(3):
        for b in range(3):
            # explicit sums (as the code): sum_cd g^cd sum_e (G^e_ac G_ebd - G^e_ab G_ecd)
            t = np.zeros(g.shape[2:])
            for c in range(3):
                for d in range(3):
                    s = 0.0
                    for e in range(3):
                        s = s + G2[e, a, c] * G1[e, b, d] - G2[e, a, b] * G1[e, c, d]
                    s = s + 0.5 * (-ddg[c, d, a, b] - ddg[a, b, c, d] + ddg[a, c, b, d] + ddg[b, c, a, d])
                    t = t + gi[c, d] * s
            R = R + gi[a, b] * t
    return R


def trace_free(A, g):
    gi = inv3(g)
    tr = np.einsum("ab...,ab...->...", gi, A)
    return A - g * tr / 3.0


def norm_det(g):
    det = (g[0, 0] * (g[1, 1] * g[2, 2] - g[1, 2] ** 2) - g[0, 1] * (g[0, 1] * g[2, 2] - g[1, 2] * g[0, 2])
           + g[0, 2] * (g[0, 1] * g[1, 2] - g[1, 1] * g[0, 2]))
    return g * det ** (-1.0 / 3.0)


def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x) ** 2)))


def corr(p, m, centred=False):
    p = np.ravel(p)
    m = np.ravel(m)
    if centred:
        p = p - p.mean()
        m = m - m.mean()
    return float(np.dot(p, m) / np.sqrt(np.dot(p, p) * np.dot(m, m)))
