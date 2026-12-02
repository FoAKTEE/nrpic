#!/usr/bin/env python3
"""Reader of test FM (batch 56; predictions FM.1-FM.5 in JOURNAL 2026-12-02T05:40Z).

    python3 fm_read.py --out DIR --fine RUNDIR [--coarse LABEL:MESH:T:CASEDIR ...] [--flow LABEL:MESH:T:CASEDIR ...]

--fine: the run of fm_scan.sh (cases A340/g16, A340/g32, B290/g16, B290/g32, B340/g32), each with
cc.horizon_verbose_0.txt holding the start scan "scan i r area mean_expansion" of 48 round coordinate
spheres. --coarse: earlier offline cases (24 spheres, 0.1-4 M) for the lmax dependence. --flow: cases
whose status row is a flow reading to compare with (area mass, column 7).

Per scan: the area mass m = (A/16 pi)^(1/2) of each round sphere; m0, the area mass where the mean
expansion crosses zero (linear in r between the two spheres that bracket the outermost sign change
from negative to positive) and r0 its coordinate radius. Between meshes at equal lmax: the relative
difference of the round-sphere areas at equal coordinate radius over [1.2, 1.6] M (FM.2).
Writes DIR/fm_read.json and DIR/fig_fm.png. Numbers only; verdicts in the journal.
"""
import argparse, json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read_scan(path):
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("scan"):
                p = line.split()
                rows.append((float(p[2]), float(p[3]), float(p[4])))
            elif rows and line.startswith("Searching"):
                break
    a = np.array(rows)
    return a[:, 0], a[:, 1], a[:, 2]


def zero(r, A, th):
    m = np.sqrt(A / (16 * math.pi))
    idx = [i for i in range(len(r) - 1) if th[i] < 0 <= th[i + 1]]
    if not idx:
        return None, None
    i = idx[-1]
    f = -th[i] / (th[i + 1] - th[i])
    return float(r[i] + f * (r[i + 1] - r[i])), float(m[i] + f * (m[i + 1] - m[i]))


def status_mass(casedir):
    last = None
    with open(os.path.join(casedir, "cc.horizon_status_0.txt")) as f:
        for line in f:
            if not line.startswith("#") and line.strip():
                last = line.split()
    return {"found": int(last[2]), "reason": int(last[3]), "iterations": int(last[4]),
            "area_mass": float(last[6]), "mean_radius": float(last[7]), "min_radius": float(last[8]),
            "residual": float(last[15]) if len(last) > 15 else None}


ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--fine", required=True)
ap.add_argument("--coarse", nargs="*", default=[])
ap.add_argument("--flow", nargs="*", default=[])
a = ap.parse_args()
res = {"fine": {}, "coarse": [], "flow": [], "area_ratio_B_over_A": {}}
fine = {}
for case in ["A340/g16", "A340/g32", "B290/g16", "B290/g32", "B340/g32"]:
    p = os.path.join(a.fine, case, "cc.horizon_verbose_0.txt")
    if not os.path.exists(p):
        continue
    r, A, th = read_scan(p)
    r0, m0 = zero(r, A, th)
    fine[case] = (r, A, th)
    res["fine"][case] = {"r0": r0, "m0": m0, "n_spheres": len(r), "r_range": [float(r[0]), float(r[-1])]}
for l in ("16", "32"):
    ka, kb = "A340/g" + l, "B290/g" + l
    if ka in fine and kb in fine:
        rA, AA, _ = fine[ka]; rB, AB, _ = fine[kb]
        sel = (rA >= 1.2) & (rA <= 1.6)
        rel = AB[sel] / np.interp(rB[sel], rA, AA) - 1
        res["area_ratio_B_over_A"]["lmax" + l] = {"max_abs": float(np.max(np.abs(rel))), "mean": float(np.mean(rel))}
        res["fine"]["dm0_B290_minus_A340_lmax" + l] = res["fine"][kb]["m0"] - res["fine"][ka]["m0"]
for spec in a.coarse:
    lab, mesh, t, d = spec.split(":", 3)
    r, A, th = read_scan(os.path.join(d, "cc.horizon_verbose_0.txt"))
    r0, m0 = zero(r, A, th)
    lmax = int(os.path.basename(d.rstrip("/"))[1:]) if os.path.basename(d.rstrip("/")).startswith("g") else None
    res["coarse"].append({"label": lab, "mesh": mesh, "t": float(t), "lmax": lmax, "r0": r0, "m0": m0})
for spec in a.flow:
    lab, mesh, t, d = spec.split(":", 3)
    s = status_mass(d)
    s.update({"label": lab, "mesh": mesh, "t": float(t)})
    res["flow"].append(s)
json.dump(res, open(os.path.join(a.out, "fm_read.json"), "w"), indent=1)

try:
    import sys
    sys.path.insert(0, "/data/haiyangw/nrpic/python")
    from nrpic import figstyle
    if hasattr(figstyle, "apply"):
        figstyle.apply()
except Exception:
    pass
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
col = {"A340": "C0", "B290": "C3", "B340": "C1"}
for case, (r, A, th) in fine.items():
    run, g = case.split("/")
    m = np.sqrt(A / (16 * math.pi))
    ax[0].plot(m, th, color=col[run], ls="-" if g == "g32" else "--", marker=".", ms=3,
               label="%s %s (m0 %.4f)" % (run, g.replace("g", "lmax "), res["fine"][case]["m0"] or float("nan")))
ax[0].axhline(0, color="k", lw=0.6)
for fl in res["flow"]:
    ax[0].axvline(fl["area_mass"], color=col.get(fl["mesh"], "k"), lw=0.8, ls=":")
ax[0].set_xlabel("area mass of a round sphere (A/16 pi)^(1/2)")
ax[0].set_ylabel("mean expansion of the round sphere")
ax[0].set_title("(a) fine scan; dotted: flow surfaces (OA.2, OB.7)", fontsize=9)
ax[0].legend(frameon=False, fontsize=7)
for mesh, c, mk in (("A340", "C0", "o"), ("B290", "C3", "s"), ("B270", "C2", "^")):
    pts = sorted([(x["lmax"], x["m0"]) for x in res["coarse"] if x["mesh"] == mesh and x["m0"] is not None])
    if pts:
        ax[1].plot([p[0] for p in pts], [p[1] for p in pts], color=c, marker=mk, label=mesh + " coarse scan")
for case, v in res["fine"].items():
    if "/" in case and v.get("m0") is not None:
        run, g = case.split("/")
        ax[1].plot([int(g[1:])], [v["m0"]], color=col[run], marker="*", ms=12, ls="none")
ax[1].axhline(1.0012, color="k", lw=0.6, ls="--")
ax[1].set_xlabel("lmax (ntheta = lmax + 1)"); ax[1].set_ylabel("m0 (zero of round-sphere expansion)")
ax[1].set_title("(b) m0 against the angular grid; stars: fine scan; dashed: ADM in shells (A)", fontsize=9)
ax[1].legend(frameon=False, fontsize=7)
for l, ls in (("16", "--"), ("32", "-")):
    ka, kb = "A340/g" + l, "B290/g" + l
    if ka in fine and kb in fine:
        rA, AA, _ = fine[ka]; rB, AB, _ = fine[kb]
        ax[2].plot(rB, AB / np.interp(rB, rA, AA) - 1, color="C3", ls=ls, label="B290/A340, lmax " + l)
ax[2].axhline(0, color="k", lw=0.6)
ax[2].set_xlabel("coordinate radius of the round sphere [M]"); ax[2].set_ylabel("area(B)/area(A) - 1")
ax[2].set_title("(c) round-sphere areas, mesh B against mesh A", fontsize=9)
ax[2].legend(frameon=False, fontsize=7)
fig.tight_layout()
fig.savefig(os.path.join(a.out, "fig_fm.png"), dpi=130)
print(json.dumps({"fine": res["fine"], "area_ratio": res["area_ratio_B_over_A"]}, indent=1))
