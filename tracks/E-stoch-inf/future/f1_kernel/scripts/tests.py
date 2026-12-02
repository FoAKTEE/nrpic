#!/usr/bin/env python3
"""Tests T0-T6 of the radiation-era kernel (JOURNAL entry 1) against the closed forms at their locators.

Usage: tests.py OUTDIR      writes OUTDIR/tests.json, OUTDIR/fig_tests.{pdf,png}
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kt  # noqa: E402
import figstyle as fs  # noqa: E402

# printed values (1804.08577v2 2ndOrderGW_rev.tex)
Q1_PRINTED, Q1_COMMENT = 0.8222, 0.8222435684057772       # L349 and the comment on L349
PH_PRINTED = 19.73                                        # L348
TABLE_NS = [0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4]     # L377
TABLE_Q = [0.8196, 0.7984, 0.7956, 0.8222, 0.8988, 1.074, 1.470, 2.478, 5.783, 24.77, 708.2]  # L379
Q09655 = 0.8149                                           # L367


def printed_digits_ok(mine, printed):
    """mine rounds to the printed value (4 significant digits as printed)."""
    s = f"{printed:.4g}"
    return f"{mine:.4g}" == s, s


def power_law_with_tail(ns, grid, tfit=(1e8, 1e12)):
    """Q(ns) on the grid plus the analytic tail beyond tmax from a fit t^p (a L^2 + b L + c), p = 2 ns - 6."""
    f = kt.power_law(ns)
    body = kt.omega(1.0, f, grid)[0]
    # s-integrated integrand at a few large t (outside the grid's range up to tmax is fine to evaluate)
    tt = np.geomspace(tfit[0], tfit[1], 13)
    x, w = np.polynomial.legendre.leggauss(64)
    s = 0.5 * (x + 1.0)
    ws = 0.5 * w
    g = np.array([np.sum(ws * kt.geom_ts(t, s) * kt.x2I2_ts(t, s) * f(0.5 * (t + s + 1)) * f(0.5 * (t - s + 1)))
                  for t in tt]) / 6.0
    p = 2.0 * ns - 6.0
    L = np.log(tt)
    B = np.vstack([tt ** p * L * L, tt ** p * L, tt ** p]).T
    coef, *_ = np.linalg.lstsq(B, g, rcond=None)
    fit_rel = float(np.max(np.abs(B @ coef - g) / g))
    T = grid.desc["tmax"]
    m = -(p + 1.0)
    LT = np.log(T)
    I0 = T ** (-m) / m
    I1 = T ** (-m) * (LT / m + 1.0 / m ** 2)
    I2 = T ** (-m) * (LT ** 2 / m + 2.0 * LT / m ** 2 + 2.0 / m ** 3)
    tail = coef[0] * I2 + coef[1] * I1 + coef[2] * I0
    return body + tail, body, tail, fit_rel


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    t_start = time.time()
    res = {}
    rng = np.random.default_rng(1)

    # ---------------- T0 three transcriptions
    u = rng.uniform(0.02, 30.0, 20000)
    v = rng.uniform(0.02, 30.0, 20000)
    ok = (np.abs(u - v) < 1.0) & (u + v > 1.0) & (np.abs(u + v - kt.SQ3) > 1e-3)
    u, v = u[ok][:10000], v[ok][:10000]
    t, s = u + v - 1.0, u - v
    a, b, c = kt.x2I2_uv(u, v), kt.x2I2_ts(t, s), kt.x2I2_cfr(u, v)
    g1 = kt.geom_uv(u, v)
    g2 = kt.geom_ts(t, s)
    res["T0"] = dict(npoints=int(u.size), max_rel_uv_vs_ts=float(np.max(np.abs(a - b) / np.abs(a))),
                     max_rel_uv_vs_2604=float(np.max(np.abs(a - c) / np.abs(a))),
                     max_rel_geom_uv_vs_ts=float(np.max(np.abs(g1 - g2) / np.abs(g1))))
    res["T0"]["pass"] = bool(max(res["T0"]["max_rel_uv_vs_ts"], res["T0"]["max_rel_uv_vs_2604"],
                                 res["T0"]["max_rel_geom_uv_vs_ts"]) <= 1e-12)

    # ---------------- T1a monochromatic closed form against the kernel
    kk = np.linspace(0.01, 1.999, 4000)
    kk = kk[np.abs(kk - 2.0 / kt.SQ3) > 1e-3]
    cf, ke = kt.omega_delta(kk), kt.omega_delta_from_kernel(kk)
    res["T1a"] = dict(n=int(kk.size), max_rel=float(np.max(np.abs(cf - ke) / np.abs(cf))))
    res["T1a"]["pass"] = res["T1a"]["max_rel"] <= 1e-12

    # ---------------- T1b narrow lognormal Delta = 0.02
    gfine = kt.Grid(tmin=1e-4, tmax=1e4, dz=0.004, s_panels=256)
    d = 0.02
    kb = np.array([0.02, 0.05, 0.1, 0.3, 0.5, 0.8, 1.6])
    om = kt.omega(kb, kt.lognormal(d), gfine)
    ref = kt.erf_factor(kb, d) * kt.omega_delta(kb)
    tol = np.where(kb <= 0.5, 0.01, 0.03)
    res["T1b"] = dict(delta=d, k=kb.tolist(), omega=om.tolist(), formula=ref.tolist(),
                      ratio=(om / ref).tolist(), tol=tol.tolist(), grid=gfine.desc)
    res["T1b"]["pass"] = bool(np.all(np.abs(om / ref - 1.0) <= tol))
    kcurve = np.concatenate([np.geomspace(0.01, 1.1, 60), np.linspace(1.2, 1.99, 30)])
    om_curve = kt.omega(kcurve, kt.lognormal(d), kt.Grid(tmin=1e-4, tmax=1e4, dz=0.008, s_panels=128))

    # ---------------- T2, T3 power laws; T6 convergence on Q(1)
    gbase = kt.Grid(tmin=1e-8, tmax=1e12, dz=0.02, s_panels=64)
    gref = kt.Grid(tmin=1e-8, tmax=1e12, dz=0.01, s_panels=128)
    q1, q1_body, q1_tail, _ = power_law_with_tail(1.0, gbase)
    q1r, _, _, _ = power_law_with_tail(1.0, gref)
    okd, s = printed_digits_ok(q1, Q1_PRINTED)
    res["T2"] = dict(Q1=q1, Q1_body=q1_body, Q1_tail=q1_tail, printed=Q1_PRINTED, comment=Q1_COMMENT,
                     rel_to_comment=q1 / Q1_COMMENT - 1.0, Ph_coef=24.0 * q1, Ph_printed=PH_PRINTED,
                     pass_=bool(okd and abs(q1 / Q1_COMMENT - 1.0) <= 1e-6))
    res["T6"] = dict(Q1_base=q1, Q1_refined=q1r, rel_change=q1r / q1 - 1.0, base=gbase.desc, refined=gref.desc)
    res["T6"]["pass"] = abs(q1r / q1 - 1.0) < 1e-8
    rows = []
    for ns, qp in zip(TABLE_NS + [0.9655], TABLE_Q + [Q09655]):
        qv, body, tail, fit_rel = power_law_with_tail(ns, gbase)
        okd, s = printed_digits_ok(qv, qp)
        rows.append(dict(ns=ns, Q=qv, body=body, tail=tail, tail_fit_rel=fit_rel, printed=qp,
                         rel=qv / qp - 1.0, digits_ok=bool(okd)))
    res["T3"] = dict(rows=rows)
    res["T3"]["pass"] = bool(all(r["digits_ok"] for r in rows if r["ns"] <= 2.0)
                             and all(abs(r["rel"]) <= 5e-3 for r in rows if r["ns"] > 2.0))

    # ---------------- T4 infrared slope
    d4 = 0.05
    g4 = kt.Grid(tmin=1e-4, tmax=1e6, dz=0.005, s_panels=128)
    k4 = np.array([1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3])
    o4 = kt.omega(k4, kt.lognormal(d4), g4)
    r4 = kt.erf_factor(k4, d4) * kt.omega_delta(k4)
    ks = 2e-3 * np.array([0.95, 1.05])
    os_ = kt.omega(ks, kt.lognormal(d4), g4)
    slope = float(np.log(os_[1] / os_[0]) / np.log(ks[1] / ks[0]))
    res["T4a"] = dict(delta=d4, k=k4.tolist(), omega=o4.tolist(), formula=r4.tolist(), ratio=(o4 / r4).tolist(),
                      slope_at_k2e3=slope)
    res["T4a"]["pass"] = bool(np.all(np.abs(o4 / r4 - 1.0) <= 0.02) and 2.85 <= slope <= 3.15)
    nir, nuv = 4.0, 2.0
    g4b = kt.Grid(tmin=1e-4, tmax=1e9, dz=0.01, s_panels=128)
    kbp = np.array([1e-4, 3e-4, 1e-3, 3e-3, 1e-2])
    ob = kt.omega(kbp, kt.broken_power_law(nir, nuv), g4b)
    br = 1.0 / (2 * nir - 3) + 1.0 / (2 * nuv + 3)
    C = ob / (br * kbp ** 3 * np.log(kbp) ** 2)
    res["T4b"] = dict(n_ir=nir, n_uv=nuv, k=kbp.tolist(), omega=ob.tolist(), C=C.tolist(),
                      review_L1012=12.0, kb_leading=3.2, review_over_C=(12.0 / C).tolist())
    res["T4b"]["pass"] = bool(np.all((C >= 2.2) & (C <= 3.2)) and np.all(np.diff(C) < 0))
    kir = np.geomspace(1e-4, 0.3, 40)
    oir = kt.omega(kir, kt.lognormal(d4), kt.Grid(tmin=1e-4, tmax=1e6, dz=0.01, s_panels=64))

    # ---------------- T5 broad lognormal
    g5 = kt.Grid(tmin=1e-6, tmax=1e9, dz=0.01, s_panels=128)
    rows5 = []
    for d5 in (1.0, 2.0, 4.0, 8.0):
        o = kt.omega(1.0, kt.lognormal(d5), g5)[0]
        rows5.append(dict(delta=d5, omega=o, formula=0.125 / d5 ** 2, ratio=o / (0.125 / d5 ** 2)))
    lim = q1 / (2 * np.pi) / 0.125
    res["T5"] = dict(rows=rows5, large_delta_limit=lim)
    r5 = {r["delta"]: r["ratio"] for r in rows5}
    res["T5"]["pass"] = bool(0.98 <= r5[2.0] <= 1.10 and 0.98 <= r5[4.0] <= 1.10 and 0.85 <= r5[1.0] <= 1.15)
    k5 = np.geomspace(0.05, 20.0, 40)
    o5 = kt.omega(k5, kt.lognormal(2.0), kt.Grid(tmin=1e-6, tmax=1e9, dz=0.02, s_panels=64))

    res["wall_s"] = time.time() - t_start
    with open(os.path.join(out, "tests.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    # ---------------- figure
    fs.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(8.0, 6.4))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.97, wspace=0.28, hspace=0.30)
    ax = axs[0, 0]
    kd = np.linspace(0.005, 1.999, 2000)
    ax.plot(kd, kt.omega_delta(kd), color="k", ls="--", lw=1.0, label=r"$\delta$ peak, KT L322")
    ax.plot(kcurve, om_curve, color=fs.PAL["red"], label=r"lognormal $\Delta=0.02$, this code")
    ax.plot(kcurve, kt.erf_factor(kcurve, d) * kt.omega_delta(kcurve), color=fs.PAL["blue"], ls=":",
            label="erf x KT L322 (review L954)")
    ax.set_yscale("log")
    ax.set_ylim(1e-6, 3)
    ax.set_xlabel(r"$k/k_*$")
    ax.set_ylabel(r"$\Omega_{\rm GW}/A^2$")
    ax.legend(loc="lower center", fontsize=8)
    ax = axs[0, 1]
    ns_t = np.array(TABLE_NS)
    ax.plot(ns_t, TABLE_Q, "o", color=fs.PAL["blue"], label="KT Table L377-379")
    ax.plot([r["ns"] for r in rows], [r["Q"] for r in rows], "x", color=fs.PAL["red"], ms=8, label="this code")
    ax.set_yscale("log")
    ax.set_xlabel(r"$n_s$")
    ax.set_ylabel(r"$Q(n_s)=\Omega_{\rm GW}/A^2$")
    ax.legend(loc="upper left")
    ax = axs[1, 0]
    ax.plot(kir, oir, color=fs.PAL["red"], label=r"lognormal $\Delta=0.05$, this code")
    ax.plot(kir, kt.erf_factor(kir, d4) * kt.omega_delta(kir), color=fs.PAL["blue"], ls=":", label="erf x KT L322")
    ax.plot(kir, 3e2 * kir ** 3, color="k", ls="--", lw=1.0, label=r"$\propto k^3$")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$k/k_p$")
    ax.set_ylabel(r"$\Omega_{\rm GW}/A^2$")
    ax.legend(loc="lower right", fontsize=8)
    ax = axs[1, 1]
    ax.plot(k5, o5 * 4.0, color=fs.PAL["red"], label=r"lognormal $\Delta=2$, this code")
    ax.plot(k5, 0.125 * np.exp(-np.log(k5) ** 2 / 4.0), color=fs.PAL["blue"], ls=":", label="review L986")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(1e-3, 0.3)
    ax.set_xlabel(r"$k/k_p$")
    ax.set_ylabel(r"$\Delta^2\,\Omega_{\rm GW}/A^2$")
    ax.legend(loc="lower center")
    fs.save(fig, os.path.join(out, "fig_tests"))
    print(json.dumps({k: (v.get("pass", v.get("pass_")) if isinstance(v, dict) else v) for k, v in res.items()}, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
