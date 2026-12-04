"""NRCOSMO2: the field-and-fluid file of source item C1 (layout of the request
outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md, item C1.2; conventions of cosmo/ic/nrp_io.py).

    8 bytes  b"NRCOSMO2"
    3 int64  n1, n2, n3                       (native byte order, as struct "qqq")
    20 arrays of n1*n2*n3 float64, FIRST INDEX FASTEST (Fortran order of [i, j, k] = (x, y, z)),
    values at the cell centres of the root mesh, x_i = x1min + (i + 1/2) (x1max - x1min)/n1, in this order:
      0      psi        gamma_ij = psi^4 gt_ij
      1      K
      2      alpha
      3..8   Ahat_xx, xy, xz, yy, yz, zz      K_ij = psi^-2 Ahat_ij + (1/3) psi^4 gt_ij K
      9..14  gt_xx, xy, xz, yy, yz, zz        unit determinant
      15     rho                              energy density in the fluid frame (p = rho/3)
      16..18 u_x, u_y, u_z                    covariant spatial components of the four-velocity (W v_i)
    NINETEEN arrays. The draft says "20 arrays" after listing these nineteen (3 + 6 + 6 + 1 + 3): a
    miscount in the draft (mine), found while writing this module (collapse/JOURNAL.md entry 9, note).
    This writer follows the list. File size 32 + 152 n1 n2 n3 bytes.
"""
import hashlib
import struct

import numpy as np

MAGIC = b"NRCOSMO2"
SYM = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
NAMES = (["psi", "K", "alpha"] + ["Ahat_" + c for c in ("xx", "xy", "xz", "yy", "yz", "zz")]
         + ["gt_" + c for c in ("xx", "xy", "xz", "yy", "yz", "zz")] + ["rho", "u_x", "u_y", "u_z"])


def arrays_from_data(data):
    """The arrays of NAMES, in order, from the dict returned by radiation_id.radiation_id."""
    shape = data["psi"].shape
    K = data["K"] if np.ndim(data["K"]) else np.full(shape, float(data["K"]))
    out = [data["psi"], K, data["alpha"]]
    out += [data["Ahat"][i, j] for i, j in SYM]
    out += [data["gt"][i, j] for i, j in SYM]
    out += [data["rho"], data["u"][0], data["u"][1], data["u"][2]]
    return [np.ascontiguousarray(a, dtype=np.float64) for a in out]


def write(path, arrays):
    """Write the arrays (each of shape (n1, n2, n3), indexed [i, j, k]) in the order of NAMES."""
    if len(arrays) != len(NAMES):
        raise ValueError(f"{len(arrays)} arrays, expected {len(NAMES)}")
    n1, n2, n3 = arrays[0].shape
    with open(path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("qqq", n1, n2, n3))
        for a in arrays:
            a = np.asarray(a, dtype=np.float64)
            if a.shape != (n1, n2, n3):
                raise ValueError("shape")
            a.ravel(order="F").tofile(f)       # first index fastest, as nrp_io.write_fields


def write_data(path, data):
    write(path, arrays_from_data(data))


def read(path):
    """dict name -> array (n1, n2, n3), plus 'shape'."""
    with open(path, "rb") as f:
        if f.read(8) != MAGIC:
            raise ValueError("not an NRCOSMO2 file")
        n1, n2, n3 = struct.unpack("qqq", f.read(24))
        out = {"shape": (n1, n2, n3)}
        for name in NAMES:
            a = np.fromfile(f, dtype=np.float64, count=n1 * n2 * n3)
            if a.size != n1 * n2 * n3:
                raise ValueError("short file at " + name)
            out[name] = a.reshape((n1, n2, n3), order="F")
        if f.read(1):
            raise ValueError("trailing bytes")
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""):
            h.update(blk)
    return h.hexdigest()
