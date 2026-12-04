#!/usr/bin/env python3
"""Test F1 of source item C1: the homogeneous radiation universe against a = 1 + H0 t.

    f1_analyse.py OUT RUN_A [RUN_B]   (RUN_B: the same deck at half the Courant number)

Reads <run>/flrw_rad.user.hst (CosmoFluidHistory) and <run>/flrw_rad.z4c.hst, writes
OUT/f1.json and OUT/f1.png, prints the numbers of the predictions P-F1a to P-F1f.
"""
import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hst  # noqa: E402

H0 = 1.0
RHOB = 3.0*H0*H0/(8.0*math.pi)


def one(run):
    u = hst.read(glob.glob(os.path.join(run, "*.user.hst"))[0])
    z = hst.read(glob.glob(os.path.join(run, "*.z4c.hst"))[0])
    t = u["time"]
    a = 1.0 + H0*t
    d0 = u["D-min"][0]
    r = {"t": t, "a": a}
    r["alpha_over_a"] = u["alpha-mean"]/a - 1.0
    r["alpha_sqrtchi"] = u["alpha-mean"]*np.sqrt(u["chi-mean"]) - 1.0
    r["chi_a2"] = u["chi-mean"]*a*a - 1.0
    r["rhoa4"] = u["rhoa4-mean"]/RHOB - 1.0
    r["rhoa4_exact_a"] = u["rho-mean"]*a**4/RHOB - 1.0
    r["tracer_share"] = d0/RHOB*(a - 1.0)
    # the radiation part alone: (rho - D)/chi^2 against its start
    rad = (u["rho-mean"] - u["D-min"])/u["chi-mean"]**2
    r["rad"] = rad/rad[0] - 1.0
    r["tracer"] = u["D-min"]/u["chi-mean"]**1.5/d0 - 1.0
    r["hom_alpha"] = (u["alpha-max"] - u["alpha-min"])/u["alpha-mean"]
    r["hom_rho"] = (u["rho-max"] - u["rho-min"])/u["rho-mean"]
    r["w1"] = u["W-max"] - 1.0
    n = min(len(t), len(z["time"]))
    r["tz"] = z["time"][:n]
    rho_z = np.interp(z["time"][:n], t, u["rho-mean"])
    vol = z["Volume"][:n] if "Volume" in z else 1.0
    r["ham"] = np.sqrt(np.abs(z["H-norm2"][:n])/vol)/(16.0*math.pi*rho_z)
    r["mom"] = np.sqrt(np.abs(z["M-norm2"][:n])/vol)/(8.0*math.pi*rho_z)
    r["volume"] = np.atleast_1d(vol)[0]
    return r


def summary(r):
    s = {"t_end": float(r["t"][-1]), "a_end": float(r["a"][-1]), "records": int(len(r["t"]))}
    for k in ("alpha_over_a", "alpha_sqrtchi", "chi_a2", "rhoa4", "rhoa4_exact_a", "rad",
              "tracer", "tracer_share"):
        s[k + "_end"] = float(r[k][-1])
        s[k + "_maxabs"] = float(np.max(np.abs(r[k])))
    for k in ("hom_alpha", "hom_rho", "w1", "ham", "mom"):
        s[k + "_max"] = float(np.max(np.abs(r[k])))
    s["ham_first"] = float(r["ham"][0])
    s["ham_end"] = float(r["ham"][-1])
    s["volume"] = float(r["volume"])
    return s


def main():
    out = sys.argv[1]
    runs = sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    rs = [one(x) for x in runs]
    res = {"runs": runs, "summary": [summary(r) for r in rs]}
    for run, s in zip(runs, res["summary"]):
        print(os.path.basename(run.rstrip("/")))
        for k in sorted(s):
            print("   %-22s %.6e" % (k, s[k]))
    if len(rs) == 2:
        a, b = rs
        ratio = {}
        for k in ("rad", "alpha_over_a", "chi_a2", "alpha_sqrtchi", "tracer"):
            yb = np.interp(a["t"], b["t"], b[k])
            sel = (a["t"] > 0.5) & (np.abs(yb) > 0)
            q = a[k][sel]/yb[sel]
            ratio[k] = {"at_end": float(q[-1]), "median": float(np.median(q)),
                        "min": float(np.min(q)), "max": float(np.max(q))}
        yb = np.interp(a["tz"], b["tz"], b["ham"])
        sel = (a["tz"] > 0.5) & (yb > 0)
        q = a["ham"][sel]/yb[sel]
        ratio["ham"] = {"at_end": float(q[-1]), "median": float(np.median(q)),
                        "min": float(np.min(q)), "max": float(np.max(q))}
        res["ratio_first_over_second"] = ratio
        print("ratio first run / second run (truncation of rk3: 8 for half the step)")
        for k, v in ratio.items():
            print("   %-14s end %.3f  median %.3f  range %.3f to %.3f"
                  % (k, v["at_end"], v["median"], v["min"], v["max"]))
    with open(os.path.join(out, "f1.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    lab = ["first run", "second run (half the step)"]
    for i, r in enumerate(rs):
        ls = "-" if i == 0 else "--"
        ax[0, 0].loglog(r["a"], np.abs(r["alpha_over_a"]) + 1e-18, ls, color="C0",
                        label="|alpha/a - 1|, " + lab[i])
        ax[0, 0].loglog(r["a"], np.abs(r["alpha_sqrtchi"]) + 1e-18, ls, color="C1",
                        label="|alpha sqrt(chi) - 1|, " + lab[i])
        ax[0, 1].loglog(r["a"], np.abs(r["rhoa4"]) + 1e-18, ls, color="C0",
                        label="|rho/chi^2 / rho_b - 1|, " + lab[i])
        ax[0, 1].loglog(r["a"], np.abs(r["rad"]) + 1e-18, ls, color="C1",
                        label="radiation part alone, " + lab[i])
        ax[1, 0].loglog(1.0 + H0*r["tz"], r["ham"] + 1e-18, ls, color="C0",
                        label="Hamiltonian/(16 pi rho), " + lab[i])
        ax[1, 0].loglog(1.0 + H0*r["tz"], r["mom"] + 1e-18, ls, color="C1",
                        label="momentum/(8 pi rho), " + lab[i])
        ax[1, 1].loglog(r["a"], r["hom_alpha"] + 1e-18, ls, color="C0",
                        label="(alpha max - min)/mean, " + lab[i])
        ax[1, 1].loglog(r["a"], r["hom_rho"] + 1e-18, ls, color="C1",
                        label="(rho max - min)/mean, " + lab[i])
        ax[1, 1].loglog(r["a"], np.abs(r["w1"]) + 1e-18, ls, color="C2",
                        label="W max - 1, " + lab[i])
    ax[0, 1].loglog(rs[0]["a"], rs[0]["tracer_share"] + 1e-18, ":", color="k",
                    label="tracer share s (a - 1), expected")
    ax[0, 0].set_title("lapse against the exact solution")
    ax[0, 1].set_title("rho a^4")
    ax[1, 0].set_title("constraints (rms over the box)")
    ax[1, 1].set_title("homogeneity")
    for x in ax.flat:
        x.set_xlabel("a = 1 + H0 t")
        x.legend(fontsize=7)
        x.grid(alpha=0.3)
    fig.suptitle("F1: homogeneous radiation, 32^3, rk3")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "f1.png"), dpi=110)


if __name__ == "__main__":
    main()
