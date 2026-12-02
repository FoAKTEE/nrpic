#!/usr/bin/env python3
"""The attribution of the lattice - Langevin difference over the windows sigma = 1, 0.5, 0.1 (F11, COMPARE.md 5).

    attribution.py OUT --pairs JSON [JSON ...] --linear-lw LINEAR_LW_JSON [--nmesh 32]

Each JSON is a paired.py output (lattice member against its R3 with the variants a3tau, a3, m1); the
sigma of a member is read from its reference's json (langevin_box.py, beside the npz).  Per slice
N_b = 4, 5, 6 it collects, over the members of each sigma (several seeds where present):
  - the variance excess var(a3tau)/var(lattice) - 1 (the long-wavelength approximation; first order:
    linear_lw.py's per-box ratio - 1 at the same mesh),
  - the skewness differences lattice - a3tau (long-wavelength approximation, nonlinear),
    a3tau - a3 (clock of the noise) and a3 - m1 (multiplier of the noise),
and fits the power of sigma between the windows.  A difference that scales like sigma^2 is the
gradient expansion; one that does not change with sigma is a completion of the noise (decision 0069).
Writes OUT/attribution.json and OUT/fig_attribution.png (.pdf).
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
ap.add_argument("--pairs", nargs="+", required=True)
ap.add_argument("--linear-lw", required=True)
ap.add_argument("--nmesh", type=int, default=32)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
lw = json.load(open(a.linear_lw))
SL = ("2", "3", "4")

rows = {}
for fn in a.pairs:
    p = json.load(open(fn))
    ref = json.load(open(p["reference"][:-4] + ".json"))
    sig = float(ref["sigma"])
    if ref.get("scale", 1.0) != 1.0 or ref["nmesh"] != a.nmesh:
        continue
    r = dict(file=fn, seed=ref["seed"], sigma=sig, slices={})
    for s in SL:
        q = p["slices"][s]
        L = q["dN_vs_a3tau"]["lattice"]
        T, A3, M1 = (q[f"dN_vs_{v}"]["reference"] for v in ("a3tau", "a3", "m1"))
        r["slices"][s] = dict(var_excess=(T["std"] / L["std"]) ** 2 - 1,
                              d_lw=L["skew"] - T["skew"], d_clock=T["skew"] - A3["skew"],
                              d_mult=A3["skew"] - M1["skew"], rel_rms_a3tau=q["dN_vs_a3tau"]["rel_rms"],
                              skew_lattice=L["skew"])
    rows.setdefault(f"{sig:g}", []).append(r)

summary = {}
for sig, lst in rows.items():
    summary[sig] = {}
    for s in SL:
        d = {}
        for key in ("var_excess", "d_lw", "d_clock", "d_mult", "rel_rms_a3tau", "skew_lattice"):
            x = np.array([r["slices"][s][key] for r in lst])
            d[key] = dict(mean=float(x.mean()), sd=float(x.std(ddof=1)) if x.size > 1 else None, n=int(x.size),
                          values=[float(v) for v in x])
        lwkey = f"sigma{sig}_N{a.nmesh}"
        if lwkey in lw:
            d["var_excess_first_order"] = float(lw[lwkey][f"{float(s):.1f}"]["ratio"] - 1)
        summary[sig][s] = d
sigs = sorted(summary, key=float)
powers = {}
for s in SL:
    for key in ("var_excess", "d_lw", "d_clock"):
        pts = [(float(g), abs(summary[g][s][key]["mean"])) for g in sigs]
        pw = {}
        for (g1, v1), (g2, v2) in zip(pts[:-1], pts[1:]):
            if v1 > 0 and v2 > 0:
                pw[f"{g1:g}-{g2:g}"] = float(np.log(v2 / v1) / np.log(g2 / g1))
        powers[f"{key}_Nb{int(s) + 2}"] = pw
res = dict(pairs=a.pairs, members={k: [dict(seed=r["seed"], file=r["file"]) for r in v] for k, v in rows.items()},
           summary=summary, powers=powers)
json.dump(res, open(os.path.join(a.out, "attribution.json"), "w"), indent=1)
for g in sigs:
    for s in SL:
        d = summary[g][s]
        print(f"sigma {g} N_b {int(s) + 2} n {d['var_excess']['n']}: var excess {d['var_excess']['mean']:.4f}"
              f" (1st order {d.get('var_excess_first_order', float('nan')):.4f}) | lattice-a3tau {d['d_lw']['mean']:+.4f}"
              f" sd {d['d_lw']['sd']} | a3tau-a3 {d['d_clock']['mean']:+.4f} | a3-m1 {d['d_mult']['mean']:+.4f}")
print(json.dumps(powers, indent=0))

figstyle.use_style()
fig = plt.figure(figsize=(8, 3.0))
ax1 = fig.add_axes([0.08, 0.17, 0.38, 0.7])
ax2 = fig.add_axes([0.58, 0.17, 0.38, 0.7])
cols = {"2": figstyle.PAL["red"], "3": figstyle.PAL["blue"], "4": "k"}
xs = np.array([float(g) for g in sigs])
for s in SL:
    c = cols[s]
    y = [summary[g][s]["var_excess"]["mean"] for g in sigs]
    ax1.loglog(xs, y, "o-", color=c, ms=4, label=f"$N_b$={int(s) + 2}")
    fo = [summary[g][s].get("var_excess_first_order", np.nan) for g in sigs]
    ax1.loglog(xs, fo, "x", color=c, ms=6)
    for g in sigs:
        v = summary[g][s]["d_lw"]["values"]
        ax2.semilogx([float(g)] * len(v), v, "o", color=c, ms=3, mfc="none")
    ax2.semilogx(xs, [summary[g][s]["d_lw"]["mean"] for g in sigs], "-", color=c, lw=1,
                 label=f"lattice - a3tau, $N_b$={int(s) + 2}")
    ax2.semilogx(xs, [summary[g][s]["d_clock"]["mean"] for g in sigs], "--", color=c, lw=1)
xx = np.array([0.1, 1.0])
ax1.loglog(xx, 0.45 * xx ** 2, ":", color="grey", lw=1, label=r"$\propto\sigma^2$")
ax1.set_xlabel(r"window $\sigma$")
ax1.set_ylabel(r"var(a3tau)/var(lattice) $-$ 1")
ax1.set_title("variance of $\\Delta N$ (x: first order, linear_lw)", fontsize=9)
ax1.legend(fontsize=7)
ax2.axhline(0, color="grey", lw=0.5)
ax2.set_xlabel(r"window $\sigma$")
ax2.set_ylabel("skewness difference")
ax2.set_title("solid: lattice - a3tau; dashed: a3tau - a3", fontsize=9)
ax2.legend(fontsize=6)
figstyle.save(fig, os.path.join(a.out, "fig_attribution"))
