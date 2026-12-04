"""Checks of the initial-data writer (collapse/JOURNAL.md entry 4: P-ID-0, a1, a2, a3, b, c).

    python3 check_id.py OUT [--dump FILE] [--only 0,a1,a2,b,c] [--workers 8]

Writes OUT/check_id.json, OUT/fig_id_linear.png, OUT/fig_id_sphere.png, OUT/fig_id_real.png and the
reference profiles OUT/refprofiles/*.txt. Nothing here shares algebra with the writer except where said.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import scipy.fft as sfft
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(PBH, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(PBH, "analysis"))
sys.path.insert(0, os.path.join(REPO, "python"))
import radiation_id as rid          # noqa: E402
import qfamily as qf                # noqa: E402
import threshold as th              # noqa: E402

PI = np.pi
DUMP = "/work/hdd/bfvt/hwang57/nrpic/scratch/orch/orch-20261204-135738-3535433/p1e-2_n128/pbh.sf.00007.dump"


# ---------------------------------------------------------------- P-ID-0: the family
def check_family(out):
    res = {}
    os.makedirs(os.path.join(out, "refprofiles"), exist_ok=True)
    for q in (0.5, 1.0, 3.0):
        dc = float(th.delta_c(q))
        tab = qf.table(q, dc)
        avg = qf.averaged(q, dc)
        sel = (tab["r"] > 0.05) & (tab["r"] < 3.0)
        zs = CubicSpline(tab["r"], tab["zeta"])
        rzp = tab["r"] * zs(tab["r"], 1)
        c_rec = (2.0 / 3.0) * (1.0 - (1.0 + rzp) ** 2)
        cs = CubicSpline(tab["r"], tab["C"])
        q_zeta = -cs(1.0, 2) / (4.0 * cs(1.0) * (1.0 - 1.5 * cs(1.0)))
        res[str(q)] = dict(delta_c=dc, averaged=avg, averaged_minus_0p4=avg - 0.4,
                           c_from_zeta_max_err=float(np.abs(c_rec - tab["C"])[sel].max()),
                           q_in_zeta_coordinate=float(q_zeta), zeta0=float(tab["zeta"][0]),
                           R_m_over_r_m=tab["R_m"], c_at_rm=float(cs(1.0)))
        # reference profiles for V2: amplitudes around the threshold, 800 rows each
        for fac in (0.90, 0.95, 1.00, 1.05, 1.10):
            t = qf.table(q, fac * dc)
            rr = np.geomspace(1e-3, min(t["r"][-1], 40.0), 800)
            zz, cc, RR = (CubicSpline(t["r"], t[k])(rr) for k in ("zeta", "C", "R"))
            fn = os.path.join(out, "refprofiles", f"q{q:g}_c{fac:.2f}.txt")
            np.savetxt(fn, np.c_[rr, zz, cc, RR], fmt="%.12e",
                       header=(f"q = {q:g}  C_m = {fac:.2f} x delta_c(q) = {fac*dc:.10f}  (delta_c = {dc:.10f})\n"
                               f"zeta(0) = {t['zeta'][0]:.10f}   R_m/r_m = {t['R_m']:.10f}\n"
                               "family of collapse/qfamily.py; columns: r/r_m (zeta coordinate), zeta, C, R/r_m (areal)"))
    return res


# ---------------------------------------------------------------- (a) constraints
def run_constraints(zeta, L, H, workers, fd=True, orders=("full",)):
    out = {}
    n = zeta.shape[0]
    for order in orders:
        d = rid.radiation_id(zeta, L, H, order=order, workers=workers)
        c = rid.constraints(d, rid.Spectral(n, L, workers))
        r = dict(n=n, ham_rel=c["ham_rel"], mom_rel=c["mom_rel"], ham_max_rel=c["ham_max_rel"],
                 ham_rel_total=c["ham_rel_total"],
                 min_E_over_rhob=float(d["E"].min() / d["rho_b"]), max_E_over_rhob=float(d["E"].max() / d["rho_b"]),
                 max_S_over_E=float(np.sqrt(d["S2"]).max() / d["E"].min()), min_det=float(d["det_h"].min()),
                 max_abs_h=float(np.abs(d["h"]).max()), max_W_minus_1=float(d["W"].max() - 1.0),
                 finite=bool(all(np.isfinite(d[k]).all() for k in ("rho", "u", "gt", "Ahat"))))
        del c
        if fd:
            for o in (4, 6):
                c = rid.constraints(d, rid.FiniteDifference(n, L, o))
                r[f"fd{o}_ham_rel"], r[f"fd{o}_mom_rel"] = c["ham_rel"], c["mom_rel"]
                del c
        out[order] = r
        del d
    return out


def check_smooth(workers):
    rng = np.random.default_rng(20261204)
    modes = []
    while len(modes) < 6:
        v = rng.integers(-3, 4, 3)
        if 0 < v @ v <= 9:
            modes.append((v, rng.uniform(0, 2 * PI), rng.uniform(0.5, 1.0)))
    res = {}
    L = 1.0
    H = 2 * PI * 3 / L / 0.3
    for n in (48, 64, 96):
        x = np.arange(n) * L / n
        z = np.zeros((n, n, n))
        for v, ph, a in modes:
            z += a * np.cos(2 * PI * (v[0] * x[:, None, None] + v[1] * x[None, :, None] + v[2] * x[None, None, :]) / L + ph)
        if n == 48:
            scale = 0.8 / np.abs(z).max()          # fixed from the first mesh (the maximum differs little)
        z *= scale
        res[str(n)] = run_constraints(z, L, H, workers, fd=(n == 64), orders=("full", "h", "cf"))
        res[str(n)]["max_abs_zeta"] = float(np.abs(z).max())
    return res


def read_zeta1(dump):
    from nrpic import scalar_field as sf
    dd = sf.read_dump(dump)
    f = dd["fields"]
    hub, pi = -np.mean(f["K"]) / 3.0, np.mean(f["Pi"])
    z1 = -0.5 * np.log(f["chi"] / np.mean(f["chi"])) - (hub / pi) * (f["phi"] - np.mean(f["phi"]))
    return z1 - z1.mean(), float(dd["time"])


def check_real(dump, workers, out):
    z_raw, tdump = read_zeta1(dump)
    n = z_raw.shape[0]
    nmax = n // 4
    L = 1.0
    H = 2 * PI * nmax / L / 0.3
    z = rid.lowpass(z_raw, nmax, workers)
    res = dict(dump=dump, dump_time=tdump, n=n, nmax=nmax, k_max_over_H=0.3,
               sigma_raw=float(z_raw.std()), max_raw=float(z_raw.max()), sigma=float(z.std()), max=float(z.max()),
               min=float(z.min()), power_above_nmax=float(1.0 - z.var() / z_raw.var()))
    t0 = time.time()
    res["native"] = run_constraints(z, L, H, workers, orders=("full", "h", "cf"))
    res["native_seconds"] = time.time() - t0
    print("real native", json.dumps(res["native"]), flush=True)
    z192 = rid.fourier_resample(z, 192, workers)
    res["resample_check"] = float(np.abs(z192[::3, ::3, ::3] - z[::2, ::2, ::2]).max())
    res["n192"] = run_constraints(z192, L, H, workers)
    print("real 192", json.dumps(res["n192"]), flush=True)
    res["native_x1.6"] = run_constraints(1.6 * z, L, H, workers, fd=False)
    res["n192_x1.6"] = run_constraints(1.6 * z192, L, H, workers, fd=False)
    res["native_raw"] = run_constraints(z_raw, L, H, workers)
    # a start four times earlier (k_max/H = 0.075): the same checks
    res["native_early"] = run_constraints(z, L, 4.0 * H, workers, fd=False)
    # figure: slice of zeta, of delta and of the Hamiltonian residual (native, full)
    d = rid.radiation_id(z, L, H, workers=workers)
    c = rid.constraints(d, rid.Spectral(n, L, workers))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        i0 = np.unravel_index(np.argmax(z), z.shape)[2]
        fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.6))
        for a, f, t in ((ax[0], z[:, :, i0], r"$\zeta_1$ (low-passed)"),
                        (ax[1], d["E"][:, :, i0] / d["rho_b"] - 1, r"$E/\rho_b-1$ at $k_{\max}/H=0.3$"),
                        (ax[2], c["ham"][:, :, i0] / c["ham_scale"], "Hamiltonian residual / rms source")):
            im = a.imshow(f.T, origin="lower", cmap="RdBu_r", extent=(0, 1, 0, 1))
            a.set_title(t, fontsize=9)
            fig.colorbar(im, ax=a, shrink=0.8)
        fig.suptitle(f"M1 smoke member p1e-2, 128^3, slice through the maximum of zeta_1 (z index {i0})", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_id_real.png"), dpi=140)
    except Exception as exc:
        print("no figure:", exc)
    return res


# ---------------------------------------------------------------- (b) linear wave
def phi_newton(x):
    """Phi/Phi_p and x dPhi/dx / Phi_p of the radiation transfer function, y = x/sqrt3."""
    y = x / np.sqrt(3.0)
    if y < 0.3:
        f = 1 - y**2 / 10 + y**4 / 280 - y**6 / 15120 + y**8 / 1330560
        g = -y**2 / 5 + y**4 / 70 - y**6 / 2520 + y**8 / 166320
    else:
        f = 3 * (np.sin(y) - y * np.cos(y)) / y**3
        g = 3 * ((y * y - 3) * np.sin(y) + 3 * y * np.cos(y)) / y**3
    return f, g


def exact_ue(x):
    """delta_UE/Phi_p and the factor c_S with S_i = -(H/4 pi) c_S d_i(cos) Phi_p on uniform-expansion slices."""
    f, g = phi_newton(x)
    delta_n = -(2.0 / 3.0) * x * x * f - 2.0 * g - 2.0 * f
    delta_ue = delta_n + 12.0 * (f + g) / (6.0 + x * x)
    c_s = x * x / (6.0 + x * x) * (f + g)
    return delta_ue, c_s


def check_linear(workers, out):
    n, L, amp = 32, 1.0, 1e-6
    nv = np.array([1, 2, 2])
    kv = 2 * PI * nv / L
    k = float(np.sqrt(kv @ kv))
    xg = np.arange(n) * L / n
    th_ = kv[0] * xg[:, None, None] + kv[1] * xg[None, :, None] + kv[2] * xg[None, None, :]
    zeta = amp * np.cos(th_)
    phi_p = -(2.0 / 3.0) * amp
    res = {}
    for order in ("full", "h", "cf"):
        rows = []
        for x in (0.025, 0.05, 0.1, 0.2, 0.4, 0.8):
            H = k / x
            d = rid.radiation_id(zeta, L, H, order=order, workers=workers)
            delta = d["E"] / d["rho_b"] - 1.0
            a_d = 2.0 * np.mean(delta * np.cos(th_))
            sk = (d["S"][0] * kv[0] + d["S"][1] * kv[1] + d["S"][2] * kv[2]) / k
            a_s = 2.0 * np.mean(sk * np.sin(th_))
            du, cs = exact_ue(x)
            e_d = du * phi_p
            e_s = (H * k / (4 * PI)) * cs * phi_p
            u_chk = float(np.abs(d["u"] - d["S"] / ((4.0 / 3.0) * d["rho"])).max() / np.abs(d["u"]).max())
            lead_d = (2.0 / 3.0) * x * x * amp
            rows.append(dict(x=x, delta_data=a_d, delta_exact=e_d, delta_leading=lead_d,
                             dev_delta=a_d / e_d - 1.0, coef_delta=(a_d / e_d - 1.0) / x**2,
                             S_data=a_s, S_exact=e_s, dev_S=a_s / e_s - 1.0, coef_S=(a_s / e_s - 1.0) / x**2,
                             u_rel_err=u_chk, other_harmonics=float(np.sqrt(np.mean((delta - a_d * np.cos(th_))**2)) / abs(a_d))))
        res[order] = rows
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.5))
        xs = np.array([r["x"] for r in res["full"]])
        for order, mk in (("full", "^"), ("h", "o"), ("cf", "s")):
            ax[0].loglog(xs, [abs(r["dev_delta"]) for r in res[order]], mk, label=f"writer, {order}")
            ax[1].loglog(xs, [abs(r["dev_S"]) for r in res[order]], mk, label=f"writer, {order}")
        ax[0].loglog(xs, xs**2 / 6, "k-", lw=0.8, label=r"$x^2/6$ (predicted, h)")
        ax[0].loglog(xs, xs**2 / 9, "k--", lw=0.8, label=r"$x^2/9$ (predicted, cf)")
        ax[1].loglog(xs, 4 * xs**2 / 15, "k-", lw=0.8, label=r"$4x^2/15$ (predicted)")
        ax[0].set_ylabel(r"$|\delta_{\rm data}/\delta_{\rm UE}-1|$")
        ax[1].set_ylabel(r"$|S_{\rm data}/S_{\rm UE}-1|$")
        for a in ax:
            a.set_xlabel(r"$x=k/(aH)$ at the start")
            a.legend(fontsize=7)
        fig.suptitle("Writer against the exact linear growing mode on uniform-expansion slices (radiation)", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_id_linear.png"), dpi=140)
    except Exception as exc:
        print("no figure:", exc)
    return res


# ---------------------------------------------------------------- (c) spherical peak
def sphere_means(f, L, centre, radii, workers):
    """Angular mean of f and its radial derivative on spheres about `centre`, exact for the mesh's Fourier
    series: mean of e^{ik.x} is j0(kr) e^{ik.x_c}."""
    n = f.shape[0]
    fk = sfft.fftn(f, workers=workers) / f.size
    k1 = 2 * PI * np.fft.fftfreq(n, L / n)
    ph = np.exp(1j * (k1[:, None, None] * centre[0] + k1[None, :, None] * centre[1] + k1[None, None, :] * centre[2]))
    c = (fk * ph).ravel()
    km = np.sqrt(k1[:, None, None]**2 + k1[None, :, None]**2 + k1[None, None, :]**2).ravel()
    keep = np.abs(c) > 1e-13 * np.abs(c).max()
    c, km = c[keep].real, km[keep]          # the imaginary parts cancel in the sum over +-k
    m, dm = np.empty(len(radii)), np.empty(len(radii))
    for i, r in enumerate(radii):
        y = km * r
        ys = np.where(y > 1e-6, y, 1.0)
        j0 = np.where(y > 1e-6, np.sin(ys) / ys, 1.0 - y * y / 6)
        j1 = np.where(y > 1e-6, (np.sin(ys) / ys - np.cos(ys)) / ys, y / 3)
        m[i] = np.sum(c * j0)
        dm[i] = -np.sum(c * km * j1)
    return m, dm


def compaction_from_data(d, L, centre, radii, workers):
    """C(r) = (2 H^2 / R) Int_0^r delta R^2 (dR/dr') dr' from the writer's E and conformal factor."""
    H = d["H"]
    delta = d["E"] / d["rho_b"] - 1.0
    db, _ = sphere_means(delta, L, centre, radii, workers)
    zb, dzb = sphere_means(2.0 * np.log(d["psi"]), L, centre, radii, workers)
    R = radii * np.exp(zb)
    Rp = np.exp(zb) * (1.0 + radii * dzb)
    g = db * R * R * Rp
    cum = np.zeros_like(g)                  # Simpson on pairs, trapezoid correction for odd points
    h = radii[1] - radii[0]
    cum[1:] = np.cumsum(0.5 * h * (g[1:] + g[:-1]))
    cum[2::2] = np.cumsum(h * (g[0:-2:2] + 4 * g[1:-1:2] + g[2::2]) / 3.0)
    cm = np.zeros_like(g)
    cm[1:] = 2.0 * H * H * cum[1:] / R[1:]
    return cm, db, zb


def check_sphere(workers, out):
    n, box = 128, 9.2
    r_m = 1.0
    L = box * r_m
    centre = np.array([L / 2] * 3)          # the mesh point (n/2, n/2, n/2)
    radii = np.linspace(0.0, 2.0, 81)
    res, curves = {}, {}
    for q in (0.5, 1.0, 3.0):
        dc = float(th.delta_c(q))
        tab = qf.table(q, dc)
        zeta = qf.zeta_on_mesh(tab, n, L, r_m, images=1)
        c_in = CubicSpline(tab["r"], tab["C"])(np.maximum(radii, tab["r"][0]))
        c_in[0] = 0.0
        # the same from the periodic zeta itself (image sum), to separate the images from the writer
        zb, dzb = sphere_means(zeta, L, centre, radii, workers)
        c_zeta = (2.0 / 3.0) * (1.0 - (1.0 + radii * dzb) ** 2)
        r = dict(delta_c=dc, zeta_centre=float(zeta[n // 2, n // 2, n // 2]), zeta_table_centre=float(tab["zeta"][0]),
                 images_max_dev_over_cm=float(np.abs(c_zeta - c_in).max() / dc))
        for xm in (0.1, 0.05, 0.025):
            H = 1.0 / (xm * r_m)
            for order in ("full", "cf"):
                d = rid.radiation_id(zeta, L, H, order=order, workers=workers)
                cm, _, _ = compaction_from_data(d, L, centre, radii, workers)
                fine = np.linspace(0.7, 1.3, 601)
                rmax = float(fine[np.argmax(CubicSpline(radii, cm)(fine))])
                key = f"x{xm:g}_{order}"
                r[key] = dict(max_dev_over_cm=float(np.abs(cm - c_in).max() / dc),
                              max_dev_vs_periodic_over_cm=float(np.abs(cm - c_zeta).max() / dc),
                              c_at_rm=float(CubicSpline(radii, cm)(1.0)), r_of_max=rmax,
                              min_E_over_rhob=float(d["E"].min() / d["rho_b"]),
                              max_abs_h=float(np.abs(d["h"]).max()))
                if order == "full":
                    cchk = rid.constraints(d, rid.Spectral(n, L, workers))
                    r[key]["ham_rel"], r[key]["mom_rel"] = cchk["ham_rel"], cchk["mom_rel"]
                    del cchk
                curves[(q, xm, order)] = cm
                del d
        r["ratio_dev_x0.1_over_x0.05_full"] = r["x0.1_full"]["max_dev_vs_periodic_over_cm"] / r["x0.05_full"]["max_dev_vs_periodic_over_cm"]
        res[str(q)] = r
        curves[(q, "in")] = c_in
        curves[(q, "zeta")] = c_zeta
        print("sphere", q, json.dumps(r), flush=True)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(2, 3, figsize=(11.5, 6), sharex=True)
        for j, q in enumerate((0.5, 1.0, 3.0)):
            ax[0, j].plot(radii, curves[(q, "in")], "k-", lw=1, label="input C(r)")
            for xm, col in ((0.1, "C3"), (0.05, "C1"), (0.025, "C0")):
                ax[0, j].plot(radii, curves[(q, xm, "full")], ".", ms=2.5, color=col, label=f"from writer, 1/(H r_m) = {xm:g}")
                ax[1, j].semilogy(radii[1:], np.abs(curves[(q, xm, "full")] - curves[(q, "zeta")])[1:], "-", color=col, label=f"full, {xm:g}")
                ax[1, j].semilogy(radii[1:], np.abs(curves[(q, xm, "cf")] - curves[(q, "zeta")])[1:], "--", color=col, lw=0.8, label=f"cf, {xm:g}")
            ax[1, j].semilogy(radii[1:], np.abs(curves[(q, "zeta")] - curves[(q, "in")])[1:], "k:", lw=0.8, label="periodic images")
            ax[0, j].set_title(f"q = {q:g}, C_m = delta_c = {float(th.delta_c(q)):.4f}", fontsize=9)
            ax[1, j].set_xlabel(r"$r/r_m$")
        ax[0, 0].set_ylabel("compaction")
        ax[1, 0].set_ylabel("|C(writer) - C(periodic zeta)|")
        ax[0, 0].legend(fontsize=7)
        ax[1, 2].legend(fontsize=6)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_id_sphere.png"), dpi=140)
    except Exception as exc:
        print("no figure:", exc)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dump", default=DUMP)
    ap.add_argument("--only", default="0,a1,b,c,a2")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    fn = os.path.join(a.out, "check_id.json")
    for key, fun in (("0", lambda: check_family(a.out)), ("a1", lambda: check_smooth(a.workers)),
                     ("b", lambda: check_linear(a.workers, a.out)), ("c", lambda: check_sphere(a.workers, a.out)),
                     ("a2", lambda: check_real(a.dump, a.workers, a.out))):
        if key not in a.only.split(","):
            continue
        t0 = time.time()
        res[key] = fun()
        res[key + "_seconds"] = time.time() - t0
        print(key, "done in", round(time.time() - t0, 1), "s", flush=True)
        if key != "c" and key != "a2":
            print(json.dumps(res[key], indent=1), flush=True)
        json.dump(res, open(fn, "w"), indent=1)


if __name__ == "__main__":
    main()
