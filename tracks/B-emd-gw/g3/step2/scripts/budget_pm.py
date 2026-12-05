#!/usr/bin/env python3
"""The reference's Newtonian particle-mesh term e_pm and the budget of Delta R with it (batch 77).

The PM leg B-20261203-030147-148a354 ran the seed-1 Newtonian pair (same particles, same step) on a
64^3 Fourier force mesh in place of 128^3. Its two members are read by the two readers of the
reference, unchanged:
  reader 1 (the budget's): wave_seed.py (own_wave.py of the check) -> own_wave.json, R per variant;
           PM 128 is B-20261201-141229-a17e8db (seed 1).
  reader 2: newton_wave.py --s014 --s028 -> newton_wave.json, R_wave;
           PM 128 is B-20261201-124716-b4fcace.
  e_pm = |R^{N,wave}(PM 64) - R^{N,wave}(PM 128)| on the analysis mesh ng 128 (lin128, the mesh of
  Delta R in the budget), with lin64 and reader 2 beside it.
The budget rows (dR128, e, e_m8, terms) are those of budget_m8.py (B-20261203-033830-2d9aff0) and
budget.py (B-20261202-232541-75df202); e_pm joins in quadrature: e_pm' = sqrt(e^2 + e_pm^2) and
e_m8_pm = sqrt(e_m8^2 + e_pm^2). PM-e: the quasi-static band power of the s014 member at t = 14
(a = 64) on ng 128 from both force meshes. Predictions PM-a..c: g3/step2/JOURNAL 2026-12-02 19:00;
PM-d, PM-e: 2026-12-05 08:06.

    python3 budget_pm.py OUT --wave DIR --nw DIR
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402
import analyze as an                 # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
PM = f"{S}/B-20261203-030147-148a354"
W128 = f"{S}/B-20261201-141229-a17e8db/own_wave.json"
NW128 = f"{S}/B-20261201-124716-b4fcace/newton_wave.json"
BM8 = f"{S}/B-20261203-033830-2d9aff0/budget_m8.json"
B71 = f"{S}/B-20261202-232541-75df202/budget.json"
S014_128 = f"{S}/B-20261124-172958-fc4a2cf/newton_s014"
S014_64 = f"{PM}/newton_s014_pm64"
EPOCHS = (16.0, 25.0, 32.0, 49.0, 66.0)
COMP = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
MULT = np.array([1.0 if i == j else 2.0 for i, j in COMP])
L, NB = 8.0, 8


def by_a(rows, key):
    return {float(r["a"]): float(r[key]) for r in rows}


def snap_at(d, t):
    best = None
    for fn in an.snapshots(d):
        with open(fn, "rb") as fh:
            head = fh.read(16)
        tt = float(np.frombuffer(head[8:16], np.float64)[0])
        if best is None or abs(tt - t) < abs(best[1] - t):
            best = (fn, tt)
    return best


def band_power_qs(fn, ng=128):
    b = an.TTBox(ng, L)
    kf = 2*np.pi/L
    t, _, x, p, m, tag = an.read_snapshot(fn)
    a = float((1 + t/2)**2)
    F = b.source(x, p, m, a)
    nk = np.rint(b.kk/kf).astype(int)
    msk = b.ok & (nk >= 1) & (nk <= NB)
    h = np.stack([(F[c]/(a*b.k2s))[msk] for c in COMP], axis=1)
    return float(t), a, float((b.w[msk][:, None]*MULT[None, :]*np.abs(h)**2).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--wave", required=True, help="wave_seed.py output of the PM 64 pair")
    ap.add_argument("--nw", required=True, help="newton_wave.py output of the PM 64 pair")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    w64 = json.load(open(os.path.join(a.wave, "own_wave.json")))["variants"]
    w128 = json.load(open(W128))["variants"]
    n64 = by_a(json.load(open(os.path.join(a.nw, "newton_wave.json")))["epochs"], "R_wave")
    n128 = by_a(json.load(open(NW128))["epochs"], "R_wave")
    bm8 = {float(r["a"]): r for r in json.load(open(BM8))["rows"]}
    b71 = {float(r["a"]): r for r in json.load(open(B71))["rows"]}
    R = {v: (by_a(w128[v], "R"), by_a(w64[v], "R")) for v in ("lin128", "lin64")}
    rows = []
    for e in EPOCHS:
        e_pm = abs(R["lin128"][1][e] - R["lin128"][0][e])
        e_pm64 = abs(R["lin64"][1][e] - R["lin64"][0][e])
        e_nw = abs(n64[e] - n128[e])
        m8, br = bm8[e], b71[e]
        dR = abs(br["dR128"])
        ep = float(np.hypot(m8["e"], e_pm))
        em = float(np.hypot(m8["e_m8"], e_pm))
        mesh_gr = br["terms"]["mesh_Rrel_64_128"]
        rows.append({"a": e, "R_ref_pm128_lin128": R["lin128"][0][e], "R_ref_pm64_lin128": R["lin128"][1][e],
                     "R_ref_pm128_lin64": R["lin64"][0][e], "R_ref_pm64_lin64": R["lin64"][1][e],
                     "R_nw_pm128": n128[e], "R_nw_pm64": n64[e],
                     "e_pm": e_pm, "e_pm_lin64": e_pm64, "e_pm_reader2": e_nw,
                     "R_GR": br["R_GR"], "dR128": br["dR128"], "dR128_pm64_ref": br["R_GR"] - R["lin128"][1][e],
                     "mesh_Rrel_64_128": mesh_gr, "e_pm_over_mesh_gr": e_pm/mesh_gr if mesh_gr else None,
                     "e": m8["e"], "e_m8": m8["e_m8"], "e_with_pm": ep, "e_m8_with_pm": em,
                     "absdR_over_e_with_pm": dR/ep, "absdR_over_e_m8_with_pm": dR/em})
    # PM-e: quasi-static band power of s014 at t = 14 (a = 64) on ng 128, both force meshes
    f128, t128 = snap_at(S014_128, 14.0)
    f64, t64 = snap_at(S014_64, 14.0)
    pe128 = band_power_qs(f128)
    pe64 = band_power_qs(f64)
    pm_e = {"file_pm128": f128, "t_pm128": pe128[0], "P_qs_band_pm128": pe128[2],
            "file_pm64": f64, "t_pm64": pe64[0], "P_qs_band_pm64": pe64[2],
            "ratio_amp_pm64_over_pm128": float(np.sqrt(pe64[2]/pe128[2]))}
    # judgements as written
    sel = [r for r in rows if r["a"] >= 25]
    pmb = all(r["e_pm_over_mesh_gr"] is not None and 1/3 <= r["e_pm_over_mesh_gr"] <= 3 for r in sel)
    r25 = next(r for r in rows if r["a"] == 25.0)
    r32 = next(r for r in rows if r["a"] == 32.0)
    pmc_25 = r25["e_pm"] >= 0.006
    pmc_32_refuted = r32["e_pm"] >= 0.024
    both = [r for r in rows if r["e_pm_lin64"] > 0.002 and r["e_pm_reader2"] > 0.002]
    outside = [r["a"] for r in both if not (0.5 <= r["e_pm_reader2"]/r["e_pm_lin64"] <= 2.0)]
    verdict = {"PM-b_within_factor3_at_a25-66": pmb,
               "PM-c_e_pm25_ge_0.006": pmc_25, "PM-c_e_pm32_ge_0.024_refutes": pmc_32_refuted,
               "PM-c_holds": bool(pmc_25 and not pmc_32_refuted),
               "PM-d_epochs_compared": [r["a"] for r in both], "PM-d_outside_factor2": outside,
               "PM-d_holds": len(outside) < 2,
               "PM-e_pm64_lower": pm_e["P_qs_band_pm64"] < pm_e["P_qs_band_pm128"],
               "departure_at_32_with_pm": r32["absdR_over_e_with_pm"] > 1.0,
               "departure_at_32_with_pm_and_m8": r32["absdR_over_e_m8_with_pm"] > 1.0}
    res = {"rows": rows, "pm_e": pm_e, "verdict": verdict,
           "inputs": [W128, NW128, BM8, B71, os.path.join(a.wave, "own_wave.json"),
                      os.path.join(a.nw, "newton_wave.json")]}
    json.dump(res, open(os.path.join(a.out, "budget_pm.json"), "w"), indent=1)
    for r in rows:
        print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    print("PM-e", json.dumps(pm_e), flush=True)
    print("verdict", json.dumps(verdict), flush=True)

    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    A = [r["a"] for r in rows]
    ax[0].plot(A, [r["R_GR"] for r in rows], "ko-", label=r"$R_{\rm rel}^{\rm GR}$ (1 ppc, driver)")
    ax[0].plot(A, [r["R_ref_pm128_lin128"] for r in rows], "s-", label=r"$R^{N,\rm wave}$, PM 128 (ng 128)")
    ax[0].plot(A, [r["R_ref_pm64_lin128"] for r in rows], "D--", label=r"$R^{N,\rm wave}$, PM 64 (ng 128)")
    ax[0].plot(A, [r["R_nw_pm128"] for r in rows], "^:", c="0.5", label="reader 2, PM 128")
    ax[0].plot(A, [r["R_nw_pm64"] for r in rows], "v:", c="0.3", label="reader 2, PM 64")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$, band $n \leq 8$")
    ax[0].legend(fontsize=7)
    ax[0].set_title("reference on two force meshes (seed 1)")
    for k, mk, lab in (("e_pm", "D-", r"$e_{\rm pm}$ (ng 128)"), ("e_pm_lin64", "d--", r"$e_{\rm pm}$ (ng 64)"),
                       ("e_pm_reader2", "v:", r"$e_{\rm pm}$ (reader 2)"),
                       ("mesh_Rrel_64_128", "x:", r"GR mesh 64/128 of $R_{\rm rel}$"),
                       ("e", "s-", "e (A12)"), ("e_with_pm", "o-", r"e with $e_{\rm pm}$")):
        ax[1].plot(A, [max(r[k], 1e-5) for r in rows], mk, ms=4, label=lab)
    ax[1].plot(A, [abs(r["dR128"]) for r in rows], "k*-", ms=8, label=r"$|\Delta R|$")
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel("size")
    ax[1].legend(fontsize=7)
    ax[1].set_title(r"budget terms with the particle-mesh term")
    for k, mk, lab in (("absdR_over_e_with_pm", "o-", r"$|\Delta R|/e$ with $e_{\rm pm}$"),
                       ("absdR_over_e_m8_with_pm", "D-", r"$|\Delta R|/e$ with $e_{\rm pm}$ and M8")):
        ax[2].plot(A, [r[k] for r in rows], mk, label=lab)
    ax[2].plot(A, [abs(r["dR128"])/r["e"] for r in rows], "s:", c="0.5", label=r"$|\Delta R|/e$ (batch 71)")
    ax[2].axhline(1, c="k", lw=0.7)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel("ratio")
    ax[2].legend(fontsize=7)
    ax[2].set_title("departure against the budget")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"budget_pm.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
