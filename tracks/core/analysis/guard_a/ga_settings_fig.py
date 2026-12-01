#!/usr/bin/env python3
"""Figure of the setting tests for Track A's guard stop (batch 42, core): smallest lapse on
the mesh and particles left against t, from <basename>.nrpic.hst of A's card run RT2a-A and
core's continuations D1 (as is), D3 (alpha_exc 0.3 from 48), D4 (ah_exc_factor 1 from 44),
D5 (ah_exc_factor 1 from 48, search every cycle). Writes fig_ga_settings.png/pdf.
Usage: ga_settings_fig.py --out DIR"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
S = "/data/haiyangw/nrpic/scratch"
RUNS = [("RT2a-A (card, as is)", f"{S}/A-emd-pbh/A-20261128-081045-1e001cd/ball.nrpic.hst"),
        ("D1 as is", f"{S}/core/core-20261128-183043-e270622/D1/ball.nrpic.hst"),
        ("D3 alpha_exc 0.3 from 48", f"{S}/core/core-20261128-183043-e270622/D3/ball.nrpic.hst"),
        ("D5 horizon excision from 48", f"{S}/core/core-20261128-185419-02805a3/D5/ball.nrpic.hst"),
        ("D4 horizon excision from 44", f"{S}/core/core-20261128-184550-5ced205/D4/ball.nrpic.hst")]


def read(p):
    a = np.array([[float(x) for x in l.split()] for l in open(p)
                  if l.strip() and not l.startswith("#")])
    return a[:, 0], a[:, 2], a[:, 15]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    cols = figstyle.series_colors(len(RUNS))
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.0))
    for c, (lab, p) in zip(cols, RUNS):
        t, n, amin = read(p)
        sel = t >= 43.5
        a = np.where(amin[sel] > 0, amin[sel], np.nan)
        axs[0].plot(t[sel], a, "-", color=c, lw=1.2, label=lab)
        axs[0].plot(t[sel][-1], 0.05, "x", color=c, ms=8)
        axs[1].plot(t[sel], n[sel], "-", color=c, lw=1.2, label=lab)
        print(lab, "last t", t[-1], "alpha_min", amin[-1], "particles", n[-1])
    axs[0].set_xlabel("t / M")
    axs[0].set_ylabel("smallest lapse on the mesh (x: last row)")
    axs[0].set_ylim(0.0, 0.45)
    axs[0].legend(fontsize=7, loc="lower left")
    axs[1].set_xlabel("t / M")
    axs[1].set_ylabel("particles left")
    axs[1].set_yscale("log")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(o.out, "fig_ga_settings"))


if __name__ == "__main__":
    main()
