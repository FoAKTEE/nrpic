#!/usr/bin/env python3
"""NRCOSMO2 initial data of one benchmark run (bench/README.md, section 2).

    python3 make_bench_data.py OUT_FILE --profile G|Q1 --amp A [--n 64] [--rm 10] [--box 92] [--eps 0.1]
                               [--workers 8]

Units G = c = 1, a_i = 1; peak at the origin, a cell corner of every level; box [-box/2, box/2)^3; values
at the cell centres of an n^3 file mesh (n = root cells times 2^p); periodic images summed out to 6 r_m.
  G   zeta = A exp(-r^2/r_m^2), r the conformally flat coordinate; H_i = 1/(eps r_m)
      (Ning et al.: eps = 0.1 in the coordinate r_m).
  Q1  the q = 1 family of collapse/qfamily.py at C(r_m) = A (Escriva's delta_m); H_i = 1/(eps rbar_m) with
      rbar_m = r_m e^{zeta(r_m)} the areal radius (Escriva: eps = 0.1 in the areal r_m).
Data: collapse/radiation_id.py, order "full" (second-order growing mode on K = -3H, fluid from the
constraints). Prints one JSON line; the deck must be given problem/hubble = the printed "hubble".
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PBH, "collapse"))
import qfamily as qf          # noqa: E402
import radiation_id as rid    # noqa: E402
import nrcosmo2 as nc         # noqa: E402


def lay(fun, n, L, r_m, rcut=6.0):
    """fun(r/r_m) at the cell centres of [-L/2, L/2)^3, images +-1 (as collapse make_c1_inputs.peak_zeta)."""
    x = (np.arange(n) + 0.5) * (L / n) - 0.5 * L
    out = np.zeros((n, n, n))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                rr = np.sqrt((x[:, None, None] - a * L) ** 2 + (x[None, :, None] - b * L) ** 2
                             + (x[None, None, :] - c * L) ** 2)
                m = rr < rcut * r_m
                out[m] += fun(rr[m] / r_m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--profile", choices=("G", "Q1"), required=True)
    ap.add_argument("--amp", type=float, required=True)
    ap.add_argument("--n", type=int, default=64)
    ap.add_argument("--rm", type=float, default=10.0)
    ap.add_argument("--box", type=float, default=92.0)
    ap.add_argument("--eps", type=float, default=0.1)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    rec = dict(profile=a.profile, amp=a.amp, n=a.n, r_m=a.rm, box=a.box, eps=a.eps)
    if a.profile == "G":
        fun = lambda x: a.amp * np.exp(-x * x)
        zm = a.amp / np.e
        H = 1.0 / (a.eps * a.rm)
        s = 2.0 * a.amp / np.e
        rec.update(C_rm=(2.0 / 3.0) * (1.0 - (1.0 - s) ** 2), Cl_rm=(4.0 / 3.0) * s, zeta0=a.amp)
    else:
        t = qf.table(1.0, a.amp)
        spl = CubicSpline(t["r"], t["zeta"])
        rend = float(t["r"][-1])
        fun = lambda x: np.where(x < rend, spl(np.minimum(x, rend)), 0.0)
        zm = float(spl(1.0))
        H = 1.0 / (a.eps * a.rm * np.exp(zm))
        rec.update(C_rm=a.amp, Cl_rm=(4.0 / 3.0) * (1.0 - np.sqrt(1.0 - 1.5 * a.amp)), zeta0=float(t["zeta"][0]))
    rec.update(zeta_rm=zm, rbar_m_over_r_m=float(np.exp(zm)), hubble=H, eps_zeta_coordinate=1.0 / (H * a.rm),
               eps_areal=1.0 / (H * a.rm * np.exp(zm)))
    zeta = lay(fun, a.n, a.box, a.rm)
    d = rid.radiation_id(zeta, a.box, H, order="full", workers=a.workers)
    rb = d["rho_b"]
    rec.update(rho_b=rb, E_over_rhob_min=float(d["E"].min() / rb), E_over_rhob_max=float(d["E"].max() / rb),
               rho_min=float(d["rho"].min()), psi_max=float(d["psi"].max()), W_max=float(d["W"].max()))
    nc.write_data(a.out, d)
    rec.update(file=os.path.abspath(a.out), sha256=nc.sha256(a.out), seconds=time.time() - t0)
    print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
