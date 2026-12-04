#!/usr/bin/env python
"""Test S2 of DESIGN 13.2: the histogram of s over a screen against (i) exact Gaussian identities, (ii) the
Gaussian-field expectation (number of maxima above nu, Bardeen et al., analysis/peaks.py), (iii) brute-force
fields with numpy's generator through the reference route (weights.draws_numpy + weights.nu_field).
Prediction and criteria: JOURNAL.md entry 3 (P-S2).

    test1e6.py SCREEN_DIR OUT [--brute 200000] [--procs 16]

Writes OUT/test1e6.json and OUT/fig_screen_1e6.{pdf,png}. Exit status 1 if a criterion fails.
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from scipy import stats
from scipy.special import erfc

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import screen as sc                      # noqa: E402
import weights as wt                     # noqa: E402
import peaks as pk                       # noqa: E402

LEVELS = (4.0, 4.5, 5.0, 5.5, 6.0, 6.5)
_S = {}


def qgauss(x):
    return 0.5 * erfc(np.asarray(x, float) / np.sqrt(2.0))


def _brute(args):
    worker, nfield, setup_args = args
    if "S" not in _S:
        _S["S"] = sc.setup(**setup_args)
    S = _S["S"]
    rng = np.random.default_rng([20261204, worker])
    out = np.empty((nfield, 2))
    m = S["n"].shape[0]
    for i in range(nfield):
        amp_a, amp_b = wt.draws_numpy(rng, m)
        nu = wt.nu_field(amp_a, amp_b, S["n"], S["a_n"], S["b_n"], S["ngrid"])
        out[i] = nu.max(), -nu.min()
    return out


def theory(S, levels):
    """Expected number of maxima of the nu field above each level in the box, without and with the lattice
    clipping of peaks.lattice_clip_dnu (as analysis/cases.py _reach_theory)."""
    kmag = 2.0 * np.pi * np.sqrt(S["n2"].astype(float)) / S["length"]
    pw = S["a_n"] ** 2 + S["b_n"] ** 2
    mom = pk.spectral_moments(np.concatenate([pw, pw]), np.concatenate([kmag, kmag]), S["length"])
    rc = mom["rstar"] / (S["length"] / S["ngrid"])
    vol = S["length"] ** 3
    sig = np.sqrt(mom["s0"])                 # 1 for a full table; sqrt(variance fraction) for a proxy
    own = [v / sig for v in levels]           # the levels in units of the field's own sigma
    npk = np.array([pk.bbks_cumulative(v, mom["gamma"], mom["rstar"]) * vol for v in own])
    dnu = np.array([pk.lattice_clip_dnu(v, mom["gamma"], rc) for v in own])
    npk_c = np.array([pk.bbks_cumulative(v + d, mom["gamma"], mom["rstar"]) * vol for v, d in zip(own, dnu)])
    return dict(gamma=mom["gamma"], rstar_cells=rc, sigma0_sq=mom["s0"], npk=npk, npk_clipped=npk_c, dnu=dnu,
                n_all_maxima=pk.bbks_total(mom["rstar"]) * vol)


def chi2_two(h1, h2, group=10, minexp=20.0):
    """Two-sample chi-square of two histograms (bins grouped by `group`, then merged from the tails inward until
    both samples expect at least minexp)."""
    n1, n2 = h1.sum(), h2.sum()
    a = h1.reshape(-1, group).sum(axis=1).astype(float)
    b = h2.reshape(-1, group).sum(axis=1).astype(float)
    ok = (a + b) > 0
    lo, hi = np.argmax(ok), len(ok) - np.argmax(ok[::-1])
    a, b = list(a[lo:hi]), list(b[lo:hi])

    def small(i):
        tot = a[i] + b[i]
        return tot * min(n1, n2) / (n1 + n2) < minexp

    while len(a) > 2 and small(0):
        a[1] += a[0]; b[1] += b[0]; a.pop(0); b.pop(0)
    while len(a) > 2 and small(len(a) - 1):
        a[-2] += a[-1]; b[-2] += b[-1]; a.pop(); b.pop()
    a, b = np.array(a), np.array(b)
    p = (a + b) / (n1 + n2)
    stat = float(np.sum((a / n1 - b / n2) ** 2 / (p * (1.0 / n1 + 1.0 / n2))))
    dof = len(a) - 1
    return dict(chi2=stat, dof=dof, p=float(stats.chi2.sf(stat, dof)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("screen_dir")
    ap.add_argument("out")
    ap.add_argument("--brute", type=int, default=200000)
    ap.add_argument("--procs", type=int, default=16)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    summary, hmax, hmin, rec = sc.merge(a.screen_dir, write=False)
    meta, n = summary["meta"], summary["nseed_done"]
    setup_args = dict(deck=meta["deck"], mode_file=meta["mode_file"], sign=meta["sign"], kernel=meta["kernel"],
                      r0=meta["r0"], sep=meta["sep"], overrides=meta["overrides"],
                      proxy=(f"{meta['proxy']['q']},{meta['proxy']['grid']}" if meta.get("proxy") else None))
    S = sc.setup(**setup_args)
    if S["mode_file_sha256"] != meta["mode_file_sha256"] or S["deck_sha256"] != meta["deck_sha256"]:
        raise SystemExit("deck or mode file changed since the screen")
    ncell = meta["ngrid"] ** 3
    res = dict(meta=meta, nseed=n, complete=summary["complete"], seeds_per_second=summary["seeds_per_second"])

    # (i) exact identities, errors from the scatter of the chunks
    files = sorted(f for f in os.listdir(a.screen_dir) if f.startswith("chunk_") and ".tmp" not in f)
    ch = [np.load(os.path.join(a.screen_dir, f)) for f in files]
    cnt = np.array([float(z["count"]) for z in ch])
    exact = []

    def judge(label, per_chunk, expect):
        tot = float(np.sum(per_chunk)) / cnt.sum()
        rate = np.asarray(per_chunk) / cnt
        se = float(rate.std(ddof=1) / np.sqrt(len(rate))) if len(rate) > 1 else float("nan")
        exact.append(dict(label=label, measured=tot, expected=float(expect), se=se, pull=(tot - expect) / se))

    var = float(np.sum(2.0 * (S["a_n"] ** 2 + S["b_n"] ** 2)))      # 1, or the proxy's variance fraction
    res["variance_of_field"] = var
    for i, t in enumerate(sc.CELL_LEVELS):
        judge(f"cells with nu > {t:g} per seed", [float(z["cells_above"][i]) for z in ch], ncell * qgauss(t / np.sqrt(var)))
        judge(f"cells with nu < -{t:g} per seed", [float(z["cells_below"][i]) for z in ch], ncell * qgauss(t / np.sqrt(var)))
    judge("variance of nu over all cells", [float(z["sum_nu2"]) / ncell for z in ch], var)
    judge("mean of nu at the centre", [float(z["sum_nu0"]) for z in ch], 0.0)
    judge("variance of nu at the centre", [float(z["sum_nu0sq"]) for z in ch], var)
    res["exact"] = exact
    res["nchunks"] = len(ch)

    # (ii) Gaussian-field expectation
    th = theory(S, LEVELS)
    res["theory"] = {k: (v.tolist() if isinstance(v, np.ndarray) else float(v)) for k, v in th.items()}
    tails = []
    for i, v in enumerate(LEVELS):
        k = sc.edge_bin(v)
        row = dict(level=v)
        for name, h in (("max", hmax), ("min", hmin)):
            c = int(h[k:].sum())
            row[f"n_{name}"] = c
            row[f"p_{name}"] = c / n
        c2 = row["n_max"] + row["n_min"]                   # the two tails together (2 n nearly independent boxes)
        row["p_both"] = c2 / (2 * n)
        row["p_both_se"] = float(np.sqrt(max(c2, 1)) / (2 * n))
        row["npk"], row["npk_clipped"], row["dnu"] = float(th["npk"][i]), float(th["npk_clipped"][i]), float(th["dnu"][i])
        row["p_theory"] = float(-np.expm1(-th["npk"][i]))
        row["p_theory_clipped"] = float(-np.expm1(-th["npk_clipped"][i]))
        row["ratio_clipped"] = row["p_both"] / row["p_theory_clipped"]
        row["ratio_unclipped"] = row["p_both"] / row["p_theory"]
        tails.append(row)
    res["tails"] = tails

    # (iii) brute force
    per = a.brute // a.procs
    with Pool(a.procs) as pool:
        bf = np.concatenate(pool.map(_brute, [(w, per, setup_args) for w in range(a.procs)]))
    nb = bf.shape[0]
    bmax, bmin = sc.hist_of(bf[:, 0]), sc.hist_of(bf[:, 1])
    res["brute"] = dict(nfield=nb, mean_smax=float(bf[:, 0].mean()), mean_smin=float(bf[:, 1].mean()))
    res["screen_mean_smax"] = float(np.sum(hmax * (np.arange(sc.HIST_N) + 0.5) * sc.HIST_BIN) / n)
    res["screen_mean_smin"] = float(np.sum(hmin * (np.arange(sc.HIST_N) + 0.5) * sc.HIST_BIN) / n)
    res["chi2_screen_max_vs_brute"] = chi2_two(hmax, bmax + bmin)
    res["chi2_screen_min_vs_brute"] = chi2_two(hmin, bmax + bmin)
    res["chi2_screen_max_vs_min"] = chi2_two(hmax, hmin)
    for row in tails:
        k = sc.edge_bin(row["level"])
        cb = int(bmax[k:].sum() + bmin[k:].sum())
        row["n_brute"] = cb
        row["p_brute"] = cb / (2 * nb)
        se = np.sqrt(row["p_both_se"] ** 2 + max(cb, 1) / (2.0 * nb) ** 2)
        row["pull_brute"] = float((row["p_both"] - row["p_brute"]) / se)
    res["smax_max"] = float(rec["smax"].max()) if rec.size else None
    res["smin_max"] = float(rec["smin"].max()) if rec.size else None
    if rec.size == n:
        res["corr_smax_smin"] = float(np.corrcoef(rec["smax"], rec["smin"])[0, 1])
        res["frac_s2_above_4"] = float(np.mean(rec["s2max"] > 4.0))

    # criteria of P-S2
    crit = {}
    crit["a_exact"] = bool(all(abs(e["pull"]) < 4.0 for e in exact))
    lv = [r for r in tails if r["level"] in (4.5, 5.0, 5.5)]
    crit["b_theory_clipped"] = bool(all(0.75 - 3 * r["p_both_se"] / r["p_theory_clipped"] <= r["ratio_clipped"]
                                        <= 1.25 + 3 * r["p_both_se"] / r["p_theory_clipped"] for r in lv))
    crit["b_unclipped_not_above"] = bool(all(r["ratio_unclipped"] <= 1.0 + 3 * r["p_both_se"] / r["p_theory"] for r in lv))
    crit["c_brute_chi2"] = bool(res["chi2_screen_max_vs_brute"]["p"] > 1e-3 and res["chi2_screen_min_vs_brute"]["p"] > 1e-3)
    crit["c_brute_tails"] = bool(all(abs(r["pull_brute"]) < 3.0 for r in tails if r["level"] in (4.5, 5.0)))
    crit["d_symmetry"] = bool(res["chi2_screen_max_vs_min"]["p"] > 1e-3)
    res["criteria"] = crit
    json.dump(res, open(os.path.join(a.out, "test1e6.json"), "w"), indent=1)

    # ---- figure
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(8.0, 2.9))
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.16, top=0.97, wspace=0.33)
    g = 10
    x = (np.arange(sc.HIST_N // g) + 0.5) * g * sc.HIST_BIN
    w = g * sc.HIST_BIN

    def dens(h, ntot):
        c = h.reshape(-1, g).sum(axis=1).astype(float)
        return c / ntot / w, np.sqrt(c) / ntot / w

    d1, _ = dens(hmax, n)
    d2, _ = dens(hmin, n)
    db, eb = dens(bmax + bmin, 2 * nb)
    sel = (d1 > 0) | (db > 0)
    ax[0].step(x[sel] + w / 2, d1[sel], where="pre", color=fs.PAL["red"], lw=1.5, label="screen, max")
    ax[0].step(x[sel] + w / 2, d2[sel], where="pre", color=fs.PAL["yellow"], lw=1.0, label="screen, $-$min")
    okb = db > 0
    ax[0].errorbar(x[okb], db[okb], yerr=eb[okb], fmt="o", ms=2.5, color=fs.PAL["blue"], lw=1.0, label="numpy fields")
    ax[0].set_yscale("log")
    ax[0].set_xlabel(r"$s=\max_x\nu_x$")
    ax[0].set_ylabel("density per seed")
    ax[0].set_xlim(x[sel].min() - 0.2, x[sel].max() + 0.3)
    ax[0].legend(loc="lower center", fontsize=8)
    # survival
    edges = np.arange(sc.HIST_N + 1) * sc.HIST_BIN
    s1 = hmax[::-1].cumsum()[::-1] / n
    s2 = hmin[::-1].cumsum()[::-1] / n
    sb = (bmax + bmin)[::-1].cumsum()[::-1] / (2.0 * nb)
    fine = np.linspace(3.6, max(x[sel].max(), 6.6), 40)
    thf = theory(S, fine)
    ax[1].plot(edges[:-1], s1, color=fs.PAL["red"], lw=1.5, label="screen, max")
    ax[1].plot(edges[:-1], s2, color=fs.PAL["yellow"], lw=1.0, label="screen, $-$min")
    ax[1].plot(edges[:-1][sb > 0], sb[sb > 0], color=fs.PAL["blue"], lw=1.0, ls=":", label="numpy fields")
    ax[1].plot(fine, -np.expm1(-thf["npk"]), **fs.GUIDE, label="maxima, continuum")
    ax[1].plot(fine, -np.expm1(-thf["npk_clipped"]), color="k", lw=1.0, ls="-.", label="maxima, lattice")
    ax[1].set_yscale("log")
    ax[1].set_xlim(3.0, fine.max() + 0.2)
    ax[1].set_ylim(0.3 / n, 1.5)
    ax[1].set_xlabel(r"$\nu$")
    ax[1].set_ylabel(r"$P(s>\nu)$")
    ax[1].legend(loc="lower left", fontsize=8)
    # ratio to the lattice expectation
    kf = np.array([sc.edge_bin(round(v, 2)) for v in np.round(np.arange(3.6, fine.max(), 0.1), 2)])
    lev = kf * sc.HIST_BIN
    thr = theory(S, lev)
    both = (hmax + hmin)[::-1].cumsum()[::-1][kf].astype(float)
    okr = both > 0
    pt = -np.expm1(-thr["npk_clipped"])
    ax[2].errorbar(lev[okr], both[okr] / (2 * n) / pt[okr], yerr=np.sqrt(both[okr]) / (2 * n) / pt[okr], fmt="o", ms=3,
                   color=fs.PAL["red"], lw=1.0, label="screen / lattice")
    ax[2].plot(lev, -np.expm1(-thr["npk"]) / pt, **fs.GUIDE, label="continuum / lattice")
    ax[2].axhline(1.0, color="k", lw=1.0)
    ax[2].set_ylim(0.0, 3.5)
    ax[2].set_xlabel(r"$\nu$")
    ax[2].set_ylabel(r"$P(s>\nu)$ / expectation")
    ax[2].legend(loc="lower right", fontsize=8)
    fs.save(fig, os.path.join(a.out, "fig_screen_1e6"))

    # ---- report
    print(f"screen: {n} seeds, {len(ch)} chunks, {summary['seeds_per_second']:.0f} seeds/s; brute force {nb} fields")
    print(f"gamma = {th['gamma']:.4f}, R_* = {th['rstar_cells']:.3f} cells, all maxima per box {th['n_all_maxima']:.1f}")
    for e in exact:
        print(f"  {e['label']:34s} {e['measured']:.6e}  expected {e['expected']:.6e}  se {e['se']:.1e}  pull {e['pull']:+.2f}")
    print("  level   P_max      P_min      P_brute    pull   1-exp(-N)  lattice    ratio(lattice)  ratio(continuum)")
    for r in tails:
        print(f"  {r['level']:.1f}   {r['p_max']:.3e}  {r['p_min']:.3e}  {r['p_brute']:.3e}  {r['pull_brute']:+5.2f}  "
              f"{r['p_theory']:.3e}  {r['p_theory_clipped']:.3e}  {r['ratio_clipped']:.3f} +- "
              f"{r['p_both_se'] / r['p_theory_clipped']:.3f}   {r['ratio_unclipped']:.3f}")
    for k in ("chi2_screen_max_vs_brute", "chi2_screen_min_vs_brute", "chi2_screen_max_vs_min"):
        print(f"  {k}: chi2 = {res[k]['chi2']:.1f} for {res[k]['dof']} dof, p = {res[k]['p']:.3f}")
    print(f"  largest smax {res['smax_max']}, largest smin {res['smin_max']}; corr(smax, smin) = {res.get('corr_smax_smin')}")
    for k, v in crit.items():
        print(f"P-S2 {k}: {'HOLDS' if v else 'FAILS'}")
    sys.exit(0 if all(crit.values()) else 1)


if __name__ == "__main__":
    main()
