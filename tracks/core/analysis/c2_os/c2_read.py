#!/usr/bin/env python3
"""Reader of the C2 jobs on the Oppenheimer-Snyder collapse.

Job 1: queue entry q0114, list c2_os.list of run core-20261128-184444-353f6cf, card run
core-20261129-041101-63301bc (lines n16, n26, n41, l7, eta1); prediction C2-OS in
tracks/core/JOURNAL.md, entry of 2026-11-28T18:47Z.
Job 2: queue entry q0122, list c2_os2.list of run core-20261129-085244-b19a692, card run
core-20261129-104950-05a1a89 (lines n33, l9, l9eta1); prediction C2-OS2 in
tracks/core/JOURNAL.md, entry of 2026-11-29T09:00Z.
Job 3: queue entry q0131, list c2_os3.list of run core-20261201-124749-e2d212e, card run
core-20261201-134102-a16646b (lines n41eta1, h7); prediction C2-OS3 in
tracks/core/JOURNAL.md, entry of 2026-12-01T12:41Z.

For each line directory it reads os.horizon_summary_0.txt (columns 1:iter 2:time 3:mass
...; M_ADM = 1) and takes
  t_first   time of the first found horizon,
  m_first   its mass,
  m_last    mass of the last found horizon at t <= 25,
  m_med     median of the found masses over 18 <= t <= 25 (less sensitive to the
            scatter of single searches, about 1e-4),
  s         slope d(M_AH/M)/dt of a straight-line fit over 18 <= t <= 25,
and from athena.log of the line: the wall time on the card ("cpu time used"), the largest
number of mesh blocks, and the exit status line. Line names are unique over the jobs, so
several --run directories are read together.

Judgements of job 1 (C2a-C2c, as predicted in C2-OS) are kept; with job 2 present the
reader also judges C2a'-C2d' of C2-OS2:
  C2a'  |m_med(n26)-m_med(n33)| > |m_med(n33)-m_med(n41)| and
        t_first(n41) <= t_first(n33) <= t_first(n26)
  C2b'  |m_med(l9)-m_med(n26)| < |m_med(l7)-m_med(n26)|
  C2c'  r = |s(l9eta1)|/|s(eta1)|: r <= 0.5 resolution effect, r >= 0.8 gauge, else open
  C2d'  the three lines exit 0, find a horizon before 25 M, the job uses <= 0.8
        card-hours, each l9 line <= 0.35, the largest block count of l9 lines < 1000.
and with job 3 present C2e-C2g of C2-OS3:
  C2e   r_N = |s(n41eta1)|/|s(eta1)|: r_N <= 0.6 particles, r_N >= 0.85 not particles,
        else no conclusion
  C2f   |m_med(h7)-m_med(n26)| <= 4.9e-5 and s(h7) within 30 per cent of s(n26)
  C2g   both lines exit 0 and find a horizon before 25 M; h7 at most 700 blocks and
        0.30 card-hours; the job at most 0.40.
Writes summary.json and fig_c2_os.png/pdf.
Usage: c2_read.py --run <card run directory> [<card run directory> ...] --out <directory>
"""
import argparse
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))

LINES = ("n16", "n26", "n33", "n41", "l7", "l9", "eta1", "l9eta1", "n41eta1", "h7")
T0, T1 = 18.0, 25.0


def read_summary(path):
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            v = line.split()
            try:
                t, m = float(v[1]), float(v[2])
            except (ValueError, IndexError):
                continue
            rows.append((t, m))
    a = np.array(rows) if rows else np.zeros((0, 2))
    return a[np.isfinite(a[:, 1])] if len(a) else a, a


def read_log(path):
    """Wall time on the card, largest block count, exit status of athena.log."""
    out = {"wall_s": None, "max_blocks": None, "exit": None, "refused_blocks": None}
    if not os.path.exists(path):
        return out
    nb = []
    with open(path, errors="replace") as f:
        for line in f:
            m = re.search(r"(Total|Current) number of MeshBlocks = (\d+)", line)
            if m:
                nb.append(int(m.group(2)))
            m = re.search(r"on new tree = (\d+)", line)
            if m:
                out["refused_blocks"] = int(m.group(1))
            m = re.search(r"cpu time used\s*=\s*([0-9.eE+-]+)", line)
            if m:
                out["wall_s"] = float(m.group(1))
            m = re.search(r"# exit=(-?\d+)", line)
            if m:
                out["exit"] = int(m.group(1))
    out["max_blocks"] = max(nb) if nb else None
    return out


def stats(found):
    if len(found) == 0:
        return None
    t, m = found[:, 0], found[:, 1]
    sel = (t >= T0) & (t <= T1 + 1e-9)
    last = found[t <= T1 + 1e-9]
    s = None
    if sel.sum() >= 3:
        s = float(np.polyfit(t[sel], m[sel], 1)[0])
    return {"t_first": float(t[0]), "m_first": float(m[0]),
            "m_last": float(last[-1, 1]) if len(last) else None,
            "t_last": float(last[-1, 0]) if len(last) else None,
            "m_med": float(np.median(m[sel])) if sel.any() else None,
            "slope": s, "n_fit": int(sel.sum()),
            "n_found": int(len(found))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, curves, logs, where = {}, {}, {}, {}
    for run in a.run:
        for ln in LINES:
            p = os.path.join(run, ln, "os.horizon_summary_0.txt")
            if not os.path.isdir(os.path.join(run, ln)):
                continue
            where[ln] = run
            logs[ln] = read_log(os.path.join(run, ln, "athena.log"))
            if not os.path.exists(p):
                res[ln] = None
                continue
            found, _ = read_summary(p)
            res[ln] = stats(found)
            curves[ln] = found
    out = {"run": a.run, "where": where, "lines": res, "logs": logs, "judge": {}}

    def g(ln, k):
        return None if res.get(ln) is None else res[ln].get(k)

    # Job 1 judgements (C2-OS)
    for k in ("m_last", "t_first", "m_med"):
        x16, x26, x41 = g("n16", k), g("n26", k), g("n41", k)
        if None not in (x16, x26, x41):
            d1, d2 = abs(x16 - x26), abs(x26 - x41)
            out["judge"][f"C2a_{k}"] = {"d_n16_n26": d1, "d_n26_n41": d2, "holds": d2 < d1}
    for k in ("m_last", "m_med"):
        x7, x26 = g("l7", k), g("n26", k)
        if None not in (x7, x26):
            out["judge"][f"C2b_{k}"] = {"err_l7": abs(x7 - 1.0), "err_n26": abs(x26 - 1.0),
                                       "holds": abs(x7 - 1.0) > 2.0*abs(x26 - 1.0)}
        xe = g("eta1", k)
        if None not in (xe, x7, x26):
            out["judge"][f"C2c_{k}"] = {"d_gauge": abs(xe - x26), "d_mesh": abs(x7 - x26),
                                       "holds": abs(xe - x26) <= abs(x7 - x26)}

    # Job 2 judgements (C2-OS2)
    J = out["judge"]
    m26, m33, m41 = g("n26", "m_med"), g("n33", "m_med"), g("n41", "m_med")
    if None not in (m26, m33, m41):
        t26, t33, t41 = g("n26", "t_first"), g("n33", "t_first"), g("n41", "t_first")
        d1, d2 = abs(m26 - m33), abs(m33 - m41)
        inside = (t41 - 1e-9) <= t33 <= (t26 + 1e-9)
        J["C2a'"] = {"d_n26_n33": d1, "d_n33_n41": d2, "contracts": d2 < d1,
                     "t_first_n41": t41, "t_first_n33": t33, "t_first_n26": t26,
                     "t_inside": bool(inside), "holds": bool(d2 < d1 and inside)}
    m7, m9 = g("l7", "m_med"), g("l9", "m_med")
    if None not in (m7, m9, m26):
        J["C2b'"] = {"d_l9_n26": abs(m9 - m26), "d_l7_n26": abs(m7 - m26),
                     "holds": abs(m9 - m26) < abs(m7 - m26)}
    se, s9e = g("eta1", "slope"), g("l9eta1", "slope")
    if None not in (se, s9e):
        r = abs(s9e)/abs(se)
        J["C2c'"] = {"s_eta1": se, "s_l9eta1": s9e, "s_n26": g("n26", "slope"),
                     "s_l9": g("l9", "slope"), "ratio": r,
                     "verdict": "resolution" if r <= 0.5 else ("gauge" if r >= 0.8
                                                               else "open")}
    job2 = [ln for ln in ("n33", "l9", "l9eta1") if ln in where]
    if len(job2) == 3:
        ch = {ln: (logs[ln]["wall_s"] or 0.0)/3600.0 for ln in job2}
        found_ok = {ln: (res.get(ln) is not None and g(ln, "t_first") is not None
                         and g(ln, "t_first") < T1) for ln in job2}
        exit_ok = {ln: logs[ln]["exit"] == 0 for ln in job2}
        nb9 = max(logs[ln]["max_blocks"] or 0 for ln in ("l9", "l9eta1"))
        tot = sum(ch.values())
        J["C2d'"] = {"card_hours": ch, "card_hours_total": tot, "exit_ok": exit_ok,
                     "found_before_25": found_ok, "max_blocks_l9": nb9,
                     "holds": bool(all(exit_ok.values()) and all(found_ok.values())
                                   and tot <= 0.8 and ch["l9"] <= 0.35
                                   and ch["l9eta1"] <= 0.35 and nb9 < 1000)}
    # Job 3 judgements (C2-OS3)
    job3 = [ln for ln in ("n41eta1", "h7") if ln in where]
    s41e = g("n41eta1", "slope")
    if None not in (se, s41e):
        rN = abs(s41e)/abs(se)
        J["C2e"] = {"s_eta1": se, "s_n41eta1": s41e, "s_n26": g("n26", "slope"),
                    "s_n41": g("n41", "slope"), "ratio": rN,
                    "verdict": "particles" if rN <= 0.6 else ("not particles" if rN >= 0.85
                                                              else "no conclusion")}
    mh7, sh7, s26 = g("h7", "m_med"), g("h7", "slope"), g("n26", "slope")
    if None not in (mh7, sh7, m26, s26):
        J["C2f"] = {"d_h7_n26": abs(mh7 - m26), "s_h7": sh7, "s_n26": s26,
                    "holds": bool(abs(mh7 - m26) <= 4.9e-5
                                  and abs(sh7 - s26) <= 0.3*abs(s26))}
    elif "h7" in where:
        J["C2f"] = {"verdict": "not judged: h7 has no horizon record over 18-25 M",
                    "h7_exit": logs["h7"]["exit"], "h7_max_blocks": logs["h7"]["max_blocks"]}
    if len(job3) == 2:
        ch = {ln: (logs[ln]["wall_s"] or 0.0)/3600.0 for ln in job3}
        found_ok = {ln: (res.get(ln) is not None and g(ln, "t_first") is not None
                         and g(ln, "t_first") < T1) for ln in job3}
        exit_ok = {ln: logs[ln]["exit"] == 0 for ln in job3}
        nbh7 = max(logs["h7"]["max_blocks"] or 0, logs["h7"]["refused_blocks"] or 0)
        tot = sum(ch.values())
        J["C2g"] = {"card_hours": ch, "card_hours_total": tot, "exit_ok": exit_ok,
                    "found_before_25": found_ok, "max_blocks_h7": nbh7,
                    "h7_refused_blocks": logs["h7"]["refused_blocks"],
                    "holds": bool(all(exit_ok.values()) and all(found_ok.values())
                                  and tot <= 0.40 and ch["h7"] <= 0.30 and nbh7 <= 700)}
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(out, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(16.0, 4.4))
    cols = dict(zip(LINES, figstyle.series_colors(len(LINES))))
    for ln in LINES:
        if ln not in curves or len(curves[ln]) == 0:
            continue
        t, m = curves[ln][:, 0], curves[ln][:, 1]
        ls = "--" if "eta1" in ln else "-"
        axs[0].plot(t, m - 1.0, ".", ls=ls, color=cols[ln], ms=2.5, lw=0.8, label=ln)
        sel = (t >= T0) & (t <= T1 + 1e-9)
        axs[1].plot(t[sel], m[sel] - 1.0, ".", color=cols[ln], ms=3)
        s = g(ln, "slope")
        if s is not None:
            c0 = np.polyfit(t[sel], m[sel], 1)
            tt = np.array([T0, T1])
            axs[1].plot(tt, np.polyval(c0, tt) - 1.0, ls=ls, color=cols[ln], lw=1.0,
                        label=f"{ln}: s={s:+.1e}/M")
    for ax in axs[:2]:
        ax.axhline(0.0, color="0.6", lw=0.8, ls=":")
        ax.set_xlabel(r"$t/M$")
    axs[0].set_ylabel(r"$M_{\rm AH}/M - 1$")
    axs[0].set_title("(a) horizon mass, all lines", fontsize=10)
    axs[1].set_title(r"(b) fits over $18\leq t/M\leq 25$", fontsize=10)
    axs[1].set_ylim(-8e-3, 1.5e-3)
    axs[0].legend(fontsize=7, ncol=2)
    axs[1].legend(fontsize=6.5, loc="lower left")
    # (c) median masses against particle number and mesh
    npart = {"n16": 2176, "n26": 9328, "n33": 18853, "n41": 36137,
             "n41eta1": 36137}  # make_nlat*.log
    for ln, nn in npart.items():
        if g(ln, "m_med") is not None:
            axs[2].plot(nn, abs(g(ln, "m_med") - 1.0) + 1e-7, "o", color=cols[ln],
                        label=f"{ln} (mesh l8)")
    for ln, mk in (("l7", "s"), ("l9", "D"), ("h7", "^")):
        if g(ln, "m_med") is not None:
            axs[2].plot(9328, abs(g(ln, "m_med") - 1.0) + 1e-7, mk, mfc="none",
                        color=cols[ln], ms=8, label=f"{ln} (N = 9328)")
    axs[2].set_xscale("log")
    axs[2].set_yscale("log")
    axs[2].set_xlabel("particles")
    axs[2].set_ylabel(r"$|{\rm median}\,M_{\rm AH}/M - 1|$ over 18-25 M")
    axs[2].set_title("(c) median mass error", fontsize=10)
    axs[2].legend(fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_c2_os"))
    print(json.dumps(out["lines"], indent=1))
    print(json.dumps(out["judge"], indent=1))


if __name__ == "__main__":
    main()
