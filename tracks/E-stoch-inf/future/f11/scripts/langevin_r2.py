#!/usr/bin/env python3
"""R2: paper A's Langevin equations with the noise of a box's band and window, independent paths (F11).

    langevin_r2.py OUT [--paths 50000] [--seed 1]

The noise at one point of a box (L = 2 pi/sigma, modes 0 < |n|^2 <= (N/4)^2, smooth window s = 5,
frozen draws) is a Gaussian process in time with covariance
    C(t, t') = L^-3 sum_shells m_q Re[S_q(t) S_q(t')^*],   m_q the full-sphere multiplicity,
and it is jointly Gaussian with the box's initial slice at the point, X0 = sum W R and its time
derivative.  We sample (X0, X0', S(t_0..t_M)) from that covariance (eigen-decomposition on the time grid,
dt = 0.01) and integrate paper A's equations (A L806, L825-826; no Ito term, the noise is
coloured) per path with RK4, variants m = alpha^3 and m = 1, and the linearised system; the
mode functions and the background are those of langevin_box.py and linear_lw.py (paperA.py,
USR mode at N_b = 2).  Bands: N = 32, 64, 128, 256 for sigma = 1 and 0.1.  This is R2 of
COMPARE.md section 5: the box's band and window without the box's sampling; R2 - R1 (the
published system, repro/langevin) is the effect of window, band, sigma and colour.
Writes OUT/langevin_r2.json and OUT/fig_langevin_r2.png (.pdf).
"""
import argparse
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

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--paths", type=int, default=50000)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
T0 = time.time()
CU = P.CodeUnits()
TEND, DT, S = 4.0, 0.01, 5.0
CU.background(TEND + 1.0)
H0 = float(CU.hubble(CU.phi0, CU.pi0))
EPS1_0 = float(4 * np.pi * CU.pi0 ** 2 / H0 ** 2)
AMP = CU.H_u / np.sqrt(4.0 * EPS1_0)
tg = np.round(np.arange(0.0, TEND + 0.5 * DT, DT), 10)
BG = np.array([CU.bg_at(t)[:, 0] for t in tg])          # phi, Pi, ln a on the grid
HH = CU.hubble(BG[:, 0], BG[:, 1])
E1 = 4 * np.pi * BG[:, 1] ** 2 / HH ** 2
E2 = 6.0 + 2.0 * CU.dV(BG[:, 0]) / (HH * BG[:, 1]) - 2.0 * E1
AA = np.exp(BG[:, 2])
RECT = (1.0, 2.0, 3.0, 4.0)


def bgq(t):
    p, q, la = CU.bg_at(t)[:, 0]
    H = float(CU.hubble(p, q))
    e1 = 4 * np.pi * q * q / H ** 2
    return H, e1, 6.0 + 2.0 * float(CU.dV(p)) / (H * q) - 2.0 * e1, np.exp(la)


def shells(nmax2):
    nmax = int(np.floor(np.sqrt(nmax2)))
    r = np.arange(-nmax, nmax + 1)
    nz, ny, nx = np.meshgrid(r, r, r, indexing="ij")
    n2 = (nx * nx + ny * ny + nz * nz).ravel()
    n2 = n2[(n2 >= 1) & (n2 <= nmax2)]
    return np.unique(n2, return_counts=True)


def modes_on_grid(sigma, q):
    """R, dR (proper time) and the source S_R on the grid tg, per shell."""
    k = sigma * np.sqrt(q.astype(float))
    R = AMP * (1 - 1j * k) * np.exp(1j * k) / k ** 1.5
    dR = AMP * np.exp(1j * k) * (3 - 3j * k - k * k) / k ** 1.5
    nsub = 10
    h = DT / nsub
    Rg = np.zeros((tg.size, k.size), complex)
    dRg = np.zeros_like(Rg)
    t = 0.0

    def f(t, R, dR):
        H, e1, e2, aa = bgq(t)
        return dR, -(3 - e2) * H * dR - (k / aa) ** 2 * R
    for j in range(tg.size):
        Rg[j], dRg[j] = R, dR
        if j == tg.size - 1:
            break
        for _ in range(nsub):
            k1 = f(t, R, dR)
            k2 = f(t + h / 2, R + h / 2 * k1[0], dR + h / 2 * k1[1])
            k3 = f(t + h / 2, R + h / 2 * k2[0], dR + h / 2 * k2[1])
            k4 = f(t + h, R + h * k3[0], dR + h * k3[1])
            R = R + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            dR = dR + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            t += h
    x = S * np.log(sigma * AA[:, None] * HH[:, None] / k[None, :])
    th = np.tanh(x)
    s2 = 1 - th * th
    W = 0.5 * (1 + th)
    W1 = 0.5 * S * s2 * (HH * (1 - E1))[:, None]
    W2 = 0.5 * S * s2 * ((HH ** 2 * E1 * (E2 - 1 + E1))[:, None] - 2 * S * th * (HH ** 2 * (1 - E1) ** 2)[:, None])
    Sg = Rg * W2 + (2 * dRg + ((3 - E2) * HH)[:, None] * Rg) * W1
    return W, W1, Rg, dRg, Sg


def drift(al, e1, e2):
    x = (al * al - 1) * (1 - e1 / 3)
    s = x / (np.sqrt(1 + x) + 1)
    return 3 * al * s + (-3 + e1 + 0.5 * e2) * al * (al * al - 1), s


def moments(x):
    x = x[np.isfinite(x)]
    c = x - x.mean()
    s = c.std()
    return dict(mean=float(x.mean()), std=float(s), skew=float(np.mean(c ** 3) / s ** 3),
                exkurt=float(np.mean(c ** 4) / s ** 4 - 3), n=int(x.size))


rng = np.random.default_rng(a.seed)
res = dict(paths=a.paths, dt=DT, seed=a.seed, note="t = N_b - 2; dN = D", bands={})
for sigma in (1.0, 0.1):
    L = 2 * np.pi / sigma
    q, m = shells(64 * 64)
    W, W1, Rg, dRg, Sg = modes_on_grid(sigma, q)
    for N in (32, 64, 128, 256):
        sel = q <= (N // 4) ** 2
        mm = m[sel][None, :] / L ** 3
        X0 = (W[0] * Rg[0])[sel]
        X0d = (W1[0] * Rg[0] + W[0] * dRg[0])[sel]
        V = np.vstack([X0[None, :], X0d[None, :], Sg[:, sel]])      # (2 + M, shells)
        C = np.real((V * mm) @ np.conj(V).T)
        C = 0.5 * (C + C.T)
        lam, U = np.linalg.eigh(C)                     # C is low rank (2 x shells): eigh, not Cholesky
        lam = np.clip(lam, 0.0, None)
        z = rng.standard_normal((a.paths, C.shape[0]))
        Y = (z * np.sqrt(lam)[None, :]) @ U.T
        D0, D0d, xi = Y[:, 0], Y[:, 1], Y[:, 2:]
        lin_var_wr = {tr: float(np.sum(mm[0] * np.abs((W[int(round(tr / DT))] * Rg[int(round(tr / DT))])[sel]) ** 2)) for tr in RECT}
        out = {}
        for var in ("a3", "m1", "lin"):
            if var == "lin":
                al = D0d / (H0 * (1 - EPS1_0 / 3))
            else:
                al = 1 + D0d / (H0 * (1 - EPS1_0 / 3))
            D = D0.copy()
            dead = np.zeros(a.paths, bool)
            rec = {}
            for j in range(tg.size):
                tt = tg[j]
                for tr in RECT:
                    if abs(tt - tr) < 0.5 * DT:
                        rec[tr] = (np.where(dead, np.nan, D), np.where(dead, np.nan, al))
                if j == tg.size - 1:
                    break
                # RK4 in time with the noise linear between grid points
                def f(jj, frac, D_, al_):
                    H = HH[jj] + frac * (HH[jj + 1] - HH[jj])
                    e1 = E1[jj] + frac * (E1[jj + 1] - E1[jj])
                    e2 = E2[jj] + frac * (E2[jj + 1] - E2[jj])
                    Sx = (xi[:, jj] + frac * (xi[:, jj + 1] - xi[:, jj])) / H ** 2
                    if var == "lin":
                        return H * (1 - e1 / 3) * al_, H * ((-3 + e1 + e2) * al_ + Sx)
                    fa, s = drift(al_, e1, e2)
                    mlt = al_ ** 3 if var == "a3" else 1.0
                    return H * s, H * (fa + mlt * Sx)
                k1 = f(j, 0.0, D, al)
                k2 = f(j, 0.5, D + 0.5 * DT * k1[0], al + 0.5 * DT * k1[1])
                k3 = f(j, 0.5, D + 0.5 * DT * k2[0], al + 0.5 * DT * k2[1])
                k4 = f(j, 1.0, D + DT * k3[0], al + DT * k3[1])
                D = D + DT / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
                al = al + DT / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
                if var != "lin":
                    bad = ~np.isfinite(al) | (np.abs(al) > 50)
                    dead |= bad
                    al = np.where(dead, 1.0, al)
                    D = np.where(dead, 0.0, D)
            out[var] = {f"{2 + tr:g}": dict(D=moments(rec[tr][0]),
                                            alpha_m1=moments(rec[tr][1] - (0.0 if var == "lin" else 1.0)))
                        for tr in RECT}
            out[var]["dead"] = int(dead.sum())
        out["var_WR_first_order"] = {f"{2 + tr:g}": v for tr, v in lin_var_wr.items()}
        res["bands"][f"sigma{sigma:g}_N{N}"] = out
        print(sigma, N, {k: round(v["D"]["std"], 4) for k, v in out["a3"].items() if k != "dead"},
              {k: round(v["D"]["skew"], 3) for k, v in out["a3"].items() if k != "dead"}, flush=True)
res["wall_s"] = time.time() - T0
json.dump(res, open(os.path.join(a.out, "langevin_r2.json"), "w"), indent=1)

figstyle.use_style()
fig = plt.figure(figsize=(8, 3.0))
ax1 = fig.add_axes([0.08, 0.17, 0.4, 0.72])
ax2 = fig.add_axes([0.58, 0.17, 0.4, 0.72])
cols = figstyle.series_colors(4)
nbs = [3, 4, 5, 6]
for j, N in enumerate((32, 64, 128, 256)):
    for sigma, ls in ((1.0, "-"), (0.1, "--")):
        b = res["bands"][f"sigma{sigma:g}_N{N}"]["a3"]
        ax1.plot(nbs, [b[f"{nb}"]["D"]["std"] for nb in nbs], ls + "o", ms=3, color=cols[j],
                 label=f"N={N}" if sigma == 1.0 else None)
        ax2.plot(nbs, [b[f"{nb}"]["D"]["skew"] for nb in nbs], ls + "o", ms=3, color=cols[j])
# R1 (repro/langevin, tuned background, Stratonovich Heun; results/langevin.json variant bg_tuned)
r1_std = [0.0015430905193574568, 0.040802331935355866, 0.15164827941479112, 0.19133190259747132]
r1_skw = [0.02363837232187213, 0.4042633189540783, 0.4389059625076861, 0.32438796592455144]
ax1.plot(nbs, r1_std, "k*-", lw=1, label="R1 (white, [2,6])")
ax2.plot(nbs, r1_skw, "k*-", lw=1)
ax1.set_yscale("log")
ax1.set_xlabel(r"$N_b$")
ax1.set_ylabel(r"std $\Delta N$ (R2, $\alpha^3$)")
ax1.legend(fontsize=7, ncol=2)
ax2.set_xlabel(r"$N_b$")
ax2.set_ylabel(r"skewness of $\Delta N$")
ax2.axhline(0, color="k", lw=0.6)
figstyle.save(fig, os.path.join(a.out, "fig_langevin_r2"))
print("wall", res["wall_s"])
