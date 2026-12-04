"""Batched draws of the code for many seeds: the mode amplitudes of `noise = mukhanov_sasaki`, `noise_draws =
independent` (stream 3, dof 0 and 256, entity of the wave vector, step 0, draw 0, kind normal).

This is a second implementation of python/nrpic/rng.py `normal2` (itself the twin of athenak/src/utils/rng.hpp):
one scalar function, compiled by numba for processors and for a card. It is NOT trusted on its own: screen.py
compares it with the twin bit for bit at the start of every run (and test_screen.py over many seeds).
Integer arithmetic is exact; the floating-point part repeats the twin's operations in the twin's order (single
correctly rounded operations, no product followed by a sum that a compiler could contract).

    kernel(seeds[B], ent[M], ca[M], cb[M], i1[M], s1[M], i2[M], out[B, P, 2])
writes, for every seed and wave vector, the coefficient c = a A + i b B (A = (z1 + i z2)/sqrt 2 of dof 0,
B of dof 256; ca = a/sqrt 2, cb = b/sqrt 2) at the flat position i1 of the half spectrum (as c, or as conj c
when s1 = -1) and, where i2 >= 0, conj c at i2 (the plane n_z = 0). `draws` returns the four normals themselves.
"""
import math

import numpy as np
from numba import cuda, njit, prange, uint64, int64, float64

_M0 = np.uint64(0xD2E7470EE14C6C93)
_M1 = np.uint64(0xCA5A826395121157)
_W0 = np.uint64(0x9E3779B97F4A7C15)
_W1 = np.uint64(0xBB67AE8584CAA73B)
_MASK32 = np.uint64(0xFFFFFFFF)
_MASK26 = np.uint64(0x3FFFFFF)
_S32 = np.uint64(32)
_S38 = np.uint64(38)
_S12 = np.uint64(12)
_ZERO = np.uint64(0)
_KIND_NORMAL = np.uint64(16)            # draw 0, kind 1 (normal): (0 << 8) | (1 << 4)
_HALF = np.int64(1 << 26)
_LIM = np.int64(1 << 52)
_PI_HALF = float.fromhex("0x1.921fb54442d18p+0")
_LN2_32 = float.fromhex("0x1.62e42fefa39efp+4")
_TWO_M82 = 2.0 ** -82
STREAM_A = np.uint64((3 << 32) | (1 << 16) | 0)          # rng.stochastic_mode_stream(0)
STREAM_B = np.uint64((3 << 32) | (1 << 16) | 256)        # rng.stochastic_mode_stream(256)


def _mulhi(a, b):
    a0 = a & _MASK32
    a1 = a >> _S32
    b0 = b & _MASK32
    b1 = b >> _S32
    p00 = a0 * b0
    p01 = a0 * b1
    p10 = a1 * b0
    p11 = a1 * b1
    mid = (p00 >> _S32) + (p01 & _MASK32) + (p10 & _MASK32)
    return p11 + (p01 >> _S32) + (p10 >> _S32) + (mid >> _S32)


def _make(jit):
    mulhi = jit(_mulhi)

    def accept(w):
        a = int64(2) * int64(w >> _S38) + int64(1) - _HALF
        b = int64(2) * int64((w >> _S12) & _MASK26) + int64(1) - _HALF
        return a, b, a * a + b * b

    accept = jit(accept)

    def normal2(seed, stream, entity):
        for block in range(16):
            x0 = entity
            x1 = _ZERO
            x2 = _ZERO                          # step 0
            x3 = _KIND_NORMAL + uint64(block)
            k0 = seed
            k1 = stream
            for r in range(10):
                if r > 0:
                    k0 = k0 + _W0
                    k1 = k1 + _W1
                hi0 = mulhi(_M0, x0)
                lo0 = _M0 * x0
                hi1 = mulhi(_M1, x2)
                lo1 = _M1 * x2
                y0 = hi1 ^ x1 ^ k0
                y2 = hi0 ^ x3 ^ k1
                x0 = y0
                x1 = lo1
                x2 = y2
                x3 = lo0
            a, b, ss = accept(x0)
            if ss >= _LIM:
                a, b, ss = accept(x1)
            if ss >= _LIM:
                a, b, ss = accept(x2)
            if ss >= _LIM:
                a, b, ss = accept(x3)
            if ss < _LIM:
                ga = 1.0
                gb = float64(ss) * _TWO_M82
                for _ in range(10):
                    t = 0.5 * (ga + gb)
                    gb = math.sqrt(ga * gb)
                    ga = t
                val = _PI_HALF / ga
                val = val - _LN2_32
                if not val > 0.0:
                    val = 0.0
                val = 2.0 * val
                f = math.sqrt(val / float64(ss))
                return float64(a) * f, float64(b) * f
        return 0.0, 0.0

    return jit(normal2)


_normal2_cpu = _make(njit(inline="never", cache=False))


@njit(parallel=True)
def _fill_cpu(seeds, ent, ca, cb, i1, s1, i2, out):
    for ib in prange(seeds.shape[0]):
        for m in range(ent.shape[0]):
            z1, z2 = _normal2_cpu(seeds[ib], STREAM_A, ent[m])
            w1, w2 = _normal2_cpu(seeds[ib], STREAM_B, ent[m])
            cr = ca[m] * z1 - cb[m] * w2
            ci = ca[m] * z2 + cb[m] * w1
            out[ib, i1[m], 0] = cr
            out[ib, i1[m], 1] = s1[m] * ci
            if i2[m] >= 0:
                out[ib, i2[m], 0] = cr
                out[ib, i2[m], 1] = -ci


@njit(parallel=True)
def _draws_cpu(seeds, ent, out):
    for ib in prange(seeds.shape[0]):
        for m in range(ent.shape[0]):
            z1, z2 = _normal2_cpu(seeds[ib], STREAM_A, ent[m])
            w1, w2 = _normal2_cpu(seeds[ib], STREAM_B, ent[m])
            out[ib, m, 0] = z1
            out[ib, m, 1] = z2
            out[ib, m, 2] = w1
            out[ib, m, 3] = w2


_gpu = {}


def _patch_numba_context():
    """numba 0.61.2 of pytorch-conda/2.8 with Delta's driver (CUDA 13.2 on the nodes): the driver call
    cuCtxGetDevice(CUdevice*) through numba's ctypes binding ends in a segmentation fault as soon as a context
    exists (found 2026-12-04, JOURNAL entry 2). The call only asks which card the current context is on; a step
    of this screen sees ONE card (srun --gpus=1), so the answer is 0. Replaces that one method; refuses to run
    with several cards visible."""
    from ctypes import byref
    from numba.cuda.cudadrv import driver as drv, drvapi
    if getattr(drv._ActiveContext, "_pbh_screen_patch", False):
        return
    if len(cuda.gpus) != 1:
        raise RuntimeError("fastdraws on a card needs exactly one visible card (srun --gpus=1)")

    def _enter(self):
        is_top = False
        if hasattr(self._tls_cache, "ctx_devnum"):
            hctx, devnum = self._tls_cache.ctx_devnum
        else:
            hctx = drvapi.cu_context(0)
            drv.driver.cuCtxGetCurrent(byref(hctx))
            hctx = hctx if hctx.value else None
            devnum = None
            if hctx is not None:
                devnum = 0
                self._tls_cache.ctx_devnum = (hctx, devnum)
                is_top = True
        self._is_top = is_top
        self.context_handle = hctx
        self.devnum = devnum
        return self

    drv._ActiveContext.__enter__ = _enter
    drv._ActiveContext._pbh_screen_patch = True


def _gpu_kernels():
    if not _gpu:
        _patch_numba_context()
        normal2 = _make(cuda.jit(device=True))

        @cuda.jit
        def fill(seeds, ent, ca, cb, i1, s1, i2, out):
            ib, m = cuda.grid(2)
            if ib < seeds.shape[0] and m < ent.shape[0]:
                z1, z2 = normal2(seeds[ib], STREAM_A, ent[m])
                w1, w2 = normal2(seeds[ib], STREAM_B, ent[m])
                cr = ca[m] * z1 - cb[m] * w2
                ci = ca[m] * z2 + cb[m] * w1
                out[ib, i1[m], 0] = cr
                out[ib, i1[m], 1] = s1[m] * ci
                if i2[m] >= 0:
                    out[ib, i2[m], 0] = cr
                    out[ib, i2[m], 1] = -ci

        @cuda.jit
        def draws(seeds, ent, out):
            ib, m = cuda.grid(2)
            if ib < seeds.shape[0] and m < ent.shape[0]:
                z1, z2 = normal2(seeds[ib], STREAM_A, ent[m])
                w1, w2 = normal2(seeds[ib], STREAM_B, ent[m])
                out[ib, m, 0] = z1
                out[ib, m, 1] = z2
                out[ib, m, 2] = w1
                out[ib, m, 3] = w2

        _gpu["fill"] = fill
        _gpu["draws"] = draws
    return _gpu


def _launch(kern, nb, nm, *args):
    ty = 64
    tx = 4
    kern[((nb + tx - 1) // tx, (nm + ty - 1) // ty), (tx, ty)](*args)


def fill(seeds, ent, ca, cb, i1, s1, i2, out):
    """out[B, P, 2] (zeroed by the caller; numpy arrays on processors, device arrays on a card)."""
    if isinstance(out, np.ndarray):
        _fill_cpu(seeds, ent, ca, cb, i1, s1, i2, out)
    else:
        _launch(_gpu_kernels()["fill"], seeds.shape[0], ent.shape[0], seeds, ent, ca, cb, i1, s1, i2, out)


def draws(seeds, ent, out):
    """out[B, M, 4] = z1, z2 of dof 0 and z1, z2 of dof 256."""
    if isinstance(out, np.ndarray):
        _draws_cpu(seeds, ent, out)
    else:
        _launch(_gpu_kernels()["draws"], seeds.shape[0], ent.shape[0], seeds, ent, out)


@njit(parallel=True)
def reduce_cpu(nu, sep, levels, smax, imax, smin, imin, s2max, s2min, above, below, sums):
    """The reductions of screen.Batched.records for processors, one or two passes per field instead of a dozen
    array passes: nu [B, N, N, N]; per field the maximum, the minimum (as max of -nu), their flat cells and the
    largest value outside the cube of half-width sep around each; above[B, L], below[B, L]: cells beyond
    +-levels (ascending); sums[B, 0] = sum of nu^2."""
    nb, ng = nu.shape[0], nu.shape[1]
    nl = levels.shape[0]
    for ib in prange(nb):
        f = nu[ib].ravel()
        vmax, vmin = f[0], f[0]
        kmax, kmin = 0, 0
        ssq = 0.0
        for k in range(f.shape[0]):
            v = f[k]
            ssq += v * v
            if v > vmax:
                vmax = v
                kmax = k
            elif v < vmin:
                vmin = v
                kmin = k
            if v > levels[0]:
                for il in range(nl):
                    if v > levels[il]:
                        above[ib, il] += 1
            elif v < -levels[0]:
                for il in range(nl):
                    if v < -levels[il]:
                        below[ib, il] += 1
        smax[ib], imax[ib], smin[ib], imin[ib] = vmax, kmax, -vmin, kmin
        sums[ib, 0] = ssq
        a0, a1, a2 = kmax // (ng * ng), (kmax // ng) % ng, kmax % ng
        b0, b1, b2 = kmin // (ng * ng), (kmin // ng) % ng, kmin % ng
        t2max, t2min = -np.inf, -np.inf
        for i in range(ng):
            di = abs(i - a0)
            ei = abs(i - b0)
            ni_a = min(di, ng - di) <= sep
            ni_b = min(ei, ng - ei) <= sep
            for j in range(ng):
                dj = abs(j - a1)
                ej = abs(j - b1)
                nj_a = ni_a and min(dj, ng - dj) <= sep
                nj_b = ni_b and min(ej, ng - ej) <= sep
                for k in range(ng):
                    v = nu[ib, i, j, k]
                    if v > t2max:
                        dk = abs(k - a2)
                        if not (nj_a and min(dk, ng - dk) <= sep):
                            t2max = v
                    if -v > t2min:
                        ek = abs(k - b2)
                        if not (nj_b and min(ek, ng - ek) <= sep):
                            t2min = -v
        s2max[ib], s2min[ib] = t2max, t2min
