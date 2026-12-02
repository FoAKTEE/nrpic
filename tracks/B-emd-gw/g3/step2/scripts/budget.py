#!/usr/bin/env python3
"""Error budget of Delta R = R_rel^GR - R^{N,wave} (scope/SCOPE_G3.md A12 R1-R3, A13) as far as the
runs allow on 2026-12-02. Reads registered outputs only and writes budget.json and budget.png.

Terms per epoch a (0.028 member at a, 0.014 member at 2a):
  dR      Delta R on the analysis mesh ng 128 (and ng 64): GR step 1 (eta 1, 1 ppc, raw exact band,
          B-20261201-135554-ff56904) minus the check's reference lin128/lin64 (B-20261201-141229-a17e8db)
  ref_mesh    |R^{N,wave}(ng 128) - R^{N,wave}(ng 64)|, seed 1 (and seed 2 when given)
  ref_prop    5e-4 (W-a), ref_interp 1e-4 (W-b) (A12 R1, numbers of the check)
  ref_pm      Newtonian particle mesh 64^3 against 128^3: NOT RUN (pending)
  seed_N      |R^{N,wave}(seed 2) - R^{N,wave}(seed 1)|/sqrt 2 on ng 128: the Newtonian half only;
              e_seed of A12 R2 needs the GR seed-2 pair (q0158), so this is indicative, not e_seed
  mesh014     (1 + R_rel)|1/m(2a) - 1| with m = h_B(64^3, 8 ppc)/h_B(128^3, 1 ppc) at 0.014 (M64a/gd1):
              the 0.014 half of the mesh change of R_rel; e_M of A12 R3 needs M64b (q0158)
  slicing     |R_rel(volume lapse) - R_rel(conformal lapse)| (L4/L1' against S-a/gd1, step 2)
  shift       |R_rel(eta 2) - R_rel(eta 1)| (step 1): the eta leg, not the shift's presence
  particles   1e-5 (RE1: h_B at 0.014, 8 against 1 ppc); the 0.028 leg needs A2 (q0157)

With --step2b (read_step2b.py of batch 71, A2 and q0158 read) three measured terms enter:
  mesh_Rrel   |R_rel(64^3 pair M64b/M64a) - R_rel(128^3 pair S-a/gd1)| (A12 R3: e_M of both members,
              replaces the 0.014 half in e; e_conservative keeps the 0.014 half in quadrature as well)
  particles_028  |R_rel(8 ppc pair A2/gd8) - R_rel(1 ppc pair S-a/gd1)| (e_N at 0.028)
  seed        |Delta R(seed 2) - Delta R(seed 1)|/sqrt 2 on ng 128 (A12 R2, e_seed)

    python3 budget.py OUT --step2 DIR [--seed2 DIR] [--step2b DIR]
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
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
EPOCHS = (16.0, 25.0, 32.0, 49.0, 66.0)


def by_a(rows, key):
    return {float(r["a"]): r[key] for r in rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--step2", required=True)
    ap.add_argument("--seed2", default=None)
    ap.add_argument("--step2b", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    s1 = json.load(open(f"{S}/B-20261201-135554-ff56904/step1.json"))
    w1 = json.load(open(f"{S}/B-20261201-141229-a17e8db/own_wave.json"))
    s2 = json.load(open(os.path.join(a.step2, "step2.json")))
    gr = by_a(s1["R_rel"]["eta1"], "R_rel")
    gr2 = by_a(s1["R_rel"]["eta2"], "R_rel")
    r128, r64 = by_a(w1["variants"]["lin128"], "R"), by_a(w1["variants"]["lin64"], "R")
    w2 = None
    if a.seed2:
        w2 = json.load(open(os.path.join(a.seed2, "own_wave.json")))
        q128, q64 = by_a(w2["variants"]["lin128"], "R"), by_a(w2["variants"]["lin64"], "R")
    sd = {float(k): v for k, v in s2["verdict"]["L4-b"]["slicing_diff"].items()}
    mm = {float(x["a"]): x["raw"] for x in s2["same"].get("mesh 64/128 (M64a/gd1)", [])}
    b2 = None
    if a.step2b:
        b2 = json.load(open(os.path.join(a.step2b, "step2b.json")))["verdict"]
        fk = lambda d: {float(k): float(v) for k, v in d.items()}   # noqa: E731
        b_mesh = fk(b2["M64-c"]["mesh_change"])
        b_part = fk(b2["A2-c"]["diff_8_minus_1ppc"])
        b_seed = fk(b2["S2-b"]["e_seed"])
    rows = []
    for e in EPOCHS:
        r = {"a": e, "R_GR": gr[e], "R_wave128": r128[e], "R_wave64": r64[e],
             "dR128": gr[e] - r128[e], "dR64": gr[e] - r64[e]}
        t = {"ref_mesh_seed1": abs(r128[e] - r64[e]), "ref_prop": 5e-4, "ref_interp": 1e-4,
             "shift_eta": abs(gr2[e] - gr[e]), "particles_014": 1e-5}
        if w2:
            r["R_wave128_seed2"], r["R_wave64_seed2"] = q128[e], q64[e]
            t["ref_mesh_seed2"] = abs(q128[e] - q64[e])
            t["seed_N_indicative"] = abs(q128[e] - r128[e])/np.sqrt(2)
        if e in sd:
            t["slicing_lapse"] = abs(sd[e])
        if 2*e in mm:
            t["mesh014_half"] = (1 + gr[e])*abs(1/mm[2*e] - 1)
        if b2:
            if e in b_mesh:
                t["mesh_Rrel_64_128"] = abs(b_mesh[e])
            if e in b_part:
                t["particles_028"] = abs(b_part[e])
            if e in b_seed:
                t["seed"] = b_seed[e]
        r["terms"] = t
        ref_mesh = max(t["ref_mesh_seed1"], t.get("ref_mesh_seed2", 0))
        mesh = t.get("mesh_Rrel_64_128", t.get("mesh014_half", 0))
        avail = [ref_mesh, t["ref_prop"], t["ref_interp"], t["shift_eta"], t["particles_014"],
                 t.get("slicing_lapse", 0), mesh, t.get("particles_028", 0), t.get("seed", 0)]
        r["e_measured_quadrature"] = float(np.sqrt(sum(x*x for x in avail)))
        r["e_conservative"] = float(np.sqrt(r["e_measured_quadrature"]**2
                                            + (t.get("mesh014_half", 0)**2 if "mesh_Rrel_64_128" in t else 0)))
        r["largest_term"] = max(((k, v) for k, v in t.items()), key=lambda kv: kv[1])[0]
        r["e_with_seedN"] = float(np.sqrt(r["e_measured_quadrature"]**2 + t.get("seed_N_indicative", 0)**2))
        r["pending"] = ["ref_pm (Newtonian 64^3 PM leg, processors, not run)"]
        if not b2:
            r["pending"] += ["e_seed (GR seed-2 pair S2a/S2b, q0158)",
                             "e_M(0.028) and the 64/128 change of R_rel (M64b, q0158)",
                             "particles at 0.028 (A2, q0157)"]
        r["absdR_over_e"] = abs(r["dR128"])/r["e_measured_quadrature"]
        rows.append(r)
        print(e, {k: round(v, 4) for k, v in t.items()}, "dR128", round(r["dR128"], 4),
              "e", round(r["e_measured_quadrature"], 4), "e_cons", round(r["e_conservative"], 4),
              "largest", r["largest_term"], flush=True)
    json.dump({"rows": rows}, open(os.path.join(a.out, "budget.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    A = [r["a"] for r in rows]
    ax[0].plot(A, [abs(r["dR128"]) for r in rows], "ko-", lw=1.6, label=r"$|\Delta R|$, ng 128 (seed 1, 1 ppc)")
    ax[0].plot(A, [abs(r["dR64"]) for r in rows], "k^:", label=r"$|\Delta R|$, ng 64")
    keys = [("ref_mesh_seed1", "reference: analysis mesh (seed 1)"), ("ref_mesh_seed2", "reference: analysis mesh (seed 2)"),
            ("seed_N_indicative", "Newtonian seed scatter / sqrt2 (indicative)"), ("slicing_lapse", "slicing (volume - conformal lapse)"),
            ("mesh014_half", "mesh 64/128, 0.014 half"), ("shift_eta", r"shift leg ($\eta$ 2 - 1)"),
            ("mesh_Rrel_64_128", r"mesh: 64/128 change of $R_{\rm rel}$ (M64b)"),
            ("particles_028", r"particles: 8/1 ppc change of $R_{\rm rel}$ (A2)"),
            ("seed", r"$e_{\rm seed}$ on $\Delta R$ (S2a/S2b)")]
    for k, lab in keys:
        v = [r["terms"].get(k) for r in rows]
        if any(x is not None for x in v):
            ax[0].plot([x for x, y in zip(A, v) if y is not None], [y for y in v if y is not None], "s--", ms=4, lw=0.9, label=lab)
    ax[0].plot(A, [r["e_measured_quadrature"] for r in rows], "-", c="C3", lw=2, label="e (measured terms, quadrature)")
    ax[0].set_yscale("log")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel("size")
    ax[0].legend(fontsize=6.5)
    ax[0].set_title(r"error budget of $\Delta R$" + (" (batch 71)" if b2 else " (batch 60)"))
    ax[1].plot(A, [r["R_GR"] for r in rows], "ko-", label=r"$R_{\rm rel}^{\rm GR}$ (driver, 1 ppc)")
    ax[1].plot(A, [r["R_wave128"] for r in rows], "s--", label=r"$R^{N,\rm wave}$ seed 1, ng 128")
    if w2:
        ax[1].plot(A, [r["R_wave128_seed2"] for r in rows], "d--", label=r"$R^{N,\rm wave}$ seed 2, ng 128")
    ax[1].fill_between(A, [r["R_wave128"] - r["e_measured_quadrature"] for r in rows],
                       [r["R_wave128"] + r["e_measured_quadrature"] for r in rows], color="0.85", label="seed-1 reference +- e")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"$R_{\rm rel}$ in the band $n \leq 8$")
    ax[1].legend(fontsize=7)
    ax[1].set_title("GR against the Newtonian wave reference")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "budget.png"), dpi=130)


if __name__ == "__main__":
    main()
