#!/usr/bin/env python3
"""Reduce the dumps of one NR member to Fourier coefficients of the source modes.

    th1_reduce.py MEMBERDIR DECK [block/key=value ...] [--reader=K] [--nsave2=Q] [--keep] [--out=DIR]

For every dump <basename>.sf.NNNNN.dump: the coefficients c_n (convention of
python/nrpic/scalar_field.analyse: X = sum_hemisphere 2 Re[c_n exp(i k.(x - x0))]) of
phi, Pi, zeta_S = -(1/2) ln chi and K on the wave vectors of the mode set of the deck with |n|^2 <= 256 (--nsave2=),
the box means, and one-point moments.  For the last K dumps (default 2) also the full
reader zeta of DESIGN (2.1) (Track E's zv_lib.efolds_to_surface per cell, y = Pi/H_loc,
H_loc = -K/3, end surface phi_e = background 2 e-folds after the dump time).
Writes MEMBERDIR/th1_modes.npz. The dumps are kept (no file is deleted; rule of 2026-12-04).
"""
import glob
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "analysis", "track_e", "g3", "zeta_verify",
                                "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "analysis", "track_e", "g3"))
import th1_lib as tl          # noqa: E402
import zv_lib                 # noqa: E402
import zeta_table             # noqa: E402
from nrpic import scalar_field as sf   # noqa: E402


def moments(x):
    d = x - x.mean()
    v = float((d*d).mean())
    return [float(x.mean()), v, float((d**3).mean()/v**1.5) if v > 0 else 0.0,
            float((d**4).mean()/v**2 - 3.0) if v > 0 else 0.0]


def full_reader(case, f, time, dn_end=2.0, h=0.01):
    rd = tl.reader_derivatives(case, time, dn_end=dn_end)
    hloc = -f["K"]/3.0
    y = f["Pi"]/hloc
    pot = tl.Pot(case["v"], case["dv"])
    def map_fn(p, yy):
        return zv_lib.efolds_to_surface(pot, p, yy, rd["phi_e"], h, dtype=np.float64)
    if f["phi"].size > 40000:      # Track E's table of the map along the box's own relation
        dn, info = zeta_table.table_map(map_fn, f["phi"], y, nu=2049)
        rd["table"] = info
        dn = dn.reshape(f["phi"].shape)
    else:
        dn = map_fn(f["phi"].ravel(), y.ravel()).reshape(f["phi"].shape)
    return -0.5*np.log(f["chi"]) + dn, rd


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    keep = "--keep" in sys.argv
    nread, nsave2 = 2, 256
    for a in sys.argv[1:]:
        if a.startswith("--reader="):
            nread = int(a.split("=")[1])
        if a.startswith("--nsave2="):
            nsave2 = int(a.split("=")[1])
    mdir, deck, ov = args[0], args[1], args[2:]
    odir = mdir
    for a in sys.argv[1:]:
        if a.startswith("--out="):          # members of other agents: write elsewhere, keep dumps
            odir, keep = a.split("=", 1)[1], True
            os.makedirs(odir, exist_ok=True)
    case = tl.case_from_deck(deck, ov)
    n, n2 = sf.mode_set(min(case["nmax2"], nsave2))
    dumps = sorted(glob.glob(os.path.join(mdir, "*.sf.[0-9]*.dump")))
    if not dumps:
        raise SystemExit("no dumps in " + mdir)
    nt = len(dumps)
    co = {k: np.empty((nt, n.shape[0]), dtype=complex) for k in ("phi", "Pi", "zetaS", "K")}
    means = np.empty((nt, 5))
    mom = {k: np.empty((nt, 4)) for k in ("phi", "zetaS", "zeta1")}
    times, cycles = np.empty(nt), np.empty(nt, dtype=int)
    rd_co, rd_mom, rd_t, rd_info = [], [], [], []
    for it, fn in enumerate(dumps):
        dmp = sf.read_dump(fn)
        f = dmp["fields"]
        times[it], cycles[it] = dmp["time"], dmp["cycle"]
        zs = -0.5*np.log(f["chi"])
        means[it] = [f["phi"].mean(), f["Pi"].mean(), f["K"].mean(), f["chi"].mean(),
                     zs.mean()]
        for k, x in (("phi", f["phi"]), ("Pi", f["Pi"]), ("zetaS", zs), ("K", f["K"])):
            co[k][it] = sf.analyse(x, n)[0]
        hb, pib = -means[it, 2]/3.0, means[it, 1]
        z1 = zs - (hb/pib)*(f["phi"] - f["phi"].mean())
        mom["phi"][it], mom["zetaS"][it], mom["zeta1"][it] = moments(f["phi"]), moments(zs), moments(z1)
        if it >= nt - nread:
            try:
                zr, rd = full_reader(case, f, dmp["time"])
                rd_co.append(sf.analyse(zr, n)[0])
                rd_mom.append(moments(zr))
                rd_t.append(dmp["time"])
                rd_info.append([rd["phi_e"], rd["N_phi"], rd["N_Pi"], rd["N_K"]])
            except Exception as e:          # the reader can fail (end surface); recorded
                print("reader failed at dump", it, repr(e))
    np.savez(os.path.join(odir, "th1_modes.npz"), n=n, n2=n2, time=times, cycle=cycles,
             means=means, seed=case["seed"], scale=case["scale"],
             mom_phi=mom["phi"], mom_zetaS=mom["zetaS"], mom_zeta1=mom["zeta1"],
             reader=np.array(rd_co), reader_mom=np.array(rd_mom),
             reader_time=np.array(rd_t), reader_info=np.array(rd_info),
             **{"c_" + k: v for k, v in co.items()})
    if False:   # rule of 2026-12-04 (delta/port 67c865014): nothing on disk is deleted; dumps stay
        for fn in dumps:
            os.remove(fn)
    print("reduced", mdir, nt, "dumps", n.shape[0], "modes; reader dumps", len(rd_co))


if __name__ == "__main__":
    main()
