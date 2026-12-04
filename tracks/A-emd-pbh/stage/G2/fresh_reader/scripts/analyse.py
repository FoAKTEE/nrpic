#!/usr/bin/env python3
"""Fresh reader (batch 76): tables and figures from the registered readings.

    analyse.py --t0 RUN_T0 --jr RUN_J --cen RUN_CENTRAL --out DIR

Inputs are run directories under scratch/A-emd-pbh: T0 (jreader.py test), J (read_all.sh), CENTRAL (central.py).
Writes fresh_reader.json (every bracket, lateness and reference) and fig_fresh_reader.png / .pdf.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402
from central import friedmann_crunch  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RHO_M = 3.0 / (8.0 * math.pi)


def t_over_tH(eta):
    return ((1.0 + eta / 2.0) ** 2 / 6.0) ** 1.5


def sqrtJ_zero(rows, key, tkey):
    """Zero of sqrt(J) extrapolated linearly in tkey from the last two snapshots with J > 0 (J ~ (t_c - t)^2 near a
    point collapse of a Friedmann element)."""
    pos = [r for r in rows if r[key] > 0]
    first_neg = next((i for i, r in enumerate(rows) if r[key] <= 0), None)
    if first_neg is None or first_neg < 2:
        return None
    a, b = rows[first_neg - 2], rows[first_neg - 1]
    ya, yb = math.sqrt(a[key]), math.sqrt(b[key])
    if ya <= yb:
        return None
    return b[tkey] + yb * (b[tkey] - a[tkey]) / (ya - yb)


def late(lo_hi, ref_lo_hi):
    return [100.0 * (lo_hi[0] / ref_lo_hi[1] - 1.0), 100.0 * (lo_hi[1] / ref_lo_hi[0] - 1.0)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t0", required=True)
    ap.add_argument("--jr", required=True)
    ap.add_argument("--cen", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = json.load(open(os.path.join(a.t0, "T0_check.json")))
    cen = json.load(open(os.path.join(a.cen, "central.json")))
    J = {n: json.load(open(os.path.join(a.jr, n + ".json")))
         for n in ["P0L", "P2p", "P0C", "P0S", "N-P0", "NB", "NP", "N2", "NM", "N64", "NP64"]}
    res = dict(inputs=dict(t0=a.t0, jr=a.jr, cen=a.cen))

    # GR references
    H = cen["gr"][0]["H"]
    def crunch(rho_over):
        return friedmann_crunch(H, rho_over / H ** 2)[0]   # (8 pi/3) rho_m = 1
    gref = dict(
        lead_continuum=[48.3, 49.1],
        continuum_dictionary_boxmean_removed_1p4763=crunch(1.4763),
        continuum_dictionary_grid_max_1p4695=crunch(1.0 + 0.11757934664273956 + 2 * 0.17597475014525746),
        continuum_richardson_P0_ID2=cen["continuum"]["Richardson_h2"]["crunch_proper_time"],
        ID2_deposit=cen["continuum"]["ID2_deposit_h/2"]["crunch_proper_time"],
        dcrunch_per_0p01_rho_m=cen["continuum"]["dcrunch_per_0.01_rho_m"],
        H_centre=H)
    own = {g["name"]: dict(code_t0=g["dens"]["code_t0_deposit"]["crunch_proper_time"],
                           id_solve=g["dens"]["id_solve_deposit_max"]["crunch_proper_time"],
                           rho_code_t0=g["dens"]["code_t0_deposit"]["rho_over_rho_m"],
                           rho_id=g["dens"]["id_solve_deposit_max"]["rho_over_rho_m"]) for g in cen["gr"]}
    lead_own = {"P0L": [56.83, 56.83], "P2p": [44.8, 47.3], "P0C": [56.83, 56.83], "P0S": [56.83, 56.83]}
    res["gr_references"] = gref
    res["own_slice_central_elements"] = own
    my_cont = [min(gref["continuum_dictionary_grid_max_1p4695"], gref["continuum_richardson_P0_ID2"]),
               max(gref["continuum_dictionary_grid_max_1p4695"], gref["continuum_richardson_P0_ID2"])]
    gr = {}
    for n in ["P0L", "P2p", "P0C", "P0S"]:
        r = J[n]
        br = r["first_J_min_le0"]["tau"]
        brc = r["first_J_centre_fwd_le0"]["tau"]
        z = sqrtJ_zero(r["rows"], "J_centre_fwd", "tau_probe")
        gr[n] = dict(bracket_tau_global=br, bracket_code_global=r["first_J_min_le0"]["t"], bracket_tau_centre=brc,
                     sqrtJ_centre_zero_tau=z,
                     late_vs_lead_continuum=late(br, gref["lead_continuum"]),
                     late_vs_my_continuum=late(br, my_cont),
                     late_vs_lead_own_slice=late(br, lead_own[n]),
                     late_vs_own_central_code_t0=late(br, [own[n]["code_t0"]] * 2),
                     late_vs_own_central_id=late(br, [own[n]["id_solve"]] * 2))
    res["gr"] = gr
    res["my_continuum_bracket"] = my_cont
    # Newton
    tc_newt = [x["t_crunch_over_tH"] for x in cen["newton"]]
    newt = {}
    for n in ["N-P0", "NB", "NP", "N2", "NM", "N64", "NP64"]:
        r = J[n]
        e = r["first_J_min_le0"]["t"]
        ec = r["first_J_centre_fwd_le0"]["t"]
        br = [t_over_tH(e[0]), t_over_tH(e[1])]
        for row in r["rows"]:
            row["t_over_tH"] = t_over_tH(row["t"])
        newt[n] = dict(bracket_eta=e, bracket_t_over_tH=br, bracket_centre_t_over_tH=[t_over_tH(ec[0]), t_over_tH(ec[1])],
                       late_vs_3p716=late(br, [3.716, 3.716]),
                       late_vs_my_continuum=late(br, [min(tc_newt), max(tc_newt)]),
                       sqrtJ_centre_zero_t_over_tH=sqrtJ_zero(r["rows"], "J_centre_fwd", "t_over_tH"))
    res["newton"] = newt
    res["newton_continuum"] = cen["newton"]
    res["cap"] = [dict(name=c["name"], m_centre=c["m_centre"], first_t_level_ge1=c["first_t_level_ge1"],
                       first_t_level_ge2=c["first_t_level_ge2"]) for c in cen["cap"]]
    res["T0"] = dict(D_cross_exact=t0["D_cross_exact"], bracket=t0["bracket"]["t"],
                     max_abs_diff=max(abs(c["diff_min"]) for c in t0["cases"]))
    json.dump(res, open(os.path.join(a.out, "fresh_reader.json"), "w"), indent=1)
    for n, v in gr.items():
        print(n, json.dumps(v))
    for n, v in newt.items():
        print(n, json.dumps({k: (np.round(x, 3).tolist() if isinstance(x, list) else x) for k, x in v.items()}))
    print("GR refs", json.dumps(gref))
    print("own", json.dumps(own))

    # figure
    figstyle.use_style()
    P = figstyle.PAL
    fig, axs = plt.subplots(2, 2, figsize=(figstyle.FULL_WIDTH, 6.2))
    plt.subplots_adjust(left=0.08, right=0.98, bottom=0.08, top=0.95, wspace=0.28, hspace=0.32)
    ax = axs[0, 0]
    D = [c["D"] for c in t0["cases"]]
    ax.plot(D, [np.sign(c["J_min_exact"]) * abs(c["J_min_exact"]) ** (1 / 3) for c in t0["cases"]], "-",
            color=P["blue"], label="closed form (forward differences)")
    ax.plot(D, [np.sign(c["J_min_reader"]) * abs(c["J_min_reader"]) ** (1 / 3) for c in t0["cases"]], "o",
            color=P["red"], ms=4, label="jreader.py")
    ax.axvline(t0["D_cross_exact"], color="0.4", ls="--", lw=0.8)
    ax.axhline(0, color="0.6", lw=0.5)
    ax.set_xlabel(r"growth factor $D$ (planted $A=1$)")
    ax.set_ylabel(r"sign$(J)\,|J_{\min}|^{1/3}$")
    ax.set_title(f"(a) T0: bracket ({t0['bracket']['t'][0]}, {t0['bracket']['t'][1]}], exact {t0['D_cross_exact']:.4f}",
                 fontsize=8)
    ax.legend(fontsize=7, loc="lower left")
    ax = axs[0, 1]
    cols = {"P0L": P["red"], "P2p": P["blue"], "P0C": P["orange"], "P0S": P["green"]}
    for n in ["P0L", "P2p", "P0C", "P0S"]:
        rows = J[n]["rows"]
        tau = [r["tau_probe"] for r in rows]
        y = [np.sign(r["J_centre_fwd"]) * math.sqrt(abs(r["J_centre_fwd"])) for r in rows]
        ax.plot(tau, y, "o-", ms=2.5, lw=0.9, color=cols[n], label=n)
        br = gr[n]["bracket_tau_global"]
        ax.axvspan(br[0], br[1], color=cols[n], alpha=0.15)
    ax.axvspan(48.3, 49.1, color="0.5", alpha=0.3, label="lead continuum 48.3-49.1")
    ax.axvspan(my_cont[0], my_cont[1], color="0.2", alpha=0.25, hatch="//", label="my continuum estimates")
    ax.axhline(0, color="0.6", lw=0.5)
    ax.set_xlim(40, 80)
    ax.set_ylim(-0.02, 0.2)
    ax.set_xlabel(r"probe proper time $\tau$")
    ax.set_ylabel(r"sign$(J_c)\,|J_c|^{1/2}$ (central cell)")
    ax.set_title("(b) GR members: central cell, global-J brackets shaded", fontsize=8)
    ax.legend(fontsize=6.5, loc="upper right")
    ax = axs[1, 0]
    nc = figstyle.series_colors(7)
    for i, n in enumerate(["N-P0", "NB", "NP", "N2", "NM", "N64", "NP64"]):
        rows = [r for r in J[n]["rows"] if r["t"] > 0]
        ax.plot([r["t_over_tH"] for r in rows], [np.sign(r["J_min"]) * abs(r["J_min"]) ** (1 / 3) for r in rows],
                "-", lw=0.9, color=nc[i], label=n)
    for x in cen["newton"]:
        pass
    ax.axvline(3.716, color=P["blue"], ls="--", lw=0.9, label="3.716 (lead)")
    ax.axvline(min(tc_newt), color="k", ls=":", lw=0.9, label=f"mine {min(tc_newt):.4f}")
    ax.axhline(0, color="0.6", lw=0.5)
    ax.set_xlim(2.0, 6.6)
    ax.set_xlabel(r"$t/t_H$")
    ax.set_ylabel(r"sign$(J)\,|J_{\min}|^{1/3}$")
    ax.set_title("(c) Newtonian controls, global min J", fontsize=8)
    ax.legend(fontsize=6, ncol=2, loc="upper right")
    ax = axs[1, 1]
    for c in cen["cap"]:
        rows = [r for r in c["rows"] if r["t"] <= 100]
        ax.step([r["t"] for r in rows], [r["level"] for r in rows], where="post", color=cols[c["name"]], lw=1.0,
                label=c["name"])
        br = gr[c["name"]]["bracket_code_global"]
        ax.axvspan(br[0], br[1], color=cols[c["name"]], alpha=0.12)
    ax.set_xlabel("code time $t$")
    ax.set_ylabel("cap level of the central particle (root = 0)")
    ax.set_title("(d) level cap from the tabs (nrpic.cpp rule), crossings shaded", fontsize=8)
    ax.legend(fontsize=7, loc="upper left")
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_fresh_reader.{ext}"), dpi=200)


if __name__ == "__main__":
    main()
