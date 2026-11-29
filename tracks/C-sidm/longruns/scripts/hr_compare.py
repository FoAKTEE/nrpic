#!/usr/bin/env python3
"""Judge the heat reruns on core-v0.8 against the core-v0.6 runs (predictions HR.1-HR.3,
tracks/C-sidm/JOURNAL.md entry 2026-11-28T01:59Z).

    python3 hr_compare.py --out DIR --old OLD_SERIES --new NEW_SERIES \
        --pair OLD_CARD:NEW_CARD:NEW_REDUCTION [--pair ...]

OLD_SERIES, NEW_SERIES: run ids (or directories) holding heat_series.json (heat_series.py).
Each --pair names a v0.6 card run, the v0.8 card run of the same list, and the reduction run of
the v0.8 card run (run_mode.py reduce --out). Per case directory TC_*:
  - byte equality of heat.coll.hst and heat.nrpic.hst (card runs) and of reduced.npz (the v0.6
    card run's own directory against the v0.8 reduction run's);
  - whether the v0.6 run still holds any heat.part.*.bin (its reduction deleted them);
  - f_S(new) - f_S(old) against 2 sqrt(2) sd and 3 sqrt(2) sd (HR.1).
Series: f0 at k lambda 0.2 and 0.1 and kappa/kappa_1 = (4 f0(0.1) - f0(0.2))/3 with its sd, from
the 'fit' entries of heat_series.json, against the HR.2 windows.
Writes DIR/hr_compare.json and DIR/fig_hr_compare.png. Numbers only; verdicts in the journal.
"""
import argparse
import filecmp
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))
SCR = "/data/haiyangw/nrpic/scratch/C-sidm"
REF = {"f0_0.2": 1.0149, "f0_0.1": 1.0187, "ratio": 1.020}
WIN = {"f0_0.2": 0.0074, "f0_0.1": 0.0074, "ratio": 0.0113}


def rdir(x):
    return x if os.path.isdir(x) else os.path.join(SCR, x)


def same(a, b):
    if not (os.path.exists(a) and os.path.exists(b)):
        return None
    return filecmp.cmp(a, b, shallow=False)


def series(path):
    d = json.load(open(os.path.join(rdir(path), "heat_series.json")))
    rows = {r["name"]: r for r in d["rows"]}
    out = {}
    for kl in ("0.2", "0.1"):
        fit = d["series"][kl]["fit"]
        out["f0_" + kl] = (fit["f0"], fit["f0_se"])
    f2, s2 = out["f0_0.2"]
    f1, s1 = out["f0_0.1"]
    out["ratio"] = ((4 * f1 - f2) / 3.0, np.hypot(4 * s1, s2) / 3.0)
    return rows, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--pair", action="append", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows_o, ser_o = series(a.old)
    rows_n, ser_n = series(a.new)

    cases = []
    for p in a.pair:
        old, new, red = (rdir(x) for x in p.split(":"))
        for cd in sorted(glob.glob(os.path.join(new, "TC_*"))):
            c = os.path.basename(cd)
            ro, rn = rows_o.get(c), rows_n.get(c)
            d = None if ro is None or rn is None else rn["f_S"] - ro["f_S"]
            sd = None if ro is None else ro["sd"]
            cases.append({
                "case": c, "old": os.path.basename(old), "new": os.path.basename(new),
                "coll_hst_identical": same(os.path.join(old, c, "heat.coll.hst"),
                                           os.path.join(cd, "heat.coll.hst")),
                "nrpic_hst_identical": same(os.path.join(old, c, "heat.nrpic.hst"),
                                            os.path.join(cd, "heat.nrpic.hst")),
                "reduced_identical": same(os.path.join(old, c, "reduced.npz"),
                                          os.path.join(red, c, "reduced.npz")),
                "old_snapshots_left": len(glob.glob(os.path.join(old, c, "heat.part.*.bin"))),
                "new_snapshots": len(glob.glob(os.path.join(cd, "heat.part.*.bin"))),
                "f_old": None if ro is None else ro["f_S"],
                "f_new": None if rn is None else rn["f_S"],
                "diff": d, "sd": sd,
                "beyond_2r2sd": None if d is None else bool(abs(d) > 2 * np.sqrt(2) * sd),
                "beyond_3r2sd": None if d is None else bool(abs(d) > 3 * np.sqrt(2) * sd),
            })
    ser = {k: {"old": ser_o[k], "new": ser_n[k], "ref": REF[k], "window": WIN[k],
               "in_window": bool(abs(ser_n[k][0] - REF[k]) <= WIN[k])} for k in REF}
    res = {"cases": cases, "series": ser,
           "all_hist_identical": all(c["coll_hst_identical"] and c["nrpic_hst_identical"]
                                     for c in cases),
           "all_reduced_identical": all(bool(c["reduced_identical"]) for c in cases),
           "n_beyond_2r2sd": sum(bool(c["beyond_2r2sd"]) for c in cases),
           "n_beyond_3r2sd": sum(bool(c["beyond_3r2sd"]) for c in cases),
           "max_abs_diff": max(abs(c["diff"]) for c in cases if c["diff"] is not None)}
    json.dump(res, open(os.path.join(a.out, "hr_compare.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "cases"}, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    col = fs.series_colors(3)
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.4))
    for c in cases:
        kl = "0.1" if "_kl0.1_" in c["case"] else "0.2"
        k = 0 if kl == "0.2" else 1
        ax[0].errorbar(c["f_old"], c["f_new"], yerr=c["sd"], fmt="o", ms=4, color=col[k],
                       label=f"k lambda = {kl}")
    lo = min(c["f_old"] for c in cases) - 0.005
    hi = max(c["f_old"] for c in cases) + 0.005
    ax[0].plot([lo, hi], [lo, hi], **fs.GUIDE)
    h, l = ax[0].get_legend_handles_labels()
    u = dict(zip(l, h))
    ax[0].legend(u.values(), u.keys(), loc="upper left")
    ax[0].set_xlabel("f_S, core-v0.6 card run")
    ax[0].set_ylabel("f_S, core-v0.8 card run")
    ax[0].set_title("(a) per case (error bar: noise sd of one case)")
    x = np.arange(len(cases))
    d = np.array([c["diff"] for c in cases])
    s = np.array([c["sd"] for c in cases])
    ax[1].fill_between(x, -2 * np.sqrt(2) * s, 2 * np.sqrt(2) * s, color=col[2], alpha=0.25,
                       step="mid", label="HR.1 bound 2 sqrt(2) sd")
    ax[1].plot(x, d, "o", color=col[0], ms=4, label="f_S(v0.8) - f_S(v0.6)")
    ax[1].axhline(0.0, **fs.GUIDE)
    ax[1].set_xticks(x)
    ax[1].set_xticklabels([str(i + 1) for i in x])
    ax[1].set_xlabel("case (order of hr_compare.json)")
    ax[1].set_ylabel("difference")
    r = ser["ratio"]["new"]
    ax[1].set_title(f"(b) kappa/kappa_1 = {r[0]:.4f} +- {r[1]:.4f} (v0.8)")
    ax[1].legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_hr_compare.png"), dpi=150)
    print("wrote", os.path.join(a.out, "fig_hr_compare.png"))


if __name__ == "__main__":
    main()
