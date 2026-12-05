#!/usr/bin/env python3
"""Reader of the two G3 members of batch 77: G-8-16N (particle leg, G3-G4) and G-12u-e1 (the gauge leg on M/12).

Predictions, written and committed before these runs: g3/amend JOURNAL entries 19 and 21 (G-8-16N) and entry 22
(G-12u-e1); entry 23 names this reader before its first run. Per member legs_read.read_member (status-filtered
horizon summary, per-removal ratio to the exact LTB growth, 10 M bins of tau_rem, 50 M window means, slope
windows, card time from the segment logs).

Part 1, G3-G4 as written (SCOPE_G3 section 4 with A4 S1): at M/8 the rms of M_AH(4N) - M_AH(16N) in 50 M windows
of t after 50 M is below that of M_AH(N) - M_AH(4N) in every window; ratio rms(N-4N)/rms(4N-16N) predicted in
[1.4, 3], refuted if the ordering fails in any window or the ratio leaves [1.2, 4]; the window means e-bar of N,
4N, 16N agree within 0.1 per cent. Beside it (not a criterion): the standard deviation about each window's mean
difference, which separates scatter from an offset.

Part 2, entry 22 as written: Delta_h(w) = e-bar_{h,e1}(w) - e-bar_h(w) for h = 8, 12; q(w) = e-bar_12/e-bar_8;
r(w) = Delta_12/Delta_8 on the six windows of tau_rem 200..450 M. A holds if median r <= 0.60 and r <= 0.75 in
at least five of six; B holds if median r >= 0.75 and r >= 0.60 in at least five of six; neither condition
complete or median in (0.60, 0.75): MIXED (S(w) = (Delta_12 - q Delta_8)/(1 - q), mesh part Delta_8 - S);
median r above 1.33 or Delta_12 of the opposite sign to Delta_8 in three or more windows: NEITHER. Other items
of entry 22: run items, radius ratio of the last search near 400 M in [0.40, 0.60], M_AH(e1) - M_AH(12u) over
300-400 M of t (A about +0.7e-3..+0.9e-3, B about +2.0e-3), G3-G1 bins in [+0.03, +0.25] per cent, G3-G5.

Outputs: g4r_read.json, g4_read.png (part 1), gauge12_read.png (part 2).

Usage: g4r_read.py --pvac PROBES_JSON [--out DIR]
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import legs_read as L  # noqa: E402
import fluxio  # noqa: E402  (path set by legs_read)
import figstyle  # noqa: E402

S = L.S
DATA_16N = f"{S}/D-20261202-092427-3136ab0"
MEMBERS = {
    "G-8": L.MEMBERS["G-8"],
    "G-8-4N": L.MEMBERS["G-8-4N"],
    "G-8-16N": dict(run=f"{S}/D-20261203-023747-73b83c7", base="g3g816n", data=DATA_16N, h=1 / 8, status=True),
    "G-12u": L.MEMBERS["G-12u"],
    "G-8-e1": dict(run=f"{S}/D-20261201-134058-85c7b81", base="g3g8e1", data=L.DATA_N, h=1 / 8, status=True),
    "G-12u-e1": dict(run=f"{S}/D-20261203-222421-27e4f97", base="g3g12ue1", data=L.DATA_N, h=1 / 12, status=True),
}
DECISIVE = (200.0, 250.0, 300.0, 350.0, 400.0, 450.0)


def seg_starts(run):
    """Simulation time at the start of each segment: first 'time=' of each segment log (0 for the first)."""
    out = []
    for f in sorted(glob.glob(os.path.join(run, "chain", "seg*.log"))):
        m = re.search(r"time=([0-9.eE+-]+) cycle=(\d+)", open(f, errors="replace").read())
        if m:
            out.append(float(m.group(1)))
    if not out or out[0] > 1.0:
        out = [0.0] + out
    return out


def run_items(name, M, J):
    run, base = M["run"], M["base"]
    rem = fluxio.read_removed(os.path.join(run, base + ".removed.bin"))
    info = []
    if np.any(np.diff(rem["time"]) < 0):
        rem, info = fluxio.drop_overlaps(rem, fluxio.restart_times(os.path.join(run, "rst")))
    dust = rem["tag"] >= 140
    t2 = rem["time"][dust & (rem["reason"] == 2)]
    ss = seg_starts(run)
    late2 = [float(x) for x in t2 if not any(s <= x <= s + 2.0 for s in ss)]
    return dict(
        segment_start_times=ss, overlaps_dropped=info,
        n_reason=J[name]["excision"], n_reason2=int(t2.size), n_reason2_late=len(late2),
        n_reason5=int(np.sum(rem["reason"] == 5)),
        badmetric=sorted(os.path.basename(p) for p in glob.glob(os.path.join(run, "*badmetric*"))),
        guard=sorted(os.path.basename(p) for p in glob.glob(os.path.join(run, "*guard*"))),
        t0=J[name]["finder"]["t0"], frac_found_after_2M=J[name]["finder"]["frac_found"],
        n_found_after_2M=J[name]["finder"]["found"], n_after_2M=J[name]["finder"]["n_after_2M"],
        card_h_seglogs=J[name].get("card_h"), n_segment_logs=J[name].get("n_segments"), t_last=J[name]["t_last"])


def windows_t(tt, d, lo0=0.0, hi=400.0):
    rows = []
    for lo in np.arange(lo0, hi, 50.0):
        s = (tt >= lo) & (tt < lo + 50)
        if s.sum() > 5:
            rows.append(dict(lo=float(lo), n=int(s.sum()), mean=float(d[s].mean()),
                             rms=float(np.sqrt(np.mean(d[s] ** 2))), sd=float(d[s].std())))
    return rows


def last_search_before(R, t_max=400.0):
    th = R["th"]
    i = int(np.nonzero(th <= t_max + 1e-9)[0][-1])
    return i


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
    # horizon radius column of each member (all rows, for the radius ratio)
    for name, M in MEMBERS.items():
        view = os.path.join(out, "view_" + M["base"])
        hor = fluxio.read_horizon(os.path.join(view, M["base"] + ".horizon_summary_0.txt"))
        R[name]["minradius"] = hor["minradius"]
        R[name]["meanradius"] = hor["meanradius"]

    # ---------------- part 1: G3-G4 ----------------
    P1 = {}
    tA, dA = L.mass_diff(R["G-8"], R["G-8-4N"])
    tB, dB = L.mass_diff(R["G-8-4N"], R["G-8-16N"])
    wA, wB = windows_t(tA, dA), windows_t(tB, dB)
    P1["N_minus_4N"] = wA
    P1["4N_minus_16N"] = wB
    bA = {w["lo"]: w for w in wA}
    rows = []
    for w in wB:
        if w["lo"] >= 50.0 and w["lo"] in bA:
            ra, rb = bA[w["lo"]]["rms"], w["rms"]
            rows.append(dict(lo=w["lo"], rms_N_4N=ra, rms_4N_16N=rb, ratio=ra / rb, ordered=bool(rb < ra),
                             sd_N_4N=bA[w["lo"]]["sd"], sd_4N_16N=w["sd"], sd_ratio=bA[w["lo"]]["sd"] / w["sd"],
                             mean_N_4N=bA[w["lo"]]["mean"], mean_4N_16N=w["mean"]))
    rat = np.array([r["ratio"] for r in rows])
    P1["windows_after_50"] = rows
    P1["ordering_every_window"] = bool(all(r["ordered"] for r in rows))
    P1["ratio_min"], P1["ratio_max"], P1["ratio_median"] = float(rat.min()), float(rat.max()), float(np.median(rat))
    P1["ratio_in_predicted_1p4_3_every_window"] = bool(np.all((rat >= 1.4) & (rat <= 3.0)))
    P1["ratio_in_refutation_band_1p2_4_every_window"] = bool(np.all((rat >= 1.2) & (rat <= 4.0)))
    P1["ratio_median_in_1p4_3"] = bool(1.4 <= np.median(rat) <= 3.0)
    # window means of e_h of N, 4N, 16N within 0.1 per cent
    wm = {nm: {w["lo"]: w for w in J[nm]["windows"]} for nm in ("G-8", "G-8-4N", "G-8-16N")}
    common = sorted(set(wm["G-8"]) & set(wm["G-8-4N"]) & set(wm["G-8-16N"]))
    spread = []
    for lo in common:
        es = [wm[nm][lo]["e"] for nm in ("G-8", "G-8-4N", "G-8-16N")]
        spread.append(dict(lo=lo, e_N=es[0], e_4N=es[1], e_16N=es[2], spread=float(max(es) - min(es)),
                           se_16N=wm["G-8-16N"][lo]["se"]))
    P1["window_means"] = spread
    P1["max_spread"] = float(max(s["spread"] for s in spread))
    P1["window_means_within_1e-3"] = bool(all(s["spread"] <= 1e-3 for s in spread))
    P1["G3_G4_holds_as_written"] = bool(P1["ordering_every_window"] and P1["ratio_in_refutation_band_1p2_4_every_window"]
                                        and P1["window_means_within_1e-3"])
    P1["run_items_16N"] = run_items("G-8-16N", MEMBERS["G-8-16N"], J)
    P1["G3_G1_16N"] = J["G-8-16N"]["G3_G1"]
    P1["slope_16N_max_abs_diff"] = J["G-8-16N"]["slope"]["max_abs_diff"]
    J["G3_G4"] = P1

    # ---------------- part 2: gauge leg on M/12 ----------------
    P2 = {}
    p8 = L.pair(J["G-8-e1"], J["G-8"], "G-8-e1", "G-8")
    p12 = L.pair(J["G-12u-e1"], J["G-12u"], "G-12u-e1", "G-12u")
    d8 = {r["lo"]: r for r in p8["windows"]}
    d12 = {r["lo"]: r for r in p12["windows"]}
    e8 = {w["lo"]: w for w in J["G-8"]["windows"]}
    e12 = {w["lo"]: w for w in J["G-12u"]["windows"]}
    allw = []
    for lo in sorted(set(d8) & set(d12) & set(e8) & set(e12)):
        D8, D12 = d8[lo]["d"], d12[lo]["d"]
        q = e12[lo]["e"] / e8[lo]["e"]
        r = D12 / D8
        sr = abs(r) * np.hypot(d12[lo]["se"] / D12, d8[lo]["se"] / D8)
        Sl = (D12 - q * D8) / (1.0 - q)
        allw.append(dict(lo=lo, Delta_8=D8, se_8=d8[lo]["se"], Delta_12=D12, se_12=d12[lo]["se"], q=q, r=r,
                         sigma_r=float(sr), slicing_part=float(Sl), mesh_part_at_8=float(D8 - Sl),
                         Delta_8_corr=d8[lo]["d_corr"], Delta_12_corr=d12[lo]["d_corr"], decisive=lo in DECISIVE))
    dec = [w for w in allw if w["decisive"]]
    rr = np.array([w["r"] for w in dec])
    med = float(np.median(rr))
    nA = int(np.sum(rr <= 0.75))
    nB = int(np.sum(rr >= 0.60))
    nopp = int(sum(np.sign(w["Delta_12"]) != np.sign(w["Delta_8"]) for w in dec))
    A_holds = bool(med <= 0.60 and nA >= 5)
    B_holds = bool(med >= 0.75 and nB >= 5)
    neither = bool(med > 1.33 or nopp >= 3)
    verdict = "NEITHER" if neither else ("A" if A_holds else ("B" if B_holds else "MIXED"))
    P2.update(windows=allw, n_decisive=len(dec), median_r=med, n_r_le_0p75=nA, n_r_ge_0p60=nB,
              n_opposite_sign=nopp, A_holds=A_holds, B_holds=B_holds, verdict=verdict,
              median_r_in_expected_0p3_0p6=bool(0.3 <= med <= 0.6))
    # other items of entry 22
    i12 = last_search_before(R["G-12u"])
    i1e = last_search_before(R["G-12u-e1"])
    i8 = last_search_before(R["G-8"])
    i8e = last_search_before(R["G-8-e1"])
    P2["radius"] = dict(
        t_12u=float(R["G-12u"]["th"][i12]), minr_12u=float(R["G-12u"]["minradius"][i12]),
        t_12ue1=float(R["G-12u-e1"]["th"][i1e]), minr_12ue1=float(R["G-12u-e1"]["minradius"][i1e]),
        ratio_12=float(R["G-12u-e1"]["minradius"][i1e] / R["G-12u"]["minradius"][i12]),
        t_8=float(R["G-8"]["th"][i8]), minr_8=float(R["G-8"]["minradius"][i8]),
        t_8e1=float(R["G-8-e1"]["th"][i8e]), minr_8e1=float(R["G-8-e1"]["minradius"][i8e]),
        ratio_8=float(R["G-8-e1"]["minradius"][i8e] / R["G-8"]["minradius"][i8]))
    P2["radius"]["ratio_12_in_0p40_0p60"] = bool(0.40 <= P2["radius"]["ratio_12"] <= 0.60)
    md = {}
    for nm, (ra, rb) in {"e1_minus_base_12": ("G-12u-e1", "G-12u"), "e1_minus_base_8": ("G-8-e1", "G-8")}.items():
        tt, d = L.mass_diff(R[ra], R[rb])
        s = (tt >= 300) & (tt < 400)
        md[nm] = dict(t=tt, d=d, mean_300_400=float(d[s].mean()), sd_300_400=float(d[s].std()),
                      windows=windows_t(tt, d))
    P2["mass_diff"] = {k: {kk: vv for kk, vv in v.items() if kk not in ("t", "d")} for k, v in md.items()}
    P2["mass_diff_ratio_12_over_8_300_400"] = md["e1_minus_base_12"]["mean_300_400"] / md["e1_minus_base_8"]["mean_300_400"]
    g1 = J["G-12u-e1"]["G3_G1"]
    P2["G3_G1_12ue1"] = g1
    P2["G3_G1_12ue1_in_0p03_0p25_pct"] = bool(g1["min"] >= 3e-4 and g1["max"] <= 2.5e-3)
    P2["slope_12ue1_max_abs_diff"] = J["G-12u-e1"]["slope"]["max_abs_diff"]
    P2["G3_G5_12ue1_holds"] = bool(P2["slope_12ue1_max_abs_diff"] <= 0.03)
    P2["run_items_12ue1"] = run_items("G-12u-e1", MEMBERS["G-12u-e1"], J)
    P2["t0_mass_12u"] = J["G-12u"]["finder"]["t0"]["mass"]
    P2["t0_diff"] = abs(J["G-12u-e1"]["finder"]["t0"]["mass"] - J["G-12u"]["finder"]["t0"]["mass"])
    J["gauge12"] = P2

    with open(os.path.join(out, "g4r_read.json"), "w") as f:
        json.dump(J, f, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    figstyle.use_style()
    import matplotlib.pyplot as plt
    col = {"G-8": "C0", "G-8-4N": "C2", "G-8-16N": "C4", "G-12u": "C1", "G-8-e1": "C3", "G-12u-e1": "C5"}

    # figure 1: G3-G4
    fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.6))
    A = ax[0, 0]
    for nm, lab in (("G-8", "N"), ("G-8-4N", "4N"), ("G-8-16N", "16N")):
        rws = [b for b in R[nm]["bins"]["raw"] if b["counted"]]
        A.step([b["lo"] + 5 for b in rws], [100 * b["median"] for b in rws], where="mid", color=col[nm], lw=1,
               label=f"{nm} ({lab})")
    A.axhline(0.5, ls="--", color="k", lw=0.8, label="G3-G1 +-0.5 %")
    A.axhline(-0.5, ls="--", color="k", lw=0.8)
    A.axhline(0, color="k", lw=0.4)
    A.axvline(50, ls=":", color="0.5", lw=0.8)
    A.set_ylim(-0.6, 0.6)
    A.set_xlabel("proper time of the swallowed dust tau_rem [M]")
    A.set_ylabel("median M_AH/M_LTB - 1 [%]")
    A.legend(fontsize=7, loc="lower right")
    A.set_title("(a) growth law against the exact one, M/8, three particle numbers", fontsize=9)
    Bx = ax[0, 1]
    Bx.plot(tA, 1e4 * dA, color="C2", lw=0.6, label="M_AH(N) - M_AH(4N)")
    Bx.plot(tB, 1e4 * dB, color="C4", lw=0.6, label="M_AH(4N) - M_AH(16N)")
    Bx.axhline(0, color="k", lw=0.4)
    Bx.set_xlabel("t [M]")
    Bx.set_ylabel("horizon-mass difference [1e-4 M]")
    Bx.legend(fontsize=7)
    Bx.set_title("(b) horizon-mass differences at common search times", fontsize=9)
    Cx = ax[1, 0]
    x = [r["lo"] + 25 for r in rows]
    Cx.semilogy(x, [r["rms_N_4N"] for r in rows], "o-", ms=3, color="C2", label="rms N - 4N")
    Cx.semilogy(x, [r["rms_4N_16N"] for r in rows], "s-", ms=3, color="C4", label="rms 4N - 16N")
    Cx.semilogy(x, [r["sd_N_4N"] for r in rows], "o:", ms=3, color="C2", mfc="none", label="sd N - 4N (about mean)")
    Cx.semilogy(x, [r["sd_4N_16N"] for r in rows], "s:", ms=3, color="C4", mfc="none", label="sd 4N - 16N")
    C2 = Cx.twinx()
    C2.plot(x, [r["ratio"] for r in rows], "k^", ms=4, label="ratio of rms (right)")
    C2.axhspan(1.4, 3.0, color="0.9", zorder=0)
    C2.axhline(1.2, ls="--", color="0.5", lw=0.7)
    C2.axhline(4.0, ls="--", color="0.5", lw=0.7)
    C2.set_ylim(0, 5)
    C2.set_ylabel("rms(N-4N)/rms(4N-16N); grey: [1.4, 3]; dashed: [1.2, 4]")
    Cx.set_xlabel("t window centre [M] (50 M windows after 50 M)")
    Cx.set_ylabel("rms / sd of the difference [M]")
    Cx.legend(fontsize=6.5, loc="upper left")
    C2.legend(fontsize=6.5, loc="lower right")
    Cx.set_title("(c) G3-G4: rms per window and their ratio", fontsize=9)
    Dx = ax[1, 1]
    for i, (nm, lab) in enumerate((("G-8", "N"), ("G-8-4N", "4N"), ("G-8-16N", "16N"))):
        w = J[nm]["windows"]
        xx = np.array([v["lo"] + 25 for v in w]) + (i - 1) * 3
        Dx.errorbar(xx, [1e2 * v["e"] for v in w], yerr=[1e2 * v["se"] for v in w], fmt="o", ms=3, color=col[nm],
                    capsize=2, label=lab)
    Dx.axhline(0, color="k", lw=0.4)
    Dx.set_xlabel("tau_rem window centre [M] (50 M windows)")
    Dx.set_ylabel("window mean e-bar [%]")
    Dx.legend(fontsize=7)
    Dx.set_title(f"(d) window means; largest spread {100 * P1['max_spread']:.3f} % (bound 0.1 %)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "g4_read.png"), dpi=130)
    plt.close(fig)

    # figure 2: gauge leg on M/12
    fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.6))
    A = ax[0, 0]
    for nm in ("G-12u", "G-12u-e1", "G-8", "G-8-e1"):
        rws = [b for b in R[nm]["bins"]["raw"] if b["counted"]]
        A.step([b["lo"] + 5 for b in rws], [100 * b["median"] for b in rws], where="mid", color=col[nm], lw=1,
               label=nm + (" (shift_eta 1)" if nm.endswith("e1") else " (shift_eta 2)"))
    A.axhline(0, color="k", lw=0.4)
    A.axvline(50, ls=":", color="0.5", lw=0.8)
    A.set_ylim(-0.1, 0.5)
    A.set_xlabel("proper time of the swallowed dust tau_rem [M]")
    A.set_ylabel("median M_AH/M_LTB - 1 [%]")
    A.legend(fontsize=7, loc="upper left", ncol=2)
    A.set_title("(a) growth law against the exact one, two meshes, two shift dampings", fontsize=9)
    Bx = ax[0, 1]
    xx = np.array([w["lo"] + 25 for w in allw])
    Bx.errorbar(xx - 2, [1e4 * w["Delta_8"] for w in allw], yerr=[1e4 * w["se_8"] for w in allw], fmt="o", ms=3,
                color="C3", capsize=2, label="Delta_8 = e-bar(G-8-e1) - e-bar(G-8)")
    Bx.errorbar(xx + 2, [1e4 * w["Delta_12"] for w in allw], yerr=[1e4 * w["se_12"] for w in allw], fmt="s", ms=3,
                color="C5", capsize=2, label="Delta_12 = e-bar(G-12u-e1) - e-bar(G-12u)")
    Bx.plot(xx, [1e4 * w["q"] * w["Delta_8"] for w in allw], "k_", ms=10, mew=1.5, label="q Delta_8 (reading A)")
    Bx.axhline(0, color="k", lw=0.4)
    Bx.axvspan(200, 500, color="0.93", zorder=0)
    Bx.set_xlabel("tau_rem window centre [M] (grey: the six decisive windows)")
    Bx.set_ylabel("difference of window means [1e-4]")
    Bx.legend(fontsize=6.5)
    Bx.set_title("(b) the gauge difference at M/8 and M/12", fontsize=9)
    Cx = ax[1, 0]
    Cx.errorbar([w["lo"] + 25 for w in dec], [w["r"] for w in dec], yerr=[w["sigma_r"] for w in dec], fmt="o",
                ms=4, color="k", capsize=2, label="r = Delta_12/Delta_8")
    Cx.plot([w["lo"] + 25 for w in dec], [w["q"] for w in dec], "x--", color="C1", label="q = e-bar_12/e-bar_8")
    Cx.axhline(0.75, ls="--", color="C0", lw=0.8, label="A: r <= 0.75 (5 of 6), median <= 0.60")
    Cx.axhline(0.60, ls="--", color="C3", lw=0.8, label="B: r >= 0.60 (5 of 6), median >= 0.75")
    Cx.axhline(1.0, color="0.6", lw=0.6)
    Cx.axhline(med, color="k", lw=0.8, ls=":", label=f"median r = {med:.2f} -> {verdict}")
    Cx.set_ylim(min(-0.2, min(rr) - 0.2), max(1.6, max(rr) + 0.3))
    Cx.set_xlabel("tau_rem window centre [M]")
    Cx.set_ylabel("ratio")
    Cx.legend(fontsize=6.5)
    Cx.set_title("(c) entry 22: r per window against readings A and B", fontsize=9)
    Dx = ax[1, 1]
    for k, c, lab in (("e1_minus_base_8", "C3", "M/8: M_AH(G-8-e1) - M_AH(G-8)"),
                      ("e1_minus_base_12", "C5", "M/12: M_AH(G-12u-e1) - M_AH(G-12u)")):
        Dx.plot(md[k]["t"], 1e4 * md[k]["d"], color=c, lw=0.6, label=lab)
    Dx.axhline(0, color="k", lw=0.4)
    Dx.set_xlabel("t [M]")
    Dx.set_ylabel("horizon-mass difference [1e-4 M]")
    Dx.legend(fontsize=7)
    Dx.set_title("(d) horizon-mass difference shift_eta 1 minus 2 at common times", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "gauge12_read.png"), dpi=130)
    plt.close(fig)

    print("G3_G4", json.dumps({k: v for k, v in P1.items() if k not in ("N_minus_4N", "4N_minus_16N")}, default=float))
    print("gauge12", json.dumps(P2, default=float))
    for nm in MEMBERS:
        print(nm, "G3_G1", J[nm]["G3_G1"], "slope max", J[nm]["slope"]["max_abs_diff"], "card_h", J[nm].get("card_h"),
              "segs", J[nm].get("n_segments"))


if __name__ == "__main__":
    main()
