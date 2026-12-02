"""Example of python/nrpic/sf_tt2_mean.py: the ensemble mean of the second-order TT power
per shell of a stochastic deck, in the code's gauge, the Poisson gauge, the flat gauge
and for the gradient stress of the flat-gauge field alone, with the Gaussian standard
deviation of one realisation.

    PYTHONPATH=<repository>/python python3 example.py [deck [mode file [time]]]

Defaults: problems/scalar/sr_stochastic.athinput (beside this file or in the
repository), t = 0.98 (20 steps, 15 s).  One wave vector per lattice orbit of |q|^2 <=
16: an approximation of the shell mean (here within 1 per cent; interface text section
7a); for the shell mean itself and the exact variance use which="hemisphere" and
shell_variance (5 minutes).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for root in (os.path.join(HERE, "..", "..", "..", ".."), "/data/haiyangw/nrpic"):
    # the repository this file lies in; a copy outside one needs PYTHONPATH (or main)
    if os.path.exists(os.path.join(root, "python", "nrpic", "sf_tt2_mean.py")):
        sys.path.insert(0, os.path.join(os.path.abspath(root), "python"))
        break
from nrpic import sf_tt2_mean as tm       # noqa: E402


def find(name):
    for d in (HERE, os.path.join(HERE, "..", "..", "..", "..", "problems", "scalar")):
        if os.path.exists(os.path.join(d, name)):
            return os.path.abspath(os.path.join(d, name))
    raise FileNotFoundError(name)


def main():
    deck = sys.argv[1] if len(sys.argv) > 1 else find("sr_stochastic.athinput")
    modes = sys.argv[2] if len(sys.argv) > 2 else find("sr_stochastic_modes.txt")
    time = float(sys.argv[3]) if len(sys.argv) > 3 else 0.98
    mr = tm.from_deck(deck, ["scalar_field/noise_mode_file=" + modes], n2max=16, which="orbit")
    snap = mr.run(times=[time])[0]
    print(f"{mr.i1.size} pairs of {2*mr.m} modes, {mr.qvec.shape[0]} wave vectors, degrees "
          f"of freedom {mr.dofs}, kicks {'on' if mr.kicks else 'off'}; t = {snap['time']:.4f},"
          f" a = {snap['a']:.4f}, eps1 = {snap['eps1']:.5f}")
    cols = ("code", "poisson", "flat", "dec")
    tab = {v: mr.shell_power(snap["Z"][v]) for v in cols}
    _, leak = mr.leak_factor()
    print(" n2 count " + " ".join(f"{v:>11s}" for v in cols) + "   sd/mean   leak factor")
    for i, n2 in enumerate(tab["code"][0]):
        print(f"{n2:3d} {int(tab['code'][1][i]):5d} "
              + " ".join(f"{tab[v][2][i]:11.4e}" for v in cols)
              + f"   {tab['code'][3][i]/tab['code'][2][i]:7.3f}   {leak[i]:.2e}")
    band = np.abs(mr.shell_power(snap["Z"]["flat"])[2] - mr.shell_power(snap["Z"]["flat2"])[2])
    print(f"band between the two lattice forms of the flat map: at most "
          f"{(band/tab['flat'][2]).max():.1e} of the power")


if __name__ == "__main__":
    main()
