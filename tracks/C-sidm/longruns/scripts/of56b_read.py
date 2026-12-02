#!/usr/bin/env python3
"""Reader of OF56B and AD56B (batch 60; predictions JOURNAL 2026-12-02T09:25Z).

    python3 of56b_read.py --out DIR --run RUNDIR --off OFFDIR

RUNDIR the chain G3M16-56 (its cc.horizon_status_0.txt: the in-run finder on lmax 32 every 2 M);
OFFDIR the offline run of of56b.sh (B370/{a,g32,g36}/cc.horizon_status_0.txt and
admB56/adm_shell.json). Writes DIR/of56b_read.json (the offline rows, the in-run rows from 360 to
380 M, the ADM masses) and DIR/fig_of56b.png: (a) in-run area mass against t (found and not found
searches), the offline cases at 370 M and the ADM monopole of psi at R = 100 and 200 M; (b) the
residual rms(H) m of the offline cases against lmax. Numbers only; verdicts in the journal.
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--run", required=True)
ap.add_argument("--off", required=True)
a = ap.parse_args()
sys.path.insert(0, "/data/haiyangw/nrpic/python")
try:
    from nrpic import figstyle
    if hasattr(figstyle, "apply"):
        figstyle.apply()
except Exception as e:  # the figure is still made with matplotlib defaults
    print("figstyle not applied:", e)


def rows(path):
    out = []
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        out.append(line.split())
    return out


inrun = rows(os.path.join(a.run, "cc.horizon_status_0.txt"))
t = np.array([float(r[1]) for r in inrun])
found = np.array([int(r[2]) for r in inrun])
reason = np.array([int(r[3]) for r in inrun])
mass = np.array([float(r[6]) for r in inrun])
sel = (t >= 360) & (t <= 380)
res = {"inrun_360_380": [{"t": float(t[i]), "found": int(found[i]), "reason": int(reason[i]),
                          "area_mass": float(mass[i])} for i in np.where(sel)[0]]}
off = {}
for case, lmax in (("a", 32), ("g32", 32), ("g36", 36)):
    r = rows(os.path.join(a.off, "B370", case, "cc.horizon_status_0.txt"))[-1]
    off[case] = {"lmax": lmax, "t": float(r[1]), "found": int(r[2]), "reason": int(r[3]),
                 "iterations": int(r[4]), "area_mass": float(r[6]),
                 "residual": float(r[15]) if len(r) > 15 and not r[15].startswith("#") else None}
res["offline_370"] = off
adm = json.load(open(os.path.join(a.off, "admB56", "adm_shell.json")))
case = [k for k in adm["cases"] if k.startswith("t")][0]
res["adm"] = {"radii": adm["radii"], "M_psi": adm["cases"][case]["M_psi"],
              "M_adm_flux": adm["cases"][case]["M_adm"], "time": adm["cases"][case]["time"]}
json.dump(res, open(os.path.join(a.out, "of56b_read.json"), "w"), indent=1)

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
m = mass > 0.3
ax[0].plot(t[m & (found == 1)], mass[m & (found == 1)], ".", ms=3, label="in-run lmax 32, found")
ax[0].plot(t[m & (found == 0)], mass[m & (found == 0)], "x", ms=4, label="in-run lmax 32, not found")
for case, mk in (("a", "o"), ("g32", "s"), ("g36", "D")):
    o = off[case]
    ax[0].plot([o["t"]], [o["area_mass"]], mk, mfc="none", ms=8,
               label=f"offline {case} (lmax {o['lmax']}, reason {o['reason']})")
for R, mp in zip(adm["radii"], res["adm"]["M_psi"]):
    if R >= 100:
        ax[0].axhline(mp, ls="--", lw=0.8, color="k" if R == 200 else "grey")
ax[0].text(400, res["adm"]["M_psi"][-1] + 0.002, "ADM (psi monopole, R = 100, 200 M)", fontsize=8)
ax[0].set_xlabel("t / M")
ax[0].set_ylabel("area mass / M_ADM(table)")
ax[0].set_title("(a) G3M16-56 horizon: in-run and at 370 M offline")
ax[0].set_xlim(260, 800)
ax[0].legend(fontsize=7, loc="lower right")
ls = [off[c]["lmax"] for c in ("g32", "g36")]
rr = [off[c]["residual"] for c in ("g32", "g36")]
mm = [off[c]["area_mass"] for c in ("g32", "g36")]
ax[1].plot(ls, mm, "s-", label="area mass")
ax2 = ax[1].twinx()
ax2.plot(ls, rr, "o--", color="grey", label="rms(H) m")
ax[1].set_xlabel("lmax (ntheta = lmax + 1)")
ax[1].set_ylabel("area mass")
ax2.set_ylabel("residual rms(H) m (grey)")
ax[1].set_title("(b) offline at 370 M with the start scan")
fig.tight_layout()
fig.savefig(os.path.join(a.out, "fig_of56b.png"), dpi=130)
print(json.dumps(off))
print("adm", res["adm"]["M_psi"])
