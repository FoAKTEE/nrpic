#!/usr/bin/env python3
"""Batch 78 (tracks/F-hills/JOURNAL.md, batch 78): P76-3b to P76-3e judged AS WRITTEN (JOURNAL batch
76) on the clump alone, q0178 F-clump-alone-m2 (run F-20261204-135740-5868ebb: y_c 0.819 cluster,
1e4 stratified particles, cells M/2, 0-1600 M, release core-v0.13 card build).

Inputs: the run directory (histories `clump.nrpic.hst`, `clump.z4c.user.hst`, chain logs, restart
files) and the reading of `clump_alone/scripts/read_clump.py` (clump_read.json, run
F-20261206-135821-3a00e1e), whose r10 slope this file recomputes from the same radii as a check.
Clauses as written:
  b  10000 particles to 1600 M (none excised or escaped); every history value finite; central lapse
     (alpha_probe) within 0.80-0.82 at every row; H-norm2 after 10 M below its t = 0 value and growing
     by at most a factor 3 from 50 M to 1600 M.
  c  r50 and r90 within 3 per cent of 5.886 and 8.027 M at every snapshot after 50 M.
  d  t_relax = 0.1 / |slope of r10/r10(0) over 200-1600 M| (least squares, read_clump.py); C8 MET only
     if 0.1 / (|slope| + 2 sigma) >= 16000; FAILED only if 0.1 / (|slope| - 2 sigma) < 16000 (with
     |slope| > 2 sigma); otherwise UNDECIDED. Expectation band 5e3-1e5 M [JUDGEMENT of batch 76].
  e  at most 2 card-hours to 1600 M (expected 0.5-0.9); card memory 20-30 GB (a note, not a
     criterion); restart files 0.97 GB, three kept; below 0.01 TB.
Context, not clauses: the slope over later windows (500 and 800 M on), r50 and r90 drifts, the
half-swing of the central lapse per 100 M window (docs/TESTLOG.md "Stable cluster to 1200 M": 0.015 to
0.022 after 500 M for this model on the original build, [BACKGROUND]).
Output (--out): b78_clump.json, fig_b78_clump.{png,pdf}.
"""
import argparse
import glob
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

R50_0, R90_0 = 5.886, 8.027            # P76-3c reference values (smoke-test reading at t = 0)
T_C8 = 16000.0


def hst(path):
    names = None
    for ln in open(path):
        if ln.startswith("#") and "[1]" in ln:
            names = [t.split("=")[1] for t in ln[1:].split()]
    a = np.array([ln.split() for ln in open(path) if ln.strip() and not ln.startswith("#")], float)
    return {n: a[:, i] for i, n in enumerate(names[:a.shape[1]])}, a


def ols(t, y):
    A = np.vstack([t, np.ones(len(t))]).T
    coef, resid, *_ = np.linalg.lstsq(A, y, rcond=None)
    dof = max(len(t) - 2, 1)
    s2 = float(resid[0]) / dof if resid.size else float(np.var(y - A @ coef))
    cov = s2 * np.linalg.inv(A.T @ A)
    return float(coef[0]), float(np.sqrt(cov[0, 0])), float(coef[1])


def c8(slope, sig):
    lo = 0.1 / (abs(slope) + 2 * sig)
    hi = 0.1 / (abs(slope) - 2 * sig) if abs(slope) > 2 * sig else float("inf")
    verdict = "MET" if lo >= T_C8 else ("FAILED" if hi < T_C8 else "UNDECIDED")
    return {"slope_per_M": slope, "sigma": sig, "t_relax": 0.1 / abs(slope) if slope else float("inf"),
            "t_relax_2sigma_lower": lo, "t_relax_2sigma_upper": hi, "verdict": verdict}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("reading", help="directory of the read_clump.py run (clump_read.json)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rd = json.load(open(os.path.join(a.reading, "clump_read.json")))
    t = np.array(rd["t"])
    r = np.array(rd["r10_r50_r90"])
    nh, nraw = hst(os.path.join(a.run, "clump.nrpic.hst"))
    zh, zraw = hst(os.path.join(a.run, "clump.z4c.user.hst"))
    res = {"run": os.path.abspath(a.run), "reading": os.path.abspath(a.reading)}

    # b: integrity
    al = nh["alpha_probe"]
    out_rows = np.nonzero((al < 0.80) | (al > 0.82))[0]
    H = zh["H-norm2"]
    tz = zh["time"]
    H0 = float(H[0])
    H50 = float(np.interp(50.0, tz, H))
    k10, k50 = tz >= 10.0, tz >= 50.0
    b = {"np_min": int(nh["np"].min()), "np_last": int(nh["np"][-1]), "t_last": float(nh["time"][-1]),
         "n_excised_max": float(nh["n_excised"].max()), "n_escaped_max": float(nh["n_escaped"].max()),
         "finite_nrpic": bool(np.all(np.isfinite(nraw))), "finite_z4c": bool(np.all(np.isfinite(zraw))),
         "alpha_min": float(al.min()), "alpha_max": float(al.max()), "t_alpha_min": float(nh["time"][np.argmin(al)]),
         "alpha_rows_outside_0.80_0.82": int(len(out_rows)), "alpha_rows": int(len(al)),
         "alpha_first_outside_t": float(nh["time"][out_rows[0]]) if len(out_rows) else None,
         "H0": H0, "Hmax_after_10": float(H[k10].max()), "H50": H50, "H_end": float(H[-1]),
         "H_max_after_50_over_H50": float(H[k50].max() / H50), "H_end_over_H50": float(H[-1] / H50)}
    b["clause_particles"] = bool(b["np_min"] == 10000 and b["np_last"] == 10000 and b["t_last"] >= 1600.0 - 1e-6
                                 and b["n_excised_max"] == 0 and b["n_escaped_max"] == 0)
    b["clause_finite"] = bool(b["finite_nrpic"] and b["finite_z4c"])
    b["clause_lapse"] = bool(len(out_rows) == 0)
    b["clause_H"] = bool(b["Hmax_after_10"] < H0 and b["H_max_after_50_over_H50"] <= 3.0)
    b["holds"] = bool(b["clause_particles"] and b["clause_finite"] and b["clause_lapse"] and b["clause_H"])
    # half-swing of the central lapse per 100 M window (context; TESTLOG [BACKGROUND])
    sw = []
    for w0 in range(0, 1600, 100):
        kk = (nh["time"] >= w0) & (nh["time"] < w0 + 100)
        if kk.sum() > 3:
            sw.append({"t0": w0, "half_swing": float(0.5 * (al[kk].max() - al[kk].min())),
                       "mean": float(al[kk].mean())})
    b["lapse_half_swing_per_100M"] = sw
    res["P76-3b"] = b

    # c: profile
    k = t > 50.0
    d50 = r[k, 1] / R50_0 - 1.0
    d90 = r[k, 2] / R90_0 - 1.0
    o50 = np.nonzero(np.abs(d50) > 0.03)[0]
    o90 = np.nonzero(np.abs(d90) > 0.03)[0]
    c = {"r50_t0": float(r[0, 1]), "r90_t0": float(r[0, 2]), "r10_t0": float(r[0, 0]),
         "max_abs_dev_r50": float(np.max(np.abs(d50))), "max_abs_dev_r90": float(np.max(np.abs(d90))),
         "n_snap_after_50": int(k.sum()), "n_out_r50": int(len(o50)), "n_out_r90": int(len(o90)),
         "first_out_r50_t": float(t[k][o50[0]]) if len(o50) else None,
         "first_out_r90_t": float(t[k][o90[0]]) if len(o90) else None,
         "r50_end_over_ref": float(r[-1, 1] / R50_0), "r90_end_over_ref": float(r[-1, 2] / R90_0)}
    c["holds"] = bool(len(o50) == 0 and len(o90) == 0)
    res["P76-3c"] = c

    # d: relaxation by the rule (window 200-1600 M), check against read_clump.py, context windows
    y = r[:, 0] / r[0, 0]
    kf = t >= 200.0
    s, sg, icpt = ols(t[kf], y[kf])
    d = c8(s, sg)
    d["n_fit"] = int(kf.sum())
    d["check_read_clump_slope_diff"] = abs(s - rd["r10_slope_per_M"])
    d["check_read_clump_sigma_diff"] = abs(sg - rd["r10_slope_sigma"])
    d["in_expectation_band_5e3_1e5"] = bool(5e3 <= d["t_relax"] <= 1e5)
    d["context_windows"] = {}
    for w0 in (500.0, 800.0):
        kw = t >= w0
        d["context_windows"][str(w0)] = c8(*ols(t[kw], y[kw])[:2])
    d["context_r50_r90_drift_per_M_200_1600"] = {
        "r50": ols(t[kf], r[kf, 1] / r[0, 1])[:2], "r90": ols(t[kf], r[kf, 2] / r[0, 2])[:2]}
    # mean of r10/r10(0) over 100-M bins (oscillation averaged)
    bins = []
    for w0 in range(0, 1600, 100):
        kk = (t >= w0) & (t < w0 + 100)
        if kk.sum():
            bins.append({"t0": w0, "r10_mean": float(y[kk].mean()), "r10_min": float(y[kk].min()),
                         "r10_max": float(y[kk].max())})
    d["r10_bins_100M"] = bins
    res["P76-3d"] = d

    # e: cost, memory, disk
    ev = os.path.join(a.run, "chain", "events.log")
    peak = []
    for lg in glob.glob(os.path.join(a.run, "chain", "seg*.log")):
        peak += [int(x) for x in re.findall(r"gpu_mem_peak_MiB=(\d+)", open(lg, errors="replace").read())]
    nmb = sorted(set(int(x) for x in nh["nmb"]))
    rst = sorted(glob.glob(os.path.join(a.run, "rst", "*.rst")))
    tot = 0
    for root, _, files in os.walk(a.run):
        for f in files:
            p = os.path.join(root, f)
            if not os.path.islink(p):
                tot += os.path.getsize(p)
    man = os.path.join(HERE, "..", "..", "runs", os.path.basename(os.path.normpath(a.run)), "manifest.json")
    gh = None
    try:
        gh = (json.load(open(man)).get("resources") or {}).get("gpu_hours")
    except (OSError, ValueError):
        pass
    e = {"card_hours_manifest": gh, "events_log": os.path.exists(ev), "gpu_mem_peak_MiB": max(peak) if peak else None,
         "meshblocks": nmb, "rst_files": {os.path.basename(p): os.path.getsize(p) for p in rst},
         "size_bytes": tot, "size_TB": tot / 1e12}
    e["clause_cost"] = bool(gh is not None and gh <= 2.0)
    e["cost_in_0.5_0.9"] = bool(gh is not None and 0.5 <= gh <= 0.9)
    e["memory_note_in_20_30_GB"] = bool(e["gpu_mem_peak_MiB"] is not None and 20e9 <= e["gpu_mem_peak_MiB"] * 2 ** 20 <= 30e9)
    e["rst_0.97GB_three"] = bool(len(rst) == 3 and all(0.9e9 <= v <= 1.05e9 for v in e["rst_files"].values()))
    e["below_0.01_TB"] = bool(tot / 1e12 < 0.01)
    e["holds"] = bool(e["clause_cost"] and e["rst_0.97GB_three"] and e["below_0.01_TB"])
    res["P76-3e"] = e

    with open(os.path.join(a.out, "b78_clump.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps(res, indent=1, default=float)[:12000])

    # figure
    fs.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.4))
    for j, (lab, col) in enumerate((("r10", "C0"), ("r50", "C1"), ("r90", "C2"))):
        ax[0, 0].plot(t, r[:, j] / r[0, j], "o-", ms=2, lw=0.6, color=col, label=lab)
    ax[0, 0].axhspan(0.97, 1.03, color="C1", alpha=0.10, lw=0, label="P76-3c band (r50, r90)")
    ax[0, 0].axvline(50, color="0.6", lw=0.6, ls=":")
    ax[0, 0].set_ylabel(r"$r_X(t)/r_X(0)$")
    ax[0, 0].legend(fontsize=7, frameon=False, ncol=2)
    ax[0, 1].plot(nh["time"], al, lw=0.8, color="C3")
    ax[0, 1].axhspan(0.80, 0.82, color="C2", alpha=0.12, lw=0, label="P76-3b band 0.80-0.82")
    ax[0, 1].set_ylabel(r"central lapse $\alpha_{\rm probe}$")
    ax[0, 1].legend(fontsize=7, frameon=False)
    ax[1, 0].semilogy(tz, H, lw=0.8, color="C0", label="H-norm2 (whole mesh)")
    ax[1, 0].axhline(H0, color="0.4", lw=0.7, ls="--", label=r"value at $t=0$")
    ax[1, 0].axhline(3 * H50, color="C3", lw=0.7, ls=":", label=r"$3\times$ value at 50 M")
    ax[1, 0].set_ylabel("H-norm2")
    ax[1, 0].legend(fontsize=7, frameon=False)
    ax[1, 1].plot(t, y, "o", ms=2, color="C0", label=r"$r_{10}/r_{10}(0)$")
    tt = np.linspace(200, 1600, 50)
    ax[1, 1].plot(tt, s * tt + icpt, color="C3", lw=1.2,
                  label=f"fit 200-1600 M: slope {s:.2e} $\\pm$ {sg:.1e} /M")
    ax[1, 1].plot(tt, (-0.1 / T_C8) * (tt - 200) + (s * 200 + icpt), color="C2", lw=1.0, ls="--",
                  label=r"slope of $t_{\rm relax}=16000$ M")
    bm = np.array([[bb["t0"] + 50, bb["r10_mean"]] for bb in bins])
    ax[1, 1].plot(bm[:, 0], bm[:, 1], "s-", color="k", ms=3, lw=0.8, label="100-M means")
    ax[1, 1].set_ylabel(r"$r_{10}/r_{10}(0)$")
    ax[1, 1].legend(fontsize=6.5, frameon=False, loc="lower left")
    for axx in ax.flat:
        axx.set_xlabel(r"$t$ [$M$]")
    fig.suptitle(f"P76-3: clump alone (y_c 0.819, 1e4 particles, M/2, core-v0.13), 0-1600 M; "
                 f"C8 by the rule: {d['verdict']}", fontsize=9.5)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b78_clump"))


if __name__ == "__main__":
    main()
