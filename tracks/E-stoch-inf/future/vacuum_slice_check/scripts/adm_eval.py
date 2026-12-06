#!/usr/bin/env python3
"""Own evaluation of the ADM constraints of a slice given in the variables of the code (Z4c with
chi = psi^-4): chi, gt_ij, K (trace), At_ij, phi, Pi and the potential V(phi) per cell.

Written for future/vacuum_slice_check from the textbook equations (not ported from
Z4c::ADMConstraints, sf_kick2.adm_constraints or sf_vacuum):

    g_ij = gt_ij/chi,  K_ij = (At_ij + gt_ij K/3)/chi,
    R_ij = d_k Gamma^k_ij - d_j Gamma^k_ik + Gamma^k_kl Gamma^l_ij - Gamma^k_jl Gamma^l_ik,
           with d_k Gamma^k_ij = g^kl d_k Gamma_lij + (d_k g^kl) Gamma_lij and
           d_k Gamma_lij = (d_k d_i g_lj + d_k d_j g_li - d_k d_l g_ij)/2,
    H   = R + K^2 - K^i_j K^j_i - 16 pi E,     E = Pi^2/2 + g^ab D_a phi D_b phi/2 + V,
    M_i = g^jk (D_k K_ij - D_i K_jk) - 8 pi S_i,  S_i = -Pi d_i phi,
    D_k K_ij = d_k K_ij - Gamma^l_ki K_lj - Gamma^l_kj K_il.

Discrete operators: the centred differences of order 6 (the stencils of NGHOST = 4 in
athenak/src/utils/finite_diff.hpp: first derivative +-3/4, -+3/20, +-1/60; second derivative
-49/18, 3/2, -3/20, 1/90; mixed second derivatives the tensor product of two first
derivatives) on a periodic mesh, or spectral derivatives (op = "spectral").
Arrays are indexed [i, j, k] = (x, y, z)."""
import numpy as np

C1 = ((1, 3.0/4.0), (2, -3.0/20.0), (3, 1.0/60.0))
C2 = ((1, 3.0/2.0), (2, -3.0/20.0), (3, 1.0/90.0))
C20 = -49.0/18.0
PAIRS = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
IDX = {(a, b): n for n, (a, b) in enumerate(PAIRS)}
for (a, b), n in list(IDX.items()):
    IDX[(b, a)] = n


class Ops:
    """First and second derivatives on a periodic cubic mesh of spacing h."""

    def __init__(self, h, op="fd6", shape=None):
        self.h, self.op = h, op
        if op == "spectral":
            n = shape[0]
            k = 2*np.pi*np.fft.fftfreq(n, d=h)
            if n % 2 == 0:
                k1 = k.copy()
                k1[n//2] = 0.0        # Nyquist: odd derivative set to zero
            else:
                k1 = k
            self.k1, self.k2 = k1, k

    def d1(self, f, ax):
        if self.op == "spectral":
            sh = [1, 1, 1]
            sh[ax] = -1
            return np.fft.ifftn(1j*self.k1.reshape(sh)*np.fft.fftn(f)).real
        out = np.zeros_like(f)
        for s, c in C1:
            out += c*(np.roll(f, -s, axis=ax) - np.roll(f, s, axis=ax))
        return out/self.h

    def d2(self, f, ax):
        if self.op == "spectral":
            sh = [1, 1, 1]
            sh[ax] = -1
            return np.fft.ifftn(-(self.k2.reshape(sh))**2*np.fft.fftn(f)).real
        out = C20*f
        for s, c in C2:
            out = out + c*(np.roll(f, -s, axis=ax) + np.roll(f, s, axis=ax))
        return out/self.h**2

    def dd(self, f, a, b):
        if a == b:
            return self.d2(f, a)
        return self.d1(self.d1(f, a), b)


def inv3(m):
    """Inverse of a symmetric 3x3 field given as a list of 6 arrays (PAIRS order)."""
    xx, xy, xz, yy, yz, zz = m
    c_xx = yy*zz - yz*yz
    c_xy = xz*yz - xy*zz
    c_xz = xy*yz - xz*yy
    c_yy = xx*zz - xz*xz
    c_yz = xy*xz - xx*yz
    c_zz = xx*yy - xy*xy
    det = xx*c_xx + xy*c_xy + xz*c_xz
    return [c_xx/det, c_xy/det, c_xz/det, c_yy/det, c_yz/det, c_zz/det], det


def constraints(chi, gt, K, At, phi, Pi, V, h, op="fd6", parts=False):
    """H and (M_x, M_y, M_z) of the slice. gt and At: lists of 6 arrays in the order xx, xy, xz,
    yy, yz, zz. V: array of V(phi) per cell. With parts = True also the terms."""
    ops = Ops(h, op, chi.shape)
    g = [gt[n]/chi for n in range(6)]
    Kd = [(At[n] + gt[n]*K/3.0)/chi for n in range(6)]
    gu, _ = inv3(g)
    G = lambda a, b: g[IDX[(a, b)]]          # noqa: E731
        # first derivatives dg[k][n], second ddg[(k, l)][n]
    dg = [[ops.d1(g[n], k) for n in range(6)] for k in range(3)]
    ddg = {}
    for k in range(3):
        for l in range(k, 3):
            ddg[(k, l)] = [ops.dd(g[n], k, l) for n in range(6)]
            ddg[(l, k)] = ddg[(k, l)]
    GU = lambda a, b: gu[IDX[(a, b)]]        # noqa: E731
    DG = lambda k, a, b: dg[k][IDX[(a, b)]]  # noqa: E731
    DDG = lambda k, l, a, b: ddg[(k, l)][IDX[(a, b)]]  # noqa: E731
    # Christoffel symbols of the first kind Gamma_lij and second kind Gamma^k_ij
    G1 = {}
    for l in range(3):
        for i in range(3):
            for j in range(i, 3):
                G1[(l, i, j)] = 0.5*(DG(i, l, j) + DG(j, l, i) - DG(l, i, j))
                G1[(l, j, i)] = G1[(l, i, j)]
    G2 = {}
    for k in range(3):
        for i in range(3):
            for j in range(i, 3):
                G2[(k, i, j)] = sum(GU(k, l)*G1[(l, i, j)] for l in range(3))
                G2[(k, j, i)] = G2[(k, i, j)]
    # derivative of the inverse metric d_k g^ab = -g^ac g^bd d_k g_cd
    dgu = {}
    for k in range(3):
        for a in range(3):
            for b in range(a, 3):
                s = 0.0
                for c in range(3):
                    for d in range(3):
                        s = s - GU(a, c)*GU(b, d)*DG(k, c, d)
                dgu[(k, a, b)] = s
                dgu[(k, b, a)] = s

    def dG1(k, l, i, j):
        return 0.5*(DDG(k, i, l, j) + DDG(k, j, l, i) - DDG(k, l, i, j))

    def dG2(k, m, i, j):     # d_k Gamma^m_ij
        return sum(GU(m, l)*dG1(k, l, i, j) + dgu[(k, m, l)]*G1[(l, i, j)] for l in range(3))

    Ric = []
    for (i, j) in PAIRS:
        r = 0.0
        for k in range(3):
            r = r + dG2(k, k, i, j) - dG2(j, k, i, k)
            for l in range(3):
                r = r + G2[(k, k, l)]*G2[(l, i, j)] - G2[(k, j, l)]*G2[(l, i, k)]
        Ric.append(r)
    R = sum(GU(i, j)*Ric[IDX[(i, j)]] for i in range(3) for j in range(3))
    KD = lambda a, b: Kd[IDX[(a, b)]]        # noqa: E731
    Kmix = [[sum(GU(i, k)*KD(k, j) for k in range(3)) for j in range(3)] for i in range(3)]
    trK = Kmix[0][0] + Kmix[1][1] + Kmix[2][2]
    KK = sum(Kmix[i][j]*Kmix[j][i] for i in range(3) for j in range(3))
    dphi = [ops.d1(phi, a) for a in range(3)]
    grad2 = sum(GU(a, b)*dphi[a]*dphi[b] for a in range(3) for b in range(3))
    E = 0.5*Pi**2 + 0.5*grad2 + V
    H = R + trK**2 - KK - 16.0*np.pi*E
    # momentum constraint
    dK = [[ops.d1(Kd[n], k) for n in range(6)] for k in range(3)]

    def DK(k, i, j):
        return dK[k][IDX[(i, j)]] - sum(G2[(l, k, i)]*KD(l, j) + G2[(l, k, j)]*KD(i, l) for l in range(3))

    S = [-Pi*dphi[a] for a in range(3)]
    Mgeo = []
    for i in range(3):
        m = 0.0
        for j in range(3):
            for k in range(3):
                m = m + GU(j, k)*(DK(k, i, j) - DK(i, j, k))
        Mgeo.append(m)
    M = [Mgeo[i] - 8.0*np.pi*S[i] for i in range(3)]
    if not parts:
        return H, M
    return H, M, dict(R=R, K2=trK**2 - KK, E16=16.0*np.pi*E, E=E, Mgeo=Mgeo, S8=[8.0*np.pi*s for s in S],
                      trK=trK)


# ------------------------------------------------------------------- the table potential
def read_table(fname):
    rows = []
    for line in open(fname):
        if line.lstrip().startswith("#"):
            continue
        tok = line.split()
        if len(tok) >= 3:
            rows.append([float(t) for t in tok[:3]])
    a = np.array(rows)
    return a[:, 0], a[:, 1], a[:, 2]


def table_V(phi, tab, v_offset=0.0, deriv=0):
    """Cubic Hermite polynomial of the nodes (value and slope), written in differences of node
    values (coord/INTERFACES/table_potential.md section 2); tangents beyond the ends."""
    x, f, d = tab
    h = (x[-1] - x[0])/(len(x) - 1)
    s = (np.asarray(phi, float) - x[0])/h
    n = np.clip(np.floor(s).astype(np.int64), 0, len(x) - 2)
    t = s - n
    f0, f1, d0, d1 = f[n], f[n + 1], d[n], d[n + 1]
    df = f1 - f0
    m = df/h
    e0, e1 = d0 - m, d1 - m
    if deriv == 0:
        v = f0 + t*df + h*t*(1 - t)*((1 - t)*e0 - t*e1)
        return v + v_offset
    if deriv == 1:
        return m + (1 - t)*(1 - 3*t)*e0 + t*(3*t - 2)*e1
    return ((6*t - 4)*e0 + (6*t - 2)*e1)/h


def deck_params(path):
    out, sec = {}, None
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line:
            continue
        if line.startswith("<"):
            sec = line.strip("<>")
            continue
        if "=" in line:
            k, v = [x.strip() for x in line.split("=", 1)]
            out[f"{sec}/{k}"] = v
    return out


def read_dump(fname):
    """NRSFDMP2 dump on one level (own reader; layout coord/INTERFACES/scalar_field_2.md section 4)."""
    import struct
    with open(fname, "rb") as fp:
        magic = fp.read(8)
        assert magic == b"NRSFDMP2", magic
        nmb, nx1, nx2, nx3, nvar, cycle, nnoise = struct.unpack("<7q", fp.read(56))
        (time,) = struct.unpack("<d", fp.read(8))
        names = [fp.read(16).rstrip(b"\0").decode() for _ in range(nvar)]
        blocks = []
        for _ in range(nmb):
            lev, l1, l2, l3 = struct.unpack("<4q", fp.read(32))
            ext = struct.unpack("<6d", fp.read(48))
            raw = np.fromfile(fp, dtype="<f8", count=nvar*nx1*nx2*nx3).reshape(nvar, nx3, nx2, nx1)
            blocks.append((lev, (l1, l2, l3), ext, raw.transpose(0, 3, 2, 1)))
    n1 = (max(b[1][0] for b in blocks) + 1)*nx1
    n2 = (max(b[1][1] for b in blocks) + 1)*nx2
    n3 = (max(b[1][2] for b in blocks) + 1)*nx3
    F = {nm: np.empty((n1, n2, n3)) for nm in names}
    for lev, (l1, l2, l3), ext, raw in blocks:
        assert lev == 0
        for v, nm in enumerate(names):
            F[nm][l1*nx1:(l1+1)*nx1, l2*nx2:(l2+1)*nx2, l3*nx3:(l3+1)*nx3] = raw[v]
    return dict(time=time, cycle=cycle, names=names, fields=F)


GT = ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")
AT = ("Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz")


def dump_constraints(F, h, Vfun, op="fd6", parts=False):
    """Constraints of a dump's fields with V = Vfun(phi)."""
    return constraints(F["chi"], [F[n] for n in GT], F["K"], [F[n] for n in AT], F["phi"], F["Pi"],
                       Vfun(F["phi"]), h, op=op, parts=parts)
