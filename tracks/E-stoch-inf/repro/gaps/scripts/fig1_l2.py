#!/usr/bin/env python3
"""Gap G-A, Fig. 1 of paper B at level 2: the box means <phi>, <Pi>, <K>, <alpha> of the level-2 256^3
records (AL2S joined, AL2U) against level 0 (RSF256 joined, USF256; and AL0S, AL0U on the mesh), matched
by cycle. P1's Fig. 1 plots V, eps1, eps2 of these box means; a relative change d of <phi> moves V by
about 2 d (quadratic) and the rolls by the same order. Records read with repro/figs' figlib/runs
(unchanged). Writes fig1_l2.json and fig1_l2.{png,pdf}.

Usage: fig1_l2.py --out DIR
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "figs", "figures"))
import figlib as fl  # noqa: E402
import runs as rr  # noqa: E402

COLS = {"phi": 16, "Pi": 17, "K": 18, "alpha": 19}


def compare(l2, l0):
    a = fl.read_con_joined(rr.con_paths(l2))
    b = fl.read_con_joined(rr.con_paths(l0))
    cb = {int(c): i for i, c in enumerate(b[:, 1])}
    idx = [(i, cb[int(c)]) for i, c in enumerate(a[:, 1]) if int(c) in cb]
    ia = np.array([p[0] for p in idx])
    ib = np.array([p[1] for p in idx])
    out = {"n_common": int(ia.size), "N_last": float(a[ia[-1], 2]),
           "max_dt_mismatch": float(np.max(np.abs(a[ia, 0] - b[ib, 0])))}
    curves = {"N": a[ia, 2].tolist()}
    for k, c in COLS.items():
        r = np.abs(a[ia, c] / b[ib, c] - 1.0)
        out[k] = dict(max=float(r.max()), median=float(np.median(r)))
        curves[k] = r.tolist()
    return out, curves


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, cur = {}, {}
    for key, l2, l0 in (("sr_vs_RSF256", "AL2S", "RSF256"), ("sr_vs_AL0S", "AL2S", "AL0S"),
                        ("usr_vs_USF256", "AL2U", "USF256"), ("usr_vs_AL0U", "AL2U", "AL0U")):
        res[key], cur[key] = compare(l2, l0)
        print(key, json.dumps(res[key]))
    with open(os.path.join(a.out, "fig1_l2.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 3.2), sharey=True)
    for a_, key, title in ((ax[0], "sr_vs_RSF256", "Quadratic: AL2S / RSF256"),
                           (ax[1], "usr_vs_USF256", "Inflection: AL2U / USF256")):
        c = cur[key]
        for k, col in (("phi", PAL["blue"]), ("Pi", PAL["red"]), ("K", PAL["green"]),
                       ("alpha", PAL["orange"])):
            lab = {"phi": r"$\langle\phi\rangle$", "Pi": r"$\langle\Pi\rangle$",
                   "K": r"$\langle K\rangle$", "alpha": r"$\langle\alpha\rangle$"}[k]
            a_.semilogy(c["N"], np.maximum(c[k], 1e-18), "-", color=col, lw=0.8, label=lab)
        a_.set_title(title, fontsize=9)
        a_.set_xlabel(r"$\langle\mathcal{N}\rangle$")
    ax[0].set_ylabel("|box mean, level 2 / level 0 - 1|")
    ax[1].legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig1_l2.png"), dpi=150)
    fig.savefig(os.path.join(a.out, "fig1_l2.pdf"))


if __name__ == "__main__":
    main()
