"""Second-order transverse-traceless (TT) field of a stochastic-inflation run in the
variables of the code: a reference that owes nothing to the run, the reader of sign
pairs, and the map to the Poisson gauge.

Nothing here is a simulation code: perturbation theory about the Friedmann background of
the lockstep data.  Derivation: tracks/core/interfaces/tt_second_order.md (sections 2 to
5; journal tracks/core/JOURNAL-tt-second-order.md, entry 1).

Setting: geodesic slicing, zero shift, no damping, chi = psi^-4, periodic cubic mesh,
<scalar_field> noise = mukhanov_sasaki at noise_level = 0, scalar sector alone or with
the tensor sources (noise_tensor = true, noise_tensor_mode_eq = shells).

    gt_ij = delta_ij + g_ij + g2_ij,  At_ij = a_ij + a2_ij,  chi = chi_b (1 + u + u2),
    K = K_b + kap + kap2,  Gam^i = G_i + G2_i,  phi = phi_b + f + f2.

First order (class Reference, per wave vector of the kick set): the linearised equations
of Z4c and of the field with the symbols of the mesh's differences, the slice of
scalar_field_slice.cpp, the kicks of scalar_field_noise.cpp from the lockstep mode
functions, the draws of nrpic.rng and the window, and with the tensor sources on the
tensor slice and kicks of scalar_field_noise_tensor.cpp; integrated with the low-storage RK4 of
the driver at the step of the code.  Second order: X = TT[g2], Y = TT[a2] per wave vector
of the mesh,

    d_t X = -2 Y,   d_t Y = K_b Y + (chi_b/2) q2s X + TT[S2],

S2 the part of d_t At_ij quadratic in the first-order fields (quadratic_source: written
out term by term; at_rhs_clone: a port of the right-hand side of z4c_calcrhs.cpp, whose
even part under a flip of the sign of the first-order fields is the same quadratic form),
built on the mesh in every stage.  Not in the reference: the second-order scalar sector,
which reaches the TT field only through the mismatch of the Hessian's diagonal (second
differences) with the square of the first difference.

Fourier conventions: a real field is sum_n 2 Re[c_n exp(i k_n.(x - x0))] over the
hemisphere of nrpic.scalar_field.mode_set (first order), or its numpy transform divided
by the number of cells on the full grid (second order, TT coefficients c^s_q with
X_ij(q) = sum_s eps^s_ij(q) c^s_q, the polarisation tensors of nrpic.sf_tensor).
Tensor components are stored as [3, 3, ...].
"""
import numpy as np

from . import rng
from . import scalar_field as sf
from . import sf_tensor as st

PAIRS = st.PAIRS
# RK4()4[2S] of athenak/src/driver/driver.cpp:160-179
GAM0 = (0.0, 0.121098479554482, -3.843833699660025, 0.546370891121863)
GAM1 = (1.0, 0.721781678111411, 2.121209265338722, 0.198653035682705)
BETA = (1.193743905974738, 0.099279895495783, 1.131678018054042, 0.310665766509336)
DELTA = (1.0, 0.217683334308543, 1.065841341361089, 0.0)
TERMS = ("ricci", "chi", "matter", "extrinsic")


# ------------------------------------------------------------------ symbols, projector
def symbols(n, nroot, length, nghost=4, deriv="stencil"):
    """q (M, 3) and q2 (M, 3) of the wave vectors n (M, 3): D_a -> i q_a (centred first
    difference), Dxx_a -> -q2_a (centred second difference); deriv = "continuum": q = k,
    q2 = k^2."""
    h = length/nroot
    n = np.asarray(n)
    kh = 2.0*np.pi*n.astype(float)/nroot
    if deriv == "stencil":
        # the first difference of the Nyquist wave is zero exactly (sin(pi) is not)
        q = np.where(2*np.abs(n) == nroot, 0.0, sf.d1_symbol(kh, nghost))
        return q/h, sf.d2_symbol(kh, nghost)/(h*h)
    return kh/h, (kh/h)**2


def hessian_symbol(q, q2):
    """M_ab (3, 3, M) with DD_ab -> -M_ab: q_a q_b off the diagonal, q2_a on it (the
    mixed second derivative of the code is the product of two first differences)."""
    m = q.T[:, None, :]*q.T[None, :, :]
    for a in range(3):
        m[a, a] = q2[:, a]
    return m


def grid_vectors(nroot):
    """Integer wave vectors (N^3, 3) of the numpy transform of a mesh field [i, j, k]."""
    m = np.fft.fftfreq(nroot, d=1.0/nroot).astype(np.int64)
    nx, ny, nz = np.meshgrid(m, m, m, indexing="ij")
    return np.stack([nx.ravel(), ny.ravel(), nz.ravel()], axis=1)


def full(c6):
    """[6, ...] (xx, xy, xz, yy, yz, zz) -> [3, 3, ...]."""
    out = np.empty((3, 3) + c6.shape[1:], dtype=c6.dtype)
    for f, (a, b) in enumerate(PAIRS):
        out[a, b] = c6[f]
        out[b, a] = c6[f]
    return out


class Projector:
    """Flat TT projector of a periodic cubic mesh with the polarisation tensors of the
    code (nrpic.sf_tensor.polarisation) built from the first-difference vector
    (projector = "stencil") or from n (continuum)."""

    def __init__(self, nroot, nghost=4, projector="stencil"):
        self.nroot = nroot
        self.nvec = grid_vectors(nroot)
        self.n2 = (self.nvec*self.nvec).sum(axis=1)
        kap = st.wave_vector(self.nvec, nroot, nghost, projector)
        if projector == "stencil":       # exact zero of the first difference at Nyquist
            kap = np.where(2*np.abs(self.nvec) == nroot, 0.0, kap)
        ep, ec = st.polarisation(kap)
        self.ep = np.ascontiguousarray(ep.transpose(1, 2, 0))     # [3, 3, N^3]
        self.ec = np.ascontiguousarray(ec.transpose(1, 2, 0))

    def coefficients(self, t):
        """TT coefficients (2, N^3) (plus, cross) of the real tensor field t [3, 3, N, N,
        N] (or [3, 3, N^3]): c^s_q = eps^s_ij t_ij(q)/2, t(q) = fftn(t)/N^3."""
        n = self.nroot
        c = np.zeros((2, n**3), dtype=complex)
        for f, (a, b) in enumerate(PAIRS):
            x = (np.fft.fftn(t[a, b].reshape(n, n, n))/n**3).ravel()
            w = 0.5 if a == b else 1.0
            c[0] += w*self.ep[a, b]*x
            c[1] += w*self.ec[a, b]*x
        return c

    def tensor_hat(self, c):
        """X_ij(q) [3, 3, N^3] of the TT coefficients c (2, N^3)."""
        return self.ep*c[0] + self.ec*c[1]

    def field(self, c):
        """Real TT tensor field [3, 3, N, N, N] of the coefficients c."""
        n = self.nroot
        xh = self.tensor_hat(c)
        out = np.empty((3, 3, n, n, n))
        for f, (a, b) in enumerate(PAIRS):
            out[a, b] = np.fft.ifftn(xh[a, b].reshape(n, n, n)).real*n**3
            out[b, a] = out[a, b]
        return out

    def shell_power(self, c, length):
        """Per shell |q|^2 <= (N/2 - 1)^2: (n2, count, Delta_tt), Delta_tt = k^3/(2
        pi^2) L^3 <sum_ij |X_ij(q)|^2> with sum_ij |X_ij|^2 = 2 (|c^+|^2 + |c^x|^2): the
        tt of nrpic.sf_tensor.tt_power."""
        nmax = self.nroot//2 - 1
        keep = (self.n2 >= 1) & (self.n2 <= nmax*nmax)
        p = 2.0*(np.abs(c[0])**2 + np.abs(c[1])**2)
        cnt = np.bincount(self.n2[keep], minlength=nmax*nmax + 1).astype(float)
        s = np.bincount(self.n2[keep], weights=p[keep], minlength=nmax*nmax + 1)
        sh = np.nonzero(cnt)[0]
        k = 2.0*np.pi*np.sqrt(sh)/length
        return sh, cnt[sh], k**3/(2.0*np.pi**2)*length**3*s[sh]/cnt[sh]


def compare(c_meas, c_pred, mask):
    """(rho, ratio, d) of measured against predicted TT coefficients over the wave
    vectors of mask: rho = Re sum conj(p) c / sqrt(sum |p|^2 sum |c|^2), ratio = sqrt(sum
    |c|^2/sum |p|^2), d = sqrt(sum |c - p|^2/sum |p|^2)."""
    c, p = c_meas[..., mask], c_pred[..., mask]
    sp, sc = (np.abs(p)**2).sum(), (np.abs(c)**2).sum()
    if sp == 0.0 or sc == 0.0:
        return np.nan, np.nan, np.nan
    return ((np.conj(p)*c).sum().real/np.sqrt(sp*sc), np.sqrt(sc/sp),
            np.sqrt((np.abs(c - p)**2).sum()/sp))


def rk4_step(state, rhs, dt):
    """One step of the low-storage RK4()4[2S] of the driver for a list of arrays (CopyU,
    ExpRKUpdate of the code): returns the new list.  rhs(state) -> list of arrays."""
    u0 = state
    u1 = [np.array(x, copy=True) for x in u0]
    for s in range(4):
        if s > 0:
            for x1, x0 in zip(u1, u0):
                x1 += DELTA[s]*x0
        d = rhs(u0)
        u0 = [GAM0[s]*x0 + GAM1[s]*x1 + BETA[s]*dt*dd for x0, x1, dd in zip(u0, u1, d)]
    return u0


def tt_rhs(x, y, src, chib, kb, q2s):
    """Right-hand side of the second-order TT pair per wave vector: d_t X = -2 Y,
    d_t Y = K_b Y + (chi_b/2) q2s X + src (src the TT coefficients of S2)."""
    return -2.0*y, kb*y + 0.5*chib*q2s*x + src


# ----------------------------------------------------- the quadratic source of d_t At
def _inv3(g):
    """Inverse of the symmetric [3, 3, ...] (the formula of adm::SpatialInv)."""
    det = (g[0, 0]*(g[1, 1]*g[2, 2] - g[1, 2]*g[1, 2])
           - g[0, 1]*(g[0, 1]*g[2, 2] - g[1, 2]*g[0, 2])
           + g[0, 2]*(g[0, 1]*g[1, 2] - g[1, 1]*g[0, 2]))
    u = np.empty_like(g)
    u[0, 0] = (g[1, 1]*g[2, 2] - g[1, 2]*g[1, 2])/det
    u[0, 1] = (g[0, 2]*g[1, 2] - g[0, 1]*g[2, 2])/det
    u[0, 2] = (g[0, 1]*g[1, 2] - g[0, 2]*g[1, 1])/det
    u[1, 1] = (g[0, 0]*g[2, 2] - g[0, 2]*g[0, 2])/det
    u[1, 2] = (g[0, 1]*g[0, 2] - g[0, 0]*g[1, 2])/det
    u[2, 2] = (g[0, 0]*g[1, 1] - g[0, 1]*g[0, 1])/det
    u[1, 0], u[2, 0], u[2, 1] = u[0, 1], u[0, 2], u[1, 2]
    return u


def at_rhs_clone(g, dg, ddg, a, chi, dchi, ddchi, k, dgam, dphi, p=-4.0):
    """Port of the right-hand side of At_ij of athenak/src/z4c/z4c_calcrhs.cpp:402-485,
    529-563, 676-688 for alpha = 1, beta = 0, with the scalar field's stress
    (scalar_field_rhs.cpp:226-238; the part of S_ij proportional to gt_ij cancels in
    the trace-free part and is left out).  Arguments [.., X] over the cells: g[a, b] =
    gt_ab, dg[c, a, b] = D_c gt_ab, ddg[c, d, a, b] = DD_cd gt_ab, a[a, b] = At_ab, chi,
    dchi[a], ddchi[a, b], k = Khat + 2 Theta, dgam[b, a] = D_b Gam^a (the evolved
    Gam), dphi[a] = D_a phi.  Returns d_t At_ab [3, 3, X]."""
    guu = _inv3(g)
    # Gamma_ddd(c, a, b) = (D_a g_bc + D_b g_ac - D_c g_ab)/2
    gddd = 0.5*(np.einsum("abcX->cabX", dg) + np.einsum("bacX->cabX", dg) - dg)
    gudd = np.einsum("cdX,dabX->cabX", guu, gddd)
    gu = np.einsum("bcX,abcX->aX", guu, gudd)
    r = 0.5*(np.einsum("caX,bcX->abX", g, dgam) + np.einsum("cbX,acX->abX", g, dgam)
             + np.einsum("cX,abcX->abX", gu, gddd) + np.einsum("cX,bacX->abX", gu, gddd))
    r -= 0.5*np.einsum("cdX,cdabX->abX", guu, ddg)
    t1 = np.einsum("cdX,ecaX->edaX", guu, gudd)          # g^cd Gamma^e_ca
    r += np.einsum("edaX,bedX->abX", t1, gddd) + np.einsum("edbX,aedX->abX", t1, gddd)
    t2 = np.einsum("cdX,eadX->eacX", guu, gudd)          # g^cd Gamma^e_ad
    r += np.einsum("eacX,ecbX->abX", t2, gddd)
    dph = dchi/(chi*p)
    ddph = ddchi/(chi*p) - p*dph[:, None]*dph[None, :] - np.einsum("cabX,cX->abX", gudd,
                                                                    dph)
    tr = np.einsum("cdX,cdX->X", guu, ddph + 2.0*dph[:, None]*dph[None, :])
    rphi = 4.0*dph[:, None]*dph[None, :] - 2.0*ddph - 2.0*g*tr
    oopsi4 = chi**(-4.0/p)
    rs = oopsi4*np.einsum("abX,abX->X", guu, r + rphi)
    aa = np.einsum("cdX,acX,dbX->abX", guu, a, a)
    out = oopsi4*(r + rphi) - g*rs/3.0 + k*a - 2.0*aa
    sdd = dphi[:, None]*dphi[None, :]
    s = oopsi4*np.einsum("abX,abX->X", guu, sdd)
    out -= 8.0*np.pi*(oopsi4*sdd - s*g/3.0)
    return out


def clone_source(fl, chib, kb):
    """The quadratic source from the port: the even part of at_rhs_clone under a flip of
    the sign of the first-order fields fl (dict of mesh_fields) about the background
    (chi_b, K_b), which is the part of second order plus fourth order."""
    eye = np.eye(3)[:, :, None]
    out = 0.0
    for sg in (1.0, -1.0):
        out = out + 0.5*at_rhs_clone(eye + sg*fl["g"], sg*fl["dg"], sg*fl["ddg"],
                                     sg*fl["a"], chib*(1.0 + sg*fl["u"]),
                                     sg*chib*fl["du"], sg*chib*fl["ddu"],
                                     kb + sg*fl["kap"], sg*fl["dG"], sg*fl["df"])
    return out


def quadratic_source(fl, chib, terms=TERMS):
    """S2_ij [3, 3, X] of tt_second_order.md (2.8), modulo delta_ij, from the first-order
    mesh fields fl (dict): g, dg[c, a, b], ddg[c, d, a, b], a, u, du[a], ddu[a, b], kap,
    dG[b, a] = D_b G_a, df[a].  terms: any of "ricci" (conformal Ricci tensor), "chi"
    (conformal factor and trace removal), "matter" (-8 pi D f D f), "extrinsic" (kap a -
    2 a a)."""
    g, dg, ddg, dgam = fl["g"], fl["dg"], fl["ddg"], fl["dG"]
    out = np.zeros_like(g)
    # Gam[c, i, j] = (D_i g_cj + D_j g_ci - D_c g_ij)/2
    gam = 0.5*(np.einsum("icjX->cijX", dg) + np.einsum("jciX->cijX", dg) - dg)
    if "ricci" in terms:
        out += 0.5*np.einsum("cdX,cdijX->ijX", g, ddg)
        out += 0.5*(np.einsum("ciX,jcX->ijX", g, dgam) + np.einsum("cjX,icX->ijX", g, dgam))
        out += 0.5*np.einsum("dX,dijX->ijX", np.einsum("aadX->dX", dg), dg)
        out += (np.einsum("eciX,jecX->ijX", gam, gam) + np.einsum("ecjX,iecX->ijX", gam, gam)
                + np.einsum("eicX,ecjX->ijX", gam, gam))
    if "chi" in terms:
        u, du = fl["u"], fl["du"]
        lapu = np.einsum("aaX->X", fl["ddu"])
        divg = np.einsum("aaX->X", dgam)
        lapg = np.einsum("ccijX->ijX", ddg)
        out += -0.25*du[:, None]*du[None, :] - 0.5*np.einsum("cijX,cX->ijX", gam, du)
        out += -g*lapu/6.0 - g*divg/3.0
        out += u*(-0.5*lapg + 0.5*(dgam + dgam.transpose(1, 0, 2)))
    if "matter" in terms:
        out += -8.0*np.pi*fl["df"][:, None]*fl["df"][None, :]
    out *= chib
    if "extrinsic" in terms:
        out += fl["kap"]*fl["a"] - 2.0*np.einsum("ikX,kjX->ijX", fl["a"], fl["a"])
    return out


# --------------------------------------------------------------------------- the deck
def read_deck(path, overrides=()):
    """<block> key = value of an athinput file as a dict {(block, key): string}, with
    command-line overrides "block/key=value"."""
    out, block = {}, None
    with open(path) as fp:
        for line in fp:
            line = line.split("#")[0].strip()
            if not line:
                continue
            if line.startswith("<"):
                block = line.strip("<>").strip()
            elif "=" in line:
                k, v = line.split("=", 1)
                out[(block, k.strip())] = v.strip()
    for o in overrides:
        bk, v = o.split("=", 1)
        b, k = bk.split("/", 1)
        out[(b, k)] = v
    return out


def model_from_deck(deck, mode_file=None, tensor_mode_file=None):
    """Keyword arguments of Reference from a deck dict of read_deck (a stochastic deck of
    problems/scalar with one field; with <scalar_field> noise_tensor = true the tensor
    sector of the first order is included)."""
    d = lambda b, k, default=None: deck.get((b, k), default)
    kind = d("scalar_field", "potential")
    par = {}
    for key, name in (("mass", "mass"), ("lambda", "lam"), ("vev", "vev"), ("v0", "v0"),
                      ("mu", "mu"), ("v_offset", "v_offset")):
        if d("scalar_field", key) is not None:
            par[name] = float(d("scalar_field", key))
    if int(d("scalar_field", "noise_level", "0")) != 0:
        raise ValueError("the reference is that of noise_level = 0")
    for k in ("lapse_oplog", "lapse_harmonic", "shift_Gamma", "damp_kappa1", "damp_kappa2",
              "diss"):
        if float(d("z4c", k, "0")) != 0.0:
            raise ValueError(f"<z4c> {k} must be zero (geodesic slicing, zero shift, no "
                             "damping, no dissipation)")
    # everything else the reference does not model is refused
    for b, k, allowed in (("scalar_field", "noise", ("mukhanov_sasaki",)),
                          ("scalar_field", "noise_mode_eq", (None, "shells")),
                          ("scalar_field", "noise_background_eq", (None, "constraint")),
                          ("scalar_field", "nfields", (None, "1")),
                          ("scalar_field", "noise_draws", (None, "pair", "independent",
                                                           "equal")),
                          ("scalar_field", "noise_kick_pi", (None, "true")),
                          ("scalar_field", "noise_kick_k", (None, "true")),
                          ("scalar_field", "noise_kick_a", (None, "true")),
                          ("scalar_field", "couple", (None, "true")),
                          ("problem", "id", ("stochastic",)),
                          ("problem", "slice_k2", (None, "stencil")),
                          ("problem", "slice_delta_pi", (None, "corrected"))):
        if d(b, k) not in allowed:
            raise ValueError(f"<{b}> {k} = {d(b, k)}: not a case of the reference")
    if float(d("scalar_field", "diss", "0")) != 0.0:
        raise ValueError("<scalar_field> diss must be zero")
    mf = mode_file or d("scalar_field", "noise_mode_file")
    rows = np.atleast_2d(np.loadtxt(mf))
    tensor = None
    if d("scalar_field", "noise_tensor", "false") == "true" \
            and float(d("scalar_field", "noise_tensor_scale", "1.0")) != 0.0:
        if d("scalar_field", "noise_tensor_mode_eq", "shells") != "shells":
            raise ValueError("the reference has the tensor mode functions per shell "
                             "(noise_tensor_mode_eq = shells)")
        tr = np.atleast_2d(np.loadtxt(tensor_mode_file
                                      or d("scalar_field", "noise_tensor_mode_file")))
        tensor = dict(n2=tr[:, 0].astype(int), h=tr[:, 1] + 1j*tr[:, 2],
                      dh=tr[:, 3] + 1j*tr[:, 4],
                      scale=float(d("scalar_field", "noise_tensor_scale", "1.0")),
                      kick=d("scalar_field", "noise_kick_tensor", "true") == "true")
    return dict(tensor=tensor, potential=(kind, par), phi0=float(d("problem", "phi0")),
                pi0=float(d("problem", "pi0")), mode_n2=rows[:, 0].astype(int),
                mode_r=rows[:, 1] + 1j*rows[:, 2], mode_dr=rows[:, 3] + 1j*rows[:, 4],
                seed=int(d("job", "rng_seed")), nmax2=int(d("scalar_field", "noise_nmax2")),
                nroot=int(d("mesh", "nx1")),
                length=float(d("mesh", "x1max")) - float(d("mesh", "x1min")),
                sigma=float(d("scalar_field", "noise_sigma", "1.0")),
                sharpness=float(d("scalar_field", "noise_sharpness", "5.0")),
                mode_scale=float(d("scalar_field", "noise_mode_scale", "1.0")),
                cfl=float(d("time", "cfl_number")), nghost=int(d("mesh", "nghost")),
                pi_sign=float(d("scalar_field", "noise_pi_sign", "1.0")),
                projector=d("scalar_field", "noise_projector", "stencil"),
                slice_window=d("problem", "slice_window", "true") == "true",
                draws=d("scalar_field", "noise_draws", "pair"))


# ---------------------------------------------------------------------- the reference
class Reference:
    """First-order fields of one realisation and the second-order TT field they source.

    state: [bg (phi_b, Pi_b, ln a), R, dR (per shell), sc (5, M) = (f, P1, u, Khat1,
    Theta1), g (3, 3, M), a (3, 3, M), G (3, M), X (channels, 2, N^3), Y (the same), and
    last the tensor mode functions h, dh per shell (zero without tensor sources)].
    tensor: None, or dict(n2, h, dh, scale, kick) of the tensor mode file: then the
    first-order tensor field of the realisation (slice and kicks) is part of g and a.
    split = True: one channel per term of the source (snapshot: Xch, Ych per term).
    """

    def __init__(self, potential, phi0, pi0, mode_n2, mode_r, mode_dr, seed, nmax2, nroot,
                 length, sigma=1.0, sharpness=5.0, mode_scale=1.0, cfl=0.25, nghost=4,
                 pi_sign=1.0, projector="stencil", slice_window=True, deriv="stencil",
                 source="formula", terms=TERMS, split=False, second_order=True, dt=None,
                 chunk=24, tensor=None, draws="pair"):
        kind, par = potential
        self.v, self.dv = sf.potential(kind, **par)
        self.d2v = sf.potential_d2(kind, **par)
        self.nroot, self.length, self.sigma, self.sharp = nroot, length, sigma, sharpness
        self.pi_sign, self.source, self.terms = pi_sign, source, tuple(terms)
        self.second_order, self.chunk = second_order, chunk
        # channels of the second-order pair: one, or one per term (the equation is linear
        # in the source, so the response to any subset of terms is a sum of channels)
        self.channels = [(t,) for t in self.terms] if split else [self.terms]
        if source == "clone":
            self.channels = [TERMS]
        self.dt = cfl*length/nroot if dt is None else dt
        self.n, n2 = sf.mode_set(nmax2)
        self.shell_n2 = np.unique(n2)
        self.shell = np.searchsorted(self.shell_n2, n2)
        row = {int(a): i for i, a in enumerate(mode_n2)}
        idx = np.array([row[int(s)] for s in self.shell_n2])
        self.r0 = np.asarray(mode_r)[idx]*mode_scale
        self.dr0 = np.asarray(mode_dr)[idx]*mode_scale
        self.alpha = sf.mode_alpha(seed, 0, 0, self.n)
        # <scalar_field> noise_draws (scalar_field_draws.cpp): the coefficient of a mode
        # is Re(X) A + i Im(X) B for a shell factor X; pair and equal: B = A, X A
        if draws not in ("pair", "independent", "equal"):
            raise ValueError("draws must be pair, independent or equal")
        self.draws = draws
        self.alpha2 = (sf.mode_alpha(seed, rng.stochastic_second_draw(0), 0, self.n)
                       if draws == "independent" else self.alpha)
        self.kshell = 2.0*np.pi*np.sqrt(self.shell_n2)/length
        self.norm = length**-1.5
        # symbols of the kick set
        self.q, self.q2 = symbols(self.n, nroot, length, nghost, deriv)
        self.q2s = self.q2.sum(axis=1)
        self.mh = hessian_symbol(self.q, self.q2)
        kap = st.wave_vector(self.n, nroot, nghost, projector)
        k2 = (kap*kap).sum(axis=1)
        self.kick = (np.eye(3)[:, :, None]/3.0
                     - kap.T[:, None, :]*kap.T[None, :, :]/k2)        # [3, 3, M]
        self.ep_m, self.ec_m = st.polarisation(st.wave_vector(self.n, nroot, nghost,
                                                              "stencil"))
        # tensor sector of the first order (scalar_field_noise_tensor.cpp): mode functions
        # per shell, polarisation factor sum_s eps^s_ij beta^s_n per mode [3, 3, M]
        self.tensor = tensor
        self.h0 = np.zeros(self.shell_n2.size, dtype=complex)
        self.dh0 = np.zeros(self.shell_n2.size, dtype=complex)
        self.tpol = None
        self.tpol2 = None
        if tensor is not None:
            trow = {int(a): i for i, a in enumerate(tensor["n2"])}
            tidx = np.array([trow[int(x)] for x in self.shell_n2])
            self.h0 = np.asarray(tensor["h"])[tidx]*tensor["scale"]
            self.dh0 = np.asarray(tensor["dh"])[tidx]*tensor["scale"]
            ep, ec = st.polarisation(kap)
            bp, bc = st.amplitudes(seed, self.n)
            self.tpol = (ep*bp[:, None, None] + ec*bc[:, None, None]).transpose(1, 2, 0)
            self.tpol2 = self.tpol
            if draws == "independent":
                bp, bc = st.amplitudes(seed, self.n, second=True)
                self.tpol2 = (ep*bp[:, None, None]
                              + ec*bc[:, None, None]).transpose(1, 2, 0)
        # placement of the modes in the transform of the mesh
        nn = nroot
        self.ph = np.exp(1j*np.pi*self.n.sum(axis=1)/nn)
        self.ipos = tuple((self.n[:, d] % nn) for d in range(3))
        self.ineg = tuple(((-self.n[:, d]) % nn) for d in range(3))
        # second order: all wave vectors of the mesh
        if second_order:
            self.proj = Projector(nroot, nghost, "stencil")
            _, q2g = symbols(self.proj.nvec, nroot, length, nghost, deriv)
            self.q2s_grid = q2g.sum(axis=1)
        self.state = self.initial(phi0, pi0, slice_window)
        self.time, self.cycle = 0.0, 0

    # ---- the two draws of a mode
    def _amp(self, x):
        """Coefficient per mode of the shell factor x (per mode already): x A, or with
        two draws Re(x) A + i Im(x) B."""
        if self.draws == "pair":
            return x*self.alpha
        return x.real*self.alpha + 1j*x.imag*self.alpha2

    def _tamp(self, x):
        """The same for the tensor sector, [3, 3, M]: x sum_s eps^s A^s, or
        Re(x) sum_s eps^s A^s + i Im(x) sum_s eps^s B^s."""
        if self.draws == "pair":
            return x*self.tpol
        return x.real*self.tpol + 1j*x.imag*self.tpol2

    # ---- lockstep background and shell factors
    def background(self, bg, r, dr):
        phib, pib, lna = bg
        v, dv = self.v(phib), self.dv(phib)
        hub = np.sqrt((8.0*np.pi/3.0)*(0.5*pib*pib + v))
        e1 = 4.0*np.pi*pib*pib/(hub*hub)
        e2 = 6.0 + 2.0*dv/(hub*pib) - 2.0*e1
        a = np.exp(lna)
        x = self.sharp*np.log(self.sigma*a*hub/self.kshell)
        sech2 = 1.0/np.cosh(x)**2
        dl, d2l = hub*(1.0 - e1), hub*hub*e1*(e2 - 1.0 + e1)
        w = 0.5*(1.0 + np.tanh(x))
        w1 = 0.5*self.sharp*sech2*dl
        w2 = 0.5*sech2*(self.sharp*d2l - 2.0*self.sharp**2*np.tanh(x)*dl*dl)
        fric = (3.0 - e2)*hub
        src = self.norm*(r*w2 + (2.0*dr + fric*r)*w1)
        return dict(phib=phib, pib=pib, a=a, H=hub, eps1=e1, eps2=e2, dv=dv,
                    d2v=self.d2v(phib), W=w, W1=w1, W2=w2, fric=fric, src=src,
                    chib=1.0/(a*a), Kb=-3.0*hub)

    def initial(self, phi0, pi0, windowed=True):
        bg = np.array([phi0, pi0, 0.0])
        b = self.background(bg, self.r0, self.dr0)
        w, w1 = (b["W"], b["W1"]) if windowed else (1.0, 0.0)
        ash = self.norm*w*self.r0
        bsh = self.norm*(w1*self.r0 + w*self.dr0)
        am, bm = self._amp(ash[self.shell]), self._amp(bsh[self.shell])
        psi = -b["eps1"]*b["H"]*b["a"]**2*bm/self.q2s
        amp = am - psi
        m = self.n.shape[0]
        sc = np.zeros((5, m), dtype=complex)
        sc[0] = (b["pib"]/b["H"])*amp
        sc[1] = (b["pib"]/b["H"])*bm - b["pib"]*(b["eps1"] + 0.5*b["eps2"])*amp
        sc[2] = 2.0*psi
        sc[3] = 3.0*b["eps1"]*b["H"]*amp
        z33 = np.zeros((3, 3, m), dtype=complex)
        g0, a0 = z33.copy(), z33.copy()
        if self.tpol is not None:      # tensor part of the slice (NoiseTensorSlice)
            g0 = self._tamp((self.norm*w*self.h0)[self.shell])
            a0 = -0.5*self._tamp((self.norm*(w1*self.h0 + w*self.dh0))[self.shell])
        st8 = [bg, self.r0.copy(), self.dr0.copy(), sc, g0, a0,
               np.zeros((3, m), dtype=complex)]
        if self.second_order:
            nn3 = self.nroot**3
            nch = len(self.channels)
            st8 += [np.zeros((nch, 2, nn3), dtype=complex),
                    np.zeros((nch, 2, nn3), dtype=complex)]
        # the tensor lockstep data are the last two entries of the state
        st8 += [self.h0.copy(), self.dh0.copy()]
        return st8

    # ---- mesh fields of the first order
    def _synth(self, coef):
        """Real mesh fields [nf, N^3] of the coefficient rows coef (nf, M)."""
        nn = self.nroot
        out = np.empty((coef.shape[0], nn**3))
        for s in range(0, coef.shape[0], self.chunk):
            c = coef[s:s+self.chunk]*self.ph
            f = np.zeros((c.shape[0], nn, nn, nn), dtype=complex)
            f[(slice(None),) + self.ipos] = c
            f[(slice(None),) + self.ineg] = np.conj(c)
            out[s:s+self.chunk] = (np.fft.ifftn(f, axes=(1, 2, 3)).real*nn**3
                                   ).reshape(c.shape[0], -1)
        return out

    def mesh_fields(self, state=None):
        """The first-order fields of the source on the mesh, dict of [.., N^3]: g, dg[c,
        a, b], ddg[c, d, a, b], a, u, du, ddu, kap, dG[b, a], df, and f."""
        sc, g, a, gg = (state or self.state)[3:7]
        iq = 1j*self.q.T                                       # [3, M]
        g6 = np.stack([g[p] for p in PAIRS])
        a6 = np.stack([a[p] for p in PAIRS])
        mh6 = np.stack([self.mh[p] for p in PAIRS])
        rows = [g6, a6,
                (iq[:, None, :]*g6[None]).reshape(18, -1),
                (-mh6[:, None, :]*g6[None]).reshape(36, -1),
                sc[2:3], iq*sc[2], -mh6*sc[2], (sc[3] + 2.0*sc[4])[None],
                (iq[:, None, :]*gg[None]).reshape(9, -1), iq*sc[0], sc[0:1]]
        f = self._synth(np.concatenate(rows))
        x = f.shape[1]
        o = dict(g=full(f[0:6]), a=full(f[6:12]))
        o["dg"] = np.stack([full(f[12+6*c:18+6*c]) for c in range(3)])
        dd = f[30:66].reshape(6, 6, x)
        ddg = np.empty((3, 3, 3, 3, x))
        for p, (c, d) in enumerate(PAIRS):
            ddg[c, d] = full(dd[p])
            ddg[d, c] = ddg[c, d]
        o["ddg"] = ddg
        o["u"], o["du"], o["ddu"] = f[66], f[67:70], full(f[70:76])
        o["kap"] = f[76]
        o["dG"] = f[77:86].reshape(3, 3, x)
        o["df"], o["f"] = f[86:89], f[89]
        return o

    # ---- right-hand sides
    def rhs(self, state):
        bg, r, dr, sc, g, a, gg = state[:7]
        b = self.background(bg, r, dr)
        hub, pib, chib, kb, e1 = b["H"], b["pib"], b["chib"], b["Kb"], b["eps1"]
        dbg = np.array([pib, -3.0*hub*pib - b["dv"], hub])
        ddr = -b["fric"]*dr - (self.kshell/b["a"])**2*r
        inn = self._amp(b["src"][self.shell])
        f, p1, u, kh, th = sc
        kap = kh + 2.0*th
        q, q2s = self.q.T, self.q2s
        dsc = np.empty_like(sc)
        dsc[0] = p1
        dsc[1] = (-chib*q2s*f + kb*p1 + kap*pib - b["d2v"]*f
                  + self.pi_sign*(pib/hub)*inn)
        dsc[2] = (2.0/3.0)*kap
        dsc[3] = ((2.0/3.0)*kb*kap + 16.0*np.pi*pib*p1 - 8.0*np.pi*b["dv"]*f - e1*inn)
        dric = chib*(1j*(q*gg).sum(axis=0) - 2.0*q2s*u)
        dsc[4] = 0.5*(dric + (4.0/3.0)*kb*kap - 16.0*np.pi*(pib*p1 + b["dv"]*f))
        m1 = (0.5*q2s*g + 0.5j*(q[:, None]*gg[None, :] + q[None, :]*gg[:, None])
              - 0.5*self.mh*u)
        tr = m1[0, 0] + m1[1, 1] + m1[2, 2]
        da = chib*(m1 - np.eye(3)[:, :, None]*tr/3.0) + kb*a + e1*inn*self.kick
        ht, dht = state[-2], state[-1]
        if self.tpol is not None and self.tensor["kick"]:
            # d_t At_ij += -(1/2) T^h_ij, S_h = h W'' + (2 h' + 3 H h) W'
            s_h = self.norm*(ht*b["W2"] + (2.0*dht + 3.0*hub*ht)*b["W1"])
            da = da - 0.5*self._tamp(s_h[self.shell])
        ddht = -3.0*hub*dht - (self.kshell/b["a"])**2*ht
        dgg = 1j*q*(-(4.0/3.0)*kh - (2.0/3.0)*th + 16.0*np.pi*pib*f)
        out = [dbg, dr, ddr, dsc, -2.0*a, da, dgg]
        if self.second_order:
            fl = self.mesh_fields(state)
            src = np.zeros_like(state[7])
            for c, ch in enumerate(self.channels):
                if self.source == "clone":
                    src[c] = self.proj.coefficients(clone_source(fl, chib, kb))
                elif ch:
                    src[c] = self.proj.coefficients(quadratic_source(fl, chib, ch))
            out += list(tt_rhs(state[7], state[8], src, chib, kb, self.q2s_grid))
        out += [dht, ddht]
        return out

    def step(self):
        """One step of the low-storage RK4 of the driver (CopyU, ExpRKUpdate)."""
        self.state = rk4_step(self.state, self.rhs, self.dt)
        self.cycle += 1
        self.time = self.cycle*self.dt

    def snapshot(self):
        s = self.state
        b = self.background(s[0], s[1], s[2])
        out = dict(time=self.time, cycle=self.cycle, a=b["a"], H=b["H"], eps1=b["eps1"],
                   eps2=b["eps2"], phib=b["phib"], pib=b["pib"], sc=s[3].copy(),
                   g=s[4].copy(), at=s[5].copy(), G=s[6].copy())
        if self.second_order:
            out["X"], out["Y"] = s[7].sum(axis=0), s[8].sum(axis=0)
            if len(self.channels) > 1:
                out["Xch"] = {ch[0]: s[7][c].copy() for c, ch in enumerate(self.channels)}
                out["Ych"] = {ch[0]: s[8][c].copy() for c, ch in enumerate(self.channels)}
        return out

    def run(self, cycles):
        """Snapshots at the cycle numbers given (increasing)."""
        out = []
        for c in cycles:
            while self.cycle < c:
                self.step()
            out.append(self.snapshot())
        return out

    def leak(self, snap):
        """TT coefficients (2, M) of the first-order metric of a snapshot on the kick
        set (convention of nrpic.sf_tensor.tt_modes): the first-order leak."""
        g = snap["g"]
        cp = 0.5*np.einsum("mab,abm->m", self.ep_m, g)
        cc = 0.5*np.einsum("mab,abm->m", self.ec_m, g)
        return np.stack([cp, cc])


# ------------------------------------------------------------------ reader of a pair
def read_pair(dump_plus, dump_minus):
    """Even and odd parts of the fields of two dumps of a sign pair (noise_mode_scale =
    +s, -s; nrpic.scalar_field.read_dump): (time, even, odd), dicts of [i, j, k]."""
    dp, dm = sf.read_dump(dump_plus), sf.read_dump(dump_minus)
    if dp["time"] != dm["time"] or dp["cycle"] != dm["cycle"]:
        raise ValueError("the two dumps are not of the same time")
    ev = {k: 0.5*(dp["fields"][k] + dm["fields"][k]) for k in dp["fields"]}
    od = {k: 0.5*(dp["fields"][k] - dm["fields"][k]) for k in dp["fields"]}
    return dp["time"], ev, od


def tensor_of(fields, prefix="g", demean=True):
    """[3, 3, N, N, N] of the six components <prefix>xx .. <prefix>zz of a field dict,
    the box mean of every component removed (rounding of the transform)."""
    c6 = np.stack([fields[prefix + s] for s in ("xx", "xy", "xz", "yy", "yz", "zz")])
    if demean:
        c6 = c6 - c6.mean(axis=(1, 2, 3), keepdims=True)
    return full(c6)


def pair_tt(dump_plus, dump_minus, proj):
    """The reader of a sign pair: time and the TT coefficients (2, N^3) of the even and
    odd parts of gt_ij and of At_ij, with the even and odd field dicts."""
    t, ev, od = read_pair(dump_plus, dump_minus)
    return dict(time=t, even=ev, odd=od,
                g_even=proj.coefficients(tensor_of(ev, "g")),
                g_odd=proj.coefficients(tensor_of(od, "g")),
                a_even=proj.coefficients(tensor_of(ev, "A")),
                a_odd=proj.coefficients(tensor_of(od, "A")))


# -------------------------------------------------------------------- the gauge map
def poisson_terms(g1, a1, u1, a, hub, length, nghost=4, deriv="stencil", form="G1"):
    """What the map to the Poisson gauge adds to X(code) = TT[g2] (tt_second_order.md
    section 5; equation (9.1) of kick_second_order.md in the form (G.1) of the knowledge
    base's check, or with form = "91" as (9.1) with its item 1).

    g1, a1: first-order parts [3, 3, N, N, N] of gt_ij - delta_ij and At_ij (the odd
    parts of a sign pair, or the reference's fields); u1 = chi1/chi_b [N, N, N]; a, hub:
    scale factor and Hubble rate.  Returns the TT coefficients (2, N^3) of the groups:
    'log' (-(1/2) g g of the matrix logarithm, or -u g of item 1), 'ss' (scalar x
    scalar), 'st' (scalar x tensor), 'tt' (tensor x tensor) and 'total':
    X(Poisson) = TT[g2] + total.  Every derivative has the symbol of the first
    difference (or k with deriv = "continuum"), as the projector.

    The Poisson-gauge field on the mesh is DEFINED by form = "G1" with deriv =
    "stencil" (tt_second_order.md section 5).  The two forms are the same expression
    only where the product rule holds (continuum symbols: equal to rounding); with
    the symbols of the first difference they differ by its truncation, and that
    difference is the lattice uncertainty of a Poisson-gauge number: for plane waves
    |n| ~ 2 to 3 it is 9.8e-2, 1.3e-4, 2.0e-6 of the total at N = 16, 32, 64, and on
    32-cell dumps up to 1.7e-4 of X on |n|^2 <= 16 and up to 6.3e-3 of X on
    16 < |n|^2 <= 64 (Track E's check tt2/check/CHECK.md section 5, runs
    E-20261202-143406-d7e1991 and E-20261202-145427-a5fbc69)."""
    nn = g1.shape[-1]
    proj = Projector(nn, nghost, "stencil" if deriv == "stencil" else "continuum")
    q, _ = symbols(proj.nvec, nn, length, nghost, deriv)
    q = q.T
    qq = (q*q).sum(axis=0)
    ok = qq > 1e-12*qq.max()
    iqq = np.where(ok, 1.0/np.where(ok, qq, 1.0), 0.0)
    hat = lambda x: (np.fft.fftn(x.reshape(nn, nn, nn))/nn**3).ravel()
    real = lambda xh: np.fft.ifftn(xh.reshape(nn, nn, nn)).real.ravel()*nn**3
    gh = np.stack([hat(g1[p]) for p in PAIRS])
    ah = np.stack([hat(a1[p]) for p in PAIRS])
    w = np.array([1.0 if p[0] == p[1] else 2.0 for p in PAIRS])
    qqp = np.stack([q[p[0]]*q[p[1]] for p in PAIRS])
    eh = -0.75*(w[:, None]*qqp*gh).sum(axis=0)*iqq*iqq
    edh = 1.5*(w[:, None]*qqp*ah).sum(axis=0)*iqq*iqq
    uh = hat(u1)
    psi = real(0.5*uh - qq*eh/3.0)
    de = np.stack([real(1j*q[c]*eh) for c in range(3)])
    ded = np.stack([real(1j*q[c]*edh) for c in range(3)])
    dde = full(np.stack([real(-qqp[p]*eh) for p in range(6)]))
    edot = real(edh)
    ch = proj.coefficients(g1)
    cdh = -2.0*proj.coefficients(a1)
    h = proj.field(ch).reshape(3, 3, -1)
    hd = proj.field(cdh).reshape(3, 3, -1)
    hh = proj.tensor_hat(ch)
    dh = np.stack([full(np.stack([real(1j*q[c]*hh[p]) for p in PAIRS]))
                   for c in range(3)])                      # dh[c, i, j]
    gr, ur = g1.reshape(3, 3, -1), u1.ravel()
    out = {}
    if form == "G1":
        out["log"] = proj.coefficients(-0.5*np.einsum("ikX,kjX->ijX", gr, gr))
        out["ss"] = proj.coefficients(a*a*ded[:, None]*ded[None, :]
                                      + np.einsum("ikX,jkX->ijX", dde, dde))
        out["st"] = proj.coefficients(-2.0*psi*h - edot*a*a*(2.0*hub*h + hd)
                                      - np.einsum("kX,kijX->ijX", de, dh))
        out["tt"] = 0.5*proj.coefficients(np.einsum("ikX,kjX->ijX", h, h))
    else:
        dpsi = np.stack([real(1j*q[c]*hat(psi)) for c in range(3)])
        out["log"] = proj.coefficients(-ur*gr)
        out["ss"] = proj.coefficients(
            a*a*ded[:, None]*ded[None, :]
            - 2.0*(dpsi[:, None]*de[None, :] + de[:, None]*dpsi[None, :])
            - np.einsum("ikX,jkX->ijX", dde, dde))
        out["st"] = proj.coefficients(
            -edot*a*a*(2.0*hub*h + hd) - np.einsum("kX,kijX->ijX", de, dh)
            - (np.einsum("kiX,jkX->ijX", h, dde) + np.einsum("kjX,ikX->ijX", h, dde)))
        out["tt"] = np.zeros_like(out["log"])
    out["total"] = out["log"] + out["ss"] + out["st"] + out["tt"]
    return out


# ------------------------------------------------------------ closed forms for tests
def de_sitter_response(qk, hub, t, s0=1.0):
    """Closed form of X'' + 3 H X' + (q/a)^2 X = s0/a^2 on de Sitter space (a = exp(H
    t)) with X = X' = 0 at t = 0: X = (s0/q^2) [1 + (cos(q eta0) u2(eta) - sin(q eta0)
    u1(eta))/(q eta0)], eta = -1/(a H), u1 = cos(q eta) + q eta sin(q eta), u2 = sin(q
    eta) - q eta cos(q eta).  Outside the horizon X freezes."""
    eta0 = -1.0/hub
    eta = -np.exp(-hub*np.asarray(t, dtype=float))/hub
    u1 = np.cos(qk*eta) + qk*eta*np.sin(qk*eta)
    u2 = np.sin(qk*eta) - qk*eta*np.cos(qk*eta)
    return (s0/qk**2)*(1.0 + (np.cos(qk*eta0)*u2 - np.sin(qk*eta0)*u1)/(qk*eta0))
