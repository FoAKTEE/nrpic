#!/usr/bin/env python3
"""Tests of the uniform-field slice reader (ufslice.py) on analytic fields, before any use
on a run (F11, Track E; predictions in ../JOURNAL.md entry 1).

    test_reader.py OUT

Fields: separate-universe (SU) lattices of 16^3 cells, every cell a homogeneous flat
universe in its own proper time (geodesic slicing, alpha = 1): the long-wavelength solution
whose uniform-field e-folds are known exactly (each cell integrated with phi as the clock to
phi*, RK4 with 40000 steps, checked against DOP853 with an event on a subset).

  TA  dump cadence: reader dN on phi* = phi_b(t*) against the exact value, for dump steps
      dt = 0.4, 0.2, 0.1, 0.05 (H = 1, so dt = e-folds), paper A background (USR, the slope
      reached at t = 1.045); errors of the box-mean-subtracted dN and the order.
  TB  gradient form: (i) cells that are time-shifted copies of one background (adiabatic):
      R_zeta from a geodesic dump equals the exact uniform-field dN (minus its mean) for any
      dump and any slice; (ii) independent delta phi, delta Pi (non-adiabatic, USR): R_zeta
      at a dump against the exact dN on later slices (a diagnostic, not a pass/fail).
  TC  flags on hand-made series: monotonic, backward-then-forward, never reaching,
      crossing-then-recrossing.
  TD  the SU map of a dump to phi* (su_map) against the exact dN.
Writes OUT/test_reader.json, OUT/fig_test_reader.png (.pdf).
"""
import json
import os
import sys
import time

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "python")))
import ufslice as U  # noqa: E402
import paperA as P  # noqa: E402
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
PI8_3 = 8.0 * np.pi / 3.0
L = 2.0 * np.pi
NG = 16
CU = P.CodeUnits()
TEND = 4.5
CU.background(TEND + 1.0)


def smooth_field(seed, n=NG, nmax=2):
    rng = np.random.default_rng(seed)
    x = (np.arange(n) + 0.5) * L / n
    z, y, xx = np.meshgrid(x, x, x, indexing="ij")
    f = np.zeros_like(xx)
    for _ in range(6):
        k = rng.integers(-nmax, nmax + 1, 3)
        if not k.any():
            continue
        f += rng.normal() * np.cos(k[0] * xx + k[1] * y + k[2] * z + rng.uniform(0, 2 * np.pi))
    return f / f.std()


def hub(p, q):
    return np.sqrt(PI8_3 * (0.5 * q * q + CU.V(p)))


def su_series(phi0, pi0, n0, times):
    """Every cell evolved in cosmic time (DOP853 on the stacked system); returns phi, Pi,
    chi, K at the dump times, shape (m, ncell)."""
    nc = phi0.size

    def rhs(t, y):
        p, q = y[:nc], y[nc:2 * nc]
        H = hub(p, q)
        return np.concatenate([q, -3 * H * q - CU.dV(p), H])
    # the kink at phi_c: tolerances tight, max step small enough to resolve it
    s = solve_ivp(rhs, (0.0, times[-1]), np.concatenate([phi0, pi0, n0]), method="DOP853",
                  rtol=1e-12, atol=1e-16, t_eval=times, max_step=0.01)
    p, q, n = s.y[:nc].T, s.y[nc:2 * nc].T, s.y[2 * nc:].T
    return dict(phi=p, Pi=q, chi=np.exp(-2.0 * n), K=-3.0 * hub(p, q))


def exact_dN(phi0, pi0, n0, phistar, m=160000):
    """N at phi = phistar per cell, phi as the clock (RK4, m steps); cells must cross."""
    hstep = (phistar - phi0) / m
    p, q, n = phi0.copy(), pi0.copy(), n0.copy()

    tt = np.zeros_like(p)

    def f(p, q):
        H = hub(p, q)
        return (-3 * H * q - CU.dV(p)) / q, H / q, 1.0 / q
    for _ in range(m):
        a1, b1, c1 = f(p, q)
        a2, b2, c2 = f(p + 0.5 * hstep, q + 0.5 * hstep * a1)
        a3, b3, c3 = f(p + 0.5 * hstep, q + 0.5 * hstep * a2)
        a4, b4, c4 = f(p + hstep, q + hstep * a3)
        q = q + hstep * (a1 + 2 * a2 + 2 * a3 + a4) / 6
        n = n + hstep * (b1 + 2 * b2 + 2 * b3 + b4) / 6
        tt = tt + hstep * (c1 + 2 * c2 + 2 * c3 + c4) / 6
        p = p + hstep
    return n, tt, q


def nb_of(phistar):
    ts = CU.t_of_phi(phistar, TEND + 1.0)
    return ts, CU.bg_at(ts)[2, 0], CU.bg_at(ts)[1, 0]


res = dict(grid=NG, box=L, background="paper A tuned, code units from N_b = 2 (paperA.py)")

# ----------------------------------------------------------------- TA: dump cadence (USR)
g1, g2, g3 = smooth_field(1), smooth_field(2), smooth_field(3)
AMP = dict(dphi_over_pi0=0.002, dpi_rel=0.008, zeta0=0.02)
phi0 = CU.phi0 + AMP["dphi_over_pi0"] * CU.pi0 * g1.ravel()
pi0 = CU.pi0 * (1.0 + AMP["dpi_rel"] * g2.ravel())
n0 = AMP["zeta0"] * g3.ravel()
tstars = [1.0, 2.0, 3.0]
ex, ext, exq = {}, {}, {}
for ts in tstars:
    phistar = CU.bg_at(ts)[0, 0]
    ex[ts], ext[ts], exq[ts] = exact_dN(phi0, pi0, n0, phistar)
# check of the exact solver against DOP853 events on 8 cells
chk = []
for c in range(8):
    def rhs(t, y):
        H = hub(y[0], y[1])
        return [y[1], -3 * H * y[1] - CU.dV(y[0]), H]
    for ts in tstars:
        phistar = CU.bg_at(ts)[0, 0]

        def ev(t, y, ps=phistar):
            return y[0] - ps
        ev.terminal = True
        s = solve_ivp(rhs, (0, ext[ts][c] + 1.0), [phi0[c], pi0[c], n0[c]], method="DOP853", rtol=1e-13,
                      atol=1e-17, events=ev, max_step=0.01)
        chk.append(abs(s.y_events[0][0][2] - ex[ts][c]))
        chk.append(abs(s.t_events[0][0] - ext[ts][c]))
res["exact_solver_vs_dop853_max"] = float(max(chk))

steps = [0.4, 0.2, 0.1, 0.05]
ta = {}
for dt in steps:
    times = np.arange(0.0, TEND + 1e-9, dt)
    ser = su_series(phi0, pi0, n0, times)
    row = {}
    for ts in tstars:
        phistar = CU.bg_at(ts)[0, 0]
        tb, nb, pib = nb_of(phistar)
        hh = -ser["K"] / 3.0
        dpi = -3.0 * hh * ser["Pi"] - CU.dV(ser["phi"])
        sl = U.read_slice(times, ser, phistar, nb, pib, dpi=dpi)
        slc = U.read_slice(times, ser, phistar, nb, pib)
        late = ext[ts] > times[-1]                 # exact crossing after the last dump
        ok = ~sl["none"]
        err = (sl["N"] - ex[ts])[ok]
        errc = err - err.mean()
        row[str(ts)] = dict(max_abs=float(np.max(np.abs(err))), rms_centred=float(np.sqrt(np.mean(errc ** 2))),
                            max_centred=float(np.max(np.abs(errc))),
                            rms_dN=float(np.std(ex[ts][ok])), counts=sl["counts"],
                            none_equals_late=bool(np.array_equal(sl["none"], late)),
                            alpha_max_rel=float(np.max(np.abs(sl["alpha"][ok] / (pib / exq[ts][ok]) - 1.0))),
                            alpha_std=float(np.std(pib / exq[ts][ok])),
                            alpha_catmull_max_rel=float(np.max(np.abs(slc["alpha"][ok] / (pib / exq[ts][ok]) - 1.0))),
                            n_late=int(late.sum()), max_t_exact=float(ext[ts].max()),
                            bound_0703=float(27.0 / 384.0 * dt ** 4))
    ta[str(dt)] = row
orders = {}
for ts in tstars:
    e = [ta[str(dt)][str(ts)]["max_abs"] for dt in steps]
    orders[str(ts)] = [float(np.log2(e[i] / e[i + 1])) for i in range(len(e) - 1)]
res["TA"] = dict(amplitudes=AMP, slices_t=tstars, by_step=ta, orders_max_abs=orders)

# ----------------------------------------------------------------- TB: gradient form
# (i) time-shifted copies of the background: delta t(x), zeta0(x)
dtx = 0.05 * g1.ravel()
zeta0 = 0.02 * g3.ravel()
b0 = CU.bg_at(1.5 + dtx)                    # start at t0 = 1.5 (past the kink, slope) + shift
# cells: phi_x(t) = phi_b(1.5 + t + dt), N_x(t) = zeta0 + N_b(1.5 + t + dt) - N_b(1.5 + dt)
times = np.arange(0.0, 2.5 + 1e-9, 0.1)
tt = 1.5 + times[:, None] + dtx[None, :]
bb = CU.bg_at(tt.ravel()).reshape(3, len(times), -1)
ser = dict(phi=bb[0], Pi=bb[1], chi=np.exp(-2 * (zeta0[None, :] + bb[2] - b0[2][None, :])),
           K=-3 * hub(bb[0], bb[1]))
tbi = []
for kd in (0, 5, 10, 20):
    d = {k: ser[k][kd].reshape(NG, NG, NG) for k in ser}
    rz, curl = U.gradient_form(d, L)
    for ts_rel in (0.5, 1.5, 2.0):
        phistar = CU.bg_at(1.5 + ts_rel)[0, 0]
        exa = zeta0 - (b0[2] - CU.bg_at(1.5)[2, 0])        # zeta0 - [N_b(1.5 + dt) - N_b(1.5)]
        exa = exa - exa.mean()
        tbi.append(dict(dump_t=float(times[kd]), slice_t=ts_rel,
                        rel=float(np.std(rz.ravel() - exa) / np.std(exa)), curl=curl))
        _ = phistar
res["TB_i_shifted_copies"] = tbi
# also the reader on the same field (dN on the slices against exa)
rdr = []
for ts_rel in (0.5, 1.5, 2.0):
    phistar = CU.bg_at(1.5 + ts_rel)[0, 0]
    tb_, nb_, pib_ = nb_of(phistar)
    sl = U.read_slice(times, ser, phistar, nb_ - CU.bg_at(1.5)[2, 0], pib_)
    exa = zeta0 - (b0[2] - CU.bg_at(1.5)[2, 0])
    rdr.append(dict(slice_t=ts_rel, rel=float(np.std((sl["dN"] - sl["dN"].mean()) - (exa - exa.mean())) / np.std(exa)),
                    mean_dN=float(np.mean(sl["dN"])), mean_exact=float(np.mean(exa))))
res["TB_i_reader"] = rdr
# (ii) independent perturbations in USR (field of TA, dumps every 0.1)
times = np.arange(0.0, TEND + 1e-9, 0.1)
ser = su_series(phi0, pi0, n0, times)
tbii = []
for kd in (0, 10, 20, 30):
    d = {k: ser[k][kd].reshape(NG, NG, NG) for k in ser}
    rz, curl = U.gradient_form(d, L)
    for ts in tstars:
        exa = ex[ts] - ex[ts].mean()
        tbii.append(dict(dump_t=float(times[kd]), slice_t=ts, curl=curl,
                         rel=float(np.std(rz.ravel() - exa) / np.std(exa)),
                         corr=float(np.corrcoef(rz.ravel(), exa)[0, 1])))
res["TB_ii_nonadiabatic"] = tbii

# ----------------------------------------------------------------- TC: flags
tt = np.linspace(0, 4, 21)
ps = 1.0
series = np.stack([
    0.5 * tt,                               # a: monotonic, crosses 1 at t = 2
    0.4 - 0.6 * np.sin(tt) + 0.35 * tt,     # b: goes back first, then crosses
    0.1 * tt,                               # c: never reaches 1
    np.sin(0.9 * tt) * 1.5,                 # d: crosses up, then falls below again
], axis=1)
dser = np.stack([0.5 + 0 * tt, -0.6 * np.cos(tt) + 0.35, 0.1 + 0 * tt, 1.35 * np.cos(0.9 * tt)], axis=1)
cr = U.crossing(tt, series, dser, ps)
res["TC"] = dict(none=cr["none"].tolist(), backward=cr["backward"].tolist(),
                 recross=cr["recross"].tolist(), tx=[None if not np.isfinite(v) else float(v) for v in cr["tx"]],
                 expected=dict(none=[False, False, True, False], backward=[False, True, False, False],
                               recross=[False, False, False, True], tx_a=2.0))

# ----------------------------------------------------------------- TD: SU map from a dump
td = []
for kd, ts in ((10, 2.0), (20, 3.0), (30, 3.0)):
    d = {k: ser[k][kd] for k in ser}
    H = -d["K"] / 3
    phistar = CU.bg_at(ts)[0, 0]
    if np.any(d["phi"] >= phistar):
        continue
    dn, _ = U.su_map(d["phi"], d["Pi"] / H, phistar, CU.V, CU.dV, nsteps=2000)
    nmap = -0.5 * np.log(d["chi"]) + dn
    td.append(dict(dump_t=float(times[kd]), slice_t=ts, max_abs=float(np.max(np.abs(nmap - ex[ts])))))
res["TD_su_map"] = td
# ----------------------------------------------------------------- TE: scalar part of gt_ij
n = 32
x = (np.arange(n) + 0.5) * L / n
zz, yy, xx = np.meshgrid(x, x, x, indexing="ij")
E = 0.01 * (np.cos(xx + 2 * yy) + 0.5 * np.sin(3 * zz - yy))
lapE = 0.01 * (-(1 + 4) * np.cos(xx + 2 * yy) - 0.5 * (9 + 1) * np.sin(3 * zz - yy))
kxx, kyy, kzz = U.kgrid(n, L)
Eh = np.fft.fftn(E)
def d2(ka, kb):
    return np.real(np.fft.ifftn(-ka * kb * Eh))
gt = {"gxx": 1 + 2 * (d2(kxx, kxx) - lapE / 3), "gyy": 1 + 2 * (d2(kyy, kyy) - lapE / 3),
      "gzz": 1 + 2 * (d2(kzz, kzz) - lapE / 3), "gxy": 2 * d2(kxx, kyy), "gxz": 2 * d2(kxx, kzz),
      "gyz": 2 * d2(kyy, kzz)}
e3 = U.scalar_E_part(gt, L)
res["TE_scalar_part"] = dict(max_abs_err=float(np.max(np.abs(e3 - lapE / 3))), rms=float(np.std(lapE / 3)))
res["wall_s"] = time.time() - T0
json.dump(res, open(os.path.join(OUT, "test_reader.json"), "w"), indent=1)

# ----------------------------------------------------------------- figure
figstyle.use_style()
fig = plt.figure(figsize=(8, 3.2))
ax1 = fig.add_axes([0.08, 0.15, 0.25, 0.75])
ax2 = fig.add_axes([0.41, 0.15, 0.25, 0.75])
ax3 = fig.add_axes([0.74, 0.15, 0.24, 0.75])
cols = figstyle.series_colors(3)
for i, ts in enumerate(tstars):
    ax1.loglog(steps, [ta[str(dt)][str(ts)]["max_abs"] for dt in steps], "o-", color=cols[i],
               label=f"slice $t_*$={ts:g}")
    ax1.loglog(steps, [ta[str(dt)][str(ts)]["max_centred"] for dt in steps], "s--", color=cols[i], ms=3)
ax1.loglog(steps, [27 / 384 * dt ** 4 for dt in steps], "k--", lw=1, label=r"$(27/384)\,\Delta N^4$")
ax1.set_xlabel(r"dump step $\Delta N$")
ax1.set_ylabel(r"max $|\Delta N_{\rm reader}-\Delta N_{\rm exact}|$")
ax1.legend(fontsize=7)
ax1.set_title("TA cadence (USR, SU)", fontsize=10)
ex2 = ex[2.0]
ax2.plot(ex2 - ex2.mean(), np.asarray(U.gradient_form({k: ser[k][10].reshape(NG, NG, NG) for k in ser}, L)[0]).ravel(),
         ".", ms=2, color=figstyle.PAL["red"], label="non-adiabatic, dump t=1")
ex2b = zeta0 - (b0[2] - CU.bg_at(1.5)[2, 0])
ax2.plot(ex2b - ex2b.mean(), ex2b - ex2b.mean(), "-", color=figstyle.PAL["blue"], lw=1, label="identity")
ax2.set_xlabel(r"exact $\Delta N$ on $\phi=\phi_*$")
ax2.set_ylabel(r"$R_\zeta$ (gradient form)")
ax2.legend(fontsize=7)
ax2.set_title("TB gradient form", fontsize=10)
lab = ["a", "b", "c", "d"]
for j in range(4):
    ax3.plot(tt, series[:, j], "-", color=figstyle.series_colors(4)[j], label=lab[j])
ax3.axhline(ps, color="k", ls="--", lw=1)
for j in range(4):
    if np.isfinite(cr["tx"][j]):
        ax3.plot(cr["tx"][j], ps, "kx")
ax3.set_xlabel("t")
ax3.set_ylabel(r"$\phi$ (hand-made)")
ax3.legend(fontsize=7, ncol=2)
ax3.set_title("TC first passage", fontsize=10)
figstyle.save(fig, os.path.join(OUT, "fig_test_reader"))
print(json.dumps({k: res[k] for k in ("exact_solver_vs_dop853_max", "TC")}, indent=1))
print("orders", orders)
print("wall", res["wall_s"])
