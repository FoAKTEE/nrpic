#!/usr/bin/env python3
"""Figure and table of R2 (g3/amend entries 22-24): the finder's angular-grid offset at 400 M for both shift dampings
at both meshes. Polished re-searches (polish_probe.py) on grids A16 (lmax 8), A32 (16), A48 (24) of
G-8 / G-12u (pgrid run D-20261201-124242-d313a1c) and G-8-e1 / G-12u-e1 (runs given). Plotted: (A_l - A48)/A48
against lmax; printed: (A48 - A16)/M_AH per slice and the e1-minus-base difference of that offset.

Usage: r2_fig.py --base PROBES_JSON --e8 PROBES_JSON --e12 PROBES_JSON [--out DIR]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

LMAX = {"A16": 8, "A32": 16, "A48": 24}


def mass(r):
    return r["summary"]["mass"] if r.get("summary") else r["status"]["area_mass"]


def load(path, key):
    out = {}
    for r in json.load(open(path)):
        if key in os.path.basename(r["rst"]) and r["found"]:
            out[r["variant"]] = mass(r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--e8", required=True)
    ap.add_argument("--e12", required=True)
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S = {"G-8": load(a.base, "g3g8."), "G-12u": load(a.base, "g3g12u."),
         "G-8-e1": load(a.e8, "g3g8e1."), "G-12u-e1": load(a.e12, "g3g12ue1.")}
    J = {}
    for k, v in S.items():
        J[k] = dict(masses=v, off_48_16=(v["A48"] - v["A16"]) / v["A48"], step_32_16=v["A32"] - v["A16"],
                    step_48_32=v["A48"] - v["A32"])
    J["e1_minus_base_offset"] = {"M/8": J["G-8-e1"]["off_48_16"] - J["G-8"]["off_48_16"],
                                 "M/12": J["G-12u-e1"]["off_48_16"] - J["G-12u"]["off_48_16"]}
    with open(os.path.join(a.out, "r2_fig.json"), "w") as f:
        json.dump(J, f, indent=1)
    print(json.dumps(J, indent=1))
    import matplotlib
    matplotlib.use("Agg")
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    sty = {"G-8": ("C0", "o-"), "G-8-e1": ("C3", "o--"), "G-12u": ("C1", "s-"), "G-12u-e1": ("C5", "s--")}
    for k, (c, m) in sty.items():
        v = S[k]
        ls = [LMAX[x] for x in ("A16", "A32", "A48")]
        ax.plot(ls, [1e4 * (v[x] - v["A48"]) / v["A48"] for x in ("A16", "A32", "A48")], m, color=c, ms=4,
                label=f"{k}: (A48-A16)/M = {1e4 * J[k]['off_48_16']:.2f}e-4")
    ax.axhline(0, color="k", lw=0.4)
    ax.set_xlabel("finder lmax (ntheta = 2 lmax)")
    ax.set_ylabel("(M_AH(lmax) - M_AH(24)) / M_AH(24) [1e-4]")
    ax.set_title("R2: finder grid offset at 400 M, both shift dampings, M/8 and M/12", fontsize=9)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "r2_fig.png"), dpi=130)


if __name__ == "__main__":
    main()
