"""Tensor mode file of the two-field deck S2 from Track E's tensor reference (item 4: the tensor sector beside two fields).

    python3 make_tensor.py OUTDIR       writes OUTDIR/S2_tmodes.txt and OUTDIR/tensor_bg.json

Helper mf_check of E-stoch-inf, 2026-12-01. The mode solver is Track E's `tensor/spec/ref/tensor_ref.py` (ModeSolver:
h_NN + (3 - eps1) h_N + (k/(aH))^2 h = 0 from a Bunch-Davies start at k/(aH) = 200, normalisation h = sqrt2 amp v/a,
amp = H*/Mpl); only the background is new: the two-field background of deck S2 from `mfref.CodeCase`, given to the
solver through an adapter with the methods the solver calls (H, eps1, eps2, fast, t). amp = Hs sqrt(8 pi) with
Hs = 1e-5 (H* in G = 1 units, as the scalar mode file; Mpl = 1/sqrt(8 pi)).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mfref as R  # noqa: E402
import make_cases as MC  # noqa: E402
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "tensor", "spec", "ref"))
import tensor_ref as TR  # noqa: E402


class TwoFieldBG:
    """Adapter: background of a CodeCase as functions of N - N* (a = e^N, code units H(0) = 1)."""
    case = "S2"

    def __init__(self, cc):
        self.cc = cc
        self.H0 = 1.0

    def fast(self, N):
        p, pi = self.cc.state_at(float(N))
        b = R.bg_quantities(self.cc.M2, p, pi)
        return b["H"], b["e1"], b["e2"]

    def H(self, N):
        return np.vectorize(lambda x: self.fast(x)[0])(N)

    def eps1(self, N):
        return np.vectorize(lambda x: self.fast(x)[1])(N)

    def eps2(self, N):
        return np.vectorize(lambda x: self.fast(x)[2])(N)


def main(out):
    os.makedirs(out, exist_ok=True)
    c = MC.CASES["S2"]
    cc = R.CodeCase(c["M2"], c["p0"], c["Nstar"], MC.HS, c["nmax2"])
    bg = TwoFieldBG(cc)
    amp = MC.HS * math.sqrt(8 * math.pi)
    ms = TR.ModeSolver(bg, amp, x_start=200.0)
    path = os.path.join(out, "S2_tmodes.txt")
    with open(path, "w") as fh:
        fh.write("# tensor mode file of deck S2 (mf_check/make_tensor.py; solver tensor/spec/ref/tensor_ref.py ModeSolver): "
                 "one polarisation, eps:eps = 2\n")
        fh.write("# n2  Re_h  Im_h  Re_dh/dtau  Im_dh/dtau   (code units, tau = code time, h_k H*^(3/2))\n")
        fh.write(f"# case = S2 (two fields)  H*/Mpl = {amp:.10e}  Bunch-Davies at k/(aH) = 200  H(t*) code = 1\n")
        n = 0
        for n2 in range(1, c["nmax2"] + 1):
            if not R.representable(n2):
                continue
            k = math.sqrt(n2)
            h, hN = ms.solve(k, [0.0], "t")
            hd = hN[0] * 1.0
            fh.write("%d %.17e %.17e %.17e %.17e\n" % (n2, h[0].real, h[0].imag, hd.real, hd.imag))
            n += 1
    print(f"wrote {n} shells to {path}; amp = {amp}")


if __name__ == "__main__":
    main(sys.argv[1])
