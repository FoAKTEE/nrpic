#!/usr/bin/env python3
"""repro/seeds (JOURNAL entry 1): the early ultra-slow-roll widths over sixty seeds against paper B.

Reader: tensor/audit_check/amp_rows.py (Dump, contrast, half68, con_record, efolds_at), unchanged, as in
repro/gaps' seeds.py: per seed and dump 0-9, the 68 per cent half-widths of delta phi/phi_b, delta K/K_b,
delta Pi/Pi_b and the e-fold of the dump from the constraint record. Rows of repro/gaps RESULTS.md B4c:
delta phi at dumps 7, 8 (primary), 9 and delta K at dumps 6, 7, each against P1's pixel reading nearest
in N (bands.json of run E-20261201-152248-5502b82) divided by (2 pi)^(3/4); the joint statistic
J = mean over the five rows of ln(w/m10_row), m10 the ten old seeds' medians (results/predict.json).

Test (decision rule of JOURNAL entry 1): r = number of the fifty NEW seeds below P1's value; two-sided
rank p-value p = 2 min(r + 1, n + 1 - r)/(n + 1); r = 0 not reproduced, r = 1 undecided, r >= 2
reproduced within the realisation scatter; made on J, stated for every row, and at the factors 3.89 and
4.06 (ends of P1/ours on the many-mode rows) as well as (2 pi)^(3/4). Fractions below with
Clopper-Pearson 95 per cent intervals over the fifty and over the sixty.

Usage: seeds60.py --out DIR --new RUNID [RUNID ...] [--grf GRF_JSON]
Writes seeds60.json, fig_seeds60.{png,pdf}, fig_rows60.{png,pdf}.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tensor", "audit_check"))
from amp_rows import Dump, con_record, efolds_at, half68, contrast  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
FAC = (2.0 * np.pi) ** 0.75
FAC_LO, FAC_HI = 3.89, 4.06          # P1/ours on the many-mode rows (repro/gaps JOURNAL entry 2)
OLD = ["E-20261201-152621-a6d5ea6", "E-20261202-090231-ad63ace", "E-20261202-092220-3f13620",
       "E-20261202-094245-f5cf6c9"]   # U0-U2 (core-v0.10), U3-U6, U7, U8-U9 (core-v0.12)
BANDS = "E-20261201-152248-5502b82"
ROWS = (("dphi68", 7, "dphi"), ("dphi68", 8, "dphi"), ("dphi68", 9, "dphi"), ("dK68", 6, "dK"),
        ("dK68", 7, "dK"))
PRIMARY = "dphi68_d8"
U6, U7 = 1e-6, 1e-7                  # plot units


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


def cp95(k, n):
    lo = 0.0 if k == 0 else float(stats.beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(0.975, k + 1, n - k))
    return [lo, hi]


def pval(r, n):
    return min(1.0, 2.0 * min(r + 1, n + 1 - r) / (n + 1))


def verdict(r, n):
    """Decision rule of JOURNAL entry 1 (for n = 50: r = 0, r = 1, r >= 2)."""
    p = pval(r, n)
    return "not reproduced" if p < 0.05 else ("undecided" if p < 0.10 else "reproduced within the realisation scatter")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--new", nargs="+", required=True)
    ap.add_argument("--grf", default=None, help="Gaussian-field json of the prediction (ten old seeds)")
    ap.add_argument("--grf60", default=None, help="Gaussian-field json refitted on the sixty seeds")
    ap.add_argument("--predict", default=os.path.join(HERE, "..", "results", "predict.json"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pr = json.load(open(a.predict))
    m10 = {k: v["median10"] for k, v in pr["rows"].items()}
    cases = {}
    for rid, group in [(r, "old") for r in OLD] + [(r, "new") for r in a.new]:
        for d in sorted(glob.glob(os.path.join(SCR, rid, "U*"))):
            if not os.path.isdir(d):
                continue
            c = os.path.basename(d)
            if c in cases:
                raise SystemExit("case %s twice (%s, %s)" % (c, cases[c]["run"], rid))
            rows = read_case(d)
            cases[c] = {"run": rid, "group": group, "rows": rows}
            print(c, rid, group, len(rows), "dumps", flush=True)
    full = {c: v for c, v in cases.items() if len(v["rows"]) == 10}
    bad = sorted(set(cases) - set(full))
    old = sorted([c for c in full if full[c]["group"] == "old"], key=lambda s: int(s[1:]))
    new = sorted([c for c in full if full[c]["group"] == "new"], key=lambda s: int(s[1:]))
    allc = old + new
    print("old", len(old), "new", len(new), "incomplete", bad)
    b = json.load(open(os.path.join(SCR, BANDS, "bands.json")))
    p1 = {"dphi": [(r["N"], r["half_width"]) for r in b["USR dphi/phi_b"]["reads"]],
          "dK": [(r["N"], r["half_width"]) for r in b["USR dK/K_b"]["reads"]]}
    res = {"factor": FAC, "factor_range": [FAC_LO, FAC_HI], "n_old": len(old), "n_new": len(new),
           "incomplete": bad, "cases": {c: {"run": full[c]["run"], "group": full[c]["group"],
                                            "rows": full[c]["rows"]} for c in allc},
           "rows": {}, "p1_pixel": p1}
    W = {}
    T = {}
    for key, i, pk in ROWS:
        nm = f"{key}_d{i}"
        v = np.array([full[c]["rows"][i][key] for c in allc])
        W[nm] = v
        nN = float(np.mean([full[c]["rows"][i]["N"] for c in allc]))
        nP, wP = min(p1[pk], key=lambda x: abs(x[0] - nN))
        T[nm] = wP
        vo, vn = v[:len(old)], v[len(old):]
        row = dict(N=nN, p1_N=nP, p1_pixel=wP, p1_over_fac=wP / FAC,
                   n60=int(v.size), mean=float(v.mean()), sd=float(v.std(ddof=1)), median=float(np.median(v)),
                   min=float(v.min()), max=float(v.max()), skew=float(stats.skew(v)),
                   q05=float(np.percentile(v, 5)), q10=float(np.percentile(v, 10)),
                   mean_new=float(vn.mean()), sd_new=float(vn.std(ddof=1)), min_new=float(vn.min()),
                   mean_old=float(vo.mean()), ks_old_new_p=float(stats.ks_2samp(vo, vn).pvalue),
                   argmin=allc[int(np.argmin(v))])
        for tag, f in (("fac", FAC), ("lo", FAC_LO), ("hi", FAC_HI)):
            t = wP / f
            rn = int((vn < t).sum())
            ra = int((v < t).sum())
            row[tag] = dict(factor=f, target=t, r_new=rn, frac_new=rn / vn.size, cp95_new=cp95(rn, vn.size),
                            p_two_sided_new=pval(rn, vn.size), verdict=verdict(rn, vn.size),
                            r_all=ra, frac_all=ra / v.size, cp95_all=cp95(ra, v.size),
                            p_two_sided_all=pval(ra, v.size), target_over_min=t / float(v.min()),
                            z=(t - float(v.mean())) / float(v.std(ddof=1)))
        res["rows"][nm] = row
        print(nm, json.dumps({k: row[k] for k in ("N", "mean", "sd", "min", "median", "skew")}),
              json.dumps(row["fac"]), flush=True)
    # joint statistic J (same transformation for P1 and the seeds)
    names = list(W)
    J = np.mean([np.log(W[nm] / m10[nm]) for nm in names], axis=0)
    jres = {}
    for tag, f in (("fac", FAC), ("lo", FAC_LO), ("hi", FAC_HI)):
        J0 = float(np.mean([np.log(T[nm] / f / m10[nm]) for nm in names]))
        Jn = J[len(old):]
        rn = int((Jn < J0).sum())
        ra = int((J < J0).sum())
        jres[tag] = dict(factor=f, J0=J0, r_new=rn, frac_new=rn / Jn.size, cp95_new=cp95(rn, Jn.size),
                         p_two_sided_new=pval(rn, Jn.size), verdict=verdict(rn, Jn.size), r_all=ra,
                         cp95_all=cp95(ra, J.size), p_two_sided_all=pval(ra, J.size),
                         J0_minus_Jmin=J0 - float(J.min()))
    res["joint"] = dict(J=J.tolist(), mean=float(J.mean()), sd=float(J.std(ddof=1)), min=float(J.min()),
                        argmin=allc[int(np.argmin(J))], **jres)
    L = np.log(np.array([W[nm] for nm in names]))
    res["corr"] = dict(names=names, pearson_lnw=np.corrcoef(L).round(5).tolist(),
                       spearman=stats.spearmanr(L.T).correlation.round(5).tolist(),
                       min_pearson=float(np.corrcoef(L)[~np.eye(len(names), dtype=bool)].min()))
    # ratio and peak time (entry 1 last items)
    ratio = W["dphi68_d7"] / W["dK68_d7"]
    res["ratio_dphi_dK_d7"] = dict(mean=float(ratio.mean()), rel_sd=float(ratio.std(ddof=1) / ratio.mean()),
                                   p1=float(T["dphi68_d7"] / T["dK68_d7"]))
    peak = {}
    for c in allc:
        rows = full[c]["rows"]
        peak[c] = int(np.argmax([r["dK68"] for r in rows]))
    res["dK_peak_dump"] = peak
    res["dK_peak_counts"] = {str(k): int(sum(1 for c in peak if peak[c] == k)) for k in sorted(set(peak.values()))}
    hi6 = [c for c in allc if peak[c] == 6]
    res["dK_peak_dump6_rank_mean"] = float(np.mean([stats.rankdata(W[PRIMARY])[allc.index(c)] for c in hi6])) if hi6 else None
    grf = json.load(open(a.grf)) if a.grf else None
    if grf:
        res["grf"] = {"file": a.grf, "rows": {nm: {k: grf["rows"][nm][k] for k in ("q", "mean", "sd", "min", "p01", "p05")}
                                              for nm in names}, "joint_q": grf["joint"]["q"]}
        npz = a.grf.replace(".json", "_samples.npz")
        if os.path.exists(npz):
            smp = np.load(npz)
            gnames = list(smp["names"])
            rng = np.random.default_rng(7)
            for nm in names:
                g = smp["w"][:, gnames.index(nm)]
                vn = W[nm][len(old):]
                sd50 = [np.std(rng.choice(g, vn.size), ddof=1) for _ in range(4000)]
                res["grf"]["rows"][nm].update(
                    ks_new_p=float(stats.ks_2samp(vn, g).pvalue),
                    ks_all_p=float(stats.ks_2samp(W[nm], g).pvalue),
                    sd_new=float(vn.std(ddof=1)),
                    sd_draws_of_n_new_2p5_50_97p5=np.percentile(sd50, [2.5, 50, 97.5]).tolist(),
                    frac_above_max_old=float((g > W[nm][:len(old)].max()).mean()))
            Jn = J[len(old):]
            res["grf"]["joint_ks_new_p"] = float(stats.ks_2samp(Jn, smp["J"]).pvalue)
    if a.grf60:
        g6 = json.load(open(a.grf60))
        res["grf60"] = {"file": a.grf60, "joint": {k: g6["joint"][k] for k in ("q", "q_count", "mean", "sd")},
                        "joint_q_boot": {k: g6["joint"]["q_boot"][k] for k in ("p10", "p50", "p90")},
                        "rows": {nm: dict({k: g6["rows"][nm][k] for k in ("q", "q_count", "mean", "sd", "min", "p01", "p05",
                                                                           "expected_min60")},
                                          q_boot={k: g6["rows"][nm]["q_boot"][k] for k in ("p10", "p50", "p90")})
                                 for nm in names}}
        npz6 = a.grf60.replace(".json", "_samples.npz")
        if os.path.exists(npz6):
            smp6 = np.load(npz6)
            gn6 = list(smp6["names"])
            for nm in names:
                g = smp6["w"][:, gn6.index(nm)]
                res["grf60"]["rows"][nm]["ks_all_p"] = float(stats.ks_2samp(W[nm], g).pvalue)
            res["grf60"]["joint"]["ks_all_p"] = float(stats.ks_2samp(J, smp6["J"]).pvalue)
    with open(os.path.join(a.out, "seeds60.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("J", json.dumps({k: res["joint"][k] for k in ("mean", "sd", "min", "argmin")}), json.dumps(jres))
    print("corr min", res["corr"]["min_pearson"], "ratio", res["ratio_dphi_dK_d7"], "peaks", res["dK_peak_counts"])
    figures(res, full, allc, old, new, W, T, J, names, a.out, a.grf, a.grf60)


def figures(res, full, allc, old, new, W, T, J, names, out, grf_path, grf60_path=None):
    import matplotlib
    matplotlib.use("Agg")
    import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    samples = None
    samples60 = None
    if grf60_path and os.path.exists(grf60_path.replace(".json", "_samples.npz")):
        samples60 = np.load(grf60_path.replace(".json", "_samples.npz"))
    if grf_path:
        npz = os.path.join(os.path.dirname(grf_path), os.path.basename(grf_path).replace(".json", "_samples.npz"))
        if os.path.exists(npz):
            samples = np.load(npz)
    # ---- figure 1: primary row and J
    fig = plt.figure(figsize=(7.2, 6.0))
    ax = [fig.add_axes([0.09, 0.57, 0.38, 0.38]), fig.add_axes([0.60, 0.57, 0.38, 0.38]),
          fig.add_axes([0.09, 0.08, 0.38, 0.36]), fig.add_axes([0.60, 0.08, 0.38, 0.36])]
    # (a) ECDF of the primary row
    for a_, vals, x0, xlo, xhi, lab, gkey in (
            (ax[0], W[PRIMARY] / U6, T[PRIMARY] / FAC / U6, T[PRIMARY] / FAC_HI / U6, T[PRIMARY] / FAC_LO / U6,
             r"$\delta\phi/\phi_b$ 68% half-width at $N=2.07$ [$10^{-6}$]", 1),
            (ax[1], J, res["joint"]["fac"]["J0"], res["joint"]["hi"]["J0"], res["joint"]["lo"]["J0"],
             r"joint $J$ (five early rows)", None)):
        isold = np.array([full[c]["group"] == "old" for c in allc])
        srt = np.argsort(vals)
        y = np.arange(1, vals.size + 1) / vals.size
        a_.step(vals[srt], y, where="post", color="0.3", lw=1.0, label=f"{vals.size} seeds")
        a_.plot(vals[srt][isold[srt]], y[isold[srt]], "o", color=PAL["red"], ms=3.5, label="ten old seeds")
        a_.plot(vals[srt][~isold[srt]], y[~isold[srt]], "o", mfc="none", color=PAL["red"], ms=3.0, mew=0.7,
                label="fifty new seeds")
        a_.axvspan(min(xlo, xhi), max(xlo, xhi), color=PAL["blue"], alpha=0.25, lw=0)
        a_.axvline(x0, color=PAL["blue"], lw=1.6, label=r"P1 / $(2\pi)^{3/4}$ (band: 3.89-4.06)")
        if samples is not None:
            g = samples["w"][:, list(samples["names"]).index(PRIMARY)] / U6 if gkey else samples["J"]
            gs = np.sort(g)
            a_.plot(gs, np.arange(1, gs.size + 1) / gs.size, "-", color=PAL["green"], lw=1.0,
                    label="Gaussian field, power of ten seeds")
        if samples60 is not None:
            g = samples60["w"][:, list(samples60["names"]).index(PRIMARY)] / U6 if gkey else samples60["J"]
            gs = np.sort(g)
            a_.plot(gs, np.arange(1, gs.size + 1) / gs.size, "--", color=PAL["green"], lw=1.0,
                    label="Gaussian field, power of sixty")
        a_.set_xlabel(lab)
        a_.set_ylabel("fraction of seeds below")
        a_.legend(loc="lower right", fontsize=6.5)
    # (c) histogram of the primary row
    vals = W[PRIMARY] / U6
    bins = np.linspace(min(vals.min(), T[PRIMARY] / FAC_HI / U6) * 0.97, vals.max() * 1.02, 26)
    ax[2].hist(vals, bins=bins, color="0.75", edgecolor="0.4", lw=0.5, label="sixty seeds")
    if samples is not None:
        g = samples["w"][:, list(samples["names"]).index(PRIMARY)] / U6
        h, e = np.histogram(g, bins=bins)
        ax[2].plot(0.5 * (e[1:] + e[:-1]), h * vals.size / g.size, "-", color=PAL["green"], lw=1.0,
                   label="Gaussian field, scaled to 60")
    ax[2].axvline(T[PRIMARY] / FAC / U6, color=PAL["blue"], lw=1.6, label="P1 / $(2\\pi)^{3/4}$")
    ax[2].set_xlabel(r"$\delta\phi/\phi_b$ 68% half-width at $N=2.07$ [$10^{-6}$]")
    ax[2].set_ylabel("seeds per bin")
    ax[2].legend(loc="upper right", fontsize=6.5)
    # (d) correlation between two rows
    ax[3].plot(W["dphi68_d8"] / U6, W["dK68_d7"] / U7, "o", color=PAL["red"], ms=3, mfc="none", mew=0.7, label="seeds")
    ax[3].plot([T["dphi68_d8"] / FAC / U6], [T["dK68_d7"] / FAC / U7], "s", color=PAL["blue"], ms=6,
               mec="k", mew=0.5, label="P1 / $(2\\pi)^{3/4}$")
    ax[3].set_xlabel(r"$\delta\phi/\phi_b$ at $N=2.07$ [$10^{-6}$]")
    ax[3].set_ylabel(r"$\delta K/K_b$ at $N=1.81$ [$10^{-7}$]")
    ax[3].legend(loc="lower right", fontsize=6.5)
    fig.savefig(os.path.join(out, "fig_seeds60.png"), dpi=150)
    fig.savefig(os.path.join(out, "fig_seeds60.pdf"))
    plt.close(fig)
    # ---- figure 2: every row, positions relative to the sixty-seed median; widths against N
    fig = plt.figure(figsize=(7.2, 3.4))
    ax = [fig.add_axes([0.08, 0.15, 0.42, 0.78]), fig.add_axes([0.60, 0.15, 0.38, 0.78])]
    for j, nm in enumerate(names):
        v = W[nm] / np.median(W[nm])
        xj = j + 0.12 * (np.random.default_rng(j).random(v.size) - 0.5)
        ax[0].plot(xj, v, "o", color=PAL["red"], ms=2.5, mfc="none", mew=0.6)
        t = T[nm] / FAC / np.median(W[nm])
        ax[0].plot([j], [t], "s", color=PAL["blue"], ms=6, mec="k", mew=0.5)
        ax[0].plot([j, j], [T[nm] / FAC_HI / np.median(W[nm]), T[nm] / FAC_LO / np.median(W[nm])], "-",
                   color=PAL["blue"], lw=2)
        ax[0].text(j, 0.625, "r = %d of %d" % (res["rows"][nm]["fac"]["r_new"], len(new)), ha="center", fontsize=6.5)
    ax[0].set_xticks(range(len(names)))
    ax[0].set_xticklabels([r"$\delta\phi$ 1.81", r"$\delta\phi$ 2.07", r"$\delta\phi$ 2.31",
                           r"$\delta K$ 1.55", r"$\delta K$ 1.81"], fontsize=7)
    ax[0].set_ylabel("width / median of sixty seeds")
    ax[0].set_ylim(0.6, None)
    for c in allc:
        r = full[c]["rows"]
        ax[1].plot([o["N"] for o in r], [o["dphi68"] / U6 for o in r], "-", color="0.75", lw=0.5)
    allv = np.array([[o["dphi68"] / U6 for o in full[c]["rows"]] for c in allc])
    NN = np.array([o["N"] for o in full[allc[0]]["rows"]])
    ax[1].plot(NN, np.median(allv, 0), "-", color=PAL["red"], lw=1.3, label="median of seeds")
    ax[1].plot(NN, allv.min(0), "--", color=PAL["red"], lw=0.9, label="smallest seed")
    p = np.array(res["p1_pixel"]["dphi"])
    ax[1].plot(p[:, 0], p[:, 1] / FAC / U6, "s", color=PAL["blue"], ms=5, mec="k", mew=0.4,
               label=r"P1 (pixel) / $(2\pi)^{3/4}$")
    ax[1].set_xlim(0.9, 2.4)
    ax[1].set_ylim(0, None)
    ax[1].set_xlabel(r"$\langle\mathcal{N}\rangle$")
    ax[1].set_ylabel(r"$\delta\phi/\phi_b$ 68% half-width [$10^{-6}$]")
    ax[1].legend(loc="lower right", fontsize=6.5)
    fig.savefig(os.path.join(out, "fig_rows60.png"), dpi=150)
    fig.savefig(os.path.join(out, "fig_rows60.pdf"))
    plt.close(fig)


if __name__ == "__main__":
    main()
