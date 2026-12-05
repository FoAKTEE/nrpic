"""Prediction for test R5 (JOURNAL-tt2-ensemble.md, entry 3): how the shell-1 power of
the second-order TT field of an F6 deck grows when the window wave number is doubled,
from an emission integral that shares no code with the reference: a discrete sum over
the pairs k1 + k2 = q of the mode set, analytic mode functions of a massless field on de
Sitter space in the Bunch-Davies state at t = 0 (eta* = -1/(a* H*)), the Green's function
of the TT equation at late time, the window of each mode; with the symbols of the mesh
(first difference in the source, the second-difference frequency in the phases) or with
continuum symbols.  No Runge-Kutta, no metric terms, no stencil in time.

    python3 r5_predict.py <out> [--statistics quantum|classical]

quantum (the default, the prediction of entry 4): the product of two positive-frequency
mode functions for every pair, as in the vacuum expectation value (emission of two
quanta).  classical: the conjugate mode function for the modes of the negative
hemisphere, as one classical realisation of the lattice has it.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402

LENGTH = 2.4580157490224637          # L H* of problems/scalar/f6_scalar.athinput
WINDOWS = {12: (30.674426604524562, 2.5132741228718345),
           6: (15.337213302262281, 1.2566370614359172)}


def shell_power(qvec, nw, nroot=32, nmax2=225, deriv="stencil", neta=8000, chunk=2000,
                statistics="quantum"):
    """Sum over ordered pairs of W1^2 W2^2 sum_s (eps^s : v1 v2)^2 |I|^2 (arbitrary
    units, the same for every window)."""
    sigma, sharp = WINDOWS[nw]
    n, _ = sf.mode_set(nmax2)
    full = np.concatenate([n, -n])
    kc = 2.0*np.pi*np.sqrt((full*full).sum(axis=1))/LENGTH
    v, q2 = t2.symbols(full, nroot, LENGTH, 4, deriv)
    om = np.sqrt(q2.sum(axis=1))
    win = 0.5*(1.0 + np.tanh(sharp*np.log(sigma/kc)))
    lut = -np.ones((nroot,)*3, dtype=np.int64)
    lut[full[:, 0] % nroot, full[:, 1] % nroot, full[:, 2] % nroot] = np.arange(full.shape[0])
    q = np.asarray(qvec)
    k2 = q[None, :] - full
    j = lut[k2[:, 0] % nroot, k2[:, 1] % nroot, k2[:, 2] % nroot]
    i = np.nonzero(j >= 0)[0]
    j = j[i]
    qs, qq2 = t2.symbols(q[None, :], nroot, LENGTH, 4, deriv)
    qq = np.sqrt(qq2.sum())
    ep, ec = st.polarisation(qs)
    ang = (np.einsum("ab,xa,xb->x", ep[0], v[i], v[j])**2
           + np.einsum("ab,xa,xb->x", ec[0], v[i], v[j])**2)
    eta0 = -1.0
    eta = eta0*(1.0 - (np.arange(neta) + 0.5)/neta)          # midpoints of [eta0, 0]
    de = -eta0/neta
    x = qq*eta
    green = -(np.sin(x) - x*np.cos(x))/(qq**3*eta**2)

    def mode(m):
        """Q_k(eta): the continuum Bunch-Davies value at eta0, the mesh's frequency
        after."""
        a0 = (1.0 + 1j*kc[m]*eta0)*np.exp(-1j*kc[m]*eta0)/kc[m]**1.5
        w = om[m][:, None]
        out = (a0/(1.0 + 1j*om[m]*eta0))[:, None]*(1.0 + 1j*w*eta[None, :]) \
            * np.exp(-1j*w*(eta[None, :] - eta0))
        if statistics == "classical":
            # one classical realisation: the coefficient of exp(i k.x) for k in the
            # negative hemisphere is the conjugate of that of -k
            out = np.where((m >= n.shape[0])[:, None], np.conj(out), out)
        return out
    tot = 0.0
    for s0 in range(0, i.size, chunk):
        sl = slice(s0, s0 + chunk)
        integ = (green[None, :]*mode(i[sl])*mode(j[sl])).sum(axis=1)*de
        tot += (win[i[sl]]**2*win[j[sl]]**2*ang[sl]*np.abs(integ)**2).sum()
    return float(tot), int(i.size)


def main():
    out = sys.argv[1]
    stat = "quantum"
    if "--statistics" in sys.argv:
        stat = sys.argv[sys.argv.index("--statistics") + 1]
    os.makedirs(out, exist_ok=True)
    res = dict(statistics=stat)
    for deriv in ("stencil", "continuum"):
        p = {nw: shell_power([1, 0, 0], nw, deriv=deriv, statistics=stat)[0] for nw in (6, 12)}
        res[deriv] = dict(p6=p[6], p12=p[12], ratio=p[12]/p[6])
        print(f"{stat}, {deriv}: shell-1 power, window at 12 over window at 6: "
              f"{p[12]/p[6]:.3f}")
    for qv, lab in (([1, 1, 0], "shell2"), ([1, 1, 1], "shell3"), ([2, 0, 0], "shell4")):
        p = {nw: shell_power(qv, nw, statistics=stat)[0] for nw in (6, 12)}
        res[lab] = dict(p6=p[6], p12=p[12], ratio=p[12]/p[6])
        print(f"{stat}, stencil, {lab}: {p[12]/p[6]:.3f}")
    # the shell mean: the three axes of shell 1 (the ensemble is not isotropic)
    ax = {nw: [shell_power(q, nw, statistics=stat)[0] for q in ([1, 0, 0], [0, 1, 0],
                                                                 [0, 0, 1])] for nw in (6, 12)}
    res["shell1_axes"] = dict(p6=ax[6], p12=ax[12], ratio_of_means=sum(ax[12])/sum(ax[6]),
                              axes_over_mean_12=[3.0*x/sum(ax[12]) for x in ax[12]])
    print(f"{stat}, stencil, shell 1, mean of the three axes: {sum(ax[12])/sum(ax[6]):.3f}; "
          f"axes over their mean (window at 12): "
          f"{[round(3.0*x/sum(ax[12]), 4) for x in ax[12]]}")
    with open(os.path.join(out, f"r5_predict_{stat}.json"), "w") as fp:
        json.dump(res, fp, indent=1)


if __name__ == "__main__":
    main()
