#!/usr/bin/env python3
"""A-T0: the table potential in differences of the node values (journal JOURNAL-defects.md,
entry 1): the Python twin nrpic.scalar_field.table_eval, and the two forms of the Hermite
derivative compiled with the compiler and the contraction of the builds (hermite_forms.cpp).

  t_twin.py <outdir>

Checks (each True/False in t_twin.json, with the numbers):
 1 twin, flat table of Track E (analysis/flat_defect/inputs/flat_table.txt): V == V0, V' == 0,
   V'' == 0 exactly at 10^4 points
 2 twin, a cubic on a coarse table: V, V', V'' to rounding
 3 twin: NaN gives NaN, +-inf and points beyond the ends take the tangent
 4 compiled, -ffp-contract=fast and off, flat nodes (f0 = f1 = V0, D = 0, h of E's table):
   the old form gives V' != 0 under contraction (the defect), the new form 0 exactly under both
 5 compiled, a sloped table with a large offset (V0 + s phi + c phi^2): error of V', V'' of both
   forms against the exact rational value of the cubic through the same double node values
 6 twin against the compiled new form (no contraction): equal to rounding
 7 nrpic.sf_multi.Potential takes a table field (V, gradient, V_IJ)
"""
import json
import os
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "python"))
from nrpic import scalar_field as sf   # noqa: E402
from nrpic import sf_multi             # noqa: E402
from nrpic import figstyle             # noqa: E402
figstyle.use_style()
import matplotlib                      # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt        # noqa: E402

FLAGS = ["-O2", "-march=icelake-server"]


def build(out, contract):
    exe = out / f"hermite_{contract}"
    subprocess.run(["g++"] + FLAGS + [f"-ffp-contract={contract}", "-o", str(exe),
                                      str(HERE / "hermite_forms.cpp")], check=True)
    return exe


def run_forms(exe, rows):
    text = "".join(" ".join(float(x).hex() if False else repr(float(x)) for x in r) + "\n"
                   for r in rows)
    p = subprocess.run([str(exe)], input=text, capture_output=True, text=True, check=True)
    return np.array([[float.fromhex(x) for x in line.split()]
                     for line in p.stdout.splitlines()])


def exact(t, f0, f1, d0, d1, h):
    """V', V'' of the cubic Hermite polynomial through the given doubles, in rationals"""
    t, f0, f1, d0, d1, h = (Fraction(float(x)) for x in (t, f0, f1, d0, d1, h))
    df = f1 - f0
    dv = 6*t*(1 - t)*df/h + (3*t*t - 4*t + 1)*d0 + (3*t*t - 2*t)*d1
    d2 = ((6 - 12*t)*df/h + (6*t - 4)*d0 + (6*t - 2)*d1)/h
    return dv, d2


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261202)
    res, ok = {}, {}

    # 1 flat table
    tab = sf.read_potential_table(HERE.parent / "flat_defect" / "inputs" / "flat_table.txt")
    h = (tab[0][-1] - tab[0][0])/(len(tab[0]) - 1)
    x = rng.uniform(tab[0][0], tab[0][-1], 10000)
    v, dv, d2 = sf.table_eval(tab, x)
    res["1"] = dict(h=h, V0=float(tab[1][0]), max_abs_dv=float(np.max(np.abs(dv))),
                    max_abs_d2=float(np.max(np.abs(d2))),
                    max_abs_v_minus_v0=float(np.max(np.abs(v - tab[1][0]))))
    ok["1"] = bool(np.all(dv == 0.0) and np.all(d2 == 0.0) and np.all(v == tab[1][0]))

    # 2 a cubic
    c = (0.3, -0.7, 1.1, 0.45)
    pc = np.polynomial.Polynomial(c)
    xs = np.linspace(-1.0, 2.0, 31)
    tabc = (xs, pc(xs), pc.deriv()(xs))
    x = rng.uniform(-1.0, 2.0, 10000)
    v, dv, d2 = sf.table_eval(tabc, x)
    res["2"] = dict(err_v=float(np.max(np.abs(v - pc(x)))),
                    err_dv=float(np.max(np.abs(dv - pc.deriv()(x)))),
                    err_d2=float(np.max(np.abs(d2 - pc.deriv(2)(x)))))
    ok["2"] = res["2"]["err_v"] < 1e-14 and res["2"]["err_dv"] < 1e-13 \
        and res["2"]["err_d2"] < 1e-11

    # 3 arguments outside
    v, dv, d2 = sf.table_eval(tabc, np.array([np.nan, np.inf, -np.inf, -3.0, 5.0]))
    lo = pc(-1.0) + pc.deriv()(-1.0)*(-2.0)
    hi = pc(2.0) + pc.deriv()(2.0)*3.0
    res["3"] = dict(v=[repr(float(a)) for a in v], dv=[repr(float(a)) for a in dv])
    ok["3"] = bool(np.isnan(v[0]) and np.isnan(dv[0]) and np.isnan(d2[0])
                   and v[1] == np.inf and v[2] == np.inf and dv[1] == pc.deriv()(2.0)
                   and dv[2] == pc.deriv()(-1.0)   # the lower tangent has slope -1.55: +inf
                   and abs(v[3] - lo) < 1e-14 and abs(v[4] - hi) < 1e-13
                   and d2[3] == 0.0 and d2[4] == 0.0)

    # 4 compiled forms on flat nodes
    exe = {k: build(out, k) for k in ("fast", "off")}
    v0 = float(tab[1][0])
    ts = rng.uniform(0.0, 1.0, 20000)
    rows = [(t, v0, v0, 0.0, 0.0, h) for t in ts]
    flat = {k: run_forms(exe[k], rows) for k in exe}
    res["4"] = {k: dict(old_dv_max=float(np.max(np.abs(a[:, 1]))),
                        old_dv_nonzero=int(np.count_nonzero(a[:, 1])),
                        old_d2_max=float(np.max(np.abs(a[:, 2]))),
                        old_v_spread=float(np.max(np.abs(a[:, 0] - v0))),
                        new_dv_nonzero=int(np.count_nonzero(a[:, 4])),
                        new_d2_nonzero=int(np.count_nonzero(a[:, 5])),
                        new_v_exact=bool(np.all(a[:, 3] == v0))) for k, a in flat.items()}
    ok["4"] = all(res["4"][k]["new_dv_nonzero"] == 0 and res["4"][k]["new_d2_nonzero"] == 0
                  and res["4"][k]["new_v_exact"] for k in exe) \
        and res["4"]["fast"]["old_dv_nonzero"] > 0

    # 5 a sloped table with a large offset, node spacing of E's table
    s1, c2 = 3.0e-4, 2.0e3
    nodes = np.arange(64)*h
    fv = v0 + s1*nodes + c2*nodes**2
    fd = s1 + 2.0*c2*nodes
    idx = rng.integers(0, 63, 3000)
    ts5 = rng.uniform(0.0, 1.0, 3000)
    rows = [(t, fv[n], fv[n+1], fd[n], fd[n+1], h) for t, n in zip(ts5, idx)]
    ex = [exact(*r) for r in rows]
    exd = np.array([float(e[0]) for e in ex])
    exd2 = np.array([float(e[1]) for e in ex])
    slo = {k: run_forms(exe[k], rows) for k in exe}
    res["5"] = dict(dv_scale=float(np.max(np.abs(exd))), d2_scale=float(np.max(np.abs(exd2))),
                    eps_v0_over_h=float(np.finfo(float).eps*v0/h))
    for k, a in slo.items():
        res["5"][k] = dict(old_dv_err=float(np.max(np.abs(a[:, 1] - exd))),
                           new_dv_err=float(np.max(np.abs(a[:, 4] - exd))),
                           old_d2_err=float(np.max(np.abs(a[:, 2] - exd2))),
                           new_d2_err=float(np.max(np.abs(a[:, 5] - exd2))))
    ok["5"] = all(res["5"][k]["new_dv_err"] < 1e-15*res["5"]["dv_scale"]*20
                  and res["5"][k]["new_d2_err"] < 1e-3*res["5"][k]["old_d2_err"]
                  for k in exe)

    # 6 twin against the compiled new form
    x6 = nodes[idx] + ts5*h
    v6, dv6, d26 = sf.table_eval((nodes, fv, fd), x6)
    res["6"] = dict(dv_diff=float(np.max(np.abs(dv6 - exd))),
                    d2_diff_rel=float(np.max(np.abs(d26 - exd2))/np.max(np.abs(exd2))))
    # the twin forms t from phi (one rounding of s = phi/h of relative size eps n): a
    # difference of order eps n |V''| h in V'
    ok["6"] = res["6"]["dv_diff"] < 1e-13*res["5"]["dv_scale"]*64 \
        and res["6"]["d2_diff_rel"] < 1e-9

    # 7 several fields
    pot = sf_multi.Potential([("quadratic", dict(mass=2.0)), ("table", dict(table=tabc))],
                             vint="bilinear", g={(1, 2): 0.5})
    ph = np.array([0.3, 0.7])
    v7 = pot.v(ph)
    g7 = pot.dv(ph)
    m7 = pot.d2v(ph)
    ref_v = 2.0*0.09 + pc(0.7) + 0.5*0.21
    ref_g = np.array([4.0*0.3 + 0.5*0.7, pc.deriv()(0.7) + 0.5*0.3])
    res["7"] = dict(v_err=float(abs(v7 - ref_v)), g_err=float(np.max(np.abs(g7 - ref_g))),
                    m22_err=float(abs(m7[1, 1] - pc.deriv(2)(0.7))))
    ok["7"] = res["7"]["v_err"] < 1e-14 and res["7"]["g_err"] < 1e-13 \
        and res["7"]["m22_err"] < 1e-11

    # figure: (a) flat nodes, V' of both forms under contraction; (b) sloped table, errors
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.2))
    a = flat["fast"]
    axs[0].plot(ts, a[:, 1], ".", ms=1.0, color="C3", label="core-v0.12 form, contracted",
                rasterized=True)
    axs[0].plot(ts, flat["off"][:, 1], ".", ms=1.0, color="C0",
                label="core-v0.12 form, no contraction", rasterized=True)
    axs[0].plot(ts, a[:, 4], "-", lw=1.0, color="k", label="differences (both)")
    axs[0].set_xlabel(r"$t$ within a table interval")
    axs[0].set_ylabel(r"$V'$ of a flat table ($V_0=0.119$, $h=4.5\times10^{-10}$)")
    axs[0].legend(fontsize=6, loc="upper right")
    b = slo["fast"]
    axs[1].semilogy(ts5, np.abs(b[:, 1] - exd) + 1e-30, ".", ms=1.5, color="C3",
                    label=r"$V'$, core-v0.12 form", rasterized=True)
    axs[1].semilogy(ts5, np.abs(b[:, 4] - exd) + 1e-30, ".", ms=1.5, color="k",
                    label=r"$V'$, differences", rasterized=True)
    axs[1].axhline(res["5"]["eps_v0_over_h"], color="0.5", lw=0.8, ls="--")
    axs[1].text(0.02, res["5"]["eps_v0_over_h"]*1.5, r"$\epsilon V_0/h$", fontsize=7)
    axs[1].axhline(np.finfo(float).eps*res["5"]["dv_scale"], color="0.5", lw=0.8, ls=":")
    axs[1].text(0.02, np.finfo(float).eps*res["5"]["dv_scale"]*1.5, r"$\epsilon |V'|$",
                fontsize=7)
    axs[1].set_xlabel(r"$t$ within a table interval")
    axs[1].set_ylabel("error against the exact cubic (sloped table)")
    axs[1].legend(fontsize=6, loc="center right")
    fig.tight_layout()
    fig.savefig(out / "fig_twin.png", dpi=200)
    fig.savefig(out / "fig_twin.pdf")

    res["ok"] = ok
    res["all"] = all(ok.values())
    (out / "t_twin.json").write_text(json.dumps(res, indent=1))
    for k in sorted(ok):
        print(k, "HELD" if ok[k] else "FAILED", json.dumps(res[k]))
    print("ALL", res["all"])
    return 0 if res["all"] else 1


if __name__ == "__main__":
    sys.exit(main())
