#!/usr/bin/env python3
"""Steps of the deposited density at root-cell faces under deposit_adaptive (Track A's
question b49-deposit-steps-at-root-faces, batch 52 item 3).

Runs Track A's deck peak_leak (copied as peak_leak_A.athinput, sha256 335bc3a3...) on
P0's data for zero cycles (only the set-up deposits and the t = 0 outputs) in four
variants, with tab outputs in %.16e, and reads tmunu_E and z4c_chi along the x line
through the peak:

  D0  the deck as it is (nfilter = 2, compensation)                  -> A's tab, 6 digits
  D1  nfilter = 0, no compensation                                   -> E chi^(-3/2)
  D2  D1 with deposit_min_level = 1                                  -> lattice of level 1
  D3  D1 with deposit_fine_shape = true                              -> leaf-cell shape

rho_c = E sqrt(gamma) = E chi^(-3/2) is the density per coordinate volume that the clouds
were summed into (nrpic.cpp NrpicDepositSources: the division by sqrt(gamma) at each
receiving cell is the last step).  Prediction DS1-DS4 in tracks/core/JOURNAL.md
(2026-12-01, batch 52).

Usage: deposit_step.py OUTDIR --exe ATHENA --deck DECK --id FIELDS --particles NRP
                       [--ref A_TAB] [--only D0,D1,...] [--analyse-only]
"""
import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

COMMON = ["time/nlim=0", "fastflow/start_time_0=1000.0", "particles/traj_ntrack=0"]
DROP = "<output7>"      # the restart output block (2 GB at the end of a run) is left out
# lines added to a copy of the deck (a parameter given on the command line must exist in
# its block): tab outputs of the x line in %.16e, and deposit_fine_shape at its default
ADD = {"<output2>": "data_format = %23.16e", "<output4>": "data_format = %23.16e",
       "<particles>": "deposit_fine_shape = false"}
VARIANTS = {
    "D0": [],
    "D1": ["particles/nfilter=0", "particles/filter_compensate=false"],
    "D2": ["particles/nfilter=0", "particles/filter_compensate=false",
           "particles/deposit_min_level=1"],
    "D3": ["particles/nfilter=0", "particles/filter_compensate=false",
           "particles/deposit_fine_shape=true"],
    "D4": ["particles/nfilter=0", "particles/filter_compensate=false",
           "particles/deposit_shape=tsc", "particles/deposit_fine_shape=true"],
    "D5": ["particles/nfilter=0", "particles/filter_compensate=false",
           "particles/deposit_shape=tsc"],
    # the deck with half the particles per cell in the cap rule (for data with eight
    # particles per root cell this moves the cap one level finer where rho > rho_m)
    "D6": ["particles/deposit_ppc=1.0"],
}
XMIN, H_ROOT = -10.0, 20.0/64.0


def read_tab(path, col):
    """x and one named column of an AthenaK tab file (comment lines skipped)."""
    names = None
    with open(path) as fp:
        for line in fp:
            if line.startswith("# gid"):
                names = line[1:].split()
                break
    data = np.loadtxt(path, comments="#")
    return data[:, names.index("x1v")], data[:, names.index(col)]


def make_deck(a):
    """copy of the deck with the lines of ADD after their block headers"""
    out = []
    skip = False
    with open(a.deck) as fp:
        for line in fp:
            key = line.split("#")[0].strip()
            if key.startswith("<"):
                skip = (key == DROP)
            if skip:
                continue
            out.append(line)
            if key in ADD:
                out.append(ADD[key] + "\n")
    path = os.path.join(a.out, "deck_prec.athinput")
    with open(path, "w") as fp:
        fp.writelines(out)
    return path


def run_variant(a, name, deck):
    d = os.path.join(a.out, name)
    os.makedirs(d, exist_ok=True)
    cmd = [a.exe, "-i", deck, "-d", d, "problem/id_file=" + a.id,
           "particles/particle_file=" + a.particles] + COMMON + VARIANTS[name]
    t0 = time.time()
    with open(os.path.join(d, "stdout.txt"), "w") as fp:
        rc = subprocess.call(cmd, stdout=fp, stderr=subprocess.STDOUT,
                             env=dict(os.environ, OMP_NUM_THREADS="1"))
    return {"cmd": cmd, "rc": rc, "wall_s": round(time.time() - t0, 1)}


def cell_index(x, h):
    return np.floor((x - XMIN)/h + 1e-9).astype(int)


def analyse_variant(a, name):
    d = os.path.join(a.out, name, "tab")
    x, e = read_tab(os.path.join(d, "peak.tmunu_E.00000.tab"), "tmunu_E")
    xc, chi = read_tab(os.path.join(d, "peak.z4c.00000.tab"), "z4c_chi")
    assert np.allclose(x, xc)
    rho = e*chi**(-1.5)
    out = {"n": int(len(x)), "E_peak": float(e[np.argmin(np.abs(x))]),
           "rho_c_peak": float(rho[np.argmin(np.abs(x))])}
    # spread of rho_c inside lattice cells of the root level and of level 1 (|x| < 2.5)
    inner = np.abs(x) < 2.5
    for lab, h in (("root", H_ROOT), ("lev1", H_ROOT/2)):
        idx = cell_index(x, h)
        spreads = []
        for c in np.unique(idx[inner]):
            m = inner & (idx == c)
            if m.sum() >= 2:
                r = rho[m]
                spreads.append(float((r.max() - r.min())/np.abs(r).mean()))
        out["max_rel_spread_in_" + lab + "_cells"] = max(spreads)
    # relative jump of E and of rho_c between the two leaf points either side of a face
    jumps = {}
    for xf in (-0.625, -0.46875, -0.3125, -0.15625, 0.15625, 0.3125, 0.46875, 0.625):
        il = np.where(x < xf)[0][-1]
        ir = np.where(x > xf)[0][0]
        jumps["%.5f" % xf] = {
            "E": float(abs(e[ir] - e[il])/(0.5*(e[ir] + e[il]))),
            "rho_c": float(abs(rho[ir] - rho[il])/(0.5*(rho[ir] + rho[il]))),
            "h_leaf": float(x[ir] - x[il])}
    out["jumps"] = jumps
    # typical jump between neighbouring leaf points away from faces (|x| < 0.625)
    m = np.abs(x) < 0.625
    xm, rm = x[m], rho[m]
    dr = np.abs(np.diff(rm))/rm[:-1]
    xmid = 0.5*(xm[1:] + xm[:-1])
    off = np.abs(((xmid - XMIN)/(H_ROOT/2)) - np.round((xmid - XMIN)/(H_ROOT/2))) > 0.01
    out["median_rel_step_rho_c_off_lev1_faces"] = float(np.median(dr[off]))
    return out, (x, e, rho)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--exe", required=True)
    p.add_argument("--deck", required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--particles", required=True)
    p.add_argument("--ref", default=None, help="A's tmunu_E tab at t = 0 (P0v10)")
    p.add_argument("--only", default="D0,D1,D2,D3")
    p.add_argument("--analyse-only", action="store_true")
    a = p.parse_args()
    names = a.only.split(",")
    res = {"exe": a.exe, "variants": {}}
    deck = make_deck(a)
    for n in names:
        if not a.analyse_only:
            res["variants"][n] = {"run": run_variant(a, n, deck)}
            print(n, res["variants"][n]["run"]["rc"], res["variants"][n]["run"]["wall_s"],
                  flush=True)
    lines = {}
    for n in names:
        try:
            s, ln = analyse_variant(a, n)
        except Exception as exc:          # a variant that did not write its tab
            s, ln = {"error": repr(exc)}, None
        res["variants"].setdefault(n, {})["analysis"] = s
        lines[n] = ln
    if a.ref and lines.get("D0") is not None:
        xr, er = read_tab(a.ref, "tmunu_E")
        x0, e0, _ = lines["D0"]
        res["D0_vs_A_P0v10_max_rel"] = float(np.max(np.abs(e0 - er)/np.abs(er)))
    with open(os.path.join(a.out, "summary.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps({k: v.get("analysis") for k, v in res["variants"].items()}, indent=1))
    print("D0 vs A:", res.get("D0_vs_A_P0v10_max_rel"))

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.9))
    col = {"D0": fs.PAL["blue"], "D1": fs.PAL["red"], "D2": fs.PAL["yellow"],
           "D3": fs.PAL["green"], "D4": fs.PAL["orange"], "D5": "0.45",
           "D6": fs.PAL["green"]}
    lab = {"D0": "deck (2 binomial passes, compensation)", "D1": "no filter",
           "D2": "no filter, deposit_min_level = 1", "D3": "no filter, deposit_fine_shape",
           "D4": "no filter, TSC, deposit_fine_shape", "D5": "no filter, TSC",
           "D6": "deck, deposit_ppc = 1"}
    for n in names:
        if lines.get(n) is None:
            continue
        x, e, rho = lines[n]
        m = np.abs(x) < 1.25
        ax[0].plot(x[m], e[m], color=col[n], lw=0.9, label=lab[n])
        ax[1].plot(x[m], rho[m], color=col[n], lw=0.9, label=lab[n])
        ref = "D5" if n in ("D4", "D5") else "D1"
        if n in ("D1", "D2", "D3", "D4") and lines.get(ref) is not None:
            ax[2].plot(x[m], rho[m]/lines[ref][2][m] - 1.0,
                       color=col[n], lw=0.9, label=lab[n])
    for xx in ax:
        for k in range(-4, 5):
            xx.axvline(k*H_ROOT, color="0.6", lw=0.5, ls=":")
        xx.set_xlabel(r"$x$")
    ax[0].set_ylabel(r"$E$ at $t=0$ (code units)")
    ax[1].set_ylabel(r"$\rho_c = E\,\chi^{-3/2}$")
    ax[2].set_ylabel(r"$\rho_c$ over $\rho_c$ of D1 (CIC) or D5 (TSC), minus 1")
    ax[0].legend(fontsize=5.5, loc="lower center")
    ax[0].set_title("dotted: root-cell faces", fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_deposit_step"))


if __name__ == "__main__":
    main()
