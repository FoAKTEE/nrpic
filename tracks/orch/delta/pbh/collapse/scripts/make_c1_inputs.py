"""Inputs and references for the tests of source item C1 (collapse/JOURNAL.md entry 9).

    python3 make_c1_inputs.py OUT [--only w,t,f2,f3,f6] [--workers 8]

Writes into OUT: the NRCOSMO2 files (F2, F3, F6), transfer_mu0.txt and transfer_mu1.txt, fig_transfer.png,
c1_inputs.json (all check numbers) and SHA256SUMS. Units: G = c = 1, H_i = 1 at a_i = 1.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(PBH, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(PBH, "analysis"))
sys.path.insert(0, os.path.join(REPO, "cosmo", "ic"))
import radiation_id as rid          # noqa: E402
import qfamily as qf                # noqa: E402
import threshold as th              # noqa: E402
import nrcosmo2 as nc               # noqa: E402
import linear_transfer as lt        # noqa: E402

PI = np.pi
HUB = 1.0


# ------------------------------------------------------------------ round trip
def check_roundtrip(out):
    import nrp_io
    rng = np.random.default_rng(7)
    shape = (5, 6, 7)
    arrs = [rng.standard_normal(shape) for _ in nc.NAMES]
    fn = os.path.join(out, "roundtrip_test.nrcosmo2")
    nc.write(fn, arrs)
    back = nc.read(fn)
    same = all(np.array_equal(a, back[k]) and a.tobytes() == back[k].tobytes() for a, k in zip(arrs, nc.NAMES))
    fn2 = os.path.join(out, "roundtrip_test_again.nrcosmo2")
    nc.write(fn2, [back[k] for k in nc.NAMES])
    fn1 = os.path.join(out, "roundtrip_test.nrcosmo1")
    nrp_io.write_fields(fn1, arrs[0], arrs[1], arrs[2], arrs[3:9])
    b1, b2 = open(fn1, "rb").read(), open(fn, "rb").read()
    ncell = int(np.prod(shape))
    # first index fastest: element [1, 0, 0] is the second double of each array
    second = float(np.frombuffer(b2[32 + 8:32 + 16])[0])
    return dict(arrays=len(nc.NAMES), bitwise_equal=bool(same), sha_equal=nc.sha256(fn) == nc.sha256(fn2),
                size=os.path.getsize(fn), size_expected_19=32 + 152 * ncell, size_draft_20=32 + 160 * ncell,
                nrcosmo1_stretch_identical=bool(b1[8:] == b2[8:32 + 72 * ncell]),
                first_index_fastest=bool(second == arrs[0][1, 0, 0]), shape_back=list(back["shape"]))


# ------------------------------------------------------------------ transfer function
def make_transfer(out):
    x_i = 0.05
    xs = np.unique(np.r_[np.geomspace(x_i, 1.0, 241), np.linspace(1.0, 20.0, 761)])
    res = {}
    ys = {}
    for mu in (0.0, 1.0):
        y = lt.ode(x_i, xs, mu)
        ys[mu] = y
        an = lt.analytic(x_i, xs) if mu == 0.0 else np.full(len(xs), np.nan)
        a = xs / x_i
        hdr = (f"Linear transfer functions per unit zeta, radiation, zero shift, lapse_harmonic = 1/3, lapse_kdriver = {mu:g}\n"
               f"start x_i = k/(a_i H_i) = {x_i} on the writer's slice (K uniform, alpha = 1); H_i = 1, a_i = 1\n"
               "delta: contrast of the fluid-frame energy density on the code's slices at fixed coordinates\n"
               "phi = -(1/2) ln(chi a^2); A = alpha/a - 1; kappa = K/K_b - 1; Theta = div(v)/k, v coordinate velocity\n"
               "columns: x = k/(aH), a, code time t = a - 1, delta, phi, A, kappa, Theta, delta by the gauge-transformation route (mu = 0 only)")
        np.savetxt(os.path.join(out, f"transfer_mu{mu:g}.txt"), np.c_[xs, a, a - 1.0, y[3], y[0], y[1], y[2], y[4], an],
                   fmt="%.10e", header=hdr)
        i3 = np.argmin(np.abs(xs - 0.3))
        im = np.argmax(np.abs(y[3]))
        r = dict(max_abs_delta=float(np.abs(y[3]).max()), x_of_max=float(xs[im]), delta_at_max=float(y[3][im]),
                 phi_rel_change_at_x0p3=float(y[0][i3] / y[0][0] - 1.0), x_used=float(xs[i3]),
                 delta_at_x1=float(np.interp(1.0, xs, y[3])), phi_at_x1=float(np.interp(1.0, xs, y[0])))
        for xv in (0.1, 0.3, 1.0):
            r[f"phi_rel_change_at_x{xv:g}"] = float(np.interp(xv, xs, y[0]) / y[0][0] - 1.0)
        if mu == 0.0:
            r["max_abs_diff_routes"] = float(np.abs(y[3] - an).max())
            r["x_of_max_diff"] = float(xs[np.argmax(np.abs(y[3] - an))])
            r["max_abs_A_minus_phi_change"] = float(np.abs(y[1] - (y[0] - y[0][0])).max())
            # zeros and extrema of delta for the reader
            sg = np.where(np.diff(np.sign(np.diff(y[3]))) != 0)[0] + 1
            r["extrema_x"] = [float(v) for v in xs[sg][:6]]
            r["extrema_delta"] = [float(v) for v in y[3][sg][:6]]
        res[f"mu{mu:g}"] = r
    d = np.abs(ys[1.0][3] - ys[0.0][3])
    sel = (xs > 1) & (xs < 10)
    res["mu1_vs_mu0_max_diff_over_max"] = float(d[sel].max() / np.abs(ys[0.0][3]).max())
    # start from the conformally flat variant of the writer, for the size of the decaying mode
    ycf = lt.ode(x_i, xs, 0.0, order="cf")
    res["cf_start_max_diff"] = float(np.abs(ycf[3] - ys[0.0][3]).max())
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
        ax[0].plot(xs, ys[0.0][3], "C0-", label=r"$\mu=0$: five linear equations")
        ax[0].plot(xs, lt.analytic(x_i, xs), "k:", lw=1.2, label=r"$\mu=0$: change of slicing of $\Phi$")
        ax[0].plot(xs, ys[1.0][3], "C3--", lw=1, label=r"$\mu=1$ (lapse_kdriver)")
        ax[0].set_ylabel(r"$\delta/\zeta$")
        ax[0].legend(fontsize=7)
        ax[1].loglog(xs, np.abs(ys[0.0][3]), "C0-", label=r"$|\delta|/\zeta$, $\mu=0$")
        ax[1].loglog(xs, (2.0 / 3.0) * xs**2, "k--", lw=0.8, label=r"$\frac{2}{3}x^2$")
        ax[1].loglog(xs, np.abs(ys[0.0][3] - lt.analytic(x_i, xs)) + 1e-16, "C2-", lw=0.8, label="difference of the two routes")
        ax[1].set_ylim(1e-8, 10)
        ax[1].legend(fontsize=7)
        ax[2].semilogx(xs, ys[0.0][0], "C0-", label=r"$\phi/\zeta$ ($\zeta$ read from $\chi$), $\mu=0$")
        ax[2].semilogx(xs, ys[1.0][0], "C3--", lw=1, label=r"$\phi/\zeta$, $\mu=1$")
        ax[2].semilogx(xs, ys[0.0][1], "C1-", lw=0.8, label=r"$A=\alpha/a-1$, $\mu=0$")
        ax[2].legend(fontsize=7)
        for a_ in ax:
            a_.set_xlabel(r"$x=k/(aH)$")
        fig.suptitle("Linear plane wave in a radiation universe, code gauge (zero shift, conformal-time lapse), start x = 0.05", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_transfer.png"), dpi=140)
    except Exception as exc:
        print("no figure:", exc)
    return res


# ------------------------------------------------------------------ F2
def make_f2(out):
    n = 32
    one = np.ones((n, n, n))
    zero = np.zeros((n, n, n))
    rho_b = 3.0 * HUB * HUB / (8.0 * PI)
    arrs = [one, -3.0 * HUB * one, one] + [zero] * 6 + [one, zero, zero, one, zero, one] + [rho_b * one, zero, zero, zero]
    fn = os.path.join(out, "f2_flrw_radiation_n32.nrcosmo2")
    nc.write(fn, arrs)
    return dict(file=os.path.basename(fn), n=n, hubble=HUB, rho=rho_b, rho_repr=repr(rho_b), sha256=nc.sha256(fn))


# ------------------------------------------------------------------ F3
def make_f3(out, workers):
    res = {}
    amp, x_i = 1e-3, 0.05
    k = x_i * HUB
    lam = 2 * PI / k
    for n in (32, 64):
        shape = (n, 16, 16)
        L = (lam, 16 * lam / n, 16 * lam / n)
        X = (np.arange(n) + 0.5) * lam / n
        zeta = np.broadcast_to((amp * np.cos(k * X))[:, None, None], shape).copy()
        d = rid.radiation_id(zeta, L, HUB, order="full", workers=workers)
        cs = rid.constraints(d, rid.Spectral(shape, L, workers))
        c4 = rid.constraints(d, rid.FiniteDifference(shape, L, 4))
        c6 = rid.constraints(d, rid.FiniteDifference(shape, L, 6))
        c2 = rid.constraints(d, rid.FiniteDifference(shape, L, 2))
        fn = os.path.join(out, f"f3_wave_n{n}.nrcosmo2")
        nc.write_data(fn, d)
        back = nc.read(fn)
        delta = d["rho"] / d["rho_b"] - 1.0
        a_d = 2.0 * np.mean(delta[:, 0, 0] * np.cos(k * X))
        res[str(n)] = dict(file=os.path.basename(fn), shape=list(shape), box=[float(v) for v in L], wavelength=lam,
                           cell=lam / n, sha256=nc.sha256(fn),
                           readback_equal=bool(all(np.array_equal(a, back[kk]) for a, kk in zip(nc.arrays_from_data(d), nc.NAMES))),
                           spectral_ham_rel=cs["ham_rel"], spectral_mom_rel=cs["mom_rel"],
                           fd2_ham_rel=c2["ham_rel"], fd2_mom_rel=c2["mom_rel"],
                           fd4_ham_rel=c4["ham_rel"], fd4_mom_rel=c4["mom_rel"],
                           fd6_ham_rel=c6["ham_rel"], fd6_mom_rel=c6["mom_rel"],
                           delta_amp_over_zeta=a_d / amp, delta_linear=(2.0 / 3.0) * x_i**2 * (1 - x_i**2 / 9),
                           psi_minus_1_max=float(np.abs(d["psi"] - 1).max()), u_max=float(np.abs(d["u"]).max()))
    for o in ("fd2", "fd4", "fd6"):
        for c in ("ham", "mom"):
            res[f"ratio_{o}_{c}"] = res["32"][f"{o}_{c}_rel"] / res["64"][f"{o}_{c}_rel"]
    return res


# ------------------------------------------------------------------ F6
def peak_zeta(tab, n, L, r_m):
    """Profile at the cell centres of [-L/2, L/2)^3, peak at the origin (a cell corner), images +-1."""
    spl = CubicSpline(tab["r"] * r_m, tab["zeta"])
    r_out = tab["r"][-1] * r_m
    x = (np.arange(n) + 0.5) * (L / n) - 0.5 * L
    out = np.zeros((n, n, n))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                rr = np.sqrt((x[:, None, None] - a * L) ** 2 + (x[None, :, None] - b * L) ** 2
                             + (x[None, None, :] - c * L) ** 2)
                m = rr < r_out
                out[m] += spl(np.maximum(rr[m], tab["r"][0] * r_m))
    return out


def lagrange_w(X, n, L):
    """Indices and weights of the cubic through the four nearest cell centres (periodic)."""
    s = X / (L / n) - 0.5
    i0 = np.floor(s).astype(int)
    t = s - i0
    w = np.stack([-t * (t - 1) * (t - 2) / 6, (t + 1) * (t - 1) * (t - 2) / 2,
                  -(t + 1) * t * (t - 2) / 2, (t + 1) * t * (t - 1) / 6], axis=1)
    idx = (i0[:, None] + np.arange(-1, 3)[None, :]) % n
    return idx, w


def interp_patch(f, n, L, Xs):
    """f on the patch Xs[0] x Xs[1] x Xs[2] (coordinates from the box minimum)."""
    out = f
    for ax in range(3):
        idx, w = lagrange_w(Xs[ax], n, L)
        out = np.moveaxis(out, ax, 0)
        out = np.einsum("pa,pa...->p...", w, out[idx])
        out = np.moveaxis(out, 0, ax)
    return out


def patch_constraints(d, n, L, centre, hf, m=48, edge=8):
    """Interpolate the 19 file arrays to an m^3 patch of spacing hf about `centre` (from the box centre),
    repair as the code does (unit determinant, trace of Ahat), and return fourth-order residuals in its interior."""
    arrs = nc.arrays_from_data(d)
    Xs = [0.5 * L + centre[a] + (np.arange(m) - m / 2 + 0.5) * hf for a in range(3)]
    p = [interp_patch(a, n, L, Xs) for a in arrs]
    gt = np.empty((3, 3, m, m, m))
    Ah = np.empty((3, 3, m, m, m))
    for q, (i, j) in enumerate(nc.SYM):
        Ah[i, j] = Ah[j, i] = p[3 + q]
        gt[i, j] = gt[j, i] = p[9 + q]
    gi, det = rid.inv3(gt)
    gt = gt / np.cbrt(det)
    gi, _ = rid.inv3(gt)
    Ah = Ah - gt * np.einsum("ij...,ij...->...", gi, Ah) / 3.0
    data = dict(n=(m, m, m), L=m * hf, rho_b=d["rho_b"], psi=p[0], gt=gt, K=float(d["K"]), Ahat=Ah, rho=p[15],
                u=np.array(p[16:19]))
    c = rid.constraints(data, rid.FiniteDifference((m, m, m), m * hf, 4))
    sl = (slice(edge, m - edge),) * 3
    ham = c["ham"][sl]
    mom = c["mom"][(slice(None),) + sl]
    W2 = 1.0 + np.einsum("ij...,i...,j...->...", gi, data["u"], data["u"]) / p[0] ** 4
    Ef = p[15] * (4 * W2 - 1) / 3
    Sf = (4.0 / 3.0) * p[15] * np.sqrt(W2) * data["u"]
    hs = np.sqrt(np.mean((16 * PI * (Ef - d["rho_b"]))[sl] ** 2))
    ms = np.sqrt(np.mean(np.sum((8 * PI * Sf) ** 2, axis=0)[sl]))
    return dict(ham_rel=float(np.sqrt(np.mean(ham ** 2)) / hs), ham_max_rel=float(np.abs(ham).max() / hs),
                mom_rel=float(np.sqrt(np.mean(np.sum(mom ** 2, axis=0))) / ms), local_delta_rms=float(hs / (16 * PI * d["rho_b"])))


def make_f6(out, workers, sizes=(64, 128, 256)):
    q, x_m, box = 1.0, 0.1, 9.2
    r_m = 1.0 / (x_m * HUB)
    L = box * r_m
    dc = float(th.delta_c(q))
    res = dict(q=q, delta_c=dc, r_m=r_m, L=L, one_over_H_rm=x_m)
    for fac, tag in ((1.2, "above"), (0.8, "below")):
        tab = qf.table(q, fac * dc)
        r = dict(C_m=fac * dc, zeta_centre=float(tab["zeta"][0]), R_m_over_r_m=float(tab["R_m"]))
        for n in sizes:
            if fac != 1.2 and n != 64:
                continue
            t0 = time.time()
            try:
                zeta = peak_zeta(tab, n, L, r_m)
                d = rid.radiation_id(zeta, L, HUB, order="full", workers=workers)
            except MemoryError:
                r[f"n{n}"] = "MemoryError"
                continue
            e = dict(min_E_over_rhob=float(d["E"].min() / d["rho_b"]), max_E_over_rhob=float(d["E"].max() / d["rho_b"]),
                     max_abs_h=float(np.abs(d["h"]).max()), max_psi=float(d["psi"].max()),
                     max_W_minus_1=float(d["W"].max() - 1.0), max_abs_u=float(np.abs(d["u"]).max()))
            if n <= 128:
                cs = rid.constraints(d, rid.Spectral(n, L, workers))
                c4 = rid.constraints(d, rid.FiniteDifference(n, L, 4))
                e.update(spectral_ham_rel=cs["ham_rel"], spectral_mom_rel=cs["mom_rel"], spectral_ham_max_rel=cs["ham_max_rel"],
                         fd4_ham_rel=c4["ham_rel"], fd4_mom_rel=c4["mom_rel"], fd4_ham_max_rel=c4["ham_max_rel"])
                del cs, c4
            # what the code would put on refined levels by cubic interpolation of this file
            for name, centre, hf in (("centre_L4", (0.0, 0.0, 0.0), L / 1024), ("centre_L2", (0.0, 0.0, 0.0), L / 256),
                                     ("at_rm_L2", (r_m, 0.0, 0.0), L / 256), ("at_rm_L1", (r_m, 0.0, 0.0), L / 128)):
                e["interp_" + name] = patch_constraints(d, n, L, centre, hf)
            if n in (64, 256) and fac == 1.2 or n == 64:
                fn = os.path.join(out, f"f6_q1_{tag}_n{n}.nrcosmo2")
                nc.write_data(fn, d)
                e["file"], e["sha256"] = os.path.basename(fn), nc.sha256(fn)
            e["seconds"] = time.time() - t0
            r[f"n{n}"] = e
            print("f6", tag, n, json.dumps(e), flush=True)
            del d, zeta
        res[tag] = r
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--only", default="w,t,f2,f3,f6")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--sizes", default="64,128,256")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    jf = os.path.join(a.out, "c1_inputs.json")
    steps = (("w", lambda: check_roundtrip(a.out)), ("t", lambda: make_transfer(a.out)), ("f2", lambda: make_f2(a.out)),
             ("f3", lambda: make_f3(a.out, a.workers)),
             ("f6", lambda: make_f6(a.out, a.workers, tuple(int(s) for s in a.sizes.split(",")))))
    for key, fun in steps:
        if key not in a.only.split(","):
            continue
        t0 = time.time()
        res[key] = fun()
        res[key + "_seconds"] = time.time() - t0
        if key != "f6":
            print(key, json.dumps(res[key], indent=1), flush=True)
        json.dump(res, open(jf, "w"), indent=1)
    with open(os.path.join(a.out, "SHA256SUMS"), "w") as f:
        for name in sorted(os.listdir(a.out)):
            if name.endswith((".nrcosmo2", ".nrcosmo1", ".txt")):
                f.write(f"{nc.sha256(os.path.join(a.out, name))}  {name}\n")


if __name__ == "__main__":
    main()
