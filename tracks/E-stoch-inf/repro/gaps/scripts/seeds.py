#!/usr/bin/env python3
"""Gap G-C (JOURNAL entry 1): seed scatter of the early USR one-point widths at 64^3 (|n| <= 16).

Reads dumps 0-9 of every seed run (the audit check's U0-U2, E-20261201-152621-a6d5ea6, and this
package's U3.., runs given with --runs) with the audit check's reader (tensor/audit_check/amp_rows.py:
Dump, contrast, half68 = (P84.13 - P15.87)/2, con_record, efolds_at; unchanged), and compares the
68 per cent half-widths of delta phi/phi_b near N = 2.07 and delta K/K_b near N = 1.81 with P1's pixel
readings (bands.json of run E-20261201-152248-5502b82) divided by (2 pi)^(3/4).
Writes seeds.json and fig_seeds.{png,pdf}.

Usage: seeds.py --out DIR --runs RUNID [RUNID ...]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AC = os.path.join(HERE, "..", "..", "..", "tensor", "audit_check")
sys.path.insert(0, HERE)
sys.path.insert(0, AC)
from amp_rows import Dump, con_record, efolds_at, half68, contrast  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
FAC = (2.0 * np.pi) ** 0.75          # 3.9685778...
SEEDS0 = "E-20261201-152621-a6d5ea6"  # U0 (USF256's seed), U1, U2
BANDS = "E-20261201-152248-5502b82"   # P1 pixel readings (audit check)


def read_case(d):
    rec = con_record(os.path.join(d, "usr.sf.con.hst"))
    out = []
    for p in sorted(glob.glob(os.path.join(d, "usr.sf.000??.dump"))):
        i = int(p.split(".")[-2])
        if i > 9:
            continue
        dd = Dump(p)
        out.append({"i": i, "t": dd.time, "N": efolds_at(rec, dd.time),
                    "dphi68": half68(contrast(dd.read("phi"))),
                    "dK68": half68(contrast(dd.read("K"))),
                    "dPi68": half68(contrast(dd.read("Pi")))})
    return out


def p1_at(reads, n):
    """P1 pixel reading nearest to e-fold n (reads: list of (N, half-width))."""
    r = min(reads, key=lambda x: abs(x[0] - n))
    return r[0], r[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--runs", nargs="+", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cases = {}
    for rid in [SEEDS0] + a.runs:
        for d in sorted(glob.glob(os.path.join(SCR, rid, "U*"))):
            if not os.path.isdir(d):
                continue
            seed = None
            ath = os.path.join(d, "athena.out")
            cases[os.path.basename(d)] = {"run": rid, "rows": read_case(d), "seed_file": ath}
            print(os.path.basename(d), rid, len(cases[os.path.basename(d)]["rows"]), "dumps",
                  flush=True)
    full = {c: v for c, v in cases.items() if len(v["rows"]) == 10}
    print("complete cases:", sorted(full))
    b = json.load(open(os.path.join(SCR, BANDS, "bands.json")))
    p1 = {"dphi": [(r["N"], r["half_width"]) for r in b["USR dphi/phi_b"]["reads"]],
          "dK": [(r["N"], r["half_width"]) for r in b["USR dK/K_b"]["reads"]]}
    res = {"factor": FAC, "cases": cases, "p1_pixel": p1, "stats": {}}
    # rows of the audit (dump index -> nominal N): dphi at dumps 7, 8, 9 (N 1.81, 2.07, 2.31),
    # dK at dumps 6, 7 (N 1.55, 1.81)
    for key, dumps, pk in (("dphi68", (7, 8, 9), "dphi"), ("dK68", (6, 7), "dK")):
        for i in dumps:
            v = np.array([full[c]["rows"][i]["dphi68" if key == "dphi68" else "dK68"]
                          for c in sorted(full)])
            nN = float(np.mean([full[c]["rows"][i]["N"] for c in full]))
            nP, wP = p1_at(p1[pk], nN)
            target = wP / FAC
            m, s = float(v.mean()), float(v.std(ddof=1))
            res["stats"][f"{key}_d{i}"] = dict(
                N=nN, n=int(v.size), mean=m, std=s, rel_std=s / m, min=float(v.min()),
                max=float(v.max()), median=float(np.median(v)), p1_N=nP, p1_pixel=wP,
                p1_over_fac=target, z=(target - m) / s, below=int((v < target).sum()),
                frac_below=float((v < target).mean()),
                U0=float(full["U0"]["rows"][i][key]) if "U0" in full else None,
                rank_U0=int((v < full["U0"]["rows"][i][key]).sum()) + 1 if "U0" in full else None)
            print(key, i, json.dumps(res["stats"][f"{key}_d{i}"]))
    # ratio dphi/dK at dump 7 (C3) and the time of the dK maximum over dumps 3-9 (C4)
    ratio = np.array([full[c]["rows"][7]["dphi68"] / full[c]["rows"][7]["dK68"] for c in sorted(full)])
    v7 = np.array([full[c]["rows"][7]["dphi68"] for c in sorted(full)])
    k7 = np.array([full[c]["rows"][7]["dK68"] for c in sorted(full)])
    res["stats"]["ratio_dphi_dK_d7"] = dict(mean=float(ratio.mean()), rel_std=float(ratio.std(ddof=1) / ratio.mean()),
                                            rel_std_dphi=float(v7.std(ddof=1) / v7.mean()),
                                            rel_std_dK=float(k7.std(ddof=1) / k7.mean()))
    peaks = {}
    for c in sorted(full):
        rows = full[c]["rows"]
        j = int(np.argmax([r["dK68"] for r in rows]))
        peaks[c] = rows[j]["N"]
    res["stats"]["dK_peak_N"] = peaks
    res["stats"]["dK_peak_N_set"] = sorted(set(round(x, 3) for x in peaks.values()))
    print("ratio", res["stats"]["ratio_dphi_dK_d7"])
    print("dK peak N:", res["stats"]["dK_peak_N_set"])
    with open(os.path.join(a.out, "seeds.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    figure(res, full, os.path.join(a.out, "fig_seeds"))


def figure(res, full, path):
    import matplotlib
    matplotlib.use("Agg")
    import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig = plt.figure(figsize=(7.2, 5.6))
    ax = [fig.add_axes([0.09, 0.56, 0.38, 0.40]), fig.add_axes([0.60, 0.56, 0.38, 0.40]),
          fig.add_axes([0.09, 0.08, 0.38, 0.36]), fig.add_axes([0.60, 0.08, 0.38, 0.36])]
    for a_, key, pk, lab in ((ax[0], "dphi68", "dphi", r"$\delta\phi/\phi_b$"),
                             (ax[1], "dK68", "dK", r"$\delta K/K_b$")):
        for c in sorted(full):
            r = full[c]["rows"]
            col = PAL["blue"] if c == "U0" else "0.6"
            a_.plot([o["N"] for o in r], [o[key] for o in r], "-", color=col,
                    lw=1.4 if c == "U0" else 0.7, zorder=3 if c == "U0" else 2)
        allv = np.array([[o[key] for o in full[c]["rows"]] for c in sorted(full)])
        NN = np.array([o["N"] for o in full["U0"]["rows"]])
        a_.plot(NN, allv.mean(0), "-", color=PAL["red"], lw=1.4, label="mean of seeds")
        a_.fill_between(NN, allv.mean(0) - allv.std(0, ddof=1), allv.mean(0) + allv.std(0, ddof=1),
                        color=PAL["red"], alpha=0.15, lw=0)
        p = np.array(res["p1_pixel"][pk])
        a_.plot(p[:, 0], p[:, 1] / res["factor"], "s", color=PAL["yellow"], ms=5,
                label=r"P1 (pixel) / $(2\pi)^{3/4}$")
        a_.set_xlabel(r"$\langle\mathcal{N}\rangle$")
        a_.set_ylabel(lab + " (68% half-width)")
        a_.set_xlim(0.9, 2.4)
        a_.set_ylim(0, None)
        a_.legend(loc="lower right", fontsize=7)
    for a_, key in ((ax[2], "dphi68_d8"), (ax[3], "dK68_d7")):
        st = res["stats"][key]
        k = "dphi68" if key.startswith("dphi") else "dK68"
        i = 8 if key.startswith("dphi") else 7
        v = np.sort([full[c]["rows"][i][k] for c in full])
        a_.plot(v, np.arange(1, v.size + 1) / v.size, "o-", color="0.3", ms=3, lw=0.8,
                label=f"{v.size} seeds, N = {st['N']:.2f}")
        a_.axvline(st["p1_over_fac"], color=PAL["yellow"], lw=1.5,
                   label=r"P1 / $(2\pi)^{3/4}$")
        a_.axvline(st["mean"], color=PAL["red"], lw=1.0, ls="--", label="mean")
        if st.get("U0"):
            a_.axvline(st["U0"], color=PAL["blue"], lw=1.0, ls=":", label="U0 = USF256's seed")
        a_.set_xlabel(("delta phi" if k == "dphi68" else "delta K") + " 68% half-width")
        a_.set_ylabel("fraction of seeds below")
        a_.legend(loc="lower right", fontsize=7)
    fig.savefig(path + ".png", dpi=150)
    fig.savefig(path + ".pdf")


if __name__ == "__main__":
    main()
