#!/usr/bin/env python3
"""Reads the record of the mass on coordinate spheres of the Oppenheimer-Snyder card run (q0173)
against prediction OS-M of batch 73 (tracks/core/JOURNAL.md, section "OS run with the mass record").

    os_mass_read.py CARD_RUN_DIR SMOKE_RUN_DIR OUT

CARD_RUN_DIR holds os_mass/os.adm_mass.txt (card, released card executable of core-v0.13, t = 0 to 60 M);
SMOKE_RUN_DIR holds os.adm_mass.txt of the processor smoke test (two cycles, the record of cycle 0).
Columns: 1 cycle, 2 time, then per sphere r = 25, 50, 100: M_adm, M_psi, m_out.

Clauses of OS-M, evaluated as written:
  (a) t = 0: card against processor, every column within 1e-12 relative.
  (b) a record moves from its t = 0 value by at most 1e-6 relative: at r = 100 for t <= 60, at r = 50 for
      t < 30, at r = 25 before the front (t < 14); the front time of the prediction is t_f = (r - 5)/sqrt(2).
  (c) M_adm(r)/(1 + 1/2r)^3 - 1 and M_psi(r) - 1 within 1e-3 at every record outside the passage (the
      records before t_f(r); the end of the passage was not predicted, so later records are reported only).
  (d) m_out = 0 on all three spheres at every record.
  (e) cost 0.1 to 0.3 card-hours (read from the run manifest by the caller; passed with --card-hours).
Also measured: the first time each quantity leaves its t = 0 value by 1e-6, 1e-4, 1e-3 (the width of the
passage asked for by (b)).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "python")))

RADII = (25.0, 50.0, 100.0)
M = 1.0


def load(path):
    return np.loadtxt(path, comments="#", ndmin=2)


def first_time(t, dev, thr):
    idx = np.nonzero(np.abs(dev) > thr)[0]
    return float(t[idx[0]]) if idx.size else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("card")
    ap.add_argument("smoke")
    ap.add_argument("out")
    ap.add_argument("--card-hours", type=float, default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    card = load(os.path.join(a.card, "os_mass", "os.adm_mass.txt"))
    smoke = load(os.path.join(a.smoke, "os.adm_mass.txt"))
    t = card[:, 1]
    res, ck = {"t_last": float(t[-1]), "records": int(len(t))}, {}

    # (a)
    c0, s0 = card[0, 2:], smoke[0, 2:]
    den = np.maximum(np.abs(c0), np.abs(s0))
    rel = np.where(den > 0, np.abs(c0 - s0)/np.where(den > 0, den, 1.0), 0.0)
    res["a_max_rel"] = float(rel.max())
    ck["(a) t = 0 card against processor within 1e-12 relative (largest %.2e)" % rel.max()] = bool(rel.max() <= 1e-12)

    per = {}
    for k, r in enumerate(RADII):
        madm, mpsi, mout = card[:, 2 + 3*k], card[:, 3 + 3*k], card[:, 4 + 3*k]
        tf = (r - 5.0)/np.sqrt(2.0)
        win_b = t <= 60.0 if r == 100.0 else (t < 30.0 if r == 50.0 else t < 14.0)
        d_adm, d_psi = madm/madm[0] - 1.0, mpsi/mpsi[0] - 1.0
        e_adm, e_psi = madm/(M*(1.0 + M/(2.0*r))**3) - 1.0, mpsi/M - 1.0
        pre = t < tf
        row = dict(
            t_front=float(tf),
            b_max_move_adm=float(np.abs(d_adm[win_b]).max()), b_max_move_psi=float(np.abs(d_psi[win_b]).max()),
            c_max_err_adm_pre=float(np.abs(e_adm[pre]).max()), c_max_err_psi_pre=float(np.abs(e_psi[pre]).max()),
            c_max_err_adm_all=float(np.abs(e_adm).max()), c_max_err_psi_all=float(np.abs(e_psi).max()),
            err_adm_t0=float(e_adm[0]), err_psi_t0=float(e_psi[0]),
            err_adm_last=float(e_adm[-1]), err_psi_last=float(e_psi[-1]),
            d_max_mout=float(np.abs(mout).max()),
            first_move={q: {("%g" % thr): first_time(t, d, thr) for thr in (1e-6, 1e-4, 1e-3)}
                        for q, d in (("M_adm", d_adm), ("M_psi", d_psi))},
        )
        per["r=%g" % r] = row
        ck["(b) r = %g: records in the window move by at most 1e-6 (M_adm %.2e, M_psi %.2e)" % (
            r, row["b_max_move_adm"], row["b_max_move_psi"])] = bool(
            max(row["b_max_move_adm"], row["b_max_move_psi"]) <= 1e-6)
        ck["(c) r = %g: within 1e-3 of the known mass before t_f = %.1f (M_adm %.2e, M_psi %.2e)" % (
            r, tf, row["c_max_err_adm_pre"], row["c_max_err_psi_pre"])] = bool(
            max(row["c_max_err_adm_pre"], row["c_max_err_psi_pre"]) <= 1e-3)
        ck["(d) r = %g: m_out = 0 at every record (largest %.1e)" % (r, row["d_max_mout"])] = bool(
            row["d_max_mout"] == 0.0)
        per["r=%g" % r]["series"] = dict(d_adm=d_adm.tolist(), d_psi=d_psi.tolist(), e_adm=e_adm.tolist(),
                                         e_psi=e_psi.tolist())
    res["spheres"] = per
    if a.card_hours is not None:
        res["e_card_hours"] = a.card_hours
        ck["(e) cost within 0.1 to 0.3 card-hours (%.4f)" % a.card_hours] = bool(0.1 <= a.card_hours <= 0.3)
    res["t"] = t.tolist()
    json.dump(dict(checks=ck, numbers=res), open(os.path.join(a.out, "os_mass_read.json"), "w"), indent=1)

    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH*1.3, 3.2))
    fig.subplots_adjust(left=0.07, right=0.99, bottom=0.17, top=0.9, wspace=0.32)
    cols = (fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"])
    for (k, r), c in zip(enumerate(RADII), cols):
        s = per["r=%g" % r]["series"]
        lab = "r = %g M" % r
        axs[0].semilogy(t, np.maximum(np.abs(s["d_adm"]), 1e-12), color=c, label=lab)
        axs[0].semilogy(t, np.maximum(np.abs(s["d_psi"]), 1e-12), color=c, ls="--")
        axs[1].semilogy(t, np.maximum(np.abs(s["e_adm"]), 1e-12), color=c, label=lab)
        axs[2].semilogy(t, np.maximum(np.abs(s["e_psi"]), 1e-12), color=c, label=lab)
        for ax in axs:
            ax.axvline(per["r=%g" % r]["t_front"], color=c, lw=1.0, ls=":", alpha=0.8)
    axs[0].axhline(1e-6, **fs.MASK_LINE)
    for ax in axs[1:]:
        ax.axhline(1e-3, **fs.MASK_LINE)
    axs[0].set_title("move from t = 0: M_adm (solid), M_psi (dashed)", fontsize=8)
    axs[1].set_title("|M_adm / (1 + M/2r)^3 - 1|", fontsize=8)
    axs[2].set_title("|M_psi - 1|", fontsize=8)
    for ax in axs:
        ax.set_xlabel("t / M")
        ax.set_ylim(1e-12, 3.0)
    axs[0].legend(loc="lower right", fontsize=7)
    fs.save(fig, os.path.join(a.out, "fig_os_mass"))
    for k_, v in ck.items():
        print("%-4s %s" % ("ok" if v else "FAIL", k_))
    for k_, row in per.items():
        print(k_, json.dumps({kk: vv for kk, vv in row.items() if kk != "series"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
