"""Inputs of validation step V2 (spherical thresholds): the threshold table of the family and NRCOSMO2
files for given (q, C_m/delta_c) (collapse/JOURNAL.md entry 12).

    python3 make_v2_inputs.py OUT --cases 1:0.95,1:1.05,3:0.95,3:1.05 [--n 256] [--xm 0.1] [--box 9.2]

Units H_i = 1, a_i = 1; r_m = 1/xm; box [-L/2, L/2)^3, L = box r_m; peak at the origin.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_c1_inputs as mc          # noqa: E402  (peak_zeta, patch_constraints; sets the module paths)
import radiation_id as rid           # noqa: E402
import qfamily as qf                 # noqa: E402
import threshold as th               # noqa: E402
import nrcosmo2 as nc                # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--cases", default="")
    ap.add_argument("--n", type=int, default=256)
    ap.add_argument("--xm", type=float, default=0.1)
    ap.add_argument("--box", type=float, default=9.2)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {"table": []}
    for q in (0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0):
        dc = float(th.delta_c(q))
        t = qf.table(q, dc)
        res["table"].append(dict(q=q, delta_c=dc, averaged=qf.averaged(q, dc), zeta0=float(t["zeta"][0]),
                                 R_m_over_r_m=float(t["R_m"]), room_to_type2=(2.0 / 3.0) / dc))
    print(json.dumps(res["table"], indent=1), flush=True)
    r_m = 1.0 / a.xm
    L = a.box * r_m
    res["files"] = []
    for case in [c for c in a.cases.split(",") if c]:
        q, fac = (float(v) for v in case.split(":"))
        dc = float(th.delta_c(q))
        tab = qf.table(q, fac * dc)
        zeta = mc.peak_zeta(tab, a.n, L, r_m)
        d = rid.radiation_id(zeta, L, 1.0, order="full", workers=a.workers)
        e = dict(q=q, fac=fac, C_m=fac * dc, n=a.n, r_m=r_m, L=L, zeta0=float(tab["zeta"][0]), R_m_over_r_m=float(tab["R_m"]),
                 max_psi=float(d["psi"].max()), min_E_over_rhob=float(d["E"].min() / d["rho_b"]),
                 max_E_over_rhob=float(d["E"].max() / d["rho_b"]))
        for name, centre, hf in (("centre_L4", (0.0, 0.0, 0.0), L / 1024), ("centre_L2", (0.0, 0.0, 0.0), L / 256),
                                 ("at_rm_L2", (r_m, 0.0, 0.0), L / 256)):
            e["interp_" + name] = mc.patch_constraints(d, a.n, L, centre, hf)
        fn = os.path.join(a.out, f"v2_q{q:g}_c{fac:.4f}_n{a.n}.nrcosmo2")
        nc.write_data(fn, d)
        e["file"], e["sha256"] = os.path.basename(fn), nc.sha256(fn)
        res["files"].append(e)
        print(json.dumps(e), flush=True)
        del d, zeta
        json.dump(res, open(os.path.join(a.out, "v2_inputs.json"), "w"), indent=1)
    json.dump(res, open(os.path.join(a.out, "v2_inputs.json"), "w"), indent=1)
    with open(os.path.join(a.out, "SHA256SUMS"), "w") as f:
        for e in res["files"]:
            f.write(f"{e['sha256']}  {e['file']}\n")


if __name__ == "__main__":
    main()
