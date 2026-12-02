#!/usr/bin/env python3
"""First-order part of the lattice - Langevin difference in F11, and the sampling floor.

    linear_lw.py OUT

At first order in the sources, on paper A's tuned background (paperA.py, code units from
N_b = 2) and with the box's own modes, window and initial slice:

  lattice     the uniform-field e-folds of a cell are R^> = W R per mode (gauge invariant,
              gradients and constraints kept; the window-forcing identity X = W R of the plan,
              PLAN.md F9, runs E-20261201-145013-421cae9, -145207-75c14e8), plus the
              threading term k^2 E/3 (eps1-suppressed in geodesic slicing, COMPARE.md 2.3);
  Langevin    paper A's equations (A L806, L825-826) linearised: R'' + (3 - eps1 - eps2) R' = S
              in e-folds, S = S_R/H^2 with S_R the box's source of the same mode (A L1035-1037,
              the code's S_R of scalar_field.md 7.3), started from the same initial slice.
              Its solution is W R + D_k with D'' + (3 - eps2) H D' = (k/a)^2 W R (proper time),
              D(0) = D'(0) = 0: D_k is the long-wavelength approximation at first order.

Outputs per window sigma in {1, 0.1} and box N in {32, 64, 128, 256} (k_min = sigma a H at t = 0,
k_max = N k_min/4, all integer vectors 0 < |n|^2 <= (N/4)^2): the one-point variances of R^>
and of the Langevin dN at t = 1, 2, 3, 4 (N_b = 3 .. 6), their ratio, and the relative sampling
standard deviation of the one-point variance of one box of a Gaussian field with these modes,
sqrt(sum w^2)/sum w over the hemisphere (|alpha|^2 exponential), w = |W R|^2.
Writes OUT/linear_lw.json and OUT/fig_linear_lw.png (.pdf).
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "python")))
import paperA as P  # noqa: E402
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
CU = P.CodeUnits()
TEND = 4.0
CU.background(TEND + 1.0)
S_SHARP = 5.0
H0 = float(CU.hubble(CU.phi0, CU.pi0))
EPS1_0 = float(4 * np.pi * CU.pi0 ** 2 / H0 ** 2)
AMP = CU.H_u / np.sqrt(4.0 * EPS1_0)
DT = 0.0005
TREC = [1.0, 2.0, 3.0, 4.0]


def shells(nmax2):
    nmax = int(np.floor(np.sqrt(nmax2)))
    r = np.arange(-nmax, nmax + 1)
    nz, ny, nx = np.meshgrid(r, r, r, indexing="ij")
    n2 = (nx * nx + ny * ny + nz * nz).ravel()
    n2 = n2[(n2 >= 1) & (n2 <= nmax2)]
    q, m = np.unique(n2, return_counts=True)       # full sphere multiplicities
    return q, m


def bg_quant(t):
    p, q, la = CU.bg_at(t)[:, 0]
    H = float(CU.hubble(p, q))
    e1 = 4 * np.pi * q * q / H ** 2
    e2 = 6.0 + 2.0 * float(CU.dV(p)) / (H * q) - 2.0 * e1
    return H, e1, e2, np.exp(la)


def window(k, a, H, e1, e2, sigma):
    x = S_SHARP * np.log(sigma * a * H / k)
    th = np.tanh(x)
    sech2 = 1.0 - th * th
    W = 0.5 * (1.0 + th)
    W1 = 0.5 * S_SHARP * sech2 * H * (1.0 - e1)
    W2 = 0.5 * S_SHARP * sech2 * (H * H * e1 * (e2 - 1.0 + e1) - 2.0 * S_SHARP * th * H * H * (1.0 - e1) ** 2)
    return W, W1, W2


def evolve(sigma, nmax2):
    """R, R', D, D' per shell from t = 0 to TEND (RK4, step DT, background frozen per step)."""
    q, m = shells(nmax2)
    k = sigma * np.sqrt(q.astype(float))
    R = AMP * (1 - 1j * k) * np.exp(1j * k) / k ** 1.5
    dR = AMP * np.exp(1j * k) * (3 - 3j * k - k * k) / k ** 1.5
    D = np.zeros_like(R)
    dD = np.zeros_like(R)
    nst = int(round(TEND / DT))
    rec = {}
    t = 0.0

    def rhs(t, y):
        R, dR, D, dD = y
        H, e1, e2, a = bg_quant(t)
        W, _, _ = window(k, a, H, e1, e2, sigma)
        kk = (k / a) ** 2
        return (dR, -(3 - e2) * H * dR - kk * R, dD, -(3 - e2) * H * dD + kk * W * R)
    y = (R, dR, D, dD)
    for i in range(nst + 1):
        if any(abs(t - tr) < 0.5 * DT for tr in TREC):
            H, e1, e2, a = bg_quant(t)
            W, W1, W2 = window(k, a, H, e1, e2, sigma)
            Rg, dRg, Dg, dDg = y
            rec[round(t, 6)] = dict(W=W, R=Rg, dR=dRg, D=Dg, dD=dDg, H=H)
        if i == nst:
            break
        k1 = rhs(t, y)
        k2 = rhs(t + DT / 2, tuple(a + DT / 2 * b for a, b in zip(y, k1)))
        k3 = rhs(t + DT / 2, tuple(a + DT / 2 * b for a, b in zip(y, k2)))
        k4 = rhs(t + DT, tuple(a + DT * b for a, b in zip(y, k3)))
        y = tuple(a + DT / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(y, k1, k2, k3, k4))
        t += DT
    return q, m, k, rec


res = dict(background="paper A tuned (paperA.py)", amp=AMP, eps1_0=EPS1_0, H_u=CU.H_u, dt=DT,
           sharpness=S_SHARP, t_rec=TREC, note="t = N_b - 2 (H = 1 within 1e-5)")
curves = {}
for sigma in (1.0, 0.1):
    q, m, k, rec = evolve(sigma, 64 * 64)         # 256 cells holds the others as subsets
    L = 2 * np.pi / sigma
    for N in (32, 64, 128, 256):
        nmax2 = (N // 4) ** 2
        sel = q <= nmax2
        out = {}
        for tr in TREC:
            r = rec[round(tr, 6)]
            WR = (r["W"] * r["R"])[sel]
            LW = WR + r["D"][sel]
            mm = m[sel]
            var_lat = float(np.sum(mm * np.abs(WR) ** 2) / L ** 3)
            var_lw = float(np.sum(mm * np.abs(LW) ** 2) / L ** 3)
            w = np.abs(WR) ** 2
            # hemisphere: half of the multiplicities, each mode exponential |alpha|^2
            sd_rel = float(np.sqrt(np.sum(0.5 * mm * w ** 2)) / np.sum(0.5 * mm * w))
            wl = np.abs(LW) ** 2
            out[str(tr)] = dict(var_lattice=var_lat, var_langevin_lw=var_lw, ratio=var_lw / var_lat,
                                sd_rel_variance_one_box=sd_rel,
                                sd_rel_variance_lw_one_box=float(np.sqrt(np.sum(0.5 * mm * wl ** 2)) / np.sum(0.5 * mm * wl)),
                                n_modes_hemisphere=int(np.sum(0.5 * mm)))
        res[f"sigma{sigma:g}_N{N}"] = out
        curves[(sigma, N)] = out
    # per-shell ratio at t = 4 for the figure
    r = rec[4.0]
    WR = r["W"] * r["R"]
    curves[("shell", sigma)] = (k / sigma, np.abs(WR + r["D"]) ** 2 / np.maximum(np.abs(WR) ** 2, 1e-300),
                                np.abs(WR) ** 2 * k ** 3)
res["wall_s"] = time.time() - T0
json.dump(res, open(os.path.join(OUT, "linear_lw.json"), "w"), indent=1)

figstyle.use_style()
fig = plt.figure(figsize=(8, 3.2))
ax1 = fig.add_axes([0.11, 0.15, 0.37, 0.75])
ax2 = fig.add_axes([0.58, 0.15, 0.4, 0.75])
cols = figstyle.series_colors(4)
for j, N in enumerate((32, 64, 128, 256)):
    for sigma, ls in ((1.0, "-"), (0.1, "--")):
        c = curves[(sigma, N)]
        ax1.plot([2 + t for t in TREC], [c[str(t)]["ratio"] - 1 for t in TREC], ls, marker="o", ms=3,
                 color=cols[j], label=f"N={N}, $\\sigma$={sigma:g}" if ls == "-" or j == 0 else None)
ax1.axhline(0, color="k", lw=0.8)
ax1.set_yscale("symlog", linthresh=1e-3)
ax1.set_xlabel(r"$N_b$")
ax1.set_ylabel(r"var$_{\rm LW}$/var$_{\rm lattice}-1$ (first order)")
ax1.legend(fontsize=7, ncol=2)
for sigma, ls in ((1.0, "-"), (0.1, "--")):
    kk, rr, _ = curves[("shell", sigma)]
    ax2.loglog(kk, np.abs(rr - 1) + 1e-16, ls, color=figstyle.PAL["red"] if sigma == 1.0 else figstyle.PAL["blue"],
               label=f"$\\sigma$={sigma:g}")
ax2.set_xlabel(r"$|n|$ (mode index, $k=\sigma|n|$)")
ax2.set_ylabel(r"$|\,|R_{\rm LW}|^2/|WR|^2-1|$ at $N_b=6$")
ax2.legend(fontsize=8)
figstyle.save(fig, os.path.join(OUT, "fig_linear_lw"))
for key in ("sigma1_N32", "sigma1_N128", "sigma0.1_N32", "sigma0.1_N128", "sigma1_N256", "sigma0.1_N256"):
    print(key, {t: (round(v["ratio"], 5), round(v["sd_rel_variance_one_box"], 4)) for t, v in res[key].items()})
print("wall", res["wall_s"])
