"""Reading of the F8 tilted-well run T01 (JOURNAL entry 5) against the tilted box-like reference.

Usage: python3 read_tilt.py RUN_DIR --out DIR [--patches N]
RUN_DIR/T01 holds the dumps (phi, Pi, chi, K, H every 0.25) and records. Per dump: fraction of cells
with x = phi/Dphi_code < 0, box variance of x, rms (K - <K>)/<K>; from the records: lockstep Pi_b
(f8.sf.hst column 20), <|H|/[H]> and <|M|/[M]> (f8.sf.con.hst). Reference: onepatch.box_like with the
deck's tilt, mode set, window, sigma, potential and slice (R1 and R2), started on the attractor
p0 = -v. Writes read_tilt.json and fig_read_tilt.png/.pdf.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WT = os.path.abspath(os.path.join(HERE, "../../../../.."))
sys.path.insert(0, os.path.join(WT, "python"))
from nrpic import scalar_field as sf  # noqa: E402
import onepatch as op  # noqa: E402
from read_diag import load_hst  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--patches", type=int, default=20000)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    pr = json.load(open(os.path.join(HERE, "..", "inputs", "tilt", "deck_params.json")))
    mu, beta, gamma, wedge, tilt = pr["mu"], pr["beta"], pr["gamma"], pr["wedge"], pr["tilt"]
    dphi_planck = pr["dphi_planck"]
    dphi_code = dphi_planck/np.sqrt(8*np.pi)
    v = tilt/dphi_planck
    cdir = os.path.join(args.run_dir, "T01")
    rows = []
    for f in sorted(glob.glob(os.path.join(cdir, "*.sf.*.dump"))):
        d = sf.read_dump(f)
        fl = d["fields"]
        x = fl["phi"]/dphi_code
        k = fl["K"]
        km = k.mean()
        rows.append(dict(t=d["time"], f_exit=float((x < 0).mean()), x_var=float(x.var()),
                         x_mean=float(x.mean()), dK_rms=float(np.sqrt(((k - km)**2).mean())/abs(km)),
                         finite=bool(np.all(np.isfinite(x)))))
    h = load_hst(glob.glob(os.path.join(cdir, "*.sf.hst"))[0])
    c = sf.read_con_history(glob.glob(os.path.join(cdir, "*.sf.con.hst"))[0])
    tt = [round(r["t"], 3) for r in rows if r["t"] > 0]
    refs = {}
    for var in ("R1", "R2"):
        b = op.box_like(mu, pr["nmax2"], 0.1, 5.0, args.patches, beta=beta, gamma=gamma, wedge=wedge,
                        x0=pr["x0"], p0=-v, n_end=5.0, dn=2e-3, seed=41, variant=var, chunk=5000,
                        n_out=tt, tilt=tilt)
        refs[var] = {float(t): float((b["x"][t] < 0).mean()) for t in b["x"]}
        refs[var][0.0] = 0.0
    comp = []
    for r in rows:
        k1 = min(refs["R1"], key=lambda q: abs(q - r["t"]))
        comp.append(dict(t=r["t"], box=r["f_exit"], R1=refs["R1"][k1], R2=refs["R2"][k1]))
    res = dict(rows=rows, compare=comp, v=v,
               pib=dict(t=h[:, 0].tolist(), pib=h[:, 19].tolist()),
               con=dict(t=c["time"].tolist(), H_ratio=c["H_ratio"].tolist(), M_ratio=c["M_ratio"].tolist()),
               max_dK_rms=max(r["dK_rms"] for r in rows), max_H_ratio=float(np.nanmax(c["H_ratio"])),
               max_M_ratio=float(np.nanmax(c["M_ratio"])), all_finite=all(r["finite"] for r in rows),
               t_end=float(h[-1, 0]))
    with open(os.path.join(args.out, "read_tilt.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5))
    a = ax[0]
    a.plot([r["t"] for r in rows], [r["f_exit"] for r in rows], "o", ms=3, label="box T01")
    for var, ls in (("R1", "-"), ("R2", ":")):
        ks = sorted(refs[var])
        a.plot(ks, [refs[var][k] for k in ks], ls, lw=0.9, label=f"{var} patches")
    a.set_xlabel(r"$N-N_*$")
    a.set_ylabel(r"fraction with $x<0$")
    a.legend(fontsize=6)
    a = ax[1]
    a.plot(h[:, 0], h[:, 19]/abs(h[0, 19]), lw=0.9, label=r"lockstep $\Pi_b$")
    a.axhline(-1, color="0.5", ls=":", lw=0.8)
    a.set_xlabel(r"$t\,H_*$")
    a.set_ylabel(r"$\Pi_b/|\Pi_b(0)|$")
    a.set_yscale("symlog", linthresh=1.0)
    a.legend(fontsize=6)
    a = ax[2]
    a.semilogy([r["t"] for r in rows], [max(r["dK_rms"], 1e-18) for r in rows], "o-", ms=2, lw=0.7,
               label=r"rms $\delta K/K$")
    a.semilogy(c["time"], np.maximum(np.abs(c["H_ratio"]), 1e-18), ":", lw=0.8, label=r"$\langle|H|/[H]\rangle$")
    a.semilogy(c["time"], np.maximum(np.abs(c["M_ratio"]), 1e-18), "--", lw=0.8, label=r"$\langle|M|/[M]\rangle$")
    a.set_xlabel(r"$t\,H_*$")
    a.legend(fontsize=6)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"fig_read_tilt.{ext}"), dpi=200)
    print(json.dumps({k: res[k] for k in ("compare", "max_dK_rms", "max_H_ratio", "max_M_ratio",
                                          "all_finite", "t_end")}, indent=1, default=float))


if __name__ == "__main__":
    main()
