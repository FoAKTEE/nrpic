#!/usr/bin/env python3
"""Reading R2 of journal entry 1 (package future/f7): tensor <hhh> and mixed <zeta zeta h> of the 128^3 runs with
tensor sources, against zero at first order, with errors from phase-randomised surrogates of h.

    read_tensor.py OUT --case LABEL=<dump> [--case ...] [--diff LABEL=<dumpT>,<dumpS>] [--surrogates 12]
                   [--projector stencil|continuum|both]

h_ij = TT[gt_ij - delta_ij] of the dump (stencil projector of nghost 4 by default; tensor/check (3b): the
continuum projector leaves a first-order leak of the scalar part); zeta = -R^NR of g3/read_seed.r_nr. For a
--diff case h is TT[gt_T - gt_S] and zeta that of the first dump. Surrogates multiply every mode of h by a
random phase (Hermitian), which keeps the power and polarisation of each mode and removes every three-point
correlation; for the mixed estimator zeta stays fixed. Decision 0069: statistics beyond first order, read with
the first-order kick. Writes OUT/tensor_bispec.json and OUT/fig_f7_tensor.{png,pdf}.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "python", "nrpic"))
sys.path.insert(0, os.path.join(TRK, "g3"))
import bispec as bs  # noqa: E402

EDGES = [1.0, 3.0, 5.5, 10.0, 17.5, 32.0001]
GNAMES = {(0, 0): "gxx", (0, 1): "gxy", (0, 2): "gxz", (1, 1): "gyy", (1, 2): "gyz", (2, 2): "gzz"}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def read_h(path):
    import read_seed as RS
    _, f = RS.fl.ll.read_dump(path, list(GNAMES.values()))
    return {c: f[n] - (1.0 if c[0] == c[1] else 0.0) for c, n in GNAMES.items()}


def read_zeta(path):
    import read_seed as RS
    Rx, h, N = RS.r_nr(path, bs.WORKERS)
    return -Rx, h


def analyse(te, z, h6, projector, nsur, seed):
    g = te.g
    N = te.N
    Hh = bs.tensor_from_fields(h6, g, projector=projector, ng=4)
    Zh = bs.rfft(z)
    Zh[0, 0, 0] = 0.0
    s_z, m_z = g.shell_power(Zh)
    with np.errstate(invalid="ignore", divide="ignore"):
        Pz = g.power_from_table(np.where(m_z > 0, s_z / m_z, 0.0))
    tmpl = te.zzh_template(Pz)
    tmax = max(abs(v) for v in tmpl.values())
    czzh = [c for c in te.cfg_zzh if abs(tmpl[c]) > 1e-6 * tmax]
    T = np.array([tmpl[c] for c in czzh])
    Gf = te.filt_grad(Zh)
    # variances: box rms of the TT field and of zeta
    Hr = bs.half_to_real(Hh, N)
    rms_h = math.sqrt(sum((2.0 if c[0] != c[1] else 1.0) * float(np.mean(Hr[c] ** 2)) for c in bs.COMP))
    del Hr
    Hf = te.filt_tensor(Hh)
    hhh = te.hhh(Hf)
    zzh = te.zzh(Gf, Hf)
    del Hf
    rng = np.random.default_rng(seed)
    sur_hhh, sur_zzh = [], []
    for s in range(nsur):
        Hs = bs.phase_randomise(Hh, g, rng)
        Hsf = te.filt_tensor(Hs)
        r1 = te.hhh(Hsf)
        r2 = te.zzh(Gf, Hsf)
        sur_hhh.append([r1[c] for c in te.cfg_hhh])
        sur_zzh.append([r2[c] for c in czzh])
        del Hsf
    sur_hhh, sur_zzh = np.array(sur_hhh), np.array(sur_zzh)
    v_hhh = np.array([hhh[c] for c in te.cfg_hhh])
    v_zzh = np.array([zzh[c] for c in czzh])
    sd_hhh = sur_hhh.std(0, ddof=1)
    sd_zzh = sur_zzh.std(0, ddof=1)
    # amplitude of the pattern h = c TT[d zeta d zeta] (exact template for Gaussian zeta)
    w = T / sd_zzh ** 2
    c_hat = float(np.sum(v_zzh * w) / np.sum(T * w))
    c_sur = (sur_zzh * w).sum(1) / np.sum(T * w)
    # a single normalised tensor statistic: the chi^2 of the configurations and its surrogate distribution
    chi_h = float(np.sum((v_hhh / sd_hhh) ** 2))
    chi_h_sur = ((sur_hhh / sd_hhh) ** 2).sum(1)
    chi_z = float(np.sum((v_zzh / sd_zzh) ** 2))
    chi_z_sur = ((sur_zzh / sd_zzh) ** 2).sum(1)
    # the rms of the TT[d zeta d zeta] field itself, for scale
    Q = bs.planted_tt_quadratic_scalar(g, z)
    Qr = bs.half_to_real(Q, N)
    rms_q = math.sqrt(sum((2.0 if c[0] != c[1] else 1.0) * float(np.mean(Qr[c] ** 2)) for c in bs.COMP))
    return dict(projector=projector, rms_h=rms_h, rms_zeta=float(z.std()), rms_TTdzdz=rms_q,
                hhh=dict(cfg=[list(c) for c in te.cfg_hhh], value=v_hhh.tolist(), sd=sd_hhh.tolist(),
                         pull=(v_hhh / sd_hhh).tolist(), chi2=chi_h, dof=len(te.cfg_hhh),
                         chi2_sur_mean=float(chi_h_sur.mean()), chi2_sur_sd=float(chi_h_sur.std(ddof=1))),
                zzh=dict(cfg=[list(c) for c in czzh], value=v_zzh.tolist(), sd=sd_zzh.tolist(), template=T.tolist(),
                         pull=(v_zzh / sd_zzh).tolist(), chi2=chi_z, dof=len(czzh),
                         chi2_sur_mean=float(chi_z_sur.mean()), chi2_sur_sd=float(chi_z_sur.std(ddof=1)),
                         c_hat=c_hat, c_sd=float(c_sur.std(ddof=1)), c_sur_mean=float(c_sur.mean()),
                         c_hat_times_rmsq_over_rmsh=c_hat * rms_q / rms_h if rms_h > 0 else None))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--case", action="append", default=[])
    ap.add_argument("--diff", action="append", default=[])
    ap.add_argument("--surrogates", type=int, default=12)
    ap.add_argument("--projector", default="both")
    ap.add_argument("--tag", default="", help="suffix of the output files (several readers in one run directory)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    te = bs.TensorEstimators(128, EDGES)
    projs = ["stencil", "continuum"] if a.projector == "both" else [a.projector]
    res = {}
    for k, spec in enumerate(a.case + a.diff):
        lab, paths = spec.split("=", 1)
        t0 = time.time()
        if "," in paths:
            pT, pS = paths.split(",")
            z, hdr = read_zeta(pT)
            hT, hS = read_h(pT), read_h(pS)
            h6 = {c: hT[c] - hS[c] for c in bs.COMP}
            del hT, hS
            src = [pT, pS]
        else:
            z, hdr = read_zeta(paths)
            h6 = read_h(paths)
            src = [paths]
        res[lab] = dict(dumps=src, time=hdr["time"])
        for pj in projs:
            res[lab][pj] = analyse(te, z, h6, pj, a.surrogates, 4242 + k)
            r = res[lab][pj]
            log(f"{lab} {pj}: rms_h {r['rms_h']:.3e} hhh chi2 {r['hhh']['chi2']:.1f}/{r['hhh']['dof']} "
                f"zzh chi2 {r['zzh']['chi2']:.1f}/{r['zzh']['dof']} c_hat {r['zzh']['c_hat']:.3e} +- {r['zzh']['c_sd']:.1e}"
                f" ({time.time() - t0:.0f} s)")
        json.dump(res, open(os.path.join(a.out, f"tensor_bispec{a.tag}.json"), "w"), indent=1)
    figure(a.out, res, projs, a.tag)
    log("done")


def figure(out, res, projs, tag=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    labs = list(res)
    pj = projs[0]
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.9))
    cols = fs.series_colors(len(labs)) if len(labs) > 5 else fs.SERIES
    for k, lab in enumerate(labs):
        r = res[lab][pj]
        x = np.arange(len(r["hhh"]["pull"])) + 0.1 * (k - len(labs) / 2)
        ax[0].plot(x, r["hhh"]["pull"], "o", ms=2.5, color=cols[k % len(cols)], label=lab)
        x = np.arange(len(r["zzh"]["pull"])) + 0.1 * (k - len(labs) / 2)
        ax[1].plot(x, r["zzh"]["pull"], "o", ms=2.5, color=cols[k % len(cols)], label=lab)
    for a, t in ((ax[0], r"(a) $\langle hhh\rangle$: value / surrogate sd"),
                 (ax[1], r"(b) $\langle\zeta\zeta h\rangle$: value / surrogate sd")):
        a.axhspan(-3, 3, color="grey", alpha=0.15)
        a.axhline(0.0, **fs.GUIDE)
        a.set_xlabel("configuration index")
        a.set_ylabel("pull")
        a.set_title(t, fontsize=8)
        a.set_yscale("symlog", linthresh=3)
    ax[0].legend(fontsize=5.5)
    a = ax[2]
    for k, lab in enumerate(labs):
        for j, p in enumerate(projs):
            r = res[lab][p]["zzh"]
            z = r["c_hat"] / r["c_sd"] if r["c_sd"] > 0 else 0.0
            a.plot(k + 0.15 * j, z, "os"[j], color=cols[k % len(cols)], ms=4, mfc="white" if j else None)
    a.axhspan(-3, 3, color="grey", alpha=0.15)
    a.set_xticks(np.arange(len(labs)))
    a.set_xticklabels(labs, rotation=30, fontsize=6)
    a.set_yscale("symlog", linthresh=3)
    a.set_ylabel(r"$\hat c/\sigma_c$ of $h = c\,{\rm TT}[\partial\zeta\partial\zeta]$")
    a.set_title(f"(c) mixed amplitude (o {projs[0]}" + (f", s {projs[1]})" if len(projs) > 1 else ")"), fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, f"fig_f7_tensor{tag}"))


if __name__ == "__main__":
    main()
