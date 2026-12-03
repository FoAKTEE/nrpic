#!/usr/bin/env python3
"""Error budget of Delta R with M8 beside it (batch 72). Reads the budget of batch 71
(B-20261202-232541-75df202/budget.json) and the M8 reading (read_m8.py --final, m8_final.json) and adds
the 128 -> 256 mesh change of the 0.014 member at 8 ppc, the term A12 R3 estimated from 64 -> 128 only:

    mesh014_256 = (1 + R_GR(a)) |1/m(2a) - 1|,   m = h_B(M8, 256^3)/h_B(q0107, 128^3), raw exact band,

m(2a) log-interpolated in a between M8's integer-t dumps. The term is shown beside e (A12 defines e;
it is not changed here) and as e_m8 = sqrt(e^2 + mesh014_256^2). Writes budget_m8.json, budget_m8.png.

    python3 budget_m8.py OUT M8_READING_DIR
"""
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


def main():
    out, m8dir = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    b = json.load(open(f"{S}/B-20261202-232541-75df202/budget.json"))["rows"]
    m8 = json.load(open(os.path.join(m8dir, "m8_final.json")))["rows"]
    pts = sorted((r["a"], r["G32_amp_ratio_M8_q0107"]) for r in m8 if "G32_amp_ratio_M8_q0107" in r)
    la = np.log([p[0] for p in pts])
    mv = np.array([p[1] for p in pts])
    rows = []
    for r in b:
        a = r["a"]
        m2a = float(np.interp(np.log(2*a), la, mv))
        term = (1 + r["R_GR"])*abs(1/m2a - 1)
        e = r["e_measured_quadrature"]
        dR = abs(r["dR128"])
        row = {"a": a, "m_256_128_at_2a": m2a, "mesh014_256": term,
               "mesh014_half_64_128": r["terms"]["mesh014_half"], "mesh_Rrel_64_128": r["terms"]["mesh_Rrel_64_128"],
               "e": e, "e_conservative": r["e_conservative"], "e_m8": float(np.hypot(e, term)),
               "absdR": dR, "absdR_over_e": dR/e, "absdR_over_e_m8": dR/float(np.hypot(e, term)),
               "pending": "ref_pm (Newtonian 64^3 PM leg, B-20261203-030147-148a354, running)"}
        rows.append(row)
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}), flush=True)
    json.dump({"rows": rows, "inputs": [f"{S}/B-20261202-232541-75df202/budget.json",
                                         os.path.join(m8dir, "m8_final.json")]},
              open(os.path.join(out, "budget_m8.json"), "w"), indent=1)
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    A = [r["a"] for r in rows]
    for k, mk, lab in (("absdR", "ko-", r"$|\Delta R|$ (ng 128, seed 1)"), ("e", "s-", "e (A12, measured terms)"),
                       ("e_conservative", "s--", "e conservative"), ("e_m8", "D-", "e with the M8 term"),
                       ("mesh014_256", "^-", "M8: mesh 128/256, 0.014 member at 2a"),
                       ("mesh014_half_64_128", "v:", "mesh 64/128, 0.014 half"),
                       ("mesh_Rrel_64_128", "x:", r"mesh 64/128 of $R_{\rm rel}$")):
        ax[0].plot(A, [max(r[k], 1e-5) for r in rows], mk, label=lab, ms=4)
    ax[0].set_xscale("log")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("a")
    ax[0].set_ylabel("size")
    ax[0].legend(fontsize=7)
    ax[0].set_title(r"budget of $\Delta R$ with M8 (PM term pending)")
    ax[1].plot(A, [r["absdR_over_e"] for r in rows], "s-", label=r"$|\Delta R|/e$")
    ax[1].plot(A, [r["absdR_over_e_m8"] for r in rows], "D-", label=r"$|\Delta R|/e_{\rm M8}$")
    ax[1].axhline(1, c="k", lw=0.7)
    ax[1].axhline(3, c="k", lw=0.7, ls=":")
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel("ratio")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "budget_m8.png"), dpi=130)


if __name__ == "__main__":
    main()
