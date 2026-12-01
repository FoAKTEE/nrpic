#!/usr/bin/env python3
"""Figure and table of the polished re-searches of g3/amend entry 14 (decision 0057 item 3; SCOPE_G3 A3).

(a) area mass on the angular grids lmax 8, 16, 24 (ntheta 16, 32, 48) of G-8 and G-12u at 400 M, relative to
the finest grid; (b) the A16 masses of the vacuum controls V-1L4, V-1L, V-1L16 at 200 M minus 1 against cells per M,
with FP's tight values (run D-20261124-130935-fdca920) beside them.

Usage: probe_fig.py --pgrid PROBES_JSON --pvac PROBES_JSON [--out DIR]
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

FP = {4: 0.990906907, 8: 1.000993357, 16: 0.999797593}
LMAX = {"A16": 8, "A32": 16, "A48": 24}


def mass(r):
    return r["summary"]["mass"] if r.get("summary") else r["status"]["area_mass"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pgrid", required=True)
    ap.add_argument("--pvac", required=True)
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    J = {"grid": {}, "vac": {}}
    for r in json.load(open(a.pgrid)):
        base = os.path.basename(r["rst"]).split(".")[0]
        J["grid"].setdefault(base, {})[r["variant"]] = dict(found=r["found"], exit=r["exit"], mass=mass(r),
                                                            time=r["status"]["time"] if r["status"] else None,
                                                            flow=r["status"]["flow_iterations"] if r["status"] else None)
    for base, d in J["grid"].items():
        ref = d.get("A48", d.get("A32"))["mass"]
        for v in d.values():
            v["rel_to_finest"] = v["mass"] / ref - 1.0
        if "A16" in d and "A32" in d:
            d["rel_A32_minus_A16"] = (d["A32"]["mass"] - d["A16"]["mass"]) / d["A16"]["mass"]
        if "A32" in d and "A48" in d:
            d["rel_A48_minus_A32"] = (d["A48"]["mass"] - d["A32"]["mass"]) / d["A32"]["mass"]
    for r in json.load(open(a.pvac)):
        base = os.path.basename(r["rst"]).split(".")[0]
        x = {"v1l4": 4, "v1l": 8, "v1l16": 16}[base]
        J["vac"][str(x)] = dict(run=r["run"], found=r["found"], exit=r["exit"], mass=mass(r), fp_tight=FP[x],
                                polished_minus_tight=mass(r) - FP[x], offset=mass(r) - 1.0)
    with open(os.path.join(a.out, "probe_fig.json"), "w") as f:
        json.dump(J, f, indent=1)
    print(json.dumps(J, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.8))
    A = ax[0]
    for base, c in (("g3g8", "C0"), ("g3g12u", "C1")):
        d = J["grid"].get(base, {})
        vs = [v for v in ("A16", "A32", "A48") if v in d]
        A.plot([LMAX[v] for v in vs], [1e4 * d[v]["rel_to_finest"] for v in vs], "o-", color=c,
               label={"g3g8": "G-8 (M/8) at 400 M", "g3g12u": "G-12u (M/12) at 400 M"}[base])
    A.axhline(0, color="k", lw=0.4)
    A.set_xlabel("lmax of the finder (ntheta = 2 lmax)")
    A.set_ylabel("M_AH / M_AH(finest) - 1  [1e-4]")
    A.set_xticks([8, 16, 24])
    A.legend(fontsize=7)
    A.set_title("(a) polished re-search of one slice on three grids", fontsize=9)
    B = ax[1]
    xs = sorted(int(k) for k in J["vac"])
    B.plot(xs, [1e3 * J["vac"][str(x)]["offset"] for x in xs], "o-", color="C0", label="polished A16, core-v0.10")
    B.plot(list(FP), [1e3 * (v - 1.0) for v in FP.values()], "x", color="k", ms=7, label="tight A16 (FP, G2)")
    B.axhline(0, color="k", lw=0.4)
    B.set_xscale("log", base=2)
    B.set_xticks([4, 8, 16])
    B.set_xticklabels(["4", "8", "16"])
    B.set_xlabel("cells per M at the horizon (vacuum control at 200 M)")
    B.set_ylabel("M_AH - 1  [1e-3 M]")
    B.legend(fontsize=7)
    B.set_title("(b) vacuum offsets of A3", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "probe_fig.png"), dpi=130)


if __name__ == "__main__":
    main()
