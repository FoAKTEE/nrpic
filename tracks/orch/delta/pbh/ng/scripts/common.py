"""Shared set-up of the ng scripts: the mode sets and shells of the two models, spectra, the C_l radii."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NG = os.path.join(HERE, "..")
sys.path.insert(0, NG)
sys.path.insert(0, os.path.join(NG, "..", "analysis"))
import estimators as E  # noqa: E402

BOX = 2 * np.pi
M1_AMPS = ("1e-3", "2e-3", "5e-3", "1e-2")
M1_RESULTS = os.path.join(NG, "..", "m1", "results")
M1_INPUTS = os.path.join(NG, "..", "m1", "inputs")
# radii of C_l in units of 1/k_p: the mean critical profile of the M1 build (2.44), the maximum of the kernel
# G(kr) = (4/3) kr j1(kr) (2.74, a monochromatic peak), the maximum of sigma[C_l] of the M1 build (3.2)
CL_RADII_KP = (2.44, 2.74, 3.2)


def grid_for(model, n=128):
    """BispecGrid of a model's box. m0: band |n|^2 <= 64, unit shells 1..8. m1: |n|^2 <= 1024 (the 128^3 band;
    the same shells are used on 256^3 members, whose extra band 32 < |n| <= 64 is not measured), unit shells
    1..8, then [8.5, 10.5), [10.5, 12.5), [12.5, 16.5), [16.5, 20.5), [20.5, 25.5), [25.5, 32]."""
    if model == "m0":
        return E.BispecGrid(n, BOX, 64)
    if model == "m1":
        e2 = E.unit_shell_edges2(1024, wide_from=9, wide_edges=(8.5, 10.5, 12.5, 16.5, 20.5, 25.5, 32.0))
        return E.BispecGrid(n, BOX, 1024, edges2=e2)
    raise ValueError(model)


def m1_linear_pfine(tag, nmax2=1024):
    """Tree-level spectrum of M1 per |n|^2 at N_f from the M1 build's shell factors X_f (run
    orch-20261204-134248-9ccbecb): <|zt_n|^2> = L^3 |X_f|^2 for L = 2 pi, i.e. P = |X_f|^2 (m1/scripts/
    smoke_read.py: |fftn/N^3|^2 (2 pi)^3 / |X|^2 = 1)."""
    d = np.load(os.path.join(M1_RESULTS, f"shells_p{tag}.npz"))
    p = np.full(nmax2 + 1, np.nan)
    sel = d["n2"] <= nmax2
    p[d["n2"][sel]] = np.abs(d["X_f"][sel]) ** 2
    return p


def m0_like_pfine(nmax2=64, calp_edge=2e-3):
    """calP = calp_edge (|n|/8)^4: the rising spectrum of the M0 box's band (shape only; the synthetic stand-in
    for M0 until its measured spectrum is used)."""
    n2 = np.arange(nmax2 + 1, dtype=float)
    q = np.sqrt(np.maximum(n2, 1e-30))
    p = 2 * np.pi ** 2 * calp_edge * (q / 8.0) ** 4 / q ** 3
    p[0] = 0.0
    return p


def cl_kernel(r):
    from compaction import kernel_g
    return lambda k: kernel_g(k * r)


def tree_cumulants(grid, pfine, fnl, kern_n2=None):
    """Tree-level variance and third cumulant of the linearly filtered field sum_n zt_n W(|n|) e^{ikx} for the
    local model: var = L^-3 sum_n P W^2, kappa3 = L^-6 sum_{closed} B W W W with B = (6/5) f [P1 P2 + perm].
    kern_n2: W per |n|^2 (None: 1). Returns (var, kappa3)."""
    p = np.nan_to_num(np.asarray(pfine, float))
    w = np.ones_like(p) if kern_n2 is None else kern_n2

    def whole(fn):
        v = np.zeros(grid.n2.shape)
        v[grid.band] = fn[grid.n2[grid.band]]
        return np.fft.ifftn(v).real * grid.g ** 3

    var = np.sum(grid.count_n2 * p * w * w) / grid.box ** 3
    a = whole(p * w)
    b = whole(w)
    k3 = 1.2 * fnl * 3.0 * np.sum(a * a * b) / grid.g ** 3 / grid.box ** 6
    return var, k3
