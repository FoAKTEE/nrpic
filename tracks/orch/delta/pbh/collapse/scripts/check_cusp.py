"""P-ID-d (JOURNAL entry 7): why the q = 0.5 profile has large constraint residuals.  python3 check_cusp.py OUT"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis"))
import radiation_id as rid
import qfamily as qf
import threshold as th

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
res = []
# second pass (the first, run orch-20261204-161153-5550e18, was cut by my own time limit after q = 0.5, images 1)
for q, images, meshes in ((0.5, 3, (96, 128)), (0.75, 1, (96, 128, 192))):
    tab = qf.table(q, float(th.delta_c(q)))
    if True:
        for n in meshes:
            L = 9.2
            z = qf.zeta_on_mesh(tab, n, L, 1.0, images=images)
            for order in ("full", "cf"):
                d = rid.radiation_id(z, L, 1.0 / 0.05, order=order)
                c = rid.constraints(d)
                res.append(dict(q=q, images=images, n=n, order=order, ham_rel=c["ham_rel"], mom_rel=c["mom_rel"],
                                ham_max_rel=c["ham_max_rel"]))
                print(json.dumps(res[-1]), flush=True)
                del d, c
json.dump(res, open(os.path.join(out, "check_cusp.json"), "w"), indent=1)
