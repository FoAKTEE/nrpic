#!/usr/bin/env python3
"""Mode files of the card check of the tensor sources: scalar and tensor mode functions
of the quadratic and the inflection case for nmax2 = 1024 (128^3 cells, k_max/dk = 32).

    python3 make_card_case.py OUTDIR [--nmax2 1024]

Scalar: nrpic.sf_inflation.code_case with Bunch-Davies data at k/(aH) = 100 (the choice
of the production decks); tensor: nrpic.sf_tensor.code_modes at k/(aH) = 200.  Writes
OUTDIR/{sr,usr}_modes_n<nmax2>.txt, OUTDIR/{sr,usr}_tmodes_n<nmax2>.txt, summary.json."""
import argparse
import concurrent.futures as cf
import os

import common
from common import inf, np, st


def one(job):
    tag, out, nmax2 = job
    model = inf.quadratic_model() if tag == "sr" else inf.inflection_model()
    case = inf.code_case(model, nmax2, kstart=100.0)
    hs = case["h_star_planck"]
    inf.write_mode_file(os.path.join(out, f"{tag}_modes_n{nmax2}.txt"), case["n2"],
                        case["R"], case["dR"],
                        header=f"{case['model']} case, code units, H*/Mpl = {hs:.10e}, "
                               f"kstart = 100")
    c = st.code_modes(model, nmax2, kstart=200.0, background=case["background"])
    st.write_mode_file(os.path.join(out, f"{tag}_tmodes_n{nmax2}.txt"), c["n2"], c["h"],
                       c["dh"], header=f"{case['model']} case, tensor mode functions, "
                       f"code units, H*/Mpl = {hs:.10e}, kstart = 200")
    k = 2.0*np.pi*np.sqrt(case["n2"])/case["length"]
    return tag, dict(nshell=int(case["n2"].size), phi0=case["phi0"], pi0=case["pi0"],
                     h_star_planck=hs,
                     P_R_first_last=[float(k[0]**3*abs(case["R"][0])**2/(2*np.pi**2)),
                                     float(k[-1]**3*abs(case["R"][-1])**2/(2*np.pi**2))],
                     P_t_first_last=[float(2*k[0]**3*abs(c["h"][0])**2/np.pi**2),
                                     float(2*k[-1]**3*abs(c["h"][-1])**2/np.pi**2)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--nmax2", type=int, default=1024)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with cf.ProcessPoolExecutor(max_workers=2) as pool:
        res = dict(pool.map(one, [("sr", a.out, a.nmax2), ("usr", a.out, a.nmax2)]))
    common.dump_json(res, os.path.join(a.out, "summary.json"))
    print(res)


if __name__ == "__main__":
    main()
