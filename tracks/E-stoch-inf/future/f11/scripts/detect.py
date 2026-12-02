#!/usr/bin/env python3
"""Sampling floor of one-point statistics of one box (F11, unpaired comparison).

    detect.py OUT

Gaussian random fields with the box's own first-order modes (W R_n at t, paper A scenario,
paperA.py; mode functions and window as linear_lw.py), synthesised on the N^3 grid with
independent complex unit amplitudes per hemisphere mode: the box-to-box standard deviation of
the one-point variance, skewness and excess kurtosis of R^> = dN (first order), for N = 32, 64,
128, 256 (realisations 400, 200, 100, 24), sigma = 1 and 0.1, N_b = 4, 5, 6 (t = 2, 3, 4).  For
the planned sets (16 x 128^3, 2 x 256^3) the standard errors follow by 1/sqrt(boxes).  A
skewness or kurtosis difference between lattice and an unpaired Langevin reference below three
of these standard errors is not detectable.  Writes OUT/detect.json, OUT/fig_detect.png (.pdf).

    detect.py OUT --replot DETECT_JSON   (only the figure, from the json of an earlier run)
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


def plot(res, out):
    from matplotlib.ticker import NullFormatter, ScalarFormatter
    figstyle.use_style()
    fig = plt.figure(figsize=(8, 3.0))
    axs = [fig.add_axes([0.08 + 0.32 * i, 0.17, 0.24, 0.72]) for i in range(3)]
    Ns = (32, 64, 128, 256)
    for sigma, ls in ((1.0, "-"), (0.1, "--")):
        for j, (key, lab) in enumerate((("sd_rel_var", "sd(var)/var"), ("sd_skew", "sd(skewness)"),
                                        ("sd_exkurt", "sd(excess kurtosis)"))):
            y = [res[f"sigma{sigma:g}_N{N}"]["6.0"][key] for N in Ns]
            axs[j].loglog(Ns, y, ls + "o", ms=3, color=figstyle.PAL["red"] if sigma == 1.0 else figstyle.PAL["blue"],
                          label=f"$\\sigma$={sigma:g}")
            axs[j].set_xlabel("cells per side")
            axs[j].set_title(lab + r", $N_b=6$, one box", fontsize=9)
            axs[j].set_xticks(Ns)
            axs[j].xaxis.set_major_formatter(ScalarFormatter())
            axs[j].xaxis.set_minor_formatter(NullFormatter())
    axs[0].legend(fontsize=8)
    figstyle.save(fig, os.path.join(out, "fig_detect"))


if len(sys.argv) > 3 and sys.argv[2] == "--replot":
    plot(json.load(open(sys.argv[3])), OUT)
    sys.exit(0)
CU = P.CodeUnits()
CU.background(6.0)
S = 5.0
H0 = float(CU.hubble(CU.phi0, CU.pi0))
EPS1_0 = float(4 * np.pi * CU.pi0 ** 2 / H0 ** 2)
AMP = CU.H_u / np.sqrt(4.0 * EPS1_0)
DT = 0.0005
TREC = (2.0, 3.0, 4.0)


def bgq(t):
    p, q, la = CU.bg_at(t)[:, 0]
    H = float(CU.hubble(p, q))
    e1 = 4 * np.pi * q * q / H ** 2
    return H, e1, 6.0 + 2.0 * float(CU.dV(p)) / (H * q) - 2.0 * e1, np.exp(la)


def modes_at(sigma, kq):
    """W R at TREC for wave numbers kq (same equations as linear_lw.py)."""
    R = AMP * (1 - 1j * kq) * np.exp(1j * kq) / kq ** 1.5
    dR = AMP * np.exp(1j * kq) * (3 - 3j * kq - kq * kq) / kq ** 1.5
    out, t = {}, 0.0

    def f(t, R, dR):
        H, e1, e2, a = bgq(t)
        return dR, -(3 - e2) * H * dR - (kq / a) ** 2 * R
    for i in range(int(round(max(TREC) / DT)) + 1):
        for tr in TREC:
            if abs(t - tr) < 0.5 * DT:
                H, e1, e2, a = bgq(t)
                W = 0.5 * (1 + np.tanh(S * np.log(sigma * a * H / kq)))
                out[tr] = W * R
        a1, b1 = f(t, R, dR)
        a2, b2 = f(t + DT / 2, R + DT / 2 * a1, dR + DT / 2 * b1)
        a3, b3 = f(t + DT / 2, R + DT / 2 * a2, dR + DT / 2 * b2)
        a4, b4 = f(t + DT, R + DT * a3, dR + DT * b3)
        R = R + DT / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        dR = dR + DT / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        t += DT
    return out


def stats(f):
    c = f - f.mean()
    v = np.mean(c * c)
    return v, np.mean(c ** 3) / v ** 1.5, np.mean(c ** 4) / v ** 2 - 3.0


res = dict(note="Gaussian fields with the first-order modes of the box; sd over realisations")
rng = np.random.default_rng(20261202)
NREAL = {32: 400, 64: 200, 128: 100, 256: 24}
for sigma in (1.0, 0.1):
    L = 2 * np.pi / sigma
    q2 = np.arange(1, 64 * 64 + 1)
    amp_by_q = modes_at(sigma, sigma * np.sqrt(q2.astype(float)))
    for N in (32, 64, 128, 256):
        nm = N // 4
        r = np.fft.fftfreq(N, d=1.0 / N).astype(int)
        nz, ny, nx = np.meshgrid(r, r, r, indexing="ij")
        n2 = nx * nx + ny * ny + nz * nz
        mask = (n2 >= 1) & (n2 <= nm * nm)
        row = {}
        for tr in TREC:
            A = np.zeros((N, N, N), complex)
            A[mask] = amp_by_q[tr][n2[mask] - 1]
            vals = []
            for _ in range(NREAL[N]):
                al = (rng.normal(size=(N, N, N)) + 1j * rng.normal(size=(N, N, N))) / np.sqrt(2.0)
                c = A * al
                # Hermitian field: f = L^-3/2 sum_hemi 2 Re[c e^{ikx}] = L^-3/2 sum_all (c_n + conj c_-n)/... :
                # build g_n = c_n + conj(c_{-n}) over the full set (each pair counted once overall)
                cm = np.conj(c[(-np.arange(N)) % N][:, (-np.arange(N)) % N][:, :, (-np.arange(N)) % N])
                g = (c + cm) / np.sqrt(2.0)
                f = np.real(np.fft.ifftn(g)) * N ** 3 / L ** 1.5
                vals.append(stats(f))
            v = np.array(vals)
            var_exp = float(np.sum(np.abs(A[mask]) ** 2) / L ** 3)
            row[str(tr + 2)] = dict(var_mean=float(v[:, 0].mean()), var_expected=var_exp,
                                    sd_rel_var=float(v[:, 0].std() / v[:, 0].mean()),
                                    skew_mean=float(v[:, 1].mean()), sd_skew=float(v[:, 1].std()),
                                    exkurt_mean=float(v[:, 2].mean()), sd_exkurt=float(v[:, 2].std()),
                                    nreal=NREAL[N])
        res[f"sigma{sigma:g}_N{N}"] = row
        print(sigma, N, {k: (round(v['sd_rel_var'], 4), round(v['sd_skew'], 4), round(v['sd_exkurt'], 4)) for k, v in row.items()}, flush=True)
# planned sets
plan = {}
for sigma in (1.0, 0.1):
    for nb in ("6.0", "5.0", "4.0"):
        a = res[f"sigma{sigma:g}_N128"][nb]
        b = res[f"sigma{sigma:g}_N256"][nb]
        plan[f"sigma{sigma:g}_Nb{nb}"] = dict(
            se_rel_var_16x128=a["sd_rel_var"] / 4, se_skew_16x128=a["sd_skew"] / 4, se_exkurt_16x128=a["sd_exkurt"] / 4,
            se_rel_var_2x256=b["sd_rel_var"] / np.sqrt(2), se_skew_2x256=b["sd_skew"] / np.sqrt(2),
            se_exkurt_2x256=b["sd_exkurt"] / np.sqrt(2))
res["planned_sets"] = plan
res["wall_s"] = time.time() - T0
json.dump(res, open(os.path.join(OUT, "detect.json"), "w"), indent=1)

plot(res, OUT)
print("wall", res["wall_s"])
