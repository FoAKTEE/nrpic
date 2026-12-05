#!/usr/bin/env python3
"""Initial slices (NRCOSMO1) for the tests of source item C2.

  make_id.py <out.bin> --kind flat|kasner --n N --box X1MIN X1MAX
             --dip AMP SIGMA X Y Z [--p P1 P2 P3] [--tau0 T]

flat:   psi = 1, K = 0, Ahat = 0 (Minkowski), lapse = the prescribed dip.
kasner: the vacuum Kasner universe ds^2 = -dtau^2 + sum (tau/tau0)^(2 p_i) dx_i^2 on the
        slice tau = tau0, where gamma_ij = delta_ij: K_ij = -p_i delta_ij / tau0,
        K = -1/tau0, Ahat_ii = -(p_i - 1/3)/tau0; sum p = sum p^2 = 1 is checked.
        Default p = (0, 0, 1) (flat spacetime in expanding coordinates), tau0 = 1/3
        (K = -3, the value of <problem> hubble = 1).  The lapse is the prescribed dip:
        an inhomogeneous slicing of a homogeneous solution, so the constraints stay zero.
"""
import argparse
import sys

import numpy as np

from c2lib import centres, lapse_dip, write_nrcosmo1

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--kind", choices=("flat", "kasner"), required=True)
ap.add_argument("--n", type=int, required=True)
ap.add_argument("--box", type=float, nargs=2, required=True)
ap.add_argument("--dip", type=float, nargs=5, required=True)
ap.add_argument("--p", type=float, nargs=3, default=(0.0, 0.0, 1.0))
ap.add_argument("--tau0", type=float, default=1.0/3.0)
a = ap.parse_args()

x = centres(a.n, a.box)
X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
alpha = lapse_dip(X, Y, Z, a.box, a.dip[0], a.dip[1], a.dip[2:5])
one = np.ones_like(alpha)
zero = np.zeros_like(alpha)
if a.kind == "flat":
    trk, ahat = zero, [zero]*6
else:
    p = np.array(a.p)
    if abs(p.sum() - 1.0) > 1e-14 or abs((p**2).sum() - 1.0) > 1e-14:
        sys.exit("Kasner exponents need sum p = sum p^2 = 1")
    trk = -one/a.tau0
    d = -(p - 1.0/3.0)/a.tau0
    ahat = [d[0]*one, zero, zero, d[1]*one, zero, d[2]*one]
write_nrcosmo1(a.out, one, trk, alpha, ahat)
print(f"{a.out}: {a.kind} n={a.n} alpha min {alpha.min():.17g} max {alpha.max():.17g} "
      f"mean {alpha.mean():.17g}")
