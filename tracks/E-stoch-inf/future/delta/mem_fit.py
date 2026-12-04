#!/usr/bin/env python3
"""future/delta (Track E): peak card memory of the USR stochastic deck against the number of cells, from the footers
of athena.log (`gpu_mem_peak_MiB=`) of finished card runs on anta's A100 80 GB, a fit M = a + b N^3, and what fits
on Delta's cards (JOURNAL entry 3 states the prediction).

    mem_fit.py OUT --run N:PATH [--run N:PATH ...]

PATH is an athena.log whose footer carries gpu_mem_peak_MiB. Writes OUT/mem_fit.json and OUT/fig_mem_fit.png.
"""
import argparse
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
CARDS = {"A100 40 GB (Delta), 5% margin": 38500.0, "A40 48 GB (Delta), 5% margin": 46000.0,
         "H200 141 GB (Delta), 5% margin": 136600.0, "A100 80 GB (anta)": 81920.0}


def peak(path):
    m = re.findall(r"gpu_mem_peak_MiB=(\d+)", open(path).read())
    if not m:
        raise SystemExit(f"no footer in {path}")
    return float(m[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--run", action="append", required=True)
    a = ap.parse_args()
    pts = []
    for r in a.run:
        n, p = r.split(":", 1)
        pts.append((int(n), peak(p), p))
    N = np.array([p[0] for p in pts], float)
    M = np.array([p[1] for p in pts])
    A = np.vstack([np.ones_like(N), N ** 3]).T
    (c0, c1), *_ = np.linalg.lstsq(A, M, rcond=None)
    resid = (M - (c0 + c1 * N ** 3)) / M
    pred = {int(n): float(c0 + c1 * n ** 3) for n in (128, 192, 256, 320, 384, 448, 512, 1024)}
    nmax = {k: float(((v - c0) / c1) ** (1.0 / 3.0)) for k, v in CARDS.items()}
    res = dict(points=[dict(N=int(n), MiB=m, log=p) for n, m, p in pts], a_MiB=float(c0), b_MiB_per_cell=float(c1),
               bytes_per_cell=float(c1 * 2 ** 20), rel_residuals=resid.tolist(), predicted_MiB=pred,
               largest_N_that_fits=nmax)
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "mem_fit.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
    import figstyle as fs
    if hasattr(fs, "use_style"):
        fs.use_style()
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    nn = np.linspace(100, 1100, 400)
    ax.loglog(nn, (c0 + c1 * nn ** 3) / 1024, "-", color="0.4", lw=0.8, label=f"fit {c0:.0f} MiB + {c1 * 2**20:.0f} B/cell")
    ax.loglog(N, M / 1024, "o", ms=5, label="measured (athena.log footers)")
    for (k, v), ls in zip(CARDS.items(), ("--", "-.", ":", "-")):
        ax.axhline(v / 1024, ls=ls, lw=0.7, color="C3" if "Delta" in k else "C2", label=k)
    for n in (256, 320, 384, 512):
        ax.plot([n], [pred[n] / 1024], "x", color="k", ms=5)
        ax.annotate(f"{n}$^3$: {pred[n] / 1024:.0f} GiB", (n, pred[n] / 1024), fontsize=6, xytext=(4, -10),
                    textcoords="offset points")
    ax.set_xlabel("cells per side N")
    ax.set_ylabel("peak card memory [GiB]")
    ax.set_title("USR stochastic deck (scalar sector, one card)", fontsize=8)
    ax.legend(frameon=False, fontsize=5.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_mem_fit.png"), dpi=150)
    print(json.dumps({k: v for k, v in res.items() if k != "points"}, indent=1))


if __name__ == "__main__":
    main()
