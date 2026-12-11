"""CRITERION agent: its own compaction code for a periodic 3-D map, independent of analysis/{compaction,peaks,
threshold}.py (nothing of those is imported here).

Derivations (journal entry 0; box side L = 2 pi so k = |n|; all written out here, not copied):

  zeta_bar(r)  = angular mean of zeta on the sphere of radius r about x_c
               = sum_k zeta_k e^{i k.x_c} j0(kr),              j0(y) = sin y / y
  u(r)         = r d zeta_bar/dr = - sum_k .. y j1(y),          y j1(y) = sin y / y - cos y
  C_l(r)       = -(4/3) u                                       (linear shell compaction)
  dC_l/dr      = (4/3) sum_k .. k [cos y / y - sin y / y^2 + sin y]
  d2C_l/dr2    = (4/3) sum_k .. k^2 [-sin y / y - 2 cos y / y^2 + 2 sin y / y^3 + cos y]
  Cbar_l(r)    = (3/r^3) int_0^r C_l r'^2 dr' = sum_k .. 4 j2(y),
                 because int_0^y (t sin t - t^2 cos t) dt = 3 sin y - 3 y cos y - y^2 sin y = y^3 j2(y)
  C(r)         = (2/3) [1 - (1 + u)^2]                          (non-linear compaction of the angle-averaged zeta)
  R(r)         = r exp(zeta_bar),  dR/dr = exp(zeta_bar) (1 + u)                (areal radius over a)
  Cbar_areal(r) = (1/R^3) int_0^r C d(R^3)                      (signed: a throat, 1 + u < 0, needs no special case)
  Cbar_coord(r) = (3/r^3) int_0^r C r'^2 dr'

Scaling family zeta -> lambda zeta: zeta_bar -> lambda zeta_bar, u -> lambda u (a constant added to zeta rescales
R and changes no average). Type II inside r iff max_{r' <= r} C_l > 4/3.

Derivatives of F(x, s) = Cbar_l(x; r = e^s) for the Newton iteration, K = 4 j2:
  dF/dx_a -> i k_a;   r dK/dr = 4 (y j1 - 3 j2);   (r d/dr)^2 K = 4 (y^2 j0 - 4 y j1 + 9 j2)
  (j2' = j1 - 3 j2 / y, j1' = j0 - 2 j1 / y).

delta_c(q) of the shell criterion: the areal average of the basis profile C = C_m x^2 exp[(1 - x^{2q})/q] is
C_m (3/2) sum_{n>=0} prod_{m=0..n} (5/2 + m q)^-1 (substitute t = x^{2q}/q and expand the incomplete gamma
function), so the averaged criterion 2/5 gives delta_c(q) = (4/15) / sum_n prod_m (5/2 + m q)^-1;
q -> 0: 2/5; q -> infinity: 2/3; large q: (2/3)(1 - 1/q + ...).
"""
import numpy as np

TWO_PI = 2.0 * np.pi
CL2 = 4.0 / 3.0


# ------------------------------------------------------------------------------------------------ kernels
def _safe(y):
    y = np.asarray(y, float)
    small = np.abs(y) < 1e-3
    return y, small, np.where(small, 1.0, y)


def kj0(y):
    y, small, ys = _safe(y)
    return np.where(small, 1.0 - y * y / 6.0, np.sin(ys) / ys)


def kyj1(y):
    """y j1(y) = sin y / y - cos y."""
    y, small, ys = _safe(y)
    return np.where(small, y * y / 3.0 - y ** 4 / 30.0, np.sin(ys) / ys - np.cos(ys))


def kj2(y):
    y, small, ys = _safe(y)
    return np.where(small, y * y / 15.0 - y ** 4 / 210.0,
                    (3.0 / ys ** 3 - 1.0 / ys) * np.sin(ys) - 3.0 * np.cos(ys) / ys ** 2)


def kdyj1(y):
    """d/dy [y j1] = cos y / y - sin y / y^2 + sin y."""
    y, small, ys = _safe(y)
    return np.where(small, 2.0 * y / 3.0 - 2.0 * y ** 3 / 15.0, np.cos(ys) / ys - np.sin(ys) / ys ** 2 + np.sin(ys))


def kd2yj1(y):
    """d2/dy2 [y j1] = -sin y / y - 2 cos y / y^2 + 2 sin y / y^3 + cos y."""
    y, small, ys = _safe(y)
    return np.where(small, 2.0 / 3.0 - 2.0 * y * y / 5.0,
                    -np.sin(ys) / ys - 2.0 * np.cos(ys) / ys ** 2 + 2.0 * np.sin(ys) / ys ** 3 + np.cos(ys))


def delta_c(q, tol=1e-15, nmax=200000):
    q = float(q)
    if not np.isfinite(q) or q > 1e6:
        return 2.0 / 3.0
    if q <= 0:
        return 0.4
    term, tot = 1.0, 0.0
    for n in range(nmax):
        term /= (2.5 + n * q)
        tot += term
        if term < tol * tot:
            break
    return (4.0 / 15.0) / tot


def c_of_cl(cl):
    return cl - 0.375 * cl * cl


# ------------------------------------------------------------------------------------------------ the map
class Field:
    """A periodic N^3 map in Fourier space, box side L (default 2 pi). Centres in index units."""

    def __init__(self, z, box=TWO_PI):
        z = np.asarray(z, float)
        n = z.shape[0]
        self.n, self.box, self.h = n, float(box), float(box) / n
        self.zk = np.fft.rfftn(z) / n ** 3                         # coefficient of e^{i k.x}
        self.n1 = np.rint(np.fft.fftfreq(n, 1.0 / n)).astype(np.int64)
        self.n3 = np.arange(n // 2 + 1, dtype=np.int64)
        w3 = np.full(self.n3.size, 2.0)
        w3[0] = 1.0
        if n % 2 == 0:
            w3[-1] = 1.0
        self.w3 = w3
        self.m = (self.n1[:, None, None] ** 2 + self.n1[None, :, None] ** 2 + self.n3[None, None, :] ** 2)
        self.kk = (TWO_PI / self.box) * np.sqrt(self.m.astype(float))
        self.z = z

    # ---- maps of Cbar_l at all cells
    def cbl_map(self, r):
        return np.fft.irfftn(self.zk * (4.0 * kj2(self.kk * r)), s=(self.n,) * 3) * self.n ** 3

    def _ev(self, c):
        a = TWO_PI / self.n
        f0, f1, f3 = a * self.n1, a * self.n1, a * self.n3
        e0 = np.exp(1j * f0 * c[0])
        e1 = np.exp(1j * f1 * c[1])
        e2 = np.exp(1j * f3 * c[2]) * self.w3
        return (e0, 1j * f0 * e0, -f0 * f0 * e0), (e1, 1j * f1 * e1, -f1 * f1 * e1), (e2, 1j * f3 * e2, -f3 * f3 * e2)

    def cbl(self, c, r):
        (e0, _, _), (e1, _, _), (e2, _, _) = self._ev(c)
        return float((e0 @ ((self.zk * (4.0 * kj2(self.kk * r))) @ e2) @ e1).real)

    def cbl_derivs(self, c, s, full=True):
        """value, gradient (4), Hessian (4 x 4) of F(x, s) = Cbar_l(x; e^s); x in index units."""
        r = np.exp(s)
        y = self.kk * r
        j0, yj1, j2 = kj0(y), kyj1(y), kj2(y)
        (e0, d0, dd0), (e1, d1, dd1), (e2, d2, dd2) = self._ev(c)
        a = self.zk * (4.0 * j2)
        m0, m1, m2 = a @ e2, a @ d2, a @ dd2
        val = (e0 @ m0 @ e1).real
        g = np.empty(4)
        hm = np.empty((4, 4))
        g[0], g[1], g[2] = (d0 @ m0 @ e1).real, (e0 @ m0 @ d1).real, (e0 @ m1 @ e1).real
        hm[0, 0], hm[1, 1], hm[2, 2] = (dd0 @ m0 @ e1).real, (e0 @ m0 @ dd1).real, (e0 @ m2 @ e1).real
        hm[0, 1] = hm[1, 0] = (d0 @ m0 @ d1).real
        hm[0, 2] = hm[2, 0] = (d0 @ m1 @ e1).real
        hm[1, 2] = hm[2, 1] = (e0 @ m1 @ d1).real
        b = self.zk * (4.0 * (yj1 - 3.0 * j2))
        n0, n1 = b @ e2, b @ d2
        g[3] = (e0 @ n0 @ e1).real
        hm[0, 3] = hm[3, 0] = (d0 @ n0 @ e1).real
        hm[1, 3] = hm[3, 1] = (e0 @ n0 @ d1).real
        hm[2, 3] = hm[3, 2] = (e0 @ n1 @ e1).real
        cc = self.zk * (4.0 * (y * y * j0 - 4.0 * yj1 + 9.0 * j2))
        hm[3, 3] = (e0 @ (cc @ e2) @ e1).real
        return float(val), g, hm

    def maximise(self, c0, r0, fix_r=False, itmax=40):
        """Newton iteration for a local maximum of Cbar_l over (x, ln r) (or over x at fixed r) from a start.
        Steps clipped to one cell and 0.1 in ln r; a step that lowers the value is halved. Returns dict."""
        p = np.array([c0[0], c0[1], c0[2], np.log(r0)], float)
        nd = 3 if fix_r else 4
        val, g, hm = self.cbl_derivs(p[:3], p[3])
        ok, it = False, 0
        for it in range(itmax):
            hh, gg = hm[:nd, :nd], g[:nd]
            ev = np.linalg.eigvalsh(hh)
            if ev.max() < 0:
                dp = -np.linalg.solve(hh, gg)
            else:                                   # not concave here: move along the gradient
                dp = gg / max(np.abs(ev).max(), 1e-30)
            sc = 1.0
            nx = np.linalg.norm(dp[:3])
            if nx > 1.0:
                sc = min(sc, 1.0 / nx)
            if nd == 4 and abs(dp[3]) > 0.1:
                sc = min(sc, 0.1 / abs(dp[3]))
            dp = dp * sc
            for _ in range(30):
                q = p.copy()
                q[:nd] += dp
                v2 = self.cbl(q[:3], np.exp(q[3]))
                if v2 >= val - 1e-14:
                    break
                dp = 0.5 * dp
            p = q
            val, g, hm = self.cbl_derivs(p[:3], p[3])
            if np.linalg.norm(dp[:3]) < 1e-7 and (nd == 3 or abs(dp[3]) < 1e-8):
                ok = bool(np.linalg.eigvalsh(hm[:nd, :nd]).max() < 0)
                break
        return dict(x=p[:3].copy(), r=float(np.exp(p[3])), value=float(val), converged=ok, iters=it + 1,
                    grad=float(np.linalg.norm(g[:nd])))

    def global_start(self, radii):
        """Arg-max of Cbar_l over the cells and a ladder of radii: (idx, j, value, map at radii[j])."""
        best = (-np.inf, None, None)
        for j, r in enumerate(radii):
            f = self.cbl_map(r)
            i = int(np.argmax(f))
            if f.flat[i] > best[0]:
                best = (float(f.flat[i]), np.unravel_index(i, f.shape), j)
        return best

    # ---- profile about one centre
    def shell_sums(self, c):
        (e0, _, _), (e1, _, _), (e2, _, _) = self._ev(c)
        val = (self.zk * e0[:, None, None] * e1[None, :, None] * e2[None, None, :]).real
        s = np.bincount(self.m.ravel(), weights=val.ravel())
        cnt = np.bincount(self.m.ravel())
        mm = np.nonzero(cnt)[0]
        return mm, s[mm]


def profile(mm, s, r, mcut=None, box=TWO_PI, chunk=64):
    """dict of arrays over r: zbar, u = r zbar', cl, dcl, d2cl, cbl. mm = |n|^2 of the shells, s their sums."""
    r = np.atleast_1d(np.asarray(r, float))
    if mcut is not None:
        sel = mm <= mcut
        mm, s = mm[sel], s[sel]
    q = (TWO_PI / box) * np.sqrt(mm.astype(float))
    out = {k: np.empty(r.size) for k in ("zbar", "u", "cl", "dcl", "d2cl", "cbl")}
    for i in range(0, r.size, chunk):
        y = r[i:i + chunk, None] * q[None, :]
        sl = slice(i, i + chunk)
        yj1 = kyj1(y)
        out["zbar"][sl] = kj0(y) @ s
        out["u"][sl] = -(yj1 @ s)
        out["dcl"][sl] = (4.0 / 3.0) * (kdyj1(y) @ (s * q))
        out["d2cl"][sl] = (4.0 / 3.0) * (kd2yj1(y) @ (s * q * q))
        out["cbl"][sl] = 4.0 * (kj2(y) @ s)
    out["cl"] = -(4.0 / 3.0) * out["u"]
    out["r"] = r
    return out


# ------------------------------------------------------------------------------------------------ averages
def areal_cum(r, zbar, u, lam=1.0):
    """Cbar_areal at every node of the grid r (r[0] = 0) for the scaled profile lam * zeta.
    lam scalar or array (nl,): returns (nr,) or (nl, nr). Trapezoid in the variable R^3."""
    lam = np.asarray(lam, float)
    one = lam.ndim == 0
    la = np.atleast_1d(lam)[:, None]
    z = la * zbar[None, :]
    c = (2.0 / 3.0) * (1.0 - (1.0 + la * u[None, :]) ** 2)
    r3 = r[None, :] ** 3 * np.exp(3.0 * z)
    seg = 0.5 * (c[:, 1:] + c[:, :-1]) * np.diff(r3, axis=1)
    cum = np.concatenate([np.zeros((la.shape[0], 1)), np.cumsum(seg, axis=1)], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = cum / r3
    out[:, 0] = 0.0
    return out[0] if one else out


def coord_cum(r, u, lam=1.0):
    """Cbar_coord at every node: (3/r^3) int_0^r C r'^2 dr' (trapezoid in r^3)."""
    lam = np.asarray(lam, float)
    one = lam.ndim == 0
    la = np.atleast_1d(lam)[:, None]
    c = (2.0 / 3.0) * (1.0 - (1.0 + la * u[None, :]) ** 2)
    r3 = r[None, :] ** 3
    seg = 0.5 * (c[:, 1:] + c[:, :-1]) * np.diff(r3, axis=1)
    cum = np.concatenate([np.zeros((la.shape[0], 1)), np.cumsum(seg, axis=1)], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = cum / r3
    out[:, 0] = 0.0
    return out[0] if one else out


def first_crossing(lam, g, level, lam_max):
    """Smallest lambda <= lam_max with g >= level (linear interpolation); None if none."""
    ok = lam <= lam_max
    idx = np.nonzero(ok & (g >= level))[0]
    if idx.size == 0:
        return None
    i = idx[0]
    if i == 0:
        return float(lam[0])
    return float(lam[i - 1] + (level - g[i - 1]) * (lam[i] - lam[i - 1]) / (g[i] - g[i - 1]))


def shellq_lambda(clm, qlin):
    """Critical scale of the shell criterion C(lam C_l,m) = delta_c(q), q = q_lin / [(1 - 3 lam C_l,m / 8)
    (1 - 3 lam C_l,m / 4)] (the factor 1 - 3C/2 = (1 - 3 C_l / 4)^2 of the shape parameter): first root below
    the type-II scale; the type-II scale if none."""
    from scipy.optimize import brentq
    lam2 = CL2 / clm
    if not (qlin > 0):
        return float(lam2), 0.0

    def f(lam):
        x = lam * clm
        return c_of_cl(x) - delta_c(qlin / ((1.0 - 0.375 * x) * (1.0 - 0.75 * x)))

    ls = np.linspace(0.02, 0.9999, 200) * lam2
    fv = np.array([f(v) for v in ls])
    j = np.nonzero((fv[:-1] < 0) & (fv[1:] >= 0))[0]
    if j.size == 0:
        return float(lam2), float(qlin)
    lam = brentq(f, ls[j[0]], ls[j[0] + 1], xtol=1e-10)
    x = lam * clm
    return float(lam), float(qlin / ((1.0 - 0.375 * x) * (1.0 - 0.75 * x)))


LAM = np.concatenate([np.arange(0.20, 0.60, 0.01), np.arange(0.60, 2.2005, 0.0025)])


def analyse_profile(mm, s, rbar, mcut=None, nfine=320, rfac=1.6, h=None, levels=(0.4,), lam_grid=LAM):
    """Everything the candidates need from the angle-averaged profile about one centre.
    rbar: the averaging radius of the pipeline (arg-max over r of Cbar_l). Grid: nfine intervals to rbar, continued
    to rfac * rbar. Returns a flat dict."""
    nall = int(round(nfine * rfac))
    r = rbar * np.arange(nall + 1) / nfine
    p = profile(mm, s, r, mcut=mcut)
    zb, u, cl = p["zbar"], p["u"], p["cl"]
    ib = nfine
    o = dict(rbar=float(rbar), zeta0=float(zb[0]), zbar_rbar=float(zb[ib]), cbl_rbar=float(p["cbl"][ib]),
             cl_rbar=float(cl[ib]))
    for f in (0.5, 0.7, 0.85, 1.2, 1.4):                      # Cbar_l at fixed fractions of rbar (shape, UV-safe)
        o[f"cbl_f{int(round(100 * f)):03d}"] = float(p["cbl"][int(round(f * nfine))])
    # ---- shell radius: largest C_l on (0, rfac rbar]; parabola through the grid maximum
    i = int(np.argmax(cl[1:])) + 1
    o["rsh_edge"] = bool(i == nall)
    if 1 <= i < nall:
        den = cl[i - 1] - 2 * cl[i] + cl[i + 1]
        t = 0.5 * (cl[i - 1] - cl[i + 1]) / den if den < 0 else 0.0
    else:
        t = 0.0
    rsh = r[i] + t * (r[1] - r[0])
    ps = profile(mm, s, [rsh], mcut=mcut)
    clm = float(ps["cl"][0])
    o.update(rsh=float(rsh), clm=clm, zbar_rsh=float(ps["zbar"][0]), cbl_rsh=float(ps["cbl"][0]),
             qlin=float(-rsh ** 2 * ps["d2cl"][0] / (4.0 * clm)) if clm > 0 else np.nan)
    # ---- innermost local maximum of C_l from one cell outwards (the pipeline's r_m,shell)
    if h is not None:
        d = p["dcl"]
        j0 = int(np.searchsorted(r, h))
        rin = np.nan
        for j in range(max(j0, 1), nall):
            if d[j] > 0.0 and d[j + 1] <= 0.0:
                rin = r[j] + (r[j + 1] - r[j]) * d[j] / (d[j] - d[j + 1])
                break
        o["rin"] = float(rin)
        o["cl_rin"] = float(np.interp(rin, r, cl)) if np.isfinite(rin) else np.nan
    # ---- largest C_l inside rbar (type flag of the averaged criterion inside rbar)
    clmax_in = float(max(cl[1:ib + 1].max(), clm if rsh <= rbar else -np.inf))
    o["clmax_in"] = clmax_in
    o["lam2_in"] = float(CL2 / clmax_in) if clmax_in > 0 else np.inf
    o["lam2"] = float(CL2 / clm) if clm > 0 else np.inf
    # ---- averages at lambda = 1
    a1 = areal_cum(r, zb, u)
    c1 = coord_cum(r, u)
    o["A_rbar"], o["Cc_rbar"] = float(a1[ib]), float(c1[ib])
    o["A_rsh"], o["Cc_rsh"] = float(np.interp(rsh, r, a1)), float(np.interp(rsh, r, c1))
    o["cl2_rbar"] = float(np.sum(0.5 * (cl[1:ib + 1] ** 2 + cl[:ib] ** 2) * np.diff(r[:ib + 1] ** 3)) / r[ib] ** 3)
    # ---- the scaling family
    lam = lam_grid
    ar = areal_cum(r, zb, u, lam)                              # (nl, nr)
    g_bar = ar[:, ib]
    k0 = int(np.clip(np.floor(rsh / (r[1] - r[0])), 0, nall - 1))
    fr = rsh / (r[1] - r[0]) - k0
    g_sh = (1 - fr) * ar[:, k0] + fr * ar[:, k0 + 1]
    for nm, g, l2 in (("bar", g_bar, o["lam2_in"]), ("sh", g_sh, o["lam2"])):
        ok = lam <= l2
        if ok.any():
            jm = int(np.argmax(np.where(ok, g, -np.inf)))
            o[f"gmax_{nm}"], o[f"lam_gmax_{nm}"] = float(g[jm]), float(lam[jm])
        else:
            o[f"gmax_{nm}"], o[f"lam_gmax_{nm}"] = np.nan, np.nan
        for lv in levels:
            lc = first_crossing(lam, g, lv, l2)
            o[f"lamA_{nm}_{lv:g}"] = float(l2) if lc is None else lc
            o[f"crossA_{nm}_{lv:g}"] = lc is not None
        j1 = int(np.argmin(np.abs(lam - 1.0)))
        o[f"slope_{nm}"] = float((np.log(max(g[j1 + 4], 1e-300)) - np.log(max(g[j1 - 4], 1e-300)))
                                 / (np.log(lam[j1 + 4]) - np.log(lam[j1 - 4])))
    # coordinate weight: Cc(lam) = lam X1 - (3/8) lam^2 X2 at rbar
    o["X1_rbar"] = float(np.sum(0.5 * (cl[1:ib + 1] + cl[:ib]) * np.diff(r[:ib + 1] ** 3)) / r[ib] ** 3)
    lq, qc = shellq_lambda(clm, o["qlin"])
    o["lamB"], o["q_at_lamB"] = lq, qc
    return o


# ------------------------------------------------------------------------------------------------ real space
def sphere_profile(z, c, radii, h, ntheta=24, nphi=48, order=5):
    """Angular mean of the map on spheres about c (index units) by periodic spline interpolation: no kernel."""
    from scipy import ndimage
    coef = ndimage.spline_filter(np.asarray(z, float), order=order, mode="grid-wrap")
    mu, w = np.polynomial.legendre.leggauss(ntheta)
    ph = (np.arange(nphi) + 0.5) * TWO_PI / nphi
    st = np.sqrt(1.0 - mu * mu)
    nv = np.stack([np.outer(st, np.cos(ph)), np.outer(st, np.sin(ph)), np.outer(mu, np.ones(nphi))], -1).reshape(-1, 3)
    wt = np.outer(w, np.full(nphi, 1.0 / nphi)).ravel() / 2.0
    radii = np.asarray(radii, float)
    pts = np.asarray(c, float)[None, None, :] + (radii[:, None, None] / h) * nv[None, :, :]
    val = ndimage.map_coordinates(coef, np.moveaxis(pts, -1, 0), order=order, mode="grid-wrap", prefilter=False)
    return val @ wt


def areal_from_samples(r, zbar):
    """Cbar_areal(r) from samples of zeta_bar on a grid r (r[0] = 0): spline derivative, Simpson in r of
    C R^2 dR/dr."""
    from scipy.interpolate import CubicSpline
    from scipy.integrate import cumulative_simpson
    sp = CubicSpline(r, zbar, bc_type=((1, 0.0), "not-a-knot"))
    u = r * sp(r, 1)
    c = (2.0 / 3.0) * (1.0 - (1.0 + u) ** 2)
    big = r * np.exp(zbar)
    f = c * big ** 2 * np.exp(zbar) * (1.0 + u)
    cum = cumulative_simpson(f, x=r, initial=0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = 3.0 * cum / big ** 3
    out[0] = 0.0
    return out, u


# ------------------------------------------------------------------------------------------------ Gaussian fields
class Gauss:
    """Gaussian lattice fields with shell variances |X_q|^2 / L^3 per wave vector (band 0 < |n|^2 <= nmax2),
    the Cbar_l kernel at r0, and conditioning at one centre."""

    def __init__(self, n, n2_shell, x2_shell, nmax2, r0, box=TWO_PI):
        self.n, self.box, self.r0, self.nmax2 = n, box, r0, nmax2
        f = np.rint(np.fft.fftfreq(n, 1.0 / n)).astype(np.int64)
        m = f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2
        self.m = m
        band = (m > 0) & (m <= nmax2)
        lut = np.zeros(int(nmax2) + 1)
        n2_shell = np.asarray(n2_shell, np.int64)
        sel = n2_shell <= nmax2
        lut[n2_shell[sel]] = np.asarray(x2_shell, float)[sel]
        p = np.zeros(m.shape)
        p[band] = lut[m[band]] / box ** 3
        if np.any(p[band] <= 0):
            raise ValueError("a shell of the band is missing from the table")
        self.p = p
        q = (TWO_PI / box) * np.sqrt(m.astype(float))
        self.w = 4.0 * kj2(q * r0)
        self.sig_z2 = float(p.sum())
        self.sig_c2 = float((p * self.w ** 2).sum())
        self.sig_z, self.sig_c = np.sqrt(self.sig_z2), np.sqrt(self.sig_c2)
        self.xi_zc = np.fft.ifftn(p * self.w).real * n ** 3
        self.sqp = np.sqrt(p)

    def draw(self, rng):
        g = rng.standard_normal((2,) + self.p.shape)
        return (np.fft.ifftn((g[0] + 1j * g[1]) * self.sqp) * self.n ** 3).real

    def c0(self, z):
        return float((np.fft.fftn(z) * self.w).sum().real) / self.n ** 3

    def condition(self, z, nu_t):
        return z + (nu_t * self.sig_c - self.c0(z)) * self.xi_zc / self.sig_c2

    def lowpass(self, z, mcut):
        zk = np.fft.fftn(z)
        zk[self.m > mcut] = 0.0
        return np.fft.ifftn(zk).real


def fmap(zg):
    """zeta = -2 ln(1 - zeta_g / 2) (M1, exact after the first join); the number of cells beyond the pole."""
    arg = 1.0 - 0.5 * zg
    bad = arg <= 1e-6
    return -2.0 * np.log(np.where(bad, 1e-6, arg)), int(bad.sum())


# ------------------------------------------------------------------------------------------------ one map
def study_map(z, r0, ladder=None, extra_mcut=(), start=None, multi=0.0):
    """Locate the global maximum of Cbar_l[z] over (x, r), analyse the profile about it. Returns a flat dict.
    `start` is NOT used (kept for the signature). multi = 0: one Newton search from the best cell of the ladder
    of radii (runs B to F). multi > 0: a search from the best cell of every ladder radius whose grid maximum is
    within the fraction `multi` of the best one (itmax 80); the largest converged value wins (JOURNAL entry 12)."""
    fld = Field(z - z.mean())
    if ladder is None:
        ladder = r0 * 1.1 ** np.arange(-6, 7)
    if multi:
        grid = []
        for jj, r in enumerate(ladder):
            f = fld.cbl_map(r)
            i = int(np.argmax(f))
            grid.append((float(f.flat[i]), np.unravel_index(i, f.shape), jj))
        val, idx, j = max(grid, key=lambda t: t[0])
        cands = []
        for v, ix, jj in grid:
            if v >= (1.0 - multi) * val:
                c = fld.maximise(np.array(ix, float), ladder[jj], itmax=80)
                c["j"] = jj
                cands.append(c)
        conv = [c for c in cands if c["converged"]]
        pk = max(conv or cands, key=lambda c: c["value"])
        first = [c for c in cands if c["j"] == j][0]
        distinct = []
        for c in sorted(cands, key=lambda c: -c["value"]):
            if all(np.linalg.norm((c["x"] - e["x"] + 0.5 * fld.n) % fld.n - 0.5 * fld.n) > 0.5
                   or abs(np.log(c["r"] / e["r"])) > 0.05 for e in distinct):
                distinct.append(c)
        extra = dict(n_starts=len(cands), n_conv=len(conv), n_distinct=len(distinct), X_single=first["value"],
                     conv_single=bool(first["converged"]),
                     X_second=float(distinct[1]["value"]) if len(distinct) > 1 else None)
    else:
        val, idx, j = fld.global_start(ladder)
        pk = fld.maximise(np.array(idx, float), ladder[j])
        extra = {}
    o = dict(X=pk["value"], x=[float(v) for v in pk["x"]], rbar_edge=bool(j == 0 or j == len(ladder) - 1),
             conv=pk["converged"], iters=pk["iters"], start_val=val, start_j=int(j))
    o.update(extra)
    # L0: maximum over x at the fixed radius r0 (start: the grid maximum of the map at r0)
    f0 = fld.cbl_map(r0)
    i0 = np.unravel_index(int(np.argmax(f0)), f0.shape)
    p0 = fld.maximise(np.array(i0, float), r0, fix_r=True)
    o["X0"], o["x0"], o["conv0"] = p0["value"], [float(v) for v in p0["x"]], p0["converged"]
    mm, s = fld.shell_sums(pk["x"])
    a = analyse_profile(mm, s, pk["r"], h=fld.h, levels=(0.38, 0.39, 0.4, 0.41, 0.42))
    o.update(a)
    for mc in extra_mcut:
        b = analyse_profile(mm, s, pk["r"], mcut=mc, h=fld.h)
        o.update({f"{k}_m{mc}": v for k, v in b.items() if k in (
            "rsh", "clm", "qlin", "A_rbar", "A_rsh", "lamB", "lamA_bar_0.4", "lamA_sh_0.4", "gmax_bar", "gmax_sh",
            "cbl_rbar", "lam2", "lam2_in", "rin", "Cc_rbar", "Cc_rsh", "crossA_sh_0.4", "crossA_bar_0.4", "zeta0",
            "slope_sh", "slope_bar", "cl2_rbar")})
    # zeta peak: largest lattice value within rbar of the centre
    n = fld.n
    ax = np.arange(n)
    d2 = sum((((ax - pk["x"][k] + 0.5 * n) % n - 0.5 * n) ** 2).reshape([-1 if kk == k else 1 for kk in range(3)])
             for k in range(3))
    near = d2 * fld.h ** 2 <= pk["r"] ** 2
    zz = np.where(near, z, -np.inf)
    o["zpk"] = float(zz.max())
    o["zmean"] = float(z.mean())
    return o, fld, (mm, s)


def fit_probit(nu, hit):
    """ML fit of P(hit) = Phi((nu - nu_c)/w). Returns dict(nu_c, w, se_nu_c, n_hit)."""
    from scipy import optimize
    from scipy.special import log_ndtr
    nu, hit = np.asarray(nu, float), np.asarray(hit, bool)
    if hit.all() or (~hit).all():
        return dict(nu_c=np.nan, w=np.nan, se_nu_c=np.nan, n_hit=int(hit.sum()), sep=False)
    if nu[hit].min() > nu[~hit].max():          # perfectly separated: width undetermined below the gap
        lo, hi = nu[~hit].max(), nu[hit].min()
        return dict(nu_c=0.5 * (lo + hi), w=0.0, se_nu_c=0.5 * (hi - lo), n_hit=int(hit.sum()), sep=True)

    def nll(p):
        t = (nu - p[0]) / np.exp(p[1])
        return -(log_ndtr(t[hit]).sum() + log_ndtr(-t[~hit]).sum())

    best = None
    for w0 in (0.05, 0.3, 2.0):
        res = optimize.minimize(nll, (np.median(nu), np.log(w0)), method="Nelder-Mead",
                                options=dict(xatol=1e-7, fatol=1e-10, maxiter=6000))
        if best is None or res.fun < best.fun:
            best = res
    p = best.x
    d = 1e-3
    hmat = np.empty((2, 2))
    for i in range(2):
        for j in range(2):
            ei, ej = np.eye(2)[i] * d, np.eye(2)[j] * d
            hmat[i, j] = (nll(p + ei + ej) - nll(p + ei - ej) - nll(p - ei + ej) + nll(p - ei - ej)) / (4 * d * d)
    try:
        cov = np.linalg.inv(hmat)
        se = float(np.sqrt(abs(cov[0, 0])))
        se_lnw = float(np.sqrt(abs(cov[1, 1])))
    except np.linalg.LinAlgError:
        se, se_lnw = np.nan, np.nan
    return dict(nu_c=float(p[0]), w=float(np.exp(p[1])), se_nu_c=se, se_lnw=se_lnw, n_hit=int(hit.sum()), sep=False)
