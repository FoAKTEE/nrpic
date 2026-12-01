"""Readers and references of the fresh verifier of G2T (tensor stochastic sources, release core-v0.11).

Written by the verifier from the published rules (utils/rng.hpp and rng_mesh.hpp for the keys, the Philox
algorithm of Salmon et al. 2011, SPEC 6.2 for the polarisation rule, the dump layout of scalar_field_diag.cpp,
the stencils of the sixth-order centred differences). Imports nothing of Track E or of python/nrpic.
Conventions: JOURNAL entry 2. Arrays of a dump are indexed [i, j, k] = (x, y, z).
"""
import struct

import numpy as np

# ----------------------------------------------------------------------------------- dumps
def read_dump(path):
    """NRSFDMP1/NRSFDMP2 dump -> dict(time, cycle, names, f={name: array[i, j, k]}, n=(nx1, nx2, nx3),
    box=(x1min, x1max, ...)). Several MeshBlocks are placed by their logical location (one level)."""
    with open(path, "rb") as fh:
        buf = fh.read()
    magic = buf[:8].decode()
    nmb, nx1, nx2, nx3, nvar, cycle, nnoise = struct.unpack_from("<7q", buf, 8)
    (time,) = struct.unpack_from("<d", buf, 64)
    off = 72
    if magic == "NRSFDMP2":
        names = [buf[off + 16 * v: off + 16 * (v + 1)].rstrip(b"\0").decode() for v in range(nvar)]
        off += 16 * nvar
    elif magic == "NRSFDMP1":
        names = ["phi", "Pi", "chi", "K", "alpha", "H", "Mx", "My", "Mz", "E"] + \
                ["noise%d" % i for i in range(nnoise)]
    else:
        raise ValueError("not a scalar-field dump: %r" % magic)
    blocks = []
    ncell = nx1 * nx2 * nx3
    for _ in range(nmb):
        lev, lx1, lx2, lx3 = struct.unpack_from("<4q", buf, off)
        off += 32
        ext = struct.unpack_from("<6d", buf, off)
        off += 48
        data = np.frombuffer(buf, dtype="<f8", count=nvar * ncell, offset=off).reshape(nvar, nx3, nx2, nx1)
        off += 8 * nvar * ncell
        blocks.append((lev, lx1, lx2, lx3, ext, data))
    if off != len(buf):
        raise ValueError("dump size mismatch: %d read of %d" % (off, len(buf)))
    mx1 = max(b[1] for b in blocks) + 1
    mx2 = max(b[2] for b in blocks) + 1
    mx3 = max(b[3] for b in blocks) + 1
    N = (mx1 * nx1, mx2 * nx2, mx3 * nx3)
    f = {}
    for v, name in enumerate(names):
        arr = np.empty(N)
        for lev, lx1, lx2, lx3, ext, data in blocks:
            arr[lx1 * nx1:(lx1 + 1) * nx1, lx2 * nx2:(lx2 + 1) * nx2, lx3 * nx3:(lx3 + 1) * nx3] = \
                data[v].transpose(2, 1, 0)
        f[name] = arr
    x1min = min(b[4][0] for b in blocks); x1max = max(b[4][1] for b in blocks)
    return dict(time=time, cycle=cycle, names=names, f=f, n=N, L=x1max - x1min, magic=magic)


def read_table(path):
    """text record (# comments) -> 2-D array"""
    return np.loadtxt(path, comments="#", ndmin=2)


def read_tmodes(path):
    """<basename>.sf.NNNNN.tmodes -> (header dict, rows)"""
    hdr = {}
    with open(path) as fh:
        lines = fh.readlines()
    for ln in lines[:3]:
        if not ln.startswith("#"):
            continue
        toks = ln[1:].replace("lockstep time", "lockstep_time").replace("mode equation", "mode_eq") \
            .replace("kick factor At", "kick_factor").split()
        for a, b in zip(toks[0::2], toks[1::2]):
            try:
                hdr[a] = float(b)
            except ValueError:
                hdr[a] = b
    rows = np.loadtxt(path, comments="#", ndmin=2)
    return hdr, rows


def read_modefile(path):
    """mode file rows n2, Re, Im, Re', Im' -> dict n2 -> (complex h, complex h')"""
    rows = np.loadtxt(path, comments="#", ndmin=2)
    return {int(round(r[0])): (r[1] + 1j * r[2], r[3] + 1j * r[4]) for r in rows}


# ----------------------------------------------------------------------------------- Philox
M64 = (1 << 64) - 1


def philox4x64(c, k):
    """Philox-4x64-10 (Salmon, Moraes, Dror, Shaw 2011): four 64-bit counter words, two key words."""
    m0, m1 = 0xD2E7470EE14C6C93, 0xCA5A826395121157
    w0, w1 = 0x9E3779B97F4A7C15, 0xBB67AE8584CAA73B
    x0, x1, x2, x3 = c
    k0, k1 = k
    for r in range(10):
        if r:
            k0 = (k0 + w0) & M64
            k1 = (k1 + w1) & M64
        p0 = m0 * x0
        p1 = m1 * x2
        x0, x1, x2, x3 = ((p1 >> 64) ^ x1 ^ k0) & M64, p1 & M64, ((p0 >> 64) ^ x3 ^ k1) & M64, p0 & M64
    return x0, x1, x2, x3


def neglog52(s):
    """-ln(s 2^-52) by the arithmetic-geometric mean, the arithmetic of rng.hpp NegLog52 (IEEE doubles)"""
    a = 1.0
    b = float(s) * 2.0 ** -82
    for _ in range(10):
        an = 0.5 * (a + b)
        b = float(np.sqrt(a * b))
        a = an
    big = float.fromhex("0x1.921fb54442d18p+0") / a
    l = big - float.fromhex("0x1.62e42fefa39efp+4")
    return l if l > 0.0 else 0.0


def normal2(seed, stream, entity, step=0, draw=0, entity_hi=0, use_agm=True):
    """two standard normals of the polar Box-Muller rejection on the disk, kind 1 (normal), blocks 0..15"""
    for blk in range(16):
        r = philox4x64((entity, entity_hi, step, (draw << 8) | (1 << 4) | blk), (seed, stream))
        for w in r:
            v1 = 2 * (w >> 38) + 1 - (1 << 26)
            v2 = 2 * ((w >> 12) & 0x3FFFFFF) + 1 - (1 << 26)
            s = v1 * v1 + v2 * v2
            if s < (1 << 52):
                nl = neglog52(s) if use_agm else -np.log(s * 2.0 ** -52)
                f = float(np.sqrt((2.0 * nl) / float(s)))
                return float(v1) * f, float(v2) * f
    return 0.0, 0.0


def mode_entity(nx, ny, nz):
    o = 1 << 20
    return (nx + o) | ((ny + o) << 21) | ((nz + o) << 42)


def stream_word(dof):
    return (3 << 32) | ((1 << 16) | dof)


def beta(seed, n, dof):
    z1, z2 = normal2(seed, stream_word(dof), mode_entity(*n))
    return (z1 + 1j * z2) / np.sqrt(2.0)


# ----------------------------------------------------------------------------------- lattice
def hemisphere(nmax2):
    """wave vectors n with 0 < |n|^2 <= nmax2 in the hemisphere H"""
    m = int(np.floor(np.sqrt(nmax2)))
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


def first_symbol(t, ng=4):
    """kappa dx of the centred first difference (orders 2, 4, 6 for ng 2, 3, 4)"""
    if ng == 2:
        return np.sin(t)
    if ng == 3:
        return (4.0 / 3.0) * np.sin(t) - (1.0 / 6.0) * np.sin(2 * t)
    return 1.5 * np.sin(t) - 0.3 * np.sin(2 * t) + np.sin(3 * t) / 30.0


def second_symbol(t, ng=4):
    """qq^2 dx^2 of minus the centred second difference"""
    if ng == 2:
        return 2.0 - 2.0 * np.cos(t)
    if ng == 3:
        return 2.5 - (8.0 / 3.0) * np.cos(t) + np.cos(2 * t) / 6.0
    return 49.0 / 18.0 - 3.0 * np.cos(t) + 0.3 * np.cos(2 * t) - np.cos(3 * t) / 45.0


def kappa_vec(n, N, projector="stencil", ng=4):
    t = 2.0 * np.pi * np.asarray(n, float) / N
    return first_symbol(t, ng) if projector == "stencil" else t


def polarisations(n, N, projector="stencil", ng=4):
    """eps^+, eps^x (3x3) of SPEC 6.2 for wave vector n of an N^3 mesh"""
    kap = kappa_vec(n, N, projector, ng)
    kh = kap / np.linalg.norm(kap)
    if n[0] == 0 and n[1] == 0:
        e1 = np.array([1.0, 0.0, 0.0])
    else:
        e1 = np.array([-kap[1], kap[0], 0.0]) / np.hypot(kap[0], kap[1])
    e2 = np.cross(kh, e1)
    ep = np.outer(e1, e1) - np.outer(e2, e2)
    ex = np.outer(e1, e2) + np.outer(e2, e1)
    return ep, ex, kh


# ----------------------------------------------------------------------------------- Fourier
def coeffs(field, L):
    """c_n of a real field on cell centres (convention of JOURNAL entry 2): full complex array over n"""
    N = field.shape[0]
    F = np.fft.fftn(field)
    nn = np.fft.fftfreq(N, 1.0 / N)
    s = nn[:, None, None] + nn[None, :, None] + nn[None, None, :]
    return F * L ** 1.5 * np.exp(-1j * np.pi * s / N) / N ** 3


def synth(cdict, N, L):
    """real field from {n: c_n} over the hemisphere (conjugate at -n)"""
    F = np.zeros((N, N, N), complex)
    for n, c in cdict.items():
        ph = np.exp(1j * np.pi * (n[0] + n[1] + n[2]) / N)
        F[n[0] % N, n[1] % N, n[2] % N] += N ** 3 * L ** -1.5 * c * ph
        F[(-n[0]) % N, (-n[1]) % N, (-n[2]) % N] += np.conj(N ** 3 * L ** -1.5 * c * ph)
    return np.fft.ifftn(F).real


COMP = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
GNAMES = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"]
ANAMES = ["Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
TNAMES = ["Thxx", "Thxy", "Thxz", "Thyy", "Thyz"]


def tensor_from(f, names, sub_delta=False):
    """3x3 nested list of arrays from six (or five, traceless) named components"""
    if len(names) == 5:
        comps = [f[nm] for nm in names] + [-f[names[0]] - f[names[3]]]
    else:
        comps = [f[nm] - (1.0 if (sub_delta and nm in ("gxx", "gyy", "gzz")) else 0.0) for nm in names]
    T = [[None] * 3 for _ in range(3)]
    for (a, b), c in zip(COMP, comps):
        T[a][b] = c
        T[b][a] = c
    return T


def tt_coeffs(T, L, modes, N, projector="stencil", ng=4):
    """per mode n of `modes`: (c+, cx, sum_ij |X_ij|^2, |TT part|^2) of the tensor field T"""
    C = [[coeffs(T[a][b], L) if b >= a else None for b in range(3)] for a in range(3)]
    out = []
    for n in modes:
        idx = (n[0] % N, n[1] % N, n[2] % N)
        X = np.empty((3, 3), complex)
        for a in range(3):
            for b in range(a, 3):
                X[a, b] = X[b, a] = C[a][b][idx]
        ep, ex, kh = polarisations(n, N, projector, ng)
        cp = 0.5 * np.sum(ep * X)
        cx = 0.5 * np.sum(ex * X)
        P = np.eye(3) - np.outer(kh, kh)
        Xtt = P @ X @ P - 0.5 * P * np.trace(P @ X)
        out.append((cp, cx, float(np.sum(np.abs(X) ** 2)), float(np.sum(np.abs(Xtt) ** 2))))
    return out


# ----------------------------------------------------------------------------------- real-space stencils
C1 = {1: 0.75, 2: -0.15, 3: 1.0 / 60.0}
C2 = {0: -49.0 / 18.0, 1: 1.5, 2: -0.15, 3: 1.0 / 90.0}


def dx1(u, axis, dx):
    return sum(c * (np.roll(u, -m, axis) - np.roll(u, m, axis)) for m, c in C1.items()) / dx


def dx2(u, axis, dx):
    return (C2[0] * u + sum(c * (np.roll(u, -m, axis) + np.roll(u, m, axis)) for m, c in C2.items() if m)) / dx ** 2


def r_lin_symbol(gdiag_coeff_arrays, N, dx, projector="stencil"):
    """IFFT of sum_a (kappa_a^2 - qq_a^2) X_aa(n) for the full FFT arrays of gt_aa (numpy FFT convention)"""
    nn = np.fft.fftfreq(N, 1.0 / N)
    t = 2.0 * np.pi * nn / N
    kap2 = (first_symbol(t) if projector == "stencil" else t) ** 2 / dx ** 2
    qq2 = second_symbol(t) / dx ** 2
    d = kap2 - qq2
    S = gdiag_coeff_arrays[0] * d[:, None, None] + gdiag_coeff_arrays[1] * d[None, :, None] + \
        gdiag_coeff_arrays[2] * d[None, None, :]
    return np.fft.ifftn(S).real


def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x) ** 2)))
