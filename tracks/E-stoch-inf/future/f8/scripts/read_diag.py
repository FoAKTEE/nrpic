"""Reading of the F8 32^3 runs and their diagnostics from the history records (JOURNAL entries 3-4).

Usage: python3 read_diag.py --runs RUN32_DIR DIAG_DIR --out DIR
For every case directory (W01, L01, W1 of RUN32_DIR; D1-D4 of DIAG_DIR): from <basename>.sf.hst the box
rms of phi and Pi (columns 8, 9), the lockstep momentum Pi_b (column 20) against the free USR decay
Pi_b(0) exp(-3 t) of a flat potential, the time at which rms phi first exceeds 10 Delta phi_code and the
last finite time. Writes read_diag.json and fig_read_diag.png/.pdf.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def load_hst(fname):
    rows = []
    with open(fname) as fp:
        for line in fp:
            if line.startswith("#"):
                continue
            try:
                rows.append([float(v) for v in line.split()])
            except ValueError:
                continue
    return np.array(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    params = json.load(open(os.path.join(HERE, "..", "inputs", "deck_params.json")))
    dphi_code = params["dphi_planck"]/np.sqrt(8*np.pi)
    res = {}
    curves = {}
    for rd in args.runs:
        for cdir in sorted(glob.glob(os.path.join(rd, "*"))):
            h = glob.glob(os.path.join(cdir, "*.sf.hst"))
            if not h:
                continue
            name = os.path.basename(cdir)
            d = load_hst(h[0])
            t, rphi, rpi, pib = d[:, 0], d[:, 7], d[:, 8], d[:, 19]
            fin = np.isfinite(rphi) & np.isfinite(rpi) & (np.abs(rphi) < 1e3)
            pib_ref = pib[0]*np.exp(-3.0*t)
            rel = np.where(np.abs(pib_ref) > 0, pib/pib_ref - 1.0, np.nan)
            big = np.where(rphi > 10*dphi_code)[0]
            sign = np.where(np.sign(pib) != np.sign(pib[0]))[0]
            res[f"{os.path.basename(rd)}/{name}"] = dict(
                t_end=float(t[-1]), last_finite_t=float(t[fin][-1]) if fin.any() else None,
                t_rms_phi_gt_10dphi=float(t[big[0]]) if big.size else None,
                pib0=float(pib[0]), t_first_sign_change=float(t[sign[0]]) if sign.size else None,
                max_rel_dev_pib_t_lt_0p1=float(np.nanmax(np.abs(rel[t < 0.1]))) if (t < 0.1).any() else None,
                rms_phi_at_0p2=float(np.interp(0.2, t, rphi)), rms_phi_at_0p4=float(np.interp(0.4, t, rphi)))
            curves[name] = (t, rphi, pib, pib_ref)
    with open(os.path.join(args.out, "read_diag.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.9))
    for name, (t, rphi, pib, pref) in curves.items():
        ok = np.isfinite(rphi) & (rphi > 0)
        ax[0].semilogy(t[ok], rphi[ok]/dphi_code, lw=0.9, label=name)
        ax[1].plot(t, pib/abs(pib[0]), lw=0.9, label=name)
    tt = np.linspace(0, 1.0, 200)
    ax[1].plot(tt, -np.exp(-3*tt), "k:", lw=1.0, label=r"$-e^{-3t}$ (flat potential)")
    ax[0].set_xlabel(r"$t\,H_*$ ($\approx N-N_*$)")
    ax[0].set_ylabel(r"rms $\phi$ / $\Delta\phi_{\rm well}$")
    ax[0].set_ylim(1e-1, 1e8)
    ax[0].set_xlim(0, 1.0)
    ax[0].legend(fontsize=6)
    ax[1].set_xlabel(r"$t\,H_*$")
    ax[1].set_ylabel(r"lockstep $\Pi_b/|\Pi_b(0)|$")
    ax[1].set_xlim(0, 1.0)
    ax[1].set_ylim(-1.2, 1.2)
    ax[1].legend(fontsize=5.5, ncol=2)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"fig_read_diag.{ext}"), dpi=200)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
