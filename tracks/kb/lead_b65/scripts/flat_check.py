#!/usr/bin/env python3
"""kb lead batch 65, part A6: the scale-invariant coefficient Q = Omega_GW,r / A_R^2 for a flat
curvature spectrum, from Pi-Sasaki's kernel (2005.12306 L267-269, A_R = 1, P_R = 1):
    Q = 3 int_0^inf dv int_{|1-v|}^{1+v} du T(u,v) / (u^2 v^2),
in x = u + v in [1, inf), y = u - v in [-1, 1] (du dv = dx dy / 2). The kernel has a log
singularity at x = sqrt(3) and a step there; x is split at sqrt(3) and integrated with adaptive
quadrature, y with Gauss-Legendre. Compared with 2005.12306 L800 (0.783) and 1804.08577 L349
(0.8222, comment 0.8222435684). Prediction: JOURNAL b65-7.
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy import integrate

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from answers_check import T_uv  # noqa: E402  (the kernel of L268-269, as used in run kb-20261202-163351-f69ab0a)

S3 = np.sqrt(3.0)


def inner(x, ny):
    yg, wg = np.polynomial.legendre.leggauss(ny)
    u = 0.5 * (x + yg)
    v = 0.5 * (x - yg)
    ok = (u > 0) & (v > 0)
    val = np.zeros_like(yg)
    val[ok] = T_uv(u[ok], v[ok]) / (u[ok] ** 2 * v[ok] ** 2)
    return 0.5 * np.sum(wg * val)


def q_flat(ny, xmax):
    f = lambda x: inner(x, ny)
    parts = []
    for a, b in [(1.0, S3), (S3, 3.0), (3.0, 30.0), (30.0, xmax)]:
        val, err = integrate.quad(f, a, b, limit=400, epsabs=0, epsrel=1e-11)
        parts.append((val, err))
    tot = sum(p[0] for p in parts)
    return 3 * tot, [3 * p[1] for p in parts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for ny, xmax in [(64, 1e4), (128, 1e5), (256, 1e6)]:
        q, errs = q_flat(ny, xmax)
        rows.append({"ny": ny, "xmax": xmax, "Q": q, "quad_err": errs})
    # tail beyond xmax: T/(u^2 v^2) ~ (16/x^4)(ln x)^2 x 8/15 ... bounded here by the last segment's trend
    res = {"rows": rows, "PS_L800": 0.783, "KT_L349": 0.8222435684,
           "ratio_KT_over_PS": 0.8222435684 / 0.783, "Q_best": rows[-1]["Q"],
           "Q_best_over_PS": rows[-1]["Q"] / 0.783, "Q_best_minus_KT": rows[-1]["Q"] - 0.8222435684}
    with open(os.path.join(a.out, "flat.json"), "w") as f:
        json.dump(res, f, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    P = figstyle.PAL
    fig, ax = plt.subplots(1, 1, figsize=(figstyle.FULL_WIDTH / 2, 3.2))
    xs = np.concatenate([np.linspace(1.0005, S3 - 1e-4, 300), np.linspace(S3 + 1e-4, 6, 300), np.geomspace(6, 1e3, 200)])
    ax.loglog(xs, [max(inner(x, 128), 1e-30) for x in xs], color=P["blue"], label="$\\int dy\\, T/(u^2v^2)/2$")
    ax.axvline(S3, **figstyle.MASK_LINE)
    ax.set_xlabel("$x=u+v$"); ax.set_ylabel("integrand")
    ax.set_title("(A6) flat spectrum: Q = %.7f (KT 0.8222436, PS 0.783)" % res["Q_best"], fontsize=8)
    ax.legend(fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_flat"))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
