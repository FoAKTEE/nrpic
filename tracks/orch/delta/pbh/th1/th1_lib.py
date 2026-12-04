"""TH-1: the linear rung (R0) in the variables and gauge of the simulation.

Three independent pieces, compared with each other in th1_check.py:

1. closed_form(): the solution of the sourced linear system in synchronous gauge written
   through the coarse-grained curvature mode R^> = W R and two quadratures (techpaper
   Sec. 4, Eqs. sync-map and TL):
       Psi   = -eps1 H a^2 dR^>/dt / k^2
       dT/dt = Psi + eps1 a^2 S_R / k^2,      T(t*) = 0     (slicing offset)
       dL/dt = T / a^2,                       L(t*) = 0     (threading offset)
       psi_S = Psi + H T
       dphi  = (Pi_b/H)(R^> - psi_S)
       c     = dchi/chi = 2 psi_S - (2/3) k^2 L          zeta_S = -c/2
       dK    = -k^2 T/a^2 + 12 pi Pi_b dphi
   continuum wave numbers; ordinary differential equations per shell.
2. mesh_transfer(): the same first-order solution with the finite-difference symbols of
   the mesh, from python/nrpic/sf_lattice.Twin (core's linear twin of the code's own
   equations; not written by TH-1), per wave vector.
3. reader_derivatives(): the first-order response of the reader zeta (DESIGN 2.1) to
   (dphi, dPi, dK) at the reading time, by central differences of the homogeneous
   Friedmann-Klein-Gordon map to phi = phi_e.

Units: those of the code (G = c = 1, time 1/H*, a* = 1).  A mesh field is
    X(x) = sum_{n in hemisphere} 2 Re[c_n exp(i k_n.(x - x0))],
with c_n = Re(T_n) A_n + i Im(T_n) B_n (noise_draws = independent; A, B complex unit
Gaussians), T_n the transfer function returned here (it contains L^(-3/2) and
noise_mode_scale).  With the Fourier convention of techpaper Sec. 1, P_X(k_n) = L^3
|T_n|^2 and Delta^2_X = k^3 P/(2 pi^2) = 4 pi |n|^3 |T_n|^2 for L k = 2 pi |n|.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import rng                      # noqa: E402
from nrpic import scalar_field as sf       # noqa: E402
from nrpic import sf_inflation as si       # noqa: E402
from nrpic import sf_lattice as sl         # noqa: E402
from nrpic import sf_tt2 as t2             # noqa: E402

FIELDS = ("phi", "Pi", "zetaS", "K", "zeta1")


# --------------------------------------------------------------------------- the case
def case_from_deck(path, overrides=(), root=ROOT):
    """Everything the theory needs from an athinput deck (and its overrides)."""
    deck = t2.read_deck(path, overrides)
    d = lambda b, k, default=None: deck.get((b, k), default)     # noqa: E731
    kind = d("scalar_field", "potential")
    par = {}
    for key, name in (("mass", "mass"), ("lambda", "lam"), ("vev", "vev"),
                      ("v_offset", "v_offset")):
        if d("scalar_field", key) is not None:
            par[name] = float(d("scalar_field", key))

    def find(p):
        for base in ("", os.path.dirname(os.path.abspath(path)), root):
            q = os.path.join(base, p)
            if os.path.exists(q):
                return q
        raise FileNotFoundError(p)
    if kind == "table":
        par["table"] = sf.read_potential_table(find(d("scalar_field", "table_file")))
    v, dv = sf.potential(kind, **par)
    d2v = sf.potential_d2(kind, **par)
    n2s, r0, dr0 = si.read_mode_file(find(d("scalar_field", "noise_mode_file")))
    scale = float(d("scalar_field", "noise_mode_scale", "1.0"))
    for k in ("lapse_oplog", "lapse_harmonic", "shift_Gamma", "damp_kappa1",
              "damp_kappa2"):
        if float(d("z4c", k, "0")) != 0.0:
            raise ValueError("deck is not geodesic slicing with zero shift, undamped")
    if d("scalar_field", "noise_draws") != "independent":
        raise ValueError("TH-1 assumes noise_draws = independent")
    if int(d("scalar_field", "noise_level", "0")) != 0:
        raise ValueError("TH-1 assumes noise_level = 0")
    nroot = int(d("mesh", "nx1"))
    length = float(d("mesh", "x1max")) - float(d("mesh", "x1min"))
    return dict(kind=kind, v=v, dv=dv, d2v=d2v, phi0=float(d("problem", "phi0")),
                pi0=float(d("problem", "pi0")), nroot=nroot, length=length,
                nghost=int(d("mesh", "nghost", "4")),
                nmax2=int(d("scalar_field", "noise_nmax2")),
                sigma=float(d("scalar_field", "noise_sigma", "1.0")),
                sharpness=float(d("scalar_field", "noise_sharpness", "5.0")),
                scale=scale, n2_shell=n2s, r0=scale*r0, dr0=scale*dr0,
                tlim=float(d("time", "tlim")), seed=int(d("job", "rng_seed")),
                use_z4c=d("z4c", "use_z4c", "true") == "true",
                projector=d("scalar_field", "noise_projector", "stencil"),
                slice_k2=d("problem", "slice_k2", "stencil"))


def bg_of(case, phi, pi):
    h = np.sqrt((8.0*np.pi/3.0)*(0.5*pi*pi + case["v"](phi)))
    e1 = 4.0*np.pi*pi*pi/(h*h)
    e2 = 6.0 + 2.0*case["dv"](phi)/(h*pi) - 2.0*e1
    return h, e1, e2


def background(case, t_eval):
    """phi, Pi, ln a, H, eps1, eps2 of the Friedmann background at the times t_eval."""
    b = sf.friedmann(case["v"], case["dv"], case["phi0"], case["pi0"], t_eval)
    h, e1, e2 = bg_of(case, b["phi"], b["Pi"])
    b.update(eps1=e1, eps2=e2, eta=3.0 + case["dv"](b["phi"])/(h*b["Pi"]))
    return b


# ---------------------------------------------------------------- 1. the closed form
def closed_form(case, n2, t_eval, sigma=None, sharpness=None, kicks=True, rtol=1e-11):
    """Transfer functions per shell |n|^2 (continuum wave numbers) at the times t_eval
    from the closed form of the module docstring.  Returns a dict of arrays (time,
    shell): R (= W R, the gauge-invariant curvature mode with its L^(-3/2)), T, L, Psi,
    psiS, phi, zetaS, K, k2L3 (= k^2 L/3, the threading term of zeta_S), W."""
    from scipy.integrate import solve_ivp
    sigma = case["sigma"] if sigma is None else sigma
    s = case["sharpness"] if sharpness is None else sharpness
    n2 = np.asarray(n2)
    ns = n2.size
    idx = np.searchsorted(case["n2_shell"], n2)
    r0, dr0 = case["r0"][idx], case["dr0"][idx]
    length = case["length"]
    k = 2.0*np.pi*np.sqrt(n2.astype(float))/length
    v, dv = case["v"], case["dv"]

    def win(lna, h, e1, e2):
        x = s*np.log(sigma*np.exp(lna)*h/k)
        sech2 = 1.0/np.cosh(x)**2
        dl = h*(1.0 - e1)
        d2l = h*h*e1*(e2 - 1.0 + e1)
        return (0.5*(1.0 + np.tanh(x)), 0.5*s*sech2*dl,
                0.5*sech2*(s*d2l - 2.0*s*s*np.tanh(x)*dl*dl))

    def parts(phi, pi, lna, r, d):
        h, e1, e2 = bg_of(case, phi, pi)
        w, w1, w2 = win(lna, h, e1, e2)
        a2 = np.exp(2.0*lna)
        rg, dg = w*r, w1*r + w*d
        src = r*w2 + (2.0*d + (3.0 - e2)*h*r)*w1 if kicks else 0.0*r
        psi = -e1*h*a2*dg/k**2
        return h, e1, e2, w, a2, rg, dg, src, psi

    def rhs(t, y):
        phi, pi, lna = y[:3]
        z = y[3:].view(complex).reshape(5, ns)
        r, d, tt, ll, _ = z
        h, e1, e2, w, a2, rg, dg, src, psi = parts(phi, pi, lna, r, d)
        out = np.empty_like(y)
        out[:3] = (pi, -3.0*h*pi - dv(phi), h)
        zo = out[3:].view(complex).reshape(5, ns)
        zo[4] = e1*rg
        zo[0] = d
        zo[1] = -(3.0 - e2)*h*d - k*k/a2*r
        zo[2] = psi + e1*a2*src/k**2
        zo[3] = tt/a2
        return out

    z0 = np.zeros((5, ns), dtype=complex)
    z0[0], z0[1] = r0, dr0
    y0 = np.concatenate([[case["phi0"], case["pi0"], 0.0], z0.ravel().view(float)])
    t_eval = np.atleast_1d(np.asarray(t_eval, dtype=float))
    sol = solve_ivp(rhs, (0.0, max(t_eval[-1], 1e-300)), y0, method="DOP853",
                    t_eval=t_eval, rtol=rtol, atol=1e-13*float(np.min(np.abs(r0))))
    if sol.status != 0:
        raise RuntimeError(sol.message)
    out = {key: np.empty((t_eval.size, ns), dtype=complex) for key in
           ("R", "T", "L", "Psi", "psiS", "phi", "zetaS", "K", "k2L3", "zeta1",
            "zetaS_int")}
    out["W"] = np.empty((t_eval.size, ns))
    norm = length**-1.5
    for it in range(t_eval.size):
        y = sol.y[:, it]
        phi, pi, lna = y[:3]
        r, d, tt, ll, ii = y[3:].copy().view(complex).reshape(5, ns)
        h, e1, e2, w, a2, rg, dg, src, psi = parts(phi, pi, lna, r, d)
        psis = psi + h*tt
        f = (pi/h)*(rg - psis)
        out["R"][it] = norm*rg
        out["T"][it] = norm*tt
        out["L"][it] = norm*ll
        out["Psi"][it] = norm*psi
        out["psiS"][it] = norm*psis
        out["phi"][it] = norm*f
        out["k2L3"][it] = norm*k*k*ll/3.0
        out["zetaS"][it] = norm*(-psis + k*k*ll/3.0)
        out["K"][it] = norm*(-k*k*tt/a2 + 12.0*np.pi*pi*f)
        out["zeta1"][it] = out["zetaS"][it] - (h/pi)*out["phi"][it]
        out["zetaS_int"][it] = norm*(-h*ii + k*k*ll/3.0)   # + the slice term, added below
        out["W"][it] = w
    b = background(case, t_eval)
    # exact identity: zeta_S = -H int eps1 R^> dt - (H/H*) Psi(t*) + k^2 L/3
    h0, e10, e20 = bg_of(case, case["phi0"], case["pi0"])
    w0, w10, _ = win(0.0, h0, e10, e20)
    psi_star = -e10*h0*(w10*r0 + w0*dr0)/k**2
    out["zetaS_int"] -= norm*(b["H"]/h0)[:, None]*psi_star[None, :]
    out.update(time=t_eval, ln_a=b["ln_a"], H=b["H"], Pi_b=b["Pi"], phi_b=b["phi"],
               eps1=b["eps1"], eps2=b["eps2"], n2=n2, k=k)
    return out


# ------------------------------------------------------------- 2. the mesh (core's twin)
def mode_table(nmax2):
    """Wave vectors of the hemisphere in the order of the code, |n|^2, and the map to
    the canonical representatives (sorted absolute components)."""
    n, n2 = sf.mode_set(nmax2)
    u, inv = sl.canonical(n)
    return n, n2, u, inv


def mesh_transfer(case, t_eval, nmax2=None, scheme="mesh", sigma=None, sharpness=None,
                  rtol=1e-10, chunk=1500):
    """Transfer functions of the mesh fields per wave vector of the hemisphere (order of
    the code) at the times t_eval: dict with n (M, 3), n2 and arrays (time, M) phi, Pi,
    zetaS (= -c/2), K (= dKhat + 2 dTheta), zeta1 (= zetaS - (H/Pi_b) phi), rnr (core's
    extraction with the anisotropic part of the conformal metric: the gauge-invariant
    R), plus the background at t_eval."""
    nmax2 = case["nmax2"] if nmax2 is None else nmax2
    n, n2, u, inv = mode_table(nmax2)
    t_eval = np.atleast_1d(np.asarray(t_eval, dtype=float))
    res = {k: np.empty((t_eval.size, u.shape[0]), dtype=complex)
           for k in ("phi", "Pi", "zetaS", "K", "rnr", "dH")}
    bgd = None
    for i0 in range(0, u.shape[0], chunk):
        uu = u[i0:i0+chunk]
        tw = sl.Twin(uu, case["nroot"], case["length"], case["v"], case["dv"],
                     case["d2v"], case["phi0"], case["pi0"], case["n2_shell"],
                     case["r0"], case["dr0"], nghost=case["nghost"], scheme=scheme,
                     sigma=case["sigma"] if sigma is None else sigma,
                     sharpness=case["sharpness"] if sharpness is None else sharpness,
                     z4c=case["use_z4c"],
                     projector=case["projector"] if scheme == "mesh" else "continuum",
                     slice_k2=case["slice_k2"] if scheme == "mesh" else "continuum")
        # absolute tolerance far below every first-order field: Theta and the constraint
        # modes are zero up to the truncation error of the mesh, and a relative
        # tolerance on them alone stalls the integrator (measured: 40 times slower)
        atol = 1e-9*float(np.min(np.abs(tw.r0)))*tw.norm
        sol = tw.integrate(t_eval, rtol=rtol, atol=atol)
        dg = tw.diagnostics(sol)
        y = sol["y"]
        sl_ = slice(i0, i0 + uu.shape[0])
        res["phi"][:, sl_] = y[:, :, 0]
        res["Pi"][:, sl_] = y[:, :, 1]
        res["zetaS"][:, sl_] = -0.5*y[:, :, 2]
        res["K"][:, sl_] = y[:, :, 3] + 2.0*y[:, :, 4]
        res["rnr"][:, sl_] = dg["rnr"]
        res["dH"][:, sl_] = dg["dH"]
        bgd = sol
    out = {k: a[:, inv] for k, a in res.items()}
    out["zeta1"] = out["zetaS"] - (bgd["H"]/bgd["Pi"])[:, None]*out["phi"]
    out.update(n=n, n2=n2, time=t_eval, ln_a=bgd["ln_a"], H=bgd["H"], Pi_b=bgd["Pi"],
               phi_b=bgd["phi"], eps1=bgd["eps1"], eps2=bgd["eps2"])
    return out


# ------------------------------------------------------------------- 3. the reader
class Pot:
    """V and L = dln V/dphi for the reader library of Track E (zv_lib)."""

    def __init__(self, v, dv):
        self._v, self._dv = v, dv

    def V(self, phi):
        return self._v(phi)

    def L(self, phi):
        return self._dv(phi)/self._v(phi), None, None


def fkg_efolds(case, phi, y, phi_e, rtol=1e-12):
    """e-folds of the homogeneous Friedmann-Klein-Gordon system from (phi, y = dphi/dN)
    to phi = phi_e (scalars); SciPy, dense event."""
    from scipy.integrate import solve_ivp
    v, dv = case["v"], case["dv"]

    def rhs(n, u):
        f, yy = u
        lg = dv(f)/v(f)
        return [yy, -3.0*yy + 4.0*np.pi*yy**3 - 3.0/(8.0*np.pi)*lg*(1.0 - 4.0*np.pi*yy*yy/3.0)]

    def ev(n, u):
        return u[0] - phi_e
    ev.terminal = True
    sol = solve_ivp(rhs, (0.0, 200.0), [phi, y], method="DOP853", events=ev, rtol=rtol,
                    atol=1e-18, max_step=0.05)
    if not sol.t_events[0].size:
        raise RuntimeError("end surface not reached")
    return float(sol.t_events[0][0])


def reader_derivatives(case, t_f, dn_end=2.0, rel=1e-4):
    """First-order reader at the time t_f: zeta = zeta_S + N_phi dphi + N_Pi dPi + N_K
    dK with DeltaN_bg(phi, y = Pi/H_loc), H_loc = -K/3, to the surface phi_e = phi_b at
    dn_end e-folds after t_f.  Returns dict with N_phi, N_Pi, N_K, the attractor value
    -H/Pi_b of N_phi, phi_e and the background at t_f."""
    b = background(case, [t_f])
    phi, pi, h = b["phi"][0], b["Pi"][0], b["H"][0]
    from scipy.integrate import solve_ivp
    v, dv = case["v"], case["dv"]

    def rhs(n, u):
        f, yy = u
        lg = dv(f)/v(f)
        return [yy, -3.0*yy + 4.0*np.pi*yy**3 - 3.0/(8.0*np.pi)*lg*(1.0 - 4.0*np.pi*yy*yy/3.0)]
    y = pi/h
    phi_e = float(solve_ivp(rhs, (0.0, dn_end), [phi, y], method="DOP853", rtol=1e-12,
                            atol=1e-18, max_step=0.05).y[0, -1])
    dp = rel*abs(y)*1.0      # a field step of rel e-folds
    dy = rel*abs(y)
    nphi = (fkg_efolds(case, phi + dp, y, phi_e) - fkg_efolds(case, phi - dp, y, phi_e))/(2*dp)
    ny = (fkg_efolds(case, phi, y + dy, phi_e) - fkg_efolds(case, phi, y - dy, phi_e))/(2*dy)
    # y = Pi/H_loc = -3 Pi/K:  dy = dPi/H + (Pi/(3 H^2)) dK
    return dict(N_phi=nphi, N_y=ny, N_Pi=ny/h, N_K=ny*pi/(3.0*h*h), attractor=-h/pi,
                phi_e=phi_e, phi=phi, Pi=pi, H=h, y=y)


def reader_transfer(tr, rd, it=-1):
    """Transfer function of the first-order reader zeta at time index it of a transfer
    dict of mesh_transfer (which has Pi and K)."""
    return tr["zetaS"][it] + rd["N_phi"]*tr["phi"][it] + rd["N_Pi"]*tr["Pi"][it] \
        + rd["N_K"]*tr["K"][it]


# ------------------------------------------------------------------- draws and spectra
def draws(seed, n):
    """A_n and B_n (complex unit Gaussians) of the wave vectors n for a seed."""
    a = sf.mode_alpha(seed, 0, 0, n)
    b = sf.mode_alpha(seed, rng.stochastic_second_draw(0), 0, n)
    return a, b


def realise(tr, a, b):
    """Coefficient of a mode with the two draws: Re(T) A + i Im(T) B."""
    return tr.real*a + 1j*tr.imag*b


def shell_bins(n2, edges=None):
    """Bins in |n|: default unit bins centred on the integers (b - 1/2, b + 1/2]."""
    q = np.sqrt(n2.astype(float))
    if edges is None:
        edges = np.arange(0.5, np.floor(q.max()) + 1.0, 1.0)
        if edges[-1] < q.max():
            edges = np.append(edges, q.max() + 1e-9)
    ib = np.digitize(q, edges) - 1
    return edges, ib


def binned_theory(tr2, n2, ib, nb):
    """Per bin: number of independent modes, mean of 4 pi |n|^3 |T|^2 (the expected
    value of the estimator) and its standard deviation for ONE member (exponential
    statistics of independent modes: var = sum of squares / count^2)."""
    w = 4.0*np.pi*n2.astype(float)**1.5
    d = w*tr2
    cnt = np.bincount(ib, minlength=nb)[:nb].astype(float)
    mean = np.bincount(ib, weights=d, minlength=nb)[:nb]/np.maximum(cnt, 1)
    sd = np.sqrt(np.bincount(ib, weights=d*d, minlength=nb)[:nb])/np.maximum(cnt, 1)
    return cnt, mean, sd


def binned_measure(c2, n2, ib, nb):
    """Per bin: mean over the modes of 4 pi |n|^3 |c_n|^2 (c2 = |c_n|^2, any leading
    axes)."""
    w = 4.0*np.pi*n2.astype(float)**1.5
    cnt = np.bincount(ib, minlength=nb)[:nb].astype(float)
    flat = (c2*w).reshape(-1, c2.shape[-1])
    out = np.array([np.bincount(ib, weights=row, minlength=nb)[:nb] for row in flat])
    return (out/np.maximum(cnt, 1)).reshape(c2.shape[:-1] + (nb,))
