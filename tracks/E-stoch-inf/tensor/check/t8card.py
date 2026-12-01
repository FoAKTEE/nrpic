#!/usr/bin/env python3
"""T8 of tensor/spec/TESTS.md at 128^3 (nmax2 = 1024) from a card run: the reader of `tcheck.py lin` extended to
the n1024 mode file, plus the ratio legs (b) and (c).

(a) per-mode TT amplitudes c^+_n, c^x_n of gt - delta (stencil projector, the run's own eps) against the
    realisation's own linear amplitudes b^s_n g_n(t): lattice reference (sixth-order symbol q^2) for |n|^2 <= nlow2
    (k <= k_max/2), continuum reference for every shell; rms relative difference per dump, per shell at the end.
(b) r_meas per shell at the last dump: Delta[h^TT_ij] / Delta[R^NR] = 2 <|c+|^2 + |cx|^2> / (L^3 <|R_ll|^2>)
    (SPEC 10; tcheck coefficients carry L^1.5, ladder_lib's do not), against r_ref(k) = q x 16 eps1(N_cross(k)) with
    q = 0.9828 (R6: 0.98195 to 0.98364 over all shells of the quadratic deck) and the tolerance
    3 sqrt(1/(2m) + 1/m), m = modes of the hemisphere shell.
(c) median over shells (more than 10 modes) of r_meas / (16 eps1(N_cross)) against 0.983 +- 0.01.

Usage: t8card.py OUT --run DIR [--nmax2 1024] [--nlow2 256]
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tcheck as tc  # noqa: E402

sys.path.insert(0, os.path.join(tc.TRK, "tensor", "spec", "ref"))
from predictions import n_cross  # noqa: E402

ll = tc.ll
tr = tc.tr
L = tc.L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--run", required=True)
    ap.add_argument("--nmax2", type=int, default=1024)
    ap.add_argument("--nlow2", type=int, default=256)
    ap.add_argument("--modefile", default=os.path.join(HERE, "inputs", "modes_tensor_sr_n1024.txt"))
    ap.add_argument("--nghost", type=int, default=4)
    a = ap.parse_args()
    import figstyle as fs
    import matplotlib.pyplot as plt

    nlist = tc.hemi(a.nmax2)
    n2 = (nlist * nlist).sum(1)
    bp, bx = tc.draws(nlist)
    ref = tc.LinRef()
    ref.mf = tc.read_modefile(a.modefile)
    tt = tc.mesh_tt(a.run, nlist, ng=a.nghost)
    Nm = tt[0]["N"]
    times = np.array([e["time"] for e in tt])
    Ne = ref.bg.N_of_t(times)
    Ne[0] = 0.0
    # continuum reference per shell
    shells = np.unique(n2)
    gshell = {}
    for s in shells:
        gshell[int(s)] = ref.run(int(s), float(s), Ne)[0]
    gcon = np.array([gshell[int(s)] for s in n2])
    # lattice reference for |n|^2 <= nlow2, grouped by the sorted |n| triple (same symbol sum)
    low = n2 <= a.nlow2
    q2lat = tc.lattice_q2(nlist, Nm, a.nghost)
    glat = np.full_like(gcon, np.nan)
    trip = np.sort(np.abs(nlist), axis=1)
    groups = {}
    for m in np.where(low)[0]:
        groups.setdefault(tuple(trip[m]), []).append(m)
    for key, ms in groups.items():
        q2 = float(tc.lattice_q2(np.array([key]), Nm, a.nghost)[0])
        g = ref.run(int(sum(x * x for x in key)), q2, Ne)[0]
        for m in ms:
            glat[m] = g
    res = dict(run=a.run, N=Nm, nmax2=a.nmax2, nlow2=a.nlow2, modes=int(len(nlist)), modes_low=int(low.sum()),
               lattice_groups=len(groups), times=times.tolist(), N_efolds=Ne.tolist())
    e_lat_low, e_con_all, e_con_low = [], [], []
    for it, ent in enumerate(tt):
        cm = np.concatenate([ent["cp"], ent["cx"]])
        rl = np.concatenate([bp * glat[:, it], bx * glat[:, it]])
        rc = np.concatenate([bp * gcon[:, it], bx * gcon[:, it]])
        lw = np.concatenate([low, low])
        e_lat_low.append(float(np.sqrt(np.mean(np.abs(cm - rl)[lw] ** 2) / np.mean(np.abs(rl)[lw] ** 2))) if it > 0 else 0.0)
        e_con_all.append(float(np.sqrt(np.mean(np.abs(cm - rc) ** 2) / np.mean(np.abs(rc) ** 2))) if it > 0 else 0.0)
        e_con_low.append(float(np.sqrt(np.mean(np.abs(cm - rc)[lw] ** 2) / np.mean(np.abs(rc)[lw] ** 2))) if it > 0 else 0.0)
    res.update(e_lat_low=e_lat_low, e_con_all=e_con_all, e_con_low=e_con_low)
    # per-mode relative error at the end against the continuum reference (dispersion bound)
    ent = tt[-1]
    em = np.sqrt((np.abs(ent["cp"] - bp * gcon[:, -1]) ** 2 + np.abs(ent["cx"] - bx * gcon[:, -1]) ** 2)
                 / (np.abs(bp * gcon[:, -1]) ** 2 + np.abs(bx * gcon[:, -1]) ** 2))
    res["per_mode_con_end_rms"] = float(np.sqrt(np.mean(em ** 2)))
    res["per_mode_con_end_max"] = float(em.max())
    res["per_mode_con_end_max_low"] = float(em[low].max())
    eml = np.sqrt((np.abs(ent["cp"] - bp * glat[:, -1]) ** 2 + np.abs(ent["cx"] - bx * glat[:, -1]) ** 2)[low]
                  / (np.abs(bp * glat[:, -1]) ** 2 + np.abs(bx * glat[:, -1]) ** 2)[low])
    res["per_mode_lat_end_max_low"] = float(eml.max())
    res["per_mode_lat_end_rms_low"] = float(np.sqrt(np.mean(eml ** 2)))
    # (b), (c): ratio per shell at the last dump
    last = tc.dumps(a.run)[-1]
    hdr = ll.read_header(last)
    modes = ll.Modes(hdr["nx"][0], a.nmax2)
    R = ll.curvature(modes, ll.read_dump(last, ll.CURV_VARS)[1])[0]
    u, inv, cnt = np.unique(modes.n2, return_inverse=True, return_counts=True)
    PR = np.bincount(inv, weights=np.abs(R) ** 2) / cnt
    ut, invt, cntt = np.unique(n2, return_inverse=True, return_counts=True)
    assert np.array_equal(u, ut)
    Ph = np.bincount(invt, weights=np.abs(ent["cp"]) ** 2 + np.abs(ent["cx"]) ** 2) / cntt
    rmeas = 2.0 * Ph / (L ** 3 * PR)
    e1c = np.array([ref.bg.fast(n_cross(ref.bg, math.sqrt(s)))[1] for s in u])
    q = 0.9828
    rref = q * 16.0 * e1c
    tol = 3.0 * np.sqrt(1.0 / (2.0 * cnt) + 1.0 / cnt)
    dev = rmeas / rref - 1.0
    big = cnt > 10
    sig = dev / (tol / 3.0)
    res["b"] = dict(shells=int(len(u)), shells_gt10=int(big.sum()), outside_3sigma=int(np.sum(np.abs(sig) > 3)),
                    outside_3sigma_gt10=int(np.sum(np.abs(sig[big]) > 3)), outside_5sigma=int(np.sum(np.abs(sig) > 5)),
                    max_abs_sigma=float(np.max(np.abs(sig))), chi2_per_shell=float(np.mean(sig ** 2)),
                    r_meas_first=float(rmeas[0]), r_ref_first=float(rref[0]),
                    r_meas_last=float(rmeas[-1]), r_ref_last=float(rref[-1]))
    ratio16 = rmeas / (16.0 * e1c)
    res["c"] = dict(median_r_over_16eps1_gt10=float(np.median(ratio16[big])), reference=0.983,
                    within_0p01=bool(abs(np.median(ratio16[big]) - 0.983) <= 0.01),
                    weighted_mean_gt10=float(np.sum(ratio16[big] * cnt[big]) / np.sum(cnt[big])))
    res["a"] = dict(e_lat_low_max=max(e_lat_low), e_lat_low_end=e_lat_low[-1], e_con_all_end=e_con_all[-1],
                    holds_1e3_low=bool(max(e_lat_low) <= 1e-3), holds_2e2_all=bool(res["per_mode_con_end_rms"] <= 2e-2))
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "t8card.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("times", "N_efolds")}, indent=1))
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.6))
    ax[0].semilogy(times[1:], np.maximum(e_lat_low[1:], 1e-18), "o-", ms=3, color=fs.PAL["blue"],
                   label=r"lattice ref., $|n|^2\leq%d$" % a.nlow2)
    ax[0].semilogy(times[1:], np.maximum(e_con_low[1:], 1e-18), "s:", ms=3, color=fs.PAL["red"],
                   label=r"continuum ref., $|n|^2\leq%d$" % a.nlow2)
    ax[0].semilogy(times[1:], np.maximum(e_con_all[1:], 1e-18), "^--", ms=3, color=fs.PAL["yellow"],
                   label="continuum ref., all")
    ax[0].axhline(1e-3, **fs.GUIDE)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("rms rel. difference of $c^s_n$")
    ax[0].legend(fontsize=5.5, frameon=False)
    ax[1].semilogx(np.sqrt(u), rmeas, ".", ms=2, color=fs.PAL["blue"], label=r"$r_{\rm meas}$")
    ax[1].semilogx(np.sqrt(u), rref, "-", color="k", lw=0.8, label=r"$0.9828\times16\epsilon_1(N_\times)$")
    ax[1].fill_between(np.sqrt(u), rref * (1 - tol), rref * (1 + tol), color="0.85", lw=0)
    ax[1].set_ylim(0.0, 0.45)
    ax[1].set_xlabel("|n|")
    ax[1].set_ylabel(r"$\Delta[h^{TT}]/\Delta[\mathcal{R}]$ at the end")
    ax[1].legend(fontsize=5.5, frameon=False)
    ax[2].semilogx(np.sqrt(u), sig, ".", ms=2, color=fs.PAL["red"])
    ax[2].axhline(3, **fs.GUIDE)
    ax[2].axhline(-3, **fs.GUIDE)
    ax[2].set_xlabel("|n|")
    ax[2].set_ylabel(r"$(r_{\rm meas}/r_{\rm ref}-1)/\sigma_m$")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_t8card"))
    plt.close(fig)


if __name__ == "__main__":
    main()
