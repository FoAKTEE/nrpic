#!/usr/bin/env python3
"""The code's deposited E at t = 0 along x through the peak, for several runs of the box deck (batch 49; decision 0061
item 7; CHECK.md 2.2). Reads <run>/tab/peak.tmunu_E.00000.tab (columns gid, i, x1v, tmunu_E), sorts by x, and reports
E/rho_m at the point nearest the peak, the mean over |x| < 0.05, and the largest jump between neighbouring points
within 0.03 of each root-cell face x = +-0.3125, +-0.625 (relative to the local value).

    deposit_t0.py --run LABEL=DIR [--run ...] --out DIR
Writes deposit_t0.json and fig_deposit_t0.{pdf,png}.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402,F401

RHO_M = 3.0 / (8.0 * np.pi)
FACES = (-0.625, -0.3125, 0.3125, 0.625)


def read_tab(d):
    p = os.path.join(d, "tab", "peak.tmunu_E.00000.tab")
    a = np.loadtxt(p, comments="#", usecols=(2, 3), ndmin=2)
    o = np.argsort(a[:, 0], kind="stable")
    return a[o, 0], a[o, 1] / RHO_M


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="Deposit at t = 0: P0L (v0.6), P0 and P2p on core-v0.10")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, lines = {}, {}
    for item in a.run:
        lab, d = item.split("=", 1)
        x, e = read_tab(d)
        lines[lab] = (x, e)
        i0 = int(np.argmin(np.abs(x)))
        near = np.abs(x) < 0.05
        jumps = {}
        for f in FACES:
            sel = np.nonzero(np.abs(x - f) < 0.03)[0]
            if len(sel) < 2:
                jumps[str(f)] = None
                continue
            lo, hi = sel.min(), sel.max()
            dj = np.abs(np.diff(e[max(lo - 1, 0):hi + 2]))
            jumps[str(f)] = float(dj.max() / e[i0])
        res[lab] = dict(dir=os.path.abspath(d), n_points=int(len(x)), x_nearest=float(x[i0]), E_nearest=float(e[i0]),
                        E_mean_abs_x_lt_0p05=float(e[near].mean()) if near.any() else None,
                        rel_jump_at_root_faces=jumps,
                        median_spacing_near_peak=float(np.median(np.diff(x[np.abs(x) < 0.7]))))
        print(lab, json.dumps(res[lab]))
    if len(res) >= 2:
        labs = list(res)
        x0, e0 = lines[labs[0]]
        for lab in labs[1:]:
            x1, e1 = lines[lab]
            if len(x1) == len(x0) and np.allclose(x1, x0):
                res[lab]["max_abs_diff_vs_" + labs[0]] = float(np.abs(e1 - e0).max())
                print(f"{lab} vs {labs[0]}: max |dE/rho_m| = {res[lab]['max_abs_diff_vs_' + labs[0]]:.3e}")
    json.dump(res, open(os.path.join(a.out, "deposit_t0.json"), "w"), indent=1)

    import matplotlib.pyplot as plt
    zoom = len(lines) > 4
    if zoom:  # batch 63: a second panel near the root faces at x = 0.3125, 0.625
        fig, (ax, az) = plt.subplots(1, 2, figsize=(9.0, 3.8))
    else:
        fig, ax = plt.subplots(1, 1, figsize=(5.6, 3.8))
    sty = ["-", "--", ":", "-.", (0, (5, 1)), (0, (1, 1))]
    for k, lab in enumerate(lines):
        x, e = lines[lab]
        ax.plot(x, e, linestyle=sty[k % len(sty)], lw=1.2, label=lab)
        if zoom:
            az.plot(x, e, linestyle=sty[k % len(sty)], lw=1.0, marker=".", ms=2, label=lab)
    for f in FACES:
        ax.axvline(f, color="0.8", lw=0.6)
        if zoom:
            az.axvline(f, color="0.8", lw=0.6)
    if zoom:
        az.set_xlim(0.2, 0.75)
        sel = [e[(x > 0.2) & (x < 0.75)] for x, e in lines.values()]
        lo = min(float(v.min()) for v in sel if len(v)); hi = max(float(v.max()) for v in sel if len(v))
        az.set_ylim(lo - 0.01, hi + 0.01)
        az.set_xlabel(r"$x$ (zoom on the root faces)")
        az.set_ylabel(r"$E/\rho_m$")
    ax.axhline(1.4763, color="0.5", ls=":", lw=0.8, label="continuum target")
    ax.axhline(1.4512, color="0.6", ls="-.", lw=0.8, label="ID solve's deposit at the peak (P0)")
    ax.set_xlim(-1.0, 1.0)
    ax.set_ylim(1.30, 1.50)
    ax.set_xlabel(r"$x$ (line through the peak, $y = z = 0.001$)")
    ax.set_ylabel(r"code's $E/\rho_m$ at $t = 0$")
    ax.set_title(a.title, fontsize=9)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(a.out, f"fig_deposit_t0.{ext}"), dpi=150)


if __name__ == "__main__":
    main()
