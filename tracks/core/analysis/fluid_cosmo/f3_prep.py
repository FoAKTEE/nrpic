#!/usr/bin/env python3
"""A plane-wave NRCOSMO2 file with fewer cells across the wave (test F3 on processors).

    f3_prep.py IN.nrcosmo2 OUT.nrcosmo2 [N23]     (default N23 = 8)

The program's F3 files hold (n, 16, 16) cells of a wave that depends on x alone. This
keeps the first N23 cells in y and z (cubic cells, a box N23/16 as wide across), after
checking that every array is uniform in y and z; prints the largest deviation found.
"""
import struct
import sys

import numpy as np


def main():
    src, dst = sys.argv[1], sys.argv[2]
    m = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    with open(src, "rb") as f:
        magic = f.read(8)
        n1, n2, n3 = struct.unpack("qqq", f.read(24))
        a = np.fromfile(f, dtype="<f8")
    assert magic == b"NRCOSMO2" and a.size == 19*n1*n2*n3, (magic, a.size)
    a = a.reshape(19, n3, n2, n1)
    dev = float(np.max(np.abs(a - a[:, :1, :1, :])))
    scale = float(np.max(np.abs(a)))
    b = np.ascontiguousarray(a[:, :m, :m, :])
    with open(dst, "wb") as f:
        f.write(b"NRCOSMO2")
        f.write(struct.pack("qqq", n1, m, m))
        b.astype("<f8").tofile(f)
    print("%s: (%d, %d, %d) -> (%d, %d, %d); largest deviation from uniformity in y, z: %.3e "
          "(largest value %.3e)" % (src.split("/")[-1], n1, n2, n3, n1, m, m, dev, scale))
    return 0 if dev <= 1e-13*scale else 1


if __name__ == "__main__":
    sys.exit(main())
