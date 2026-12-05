"""Tensor (graviton) sector of the stochastic-inflation set-up: reference solutions, the
twin of the lattice conventions of athenak/src/scalar_field/scalar_field_noise_tensor.cpp
and the transverse-traceless extraction from dumps of a periodic box.

Nothing here is a simulation code: mode functions per wave number from ordinary
differential equations, the polarisation tensors and amplitudes the code must use, and
Fourier analysis of its output.

Conventions (tracks/core/JOURNAL-noise-tensor.md, entry 1; interface tracks/core/
interfaces/noise_tensor.md): gamma_ij = a^2 (delta_ij + h_ij),
    h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_s eps^s_ij(n) h_n beta^s_n e^(i k.(x-x0)) ],
eps^s:eps^s' = 2 delta^ss', beta^s_n = (z1 + i z2)/sqrt(2) from the mode-keyed streams
DOF_TENSOR_PLUS = 1 and DOF_TENSOR_CROSS = 2 of nrpic.rng (the scalar amplitudes are
degree of freedom 0).  Each polarisation is sqrt(2)/Mpl times a canonical massless field,
so h_k = sqrt(2) v_k/(a Mpl), v -> exp(-i k eta)/sqrt(2k), and the power per logarithmic
wave-number interval of h_ij h_ij is P_t = (2 k^3/pi^2) |h_k|^2 -> 2 H^2/(pi^2 Mpl^2).
Units as nrpic.sf_inflation: "Planck" (Mpl = 1) and "code" (G = 1, time unit 1/H*);
h_k(code) = h_k H*^(3/2), dh/dtau(code) = (dh/dN)(H/H*) H*^(3/2).
"""
import numpy as np

from . import rng
from . import scalar_field as sf
from . import sf_inflation as inf

DOF_TENSOR_PLUS = rng.STOCHASTIC_DOF_TENSOR_PLUS
DOF_TENSOR_CROSS = rng.STOCHASTIC_DOF_TENSOR_CROSS
PAIRS = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))    # xx, xy, xz, yy, yz, zz


# ---------------------------------------------------------------------- mode functions
def bunch_davies(bg, k, n_i):
    """h_k and dh_k/dN at e-fold n_i for the comoving wave number k (Planck units, a* =
    1): h = sqrt(2) v/a with the Bunch-Davies form of nrpic.sf_inflation.bunch_davies,
    v = exp(-i k eta)(1 - i/(k eta))/sqrt(2k), eta = -1/((1 - eps1) a H)."""
    st = bg.state(n_i)
    a = np.exp(n_i - bg.n_star)
    ah = a*st["H"]
    eta = -1.0/((1.0 - st["eps1"])*ah)
    ph = np.exp(-1j*k*eta)/np.sqrt(2.0*k)
    v = ph*(1.0 - 1j/(k*eta))
    dv = -1j*k*v + ph*1j/(k*eta*eta)
    s2 = np.sqrt(2.0)
    return s2*v/a, s2*(dv/(a*ah) - v/a)


def mode_functions(bg, k, n_out, kstart=200.0, rtol=1e-11, atol=1e-30):
    """h_k and dh_k/dN at the e-folds n_out (increasing) from h_NN + (3 - eps1) h_N +
    (k/aH)^2 h = 0, started from Bunch-Davies data at the later of N = 0 and the e-fold
    where k/(aH) = kstart.  Returns complex arrays (len(n_out), len(k)), Planck units."""
    from scipy.integrate import solve_ivp
    from scipy.optimize import brentq
    k = np.atleast_1d(np.asarray(k, dtype=float))
    n_out = np.atleast_1d(np.asarray(n_out, dtype=float))
    h = np.empty((n_out.size, k.size), dtype=complex)
    d = np.empty_like(h)
    for i, kk in enumerate(k):
        n_i = 0.0
        if kstart is not None and kk/bg.a_h(0.0) > kstart:
            n_i = brentq(lambda n: kk/bg.a_h(n) - kstart, 0.0, n_out[0])
        h0, d0 = bunch_davies(bg, kk, n_i)

        def rhs(n, y, kk=kk):
            st = bg.state(n)
            kah2 = (kk/(np.exp(n - bg.n_star)*st["H"]))**2
            fr = 3.0 - st["eps1"]
            return [y[2], y[3], -fr*y[2] - kah2*y[0], -fr*y[3] - kah2*y[1]]

        t_eval = n_out if n_out[0] > n_i else n_out[1:]
        sol = solve_ivp(rhs, (n_i, n_out[-1]), [h0.real, h0.imag, d0.real, d0.imag],
                        method="DOP853", t_eval=t_eval, rtol=rtol, atol=atol)
        if sol.status != 0:
            raise RuntimeError(sol.message)
        j0 = 0
        if n_out[0] <= n_i:
            h[0, i], d[0, i] = h0, d0
            j0 = 1
        h[j0:, i] = sol.y[0] + 1j*sol.y[1]
        d[j0:, i] = sol.y[2] + 1j*sol.y[3]
    return h, d


def de_sitter_mode(k, a, hub):
    """Exact de Sitter mode function (Mpl = 1) in the phase convention of bunch_davies
    (v -> exp(-i k eta)/sqrt(2k)): h_k = i (sqrt(2) H/sqrt(2 k^3)) (1 + i k eta)
    exp(-i k eta), eta = -1/(a H); |h_k|^2 -> H^2/k^3."""
    eta = -1.0/(a*hub)
    return 1j*np.sqrt(2.0)*hub/np.sqrt(2.0*k**3)*(1.0 + 1j*k*eta)*np.exp(-1j*k*eta)


def code_modes(model, nmax2, sigma=1.0, kstart=200.0, background=None):
    """Tensor mode functions of a test case at N* in the units of the code: dict with
    the shells n2 and h, dh/dtau in the normalisation of the tensor mode file, H* (Planck
    units) and the box length."""
    bg = inf.Background(model) if background is None else background
    hs = bg.state(bg.n_star)["H"]
    n2 = inf.shells(nmax2)
    length = 2.0*np.pi/sigma
    kcode = 2.0*np.pi*np.sqrt(n2)/length
    h, d = mode_functions(bg, kcode*hs, [bg.n_star], kstart=kstart)
    # dh/dtau(code) = (dh/dN)(H/H*) H*^(3/2) and H = H* at N*
    return dict(n2=n2, h=h[0]*hs**1.5, dh=d[0]*hs**1.5, h_star_planck=hs, length=length,
                background=bg)


def write_mode_file(fname, n2, h, dh, header=""):
    """The file of <scalar_field> noise_tensor_mode_file: rows |n|^2, Re h, Im h,
    Re dh/dtau, Im dh/dtau for every shell (format of the scalar mode file)."""
    with open(fname, "w") as fp:
        for line in header.splitlines():
            fp.write("# " + line + "\n")
        fp.write("# n2  Re_h  Im_h  Re_dh/dtau  Im_dh/dtau\n")
        for a, b, c in zip(n2, h, dh):
            fp.write(f"{int(a)} {b.real:.17e} {b.imag:.17e} {c.real:.17e} "
                     f"{c.imag:.17e}\n")


def read_tmodes(fname):
    """The record <basename>.sf.NNNNN.tmodes: (header dict, rows).  Shells: n2, Re h,
    Im h, Re dh, Im dh, Re src, Im src, W, dW/dtau, k2; lattice: n_x n_y n_z in place of
    n2 (one row per wave vector, in the order of nrpic.scalar_field.mode_set)."""
    return sf.read_modes(fname)


# ----------------------------------------------------------------- lattice conventions
def wave_vector(n, nroot, nghost=4, projector="stencil"):
    """kappa h of the modes n (M, 3): the symbol of the centred first difference
    (stencil) or 2 pi n/N (continuum)."""
    kh = 2.0*np.pi*np.asarray(n, dtype=float)/nroot
    return sf.d1_symbol(kh, nghost) if projector == "stencil" else kh


def second_symbol(n, nroot, nghost=4):
    """sum_a (minus the symbol of the centred second difference in direction a) h^2:
    the k^2 h^2 of noise_tensor_mode_eq = lattice."""
    kh = 2.0*np.pi*np.asarray(n, dtype=float)/nroot
    return sf.d2_symbol(kh, nghost).sum(axis=-1)


def polarisation(kappa):
    """Polarisation tensors of the wave vectors kappa (M, 3) by the rule of the code:
    e1 = (-kappa_y, kappa_x, 0)/sqrt(kappa_x^2 + kappa_y^2), or (1, 0, 0) where kappa_x =
    kappa_y = 0; e2 = khat x e1; eps^+ = e1 e1 - e2 e2, eps^x = e1 e2 + e2 e1.  Returns
    (eps_plus, eps_cross), each (M, 3, 3).  Rows with kappa = 0 give zero tensors."""
    kap = np.atleast_2d(np.asarray(kappa, dtype=float))
    kn = np.sqrt((kap*kap).sum(axis=1))
    ok = kn > 0.0
    kh = np.where(ok[:, None], kap/np.where(ok, kn, 1.0)[:, None], 0.0)
    kp = np.sqrt(kap[:, 0]**2 + kap[:, 1]**2)
    axis = kp == 0.0
    kps = np.where(axis, 1.0, kp)
    e1 = np.stack([np.where(axis, 1.0, -kap[:, 1]/kps), np.where(axis, 0.0, kap[:, 0]/kps),
                   np.zeros(kap.shape[0])], axis=1)
    e2 = np.cross(kh, e1)
    ep = e1[:, :, None]*e1[:, None, :] - e2[:, :, None]*e2[:, None, :]
    ec = e1[:, :, None]*e2[:, None, :] + e2[:, :, None]*e1[:, None, :]
    ep[~ok] = 0.0
    ec[~ok] = 0.0
    return ep, ec


def amplitudes(seed, n, second=False):
    """beta^+_n and beta^x_n of the modes n (M, 3) with the keys of the code; second =
    True: the second draws of <scalar_field> noise_draws = independent (degrees of
    freedom 257 and 258)."""
    if second:
        return (sf.mode_alpha(seed, rng.stochastic_second_draw(DOF_TENSOR_PLUS), 0, n),
                sf.mode_alpha(seed, rng.stochastic_second_draw(DOF_TENSOR_CROSS), 0, n))
    return (sf.mode_alpha(seed, DOF_TENSOR_PLUS, 0, n),
            sf.mode_alpha(seed, DOF_TENSOR_CROSS, 0, n))


def synthesise(c_plus, c_cross, n, nroot, nghost=4, projector="stencil"):
    """The six components [6][i, j, k] (xx, xy, xz, yy, yz, zz) of the real field with
    the coefficients sum_s eps^s_ij(n) c^s_n of the hemisphere modes n (numpy FFT; the
    factor L^(-3/2) is part of c)."""
    ep, ec = polarisation(wave_vector(n, nroot, nghost, projector))
    out = np.empty((6, nroot, nroot, nroot))
    for f, (a, b) in enumerate(PAIRS):
        out[f] = sf.synthesise(ep[:, a, b]*c_plus + ec[:, a, b]*c_cross, n, nroot)
    return out


# ------------------------------------------------------------------------- extraction
def tt_modes(fields, n, nghost=4, projector="stencil"):
    """Transverse-traceless amplitudes of a symmetric tensor field on a periodic cubic
    mesh for the hemisphere modes n (M, 3).  fields: the six components [6][i, j, k] (xx,
    xy, xz, yy, yz, zz), e.g. gt_ij - delta_ij or At_ij of a dump.  Returns a dict with
    c_plus, c_cross (complex, the coefficients c^s_n = eps^s_ij X_ij(n)/2 of exp(i k.(x -
    x0)) at the cell centres, so that X^TT_ij(n) = sum_s eps^s_ij c^s_n), total = sum_ij
    |X_ij(n)|^2 and rest = total - 2 (|c^+|^2 + |c^x|^2): the part that is not
    transverse-traceless (trace, longitudinal and vector parts)."""
    nroot = fields[0].shape[0]
    ep, ec = polarisation(wave_vector(n, nroot, nghost, projector))
    cp = np.zeros(n.shape[0], dtype=complex)
    cc = np.zeros_like(cp)
    tot = np.zeros(n.shape[0])
    for f, (a, b) in enumerate(PAIRS):
        x, _ = sf.analyse(fields[f], n)
        w = 1.0 if a == b else 2.0
        cp += 0.5*w*ep[:, a, b]*x
        cc += 0.5*w*ec[:, a, b]*x
        tot += w*np.abs(x)**2
    tt = 2.0*(np.abs(cp)**2 + np.abs(cc)**2)
    return dict(c_plus=cp, c_cross=cc, total=tot, tt=tt, rest=tot - tt)


def tt_power(fields, length, nghost=4, projector="stencil", nbins=None):
    """Transverse-traceless decomposition over all wave vectors of the mesh.  Returns a
    dict: per shell |n|^2 (shells up to the Nyquist sphere, n2 <= (N/2 - 1)^2) the number
    of wave vectors count, the dimensionless spectra Delta = k^3/(2 pi^2) L^3 <.>, with
    <.> the mean over the wave vectors of the shell of |c^+|^2 (plus), |c^x|^2 (cross),
    sum_ij |X^TT_ij|^2 (tt = 2 plus + 2 cross), sum_ij |X_ij|^2 (total) and total - tt
    (rest); and the box variances var_total, var_tt, var_rest (all wave vectors, zero
    mode excluded), whose sum rule var_total = <X_ij X_ij> - mean^2 tests the transform.
    The integral of tt over ln k is the tensor power <h_ij h_ij>."""
    nroot = fields[0].shape[0]
    m = np.fft.fftfreq(nroot, d=1.0/nroot).astype(np.int64)
    nx, ny, nz = np.meshgrid(m, m, m, indexing="ij")
    nvec = np.stack([nx.ravel(), ny.ravel(), nz.ravel()], axis=1)
    ep, ec = polarisation(wave_vector(nvec, nroot, nghost, projector))
    cp = np.zeros(nvec.shape[0], dtype=complex)
    cc = np.zeros_like(cp)
    tot = np.zeros(nvec.shape[0])
    for f, (a, b) in enumerate(PAIRS):
        x = (np.fft.fftn(fields[f])/fields[f].size).ravel()
        w = 1.0 if a == b else 2.0
        cp += 0.5*w*ep[:, a, b]*x
        cc += 0.5*w*ec[:, a, b]*x
        tot += w*np.abs(x)**2
    n2 = (nvec*nvec).sum(axis=1)
    tot[n2 == 0] = 0.0
    p_plus, p_cross = np.abs(cp)**2, np.abs(cc)**2
    tt = 2.0*(p_plus + p_cross)
    nmax = nroot//2 - 1
    keep = (n2 >= 1) & (n2 <= nmax*nmax)
    cnt = np.bincount(n2[keep], minlength=nmax*nmax + 1).astype(float)
    sh = np.nonzero(cnt)[0]
    k = 2.0*np.pi*np.sqrt(sh)/length

    def spec(p):
        s = np.bincount(n2[keep], weights=p[keep], minlength=nmax*nmax + 1)
        return k**3/(2.0*np.pi**2)*length**3*s[sh]/cnt[sh]

    return dict(n2=sh, k=k, count=cnt[sh], plus=spec(p_plus), cross=spec(p_cross),
                tt=spec(tt), total=spec(tot), rest=spec(tot - tt),
                var_total=tot.sum(), var_tt=tt.sum(), var_rest=(tot - tt).sum())


def dump_tensors(dump):
    """(gt_ij - delta_ij, At_ij) of a dump with dump_metric = true (nrpic.scalar_field.
    read_dump), each [6][i, j, k] in the order xx, xy, xz, yy, yz, zz."""
    f = dump["fields"]
    g = np.stack([f[n] for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")])
    a = np.stack([f[n] for n in ("Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz")])
    for c in (0, 3, 5):
        g[c] = g[c] - 1.0
    return g, a


# ------------------------------------------------------------------ linear reference
def reference(v, dv, phi0, pi0, k2, kw, h0, dh0, t_eval, sigma=1.0, sharpness=5.0,
              rtol=1e-12, atol=1e-30):
    """Level-0 tensor sector in geodesic slicing: Friedmann background and the mode
    functions h'' + 3 H h' + (k2/a^2) h = 0 from t = 0 (a = 1) with SciPy, for the arrays
    k2 (of the mode equation) and kw (of the window), start values h0, dh0 (complex).
    Returns dict with time, ln_a, H, eps1, eps2 and (time, mode) arrays h, dh, W, W1,
    src = h W'' + (2 h' + 3 H h) W' (no factor L^(-3/2))."""
    from scipy.integrate import solve_ivp
    k2 = np.asarray(k2, dtype=float)
    kw = np.asarray(kw, dtype=float)
    ns = k2.size

    def bg(phi, pi):
        h = np.sqrt((8.0*np.pi/3.0)*(0.5*pi*pi + v(phi)))
        e1 = 4.0*np.pi*pi*pi/(h*h)
        e2 = 6.0 + 2.0*dv(phi)/(h*pi) - 2.0*e1
        return h, e1, e2

    def rhs(t, y):
        phi, pi, lna = y[:3]
        h, e1, e2 = bg(phi, pi)
        r = y[3:3+2*ns]
        d = y[3+2*ns:]
        k2a2 = np.tile(k2*np.exp(-2.0*lna), 2)
        return np.concatenate([[pi, -3.0*h*pi - dv(phi), h], d, -3.0*h*d - k2a2*r])

    h0, dh0 = np.asarray(h0, dtype=complex), np.asarray(dh0, dtype=complex)
    y0 = np.concatenate([[phi0, pi0, 0.0], h0.real, h0.imag, dh0.real, dh0.imag])
    t_eval = np.atleast_1d(np.asarray(t_eval, dtype=float))
    sol = solve_ivp(rhs, (0.0, max(t_eval[-1], 1e-300)), y0, method="DOP853",
                    t_eval=t_eval, rtol=rtol, atol=atol)
    phi, pi, lna = sol.y[:3]
    hub, e1, e2 = bg(phi, pi)
    hh = (sol.y[3:3+ns] + 1j*sol.y[3+ns:3+2*ns]).T
    dd = (sol.y[3+2*ns:3+3*ns] + 1j*sol.y[3+3*ns:]).T
    x = sharpness*np.log(sigma*np.exp(lna)[:, None]*hub[:, None]/kw[None, :])
    sech2 = 1.0/np.cosh(x)**2
    dl = (hub*(1.0 - e1))[:, None]
    d2l = (hub*hub*e1*(e2 - 1.0 + e1))[:, None]
    w = 0.5*(1.0 + np.tanh(x))
    w1 = 0.5*sharpness*sech2*dl
    w2 = 0.5*sech2*(sharpness*d2l - 2.0*sharpness**2*np.tanh(x)*dl*dl)
    src = hh*w2 + (2.0*dd + 3.0*hub[:, None]*hh)*w1
    return dict(time=sol.t, ln_a=lna, H=hub, eps1=e1, eps2=e2, h=hh, dh=dd, W=w, W1=w1,
                src=src)
