#!/usr/bin/env python3
"""Minimal NRCOSMO2 writer of core's own, for test F2 of source item C1: the homogeneous radiation
universe that `<problem> id = flrw` builds, as a file.

    write_flrw_nrcosmo2.py OUT.bin N [HUBBLE]

Layout (athenak/src/pgen/nrpic/nrpic_cosmo.cpp; tracks/core/interfaces/fluid_cosmo.md section 3):
8 bytes "NRCOSMO2", 3 int64 (n1, n2, n3), then 19 arrays of n1*n2*n3 doubles, first index fastest:
psi, K, alpha, Ahat_xx, xy, xz, yy, yz, zz, gt_xx, xy, xz, yy, yz, zz, rho, u_x, u_y, u_z.
Written with the standard library only (no numpy), independently of the program's writer
(tracks/orch/delta/pbh/collapse/nrcosmo2.py), so that a byte comparison of the two tests the layout.
rho is computed as the generator computes it: 3.0*H*H/(8.0*pi), left to right.
"""
import math
import struct
import sys


def main():
    out, n = sys.argv[1], int(sys.argv[2])
    hub = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    ncell = n * n * n
    rho = 3.0 * hub * hub / (8.0 * math.pi)
    vals = [1.0, -3.0 * hub, 1.0] + [0.0] * 6 + [1.0, 0.0, 0.0, 1.0, 0.0, 1.0] + [rho, 0.0, 0.0, 0.0]
    assert len(vals) == 19
    with open(out, "wb") as f:
        f.write(b"NRCOSMO2")
        f.write(struct.pack("qqq", n, n, n))
        for v in vals:
            f.write(struct.pack("d", v) * ncell)
    print("wrote", out, 32 + 152 * ncell, "bytes; rho = %.17g" % rho)


if __name__ == "__main__":
    main()
