#!/usr/bin/env python3
"""Reduce plain NR members to the estimator inputs (one npz and one zeta map per member; resumable).

    reduce_members.py OUT --model m0|m1 --deck DECK --root REPO --n-end N_END [--nproc 8] RUNDIR [RUNDIR ...]

Per member directory (a registered run: <basename>.sf.NNNNN.dump of phi, Pi, chi, K and .modes):
  every dump:   time, lockstep ln a; P per |n|^2 and box moments of zeta_S, delta phi and the first-order
                zeta_1 = zeta_S - (H/Pi) delta phi (time evolution through USR);
  last dump:    zeta by the full reader (ngreader.zeta_reader, Track E's map, end surface at N* + N_END);
                P per |n|^2, the closed-triangle sums and the box moments of zeta, zeta_S, delta phi; the moments
                of C_l[zeta] and C_l[zeta_S] at the radii common.CL_RADII_KP / k_p; the zeta map (float32);
  last but one: zeta again (freezing check: per-cell difference and spectrum ratio).
Writes OUT/members/<run id>.npz and OUT/maps/<run id>.zeta.npy; skips members already done.
"""
import argparse
import glob
import json
import os
import sys
import time
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per process: the
    os.environ[_v] = "1"                                                    # parallelism is the pool's
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import estimators as E  # noqa: E402
import ngreader as R  # noqa: E402

G = {}


def reduce_one(rundir):
    a = G["args"]
    rid = os.path.basename(rundir.rstrip("/"))
    dst = os.path.join(a.out, "members", rid + ".npz")
    if os.path.exists(dst):
        return rid, "present"
    dumps = sorted(glob.glob(os.path.join(rundir, "*.sf.*.dump")))
    if len(dumps) < 2:
        return rid, f"only {len(dumps)} dumps"
    t0 = time.time()
    pot, dtype = G["pot"], G["dtype"]
    kp = G["kp"]
    grid = None
    times, lnas, pf_t, mom_t = [], [], [], []
    last = {}
    for idump, d in enumerate(dumps):
        f, head = R.read_fields(d)
        n = f["phi"].shape[0]
        if grid is None:
            grid = C.grid_for(a.model, n)
        if not (np.all(np.isfinite(f["chi"])) and np.all(f["chi"] > 0) and np.all(f["K"] < 0)):
            return rid, f"bad cells in {os.path.basename(d)}"
        bg = R.background_of_dump(d)
        zs, dphi = R.simple_variables(f)
        z1 = R.zeta_first_order(f, zs, dphi)
        times.append(head["time"])
        lnas.append(bg[2])
        pf_t.append([grid.power_fine(grid.modes(x)) for x in (zs, dphi, z1)])
        mom_t.append([E.moments(x) for x in (zs, dphi, z1)])
        if idump >= len(dumps) - 2:
            zeta, info = R.zeta_reader(f, pot, dtype, bg, a.n_end)
            last[idump - (len(dumps) - 2)] = dict(zeta=zeta, zs=zs, dphi=dphi, z1=z1, info=info, head=head,
                                                  means=dict(phi=float(f["phi"].mean()), Pi=float(f["Pi"].mean()),
                                                             K=float(f["K"].mean()),
                                                             lnchi=float(np.log(f["chi"]).mean())))
    fin, prev = last[1], last[0]
    names = ("zeta", "zeta_S", "dphi", "zeta_1")
    fields = (fin["zeta"], fin["zs"], fin["dphi"], fin["z1"])
    zks = [grid.modes(x) for x in fields]
    pfin = np.array([grid.power_fine(z) for z in zks])
    bis = np.array([grid.bisum(z) for z in zks])
    mom = np.array([E.moments(x) for x in fields])
    cl = np.array([[E.moments(E.linear_filter_map(x, C.BOX, C.cl_kernel(r / kp))) for r in C.CL_RADII_KP]
                   for x in (fin["zeta"], fin["zs"])])
    dz = fin["zeta"] - prev["zeta"]
    pprev = grid.power_fine(grid.modes(prev["zeta"]))
    frz = dict(rms_diff=float(dz.std()), rms_zeta=float(fin["zeta"].std()), max_abs_diff=float(np.abs(dz).max()),
               dt=float(fin["head"]["time"] - prev["head"]["time"]),
               dlna=float(fin["info"]["ln_a"] - prev["info"]["ln_a"]))
    os.makedirs(os.path.join(a.out, "maps"), exist_ok=True)
    np.save(os.path.join(a.out, "maps", rid + ".zeta.npy"), fin["zeta"].astype(np.float32))
    tmp = dst + ".tmp.npz"
    np.savez(tmp, names=np.array(names), times=np.array(times), lna=np.array(lnas), pfine_t=np.array(pf_t),
             mom_t=np.array(mom_t), pfine=pfin, bisum=bis, mom=mom, mom_cl=cl, pfine_zeta_prev=pprev,
             info=json.dumps(dict(run=rid, rundir=rundir, n=int(n), ndumps=len(dumps), reader=fin["info"],
                                  reader_prev=prev["info"], freeze=frz, means=fin["means"],
                                  zeta_max=float(fin["zeta"].max()), zeta_min=float(fin["zeta"].min()),
                                  seconds=time.time() - t0), default=float))
    os.replace(tmp, dst)
    return rid, "done %.0f s" % (time.time() - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--model", required=True)
    ap.add_argument("--deck", required=True)
    ap.add_argument("--root", default="/work/hdd/bfvt/hwang57/nrpic")
    ap.add_argument("--n-end", type=float, required=True)
    ap.add_argument("--kp", type=float, default=None)
    ap.add_argument("--nproc", type=int, default=8)
    ap.add_argument("rundirs", nargs="+")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "members"), exist_ok=True)
    pot, dtype = R.potential_of_deck(a.deck, a.root)
    G.update(args=a, pot=pot, dtype=dtype, kp=a.kp if a.kp else (8.0 if a.model == "m0" else 4.0))
    with Pool(a.nproc) as pool:
        for rid, msg in pool.imap_unordered(reduce_one, a.rundirs, chunksize=1):
            print(rid, msg, flush=True)


if __name__ == "__main__":
    main()
