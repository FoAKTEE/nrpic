#!/usr/bin/env python3
"""Batch 78 (tracks/F-hills/JOURNAL.md, batch 78): the 80-M member read AS WRITTEN against P76-1
(= P60-1, four clauses) and P76-2 (cost, tree, memory, disk), written in batch 76 before the entry.

Members (pair alone, two punctures of mass 0.125, the same closed-form data on every mesh):
  M24r  bin_m24r12, m/24, finest region 1.2 m: q0162 F-20261202-152136-83588e1 (0-30 M)
        joined with q0177 F-20261204-133539-46cbefe (30-80 M, resumed from hills.00012.rst)
  M16r  bin_m16r12, m/16, 1.2 m: q0166 F-20261202-225041-da61d34 (0-30 M; context)
  B     bin_m16, m/16, 1.8 m (R16n + B + B2, 0-140 M): the partner of P76-1
  R12x  bin_m12, m/12, 1.8 m (R12 + B12, 0-140 M; context)

Derived from b75_pair12.py (kept unchanged; its helpers are imported). Two modes:
  --check30 REF.json  the 30-M data only (no continuation, TS and tmax of b75): every number of the
                      b75 reading REF (F-20261204-114833-4a5537b/b75_pair12.json) must come out again
                      from this file's own difference code; writes b76_check30.json and stops.
  (default)           the 80-M reading: trackers of M24r joined across the two runs (trk_keep/ copies
                      included, as for every chain of this owner), TS = 0, 5, ..., 80, tmax 80.
P76-1 as written (JOURNAL batch 76): |dphi| <= 5 deg (a) and |ds| <= 0.15 M (b) at every tracker sample
0-80 M, the difference interpolated onto the m/24 tracker times; the first separation minimum by the
b56 rule (lowest tracker sample of s after 21 M; "edge" if it is the last sample of the record) within
2 M in time (c) and 0.15 M in depth (d) of bin_m16's. The same differences on bin_m16's tracker times
(b75's grid) are reported beside them.
Output (--out): b76_pair80.json, fig_b76_pair80.{png,pdf}, fig_b76_cost.{png,pdf}.
"""
import argparse
import glob
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b75_pair12 as b75  # noqa: E402  (sets bc.RUNS["M24r"], ["M16r"]; imports b64, b60, bc)
b64, b60, bc, fs = b75.b64, b75.b60, b75.bc, b75.fs

NEW = "F-20261204-133539-46cbefe"
PHI_BOUND, S_BOUND = 5.0, 0.15           # P76-1a, P76-1b
TMIN_BOUND, DMIN_BOUND = 2.0, 0.15       # P76-1c, P76-1d
REF_MIN_B = (73.9, 3.120)                # bin_m16's first minimum as quoted in P76-1
T_AFTER = 21.0                           # b56 rule
EXPECT = {"max_abs_dphi_deg": (0.3, 2.0), "max_abs_ds": (0.01, 0.08),
          "abs_dt_min": (0.1, 1.0), "abs_ds_min": (0.005, 0.06)}   # [JUDGEMENT] bands of P76-1
TS30 = b75.TS
TS80 = tuple(range(0, 81, 5))


def diff(lo, hi, tr, el, tmax, ts, grid="hi"):
    """Differences lo - hi of pair phase (deg) and separation (M). grid "hi": on hi's tracker times
    (b75's choice); grid "lo": on lo's tracker times (P76-1 as written)."""
    t1, s1, p1, _ = tr[lo]
    t2, s2, p2, _ = tr[hi]
    tg = t2 if grid == "hi" else t1
    tc = tg[(tg >= max(t1[0], t2[0])) & (tg <= min(t1[-1], t2[-1], tmax))]
    dphi = np.degrees(np.interp(tc, t1, p1) - np.interp(tc, t2, p2))
    ds = np.interp(tc, t1, s1) - np.interp(tc, t2, s2)
    rows = {}
    for T in ts:
        if T > tc[-1] + 1e-9:
            continue
        r = {"dphi_deg": float(np.interp(T, tc, dphi)), "ds": float(np.interp(T, tc, ds))}
        for c in ("e", "a", "E"):
            x, y = b60.at(el[lo], c, float(T)), b60.at(el[hi], c, float(T))
            r["d" + c] = None if (x is None or y is None) else x - y
        rows[str(T)] = r
    kp = np.nonzero(np.abs(dphi) > PHI_BOUND)[0]
    ks = np.nonzero(np.abs(ds) > S_BOUND)[0]
    return tc, dphi, ds, rows, {
        "max_abs_dphi_deg": float(np.max(np.abs(dphi))), "t_max_abs_dphi": float(tc[np.argmax(np.abs(dphi))]),
        "max_abs_ds": float(np.max(np.abs(ds))), "t_max_abs_ds": float(tc[np.argmax(np.abs(ds))]),
        "phase_5deg_first_at": float(tc[kp[0]]) if len(kp) else None,
        "sep_0.15M_first_at": float(tc[ks[0]]) if len(ks) else None,
        "t_last_common": float(tc[-1]), "n_samples": int(len(tc))}


def first_min(t, s, tmax, t_after=T_AFTER):
    """b56 rule: lowest tracker sample of s after t_after (here within [t_after, tmax])."""
    k = (t >= t_after) & (t <= tmax + 1e-9)
    tk, sk = t[k], s[k]
    j = int(np.argmin(sk))
    return {"t": float(tk[j]), "s": float(sk[j]), "edge": bool(j == len(tk) - 1),
            "t_last_sample": float(tk[-1]), "n": int(len(tk))}


def cover(t):
    dt = np.diff(t)
    return {"t0": float(t[0]), "t_end": float(t[-1]), "n": int(len(t)), "max_gap": float(dt.max()),
            "t_max_gap": float(t[int(np.argmax(dt))]), "nonincreasing_steps": int(np.sum(dt <= 0))}


def check30(ref_path, out):
    """Reproduce the b75 reading (30-M data, no continuation) with this file's own code."""
    ref = json.load(open(ref_path))
    names = list(b75.LAB)
    tr = {n: bc.pair(bc.trackers(n), 0, 1) for n in names}
    el = {n: b60.elements(n) for n in names}
    got, worst = {}, 0.0
    cmp = []
    for lo, hi in (("M24r", "M16r"), ("M16r", "B"), ("M24r", "B"), ("R12x", "B")):
        _, _, _, rows, summ = diff(lo, hi, tr, el, 30.0, TS30, grid="hi")
        key = f"diff_{lo}_minus_{hi}"
        got[key] = {"at": rows, "summary": summ}
        for k, v in summ.items():
            r = ref[key]["summary"][k]
            if v is None or r is None:
                ok = (v is None and r is None)
                cmp.append((key, k, v, r, None if ok else float("inf")))
                worst = max(worst, 0.0 if ok else float("inf"))
                continue
            d = abs(v - r)
            cmp.append((key, k, v, r, d))
            worst = max(worst, d)
        for T, row in rows.items():
            for c, v in row.items():
                r = ref[key]["at"][T][c]
                if v is None or r is None:
                    ok = (v is None and r is None)
                    worst = max(worst, 0.0 if ok else float("inf"))
                    continue
                d = abs(v - r)
                cmp.append((key, f"at{T}.{c}", v, r, d))
                worst = max(worst, d)
    tfit = min(b75.last_el(el["M24r"], "a")[0], b75.last_el(el["M16r"], "a")[0])
    for lo, hi in (("M24r", "M16r"), ("M16r", "B"), ("R12x", "B"), ("M24r", "B")):
        da = b60.at(el[lo], "a", tfit) - b60.at(el[hi], "a", tfit)
        de = b60.at(el[lo], "e", tfit) - b60.at(el[hi], "e", tfit)
        r = ref["da_de_at_last_common_fit"][f"{lo}-{hi}"]
        for c, v in (("t", tfit), ("da", da), ("de", de)):
            d = abs(v - r[c])
            cmp.append((f"da_de_{lo}-{hi}", c, v, r[c], d))
            worst = max(worst, d)
    res = {"ref": ref_path, "n_compared": len(cmp), "max_abs_difference": worst,
           "reproduced_exactly": bool(worst == 0.0), "reproduced_to_1e-12": bool(worst <= 1e-12),
           "rows": [{"block": a, "quantity": b, "b76": c, "b75": d, "abs_diff": e} for a, b, c, d, e in cmp]}
    with open(os.path.join(out, "b76_check30.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
    return res


def judge(v, bound):
    return bool(v is not None and abs(v) <= bound)


def in_band(v, band):
    return bool(v is not None and band[0] <= abs(v) <= band[1])


def gpu_hours_manifest(run_id):
    p = os.path.join(HERE, "..", "..", "runs", run_id, "manifest.json")
    try:
        m = json.load(open(p))
    except (OSError, ValueError):
        return None
    r = m.get("resources", {}) or {}
    return {"gpu_hours": r.get("gpu_hours"), "gpu_hours_requested": r.get("gpu_hours_requested"),
            "status": m.get("status"), "result": m.get("result")}


def mb_timeline(rundir):
    """(segment, MeshBlocks) rows from the segment logs, in order."""
    out = []
    for log in sorted(glob.glob(os.path.join(rundir, "chain", "seg*.log"))):
        seg = int(re.search(r"seg(\d+)", os.path.basename(log)).group(1))
        for x in re.findall(r"Current number of MeshBlocks = (\d+)", open(log, errors="replace").read()):
            out.append((seg, int(x)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--check30", default=None, help="b75_pair12.json to reproduce on the 30-M data")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.check30:
        check30(a.check30, a.out)
        return

    bc.RUNS["M24r80"] = f"{bc.S}/{NEW}"
    bc.CHAIN["M24r"] = ["M24r", "M24r80"]
    names = list(b75.LAB)
    tr = {n: bc.pair(bc.trackers(n), 0, 1) for n in names}
    el = {n: b60.elements(n) for n in names}
    res = {"parts": {n: bc.parts(n) for n in names}, "t_end": {n: float(tr[n][0][-1]) for n in names},
           "tracker_cover": {n: cover(tr[n][0]) for n in ("M24r", "B")}}
    tm = tr["M24r"][0]
    k = (tm > 29.0) & (tm < 31.0)
    res["tracker_cover"]["M24r_join_29_31"] = {"n": int(k.sum()),
                                               "max_gap": float(np.diff(tm[k]).max()) if k.sum() > 1 else None}

    # P76-1a/b: M24r - B, 0-80 M, on the m/24 tracker times (as written) and on bin_m16's (b75 grid)
    D = {}
    for grid in ("lo", "hi"):
        tc, dphi, ds, rows, summ = diff("M24r", "B", tr, el, 80.0, TS80, grid=grid)
        D[grid] = (tc, dphi, ds)
        res[f"diff_M24r_minus_B_grid_{grid}"] = {"at": rows, "summary": summ}
    for lo, hi in (("R12x", "B"), ("M16r", "B"), ("M24r", "M16r")):
        tc, dphi, ds, rows, summ = diff(lo, hi, tr, el, 80.0, TS80, grid="hi")
        D[f"{lo}-{hi}"] = (tc, dphi, ds)
        res[f"diff_{lo}_minus_{hi}"] = {"at": rows, "summary": summ}

    # P76-1c/d: first separation minimum (b56 rule), both members, records cut at 80 M
    fm = {n: first_min(tr[n][0], tr[n][1], 80.0) for n in ("M24r", "B", "R12x")}
    res["first_min_to80"] = fm
    res["first_min_B_full_record"] = first_min(tr["B"][0], tr["B"][1], 140.0)
    res["local_extrema_after21"] = {}
    for n in ("M24r", "B"):
        t, s = tr[n][0], tr[n][1]
        kk = (t >= T_AFTER) & (t <= 80.0)
        mins, maxs = bc.local_extrema(t[kk], s[kk])
        res["local_extrema_after21"][n] = {"minima": mins, "maxima": maxs}
    dt_min = fm["M24r"]["t"] - fm["B"]["t"]
    ds_min = fm["M24r"]["s"] - fm["B"]["s"]
    sl = res["diff_M24r_minus_B_grid_lo"]["summary"]
    sh = res["diff_M24r_minus_B_grid_hi"]["summary"]
    res["P76-1"] = {
        "a_max_abs_dphi_deg": sl["max_abs_dphi_deg"], "a_t": sl["t_max_abs_dphi"],
        "a_holds": bool(sl["max_abs_dphi_deg"] <= PHI_BOUND and sl["t_last_common"] >= 80.0 - 0.01),
        "b_max_abs_ds": sl["max_abs_ds"], "b_t": sl["t_max_abs_ds"],
        "b_holds": bool(sl["max_abs_ds"] <= S_BOUND and sl["t_last_common"] >= 80.0 - 0.01),
        "t_last_common": sl["t_last_common"],
        "c_dt_min": dt_min, "c_holds": bool(judge(dt_min, TMIN_BOUND) and not fm["M24r"]["edge"] and not fm["B"]["edge"]),
        "d_ds_min": ds_min, "d_holds": bool(judge(ds_min, DMIN_BOUND) and not fm["M24r"]["edge"] and not fm["B"]["edge"]),
        "B_min_against_quoted": {"t": fm["B"]["t"] - REF_MIN_B[0], "s": fm["B"]["s"] - REF_MIN_B[1]},
        "M24r_min_against_quoted": {"t": fm["M24r"]["t"] - REF_MIN_B[0], "s": fm["M24r"]["s"] - REF_MIN_B[1]},
        "grid_hi_same_bounds": {"max_abs_dphi_deg": sh["max_abs_dphi_deg"], "max_abs_ds": sh["max_abs_ds"]},
    }
    p = res["P76-1"]
    p["all_four_hold"] = bool(p["a_holds"] and p["b_holds"] and p["c_holds"] and p["d_holds"])
    res["expectation_bands"] = {
        "max_abs_dphi_deg": in_band(p["a_max_abs_dphi_deg"], EXPECT["max_abs_dphi_deg"]),
        "max_abs_ds": in_band(p["b_max_abs_ds"], EXPECT["max_abs_ds"]),
        "abs_dt_min": in_band(dt_min, EXPECT["abs_dt_min"]),
        "abs_ds_min": in_band(ds_min, EXPECT["abs_ds_min"]), "bands": EXPECT}

    # osculating elements (fits +-2 M: last fit at 78 M); da, de of M24r - B
    tt = np.arange(0.0, 78.0 + 1e-9, 0.25)
    ok = tt <= min(el["M24r"]["t"][-1], el["B"]["t"][-1])
    tt = tt[ok]
    da = np.interp(tt, el["M24r"]["t"], el["M24r"]["a"]) - np.interp(tt, el["B"]["t"], el["B"]["a"])
    de = np.interp(tt, el["M24r"]["t"], el["M24r"]["e"]) - np.interp(tt, el["B"]["t"], el["B"]["e"])
    res["elements_M24r_minus_B"] = {"t_last_fit": float(tt[-1]),
                                    "da_at": {str(T): float(np.interp(T, tt, da)) for T in TS80 if T <= tt[-1]},
                                    "de_at": {str(T): float(np.interp(T, tt, de)) for T in TS80 if T <= tt[-1]},
                                    "max_abs_da_15_78": float(np.max(np.abs(da[tt >= 15.0]))),
                                    "max_abs_de_15_78": float(np.max(np.abs(de[tt >= 15.0])))}

    # finders of the joined m/24 member
    res["finders_M24r"] = {}
    for i, (h, nfail) in bc.horizons("M24r").items():
        if len(h.get("t", [])) == 0:
            res["finders_M24r"][str(i)] = {"found": 0, "failed": nfail}
            continue
        res["finders_M24r"][str(i)] = {
            "found": int(len(h["t"])), "failed": nfail, "t_first": float(h["t"][0]), "t_last": float(h["t"][-1]),
            "mass_min": float(np.min(h["mass"])), "mass_max": float(np.max(h["mass"])),
            "mass_at": {str(T): bc.at(h["t"], h["mass"], T) for T in (0, 30, 50, 75, 80)}}
    # constraint history of the joined member (H-norm2), for C3
    hs = bc.hst("M24r")
    if "H2" in hs:
        rms = np.sqrt(hs["H2"])
        hb = bc.hst("B")
        rmsb = np.sqrt(hb["H2"]) if "H2" in hb else None
        res["H_rms_volume"] = {"M24r_max_0_80": float(np.nanmax(rms[hs["time"] <= 80.0])),
                               "M24r_at_30": bc.at(hs["time"], rms, 30.0), "M24r_at_79": bc.at(hs["time"], rms, 79.0),
                               "M24r_finite": bool(np.all(np.isfinite(rms))),
                               "B_max_0_80": float(np.nanmax(rmsb[hb["time"] <= 80.0])) if rmsb is not None else None}

    # P76-2: cost, tree, memory, disk of the new run
    rd = bc.RUNS["M24r80"]
    tot, rst = b64.dir_size(rd)
    rsts = sorted(f for f in os.listdir(os.path.join(rd, "rst")) if f.endswith(".rst"))
    led = bc.mesh_ledger("M24r80")
    mem = b75.memory(rd)
    cost = b64.chain_cost(rd)
    res["P76-2"] = {"cost_events": cost, "manifest": gpu_hours_manifest(NEW), "mesh": led,
                    "mb_timeline": mb_timeline(rd), "memory": mem, "slots": b75.slots_of(rd),
                    "size_bytes": tot, "size_TB": tot / 1e12, "rst_bytes": rst,
                    "rst_files": {f: os.path.getsize(os.path.join(rd, "rst", f)) for f in rsts}}
    q = res["P76-2"]
    ch = cost["card_hours_from_events"] if cost else None
    pk = mem["log_peak_max_MiB"] or mem["csv_peak_MiB"]
    q["judged"] = {
        "card_hours_le_12": bool(ch is not None and ch <= 12.0), "card_hours_in_9.6_10.5": bool(ch is not None and 9.6 <= ch <= 10.5),
        "tree_le_3000": bool(led["mb_max"] is not None and led["mb_max"] <= 3000),
        "tree_in_1950_2300": bool(led["mb_min"] is not None and 1950 <= led["mb_min"] and led["mb_max"] <= 2300),
        "peak_in_73125_pm_0.5pc": bool(pk is not None and abs(pk - 73125) <= 0.005 * 73125), "peak_MiB": pk,
        "below_0.02_TB": bool(tot / 1e12 < 0.02),
        "rst_each_4.7_5.3_GB": bool(all(4.7e9 <= v <= 5.3e9 for v in q["rst_files"].values())),
        "three_rst_kept": bool(len(rsts) == 3)}

    with open(os.path.join(a.out, "b76_pair80.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k not in ("local_extrema_after21",)}, indent=1, default=float)[:20000])

    # figure 1: the four clauses
    fs.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.6))
    col = {"M24r": "C3", "B": "0.2", "R12x": "C2"}
    lab = {"M24r": "m/24, 1.2 m (q0162 + q0177)", "B": "m/16, 1.8 m (bin_m16)", "R12x": "m/12, 1.8 m (bin_m12)"}
    for n, ls in (("B", "--"), ("M24r", "-"), ("R12x", ":")):
        t, s = tr[n][0], tr[n][1]
        kk = t <= 80.0
        ax[0, 0].plot(t[kk], s[kk], color=col[n], ls=ls, lw=1.1, label=lab[n])
        ax[0, 0].plot(fm[n]["t"], fm[n]["s"], "o", color=col[n], ms=5, mfc="none")
    ax[0, 0].axvline(30.0, color="0.6", lw=0.6, ls=":")
    ax[0, 0].set_ylabel(r"pair separation $s$ [$M$]")
    ax[0, 0].legend(fontsize=7, frameon=False, loc="upper left")
    ax[0, 0].set_title("circles: first minimum (lowest sample after 21 M)", fontsize=8)
    tc, dphi, ds = D["lo"]
    ax[0, 1].plot(tc, dphi, color="C3", lw=1.1, label="m/24 - m/16 (P76-1, m/24 times)")
    t2, p2, s2 = D["R12x-B"]
    ax[0, 1].plot(t2, p2, color="C2", lw=0.9, ls=":", label="m/12 - m/16 (context)")
    ax[0, 1].axhspan(-PHI_BOUND, PHI_BOUND, color="C3", alpha=0.10, lw=0)
    ax[0, 1].axhline(0, color="0.6", lw=0.6)
    ax[0, 1].set_ylim(-12, 12)
    ax[0, 1].set_ylabel(r"$\Delta\phi$ [deg]  (band: $\pm 5$, P76-1a)")
    ax[0, 1].legend(fontsize=7, frameon=False, loc="lower left")
    ax[1, 1].plot(tc, ds, color="C3", lw=1.1, label=r"$\Delta s$ m/24 - m/16")
    ax[1, 1].plot(t2, s2, color="C2", lw=0.9, ls=":", label=r"$\Delta s$ m/12 - m/16")
    ax[1, 1].plot(tt, da, color="C0", lw=1.0, label=r"$\Delta a$ m/24 - m/16 (fits)")
    ax[1, 1].plot(tt, de, color="C1", lw=1.0, label=r"$\Delta e$ m/24 - m/16 (fits)")
    ax[1, 1].axhspan(-S_BOUND, S_BOUND, color="C3", alpha=0.10, lw=0)
    ax[1, 1].axhline(0, color="0.6", lw=0.6)
    ax[1, 1].set_ylim(-0.4, 0.4)
    ax[1, 1].set_ylabel(r"$\Delta s,\ \Delta a$ [$M$], $\Delta e$  (band: $\pm 0.15$, P76-1b)")
    ax[1, 1].legend(fontsize=6.5, frameon=False, loc="lower left", ncol=2)
    # zoom on the minimum
    for n, ls in (("B", "--"), ("M24r", "-")):
        t, s = tr[n][0], tr[n][1]
        kk = (t >= 60.0) & (t <= 80.0)
        ax[1, 0].plot(t[kk], s[kk], color=col[n], ls=ls, lw=1.2, label=lab[n])
        ax[1, 0].plot(fm[n]["t"], fm[n]["s"], "o", color=col[n], ms=6, mfc="none")
    ax[1, 0].axvspan(REF_MIN_B[0] - TMIN_BOUND, REF_MIN_B[0] + TMIN_BOUND, color="C3", alpha=0.08, lw=0)
    ax[1, 0].axhspan(REF_MIN_B[1] - DMIN_BOUND, REF_MIN_B[1] + DMIN_BOUND, color="C0", alpha=0.08, lw=0)
    ax[1, 0].set_ylabel(r"$s$ [$M$], 60-80 M (bands: P76-1c, d)")
    ax[1, 0].legend(fontsize=7, frameon=False)
    for axx in ax.flat:
        axx.set_xlabel(r"$t$ [$M$]")
    for axx in (ax[0, 0], ax[0, 1], ax[1, 1]):
        axx.axvspan(0, 15, color="0.93", zorder=0)
        axx.set_xlim(0, 80)
    fig.suptitle("P76-1 (= P60-1): pair alone, m/24 at the 1.2-m region against bin_m16, 0-80 M "
                 "(trackers, coordinate; grey: gauge settling)", fontsize=9.5)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b76_pair80"))

    # figure 2: cost and tree of the chain (P76-2)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    mt = res["P76-2"]["mb_timeline"]
    if mt:
        ax[0].plot(np.arange(len(mt)), [m for _, m in mt], "o-", ms=3, color="C0")
        ax[0].axhspan(1950, 2300, color="C2", alpha=0.12, lw=0, label="predicted 1950-2300")
        ax[0].axhline(3000, color="C3", lw=0.8, ls="--", label="slots 3000")
    ax[0].set_xlabel("MeshBlock report in the segment logs (in order)")
    ax[0].set_ylabel("MeshBlocks")
    ax[0].legend(fontsize=7, frameon=False)
    csvpk = mem["csv_peak_MiB_per_segment"]
    ax[1].plot(np.arange(1, len(csvpk) + 1), np.array(csvpk) / 1024.0, "s-", ms=4, color="C1", label="peak per segment (csv)")
    ax[1].axhspan(73125 * 0.995 / 1024, 73125 * 1.005 / 1024, color="C2", alpha=0.2, lw=0, label="73125 MiB +- 0.5 %")
    ax[1].set_xlabel("segment")
    ax[1].set_ylabel("card memory [GiB]")
    ax[1].legend(fontsize=7, frameon=False)
    fig.suptitle(f"P76-2: q0177 chain, {ch:.2f} card-hours from events (cap 12)" if ch else "P76-2", fontsize=9.5)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b76_cost"))


if __name__ == "__main__":
    main()
