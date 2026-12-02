"""Reading of the F8 32^3 feasibility runs (JOURNAL entry 3) against the one-patch references.

Usage: python3 read32.py RUN_DIR --out DIR
RUN_DIR holds W01/, L01/, W1/ (scripts/run32.sh). Writes read32.json and fig_read32.png/.pdf.
Per dump: x = phi/Dphi_code (exit at x = 0, wall at x = 1), its box mean, variance, skewness,
fractions x < 0 and x > 1, ln a = -ln<chi>/2, the box rms of (K - <K>)/<K> and of the dumped
constraint H; from <basename>.sf.con.hst the ratios |H|/[H], |M|/[M] (P1:735-745 magnitudes).
References: onepatch.linear_variances (free field, R1/R2) and onepatch.box_like (R1 and R2) with
the deck's mode set (nmax2 = 64), window (s = 5), sigma, potential and slice.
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

CASES = {"W01": dict(sigma=0.1, flat=False), "L01": dict(sigma=0.1, flat=True),
         "W1": dict(sigma=1.0, flat=False)}


def read_case(d, dphi_code):
    rows = []
    for f in sorted(glob.glob(os.path.join(d, "*.sf.*.dump"))):
        dmp = sf.read_dump(f)
        fl = dmp["fields"]
        x = fl["phi"]/dphi_code
        k = fl["K"]
        km = k.mean()
        xc = x - x.mean()
        rows.append(dict(t=dmp["time"], x_mean=float(x.mean()), x_var=float(x.var()),
                         x_skew=float((xc**3).mean()/x.var()**1.5) if x.var() > 0 else 0.0,
                         f_exit=float((x < 0).mean()), f_wall=float((x > 1).mean()),
                         f_wall13=float((x > 1.3).mean()), x_min=float(x.min()), x_max=float(x.max()),
                         ln_a=float(-0.5*np.log(fl["chi"].mean())), K_mean=float(km),
                         dK_rms=float(np.sqrt(((k - km)**2).mean())/abs(km)),
                         Hc_rms=float(np.sqrt((fl["H"]**2).mean())),
                         finite=bool(all(np.all(np.isfinite(fl[n])) for n in fl))))
    con = {}
    cf = glob.glob(os.path.join(d, "*.sf.con.hst"))
    if cf:
        c = sf.read_con_history(cf[0])
        con = dict(t=c["time"].tolist(), H_ratio=c["H_ratio"].tolist(), M_ratio=c["M_ratio"].tolist(),
                   finite=bool(np.all(np.isfinite(np.vstack([c[n] for n in ("H_ratio", "M_ratio")])))))
    return rows, con


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--patches", type=int, default=20000)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    params = json.load(open(os.path.join(HERE, "..", "inputs", "deck_params.json")))
    mu, beta, gamma, wedge = params["mu"], params["beta"], params["gamma"], params["wedge"]
    dphi_code = params["dphi_planck"]/np.sqrt(8*np.pi)
    nmax2 = params["nmax2"]
    res = dict(dphi_code=dphi_code, cases={}, refs={})
    data = {}
    for name, cfg in CASES.items():
        rows, con = read_case(os.path.join(args.run_dir, name), dphi_code)
        data[name] = (rows, con)
        res["cases"][name] = dict(dumps=rows, con=con)

    tt = np.array([r["t"] for r in data["W01"][0]])
    grid = np.linspace(0, 5.0, 2501)
    refs = {}
    for sig in (0.1, 1.0):
        v2, v1 = op.linear_variances(mu, nmax2, sig, 5.0, grid)
        refs[f"lin_s{sig:g}"] = dict(t=grid.tolist(), R2=v2.tolist(), R1=v1.tolist())
        for var in ("R1", "R2"):
            b = op.box_like(mu, nmax2, sig, 5.0, args.patches, beta=beta, gamma=gamma, wedge=wedge,
                            x0=params["x0"], n_end=5.0, dn=2e-3, seed=31, variant=var, chunk=5000,
                            n_out=[round(t, 3) for t in tt if t > 0])
            fr = {float(t): float((b["x"][t] < 0).mean()) for t in b["x"]}
            fr[0.0] = 0.0
            hist = {}
            for tsel in (0.5, 2.0, 5.0):
                key = min(b["x"], key=lambda q: abs(q - tsel))
                hist[str(tsel)] = np.histogram(np.clip(b["x"][key], -3, 2), bins=np.linspace(-3, 2, 51))[0].tolist()
            refs[f"well_s{sig:g}_{var}"] = dict(f_exit=fr, hist=hist)
    res["refs"] = refs

    # comparisons
    summ = {}
    rL = data["L01"][0]
    v2i = np.interp([r["t"] for r in rL], grid, refs["lin_s0.1"]["R2"])
    summ["L01_box_over_R2"] = [dict(t=r["t"], ratio=r["x_var"]/v) for r, v in zip(rL, v2i)]
    for name, sig in (("W01", 0.1), ("W1", 1.0)):
        out = []
        for r in data[name][0]:
            t = round(r["t"], 3)
            f1 = refs[f"well_s{sig:g}_R1"]["f_exit"]
            f2 = refs[f"well_s{sig:g}_R2"]["f_exit"]
            k1 = min(f1, key=lambda q: abs(q - t))
            out.append(dict(t=r["t"], box=r["f_exit"], R1=f1[k1], R2=f2[k1]))
        summ[f"{name}_f_exit"] = out
    for name in CASES:
        rows = data[name][0]
        summ[f"{name}_max_dK_rms"] = max(r["dK_rms"] for r in rows)
        summ[f"{name}_ln_a_minus_t_max"] = max(abs(r["ln_a"] - r["t"]) for r in rows)
        summ[f"{name}_K_mean_plus3_max"] = max(abs(r["K_mean"] + 3.0)/3.0 for r in rows)
        summ[f"{name}_all_finite"] = all(r["finite"] for r in rows) and data[name][1].get("finite", True)
        if data[name][1]:
            summ[f"{name}_H_ratio_max"] = float(np.max(data[name][1]["H_ratio"]))
            summ[f"{name}_M_ratio_max"] = float(np.max(data[name][1]["M_ratio"]))
    res["summary"] = summ
    with open(os.path.join(args.out, "read32.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(7.0, 5.4))
    a = ax[0, 0]
    a.plot([r["t"] for r in rL], [r["x_var"] for r in rL], "o", ms=3, label="box L01 (free field)")
    a.plot(grid, refs["lin_s0.1"]["R2"], "-", lw=0.9, label="R2 lattice reference")
    a.plot(grid, refs["lin_s0.1"]["R1"], "--", lw=0.9, label="R1 no gradients")
    a.set_xlabel(r"$N-N_*$")
    a.set_ylabel(r"Var $x$ over the box")
    a.set_title(r"free control, $\sigma=0.1$, $32^3$", fontsize=8)
    a.legend(fontsize=6)
    a = ax[0, 1]
    for name, sig, c in (("W01", 0.1, "C0"), ("W1", 1.0, "C1")):
        rows = data[name][0]
        a.plot([r["t"] for r in rows], [r["f_exit"] for r in rows], "o", ms=3, color=c, label=f"box {name}")
        for var, ls in (("R1", "-"), ("R2", ":")):
            f = refs[f"well_s{sig:g}_{var}"]["f_exit"]
            ks = sorted(f)
            a.plot(ks, [f[k] for k in ks], ls, color=c, lw=0.9, label=f"{var}, $\\sigma={sig:g}$")
    a.set_xlabel(r"$N-N_*$")
    a.set_ylabel(r"fraction of cells with $x<0$")
    a.set_title(r"well $\mu=1$: exits", fontsize=8)
    a.legend(fontsize=5.5, ncol=2)
    a = ax[1, 0]
    for name, c in (("W01", "C0"), ("L01", "C2"), ("W1", "C1")):
        rows = data[name][0]
        a.semilogy([r["t"] for r in rows], [max(r["dK_rms"], 1e-18) for r in rows], "o-", ms=2, color=c,
                   lw=0.7, label=rf"rms $\delta K/K$ {name}")
        con = data[name][1]
        if con:
            a.semilogy(con["t"], np.maximum(np.abs(con["H_ratio"]), 1e-18), ":", color=c, lw=0.8,
                       label=rf"$\langle|H|/[H]\rangle$ {name}")
    a.set_xlabel(r"$N-N_*$")
    a.set_ylabel("metric perturbation, constraint")
    a.legend(fontsize=5.5)
    a = ax[1, 1]
    edges = np.linspace(-3, 2, 51)
    cen = 0.5*(edges[1:] + edges[:-1])
    for tsel, c in ((0.5, "C0"), (2.0, "C3")):
        rows = data["W01"][0]
        i = int(np.argmin([abs(r["t"] - tsel) for r in rows]))
        dmp = sorted(glob.glob(os.path.join(args.run_dir, "W01", "*.sf.*.dump")))[i]
        x = sf.read_dump(dmp)["fields"]["phi"].ravel()/dphi_code
        h, _ = np.histogram(np.clip(x, -3, 2), bins=edges, density=True)
        a.step(cen, h, where="mid", color=c, lw=0.9, label=f"box W01, N={rows[i]['t']:.2f}")
        hr = np.array(refs["well_s0.1_R1"]["hist"][str(tsel)], float)
        hr = hr/(hr.sum()*(edges[1] - edges[0]))
        a.plot(cen, hr, "--", color=c, lw=0.8, label=f"R1 patches, N={tsel}")
    a.axvline(0, color="0.6", lw=0.5)
    a.axvline(1, color="0.6", lw=0.5)
    a.set_xlabel(r"$x=\phi/\Delta\phi_{\rm well}$ (clipped to $[-3,2]$)")
    a.set_ylabel("PDF over cells / patches")
    a.legend(fontsize=5.5)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"fig_read32.{ext}"), dpi=200)
    print(json.dumps(summ, indent=1, default=float))


if __name__ == "__main__":
    main()
