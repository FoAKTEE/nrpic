#!/usr/bin/env python3
"""Particle files of the tests of the package deposit-restart (format NRPIC001 of
docs/FORMATS.md: 8 bytes magic, int64 N, N records of 7 doubles x^i, u_i, m, N int32
species).

    dr_ic.py blob --out F [--n 40000] [--sigma 1.5] [--usig 0.3] [--mass 1e-4] [--seed 5]
        a Gaussian blob about the origin with Gaussian momenta
    dr_ic.py edit --in F --out G [--set IDX FIELD VALUE]... [--drop IDX]...
        FIELD: x y z ux uy uz m; VALUE: a float ("inf" allowed); --drop removes records
"""
import argparse
import struct
import sys

import numpy as np

FIELDS = {"x": 0, "y": 1, "z": 2, "ux": 3, "uy": 4, "uz": 5, "m": 6}


def read(path):
    with open(path, "rb") as f:
        if f.read(8) != b"NRPIC001":
            sys.exit("bad magic in " + path)
        n = struct.unpack("<q", f.read(8))[0]
        d = np.fromfile(f, dtype="<f8", count=7*n).reshape(n, 7)
        sp = np.fromfile(f, dtype="<i4", count=n)
    return d, sp


def write(path, d, sp):
    with open(path, "wb") as f:
        f.write(b"NRPIC001")
        f.write(struct.pack("<q", len(d)))
        np.ascontiguousarray(d, dtype="<f8").tofile(f)
        np.ascontiguousarray(sp, dtype="<i4").tofile(f)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("blob")
    b.add_argument("--out", required=True)
    b.add_argument("--n", type=int, default=40000)
    b.add_argument("--sigma", type=float, default=1.5)
    b.add_argument("--usig", type=float, default=0.3)
    b.add_argument("--mass", type=float, default=1.0e-4)
    b.add_argument("--seed", type=int, default=5)
    e = sub.add_parser("edit")
    e.add_argument("--in", dest="inp", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--set", nargs=3, action="append", default=[],
                   metavar=("IDX", "FIELD", "VALUE"))
    e.add_argument("--drop", type=int, action="append", default=[])
    a = ap.parse_args()
    if a.cmd == "blob":
        rng = np.random.default_rng(a.seed)
        d = np.empty((a.n, 7))
        d[:, 0:3] = rng.normal(0.0, a.sigma, (a.n, 3))
        d[:, 3:6] = rng.normal(0.0, a.usig, (a.n, 3))
        d[:, 6] = a.mass
        write(a.out, d, np.zeros(a.n, dtype="<i4"))
        print("blob: %d particles, sigma %g, usig %g, seed %d -> %s"
              % (a.n, a.sigma, a.usig, a.seed, a.out))
    else:
        d, sp = read(a.inp)
        d = d.copy()
        for idx, field, value in a.set:
            d[int(idx), FIELDS[field]] = float(value)
        if a.drop:
            keep = np.ones(len(d), dtype=bool)
            keep[a.drop] = False
            d, sp = d[keep], sp[keep]
        write(a.out, d, sp)
        print("edit: %d particles -> %s (set %s, dropped %s)"
              % (len(d), a.out, a.set, a.drop))


if __name__ == "__main__":
    main()
