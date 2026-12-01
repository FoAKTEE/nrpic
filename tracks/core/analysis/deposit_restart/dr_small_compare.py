#!/usr/bin/env python3
"""Reads the runs of dr_small.sh (package deposit-restart) and judges predictions R1,
R2, M1, M2, G1 of JOURNAL-deposit-restart.md: summary.json and fig_small.png/pdf.

    dr_small_compare.py --run <dr_small.sh output directory> [--run2 <second directory>]
                        --out <directory>

--run2: a second directory of dr_small.sh whose groups (M2, ...) replace those of --run.
Figure. Left: |E_max(B) - E_max(A)| / E_max(A) per cycle for the four restart pairs (B
continued from A's restart file of t = 2); a zero is drawn at 1e-18. Middle: the
largest energy density of the adaptive pairs, straight and continued. Right: int_E of
the three runs of M1 (one particle of u_x = 1e200).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))


def rows(path):
    out = {}
    if not os.path.exists(path):
        return out
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            out[int(line.split()[1])] = line
    return out


def col(line, c):
    return float(line.split()[c - 1])


def find(dirs, rel):
    for d in dirs:
        p = os.path.join(d, rel)
        if os.path.exists(p):
            return p
    return os.path.join(dirs[0], rel)


def grep(path, words):
    out = []
    if os.path.exists(path):
        with open(path, errors="replace") as f:
            for line in f:
                if any(w in line for w in words):
                    out.append(line.strip()[:400])
    return out


def exit_status(dirs, name):
    """exit status printed by dr_small.sh into run.log ("<name> exit N")."""
    for d in dirs:
        p = os.path.join(d, "run.log")
        for line in grep(p, [name + " exit"]):
            return int(line.split("exit")[1].split()[0])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--run2")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dirs = ([a.run2] if a.run2 else []) + [a.run]
    os.makedirs(a.out, exist_ok=True)
    res = {"R": {}}

    # ---- R: restart pairs
    series = {}
    for arm in ("old_adp", "new_adp", "old_fix", "new_fix"):
        A = rows(find(dirs, "R/%s/A/dar.nrpic.hst" % arm))
        B = rows(find(dirs, "R/%s/B/dar.nrpic.hst" % arm))
        cyc = sorted(c for c in B if c in A)
        rec = {"rows_A": len(A), "rows_B": len(B), "cycles": [min(cyc), max(cyc)] if cyc
               else None}
        rec["rows_differing"] = [c for c in cyc if A[c] != B[c]]
        rec["n_differing"] = len(rec["rows_differing"])
        rel = {}
        for name, c in (("int_E", 9), ("E_max", 31), ("sum_mW", 5)):
            rel[name] = [abs(col(B[k], c) - col(A[k], c))/max(abs(col(A[k], c)), 1e-300)
                         for k in cyc]
        rec["max_rel"] = {k: (max(v) if v else None) for k, v in rel.items()}
        rec["first_row_rel_E_max"] = rel["E_max"][0] if cyc else None
        res["R"][arm] = rec
        series[arm] = (cyc, rel["E_max"], sorted(A), [col(A[k], 31) for k in sorted(A)],
                       [col(B[k], 31) for k in cyc])
    # the straight runs of the two builds
    for mode in ("adp", "fix"):
        Ao = rows(find(dirs, "R/old_%s/A/dar.nrpic.hst" % mode))
        An = rows(find(dirs, "R/new_%s/A/dar.nrpic.hst" % mode))
        res["R"]["A_new_equals_A_old_" + mode] = (Ao == An and len(Ao) > 0)
    # the block in the restart files
    for arm in ("old_adp", "new_adp", "new_fix"):
        p = find(dirs, "R/%s/A/rst/dar.00001.rst.prt" % arm)
        if os.path.exists(p):
            with open(p, "rb") as f:
                d = f.read()
            res["R"][arm]["prt_bytes"] = len(d)
            res["R"][arm]["prt_has_NRPDEP01"] = (d.find(b"NRPDEP01") >= 0)

    # ---- M1: one particle without a finite Lorentz factor
    nb = rows(find(dirs, "M1/new_bad/dep.nrpic.hst"))
    ob = rows(find(dirs, "M1/old_bad/dep.nrpic.hst"))
    od = rows(find(dirs, "M1/old_drop/dep.nrpic.hst"))
    m1 = {"rows": [len(nb), len(ob), len(od)]}
    diffcols = set()
    for k in sorted(nb):
        if k in od:
            x, y = nb[k].split(), od[k].split()
            diffcols |= {i + 1 for i in range(len(x)) if x[i] != y[i]}
    m1["columns_differing_new_bad_vs_old_drop"] = sorted(diffcols)
    if nb:
        last = nb[max(nb)].split()
        m1["new_bad_np_nexc_mexc"] = [int(last[2]), int(last[16]), float(last[17])]
        m1["new_bad_int_E_finite"] = all(math.isfinite(col(v, 9)) for v in nb.values())
    if ob:
        m1["old_bad_int_E_nonfinite_rows"] = sum(
            1 for v in ob.values() if not math.isfinite(col(v, 9)))
    m1["log_new_bad"] = grep(find(dirs, "M1/new_bad/athena.log"), ["finite Lorentz"])
    p = find(dirs, "M1/new_bad/dep.badmetric.txt")
    m1["badmetric_txt"] = open(p).read().splitlines() if os.path.exists(p) else None
    m1["old_bad_has_badmetric_txt"] = os.path.exists(
        find(dirs, "M1/old_bad/dep.badmetric.txt"))
    res["M1"] = m1

    # ---- M2: the bound; G1: guard on the sources
    for grp, names in (("M2", ("bound2", "default")), ("G1", ("new", "old"))):
        res[grp] = {}
        for nm in names:
            d = "%s/%s" % (grp, nm)
            rec = {"exit": exit_status(dirs, d)}
            rec["guard"] = grep(find(dirs, d + "/rso.guard.txt"),
                                ["the run stops", "reason:", "first such cell", "non-finite",
                                 "of the excised", "particles:", "sources there"])
            rec["log"] = grep(find(dirs, d + "/athena.log"), ["finite Lorentz"])[:3]
            h = rows(find(dirs, d + "/rso.nrpic.hst"))
            if h:
                last = h[max(h)].split()
                rec["last_row_cycle_np_nexc"] = [int(last[1]), int(last[2]), int(last[16])]
            res[grp][nm] = rec

    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(res, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    PAL = figstyle.PAL
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.6))
    sty = {"old_adp": (PAL["red"], "-", "core-v0.9, adaptive cap"),
           "new_adp": (PAL["blue"], "-", "new build, adaptive cap"),
           "old_fix": (PAL["red"], ":", "core-v0.9, fixed cap"),
           "new_fix": (PAL["blue"], ":", "new build, fixed cap")}
    ax = axs[0]
    for arm, (c, ls, lab) in sty.items():
        cyc, rel = series[arm][0], series[arm][1]
        if cyc:
            ax.semilogy(cyc, np.maximum(rel, 1e-18), ls, color=c, marker="o", ms=2.5,
                        label=lab)
    ax.axhline(1e-14, color="0.6", lw=0.8, ls="--")
    ax.set_xlabel("cycle")
    ax.set_ylabel(r"$|E_{\max}^{\rm cont} - E_{\max}^{\rm straight}|/E_{\max}$")
    ax.set_ylim(3e-19, 10.0)
    ax.legend(fontsize=7, loc="center right")
    ax = axs[1]
    for arm, c in (("old_adp", PAL["red"]), ("new_adp", PAL["blue"])):
        cyc, _, ca, ea, eb = series[arm]
        if ca:
            ax.plot(ca, ea, "-", color=c, lw=1.0, label=sty[arm][2] + ", straight")
            ax.plot(cyc, eb, "o", color=c, ms=3, mfc="none",
                    label=sty[arm][2] + ", continued")
    ax.axvline(20, color="0.6", lw=0.8, ls="--")
    ax.set_xlabel("cycle")
    ax.set_ylabel(r"largest energy density $E_{\max}$")
    ax.legend(fontsize=7)
    ax = axs[2]
    for h, c, ls, lab in ((od, PAL["blue"], "-", "core-v0.9, particle left out"),
                          (nb, PAL["red"], "--", "new build, particle with $u_x = 10^{200}$"),
                          (ob, PAL["orange"], ":", "core-v0.9, the same file")):
        ks = sorted(h)
        y = np.array([col(h[k], 9) for k in ks])
        fin = np.isfinite(y)
        if fin.any():
            ax.plot(np.array(ks)[fin], y[fin], ls, color=c, label=lab)
        else:
            ax.plot([], [], ls, color=c, label=lab + " (not finite in %d rows)" % len(ks))
    ax.set_xlabel("cycle")
    ax.set_ylabel(r"$\int E \sqrt{\gamma}\, dV$")
    ax.legend(fontsize=7)
    fig.subplots_adjust(left=0.07, right=0.985, bottom=0.14, top=0.96, wspace=0.3)
    figstyle.save(fig, os.path.join(a.out, "fig_small"))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
