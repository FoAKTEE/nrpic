"""Own reader, stencil symbols, TT projector, quadratic source and integrator for the
second-order TT check (Track E, tt2/check).  Written independently of nrpic.sf_tt2 and
nrpic.sf_tensor; derivation: ../DERIVATION.md.

Conventions: real-space arrays are indexed [i, j, k] = (x, y, z) (the dump stores x
fastest, so the raw (nz, ny, nx) block is transposed).  Fourier transforms are numpy rfftn
over the three axes; the last (z) axis is halved.
"""
import numpy as np

PI = np.pi
COMPS = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
CIDX = {(a, b): n for n, (a, b) in enumerate(COMPS)}
for (a, b), n in list(CIDX.items()):
    CIDX[(b, a)] = n


# ---------------------------------------------------------------------------- reader
def read_dump(path):
    """NRSFDMP2 (or NRSFDMP1) dump of scalar_field_diag.cpp; returns (time, cycle, dict)."""
    with open(path, 'rb') as fp:
        raw = fp.read()
    magic = raw[:8].decode()
    if magic not in ('NRSFDMP2', 'NRSFDMP1'):
        raise ValueError(f'{path}: magic {magic!r}')
    head = np.frombuffer(raw, dtype='<i8', count=7, offset=8)
    nmb, nx1, nx2, nx3, nvar, cycle, nnoise = (int(v) for v in head)
    time = float(np.frombuffer(raw, dtype='<f8', count=1, offset=64)[0])
    off = 72
    if magic == 'NRSFDMP2':
        names = []
        for v in range(nvar):
            names.append(raw[off:off + 16].split(b'\0')[0].decode())
            off += 16
    else:
        names = ['phi', 'Pi', 'chi', 'K', 'alpha', 'H', 'Mx', 'My', 'Mz', 'E'][:nvar]
    blocks = []
    nper = nx1 * nx2 * nx3
    for m in range(nmb):
        loc = np.frombuffer(raw, dtype='<i8', count=4, offset=off); off += 32
        ext = np.frombuffer(raw, dtype='<f8', count=6, offset=off); off += 48
        arr = np.frombuffer(raw, dtype='<f8', count=nvar * nper, offset=off)
        off += 8 * nvar * nper
        blocks.append((loc.copy(), ext.copy(), arr.reshape(nvar, nx3, nx2, nx1)))
    if off != len(raw):
        raise ValueError(f'{path}: {len(raw) - off} bytes left over')
    lx = np.array([b[0][1:] for b in blocks])
    nbx = lx.max(axis=0) + 1
    out = {}
    for v, nm in enumerate(names):
        full = np.empty((nbx[0] * nx1, nbx[1] * nx2, nbx[2] * nx3))
        for loc, ext, arr in blocks:
            i0, j0, k0 = loc[1] * nx1, loc[2] * nx2, loc[3] * nx3
            full[i0:i0 + nx1, j0:j0 + nx2, k0:k0 + nx3] = arr[v].transpose(2, 1, 0)
        out[nm] = full
    return time, cycle, out


# --------------------------------------------------------------------------- symbols
class Grid:
    """Symbols of the NGHOST = 4 stencils of utils/finite_diff.hpp on an N^3 periodic box."""

    def __init__(self, N, L=2 * PI):
        self.N, self.L = N, L
        h = L / N
        n_full = np.fft.fftfreq(N) * N
        n_half = np.fft.rfftfreq(N) * N
        ns = [n_full, n_full, n_half]
        self.n = [x.reshape([-1 if a == b else 1 for b in range(3)]) for a, x in enumerate(ns)]
        self.shape = (N, N, N // 2 + 1)
        q, q2 = [], []
        for a in range(3):
            th = 2 * PI * self.n[a] / N
            qa = (2 * (0.75 * np.sin(th) - 0.15 * np.sin(2 * th) + np.sin(3 * th) / 60.0)) / h
            qa = np.where(np.abs(self.n[a]) == N // 2, 0.0, qa)    # Nyquist: exactly zero
            q2a = (49.0 / 18.0 - 2 * 1.5 * np.cos(th) + 2 * 0.15 * np.cos(2 * th)
                   - 2 * np.cos(3 * th) / 90.0) / h**2
            q.append(np.broadcast_to(qa, self.shape))
            q2.append(np.broadcast_to(q2a, self.shape))
        self.q, self.q2 = q, q2
        self.q2s = q2[0] + q2[1] + q2[2]
        self.nsq = (self.n[0]**2 + self.n[1]**2 + self.n[2]**2) * np.ones(self.shape)

    def M(self, a, b):
        """minus the symbol of the code's Hessian DD_ab (Dxx on the diagonal, Dx Dx off)."""
        return self.q2[a] if a == b else self.q[a] * self.q[b]

    def fft(self, x):
        return np.fft.rfftn(x)

    def ifft(self, x):
        return np.fft.irfftn(x, s=(self.N,) * 3)

    def D(self, a, xh):
        return self.ifft(1j * self.q[a] * xh)

    def DD(self, a, b, xh):
        return self.ifft(-self.M(a, b) * xh)


class Projector:
    """TT projector from the first-difference vector q, on a mask of wave vectors."""

    def __init__(self, grid, mask):
        self.mask = mask
        qv = np.stack([grid.q[a][mask] for a in range(3)])        # (3, nk)
        qq = np.sum(qv**2, axis=0)
        good = qq > 0
        qh = np.where(good, qv / np.sqrt(np.where(good, qq, 1.0)), 0.0)
        P = np.eye(3)[:, :, None] - qh[:, None, :] * qh[None, :, :]
        P = np.where(good[None, None, :], P, 0.0)
        self.P = P
        self.nsq = grid.nsq[mask]
        self.q2s = grid.q2s[mask]
        self.Mm = np.stack([np.stack([grid.M(a, b)[mask] for b in range(3)]) for a in range(3)])

    def apply(self, X):
        """X: (3, 3, nk) complex symmetric -> Lambda X."""
        P = self.P
        PXP = np.einsum('acn,cdn,dbn->abn', P, X, P)
        tr = np.einsum('abn,ban->n', P, X)
        return PXP - 0.5 * P * tr[None, None, :]


def sym_from6(c6):
    """list/array of the 6 components -> (3, 3, ...) symmetric."""
    out = [[None] * 3 for _ in range(3)]
    for (a, b), n in zip(COMPS, range(6)):
        out[a][b] = c6[n]
        out[b][a] = c6[n]
    return np.array([[out[a][b] for b in range(3)] for a in range(3)])


# ------------------------------------------------------------------ quadratic source
GROUPS = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8', 'Q9', 'Q10', 'Q11', 'Q12', 'Q13']


def quadratic_source(grid, F, chib, flip=None):
    """Terms Q1..Q13 of DERIVATION.md section 4 (real space, each (3,3,N,N,N)).

    F: dict of first-order Fourier fields: 'f', 'u', 'kap' (arrays), 'g', 'a' (lists of 6).
    """
    N = grid.N
    gh = F['g']
    g = sym_from6([grid.ifft(x) for x in gh])
    a_ = sym_from6([grid.ifft(x) for x in F['a']])
    u = grid.ifft(F['u'])
    kap = grid.ifft(F['kap'])
    trg_h = gh[0] + gh[3] + gh[5]
    # first derivatives of g: dg[c, a, b] = D_c g_ab
    dg = np.empty((3, 3, 3, N, N, N))
    for c in range(3):
        for (a, b), n in zip(COMPS, range(6)):
            dg[c, a, b] = grid.D(c, gh[n])
            dg[c, b, a] = dg[c, a, b]
    # Christoffels (first index lowered with delta): Gl[c, a, b] = G_cab
    # Gl[c,a,b] = 0.5 (dg[a,b,c] + dg[b,a,c] - dg[c,a,b]) = G_cab
    Gl = 0.5 * (np.einsum('abc...->cab...', dg) + np.einsum('bac...->cab...', dg) - dg)
    Gam = np.einsum('caa...->c...', Gl)                         # Gamma^c from the metric
    # evolved first-order Gamma assumed = Gamma^c[g]; its derivative D_b G^c
    Gh = [sum(1j * grid.q[d] * gh[CIDX[(c, d)]] for d in range(3)) - 0.5j * grid.q[c] * trg_h
          for c in range(3)]
    dG = np.array([[grid.ifft(1j * grid.q[b] * Gh[c]) for c in range(3)] for b in range(3)])
    divG = dG[0, 0] + dG[1, 1] + dG[2, 2]
    # second derivatives of g: ddg[c, d] (6 pairs) of each component
    ddg = {}
    for (c, d) in COMPS:
        ddg[(c, d)] = sym_from6([grid.DD(c, d, x) for x in gh])
    lapg = ddg[(0, 0)] + ddg[(1, 1)] + ddg[(2, 2)]
    lap_trg = lapg[0, 0] + lapg[1, 1] + lapg[2, 2]
    uh = F['u']
    du = np.array([grid.D(c, uh) for c in range(3)])
    ddu = sym_from6([grid.DD(a, b, uh) for (a, b) in COMPS])
    lapu = ddu[0, 0] + ddu[1, 1] + ddu[2, 2]
    df = np.array([grid.D(c, F['f']) for c in range(3)])

    Q = {}
    Q['Q1'] = 0.5 * chib * (np.einsum('ca...,bc...->ab...', g, dG)
                            + np.einsum('cb...,ac...->ab...', g, dG))
    Q['Q2'] = 0.5 * chib * np.einsum('c...,cab...->ab...', Gam, dg)
    Q3 = np.zeros_like(g)
    for (c, d) in COMPS:
        w = 1.0 if c == d else 2.0
        Q3 += w * g[c, d][None, None] * ddg[(c, d)]
    Q['Q3'] = 0.5 * chib * Q3
    Q['Q4'] = chib * (np.einsum('eca...,bec...->ab...', Gl, Gl)
                      + np.einsum('ecb...,aec...->ab...', Gl, Gl)
                      + np.einsum('eac...,ecb...->ab...', Gl, Gl))
    Q['Q5'] = -0.25 * chib * du[:, None] * du[None, :]
    Q['Q6'] = -0.5 * chib * u[None, None] * ddu
    Q['Q7'] = -0.5 * chib * np.einsum('cab...,c...->ab...', Gl, du)
    Q['Q8'] = 0.5 * chib * g * lapu[None, None]
    Q['Q9'] = chib * u[None, None] * (0.5 * (dG + np.transpose(dG, (1, 0, 2, 3, 4)))
                                      - 0.5 * lapg + 0.5 * ddu)
    Q['Q10'] = -(1.0 / 3.0) * chib * g * (divG - 0.5 * lap_trg + 2.0 * lapu)[None, None]
    Q['Q11'] = kap[None, None] * a_
    Q['Q12'] = -2.0 * np.einsum('ac...,cb...->ab...', a_, a_)
    Q['Q13'] = -8.0 * PI * chib * df[:, None] * df[None, :]
    return Q


# ------------------------------------------------------- full right-hand side (port)
def at_rhs_full(grid, st, V=None):
    """d_t At_ab of z4c_calcrhs.cpp with alpha = 1, beta = 0, chi_psi_power = -4 and the
    scalar field's stress; st: dict of real fields g (3,3,..), A (3,3,..), chi, K, phi, Pi,
    Gam (3,..).  Used only for the algebra test of DERIVATION.md section 6."""
    g, A, chi, K, phi, Pi, Gamv = (st[k] for k in ('g', 'A', 'chi', 'K', 'phi', 'Pi', 'Gam'))
    gi = np.linalg.inv(np.moveaxis(g, (0, 1), (-2, -1)))
    gi = np.moveaxis(gi, (-2, -1), (0, 1))
    gh = [grid.fft(g[a, b]) for (a, b) in COMPS]
    dg = np.empty((3,) + g.shape)
    for c in range(3):
        for (a, b), n in zip(COMPS, range(6)):
            dg[c, a, b] = grid.D(c, gh[n]); dg[c, b, a] = dg[c, a, b]
    Gl = 0.5 * (np.einsum('abc...->cab...', dg) + np.einsum('bac...->cab...', dg) - dg)
    Gu = np.einsum('cd...,dab...->cab...', gi, Gl)
    Gam_u = np.einsum('bc...,abc...->a...', gi, Gu)
    dGam = np.array([[grid.D(b, grid.fft(Gamv[c])) for c in range(3)] for b in range(3)])
    R = np.zeros_like(g)
    R += 0.5 * (np.einsum('ca...,bc...->ab...', g, dGam) + np.einsum('cb...,ac...->ab...', g, dGam)
                + np.einsum('c...,abc...->ab...', Gam_u, Gl + np.transpose(Gl, (1, 0, 2, 3, 4, 5))))
    for (c, d) in COMPS:
        w = 1.0 if c == d else 2.0
        ddgcd = sym_from6([grid.DD(c, d, x) for x in gh])
        R -= 0.5 * w * gi[c, d][None, None] * ddgcd
    R += np.einsum('cd...,eca...,bed...->ab...', gi, Gu, Gl)
    R += np.einsum('cd...,ecb...,aed...->ab...', gi, Gu, Gl)
    R += np.einsum('cd...,ead...,ecb...->ab...', gi, Gu, Gl)
    p = -4.0
    chih = grid.fft(chi)
    dchi = np.array([grid.D(c, chih) for c in range(3)])
    ddchi = sym_from6([grid.DD(a, b, chih) for (a, b) in COMPS])
    dphic = dchi / (chi * p)
    Ddphi = ddchi / (chi * p) - p * dphic[:, None] * dphic[None, :] \
        - np.einsum('cab...,c...->ab...', Gu, dphic)
    Rphi = 4 * dphic[:, None] * dphic[None, :] - 2 * Ddphi \
        - 2 * g * np.einsum('cd...,cd...->...', gi, Ddphi + 2 * dphic[:, None] * dphic[None, :])[None, None]
    Rsc = chi * np.einsum('ab...,ab...->...', gi, R + Rphi)
    AA = np.einsum('cd...,ac...,db...->ab...', gi, A, A)
    phih = grid.fft(phi)
    dphi = np.array([grid.D(c, phih) for c in range(3)])
    dphi2 = chi * np.einsum('ab...,a...,b...->...', gi, dphi, dphi)
    v = 0.0 if V is None else V(phi)
    pres = 0.5 * Pi**2 - 0.5 * dphi2 - v
    Sdd = dphi[:, None] * dphi[None, :] + pres * g / chi
    S = chi * np.einsum('ab...,ab...->...', gi, Sdd)
    rhs = chi * (R + Rphi) - (1.0 / 3.0) * g * Rsc + K * A - 2 * AA \
        - 8 * PI * (chi * Sdd - (1.0 / 3.0) * S * g)
    return rhs


# ------------------------------------------------------------------ interpolation
def hermite(y0, d0, y1, d1, h, s):
    h00 = 2 * s**3 - 3 * s**2 + 1
    h10 = s**3 - 2 * s**2 + s
    h01 = -2 * s**3 + 3 * s**2
    h11 = s**3 - s**2
    return h00 * y0 + h10 * h * d0 + h01 * y1 + h11 * h * d1


def hermite_d(y0, d0, y1, d1, h, s):
    """time derivative of the cubic Hermite interpolant."""
    return ((6 * s**2 - 6 * s) * y0 / h + (3 * s**2 - 4 * s + 1) * d0
            + (-6 * s**2 + 6 * s) * y1 / h + (3 * s**2 - 2 * s) * d1)


def lagrange_weights(tn, t):
    w = []
    for i, ti in enumerate(tn):
        wi = 1.0
        for j, tj in enumerate(tn):
            if j != i:
                wi *= (t - tj) / (ti - tj)
        w.append(wi)
    return w


def stencil4(j, n):
    """four dump indices around the interval [j, j+1] inside 0..n-1."""
    lo = min(max(j - 1, 0), n - 4)
    return list(range(lo, lo + 4))
