"""One-patch (separate-universe) references for F8: first passage through a quantum well.

Reference solutions only (decision 0010): zero-dimensional Langevin equations and closed forms;
nothing here evolves a field on a lattice.

Units: x = (phi - phi_exit)/Dphi (exit at x = 0, reflecting wall at x = 1), time in e-folds N
counted from N* (the box's initial slice), H constant (the flat well has eps1 ~ 0; the slope
after the exit has eps = beta^2/2 = 5e-9 for the deck), mu = 2 sqrt2 pi Dphi/H.

Exact results (P17 = 1707.00537v3 PBH.tex; P21 = 2101.05741v3 USRStochastic.tex):
  - flat well, white noise of variance 2/mu^2 per e-fold in x (P21 L228-232 with y = 0):
    PDF P(N; x) = (2 pi/mu^2) sum_n (n+1/2) sin[(n+1/2) pi x] exp[-pi^2 (n+1/2)^2 N/mu^2]
    (P17 L552-555, P21 L507-511); <N> = mu^2 x (1 - x/2) (P17 L640); <dN^2> = (2 + x(x-2)) mu^2
    <N>/3 (P21 L504); tail rate pi^2/(4 mu^2) (P17 L574-577), the same for y_in > 0 (P21 L641);
  - tilted well (constant drift v towards x = 0): lowest rate D k0^2 + v^2/(4D), D = 1/mu^2,
    tan k0 = -2 D k0/v [BACKGROUND, DESIGN.md section 3].

Langevin references:
  - white(): phase-space Langevin of P21 L228-232 (+ optional tilt), Euler-Maruyama with the
    Brownian-bridge crossing test at the absorbing end and reflection at x = 1 (exact limits);
  - lattice_noise() + box_like(): the same patch driven by the box's own noise: the sum over the
    box's shells |n|^2 <= nmax2 of the massless de Sitter mode functions, coarse-grained with the
    window W = (1 + tanh[s ln(sigma a H/k)])/2 of paper B (frozen draws: one complex Gaussian per
    shell and patch, which for one-point statistics equals the lattice sum, see DESIGN.md 4), on
    the deck's potential (flat well with C2 edges, slope beta, wall gamma). Two variants:
      R1 "separate universe": kicks W' dphi_k on x and W' dphi_k' on dx/dN, no gradient term;
      R2 "linear-exact": R1 plus the per-shell gradient term -W (k/aH)^2 dphi_k on dx/dN, so that
         for a free field the patch is exactly sum_k W dphi_k (what the lattice holds).
"""
import numpy as np

# ------------------------------------------------------------------ exact, flat and tilted well


def flat_pdf(n_efolds, mu, x=1.0, nterms=400):
    n = np.arange(nterms)[:, None]
    lam = np.pi**2*(n + 0.5)**2/mu**2
    t = (2*np.pi/mu**2)*(n + 0.5)*np.sin((n + 0.5)*np.pi*x)*np.exp(-lam*np.atleast_1d(n_efolds)[None, :])
    return t.sum(axis=0)


def flat_survival(n_efolds, mu, x=1.0, nterms=400):
    n = np.arange(nterms)[:, None]
    lam = np.pi**2*(n + 0.5)**2/mu**2
    t = 2.0/(np.pi*(n + 0.5))*np.sin((n + 0.5)*np.pi*x)*np.exp(-lam*np.atleast_1d(n_efolds)[None, :])
    return t.sum(axis=0)


def flat_moments(mu, x=1.0):
    mean = mu**2*x*(1 - x/2)
    var = (2 + x*(x - 2))*mu**2*mean/3.0
    return mean, var


def tilted_rate(mu, v):
    from scipy.optimize import brentq
    d = 1.0/mu**2
    if v == 0.0:
        return np.pi**2*d/4.0
    k0 = brentq(lambda k: np.tan(k) + 2.0*d*k/v, np.pi/2 + 1e-12, np.pi - 1e-12)
    return d*k0**2 + v**2/(4.0*d)


# ------------------------------------------------------------------ white-noise Langevin


def white(mu, n_patch, x0=1.0, y0=0.0, v=0.0, dn=1e-3, n_max=40.0, seed=1, chunk=200000):
    """First-passage e-folds at x = 0 of dx = (-3y - v) dN + (sqrt2/mu) dW, dy = -3y dN,
    reflecting at x = 1. Returns the array of first-passage times (inf if not reached)."""
    rng = np.random.default_rng(seed)
    d = 1.0/mu**2
    out = np.full(n_patch, np.inf)
    for c0 in range(0, n_patch, chunk):
        m = min(chunk, n_patch - c0)
        x = np.full(m, float(x0))
        idx = np.arange(m)
        n = 0.0
        y = float(y0)
        while idx.size and n < n_max:
            dx = (-3*y - v)*dn + np.sqrt(2*d*dn)*rng.standard_normal(idx.size)
            x1 = x + dx
            x1 = np.where(x1 > 1.0, 2.0 - x1, x1)           # reflecting wall
            hit = x1 <= 0.0
            # Brownian-bridge test: crossing inside the step although both ends are positive
            p = np.exp(-np.maximum(x, 0)*np.maximum(x1, 0)/(d*dn))
            hit |= rng.random(idx.size) < p
            n += dn
            y *= np.exp(-3*dn)
            out[c0 + idx[hit]] = n - 0.5*dn
            keep = ~hit
            x, idx = x1[keep], idx[keep]
    return out


# ------------------------------------------------------------------ lattice noise of the box


def shell_table(nmax2):
    """Distinct |n|^2 (0 < |n|^2 <= nmax2) and the number M of lattice vectors (full sphere)."""
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    r = np.arange(-nmax, nmax + 1)
    n2 = (r[:, None, None]**2 + r[None, :, None]**2 + r[None, None, :]**2).ravel()
    n2 = n2[(n2 >= 1) & (n2 <= nmax2)]
    s, m = np.unique(n2, return_counts=True)
    return s, m


def dsmode(k, n_efolds):
    """Massless de Sitter mode in units of H (a* = 1 at N = 0, H = 1): dphi_k(N) and dphi_k/dN.
    dphi = (1/sqrt(2k^3)) (1 + i k tau) exp(-i k tau), tau = -exp(-N)."""
    tau = -np.exp(-n_efolds)
    kt = k*tau
    pre = 1.0/np.sqrt(2.0*k**3)
    f = pre*(1 + 1j*kt)*np.exp(-1j*kt)
    # d/dN = -tau d/dtau ; d/dtau [(1 + i k tau) e^{-ik tau}] = k^2 tau e^{-ik tau}
    fn = -tau*pre*(k*kt)*np.exp(-1j*kt)
    return f, fn


def window(k, n_efolds, sigma, sharp):
    arg = sharp*np.log(sigma*np.exp(n_efolds)/k)
    w = 0.5*(1 + np.tanh(arg))
    wn = 0.5*sharp/np.cosh(arg)**2
    return w, wn


def lattice_noise(mu, nmax2, sigma, sharp, n_grid):
    """Per-shell complex coefficients, in x units, on the e-fold grid n_grid:
    kx = W' dphi c, kp = W' dphi_N c, gr = -W (k/aH)^2 dphi c, lin = W dphi c, with
    c = sqrt(2 M / L^3)/Dphi so that Re[(.) A] with E|A|^2 = 1 has the lattice variance.
    Box length L = 2 pi/sigma (L k_sigma* = 2 pi, a* = 1, H = 1); Dphi/H = mu/(2 sqrt2 pi)."""
    s, m = shell_table(nmax2)
    k = sigma*np.sqrt(s)
    length = 2*np.pi/sigma
    dphi_over_h = mu/(2*np.sqrt(2)*np.pi)
    c = np.sqrt(2.0*m/length**3)/dphi_over_h
    nn = np.asarray(n_grid)[:, None]
    f, fn = dsmode(k[None, :], nn)
    w, wn = window(k[None, :], nn, sigma, sharp)
    kah2 = (k[None, :]*np.exp(-nn))**2
    return dict(s=s, m=m, k=k, kx=wn*f*c, kp=wn*fn*c, gr=-w*kah2*f*c, lin=w*f*c,
                linp=(wn*f + w*fn)*c)


def linear_variances(mu, nmax2, sigma, sharp, n_grid, dn=None):
    """Variance in x of a free field: R2 (exact lattice: sum W^2 |dphi|^2 c^2/2 ... with the
    complex-Gaussian convention, Var = sum |lin|^2/2), and R1 (gradient-free kicks): the response
    g(N) = int [kx + (1 - exp(-3(N - N')))/3 kp] dN', Var = sum |g|^2/2."""
    n_grid = np.asarray(n_grid)
    tab = lattice_noise(mu, nmax2, sigma, sharp, n_grid)
    var2 = 0.5*np.sum(np.abs(tab["lin"])**2, axis=1)
    # R1: integrate x' = p + kx, p' = -3 p + kp per shell (linear, complex), trapezoid-free RK4 on grid
    h = np.diff(n_grid)
    # the initial slice of the box (slice_window = true): the IR field W dphi and its e-fold
    # derivative (W dphi)' at N*, the same draws as the kicks
    x = tab["lin"][0].copy()
    p = (tab["lin"][0]*0 + tab["linp"][0] - tab["kx"][0]).copy()   # p = W dphi' (x' = p + kx)
    var1 = [0.5*np.sum(np.abs(x)**2)]
    for i in range(len(h)):
        a = tab["kx"][i]; b = tab["kp"][i]; a1 = tab["kx"][i + 1]; b1 = tab["kp"][i + 1]
        am = 0.5*(a + a1); bm = 0.5*(b + b1)
        def rhs(xx, pp, kxv, kpv):
            return pp + kxv, -3*pp + kpv
        k1 = rhs(x, p, a, b)
        k2 = rhs(x + 0.5*h[i]*k1[0], p + 0.5*h[i]*k1[1], am, bm)
        k3 = rhs(x + 0.5*h[i]*k2[0], p + 0.5*h[i]*k2[1], am, bm)
        k4 = rhs(x + h[i]*k3[0], p + h[i]*k3[1], a1, b1)
        x = x + h[i]*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0])/6
        p = p + h[i]*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1])/6
        var1.append(0.5*np.sum(np.abs(x)**2))
    return var2, np.array(var1)


# ------------------------------------------------------------------ the deck's potential


def s5(u):
    u = np.clip(u, 0.0, 1.0)
    return u**3*(10 - 15*u + 6*u*u)


def s5_int(u):
    """Integral of s5 from 0 to u (u clipped below at 0; linear continuation above 1)."""
    uc = np.clip(u, 0.0, 1.0)
    val = uc**4*(2.5 - 3*uc + uc*uc)
    return val + np.maximum(u - 1.0, 0.0)


def potential_x(x, beta_over_dphi, gamma_over_dphi, wedge, tilt_over_dphi=0.0):
    """V'/V0 and V/V0 - 1 as functions of x (Planck units, V0 = 3 H^2), slopes in units of Dphi:
    exit side x < 0: V'/V0 = beta s5(-x/wedge); wall x > 1: V'/V0 = gamma s5((x-1)/wedge).
    Returns (dv_over_v0_per_dphi, v_over_v0_minus_1): dV/dx / V0 and V/V0 - 1."""
    ue = -x/wedge
    uw = (x - 1.0)/wedge
    dv = beta_over_dphi*s5(ue) + gamma_over_dphi*s5(uw)          # dV/dx / V0 (both > 0)
    v = -beta_over_dphi*wedge*s5_int(ue) + gamma_over_dphi*wedge*s5_int(uw)
    # optional constant tilt everywhere (candidate b): dV/dx / V0 += tilt, V/V0 += tilt x
    dv = dv + tilt_over_dphi
    v = v + tilt_over_dphi*x
    return dv, v


def box_like(mu, nmax2, sigma, sharp, n_patch, beta, gamma, wedge, x0=1.0, p0=0.0,
             n_end=5.0, dn=2e-3, seed=7, variant="R1", chunk=20000, n_out=None, tilt=0.0):
    """Patches driven by the box's lattice noise on the deck's potential (H constant).
    beta, gamma: slopes V'/V0 in Mpl^-1; Dphi = mu H/(2 sqrt2 pi), H = 1e-5 Mpl.
    Equations in e-folds: x' = p + kx-noise, p' = -3 p - 3 (dV/dx)/V0 + kp-noise (+ gr for R2).
    Returns dict with x, p at the times n_out (default: [n_end]) and the first e-fold at which
    x < 0 (inf if never)."""
    hub = 1.0e-5
    dphi = mu*hub/(2*np.sqrt(2)*np.pi)
    # in the x equation the force is (V'/H^2)/Dphi = 3 (V'/V0)/Dphi (V0 = 3 H^2, Mpl = 1)
    fb, fg, ft = 3*beta/dphi, 3*gamma/dphi, 3*tilt/dphi   # tilt: V'/V0 in Mpl^-1 everywhere
    n_out = [n_end] if n_out is None else list(n_out)
    steps = int(round(n_end/dn))
    grid = np.linspace(0.0, steps*dn, 2*steps + 1)          # RK4 stage grid (half steps)
    tab = lattice_noise(mu, nmax2, sigma, sharp, grid)
    rng = np.random.default_rng(seed)
    res_x = {t: np.full(n_patch, np.nan) for t in n_out}
    res_p = {t: np.full(n_patch, np.nan) for t in n_out}
    first = np.full(n_patch, np.inf)
    nsh = tab["k"].size
    for c0 in range(0, n_patch, chunk):
        m = min(chunk, n_patch - c0)
        amp = (rng.standard_normal((nsh, m)) + 1j*rng.standard_normal((nsh, m)))/np.sqrt(2.0)
        nx = (tab["kx"] @ amp).real                         # (2 steps + 1, m)
        np_ = (tab["kp"] @ amp).real
        if variant == "R2":
            np_ += (tab["gr"] @ amp).real
        # initial slice: IR field W dphi and p = W dphi_N at N* with the same draws
        x = float(x0) + (tab["lin"][0] @ amp).real
        p = float(p0) + ((tab["linp"][0] - tab["kx"][0]) @ amp).real
        fst = np.full(m, np.inf)

        def force(xx):
            return fb*s5(-xx/wedge) + fg*s5((xx - 1.0)/wedge) + ft

        for i in range(steps):
            j = 2*i
            def rhs(xx, pp, jj):
                return pp + nx[jj], -3*pp - force(xx) + np_[jj]
            k1 = rhs(x, p, j)
            k2 = rhs(x + 0.5*dn*k1[0], p + 0.5*dn*k1[1], j + 1)
            k3 = rhs(x + 0.5*dn*k2[0], p + 0.5*dn*k2[1], j + 1)
            k4 = rhs(x + dn*k3[0], p + dn*k3[1], j + 2)
            x = x + dn*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0])/6
            p = p + dn*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1])/6
            t = (i + 1)*dn
            newly = (x < 0.0) & ~np.isfinite(fst)
            fst[newly] = t
            for to in n_out:
                if abs(t - to) <= 0.5*dn*(1 + 1e-9):   # nearest step (a time half-way gets the later step)
                    res_x[to][c0:c0 + m] = x
                    res_p[to][c0:c0 + m] = p
        first[c0:c0 + m] = fst
    return dict(x=res_x, p=res_p, first=first, n_shells=nsh)
