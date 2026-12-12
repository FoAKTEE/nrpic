#!/usr/bin/env python3
"""Translate the periodic data of an NRCOSMO2 file by whole cells.

    roll_data.py IN OUT s1 s2 s3

Every one of the nineteen arrays is rolled by (s1, s2, s3) cells along (x, y, z): the same universe,
moved on the torus, so that a peak at the box centre (a corner of every MeshBlock of an even split)
no longer has the mirror symmetry of the decomposition. Prints the sha256 of OUT.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "orch", "delta", "pbh", "collapse"))
import nrcosmo2 as nc  # noqa: E402


def main():
    src, dst = sys.argv[1], sys.argv[2]
    s = tuple(int(x) for x in sys.argv[3:6])
    d = nc.read(src)
    nc.write(dst, [np.roll(d[n], s, axis=(0, 1, 2)) for n in nc.NAMES])
    e = nc.read(dst)
    for n in nc.NAMES:          # the inverse roll gives the input back exactly
        assert np.array_equal(np.roll(e[n], tuple(-x for x in s), axis=(0, 1, 2)), d[n])
    print("rolled by", s, "sha256", nc.sha256(dst))


if __name__ == "__main__":
    main()
