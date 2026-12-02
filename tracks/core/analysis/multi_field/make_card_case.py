"""Mode files of the card check of the multi-field branch: the two rolling quadratic
fields of problems/scalar/mf_double_quadratic.athinput (make_cases.py, case dq) with the
shells up to |n|^2 = nmax2 (default 256), for 64^3 and 128^3 meshes, and the tensor mode
functions on the same background.

  python3 make_card_case.py <outdir> [nmax2]
"""
import os
import sys

import numpy as np

import make_cases as mc
from make_cases import inf, sm


def main():
    out = sys.argv[1]
    nmax2 = int(sys.argv[2]) if len(sys.argv) > 2 else 256
    os.makedirs(out, exist_ok=True)
    n2 = inf.shells(nmax2)
    u, du, info = mc.case_dq(n2)
    # the background must be that of the committed deck
    ref = mc.json.load(open(os.path.join(mc.HERE, "cases.json")))["dq"]
    assert np.allclose(info["phi0"], ref["phi0"], rtol=1e-13, atol=0.0)
    assert np.allclose(info["pi0"], ref["pi0"], rtol=1e-13, atol=0.0)
    sm.write_mode_file(os.path.join(out, f"mf_dq_modes_n{nmax2}.txt"), n2, u, du,
                       "two quadratic fields of mf_double_quadratic.athinput, shells up "
                       f"to {nmax2} (make_card_case.py)")
    inf.write_mode_file(os.path.join(out, f"mf_dq_tmodes_n{nmax2}.txt"), n2,
                        mc.case_dq.tensor[0], mc.case_dq.tensor[1],
                        "tensor mode functions on the background of "
                        f"mf_double_quadratic.athinput, shells up to {nmax2}")
    print(len(n2), "shells; embed difference", mc.case_dq.embed)


if __name__ == "__main__":
    main()
