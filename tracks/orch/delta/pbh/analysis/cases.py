"""The analytic test cases of phase A (DESIGN.md 7.2: T-a1 to T-a8, I0), as functions that return numbers.

tests/ asserts on what these return; scripts/make_figures.py draws the same numbers. With the environment
variable PBH_CASE_CACHE set to a directory, every result is stored there once (numpy .npy with a pickled dict)
and read back, so that the figures are made from exactly the numbers the tests judged.
Predictions and pass criteria: JOURNAL.md of this directory, written before the first run.
"""
import functools
import os

import numpy as np
from scipy import integrate, optimize
from scipy.special import ndtr

import abundance as ab
import compaction as cp
import make_shift as ms
import peaks as pk
import ricci_compaction as rc
import threshold as th
import weights as wt


def cached(fn):
    @functools.wraps(fn)
    def wrap(*args):
        d = os.environ.get("PBH_CASE_CACHE")
        if not d:
            return fn(*args)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, fn.__name__ + "".join(f"_{a}" for a in args) + ".npy")
        if os.path.exists(path):
            return np.load(path, allow_pickle=True).item()
        out = fn(*args)
        np.save(path, np.array(out, dtype=object), allow_pickle=True)
        return out
    return wrap


# ------------------------------------------------------------------------------------------------ helpers
def gaussian_field(n, centre, s_cells, mu, images=1):
    """zeta = mu exp(-d^2/2 s^2) about `centre` (index units), periodic images summed, on N^3 points."""
    ax = np.arange(n, dtype=float)
    out = np.zeros((n, n, n))
    one = []
    for c in centre:
        e = np.zeros(n)
        for im in range(-images, images + 1):
            e += np.exp(-0.5 * ((ax - c + im * n) / s_cells) ** 2)
        one.append(e)
    out = mu * one[0][:, None, None] * one[1][None, :, None] * one[2][None, None, :]
    return out


OFFSET = np.array([0.37, -0.21, 0.13])          # sub-cell offset of the centre from a lattice point


def caseI_power(q, n_p=4.0):
    """Dimensionless power of the idealised Case I shape: (q/n_p)^4 below the peak, (q/n_p)^-1 above; peak 1."""
    x = np.asarray(q, float) / n_p
    return np.where(x < 1.0, x ** 4, 1.0 / x)


# ------------------------------------------------------------------------------------------------ T-a1
@cached
def ta1(n, s_cells, mu_milli):
    """Gaussian zeta on N^3, centre off the lattice: spectral profile against the exact one."""
    mu = mu_milli / 1000.0
    box = 1.0
    h = box / n
    centre = np.full(3, n / 2) + OFFSET
    spec = cp.Spectrum(gaussian_field(n, centre, s_cells, mu), box)
    s = s_cells * h
    r = np.linspace(0.25 * s, 4.0 * s, 61)
    p = spec.profile(centre, r)
    ex = cp.gaussian_profile(mu, s, r)
    # non-linear volume average against direct quadrature of the exact profile
    rm = np.sqrt(2.0) * s

    def integrand(x):
        e = cp.gaussian_profile(mu, s, np.array([x]))
        return float(e["c"][0] * (x * np.exp(e["zbar"][0])) ** 2 * np.exp(e["zbar"][0]) * (1.0 + e["rdzeta"][0]))

    em = cp.gaussian_profile(mu, s, np.array([rm]))
    rma = rm * np.exp(em["zbar"][0])
    cbar_ex = 3.0 / rma ** 3 * integrate.quad(integrand, 0.0, rm, epsabs=0, epsrel=1e-13)[0]
    cbar, areal = cp.cbar_nonlinear(spec, centre, rm)
    # the map route at a lattice centre (a second field centred ON a lattice point)
    c2 = np.full(3, n // 2).astype(float)
    spec2 = cp.Spectrum(gaussian_field(n, c2, s_cells, mu), box)
    rmap = np.array([1.0, np.sqrt(2.0), 2.5]) * s
    idx = tuple(int(v) for v in c2)
    e2 = cp.gaussian_profile(mu, s, rmap)
    map_err = 0.0
    for i, rr in enumerate(rmap):
        m = spec2.maps(rr)
        map_err = max(map_err, abs(m["zbar"][idx] - e2["zbar"][i]), abs(m["cl"][idx] - e2["cl"][i]),
                      abs(m["cbl"][idx] - e2["cbl"][i]))
    return dict(n=n, s_cells=s_cells, mu=mu, r_over_s=r / s, c=p.c, c_exact=ex["c"], cl=p.cl, cl_exact=ex["cl"],
                cbl=p.cbl, cbl_exact=ex["cbl"], zbar=p.zbar - p.zbar[0] + ex["zbar"][0], zbar_exact=ex["zbar"],
                err_c=float(np.max(np.abs(p.c - ex["c"]))), err_cl=float(np.max(np.abs(p.cl - ex["cl"]))),
                err_cbl=float(np.max(np.abs(p.cbl - ex["cbl"]))),
                err_dzbar=float(np.max(np.abs((p.zbar - p.zbar[0]) - (ex["zbar"] - ex["zbar"][0])))),
                cbar_nl=cbar, cbar_nl_exact=float(cbar_ex), err_cbar_nl=abs(cbar - cbar_ex), err_map=float(map_err),
                areal_rm=areal, areal_rm_exact=float(rma))


# ------------------------------------------------------------------------------------------------ T-a2
@cached
def ta2(n, s_cells):
    """Amplitude scanned through type II. Exact: max C_l = (8/3) mu/e at r = sqrt2 s; type II iff mu > e/2."""
    box = 1.0
    h = box / n
    s = s_cells * h
    centre = np.full(3, n / 2) + OFFSET
    base = cp.Spectrum(gaussian_field(n, centre, s_cells, 1.0), box)
    sums1 = base.shell_sums(centre)
    mus = np.concatenate([np.linspace(0.2, 1.3, 12), [1.35, 1.3591, 1.3592, 1.37], np.linspace(1.4, 3.0, 17)])
    rows = []
    for mu in mus:
        sums = (sums1[0], mu * sums1[1])
        rs = pk.shell_radius(base, centre, h, 0.25 * box, sums=sums)
        p = base.profile(centre, [rs], sums=sums)
        scan = base.profile(centre, np.geomspace(h, 4 * s, 300), sums=sums)
        rows.append((mu, rs / s, p.cl[0], p.c[0], float(scan.cl.max()), float((1.0 + scan.rdzeta).min())))
    a = np.array(rows)
    return dict(mu=a[:, 0], rs_over_s=a[:, 1], cl=a[:, 2], c=a[:, 3], cl_max=a[:, 4], min_1prz=a[:, 5],
                cl_exact=(8.0 / 3.0) * a[:, 0] / np.e, c_exact=cp.c_from_cl((8.0 / 3.0) * a[:, 0] / np.e),
                type2=a[:, 4] > cp.CL_TYPE2, type2_exact=a[:, 0] > np.e / 2.0, type2_geom=a[:, 5] < 0.0)


# ------------------------------------------------------------------------------------------------ T-a3
def _closed_kernels(y):
    j0 = np.sin(y) / y
    g = (4.0 / 3.0) * (np.sin(y) / y - np.cos(y))
    gb = 4.0 * ((3.0 / y ** 3 - 1.0 / y) * np.sin(y) - 3.0 * np.cos(y) / y ** 2)
    return j0, g, gb


@cached
def ta3(n):
    """One plane wave zeta = A cos(k.x + p): maps and profile against A cos(k.x_c + p) K(kr), K in closed form;
    and the MEANING of the three kernels by direct quadrature (angular mean on the sphere, -(4/3) r d/dr of it,
    (3/r^3) int C_l r^2 dr)."""
    box = 2.0 * np.pi
    nvec = np.array([3, -2, 5])
    amp, ph = 0.7, 0.4
    ax = np.arange(n) * box / n
    arg = nvec[0] * ax[:, None, None] + nvec[1] * ax[None, :, None] + nvec[2] * ax[None, None, :] + ph
    spec = cp.Spectrum(amp * np.cos(arg), box)
    k = float(np.sqrt(nvec @ nvec))
    radii = np.array([0.31, 0.77, 1.3, 2.05])
    err_map = dict(zbar=0.0, cl=0.0, cbl=0.0)
    for r in radii:
        j0, g, gb = _closed_kernels(k * r)
        m = spec.maps(r)
        for key, kern in (("zbar", j0), ("cl", g), ("cbl", gb)):
            err_map[key] = max(err_map[key], float(np.max(np.abs(m[key] - amp * np.cos(arg) * kern))))
    c = np.array([5.3, 11.72, 2.41])
    xc = c * box / n
    rr = np.linspace(0.2, 2.2, 41)
    p = spec.profile(c, rr)
    j0, g, gb = _closed_kernels(k * rr)
    base = amp * np.cos(nvec @ xc + ph)
    err_prof = dict(zbar=float(np.max(np.abs(p.zbar - base * j0))), cl=float(np.max(np.abs(p.cl - base * g))),
                    cbl=float(np.max(np.abs(p.cbl - base * gb))))
    # derivatives of the profile against closed forms: G' = (4/3)(sin y - j1), G'' = (4/3)(cos y - j0 + 2 j1/y)
    y = k * rr
    j1 = np.sin(y) / y ** 2 - np.cos(y) / y
    err_prof["dcl"] = float(np.max(np.abs(p.dcl - base * k * (4.0 / 3.0) * (np.sin(y) - j1))))
    err_prof["d2cl"] = float(np.max(np.abs(p.d2cl - base * k * k * (4.0 / 3.0) * (np.cos(y) - j0 + 2 * j1 / y))))
    # meaning of the kernels, by quadrature that knows nothing of Bessel functions
    mu, w = np.polynomial.legendre.leggauss(80)

    def ang_mean(r):                                   # (1/2) int_-1^1 cos(k r mu) dmu
        return 0.5 * np.sum(w * np.cos(k * r * mu))

    quad = dict(j0=0.0, g=0.0, gbar=0.0)
    for r in radii:
        j0, g, gb = _closed_kernels(k * r)
        quad["j0"] = max(quad["j0"], abs(ang_mean(r) - j0))
        d = 1e-3
        der = (-ang_mean(r + 2 * d) + 8 * ang_mean(r + d) - 8 * ang_mean(r - d) + ang_mean(r - 2 * d)) / (12 * d)
        quad["g"] = max(quad["g"], abs(-(4.0 / 3.0) * r * der - g))
        x = 0.5 * r * (mu + 1.0)
        gl = (4.0 / 3.0) * (np.sin(k * x) / (k * x) - np.cos(k * x))
        quad["gbar"] = max(quad["gbar"], abs(3.0 / r ** 3 * np.sum(0.5 * r * w * gl * x * x) - gb))
    return dict(n=n, err_map=err_map, err_prof=err_prof, quad=quad, y=y, kern_num=np.array([p.zbar, p.cl, p.cbl]) / base,
                kern_exact=np.array([j0 if False else np.sin(y) / y, _closed_kernels(y)[1], _closed_kernels(y)[2]]))


# ------------------------------------------------------------------------------------------------ T-a4
@cached
def ta4(n, order):
    """Geometric compaction (2.5) and the surface form (13.4) on the T-a1 data, s = N/16 cells, mu = 0.5."""
    mu, box = 0.5, 1.0
    h = box / n
    s_cells = n / 16.0
    s = s_cells * h
    centre = np.full(3, n / 2) + OFFSET * (n / 64.0)          # the same physical centre on every mesh
    z = gaussian_field(n, centre, s_cells, mu)
    g = rc.metric_from_z(z)
    ric = rc.ricci_scalar(g, h, order)
    ric_flat = rc.ricci_scalar_flat(z, h, order)
    # exact Ricci scalar on the lattice: R = -2 e^{-2 zeta} (2 lap zeta + |grad zeta|^2), Gaussian zeta
    ax = np.arange(n, dtype=float)
    d = [((ax - c + n / 2) % n - n / 2) * h for c in centre]
    r2 = d[0][:, None, None] ** 2 + d[1][None, :, None] ** 2 + d[2][None, None, :] ** 2
    lap = z * (r2 / s ** 4 - 3.0 / s ** 2)
    grad2 = z * z * r2 / s ** 4
    ric_ex = -2.0 * np.exp(-2.0 * z) * (2.0 * lap + grad2)
    rmax = 4.0 * s
    out = rc.compaction_ricci(g, h, centre, rmax, order, ricci=ric)
    r = out["r"]
    spec = cp.Spectrum(z, box)
    c_spec = spec.profile(centre, r[1:]).c
    c_spec = np.concatenate([[0.0], c_spec])
    ex = cp.gaussian_profile(mu, s, r)
    wl = rc.compaction_willmore(g, h, centre, r[1:], order)
    sel = r >= s
    return dict(n=n, order=order, r_over_s=r / s, c_r=out["c_r"], c_w=np.concatenate([[0.0], wl["c_w"]]),
                c_spec=c_spec, c_exact=ex["c"],
                err_cr=float(np.max(np.abs(out["c_r"] - c_spec)[sel])),
                err_cw=float(np.max(np.abs(np.concatenate([[0.0], wl["c_w"]]) - c_spec)[sel])),
                err_ricci=float(np.max(np.abs(ric - ric_ex)) / np.max(np.abs(ric_ex))),
                err_ricci_flat=float(np.max(np.abs(ric_flat - ric_ex)) / np.max(np.abs(ric_ex))),
                diff_general_flat=float(np.max(np.abs(ric - ric_flat)) / np.max(np.abs(ric_ex))),
                err_area=float(np.max(np.abs(out["area_radius"] - r * np.exp(ex["zbar"])) / s)))


@cached
def ta4_tensor(n):
    """Diagnostic of 13.4 (no criterion): the same data with a TT plane wave of amplitude eps in gt."""
    mu, box, order = 0.5, 1.0, 4
    h = box / n
    s_cells = n / 16.0
    s = s_cells * h
    centre = np.full(3, n / 2) + OFFSET * (n / 64.0)
    z = gaussian_field(n, centre, s_cells, mu)
    spec = cp.Spectrum(z, box)
    rows = []
    for eps in (0.0, 0.01, 0.02, 0.04):
        g = rc.metric_from_z(z, rc.tt_plane_wave(n, eps, (0, 0, 2)))
        cr = rc.compaction_ricci(g, h, centre, 4.0 * s, order)
        r = cr["r"]
        cw = rc.compaction_willmore(g, h, centre, r[1:], order)
        c = spec.profile(centre, r[1:]).c
        i = int(np.argmin(np.abs(r[1:] - np.sqrt(2.0) * s)))
        rows.append((eps, cr["c_r"][1:][i] - c[i], cw["c_w"][i] - c[i], float(np.max(np.abs(cr["c_r"][1:] - c))),
                     float(np.max(np.abs(cw["c_w"] - c)))))
    a = np.array(rows)
    return dict(eps=a[:, 0], dcr_rm=a[:, 1], dcw_rm=a[:, 2], dcr_max=a[:, 3], dcw_max=a[:, 4])


# ------------------------------------------------------------------------------------------------ T-a5
def gaussian_rm_over_s():
    """Radius of the maximum of Cbar_l of a Gaussian zeta in units of s (independent of mu)."""
    res = optimize.minimize_scalar(lambda x: -cp.gaussian_profile(1.0, 1.0, np.array([x]))["cbl"][0],
                                   bounds=(1.0, 4.0), method="bounded", options=dict(xatol=1e-12))
    return float(res.x)


@cached
def ta5(n):
    """Two planted Gaussian peaks at known off-lattice positions and scales."""
    f = n / 64.0
    box = 1.0
    h = box / n
    planted = [dict(x=np.array([16.3, 20.7, 18.1]) * f, s=2.5 * f, mu=0.6),
               dict(x=np.array([44.6, 40.2, 47.9]) * f, s=4.0 * f, mu=0.45)]
    z = sum(gaussian_field(n, p["x"], p["s"], p["mu"]) for p in planted)
    spec = cp.Spectrum(z, box)
    kap = gaussian_rm_over_s()
    res = pk.find_peaks(spec, min_value=1e-3)
    res_p = pk.find_peaks(spec, min_value=1e-3, do_polish=True)
    out = dict(n=n, n_found=len(res["peaks"]), n_edge=len(res["edge"]), n_removed=len(res["removed"]),
               rm_over_s_exact=kap, rows=[], radii_cells=res["radii"] / h)
    for p in planted:
        row = dict(s_cells=p["s"], mu=p["mu"], rm_exact_cells=kap * p["s"])
        for tag, rr in (("fit", res), ("polish", res_p)):
            best = None
            for c in rr["peaks"]:
                d = np.sqrt(np.sum(((c["x"] - p["x"] + n / 2) % n - n / 2) ** 2))
                if best is None or d < best[0]:
                    best = (d, c)
            if best is None:
                row[tag] = None
                continue
            d, c = best
            row[tag] = dict(dx_cells=float(d), rm_cells=c["r_m"] / h, rm_rel=c["r_m"] / h / (kap * p["s"]) - 1.0,
                            value=c["value_fit"], cbl=c["cbl"], rshell_over_s=(c["r_shell"] / h / p["s"]),
                            q=c["q"], type=c["type"], cl_shell=c["cl_shell"], cbar_nl=c["cbar_nl"])
        cl = (8.0 / 3.0) * p["mu"] / np.e
        c0 = cp.c_from_cl(cl)
        d2c = -(16.0 / 3.0) * p["mu"] / np.e / (p["s"] * h) ** 2 * (1.0 - 0.75 * cl)
        row["q_exact"] = float(pk.shape_q(np.sqrt(2.0) * p["s"] * h, c0, d2c))
        row["cbl_exact"] = float(cp.gaussian_profile(p["mu"], 1.0, np.array([kap]))["cbl"][0])
        out["rows"].append(row)
    # a small-amplitude Gaussian: the shape parameter tends to 1
    zs = gaussian_field(n, planted[0]["x"], planted[0]["s"], 1e-4)
    rs = pk.find_peaks(cp.Spectrum(zs, box), min_value=1e-7)
    out["q_small_amplitude"] = rs["peaks"][0]["q"] if rs["peaks"] else np.nan
    return out


# ------------------------------------------------------------------------------------------------ T-a6
def _grf_amplitudes(nmax2, n_p, r0, box):
    """Hemisphere modes and the per-mode rms amplitude of the Cbar_l field of a zeta with the Case I shape:
    <|c_n|^2> = amp^2, field = sum_H 2 Re[c_n e^{ikx}], so sigma_0^2 = sum_H 2 amp^2."""
    nvec, n2 = ms.mode_set(nmax2)
    q = np.sqrt(n2.astype(float))
    amp = np.sqrt(caseI_power(q, n_p) / q ** 3) * np.abs(4.0 * cp.spherical_jn(2, 2.0 * np.pi * q * r0 / box))
    return nvec, n2, amp


@cached
def ta6(n, nmax, nreal):
    """Maxima of a Gaussian field (the Cbar_l(x; r_0) field of a Case-I-like zeta, band |n| <= nmax) above nu,
    against the Bardeen et al. density, on N^3 points."""
    box = 2.0 * np.pi
    n_p = 4.0
    r0 = ms.J2_MAX / n_p
    nvec, n2, amp = _grf_amplitudes(nmax * nmax, n_p, r0, box)
    kmag = 2.0 * np.pi * np.sqrt(n2.astype(float)) / box
    mom = pk.spectral_moments(np.concatenate([amp ** 2, amp ** 2]), np.concatenate([kmag, kmag]), box)
    sig0 = np.sqrt(mom["s0"])
    nus = np.array([-np.inf, 0.0, 1.0, 2.0, 3.0])
    rng = np.random.default_rng(20261204)
    counts = np.zeros((nreal, nus.size))
    var = np.zeros(nreal)
    for i in range(nreal):
        a, _ = wt.draws_numpy(rng, nvec.shape[0])
        f = np.fft.ifftn(wt._fill(amp * a, nvec, n)).real * n ** 3 / sig0
        var[i] = f.var()
        hts = f[pk.spatial_maxima(f)]
        counts[i] = [(hts > v).sum() for v in nus]
    vol = box ** 3
    theory = np.array([pk.bbks_total(mom["rstar"]) if not np.isfinite(v) else
                       pk.bbks_cumulative(v, mom["gamma"], mom["rstar"]) for v in nus]) * vol
    # the differential form must integrate to the closed-form total
    tot_int = pk.bbks_cumulative(-12.0, mom["gamma"], mom["rstar"], nu_hi=14.0) * vol
    mean = counts.mean(0)
    se = counts.std(0, ddof=1) / np.sqrt(nreal)
    return dict(n=n, nmax=nmax, nreal=nreal, nus=nus, mean=mean, se=se, theory=theory, pull=(mean - theory) / se,
                gamma=mom["gamma"], rstar_cells=mom["rstar"] / (box / n), total_integrated=tot_int,
                total_closed=theory[0], var_mean=float(var.mean()), counts=counts)


# ------------------------------------------------------------------------------------------------ T-a7
@cached
def ta7():
    q = np.geomspace(1e-3, 1e3, 121)
    dc = th.delta_c(q)
    qm = np.geomspace(0.05, 50.0, 31)
    return dict(q=q, delta_c=dc, lim0=th.delta_c(1e-7), liminf=th.delta_c(1e9), q_mid=qm,
                series_minus_gamma=np.asarray(th.delta_c(qm)) - th.delta_c_gamma(qm),
                delta_c_q1=th.delta_c(1.0),
                cl_c=th.cl_critical(np.array([0.4, 0.5, 0.587, 0.6])))


# ------------------------------------------------------------------------------------------------ T-a8
def _sigmoid_ensemble(rng, nu_c, w_c, lo, per, width=1.0):
    dens = wt.TargetDensity(lo, [per] * len(lo), width=width)
    st, nt = dens.allocate(rng)
    coll = rng.random(nt.size) < ndtr((nt - nu_c) / w_c)
    w = wt.phi(nt) / dens.g(nt)
    return st, nt, coll, w


@cached
def ta8(nrep):
    """Single-patch picture: nu_t in strata, collapse with probability Phi((nu - nu_c)/w_c), weight phi/g.
    Exact answer Q(nu_c/sqrt(1 + w_c^2)) (restricted to the strata's range, computed by quadrature)."""
    lo = np.arange(5.0, 11.0)
    per = 32
    out = dict(lo=lo, per=per, rows=[])
    for w_c in (0.1, 0.2, 0.3):
        nu_c = 8.0
        exact_full = ab.beta_patch_exact(nu_c, w_c)
        exact = integrate.quad(lambda v: wt.phi(v) * ndtr((v - nu_c) / w_c), lo[0], lo[-1] + 1.0, epsabs=0,
                               epsrel=1e-12, points=[nu_c])[0]
        rng = np.random.default_rng(1000 + int(100 * w_c))
        st, nt, coll, w = _sigmoid_ensemble(rng, nu_c, w_c, lo, per)
        e = ab.estimate(w, coll.astype(float), st)
        bs = ab.bootstrap_log10(w, coll.astype(float), st, rng=np.random.default_rng(7))
        fit = ab.fit_probit(nt, coll)
        ests, ses = np.zeros(nrep), np.zeros(nrep)
        rr = np.random.default_rng(5000 + int(100 * w_c))
        for i in range(nrep):
            s2, n2, c2, w2 = _sigmoid_ensemble(rr, nu_c, w_c, lo, per)
            e2 = ab.estimate(w2, c2.astype(float), s2)
            ests[i], ses[i] = e2["beta"], e2["se"]
        ok = ses > 0
        out["rows"].append(dict(
            w_c=w_c, nu_c=nu_c, exact=exact, exact_full=exact_full, beta=float(e["beta"]), se=float(e["se"]),
            pull=float((e["beta"] - exact) / e["se"]), n_eff=float(e["n_eff"]), n_events=int(e["n_events"]),
            events_s=e["events_s"], p_upper95_s=e["p_upper95_s"], boot=bs["quantiles"], boot_zero=bs["frac_zero"],
            fit_nu_c=fit["nu_c"], fit_w_c=fit["w_c"], fit_cov=fit["cov_nuc_lnwc"], fit_beta=fit["beta_patch"],
            rep_mean=float(ests.mean()), rep_sem=float(ests.std(ddof=1) / np.sqrt(nrep)),
            rep_cover3=float(np.mean(np.abs(ests[ok] - exact) < 3 * ses[ok])),
            rep_log10_std=float(np.std(np.log10(ests[ests > 0]))), rep_ests=ests, rep_ses=ses,
            curve=ab.p_coll_curve(nt, coll, np.arange(5.0, 11.01, 0.25))))
    return out


@cached
def ta8v(nrep, per):
    """Variant recorded after T-a8's outcome (JOURNAL entry 3): strata of width 0.25 on [6.5, 9.5), `per` members
    each; replicas only."""
    lo = np.arange(6.5, 9.5, 0.25)
    rows = []
    for w_c in (0.1, 0.2, 0.3):
        nu_c = 8.0
        exact = integrate.quad(lambda v: wt.phi(v) * ndtr((v - nu_c) / w_c), lo[0], lo[-1] + 0.25, epsabs=0,
                               epsrel=1e-12, points=[nu_c])[0]
        rr = np.random.default_rng(9000 + int(100 * w_c) + per)
        ests, ses = np.zeros(nrep), np.zeros(nrep)
        for i in range(nrep):
            s2, n2, c2, w2 = _sigmoid_ensemble(rr, nu_c, w_c, lo, per, 0.25)
            e2 = ab.estimate(w2, c2.astype(float), s2)
            ests[i], ses[i] = e2["beta"], e2["se"]
        ok = ses > 0
        rows.append(dict(w_c=w_c, exact=exact, exact_full=ab.beta_patch_exact(nu_c, w_c), rep_mean=float(ests.mean()),
                         rep_sem=float(ests.std(ddof=1) / np.sqrt(nrep)),
                         rep_cover3=float(np.mean(np.abs(ests[ok] - exact) < 3 * ses[ok])),
                         rep_log10_std=float(np.std(np.log10(ests[ests > 0]))),
                         rep_median_ratio=float(np.median(ests) / exact), n=per * lo.size))
    return dict(lo=lo, per=per, rows=rows)


# ------------------------------------------------------------------------------------------------ I0
def i0_setup(n):
    """Mode set (n_max = N/4), Case-I-like complex shell factors with a shell-dependent phase (both draws carry
    weight), shift table, response kappa."""
    box = 2.0 * np.pi
    nmax = n // 4
    n_p = 4.0
    r0 = ms.J2_MAX / n_p
    nvec, n2 = ms.mode_set(nmax * nmax)
    shells = np.unique(n2)
    q = np.sqrt(shells.astype(float))
    xq = np.sqrt(caseI_power(q, n_p) / q ** 3) * np.exp(1j * (0.7 + 0.3 * q))
    tab = ms.shift_table(shells, xq, box, r0, nmax * nmax)
    a_n, b_n = ms.per_mode(tab, n2)
    kap = wt.shift_response(nvec, a_n, b_n, n)
    return dict(box=box, nvec=nvec, n2=n2, tab=tab, a_n=a_n, b_n=b_n, kappa=kap, r0=r0)


def _i0_ensemble(setup, n, dens, nus, seed):
    rng = np.random.default_rng(seed)
    st, nt = dens.allocate(rng)
    nm = setup["nvec"].shape[0]
    f = np.zeros((dens.n, len(nus)))
    w, wp, nu0, mx = np.zeros(dens.n), np.zeros(dens.n), np.zeros(dens.n), np.zeros(dens.n)
    for i in range(dens.n):
        a, b = wt.draws_numpy(rng, nm)
        own = wt.nu_field(a, b, setup["nvec"], setup["a_n"], setup["b_n"], n)
        nu, _ = wt.conditioned_member(own, setup["kappa"], nt[i])
        w[i] = wt.mixture_weight(nu, dens)
        nu0[i] = nu[0, 0, 0]
        wp[i] = wt.plain_weight(nu0[i], dens)
        mx[i] = nu.max()
        f[i] = [(nu > v).sum() for v in nus]
    return dict(stratum=st, nu_t=nt, w=w, w_plain=wp, nu0=nu0, f=f, numax=mx)


def _i0_judge(ens, nus, nx):
    rows = []
    for j, v in enumerate(nus):
        exact = nx * ndtr(-v)
        e = ab.estimate(ens["w"], ens["f"][:, j], ens["stratum"])
        p = ab.estimate(ens["w_plain"], ens["f"][:, j], ens["stratum"])
        n = ens["w"].size
        # n_eff restricted to the strata that carry 99 per cent of the estimate
        rows.append(dict(nu=v, exact=exact, est=float(e["beta"]), se=float(e["se"]),
                         pull=float((e["beta"] - exact) / e["se"]) if e["se"] > 0 else np.nan,
                         neff_over_n=float(e["n_eff"] / n), n_events=int(e["n_events"]),
                         plain_est=float(p["beta"]), plain_se=float(p["se"]),
                         plain_pull=float((p["beta"] - exact) / p["se"]) if p["se"] > 0 else np.nan,
                         plain_neff_over_n=float(p["n_eff"] / n), plain_ratio=float(p["beta"] / exact)))
    ew = ab.estimate(ens["w"], np.ones(ens["w"].size), ens["stratum"])
    cond = (~np.isnan(ens["nu_t"])).astype(float)
    ec = ab.estimate(ens["w"], cond, ens["stratum"])
    return dict(rows=rows, sum_w=float(ew["beta"]), sum_w_se=float(ew["se"]), w_max=float(ens["w"].max()),
                w_min=float(ens["w"].min()), sum_w_cond=float(ec["beta"]), sum_w_cond_se=float(ec["se"]),
                n_bulk_reaching=int(np.sum((cond == 0) & (ens["w"] < ens["w"].max() * (1 - 1e-12)))))


def _reach_theory(setup, n, nu_lo):
    """Expected number of maxima of the nu field above nu_lo in the box (Bardeen et al.), without and with the
    lattice clipping of peaks.lattice_clip_dnu."""
    kmag = 2.0 * np.pi * np.sqrt(setup["n2"].astype(float)) / setup["box"]
    pw = setup["a_n"] ** 2 + setup["b_n"] ** 2
    mom = pk.spectral_moments(np.concatenate([pw, pw]), np.concatenate([kmag, kmag]), setup["box"])
    rc_ = mom["rstar"] / (setup["box"] / n)
    dnu = pk.lattice_clip_dnu(nu_lo, mom["gamma"], rc_)
    vol = setup["box"] ** 3
    return dict(npk=pk.bbks_cumulative(nu_lo, mom["gamma"], mom["rstar"]) * vol,
                npk_clipped=pk.bbks_cumulative(nu_lo + dnu, mom["gamma"], mom["rstar"]) * vol, dnu=dnu,
                gamma=mom["gamma"], rstar_cells=rc_)


@cached
def i0_reach(n, nfield):
    """E_q[w] of strata alone = P_p(the box reaches the support). Eight strata of width 0.25 on [5, 7), no
    unconditioned member; and the theory for the focused ensembles' conditioned share (nu = 6, 8)."""
    setup = i0_setup(n)
    dens = wt.TargetDensity(np.arange(5.0, 7.0, 0.25), [nfield // 8] * 8, width=0.25)
    ens = _i0_ensemble(setup, n, dens, [6.0], 14)
    j = _i0_judge(ens, [6.0], n ** 3)
    out = dict(n=n, nfield=nfield, sum_w=j["sum_w"], sum_w_se=j["sum_w_se"], row6=j["rows"][0],
               w_max=j["w_max"], w_min=j["w_min"])
    for v in (5.0, 6.0, 8.0):
        out[f"theory{int(v)}"] = _reach_theory(setup, n, v)
    return out


@cached
def i0(n, nfield):
    """Importance-sampling check on Gaussian fields, N^3, `nfield` members per ensemble (DESIGN I0, P-0).
    Ensembles: W = seven strata [3,10) plus unconditioned members (production-like); F<nu> = one stratum
    [nu, nu+1) plus unconditioned members (focused); S = five strata [5,10) alone (no unconditioned member);
    B = brute force."""
    setup = i0_setup(n)
    nx = n ** 3
    nus = [4.0, 6.0, 8.0]
    nb = nfield // 8
    per = (nfield - nb) // 7
    out = dict(n=n, nfield=nfield, nus=nus, sigma_y=setup["tab"]["sigma_y"], r0_cells=setup["r0"] / (setup["box"] / n))
    dw = wt.TargetDensity(np.arange(3.0, 10.0), [per] * 7, n_bulk=nfield - 7 * per)
    ens = _i0_ensemble(setup, n, dw, nus, 11)
    out["W"] = _i0_judge(ens, nus, nx)
    out["W"]["nu_t"], out["W"]["w"], out["W"]["f"] = ens["nu_t"], ens["w"], ens["f"]
    out["W"]["w_plain"], out["W"]["stratum"] = ens["w_plain"], ens["stratum"]
    for v in nus:
        df = wt.TargetDensity([v], [nfield - nb], n_bulk=nb)
        ef = _i0_ensemble(setup, n, df, [v], 100 + int(v))
        out[f"F{int(v)}"] = _i0_judge(ef, [v], nx)
    ds = wt.TargetDensity(np.arange(5.0, 10.0), [nfield // 5] * 5)
    es = _i0_ensemble(setup, n, ds, [6.0, 8.0], 12)
    out["S"] = _i0_judge(es, [6.0, 8.0], nx)
    # E_q[w] of strata alone = P_p(some x with nu_x in [5, 10)); for rare maxima that is the expected number of
    # maxima above 5 in the box (Bardeen et al.), which the peaks module supplies
    kmag = 2.0 * np.pi * np.sqrt(setup["n2"].astype(float)) / setup["box"]
    pw = setup["a_n"] ** 2 + setup["b_n"] ** 2
    mom = pk.spectral_moments(np.concatenate([pw, pw]), np.concatenate([kmag, kmag]), setup["box"])
    out["S"]["npk_gt5_box"] = pk.bbks_cumulative(5.0, mom["gamma"], mom["rstar"]) * setup["box"] ** 3
    out["S"]["gamma"], out["S"]["rstar_cells"] = mom["gamma"], mom["rstar"] / (setup["box"] / n)
    out["S"]["sigma0_sq"] = mom["s0"]
    db = wt.TargetDensity([], [], n_bulk=nfield)
    eb = _i0_ensemble(setup, n, db, nus, 13)
    out["B"] = _i0_judge(eb, nus, nx)
    out["B"]["p_max_ge_3"] = float(np.mean(eb["numax"] >= 3.0))
    out["B"]["p_max_ge_3_se"] = float(np.sqrt(max(out["B"]["p_max_ge_3"] * (1 - out["B"]["p_max_ge_3"]), 1e-12) / nfield))
    out["B"]["var_nu0"] = float(np.var(eb["nu0"]))
    return out


@cached
def i0_bookkeeping(n):
    """Exactness of the shift algebra: (3.2) applied to the draws against nu + s kappa; nu at the centre by the
    host sum against the FFT; the constrained member has nu = nu_t; the mode set equals the code twin's."""
    setup = i0_setup(n)
    rng = np.random.default_rng(3)
    nvec = setup["nvec"]
    a, b = wt.draws_numpy(rng, nvec.shape[0])
    own = wt.nu_field(a, b, nvec, setup["a_n"], setup["b_n"], n)
    nu_t = 7.3
    nu, s = wt.conditioned_member(own, setup["kappa"], nu_t)
    a2, b2 = wt.apply_shift(a, b, setup["a_n"], setup["b_n"], s)
    nu2 = wt.nu_field(a2, b2, nvec, setup["a_n"], setup["b_n"], n)
    out = dict(err_shift=float(np.max(np.abs(nu - nu2))), err_centre=abs(wt.nu_centre(a, b, setup["a_n"], setup["b_n"]) - own[0, 0, 0]),
               err_target=abs(nu2[0, 0, 0] - nu_t), kappa0=float(setup["kappa"][0, 0, 0]),
               norm=setup["tab"]["norm"], nmodes=int(nvec.shape[0]))
    try:
        at, bt = wt.draws_twin(20261204, nvec)
        import nrpic.scalar_field as sf
        nv2, _ = sf.mode_set((n // 4) ** 2)
        out["twin_modes_equal"] = bool(np.array_equal(nv2, nvec))
        out["twin_var_a"] = float(np.mean(np.abs(at) ** 2))
        out["twin_var_b"] = float(np.mean(np.abs(bt) ** 2))
        out["twin_corr_ab"] = float(abs(np.mean(at * np.conj(bt))))
        out["twin_nu0"] = wt.nu_centre(at, bt, setup["a_n"], setup["b_n"])
    except Exception as exc:                                  # the twin needs the repository's python/ directory
        out["twin_error"] = repr(exc)
    return out


# ------------------------------------------------------------------------------------------------ design numbers
@cached
def design_numbers():
    """Arithmetic of DESIGN.md recomputed: maxima of y j1 and j2; var(C_l(r_m)) = 2.01 A for a narrow peak."""
    r1 = optimize.minimize_scalar(lambda y: -y * cp.spherical_jn(1, y), bounds=(1.5, 4.0), method="bounded",
                                  options=dict(xatol=1e-12))
    r2 = optimize.minimize_scalar(lambda y: -cp.spherical_jn(2, y), bounds=(2.0, 5.0), method="bounded",
                                  options=dict(xatol=1e-12))
    return dict(y_g=float(r1.x), max_yj1=float(-r1.fun), var_factor=float((4.0 / 3.0 * -r1.fun) ** 2),
                y_gbar=float(r2.x), max_j2=float(-r2.fun), patches_np4=float((2 * np.pi * 4 / r1.x) ** 3 / (4 * np.pi / 3)))


# ================================================================================================ allocation study
import multiprocessing as mp

import allocation as al

ALLOC_RANGE = (5.0, 11.0)          # tail strata of width 0.25 on [5, 11) plus [11, inf)
ALLOC_NUC = 8.0
ALLOC_KINDS = ("plain", "lognormal", "jeffreys", "anchored")


def _pmap(fn, args, nproc=None):
    nproc = nproc or int(os.environ.get("PBH_NPROC", "16"))
    with mp.get_context("fork").Pool(nproc) as pool:
        return pool.map(fn, args, chunksize=1)


ALLOC_TAU = 0.05


@cached
def alloc_oracle():
    """Variance factors with the true sigmoid known: relative variance of beta = R/n, for the direct part above
    the truncation share tau."""
    st = al.TailStrata(*ALLOC_RANGE)
    rows = []
    for w_c in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5):
        row = dict(w_c=w_c, beta_full=ab.beta_patch_exact(ALLOC_NUC, w_c))
        for tau in (0.0, 0.01, 0.05, 0.1, 0.2):
            o = al.oracle(st, ALLOC_NUC, w_c, tau)
            row[tau] = dict(r=o["r_neyman"], r_equal=o["r_equal"], nu_lo=o["nu_lo"], tail_share=o["tail_share"],
                            p_lo=o["p_lo"], n_015dex=o["r_neyman"] / (0.15 * np.log(10)) ** 2)
            row["beta"], row["nu_star"] = o["beta"], o["nu_star"]
        rows.append(row)
    return dict(rows=rows, edges=st.edges, prob=st.prob)


def alloc_recommended(w_c, grid=(192, 384, 768, 1536)):
    """Rule fixed in JOURNAL entry 7: the smallest count of the grid with n >= 2 R(tau = 5 per cent)/0.119
    (a standard error of 0.15 dex with a factor 2 for the adaptive steering); None if beyond the grid."""
    r = [row for row in alloc_oracle()["rows"] if abs(row["w_c"] - w_c) < 1e-9][0][ALLOC_TAU]["r"]
    need = 2.0 * r / (0.15 * np.log(10)) ** 2
    ok = [n for n in grid if n >= need]
    return (ok[0] if ok else None), need


def _alloc_sigmoid_one(arg):
    w_c, n_total, seed = arg
    st = al.TailStrata(*ALLOC_RANGE)
    rng = np.random.default_rng(seed)
    ens = al.run_adaptive(rng, st, lambda v: ndtr((v - ALLOC_NUC) / w_c), n_total, tau=ALLOC_TAU)
    h = al.hybrid(st, ens)
    iv = al.all_intervals(h["wy"], h["stratum"], h["nstrata"], h["p_prior"], h["scale"], rng=rng)
    m = h["model"]
    return dict(est=iv["est"] + m, se=iv["se"], fit=ens["fit"], n_s=ens["n_s"], k_s=ens["k_s"], model=m,
                s_lo=ens["s_lo"], **{k: (iv[k][0] + m, iv[k][1] + m) for k in ALLOC_KINDS})


def _alloc_summary(res, exact, n_total):
    est = np.array([r["est"] for r in res])
    out = dict(exact=exact, n=n_total, nrep=len(res), mean_ratio=float(est.mean() / exact),
               sem_ratio=float(est.std(ddof=1) / np.sqrt(est.size) / exact),
               median_ratio=float(np.median(est) / exact), frac_zero=float(np.mean(est <= 0)),
               log10_std=float(np.std(np.log10(est[est > 0]))) if (est > 0).any() else np.nan,
               r_eff=float(n_total * est.var(ddof=1) / exact ** 2), est=est)
    for k in ALLOC_KINDS:
        lo = np.array([r[k][0] for r in res])
        hi = np.array([r[k][1] for r in res])
        out["cover_" + k] = float(np.mean((lo <= exact) & (exact <= hi)))
        out["miss_low_" + k] = float(np.mean(hi < exact))            # the interval lies below the truth
        with np.errstate(divide="ignore", invalid="ignore"):
            wd = np.log10(hi / np.where(lo > 0, lo, np.nan))
        out["width_dex_" + k] = float(np.nanmedian(wd)) if np.isfinite(wd).any() else np.inf
        out["lo_" + k], out["hi_" + k] = lo, hi
    return out


@cached
def alloc_sigmoid(wc_milli, n_total, nrep):
    """The whole procedure (scouting, batches with refits, Neyman on the inflated fit) on the synthetic sigmoid,
    nu_c = 8; `nrep` replicas; coverage of the four intervals."""
    w_c = wc_milli / 1000.0
    st = al.TailStrata(*ALLOC_RANGE)
    exact = al.oracle(st, ALLOC_NUC, w_c)["beta"]
    res = _pmap(_alloc_sigmoid_one, [(w_c, n_total, 7_000_000 + 1000 * wc_milli + 17 * n_total + i) for i in range(nrep)])
    out = _alloc_summary(res, exact, n_total)
    out.update(model_share=float(np.mean([r["model"] for r in res]) / exact),
               nu_lo=st.edges[np.array([r["s_lo"] for r in res])])
    out.update(w_c=w_c, n_s_mean=np.mean([r["n_s"] for r in res], 0), k_s_mean=np.mean([r["k_s"] for r in res], 0),
               fit_nu_c=np.array([r["fit"][0] for r in res]), fit_w_c=np.array([r["fit"][1] for r in res]),
               edges=st.edges)
    return out


_LAT = {}


def _alloc_lattice_one(arg):
    n, w_c, counts, nu_lo, seed = arg
    if n not in _LAT:
        _LAT[n] = i0_setup(n)
    setup = _LAT[n]
    st = al.TailStrata(nu_lo, ALLOC_RANGE[1])
    dens = al.TailDensity(st, counts)
    rng = np.random.default_rng(seed)
    stratum, nu_t = dens.allocate(rng)
    nm = setup["nvec"].shape[0]
    wy = np.zeros(dens.n)
    w = np.zeros(dens.n)
    w_in = 0.0
    for i in range(dens.n):
        a, b = wt.draws_numpy(rng, nm)
        own = wt.nu_field(a, b, setup["nvec"], setup["a_n"], setup["b_n"], n)
        nu, _ = wt.conditioned_member(own, setup["kappa"], nu_t[i])
        w[i] = wt.mixture_weight(nu, dens)
        thr = max(ALLOC_NUC + w_c * rng.standard_normal(), nu_lo)
        wy[i] = w[i] * np.count_nonzero(nu > thr) / n ** 3
        w_in += w[i] * np.count_nonzero(nu >= nu_lo) / n ** 3 / dens.n
    fit = al.fit_probit_map(nu_t, wy > 0)
    scale = np.array([w[stratum == s].mean() if np.any(stratum == s) else 1.0 for s in range(st.k)])
    iv = al.all_intervals(wy, stratum, st.k, st.pcoll(*fit), scale, rng=rng)
    return dict(est=iv["est"], se=iv["se"], fit=fit, sum_w=float(w.mean()), w_in=w_in,
                w_max_over_bound=float(w.max() * dens.c.min() / n ** 3), **{k: iv[k] for k in ALLOC_KINDS})


@cached
def alloc_lattice(n, wc_milli, n_total, nrep):
    """The direct part of the scheme on the I0 lattice set-up (idealised Case I, N^3): tail strata from the
    oracle truncation edge nu_lo (tau = 5 per cent) with the mixture weight (3.3), FIXED Neyman allocation for the
    true sigmoid, at least 2 per stratum (the adaptive steering is tested in alloc_sigmoid). Functional: number
    of cells above max(nu_c + w_c eps, nu_lo), one standard normal eps per member, over N_x:
    exact E = int phi(eps) Q(max(nu_c + w_c eps, nu_lo)) deps."""
    w_c = wc_milli / 1000.0
    full = al.TailStrata(*ALLOC_RANGE)
    nu_lo = al.oracle(full, ALLOC_NUC, w_c, ALLOC_TAU)["nu_lo"]
    st = al.TailStrata(nu_lo, ALLOC_RANGE[1])
    counts = al.neyman(st.prob, st.pcoll(ALLOC_NUC, w_c), n_total, floor=2)
    exact = integrate.quad(lambda e: wt.phi(e) * ndtr(-max(ALLOC_NUC + w_c * e, nu_lo)), -12, 12,
                           epsabs=0, epsrel=1e-11, points=[(nu_lo - ALLOC_NUC) / w_c])[0]
    res = _pmap(_alloc_lattice_one, [(n, w_c, counts, nu_lo, 9_000_000 + 1000 * wc_milli + 13 * n_total + i)
                                     for i in range(nrep)])
    out = _alloc_summary(res, exact, n_total)
    out.update(w_c=w_c, counts=counts, edges=st.edges, nu_lo=nu_lo, sum_w=np.array([r["sum_w"] for r in res]),
               reach=float(ndtr(-nu_lo)) * n ** 3, p_lo=float(ndtr((nu_lo - ALLOC_NUC) / w_c)),
               w_in=np.array([r["w_in"] for r in res]) / float(ndtr(-nu_lo)),      # identity: mean = 1
               w_max_over_bound=float(max(r["w_max_over_bound"] for r in res)),
               fit_nu_c=np.array([r["fit"][0] for r in res]), fit_w_c=np.array([r["fit"][1] for r in res]))
    return out
