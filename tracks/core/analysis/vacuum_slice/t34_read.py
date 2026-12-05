#!/usr/bin/env python3
"""Tests T3 and T4 of JOURNAL-vacuum-slice.md entry 3: the slice with both constraints
solved against today's slice, at t* and along a run.

    t34_read.py RUNDIR --out OUT

RUNDIR holds the members of vs_runs.py named as in the journal: N/S<cells><p|i><1|h>
(today's and the solved slice at t*; p one draw per pair of wave vectors, i two; amplitude
1 or 1/2), C<cells>n/s (fixed band |n| <= 6 on 32, 64, 128 cells), E4n_p/_m, E4s_p/_m
(sign pairs of the F6 deck to t = 3.2), E4ni, E4si (two draws), R4n, R4s (resolved band,
amplitude 10).  Writes OUT/t34.json, OUT/fig_t3.{png,pdf}, OUT/fig_t4.{png,pdf}; exit
status 1 if a criterion of the journal fails.
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import figstyle as fs          # noqa: E402

A6 = ["Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
W6 = [1.0, 2.0, 2.0, 1.0, 2.0, 1.0]
SUM = re.compile(r"both constraints solved \(slice_constraints = solved[^)]*\): (\d+) "
                 r"corrections, rms H (\S+), rms M \(solvable part\) (\S+); not removed "
                 r"\(box mean and Nyquist corners of M\) (\S+), box mean of M = \((\S+), "
                 r"(\S+), (\S+)\); K_0 (\S+), changed by (\S+)")


def con(d):
    return sf.read_con_history(glob.glob(os.path.join(d, "*.sf.con.hst"))[0])


def first(d):
    c = con(d)
    return dict(rms_h=float(c["H_rms"][0]), rms_m=float(c["M_rms"][0]),
                h_ratio=float(c["H_ratio"][0]), m_ratio=float(c["M_ratio"][0]),
                mean_m=[float(c[k][0]) for k in ("Mx_mean", "My_mean", "Mz_mean")
                        if k in c])


def summary(d):
    for line in open(os.path.join(d, "athena.log")):
        m = SUM.search(line)
        if m:
            g = m.groups()
            return dict(corrections=int(g[0]), rms_h=float(g[1]), rms_m_solvable=float(g[2]),
                        null=float(g[3]), mean_m=[float(g[4]), float(g[5]), float(g[6].rstrip(")"))],
                        k0=float(g[7]), k0_shift=float(g[8]))
    raise RuntimeError("no summary line in " + d)


def dump(d, k=0):
    return sf.read_dump(sorted(glob.glob(os.path.join(d, "*.sf.*.dump")))[k])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rundir")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    R = a.rundir
    res = dict(t3=[], scaling=[], order={}, t4={})
    ok = True
    fails = []

    def check(name, cond):
        nonlocal ok
        if not cond:
            ok = False
            fails.append(name)

    # ------------------------------------------------------------------ T3: at t*
    rows = {}
    for n in (32, 64):
        for dr in ("p", "i"):
            for s in ("1", "h"):
                key = f"{n}{dr}{s}"
                dn, ds = os.path.join(R, "N" + key), os.path.join(R, "S" + key)
                if not (os.path.isdir(dn) and os.path.isdir(ds)):
                    continue
                r = dict(key=key, cells=n, draws="one" if dr == "p" else "two",
                         amplitude=1.0 if s == "1" else 0.5, none=first(dn),
                         solved=first(ds), log=summary(ds))
                r["null_over_today"] = r["solved"]["rms_m"]/r["none"]["rms_m"]
                rows[key] = r
                res["t3"].append(r)
                check(f"T3(ii) rms H solved {key}", r["solved"]["rms_h"] < 1e-11)
                check(f"T3(ii) record equals rest {key}",
                      abs(r["solved"]["rms_m"]/r["log"]["null"] - 1.0) < 1e-3)
                check(f"T3(iv) corrections {key}", r["log"]["corrections"] <= 4)
                check(f"T3(iii) K_0 shift negative {key}", r["log"]["k0_shift"] < 0.0)
                if dr == "i":
                    check(f"T3(ii) two draws {key}",
                          r["null_over_today"] < (0.05 if n == 32 else 0.03))
    for n in (32, 64):
        for dr in ("p", "i"):
            k1, kh = f"{n}{dr}1", f"{n}{dr}h"
            if k1 in rows and kh in rows:
                r1, rh = rows[k1], rows[kh]
                sc = dict(cells=n, draws=r1["draws"],
                          today_h=r1["none"]["rms_h"]/rh["none"]["rms_h"],
                          today_m=r1["none"]["rms_m"]/rh["none"]["rms_m"],
                          solved_m=r1["solved"]["rms_m"]/rh["solved"]["rms_m"],
                          k0_shift=r1["log"]["k0_shift"]/rh["log"]["k0_shift"])
                res["scaling"].append(sc)
                check(f"T3(i) today H s^2 {n}{dr}", abs(sc["today_h"] - 4.0) < 0.02)
                check(f"T3(i) today M s^2 {n}{dr}", abs(sc["today_m"] - 4.0) < 0.02)
                check(f"T3(ii) solved M s^2 {n}{dr}", abs(sc["solved_m"] - 4.0) < 0.02)
                check(f"T3(iii) K_0 s^2 {n}{dr}", abs(sc["k0_shift"] - 4.0) < 0.01)
    # order at the fixed band
    lad = []
    for n in (32, 64, 128):
        dn, ds = os.path.join(R, f"C{n}n"), os.path.join(R, f"C{n}s")
        if not (os.path.isdir(dn) and os.path.isdir(ds)):
            continue
        f0, f1 = dump(dn)["fields"], dump(ds)["fields"]
        aa = sum(w*np.mean(f1[c]**2) for c, w in zip(A6, W6))
        lad.append(dict(cells=n, k0_shift=summary(ds)["k0_shift"], mean_aa=float(aa),
                        ms_dchi=float(np.mean((f1["chi"] - f0["chi"])**2)),
                        rms_h_today=first(dn)["rms_h"], rms_h_solved=first(ds)["rms_h"],
                        corrections=summary(ds)["corrections"]))
    res["order"]["ladder"] = lad
    if len(lad) == 3:
        for q in ("k0_shift", "mean_aa", "ms_dchi"):
            d1, d2 = lad[0][q] - lad[1][q], lad[1][q] - lad[2][q]
            p = float(np.log2(abs(d1/d2))) if d2 != 0 else None
            res["order"][q] = dict(d_32_64=d1, d_64_128=d2, order=p,
                                   rel_32_64=abs(d1/lad[2][q]), rel_64_128=abs(d2/lad[2][q]))
        for q in ("k0_shift", "mean_aa"):
            p = res["order"][q]["order"]
            check(f"T3(v) order of {q}", p is not None and 5.0 <= p <= 7.0)

    # ------------------------------------------------------------ T4: along a run
    def series(tag):
        c = con(os.path.join(R, tag))
        return {k: c[k] for k in ("time", "H_ratio", "M_ratio", "H_rms", "M_rms")}

    t4 = {}
    for lab, tn, ts in (("pair", "E4n_p", "E4s_p"), ("two_draws", "E4ni", "E4si"),
                        ("resolved_x10", "R4n", "R4s")):
        if not os.path.isdir(os.path.join(R, ts)):
            continue
        cn, cs = series(tn), series(ts)
        t = cn["time"]
        w = (t >= 0.2) & (t <= 3.0)
        e = t <= 0.5
        t4[lab] = dict(
            max_m_none=float(cn["M_ratio"][w].max()), max_m_solved=float(cs["M_ratio"][w].max()),
            max_h_none=float(cn["H_ratio"][w].max()), max_h_solved=float(cs["H_ratio"][w].max()),
            t0=dict(h_none=float(cn["H_ratio"][0]), h_solved=float(cs["H_ratio"][0]),
                    m_none=float(cn["M_ratio"][0]), m_solved=float(cs["M_ratio"][0])),
            early_worst_m=float((cs["M_ratio"][e]/cn["M_ratio"][e]).max()),
            early_worst_h=float((cs["H_ratio"][e]/cn["H_ratio"][e]).max()),
            at=[dict(t=float(x), m_none=float(np.interp(x, t, cn["M_ratio"])),
                     m_solved=float(np.interp(x, t, cs["M_ratio"])),
                     h_none=float(np.interp(x, t, cn["H_ratio"])),
                     h_solved=float(np.interp(x, t, cs["H_ratio"])))
                for x in (0.0306, 0.1, 0.25, 0.5, 1.0, 2.0, 2.5, 3.0)])
        t4[lab]["series"] = dict(t=t.tolist(), m_none=cn["M_ratio"].tolist(),
                                 m_solved=cs["M_ratio"].tolist(), h_none=cn["H_ratio"].tolist(),
                                 h_solved=cs["H_ratio"].tolist())
    res["t4"] = t4
    if "pair" in t4:
        check("T4(i) peak of M unchanged",
              abs(t4["pair"]["max_m_solved"]/t4["pair"]["max_m_none"] - 1.0) < 0.02)
    if "resolved_x10" in t4:
        q = t4["resolved_x10"]
        check("T4(iii) resolved: M not raised for t <= 0.5", q["early_worst_m"] <= 1.0)
        check("T4(iii) resolved: H not raised for t <= 0.5", q["early_worst_h"] <= 1.0)
        check("T4(iii) resolved: H lower by 100 at t*", q["t0"]["h_none"]/q["t0"]["h_solved"] > 100.0)
    # the first-order field: odd part of phi and Pi, solved against today's
    odd = []
    if all(os.path.isdir(os.path.join(R, m)) for m in ("E4n_p", "E4n_m", "E4s_p", "E4s_m")):
        nd = len(glob.glob(os.path.join(R, "E4n_p", "*.sf.*.dump")))
        for k in range(nd):
            fn = [dump(os.path.join(R, m), k) for m in ("E4n_p", "E4n_m", "E4s_p", "E4s_m")]
            row = dict(time=fn[0]["time"])
            for v in ("phi", "Pi"):
                on = 0.5*(fn[0]["fields"][v] - fn[1]["fields"][v])
                os_ = 0.5*(fn[2]["fields"][v] - fn[3]["fields"][v])
                row[v] = float(np.sqrt(np.mean((os_ - on)**2))/np.sqrt(np.mean(on**2)))
            odd.append(row)
            check(f"T4(ii) odd part at t = {row['time']:.2f}", row["phi"] < 1e-4 and row["Pi"] < 1e-4)
    res["t4"]["odd_field_change"] = odd
    res["fails"] = fails
    res["pass"] = ok
    with open(os.path.join(a.out, "t34.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    # ------------------------------------------------------------------ figures
    fs.use_style()
    import matplotlib.pyplot as plt
    b, r_ = fs.PAL["blue"], fs.PAL["red"]
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 3.0))
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.27, top=0.96, wspace=0.36)
    keys = [q["key"] for q in res["t3"]]
    x = np.arange(len(keys))
    ax[0].semilogy(x, [q["none"]["rms_h"] for q in res["t3"]], "o", color=b, label="today")
    ax[0].semilogy(x, [q["solved"]["rms_h"] for q in res["t3"]], "s", color=r_, label="solved")
    ax[0].set_ylabel("rms H at t*")
    ax[1].semilogy(x, [q["none"]["rms_m"] for q in res["t3"]], "o", color=b, label="today")
    ax[1].semilogy(x, [q["solved"]["rms_m"] for q in res["t3"]], "s", color=r_,
                   label="solved (what cannot be removed)")
    ax[1].semilogy(x, [max(q["log"]["rms_m_solvable"], 1e-18) for q in res["t3"]], "x", color="k",
                   label="solved, removable part")
    ax[1].set_ylabel("rms M at t*")
    for p in ax[:2]:
        p.set_xticks(x)
        p.set_xticklabels(keys, rotation=90, fontsize=7)
        p.legend(fontsize=7)
    if len(lad) == 3:
        ns = [q["cells"] for q in lad]
        for q, c, lab in (("k0_shift", b, r"shift of $K_0$"), ("mean_aa", r_, r"$\langle A_{ij}A_{ij}\rangle$")):
            d = [abs(lad[i][q] - lad[2][q])/abs(lad[2][q]) for i in range(2)]
            ax[2].loglog(ns[:2], d, "o-", color=c, label=lab)
        ax[2].loglog(ns[:2], [d[0], d[0]/64.0], **fs.GUIDE)
        ax[2].set_xlabel("cells (dashed: order 6)")
        ax[2].set_ylabel("relative difference to 128 cells")
        ax[2].set_xticks(ns[:2])
        ax[2].set_xticklabels([str(q) for q in ns[:2]])
        ax[2].minorticks_off()
        ax[2].legend(fontsize=7)
    fs.save(fig, os.path.join(a.out, "fig_t3"))

    fig, ax = plt.subplots(2, 3, figsize=(fs.FULL_WIDTH, 5.0), sharex=True)
    fig.subplots_adjust(left=0.09, right=0.99, bottom=0.09, top=0.94, wspace=0.3, hspace=0.08)
    for j, lab in enumerate(("pair", "two_draws", "resolved_x10")):
        if lab not in t4:
            continue
        s = t4[lab]["series"]
        t = np.array(s["t"])
        ax[0, j].semilogy(t, np.maximum(s["m_none"], 1e-18), color=b, label="today")
        ax[0, j].semilogy(t, np.maximum(s["m_solved"], 1e-18), color=r_, ls="--", label="solved")
        ax[1, j].semilogy(t, np.maximum(s["h_none"], 1e-18), color=b, label="today")
        ax[1, j].semilogy(t, np.maximum(s["h_solved"], 1e-18), color=r_, ls="--", label="solved")
        ax[0, j].set_title({"pair": "F6, one draw per pair", "two_draws": "F6, two draws",
                            "resolved_x10": r"$|n|\leq 4$, amplitude 10"}[lab], fontsize=10)
        ax[1, j].set_xlabel("t")
        ax[0, j].legend(fontsize=8)
    ax[0, 0].set_ylabel(r"$\langle|M|/[M]\rangle$")
    ax[1, 0].set_ylabel(r"$\langle|H|/[H]\rangle$")
    fs.save(fig, os.path.join(a.out, "fig_t4"))

    for q in res["t3"]:
        print(q["key"], "today rms H %.3e M %.3e | solved rms H %.3e M %.3e null %.3e (%.4f of today) "
              "corr %d dK0 %.6e" % (q["none"]["rms_h"], q["none"]["rms_m"], q["solved"]["rms_h"],
                                    q["solved"]["rms_m"], q["log"]["null"], q["null_over_today"],
                                    q["log"]["corrections"], q["log"]["k0_shift"]))
    for q in res["scaling"]:
        print("scaling", json.dumps(q))
    print("order", json.dumps(res["order"]))
    for lab in t4:
        if lab != "odd_field_change":
            print(lab, json.dumps({k: v for k, v in t4[lab].items() if k not in ("series",)}))
    print("odd", json.dumps(odd))
    print("PASS" if ok else "FAIL: " + "; ".join(fails))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
