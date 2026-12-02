#!/usr/bin/env python3
"""kick2/check figures of parts 2 and 3: the predicted momentum-constraint field against the run.

    kfig.py --kpred DIR --kscal DIR --kscal-cmp DIR --u32to DIR --out DIR

fig_pred_tensor.png: (a) correlation and (b) rms ratio of the prediction of U32TO for the variants full, formula,
nosrc, nocoup; (c) M_x on one plane, measured and predicted, at t = 2.01; (d) cell-by-cell scatter at t = 0, 1.03, 2.01.
fig_pred_scalar.png: the scalar pair (even part, box mean removed): ratio and 1 - correlation for full, nosrc, nocoup,
and the option pair against the slice propagation.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import k2lib as K  # noqa: E402
import figstyle as fs  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kpred", required=True)
    ap.add_argument("--kscal", required=True)
    ap.add_argument("--kscal-cmp", required=True)
    ap.add_argument("--u32to", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    fs.use_style()
    V = {v: json.load(open(os.path.join(a.kpred, "kpred_%s.json" % v))) for v in ["full", "formula", "nosrc", "nocoup"]}
    lab = dict(full="derivation (code operator)", formula="derivation (continuum product rule)",
               nosrc="control: no kick source", nocoup="control: no Theta/Z coupling")
    fig = plt.figure(figsize=(11, 7.2))
    ax1 = fig.add_subplot(2, 2, 1)
    ax2 = fig.add_subplot(2, 2, 2)
    for v, mk in zip(V, ["o-", "s--", "x:", "^-."]):
        t = [d["time"] for d in V[v]["dumps"]]
        ax1.plot(t, [max(1.0 - d["corr"], 1e-9) for d in V[v]["dumps"]], mk, label=lab[v])
        ax2.plot(t, [d["rms_ratio"] for d in V[v]["dumps"]], mk, label=lab[v])
    ax1.set_yscale("log")
    ax1.set_xlabel("t")
    ax1.set_ylabel("1 - correlation (cell by cell)")
    ax1.legend(fontsize=7)
    ax1.set_title("(a) U32TO: predicted against measured M_i", fontsize=9)
    ax2.set_yscale("log")
    ax2.axhline(1.0, color="gray", lw=0.7)
    ax2.set_xlabel("t")
    ax2.set_ylabel("rms predicted / rms measured")
    ax2.set_title("(b) amplitude", fontsize=9)
    # maps and scatter
    dumps = {K.read_dump(p, want=[])[1]: p for p in sorted(glob.glob(os.path.join(a.u32to, "*.sf.*.dump")))}
    ax3 = fig.add_subplot(2, 4, 5)
    ax4 = fig.add_subplot(2, 4, 6)
    ax5 = fig.add_subplot(2, 2, 4)
    c_map = 41
    t, _, f = K.read_dump(dumps[c_map], want=["Mx"])
    P = np.load(os.path.join(a.kpred, "Mpred_full_c%05d.npy" % c_map))
    vmax = np.abs(f["Mx"][:, :, 5]).max()
    ax3.imshow(f["Mx"][:, :, 5].T, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
    ax3.set_title("measured M_x, t = %.2f, z plane 5" % t, fontsize=7)
    ax4.imshow(P[0][:, :, 5].T, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
    ax4.set_title("predicted M_x", fontsize=7)
    for ax in (ax3, ax4):
        ax.set_xticks([])
        ax.set_yticks([])
    for c, col in [(0, "C0"), (21, "C1"), (41, "C2")]:
        t, _, f = K.read_dump(dumps[c], want=["Mx", "My", "Mz"])
        m = np.array([f["Mx"], f["My"], f["Mz"]]).ravel()
        p = np.load(os.path.join(a.kpred, "Mpred_full_c%05d.npy" % c)).ravel()
        s = np.abs(m).max()
        ax5.plot(m[::7] / s, p[::7] / s, ".", ms=1.5, color=col, label="t = %.2f (scale %.1e)" % (t, s))
    ax5.plot([-1, 1], [-1, 1], "k-", lw=0.6)
    ax5.set_xlabel("measured M_i / max")
    ax5.set_ylabel("predicted M_i / max")
    ax5.legend(fontsize=7, markerscale=5)
    ax5.set_title("(d) cell by cell, every 7th value", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_pred_tensor.png"), dpi=150)
    plt.close(fig)
    # scalar
    S = {v: json.load(open(os.path.join(a.kscal, "kscal_%s.json" % v))) for v in ["full", "nosrc", "nocoup"]}
    C = json.load(open(os.path.join(a.kscal_cmp, "kscal_nosrc_cmp.json")))
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    lab2 = dict(full="derivation, sources from the pair's dumps", nosrc="control: no kick source",
                nocoup="control: no Theta/Z coupling")
    for v, mk in zip(S, ["o-", "x:", "^-."]):
        rows = S[v]["rows"][1:]
        ax[0].plot([r["time"] for r in rows], [r["rms_ratio_nomean"] for r in rows], mk, ms=3, label=lab2[v])
        ax[1].plot([r["time"] for r in rows], [max(1 - r["corr_nomean"], 1e-9) for r in rows], mk, ms=3, label=lab2[v])
    rows = C["rows"][1:]
    ax[0].plot([r["time"] for r in rows], [r["rms_ratio_nomean"] for r in rows], "s-", ms=3,
               label="option pair vs slice propagation")
    ax[1].plot([r["time"] for r in rows], [max(1 - r["corr_nomean"], 1e-9) for r in rows], "s-", ms=3,
               label="option pair vs slice propagation")
    ax[0].set_yscale("log")
    ax[0].axhline(1.0, color="gray", lw=0.7)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("rms predicted / measured (no box mean)")
    ax[0].legend(fontsize=7)
    ax[0].set_title("(a) scalar pair, even M, 32^3", fontsize=9)
    ax[1].set_yscale("log")
    ax[1].set_xlabel("t")
    ax[1].set_ylabel("1 - correlation")
    ax[1].set_title("(b) cell by cell", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_pred_scalar.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
