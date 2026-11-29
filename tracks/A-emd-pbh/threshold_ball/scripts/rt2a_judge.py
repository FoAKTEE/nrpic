#!/usr/bin/env python3
"""RT2a judgement reader (threshold_ball JOURNAL entry 22; decisions 0051 item 4 and 0052 item 3).

For each member NAME=RUNDIR with a <base>.region.hst (core-v0.5 region norms: spheres s1 = 4.25, s2 = 13 and the
found horizon h0) and a <base>.horizon_status_0.txt:
  - the finder's searches and the persistent detection by the rule of entry 1 (analyse.searches, .persistence;
    m_AH of the data set d0.42 = 0.390);
  - every region row (rt2a_read.read_region: the SCOPE section-3 ratio over the whole exterior the run has, and its
    inner / middle / outer parts normalised by the exterior ||16 pi E||), and beside it the same exterior ||H|| and
    each part in units of the whole-box ||16 pi E|| at the same time and at t = 0 (decision 0052 item 3);
  - the x-line ratio outside the finder radius (entry 20, R2: r^2 dr weights, positive x to the face) at every line
    output, with the radius of the latest found search within 0.2 M;
  - the x-line parts x < 4.25 and 13-32 (ratio_split.split) at --t0 (R3).
Prints the rows the judgement needs; writes DIR/rt2a_judge.json and DIR/fig_rt2a_judge.{pdf,png}.

    rt2a_judge.py --out DIR [--t0 45.875] [--tcmp 46.0] [--mah 0.38996750000000013] A-F=RUNDIR B-F=RUNDIR
"""
import argparse
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyse as an  # noqa: E402
import ratio_split as rs  # noqa: E402
import rt2a_read as rr  # noqa: E402


def box_E(rd):
    """{t: whole-box ||16 pi E|| = E2 sqrt(V)} from region.hst (later rows win)."""
    f = sorted(glob.glob(os.path.join(rd, "*.region.hst")))[0]
    rows = {}
    for line in open(f):
        if line.startswith("#") or not line.strip():
            continue
        v = [float(x) for x in line.split()]
        rows[round(v[0], 9)] = v[7] * math.sqrt(v[2])
    return rows


def line_ratio_outside(rd, found):
    ft = np.array([q["t"] for q in found]) if found else np.zeros(0)
    fr = np.array([q["radius"] for q in found]) if found else np.zeros(0)
    out = []
    for f in sorted(glob.glob(os.path.join(rd, "tab", "ball.con.*.tab"))):
        g = f.replace(".con.", ".tmunu.")
        if not os.path.isfile(g):
            continue
        t, c = an.read_tab(f)
        _, m = an.read_tab(g)
        x = c["x1v"]
        o = np.argsort(x)
        x, H, E = x[o], c["con_H"][o], m["tmunu_E"][o]
        pos = x > 0
        x, H, E = x[pos], H[pos], E[pos]
        dx = np.gradient(x)
        rh = 0.0
        if len(ft):
            k = np.where((ft <= t + 1e-9) & (ft >= t - 0.2))[0]
            if len(k):
                rh = float(fr[k[-1]])
        s = x > rh
        w = x[s] ** 2 * dx[s]
        num = math.sqrt(np.nansum(w * H[s] ** 2))
        den = math.sqrt(np.nansum(w * (16 * math.pi * E[s]) ** 2))
        out.append(dict(t=t, ratio=num / den if den > 0 else float("nan"), r_h=rh))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("members", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--t0", type=float, default=45.875)
    ap.add_argument("--tcmp", type=float, default=46.0)
    ap.add_argument("--mah", type=float, default=0.38996750000000013)
    ap.add_argument("--tmin", type=float, default=40.0)
    ap.add_argument("--tmax", type=float, default=51.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rs.BANDS = [("x 0-4.25", 0.0, 4.25), ("x 4.25-13", 4.25, 13.0), ("x 13-face", 13.0, 1e9)]
    res = {}
    for m in a.members:
        name, rd = m.split("=", 1)
        srch = an.searches(rd)
        fi, iso = an.persistence(srch, a.mah)
        found = rr.read_found(rd)
        r = dict(run=rd, n_searches=int(len(srch)), n_found=int(srch[:, 1].sum()) if len(srch) else 0,
                 first_found_t=float(srch[srch[:, 1] > 0][0, 0]) if len(srch) and srch[:, 1].any() else None,
                 persistent_from_t=float(srch[fi, 0]) if fi is not None else None, isolated_before=iso,
                 last_search_t=float(srch[-1, 0]) if len(srch) else None)
        bE = box_E(rd)
        E0 = bE[min(bE)]
        r["box_E_t0"] = E0
        r["box_E_t0_time"] = min(bE)
        reg = rr.read_region(rd)
        rows = []
        for x in reg:
            if not (a.tmin - 1e-9 <= x["t"] <= a.tmax + 1e-9):
                continue
            Et = bE[round(x["t"], 9)]
            f_t = x["E_exterior_over_box"]           # exterior ||16 pi E|| / box ||16 pi E|| (same time)
            f_0 = f_t * Et / E0                      # exterior ||16 pi E|| / box ||16 pi E|| at t = 0
            y = dict(x)
            y["box_E"] = Et
            y["box_E_over_t0"] = Et / E0
            for part in ("total", "inner", "middle", "outer"):
                y[part + "_boxE_t"] = x[part] * f_t
                y[part + "_boxE_0"] = x[part] * f_0
            rows.append(y)
        r["region"] = rows
        det = None
        if r["persistent_from_t"] is not None:
            for y in rows:
                if y["t"] >= r["persistent_from_t"] - 1e-9 and y["horizon_radius"] > 0:
                    det = y
                    break
        r["detection_row"] = det
        firsth = next((y for y in rows if y["horizon_radius"] > 0), None)
        r["first_horizon_row"] = firsth
        r["cmp_row"] = next((y for y in rows if abs(y["t"] - a.tcmp) < 1e-6), None)
        lr = [q for q in line_ratio_outside(rd, found) if a.tmin - 1e-9 <= q["t"] <= a.tmax + 1e-9]
        r["line_outside_finder"] = lr
        tdet = r["persistent_from_t"]
        if tdet is not None and lr:
            r["line_at_detection"] = min(lr, key=lambda q: abs(q["t"] - tdet))
        sp = [q for q in rs.split(rd, 32.0) if abs(q["t"] - a.t0) <= 0.13]
        r["line_parts_t0"] = sp
        res[name] = r

        print("==", name, rd)
        print("  searches %d found %d first find %s persistent from %s (isolated before %d) last search %s"
              % (r["n_searches"], r["n_found"], r["first_found_t"], tdet, iso, r["last_search_t"]))
        print("  box ||16 pi E|| at t=%.3f: %.5g" % (r["box_E_t0_time"], E0))
        for y in rows:
            if y["horizon_radius"] > 0 or abs(y["t"] - a.t0) <= 0.26 or abs(y["t"] - a.tcmp) < 1e-6:
                print("  t=%7.3f %-15s r_h=%.3f | ext ratio %.4f inner %.4f mid %.4f outer %.4f | Eext/Ebox %.4f "
                      "Ebox/Ebox0 %.3f | /Ebox(t): tot %.5f in %.5f out %.5f | /Ebox(0): tot %.5f in %.5f out %.5f"
                      % (y["t"], y["exterior"], y["horizon_radius"], y["total"], y["inner"], y["middle"], y["outer"],
                         y["E_exterior_over_box"], y["box_E_over_t0"], y["total_boxE_t"], y["inner_boxE_t"],
                         y["outer_boxE_t"], y["total_boxE_0"], y["inner_boxE_0"], y["outer_boxE_0"]))
        if det:
            print("  DETECTION ROW t=%.3f: ext ratio %.4f" % (det["t"], det["total"]))
        if "line_at_detection" in r:
            print("  line ratio outside finder at %.3f (r_h %.3f): %.4f" % (
                r["line_at_detection"]["t"], r["line_at_detection"]["r_h"], r["line_at_detection"]["ratio"]))
        for q in sp:
            print("  line parts t=%.3f total %.4f x<4.25 %.4f 13-32 %.4f" % (q["t"], q["total"], q["x 0-4.25"],
                                                                         q["x 13-face"]))
    json.dump(dict(t0=a.t0, tcmp=a.tcmp, mah=a.mah, members=res), open(os.path.join(a.out, "rt2a_judge.json"), "w"),
              indent=1, default=float)

    sys.path.insert(0, os.path.join(HERE, "..", "..", "note", "scripts"))
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.7))
    fig.subplots_adjust(left=0.07, right=0.995, bottom=0.17, top=0.87, wspace=0.32)
    lss = ["--", "-", ":"]
    for k, (name, r) in enumerate(res.items()):
        ls = lss[k % 3]
        rows = r["region"]
        t = np.array([y["t"] for y in rows])
        hh = np.array([y["horizon_radius"] > 0 for y in rows])
        for part, col in (("total", "k"), ("inner", fs.PAL["red"]), ("outer", fs.PAL["blue"])):
            ax[0].plot(t, [y[part] for y in rows], color=col, ls=ls, lw=1.0, label="%s %s" % (name, part))
            ax[1].plot(t, [y[part + "_boxE_t"] for y in rows], color=col, ls=ls, lw=1.0,
                       label="%s %s" % (name, part))
        ax[0].plot(t[hh], [y["total"] for y, h in zip(rows, hh) if h], "s", mfc="none", color="k", ms=4)
        ax[1].plot(t, [y["total_boxE_0"] for y in rows], color=fs.PAL["green"], ls=ls, lw=1.0,
                   label="%s total / box E(t=0)" % name)
        ax[2].plot(t, [y["E_exterior_over_box"] for y in rows], color="k", ls=ls, lw=1.0,
                   label="%s ext E / box E" % name)
        ax[2].plot(t, [y["box_E_over_t0"] / 100.0 for y in rows], color=fs.PAL["orange"], ls=ls, lw=1.0,
                   label="%s box E(t)/E(0) / 100" % name)
        lo = r["line_outside_finder"]
        ax[0].plot([q["t"] for q in lo], [q["ratio"] for q in lo], color="0.5", ls=ls, lw=0.8,
                   label="%s x line outside finder" % name)
        for axx in ax:
            if r["persistent_from_t"] is not None:
                axx.axvline(r["persistent_from_t"], color="0.4", lw=0.7, ls=ls)
    for axx in ax:
        axx.set_yscale("log")
        axx.set_xlabel(r"$t/M$")
        axx.set_xlim(a.tmin, a.tmax)
    for axx in ax[:2]:
        axx.axhline(0.1, color="0.6", lw=0.8, ls="--")
    ax[0].set_title("(a) as written: over the exterior", fontsize=7.5)
    ax[1].set_title(r"(b) in units of box $\|16\pi E\|$", fontsize=7.5)
    ax[2].set_title("(c) the denominators", fontsize=7.5)
    ax[0].set_ylabel(r"$\|H\|/\|16\pi E\|$")
    ax[0].legend(fontsize=4.5, loc="upper left")
    ax[1].legend(fontsize=4.5, loc="upper left")
    ax[2].legend(fontsize=4.5, loc="lower left")
    fs.save(fig, os.path.join(a.out, "fig_rt2a_judge"))


if __name__ == "__main__":
    main()
