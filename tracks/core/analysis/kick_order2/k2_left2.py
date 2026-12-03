"""Pattern of what noise_kick_consistent leaves of M at early times (members CD1, CD2):
correlation of the leftover (M minus the source-free reference) with candidate fields.

    python3 k2_left2.py <dir of CD1 CD2> <out>
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
import k2_tensor as kt                    # noqa: E402


def parts(m, kap):
    mh = np.stack([np.fft.fftn(m[a]) for a in range(3)])
    k2s = (kap*kap).sum(axis=0)
    k2s = np.where(k2s > 0.0, k2s, 1.0)
    lon = kap*((kap*mh).sum(axis=0)/k2s)[None]
    tra = mh - lon
    return (np.stack([np.fft.ifftn(lon[a]).real for a in range(3)]),
            np.stack([np.fft.ifftn(tra[a]).real for a in range(3)]))


def main():
    runs, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    h = kt.DECK["length"]/kt.DECK["nroot"]
    ng = kt.DECK["nghost"]
    kap = k2.kappa(kt.DECK["nroot"], h, ng)
    v, dv = sf.potential("inflection", lam=kt.DECK["lam"], vev=kt.DECK["vev"])
    res = {}
    for name in ("CD1", "CD2"):
        dumps = [sf.read_dump(f) for f in
                 sorted(glob.glob(os.path.join(runs, name, "*.sf.?????.dump")))]
        t_out = [d["time"] for d in dumps]
        t_nodes, _ = kt.nodes(t_out, 0.005)
        tf = k2.TensorField(v, dv, kt.DECK["phi0"], kt.DECK["pi0"], kt.MODES,
                            kt.DECK["seed"], kt.DECK["nroot"], kt.DECK["length"],
                            kt.DECK["nmax2"], t_nodes)
        ps = k2.predict_momentum(tf, t_out, kicks=False)
        pf = k2.predict_momentum(tf, t_out, kicks=True)
        rows = []
        for d in dumps[1:]:
            t = d["time"]
            _, _, mm = kt.dump_fields(d)
            left = mm - ps[t]["M"]
            _, left_t = parts(left, kap)
            left_l, _ = parts(left, kap)
            j = int(np.argmin(np.abs(tf.t - t)))
            hh, aa, ss = tf.fields(j)
            cand = {
                "J[H,s]": k2.momentum_quadratic(hh, ss, h, ng),
                "Q[H,a]": k2.momentum_quadratic(hh, aa, h, ng),
                "kick part without option": pf[t]["M"] - ps[t]["M"],
                "slice part": ps[t]["M"],
                "Lam of the reference with kicks": pf[t]["Lam"],
                "Lam of the slice-only reference": ps[t]["Lam"],
            }
            row = dict(time=t, rms_left=float(np.sqrt((left**2).sum(axis=0).mean())),
                       rms_left_T=float(np.sqrt((left_t**2).sum(axis=0).mean())),
                       rms_left_L=float(np.sqrt((left_l**2).sum(axis=0).mean())))
            for key, c in cand.items():
                _, ct = parts(c, kap)
                cmp_ = k2.compare(left_t, ct)
                row[key] = dict(corr=cmp_["corr"], left_over_cand=cmp_["ratio"])
            rows.append(row)
        res[name] = rows
        print(name)
        for r in rows:
            print("  t %.3f  leftover rms %.3e (T %.3e, L %.3e)" % (
                r["time"], r["rms_left"], r["rms_left_T"], r["rms_left_L"]))
            for key in cand:
                print("      vs transverse part of %-34s corr %+.4f  ratio %.4f" % (
                    key, r[key]["corr"], r[key]["left_over_cand"]))
    with open(os.path.join(out, "k2_left2.json"), "w") as fp:
        json.dump(res, fp, indent=1)


if __name__ == "__main__":
    main()
