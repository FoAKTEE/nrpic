#!/usr/bin/env python3
"""K5b of ../JOURNAL.md (2026-11-29 00:58): R_rel^N in the band n <= 8 from the Newtonian
pair at 128^3, L = 8 (newton_s014 B-20261124-172958-fc4a2cf, newton_s028
B-20261124-172958-73b0662), through the population code's own quasi-static source
(analyze.TTBox.source, F = a S^TT, near-field strain h = F/(a k^2)), at the snapshots nearest
a and 2a for a = 16, 25, 32, 49, 66 (and a few early epochs). Also the linear-regime check
qs/a^2 = const on newton_s014 (analysis_n128.json rows).

    python3 newton_band.py OUTDIR
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402
import analyze as an                 # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
D14 = f"{S}/B-20261124-172958-fc4a2cf/newton_s014"
D28 = f"{S}/B-20261124-172958-73b0662/newton_s028"
L = 8.0
NG = 64
NB = 8
EPOCHS = (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)


def scale(t):
    return (1 + t/2)**2




def nearest(files, a_want, cache):
    """Bisection on the snapshot index by the time in the file (the cadence is monotone)."""
    lo, hi = 0, len(files) - 1

    def a_of(i):
        if i not in cache:
            t = an.read_snapshot(files[i])[0]
            cache[i] = float(scale(t))
        return cache[i]
    while hi - lo > 1:
        mid = (lo + hi)//2
        if a_of(mid) < a_want:
            lo = mid
        else:
            hi = mid
    return min((lo, hi), key=lambda i: abs(a_of(i) - a_want))


def shell_power(fn, box):
    t, _, x, p, m, tag = an.read_snapshot(fn)
    a = float(scale(t))
    F = box.source(x, p, m, a)
    kf = 2*np.pi/L
    b = np.rint(box.kk/kf).astype(int)
    pw = np.zeros(box.k2.shape)
    for key, val in F.items():
        mult = 1.0 if key[0] == key[1] else 2.0
        pw += mult*np.abs(val/(a*box.k2s))**2
    pw *= box.w
    spec = np.bincount(b[box.ok], weights=pw[box.ok], minlength=NG//2 + 2)[:NG//2 + 1]
    return t, a, spec


def main():
    od = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("NRPIC_RUN_DIR", ".")
    os.makedirs(od, exist_ok=True)
    f14 = an.snapshots(D14)
    f28 = an.snapshots(D28)
    box = an.TTBox(NG, L)
    c14, c28 = {}, {}
    res = {"epochs": []}
    for e in EPOCHS:
        i28 = nearest(f28, e, c28)
        i14 = nearest(f14, 2*e, c14)
        tA, aA, sA = shell_power(f28[i28], box)
        tB, aB, sB = shell_power(f14[i14], box)
        n = np.arange(len(sA))
        band = (n >= 1) & (n <= NB)
        R_band = float(np.sqrt(sA[band].sum()/sB[band].sum())/4 - 1)
        R_all = float(np.sqrt(sA[n >= 1].sum()/sB[n >= 1].sum())/4 - 1)
        per = (np.sqrt(sA[band]/sB[band])/4 - 1).tolist()
        res["epochs"].append({"a_req": e, "a_028": aA, "a_014": aB, "a_ratio": aB/aA,
                              "file_028": os.path.basename(f28[i28]),
                              "file_014": os.path.basename(f14[i14]),
                              "R_band": R_band, "R_all_k": R_all, "R_shell": per})
        print(e, aA, aB, R_band, R_all, flush=True)
    # linear-regime check of the code's qs: qs/a^2 constant at a <= 3 (newton_s014)
    d = json.load(open(f"{S}/B-20261125-122434-060d53d/analysis_n128.json"))
    g = [x for x in d if x["name"] == "newton_s014"][0]["gw"]
    rows = np.array(g["rows"])
    a, qs = rows[:, 1], rows[:, 5]
    m = (a >= 1.2) & (a <= 3.0)
    q = qs[m]/a[m]**2
    res["linear_check"] = {"a_range": [float(a[m].min()), float(a[m].max())],
                           "qs_over_a2_rel_spread": float((q.max() - q.min())/q.mean()),
                           "qs_over_a_rel_spread": float(((qs[m]/a[m]).max() - (qs[m]/a[m]).min())
                                                         / (qs[m]/a[m]).mean())}
    json.dump(res, open(os.path.join(od, "newton_band.json"), "w"), indent=1)
    print(json.dumps(res["linear_check"]))

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.0))
    E = res["epochs"]
    ax[0].plot([x["a_028"] for x in E], [x["R_band"] for x in E], "o-", label=r"band $n\leq 8$")
    ax[0].plot([x["a_028"] for x in E], [x["R_all_k"] for x in E], "s--", label="all k (ng = 64)")
    ax[0].axhspan(-0.05, 0.05, color="grey", alpha=0.2, lw=0)
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R^{\rm N}_{\rm rel}$ (Newtonian pair, near field)")
    ax[0].set_title("K5b: Newtonian similarity in the band")
    ax[0].legend(fontsize=8)
    cs = fs.series_colors(len(E))
    for c, x in zip(cs, E):
        ax[1].plot(range(1, NB + 1), x["R_shell"], "o-", color=c, label=f"a = {x['a_req']:g}")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xlabel("shell n")
    ax[1].set_ylabel(r"$R^{\rm N}$ per shell")
    ax[1].legend(fontsize=7, ncol=2)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(od, f"newton_band.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
