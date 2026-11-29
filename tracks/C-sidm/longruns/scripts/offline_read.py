#!/usr/bin/env python3
"""Reader of the offline finder search on G3A-60's restart files (offline_finder.sh; batch 45,
JOURNAL 2026-11-29T09:10Z, predictions O.1-O.6).

For every case directory: the last search of the status file (found, reason, iterations, area
mass, radii, column 16 = rms expansion x area mass when an option is set, 17 = scan start radius,
18 = trapped spheres of the scan), the last row of the summary file (hrms -> residual
sqrt(hrms) x area mass), and the start-scan table of the verbose file (radius, area, mean
expansion of round spheres; area mass sqrt(A/16 pi)). Compared with the in-run status file of
the run at the same time. Writes offline.json and fig_offline.png.

    python3 offline_read.py --cases DIR --run RUNDIR --out OUTDIR
"""
import argparse
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "python")))


def rows(path):
    out = []
    if not os.path.exists(path):
        return out
    for ln in open(path):
        if ln.startswith("#") or not ln.strip():
            continue
        out.append(ln.split("#")[0].split())
    return out


def status_last(path):
    r = rows(path)
    if not r:
        return None
    x = r[-1]
    d = {"cycle": int(x[0]), "time": float(x[1]), "found": int(x[2]), "reason": int(x[3]),
         "iterations": int(x[4]), "area": float(x[5]), "area_mass": float(x[6]),
         "meanradius": float(x[7]), "minradius": float(x[8]), "mean_expansion": float(x[9])}
    if len(x) >= 18:
        d.update({"rms_exp_x_mass": float(x[15]), "scan_start": float(x[16]),
                  "scan_trapped": int(x[17])})
    return d, r


def summary_last(path):
    r = rows(path)
    good = [x for x in r if x[2] != "nan"]
    if not good:
        return None
    x = good[-1]
    m, hrms = float(x[2]), float(x[8])
    return {"time": float(x[1]), "mass": m, "hrms": hrms, "residual": math.sqrt(max(hrms, 0.0)) * m,
            "meanradius": float(x[10])}


def scan_table(path):
    tabs, cur = [], None
    if not os.path.exists(path):
        return tabs
    for ln in open(path):
        if ln.startswith("Start scan"):
            cur = []
            tabs.append(cur)
        elif ln.startswith("scan ") and cur is not None:
            p = ln.split()
            r, a, h = float(p[2]), float(p[3]), float(p[4])
            cur.append({"r": r, "area": a, "area_mass": math.sqrt(a / (16 * math.pi)), "mean_exp": h})
    return tabs


def inrun_at(run, t):
    r = rows(os.path.join(run, "cc.horizon_status_0.txt"))
    best = min(r, key=lambda x: abs(float(x[1]) - t))
    return {"time": float(best[1]), "found": int(best[2]), "area_mass": float(best[6]),
            "meanradius": float(best[7]), "minradius": float(best[8])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True, nargs="+")
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {}
    for d in sorted(sum((glob.glob(os.path.join(c, "*")) for c in a.cases), [])):
        if not os.path.isdir(d):
            continue
        name = os.path.basename(d)
        st = status_last(os.path.join(d, "cc.horizon_status_0.txt"))
        if st is None:
            res[name] = {"error": "no status file"}
            continue
        last, allrows = st
        t0 = float(name[1:])
        res[name] = {"status": last, "searches": len(allrows),
                     "summary": summary_last(os.path.join(d, "cc.horizon_summary_0.txt")),
                     "scan": scan_table(os.path.join(d, "cc.horizon_verbose_0.txt")),
                     "inrun": inrun_at(a.run, t0)}
        sc = res[name]["scan"]
        if sc:
            tab = sc[-1]
            trapped = [s for s in tab if s["mean_exp"] < 0]
            res[name]["scan_outermost_trapped"] = max(trapped, key=lambda s: s["r"]) if trapped else None
            res[name]["scan_max_area_mass_trapped"] = max((s["area_mass"] for s in trapped), default=None)
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "offline.json"), "w"), indent=1)
    for k, v in res.items():
        if "error" in v:
            print(k, v["error"])
            continue
        s, su = v["status"], v["summary"]
        ot = v.get("scan_outermost_trapped")
        print(f"{k}: t={s['time']:.4f} found={s['found']} reason={s['reason']} it={s['iterations']} "
              f"m_A={s['area_mass']:.6f} rmean={s['meanradius']:.4f} rmin={s['minradius']:.4f} "
              f"col16={s.get('rms_exp_x_mass', float('nan')):.4g} scan_start={s.get('scan_start', float('nan')):.4g} "
              f"trapped={s.get('scan_trapped', -9)} | summary residual={su['residual'] if su else float('nan'):.4g} "
              f"| in-run m_A={v['inrun']['area_mass']:.6f} found={v['inrun']['found']} | outermost trapped sphere "
              + (f"r={ot['r']:.4f} m_A={ot['area_mass']:.5f}" if ot else "none"))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(13.0, 3.6))
    ax = axs[0]
    cols = fs.series_colors(4)
    for c, k in zip(cols, ["b230", "b240", "b340", "b600"]):
        v = res.get(k)
        if not v or "error" in v or not v["scan"]:
            continue
        tab = v["scan"][-1]
        ma = np.array([s["area_mass"] for s in tab])
        he = np.array([s["mean_exp"] for s in tab])
        ax.plot(ma, he * ma, "o-", ms=3, color=c, label=f"{k[1:]} M round spheres")
        if v["inrun"]["found"]:
            ax.axvline(v["inrun"]["area_mass"], color=c, ls="--", lw=0.8)
    ax.axhline(0, color="0.5", lw=0.6)
    ax.axvline(1.0, color="k", lw=0.8, ls=":")
    ax.set_xscale("log")
    ax.set_xlabel(r"area mass $\sqrt{A/16\pi}$ of a round sphere [$M_{\rm ADM}$]")
    ax.set_ylabel(r"mean expansion $\times$ area mass")
    ax.set_ylim(-1.5, 1.5)
    ax.legend(fontsize=7, loc="lower right")
    ax.set_title("start scan (dashed: in-run found surface; dotted: $M_{\\rm ADM}$)", fontsize=8)
    ax = axs[1]
    names = [k for k in ["a340", "b340", "c340", "d340", "e340", "f340", "b230", "b240", "b600"] if k in res and "error" not in res[k]]
    xs = np.arange(len(names))
    resid = [res[k]["summary"]["residual"] if res[k]["summary"] else np.nan for k in names]
    c16 = [res[k]["status"].get("rms_exp_x_mass", np.nan) for k in names]
    mA = [res[k]["status"]["area_mass"] for k in names]
    ax.bar(xs - 0.2, c16, 0.4, color=fs.PAL["blue"], label="col 16: rms exp. x area mass (last surface)")
    ax.bar(xs + 0.2, resid, 0.4, color=fs.PAL["orange"] if "orange" in fs.PAL else "C1", label="summary: sqrt(hrms) x mass (last found)")
    ax.axhline(0.05, color="k", lw=0.8, ls=":")
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{k}\n{'F' if res[k]['status']['found'] else 'n'}{res[k]['status']['reason']}\n{m:.4f}" for k, m in zip(names, mA)], fontsize=7)
    ax.set_ylabel("residual")
    ax.legend(fontsize=7)
    ax.set_title("case / found(F) reason / area mass of last surface", fontsize=8)
    ax = axs[2]
    lm = [(4, "b340"), (8, "d340"), (12, "e340"), (16, "f340")]
    lm = [(l, k) for l, k in lm if k in res and "error" not in res[k]]
    ls_ = [l for l, _ in lm]
    ax.plot(ls_, [res[k]["status"]["area_mass"] for _, k in lm], "o-", color=fs.PAL["blue"], label="area mass of last surface")
    ax.plot(ls_, [res[k]["status"].get("rms_exp_x_mass", np.nan) + 0.8 for _, k in lm], "s--", color=fs.PAL["red"], label="col 16 + 0.8")
    ax.axhline(1.0, color="k", lw=0.8, ls=":")
    ax.set_xlabel("finder lmax (ntheta = lmax + 1)")
    ax.set_ylabel(r"[$M_{\rm ADM}$]")
    ax.set_title("340 M: angular grid of the finder", fontsize=8)
    ax.legend(fontsize=7)
    res["_lmax_series"] = {str(l): res[k]["status"]["area_mass"] for l, k in lm}
    json.dump(res, open(os.path.join(a.out, "offline.json"), "w"), indent=1)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_offline.png"), dpi=150)
    print("wrote", os.path.join(a.out, "fig_offline.png"))


if __name__ == "__main__":
    main()
