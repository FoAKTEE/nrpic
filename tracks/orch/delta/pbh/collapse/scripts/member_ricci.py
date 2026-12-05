"""P-M7 (collapse/JOURNAL.md entry 14): the geometric compaction at higher resolution.  python3 member_ricci.py OUT"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import member_test as mt             # noqa: E402
import radiation_id as rid           # noqa: E402
import nr_member_id as nm            # noqa: E402
import compaction as cp              # noqa: E402
import ricci_compaction as rc        # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
prev = json.load(open(os.path.join(HERE, "..", "member", "member_test.json")))
x0 = np.array(prev["peak"]["x"])
rm_box = prev["peak"]["r_m_over_box"]
zeta, z1, info = nm.reader_zeta(mt.DUMP, mt.DECK, mt.OVR)
n = zeta.shape[0]
rr = np.linspace(0.0, 2.0, 81)
job = nm.plan(1.0 / rm_box, 32, x_kmax=0.3)
L, r_m = job["L"], job["r_m"]
d = rid.radiation_id(nm.recentre(zeta, n, x0, workers=16), L, 1.0, order="full", workers=16)
cd = mt.compaction_from_data(d, L, rr * r_m)
# variant of the data's compaction with the proper areal radius: R^2 = r^2 <e^{2 zeta}>, dR from its derivative
c = [n / 2 - 0.5] * 3
s2 = cp.Spectrum(d["psi"] ** 4, L).profile(c, rr[1:] * r_m)          # <e^{2 zeta}>
Rp = np.r_[0.0, rr[1:] * r_m * np.sqrt(s2.zbar)]
sd = cp.Spectrum(d["E"] / d["rho_b"] - 1.0, L).profile(c, rr[1:] * r_m)
db = np.r_[sd.zbar[0], sd.zbar]
y = Rp ** 3
g = 0.5 * (db[1:] + db[:-1]) * np.diff(y) / 3.0
cd_area = np.zeros_like(cd)
cd_area[1:] = 2.0 * np.cumsum(g) / Rp[1:]
del d
res = dict(rm_box=rm_box, c_data_at_rm=float(cd[40]), c_data_area_variant_at_rm=float(cd_area[40]),
           max_diff_variants_1p5=float(np.abs(cd - cd_area)[rr <= 1.5].max()))
print(json.dumps(res), flush=True)
curves = {"rr": rr, "data": cd, "data_area": cd_area}
for m in (128, 256, 320):
    zf = nm.recentre(zeta, m, x0, workers=16) if m != 128 else None
    for order in (4, 6):
        if m == 128:
            z, ctr = zeta, x0
        else:
            z, ctr = zf, np.array([m / 2 - 0.5] * 3)
        gam = rc.metric_from_z(z)
        ric = rc.ricci_scalar(gam, 1.0 / m, order)
        cr = rc.compaction_ricci(gam, 1.0 / m, ctr, 2.0 * rm_box, order=order, ricci=ric)
        cc = np.interp(rr * rm_box, cr["r"], cr["c_r"])
        key = f"n{m}_o{order}"
        curves[key] = cc
        res[key] = dict(mean_ricci=float(ric.mean()), c_at_rm=float(cc[40]),
                        max_dev_vs_data_1p5=float(np.abs(cc - cd)[rr <= 1.5].max()),
                        max_dev_vs_data_area_1p5=float(np.abs(cc - cd_area)[rr <= 1.5].max()),
                        area_radius_at_rm_over_r=float(np.interp(rm_box, cr["r"], cr["area_radius"]) / rm_box))
        print(key, json.dumps(res[key]), flush=True)
        del gam, ric
        json.dump(res, open(os.path.join(out, "member_ricci.json"), "w"), indent=1)
np.savez(os.path.join(out, "member_ricci_curves.npz"), **curves)
