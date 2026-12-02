#!/usr/bin/env python3
"""Shell power spectrum of the saved G3 maps (R^NR and zeta at N_f, 128^3) and of the 256^3 USR dump pass.

G3: the baseline members of the 128 mirrored pairs (labels b###, p###, m###; the level-2 members lp/lm are left
out), maps written by g3/read_pilot.py --save-fields (float32, 128^3) in the G3 reading runs that run
E-20261202-130356-ab71a7a lists. Per map: c_n = FFT/N^3, shell mean of |c_n|^2 over the rfft half lattice (a mode
and its mirror have the same |c|^2, so the mean is unbiased), Delta(n) = 4 pi |n|^3 <|c|^2> (L = 2 pi, k = |n|).
USF256: Delta_NR = 4 pi n^3 inj_pnr/inj_count, Delta_lin(realisation) = 4 pi n^3 inj_plin/inj_count, ms_delta,
from the dump pass E-20261124-130628-6790851 at N_f (d00040.npz).

Usage: g3spec.py OUTDIR --read DIR [--read DIR ...] [--usf256 NPZ] [--nmax2 1024]
Writes OUTDIR/g3_spectra.npz, OUTDIR/usf256_spectra.npz, OUTDIR/g3spec.json.
"""
import argparse
import glob
import json
import os
import re
import time

import numpy as np


def shell_power(field, nmax2):
    n = field.shape[0]
    F = np.fft.rfftn(field.astype(np.float64)) / float(n) ** 3
    k1 = np.fft.fftfreq(n, 1.0 / n).astype(np.int64)
    kz = np.arange(n // 2 + 1, dtype=np.int64)
    n2 = k1[:, None, None] ** 2 + k1[None, :, None] ** 2 + kz[None, None, :] ** 2
    m = (n2 >= 1) & (n2 <= nmax2)
    p = (F.real ** 2 + F.imag ** 2)[m]
    idx = n2[m]
    s = np.bincount(idx, weights=p, minlength=nmax2 + 1)
    c = np.bincount(idx, minlength=nmax2 + 1)
    return s, c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--read", action="append", default=[])
    ap.add_argument("--usf256", default=None)
    ap.add_argument("--nmax2", type=int, default=1024)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    pat = re.compile(r"^(b|p|m)(\d{3})_zeta\.npy$")
    files = {}
    for d in a.read:
        for f in sorted(glob.glob(os.path.join(d, "*_zeta.npy"))):
            mm = pat.match(os.path.basename(f))
            if mm is None:
                continue
            lab = mm.group(1) + mm.group(2)
            if lab not in files:
                files[lab] = (f, f[:-len("_zeta.npy")] + "_R.npy")
    labels = sorted(files)
    nm = a.nmax2
    PZ, PR, cnt = [], [], None
    for lab in labels:
        fz, fr = files[lab]
        z = np.load(fz)
        r = np.load(fr)
        sz, c = shell_power(z - z.mean(), nm)
        sr, _ = shell_power(r - r.mean(), nm)
        PZ.append(sz)
        PR.append(sr)
        cnt = c
    PZ, PR = np.array(PZ), np.array(PR)
    shells = np.flatnonzero(cnt > 0)
    kk = np.sqrt(shells.astype(float))
    fac = 4.0 * np.pi * kk ** 3
    dz = fac[None, :] * PZ[:, shells] / cnt[shells][None, :]
    dr = fac[None, :] * PR[:, shells] / cnt[shells][None, :]
    np.savez_compressed(os.path.join(a.out, "g3_spectra.npz"), labels=np.array(labels), n2=shells, k=kk,
                        count=cnt[shells], delta_zeta=dz, delta_R=dr)
    res = dict(nmaps=len(labels), n_b=sum(l[0] == "b" for l in labels), n_p=sum(l[0] == "p" for l in labels),
               n_m=sum(l[0] == "m" for l in labels), nshells=int(shells.size), reads=a.read)
    # pairs: index (p or b) with m of the same number
    if a.usf256:
        d = np.load(a.usf256)
        n2 = d["inj_n2"].astype(float)
        c = d["inj_count"].astype(float)
        f4 = 4.0 * np.pi * n2 ** 1.5
        ms_n2 = d["ms_n2"]
        idx = np.searchsorted(ms_n2, d["inj_n2"])
        np.savez_compressed(os.path.join(a.out, "usf256_spectra.npz"), n2=d["inj_n2"], k=np.sqrt(n2), count=c,
                            delta_nr=f4 * d["inj_pnr"] / c, delta_lin=f4 * d["inj_plin"] / c,
                            delta_ms=d["ms_delta"][idx], W=d["inj_W"], time=float(d["time"]))
        rl = d["inj_pnr"] / d["inj_plin"] - 1.0
        rm = (f4 * d["inj_pnr"] / c) / d["ms_delta"][idx] - 1.0
        res["usf256"] = dict(path=a.usf256, time=float(d["time"]), nshells=int(n2.size),
                             W_min=float(d["inj_W"].min()), nr_over_lin_max_abs=float(np.max(np.abs(rl))),
                             nr_over_lin_rms=float(np.sqrt(np.mean(rl ** 2))),
                             lin_over_ms_mean=float(np.mean((f4 * d["inj_plin"] / c) / d["ms_delta"][idx])),
                             nr_over_ms_rms=float(np.sqrt(np.mean(rm ** 2))))
    res["wall_s"] = time.time() - t0
    with open(os.path.join(a.out, "g3spec.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
