#!/usr/bin/env python3
"""The sigma-paired one-patch reference (R39; g3/JOURNAL.md entry 20, P20-5).

    r39_paired.py OUT --ref <R39 run dir> --pairs-json <pairs.json of the 128-pair reading>

Input: ref_inflection_samples.npz of the R39 run (ref_spec.py with NRPIC_REF_PAIRSEED: the lattice variants
s0.01_lattice, s0.05_lattice, s0.1_lattice drew the same normals, path by path) and its json (var_lattice_Ne).
Column 1 = first-passage e-folds at N_e. Per variant: variance over the lattice sum, skewness; paired
differences against sigma = 0.01 with standard errors by batch means over 40 blocks of paths (the same paths in
every variant). The NR value (var over the lattice sum, its s.e.) and the unpaired 0.01 reference of the (V)
comparison are taken from pairs.json. Reading rule of entry 20 (a)/(b)/(c) applied and written out.
Writes OUT/r39.json, OUT/fig_g3_r39.{png,pdf}.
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

NB = 40
VARS = [("s0.01_lattice", 0.01), ("s0.05_lattice", 0.05), ("s0.1_lattice", 0.1)]


def mom(x):
    c = x - x.mean()
    v = np.mean(c ** 2)
    return v, np.mean(c ** 3) / v ** 1.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--pairs-json", required=True)
    a = ap.parse_args()
    S = np.load(os.path.join(a.ref, "ref_inflection_samples.npz"))
    J = json.load(open(glob.glob(os.path.join(a.ref, "ref_inflection_n32*.json"))[0]))
    vlat = J["linear"]["var_lattice_Ne"]
    P = json.load(open(a.pairs_json))
    X = {name: S[name][:, 1] for name, _ in VARS}
    n = min(x.size for x in X.values())
    ok = np.ones(n, bool)
    for x in X.values():
        ok &= np.isfinite(x[:n])
    X = {k: v[:n][ok] for k, v in X.items()}
    n = int(ok.sum())
    blocks = np.array_split(np.arange(n), NB)
    out = dict(n_paths=n, n_dropped=int((~ok).sum()), var_lattice_Ne=vlat, variants={})
    bv = {k: np.array([mom(X[k][b])[0] / vlat for b in blocks]) for k in X}
    bs = {k: np.array([mom(X[k][b])[1] for b in blocks]) for k in X}
    for name, s in VARS:
        v, sk = mom(X[name])
        out["variants"][name] = dict(sigma=s, var_over_lattice=float(v / vlat),
                                     se=float(bv[name].std(ddof=1) / np.sqrt(NB)), skew=float(sk),
                                     se_skew=float(bs[name].std(ddof=1) / np.sqrt(NB)))
    base = "s0.01_lattice"
    for name, s in VARS[1:]:
        dv = bv[name] - bv[base]
        dsk = bs[name] - bs[base]
        v0, sk0 = mom(X[base])
        v1, sk1 = mom(X[name])
        out["variants"][name]["paired_dvar"] = float((v1 - v0) / vlat)
        out["variants"][name]["paired_dvar_se"] = float(dv.std(ddof=1) / np.sqrt(NB))
        out["variants"][name]["paired_dskew"] = float(sk1 - sk0)
        out["variants"][name]["paired_dskew_se"] = float(dsk.std(ddof=1) / np.sqrt(NB))
        out["variants"][name]["path_corr"] = float(np.corrcoef(X[base], X[name])[0, 1])
    nr, nr_se = P["V"]["nr_var_over_lattice"], P["V"]["nr_var_over_lattice_se"]
    ref0, ref0_se = P["V"]["ref_var_over_lattice"]
    exc = P["V"]["ratio_minus_1"]
    exc_se = P["V"]["se"]
    D = out["variants"]["s0.1_lattice"]["paired_dvar"]
    Dse = out["variants"]["s0.1_lattice"]["paired_dvar_se"]
    lo = min(v["var_over_lattice"] for v in out["variants"].values())
    hi = max(v["var_over_lattice"] for v in out["variants"].values())
    rule_a = (abs(D) < 3 * Dse) or (D < 0.5 * exc)
    rule_b = (D >= exc - exc_se) and (lo - 2 * max(v["se"] for v in out["variants"].values()) <= nr
                                      <= hi + 2 * max(v["se"] for v in out["variants"].values()))
    verdict = ("(a) coarse-graining of the reference REFUTED as the cause" if rule_a else
               "(b) the failure of (V) lies within the coarse-graining dependence of the reference" if rule_b else
               "(c) undecided")
    out["nr"] = dict(var_over_lattice=nr, se=nr_se, V_excess=exc, V_excess_se=exc_se,
                     ref_unpaired_0p01=[ref0, ref0_se])
    out["reading"] = dict(D=D, D_se=Dse, D_nse=D / Dse if Dse > 0 else None, half_excess=0.5 * exc,
                          range_over_sigma=[lo, hi], rule_a=bool(rule_a), rule_b=bool(rule_b), verdict=verdict,
                          skew_dependence_0p01_to_0p1=out["variants"]["s0.1_lattice"]["paired_dskew"],
                          skew_dependence_se=out["variants"]["s0.1_lattice"]["paired_dskew_se"],
                          A10_bound_0p0027_met=bool(abs(out["variants"]["s0.1_lattice"]["paired_dskew"])
                                                   + 2 * out["variants"]["s0.1_lattice"]["paired_dskew_se"] < 0.0027))
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "r39.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 2.7))
    sg = np.array([s for _, s in VARS])
    vv = np.array([out["variants"][k]["var_over_lattice"] for k, _ in VARS])
    ve = np.array([out["variants"][k]["se"] for k, _ in VARS])
    ax[0].errorbar(sg, vv, yerr=ve, fmt="s", ms=3.5, color=fs.PAL["blue"], label="one-patch, paired streams")
    ax[0].errorbar([0.0095], [ref0], yerr=[ref0_se], fmt="D", ms=3, color=fs.PAL["green"], mfc="none",
                   label=r"one-patch $\sigma=0.01$, (V) reference")
    ax[0].axhspan(nr - nr_se, nr + nr_se, color=fs.PAL["red"], alpha=0.2, lw=0, label="NR, 128 pairs ($\\pm1$ s.e.)")
    ax[0].axhline(1.0, **fs.GUIDE)
    ax[0].set_xscale("log")
    ax[0].set_xlabel(r"coarse-graining $\sigma$")
    ax[0].set_ylabel(r"variance / lattice sum")
    ax[0].legend(fontsize=6, frameon=False)
    dd = [0.0] + [out["variants"][k]["paired_dvar"] for k, _ in VARS[1:]]
    de = [0.0] + [out["variants"][k]["paired_dvar_se"] for k, _ in VARS[1:]]
    ax[1].errorbar(sg, dd, yerr=de, fmt="s", ms=3.5, color=fs.PAL["blue"], label=r"var$(\sigma)-$var$(0.01)$, paired")
    ax[1].axhspan(exc - exc_se, exc + exc_se, color=fs.PAL["red"], alpha=0.2, lw=0, label="NR excess of (V)")
    ax[1].axhline(0.0, **fs.GUIDE)
    ax[1].set_xscale("log")
    ax[1].set_xlabel(r"coarse-graining $\sigma$")
    ax[1].set_ylabel("difference / lattice sum")
    ax[1].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_g3_r39"))
    plt.close(fig)
    print(json.dumps(out["variants"], indent=1))
    print(json.dumps(out["reading"], indent=1))


if __name__ == "__main__":
    main()
