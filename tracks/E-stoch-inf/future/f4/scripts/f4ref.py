"""Linear reference of F4.1: Starobinsky's linear potential with a kink (arXiv:2405.10692).

Exact and semi-analytic reference solutions only (decision 0010); nothing here evolves a field
on a mesh.  Three routes to the late-time curvature spectrum:

1. `p_paper(kap)`: the formula printed in 2405.10692v2 draft_JCAP.tex L748-754 (de Sitter, sharp
   kink), P/P_IR as a function of kap = k/k0, k0 = a(N0) H the mode at the kink.
2. `p_matching(kap)`: my own derivation (JOURNAL entry 1): v = z R obeys v'' + (k^2 - z''/z) v = 0
   with z''/z = 2/tau^2 on both sides (phase 2: z ~ a [1 + (Lambda - 1)(tau/tau0)^3]); R and R'
   continuous at tau0, so v' jumps by D v, D = 3 (Lambda - 1)/(Lambda tau0); v = alpha u + beta u*
   after the kink with u the Bunch-Davies mode; late time P/P_IR = Lambda^2 |alpha - beta|^2.
   The 2x2 matching system is solved numerically (no closed form used).
3. `MSReference`: the Friedmann + Klein-Gordon background and the Mukhanov-Sasaki equation in
   e-folds, Planck units (reduced Mpl = 1), for the real potential (H not constant, eps1 finite),
   with a sharp kink (integration split at the event phi = phi0) or a smoothed one (tanh in V', or
   the cubic-Hermite interpolant of the code's table, a twin of SfPotentialEval in
   athenak/src/scalar_field/scalar_field.hpp).

Units of the code (python/nrpic/sf_inflation.py docstring; tracks/E-stoch-inf/spec SPEC 2.5):
phi_code = phi/sqrt(8 pi), V_code = V/(8 pi H*^2), dV_code/dphi_code = V'/(sqrt(8 pi) H*^2),
t_code = H* t, x_code = H* x, Pi_code = (dphi/dN)(H/H*)/sqrt(8 pi), R_k(code) = R_k H*^(3/2).
"""
import numpy as np

SQ8PI = np.sqrt(8.0*np.pi)

# ------------------------------------------------------------------ scenario (2405.10692v2:L745-756)
H0 = 1.0e-5                       # Mpl
P_IR = 8.5e-10
LAM = 1700.0
V0 = 3.0*H0**2                    # H0 = sqrt(V0/(3 Mpl^2)), L718
A_P = np.sqrt(9.0*H0**6/(4.0*np.pi**2*P_IR))
A_M = A_P/LAM
PHI0 = 0.0                        # [TO VERIFY] not printed at L745; R6 tests it against n_* = 4.47
PHI_I = 1.93e-2
VARPI_I = -5.45e-7                # d phi/dt (L354)
PHI_END = -1.87e-2


# ------------------------------------------------------------------------------- route 1 and 2
def p_paper(kap, lam=LAM):
    """P_zeta/P_IR of 2405.10692v2:L748-754, kap = k/k0."""
    k = np.asarray(kap, dtype=float)
    t1 = 9.0*(lam - 1.0)**2/k**6*(np.sin(k) - k*np.cos(k))**4
    t2 = (3.0*(lam - 1.0)/(2.0*k**3)*((k*k - 1.0)*np.sin(2.0*k) + 2.0*k*np.cos(2.0*k)) + lam)**2
    return t1 + t2


def p_matching(kap, lam=LAM):
    """P/P_IR from my matching derivation (module docstring), units k0 = 1 (tau0 = -1)."""
    out = []
    for k in np.atleast_1d(np.asarray(kap, dtype=float)):
        tau0 = -1.0
        u = np.exp(-1j*k*tau0)*(1.0 - 1j/(k*tau0))/np.sqrt(2.0*k)
        du = -1j*k*u + np.exp(-1j*k*tau0)*(1j/(k*tau0**2))/np.sqrt(2.0*k)
        d = 3.0*(lam - 1.0)/(lam*tau0)
        m = np.array([[u, np.conj(u)], [du, np.conj(du)]])
        alpha, beta = np.linalg.solve(m, np.array([u, du + d*u]))
        out.append(lam**2*abs(alpha - beta)**2)
    return np.array(out)


def p_paper_extrema(lam=LAM):
    """Location and value of the first maximum and of the dip of p_paper (scipy)."""
    from scipy.optimize import minimize_scalar
    mx = minimize_scalar(lambda x: -p_paper(np.exp(x), lam), bounds=(np.log(2.0), np.log(4.5)),
                         method="bounded", options={"xatol": 1e-12})
    dp = minimize_scalar(lambda x: p_paper(np.exp(x), lam), bounds=(np.log(0.01), np.log(0.2)),
                         method="bounded", options={"xatol": 1e-12})
    return dict(kmax=float(np.exp(mx.x)), pmax=float(p_paper(np.exp(mx.x), lam)),
                kdip=float(np.exp(dp.x)), pdip=float(p_paper(np.exp(dp.x), lam)))


def sigma2_continuum(kmin, kmax, lam=LAM, p_ir=P_IR, n=200001):
    """int_{kmin}^{kmax} P dln k with the paper's formula (Simpson on a log grid)."""
    from scipy.integrate import simpson
    x = np.linspace(np.log(kmin), np.log(kmax), n)
    return float(simpson(p_ir*p_paper(np.exp(x), lam), x=x))


def lattice_modes(nl, shape="sphere", nmax=None):
    """|n| of the wave vectors of an nl^3 lattice (n_i in -nl/2+1 .. nl/2, n != 0); 'sphere' keeps
    |n| <= nmax (default nl/2), 'cube' keeps all."""
    r = np.arange(-nl//2 + 1, nl//2 + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing="ij")
    q = np.sqrt((nx*nx + ny*ny + nz*nz).ravel().astype(float))
    q = q[q > 0]
    if shape == "sphere":
        q = q[q <= (nl//2 if nmax is None else nmax) + 1e-9]
    return q


def sigma2_lattice(q, k0_in_n, lam=LAM, p_ir=P_IR):
    """One-point variance of a field whose modes are the lattice vectors of length q (in units of
    the fundamental) with spectrum P: sum P(k_n)/(4 pi |n|^3) (unit cell volume 1 in n space)."""
    return float(np.sum(p_ir*p_paper(q/k0_in_n, lam)/(4.0*np.pi*q**3)))


# ------------------------------------------------------------------------------- potentials
class Potential:
    """V and V' in Planck units.  kind: 'sharp' (kink at phi0), 'tanh' (V' = A_- + dA s,
    s = (1 + tanh((phi - phi0)/delta))/2), 'table' (cubic Hermite through the tanh form at nodes of
    spacing h over phi0 +- span delta, the tangent beyond; the twin of SfPotentialEval)."""

    def __init__(self, kind="sharp", delta=0.0, span=12.0, nper=25, phi0=PHI0, ap=A_P, am=A_M, v0=V0):
        self.kind, self.delta, self.phi0 = kind, delta, phi0
        self.ap, self.am, self.v0 = ap, am, v0
        if kind == "table":
            npts = int(round(2*span*nper)) + 1
            self.tab_phi = phi0 + np.linspace(-span*delta, span*delta, npts)
            self.tab_h = self.tab_phi[1] - self.tab_phi[0]
            self.tab_v = self._v_tanh(self.tab_phi)
            self.tab_dv = self._dv_tanh(self.tab_phi)

    # tanh form
    def _v_tanh(self, phi):
        # V = V0 + (A_+ + A_-)/2 (phi - phi0) + (dA delta/2) (log cosh x + log 2): both branches
        # tend to the sharp lines exactly (V(phi0) = V0 + dA delta log(2)/2)
        x = (np.asarray(phi, dtype=float) - self.phi0)/self.delta
        ax = np.abs(x)
        lc2 = ax + np.log1p(np.exp(-2.0*ax))
        da = self.ap - self.am
        return self.v0 + 0.5*(self.ap + self.am)*(phi - self.phi0) + 0.5*da*self.delta*lc2

    def _dv_tanh(self, phi):
        x = (np.asarray(phi, dtype=float) - self.phi0)/self.delta
        return self.am + (self.ap - self.am)*0.5*(1.0 + np.tanh(x))

    def _table(self, phi):
        p = float(phi)
        s = (p - self.tab_phi[0])/self.tab_h
        nt = self.tab_phi.size
        if s <= 0.0:
            dv = self.tab_dv[0]
            return self.tab_v[0] + dv*(p - self.tab_phi[0]), dv
        if s >= nt - 1:
            dv = self.tab_dv[-1]
            return self.tab_v[-1] + dv*(p - self.tab_phi[-1]), dv
        n = min(int(s), nt - 2)
        t = s - n
        h = self.tab_h
        f0, f1, d0, d1 = self.tab_v[n], self.tab_v[n+1], h*self.tab_dv[n], h*self.tab_dv[n+1]
        t2, t3 = t*t, t*t*t
        v = (2*t3 - 3*t2 + 1)*f0 + (t3 - 2*t2 + t)*d0 + (-2*t3 + 3*t2)*f1 + (t3 - t2)*d1
        dv = ((6*t2 - 6*t)*f0 + (3*t2 - 4*t + 1)*d0 + (-6*t2 + 6*t)*f1 + (3*t2 - 2*t)*d1)/h
        return v, dv

    def v(self, phi, branch=None):
        if self.kind == "sharp":
            up = (phi > self.phi0) if branch is None else (branch > 0)
            return self.v0 + (self.ap if up else self.am)*(phi - self.phi0)
        if self.kind == "tanh":
            return float(self._v_tanh(phi))
        return self._table(phi)[0]

    def dv(self, phi, branch=None):
        if self.kind == "sharp":
            up = (phi > self.phi0) if branch is None else (branch > 0)
            return self.ap if up else self.am
        if self.kind == "tanh":
            return float(self._dv_tanh(phi))
        return self._table(phi)[1]


# ---------------------------------------------------------------------- route 3: background + MS
class MSReference:
    """Background in e-folds and the Mukhanov-Sasaki equation R_NN + (3 - eps1 - eps2) R_N +
    (k/aH)^2 R = 0 per wave number, from Bunch-Davies data where k/(aH) = kstart (the form of
    sf_inflation.bunch_davies).  The background starts dn_pre e-folds before N* on the phase-1
    attractor (relaxed over dn_pre e-folds); N* is where phi = phi_star; a = exp(N - N*), so a* = 1
    and wave numbers are given in units of H* (the code's k).  A sharp kink is handled by splitting
    every integration at the background's crossing N_kink (R, R_N continuous there)."""

    def __init__(self, pot, phi_star=PHI_I, dn_pre=12.0, n_post=9.0, rtol=1e-12, atol=1e-16):
        from scipy.integrate import solve_ivp
        from scipy.optimize import brentq
        self.pot, self.rtol, self.atol, self._ivp = pot, rtol, atol, solve_ivp
        self.sharp = pot.kind == "sharp"
        # start point phi(0) such that the attractor reaches phi_star after dn_pre e-folds
        def end_phi(p):
            segs = self._integrate_bg([p, -pot.ap/pot.v(p, 1)], (0.0, dn_pre))
            return segs[-1][2].sol(dn_pre)[0] - phi_star
        sr = pot.ap/pot.v(phi_star, 1)
        p_start = brentq(end_phi, phi_star + 0.5*sr*dn_pre, phi_star + 2.0*sr*dn_pre,
                         xtol=1e-15, rtol=1e-15)
        self.y0 = [p_start, -pot.ap/pot.v(p_start, 1)]
        self.segs = self._integrate_bg(self.y0, (0.0, dn_pre + n_post + 1.0))
        self.n_star = self._crossing(phi_star)
        self.n_kink = self._crossing(pot.phi0)
        st = self.state(self.n_star)
        self.h_star, self.dphidn_star = st["H"], st["dphidn"]
        self.n_end = self.n_star + n_post

    def _rhs_bg(self, n, y, branch):
        f, fn = y
        e1 = 0.5*fn*fn
        h2 = self.pot.v(f, branch)/(3.0 - e1)
        return [fn, -(3.0 - e1)*fn - self.pot.dv(f, branch)/h2]

    def _integrate_bg(self, y0, span):
        """Segments (n_a, n_b, dense solution, branch) of the background over span."""
        if not self.sharp:
            s = self._ivp(lambda n, y: self._rhs_bg(n, y, None), span, y0, method="DOP853",
                          rtol=self.rtol, atol=self.atol, dense_output=True, max_step=0.005)
            return [(span[0], span[1], s, None)]
        ev = lambda n, y: y[0] - self.pot.phi0  # noqa: E731
        ev.terminal = True
        br = 1 if y0[0] > self.pot.phi0 else -1
        s = self._ivp(lambda n, y: self._rhs_bg(n, y, br), span, y0, method="DOP853",
                      rtol=self.rtol, atol=self.atol, dense_output=True, max_step=0.01,
                      events=ev if br > 0 else None)
        if br > 0 and s.t_events[0].size:
            nk = float(s.t_events[0][0])
            s2 = self._ivp(lambda n, y: self._rhs_bg(n, y, -1), (nk, span[1]), s.y[:, -1],
                           method="DOP853", rtol=self.rtol, atol=self.atol, dense_output=True,
                           max_step=0.01)
            return [(span[0], nk, s, 1), (nk, span[1], s2, -1)]
        return [(span[0], span[1], s, br)]

    def _seg(self, n):
        for a, b, s, br in self.segs:
            if n <= b:
                return s, br
        return self.segs[-1][2], self.segs[-1][3]

    def _crossing(self, phi):
        from scipy.optimize import brentq
        for a, b, s, br in self.segs:
            fa, fb = s.sol(a)[0] - phi, s.sol(b)[0] - phi
            if fa == 0.0:
                return a
            if fa*fb < 0 or fb == 0.0:
                return brentq(lambda n: s.sol(n)[0] - phi, a, b, xtol=1e-15, rtol=1e-15)
        raise ValueError("phi not crossed")

    def state(self, n):
        """phi, dphi/dN, eps1, eps2, H at e-fold n."""
        s, br = self._seg(n)
        f, fn = s.sol(n)
        e1 = 0.5*fn*fn
        h2 = self.pot.v(f, br)/(3.0 - e1)
        fnn = -(3.0 - e1)*fn - self.pot.dv(f, br)/h2
        return dict(phi=f, dphidn=fn, eps1=e1, eps2=-2.0*fnn/fn, H=np.sqrt(h2))

    def _rhs_mode(self, n, y, kp, branch):
        f, fn = y[0], y[1]
        e1 = 0.5*fn*fn
        h2 = self.pot.v(f, branch)/(3.0 - e1)
        fnn = -(3.0 - e1)*fn - self.pot.dv(f, branch)/h2
        e2 = -2.0*fnn/fn
        kah2 = kp*kp*np.exp(-2.0*(n - self.n_star))/h2
        fr = 3.0 - e1 - e2
        return [fn, fnn, y[4], y[5], -fr*y[4] - kah2*y[2], -fr*y[5] - kah2*y[3]]

    def bunch_davies(self, kp, n_i):
        st = self.state(n_i)
        a = np.exp(n_i - self.n_star)
        ah = a*st["H"]
        tau = -1.0/((1.0 - st["eps1"])*ah)
        ph = np.exp(-1j*kp*tau)/np.sqrt(2.0*kp)
        v = ph*(1.0 - 1j/(kp*tau))
        dv = -1j*kp*v + ph*1j/(kp*tau*tau)
        z = a*np.sqrt(2.0*st["eps1"])
        dz = ah*z*(1.0 - 0.5*st["eps2"])
        return v/z, (dv/z - v*dz/z**2)/ah

    def mode(self, k_code, n_out, kstart=100.0):
        """R and dR/dN (Planck normalisation) at the e-folds n_out (increasing) for the wave number
        k = k_code H*.  Background and mode integrated together from the Bunch-Davies start."""
        from scipy.optimize import brentq
        kp = k_code*self.h_star
        n_out = np.atleast_1d(np.asarray(n_out, dtype=float))
        aH = lambda n: np.exp(n - self.n_star)*self.state(n)["H"]  # noqa: E731
        n_i = brentq(lambda n: kp/aH(n) - kstart, 0.0, self.segs[-1][1], xtol=1e-14)
        r0, d0 = self.bunch_davies(kp, n_i)
        st0 = self.state(n_i)
        y = np.array([st0["phi"], st0["dphidn"], r0.real, r0.imag, d0.real, d0.imag])
        cuts = [n_i]
        brs = []
        for a, b, s, br in self.segs:
            if b > n_i:
                cuts.append(min(b, n_out[-1]))
                brs.append(br)
                if b >= n_out[-1]:
                    break
        rr = np.full(n_out.size, np.nan + 0j)
        dd = np.full(n_out.size, np.nan + 0j)
        for j, br in enumerate(brs):
            a, b = cuts[j], cuts[j + 1]
            if b <= a:
                continue
            sol = self._ivp(lambda n, yy: self._rhs_mode(n, yy, kp, br), (a, b), y,
                            method="DOP853", rtol=self.rtol*10, atol=1e-30, dense_output=True,
                            max_step=0.01 if not self.sharp else np.inf)
            sel = (n_out >= a) & (n_out <= b)
            if sel.any():
                yy = sol.sol(n_out[sel])
                rr[sel] = yy[2] + 1j*yy[3]
                dd[sel] = yy[4] + 1j*yy[5]
            y = sol.y[:, -1]
        return rr, dd

    def k_of_kappa(self, kap):
        """k_code of the wave number kap k0, k0 = a(N_kink) H(N_kink)."""
        return kap*np.exp(self.n_kink - self.n_star)*self.state(self.n_kink)["H"]/self.h_star

    def power(self, k_code, n_late, kstart=100.0):
        """Delta_R = k^3 |R|^2/(2 pi^2) (Planck units) at e-fold n_late."""
        r, _ = self.mode(k_code, [n_late], kstart)
        kp = k_code*self.h_star
        return float(kp**3*abs(r[0])**2/(2.0*np.pi**2))


def _power_worker(args):
    pot_args, k, n_late, kstart = args
    ref = _REF_CACHE.get(pot_args)
    if ref is None:
        kind, delta = pot_args
        ref = MSReference(Potential(kind, delta) if kind != "sharp" else Potential("sharp"))
        _REF_CACHE[pot_args] = ref
    return ref.power(k, n_late, kstart)


_REF_CACHE = {}


def power_many(kind, delta, ks, n_late, kstart=100.0, workers=4):
    """Delta_R at n_late for many k_code, in parallel processes."""
    from multiprocessing import Pool
    tasks = [((kind, delta), float(k), n_late, kstart) for k in ks]
    with Pool(workers) as pool:
        return np.array(pool.map(_power_worker, tasks, chunksize=4))


# -------------------------------------------------------------------------- code units, files
def code_table(pot, h_star):
    """Rows phi_code, V_code, dV_code/dphi_code of the table of a 'table' potential."""
    return (pot.tab_phi/SQ8PI, pot.tab_v/(8.0*np.pi*h_star**2),
            pot.tab_dv/(SQ8PI*h_star**2))


def write_table(fname, pot, h_star, header=""):
    p, v, d = code_table(pot, h_star)
    with open(fname, "w") as fp:
        for line in header.splitlines():
            fp.write("# " + line + "\n")
        fp.write("# phi_code  V_code  dV_code/dphi_code\n")
        for a, b, c in zip(p, v, d):
            fp.write(f"{a:.17e} {b:.17e} {c:.17e}\n")


def shells(nmax2):
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    r = np.arange(0, nmax + 1)
    n2 = (r[:, None, None]**2 + r[None, :, None]**2 + r[None, None, :]**2).ravel()
    return np.unique(n2[(n2 >= 1) & (n2 <= nmax2)])


def hemisphere_count(nmax2):
    """Number of wave vectors per shell |n|^2 in the hemisphere of the code (independent complex
    modes M_n), for 0 < |n|^2 <= nmax2."""
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    r = np.arange(-nmax, nmax + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing="ij")
    n2 = (nx*nx + ny*ny + nz*nz).ravel()
    hemi = ((nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))).ravel()
    keep = hemi & (n2 >= 1) & (n2 <= nmax2)
    u, c = np.unique(n2[keep], return_counts=True)
    return u, c
