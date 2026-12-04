#!/usr/bin/env python3
"""Lead of E, batch 75: one-number recomputation of the claims this review relies on, from the registered outputs.

    review_b75.py OUT

(1) draws/check: the 2.2-s.e. statement of the variance deviation (results/vzeta.json of E-20261203-223350-ed897b0):
    mean relative difference over the eight seeds, the derived per-seed sd, s.e. = sd / sqrt(8), z and two-sided p.
(2) round1 entry 8: (c) and (d) of the 256^3 sign pair recomputed from pair256.json (E-20261204-115347-ede0262), not
    from the judge's own json. Writes OUT/review_b75.json.
"""
import json
import math
import os
import sys

out = sys.argv[1]
TRK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v = json.load(open(os.path.join(TRK, "draws/check/results/vzeta.json")))
rel = v["rel_phi"]
n = len(rel)
mean = sum(rel) / n
sd_obs = (sum((x - mean) ** 2 for x in rel) / (n - 1)) ** 0.5
sd_der = v["derived_sd_rel_per_seed"]
se = sd_der / math.sqrt(n)
z = mean / se
p = math.erfc(abs(z) / math.sqrt(2.0))
res = {"draws": dict(n=n, mean=mean, sd_observed=sd_obs, sd_derived=sd_der, se_derived=se, z=z, p_two_sided=p,
                     file_values=dict(rel_phi_mean=v["rel_phi_mean"], derived_se_8=v["derived_se_8"],
                                      z_phi_vs_derived=v["z_phi_vs_derived"]))}
P = json.load(open("/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261204-115347-ede0262/pair256.json"))
pair, ref = P["pair"], P["ref"]
c = []
first = None
fg = []
for cl, t in pair.items():
    rm = dict(zip(ref[cl]["n2"], ref[cl]["P"]))
    for n2, pe, po in zip(t["n2"], t["PE"], t["PO"]):
        if n2 <= 4:
            c.append((cl, n2, pe / rm[n2] - 1.0))
        if cl in ("face", "generic"):
            fg.append((n2, pe, po))
fg.sort()
for n2, pe, po in fg:
    if po > pe:
        first = n2
        break
res["pair256"] = dict(c=c, c_max=max(abs(x[2]) for x in c), d_first_n2=first, d_first_n=math.sqrt(first))
os.makedirs(out, exist_ok=True)
json.dump(res, open(os.path.join(out, "review_b75.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
