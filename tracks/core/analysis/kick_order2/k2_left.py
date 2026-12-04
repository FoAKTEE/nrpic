"""What the option noise_kick_consistent leaves of the momentum constraint (tensor-only
pair CKP, CKM against U32TO, K0M): longitudinal and transverse parts of the leftover, and
the even part of H against the source-free reference.

    python3 k2_left.py <U32TO dir> <dir of K0M> <dir of CKP CKM> <out>
"""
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
import k2_option as ko                    # noqa: E402


def split(m, kap):
    """rms of the longitudinal and transverse parts of a vector field [3][N, N, N]."""
    mh = np.stack([np.fft.fftn(m[a]) for a in range(3)])
    k2s = (kap*kap).sum(axis=0)
    k2s = np.where(k2s > 0.0, k2s, 1.0)
    lon = kap*((kap*mh).sum(axis=0)/k2s)[None]
    tra = mh - lon
    n = m[0].size
    # the box mean (wave vector zero) belongs to neither part: no divergence of a tensor
    # field of the periodic box has a mean, so no correction can cancel it; and the wave
    # vectors where the first-difference symbol of every direction vanishes
    null = ((kap*kap).sum(axis=0) == 0.0)
    zero = float(np.sqrt((np.abs(tra[:, null])**2).sum()/n**2))
    tra = np.where(null[None], 0.0, tra)
    return (float(np.sqrt((np.abs(lon)**2).sum()/n**2)),
            float(np.sqrt((np.abs(tra)**2).sum()/n**2)), zero,
            float(np.sqrt(sum(m[a].mean()**2 for a in range(3)))))


def main():
    u32to, k0dir, kdir, out = sys.argv[1:5]
    os.makedirs(out, exist_ok=True)
    pairs = {"off": (ko.load(u32to), ko.load(os.path.join(k0dir, "K0M"))),
             "on": (ko.load(os.path.join(kdir, "CKP")), ko.load(os.path.join(kdir, "CKM")))}
    cycles = sorted(set.intersection(*[set(d) for p in pairs.values() for d in p]))
    h = kt.DECK["length"]/kt.DECK["nroot"]
    kap = k2.kappa(kt.DECK["nroot"], h, kt.DECK["nghost"])
    t_out = [pairs["off"][0][c]["time"] for c in cycles]
    t_nodes, _ = kt.nodes(t_out, 0.01)
    v, dv = sf.potential("inflection", lam=kt.DECK["lam"], vev=kt.DECK["vev"])
    tf = k2.TensorField(v, dv, kt.DECK["phi0"], kt.DECK["pi0"], kt.MODES, kt.DECK["seed"],
                        kt.DECK["nroot"], kt.DECK["length"], kt.DECK["nmax2"], t_nodes)
    ps = k2.predict_momentum(tf, t_out, kicks=False)
    rows = []
    for c in cycles:
        t = pairs["off"][0][c]["time"]
        row = dict(time=t)
        for key, (dp, dm) in pairs.items():
            _, _, mp = kt.dump_fields(dp[c])
            _, _, mm = kt.dump_fields(dm[c])
            me = 0.5*(mp + mm)
            he = 0.5*(dp[c]["fields"]["H"] + dm[c]["fields"]["H"])
            he = he - he.mean()
            left = me - ps[t]["M"]
            (row["lon_" + key], row["tra_" + key], row["null_" + key],
             row["mean_" + key]) = split(left, kap)
            hs = ps[t]["H"] - ps[t]["H"].mean()
            ch = k2.compare(hs, he)
            row["H_rms_" + key] = float(np.sqrt((he**2).mean()))
            row["H_corr_" + key], row["H_ratio_" + key] = ch["corr"], ch["ratio"]
        row["H_slice_rms"] = float(np.sqrt(((ps[t]["H"] - ps[t]["H"].mean())**2).mean()))
        rows.append(row)
    with open(os.path.join(out, "k2_left.json"), "w") as fp:
        json.dump(rows, fp, indent=1)
    print("  time  kick part of M, box mean |<M>| and all wave vectors without gradient:"
          " off (mean, null)  on (mean, null)")
    for r in rows:
        print("%6.3f  %.3e %.3e   %.3e %.3e" % (r["time"], r["mean_off"], r["null_off"],
                                                r["mean_on"], r["null_on"]))
    print("  time  kick part of M: lon off  tra off | lon on   tra on  | even H: off  on"
          "  slice-only ref | on vs ref: corr ratio")
    for r in rows:
        print("%6.3f  %.3e %.3e | %.3e %.3e | %.3e %.3e %.3e | %.4f %.4f" % (
            r["time"], r["lon_off"], r["tra_off"], r["lon_on"], r["tra_on"], r["H_rms_off"],
            r["H_rms_on"], r["H_slice_rms"], r["H_corr_on"], r["H_ratio_on"]))


if __name__ == "__main__":
    main()
