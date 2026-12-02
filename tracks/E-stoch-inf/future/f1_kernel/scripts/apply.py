#!/usr/bin/env python3
"""Applications A1-A4 (JOURNAL entry 2): the radiation-era kernel on the linear spectrum of paper B's inflection
potential (whole range and band-truncated), on the runs' measured spectra (USF256 at 256^3, the G3 ensemble at
128^3), the band problem, and the hybrid term of local non-Gaussianity.

Usage: apply.py OUTDIR --linear <usr_linear run dir> --spectra <g3spec run dir> [--fnl 0.011074] [--quick]
Writes OUTDIR/apply.json, OUTDIR/omega_tables.npz, OUTDIR/fig_{spectra,omega,runs,band}.{pdf,png}
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kt  # noqa: E402
import figstyle as fs  # noqa: E402

TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REF_CSV = os.path.join(TRK, "usr", "results", "usr_spectrum_Nf.csv")


def jdef(o):
    return o.item() if hasattr(o, "item") else str(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--linear", required=True)
    ap.add_argument("--spectra", required=True)
    ap.add_argument("--fnl", type=float, default=0.011074)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    res = {}

    lin = np.loadtxt(os.path.join(a.linear, "usr_linear_spectrum.csv"), delimiter=",")
    kl, dl = lin[:, 0], lin[:, 1]
    ip = int(np.argmax(dl))
    res["linear"] = dict(k_min=kl[0], k_max=kl[-1], peak_k=kl[ip], peak_delta=dl[ip],
                         delta_at_kmax_over_peak=dl[-1] / dl[ip], delta_at_kmin_over_peak=dl[0] / dl[ip])
    P_full = kt.table(kl, dl)
    sup_full = (kl[0], kl[-1])
    csv = np.loadtxt(REF_CSV, delimiter=",")
    ks_ref, dms_ref = csv[:, 1], csv[:, 4]

    g = kt.Grid(tmin=1e-6, tmax=1e7, dz=0.02, s_panels=64)
    g2 = kt.Grid(tmin=1e-6, tmax=1e7, dz=0.01, s_panels=128)
    res["grid"], res["grid_refined"] = g.desc, g2.desc
    cache = {}

    def om(k, pf, sup, grid=g):
        return kt.omega(k, pf, grid, kernel_cache=cache if grid is g else None, support=sup)

    # ---------------- A1: whole range
    # the spectrum is a plateau above k ~ 100 that continues past the table (inflation lasts ~155 e-folds after N*):
    # outputs stop at k = 1000, where the table edge (3e4) is a factor 30 away; checked below against an extension
    k_out = np.geomspace(0.3, 1000.0, 70 if not a.quick else 20)
    O_full = om(k_out, P_full, sup_full)
    sl = np.polyfit(np.log(kl[-230:]), np.log(dl[-230:]), 1)[0]
    kx = np.concatenate([kl, kl[-1] * np.exp(np.arange(0.01, np.log(1e7 / kl[-1]), 0.01))])
    dx = np.concatenate([dl, dl[-1] * (kx[kl.size:] / kl[-1]) ** sl])
    kchk = np.array([100.0, 300.0, 1000.0])
    O_ext = om(kchk, kt.table(kx, dx), (kx[0], kx[-1]))
    O_chk = om(kchk, P_full, sup_full)
    res["uv_extension"] = dict(slope_last_decade=sl, k=kchk, rel=O_ext / O_chk - 1.0)
    jp = int(np.argmax(O_full))
    kk_pk = np.geomspace(k_out[max(jp - 1, 0)], k_out[min(jp + 1, k_out.size - 1)], 21)
    O_pk = om(kk_pk, P_full, sup_full)
    jq = int(np.argmax(O_pk))
    k_pk, O_peak = kk_pk[jq], O_pk[jq]
    res["A1"] = dict(omega_peak=O_peak, k_omega_peak=k_pk, omega_peak_over_delta_peak2=O_peak / dl[ip] ** 2,
                     k_omega_peak_over_k_delta_peak=k_pk / kl[ip])
    # convergence on a subset (T6, application part)
    ksub = k_out[:: max(1, k_out.size // 8)]
    O_sub2 = om(ksub, P_full, sup_full, grid=g2)
    O_sub = om(ksub, P_full, sup_full)
    res["T6_app"] = dict(k=ksub, rel_change=(O_sub2 / O_sub - 1.0), max_abs=float(np.max(np.abs(O_sub2 / O_sub - 1))))

    # ---------------- band-truncated linear (the band of a box)
    bands = {"256": (1.0, 64.0), "128": (1.0, 32.0)}
    kb_out = {b: np.geomspace(1.0, 2.0 * hi, 45 if not a.quick else 12) for b, (lo, hi) in bands.items()}
    O_band, O_fullb, O_shellms = {}, {}, {}
    for b, (lo, hi) in bands.items():
        O_band[b] = om(kb_out[b], kt.table(kl, dl, kmin=lo, kmax=hi), (lo, hi))
        O_fullb[b] = om(kb_out[b], P_full, sup_full)
        sel = ks_ref <= hi
        O_shellms[b] = om(kb_out[b], kt.table(ks_ref[sel], dms_ref[sel]), (1.0, hi))
    res["A3"] = {}
    for b, (lo, hi) in bands.items():
        r = O_band[b] / O_fullb[b]
        inb = kb_out[b] <= hi
        res["A3"][b] = dict(band=[lo, hi], k=kb_out[b], ratio_band_over_full=r,
                            ratio_at=dict((str(x), float(np.interp(np.log(x), np.log(kb_out[b]), r)))
                                          for x in (1, 2, 4, 8, 16, 32, 48, 64) if x <= hi),
                            max_ratio_in_band=float(r[inb].max()), min_ratio_in_band=float(r[inb].min()),
                            table_vs_shells_max_abs=float(np.max(np.abs(O_shellms[b][inb] / O_band[b][inb] - 1))))

    # ---------------- A2: the runs
    d = np.load(os.path.join(a.spectra, "usf256_spectra.npz"))
    k6 = d["k"]
    sp6 = {"NR": d["delta_nr"], "lin": d["delta_lin"], "MS": d["delta_ms"]}
    O6 = {n: om(kb_out["256"], kt.table(k6, v), (1.0, 64.0)) for n, v in sp6.items()}
    e_lin = np.max(np.abs(sp6["NR"] / sp6["lin"] - 1.0))
    e_ms = np.max(np.abs(sp6["NR"] / sp6["MS"] - 1.0))
    inb6 = kb_out["256"] <= 64.0
    res["A2_usf256"] = dict(
        run="E-20261123-021204-2f573ec", dump_pass="E-20261124-130628-6790851", band=[1, 64],
        k=kb_out["256"],
        nr_over_lin=O6["NR"] / O6["lin"], nr_over_ms=O6["NR"] / O6["MS"],
        lin_over_ms=O6["lin"] / O6["MS"], ms_shells_over_lin_table=O6["MS"] / O_band["256"],
        e_max_nr_lin=e_lin, bound_nr_lin=2 * e_lin + e_lin ** 2, e_max_nr_ms=e_ms,
        max_abs_nr_over_lin_in_band=float(np.max(np.abs(O6["NR"][inb6] / O6["lin"][inb6] - 1))),
        max_abs_nr_over_ms_in_band=float(np.max(np.abs(O6["NR"][inb6] / O6["MS"][inb6] - 1))),
        max_abs_nr_over_ms_beyond=float(np.max(np.abs(O6["NR"] / O6["MS"] - 1))))
    g3 = np.load(os.path.join(a.spectra, "g3_spectra.npz"))
    k3 = g3["k"]
    mR, mZ = g3["delta_R"].mean(axis=0), g3["delta_zeta"].mean(axis=0)
    sR = g3["delta_R"].std(axis=0, ddof=1) / np.sqrt(g3["delta_R"].shape[0])
    ms3 = np.interp(k3, ks_ref, dms_ref)
    O3 = {"R": om(kb_out["128"], kt.table(k3, mR), (1.0, 32.0)),
          "zeta": om(kb_out["128"], kt.table(k3, mZ), (1.0, 32.0)),
          "MS": om(kb_out["128"], kt.table(k3, ms3), (1.0, 32.0))}
    inb3 = kb_out["128"] <= 32.0
    res["A2_g3"] = dict(
        nmaps=int(g3["delta_R"].shape[0]), band=[1, 32], k=kb_out["128"],
        spec_R_over_ms_max_abs=float(np.max(np.abs(mR / ms3 - 1))), spec_R_over_ms_rms=float(np.sqrt(np.mean((mR / ms3 - 1) ** 2))),
        spec_zeta_over_R_max_abs=float(np.max(np.abs(mZ / mR - 1))),
        spec_sem_over_ms_median=float(np.median(sR / ms3)),
        R_over_ms=O3["R"] / O3["MS"], zeta_over_R=O3["zeta"] / O3["R"], zeta_over_ms=O3["zeta"] / O3["MS"],
        bound_R_ms=2 * np.max(np.abs(mR / ms3 - 1)) + np.max(np.abs(mR / ms3 - 1)) ** 2,
        max_abs_R_over_ms_in_band=float(np.max(np.abs(O3["R"][inb3] / O3["MS"][inb3] - 1))),
        max_abs_zeta_over_R_in_band=float(np.max(np.abs(O3["zeta"][inb3] / O3["R"][inb3] - 1))))

    # ---------------- A3 continued: the band needed at the peak of Omega
    f1s = np.geomspace(1.0, 40.0, 13 if not a.quick else 5)
    f2s = np.geomspace(1.0, 40.0, 13 if not a.quick else 5)
    scan = np.zeros((f1s.size, f2s.size))
    for i, f1 in enumerate(f1s):
        for j, f2 in enumerate(f2s):
            lo, hi = k_pk / f1, k_pk * f2
            scan[i, j] = om(np.array([k_pk]), kt.table(kl, dl, kmin=lo, kmax=hi), (lo, hi))[0] / O_peak
    best = {}
    for tol in (0.1, 0.01):
        okm = np.abs(scan - 1.0) <= tol
        if okm.any():
            ii, jj = np.nonzero(okm)
            fac = f1s[ii] * f2s[jj]
            m = int(np.argmin(fac))
            best[str(tol)] = dict(k_lo_over_kpk=1.0 / f1s[ii[m]], k_hi_over_kpk=f2s[jj[m]],
                                  band_factor=float(fac[m]), k_lo=k_pk / f1s[ii[m]], k_hi=k_pk * f2s[jj[m]],
                                  cells_at_nmax_N_over_4=int(np.ceil(4 * fac[m])))
    res["A3"]["peak_scan"] = dict(k_omega_peak=k_pk, f_lo=f1s, f_hi=f2s, best=best)

    # ---------------- A4: hybrid term of local non-Gaussianity
    qg = np.geomspace(kl[0], kl[-1], 260 if not a.quick else 60)
    hq = kt.hybrid_correction(qg, P_full, g)
    res["A4"] = {}
    for fnl in (a.fnl, 2.5):
        aa = 0.6 * fnl
        dnl = np.interp(np.log(qg), np.log(kl), dl) + aa * aa * hq
        P_nl = kt.table(qg, dnl)
        O_nl = om(k_out, P_nl, (qg[0], qg[-1]))
        O_lq = om(k_out, kt.table(qg, np.interp(np.log(qg), np.log(kl), dl)), (qg[0], qg[-1]))
        rel = O_nl / O_lq - 1.0
        res["A4"][str(fnl)] = dict(a=aa, dDelta_over_Delta_at_peak=float(aa * aa * np.interp(np.log(kl[ip]), np.log(qg), hq) / dl[ip]),
                                   dDelta_over_Delta_max=float(np.max(aa * aa * hq / np.interp(np.log(qg), np.log(kl), dl))),
                                   dOmega_over_Omega_at_peak=float(np.interp(np.log(k_pk), np.log(k_out), rel)),
                                   dOmega_over_Omega_max_abs=float(np.max(np.abs(rel))), k=k_out, rel=rel)
    res["wall_s"] = time.time() - t0
    with open(os.path.join(a.out, "apply.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else jdef(o))
    np.savez_compressed(os.path.join(a.out, "omega_tables.npz"), k_out=k_out, O_full=O_full,
                        kb256=kb_out["256"], O_band256=O_band["256"], O_full256=O_fullb["256"],
                        kb128=kb_out["128"], O_band128=O_band["128"], O_full128=O_fullb["128"],
                        O6_NR=O6["NR"], O6_lin=O6["lin"], O6_MS=O6["MS"], O3_R=O3["R"], O3_zeta=O3["zeta"],
                        O3_MS=O3["MS"], scan=scan, f1s=f1s, f2s=f2s, qg=qg, hq=hq)

    # ---------------- figures
    fs.use_style()
    import matplotlib.pyplot as plt
    P = fs.PAL
    # spectra
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.14, top=0.96)
    ax.plot(kl, dl, color=P["blue"], label=r"linear MS (whole range)")
    ax.plot(k6, sp6["NR"], ".", ms=1.5, color=P["red"], alpha=0.5, label="USF256 run, shells at $N_f$")
    ax.plot(k3, mR, "o", ms=2.5, color=P["yellow"], mfc="none", label=r"G3 ensemble $R^{\rm NR}$ (256 maps, 128$^3$)")
    ax.axvspan(1, 64, color="0.5", alpha=0.10)
    ax.axvline(32, color="0.5", lw=0.8, ls="--")
    ax.axvline(kl[ip], color="k", lw=0.8, ls=":")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.3, kl[-1])
    ax.set_ylim(1e-7, 3)
    ax.set_xlabel(r"$k/(a_*H_*)$")
    ax.set_ylabel(r"$\Delta_\zeta$")
    ax.legend(loc="lower right")
    fs.save(fig, os.path.join(a.out, "fig_spectra"))
    plt.close(fig)
    # omega
    fig, axs = plt.subplots(2, 1, figsize=(8.0, 6.0), sharex=True)
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.09, top=0.97, hspace=0.06)
    ax = axs[0]
    ax.plot(k_out, O_full, color=P["blue"], label="linear, whole range")
    ax.plot(kb_out["256"], O_band["256"], color=P["red"], label="linear, band 1-64 (256$^3$)")
    ax.plot(kb_out["128"], O_band["128"], color=P["green"], label="linear, band 1-32 (128$^3$)")
    ax.plot(kb_out["256"], O6["NR"], ls="--", color=P["orange"], label="USF256 run spectrum")
    ax.plot(kb_out["128"], O3["R"], ls="--", color=P["yellow"], label="G3 ensemble spectrum")
    ax.axvline(k_pk, color="k", lw=0.8, ls=":")
    ax.set_yscale("log")
    ax.set_ylabel(r"$\Omega_{\rm GW}$ (radiation era)")
    ax.legend(loc="lower right", ncol=2, fontsize=8)
    ax = axs[1]
    ax.plot(kb_out["256"], O_band["256"] / O_fullb["256"], color=P["red"], label="band 1-64 / whole")
    ax.plot(kb_out["128"], O_band["128"] / O_fullb["128"], color=P["green"], label="band 1-32 / whole")
    ax.axvline(64, color=P["red"], lw=0.8, ls=":")
    ax.axvline(32, color=P["green"], lw=0.8, ls=":")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$k/(a_*H_*)$")
    ax.set_ylabel(r"$\Omega_{\rm band}/\Omega_{\rm whole}$")
    ax.legend(loc="lower right")
    fs.save(fig, os.path.join(a.out, "fig_omega"))
    plt.close(fig)
    # runs against linear
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.14, top=0.96)
    ax.plot(kb_out["256"], O6["NR"] / O6["lin"] - 1, color=P["red"], label="USF256: run / same realisation linear")
    ax.plot(kb_out["256"], O6["NR"] / O6["MS"] - 1, color=P["orange"], label="USF256: run / MS")
    ax.plot(kb_out["128"], O3["R"] / O3["MS"] - 1, color=P["yellow"], label=r"G3: $\langle R^{\rm NR}\rangle$ / MS")
    ax.plot(kb_out["128"], O3["zeta"] / O3["R"] - 1, color=P["green"], label=r"G3: $\zeta$ / $R^{\rm NR}$")
    bnd = 2 * e_lin + e_lin ** 2
    ax.axhline(bnd, color="k", ls="--", lw=1.0, label="exact bound, run/linear (USF256)")
    ax.axhline(-bnd, color="k", ls="--", lw=1.0)
    ax.set_xscale("log")
    ax.set_xlabel(r"$k/(a_*H_*)$")
    ax.set_ylabel(r"$\Omega[\Delta_b]/\Omega[\Delta_a]-1$")
    ax.legend(loc="lower left", fontsize=8, ncol=2)
    fs.save(fig, os.path.join(a.out, "fig_runs"))
    plt.close(fig)
    # band scan
    fig, ax = plt.subplots(figsize=(4.4, 3.8))
    fig.subplots_adjust(left=0.17, right=0.86, bottom=0.14, top=0.95)
    im = ax.pcolormesh(f2s, f1s, np.log10(np.abs(scan - 1.0) + 1e-6), cmap="magma", shading="nearest")
    cs = ax.contour(f2s, f1s, np.abs(scan - 1.0), levels=[0.01, 0.1], colors=["w", "c"], linewidths=1.0)
    ax.clabel(cs, fmt={0.01: "1%", 0.1: "10%"}, fontsize=8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$k_{\rm hi}/k_{\rm pk}$")
    ax.set_ylabel(r"$k_{\rm pk}/k_{\rm lo}$")
    cb = fig.colorbar(im, ax=ax, fraction=0.06, pad=0.03)
    cb.set_label(r"$\log_{10}|\Omega_{\rm band}/\Omega-1|$ at the peak")
    fs.save(fig, os.path.join(a.out, "fig_band"))
    plt.close(fig)
    print(json.dumps({k: v for k, v in res.items() if k in ("linear", "A1", "T6_app")}, indent=1,
                     default=lambda o: o.tolist() if hasattr(o, "tolist") else jdef(o)))


if __name__ == "__main__":
    main()
