#!/usr/bin/env python3
"""Cell-by-cell comparison of a lattice member with its paired Langevin reference R3 (F11).

    paired.py OUT --lattice NPZ --reference NPZ --label NAME [--tstar 1,2,3,4]

lattice NPZ: read_run.py output (dN_<t>, alpha_<t>, psi_<t>, none_<t>, backward_<t>, rnr_<t>);
reference NPZ: langevin_box.py output (a3_D_<t>, m1_D_<t>, lin_D_<t>, a3_al_<t>, .., WR_<t>).
Both are arrays over the same cells in the same order ([z, y, x] flattened; the reference
synthesises the box's modes on the cell centres).  Per slice t* (N_b = 2 + t*): the cells kept
are those flagged neither none nor backward in the lattice and alive in the reference; both
fields are centred (box mean removed: the lattice mean carries backreaction, the reference's
does not, COMPARE.md section 3); reported: correlation, rms(lattice - R3)/rms(R3), and the
moments (std, skewness, excess kurtosis) of each, for dN and alpha - 1, against each variant
(a3: paper A's alpha^3, m1: multiplier 1, lin: linearised) and against the first-order lattice
field W R.  Writes OUT/<label>.json and OUT/fig_<label>.png (.pdf).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "python")))
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--lattice", required=True)
ap.add_argument("--reference", required=True)
ap.add_argument("--label", default="paired")
ap.add_argument("--tstar", default="1,2,3,4")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
L = np.load(a.lattice)
R = np.load(a.reference)


def mom(x):
    c = x - x.mean()
    s = c.std()
    return dict(std=float(s), skew=float(np.mean(c ** 3) / s ** 3) if s > 0 else 0.0,
                exkurt=float(np.mean(c ** 4) / s ** 4 - 3) if s > 0 else 0.0)


def cmp(x, y):
    xc, yc = x - x.mean(), y - y.mean()
    return dict(corr=float(np.corrcoef(xc, yc)[0, 1]), rel_rms=float(np.std(xc - yc) / np.std(yc)),
                lattice=mom(x), reference=mom(y))


res = dict(lattice=a.lattice, reference=a.reference, slices={})
figstyle.use_style()
ts_list = [float(x) for x in a.tstar.split(",")]
fig = plt.figure(figsize=(8, 2.6))
axs = [fig.add_axes([0.06 + 0.24 * i, 0.18, 0.19, 0.68]) for i in range(len(ts_list))]
for i, ts in enumerate(ts_list):
    k = f"{ts:g}"
    dN, al = L[f"dN_{k}"], L[f"alpha_{k}"]
    ok = ~(L[f"none_{k}"] | L[f"backward_{k}"]) & np.isfinite(dN)
    row = dict(N_b=2 + ts, cells=int(ok.sum()), censored=int((~ok).sum()))
    wr = R[f"WR_{k}"]
    row["dN_vs_WR"] = cmp(dN[ok], wr[ok])
    if f"psi_{k}" in L.files:
        row["psi_vs_WR"] = cmp(L[f"psi_{k}"][ok], wr[ok])
    for v in [x for x in ("a3tau", "a3", "m1", "lin") if f"{x}_D_{k}" in R.files]:
        D = R[f"{v}_D_{k}"]
        alv = R[f"{v}_al_{k}"]
        good = ok & np.isfinite(D)
        row[f"dN_vs_{v}"] = cmp(dN[good], D[good])
        row[f"alpha_vs_{v}"] = cmp(al[good] - 1.0, alv[good] - (0.0 if v == "lin" else 1.0))
        row[f"dead_{v}"] = int((~np.isfinite(D)).sum())
    res["slices"][k] = row
    ax = axs[i]
    vplot = "a3tau" if f"a3tau_D_{k}" in R.files else "a3"
    D = R[f"{vplot}_D_{k}"]
    good = ok & np.isfinite(D)
    x = D[good] - D[good].mean()
    y = dN[good] - dN[good].mean()
    ax.plot(x, y, ".", ms=1, color=figstyle.PAL["red"], rasterized=True)
    lim = np.max(np.abs(np.concatenate([x, y]))) * 1.05
    ax.plot([-lim, lim], [-lim, lim], "k--", lw=0.8)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_title(f"$N_b$={2 + ts:g}", fontsize=9)
    ax.set_xlabel(r"$\Delta N$ Langevin R3 (" + vplot + ")", fontsize=8)
    if i == 0:
        ax.set_ylabel(r"$\Delta N$ lattice", fontsize=8)
    ax.tick_params(labelsize=7)
fig.suptitle(a.label, fontsize=10)
figstyle.save(fig, os.path.join(a.out, f"fig_{a.label}"))
json.dump(res, open(os.path.join(a.out, f"{a.label}.json"), "w"), indent=1)
for k, row in res["slices"].items():
    print(k, "cells", row["cells"], "censored", row["censored"],
          "dN~WR corr %.4f rel %.4f" % (row["dN_vs_WR"]["corr"], row["dN_vs_WR"]["rel_rms"]),
          "| " + " ".join("%s corr %.5f rel %.4f std R %.4g skew R %.3f" % (
              v, row[f"dN_vs_{v}"]["corr"], row[f"dN_vs_{v}"]["rel_rms"], row[f"dN_vs_{v}"]["reference"]["std"],
              row[f"dN_vs_{v}"]["reference"]["skew"]) for v in ("a3tau", "a3", "m1", "lin") if f"dN_vs_{v}" in row),
          "| lattice std %.4g skew %.3f" % (row["dN_vs_WR"]["lattice"]["std"], row["dN_vs_WR"]["lattice"]["skew"]))
