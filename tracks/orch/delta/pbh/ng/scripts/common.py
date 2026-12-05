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


def tree_cumulants(grid, pfine, fnl, kernel=None):
    """Tree-level variance and third cumulant of the linearly filtered field sum_n zt_n W(k_n) e^{ikx} for the
    local model zeta = g + (3/5) f (g^2 - <g^2>), g with spectrum pfine on the band:
        var = L^-3 sum_n P W^2,     kappa3 = L^-6 (6/5) f * 3 sum_{n1, n2 in band} P1 P2 W1 W2 W(|n1 + n2|).
    The third leg n3 = -(n1 + n2) is NOT restricted to the band (g^2 has modes up to twice the band edge and the
    filter passes them), so the sum is done on a grid of more than 4 m points per side. kernel: callable of |k|
    (None: 1). Returns (var, kappa3). [First version restricted n3 to the band: journal entry 6.]"""
    p = np.nan_to_num(np.asarray(pfine, float))
    g = E.good_size(4 * grid.m + 2)
    f = np.rint(np.fft.fftfreq(g, 1.0 / g)).astype(np.int64)
    n2 = f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2
    kk = 2 * np.pi / grid.box * np.sqrt(n2)
    w = np.ones(n2.shape) if kernel is None else kernel(kk)
    band = (n2 > 0) & (n2 <= grid.nmax2)
    pw = np.zeros(n2.shape)
    pw[band] = p[n2[band]] * w[band]
    wide = np.where((n2 > 0) & (np.abs(f)[:, None, None] <= 2 * grid.m) & (np.abs(f)[None, :, None] <= 2 * grid.m)
                    & (np.abs(f)[None, None, :] <= 2 * grid.m), w, 0.0)
    var = np.sum(pw[band] * w[band]) / grid.box ** 3
    a = np.fft.ifftn(pw).real * g ** 3
    b = np.fft.ifftn(wide).real * g ** 3
    k3 = 1.2 * fnl * 3.0 * np.sum(a * a * b) / g ** 3 / grid.box ** 6
    return var, k3
