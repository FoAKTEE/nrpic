#!/usr/bin/env python3
"""draws (JOURNAL entry 2): paired differences of the local coefficients and the tail counts per ensemble at N_f,
from the seed_<i>.json files that draws_read.py (dn_read.seed_job) wrote. o = independent, f = pair.

    draws_extra.py OUT --read <draws_read run dir>
"""
import argparse
import json
import os

import numpy as np


def agg(x):
    x = np.asarray(x, float)
    return dict(mean=float(x.mean()), se=float(x.std(ddof=1) / np.sqrt(x.size)), values=x.tolist())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--read", required=True)
    a = ap.parse_args()
    seeds = [json.load(open(os.path.join(a.read, f"seed_{i}.json"))) for i in range(8)]
    last = [s["dumps"][-1] for s in seeds]
    res = {}
    for var in ("z", "R"):
        res[f"d_{var}_a"] = agg([d["per_option"]["o"][var]["a"] - d["per_option"]["f"][var]["a"] for d in last])
        res[f"d_{var}_var_rel"] = agg([d["per_option"]["o"][var]["var"] / d["per_option"]["f"][var]["var"] - 1 for d in last])
        res[f"d_{var}_skew"] = agg([d["per_option"]["o"][var]["skew"] - d["per_option"]["f"][var]["skew"] for d in last])
    res["d_map_part"] = agg([(d["per_option"]["o"]["z"]["a"] + d["per_option"]["o"]["R"]["a"])
                             - (d["per_option"]["f"]["z"]["a"] + d["per_option"]["f"]["R"]["a"]) for d in last])
    tails = {}
    for o, lab in (("f", "pair"), ("o", "independent")):
        for key in ("np2", "nm2", "np3", "nm3"):
            tails[f"{lab}_{key}"] = agg([0.5 * (d["per_option"][o]["z"]["tails_p"][key] + d["per_option"][o]["z"]["tails_m"][key])
                                         for d in last])
    for key in ("np2", "nm2", "np3", "nm3"):
        tails[f"d_{key}"] = agg([0.5 * (d["per_option"]["o"]["z"]["tails_p"][key] + d["per_option"]["o"]["z"]["tails_m"][key])
                                 - 0.5 * (d["per_option"]["f"]["z"]["tails_p"][key] + d["per_option"]["f"]["z"]["tails_m"][key])
                                 for d in last])
    res["tails"] = tails
    json.dump(res, open(os.path.join(a.out, "draws_extra.json"), "w"), indent=1)
    for k, v in res.items():
        if k != "tails":
            print(f"{k}: {v['mean']:+.4e} +- {v['se']:.2e}  ({v['mean'] / v['se'] if v['se'] > 0 else float('nan'):+.2f} s.e.)")
    for k, v in tails.items():
        print(f"tails {k}: {v['mean']:.2f} +- {v['se']:.2f}")


if __name__ == "__main__":
    main()
