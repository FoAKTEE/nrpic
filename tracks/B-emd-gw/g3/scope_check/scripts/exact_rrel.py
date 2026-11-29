#!/usr/bin/env python3
"""K2' and K3' of ../JOURNAL.md (2026-11-29 00:57).

K2': R_rel = h_B(0.028, a)/[4 h_B(0.014, 2a)] - 1 in the exact per-mode band power |k| <= 8 k_f
     (raw strain), read again from the Z4c dumps of the 1 ppc members with the second G2
     review's reader (stage/G2/gate_review/review_check2.py: vlib.read_mesh, bands), each dump
     chosen by its header time, log-interpolated in a between the two dumps around the epoch.
K3': the shift bracket R_s(a)/R_s(2a) - 1 from the corrected rows of the second G2 review
     (B-20261128-085358-7d3a1b4), in the files' form and in the exact band.

    python3 exact_rrel.py OUTDIR [--np 2]
"""
import argparse
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "stage", "G2", "gate_review"))
import review_check2 as rc           # noqa: E402  (vlib, bands, G6)
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
DIRS = {"s028_zs": f"{S}/B-20261123-035002-bcc82bd/bin",
        "s028_gd": f"{S}/B-20261126-011415-449c8ce/s028_gd/bin",
        "s014_gd": f"{S}/B-20261124-210431-6bf48af/bin"}
EPOCHS = (16.0, 25.0, 32.0, 49.0, 66.0)
L = 8.0
KF = 2*np.pi/L
C = KF**2/(32*np.pi*(3.0/(8.0*np.pi)))


def t_of(a):
    return 2*(np.sqrt(a) - 1)


def bracket(d, t):
    """The dumps whose header times bracket t (or the one equal to it within 1e-6)."""
    cand = []
    for fn in sorted(glob.glob(os.path.join(d, "pop.z4cd.*.bin"))):
        i = int(os.path.basename(fn).split(".")[2])
        cand.append((fn, i))
    # dumps every 0.25 in t from the first; read headers only near t
    near = []
    for fn, i in cand:
        th = rc.vlib.read_mesh_header(fn)["time"]
        if abs(th - t) < 0.3:
            near.append((th, fn))
    near.sort()
    for th, fn in near:
        if abs(th - t) < 1e-6:
            return [(th, fn)]
    lo = [x for x in near if x[0] < t]
    hi = [x for x in near if x[0] > t]
    return [lo[-1], hi[0]]


def job(args):
    member, th, fn = args
    d, h = rc.vlib.read_mesh(fn, rc.G6)
    a = float(rc.vlib.scale(h["time"]))
    r = rc.measure_arrays(d, a, corrected=False)
    return {"member": member, "t": float(h["time"]), "a": a, "file": fn,
            "raw_exact": r["raw_exact"], "raw_form": r["raw_form"]}


def interp(rows, a):
    if len(rows) == 1:
        return rows[0]["raw_exact"], rows[0]["raw_form"]
    r0, r1 = sorted(rows, key=lambda r: r["a"])
    w = (np.log(a) - np.log(r0["a"]))/(np.log(r1["a"]) - np.log(r0["a"]))
    f = lambda k: float(np.exp((1 - w)*np.log(r0[k]) + w*np.log(r1[k])))
    return f("raw_exact"), f("raw_form")


def k3prime():
    rows = [json.loads(l) for l in open(f"{S}/B-20261128-085358-7d3a1b4/rows.jsonl")]
    out = {}
    for kind in ("exact", "form"):
        g = {round(r["a"], 2): r[f"cor_{kind}"] for r in rows if r["member"] == "gd1" and f"cor_{kind}" in r}
        z = {round(r["a"], 2): r[f"cor_{kind}"] for r in rows if r["member"] == "zs1" and f"cor_{kind}" in r}
        aa = sorted(g)
        Rs = np.array([np.sqrt(g[x]/z[x]) for x in aa])
        aa = np.array(aa)
        # R_s = 1 below the first corrected row is the assumption of the review (a < 49)
        A = np.concatenate([[1.0, 25.0], aa])
        R = np.concatenate([[1.0, 1.0], Rs])

        def Rs_at(x):
            return float(np.exp(np.interp(np.log(x), np.log(A), np.log(R))))
        out[kind] = {"a_rows": aa.tolist(), "R_s_rows": Rs.tolist(),
                     "bracket": [{"a": e, "H_clock": Rs_at(e)/Rs_at(2*e) - 1} for e in EPOCHS]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=2)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    jobs, plan = [], []
    for e in EPOCHS:
        m28 = "s028_zs" if e <= 25.0 + 1e-9 else "s028_gd"
        b28 = bracket(DIRS[m28], t_of(e))
        b14 = bracket(DIRS["s014_gd"], t_of(2*e))
        plan.append({"a": e, "m28": m28, "f28": [x[1] for x in b28], "f14": [x[1] for x in b14]})
        for th, fn in b28:
            jobs.append((m28, th, fn))
        for th, fn in b14:
            jobs.append(("s014_gd", th, fn))
    uniq = list({j[2]: j for j in jobs}.values())
    print(f"{len(uniq)} dumps", flush=True)
    with Pool(args.np) as p:
        rows = p.map(job, uniq)
    byfile = {r["file"]: r for r in rows}
    res = {"rows": rows, "epochs": []}
    for pl in plan:
        e = pl["a"]
        ea, fa = interp([byfile[f] for f in pl["f28"]], e)
        eb, fb = interp([byfile[f] for f in pl["f14"]], 2*e)
        R_exact = float(np.sqrt(ea/eb)/4 - 1)
        R_form = float(np.sqrt(fa/fb)/4 - 1)
        R_form_over_a = float(np.sqrt((fa/e)/(fb/(2*e)))/4 - 1)
        res["epochs"].append({"a": e, "member_028": pl["m28"], "R_exact": R_exact, "R_form": R_form,
                              "R_form_over_a": R_form_over_a, "diff_exact_minus_form_over_a":
                              R_exact - R_form_over_a,
                              "q_028": fa/(C*e*ea), "q_014": fb/(C*2*e*eb)})
        print(res["epochs"][-1], flush=True)
    res["K3prime"] = k3prime()
    json.dump(res, open(os.path.join(args.out, "exact_rrel.json"), "w"), indent=1)
    print(json.dumps(res["K3prime"], indent=1))

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.0))
    E = res["epochs"]
    a = [x["a"] for x in E]
    ax[0].plot(a, [x["R_form"] for x in E], "o-", label="files' form (as named in the scope)")
    ax[0].plot(a, [x["R_form_over_a"] for x in E], "s--", label="files' form / a")
    ax[0].plot(a, [x["R_exact"] for x in E], "^-", label="exact per-mode band power")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].axhline(2**-0.5 - 1, c="grey", lw=0.6, ls=":")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$, 128$^3$, 1 ppc, raw strain")
    ax[0].legend(fontsize=8)
    ax[0].set_title("B1: three estimators of the band")
    for kind, mk in (("form", "o--"), ("exact", "s-")):
        br = res["K3prime"][kind]["bracket"]
        ax[1].plot([b["a"] for b in br], [b["H_clock"] for b in br], mk, label=f"H_clock, {kind}")
    ax[1].plot(a, [x["R_exact"] for x in E], "^", ms=8, c="k", label=r"$R_{\rm rel}$ measured (exact)")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"$R_s(a)/R_s(2a)-1$")
    ax[1].legend(fontsize=8)
    ax[1].set_title("B2: shift bracket, corrected rows")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"exact_rrel.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
