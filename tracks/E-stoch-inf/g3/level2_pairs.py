#!/usr/bin/env python3
"""Level 2 against level 0 on the same mirrored pairs (SCOPE 4d.7 with 4d.9 A11; g3/JOURNAL.md entry 20, P20-4).

    level2_pairs.py OUT --read <reading dir> [--read ...] [--pairs 0-15]

Inputs: the per-member files of read_pilot.py (<label>.json and, when saved, <label>_zeta.npy, <label>_R.npy).
Level 0: labels p0ii, m0ii (the pilot's b0ii are p0ii); level 2: lp0ii, lm0ii, the same seeds and modes.
Per pair i the pair mean (A5) of each one-point statistic at level 0 and at level 2, and their difference;
mean over pairs with the standard error sd / sqrt(n). Statistics: variance (zeta_ratio sigma_lin)^2, skewness,
excess kurtosis, F_pm(3), F_pm(4) at the own width, for zeta and R^NR. Cell by cell (from the saved fields):
rms(zeta_L2 - zeta_L0) / sigma_lin per member and the correlation of the two fields.
Reported, not judged (4d.7); the bands of entry 2 (G3-L2): |dF_pm(3)/F_pm(3)| < 0.10, |d skew| < 0.02.
Writes OUT/level2.json, OUT/fig_g3_level2.{png,pdf}.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
import figstyle as fs  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

STATS = ["var", "zeta_skew", "zeta_exkurt", "zeta_Fp3", "zeta_Fm3", "zeta_Fp4", "zeta_Fm4",
         "varR", "R_skew", "R_exkurt", "R_Fp3", "R_Fm3", "R_Fp4", "R_Fm4"]


def load(dirs):
    mem = {}
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            name = os.path.basename(f)[:-5]
            core = name[1:] if name[0] == "l" else name
            if not (core[0] in "pmb" and core[1:].isdigit()):
                continue
            lab = name
            if name[0] == "b":
                lab = "p" + name[1:]
            r = json.load(open(f))
            r["_dir"], r["_file"] = d, name
            mem[lab] = r
    return mem


def stat(r, k):
    if k == "var":
        return (r["zeta_ratio"] * r["sigma_lin"]) ** 2
    if k == "varR":
        return (r["R_ratio"] * r["sigma_lin"]) ** 2
    return r[k]


def field(r, kind):
    f = os.path.join(r["_dir"], f"{r['_file']}_{kind}.npy")
    return np.load(f).astype(np.float64).ravel() if os.path.exists(f) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--read", action="append", required=True)
    ap.add_argument("--pairs", default="0-15")
    a = ap.parse_args()
    lo, hi = map(int, a.pairs.split("-"))
    mem = load(a.read)
    pairs, missing = [], []
    for i in range(lo, hi + 1):
        labs = [f"p{i:03d}", f"m{i:03d}", f"lp{i:03d}", f"lm{i:03d}"]
        if all(l in mem for l in labs):
            pairs.append(i)
        else:
            missing.append([i, [l for l in labs if l not in mem]])
    res = dict(pairs=pairs, missing=missing, n_pairs=len(pairs))
    D = {k: [] for k in STATS}
    L0 = {k: [] for k in STATS}
    for i in pairs:
        p0, m0, p2, m2 = (mem[f"{s}{i:03d}"] for s in ("p", "m", "lp", "lm"))
        for k in STATS:
            a0 = 0.5 * (stat(p0, k) + stat(m0, k))
            a2 = 0.5 * (stat(p2, k) + stat(m2, k))
            D[k].append(a2 - a0)
            L0[k].append(a0)
    n = len(pairs)
    summ = {}
    for k in STATS:
        d = np.array(D[k])
        b = np.array(L0[k])
        e = dict(mean_diff=float(d.mean()), se_diff=float(d.std(ddof=1) / np.sqrt(n)) if n > 1 else None,
                 level0_mean=float(b.mean()), max_abs_diff=float(np.max(np.abs(d))))
        e["rel_mean_diff"] = e["mean_diff"] / e["level0_mean"] if e["level0_mean"] != 0 else None
        e["max_abs_rel_diff"] = float(np.max(np.abs(d / b))) if np.all(b != 0) else None
        e["per_pair"] = [float(x) for x in d]
        summ[k] = e
    res["paired"] = summ
    # health and sigma_lin of the level-2 members
    res["sigma_lin"] = {lab: mem[lab]["sigma_lin"] for i in pairs for lab in (f"p{i:03d}", f"lp{i:03d}")}
    res["health_L2"] = {f"{s}{i:03d}": dict(max_Hp=mem[f"{s}{i:03d}"]["health"]["max_Hp"],
                                            max_M=mem[f"{s}{i:03d}"]["health"]["max_M"],
                                            finite=mem[f"{s}{i:03d}"]["health"]["finite"],
                                            spot=mem[f"{s}{i:03d}"]["table"]["spot_max_abs"],
                                            rollback=mem[f"{s}{i:03d}"]["n_cells_rolling_back"])
                        for i in pairs for s in ("lp", "lm")}
    # cell by cell
    cells = []
    for i in pairs:
        for s in ("p", "m"):
            r0, r2 = mem[f"{s}{i:03d}"], mem[f"l{s}{i:03d}"]
            z0, z2 = field(r0, "zeta"), field(r2, "zeta")
            if z0 is None or z2 is None:
                continue
            sl = r0["sigma_lin"]
            dz = z2 - z0
            cells.append(dict(label=f"{s}{i:03d}", rms_diff_over_sigma=float(np.sqrt(np.mean((dz - dz.mean()) ** 2)) / sl),
                              mean_diff_over_sigma=float(dz.mean() / sl),
                              corr=float(np.corrcoef(z0, z2)[0, 1])))
    res["cells"] = cells
    res["bands_entry2"] = dict(
        Fp3_within_10pc=bool(abs(summ["zeta_Fp3"]["rel_mean_diff"]) < 0.10),
        Fm3_within_10pc=bool(abs(summ["zeta_Fm3"]["rel_mean_diff"]) < 0.10),
        skew_within_0p02=bool(abs(summ["zeta_skew"]["mean_diff"]) < 0.02),
        per_pair_Fp3_max_rel=summ["zeta_Fp3"]["max_abs_rel_diff"],
        per_pair_Fm3_max_rel=summ["zeta_Fm3"]["max_abs_rel_diff"],
        per_pair_skew_max=summ["zeta_skew"]["max_abs_diff"])
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "level2.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.6))
    idx = np.array(pairs)
    for k, col, mk, lab in (("zeta_skew", fs.PAL["red"], "o", r"$\zeta$"), ("R_skew", fs.PAL["orange"], "s",
                                                                             r"$\mathcal{R}^{\rm NR}$")):
        ax[0].plot(idx, summ[k]["per_pair"], mk, ms=3, color=col, label=lab)
        m, s = summ[k]["mean_diff"], summ[k]["se_diff"]
        ax[0].axhspan(m - s, m + s, color=col, alpha=0.15, lw=0)
    ax[0].axhline(0.0, **fs.GUIDE)
    ax[0].set_xlabel("pair")
    ax[0].set_ylabel(r"skewness, level 2 $-$ level 0")
    ax[0].legend(fontsize=6.5, frameon=False)
    for k, col, mk, lab in (("zeta_Fp3", fs.PAL["red"], "o", r"$F_+(3)$"), ("zeta_Fm3", fs.PAL["blue"], "s", r"$F_-(3)$"),
                            ("zeta_Fp4", fs.PAL["yellow"], "^", r"$F_+(4)$"), ("zeta_Fm4", fs.PAL["green"], "v", r"$F_-(4)$")):
        rel = np.array(summ[k]["per_pair"]) / np.array(L0[k])
        ax[1].plot(idx, rel, mk, ms=3, color=col, label=lab)
    ax[1].axhspan(-0.10, 0.10, color=fs.PAL["blue"], alpha=0.08, lw=0, label="entry 2 band")
    ax[1].axhline(0.0, **fs.GUIDE)
    ax[1].set_xlabel("pair")
    ax[1].set_ylabel(r"$\Delta F/F$ of $\zeta$ (own width)")
    ax[1].legend(fontsize=6, frameon=False, ncol=2)
    if cells:
        ax[2].plot(range(len(cells)), [c["rms_diff_over_sigma"] for c in cells], "o", ms=3, color=fs.PAL["red"])
        ax[2].set_yscale("log")
        ax[2].set_xlabel("member (pairs in order, + then $-$)")
        ax[2].set_ylabel(r"rms$(\zeta_{L2}-\zeta_{L0})/\sigma_{\rm lin}$")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_g3_level2"))
    plt.close(fig)
    print(json.dumps({k: (v["mean_diff"], v["se_diff"], v["rel_mean_diff"]) for k, v in summ.items()}, indent=1))
    print("bands", res["bands_entry2"])
    print("missing", missing)


if __name__ == "__main__":
    main()
