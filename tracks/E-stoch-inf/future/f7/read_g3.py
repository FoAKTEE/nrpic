#!/usr/bin/env python3
"""Reading R1 of journal entry 1 (package future/f7): bispectrum f_NL of the G3 curvature-perturbation maps.

    read_g3.py OUT --read <G3 reading run dir> [--read ...] [--pairs 0-127] [--procs 3]

Input: the saved fields of g3/read_pilot.py --save-fields (<member>_zeta.npy, <member>_R.npy, float32, 128^3) of
the 128 mirrored pairs of gate G3 (p<i> = b<i> of the pilot for i < 10, m<i> the mirrored member). For every pair:
the binned bispectrum of zeta_+, zeta_- and of x = -R^NR (the state at N_f in the delta-N sign) for both members,
the local estimate per configuration with the template of the measured odd-part power, the one-point f_NL^(1pt)
and the pair regression a. Decision 0069: statistics beyond first order, read with the first-order kick.
Writes OUT/g3_bispec.json, OUT/g3_bispec.npz, OUT/fig_f7_g3.{png,pdf}.
"""
import argparse
import glob
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "python", "nrpic"))
import bispec as bs  # noqa: E402

EDGES = [1.0, 2.0, 3.0, 4.0, 5.5, 7.5, 10.0, 13.0, 17.5, 24.0, 32.0001]
N = 128
REF = dict(a_zeta=6.647e-3, a_map=6.948e-3, a_R=3.01e-4)   # stage/G3/GATE_REVIEW.md lines 146-152, 218-224
CAI_SMOOTH = 0.0098                                       # journal entry 1: 5 eps2/12 with eps2 = 0.0235 at N_f


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def members(dirs):
    mem = {}
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "*_zeta.npy"))):
            name = os.path.basename(f)[:-9]
            if not (name[0] in "pmb" and name[1:].isdigit()):
                continue
            lab = "p" + name[1:] if name[0] == "b" else name
            mem[lab] = os.path.join(d, name)
    return mem


def load(base, tag):
    return np.load(f"{base}_{tag}.npy").astype(np.float64)


def odd_power(args):
    bp, bm = args
    g = bs.Grid(N)
    O = 0.5 * (load(bp, "zeta") - load(bm, "zeta"))
    F = bs.rfft(O)
    F[0, 0, 0] = 0.0
    s, m = g.shell_power(F)
    return s, m


_SB = None


def init_worker(P_half):
    global _SB
    _SB = bs.ScalarBispectrum(N, EDGES, P_half)


def one_pair(args):
    i, bp, bm = args
    out = {"pair": i}
    for tag, sign in (("zeta", 1.0), ("R", -1.0)):
        fp, fm = sign * load(bp, tag), sign * load(bm, tag)
        bh = []
        op = []
        for f in (fp, fm):
            B = _SB.measure(f)
            b = _SB.b_hat(B)
            bh.append([b[c] for c in _SB.cfg])
            op.append(bs.one_point(f)["fnl_1pt"])
        out[tag] = dict(bh=bh, fnl_1pt=op, a=bs.pair_regression(fp, fm))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--read", action="append", required=True)
    ap.add_argument("--pairs", default="0-127")
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--replot", help="directory with g3_bispec.json: redraw the figure only")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.replot:
        S = json.load(open(os.path.join(a.replot, "g3_bispec.json")))
        sb = bs.ScalarBispectrum.__new__(bs.ScalarBispectrum)
        sb.cfg = [tuple(c) for c in S["configs"]]
        sb.centres = [0.5 * (lo + hi) for lo, hi in zip(EDGES[:-1], EDGES[1:])]
        figure(a.out, S, sb)
        return
    lo, hi = (int(x) for x in a.pairs.split("-"))
    mem = members(a.read)
    pairs = [(i, mem[f"p{i:03d}"], mem[f"m{i:03d}"]) for i in range(lo, hi + 1)
             if f"p{i:03d}" in mem and f"m{i:03d}" in mem]
    log(f"{len(pairs)} pairs")
    # pass 1: odd-part power per |n|^2 shell (the template's P_d)
    with Pool(a.procs) as pool:
        res = pool.map(odd_power, [(p, m) for _, p, m in pairs])
    s = sum(r[0] for r in res)
    m = sum(r[1] for r in res)
    with np.errstate(invalid="ignore", divide="ignore"):
        tab = np.where(m > 0, s / m, 0.0)
    tab[0] = 0.0
    np.save(os.path.join(a.out, "odd_power_table.npy"), tab)
    g = bs.Grid(N)
    P_half = g.power_from_table(tab)
    sb = bs.ScalarBispectrum(N, EDGES, P_half)
    sig_lin = math.sqrt(float(np.sum(P_half * g.wt) / N ** 3))
    log(f"sigma of the odd part {sig_lin:.5f}; {len(sb.cfg)} configurations")
    # pass 2: per pair
    t0 = time.time()
    with Pool(a.procs, initializer=init_worker, initargs=(P_half,)) as pool:
        rows = []
        for k, r in enumerate(pool.imap(one_pair, pairs)):
            rows.append(r)
            if k % 16 == 0:
                log(f"pair {r['pair']} ({k + 1}/{len(pairs)}) {time.time() - t0:.0f} s")
    rows.sort(key=lambda r: r["pair"])
    cfg = sb.cfg
    cen = sb.centres
    summ = dict(n_pairs=len(rows), edges=EDGES, configs=[list(c) for c in cfg], sigma_odd=sig_lin,
                sig_b_gauss=[sb.sig_b[c] for c in cfg], reference=REF, cai_smooth_estimate=CAI_SMOOTH,
                subsets={})
    arrays = {}
    subsets = {nm: sb.subset(nm) for nm in ("all", "squeezed", "equilateral", "min>=13")}
    subsets["max<13"] = [c for c in cfg if EDGES[c[2] + 1] <= 13.0 + 1e-9]
    summ["subsets"] = {k: [list(c) for c in v] for k, v in subsets.items()}
    for tag in ("zeta", "R"):
        bh = np.array([r[tag]["bh"] for r in rows])          # (pairs, 2, ncfg)
        arrays[f"bh_{tag}"] = bh
        pair_mean = bh.mean(1)                               # mirrored-pair estimate per configuration
        unp = bh[:, 0, :]
        n = bh.shape[0]
        d = {"subsets_out": {}}
        for nm, cs in subsets.items():
            idx = [cfg.index(c) for c in cs]
            if not idx:
                continue
            w = np.array([1.0 / sb.sig_b[c] ** 2 for c in cs])
            comb_pair = (pair_mean[:, idx] * w).sum(1) / w.sum()
            comb_unp = (unp[:, idx] * w).sum(1) / w.sum()
            d["subsets_out"][nm] = dict(n_cfg=len(idx),
                         fnl_pairs=float(5 / 3 * comb_pair.mean()), se_pairs=float(5 / 3 * comb_pair.std(ddof=1) / math.sqrt(n)),
                         fnl_single=float(5 / 3 * comb_unp.mean()), se_single=float(5 / 3 * comb_unp.std(ddof=1) / math.sqrt(n)),
                         se_gauss_single=float(5 / 3 / math.sqrt(w.sum()) / math.sqrt(n)))
        mcfg = pair_mean.mean(0)
        secfg = pair_mean.std(0, ddof=1) / math.sqrt(n)
        w = 1.0 / secfg ** 2
        mc = float(np.sum(w * mcfg) / np.sum(w))
        chi2 = float(np.sum((mcfg - mc) ** 2 * w))
        d["per_cfg_fnl"] = (5 / 3 * mcfg).tolist()
        d["per_cfg_se"] = (5 / 3 * secfg).tolist()
        d["shape_chi2"] = chi2
        d["shape_dof"] = len(cfg) - 1
        d["shape_wmean_fnl"] = 5 / 3 * mc
        # jackknife-free summary of the spread: weighted rms relative deviation
        d["shape_rel_dev_rms"] = float(math.sqrt(np.sum(w * (mcfg / mc - 1) ** 2) / np.sum(w)))
        a_vals = np.array([r[tag]["a"] for r in rows])
        d["pair_regression_fnl"] = dict(mean=float(5 / 3 * a_vals.mean()), se=float(5 / 3 * a_vals.std(ddof=1) / math.sqrt(n)))
        f1 = np.array([r[tag]["fnl_1pt"] for r in rows])
        d["fnl_1pt_boxes"] = dict(mean=float(f1.mean()), se=float(f1.std(ddof=1) / math.sqrt(2 * n)),
                                  pair_mean=float(f1.mean(1).mean()), pair_se=float(f1.mean(1).std(ddof=1) / math.sqrt(n)))
        # squeezing parameter of each configuration and a linear fit of f_NL in k1/k3
        q = np.array([cen[c[0]] / cen[c[2]] for c in cfg])
        A = np.vstack([np.ones_like(q), q]).T
        W = np.diag(w)
        cov = np.linalg.inv(A.T @ W @ A)
        coef = cov @ A.T @ W @ mcfg
        d["fit_vs_k1_over_k3"] = dict(intercept_fnl=float(5 / 3 * coef[0]), slope_fnl=float(5 / 3 * coef[1]),
                                      intercept_se=float(5 / 3 * math.sqrt(cov[0, 0])), slope_se=float(5 / 3 * math.sqrt(cov[1, 1])))
        summ[tag] = d
    np.savez_compressed(os.path.join(a.out, "g3_bispec.npz"), **arrays,
                        configs=np.array(cfg), centres=np.array(cen), sig_b=np.array([sb.sig_b[c] for c in cfg]))
    json.dump(summ, open(os.path.join(a.out, "g3_bispec.json"), "w"), indent=1)
    figure(a.out, summ, sb)
    log("done")


def figure(out, S, sb):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    cfg = sb.cfg
    cen = sb.centres
    q = np.array([cen[c[0]] / cen[c[2]] for c in cfg])
    k3 = np.array([cen[c[2]] for c in cfg])
    fig, ax = plt.subplots(2, 2, figsize=(fs.FULL_WIDTH, 6.0))
    for j, (tag, title) in enumerate((("zeta", r"(a) $\zeta$ at $N_e$: per configuration / combined"),
                                      ("R", r"(b) state $-\mathcal{R}^{\rm NR}$ at $N_f$: same"))):
        a = ax[0, j]
        m = np.array(S[tag]["per_cfg_fnl"])
        se = np.array(S[tag]["per_cfg_se"])
        ref = S[tag]["subsets_out"]["all"]["fnl_pairs"]
        r, re = m / ref, se / abs(ref)
        good = re < 0.05
        sc = a.scatter(q[good], r[good], c=np.log2(k3[good]), s=9, cmap="viridis", zorder=3, vmin=0, vmax=5)
        a.errorbar(q[good], r[good], yerr=re[good], fmt="none", ecolor="grey", elinewidth=0.6, zorder=2)
        a.axhline(1.0, **fs.GUIDE)
        lim = 0.03 if tag == "zeta" else 0.4
        a.set_ylim(1 - lim, 1 + lim)
        nbad = int((~good).sum())
        txt = (rf"$\chi^2$/dof = {S[tag]['shape_chi2']:.0f}/{S[tag]['shape_dof']}; combined {ref:.5f}"
               + "\n" + f"{nbad} configurations with error > 5% not drawn")
        a.text(0.03, 0.04, txt, transform=a.transAxes, fontsize=6)
        a.set_xlabel(r"$k_1/k_3$ (bin centres)")
        a.set_ylabel(r"$f_{\rm NL}$(config) / combined")
        a.set_title(title, fontsize=8)
        fs.side_colorbar(fig, a, sc, r"$\log_2 k_3$")
    a = ax[1, 0]
    names = ["all", "squeezed", "equilateral", "min>=13", "max<13"]
    for k, (tag, col) in enumerate((("zeta", fs.PAL["blue"]), ("R", fs.PAL["green"]))):
        x = np.arange(len(names)) + (k - 0.5) * 0.2
        v = [S[tag]["subsets_out"][nm]["fnl_pairs"] if nm in S[tag]["subsets_out"] else np.nan for nm in names]
        e = [S[tag]["subsets_out"][nm]["se_pairs"] if nm in S[tag]["subsets_out"] else np.nan for nm in names]
        a.errorbar(x, v, yerr=e, fmt="o", color=col, ms=4, capsize=2, label=r"$\zeta$" if tag == "zeta" else r"$-\mathcal{R}$")
    a.axhline(5 / 3 * REF["a_zeta"], color=fs.PAL["red"], lw=1.0)
    a.axhline(0.0, **fs.GUIDE)
    a.set_xticks(np.arange(len(names)))
    a.set_xticklabels(["all", "squeezed", "equil.", "USR\n" + r"$|n|\geq13$", "pre-USR\n" + r"$|n|<13$"], fontsize=7)
    a.set_ylabel(r"combined $f_{\rm NL}$")
    a.set_title("(c) subsets (pair means, s.e. over 128 pairs)", fontsize=9)
    a.legend(fontsize=7)
    a = ax[1, 1]
    for tag, col in (("zeta", fs.PAL["blue"]),):
        d = S[tag]
        lab = [r"bispectrum (pairs)", r"bispectrum (single)", r"regression $a$", r"one-point $\frac{5}{18}S_3$"]
        v = [d["subsets_out"]["all"]["fnl_pairs"], d["subsets_out"]["all"]["fnl_single"], d["pair_regression_fnl"]["mean"],
             d["fnl_1pt_boxes"]["mean"]]
        e = [d["subsets_out"]["all"]["se_pairs"], d["subsets_out"]["all"]["se_single"], d["pair_regression_fnl"]["se"],
             d["fnl_1pt_boxes"]["se"]]
        a.errorbar(np.arange(4), v, yerr=e, fmt="o", color=col, ms=4, capsize=2)
        a.set_xticks(np.arange(4))
        a.set_xticklabels(lab, fontsize=6, rotation=15)
    a.axhline(5 / 3 * REF["a_zeta"], color=fs.PAL["red"], lw=1.0, label=r"$\frac{5}{3}a_\zeta$")
    a.axhline(CAI_SMOOTH, color="k", lw=1.0, ls=":", label="smooth-end estimate")
    a.set_ylabel(r"$f_{\rm NL}$ of $\zeta$")
    a.set_title(r"(d) estimators of $\zeta$; sharp-end USR value 5/2 off scale", fontsize=9)
    a.legend(fontsize=6)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_f7_g3"))


if __name__ == "__main__":
    main()
