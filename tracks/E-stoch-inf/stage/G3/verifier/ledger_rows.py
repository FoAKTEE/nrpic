#!/usr/bin/env python3
"""Fresh verifier of G3: the remaining rows of Table XVII (ledger "Tail statistics") from the per-box results of
recompute.py and stats.py, and the nu = 4 comparison against the importance-sampled reference of the track (its JSON
read as a number, not recomputed).

    ledger_rows.py OUT --boxes <recompute run dir> --stats <stats run dir>
"""
import argparse
import glob
import json
import os

import numpy as np
from scipy.special import erfc

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--boxes", required=True)
ap.add_argument("--stats", required=True)
ap.add_argument("--tilt", default=f"{SCR}/E-20261125-160658-855db8c/ref_inflection_n32_tilt.json")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
Q = lambda nu: 0.5 * erfc(nu / np.sqrt(2))
seeds = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(a.boxes, "seeds", "s*.json")))]
L0 = [s for s in seeds if "L0+" in s["boxes"] and "L0-" in s["boxes"]]
S = json.load(open(os.path.join(a.stats, "stats.json")))
out = dict(Q3=Q(3.0), Q4=Q(4.0))
mse = lambda x: (float(np.mean(x)), float(np.std(x, ddof=1) / np.sqrt(len(x))), float(np.std(x, ddof=1)))
# row 172: skewness of R^NR, pair mean
out["R_skew_pair"] = mse([0.5 * (s["boxes"]["L0+"]["R"]["skew"] + s["boxes"]["L0-"]["R"]["skew"]) for s in L0])
# row 173: mirroring gain on the skewness of zeta
single = np.array([s["boxes"][k]["zeta"]["skew"] for s in L0 for k in ("L0+", "L0-")])
pair = np.array([0.5 * (s["boxes"]["L0+"]["zeta"]["skew"] + s["boxes"]["L0-"]["zeta"]["skew"]) for s in L0])
out["mirroring_gain"] = dict(se_single_over_se_pair=float((single.std(ddof=1) / np.sqrt(single.size))
                                                          / (pair.std(ddof=1) / np.sqrt(pair.size))),
                             sd_single_over_sd_pair=float(single.std(ddof=1) / pair.std(ddof=1)),
                             sd_single=float(single.std(ddof=1)), sd_pair=float(pair.std(ddof=1)),
                             single_mean=float(single.mean()))
# row 175: F_+(3) of the + box minus F_-(3) of the - box, over Q(3)
out["even_F3"] = mse([(s["boxes"]["L0+"]["zeta"]["Fp3"] - s["boxes"]["L0-"]["zeta"]["Fm3"]) / Q(3.0) for s in L0])
# rows 166, 168: over Q
T = S["T"]
out["F_over_Q"] = {k: dict(NR=T[k]["NR"] / Q(float(k[2:])), ref_direct=T[k]["ref"] / Q(float(k[2:])),
                           ref_direct_se=T[k]["se_ref"] / Q(float(k[2:]))) for k in ("Fp3", "Fm3", "Fp4", "Fm4")}
# nu = 4 against the importance-sampled reference (the track's tilt run; its own-width values)
tj = json.load(open(a.tilt))
for side, key in (("+", "Fp4"), ("-", "Fm4")):
    r = tj["sides"][side]["own"]["4.0"]
    out[f"{key}_IS"] = dict(ref=r["F"], se_ref=r["se"], ref_over_Q=r["F"] / Q(4.0),
                            pull=float((T[key]["NR"] - r["F"]) / np.hypot(T[key]["se_NR"], r["se"])))
for side, key in (("+", "Fp3"), ("-", "Fm3")):
    r = tj["sides"][side]["own"]["3.0"]
    out[f"{key}_IS_vs_direct"] = dict(IS=r["F"], se_IS=r["se"], direct=T[key]["ref"], se_direct=T[key]["se_ref"],
                                     n_se=float((r["F"] - T[key]["ref"]) / np.hypot(r["se"], T[key]["se_ref"])))
fp, fm = tj["sides"]["+"]["own"]["4.0"]["F"], tj["sides"]["-"]["own"]["4.0"]["F"]
sp, sm = tj["sides"]["+"]["own"]["4.0"]["se"], tj["sides"]["-"]["own"]["4.0"]["se"]
A4 = (fp - fm) / (fp + fm)
seA4 = 2 * np.hypot(fm * sp, fp * sm) / (fp + fm) ** 2
out["A4_IS"] = dict(ref=A4, se_ref=float(seA4),
                    pull=float((T["A4"]["NR"] - A4) / np.hypot(T["A4"]["se_NR"], seA4)))
json.dump(out, open(os.path.join(a.out, "ledger_rows.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
