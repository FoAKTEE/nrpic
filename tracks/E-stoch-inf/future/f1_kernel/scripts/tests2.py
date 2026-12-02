#!/usr/bin/env python3
"""Follow-up tests T7a-T7d (JOURNAL entry 3).

Usage: tests2.py OUTDIR    writes OUTDIR/tests2.json, OUTDIR/fig_tests2.{pdf,png}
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
from tests import power_law_with_tail  # noqa: E402


def jdef(o):
    return o.tolist() if hasattr(o, "tolist") else (o.item() if hasattr(o, "item") else str(o))


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    res = {}
    # T7a the zero at sqrt(2/3)
    gf = kt.Grid(tmin=1e-3, tmax=1e3, dz=0.003, s_panels=320)
    ks = np.array([0.7, 0.8, 0.9])
    r = {}
    for d in (0.02, 0.01):
        o = kt.omega(ks, kt.lognormal(d), gf)
        r[str(d)] = (o / (kt.erf_factor(ks, d) * kt.omega_delta(ks))).tolist()
    ex2, ex1 = r["0.02"][1] - 1.0, r["0.01"][1] - 1.0
    res["T7a"] = dict(k=ks, ratio=r, excess_ratio_0p02_over_0p01=ex2 / ex1,
                      pass_=bool(ex2 / ex1 >= 3.0 and abs(r["0.02"][0] - 1) <= 0.01 and abs(r["0.02"][2] - 1) <= 0.01))
    # T7b the infrared ratio from the s-average of the kernel
    def Rt(t):
        x, w = np.polynomial.legendre.leggauss(200)
        s = 0.5 * (x + 1.0)
        f = kt.geom_ts(t, s) * kt.x2I2_ts(t, s)
        f0 = kt.geom_ts(t, 0.0) * kt.x2I2_ts(t, 0.0)
        return float(np.sum(0.5 * w * f) / f0)
    g4 = kt.Grid(tmin=1e-4, tmax=1e6, dz=0.005, s_panels=128)
    rows = []
    for d, kk in ((0.05, 1e-3), (0.05, 3e-3), (0.02, 2e-4), (0.02, 1e-3)):
        o = kt.omega(np.array([kk]), kt.lognormal(d), g4)[0]
        meas = o / (kt.erf_factor(kk, d) * kt.omega_delta(kk))
        pred = Rt(2.0 / kk - 1.0)
        rows.append(dict(delta=d, k=kk, measured=meas, predicted=pred, rel=meas / pred - 1.0))
    res["T7b"] = dict(rows=rows, eight_fifteenths=8 / 15, R_of_t={str(t): Rt(t) for t in (10.0, 100.0, 1e3, 1e4, 1e5)},
                      pass_=bool(all(abs(x["rel"]) <= 0.02 for x in rows if x["k"] <= 1e-3 and x["delta"] == 0.05)))
    # T7c Q(n_s) near 0.8, two grids
    gb = kt.Grid(tmin=1e-8, tmax=1e12, dz=0.02, s_panels=64)
    gr = kt.Grid(tmin=1e-8, tmax=1e12, dz=0.01, s_panels=128)
    nsg = np.round(np.arange(0.6, 1.0001, 0.05), 3)
    qb = [power_law_with_tail(n, gb)[0] for n in nsg]
    qr = [power_law_with_tail(n, gr)[0] for n in nsg]
    i8 = int(np.argmin(np.abs(nsg - 0.8)))
    # smoothness: quartic fit through all but 0.8, residual at 0.8
    m = np.arange(nsg.size) != i8
    cf = np.polyfit(nsg[m], np.array(qr)[m], 4)
    res["T7c"] = dict(ns=nsg, Q_base=qb, Q_refined=qr, base_minus_refined_max=float(np.max(np.abs(np.array(qb) - qr))),
                      fit_residual_at_0p8=float(qr[i8] - np.polyval(cf, 0.8)), printed_0p8=0.7956, mine_0p8=qr[i8],
                      pass_=bool(abs(qr[i8] - np.polyval(cf, 0.8)) < 1e-5 and abs(qb[i8] - qr[i8]) < 1e-6))
    # T7d third grid for Q(1)
    g3 = kt.Grid(tmin=1e-8, tmax=1e12, dz=0.005, s_panels=256)
    q3 = power_law_with_tail(1.0, g3)[0]
    q2 = power_law_with_tail(1.0, gr)[0]
    q1 = power_law_with_tail(1.0, gb)[0]
    res["T7d"] = dict(Q_base=q1, Q_refined=q2, Q_fine=q3, fine_minus_refined=q3 - q2, base_minus_fine=q1 - q3,
                      comment=0.8222435684057772, pass_=bool(abs(q3 - q2) < 1e-7))
    res["wall_s"] = time.time() - t0
    with open(os.path.join(out, "tests2.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=jdef)

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.3))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.15, top=0.95, wspace=0.32)
    ax = axs[0]
    tt = np.geomspace(3.0, 1e5, 60)
    ax.plot(tt, [Rt(t) for t in tt], color=fs.PAL["blue"], label=r"$\langle G\,x^2\bar I^2\rangle_s/(G\,x^2\bar I^2)_{s=0}$")
    ax.axhline(8 / 15, color="k", ls="--", lw=1.0, label="8/15")
    ax.plot([2 / x["k"] - 1 for x in rows], [x["measured"] for x in rows], "x", color=fs.PAL["red"], ms=8,
            label="measured ratio to erf x L322")
    ax.set_xscale("log")
    ax.set_xlabel(r"$t=2/\tilde k-1$")
    ax.set_ylabel("infrared ratio")
    ax.legend(loc="upper right", fontsize=8)
    ax = axs[1]
    ax.plot(nsg, qr, "-", color=fs.PAL["red"], label="this code")
    ax.plot([0.6, 0.8, 1.0], [0.7984, 0.7956, 0.8222], "o", color=fs.PAL["blue"], label="KT Table L377-379")
    ax.set_xlabel(r"$n_s$")
    ax.set_ylabel(r"$Q(n_s)$")
    ax.legend(loc="upper left")
    fs.save(fig, os.path.join(out, "fig_tests2"))
    print(json.dumps({k: (v.get("pass_") if isinstance(v, dict) else v) for k, v in res.items()}, default=jdef))


if __name__ == "__main__":
    main()
