#!/usr/bin/env python3
"""Reader of G3 step 1a: the b = 0.1 thermal-core members at N = 1e6 on mesh M/8 with the
horizon finder of core-v0.8 (predictions G3A.1-G3A.7, F2, F3: tracks/C-sidm/JOURNAL.md entry
2026-11-28T02:12Z; what this reader computes: entry 2026-11-29T06:12Z; scope/SCOPE_G3.md).

    python3 g3a_read.py --out DIR LABEL:Z0:RUN [LABEL:Z0:RUN ...]

LABEL a name (G3A-C, ...), Z0 the central redshift of the model, RUN a run id under
scratch/C-sidm or a run directory with cc.nrpic.hst, cc.horizon_status_0.txt and
cc.horizon_summary_0.txt at its top.

Per member:
- lapse: t_c, the first linear crossing of alpha_min = 0.3 (nseries.py's reader: a restarted
  segment replaces rows from its first time on); smallest alpha_min;
- 20 M block means of alpha_c - alpha_c(0) and of <W> = sum_mW/sum_m relative to t = 0 over
  [0, min(t_end, t_c)], their extremes and where they lie (an extreme in an interior block with
  a later block back toward zero is "turned back");
- finder (status file, column 3 found, column 4 reason): number of searches, number found, the
  first found time t_H, whether the five searches from t_H are all found (H1), the longest run of
  consecutive found searches, the reasons of the searches not found;
- horizon of the found searches: M_irr = (A/16 pi)^(1/2) (status column 6) at t_H, t_H + 50,
  t_H + 100 and the last; its largest relative fall below the running maximum after t_H (H1:
  1e-3); the residual rms(H) M_irr = sqrt(hrms) M_irr of the summary line of the same time
  (summary column 9 is the area mean of H^2: coord/INTERFACES/finder_stop.md) and the mean
  expansion times m, integral/(16 pi m) (status column 10, the screen of finder_stop.md);
- matter: excised and escaped rest mass at the end and at t_H + 50 (history columns m_excised,
  m_escaped) relative to sum_m(0);
- the time of the first search with mean radius not negative (reason other than 'mean radius
  negative'), to show whether the finder ever saw a candidate surface before t_H.
Binding energy of the b = 0.1 grid from models/results/index_N100000.json (family tmb01), for the
figure. Writes DIR/g3a_read.json and DIR/fig_g3a.png. Numbers only; verdicts in the journal.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nseries import crossing, read_hist, wmean  # noqa: E402

TR = os.path.normpath(os.path.join(HERE, "..", ".."))
WT = os.path.normpath(os.path.join(TR, "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))
SCR = "/data/haiyangw/nrpic/scratch/C-sidm"


def rdir(x):
    return x if os.path.isdir(x) else os.path.join(SCR, x)


def read_status(path):
    rows = []
    with open(path) as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            num, _, why = ln.partition("#")
            v = num.split()
            r = dict(cycle=int(v[0]), t=float(v[1]), found=int(v[2]), reason=int(v[3]),
                     iters=int(v[4]), area=float(v[5]), mass=float(v[6]),
                     meanr=float(v[7]), minr=float(v[8]), hint=float(v[9]),
                     why=why.strip())
            while rows and rows[-1]["t"] >= r["t"] - 1e-9:
                rows.pop()
            rows.append(r)
    return rows


def read_summary(path):
    out = {}
    with open(path) as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            v = ln.split()
            t = float(v[1])
            out[round(t, 6)] = dict(mass=float(v[2]), area=float(v[7]), hrms=float(v[8]),
                                    hmean=float(v[9]), S=float(v[6]))
    return out


def at(ts, ys, t0):
    """Value at the first sample with time >= t0 (None past the end)."""
    i = np.searchsorted(ts, t0 - 1e-9)
    return None if i >= len(ts) else float(ys[i])


def member(lab, z0, run):
    d = rdir(run)
    h = read_hist(os.path.join(d, "cc.nrpic.hst"))
    t = h["time"]
    o = dict(label=lab, Z0=z0, run=os.path.basename(d), t_end=float(t[-1]))
    o["t_c"] = crossing(t, h["alpha_min"], 0.3)
    o["alpha_min_min"] = float(h["alpha_min"].min())
    o["alpha_min_tmin"] = float(t[int(np.argmin(h["alpha_min"]))])
    m0 = float(h["sum_m"][0])
    dac = h["alpha_probe"] - h["alpha_probe"][0]
    gam = h["sum_mW"] / h["sum_m"] - h["sum_mW"][0] / h["sum_m"][0]
    tb = min(o["t_end"], o["t_c"] if o["t_c"] is not None else o["t_end"])
    edges = np.arange(0.0, tb - 20.0 + 1e-9, 20.0)
    for key, y in (("dalpha_c", dac), ("dW", gam)):
        b = [wmean(t, y, e, e + 20.0) for e in edges]
        b = np.array([np.nan if x is None else x for x in b])
        o[key + "_block20"] = [None if np.isnan(x) else float(x) for x in b]
        if len(b) and np.isfinite(b).any():
            ext = int(np.nanargmax(np.abs(b)))
            o[key + "_block20_min"] = float(np.nanmin(b))
            o[key + "_block20_max"] = float(np.nanmax(b))
            o[key + "_extreme"] = float(b[ext])
            o[key + "_extreme_block_t"] = float(edges[ext] + 10.0)
            later = b[ext + 1:]
            o[key + "_turned_back"] = bool(len(later) > 0 and np.nanmin(np.abs(later))
                                           < 0.5 * abs(b[ext]))
    st = read_status(os.path.join(d, "cc.horizon_status_0.txt"))
    sm = read_summary(os.path.join(d, "cc.horizon_summary_0.txt"))
    o["n_search"] = len(st)
    o["n_found"] = sum(r["found"] for r in st)
    reasons = {}
    for r in st:
        if not r["found"]:
            reasons[r["why"]] = reasons.get(r["why"], 0) + 1
    o["reasons_not_found"] = reasons
    cand = [r["t"] for r in st if not r["found"] and r["why"] != "mean radius negative"]
    o["first_candidate_not_found_t"] = cand[0] if cand else None
    fi = [i for i, r in enumerate(st) if r["found"]]
    o["t_H"] = st[fi[0]]["t"] if fi else None
    run_len, best = 0, 0
    for r in st:
        run_len = run_len + 1 if r["found"] else 0
        best = max(best, run_len)
    o["longest_found_run"] = best
    o["searches_after_t_H_not_found"] = (sum(1 for r in st[fi[0]:] if not r["found"])
                                         if fi else None)
    if fi:
        o["H1_five_consecutive"] = all(r["found"] for r in st[fi[0]:fi[0] + 5]) and \
            len(st[fi[0]:fi[0] + 5]) == 5
        ft = np.array([st[i]["t"] for i in fi])
        fm = np.array([math.sqrt(st[i]["area"] / (16 * math.pi)) for i in fi])
        o["M_irr_status_vs_col7_max_rel"] = float(np.max(np.abs(
            fm / np.array([st[i]["mass"] for i in fi]) - 1)))
        run_max = np.maximum.accumulate(fm)
        fall = (run_max - fm) / run_max
        o["M_irr_largest_rel_fall"] = float(fall.max())
        o["M_irr_largest_rel_fall_t"] = float(ft[int(np.argmax(fall))])
        w = ft <= o["t_H"] + 100.0 + 1e-9
        o["M_irr_largest_rel_fall_to_t_H+100"] = float(fall[w].max())
        o["M_irr_max"] = float(fm.max())
        o["M_irr_max_t"] = float(ft[int(np.argmax(fm))])
        for key, dt in (("t_H", 0.0), ("t_H+50", 50.0), ("t_H+100", 100.0)):
            o["M_irr_" + key] = at(ft, fm, o["t_H"] + dt)
        o["M_irr_last"] = float(fm[-1])
        o["t_last_found"] = float(ft[-1])
        res, scr = [], []
        for i in fi:
            r = st[i]
            m = math.sqrt(r["area"] / (16 * math.pi))
            s = sm.get(round(r["t"], 6))
            res.append(math.sqrt(s["hrms"]) * m if s and s["hrms"] >= 0 else np.nan)
            scr.append(r["hint"] / (16 * math.pi * m))
        res, scr = np.array(res), np.array(scr)
        o["residual_rmsH_m_at_t_H"] = float(res[0])
        o["residual_rmsH_m_median"] = float(np.nanmedian(res))
        o["residual_rmsH_m_max"] = float(np.nanmax(res))
        o["residual_rmsH_m_last"] = float(res[-1])
        o["residual_rmsH_m_frac_above_0.05"] = float(np.nanmean(res > 0.05))
        o["meanH_m_abs_max"] = float(np.nanmax(np.abs(scr)))
        o["series"] = dict(t=ft.tolist(), M_irr=fm.tolist(), res=res.tolist())
        if o["t_c"] is not None:
            o["t_H_minus_t_c"] = o["t_H"] - o["t_c"]
        for key, tt in (("at_t_H+50", o["t_H"] + 50.0), ("end", o["t_end"])):
            o["m_excised_rel_" + key] = at(t, h["m_excised"] / m0, tt) if tt <= t[-1] \
                else float(h["m_excised"][-1] / m0)
    o["m_excised_rel_end"] = float(h["m_excised"][-1] / m0)
    o["m_escaped_rel_end"] = float(h["m_escaped"][-1] / m0)
    o["np_end"] = int(h["np"][-1])
    o["_hist"] = dict(t=t, amin=h["alpha_min"], dac=dac, dW=gam)
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("members", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ms = []
    for s in a.members:
        lab, z0, run = s.split(":")
        ms.append(member(lab, float(z0), run))
        man = os.path.join(TR, "runs", ms[-1]["run"], "manifest.json")
        if os.path.exists(man):
            mm = json.load(open(man))
            ms[-1]["card_hours"] = mm.get("resources", {}).get("gpu_hours")
            ms[-1]["n_jobs"] = len(mm.get("slurm", {}).get("job_ids") or [])
            ms[-1]["status"] = mm.get("status")
    idx = json.load(open(os.path.join(TR, "models", "results", "index_N100000.json")))
    grid = sorted([(m["Zc"], m["Eb"], m["stem"]) for m in idx["models"]
                   if m.get("family") == "tmb01"])
    out = {"members": [{k: v for k, v in m.items() if k != "_hist"} for m in ms],
           "tmb01_grid": [dict(Zc=z, Eb=e, stem=s) for z, e, s in grid]}
    json.dump(out, open(os.path.join(a.out, "g3a_read.json"), "w"), indent=1)
    for m in out["members"]:
        print(json.dumps({k: v for k, v in m.items()
                          if not k.endswith("block20") and k != "series"}, indent=None))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    cols = dict(zip([m["label"] for m in ms], fs.series_colors(max(3, len(ms)))))
    fig, axs = plt.subplots(2, 2, figsize=(9.0, 6.6))
    ax = axs.ravel()
    for m in ms:
        hh, c = m["_hist"], cols[m["label"]]
        lab = f"{m['label']} (Z0 {m['Z0']:.4f})"
        ax[0].plot(hh["t"], hh["amin"], color=c, lw=1.0, label=lab)
        if m["t_H"] is not None:
            ax[0].axvline(m["t_H"], color=c, ls=":", lw=1.0)
        e = np.arange(len(m["dalpha_c_block20"])) * 20.0 + 10.0
        ax[1].plot(e, m["dalpha_c_block20"], "o-", ms=3, color=c, lw=1.0, label=lab)
    ax[0].axhline(0.3, **fs.GUIDE)
    ax[0].set_xlabel("t / M")
    ax[0].set_ylabel("alpha_min")
    ax[0].set_title("(a) lapse minimum; dotted: first found horizon")
    ax[0].legend(loc="lower left", fontsize=7)
    for y in (-0.03, 0.03):
        ax[1].axhline(y, **fs.GUIDE)
    ax[1].set_xlabel("t / M (20 M block centres, up to t_c)")
    ax[1].set_ylabel("alpha_c - alpha_c(0)")
    ax[1].set_title("(b) central lapse, 20 M block means")
    for m in ms:
        if m.get("series"):
            s = m["series"]
            ax[2].plot(s["t"], s["M_irr"], color=cols[m["label"]], lw=1.2,
                       label=f"{m['label']}: M_irr (found searches)")
            a2 = ax[2].twinx()
            a2.plot(s["t"], s["res"], color="0.5", lw=0.8, label="residual rms(H) M_irr")
            a2.set_ylabel("rms(H) M_irr (grey)")
            a2.set_ylim(0, max(0.2, 1.1 * np.nanmax(s["res"])))
    ax[2].set_xlabel("t / M")
    ax[2].set_ylabel("M_irr / M_ADM")
    ax[2].set_title("(c) horizon of the collapsing member")
    ax[2].legend(loc="lower right", fontsize=7)
    gz = np.array([g[0] for g in grid])
    ge = np.array([g[1] for g in grid])
    ax[3].plot(gz, ge, "-", color="0.4", lw=1.0)
    ax[3].plot(gz, ge, ".", color="0.4", ms=4)
    zmax = gz[int(np.argmax(ge))]
    ax[3].axvline(zmax, **fs.GUIDE)
    for m in ms:
        eb = np.interp(m["Z0"], gz, ge)
        mk = "s" if m["t_H"] is not None else "o"
        ax[3].plot(m["Z0"], eb, mk, ms=8, mfc=cols[m["label"]] if m["t_H"] is not None
                   else "none", mec=cols[m["label"]], mew=1.5,
                   label=f"{m['label']}: " + (f"found horizon at {m['t_H']:.0f} M"
                                             if m["t_H"] is not None
                                             else f"no horizon to {m['t_end']:.0f} M"))
    ax[3].set_xlabel("Z(0)")
    ax[3].set_ylabel("E_b / M0")
    ax[3].set_title("(d) b = 0.1 grid: binding energy and fates")
    ax[3].legend(loc="lower left", fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_g3a.png"), dpi=150)
    print("wrote", os.path.join(a.out, "fig_g3a.png"))


if __name__ == "__main__":
    main()
