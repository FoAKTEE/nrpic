"""Peaks of the volume-averaged linear compaction over position and radius: DESIGN.md section 2.4.

1. Cbar_l(x; r_j) on a geometric ladder of radii (ratio 1.1, from 3 cells to L/4), one FFT pair per radius.
2. Candidate = strict local maximum over (x, r): above its 26 neighbours in x at the same radius and above the
   same cell at both neighbouring radii. Maxima at the first or last radius are flagged `edge` (excluded from
   beta, counted). Sub-cell position by a Newton step on the 3x3x3 neighbourhood, r_m by a parabola in ln r;
   optional polish on the exact Fourier sum.
3. At each candidate (`characterise`): profile about the sub-cell centre, r_m,shell = innermost maximum of
   C_l(r), type I/II (max C_l against 4/3), the shape parameter q [TO VERIFY K5], the non-linear volume average.
4. Cloud-in-cloud: of two accepted candidates closer than max(r_m), keep the larger r_m (variant: larger value).

Also the Bardeen-Bond-Kaiser-Szalay number density of maxima of a 3D Gaussian field (test T-a6), written from
memory [BACKGROUND, not checked at its source: Astrophys. J. 304, 15 (1986), eqs. (4.3) to (4.5), (A15)];
its total is checked in the tests against the closed form (29 - 6 sqrt 6)/(5^{3/2} 2 (2 pi)^2 R_*^3) of the same
paper (4.11b), which the differential form must integrate to.
"""
import numpy as np
from scipy import ndimage, optimize, integrate
from scipy.special import erf

import compaction as cp

_FOOT = np.ones((3, 3, 3), bool)
_FOOT[1, 1, 1] = False


def radius_ladder(n, h, rmin_cells=3.0, ratio=1.1, rmax=None):
    """Geometric ladder from rmin_cells*h up to rmax (default L/4 = n h/4), last radius <= rmax."""
    rmax = 0.25 * n * h if rmax is None else rmax
    nr = int(np.floor(np.log(rmax / (rmin_cells * h)) / np.log(ratio))) + 1
    return rmin_cells * h * ratio ** np.arange(nr)


def spatial_maxima(f):
    """Boolean mask of strict local maxima over the 26 neighbours (periodic)."""
    return f > ndimage.maximum_filter(f, footprint=_FOOT, mode="wrap")


def _neigh(f, idx):
    n = f.shape[0]
    i, j, k = idx
    ii = [(i - 1) % n, i, (i + 1) % n]
    jj = [(j - 1) % n, j, (j + 1) % n]
    kk = [(k - 1) % n, k, (k + 1) % n]
    return f[np.ix_(ii, jj, kk)].copy()


def find_candidates(spec, radii, min_value=0.0):
    """List of dicts: j (radius index), idx (i0, i1, i2), value, edge (bool), cube (3x3x3 values at radius j),
    below, above (same cell at the neighbouring radii, nan at an edge). Three maps are held at a time."""
    radii = np.asarray(radii, float)
    out = []
    prev = None
    cur = spec.cbl_map(radii[0])
    for j in range(radii.size):
        nxt = spec.cbl_map(radii[j + 1]) if j + 1 < radii.size else None
        mask = spatial_maxima(cur) & (cur > min_value)
        if prev is not None:
            mask &= cur > prev
        if nxt is not None:
            mask &= cur > nxt
        edge = prev is None or nxt is None
        for idx in zip(*np.nonzero(mask)):
            out.append(dict(j=j, idx=tuple(int(v) for v in idx), value=float(cur[idx]), edge=edge,
                            cube=_neigh(cur, idx),
                            below=float(prev[idx]) if prev is not None else np.nan,
                            above=float(nxt[idx]) if nxt is not None else np.nan))
        prev, cur = cur, nxt
    return out


def refine(cand, radii):
    """Sub-cell centre (index units) and r_m from the stored neighbourhood: Newton step with the full 3x3 Hessian
    in x (offsets clipped to half a cell), parabola through three radii in ln r. Adds x, r_m, value_fit."""
    c = cand["cube"]
    g = np.array([0.5 * (c[2, 1, 1] - c[0, 1, 1]), 0.5 * (c[1, 2, 1] - c[1, 0, 1]), 0.5 * (c[1, 1, 2] - c[1, 1, 0])])
    hmat = np.empty((3, 3))
    hmat[0, 0] = c[2, 1, 1] - 2 * c[1, 1, 1] + c[0, 1, 1]
    hmat[1, 1] = c[1, 2, 1] - 2 * c[1, 1, 1] + c[1, 0, 1]
    hmat[2, 2] = c[1, 1, 2] - 2 * c[1, 1, 1] + c[1, 1, 0]
    hmat[0, 1] = hmat[1, 0] = 0.25 * (c[2, 2, 1] - c[2, 0, 1] - c[0, 2, 1] + c[0, 0, 1])
    hmat[0, 2] = hmat[2, 0] = 0.25 * (c[2, 1, 2] - c[2, 1, 0] - c[0, 1, 2] + c[0, 1, 0])
    hmat[1, 2] = hmat[2, 1] = 0.25 * (c[1, 2, 2] - c[1, 2, 0] - c[1, 0, 2] + c[1, 0, 0])
    try:
        dx = -np.linalg.solve(hmat, g)
    except np.linalg.LinAlgError:
        dx = np.zeros(3)
    dx = np.clip(dx, -0.5, 0.5)
    cand["x"] = np.array(cand["idx"], float) + dx
    j = cand["j"]
    val = cand["value"] + 0.5 * g @ dx
    if cand["edge"]:
        cand["r_m"] = float(radii[j])
    else:
        fm, f0, fp = cand["below"], cand["value"], cand["above"]
        den = fm - 2 * f0 + fp
        t = 0.5 * (fm - fp) / den if den < 0 else 0.0
        t = float(np.clip(t, -0.5, 0.5))
        cand["r_m"] = float(radii[j] * (radii[j + 1] / radii[j]) ** t)
        val += -0.125 * (fp - fm) ** 2 / den if den < 0 else 0.0
    cand["value_fit"] = float(val)
    return cand


def polish(spec, cand, xtol=1e-4, rtol=1e-5):
    """Maximise the exact Cbar_l(x, r) (Fourier sum of compaction.Spectrum) from the fitted start."""
    x0 = np.concatenate([cand["x"], [np.log(cand["r_m"])]])

    def neg(p):
        return -spec.cbl_at(p[:3], np.exp(p[3]))

    simplex = np.vstack([x0] + [x0 + d for d in np.diag([0.2, 0.2, 0.2, 0.02])])
    res = optimize.minimize(neg, x0, method="Nelder-Mead",
                            options=dict(initial_simplex=simplex, xatol=min(xtol, rtol), fatol=1e-14, maxiter=600))
    cand["x"] = res.x[:3]
    cand["r_m"] = float(np.exp(res.x[3]))
    cand["value_fit"] = float(-res.fun)
    cand["polished"] = True
    return cand


def shell_radius(spec, centre, r_lo, r_hi, nscan=400, sums=None):
    """Innermost maximum of C_l(r) about `centre` in [r_lo, r_hi]: scan, then the root of dC_l/dr. None if none."""
    if sums is None:
        sums = spec.shell_sums(centre)
    r = np.geomspace(r_lo, r_hi, nscan)
    p = spec.profile(centre, r, sums=sums)
    d = p.dcl
    for i in range(nscan - 1):
        if d[i] > 0.0 and d[i + 1] <= 0.0:
            return float(optimize.brentq(lambda rr: spec.profile(centre, [rr], sums=sums).dcl[0], r[i], r[i + 1],
                                         xtol=1e-12 * r[i]))
    return None


def shape_q(r_m, c, d2c):
    """q = -r_m^2 C''(r_m) / (4 C(r_m) [1 - (3/2) C(r_m)])  [TO VERIFY K5: formula from memory in DESIGN 2.4;
    checked here only in the limit of a small Gaussian zeta, where it gives 1]."""
    return -r_m ** 2 * d2c / (4.0 * c * (1.0 - 1.5 * c))


def characterise(spec, cand, r_lo=None, r_hi=None):
    """Profile quantities at a refined candidate. Adds: cbl (exact value at x, r_m), r_shell, cl_shell, c_shell,
    q, type (1 or 2), cl_max, cbar_nl (non-linear volume average inside r_m), zbar_rm, areal_rm."""
    x = cand["x"]
    sums = spec.shell_sums(x)
    r_lo = spec.h if r_lo is None else r_lo
    r_hi = 0.25 * spec.box if r_hi is None else r_hi
    pm = spec.profile(x, [cand["r_m"]], sums=sums)
    cand["cbl"] = float(pm.cbl[0])
    cand["zbar_rm"] = float(pm.zbar[0])
    cand["cl_rm"] = float(pm.cl[0])
    cbar, areal = cp.cbar_nonlinear(spec, x, cand["r_m"], sums=sums)
    cand["cbar_nl"], cand["areal_rm"] = cbar, areal
    rs = shell_radius(spec, x, r_lo, r_hi, sums=sums)
    cand["r_shell"] = rs
    scan = spec.profile(x, np.geomspace(r_lo, max(cand["r_m"], r_lo * 1.01), 200), sums=sums)
    cand["cl_max"] = float(max(scan.cl.max(), pm.cl[0]))
    if rs is not None:
        ps = spec.profile(x, [rs], sums=sums)
        cand["cl_shell"] = float(ps.cl[0])
        cand["c_shell"] = float(ps.c[0])
        cand["zbar_shell"] = float(ps.zbar[0])
        cand["q"] = float(shape_q(rs, ps.c[0], ps.d2c[0]))
        cand["cl_max"] = max(cand["cl_max"], cand["cl_shell"])
    cand["type"] = 2 if cand["cl_max"] > cp.CL_TYPE2 else 1
    return cand


def cloud_in_cloud(cands, n, h, keep="larger_rm"):
    """Remove overlapped candidates: two candidates overlap if their periodic distance is below the larger r_m;
    the one with the larger r_m (or `keep="larger_value"`) stays. Greedy from the preferred end. Returns
    (kept, removed)."""
    key = (lambda c: c["r_m"]) if keep == "larger_rm" else (lambda c: c["value_fit"])
    order = sorted(cands, key=key, reverse=True)
    kept, removed = [], []
    for c in order:
        ok = True
        for k in kept:
            d = (np.asarray(c["x"]) - np.asarray(k["x"]) + 0.5 * n) % n - 0.5 * n
            if np.sqrt(np.sum(d * d)) * h < max(c["r_m"], k["r_m"]):
                ok = False
                break
        (kept if ok else removed).append(c)
    return kept, removed


def find_peaks(spec, radii=None, min_value=0.0, do_polish=False, do_characterise=True, cic="larger_rm"):
    """The whole of section 2.4. Returns dict(peaks, edge, removed): accepted peaks, edge maxima in r (flagged,
    excluded), and those removed by cloud-in-cloud."""
    if radii is None:
        radii = radius_ladder(spec.n, spec.h)
    cands = [refine(c, radii) for c in find_candidates(spec, radii, min_value)]
    edge = [c for c in cands if c["edge"]]
    inner = [c for c in cands if not c["edge"]]
    if do_polish:
        inner = [polish(spec, c) for c in inner]
    kept, removed = cloud_in_cloud(inner, spec.n, spec.h, keep=cic) if cic else (inner, [])
    if do_characterise:
        kept = [characterise(spec, c) for c in kept]
    return dict(peaks=kept, edge=edge, removed=removed, radii=np.asarray(radii))


# -------------------------------------------------------------------------------- Gaussian peak theory (BBKS)
def bbks_f(x):
    x = np.asarray(x, float)
    a = np.sqrt(2.5)
    return 0.5 * (x ** 3 - 3 * x) * (erf(a * x) + erf(0.5 * a * x)) + np.sqrt(2.0 / (5.0 * np.pi)) * (
        (31.0 * x * x / 4.0 + 8.0 / 5.0) * np.exp(-5.0 * x * x / 8.0) + (0.5 * x * x - 8.0 / 5.0) * np.exp(-2.5 * x * x))


def bbks_g(gamma, w):
    """G(gamma, w) = int_0^inf f(x) exp(-(x - w)^2 / (2 (1 - gamma^2))) dx / sqrt(2 pi (1 - gamma^2))."""
    s2 = 1.0 - gamma * gamma
    s = np.sqrt(s2)
    lo, hi = max(0.0, w - 12.0 * s), max(w + 12.0 * s, 1.0)
    val, _ = integrate.quad(lambda x: bbks_f(x) * np.exp(-(x - w) ** 2 / (2 * s2)), lo, hi, epsabs=0, epsrel=1e-11,
                            limit=200)
    return val / np.sqrt(2.0 * np.pi * s2)


def bbks_differential(nu, gamma, rstar):
    """N_pk(nu): number density of maxima per unit nu and unit volume (units of rstar^-3 x rstar^3)."""
    return np.exp(-0.5 * nu * nu) * bbks_g(gamma, gamma * nu) / ((2.0 * np.pi) ** 2 * rstar ** 3)


def bbks_cumulative(nu, gamma, rstar, nu_hi=None):
    """n_pk(> nu): number density of maxima of height above nu sigma_0."""
    nu_hi = max(nu + 12.0, 12.0) if nu_hi is None else nu_hi
    val, _ = integrate.quad(lambda t: bbks_differential(t, gamma, rstar), nu, nu_hi, epsabs=0, epsrel=1e-9, limit=200)
    return val


def bbks_total(rstar):
    """All maxima: (29 - 6 sqrt 6) / (5^{3/2} 2 (2 pi)^2 R_*^3) = 0.016 R_*^-3."""
    return (29.0 - 6.0 * np.sqrt(6.0)) / (5.0 ** 1.5 * 2.0 * (2.0 * np.pi) ** 2 * rstar ** 3)


def spectral_moments(power_k, kmag, box):
    """sigma_0^2, sigma_1^2, sigma_2^2 of a lattice field with mode variances <|f_k|^2> on the FULL set of wave
    vectors (array `power_k` over all k of the periodic box, normalised so that sigma_0^2 = sum power_k),
    gamma = sigma_1^2/(sigma_0 sigma_2), R_* = sqrt 3 sigma_1/sigma_2."""
    s0 = float(np.sum(power_k))
    s1 = float(np.sum(power_k * kmag ** 2))
    s2 = float(np.sum(power_k * kmag ** 4))
    return dict(s0=s0, s1=s1, s2=s2, gamma=s1 / np.sqrt(s0 * s2), rstar=np.sqrt(3.0 * s1 / s2))


def lattice_clip_dnu(nu, gamma, rstar_cells):
    """Mean deficit of the largest LATTICE value below the top of a peak of height nu (units of sigma_0), for a
    lattice point uniformly placed within a cell of the top [ESTIMATE, quadratic top with the mean curvature of a
    high peak, x = gamma nu]: curvature per axis gamma^2 nu / R_*^2 (R_* in cells), <d^2> = 1/12 per axis, so
    dnu = gamma^2 nu / (8 R_*^2)."""
    return gamma * gamma * nu / (8.0 * rstar_cells ** 2)
