#!/usr/bin/env python3
"""Fresh verifier of G3 (Track E): pair statistics of the boxes (from recompute.py) against the one-patch reference
samples; (V), (T), A4, A5, level 2, R39. Every number from the files named below; nothing from the track's results.

    stats.py OUT --boxes <recompute run dir> [--ref <npz> ...] [--r39 <npz>] [--s01 <npz>] [--refjson <json>]
             [--tilt <json>]

Reference samples (ref_spec.py layout, read from the arrays only): column 0 the e-folds to the N_f surface, 1 to the
N_e surface (phi_e), 2 and 3 phi and varpi at N = N_f (lattice variants). zeta_ref = column 1 minus its mean.
Errors: NR, the standard deviation over the 128 pairs / sqrt(128) of the pair means (pairs independent, members of a
pair not); reference, binomial for fractions, batch means (100 batches) for moments; combined in quadrature.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
NB = 100


def moments(x):
    c = x - x.mean()
    v = np.mean(c * c)
    return v, np.mean(c ** 3) / v ** 1.5, np.mean(c ** 4) / v ** 2 - 3


def batch_se(x, f, nb=NB):
    vals = np.array([f(b) for b in np.array_split(x, nb)])
    return float(vals.std(ddof=1) / np.sqrt(nb))


def ref_stats(x):
    """moments with batch-mean errors; fractions at nu times own s.d. with binomial errors."""
    n = x.size
    v, s, k = moments(x)
    out = dict(n=int(n), var=float(v), skew=float(s), exkurt=float(k),
               se_var=batch_se(x, lambda b: moments(b)[0]), se_skew=batch_se(x, lambda b: moments(b)[1]),
               se_exkurt=batch_se(x, lambda b: moments(b)[2]))
    c = x - x.mean()
    sd = np.sqrt(v)
    for nu in vlib.NUS:
        for side, m in (("p", c > nu * sd), ("m", c < -nu * sd)):
            f = float(m.mean())
            out[f"F{side}{nu:g}"] = f
            out[f"se_F{side}{nu:g}"] = float(np.sqrt(f * (1 - f) / n))
    for nu in (3.0, 4.0):
        fp, fm = out[f"Fp{nu:g}"], out[f"Fm{nu:g}"]
        sp, sm = out[f"se_Fp{nu:g}"], out[f"se_Fm{nu:g}"]
        out[f"A{nu:g}"] = (fp - fm) / (fp + fm)
        out[f"se_A{nu:g}"] = float(2 * np.sqrt((fm * sp) ** 2 + (fp * sm) ** 2) / (fp + fm) ** 2)
    return out


def mean_se(a):
    a = np.asarray(a, float)
    return float(a.mean()), float(a.std(ddof=1) / np.sqrt(a.size))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--boxes", required=True)
    ap.add_argument("--ref", nargs="+", default=[f"{SCR}/E-20261125-152832-c301e92/ref_inflection_samples.npz",
                                                  f"{SCR}/E-20261125-163825-ca2ebaa/ref_inflection_samples.npz"])
    ap.add_argument("--r39", default=f"{SCR}/E-20261201-131547-dad2014/ref_inflection_samples.npz")
    ap.add_argument("--s01", default=f"{SCR}/E-20261125-160722-a6d1f26/ref_inflection_samples.npz")
    ap.add_argument("--refjson", default=f"{SCR}/E-20261125-152832-c301e92/ref_inflection_n32_4e6.json")
    ap.add_argument("--tilt", default=f"{SCR}/E-20261125-160658-855db8c/ref_inflection_n32_tilt.json")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    R = {}
    rj = json.load(open(a.refjson))
    Hstar = rj["background"]["N=3"]["H"]
    var_lat_ref = rj["linear"]["var_lattice_Ne"]
    R["inputs"] = dict(boxes=a.boxes, ref=a.ref, r39=a.r39, s01=a.s01, refjson=a.refjson, Hstar=Hstar,
                       var_lattice_Ne_ref=var_lat_ref)

    # ------------------------------------------------------------------ NR boxes
    seeds = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(a.boxes, "seeds", "s*.json")))]
    L0 = [s for s in seeds if "L0+" in s["boxes"] and "L0-" in s["boxes"]]
    L2 = [s for s in seeds if "L2+" in s["boxes"] and "L2-" in s["boxes"]]
    R["n_pairs_L0"], R["n_pairs_L2"] = len(L0), len(L2)
    allb = [b for s in seeds for b in s["boxes"].values()]
    R["health"] = dict(n_boxes=len(allb), spot_max=max(b["spot_max_abs"] for b in allb),
                       spot_cells=int(sum(b["spot_n"] for b in allb)),
                       max_rms_alpha_minus_1=max(b["rms_alpha_minus_1"] for b in allb),
                       max_rms_dK_over_K=max(b["rms_dK_over_K"] for b in allb),
                       n_v_nonpositive=int(sum(b["n_v_nonpositive"] for b in allb)))
    tz = [b["track_zeta"] for b in allb if "track_zeta" in b]
    R["track_zeta"] = dict(n_boxes=len(tz), max_abs=max(t["max_abs"] for t in tz) if tz else None,
                           max_rms=max(t["rms"] for t in tz) if tz else None,
                           boxes_without=[f'{b["run"]}/{b["label"]}' for b in allb if "track_zeta" not in b])

    def pair_q(s, key, f):
        return 0.5 * (f(s["boxes"][f"L{key}+"]) + f(s["boxes"][f"L{key}-"]))

    nr = {}
    for q in ("var", "skew", "exkurt", "Fp3", "Fm3", "Fp4", "Fm4", "Fp2", "Fm2", "Fp4.5", "Fm4.5", "Fp5", "Fm5"):
        nr[q] = np.array([pair_q(s, 0, lambda b: b["zeta"][q]) for s in L0])
    nr["var_over_lat"] = np.array([pair_q(s, 0, lambda b: b["zeta"]["var"] / b["sigma_lin"] ** 2) for s in L0])
    nr["sigma_lin2"] = np.array([pair_q(s, 0, lambda b: b["sigma_lin"] ** 2) for s in L0])
    for nu in (3, 4):
        fp, fm = nr[f"Fp{nu}"], nr[f"Fm{nu}"]
        nr[f"A{nu}_pair"] = (fp - fm) / (fp + fm)
    cv_pred = np.mean([s["boxes"]["L0+"]["var_rel_sd_gauss"] for s in L0])

    # ------------------------------------------------------------------ reference at sigma = 0.01 (pooled)
    arrs = [np.load(p)["s0.01_lattice"] for p in a.ref]
    ref = np.concatenate(arrs, axis=0)
    zr = ref[:, 1] - ref[:, 1].mean()
    RS = ref_stats(zr)
    R["ref_0.01"] = RS
    R["ref_0.01_per_file_var"] = [float(np.var(x[:, 1])) for x in arrs]

    # ------------------------------------------------------------------ (V)
    vN, seN = mean_se(nr["var"])
    V = vN / RS["var"] - 1
    seV = np.sqrt((seN / RS["var"]) ** 2 + ((vN / RS["var"]) * RS["se_var"] / RS["var"]) ** 2)
    vl, sel = mean_se(nr["var_over_lat"])
    R["V"] = dict(var_NR=vN, se_var_NR=seN, var_ref=RS["var"], se_var_ref=RS["se_var"], V=V, se_V=float(seV),
                  n_se=float(V / seV), NR_over_lattice_minus_1=vl - 1, se_NR_over_lattice=sel,
                  ref_over_lattice_minus_1=RS["var"] / var_lat_ref - 1,
                  ref_over_lattice_se=RS["se_var"] / var_lat_ref,
                  rel_sd_pair_var_measured=float(np.std(nr["var_over_lat"], ddof=1) / np.mean(nr["var_over_lat"])),
                  rel_sd_box_var_gauss_pred=float(cv_pred),
                  pooled_alternative=None)
    # alternative estimator: pooled variance of all cells of all boxes (box means removed) = mean of box variances
    # (equal cell counts); the alternative that differs is the ratio of means vs mean of ratios to sigma_lin^2
    R["V"]["V_mean_of_ratios_to_ref"] = float(np.mean(nr["var"] / RS["var"]) - 1)
    R["V"]["box_var_minus_mean_over_lattice_sum"] = float(np.mean(nr["sigma_lin2"]) / var_lat_ref - 1)

    # ------------------------------------------------------------------ (T)
    T = {}
    for q in ("skew", "exkurt", "Fp3", "Fm3", "Fp4", "Fm4"):
        m, se = mean_se(nr[q])
        rv, rse = RS[q], RS[f"se_{q}"]
        T[q] = dict(NR=m, se_NR=se, ref=rv, se_ref=rse, diff=m - rv, pull=float((m - rv) / np.hypot(se, rse)),
                    rel_diff=float(m / rv - 1) if q.startswith("F") else None)
    for nu in (3, 4):
        fp, fm = nr[f"Fp{nu}"].mean(), nr[f"Fm{nu}"].mean()
        A = (fp - fm) / (fp + fm)
        # s.e. of A from the pairs: delta method on the pair means of F+ and F-
        g = 2 * (fm * nr[f"Fp{nu}"] - fp * nr[f"Fm{nu}"]) / (fp + fm) ** 2
        seA = float(np.std(g, ddof=1) / np.sqrt(g.size))
        mA, seAp = mean_se(nr[f"A{nu}_pair"])
        T[f"A{nu}"] = dict(NR=float(A), se_NR=seA, NR_mean_of_pair_A=mA, se_mean_of_pair_A=seAp,
                           ref=RS[f"A{nu}"], se_ref=RS[f"se_A{nu}"],
                           pull=float((A - RS[f"A{nu}"]) / np.hypot(seA, RS[f"se_A{nu}"])))
    for nu in (2, 4.5, 5):
        for side in "pm":
            q = f"F{side}{nu:g}"
            m, se = mean_se(nr[q])
            T[q] = dict(NR=m, se_NR=se, ref=RS[q], se_ref=RS[f"se_{q}"],
                        pull=float((m - RS[q]) / np.hypot(se, RS[f"se_{q}"])), reported_only=True)
    if os.path.exists(a.tilt):
        tj = json.load(open(a.tilt))
        R["tilt_json_keys"] = list(tj.keys())[:40]
    R["T"] = T

    # ------------------------------------------------------------------ A4: the state at N_f
    s8 = 8 * np.pi
    A4 = {}
    for lab, col, fac, key in (("dphi", 2, s8, "dphi"), ("dvarpi", 3, s8 * Hstar ** 2, "dPi")):
        x = ref[:, col] - ref[:, col].mean()
        rs = dict(var=float(np.var(x)), se_var=batch_se(x, lambda b: np.var(b)),
                  skew=float(moments(x)[1]), se_skew=batch_se(x, lambda b: moments(b)[1]))
        vv = np.array([pair_q(s, 0, lambda b, k=key: b[k]["var"]) for s in L0]) * fac
        sk = np.array([pair_q(s, 0, lambda b, k=key: b[k]["skew"]) for s in L0])
        m, se = mean_se(vv)
        ms, ses = mean_se(sk)
        ex = m / rs["var"] - 1
        sex = np.hypot(se / rs["var"], (m / rs["var"]) * rs["se_var"] / rs["var"])
        A4[lab] = dict(var_NR=m, se_var_NR=se, var_ref=rs["var"], se_var_ref=rs["se_var"], excess=float(ex),
                       se_excess=float(sex), skew_NR=ms, se_skew_NR=ses, skew_ref=rs["skew"], se_skew_ref=rs["se_skew"],
                       skew_pull=float((ms - rs["skew"]) / np.hypot(ses, rs["se_skew"])))
    xr = np.corrcoef(ref[:, 2], ref[:, 3])[0, 1]
    A4["corr_ref"] = float(xr)
    # unit map on the box means: phi and varpi of the box means against the reference background at N_f
    mphi = np.mean([s["boxes"]["L0+"]["means"]["phi"] for s in L0])
    mPi = np.mean([s["boxes"]["L0+"]["means"]["Pi"] for s in L0])
    bgf = rj["background"]["N=13"]
    A4["unit_map"] = dict(phi_box_mean_times_sqrt8pi=float(np.sqrt(s8) * mphi), phi_ref_bg=bgf["phi"],
                          varpi_box_mean=float(np.sqrt(s8) * Hstar * mPi), varpi_ref_bg=bgf["dphidN"] * bgf["H"],
                          ref_mean_phi=float(ref[:, 2].mean()), ref_mean_varpi=float(ref[:, 3].mean()))
    A4["zeta_excess_for_comparison"] = R["V"]["V"]
    R["A4"] = A4

    # ------------------------------------------------------------------ A5
    az = np.array([s["pair_L0"]["a_zeta"] for s in L0])
    aR = np.array([s["pair_L0"]["a_R"] for s in L0])
    R["A5"] = dict(a_zeta=mean_se(az), a_zeta_rel_spread=float(np.std(az) / np.mean(az)), a_R=mean_se(aR),
                   a_zeta_min_max=[float(az.min()), float(az.max())])

    # ------------------------------------------------------------------ level 2 against level 0
    l2 = {}
    for q, rel in (("var", True), ("skew", False), ("exkurt", False), ("Fp3", True), ("Fm3", True), ("Fp4", True),
                   ("Fm4", True)):
        d = []
        for s in L2:
            dd = []
            for sg in "+-":
                b2, b0 = s["boxes"][f"L2{sg}"]["zeta"][q], s["boxes"][f"L0{sg}"]["zeta"][q]
                dd.append(b2 / b0 - 1 if rel else b2 - b0)
            d.append(0.5 * (dd[0] + dd[1]))
        d = np.array(d)
        l2[q] = dict(mean=mean_se(d)[0], se=mean_se(d)[1], max_abs_pair=float(np.max(np.abs(d))), relative=rel)
    l2["rms_over_sigma_lin"] = [float(min(s[f"L2minusL0{g}"]["rms_over_sigma_lin"] for s in L2 for g in "+-")),
                                float(max(s[f"L2minusL0{g}"]["rms_over_sigma_lin"] for s in L2 for g in "+-"))]
    l2["corr_min"] = float(min(s[f"L2minusL0{g}"]["corr"] for s in L2 for g in "+-"))
    l2["a_zeta_L2"] = mean_se([s["pair_L2"]["a_zeta"] for s in L2])
    l2["seeds"] = [s["seed"] for s in L2]
    R["level2"] = l2

    # ------------------------------------------------------------------ R39
    z = np.load(a.r39)
    xs = {k: z[k][:, 1] - z[k][:, 1].mean() for k in ("s0.01_lattice", "s0.05_lattice", "s0.1_lattice")}
    x0 = xs["s0.01_lattice"]
    r39 = dict(n=int(x0.size), var_over_lattice={k: float(np.var(v) / var_lat_ref) for k, v in xs.items()},
               se_unpaired=float(np.sqrt(2.0 / x0.size)))
    for k in ("s0.05_lattice", "s0.1_lattice"):
        x1 = xs[k]
        v0, v1 = np.var(x0), np.var(x1)
        D = v1 / v0 - 1
        g = ((x1 * x1 - v1) / v0 - v1 * (x0 * x0 - v0) / v0 ** 2)
        se_delta = float(np.std(g) / np.sqrt(g.size))
        se_batch = batch_se(np.column_stack([x0, x1]), lambda b: np.var(b[:, 1]) / np.var(b[:, 0]) - 1)
        dsk = moments(x1)[1] - moments(x0)[1]
        se_dsk = batch_se(np.column_stack([x0, x1]), lambda b: moments(b[:, 1])[1] - moments(b[:, 0])[1])
        r39[k] = dict(D=float(D), se_delta=se_delta, se_batch=se_batch, corr=float(np.corrcoef(x0, x1)[0, 1]),
                      dskew=float(dsk), se_dskew=se_dsk)
    # unpaired cross-check: the independent 4e6 sigma = 0.1 run against the pooled 8e6 sigma = 0.01
    if os.path.exists(a.s01):
        x1 = np.load(a.s01)["s0.1_lattice"][:, 1]
        v1 = np.var(x1)
        se1 = batch_se(x1 - x1.mean(), np.var)
        D = v1 / RS["var"] - 1
        r39["unpaired_s0.1_vs_pooled_0.01"] = dict(D=float(D), se=float(np.hypot(se1 / RS["var"], (v1 / RS["var"])
                                                                                  * RS["se_var"] / RS["var"])))
        r39["NR_vs_s0.1_unpaired"] = dict(V=float(vN / v1 - 1), se=float(np.hypot(seN / v1, (vN / v1) * se1 / v1)))
    # NR against the reference at sigma = 0.1 built as pooled(0.01) times (1 + paired D)
    Dp = r39["s0.1_lattice"]["D"]
    v01 = RS["var"] * (1 + Dp)
    se01 = np.hypot(RS["se_var"] * (1 + Dp), RS["var"] * r39["s0.1_lattice"]["se_delta"])
    r39["NR_vs_ref0.1_via_paired_D"] = dict(V=float(vN / v01 - 1), se=float(np.hypot(seN / v01, vN * se01 / v01 ** 2)))
    R["R39"] = r39

    json.dump(R, open(os.path.join(a.out, "stats.json"), "w"), indent=1, default=float)

    # ------------------------------------------------------------------ figures
    figstyle.use_style()
    P = figstyle.PAL
    # (1) variance: per pair and the reference ladder
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 3.0))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.17, top=0.9, wspace=0.32)
    y = nr["var"] / RS["var"] - 1
    ax[0].plot(np.arange(y.size), 100 * y, ".", color=P["red"], ms=3, label="pairs (NR)")
    ax[0].axhline(100 * V, color=P["red"], lw=1.5, label=f"mean {100 * V:+.3f}%")
    figstyle.band(ax[0], [0, y.size], [100 * (V - seV)] * 2, [100 * (V + seV)] * 2, P["red"])
    ax[0].axhline(0, **figstyle.GUIDE)
    ax[0].set_xlabel("pair")
    ax[0].set_ylabel(r"$\sigma^2_{\rm box}/\sigma^2_{\rm ref}(0.01)-1$ [%]")
    ax[0].legend(loc="lower right", fontsize=8)
    lab = ["ref 0.01\n(8e6)", "R39 0.05", "R39 0.1", "ref 0.1\nunpaired", "NR"]
    vals = [0.0, 100 * r39["s0.05_lattice"]["D"], 100 * r39["s0.1_lattice"]["D"],
            100 * r39.get("unpaired_s0.1_vs_pooled_0.01", {}).get("D", np.nan), 100 * V]
    errs = [100 * RS["se_var"] / RS["var"], 100 * r39["s0.05_lattice"]["se_delta"],
            100 * r39["s0.1_lattice"]["se_delta"], 100 * r39.get("unpaired_s0.1_vs_pooled_0.01", {}).get("se", np.nan),
            100 * seV]
    cols = [P["blue"], P["blue"], P["blue"], P["green"], P["red"]]
    for i, (v_, e_, c_) in enumerate(zip(vals, errs, cols)):
        ax[1].errorbar(i, v_, yerr=e_, fmt="o", color=c_, capsize=3)
    ax[1].set_xticks(range(5))
    ax[1].set_xticklabels(lab, fontsize=8)
    ax[1].set_ylabel(r"variance relative to ref(0.01) [%]")
    ax[1].axhline(0, **figstyle.GUIDE)
    figstyle.save(fig, os.path.join(a.out, "fig_v_variance"))
    plt.close(fig)

    # (2) (T): pulls
    items = ["skew", "exkurt", "Fp3", "Fm3", "Fp4", "Fm4", "A3", "A4"]
    fig, ax = plt.subplots(1, 1, figsize=(4.0, 3.0))
    fig.subplots_adjust(left=0.16, right=0.97, bottom=0.2, top=0.92)
    ax.plot(range(len(items)), [T[i]["pull"] for i in items], "o", color=P["red"])
    for yv in (-3, 3):
        ax.axhline(yv, **figstyle.GUIDE)
    ax.axhline(0, **figstyle.THIN)
    ax.set_xticks(range(len(items)))
    ax.set_xticklabels([r"$S$", r"$K$", r"$F_+(3)$", r"$F_-(3)$", r"$F_+(4)$", r"$F_-(4)$", r"$A(3)$", r"$A(4)$"],
                       fontsize=8)
    ax.set_ylabel("(NR - ref) / combined s.e.")
    ax.set_ylim(-4, 4)
    figstyle.save(fig, os.path.join(a.out, "fig_t_pulls"))
    plt.close(fig)

    # (3) one-point density: pooled NR histogram vs reference vs Gaussian
    edges = np.linspace(-6.0, 6.0, 241)
    cen = 0.5 * (edges[1:] + edges[:-1])
    hN = np.sum([np.array(s["boxes"][k]["hist_zeta"]) for s in L0 for k in ("L0+", "L0-")], axis=0)
    hR, _ = np.histogram(zr / np.sqrt(RS["var"]), edges)
    w = edges[1] - edges[0]
    pN, pR = hN / hN.sum() / w, hR / hR.sum() / w
    pG = np.exp(-0.5 * cen ** 2) / np.sqrt(2 * np.pi)
    fig, ax = plt.subplots(2, 1, figsize=(4.0, 4.4), sharex=True)
    fig.subplots_adjust(left=0.17, right=0.97, bottom=0.11, top=0.97, hspace=0.06)
    ax[0].semilogy(cen, pN, color=P["red"], label="NR, 256 boxes")
    ax[0].semilogy(cen, pR, color=P["blue"], ls="--", label=r"one patch, $8\times10^6$")
    ax[0].semilogy(cen, pG, **figstyle.THIN, label="Gaussian")
    ax[0].set_ylim(1e-8, 1)
    ax[0].set_ylabel(r"$p(x)$, $x=\zeta/\sigma_{\rm own}$")
    ax[0].legend(fontsize=8, loc="lower center")
    ok = (hN > 30) & (hR > 30)
    ax[1].plot(cen[ok], pN[ok] / pG[ok], color=P["red"])
    ax[1].plot(cen[ok], pR[ok] / pG[ok], color=P["blue"], ls="--")
    ax[1].axhline(1, **figstyle.THIN)
    ax[1].set_ylabel("ratio to Gaussian")
    ax[1].set_xlabel(r"$x$", labelpad=-2)
    figstyle.save(fig, os.path.join(a.out, "fig_onepoint"))
    plt.close(fig)

    # (4) map checks
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 2.8))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.2, top=0.9, wspace=0.3)
    ax[0].hist(np.log10([b["spot_max_abs"] for b in allb]), 30, color=P["blue"])
    ax[0].set_xlabel(r"$\log_{10}$ max |table - DOP853| per box [e-folds]")
    ax[0].set_ylabel("boxes")
    if tz:
        ax[1].hist(np.log10([t["max_abs"] for t in tz]), 30, color=P["red"], label="max")
        ax[1].hist(np.log10([t["rms"] for t in tz]), 30, color=P["blue"], label="rms")
        ax[1].axvline(np.log10(1.2e-7), **figstyle.GUIDE)
        ax[1].legend(fontsize=8)
    ax[1].set_xlabel(r"$\log_{10}$ |$\zeta_{\rm mine}-\zeta_{\rm track}$| per box")
    figstyle.save(fig, os.path.join(a.out, "fig_map_checks"))
    plt.close(fig)

    # (5) A4 and level 2
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 2.8))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.2, top=0.9, wspace=0.32)
    names = [r"$\zeta$", r"$\delta\phi$", r"$\delta\varpi$"]
    vv = [V, A4["dphi"]["excess"], A4["dvarpi"]["excess"]]
    ee = [seV, A4["dphi"]["se_excess"], A4["dvarpi"]["se_excess"]]
    ax[0].errorbar(range(3), [100 * x for x in vv], yerr=[100 * x for x in ee], fmt="o", color=P["red"], capsize=3)
    ax[0].axhline(0, **figstyle.GUIDE)
    ax[0].set_xticks(range(3))
    ax[0].set_xticklabels(names)
    ax[0].set_ylabel("variance excess over one patch [%]")
    dv = []
    for s in L2:
        dv.append(np.mean([s["boxes"][f"L2{g}"]["zeta"]["var"] / s["boxes"][f"L0{g}"]["zeta"]["var"] - 1 for g in "+-"]))
    dsk = [np.mean([s["boxes"][f"L2{g}"]["zeta"]["skew"] - s["boxes"][f"L0{g}"]["zeta"]["skew"] for g in "+-"])
           for s in L2]
    ax[1].plot(np.array(dv) * 1e4, np.array(dsk) * 1e4, "o", color=P["red"], ms=4)
    ax[1].set_xlabel(r"$10^4\,\Delta\sigma^2/\sigma^2$ (level 2 - level 0)")
    ax[1].set_ylabel(r"$10^4\,\Delta S$")
    figstyle.save(fig, os.path.join(a.out, "fig_a4_level2"))
    plt.close(fig)

    # text summary
    lines = [f"pairs L0 {len(L0)}, L2 {len(L2)}",
             f"(V) {V:+.5f} +- {seV:.5f} ({V / seV:.2f} s.e.); NR/lattice - 1 {vl - 1:+.5f} +- {sel:.5f}",
             f"    measured rel. s.d. of pair variance {R['V']['rel_sd_pair_var_measured']:.5f}, Gaussian prediction "
             f"{cv_pred:.5f}"]
    for k in items:
        t = T[k]
        lines.append(f"(T) {k:7s} NR {t['NR']:.6g} +- {t['se_NR']:.2g}  ref {t['ref']:.6g} +- {t['se_ref']:.2g}  "
                     f"pull {t['pull']:+.2f}")
    for k in ("dphi", "dvarpi"):
        lines.append(f"A4 {k}: excess {A4[k]['excess']:+.5f} +- {A4[k]['se_excess']:.5f}, skew NR {A4[k]['skew_NR']:.5f}"
                     f" ref {A4[k]['skew_ref']:.5f} pull {A4[k]['skew_pull']:+.2f}")
    lines.append(f"A5 a_zeta {R['A5']['a_zeta']}, a_R {R['A5']['a_R']}")
    lines.append(f"L2 {json.dumps({k: l2[k] for k in ('var', 'skew', 'Fp3', 'Fm3', 'Fp4', 'Fm4')})}")
    lines.append(f"R39 {json.dumps({k: r39[k] for k in r39 if k != 'n'})}")
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
