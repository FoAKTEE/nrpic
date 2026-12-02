#!/usr/bin/env python3
"""repro/seeds: Gaussian-field estimate of the lower tail of the early ultra-slow-roll widths.

At linear order every Fourier amplitude of the run's fields is a deterministic transfer times one
Gaussian draw per wave vector (the noise is keyed per wave vector; coord/INTERFACES/scalar_field.md),
so across seeds the contrast field of a row (delta phi/phi_b or delta K/K_b at one dump) is a Gaussian
random field. Its law is fixed by its power per wave vector; here the power per lattice shell n^2 =
|n|^2 is measured from the seeds' dumps (|C_k|^2 of the contrast, averaged over the shell's wave vectors
and over the seeds), and realisations are drawn: real white noise -> rfftn -> times sqrt(P(n^2)/n^3)
-> irfftn, the k = 0 mode removed; the reading is the run's (half68 = (P84.13 - P15.87)/2 of the
field). The five rows are drawn from ONE white noise per realisation (amplitudes common to all rows,
the coherent approximation: the rows' ln w correlate at 0.994 or more over the ten seeds), which also
gives the joint statistic J = mean over the rows of ln(w/m10_row).

Approximations [JUDGEMENT]: shell-averaged power (the stencil makes the transfer differ between wave
vectors of one shell at the top shells); coherent rows; linear order (the fields are 1e-5). The power
estimate carries the seeds' own scatter: the bootstrap over seeds (resample the seeds, re-estimate
the power, draw again) gives the spread of the tail probability.

Usage: grf_tail.py --out DIR --dirs CASE_DIR [CASE_DIR ...] [--nmain 8000] [--nboot 20 --nper 800]
       [--m10 predict.json] [--tag NAME]
Reads dumps 6-9 (phi, K) of each case dir with tensor/audit_check/amp_rows.py (unchanged).
Writes grf_<tag>.json (and grf_<tag>_samples.npz).
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tensor", "audit_check"))
from amp_rows import Dump, contrast, half68  # noqa: E402

FAC = (2.0 * np.pi) ** 0.75
ROWS = (("dphi68", "phi", 7), ("dphi68", "phi", 8), ("dphi68", "phi", 9), ("dK68", "K", 6), ("dK68", "K", 7))
P1 = None  # filled from predict.json (the P1 targets of the rows)
N = 64


def shell_index(n):
    k = np.fft.fftfreq(n, d=1.0 / n)
    kz = np.fft.rfftfreq(n, d=1.0 / n)
    n2 = (k[:, None, None] ** 2 + k[None, :, None] ** 2 + kz[None, None, :] ** 2).astype(np.int64)
    w = np.full(n2.shape, 2.0)
    w[:, :, 0] = 1.0
    w[:, :, -1] = 1.0
    return n2, w


def shell_power(c, n2, w, nmax2):
    C = np.fft.rfftn(c)
    p = (C.real ** 2 + C.imag ** 2)
    num = np.bincount(n2.ravel(), weights=(w * p).ravel(), minlength=nmax2 + 1)
    den = np.bincount(n2.ravel(), weights=w.ravel(), minlength=nmax2 + 1)
    return num, den


def read_powers(dirs):
    n2, w = shell_index(N)
    nmax2 = int(n2.max())
    P = {}
    W = {}
    for key, var, i in ROWS:
        name = f"{key}_d{i}"
        P[name] = []
        W[name] = []
        for d in dirs:
            dd = Dump(os.path.join(d, "usr.sf.%05d.dump" % i))
            c = contrast(dd.read(var))
            num, den = shell_power(c, n2, w, nmax2)
            P[name].append(num / np.where(den > 0, den, 1.0))
            W[name].append(half68(c))
        P[name] = np.array(P[name])
        W[name] = np.array(W[name])
    return P, W, n2


def expected_min(v, m):
    """E[min of m iid draws] from the empirical law of v."""
    v = np.sort(v)
    n = v.size
    i = np.arange(n)
    pr = ((n - i) / n) ** m - ((n - i - 1) / n) ** m
    return float(np.sum(v * pr))


def draw(Pshell, n2, nreal, rng, m10):
    """Pshell: dict row -> power per shell (ensemble mean). Returns widths (nreal, nrows), J."""
    names = list(Pshell)
    amp = {nm: np.sqrt(np.maximum(Pshell[nm], 0.0) / N ** 3)[n2] for nm in names}
    for nm in names:
        amp[nm][0, 0, 0] = 0.0
    out = np.empty((nreal, len(names)))
    for r in range(nreal):
        X = np.fft.rfftn(rng.standard_normal((N, N, N)))
        for j, nm in enumerate(names):
            y = np.fft.irfftn(X * amp[nm], s=(N, N, N), axes=(0, 1, 2))
            out[r, j] = half68(y)
    J = np.mean(np.log(out / np.array([m10[nm] for nm in names])[None, :]), axis=1)
    return out, J


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--dirs", nargs="+", required=True)
    ap.add_argument("--nmain", type=int, default=8000)
    ap.add_argument("--nboot", type=int, default=20)
    ap.add_argument("--nper", type=int, default=800)
    ap.add_argument("--m10", default=os.path.join(HERE, "..", "results", "predict.json"))
    ap.add_argument("--tag", default="10")
    ap.add_argument("--seed", type=int, default=20261202)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    pr = json.load(open(a.m10))
    m10 = {nm: pr["rows"][nm]["median10"] for nm in pr["rows"]}
    target = {nm: pr["rows"][nm]["p1_over_fac"] for nm in pr["rows"]}
    J0 = pr["joint"]["J0_p1"]
    P, W, n2 = read_powers(a.dirs)
    names = list(P)
    nseed = len(a.dirs)
    print("read", nseed, "seeds in %.0f s" % (time.time() - t0), flush=True)
    rng = np.random.default_rng(a.seed)
    Pm = {nm: P[nm].mean(0) for nm in names}
    wmain, Jmain = draw(Pm, n2, a.nmain, rng, m10)
    res = {"nseeds": nseed, "dirs": a.dirs, "nmain": a.nmain, "rows": {}, "approximations":
           "shell-averaged power, coherent rows, linear order", "seed": a.seed}
    for j, nm in enumerate(names):
        wv = wmain[:, j]
        q = float((wv < target[nm]).mean())
        res["rows"][nm] = dict(target=target[nm], q=q, q_count=int((wv < target[nm]).sum()),
                               mean=float(wv.mean()), sd=float(wv.std(ddof=1)),
                               p01=float(np.percentile(wv, 1)), p05=float(np.percentile(wv, 5)),
                               p50=float(np.median(wv)), min=float(wv.min()),
                               seeds_mean=float(W[nm].mean()), seeds_sd=float(W[nm].std(ddof=1)),
                               seeds_min=float(W[nm].min()),
                               expected_r50=50 * q, p_r50_zero=(1 - q) ** 50,
                               expected_min60=expected_min(wv, 60))
    res["joint"] = dict(J0=J0, q=float((Jmain < J0).mean()), q_count=int((Jmain < J0).sum()),
                        mean=float(Jmain.mean()), sd=float(Jmain.std(ddof=1)),
                        corr_lnw=np.corrcoef(np.log(wmain).T).round(4).tolist())
    print("main done %.0f s" % (time.time() - t0), json.dumps(res["joint"]), flush=True)
    # bootstrap over seeds
    boot = {nm: [] for nm in names + ["J"]}
    for b in range(a.nboot):
        idx = rng.integers(0, nseed, nseed)
        Pb = {nm: P[nm][idx].mean(0) for nm in names}
        wb, Jb = draw(Pb, n2, a.nper, rng, m10)
        for j, nm in enumerate(names):
            boot[nm].append(float((wb[:, j] < target[nm]).mean()))
        boot["J"].append(float((Jb < J0).mean()))
    for nm in names:
        bq = np.array(boot[nm])
        res["rows"][nm]["q_boot"] = dict(p10=float(np.percentile(bq, 10)), p50=float(np.median(bq)),
                                         p90=float(np.percentile(bq, 90)), values=bq.tolist())
    bq = np.array(boot["J"])
    res["joint"]["q_boot"] = dict(p10=float(np.percentile(bq, 10)), p50=float(np.median(bq)),
                                  p90=float(np.percentile(bq, 90)), values=bq.tolist())
    res["wall_s"] = time.time() - t0
    with open(os.path.join(a.out, f"grf_{a.tag}.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    np.savez_compressed(os.path.join(a.out, f"grf_{a.tag}_samples.npz"), w=wmain, J=Jmain,
                        names=np.array(names), P=np.array([Pm[nm] for nm in names]))
    for nm in names:
        r = res["rows"][nm]
        print(nm, "q=%.4f boot[%.4f %.4f %.4f] mean %.3e sd %.3e min %.3e | seeds mean %.3e sd %.3e min %.3e"
              % (r["q"], r["q_boot"]["p10"], r["q_boot"]["p50"], r["q_boot"]["p90"], r["mean"], r["sd"],
                 r["min"], r["seeds_mean"], r["seeds_sd"], r["seeds_min"]))
    print("J q=%.4f boot %s" % (res["joint"]["q"], res["joint"]["q_boot"]["p50"]), "wall %.0f s" % res["wall_s"])


if __name__ == "__main__":
    main()
