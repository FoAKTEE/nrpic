#!/usr/bin/env python3
"""Fresh verifier of G3: the box variance over its own lattice sum against amplitude (128^3, s = 1, 1/2, 1/4) and mesh
(160^3, s = 1, 1/2) for seed 20262000, with the verifier's reader and map (journal entry 4, V-P11, V-P12).

    resolution_amp.py OUT
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
import recompute as rc  # noqa: E402
import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
RUNS = {128: (f"{SCR}/E-20261126-030044-6933f21", "c", "usr.sf.00020"),
        160: (f"{SCR}/E-20261126-041110-0a78c93", "r", "usr.sf.00001")}
TAGS = {1.0: ("p1", "m1"), 0.5: ("ph", "mh"), 0.25: ("pq", "mq")}


def lattice_sum(modes_path, nmax2=1024):
    d = np.loadtxt(modes_path, comments="#")
    n2 = d[:, 0].astype(int)
    R2 = d[:, 1] ** 2 + d[:, 2] ** 2
    r = np.arange(-32, 33)
    X, Y, Z = np.meshgrid(r, r, r, indexing="ij")
    s = (X * X + Y * Y + Z * Z).ravel()
    cnt = np.bincount(s[(s > 0) & (s <= nmax2)], minlength=nmax2 + 1)
    return float((R2 * cnt[n2]).sum() / (2 * np.pi) ** 3)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {}
    bgc = None
    for N, (run, pre, stem) in RUNS.items():
        for s, (tp, tm) in TAGS.items():
            if N == 160 and s == 0.25:
                continue
            vals = []
            for tag in (tp, tm):
                d = f"{run}/{pre}_{tag}"
                deck, over = vlib.member_cmd(next(os.path.join(d, f) for f in os.listdir(d)
                                                  if f.startswith("athena.2") and f.endswith(".log")))
                m = dict(dir=d, overrides=over)
                par = rc.deck_params(m)
                if bgc is None:
                    pot = vlib.Potential(par["lam"], par["vev"])
                    bg = vlib.Background(pot, par["phi0"], par["pi0"])
                    bgc = dict(phi_e=float(bg.at_N(15.0)["phi"]))
                hdr = vlib.dump_header(f"{d}/{stem}.dump")
                assert abs(hdr["time"] - par["tlim"]) < 1e-9, (d, hdr["time"])
                f = vlib.read_fields(f"{d}/{stem}.dump", ["phi", "Pi", "chi", "K"], hdr)
                phi, Pi, chi, K = (f[k].ravel() for k in ("phi", "Pi", "chi", "K"))
                v = Pi / (-K / 3.0)
                pot = vlib.Potential(par["lam"], par["vev"])
                tab = vlib.DNTable(pot, bgc["phi_e"], phi, v)
                z = -0.5 * np.log(chi / chi.mean()) + tab(phi, v)
                z -= z.mean()
                ii = np.random.default_rng(1).choice(phi.size, 20, replace=False)
                dd = tab(phi[ii], v[ii]) - vlib.dn_dop853(pot, bgc["phi_e"], phi[ii], v[ii], tab.pref)
                sl2 = lattice_sum(f"{d}/{stem}.modes")
                st = vlib.one_point(z)
                vals.append(dict(tag=tag, var=st["var"], sl2=sl2, ratio=st["var"] / sl2, skew=st["skew"],
                                 spot=float(np.max(np.abs(dd - np.median(dd)))),
                                 scale=float(over.get("scalar_field/noise_mode_scale", "1.0")),
                                 seed=int(over["job/rng_seed"]), nx=hdr["nx"]))
                print(N, s, vals[-1], flush=True)
            res[f"{N}_{s:g}"] = dict(members=vals, E=0.5 * (vals[0]["ratio"] + vals[1]["ratio"]) - 1,
                                     skew_pair=0.5 * (vals[0]["skew"] + vals[1]["skew"]))
    res["dE_amp_1_minus_quarter"] = res["128_1"]["E"] - res["128_0.25"]["E"]
    res["dE_amp_1_minus_half"] = res["128_1"]["E"] - res["128_0.5"]["E"]
    res["dE_mesh_160_minus_128_s1"] = res["160_1"]["E"] - res["128_1"]["E"]
    res["dE_mesh_160_minus_128_s0.5"] = res["160_0.5"]["E"] - res["128_0.5"]["E"]
    json.dump(res, open(os.path.join(out, "resolution_amp.json"), "w"), indent=1)
    figstyle.use_style()
    P = figstyle.PAL
    fig, ax = plt.subplots(1, 1, figsize=(4.0, 3.0))
    fig.subplots_adjust(left=0.2, right=0.97, bottom=0.17, top=0.93)
    for N, c in ((128, P["red"]), (160, P["blue"])):
        ss = [s for s in (1.0, 0.5, 0.25) if f"{N}_{s:g}" in res]
        ax.plot([s * s for s in ss], [1e3 * res[f"{N}_{s:g}"]["E"] for s in ss], "o-", color=c, label=f"${N}^3$")
    ax.set_xlabel(r"$s^2$ (noise amplitude squared)")
    ax.set_ylabel(r"$10^3\,[\sigma^2_\zeta/\sigma^2_{\rm lin}-1]$, seed 0")
    ax.legend()
    figstyle.save(fig, os.path.join(out, "fig_resolution_amp"))
    for k in ("dE_amp_1_minus_quarter", "dE_amp_1_minus_half", "dE_mesh_160_minus_128_s1", "dE_mesh_160_minus_128_s0.5"):
        print(k, res[k])


if __name__ == "__main__":
    main()
