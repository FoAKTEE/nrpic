#!/usr/bin/env python3
"""Box-to-box scatter of one-point statistics of the paired Langevin reference R3 (F11, JOURNAL entry 10).

    seed_stats.py OUT --runs DIR [DIR ...] --r2 LANGEVIN_R2_JSON [--band N32]

Reads every `R3s_*.json` written by langevin_box.py (one box per seed, same deck) in the run
directories, groups them by sigma, and reports per slice N_b = 3..6 and per variant (a3, a3tau, m1,
lin) over the seeds:
  - the raw one-box moments (std, skewness, excess kurtosis of dN), mean and sd over boxes;
  - the control-variate statistics: skew(variant) - skew(W R) and exkurt(variant) - exkurt(W R),
    with W R the first-order field of the same draws (what a lattice box gives at first order:
    the linear member P32L, JOURNAL entry 3), and var(variant)/var(W R); also skew(variant) -
    skew(lin), with the box's own linearised Langevin field (cv_lin; JOURNAL entry 12);
  - against R2 (langevin_r2.py: the same equations with independent paths of the box's band) the
    mean over boxes of the control-variate skewness, which is an estimate of R2's ensemble skewness
    if the box average of the nonlinear part equals the ensemble's.
The sd over boxes of a statistic is the one-box sampling floor of an unpaired comparison of that
statistic; divided by sqrt(n_boxes) it is the standard error of a set.
Writes OUT/seed_stats.json, OUT/fig_seed_stats.png (.pdf).
"""
import argparse
import glob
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
ap.add_argument("--runs", nargs="+", required=True)
ap.add_argument("--r2", required=True)
ap.add_argument("--band", default="N32")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

boxes = {}
for d in a.runs:
    for fn in sorted(glob.glob(os.path.join(d, "R3s_*.json"))):
        r = json.load(open(fn))
        boxes.setdefault(f"{r['sigma']:g}", []).append(r)
r2 = json.load(open(a.r2))["bands"]
VARS = ("a3", "a3tau", "m1", "lin")
SL = ("1", "2", "3", "4")


def ms(x):
    x = np.asarray(x, float)
    return dict(mean=float(x.mean()), sd=float(x.std(ddof=1)), se=float(x.std(ddof=1) / np.sqrt(x.size)), n=int(x.size))


res = dict(runs=a.runs, r2=a.r2, band=a.band, sigma={})
for sig, lst in sorted(boxes.items()):
    seeds = sorted(r["seed"] for r in lst)
    out = dict(seeds=seeds, n_boxes=len(lst), dead={v: int(sum(r["dead"].get(v, 0) for r in lst)) for v in VARS}, slices={})
    for s in SL:
        row = {}
        wr = [r["slices"][s]["WR_field"] for r in lst]
        row["WR"] = dict(skew=ms([w["skew"] for w in wr]), exkurt=ms([w["exkurt"] for w in wr]))
        for v in VARS:
            m = [r["slices"][s][v]["D"] for r in lst]
            row[v] = dict(std=ms([x["std"] for x in m]), skew=ms([x["skew"] for x in m]),
                          exkurt=ms([x["exkurt"] for x in m]),
                          cv_skew=ms([x["skew"] - w["skew"] for x, w in zip(m, wr)]),
                          cv_exkurt=ms([x["exkurt"] - w["exkurt"] for x, w in zip(m, wr)]),
                          cv_lin_skew=ms([x["skew"] - r["slices"][s]["lin"]["D"]["skew"] for x, r in zip(m, lst)]),
                          var_ratio=ms([(x["std"] / w["std"]) ** 2 for x, w in zip(m, wr)]))
            key = f"sigma{sig}_{a.band}"
            nb = str(int(s) + 2)
            if key in r2 and v in r2[key] and nb in r2[key][v]:
                e = r2[key][v][nb]["D"]
                row[v]["r2_ensemble"] = dict(std=e["std"], skew=e["skew"], exkurt=e["exkurt"], n=e["n"])
        # paired differences between variants in the same box (what a paired comparison sees)
        for p, q in (("a3", "a3tau"), ("a3", "m1"), ("a3tau", "lin")):
            row[f"{p}-{q}_skew"] = ms([r["slices"][s][p]["D"]["skew"] - r["slices"][s][q]["D"]["skew"] for r in lst])
        out["slices"][s] = row
    res["sigma"][sig] = out
json.dump(res, open(os.path.join(a.out, "seed_stats.json"), "w"), indent=1)

for sig, out in res["sigma"].items():
    print(f"sigma {sig}: {out['n_boxes']} boxes, dead {out['dead']}")
    for s, row in out["slices"].items():
        line = [f"N_b {int(s) + 2}"]
        for v in ("a3", "a3tau", "m1"):
            x = row[v]
            e = x.get("r2_ensemble", {}).get("skew", float("nan"))
            line.append(f"{v}: skew {x['skew']['mean']:.3f}+-{x['skew']['sd']:.3f} cv {x['cv_skew']['mean']:.3f}+-{x['cv_skew']['sd']:.3f}"
                        f" cv_lin {x['cv_lin_skew']['mean']:.3f}+-{x['cv_lin_skew']['sd']:.3f}"
                        f" (se {x['cv_skew']['se']:.3f}; R2 {e:.3f}) var/WR {x['var_ratio']['mean']:.3f}+-{x['var_ratio']['sd']:.3f}")
        line.append(f"a3-a3tau {row['a3-a3tau_skew']['mean']:.3f}+-{row['a3-a3tau_skew']['sd']:.3f}")
        print(" | ".join(line))

figstyle.use_style()
sigs = sorted(res["sigma"], key=float, reverse=True)
fig = plt.figure(figsize=(8, 2.8 * len(sigs)))
for i, sig in enumerate(sigs):
    out = res["sigma"][sig]
    y0 = 1 - (i + 1) / len(sigs)
    ax1 = fig.add_axes([0.08, y0 + 0.11 / len(sigs) * 1.6, 0.38, 0.62 / len(sigs) * 1.25])
    ax2 = fig.add_axes([0.58, y0 + 0.11 / len(sigs) * 1.6, 0.38, 0.62 / len(sigs) * 1.25])
    nb = np.array([int(s) + 2 for s in SL], float)
    for v, col, dx in (("a3", figstyle.PAL["red"], -0.06), ("m1", figstyle.PAL["blue"], 0.06)):
        raw = [out["slices"][s][v]["skew"] for s in SL]
        cv = [out["slices"][s][v]["cv_skew"] for s in SL]
        ax1.errorbar(nb + dx - 0.03, [x["mean"] for x in raw], [x["sd"] for x in raw], fmt="o", mfc="none",
                     color=col, ms=4, capsize=2, label=f"{v}: one box")
        ax1.errorbar(nb + dx + 0.03, [x["mean"] for x in cv], [x["sd"] for x in cv], fmt="s", color=col, ms=4,
                     capsize=2, label=f"{v}: minus skew(W R)")
        e = [out["slices"][s][v].get("r2_ensemble", {}).get("skew", np.nan) for s in SL]
        ax1.plot(nb, e, "--", color=col, lw=1, label=f"{v}: R2 ensemble")
        for key, mk in (("skew", "o"), ("cv_skew", "s")):
            ax2.semilogy(nb + dx, [out["slices"][s][v][key]["sd"] for s in SL], mk + "-", color=col,
                         mfc="none" if key == "skew" else col, ms=4,
                         label=f"{v}: " + ("one box" if key == "skew" else "minus skew(W R)"))
    ax2.semilogy(nb, [out["slices"][s]["a3-a3tau_skew"]["sd"] for s in SL], "^-", color="k", ms=4,
                 label="a3 - a3tau, same box")
    ax1.axhline(0, color="grey", lw=0.5)
    ax1.set_title(f"skewness of $\\Delta N$, $\\sigma$={sig}, {out['n_boxes']} boxes of 32$^3$", fontsize=9)
    ax2.set_title(f"sd over boxes, $\\sigma$={sig}", fontsize=9)
    for ax in (ax1, ax2):
        ax.set_xticks(nb)
        ax.set_xlabel(r"$N_b$ of the slice")
    if i == 0:
        ax1.legend(fontsize=6, ncol=2)
        ax2.legend(fontsize=6)
figstyle.save(fig, os.path.join(a.out, "fig_seed_stats"))
