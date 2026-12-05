"""Second-order residual of the constraints left by the first-order stochastic kicks and
the first-order initial slice of the stochastic-inflation set-up (<scalar_field> noise =
mukhanov_sasaki, noise_tensor): a semi-analytic reference, nothing here is a simulation.

Derivation: tracks/core/interfaces/kick_second_order.md.  In short, with the variables of
the code (chi, gt_ij, Khat, At_ij, Theta, Gam^i; K = Khat + 2 Theta; alpha = 1, beta = 0)
and D_a the centred first difference of the mesh:

  * the covariant momentum constraint of Z4c::ADMConstraints, expanded to second order
    about a slice whose first-order part is a tensor field (gt = delta + H, At = a, both
    transverse to the stencil vector and trace-free), is
        M_a = Q_a[H, a] + D_c A2TF_ac - (2/3) D_a K2 - 8 pi S2_a,
        Q_a[H, a] = -H_cd D_d a_ac + H_bc D_a a_bc + (1/2) a_bc D_a H_bc
                    - (2/3) D_a (H_bc a_bc)                       (momentum_quadratic);
  * the tensor part of the initial slice leaves M_a = Q_a[H, a] and the even part of the
    Hamiltonian constraint (slice_residual);
  * a kick d_t At_ij += s_ij is a source J_a = Q_a[H, s], J_H = -2 a_ij s_ij of the
    constraint subsystem of Z4c linearised about the Friedmann background,
        d_t H     = -2 chi_b D.M + 2 K_b H + (4/3) K_b chi_b D.Lam - 4 K_b k1 (1 + k2) Theta + J_H
        d_t M_a   = -(1/2) D_a H + K_b M_a + (chi_b/2)(D.D Lam_a - D_a D.Lam)
                    + 2 k1 (1 + k2) D_a Theta + J_a
        d_t Theta = (1/2) H + (chi_b/2) D.Lam - k1 (2 + k2) Theta
        d_t Lam_a = 2 M_a + 2 D_a Theta - 2 k1 Lam_a
    (Lam^a = Gam^a - Gamtd^a; k1, k2 the damping parameters), integrated per wave vector
    of the mesh by ConstraintSystem.

Also here: a numpy clone of Z4c::ADMConstraints (adm_constraints) for a uniform periodic
mesh, the first-order tensor field of a run from its mode file and keys (TensorField),
and the correction of a kick that removes the source at second order
(consistent_kick_correction).
"""
import numpy as np

from . import scalar_field as sf
from . import sf_tensor as st

PAIRS = st.PAIRS
SYM = np.array([[0, 1, 2], [1, 3, 4], [2, 4, 5]])


# ------------------------------------------------------------ differences of the mesh
def d1(f, axis, h, nghost=4):
    """Centred first difference of the code (Dx) along axis, periodic."""
    out = np.zeros_like(f)
    for m, c in enumerate(sf.D1_COEF[nghost]):
        out += c*(np.roll(f, -(m + 1), axis) - np.roll(f, m + 1, axis))
    return out/h


def d2(f, axis, h, nghost=4):
    """Centred second difference of the code (Dxx) along axis, periodic."""
    c = sf.D2_COEF[nghost]
    out = c[0]*f
    for m, a in enumerate(c[1:]):
        out = out + a*(np.roll(f, -(m + 1), axis) + np.roll(f, m + 1, axis))
    return out/(h*h)


def full(t6):
    """[6][...] (xx, xy, xz, yy, yz, zz) -> [3][3][...]."""
    return np.asarray(t6)[SYM]


def kappa(nroot, h, nghost=4):
    """Wave vectors of the centred first difference on the mesh: [3][N, N, N], so that
    D_a exp(i k.x) = i kappa_a exp(i k.x)."""
    m = np.fft.fftfreq(nroot, d=1.0/nroot)
    k1 = sf.d1_symbol(2.0*np.pi*m/nroot, nghost)/h
    return np.stack(np.meshgrid(k1, k1, k1, indexing="ij"))


# ------------------------------------------------------- clone of Z4c::ADMConstraints
def adm_constraints(gt, at, chi, trk, energy, s_d, h, nghost=4):
    """H and the covariant M_a as Z4c::ADMConstraints computes them (z4c_adm.cpp) on a
    uniform periodic mesh.  gt, at: [6][N, N, N]; chi, trk (= Khat + 2 Theta), energy:
    arrays or numbers; s_d: [3][N, N, N] or None.  Returns (H, M[3], R)."""
    shape = np.asarray(gt[0]).shape
    psi4 = 1.0/(np.zeros(shape) + chi)
    trk = np.zeros(shape) + trk
    g = full(gt)*psi4
    kdd = full(at)*psi4 + (trk/3.0)*g
    det = (g[0, 0]*(g[1, 1]*g[2, 2] - g[1, 2]**2) - g[0, 1]*(g[0, 1]*g[2, 2] - g[1, 2]*g[0, 2])
           + g[0, 2]*(g[0, 1]*g[1, 2] - g[1, 1]*g[0, 2]))
    gu = np.empty_like(g)
    gu[0, 0] = (g[1, 1]*g[2, 2] - g[1, 2]**2)/det
    gu[0, 1] = gu[1, 0] = (g[0, 2]*g[1, 2] - g[0, 1]*g[2, 2])/det
    gu[0, 2] = gu[2, 0] = (g[0, 1]*g[1, 2] - g[0, 2]*g[1, 1])/det
    gu[1, 1] = (g[0, 0]*g[2, 2] - g[0, 2]**2)/det
    gu[1, 2] = gu[2, 1] = (g[0, 1]*g[0, 2] - g[0, 0]*g[1, 2])/det
    gu[2, 2] = (g[0, 0]*g[1, 1] - g[0, 1]**2)/det
    # dg[c, a, b] = D_c g_ab, dk likewise; ddg[a, b, c, d] = D_a D_b g_cd
    dg = np.empty((3,) + g.shape)
    dk = np.empty((3,) + g.shape)
    for c in range(3):
        for a in range(3):
            for b in range(a, 3):
                dg[c, a, b] = dg[c, b, a] = d1(g[a, b], c, h, nghost)
                dk[c, a, b] = dk[c, b, a] = d1(kdd[a, b], c, h, nghost)
    ddg = np.empty((3, 3) + g.shape)
    for a in range(3):
        for b in range(a, 3):
            for c in range(3):
                for d in range(c, 3):
                    v = d2(g[c, d], a, h, nghost) if a == b else d1(dg[a, c, d], b, h, nghost)
                    ddg[a, b, c, d] = ddg[a, b, d, c] = ddg[b, a, c, d] = ddg[b, a, d, c] = v
    # gam_d[c, a, b] = Gamma_cab, gam_u[c, a, b] = Gamma^c_ab
    gam_d = 0.5*(np.einsum("abc...->cab...", dg) + np.einsum("bac...->cab...", dg) - dg)
    gam_u = np.einsum("cd...,dab...->cab...", gu, gam_d)
    ric = (np.einsum("cd...,eac...,ebd...->ab...", gu, gam_u, gam_d)
           - np.einsum("cd...,eab...,ecd...->ab...", gu, gam_u, gam_d)
           + 0.5*np.einsum("cd...,cdab...->ab...", gu, -ddg)
           + 0.5*np.einsum("cd...,abcd...->ab...", gu, -ddg)
           + 0.5*np.einsum("cd...,acbd...->ab...", gu, ddg)
           + 0.5*np.einsum("cd...,bcad...->ab...", gu, ddg))
    rsc = np.einsum("ab...,ab...->...", gu, ric)
    kud = np.einsum("ac...,cb...->ab...", gu, kdd)
    ktr = kud[0, 0] + kud[1, 1] + kud[2, 2]
    kk = np.einsum("ab...,ba...->...", kud, kud)
    ham = rsc + ktr*ktr - kk - 16.0*np.pi*(np.zeros(shape) + energy)
    # dkc[a, b, c] = D_a K_bc (covariant)
    dkc = (dk - np.einsum("dab...,dc...->abc...", gam_u, kdd)
           - np.einsum("dac...,bd...->abc...", gam_u, kdd))
    dku = np.einsum("ad...,dbc...->abc...", gu, dkc)
    m_u = (np.einsum("ab...,cbc...->a...", gu, dku) - np.einsum("bc...,abc...->a...", gu, dku))
    if s_d is not None:
        m_u = m_u - 8.0*np.pi*np.einsum("ab...,b...->a...", gu, np.asarray(s_d))
    m_d = np.einsum("ab...,b...->a...", g, m_u)
    return ham, m_d, rsc


# ------------------------------------------------------------------ quadratic forms
def momentum_quadratic(hf, af, h, nghost=4, form="mesh"):
    """Q_a[H, a] [3][N, N, N] of the first-order fields hf = gt - delta and af = At (each
    [6][N, N, N]).  form = "mesh": the expression the diagnostic leaves, with the first
    difference on single factors; "continuum": after the product rule, -H_cd D_d a_ac -
    (1/2) a_bc D_a H_bc + (1/3) D_a (H_bc a_bc)."""
    hm, am = full(hf), full(af)
    da = np.empty((3,) + am.shape)      # da[d, a, c] = D_d a_ac
    dh = np.empty((3,) + hm.shape)
    for d in range(3):
        for a in range(3):
            for c in range(a, 3):
                da[d, a, c] = da[d, c, a] = d1(am[a, c], d, h, nghost)
                dh[d, a, c] = dh[d, c, a] = d1(hm[a, c], d, h, nghost)
    ha = np.einsum("bc...,bc...->...", hm, am)
    dha = np.stack([d1(ha, a, h, nghost) for a in range(3)])
    q = -np.einsum("cd...,dac...->a...", hm, da)
    if form == "mesh":
        q += (np.einsum("bc...,abc...->a...", hm, da)
              + 0.5*np.einsum("bc...,abc...->a...", am, dh) - (2.0/3.0)*dha)
    else:
        q += -0.5*np.einsum("bc...,abc...->a...", am, dh) + (1.0/3.0)*dha
    return q


def hamiltonian_source(af, sf_):
    """J_H = -2 a_ij s_ij of the kick s on At with the first-order At = a."""
    return -2.0*np.einsum("ab...,ab...->...", full(af), full(sf_))


def consistent_kick_correction(j_a, j_h, k_b, h, nghost=4):
    """A correction of the kick that cancels the sources (J_a, J_H) of the constraints at
    second order: cK on Khat and cA_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W on At_ij
    (longitudinal with the first difference of the mesh), with
        (4/3) K_b cK = -J_H,     D_j cA_ij - (2/3) D_i cK = -J_i .
    Returns (cK [N, N, N], cA [6][N, N, N]).  The zero mode of J_i cannot be cancelled by
    a gradient and is left (it vanishes for periodic fields up to the product rule of the
    stencil)."""
    nroot = j_h.shape[0]
    kap = kappa(nroot, h, nghost)
    k2 = (kap*kap).sum(axis=0)
    k2s = np.where(k2 > 0.0, k2, 1.0)
    ck = -0.75*j_h/k_b
    rhs = np.stack([np.fft.fftn(-j_a[a]) for a in range(3)]) \
        + (2.0/3.0)*1j*kap*np.fft.fftn(ck)[None]
    # -k2 W_a - (1/3) kap_a (kap.W) = rhs_a
    kr = (kap*rhs).sum(axis=0)
    kw = -0.75*kr/k2s
    w = -(rhs + kap*kw[None]/3.0)/k2s
    w[:, k2 == 0.0] = 0.0
    div = (kap*w).sum(axis=0)
    ca = np.empty((6,) + j_h.shape)
    for f, (a, b) in enumerate(PAIRS):
        x = 1j*kap[a]*w[b] + 1j*kap[b]*w[a]
        if a == b:
            x = x - (2.0/3.0)*1j*div
        ca[f] = np.fft.ifftn(x).real
    return ck, ca


# --------------------------------------------------- the first-order tensor field
class TensorField:
    """First-order tensor field of a run: H_ij = gt_ij - delta_ij (field of W h), a_ij =
    At_ij = -(1/2) field of (W h)' and the kick s_ij = -(1/2) alpha_b field of S_h, from
    the mode file, the keys of the amplitudes and a SciPy integration of the background
    and the mode functions (sf_tensor.reference; geodesic slicing, level 0, shells)."""

    def __init__(self, v, dv, phi0, pi0, mode_file, seed, nroot, length, nmax2, t_nodes,
                 sigma=1.0, sharpness=5.0, scale=1.0, nghost=4, projector="stencil"):
        self.nroot, self.length, self.nghost = nroot, length, nghost
        self.h = length/nroot
        self.projector = projector
        self.n, n2 = sf.mode_set(nmax2)
        rows = np.atleast_2d(np.loadtxt(mode_file))
        shells = np.unique(n2)
        idx = {int(round(r[0])): i for i, r in enumerate(rows)}
        sel = np.array([idx[int(s)] for s in shells])
        h0 = scale*(rows[sel, 1] + 1j*rows[sel, 2])
        dh0 = scale*(rows[sel, 3] + 1j*rows[sel, 4])
        kk = 2.0*np.pi*np.sqrt(shells.astype(float))/length
        self.t = np.asarray(t_nodes, dtype=float)
        self.ref = st.reference(v, dv, phi0, pi0, kk*kk, kk, h0, dh0, self.t, sigma=sigma,
                                sharpness=sharpness)
        self.shell_of = np.searchsorted(shells, n2)
        self.bp, self.bc = st.amplitudes(seed, self.n)
        self.norm = length**-1.5

    def background(self, j):
        """(K_b, chi_b, H_b, a) at the node j."""
        r = self.ref
        return -3.0*r["H"][j], np.exp(-2.0*r["ln_a"][j]), r["H"][j], np.exp(r["ln_a"][j])

    def _syn(self, fac):
        c = self.norm*fac[self.shell_of]
        return st.synthesise(c*self.bp, c*self.bc, self.n, self.nroot, self.nghost,
                             self.projector)

    def fields(self, j):
        """(H, a, s) at the node j, each [6][N, N, N]."""
        r = self.ref
        hh = self._syn(r["W"][j]*r["h"][j])
        aa = -0.5*self._syn(r["W1"][j]*r["h"][j] + r["W"][j]*r["dh"][j])
        ss = -0.5*self._syn(r["src"][j])
        return hh, aa, ss

    def slice_metric(self, j=0):
        """(gt, At) [6] of the tensor part of the initial slice as NoiseTensorSlice builds
        it: gt = (delta + H) det^(-1/3), At = a - (1/3) gt (gt^kl a_kl)."""
        hh, aa, _ = self.fields(j)
        g = hh.copy()
        for c in (0, 3, 5):
            g[c] += 1.0
        gm = full(g)
        det = (gm[0, 0]*(gm[1, 1]*gm[2, 2] - gm[1, 2]**2)
               - gm[0, 1]*(gm[0, 1]*gm[2, 2] - gm[1, 2]*gm[0, 2])
               + gm[0, 2]*(gm[0, 1]*gm[1, 2] - gm[1, 1]*gm[0, 2]))
        g = g/np.cbrt(det)
        gm = full(g)
        gu = np.linalg.inv(np.moveaxis(gm, (0, 1), (-2, -1)))
        gu = np.moveaxis(gu, (-2, -1), (0, 1))
        tr = np.einsum("ab...,ab...->...", gu, full(aa))
        return g, aa - g*tr/3.0


def slice_residual(tf, j=0, energy=None):
    """Second-order residual of the tensor part of the slice at the node j: M_a =
    Q_a[H, a] (mesh form) and the even part H2 of the Hamiltonian constraint, from the
    clone of the diagnostic applied to the slices of both signs (chi = chi_b, K = K_b;
    the first-order stencil term of the diagnostic and the background cancel in the even
    part when energy is the background value)."""
    hh, aa, _ = tf.fields(j)
    m2 = momentum_quadratic(hh, aa, tf.h, tf.nghost)
    k_b, chi_b, hub, _ = tf.background(j)
    if energy is None:
        energy = 3.0*hub*hub/(8.0*np.pi)
    gp, ap = tf.slice_metric(j)
    hp, _, _ = adm_constraints(gp, ap, chi_b, k_b, energy, None, tf.h, tf.nghost)
    # the slice of the opposite sign: H -> -H, a -> -a
    gneg = -hh
    for c in (0, 3, 5):
        gneg[c] += 1.0
    gm = full(gneg)
    det = (gm[0, 0]*(gm[1, 1]*gm[2, 2] - gm[1, 2]**2)
           - gm[0, 1]*(gm[0, 1]*gm[2, 2] - gm[1, 2]*gm[0, 2])
           + gm[0, 2]*(gm[0, 1]*gm[1, 2] - gm[1, 1]*gm[0, 2]))
    gneg = gneg/np.cbrt(det)
    gu = np.moveaxis(np.linalg.inv(np.moveaxis(full(gneg), (0, 1), (-2, -1))), (-2, -1), (0, 1))
    tr = np.einsum("ab...,ab...->...", gu, full(-aa))
    hn, _, _ = adm_constraints(gneg, -aa - gneg*tr/3.0, chi_b, k_b, energy, None, tf.h,
                               tf.nghost)
    return m2, 0.5*(hp + hn)


# ------------------------------------------------------------ constraint subsystem
class ConstraintSystem:
    """The linearised constraint subsystem of Z4c on a Friedmann background (alpha = 1,
    beta = 0) per wave vector of a periodic cubic mesh.  State y [8][N, N, N] complex:
    transforms of H, M_x, M_y, M_z, Theta, Lam_x, Lam_y, Lam_z.  couple = False keeps
    K_b M_a and 2 K_b H as the only homogeneous terms (a control)."""

    def __init__(self, nroot, h, nghost=4, kappa1=0.0, kappa2=0.0, couple=True):
        self.kap = kappa(nroot, h, nghost)
        self.k2 = (self.kap*self.kap).sum(axis=0)
        self.k1, self.kk2, self.couple = kappa1, kappa2, couple

    def rhs(self, y, k_b, chi_b, src):
        ham, mom, th, lam = y[0], y[1:4], y[4], y[5:8]
        ik = 1j*self.kap
        out = np.empty_like(y)
        if not self.couple:
            out[0] = 2.0*k_b*ham
            out[1:4] = k_b*mom
            out[4:] = 0.0
        else:
            divm = (ik*mom).sum(axis=0)
            divl = (ik*lam).sum(axis=0)
            d = self.k1*(1.0 + self.kk2)
            out[0] = (-2.0*chi_b*divm + 2.0*k_b*ham + (4.0/3.0)*k_b*chi_b*divl
                      - 4.0*k_b*d*th)
            out[1:4] = (-0.5*ik*ham[None] + k_b*mom
                        + 0.5*chi_b*(-self.k2[None]*lam - ik*divl[None]) + 2.0*d*ik*th[None])
            out[4] = 0.5*ham + 0.5*chi_b*divl - self.k1*(2.0 + self.kk2)*th
            out[5:8] = 2.0*mom + 2.0*ik*th[None] - 2.0*self.k1*lam
        if src is not None:
            out[:4] += src
        return out

    def integrate(self, y0, t_nodes, background, source, record=None):
        """Classical Runge-Kutta over the nodes t_nodes (uniform, an even number of
        intervals: a step spans two intervals).  background(j) -> (K_b, chi_b, ...);
        source(j) -> transforms of (J_H, J_x, J_y, J_z) [4][N, N, N] or None; record(j, y)
        is called at every full step (and at the start)."""
        y = np.array(y0, dtype=complex)
        nt = len(t_nodes)
        if record is not None:
            record(0, y)
        s0 = source(0)
        for j in range(0, nt - 2, 2):
            dt = t_nodes[j + 2] - t_nodes[j]
            s1, s2 = source(j + 1), source(j + 2)
            b0, b1, b2 = background(j), background(j + 1), background(j + 2)
            k1 = self.rhs(y, b0[0], b0[1], s0)
            k2 = self.rhs(y + 0.5*dt*k1, b1[0], b1[1], s1)
            k3 = self.rhs(y + 0.5*dt*k2, b1[0], b1[1], s1)
            k4 = self.rhs(y + dt*k3, b2[0], b2[1], s2)
            y = y + (dt/6.0)*(k1 + 2.0*k2 + 2.0*k3 + k4)
            s0 = s2
            if record is not None:
                record(j + 2, y)
        return y


def tensor_sources(tf, j):
    """Transforms [4][N, N, N] of (J_H, J_x, J_y, J_z) of the tensor kick at the node j."""
    hh, aa, ss = tf.fields(j)
    ja = momentum_quadratic(hh, ss, tf.h, tf.nghost)
    jh = hamiltonian_source(aa, ss)
    return np.stack([np.fft.fftn(jh)] + [np.fft.fftn(ja[a]) for a in range(3)])


def predict_momentum(tf, t_out, kappa1=0.0, kappa2=0.0, kicks=True, couple=True,
                     slice_part=True):
    """M_a [3][N, N, N] (and H, Theta) predicted at the times t_out (each must be a node
    of even index of tf.t) for the tensor-only run: start values of the slice, sources of
    the kicks, the constraint subsystem.  Returns dict time -> dict(M, H, Theta, Lam)."""
    cs = ConstraintSystem(tf.nroot, tf.h, tf.nghost, kappa1, kappa2, couple)
    n = tf.nroot
    y0 = np.zeros((8, n, n, n), dtype=complex)
    if slice_part:
        m2, h2 = slice_residual(tf, 0)
        y0[0] = np.fft.fftn(h2)
        for a in range(3):
            y0[1 + a] = np.fft.fftn(m2[a])
    want = {int(np.argmin(np.abs(tf.t - t))): float(t) for t in t_out}
    out = {}

    def record(j, y):
        if j in want:
            out[want[j]] = dict(M=np.stack([np.fft.ifftn(y[1 + a]).real for a in range(3)]),
                                H=np.fft.ifftn(y[0]).real, Theta=np.fft.ifftn(y[4]).real,
                                Lam=np.stack([np.fft.ifftn(y[5 + a]).real for a in range(3)]))

    src = (lambda j: tensor_sources(tf, j)) if kicks else (lambda j: None)
    cs.integrate(y0, tf.t, tf.background, src, record)
    return out


def compare(pred, meas):
    """Cell-by-cell comparison of two vector fields [3][N, N, N]: correlation, ratio of
    the rms (pred/meas) and rms of the difference over the rms of meas."""
    p, m = np.asarray(pred).ravel(), np.asarray(meas).ravel()
    return dict(corr=float(np.dot(p, m)/np.sqrt(np.dot(p, p)*np.dot(m, m))),
                ratio=float(np.sqrt(np.dot(p, p)/np.dot(m, m))),
                rel=float(np.sqrt(np.dot(p - m, p - m)/np.dot(m, m))))
