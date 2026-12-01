#!/usr/bin/env python3
"""Reader of the mesh leg (G-8, G-12u) and the particle leg (G-8, G-8-4N) of G3, with FL16 beside them
(g3/amend JOURNAL entry 14 holds the predictions; entry 10 those of G-12u). Written before G-12u and
G-8-4N were read; g8_read.py's method per member.

Per member (SCOPE_G3 section 4 with A1-A6 and the note under A6 of 2026-12-01):
  * the horizon summary FILTERED by the status file (searches not found dropped); FL16 has no status file
    (unpolished release, G2) and is read with its finite rows;
  * per dust removal (tags >= 140, reasons 2, 3) r = M_AH(first found search at or after t_rem) /
    M_LTB(tau_rem) - 1, M_LTB from the member's own data run (esf_growth.csv);
  * G3-G1: medians of r in 10 M bins of tau_rem (>= 20 removals) from 50 M on, within +-0.5 per cent;
  * the lead carried as G-8's bias brackets (VERIFIER 4.1, M/8 and N values; an upper bracket for M/12, 4N);
  * window means e-bar over 50 M of tau_rem (mean of the counted bin medians, standard error from their
    scatter), raw and with A3's vacuum offset subtracted (offset of a hole of mass 1 at x = M_AH/h cells
    per M, linear in log x between the polished A16 re-searches of V-1L4, V-1L, V-1L16 at x = 4, 8, 16,
    held outside; per removal, averaged over the window);
  * excision reasons, finder status, slope d ln M / d ln a in windows of 0.1 in ln a from tau = 50 M,
    card time from the chain's segment logs.
Pairs: mesh (G-8 minus G-12u per window: Delta_2, its standard error, the direction count of entry 10,
the mesh error max |Delta_2| after 100 M, raw and offset-corrected; D_8,12 of A6's G3-G3 as measured);
particle (G-8 minus G-8-4N per window; rms of M_AH(N) - M_AH(4N) in 50 M windows of t).
One figure legs_read.png; numbers in legs_read.json.

Usage: legs_read.py --pvac PROBES_JSON [--out DIR]
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRACK = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(TRACK, "flux_tools"))
sys.path.insert(0, os.path.join(TRACK, "excguard", "tools"))
sys.path.insert(0, HERE)
import fluxio  # noqa: E402
import eg8_read  # noqa: E402
import figstyle  # noqa: E402
from g8_read import lead, binned, lna  # noqa: E402

S = "/data/haiyangw/nrpic/scratch/D-bh-dress"
DATA_N = f"{S}/D-20261121-203042-82deeec"
DATA_4N = f"{S}/D-20261124-130942-29c5de2"
MEMBERS = {
    "G-8": dict(run=f"{S}/D-20261128-062142-c5666c4", base="g3g8", data=DATA_N, h=1 / 8, status=True),
    "G-12u": dict(run=f"{S}/D-20261129-020450-a57f69b", base="g3g12u", data=DATA_N, h=1 / 12, status=True),
    "G-8-4N": dict(run=f"{S}/D-20261129-053913-b1e0fcb", base="g3g84n", data=DATA_4N, h=1 / 8, status=True),
    "FL16": dict(run=f"{S}/D-20261124-172745-72472ed", base="esfl16", data=DATA_N, h=1 / 16, status=False,
                 t_rem_max=190.0),
}
# FP's tight A16 masses at 200 M (runs D-20261124-130935-fdca920; used only if a probe is missing)
FP_VAC = {4: 0.990906907, 8: 1.000993357, 16: 0.999797593}


def vac_offsets(pvac):
    pts = dict(FP_VAC)
    src = {k: "FP tight (D-20261124-130935-fdca920)" for k in pts}
    if pvac and os.path.exists(pvac):
        for r in json.load(open(pvac)):
            if r["variant"] != "A16" or not r["found"]:
                continue
            x = {"v1l4": 4, "v1l": 8, "v1l16": 16}[os.path.basename(r["rst"]).split(".")[0]]
            m = r["summary"]["mass"] if r.get("summary") else r["status"]["area_mass"]
            pts[x] = m
            src[x] = f"polished A16 probe {r['dump']}"
    xs = np.array(sorted(pts))
    off = np.array([pts[x] - 1.0 for x in xs])
    return xs, off, src


def offset_at(x, xs, off):
    return np.interp(np.log2(np.clip(x, xs[0], xs[-1])), np.log2(xs), off)


def read_member(name, M, xs, off):
    J = {}
    run, base = M["run"], M["base"]
    if M["status"]:
        view = os.path.join(OUT, "view_" + base)
        st, n_drop = eg8_read.filtered_view(run, base, view)
        hor = fluxio.read_horizon(os.path.join(view, base + ".horizon_summary_0.txt"))
        s2 = st["time"] > 2.0
        fnd = s2 & (st["found"] == 1)
        J["finder"] = dict(n_after_2M=int(s2.sum()), found=int(fnd.sum()), frac_found=float(fnd.sum() / s2.sum()),
                           dropped=n_drop, t0=dict(found=int(st["found"][0]), mass=float(st["area_mass"][0])))
    else:
        hor = fluxio.read_horizon(os.path.join(run, base + ".horizon_summary_0.txt"))
        J["finder"] = dict(note="no status file (release before diagnostics); finite rows read")
    th, Mh = hor["time"], hor["mass"]
    rem = fluxio.read_removed(os.path.join(run, base + ".removed.bin"))
    rst_t = fluxio.restart_times(os.path.join(run, "rst"))
    if np.any(np.diff(rem["time"]) < 0):
        rem, _ = fluxio.drop_overlaps(rem, rst_t)
    lab = np.load(os.path.join(M["data"], "esf_labels.npz"))
    grow = np.loadtxt(os.path.join(M["data"], "esf_growth.csv"), delimiter=",", skiprows=1)
    o = np.argsort(grow[:, 2])
    g_tau, g_m = grow[o, 2], grow[o, 1]

    def M_LTB(tau):
        return np.interp(tau, g_tau, g_m, left=1.0)

    dust = rem["tag"] >= 140
    J["excision"] = {str(r): int(np.sum(dust & (rem["reason"] == r))) for r in (1, 2, 3, 4, 5)}
    hz = dust & np.isin(rem["reason"], (2, 3))
    tag, trem, tau = rem["tag"][hz], rem["time"][hz], rem["tau"][hz]
    if "t_rem_max" in M:
        keep = trem <= M["t_rem_max"]
        tag, trem, tau = tag[keep], trem[keep], tau[keep]
    k = np.searchsorted(th, trem, side="left")
    ok = k < th.size
    tag, trem, tau, k = tag[ok], trem[ok], tau[ok], k[ok]
    M_at = Mh[k]
    R0 = lab["R0"][tag]
    r_raw = M_at / M_LTB(tau) - 1.0
    r_held = M_at / M_LTB(tau + lead(R0, "held")) - 1.0
    offr = offset_at(M_at / M["h"], xs, off)
    tau_end = float(tau.max())
    B = {nm: binned(tau, y, hi=tau_end) for nm, y in (("raw", r_raw), ("lead_held", r_held), ("offset", offr))}
    cnt = [b for b in B["raw"] if b["counted"] and b["lo"] >= 50.0]
    med = np.array([b["median"] for b in cnt])
    J["n_removals_read"] = int(tau.size)
    J["tau_end"] = tau_end
    J["G3_G1"] = dict(n_bins=int(med.size), min=float(med.min()), max=float(med.max()),
                      holds=bool(np.all(np.abs(med) <= 0.005)))
    J["bins_raw"] = [(b["lo"], b["n"], b["median"]) for b in B["raw"] if b["counted"]]
    # window means over 50 M of tau_rem
    wins = []
    for lo in np.arange(50.0, tau_end, 50.0):
        sel = [i for i, b in enumerate(B["raw"]) if b["counted"] and lo <= b["lo"] < lo + 50.0]
        if len(sel) < 2:
            continue
        def mse(key):
            v = np.array([B[key][i]["median"] for i in sel])
            return float(v.mean()), float(v.std(ddof=1) / np.sqrt(v.size))
        e, se = mse("raw")
        eh, seh = mse("lead_held")
        ofs, _ = mse("offset")
        wins.append(dict(lo=float(lo), nbins=len(sel), e=e, se=se, e_lead=eh, se_lead=seh, offset=ofs,
                         e_corr=e - ofs))
    J["windows"] = wins
    # slope windows
    la = lna(tau)
    la0 = float(lna(np.array(50.0)))
    sw = []
    x0 = la0
    while x0 + 0.1 <= la.max() + 1e-12:
        s = (la >= x0) & (la < x0 + 0.1)
        if s.sum() >= 40:
            p = np.polyfit(la[s], np.log(M_at[s]), 1)[0]
            te = np.linspace(tau[s].min(), tau[s].max(), 200)
            pe = np.polyfit(lna(te), np.log(M_LTB(te)), 1)[0]
            sw.append(dict(lna_lo=float(x0), n=int(s.sum()), s_run=float(p), s_LTB=float(pe), diff=float(p - pe)))
        x0 += 0.1
    J["slope"] = dict(windows=sw, max_abs_diff=float(max(abs(x["diff"]) for x in sw)) if sw else None)
    if os.path.isdir(os.path.join(run, "chain")):
        segs = eg8_read.segment_times(os.path.join(run, "chain"))
        J["card_h"] = sum(x["wall_s"] for x in segs) / 3600.0
        J["n_segments"] = len(segs)
    J["mass_last"] = float(Mh[-1])
    J["t_last"] = float(th[-1])
    J["minradius_last"] = float(hor["minradius"][-1])
    return J, dict(th=th, Mh=Mh, tau=tau, r=r_raw, bins=B)


def pair(A, Bm, name_a, name_b):
    wa = {w["lo"]: w for w in A["windows"]}
    rows = []
    for w in Bm["windows"]:
        if w["lo"] in wa:
            a = wa[w["lo"]]
            se = float(np.hypot(a["se"], w["se"]))
            rows.append(dict(lo=w["lo"], d=a["e"] - w["e"], se=se, d_corr=a["e_corr"] - w["e_corr"],
                             d_lead=a["e_lead"] - w["e_lead"], b_below_a=bool(w["e"] < a["e"]),
                             b_above_by_3se=bool(w["e"] - a["e"] > 3 * se)))
    late = [r for r in rows if r["lo"] >= 100.0]
    return dict(pair=f"{name_a} - {name_b}", windows=rows,
                n_late=len(late), n_b_below_a_late=sum(r["b_below_a"] for r in late),
                any_b_above_by_3se_late=any(r["b_above_by_3se"] for r in late),
                max_abs_late=float(max(abs(r["d"]) for r in late)) if late else None,
                max_abs_corr_late=float(max(abs(r["d_corr"]) for r in late)) if late else None,
                sign_corr_late=[int(np.sign(r["d_corr"])) for r in late])


def mass_diff(ra, rb, t_lo=20.0, t_hi=400.0):
    t = ra["th"][(ra["th"] >= t_lo) & (ra["th"] <= t_hi)]
    t = t[(t >= rb["th"].min()) & (t <= rb["th"].max())]
    d = np.interp(t, ra["th"], ra["Mh"]) - np.interp(t, rb["th"], rb["Mh"])
    return t, d


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--pvac", default=None)
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    a = ap.parse_args()
    OUT = a.out
    os.makedirs(OUT, exist_ok=True)
    xs, off, src = vac_offsets(a.pvac)
    J = dict(vacuum_offsets=dict(cells_per_M=[float(x) for x in xs], offset=[float(v) for v in off],
                                 source={str(k): v for k, v in src.items()}))
    R = {}
    for name, M in MEMBERS.items():
        J[name], R[name] = read_member(name, M, xs, off)
        print(name, json.dumps({k: J[name][k] for k in ("G3_G1", "excision", "finder", "tau_end", "mass_last")},
                               default=float), flush=True)
    J["mesh"] = pair(J["G-8"], J["G-12u"], "G-8", "G-12u")
    J["particle"] = pair(J["G-8"], J["G-8-4N"], "G-8", "G-8-4N")
    J["FL16_vs_G8"] = pair(J["G-8"], J["FL16"], "G-8", "FL16")
    # G3-G3 as measured (A6: no ratio without G-6u)
    dm = {}
    for nm in ("G-8", "G-12u", "G-8-4N"):
        th, Mh = R[nm]["th"], R[nm]["Mh"]
        base = Mh[(th >= 20) & (th <= 40)].mean()
        dm[nm] = (th, Mh - base)
    t = dm["G-8"][0][(dm["G-8"][0] >= 100) & (dm["G-8"][0] <= 400)]
    D812 = np.interp(t, *dm["G-8"]) - np.interp(t, *dm["G-12u"])
    J["G3_G3_measured"] = dict(D_8_12_mean_100_400=float(D812.mean()), D_8_12_sd=float(D812.std()))
    # mass differences in 50 M windows of t
    md = {}
    for nm, (ra, rb) in {"G-8 - G-12u": ("G-8", "G-12u"), "G-8 - G-8-4N": ("G-8", "G-8-4N")}.items():
        tt, d = mass_diff(R[ra], R[rb])
        rows = []
        for lo in np.arange(0.0, 400.0, 50.0):
            s = (tt >= lo) & (tt < lo + 50)
            if s.sum() > 5:
                rows.append(dict(lo=float(lo), mean=float(d[s].mean()), rms=float(np.sqrt(np.mean(d[s] ** 2))),
                                 sd=float(d[s].std())))
        md[nm] = dict(windows=rows, t=tt, d=d)
    J["mass_diff"] = {k: v["windows"] for k, v in md.items()}
    with open(os.path.join(OUT, "legs_read.json"), "w") as f:
        json.dump(J, f, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    figstyle.use_style()
    import matplotlib.pyplot as plt
    col = {"G-8": "C0", "G-12u": "C1", "G-8-4N": "C2", "FL16": "0.5"}
    fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.6))
    A = ax[0, 0]
    for nm in MEMBERS:
        rows = [b for b in R[nm]["bins"]["raw"] if b["counted"]]
        A.step([b["lo"] + 5 for b in rows], [100 * b["median"] for b in rows], where="mid", color=col[nm], lw=1,
               label=nm + (" (t_rem <= 190 M, unpolished)" if nm == "FL16" else ""))
    A.axhline(0.5, ls="--", color="k", lw=0.8, label="G3-G1 +-0.5 %")
    A.axhline(-0.5, ls="--", color="k", lw=0.8)
    A.axhline(0, color="k", lw=0.4)
    A.axvline(50, ls=":", color="0.5", lw=0.8)
    A.set_ylim(-0.6, 0.6)
    A.set_xlabel("proper time of the swallowed dust tau_rem [M]")
    A.set_ylabel("median M_AH/M_LTB - 1 [%]")
    A.legend(fontsize=6.5, loc="lower right")
    A.set_title("(a) G3-G1: 10 M bins (>= 20 removals), raw", fontsize=9)
    Bx = ax[0, 1]
    for i, nm in enumerate(MEMBERS):
        w = J[nm]["windows"]
        x = np.array([v["lo"] + 25 for v in w]) + (i - 1.5) * 2.5
        Bx.errorbar(x, [1e2 * v["e"] for v in w], yerr=[1e2 * v["se"] for v in w], fmt="o", ms=3, color=col[nm],
                    capsize=2, label=nm + " raw")
        Bx.plot(x, [1e2 * v["e_corr"] for v in w], "x", ms=4, color=col[nm])
    Bx.plot([], [], "x", color="k", label="minus A3's vacuum offset")
    Bx.axhline(0, color="k", lw=0.4)
    Bx.set_xlabel("tau_rem window centre [M] (50 M windows)")
    Bx.set_ylabel("window mean e-bar [%]")
    Bx.legend(fontsize=6.5, ncol=2)
    Bx.set_title("(b) window means with standard errors", fontsize=9)
    Cx = ax[1, 0]
    for nm, c in (("G-8 - G-12u", "C1"), ("G-8 - G-8-4N", "C2")):
        Cx.plot(md[nm]["t"], 1e4 * md[nm]["d"], color=c, lw=0.6, label="M_AH: " + nm)
    Cx.axhline(0, color="k", lw=0.4)
    Cx.set_xlabel("t [M]")
    Cx.set_ylabel("mass difference [1e-4 M]")
    Cx.legend(fontsize=7)
    Cx.set_title("(c) horizon-mass differences at common times", fontsize=9)
    D = ax[1, 1]
    for nm in ("G-8", "G-12u", "G-8-4N"):
        sw = J[nm]["slope"]["windows"]
        D.plot([x["lna_lo"] + 0.05 for x in sw], [x["diff"] for x in sw], "o-", ms=3, color=col[nm], label=nm)
    D.axhspan(-0.03, 0.03, color="0.85", label="G3-G5 band +-0.03")
    D.axhline(0, color="k", lw=0.4)
    D.set_xlabel("ln a (window centres, width 0.1)")
    D.set_ylabel("s_run - s_LTB")
    D.legend(fontsize=7)
    D.set_title("(d) slope of the growth law against the exact one", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "legs_read.png"), dpi=130)
    print(json.dumps({k: J[k] for k in ("vacuum_offsets", "G3_G3_measured", "mass_diff")}, indent=1, default=float))
    for k in ("mesh", "particle", "FL16_vs_G8"):
        print(k, json.dumps({kk: vv for kk, vv in J[k].items() if kk != "windows"}, default=float))
        for r in J[k]["windows"]:
            print("   ", json.dumps(r, default=float))
    for nm in MEMBERS:
        print(nm, "windows", json.dumps([(w["lo"], round(w["e"], 6), round(w["se"], 6), round(w["e_corr"], 6),
                                          round(w["offset"], 6)) for w in J[nm]["windows"]]))
        print(nm, "slope max |diff|", J[nm]["slope"]["max_abs_diff"], "card_h", J[nm].get("card_h"))


if __name__ == "__main__":
    main()
