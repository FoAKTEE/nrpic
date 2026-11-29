#!/usr/bin/env python3
"""Lead's own check of scope-review findings B1-B3 (predictions K1-K4, ../JOURNAL.md
2026-11-29 00:50). Writes check_b123.json and check_b123.png/.pdf into OUTDIR.

    python3 check_b123.py OUTDIR

K1  synthetic TT fields through the population's own estimator (analyze_gr.Modes.measures,
    compare_legs.band_rms2): R_rel in the files' form and in the exact band power.
K2  the factor a in every row of the second G2 review (raw_form / raw_exact), and R_rel of the
    1 ppc members in both forms at a = 16, 25, 32, 49, 66.
K3  the shift bracket R_s(a)/R_s(2a) - 1 from the same rows (Gamma driver over zero shift).
K4  the linear tensor transient of conformally flat data (h = h' = 0 at tau0 = 2), own ODE.
"""
import json
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import spherical_jn, spherical_yn

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))          # tracks/B-emd-gw
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
sys.path.insert(0, os.path.join(TRK, "gw_diag"))
from nrpic import figstyle as fs                   # noqa: E402
import matplotlib                                  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                    # noqa: E402
import analyze_gr as ag                            # noqa: E402
from compare_legs import band_rms2                 # noqa: E402
from gwdiag.grid import Grid                       # noqa: E402
from gwdiag import tt                              # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
L = 8.0
KF = 2*np.pi/L
RHO_C = 3.0/(8.0*np.pi)
C = KF**2/(32*np.pi*RHO_C)
NB = 8
EPOCHS = (16.0, 25.0, 32.0, 49.0, 66.0)


def k1():
    n = 32
    grid = Grid((n, n, n), (L, L, L), (0.0, 0.0, 0.0))
    md = ag.Modes(grid)
    rng = np.random.default_rng(20261129)
    S6 = np.empty((3, 3, n, n, n))
    for i in range(3):
        for j in range(i, 3):
            S6[i, j] = S6[j, i] = rng.standard_normal((n, n, n))
    T = tt.tt_project_fourier(S6, grid)
    a = 16.0
    out = {}
    _, _, specB = md.measures(T, 2*a)           # 0.014 member at 2a
    _, _, specA = md.measures(4*T, a)           # 0.028 member at a: h exactly 4 times
    formB, formA = band_rms2(specB, NB), band_rms2(specA, NB)
    exB, exA = formB/(C*2*a), formA/(C*a)
    out["R_form"] = float(np.sqrt(formA/formB)/4 - 1)
    out["R_exact"] = float(np.sqrt(exA/exB)/4 - 1)
    out["expected_form"] = float(2**-0.5 - 1)
    # the exact band power computed directly from T, not from the form (no a anywhere)
    p = (np.abs(T)**2).sum((0, 1))*md.w*md.ok/md.N**2
    band = md.ok & (md.nk >= 1) & (md.nk <= NB)
    out["exact_direct_over_form_at_a"] = float(p[band].sum()/(formB/(C*2*a)))
    out["holds"] = bool(abs(out["R_form"] - out["expected_form"]) < 1e-12 and abs(out["R_exact"]) < 1e-12)
    return out


def rows():
    return [json.loads(l) for l in open(f"{S}/B-20261128-085358-7d3a1b4/rows.jsonl")]


def k2_factor(rr):
    q = [r["raw_form"]/(C*r["a"]*r["raw_exact"]) for r in rr]
    qc = [r["cor_form"]/(C*r["a"]*r["cor_exact"]) for r in rr if "cor_form" in r]
    return {"q_raw_minmax": [min(q), max(q)], "q_cor_minmax": [min(qc), max(qc)],
            "holds": bool(max(abs(x - 1) for x in q + qc) < 1e-9)}


def series(fn):
    d = json.load(open(fn))
    d = d[0] if isinstance(d, list) else d
    a, form = [], []
    for x in d["dumps"]:
        if "spec_raw" not in x:
            continue
        a.append(x["a"])
        form.append(band_rms2(x["spec_raw"], NB))
    a, form = np.array(a), np.array(form)
    o = np.argsort(a)
    return a[o], form[o]


def interp_log(x, xs, ys):
    if x < xs.min()*0.999 or x > xs.max()*1.001:
        return np.nan
    return float(np.exp(np.interp(np.log(x), np.log(xs), np.log(ys))))


def k2_rrel():
    a14, f14 = series(f"{S}/B-20261125-115558-2ab4161/analysis_gr_gd.json")
    a28z, f28z = series(f"{S}/B-20261124-131918-e71996f/analysis_gr_s028.json")
    a28g, f28g = series(f"{S}/B-20261126-022403-82f6e69/analysis_gr_s028gd.json")
    out = []
    for e in EPOCHS:
        if e <= a28g.min():
            fa = interp_log(e, a28z, f28z)
            src = "s028 zero shift"
        else:
            fa = interp_log(e, a28g, f28g)
            src = "s028 driver from t = 8"
        fb = interp_log(2*e, a14, f14)
        Rf = np.sqrt(fa/fb)/4 - 1
        Re = np.sqrt((fa/(C*e))/(fb/(C*2*e)))/4 - 1
        out.append({"a": e, "src_028": src, "R_form": float(Rf), "R_exact": float(Re),
                    "identity_residual": float((1 + Rf) - (1 + Re)/np.sqrt(2))})
    curve = []
    for e in np.geomspace(4, 70, 60):
        src = (a28z, f28z) if e <= a28g.min() else (a28g, f28g)
        fa, fb = interp_log(e, *src), interp_log(2*e, a14, f14)
        curve.append([float(e), float(np.sqrt(fa/fb)/4 - 1), float(np.sqrt(2*fa/fb)/4 - 1)])
    return out, curve


def k3(rr):
    def band(member):
        z = sorted([(r["a"], r["raw_exact"]) for r in rr if r["member"] == member])
        return np.array([x[0] for x in z]), np.array([x[1] for x in z])
    ag1, eg1 = band("gd1")
    az1, ez1 = band("zs1")
    Rs = np.sqrt(eg1/ez1)                     # amplitude, same a (same dump times)
    out = {"a": ag1.tolist(), "R_s": Rs.tolist(), "bracket": []}
    for e in EPOCHS:
        r1 = interp_log(e, ag1, Rs) if e >= ag1.min()*0.999 else (1.0 if e < 20 else np.nan)
        r2 = interp_log(2*e, ag1, Rs)
        # below the first row (a = 25) the two gauges agree (R_s(25) read here), so R_s(16) := 1
        if e < ag1.min():
            r1 = 1.0
        out["bracket"].append({"a": e, "R_s_a": r1, "R_s_2a": r2, "H_clock": float(r1/r2 - 1)})
    return out


def hlin(n, tau):
    """h/(s/k^2) for h'' + (4/tau) h' + k^2 h = s, h = h' = 0 at tau0 = 2 (numerical)."""
    k = n*KF
    def f(t, y):
        return [y[1], 1.0 - (4.0/t)*y[1] - k*k*y[0]]
    sol = solve_ivp(f, (2.0, max(tau)), [0.0, 0.0], t_eval=sorted(tau), rtol=1e-11, atol=1e-14,
                    method="DOP853")
    return dict(zip(sol.t, sol.y[0]*k*k))


def hlin_exact(n, tau):
    """Same, closed form: 1 + c1 j1(x)/x + c2 y1(x)/x with h(x0) = h'(x0) = 0."""
    k = n*KF
    x0 = 2*k
    f1 = lambda x: spherical_jn(1, x)/x
    f2 = lambda x: spherical_yn(1, x)/x
    d1 = lambda x: (spherical_jn(1, x, derivative=True) - spherical_jn(1, x)/x)/x
    d2 = lambda x: (spherical_yn(1, x, derivative=True) - spherical_yn(1, x)/x)/x
    M = np.array([[f1(x0), f2(x0)], [d1(x0), d2(x0)]])
    c = np.linalg.solve(M, [-1.0, 0.0])
    x = k*np.asarray(tau)
    return 1 + c[0]*f1(x) + c[1]*f2(x)


def k4(rr):
    # weights: exact shell power is not stored per shell in rows; use the 0.014 member's files'
    # spectrum at the partner epoch, divided by n^2 C a (exact shell power), from analysis_gr_gd
    d = json.load(open(f"{S}/B-20261125-115558-2ab4161/analysis_gr_gd.json"))
    d = d[0] if isinstance(d, list) else d
    dumps = sorted(d["dumps"], key=lambda x: x["a"])
    res = {"per_shell": {}, "weighted": [], "ode_vs_closed_form_max": 0.0}
    for e in EPOCHS:
        ta, tb = 2*np.sqrt(e), 2*np.sqrt(2*e)
        gA, gB, rows_ = [], [], {}
        x = min(dumps, key=lambda z: abs(z["a"] - 2*e))
        s = np.asarray(x["spec_raw"], float)
        w = np.array([s[n]/n**2 for n in range(1, NB + 1)])
        for n in range(1, NB + 1):
            h = hlin(n, [ta, tb])
            ha, hb = h[min(h, key=lambda t: abs(t - ta))], h[min(h, key=lambda t: abs(t - tb))]
            ce = hlin_exact(n, [ta, tb])
            res["ode_vs_closed_form_max"] = max(res["ode_vs_closed_form_max"],
                                                float(abs(ce[0] - ha)), float(abs(ce[1] - hb)))
            gA.append(ha)
            gB.append(hb)
            rows_[n] = float(ha/hb - 1)
        gA, gB = np.array(gA), np.array(gB)
        # quasi-static power w_n/g_B^2 at the partner epoch (the measured power holds g_B^2)
        wq = w/gB**2
        Rw = float(np.sqrt((wq*gA**2).sum()/(wq*gB**2).sum()) - 1)
        Rflat = float(np.sqrt((gA**2).sum()/(gB**2).sum()) - 1)
        res["per_shell"][str(e)] = rows_
        res["weighted"].append({"a": e, "R_lin_weighted": Rw, "R_lin_flat": Rflat,
                                "x_n1_a": float(KF*ta), "x_n1_2a": float(KF*tb)})
    taus = np.linspace(2.0, 2*np.sqrt(140), 400)
    res["curve_tau"] = taus.tolist()
    res["curve_n1"] = hlin_exact(1, taus).tolist()
    res["curve_n2"] = hlin_exact(2, taus).tolist()
    res["curve_n4"] = hlin_exact(4, taus).tolist()
    return res


def main():
    od = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("NRPIC_RUN_DIR", ".")
    os.makedirs(od, exist_ok=True)
    rr = rows()
    out = {"K1": k1(), "K2_factor": k2_factor(rr)}
    out["K2_rrel"], curve = k2_rrel()
    out["K3"] = k3(rr)
    out["K4"] = k4(rr)
    json.dump(out, open(os.path.join(od, "check_b123.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.0))
    c = np.array(curve)
    ax[0].plot(c[:, 0], c[:, 1], label="files' form (factor a in power)")
    ax[0].plot(c[:, 0], c[:, 2], label="exact band power")
    ax[0].axhline(2**-0.5 - 1, ls=":", c="grey", lw=1)
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; partner 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$, 128$^3$, 1 ppc, raw")
    ax[0].set_title("B1: the estimator offset")
    ax[0].legend(fontsize=8)
    ar = np.array(out["K3"]["a"])
    ax[1].plot(ar, out["K3"]["R_s"], "o-", label=r"$R_s(a)$ driver / zero shift")
    br = out["K3"]["bracket"]
    ax[1].plot([b["a"] for b in br], [1 + b["H_clock"] for b in br], "s--",
               label=r"$1+H_{\rm clock}$ = $R_s(a)/R_s(2a)$")
    ex = [x["a"] for x in out["K2_rrel"]]
    ax[1].plot(ex, [1 + x["R_exact"] for x in out["K2_rrel"]], "^", ms=8,
               label=r"$1+R_{\rm rel}$ measured (exact form)")
    ax[1].axhline(1, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_title("B2: shift bracket")
    ax[1].legend(fontsize=8)
    t = np.array(out["K4"]["curve_tau"])
    for key, lab in (("curve_n1", "n = 1"), ("curve_n2", "n = 2"), ("curve_n4", "n = 4")):
        ax[2].plot((t/2)**2, out["K4"][key], label=lab)
    for e in EPOCHS:
        ax[2].axvline(e, c="grey", lw=0.5, ls=":")
    ax[2].axhline(1, c="k", lw=0.6)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel(r"$h/(s/k^2)$, start $h=h'=0$ at $a=1$")
    ax[2].set_title("B3: linear transient of conformally flat data")
    ax[2].legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(od, f"check_b123.{ext}"), dpi=130)
    print(json.dumps({k: v for k, v in out.items() if k != "K4"}, indent=1)[:4000])
    print(json.dumps(out["K4"]["weighted"], indent=1))
    print(json.dumps(out["K4"]["per_shell"], indent=1))
    print("ode vs closed form", out["K4"]["ode_vs_closed_form_max"])


if __name__ == "__main__":
    main()
