#!/usr/bin/env python3
"""kick2/family_check: own reading of Delta a_zeta per member (task item 4, 5; journal entries 1, 2).

    fc_dn.py OUT --pair NAME=<plus member dir>,<minus member dir> ... --ref <name> [--dump K] [--procs P]

Every pair is a mirrored pair (noise_mode_scale +1, -1) of the 32^3 delta-N deck at identical random numbers.
zeta per member: -1/2 ln(chi/<chi>) + DN(phi, Pi/H_cell) - <...>, H_cell = -K/3, DN through Track E's G3 table map
(g3/zeta_table.table_map over zeta/zeta_reader.map_rk4, phi_e of the lead's zeta_tests.json); nothing of core's
code is used. Odd part O = (z+ - z-)/2, even part E = (z+ + z-)/2. For each pair against the reference pair <ref>
(the option absent at the same seed): Delta a = slope of (E_pair - E_ref) on (O_ref^2 - <O_ref^2>) (least squares),
the relative first-order identity rms(O_pair - O_ref)/rms(O_ref), and the pair's own a = slope(E, O). Also the
first-order variance var(O_ref) and the reference's a_zeta. Writes OUT/fc_dn.json.
The slope definition is that of Track E's dn_pairs reader (README there); the code here is written for this package.
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))          # tracks/E-stoch-inf
sys.path.insert(0, os.path.join(TRK, "g3"))
sys.path.insert(0, os.path.join(TRK, "kick2", "check", "scripts"))
import read_pilot as RP  # noqa: E402  (deck_value, lead_namespace: Track E's delta-N map)
import zeta_table as ZT  # noqa: E402  (Track E's G3 table map)
import k2lib as L  # noqa: E402  (Track E's own dump reader)

LEAD = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261125-161456-8d3f43c/zeta_tests.json"
DECK = os.path.join(TRK, "g2prod", "inputs", "usr_prod.athinput")
NS = {}


def ns():
    if "m" not in NS:
        Ld = json.load(open(LEAD))
        lam = RP.deck_value(DECK, "scalar_field", "lambda")
        vev = RP.deck_value(DECK, "scalar_field", "vev")
        assert lam == Ld["deck"]["lam"] and vev == Ld["deck"]["vev"]
        NS["m"] = RP.lead_namespace(os.path.join(TRK, "zeta", "zeta_reader.py"), lam, vev, Ld["phi_e"], 4000)
    return NS["m"]


def zeta(member, k):
    t, cyc, f = L.read_dump(os.path.join(member, f"usr.sf.{k:05d}.dump"), ["phi", "Pi", "chi", "K"])
    H = -f["K"] / 3.0
    v = (f["Pi"] / H).ravel()
    phi = f["phi"].ravel()
    dn, info = ZT.table_map(ns()["map_rk4"], phi, v)
    z = -0.5 * np.log(f["chi"] / f["chi"].mean()).ravel() + dn
    return t, z - z.mean(), float(info.get("corr", np.nan)) if isinstance(info, dict) else np.nan


def slope(e, o):
    q = o * o
    q = q - q.mean()
    e = e - e.mean()
    return float(np.sum(e * q) / np.sum(q * q))


def pair_job(job):
    name, plus, minus, k = job
    tp, zp, _ = zeta(plus, k)
    tm, zm, _ = zeta(minus, k)
    assert abs(tp - tm) < 1e-9
    return name, dict(t=tp, O=0.5 * (zp - zm), E=0.5 * (zp + zm))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--pair", action="append", required=True, help="NAME=plus_dir,minus_dir")
    ap.add_argument("--ref", action="append", required=True, help="GROUP:NAME of the reference pair; members of a "
                    "group are the pairs whose NAME starts with GROUP/")
    ap.add_argument("--dump", type=int, default=4)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs = []
    for p in a.pair:
        nm, dirs = p.split("=")
        plus, minus = dirs.split(",")
        jobs.append((nm, plus, minus, a.dump))
    with Pool(a.procs) as pool:
        res = dict(pool.map(pair_job, jobs))
    out = dict(dump=a.dump, pairs={j[0]: dict(plus=j[1], minus=j[2]) for j in jobs}, groups={})
    for r in a.ref:
        grp, ref = r.split(":")
        R = res[ref]
        g = dict(ref=ref, t=R["t"], var_O_ref=float(np.var(R["O"])), a_ref=slope(R["E"], R["O"]),
                 skew_ref=float(np.mean((R["O"] + R["E"] - (R["O"] + R["E"]).mean()) ** 3) / np.var(R["O"] + R["E"]) ** 1.5),
                 members={})
        for nm, P in res.items():
            if not nm.startswith(grp + "/") or nm == ref:
                continue
            dE = P["E"] - R["E"]
            g["members"][nm] = dict(da=slope(dE, R["O"]), a=slope(P["E"], P["O"]),
                                    odd_rel=float(np.std(P["O"] - R["O"]) / np.std(R["O"])),
                                    dE_rms=float(np.std(dE)))
            print(f"{nm:28s} t={P['t']:.4f} Delta a = {g['members'][nm]['da']:+.4e}  odd_rel = "
                  f"{g['members'][nm]['odd_rel']:.2e}", flush=True)
        print(f"group {grp}: ref {ref} var(O) = {g['var_O_ref']:.4e} a_ref = {g['a_ref']:.6e}", flush=True)
        out["groups"][grp] = g
    with open(os.path.join(a.out, "fc_dn.json"), "w") as fp:
        json.dump(out, fp, indent=1)


if __name__ == "__main__":
    main()
