"""P-M6 (collapse/JOURNAL.md entry 13): which compaction the data carry.  python3 member_compaction.py OUT"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import member_test as mt             # noqa: E402  (paths, DUMP, DECK, OVR, compaction_from_data)
import radiation_id as rid           # noqa: E402
import nr_member_id as nm            # noqa: E402
import compaction as cp              # noqa: E402
import ricci_compaction as rc        # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
prev = json.load(open(os.path.join(HERE, "..", "member", "member_test.json")))
x0 = np.array(prev["peak"]["x"])
zeta, z1, info = nm.reader_zeta(mt.DUMP, mt.DECK, mt.OVR)
n = zeta.shape[0]
D = rid.Spectral(n, 1.0, 16)
g1 = D.grad(zeta)
grad2 = float(np.mean(np.exp(-2 * zeta) * (g1[0] ** 2 + g1[1] ** 2 + g1[2] ** 2)))        # box units
spec = cp.Spectrum(zeta, 1.0)
gam = rc.metric_from_z(zeta)
ric = rc.ricci_scalar(gam, 1.0 / n, 4)
res = dict(grad2_box_units=grad2, mean_ricci_box_units=float(np.mean(ric)))
rr = np.linspace(0.0, 2.0, 81)
curves = {"rr": rr}
for name, rm_box in (("shell", prev["peak"]["r_m_over_box"]), ("finder", prev["peaks"]["top"][0]["r_m"])):
    ref = spec.profile(x0, rr[1:] * rm_box)
    c_reader = np.r_[0.0, ref.c]
    rmax = min(2.0 * rm_box, 0.45)
    cr = rc.compaction_ricci(gam, 1.0 / n, x0, rmax, ricci=ric)
    c_ricci = np.interp(rr * rm_box, cr["r"], cr["c_r"])
    curves[name + "_reader"], curves[name + "_ricci"] = c_reader, c_ricci
    e = dict(rm_box=rm_box, rm_cells=rm_box * n, c_reader_at_rm=float(c_reader[40]), c_ricci_at_rm=float(c_ricci[40]))
    for tag, kw in (("early", dict(x_kmax=0.3)), ("late", dict(x_m=0.1))):
        job = nm.plan(1.0 / rm_box, 32, **kw)
        L, r_m = job["L"], job["r_m"]
        zf = nm.recentre(zeta, n, x0, workers=16)
        d = rid.radiation_id(zf, L, 1.0, order="full", workers=16)
        cd = mt.compaction_from_data(d, L, rr * r_m)
        delta = d["E"] / d["rho_b"] - 1.0
        mean_delta = float(delta.mean())
        pred = -(5.0 / 3.0) * grad2 / L ** 2
        # the uniform term (2/3) <delta> (H R)^2, R from the angular mean of the data's conformal factor
        sz = cp.Spectrum(2.0 * np.log(d["psi"]), L).profile([n / 2 - 0.5] * 3, rr[1:] * r_m)
        Rar = np.r_[0.0, rr[1:] * r_m * np.exp(sz.zbar)]
        uni = (2.0 / 3.0) * mean_delta * Rar ** 2
        valid = rr * rm_box <= rmax
        s15, s12 = (rr <= 1.5) & valid, (rr <= 1.2) & valid
        e[tag] = dict(x_m=job["x_m"], kmax_over_H=job["kmax_over_H"], mean_delta=mean_delta, mean_delta_predicted=pred,
                      ratio=mean_delta / pred, c_data_at_rm=float(cd[40]), uniform_term_at_rm=float(uni[40]),
                      c_data_minus_uniform_at_rm=float(cd[40] - uni[40]),
                      max_dev_data_vs_ricci_1p5=float(np.abs(cd - c_ricci)[s15].max()),
                      max_dev_data_vs_ricci_1p2=float(np.abs(cd - c_ricci)[s12].max()),
                      max_dev_data_minus_uniform_vs_reader_1p5=float(np.abs(cd - uni - c_reader)[s15].max()),
                      dev_data_minus_uniform_vs_reader_at_rm=float(cd[40] - uni[40] - c_reader[40]))
        curves[f"{name}_{tag}_data"], curves[f"{name}_{tag}_uniform"] = cd, uni
        print(name, tag, json.dumps(e[tag]), flush=True)
        del d, zf
    res[name] = e
    json.dump(res, open(os.path.join(out, "member_compaction.json"), "w"), indent=1)
np.savez(os.path.join(out, "member_compaction_curves.npz"), **curves)
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4))
    for a_, name in zip(ax, ("shell", "finder")):
        a_.plot(rr, curves[name + "_reader"], "k-", label="reader: from the angular mean of zeta")
        a_.plot(rr, curves[name + "_ricci"], "C2-", lw=1.5, label="geometric: mean Ricci scalar of e^{2 zeta} delta (independent code)")
        a_.plot(rr, curves[name + "_early_data"], "C0.", ms=4, label="data (mass excess against 3H^2/8pi), early start")
        a_.plot(rr, curves[name + "_early_data"] - curves[name + "_early_uniform"], "C1--", lw=1, label="data minus the uniform term")
        a_.set_xlabel("r / r_m")
        a_.set_title(f"r_m = {res[name]['rm_cells']:.1f} cells ({name})", fontsize=9)
        a_.axhline(0, color="k", lw=0.4)
        lo = min(curves[name + "_ricci"][np.isfinite(curves[name + "_ricci"])].min(), -0.1)
        a_.set_ylim(max(lo * 1.1, -3), 0.6)
    ax[0].set_ylabel("compaction about the test peak")
    ax[0].legend(fontsize=6.5)
    fig.suptitle("M1 member p1e-2 (128^3): three compactions of the same peak", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_member_compaction.png"), dpi=140)
except Exception as exc:
    print("no figure:", exc)
