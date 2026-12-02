"""The two potentials of arXiv:2604.03628 (Case I and the large-NG row of its table, P:L390-436) reconstructed
from eta_H(N) with the exact Hamilton-Jacobi relations (JOURNAL.md entry 1), in Planck units and in the units of
the code; the cubic-Hermite table the code reads and its twin; Mukhanov-Sasaki spectra in either background.

Nothing here is a simulation code: ordinary differential equations of the homogeneous background and of the
linear modes, and the files AthenaK reads (decision 0010).

Sources (read as text in kb-data/raw/arxiv, never copied): P = 2604.03628v2 main.tex, U = 2410.23942v3 main.tex.
  eta template U:L148-156 (join width dN_j = 0.5, U:L178; N_in = 0, U:L159); rows P:L398-429; CR phase one e-fold
  P:L391, stage IV eta ~ 0 P:L445; reconstruction U:L246-257; anchor phi = 3.5, dphi/dN = -0.11, V = 3.2e-9 at
  N_CMB (U:L260-264); Mukhanov-Sasaki with Bunch-Davies data U:L312-337; k_ref = a H at N_in (P:L385).
Units of the code (as nrpic.sf_inflation.code_case): G = c = 1, time unit 1/H* (H* = H(N*)), a(N*) = 1,
phi_code = -phi/sqrt(8 pi) (flipped: Pi > 0), V_code = V/(8 pi H*^2).
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

SQ8PI = np.sqrt(8.0*np.pi)
EPS_CMB = 0.5*0.11**2          # U:L264
PHI_CMB = 3.5                  # U:L260
V_CMB = 3.2e-9                 # U:L261

ROWS = {
    # name: eta per stage, offsets of the joins after N_end (besides N_in = 0 and N_end = Delta N),
    #       table row Delta N = a + b log10 P_max (P:L402-405, P:L424-428)
    "caseI": dict(etas=[0.0, 3.5, -0.5], extra=[], row=(2.6, 0.29)),
    "largeNG": dict(etas=[0.0, 8.0, -5.0, 0.0], extra=[1.0], row=(0.86, 0.088)),
}


def delta_n_row(name, pmax):
    a, b = ROWS[name]["row"]
    return a + b*np.log10(pmax)


class Model:
    """eta_H(N) of one row: stages eta_1 = 0, eta_2, ...; joins at N_in = 0, N_end = Delta N, N_end + extra;
    tanh joins of one width w (generalised template, JOURNAL entry 1 eq. 3)."""

    def __init__(self, name, delta_n, w=0.5):
        r = ROWS[name]
        self.name, self.delta_n, self.w = name, float(delta_n), float(w)
        self.etas = np.array(r["etas"], float)
        self.joins = np.array([0.0, delta_n] + [delta_n + x for x in r["extra"]], float)
        self.jumps = np.diff(self.etas)

    def eta(self, n):
        n = np.asarray(n, float)
        out = np.zeros_like(n)
        for nj, dj in zip(self.joins, self.jumps):
            out = out + 0.5*dj*(1.0 + np.tanh((n - nj)/self.w))
        return out

    def deta(self, n):
        n = np.asarray(n, float)
        out = np.zeros_like(n)
        for nj, dj in zip(self.joins, self.jumps):
            out = out + 0.5*dj/self.w/np.cosh((n - nj)/self.w)**2
        return out


class Background:
    """The trajectory of a Model in Planck units from the anchor at N_CMB = -D (U:L260-264) to n_max:
    dln eps/dN = 2(eps - eta), dln H/dN = -eps, dphi/dN = -sqrt(2 eps), ln V from eq. (2) of entry 1.
    a = exp(N) (a = 1 at N_in = 0), so k_ref = H(0)."""

    def __init__(self, model, D, n_max=14.0, n_min=-14.0, rtol=1e-12, atol=1e-14, eps_cmb=EPS_CMB,
                 v_cmb=V_CMB):
        self.model, self.D = model, float(D)
        self.n_cmb = -self.D
        h2 = v_cmb/(3.0 - eps_cmb)
        y0 = [np.log(eps_cmb), 0.5*np.log(h2), PHI_CMB, np.log(v_cmb)]
        kw = dict(method="DOP853", rtol=rtol, atol=atol, dense_output=True, max_step=0.01)

        def end(n, y):          # stop before inflation ends (eps -> 1): only N <~ 8 is ever used
            return y[0] - np.log(0.5)
        end.terminal = True
        self.fwd = solve_ivp(self._rhs, (self.n_cmb, n_max), y0, events=end, **kw)
        self.bwd = solve_ivp(self._rhs, (self.n_cmb, min(n_min, self.n_cmb - 1.0)), y0, **kw)
        for s in (self.fwd, self.bwd):
            if s.status not in (0, 1):
                raise RuntimeError(s.message)
        self.n_max, self.n_min = float(self.fwd.t[-1]), min(n_min, self.n_cmb - 1.0)
        self.h_in = float(self.H(0.0))

    def _y(self, n):
        n = np.asarray(n, float)
        if n.ndim == 0:
            return (self.fwd if n >= self.n_cmb else self.bwd).sol(n)
        out = np.empty((4, n.size))
        f = n >= self.n_cmb
        if f.any():
            out[:, f] = self.fwd.sol(n[f])
        if (~f).any():
            out[:, ~f] = self.bwd.sol(n[~f])
        return out

    def _rhs(self, n, y):
        e = np.exp(y[0])
        et = self.model.eta(n)
        return [2.0*(e - et), -e, -np.sqrt(2.0*e), -2.0*e*(3.0 - et)/(3.0 - e)]

    def eps(self, n):
        return np.exp(self._y(n)[0])

    def H(self, n):
        return np.exp(self._y(n)[1])

    def phi(self, n):
        return self._y(n)[2]

    def eta(self, n):
        return self.model.eta(n)

    def lnV(self, n):
        return self._y(n)[3]

    def kah(self, kappa, n):
        """k/(aH) of the wave number kappa k_ref at e-fold n."""
        return kappa*self.h_in*np.exp(-np.asarray(n, float))/self.H(n)


class TableBackground:
    """The homogeneous background integrated in the TABLE potential (code units, Hermite twin), in e-folds
    from N* with the trajectory's (phi_code, dphi_code/dN) at N*; H in Planck units through H*.
    phi'' = -(3 - eps)(phi' + V'/(8 pi V)), eps = 4 pi phi'^2, H^2 = 8 pi V/(3 - eps) (code units)."""

    def __init__(self, table, cu, n_max, rtol=1e-12, atol=1e-16):
        self.t, self.cu, self.n_star = table, cu, cu.n_star
        y0 = [cu.phi0, cu.dphidn0, 0.0]
        self.sol = solve_ivp(self._rhs, (self.n_star, n_max), y0, method="DOP853", rtol=rtol, atol=atol,
                             dense_output=True, max_step=0.005)
        if self.sol.status != 0:
            raise RuntimeError(self.sol.message)
        self.h_in = cu.bg.h_in      # wave numbers stay in units of the MODEL's k_ref (same k per shell)
        self.n_min = self.n_star

    def _rhs(self, n, y):
        p, q = y[0], y[1]
        v, dv = self.t.eval(p)
        e = 4.0*np.pi*q*q
        return [q, -(3.0 - e)*(q + dv/(8.0*np.pi*v)), -e]

    def state(self, n):
        p, q, lnh = self.sol.sol(n)
        v, dv = self.t.eval(p)
        e = 4.0*np.pi*q*q
        eta = e + (3.0 - e)*(1.0 + dv/(8.0*np.pi*v*q))
        return dict(phi=p, dphidn=q, eps=e, eta=eta, H=self.cu.h_star*np.exp(lnh), V=v, dV=dv)

    def eps(self, n):
        return self.state(n)["eps"]

    def eta(self, n):
        return self.state(n)["eta"]

    def H(self, n):
        return self.state(n)["H"]

    def kah(self, kappa, n):
        return kappa*self.h_in*np.exp(-np.asarray(n, float))/self.H(n)


# ------------------------------------------------------------------------- Mukhanov-Sasaki
def bunch_davies(bg, kappa, n_i):
    """R and dR/dN at e-fold n_i (a = e^N, k = kappa k_ref = kappa H_in): v = exp(-ik tau)(1 - i/(k tau))/sqrt(2k),
    tau = -1/((1 - eps) a H), z = a sqrt(2 eps), z_tau = a H z (1 + eps - eta) (as nrpic.sf_inflation)."""
    e, h, et = bg.eps(n_i), bg.H(n_i), bg.eta(n_i)
    a = np.exp(n_i)
    k = kappa*bg.h_in
    ah = a*h
    tau = -1.0/((1.0 - e)*ah)
    ph = np.exp(-1j*k*tau)/np.sqrt(2.0*k)
    v = ph*(1.0 - 1j/(k*tau))
    dv = -1j*k*v + ph*1j/(k*tau*tau)
    z = a*np.sqrt(2.0*e)
    dz = ah*z*(1.0 + e - et)
    return v/z, (dv/z - v*dz/z**2)/ah


def ms_mode(bg, kappa, n_out, kstart=200.0, n_floor=None, rtol=1e-10, init=None):
    """R_k, dR_k/dN (Planck units, a = e^N) at the e-folds n_out (increasing) from Bunch-Davies data where
    k/aH = kstart (or at n_floor if later, or at n_out[0] if k/aH < kstart there is impossible); with
    init = (n_i, R, dR/dN) from that state instead.  R_NN + (3 + eps - 2 eta) R_N + (k/aH)^2 R = 0."""
    n_out = np.atleast_1d(np.asarray(n_out, float))
    if init is not None:
        n_i, r0, d0 = init
    else:
        lo = n_floor if n_floor is not None else bg.n_min + 0.5
        if bg.kah(kappa, n_out[0]) >= kstart:
            n_i = n_out[0]
        else:
            f = lambda n: np.log(bg.kah(kappa, n)/kstart)
            n_i = brentq(f, lo, n_out[0]) if f(lo) > 0 else lo
        r0, d0 = bunch_davies(bg, kappa, n_i)
    k = kappa*bg.h_in

    def rhs(n, y):
        e, et, h = bg.eps(n), bg.eta(n), bg.H(n)
        q2 = (k*np.exp(-n)/h)**2
        fr = 3.0 + e - 2.0*et
        return [y[2], y[3], -fr*y[2] - q2*y[0], -fr*y[3] - q2*y[1]]

    if n_out[-1] <= n_i:
        return np.full(n_out.size, r0), np.full(n_out.size, d0)
    t_eval = n_out[n_out > n_i]
    sol = solve_ivp(rhs, (n_i, n_out[-1]), [r0.real, r0.imag, d0.real, d0.imag], method="DOP853",
                    t_eval=t_eval, rtol=rtol, atol=1e-40)
    if sol.status != 0:
        raise RuntimeError(sol.message)
    r = np.empty(n_out.size, complex)
    d = np.empty(n_out.size, complex)
    m = n_out <= n_i
    r[m], d[m] = r0, d0
    r[~m] = sol.y[0] + 1j*sol.y[1]
    d[~m] = sol.y[2] + 1j*sol.y[3]
    return r, d


def power(bg, kappas, n_late, **kw):
    """P_R(k) = k^3 |R|^2/(2 pi^2) at n_late for k = kappa k_ref."""
    out = []
    for kap in np.atleast_1d(kappas):
        r, _ = ms_mode(bg, kap, [n_late], **kw)
        k = kap*bg.h_in
        out.append(k**3*abs(r[0])**2/(2*np.pi**2))
    return np.array(out)


def power_table(bg, tb, kappas, n_late):
    """P_R at n_late with the modes of the MODEL background up to N* (the state the mode file holds) and the
    TABLE background from N* on (what the code's lockstep integrates)."""
    out = []
    for kap in np.atleast_1d(kappas):
        r0, d0 = ms_mode(bg, kap, [tb.n_star])
        r, _ = ms_mode(tb, kap, [n_late], init=(tb.n_star, r0[0], d0[0]))
        k = kap*bg.h_in
        out.append(k**3*abs(r[0])**2/(2*np.pi**2))
    return np.array(out)


def late_n(model):
    """An e-fold by which the band's modes are frozen: 6 e-folds after the last join."""
    return float(model.joins[-1] + 6.0)


def peak(bg, n_late=None, lo=0.3, hi=40.0, ngrid=25, iters=22, pfun=None):
    """Maximum of P_R over k: grid in ln k, then a golden refinement around the best point (to 1e-5 in ln k)."""
    n_late = late_n(bg.model) if n_late is None else n_late
    pf = pfun if pfun is not None else (lambda kk: power(bg, kk, n_late))
    kk = np.exp(np.linspace(np.log(lo), np.log(hi), ngrid))
    pp = pf(kk)
    i = int(np.argmax(pp))
    a, b = np.log(kk[max(i - 1, 0)]), np.log(kk[min(i + 1, ngrid - 1)])
    g = (np.sqrt(5.0) - 1.0)/2.0
    c, d = b - g*(b - a), a + g*(b - a)
    fc, fd = pf(np.exp(c))[0], pf(np.exp(d))[0]
    for _ in range(iters):
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - g*(b - a)
            fc = pf(np.exp(c))[0]
        else:
            a, c, fc = c, d, fd
            d = a + g*(b - a)
            fd = pf(np.exp(d))[0]
    km = np.exp(0.5*(a + b))
    return float(km), float(pf(km)[0])


def solve_D(name, delta_n, target, w=0.5, lo=0.5, hi=80.0):
    """D = N_in - N_CMB such that the tree-level peak equals target at this Delta N (entry 1.3)."""
    model = Model(name, delta_n, w)
    f = lambda d: np.log10(peak(Background(model, d))[1]/target)
    flo, fhi = f(lo), f(hi)
    if flo*fhi > 0:
        return None, (flo, fhi)
    return brentq(f, lo, hi, xtol=1e-6), (flo, fhi)


# ------------------------------------------------------------------------------ code units
class CodeUnits:
    """The trajectory in the units of the code from N* (a = 1, H = 1 there), integrated again from N* in both
    directions with u = V_code - V0 carried exactly (entry 1.3): y = (ln eps, ln(H/H*), phi_code, u)."""

    def __init__(self, bg, n_star=-2.0, n_lo=None, n_hi=None, rtol=1e-13):
        self.bg, self.n_star = bg, float(n_star)
        self.h_star = float(bg.H(n_star))
        self.eps_star = float(bg.eps(n_star))
        self.v0 = (3.0 - self.eps_star)/(8.0*np.pi)
        self.kref = float(np.exp(-n_star)*bg.h_in/self.h_star)        # k_ref in units of a* H*
        self.phi0 = float(-bg.phi(n_star)/SQ8PI)
        self.dphidn0 = float(np.sqrt(2.0*self.eps_star)/SQ8PI)
        self.pi0 = self.dphidn0                                          # Pi = (H/H*) dphi_code/dN, H = H* at N*
        n_lo = n_star - 1.0 if n_lo is None else n_lo
        n_hi = bg.n_max - 0.5 if n_hi is None else n_hi
        y0 = [np.log(self.eps_star), 0.0, self.phi0, 0.0]
        kw = dict(method="DOP853", rtol=rtol, atol=1e-18, dense_output=True, max_step=0.005)
        self.fwd = solve_ivp(self._rhs, (n_star, n_hi), y0, **kw)
        self.bwd = solve_ivp(self._rhs, (n_star, n_lo), y0, **kw)
        self.n_lo, self.n_hi = n_lo, n_hi

    def _rhs(self, n, y):
        e = np.exp(y[0])
        et = self.bg.model.eta(n)
        h2 = np.exp(2.0*y[1])
        return [2.0*(e - et), -e, np.sqrt(2.0*e)/SQ8PI, -2.0*e*(3.0 - et)*h2/(8.0*np.pi)]

    def y(self, n):
        n = np.atleast_1d(np.asarray(n, float))
        out = np.empty((4, n.size))
        f = n >= self.n_star
        if f.any():
            out[:, f] = self.fwd.sol(n[f])
        if (~f).any():
            out[:, ~f] = self.bwd.sol(n[~f])
        return out

    def phi_code(self, n):
        return self.y(n)[2]

    def v_minus_v0(self, n):
        return self.y(n)[3]

    def dv_code(self, n):
        y = self.y(n)
        e = np.exp(y[0])
        return -np.sqrt(2.0*e)*(3.0 - self.bg.model.eta(n))*np.exp(2.0*y[1])/SQ8PI

    def n_of_phi(self, phis):
        """Inverse of phi_code(N) (increasing) by Newton from a fine interpolation."""
        if not hasattr(self, "_grid"):
            ng = np.linspace(self.n_lo, self.n_hi, 200001)
            self._grid = (ng, self.phi_code(ng))
        ng, pg = self._grid
        n = np.interp(phis, pg, ng)
        for _ in range(8):
            y = self.y(n)
            dp = np.sqrt(2.0*np.exp(y[0]))/SQ8PI
            n = n - (y[2] - phis)/dp
            n = np.clip(n, self.n_lo, self.n_hi)
        return n

    def length(self, kmin_over_kref=0.22):
        """Box L_code with 2 pi/L = kmin_over_kref k_ref (U:L478)."""
        return 2.0*np.pi/(kmin_over_kref*self.kref)

    def time_of_n(self, n):
        """Code time t(N) = int dN/(H/H*) from N*."""
        n = np.atleast_1d(np.asarray(n, float))
        out = []
        for x in n:
            s = solve_ivp(lambda m, t: [np.exp(-self.y(m)[1, 0])], (self.n_star, x), [0.0], rtol=1e-11,
                          atol=1e-14)
            out.append(s.y[0, -1])
        return np.array(out)


def table_nodes(cu, n_lo, n_hi, h):
    """Equally spaced phi_code nodes covering [phi(n_lo), phi(n_hi)], one node at phi(N*) exactly."""
    p_lo, p_hi = cu.phi_code(n_lo)[0], cu.phi_code(n_hi)[0]
    m0 = int(np.ceil((cu.phi0 - p_lo)/h))
    m1 = int(np.ceil((p_hi - cu.phi0)/h))
    return cu.phi0 + h*np.arange(-m0, m1 + 1), m0


def write_table(path, cu, n_lo, n_hi, h, header=""):
    phis, m0 = table_nodes(cu, n_lo, n_hi, h)
    ns = cu.n_of_phi(phis)
    u = cu.v_minus_v0(ns)
    dv = cu.dv_code(ns)
    u[m0], ns[m0] = 0.0, cu.n_star
    with open(path, "w") as fp:
        for line in header.splitlines():
            fp.write("# " + line + "\n")
        fp.write(f"# V - V0 tabulated; v_offset = V0 = {cu.v0:.17e} (decision 0075 item 5); node {m0} is N*\n")
        fp.write("# phi  V-V0  dV/dphi\n")
        for x, a, b in zip(phis, u, dv):
            fp.write(f"{x:.17e} {a:.17e} {b:.17e}\n")
    return dict(n=int(phis.size), h=float(h), node_star=int(m0), phi_lo=float(phis[0]), phi_hi=float(phis[-1]),
                n_lo=float(ns[0]), n_hi=float(ns[-1]))


class Table:
    """Twin of the code's table potential: equally spaced rows (phi, V, V'), cubic Hermite in differences of the
    node values (tracks/core/interfaces/table_potential.md section 2 of branch core/defects), tangent beyond the
    ends; v_offset added to V."""

    def __init__(self, path, v_offset=0.0):
        d = np.loadtxt(path)
        self.p, self.v, self.d = d[:, 0], d[:, 1], d[:, 2]
        self.h = (self.p[-1] - self.p[0])/(self.p.size - 1)
        self.off = v_offset

    def eval(self, x):
        x = np.asarray(x, float)
        s = (x - self.p[0])/self.h
        n = np.clip(np.floor(s).astype(np.int64), 0, self.p.size - 2)
        t = s - n
        f0, f1, d0, d1 = self.v[n], self.v[n + 1], self.d[n], self.d[n + 1]
        df = f1 - f0
        m = df/self.h
        e0, e1 = d0 - m, d1 - m
        v = f0 + t*df + self.h*t*(1 - t)*((1 - t)*e0 - t*e1)
        dv = m + (1 - t)*(1 - 3*t)*e0 + t*(3*t - 2)*e1
        lo, hi = s < 0, s > self.p.size - 1
        v = np.where(lo, self.v[0] + self.d[0]*(x - self.p[0]), v)
        dv = np.where(lo, self.d[0], dv)
        v = np.where(hi, self.v[-1] + self.d[-1]*(x - self.p[-1]), v)
        dv = np.where(hi, self.d[-1], dv)
        return v + self.off, dv


def finest_join_h(cu, nodes_per_join=20):
    """Spacing that puts nodes_per_join nodes across the field range of the narrowest join (speed at the join
    times its width, both ways from its centre)."""
    model = cu.bg.model
    widths = []
    for nj in model.joins:
        dp = abs(cu.phi_code(nj + model.w)[0] - cu.phi_code(nj - model.w)[0])
        widths.append(dp)
    return min(widths)/nodes_per_join, widths
