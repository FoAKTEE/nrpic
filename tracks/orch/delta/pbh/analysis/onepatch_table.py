"""One-patch (separate-universe) stochastic delta N for a TABLE potential, with importance sampling.

Reference solutions only (decision 0010): zero-dimensional Langevin equations and ordinary differential
equations; nothing here evolves a field on a lattice. DESIGN.md section 7.2 (row onepatch_table.py),
blocking item B8 (a one-patch delta-N reference for model M1) and B9 (the non-linear map of the tail).

Method (Track E's reference, E:langevin/sdn, here for the table the code reads): the phase-space Langevin
system in e-folds N,

    dphi = (w/H) dN + xi_phi,   dw = (-3 w - V'(phi)/H) dN + xi_w,   3 H^2 = w^2/2 + V,

with Gaussian noise of covariance C(N) dN from the linear mode functions at the coarse-graining scale
k_sigma = sigma a H; a band mode enters when k_sigma reaches it; zeta = first-passage e-folds through a
uniform-field surface after the last noise, minus the classical value.

Units ("reduced"): the Planck units of the model with the field flipped as in the code and H in units of
H* = H(N*): phi = sqrt(8 pi) phi_code, V = 8 pi V_code, w = dphi/dt in units of H*. The potential is the
code's table (cubic Hermite in differences of node values, twin of SfPotentialEval; v_offset added).

Importance sampling: in every noisy step the pair of standard normals z is shifted along the dominant
noise direction e (oriented against the roll: towards more e-folds) by nu ghat(N) sqrt(dN); ghat is
normalised so that the sum of ghat^2 dN over the window is one, so S1 = sum ghat sqrt(dN) e.z is the linear
height of the path in units of the linear sigma (N(nu, 1) under the proposal nu). The density ratio of
proposal nu_j to the target on a path is exp(nu_j S1 - nu_j^2 S2/2), S2 = sum ghat^2 dN over the steps the
path took; batches with several nu_j are combined with the balance heuristic (weights bounded, exact):

    w = [ sum_j (n_j/n) exp(nu_j S1 - nu_j^2 S2/2) ]^-1,      E_p[F] = (1/n) sum_all w F.

Tests: analysis/tests/test_onepatch_table.py (flat well against the exact first-passage law of
E:future/f8/scripts/onepatch.py; linear spectrum of M1 against the Mukhanov-Sasaki shell factors).
"""
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import logsumexp

HERE = os.path.dirname(os.path.abspath(__file__))
TRACK_E = os.path.join(HERE, "..", "m1", "trackE")
if TRACK_E not in sys.path:
    sys.path.insert(0, TRACK_E)

SQ8PI = np.sqrt(8.0*np.pi)


# ------------------------------------------------------------------------------- the potential
class TableModel:
    """V, V', V'' in reduced units from a table file of <scalar_field> potential = table
    (rows phi_code, V_code - v_offset, dV_code/dphi_code, equally spaced; tangent beyond the ends)."""

    def __init__(self, table_file=None, v_offset=0.0, rows=None):
        d = np.loadtxt(table_file) if rows is None else np.asarray(rows, float)
        self.p, self.v, self.d = d[:, 0].copy(), d[:, 1].copy(), d[:, 2].copy()
        self.h = (self.p[-1] - self.p[0])/(self.p.size - 1)
        self.off = float(v_offset)
        self.name = "table"

    def _cell(self, phi):
        x = np.asarray(phi, float)/SQ8PI
        s = (x - self.p[0])/self.h
        n = np.clip(np.floor(s).astype(np.int64), 0, self.p.size - 2)
        return x, s, n, s - n

    def both(self, phi):
        """(V, dV/dphi) in reduced units."""
        x, s, n, t = self._cell(phi)
        f0, d0, d1 = self.v[n], self.d[n], self.d[n + 1]
        df = self.v[n + 1] - f0
        m = df/self.h
        e0, e1 = d0 - m, d1 - m
        v = f0 + t*df + self.h*t*(1 - t)*((1 - t)*e0 - t*e1)
        dv = m + (1 - t)*(1 - 3*t)*e0 + t*(3*t - 2)*e1
        lo, hi = s < 0, s > self.p.size - 1
        if np.any(lo) or np.any(hi):
            v = np.where(lo, self.v[0] + self.d[0]*(x - self.p[0]), v)
            dv = np.where(lo, self.d[0], dv)
            v = np.where(hi, self.v[-1] + self.d[-1]*(x - self.p[-1]), v)
            dv = np.where(hi, self.d[-1], dv)
        return 8.0*np.pi*(v + self.off), SQ8PI*dv

    def V(self, phi):
        return self.both(phi)[0]

    def dV(self, phi):
        return self.both(phi)[1]

    def d2V(self, phi):
        x, s, n, t = self._cell(phi)
        m = (self.v[n + 1] - self.v[n])/self.h
        e0, e1 = self.d[n] - m, self.d[n + 1] - m
        d2 = ((6*t - 4)*e0 + (6*t - 2)*e1)/self.h
        return np.where((s < 0) | (s > self.p.size - 1), 0.0, d2)


def hubble(model, phi, w):
    return np.sqrt((0.5*w*w + model.V(phi))/3.0)


def rhs(model, phi, w):
    v, dv = model.both(phi)
    h = np.sqrt((0.5*w*w + v)/3.0)
    return w/h, -3.0*w - dv/h


def rk4(model, phi, w, h):
    k1p, k1w = rhs(model, phi, w)
    k2p, k2w = rhs(model, phi + 0.5*h*k1p, w + 0.5*h*k1w)
    k3p, k3w = rhs(model, phi + 0.5*h*k2p, w + 0.5*h*k2w)
    k4p, k4w = rhs(model, phi + h*k3p, w + h*k3w)
    return (phi + h/6*(k1p + 2*k2p + 2*k3p + k4p), w + h/6*(k1w + 2*k2w + 2*k3w + k4w))


class Background:
    """Classical trajectory in the table from (phi0, w0) at n0 to n1 (reduced units, dense)."""

    def __init__(self, model, phi0, w0, n0, n1, rtol=1e-12):
        self.model, self.n0, self.n1 = model, float(n0), float(n1)

        def f(n, y):
            a, b = rhs(model, y[0], y[1])
            return [float(a), float(b)]
        self.sol = solve_ivp(f, (n0, n1), [phi0, w0], method="DOP853", rtol=rtol, atol=1e-30,
                             dense_output=True, max_step=0.005)
        if self.sol.status != 0:
            raise RuntimeError(self.sol.message)

    def state(self, n):
        y = self.sol.sol(n)
        return y[0], y[1]

    def H(self, n):
        p, w = self.state(n)
        return hubble(self.model, p, w)

    def dphidn(self, n):
        p, w = self.state(n)
        return w/hubble(self.model, p, w)

    def eps(self, n):
        return 0.5*self.dphidn(n)**2

    def eta(self, n):
        p, w = self.state(n)
        v, dv = self.model.both(p)
        q = w/np.sqrt((0.5*w*w + v)/3.0)
        e = 0.5*q*q
        return e + (3.0 - e)*(1.0 + dv/(v*q))


def flat_gauge_mode(bg, k, n_i, q_i, p_i, n_out, n_star, rtol=1e-10):
    """The flat-gauge linear modes (Q = delta phi, P = delta w) of E:langevin/sdn/linear.py, integrated in
    the table background from given data at n_i; a = exp(N - n_star), k in units of a* H* (scalar or array:
    all modes in one integration):
        Q' = P/H + w^2/(2 H^2) Q,
        P' = -3 P - k^2/(a^2 H) Q - (V'' + V' w/H + 3 w^2/2) Q/H - w^2/(2 H^2) P.
    Returns Q, P of shape (len(k), len(n_out))."""
    model = bg.model
    k = np.atleast_1d(np.asarray(k, float))
    m = k.size
    q_i = np.broadcast_to(np.asarray(q_i, complex), (m,))
    p_i = np.broadcast_to(np.asarray(p_i, complex), (m,))

    def f(n, y):
        q, p = y[:m], y[m:]
        ph, w = bg.state(n)
        v, dv = model.both(ph)
        h = np.sqrt((0.5*w*w + v)/3.0)
        a = np.exp(n - n_star)
        dq = p/h + w*w/(2*h*h)*q
        dp = (-3*p - k*k/(a*a*h)*q - (model.d2V(ph) + dv*w/h + 1.5*w*w)*q/h - w*w/(2*h*h)*p)
        return np.concatenate([dq, dp])

    n_out = np.atleast_1d(n_out)
    sol = solve_ivp(f, (n_i, np.max(n_out)), np.concatenate([q_i, p_i]).astype(complex), method="DOP853",
                    rtol=rtol, atol=1e-40, t_eval=n_out, max_step=0.01)
    if sol.status != 0:
        raise RuntimeError(sol.message)
    return sol.y[:m], sol.y[m:]


def qp_from_r(bg, n, r, dr):
    """Flat-gauge (Q, P) from the curvature mode R and dR/dN on the background: Q = R phi_N,
    P = H phi_N (dR/dN - eta R)  (from Q' = P/H + eps Q and phi_NN = phi_N (eps - eta))."""
    q = bg.dphidn(n)
    return r*q, bg.H(n)*q*(dr - bg.eta(n)*r)


# ------------------------------------------------------------------------------- noise of the band
def lattice_factor(nmax, dln=0.05):
    """Shell density of the lattice |n| <= nmax over the continuum, in bins of dln in ln |n|
    (E:langevin/scripts/ref_spec.py lattice_factor_fn, last bin cut at nmax). Returns f(ln n)."""
    r = np.arange(-nmax, nmax + 1)
    n2 = (r[:, None, None]**2 + r[None, :, None]**2 + r[None, None, :]**2).ravel()
    n2 = n2[(n2 > 0) & (n2 <= nmax*nmax)]
    u, c = np.unique(n2, return_counts=True)
    nn = np.sqrt(u)
    edges = np.arange(0.0, np.log(nmax) + dln + 1e-9, dln)
    lo, hi = np.exp(edges[:-1]), np.minimum(np.exp(edges[1:]), float(nmax))
    idx = np.clip(np.searchsorted(edges, np.log(nn), side="right") - 1, 0, len(lo) - 1)
    cnt = np.bincount(idx, weights=c, minlength=len(lo))
    ratio = cnt/(4*np.pi/3*(hi**3 - lo**3))

    def f(ln_n):
        i = np.floor(np.asarray(ln_n)/dln).astype(int)
        ok = (i >= 0) & (i < len(ratio)) & (np.asarray(ln_n) <= np.log(nmax))
        return np.where(ok, ratio[np.clip(i, 0, len(ratio) - 1)], 0.0)
    return f, (edges, ratio, nn, c)


def band_noise(case, bg, nmax, sigma=0.01, lattice=True, dn=2e-3, ngrid=None, scale=1.0, mode_bg=None,
               kick_at="end"):
    """Noise of the lattice band 1 <= |n| <= nmax of an M1 deck entering a patch at k = sigma a H.

    case: the entry of m1 results.json (n_star, delta_n, v_cmb, code.kref, code.h_star_planck ...);
    kick_at: the e-fold at which the covariance of a step's increment is evaluated. langevin() adds the
    increment AFTER the drift of the step, i.e. at the END of the step: "end" (default since m1 journal entry
    9) is consistent with that; "start" (the first version) applies the kick of e-fold N one step late, which
    in the stage phi_N ~ e^{0.5 N} lowers the linear response by the factor e^{-0.5 dn} (a first-order bias
    of the step, 1e-3 in sigma at dn = 2e-3, found through the far tail; test T4).
    bg: Background in the table from N*. Mode functions R, dR/dN: Mukhanov-Sasaki in the model
    background (E:sigw_model.ms_mode; the table background agrees with it to 2e-8 on the shell factors,
    m1 results `table_vs_model_shell_factor`). Returns the per-step arrays of langevin()."""
    import sigw_model as S
    if mode_bg is None:
        mode_bg = S.Background(S.Model(case["row"], case["delta_n"], case["w"]), case["D"], v_cmb=case["v_cmb"],
                               n_max=16.0)
    n_star, kref, hs = case["n_star"], case["code"]["kref"], case["code"]["h_star_planck"]

    def ln_n_of(n):          # ln |n| of the mode at k = sigma a H at e-fold n
        return np.log(sigma*np.exp(n - n_star)*mode_bg.H(n)/hs)

    from scipy.optimize import brentq
    n_a = brentq(lambda n: ln_n_of(n), n_star, n_star + 12.0, xtol=1e-12)
    n_b = brentq(lambda n: ln_n_of(n) - np.log(nmax), n_star, n_star + 14.0, xtol=1e-12)
    nsteps = int(np.ceil((n_b - n_a)/dn))
    ns = n_a + dn*np.arange(nsteps)
    grid = np.linspace(n_a, n_a + (nsteps + 1)*dn, ngrid or max(121, int((n_b - n_a)/0.02) + 1))
    cg = np.zeros((grid.size, 2, 2))
    pr = np.zeros(grid.size)
    for i, n in enumerate(grid):
        kappa = np.exp(ln_n_of(n))/kref
        r, d = S.ms_mode(mode_bg, kappa, [n])
        k = kappa*mode_bg.h_in
        q, p = qp_from_r(bg, n, r[0], d[0])
        c = k**3/(2*np.pi**2)*(1.0 - bg.eps(n))
        cg[i] = c*np.array([[abs(q)**2, (q*np.conj(p)).real], [(q*np.conj(p)).real, abs(p)**2]])
        pr[i] = c*abs(r[0])**2
    if kick_at not in ("start", "end"):
        raise ValueError(kick_at)
    ne = ns + (dn if kick_at == "end" else 0.0)            # where the increment of each step is evaluated
    fl = lattice_factor(nmax)[0](np.array([ln_n_of(n) for n in ns])) if lattice else np.ones(nsteps)
    cs = np.empty((nsteps, 2, 2))
    for a in range(2):
        for b in range(2):
            cs[:, a, b] = np.interp(ne, grid, cg[:, a, b])*fl*scale**2
    zrate = np.interp(ne, grid, pr)*fl*scale**2            # variance of zeta injected per e-fold
    steps = steps_from_cov(cs, dn, direction=+1.0, zrate=zrate)
    steps.update(n0=float(n_a), n_window_end=float(n_a + nsteps*dn), n_b=float(n_b), sigma=sigma,
                 var_lin=float(np.sum(zrate)*dn), grid=grid, pr_grid=pr, lattice=bool(lattice), kick_at=kick_at)
    return steps


def steps_from_cov(cs, dn, direction=+1.0, zrate=None):
    """Per-step factor L (symmetric square root of the covariance per e-fold), unit tilt vector e (the
    dominant noise direction, its phi component against the roll) and tilt profile ghat with
    sum ghat^2 dn = 1 (from zrate, else from the dominant eigenvalue)."""
    m = cs.shape[0]
    ls = np.zeros((m, 2, 2))
    es = np.zeros((m, 2))
    lam_max = np.zeros(m)
    for i in range(m):
        lam, u = np.linalg.eigh(cs[i])
        lam = np.clip(lam, 0.0, None)
        ls[i] = u @ np.diag(np.sqrt(lam)) @ u.T
        v = u[:, -1]
        if v[0] != 0:
            v = v*(-np.sign(v[0])*direction)
        es[i] = v
        lam_max[i] = lam[-1]
    g2 = lam_max if zrate is None else np.asarray(zrate, float)
    tot = np.sum(g2)*dn
    ghat = np.sqrt(g2/tot) if tot > 0 else np.zeros(m)
    return dict(L=ls, e=es, ghat=ghat, dn=float(dn))


# ------------------------------------------------------------------------------- the Langevin solver
def langevin(model, phi0, w0, steps, phi_end, n_real, rng, nu=0.0, dn_det=0.01, n_cap=40.0, wall=None,
             bridge=False, deterministic_after=True, tilt_fn=None):
    """First passage through phi_end of n_real patches started at (phi0, w0) at steps['n0'] (0 if absent).

    Noisy steps: RK4 drift plus the additive Ito increment sqrt(dn) L z, z shifted by nu ghat sqrt(dn) e
    (importance sampling; tilt_fn(phi) multiplies ghat per patch, for tilts that depend on the state: the
    weights stay exact because the shift of a step depends only on the state before it). wall: reflecting value of phi behind the start (flat-well tests); bridge: the
    Brownian-bridge crossing test inside a noisy step (pure diffusion in phi). After the last noisy step
    the patches are followed without noise (step dn_det, cubic-Hermite crossing) until phi_end or until
    n_cap e-folds after the start; patches that have not crossed return N = nan.
    Returns dict(N = e-fold of the crossing (absolute), S1, S2, ncross_noisy)."""
    s = 1.0 if phi0 < phi_end else -1.0
    n0 = float(steps.get("n0", 0.0))
    dn = steps["dn"]
    sq = np.sqrt(dn)
    ls, es, gh = steps["L"], steps["e"], steps["ghat"]
    phi = np.full(n_real, float(phi0))
    w = np.full(n_real, float(w0))
    fpt = np.full(n_real, np.nan)
    s1 = np.zeros(n_real)
    s2 = np.zeros(n_real)
    alive = np.arange(n_real)
    n = n0
    for i in range(ls.shape[0]):
        if alive.size == 0:
            break
        pa, wa = phi[alive], w[alive]
        pn, wn = rk4(model, pa, wa, dn)
        z0 = rng.standard_normal(alive.size)
        z1 = rng.standard_normal(alive.size)
        g = gh[i]*sq
        if tilt_fn is not None:              # state-dependent tilt profile (adapted: uses the state before the step)
            g = g*tilt_fn(pa)
        if nu != 0.0:
            z0 = z0 + nu*g*es[i, 0]
            z1 = z1 + nu*g*es[i, 1]
        s1[alive] += g*(es[i, 0]*z0 + es[i, 1]*z1)
        s2[alive] += g*g
        li = ls[i]
        pn = pn + sq*(li[0, 0]*z0 + li[0, 1]*z1)
        wn = wn + sq*(li[1, 0]*z0 + li[1, 1]*z1)
        if wall is not None:
            over = s*(pn - wall) < 0
            pn = np.where(over, 2*wall - pn, pn)
            wn = np.where(over, -wn, wn)
        d0 = s*(phi_end - pa)
        d1 = s*(phi_end - pn)
        hit = d1 <= 0
        tc = n + dn*d0/np.where(hit, d0 - d1, 1.0)
        if bridge:
            var = (li[0, 0]**2 + li[0, 1]**2)*dn
            nb = ~hit
            pb = np.zeros(alive.size)
            if var > 0:
                pb[nb] = np.exp(-2*d0[nb]*d1[nb]/var)
            bh = nb & (rng.random(alive.size) < pb)
            tc = np.where(bh, n + dn*d0/(d0 + d1), tc)
            hit = hit | bh
        fpt[alive[hit]] = tc[hit]
        phi[alive], w[alive] = pn, wn
        alive = alive[~hit]
        n += dn
    ncross_noisy = int(n_real - alive.size)
    state_end = (phi.copy(), w.copy())
    if deterministic_after:
        h = dn_det
        while alive.size and n - n0 < n_cap:
            pa, wa = phi[alive], w[alive]
            pn, wn = rk4(model, pa, wa, h)
            d0 = s*(phi_end - pa)
            d1 = s*(phi_end - pn)
            hit = d1 <= 0
            if np.any(hit):
                i = np.where(hit)[0]
                f0 = wa[i]/hubble(model, pa[i], wa[i])*h
                f1 = wn[i]/hubble(model, pn[i], wn[i])*h
                p0, p1 = pa[i], pn[i]
                t = d0[i]/(d0[i] - d1[i])
                for _ in range(8):
                    t2, t3 = t*t, t*t*t
                    val = ((2*t3 - 3*t2 + 1)*p0 + (t3 - 2*t2 + t)*f0 + (-2*t3 + 3*t2)*p1 + (t3 - t2)*f1 - phi_end)
                    der = ((6*t2 - 6*t)*p0 + (3*t2 - 4*t + 1)*f0 + (-6*t2 + 6*t)*p1 + (3*t2 - 2*t)*f1)
                    t = np.clip(t - val/der, 0.0, 1.0)
                fpt[alive[i]] = n + h*t
            phi[alive], w[alive] = pn, wn
            alive = alive[~hit]
            n += h
    return dict(N=fpt, S1=s1, S2=s2, ncross_noisy=ncross_noisy, state_end=state_end)


# ------------------------------------------------------------------------------- estimators
def mixture_weights(s1, s2, batch_nu, batch_n):
    """Balance-heuristic weights p/q_mix of samples pooled from batches (nu_j, n_j)."""
    nu = np.asarray(batch_nu, float)[:, None]
    frac = (np.asarray(batch_n, float)/np.sum(batch_n))[:, None]
    lq = nu*np.asarray(s1)[None, :] - 0.5*nu*nu*np.asarray(s2)[None, :]
    return np.exp(-logsumexp(lq, axis=0, b=frac))


def wmean(w, f):
    """Estimate (1/n) sum w f and its standard error (samples treated as independent draws of the mixture)."""
    x = w*f
    return float(np.mean(x)), float(np.std(x)/np.sqrt(x.size))


def wquantile(x, w, q):
    i = np.argsort(x)
    c = np.cumsum(w[i])
    return np.interp(np.asarray(q)*c[-1], c, x[i])


class FlatWellTilt:
    """Tilt profile of the flat-well test: the drift that conditions a patch on never leaving the well
    (ground state sin(pi x/2) of the well of width `width`, x = phi/width): in units of the noise per
    sqrt(e-fold) the shift is sqrt(2 D) (pi/2) cot(pi x/2) with D = 1/mu^2, mu = 1; capped near the exit."""

    def __init__(self, width, cap=20.0):
        self.width, self.cap = float(width), float(cap)

    def __call__(self, phi):
        x = np.clip(np.asarray(phi)/self.width, 1e-6, 1.0)
        return np.sqrt(2.0)*(np.pi/2)*np.minimum(1.0/np.tan(0.5*np.pi*x), self.cap)


# ------------------------------------------------------------------------------- parallel batches
def _chunk(args):
    (rows, table_file, v_offset, phi0, w0, steps, phi_end, n, seed, nu, kw) = args
    kw = dict(kw)
    if kw.get("tilt_fn") == "flat_well_ground_state":
        kw["tilt_fn"] = FlatWellTilt(phi0)
    model = TableModel(table_file, v_offset, rows=rows)
    rng = np.random.default_rng(seed)
    out = langevin(model, phi0, w0, steps, phi_end, n, rng, nu=nu, **kw)
    return out["N"], out["S1"], out["S2"]


def run_batches(table, v_offset, phi0, w0, steps, phi_end, nus, n_per, workers=1, seed=1, chunk=100000,
                rows=None, **kw):
    """Batches of n_per patches for every tilt nu in nus, in chunks over `workers` processes.
    Returns dict(N, S1, S2, nu (per sample), w (mixture weights), batch_nu, batch_n)."""
    from concurrent.futures import ProcessPoolExecutor
    keep = {k: steps[k] for k in ("L", "e", "ghat", "dn", "n0") if k in steps}
    jobs, lab = [], []
    ss = np.random.SeedSequence(seed)
    for nu in nus:
        nch = max(1, int(np.ceil(n_per/chunk)))
        for sd in ss.spawn(nch):
            jobs.append((rows, table, v_offset, phi0, w0, keep, phi_end, n_per//nch, sd, float(nu), kw))
            lab.append(float(nu))
    if workers > 1:
        with ProcessPoolExecutor(workers) as pool:
            res = list(pool.map(_chunk, jobs))
    else:
        res = [_chunk(j) for j in jobs]
    n_ = np.concatenate([r[0] for r in res])
    s1 = np.concatenate([r[1] for r in res])
    s2 = np.concatenate([r[2] for r in res])
    nu_s = np.concatenate([np.full(r[0].size, x) for r, x in zip(res, lab)])
    bnu = sorted(set(lab))
    bn = [int(np.sum(nu_s == x)) for x in bnu]
    return dict(N=n_, S1=s1, S2=s2, nu=nu_s, w=mixture_weights(s1, s2, bnu, bn), batch_nu=bnu, batch_n=bn)


def m1_case(results_json, tag, inputs_dir, n_end_after_star=12.0):
    """Model, table background and start data of an M1 amplitude (entry `tag` of m1 results.json)."""
    import json
    case = json.load(open(results_json))[tag]
    table = os.path.join(inputs_dir, "p" + tag, case["table"]["file"])
    model = TableModel(table, case["code"]["v0"])
    phi0, w0 = SQ8PI*case["code"]["phi0"], SQ8PI*case["code"]["pi0"]
    n_e = case["n_star"] + n_end_after_star
    bg = Background(model, phi0, w0, case["n_star"], n_e + 0.5)
    return dict(case=case, table=table, model=model, bg=bg, n_e=n_e, phi_end=float(bg.state(n_e)[0]))
