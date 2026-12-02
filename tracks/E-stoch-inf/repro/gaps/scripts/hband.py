#!/usr/bin/env python3
"""Gap G-B (JOURNAL entry 1): per-cell band of |H|/[H] (P1 Fig. 2, bottom panels) at P1's apparent
amplitude, Z4c (S4d) and BSSN (B4d), 64^3 C64S set-up, from the dumps of run_hband.sh.

Per dump: percentiles (figlib.QUANT: 0, .5, 2.5, 16, 50, 84, 97.5, 99.5, 100) of |H|/[H], of
|H - <H>|/[H] and of |M|/[M]; the per-cell mean of |H|/[H] against the record column 4 of the run's
sf.con.hst at the same cycle (check B2); |<H>|/<|H|> (B4). Plateau = median over dumps with N in
[0.75, 2.0]. Check B1: the records byte-equal those of the audit check's S4, B4 (core-v0.10).
Reference at 256^3: the level-0 band of RSF256 (repro/figs/fig/fig2_sr_contrast.json, pct_H_p16/p84),
times (2 pi)^(3/2) (second order in the amplitude). P1's band read by eye from its figure file is
given on the command line (--p1-band LO,HI, a reading, not data).

Usage: hband.py --run RUNDIR --out DIR [--audit-run E-20261201-152103-fae3aad] [--p1-band 4e-12,3e-11]
"""
import argparse
import filecmp
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "..", "figs")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FIGS, "figures"))
import figlib as fl  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
F2 = (2.0 * np.pi) ** 1.5


def one(path, rec):
    h = fl.ll.read_header(path)
    _, f = fl.ll.read_dump(path, ["H", "Hmag", "Mx", "My", "Mz", "Mmag", "chi"])
    rH = np.abs(f["H"]) / f["Hmag"]
    mH = float(f["H"].mean())
    rH0 = np.abs(f["H"] - mH) / f["Hmag"]
    rM = np.sqrt(f["Mx"] ** 2 + f["My"] ** 2 + f["Mz"] ** 2) / f["Mmag"]
    row = rec[rec[:, 1] == h["cycle"]]
    out = dict(time=float(h["time"]), cycle=int(h["cycle"]),
               N=float(-0.5 * np.log(f["chi"].mean())),
               pH=fl.percentiles(rH).tolist(), pH0=fl.percentiles(rH0).tolist(),
               pM=fl.percentiles(rM).tolist(), avgH=float(rH.mean()), avgM=float(rM.mean()),
               meanH_over_meanabsH=float(abs(mH) / np.abs(f["H"]).mean()))
    if row.size:
        out["rec_avgH"] = float(row[-1, 3])
        out["rel_avgH_vs_record"] = abs(out["avgH"] / out["rec_avgH"] - 1.0)
        out["rec_avgM"] = float(row[-1, 6])
        out["rel_avgM_vs_record"] = abs(out["avgM"] / out["rec_avgM"] - 1.0)
    return out


def plateau(rows, key, idx=None, n0=0.75, n1=2.0):
    v = [(r[key][idx] if idx is not None else r[key]) for r in rows if n0 <= r["N"] <= n1]
    return float(np.median(v)) if v else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--audit-run", default="E-20261201-152103-fae3aad")
    ap.add_argument("--p1-band", default=None, help="P1's 68 per cent band read by eye: LO,HI")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {"cases": {}, "byte_equal_records": {}}
    for case, ref in (("S4d", "S4"), ("B4d", "B4")):
        d = os.path.join(a.run, case)
        rec = fl.read_con(os.path.join(d, "sr.sf.con.hst"))
        rows = [one(p, rec) for p in sorted(glob.glob(os.path.join(d, "sr.sf.000??.dump")))]
        for name in ("sr.sf.con.hst", "sr.sf.hst"):
            other = os.path.join(SCR, a.audit_run, ref, name)
            res["byte_equal_records"][f"{case}/{name}"] = (
                filecmp.cmp(os.path.join(d, name), other, shallow=False)
                if os.path.exists(other) else None)
        pl = dict(p16=plateau(rows, "pH", 3), p84=plateau(rows, "pH", 5),
                  p2_5=plateau(rows, "pH", 2), p97_5=plateau(rows, "pH", 6),
                  p0_5=plateau(rows, "pH", 1), p99_5=plateau(rows, "pH", 7),
                  max=plateau(rows, "pH", 8), median=plateau(rows, "pH", 4),
                  avgH=plateau(rows, "avgH"), meanH_over_meanabsH=plateau(rows, "meanH_over_meanabsH"),
                  H0_p16=plateau(rows, "pH0", 3), H0_p84=plateau(rows, "pH0", 5),
                  M_p16=plateau(rows, "pM", 3), M_p84=plateau(rows, "pM", 5))
        recpl = rec[(rec[:, 2] >= 0.75) & (rec[:, 2] <= 2.0)]
        pl["record_avgH_median"] = float(np.median(recpl[:, 3]))
        pl["record_avgM_median"] = float(np.median(recpl[:, 6]))
        res["cases"][case] = dict(rows=rows, plateau=pl,
                                  max_rel_avgH_vs_record=max(r.get("rel_avgH_vs_record", 0) for r in rows),
                                  max_rel_avgM_vs_record=max(r.get("rel_avgM_vs_record", 0) for r in rows),
                                  record=dict(N=rec[:, 2].tolist(), avgH=rec[:, 3].tolist()))
        print(case, json.dumps(pl), "B2 max rel", res["cases"][case]["max_rel_avgH_vs_record"])
    f2 = json.load(open(os.path.join(FIGS, "fig", "fig2_sr_contrast.json")))
    N = np.array(f2["efolds"])
    sel = (N >= 0.75) & (N <= 2.0)
    r256 = dict(p16=float(np.median(np.array(f2["pct_H_p16"])[sel])),
                p84=float(np.median(np.array(f2["pct_H_p84"])[sel])),
                avgH=float(np.median(np.array(f2["avg_H"])[sel])))
    r256.update({k + "_x15.75": v * F2 for k, v in list(r256.items())})
    res["RSF256_level0_256"] = r256
    res["RSF256_curves"] = dict(N=N.tolist(), p16=f2["pct_H_p16"], p84=f2["pct_H_p84"])
    if a.p1_band:
        lo, hi = (float(x) for x in a.p1_band.split(","))
        res["p1_read_by_eye_68"] = [lo, hi]
        s4, b4 = res["cases"]["S4d"]["plateau"], res["cases"]["B4d"]["plateau"]
        res["B3"] = dict(
            p1_mid=float(np.sqrt(lo * hi)), S4d_mid=float(np.sqrt(s4["p16"] * s4["p84"])),
            B4d_mid=float(np.sqrt(b4["p16"] * b4["p84"])),
            p1_above_B4d_band=bool(lo > b4["p84"]), p1_below_S4d_band=bool(hi < s4["p16"]))
        res["B3"]["p1_over_S4d_mid"] = res["B3"]["p1_mid"] / res["B3"]["S4d_mid"]
        res["B3"]["p1_over_B4d_mid"] = res["B3"]["p1_mid"] / res["B3"]["B4d_mid"]
        print("B3", res["B3"])
    print("byte-equal records:", res["byte_equal_records"])
    print("RSF256 x15.75:", r256)
    with open(os.path.join(a.out, "hband.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    figure(res, os.path.join(a.out, "fig_hband"))


def figure(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig = plt.figure(figsize=(7.4, 5.4))
    ax = fig.add_axes([0.10, 0.36, 0.86, 0.60])
    ax2 = fig.add_axes([0.10, 0.08, 0.86, 0.20], sharex=ax)
    for case, col in (("S4d", PAL["blue"]), ("B4d", PAL["red"])):
        rows = res["cases"][case]["rows"]
        N = np.array([r["N"] for r in rows])
        p = np.array([r["pH"] for r in rows])
        for lo, hi, al in ((0, 8, 0.08), (1, 7, 0.14), (2, 6, 0.22), (3, 5, 0.45)):
            ax.fill_between(N, np.maximum(p[:, lo], 1e-17), p[:, hi], color=col, alpha=al, lw=0)
        ax.plot(N, p[:, 4], "-", color=col, lw=1.0,
                label=("Z4c" if case == "S4d" else "BSSN") + r", $64^3$, amplitude $\times(2\pi)^{3/4}$")
        rc = res["cases"][case]["record"]
        ax.plot(rc["N"], rc["avgH"], ":", color=col, lw=0.8)
        ax2.plot(N, [r["meanH_over_meanabsH"] for r in rows], "o-", color=col, ms=3, lw=0.8)
    rc = res["RSF256_curves"]
    Nn = np.array(rc["N"])
    m = Nn <= 2.3
    ax.plot(Nn[m], np.array(rc["p16"])[m] * F2, "--", color="k", lw=0.9,
            label=r"RSF256 (Z4c, $256^3$, level 0) 68% band $\times(2\pi)^{3/2}$")
    ax.plot(Nn[m], np.array(rc["p84"])[m] * F2, "--", color="k", lw=0.9)
    if "p1_read_by_eye_68" in res:
        lo, hi = res["p1_read_by_eye_68"]
        ax.fill_between([0.75, 2.0], [lo, lo], [hi, hi], facecolor="none", edgecolor=PAL["yellow"],
                        hatch="//", lw=1.2, label="P1 Fig. 2, 68% band read by eye")
    ax.set_yscale("log")
    ax.set_ylim(1e-15, 1e-9)
    ax.set_xlim(0, 2.25)
    ax.set_ylabel(r"$|\mathcal{H}|/[\mathcal{H}]$ per cell (bands 68/95/99/100%)")
    ax.legend(loc="lower right", fontsize=7)
    ax2.set_ylabel(r"$|\langle H\rangle|/\langle|H|\rangle$")
    ax2.set_xlabel(r"$\langle\mathcal{N}\rangle$")
    ax2.set_ylim(0, 1.05)
    plt.setp(ax.get_xticklabels(), visible=False)
    fig.savefig(path + ".png", dpi=150)
    fig.savefig(path + ".pdf")


if __name__ == "__main__":
    main()
