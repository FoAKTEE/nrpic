#!/usr/bin/env python3
"""The relativistic spherical pair P0L / P2p beside the Newtonian spherical controls (batch 68, periodic_threshold
JOURNAL 2026-12-02 12:08 PST): first crossings in the global-J measure on the probe's proper time, lateness against
the GR continuum central element (48.3-49.1, CHECK.md 2.2) and against each slice's own exact crunch, and the
Newtonian controls' J lateness against 3.716 t_H (newton_measures.json).

    p2p_pair.py --p2p A2X_JSON --p0l A2X_JSON --newton NEWTON_MEASURES_JSON --out DIR

Writes p2p_pair.json and fig_p2p_pair.png. Arithmetic only; no simulation.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TH = (2.0 / 3.0) * 6.0 ** 1.5
CONT = (48.3, 49.1)                       # GR continuum central element, CHECK.md 2.2 (proper time)
SLICES = {"P0L": {"r0=0.30 shell (reference B)": 56.83},
          "P2p": {"offset-1 shell r0=0.15": 44.78, "r0=0.30 shell": 46.57, "central element (ID deposit)": 47.30}}


def tau(tH):
    return tH * TH - 2.0 / 3.0


def bracket(a2x):
    d = json.load(open(a2x))
    f = d["first"]["fwd"]
    lp, fn = f["last_positive"], f["first_nonpositive"]
    t0, t1 = tau(lp["probe"]), tau(fn["probe"])
    ti = t0 + (t1 - t0) * lp["minJ"] / (lp["minJ"] - fn["minJ"])
    rows = [(r["tau_probe"], r["minJ_fwd"]) for r in d["rows"]]
    c = d["first"]["ctr"]
    return dict(tau_bracket=[t0, t1], tau_interp_linear_J=ti, t_bracket=[lp["t"], fn["t"]],
                ctr_t_bracket=[c["last_positive"]["t"], c["first_nonpositive"]["t"]] if c else None,
                one_to_one=d["lattice_one_to_one"], rows=rows, argmin_first=fn and f["first_nonpositive"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--p2p", required=True)
    ap.add_argument("--p0l", required=True)
    ap.add_argument("--newton", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {"continuum": CONT, "members": {}}
    for name, path in (("P0L", a.p0l), ("P2p", a.p2p)):
        b = bracket(path)
        lo, hi = b["tau_bracket"]
        b["lateness_vs_continuum_pct"] = [100 * (lo / CONT[1] - 1), 100 * (hi / CONT[0] - 1)]
        b["lateness_vs_slice_pct"] = {k: [100 * (lo / v - 1), 100 * (hi / v - 1)] for k, v in SLICES[name].items()}
        b.pop("argmin_first", None)
        res["members"][name] = b
    nm = json.load(open(a.newton))
    res["newton"] = {k: dict(h_p=v["h_particles"], h_m=v["h_mesh"], J_pct=v["lateness_J_pct"],
                             J_interp_pct=v["lateness_J_interp_pct"])
                     for k, v in nm["runs"].items() if v.get("spherical")}
    m = res["members"]
    res["ratio_P2p_over_P0L_tau"] = [m["P2p"]["tau_bracket"][0] / m["P0L"]["tau_bracket"][1],
                                     m["P2p"]["tau_bracket"][1] / m["P0L"]["tau_bracket"][0]]
    json.dump(res, open(os.path.join(a.out, "p2p_pair.json"), "w"), indent=1)
    for k, v in m.items():
        print(k, "tau bracket (%.2f, %.2f]" % tuple(v["tau_bracket"]), "interp %.2f" % v["tau_interp_linear_J"],
              "vs continuum %.1f-%.1f %%" % tuple(v["lateness_vs_continuum_pct"]),
              {s: "%.1f-%.1f" % tuple(x) for s, x in v["lateness_vs_slice_pct"].items()})
    for k, v in res["newton"].items():
        print(k, "h_p", v["h_p"], "h_m", v["h_m"], "J lateness %.1f-%.1f %%" % tuple(v["J_pct"]))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, HERE)
    import figstyle as fs
    fs.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.17, top=0.88, wspace=0.30)
    ax = axs[0]
    cols = {"P0L": fs.PAL["blue"], "P2p": fs.PAL["red"]}
    for k, v in m.items():
        tt = np.array([r[0] for r in v["rows"]])
        jj = np.array([r[1] for r in v["rows"]])
        pos = jj > 0
        lab = {"P0L": "P0L: 1 particle per root cell", "P2p": "P2p: 8 particles per root cell"}[k]
        ax.plot(tt[pos], jj[pos], "o-", ms=3, lw=1.0, color=cols[k], label=lab)
        ax.axvspan(*v["tau_bracket"], color=cols[k], alpha=0.18)
        for s, val in SLICES[k].items():
            ax.axvline(val, color=cols[k], ls=":", lw=0.8)
    ax.axvspan(*CONT, color="0.75", zorder=0, label="GR continuum central element")
    ax.set_yscale("log")
    ax.set_ylim(1e-6, 1.2)
    ax.set_xlim(0, 90)
    ax.set_xlabel(r"probe proper time $\tau$")
    ax.set_ylabel(r"min over the lattice of $J$ ($J>0$ only)")
    ax.legend(fontsize=6, loc="lower left")
    ax.set_title("first crossing (shaded: last J > 0 to first J <= 0); dotted: own slice", fontsize=7)
    ax = axs[1]
    xs, labels = [], []
    i = 0
    for k in ("P0L", "P2p"):
        lo, hi = m[k]["lateness_vs_continuum_pct"]
        ax.errorbar([i], [(lo + hi) / 2], yerr=[[(hi - lo) / 2], [(hi - lo) / 2]], fmt="s", color=cols[k], ms=4,
                    capsize=2, label="GR vs continuum" if k == "P0L" else None)
        sl = list(m[k]["lateness_vs_slice_pct"].values())
        lo2, hi2 = min(x[0] for x in sl), max(x[1] for x in sl)
        ax.errorbar([i + 0.15], [(lo2 + hi2) / 2], yerr=[[(hi2 - lo2) / 2], [(hi2 - lo2) / 2]], fmt="D", mfc="none",
                    color=cols[k], ms=4, capsize=2, label="GR vs own slice" if k == "P0L" else None)
        xs.append(i)
        labels.append(k)
        i += 1
    for k in ("N64", "NP64", "N-P0", "NP", "N2", "NM"):
        if k not in res["newton"]:
            continue
        v = res["newton"][k]
        lo, hi = v["J_pct"]
        ax.errorbar([i], [(lo + hi) / 2], yerr=[[(hi - lo) / 2], [(hi - lo) / 2]], fmt="o", color="0.3", ms=3, capsize=2,
                    label="Newton vs 3.716 $t_H$" if k == "N64" else None)
        xs.append(i)
        labels.append(f"{k}\n{v['h_p']:.3g}/{v['h_m']:.3g}")
        i += 1
    ax.axhline(0, color="0.5", lw=0.6)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=5.5)
    ax.set_ylabel("lateness of the first crossing (per cent)")
    ax.legend(fontsize=6, loc="upper right")
    ax.set_title(r"GR pair and Newtonian controls ($h_p/h_m$)", fontsize=7)
    fig.savefig(os.path.join(a.out, "fig_p2p_pair.png"), dpi=150)


if __name__ == "__main__":
    main()
