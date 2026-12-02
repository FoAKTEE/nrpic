#!/usr/bin/env python3
"""Reader of test FV (batch 56; predictions FV.1, FV.2 in JOURNAL 2026-12-02T05:48Z).

    python3 fv_read.py --out DIR SERIES:CASEDIR [SERIES:CASEDIR ...]

Each CASEDIR is an offline finder case g<lmax> (its status file *.horizon_status_0.txt); SERIES a label
(e.g. "vacuum M/16"). Per case the last status row: found, reason, iterations, area mass (column 7),
residual rms(H) x area mass (column 16). Writes DIR/fv_read.json and DIR/fig_fv.png (area mass and
residual against lmax, one line per series). Numbers only; verdicts in the journal.
"""
import argparse, glob, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("cases", nargs="+")
a = ap.parse_args()
series = {}
for spec in a.cases:
    lab, d = spec.split(":", 1)
    f = sorted(glob.glob(os.path.join(d, "*.horizon_status_0.txt")))[0]
    last = None
    for line in open(f):
        if not line.startswith("#") and line.strip():
            last = line.split()
    lmax = int(os.path.basename(d.rstrip("/"))[1:])
    series.setdefault(lab, []).append({"lmax": lmax, "found": int(last[2]), "reason": int(last[3]),
                                       "iterations": int(last[4]), "area_mass": float(last[6]),
                                       "residual": float(last[15]), "case": d})
for v in series.values():
    v.sort(key=lambda x: x["lmax"])
json.dump(series, open(os.path.join(a.out, "fv_read.json"), "w"), indent=1)
try:
    import sys
    sys.path.insert(0, "/data/haiyangw/nrpic/python")
    from nrpic import figstyle
    if hasattr(figstyle, "apply"):
        figstyle.apply()
except Exception:
    pass
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for i, (lab, v) in enumerate(series.items()):
    l = [x["lmax"] for x in v]
    c = "C%d" % i
    ax[0].plot(l, [x["area_mass"] for x in v], color=c, marker="o", label=lab)
    for x in v:
        if not x["found"]:
            ax[0].plot([x["lmax"]], [x["area_mass"]], marker="x", color="k", ms=8)
    ax[1].semilogy(l, [max(x["residual"], 1e-12) for x in v], color=c, marker="o", label=lab)
ax[0].set_xlabel("lmax (ntheta = lmax + 1)"); ax[0].set_ylabel("area mass / M_ADM of the data")
ax[0].set_title("(a) area mass; crosses: flow not converged (reason 6 or 7)", fontsize=9)
ax[0].legend(frameon=False, fontsize=7)
ax[1].set_xlabel("lmax"); ax[1].set_ylabel("rms(H) x area mass (status column 16)")
ax[1].set_title("(b) residual of the surface the flow ends on", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(a.out, "fig_fv.png"), dpi=130)
print(json.dumps({k: [(x["lmax"], x["found"], x["reason"], round(x["area_mass"], 6), x["residual"]) for x in v] for k, v in series.items()}))
