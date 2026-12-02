"""The sizes that <scalar_field> noise_kick_consistent_report prints at its first call
(t = 0, the slice), recomputed with the Python reference from the t = 0 dump of the run and
the reference's kick field: a check of scalar_field_kick2.cpp against sf_kick2.py.

    python3 k2_report.py <run directory with usr.sf.00000.dump and athena.log> <out>
"""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
import k2_tensor as kt                    # noqa: E402


def main():
    rundir, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    h = kt.DECK["length"]/kt.DECK["nroot"]
    ng = kt.DECK["nghost"]
    d = sf.read_dump(os.path.join(rundir, "usr.sf.00000.dump"))
    f = d["fields"]
    gt, at, _ = kt.dump_fields(d)
    v, dv = sf.potential("inflection", lam=kt.DECK["lam"], vev=kt.DECK["vev"])
    tf = k2.TensorField(v, dv, kt.DECK["phi0"], kt.DECK["pi0"], kt.MODES, kt.DECK["seed"],
                        kt.DECK["nroot"], kt.DECK["length"], kt.DECK["nmax2"], [0.0, 0.01])
    _, _, ss = tf.fields(0)
    gu = np.moveaxis(np.linalg.inv(np.moveaxis(k2.full(gt), (0, 1), (-2, -1))), (-2, -1),
                     (0, 1))
    tr = np.einsum("ab...,ab...->...", gu, k2.full(ss))
    sp = ss - gt*tr/3.0
    at_uu = np.einsum("ac...,bd...,cd...->ab...", gu, gu, k2.full(at))
    jh = -2.0*np.einsum("ab...,ab...->...", at_uu, k2.full(sp))
    ck = -0.75*jh/f["K"]
    _, mop, _ = k2.adm_constraints(gt, sp, f["chi"], ck, 0.0, None, h, ng)
    _, ca = k2.consistent_kick_correction(mop, np.zeros_like(jh), 1.0, h, ng)
    cam = k2.full(ca)
    py = dict(JH=float(np.sqrt((jh**2).mean())), cK=float(np.sqrt((ck**2).mean())),
              Ja=float(np.sqrt((mop**2).sum(axis=0).mean())),
              cA=float(np.sqrt((cam**2).sum(axis=(0, 1)).mean())))
    # residual of the Python correction under the full operator
    _, res, _ = k2.adm_constraints(gt, sp + ca, f["chi"], ck, 0.0, None, h, ng)
    py["residual_full_operator"] = float(np.sqrt((res**2).sum(axis=0).mean()))
    code = None
    with open(os.path.join(rundir, "athena.log")) as fp:
        for line in fp:
            if "noise_kick_consistent  time" in line:
                x = [float(v) for v in re.findall(r"[-+]?\d\.\d+e[-+]\d+", line)]
                code = dict(time=x[0], JH=x[1], cK=x[2], Ja=x[3], cA=x[4])
                break
    out_d = dict(python=py, code=code)
    if code:
        out_d["rel"] = {k: abs(code[k] - py[k])/py[k] for k in ("JH", "cK", "Ja", "cA")}
    with open(os.path.join(out, "k2_report.json"), "w") as fp:
        json.dump(out_d, fp, indent=1)
    print(json.dumps(out_d, indent=1))


if __name__ == "__main__":
    main()
