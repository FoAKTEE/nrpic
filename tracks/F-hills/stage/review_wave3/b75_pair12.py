#!/usr/bin/env python3
"""Batch 75 (tracks/F-hills/JOURNAL.md, batch 75): the test of decision 0072 item 5, read as written
in batch 61 (P61-1 to P61-4), and the card-memory reading P75-M for decision 0087 (Delta).

Members (pair alone, two punctures of mass 0.125, the same closed-form data on every mesh):
  M24r  bin_m24r12, members m/24, finest region 1.2 m   q0162 F-20261202-152136-83588e1 (0-30 M)
  M16r  bin_m16r12, members m/16, finest region 1.2 m   q0166 F-20261202-225041-da61d34 (0-30 M)
  B     bin_m16, m/16, 1.8 m (R16n + B + B2, 0-140 M)
  R12x  bin_m12, m/12, 1.8 m (R12 + B12, 0-140 M)
Readers: b11_cards (trackers and finders joined across restarts), b60_pair_start (osculating
Newtonian elements from quadratic fits over +-2 M, total mass 0.25), b64_pair_close (chain cost,
directory size). Coordinate quantities: only differences between members are read; before 15 M
the elements are gauge.
Output (--out): b75_pair12.json, fig_b75_pair12.{png,pdf}, fig_b75_memory.{png,pdf}.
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
import b64_pair_close as b64  # noqa: E402  (imports b60, which sets B12 and R12x)
b60 = b64.b60
bc = b64.bc
fs = b64.fs

bc.RUNS["M24r"] = f"{bc.S}/F-20261202-152136-83588e1"
bc.RUNS["M16r"] = f"{bc.S}/F-20261202-225041-da61d34"
LAB = {"M24r": "m/24, region 1.2 m (q0162)", "M16r": "m/16, region 1.2 m (q0166)",
       "B": "m/16, region 1.8 m (bin_m16)", "R12x": "m/12, region 1.8 m (bin_m12)"}
TS = (0, 5, 10, 15, 20, 25, 30)
PHI_BOUND, S_BOUND = 5.0, 0.15          # P61-1
P612_BOUND = 0.022                      # P61-2: 0.14 x 0.159 M
REF_DA_M12_M16 = 0.159                  # F-20261202-093453-5ee7ea6, F-20261202-141448-22e24f6
SLOTS = {"M24r": 3000, "M16r": 2400}


def diff(lo, hi, tr, el, tmax=30.0):
    t1, s1, p1, _ = tr[lo]
    t2, s2, p2, _ = tr[hi]
    tc = t2[(t2 >= max(t1[0], t2[0])) & (t2 <= min(t1[-1], t2[-1], tmax))]
    dphi = np.degrees(np.interp(tc, t1, p1) - np.interp(tc, t2, p2))
    ds = np.interp(tc, t1, s1) - np.interp(tc, t2, s2)
    rows = {}
    for T in TS:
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


def last_el(el, c, tmax=30.0):
    """Element at the last fit time <= tmax (fits need +-2 M, so a 30-M run ends its fits at 28 M)."""
    d = el
    k = d["t"] <= tmax
    return float(d["t"][k][-1]), float(d[c][k][-1])


def memory(rundir):
    peaks, used = [], []
    for csv in sorted(glob.glob(os.path.join(rundir, "chain", "*.gpumem.csv"))):
        vals = []
        for line in open(csv, errors="replace"):
            p = line.split(",")
            if len(p) >= 2 and not line.startswith("#"):
                try:
                    vals.append(int(p[1]))
                except ValueError:
                    pass
        if vals:
            peaks.append(max(vals))
    for log in sorted(glob.glob(os.path.join(rundir, "chain", "seg*.log"))):
        used += [int(x) for x in re.findall(r"gpu_mem_peak_MiB=(\d+)", open(log, errors="replace").read())]
    return {"csv_peak_MiB_per_segment": peaks, "log_peak_MiB": used,
            "csv_peak_MiB": max(peaks) if peaks else None, "log_peak_max_MiB": max(used) if used else None}


def slots_of(rundir):
    for cand in [os.path.join(rundir, "chain", "input.athinput")] + glob.glob(os.path.join(rundir, "*.athinput")):
        if os.path.exists(cand):
            m = re.search(r"max_nmb_per_rank\s*=\s*(\d+)", open(cand, errors="replace").read())
            if m:
                return int(m.group(1))
    return None


def survey(root):
    """Every card chain of this owner with segment logs: slots against peak memory."""
    out = []
    for rd in sorted(glob.glob(os.path.join(root, "F-*"))):
        if not glob.glob(os.path.join(rd, "chain", "seg*.log")):
            continue
        mem = memory(rd)
        s = slots_of(rd)
        pk = mem["log_peak_max_MiB"] or mem["csv_peak_MiB"]
        if s is None or pk is None:
            continue
        nmb = []
        for log in sorted(glob.glob(os.path.join(rd, "chain", "seg*.log"))):
            nmb += [int(x) for x in re.findall(r"Current number of MeshBlocks = (\d+)", open(log, errors="replace").read())]
        out.append({"run": os.path.basename(rd), "slots": s, "peak_MiB": pk,
                    "mb_max": max(nmb) if nmb else None, "mb_min": min(nmb) if nmb else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = list(LAB)
    tr = {n: bc.pair(bc.trackers(n), 0, 1) for n in names}
    el = {n: b60.elements(n) for n in names}
    res = {"parts": {n: bc.parts(n) for n in names},
           "t_end": {n: float(tr[n][0][-1]) for n in names}}

    # P61-1 and P61-2: M24r - M16r; P61-3: M16r - B; context: R12x - B, M24r - B
    D = {}
    for lo, hi in (("M24r", "M16r"), ("M16r", "B"), ("M24r", "B"), ("R12x", "B")):
        tc, dphi, ds, rows, summ = diff(lo, hi, tr, el)
        D[f"{lo}-{hi}"] = (tc, dphi, ds)
        res[f"diff_{lo}_minus_{hi}"] = {"at": rows, "summary": summ}
    # elements at the last fit time (28 M for a 30-M record) and at 30 M where the record is longer
    res["elements_end"] = {}
    for n in names:
        te, ae = last_el(el[n], "a")
        _, ee = last_el(el[n], "e")
        res["elements_end"][n] = {"t_last_fit_le30": te, "a": ae, "e": ee}
    tfit = min(res["elements_end"]["M24r"]["t_last_fit_le30"], res["elements_end"]["M16r"]["t_last_fit_le30"])
    da_end = {}
    for lo, hi in (("M24r", "M16r"), ("M16r", "B"), ("R12x", "B"), ("M24r", "B")):
        x, y = b60.at(el[lo], "a", tfit), b60.at(el[hi], "a", tfit)
        u, v = b60.at(el[lo], "e", tfit), b60.at(el[hi], "e", tfit)
        da_end[f"{lo}-{hi}"] = {"t": tfit, "da": x - y, "de": u - v}
    res["da_de_at_last_common_fit"] = da_end
    d30 = res["diff_M24r_minus_M16r"]["at"].get("30", {}).get("da")
    dend = da_end["M24r-M16r"]["da"]
    res["P61-2"] = {"da_at_30_from_fits": d30, "da_at_last_common_fit": dend, "t_last_common_fit": tfit,
                    "bound": P612_BOUND, "ratio_to_m12_m16": (abs(dend) / REF_DA_M12_M16),
                    "R12x_minus_B_at_same_t": da_end["R12x-B"]["da"]}
    # finders
    res["finders"] = {}
    for n in names:
        fin = {}
        for i, (h, nfail) in bc.horizons(n).items():
            if len(h.get("t", [])) == 0:
                fin[str(i)] = {"found": 0, "failed": nfail}
                continue
            k30 = h["t"] <= 30.0 + 1e-9
            fin[str(i)] = {"found_to_30": int(k30.sum()), "failed_total": nfail,
                           "mass_t0": float(h["mass"][0]), "t0": float(h["t"][0]),
                           "mass_min_to30": float(np.min(h["mass"][k30])),
                           "mass_max_to30": float(np.max(h["mass"][k30])),
                           "mass_at_30": float(np.interp(30.0, h["t"], h["mass"])) if h["t"][-1] >= 30.0 else None}
        res["finders"][n] = fin
    # cost, tree, size, memory of the two new members
    res["P61-4"] = {}
    for n in ("M24r", "M16r"):
        rd = bc.RUNS[n]
        tot, rst = b64.dir_size(rd)
        rsts = sorted(f for f in os.listdir(os.path.join(rd, "rst")) if f.endswith(".rst"))
        rsz = {f: os.path.getsize(os.path.join(rd, "rst", f)) for f in rsts}
        res["P61-4"][n] = {"cost": b64.chain_cost(rd), "mesh": bc.mesh_ledger(n),
                           "size_bytes": tot, "size_TB": tot / 1e12, "rst_files": rsz,
                           "memory": memory(rd), "slots": slots_of(rd)}
    res["memory_survey"] = survey(bc.S)
    with open(os.path.join(a.out, "b75_pair12.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k != "memory_survey"}, indent=1, default=float))
    print("memory survey (run, slots, peak MiB, MB min-max):")
    for r in res["memory_survey"]:
        print(f"  {r['run']}  {r['slots']}  {r['peak_MiB']}  {r['mb_min']}-{r['mb_max']}")

    # figure 1: the test
    fs.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.4))
    col = {"M24r": "C3", "M16r": "C0", "B": "0.25", "R12x": "C2"}
    lsy = {"M24r": "-", "M16r": "-", "B": "--", "R12x": ":"}
    for n in names:
        t, s, _, _ = tr[n]
        k = t <= 30.0
        ax[0, 0].plot(t[k], s[k], color=col[n], ls=lsy[n], lw=1.1, label=LAB[n])
        d = el[n]
        k = d["t"] <= 30.0
        ax[1, 0].plot(d["t"][k], d["a"][k], color=col[n], ls=lsy[n], lw=1.1)
    ax[0, 0].set_ylabel(r"pair separation $s$ [$M$]")
    ax[0, 0].legend(fontsize=7, frameon=False)
    ax[1, 0].set_ylabel(r"osculating $a$ [$M$] (Newtonian, $M = 0.25$)")
    for key, c, lab in (("M24r-M16r", "C3", "m/24 - m/16 (1.2 m)"), ("M16r-B", "C0", "m/16: 1.2 m - 1.8 m"),
                        ("R12x-B", "C2", "m/12 - m/16 (1.8 m)")):
        tc, dphi, ds = D[key]
        ax[0, 1].plot(tc, dphi, color=c, lw=1.1, label=lab)
    ax[0, 1].axhspan(-PHI_BOUND, PHI_BOUND, color="C3", alpha=0.10, lw=0)
    ax[0, 1].axhline(0, color="0.6", lw=0.6)
    ax[0, 1].set_ylabel(r"$\Delta\phi$ [deg] (band: P61-1, $\pm 5$)")
    ax[0, 1].legend(fontsize=7, frameon=False)
    tt = np.arange(0.0, tfit + 1e-9, 0.25)
    for key, lo, hi, c in (("M24r-M16r", "M24r", "M16r", "C3"), ("M16r-B", "M16r", "B", "C0"),
                           ("R12x-B", "R12x", "B", "C2")):
        da = np.interp(tt, el[lo]["t"], el[lo]["a"]) - np.interp(tt, el[hi]["t"], el[hi]["a"])
        ds = np.interp(tt, D[key][0], D[key][2])
        ax[1, 1].plot(tt, da, color=c, lw=1.2, label=f"da, {key}")
        ax[1, 1].plot(tt, ds, color=c, lw=0.8, ls="--", label=f"ds, {key}")
    ax[1, 1].axhspan(-P612_BOUND, P612_BOUND, color="C3", alpha=0.15, lw=0)
    ax[1, 1].axhline(0, color="0.6", lw=0.6)
    ax[1, 1].set_ylabel(r"$\Delta a$ (solid), $\Delta s$ (dashed) [$M$]; band: P61-2")
    ax[1, 1].legend(fontsize=6.5, frameon=False, ncol=2)
    for axx in ax.flat:
        axx.axvspan(0, 15, color="0.92", zorder=0)
        axx.set_xlim(0, 30)
    for axx in ax[1]:
        axx.set_xlabel(r"$t$ [$M$]  (grey: gauge settling)")
    fig.suptitle("Decision 0072 item 5: pair alone with the 1.2-m finest region at m/24 and m/16, 0-30 M "
                 "(trackers, coordinate)", fontsize=10)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b75_pair12"))

    # figure 2: memory against slots (Delta, decision 0087)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
    sv = res["memory_survey"]
    xs = np.array([r["slots"] for r in sv], float)
    ys = np.array([r["peak_MiB"] for r in sv], float) / 1024.0
    mb = np.array([r["mb_max"] if r["mb_max"] else np.nan for r in sv], float)
    ax[0].plot(xs, ys, "o", color="C0", ms=5)
    for n in ("M24r", "M16r"):
        p = res["P61-4"][n]
        ax[0].plot(p["slots"], (p["memory"]["log_peak_max_MiB"] or p["memory"]["csv_peak_MiB"]) / 1024.0,
                   "s", mfc="none", color=col[n], ms=10, label=LAB[n])
    for y, lab in ((38e9 / 2 ** 30, "Delta A100: 38 GB"), (80.0, "anta A100: 80 GB")):
        ax[0].axhline(y, color="0.4", lw=0.7, ls="--")
        ax[0].text(xs.min() if len(xs) else 0, y + 0.8, lab, fontsize=7)
    ax[0].set_xlabel("max_nmb_per_rank (slots)")
    ax[0].set_ylabel("peak card memory [GiB]")
    ax[0].legend(fontsize=7, frameon=False)
    ax[1].plot(mb, ys, "o", color="C1", ms=5)
    ax[1].set_xlabel("largest MeshBlock count in use")
    ax[1].set_ylabel("peak card memory [GiB]")
    ax[1].axhline(38e9 / 2 ** 30, color="0.4", lw=0.7, ls="--")
    fig.suptitle("Card memory of this owner's chains: set by slots or by blocks in use?", fontsize=10)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b75_memory"))


if __name__ == "__main__":
    main()
