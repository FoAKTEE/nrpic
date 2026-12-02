#!/usr/bin/env python3
"""Reader of the gauge leg of G3 (G-8-e1: G-8's deck with shift_eta 1.0 instead of 2.0), set against the
mesh leg (G-8 minus G-12u) and the particle leg (G-8 minus G-8-4N) measured by legs_read.py (g3/amend
JOURNAL entry 16). Predictions: entry 14 (G3-E1 and the run items) and entry 18 (P-E1b..d), written before
this reader was run.

Per member legs_read.read_member (status-filtered horizon summary, per-removal ratio to the exact LTB growth,
10 M bins of tau_rem, 50 M window means raw and with A3's vacuum offset, slope windows, card time).
Pairs (legs_read.pair): gauge G-8 - G-8-e1, mesh G-8 - G-12u, particle G-8 - G-8-4N.
Added here: G3-E1 (|window difference| <= 3e-4 from 50 M), P-E1b (gauge below a third of mesh per window
after 100 M), P-E1c (rms of the horizon-mass difference per 50 M window of t against the particle leg's),
P-E1d (growth difference after the 20-40 M mean), the run items of entry 14 (reasons, removal times of
reason 2 against segment starts, badmetric and guard files, t = 0 search).
One figure gauge_read.png; numbers in gauge_read.json.

Usage: gauge_read.py --pvac PROBES_JSON [--out DIR]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import legs_read as L  # noqa: E402
import fluxio  # noqa: E402  (path set by legs_read)
import figstyle  # noqa: E402

S = L.S
MEMBERS = {
    "G-8": L.MEMBERS["G-8"],
    "G-8-e1": dict(run=f"{S}/D-20261201-134058-85c7b81", base="g3g8e1", data=L.DATA_N, h=1 / 8, status=True),
    "G-12u": L.MEMBERS["G-12u"],
    "G-8-4N": L.MEMBERS["G-8-4N"],
}


def growth_after(R, nm):
    th, Mh = R[nm]["th"], R[nm]["Mh"]
    return th, Mh - Mh[(th >= 20) & (th <= 40)].mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pvac", default=None)
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    a = ap.parse_args()
    out = a.out
    os.makedirs(out, exist_ok=True)
    L.OUT = out
    xs, off, src = L.vac_offsets(a.pvac)
    J = dict(vacuum_offsets=dict(cells_per_M=[float(x) for x in xs], offset=[float(v) for v in off],
                                 source={str(k): v for k, v in src.items()}))
    R = {}
    for name, M in MEMBERS.items():
        J[name], R[name] = L.read_member(name, M, xs, off)
        print(name, json.dumps({k: J[name][k] for k in ("G3_G1", "excision", "finder", "tau_end", "mass_last")},
                               default=float), flush=True)
    J["gauge"] = L.pair(J["G-8"], J["G-8-e1"], "G-8", "G-8-e1")
    J["mesh"] = L.pair(J["G-8"], J["G-12u"], "G-8", "G-12u")
    J["particle"] = L.pair(J["G-8"], J["G-8-4N"], "G-8", "G-8-4N")

    # G3-E1, bin-median half (entry 14): every window from 50 M
    gw = J["gauge"]["windows"]
    J["G3_E1"] = dict(max_abs=float(max(abs(r["d"]) for r in gw)), n_windows=len(gw),
                      holds=bool(all(abs(r["d"]) <= 3e-4 for r in gw)),
                      within_expected_1p5e4=bool(all(abs(r["d"]) <= 1.5e-4 for r in gw)),
                      max_abs_corr=float(max(abs(r["d_corr"]) for r in gw)),
                      max_abs_lead=float(max(abs(r["d_lead"]) for r in gw)))
    # P-E1b: gauge below a third of mesh per window after 100 M
    mw = {r["lo"]: r for r in J["mesh"]["windows"]}
    rows_b = []
    for r in gw:
        if r["lo"] >= 100.0 and r["lo"] in mw:
            rows_b.append(dict(lo=r["lo"], gauge=abs(r["d"]), mesh=abs(mw[r["lo"]]["d"]),
                               ratio=abs(r["d"]) / abs(mw[r["lo"]]["d"]),
                               below_third=bool(abs(r["d"]) < abs(mw[r["lo"]]["d"]) / 3)))
    J["P_E1b"] = dict(windows=rows_b, holds=bool(all(x["below_third"] for x in rows_b)))

    # mass differences at common times, 50 M windows of t (P-E1c)
    md = {}
    for nm, (ra, rb) in {"gauge": ("G-8", "G-8-e1"), "mesh": ("G-8", "G-12u"),
                         "particle": ("G-8", "G-8-4N")}.items():
        tt, d = L.mass_diff(R[ra], R[rb])
        rows = []
        for lo in np.arange(0.0, 400.0, 50.0):
            s = (tt >= lo) & (tt < lo + 50)
            if s.sum() > 5:
                rows.append(dict(lo=float(lo), mean=float(d[s].mean()), rms=float(np.sqrt(np.mean(d[s] ** 2))),
                                 sd=float(d[s].std())))
        md[nm] = dict(windows=rows, t=tt, d=d)
    J["mass_diff"] = {k: v["windows"] for k, v in md.items()}
    pw = {r["lo"]: r["rms"] for r in md["particle"]["windows"]}
    above = [r["lo"] for r in md["gauge"]["windows"] if r["lo"] in pw and r["rms"] > pw[r["lo"]]]
    J["P_E1c"] = dict(n_windows=len(md["gauge"]["windows"]), gauge_above_particle=above,
                      holds=bool(len(above) <= 2))
    # P-E1d: growth difference after the 20-40 M mean, 100-400 M
    t8, g8 = growth_after(R, "G-8")
    D = {}
    for nm in ("G-8-e1", "G-12u", "G-8-4N"):
        tb, gb = growth_after(R, nm)
        t = t8[(t8 >= 100) & (t8 <= 400) & (t8 <= tb.max())]
        d = np.interp(t, t8, g8) - np.interp(t, tb, gb)
        D[nm] = dict(mean=float(d.mean()), sd=float(d.std()))
    J["growth_diff_100_400"] = D
    J["P_E1d"] = dict(mean=D["G-8-e1"]["mean"], holds=bool(abs(D["G-8-e1"]["mean"]) <= 2.7e-4))

    # run items of entry 14 for G-8-e1
    M = MEMBERS["G-8-e1"]
    run, base = M["run"], M["base"]
    rem = fluxio.read_removed(os.path.join(run, base + ".removed.bin"))
    rst_t = fluxio.restart_times(os.path.join(run, "rst"))
    if np.any(np.diff(rem["time"]) < 0):
        rem, _ = fluxio.drop_overlaps(rem, rst_t)
    dust = rem["tag"] >= 140
    t2 = rem["time"][dust & (rem["reason"] == 2)]
    seg_starts = [0.0, 153.75, 306.3125]  # chain/events.log: restarts of segments 2 and 3 (wall-clock stops)
    late2 = [float(x) for x in t2 if not any(s <= x <= s + 2.0 for s in seg_starts)]
    J["run_items"] = dict(
        reason2_times=[float(x) for x in t2[:50]], n_reason2=int(t2.size), n_reason2_late=len(late2),
        n_reason5=int(np.sum(rem["reason"] == 5)),
        badmetric=sorted(os.path.basename(p) for p in glob.glob(os.path.join(run, "*badmetric*"))),
        guard=sorted(os.path.basename(p) for p in glob.glob(os.path.join(run, "*guard*"))),
        t0=J["G-8-e1"]["finder"]["t0"], t0_G8=J["G-8"]["finder"]["t0"],
        frac_found_after_2M=J["G-8-e1"]["finder"]["frac_found"], card_h=J["G-8-e1"].get("card_h"),
        n_segments=J["G-8-e1"].get("n_segments"), t_last=J["G-8-e1"]["t_last"])
    with open(os.path.join(out, "gauge_read.json"), "w") as f:
        json.dump(J, f, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    figstyle.use_style()
    import matplotlib.pyplot as plt
    col = {"G-8": "C0", "G-8-e1": "C3", "G-12u": "C1", "G-8-4N": "C2"}
    lcol = {"gauge": "C3", "mesh": "C1", "particle": "C2"}
    lab = {"gauge": "gauge: G-8 - G-8-e1", "mesh": "mesh: G-8 - G-12u", "particle": "particles: G-8 - G-8-4N"}
    fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.6))
    A = ax[0, 0]
    for nm in ("G-8", "G-8-e1"):
        rows = [b for b in R[nm]["bins"]["raw"] if b["counted"]]
        A.step([b["lo"] + 5 for b in rows], [100 * b["median"] for b in rows], where="mid", color=col[nm], lw=1,
               label=nm + (" (shift_eta 2)" if nm == "G-8" else " (shift_eta 1)"))
    A.axhline(0.5, ls="--", color="k", lw=0.8, label="+-0.5 %")
    A.axhline(-0.5, ls="--", color="k", lw=0.8)
    A.axhline(0, color="k", lw=0.4)
    A.axvline(50, ls=":", color="0.5", lw=0.8)
    A.set_ylim(-0.6, 0.6)
    A.set_xlabel("proper time of the swallowed dust tau_rem [M]")
    A.set_ylabel("median M_AH/M_LTB - 1 [%]")
    A.legend(fontsize=7, loc="lower right")
    A.set_title("(a) growth law against the exact one, 10 M bins, M/8", fontsize=9)
    Bx = ax[0, 1]
    for i, k in enumerate(("gauge", "mesh", "particle")):
        w = J[k]["windows"]
        x = np.array([v["lo"] + 25 for v in w]) + (i - 1) * 3
        Bx.errorbar(x, [1e4 * v["d"] for v in w], yerr=[1e4 * v["se"] for v in w], fmt="o", ms=3, color=lcol[k],
                    capsize=2, label=lab[k])
    Bx.axhspan(-3, 3, color="0.88", label="G3-E1 bound +-3e-4")
    Bx.axhline(0, color="k", lw=0.4)
    Bx.set_xlabel("tau_rem window centre [M] (50 M windows)")
    Bx.set_ylabel("difference of window means [1e-4]")
    Bx.legend(fontsize=6.5)
    Bx.set_title("(b) the three legs: differences of window means", fontsize=9)
    Cx = ax[1, 0]
    for k in ("gauge", "mesh", "particle"):
        Cx.plot(md[k]["t"], 1e4 * md[k]["d"], color=lcol[k], lw=0.6, label="M_AH " + lab[k])
    Cx.axhline(0, color="k", lw=0.4)
    Cx.set_xlabel("t [M]")
    Cx.set_ylabel("horizon-mass difference [1e-4 M]")
    Cx.legend(fontsize=6.5)
    Cx.set_title("(c) horizon-mass differences at common times", fontsize=9)
    Dx = ax[1, 1]
    for k in ("gauge", "mesh", "particle"):
        w = md[k]["windows"]
        Dx.semilogy([v["lo"] + 25 for v in w], [v["rms"] for v in w], "o-", ms=3, color=lcol[k], label=lab[k])
    Dx.set_xlabel("t window centre [M] (50 M windows)")
    Dx.set_ylabel("rms of the horizon-mass difference [M]")
    Dx.legend(fontsize=6.5)
    Dx.set_title("(d) rms per window (P-E1c: gauge against particles)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "gauge_read.png"), dpi=130)
    for k in ("G3_E1", "P_E1b", "P_E1c", "P_E1d", "growth_diff_100_400", "run_items", "mass_diff"):
        print(k, json.dumps(J[k], default=float))
    for k in ("gauge", "mesh", "particle"):
        print(k, json.dumps({kk: vv for kk, vv in J[k].items() if kk != "windows"}, default=float))
        for r in J[k]["windows"]:
            print("   ", json.dumps(r, default=float))
    for nm in MEMBERS:
        print(nm, "G3_G1", J[nm]["G3_G1"], "slope max", J[nm]["slope"]["max_abs_diff"], "card_h", J[nm].get("card_h"))


if __name__ == "__main__":
    main()
