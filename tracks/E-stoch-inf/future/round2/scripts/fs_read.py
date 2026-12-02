#!/usr/bin/env python3
"""future/round2 (Track E, lead batch 66): reading of q0151 E-fs128-r1 (F6/F10 on the published lattice set-up of
arXiv:2412.19731) against round2 JOURNAL entries 2 and 4 (Q1-Q6, Q3a/Q3b), with the knowledge base's units answer
(tracks/kb/lead_b63/TRACK_E_ANSWERS.md item 4 on origin/kb/main: compare at equal width sigma_h of the field).

    fs_read.py RUNDIR OUT

Members: F6A1, F6A1000 (slice at 3/4 k_Nyq, no kicks), F10A1, F10A1000 (kicks at horizon crossing, nmax2 = 2304),
F10S1 (kicks, physical scale 1). h_ij = gt_ij - delta_ij of the dumps; TT power per shell by
nrpic.sf_tensor.tt_power (stencil projector, nghost 4). h_+ in a fixed basis = (h^TT_xx - h^TT_yy)/2 and
h_x = h^TT_xy of the real-space TT field (continuum projector on the mesh FFT; a linear map of the field, so the
skewness of a linear evolution does not depend on the amplitude). Writes OUT/fs_read.json, OUT/fig_fs_read.{png,pdf}.
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)
from nrpic import scalar_field as sf  # noqa: E402
from nrpic import sf_tensor as st  # noqa: E402
import figstyle  # noqa: E402

MEMBERS = ["F6A1", "F6A1000", "F10A1", "F10A1000", "F10S1"]
L = 2.458  # box in 1/H* (round2 entry 2; kb lead_b63 item 4.3)


def tens_hist(path):
    a = np.atleast_2d(np.loadtxt(path))
    return dict(t=a[:, 0], gtTF=a[:, 2], hh_real=a[:, 4], hh_exp=a[:, 6])


def lna_of_t(m_dir):
    a = np.atleast_2d(np.loadtxt(os.path.join(m_dir, "fs.sf.hst")))
    return a[:, 0], a[:, 20]


def tt_real(g6):
    """Real-space TT part (continuum projector) of the six components; returns h_plus, h_cross fields."""
    n = g6.shape[1]
    m = np.fft.fftfreq(n, d=1.0 / n)
    kx, ky, kz = np.meshgrid(m, m, m, indexing="ij")
    k = [kx, ky, kz]
    k2 = kx ** 2 + ky ** 2 + kz ** 2
    k2[0, 0, 0] = 1.0
    P = [[(1.0 if a == b else 0.0) - k[a] * k[b] / k2 for b in range(3)] for a in range(3)]
    idx = {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}
    H = [[None] * 3 for _ in range(3)]
    for (a, b), f in idx.items():
        H[a][b] = H[b][a] = np.fft.fftn(g6[f])

    def tt(i, j):
        s = 0.0
        for a in range(3):
            for b in range(3):
                s = s + (P[i][a] * P[j][b] - 0.5 * P[i][j] * P[a][b]) * H[a][b]
        s[0, 0, 0] = 0.0
        return np.real(np.fft.ifftn(s))

    hxx, hyy, hxy = tt(0, 0), tt(1, 1), tt(0, 1)
    return 0.5 * (hxx - hyy), hxy


def skew(x):
    x = x - x.mean()
    return float(np.mean(x ** 3) / np.mean(x ** 2) ** 1.5)


def main(rundir, out):
    os.makedirs(out, exist_ok=True)
    res = dict(rundir=rundir, members={})
    shells = {}
    for m in MEMBERS:
        d = os.path.join(rundir, m)
        dumps = sorted(glob.glob(os.path.join(d, "fs.sf.*.dump")))
        log = open(os.path.join(d, "athena.log")).read()
        th = tens_hist(os.path.join(d, "fs.sf.tens.hst"))
        con = sf.read_con_history(os.path.join(d, "fs.sf.con.hst"))
        tl, lna = lna_of_t(d)
        r = dict(ndumps=len(dumps), terminated=("# exit=0" in log),
                 t_end=float(th["t"][-1]), N_end=float(lna[-1]), gtTF0=float(th["gtTF"][0]),
                 hh_real0=float(th["hh_real"][0]))
        hrel = con["H_ratio"]  # <|H|/[H]>, column 4
        r["H_rel_t0"] = float(hrel[0])
        r["H_rel_max"] = float(np.max(hrel))
        # Q3a: column 3 against column 5, every row with N <= N* + 7 (whole run) and N <= N* + 4
        Nrow = np.interp(th["t"], tl, lna)
        dev = np.abs(th["gtTF"] / th["hh_real"] - 1.0)
        r["Q3a_max_dev_all"] = float(np.max(dev))
        r["Q3a_max_dev_to_N4"] = float(np.max(dev[Nrow <= 4.0]))
        r["Q3a_N_of_first_2pc"] = float(Nrow[np.argmax(dev > 0.02)]) if np.any(dev > 0.02) else None
        r["Q3a_curve"] = dict(N=Nrow[::10].tolist(), dev=dev[::10].tolist())
        # dumps: TT shell power and one-point statistics of h_+, h_x
        sh = []
        for p in dumps:
            dd = sf.read_dump(p)
            g6, _ = st.dump_tensors(dd)
            pw = st.tt_power(list(g6), L)
            hp, hx = tt_real(g6)
            tmod = p.replace(".dump", ".tmodes")
            sh.append(dict(t=float(dd["time"]), n2=pw["n2"], tt=pw["tt"], count=pw["count"],
                           sig_plus=float(hp.std()), sig_cross=float(hx.std()),
                           skew_plus=skew(hp), skew_cross=skew(hx), tmodes=tmod if os.path.exists(tmod) else None))
        shells[m] = sh
        r["dumps"] = [dict(t=s["t"], sig_plus=s["sig_plus"], sig_cross=s["sig_cross"], skew_plus=s["skew_plus"],
                           skew_cross=s["skew_cross"], var_tt=float(np.sum(s["tt"] * 0) if False else 0.0))
                      for s in sh]
        res["members"][m] = r
    # Q3b: F6A1, per-shell power ratio P(t)/P(0) against the lockstep |h(t)|^2/|h(0)|^2, |n|^2 <= 1024
    q3b = []
    f6 = shells["F6A1"]
    _, rows0 = st.read_tmodes(f6[0]["tmodes"])
    rows0 = np.asarray(rows0)
    h0 = dict(zip(rows0[:, 0].astype(int), rows0[:, 1] ** 2 + rows0[:, 2] ** 2))
    tl, lna = lna_of_t(os.path.join(rundir, "F6A1"))
    for s in f6[1:]:
        _, rows = st.read_tmodes(s["tmodes"])
        rows = np.asarray(rows)
        ht = dict(zip(rows[:, 0].astype(int), rows[:, 1] ** 2 + rows[:, 2] ** 2))
        sel = (s["n2"] <= 1024) & (s["n2"] >= 1)
        p0 = dict(zip(f6[0]["n2"], f6[0]["tt"]))
        devs = []
        for n2, ptt in zip(s["n2"][sel], s["tt"][sel]):
            n2 = int(n2)
            if n2 in h0 and n2 in ht and p0.get(n2, 0) > 0:
                pred = p0[n2] * ht[n2] / h0[n2]
                devs.append((n2, ptt / pred - 1.0))
        devs = np.array(devs)
        q3b.append(dict(t=s["t"], N=float(np.interp(s["t"], tl, lna)), nshell=len(devs),
                        max_abs_dev=float(np.max(np.abs(devs[:, 1]))), median_abs_dev=float(np.median(np.abs(devs[:, 1]))),
                        frac_within_2pc=float(np.mean(np.abs(devs[:, 1]) <= 0.02)),
                        n2=devs[:, 0].tolist(), dev=devs[:, 1].tolist()))
    res["Q3b"] = q3b
    # Q5: F10 against F6 at the same scale, last dump, shells that crossed > 2 e-folds before the end
    # (k/(a H) at N* is 2.556 |n| (k* = 3/4 k_Nyq at |n| = 48 has 122.7): crossing at N* + ln(2.556 |n|))
    q5 = {}
    for a, b in (("F10A1", "F6A1"), ("F10A1000", "F6A1000")):
        sa, sb = shells[a][-1], shells[b][-1]
        n2 = sa["n2"]
        cross = np.log(2.556 * np.sqrt(n2))
        sel = (cross < 5.0) & (n2 <= 1024)
        ratio = sa["tt"][sel] / sb["tt"][sel]
        cnt = sa["count"][sel]
        cv = np.sqrt(2.0 / (2.0 * cnt))  # relative scatter of a shell's power for one realisation pair (JUDGEMENT)
        q5[a + "/" + b] = dict(nshell=int(sel.sum()), frac_within_10pc=float(np.mean(np.abs(ratio - 1) <= 0.10)),
                               frac_within_30pc=float(np.mean(np.abs(ratio - 1) <= 0.30)),
                               median_ratio=float(np.median(ratio)), max_abs_dev=float(np.max(np.abs(ratio - 1))),
                               box_ratio=float(np.sum(sa["tt"][sel] * cnt) / np.sum(sb["tt"][sel] * cnt)),
                               n2=n2[sel].tolist(), ratio=ratio.tolist(), cv=cv.tolist())
    res["Q5"] = q5
    # Q6: skewness of h_+ (fixed basis) at the end, A = 1000 against A = 1, same seed
    q6 = {}
    for a, b in (("F6A1000", "F6A1"), ("F10A1000", "F10A1")):
        sa, sb = shells[a][-1], shells[b][-1]
        q6[a + "-" + b] = dict(skew_plus=[sa["skew_plus"], sb["skew_plus"]], skew_cross=[sa["skew_cross"], sb["skew_cross"]],
                               d_skew_plus=sa["skew_plus"] - sb["skew_plus"], d_skew_cross=sa["skew_cross"] - sb["skew_cross"],
                               sigma_plus=[sa["sig_plus"], sb["sig_plus"]],
                               d_skew_by_time=[shells[a][i]["skew_plus"] - shells[b][i]["skew_plus"] for i in range(len(shells[a]))])
    res["Q6"] = q6
    # kb's equal-width map: FS's sigma_h at A = 1 is 2.30e-5 (isotropic reading) to 1.18e-5 (literal index reading)
    res["equal_width"] = {m: dict(sigma_plus_t0=shells[m][0]["sig_plus"], sigma_plus_end=shells[m][-1]["sig_plus"],
                                  FS_A_equiv_isotropic=shells[m][0]["sig_plus"] / 2.30e-5,
                                  FS_A_equiv_literal=shells[m][0]["sig_plus"] / 1.18e-5) for m in MEMBERS}
    with open(os.path.join(out, "fs_read.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    # figure
    figstyle.use_style()
    import matplotlib.pyplot as plt
    P = figstyle.PAL
    fig, ax = plt.subplots(2, 2, figsize=(8.0, 6.0))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.95, wspace=0.28, hspace=0.32)
    for m, c in (("F6A1", P["red"]), ("F6A1000", P["orange"]), ("F10A1", P["blue"]), ("F10A1000", P["green"])):
        cu = res["members"][m]["Q3a_curve"]
        ax[0, 0].semilogy(cu["N"], np.maximum(cu["dev"], 1e-8), color=c, label=m)
    ax[0, 0].axhline(0.02, color="k", ls="--", lw=1.0)
    ax[0, 0].axvline(4.0, color="grey", alpha=0.4, lw=1.0)
    ax[0, 0].set_xlabel("N - N*")
    ax[0, 0].set_ylabel(r"$|\langle\tilde\gamma^{TF}\tilde\gamma^{TF}\rangle/\langle h h\rangle_{\rm real} - 1|$")
    ax[0, 0].legend(frameon=False, fontsize=8, ncol=2)
    for q, c in zip(q3b, figstyle.series_colors(len(q3b))):
        ax[0, 1].plot(np.sqrt(q["n2"]), q["dev"], ".", ms=3, color=c, label=f"N* + {q['N']:.2f}")
    ax[0, 1].axhspan(-0.02, 0.02, color="grey", alpha=0.2)
    ax[0, 1].set_xlabel("|n|")
    ax[0, 1].set_ylabel("F6A1: P(t)/[P(0) |h(t)|^2/|h(0)|^2] - 1")
    ax[0, 1].legend(frameon=False, fontsize=8)
    for key, c in (("F10A1/F6A1", P["red"]), ("F10A1000/F6A1000", P["blue"])):
        q = q5[key]
        ax[1, 0].plot(np.sqrt(q["n2"]), q["ratio"], ".", ms=3, color=c, label=key)
    q = q5["F10A1/F6A1"]
    ax[1, 0].plot(np.sqrt(q["n2"]), 1 + np.array(q["cv"]), color="k", ls="--", lw=1.0, label="one-realisation scatter")
    ax[1, 0].plot(np.sqrt(q["n2"]), 1 - np.array(q["cv"]), color="k", ls="--", lw=1.0)
    ax[1, 0].axhspan(0.9, 1.1, color="grey", alpha=0.2)
    ax[1, 0].set_ylim(0, 3)
    ax[1, 0].set_xlabel("|n|")
    ax[1, 0].set_ylabel("TT shell power, F10 / F6, last dump")
    ax[1, 0].legend(frameon=False, fontsize=8)
    for key, c in (("F6A1000-F6A1", P["red"]), ("F10A1000-F10A1", P["blue"])):
        tt = [s["t"] for s in shells[key.split("-")[0]]]
        ax[1, 1].plot(tt, q6[key]["d_skew_by_time"], "o-", ms=3, color=c, label=key)
    ax[1, 1].axhline(1e-4, color="k", ls="--", lw=1.0)
    ax[1, 1].axhline(-1e-4, color="k", ls="--", lw=1.0)
    ax[1, 1].set_yscale("symlog", linthresh=1e-5)
    ax[1, 1].set_xlabel("t (1/H*)")
    ax[1, 1].set_ylabel(r"skew($h_+$), A = 1000 minus A = 1")
    ax[1, 1].legend(frameon=False, fontsize=8)
    figstyle.save(fig, os.path.join(out, "fig_fs_read"))
    print(json.dumps({k: v for k, v in res.items() if k in ("Q5", "Q6", "equal_width")}, default=float)[:3000])
    for m in MEMBERS:
        r = res["members"][m]
        print(m, {k: r[k] for k in ("ndumps", "terminated", "t_end", "N_end", "gtTF0", "H_rel_t0", "H_rel_max",
                                    "Q3a_max_dev_all", "Q3a_max_dev_to_N4", "Q3a_N_of_first_2pc")})
    for q in q3b:
        print("Q3b", {k: q[k] for k in ("t", "N", "nshell", "max_abs_dev", "median_abs_dev", "frac_within_2pc")})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
