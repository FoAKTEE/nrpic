#!/usr/bin/env python3
"""g3 (Track E, lead batch 66): the paired mesh set of decision 0065 item 4(b), read against g3/JOURNAL.md entry 24
(P24-1 to P24-4). Per member: var(zeta) over its own lockstep lattice sum at N_f, zeta by the fresh verifier's map
(stage/G3/verifier/vlib.py DNTable, the reader of run E-20261201-233212-8685893, unchanged); E(seed, mesh) = pair mean
of the two signs minus 1. Meshes: 128^3 (baseline b00k of E-20261126-002413-65295f3, m00k of E-20261126-200833-f2f4622),
160^3 (seed 0: G3-R E-20261126-041110-0a78c93 r_p1/r_m1; seeds 1-3: q0152 E-20261202-132526-884d9fe), 192^3 (q0153
E-20261202-133728-43736bf seeds 0-1; q0154 seeds 2-3 when given with --q0154 RUNDIR).

    mesh_read.py OUT [--q0154 RUNDIR]
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VER = os.path.join(HERE, "..", "stage", "G3", "verifier")
sys.path.insert(0, VER)
import vlib  # noqa: E402
import recompute as rc  # noqa: E402
import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from resolution_amp import lattice_sum  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
STEM = "usr.sf.00001"


def members(q0154=None):
    m = {}
    for k in range(4):
        m[(128, k)] = (f"{SCR}/E-20261126-002413-65295f3/b00{k}", f"{SCR}/E-20261126-200833-f2f4622/m00{k}")
    m[(160, 0)] = (f"{SCR}/E-20261126-041110-0a78c93/r_p1", f"{SCR}/E-20261126-041110-0a78c93/r_m1")
    for k in (1, 2, 3):
        m[(160, k)] = (f"{SCR}/E-20261202-132526-884d9fe/x160_p{k}", f"{SCR}/E-20261202-132526-884d9fe/x160_m{k}")
    for k in (0, 1):
        m[(192, k)] = (f"{SCR}/E-20261202-133728-43736bf/x192_p{k}", f"{SCR}/E-20261202-133728-43736bf/x192_m{k}")
    if q0154:
        for k in (2, 3):
            m[(192, k)] = (f"{q0154}/x192_p{k}", f"{q0154}/x192_m{k}")
    return m


def read_member(d, bgc):
    deck, over = vlib.member_cmd(next(os.path.join(d, f) for f in os.listdir(d)
                                      if f.startswith("athena.2") and f.endswith(".log")))
    par = rc.deck_params(dict(dir=d, overrides=over))
    pot = vlib.Potential(par["lam"], par["vev"])
    if bgc.get("phi_e") is None:
        bg = vlib.Background(pot, par["phi0"], par["pi0"])
        bgc["phi_e"] = float(bg.at_N(15.0)["phi"])
    hdr = vlib.dump_header(f"{d}/{STEM}.dump")
    assert abs(hdr["time"] - par["tlim"]) < 1e-9, (d, hdr["time"])
    f = vlib.read_fields(f"{d}/{STEM}.dump", ["phi", "Pi", "chi", "K"], hdr)
    phi, Pi, chi, K = (f[k].ravel() for k in ("phi", "Pi", "chi", "K"))
    v = Pi / (-K / 3.0)
    tab = vlib.DNTable(pot, bgc["phi_e"], phi, v)
    z = -0.5 * np.log(chi / chi.mean()) + tab(phi, v)
    z -= z.mean()
    sl2 = lattice_sum(f"{d}/{STEM}.modes")
    st = vlib.one_point(z)
    return dict(dir=d, var=float(st["var"]), sl2=sl2, ratio=float(st["var"] / sl2), skew=float(st["skew"]),
                seed=int(over["job/rng_seed"]), scale=float(over.get("scalar_field/noise_mode_scale", "1.0")),
                nx=hdr["nx"])


def order_p(e128, e160, e192):
    """p of E(N) = E0 + C N^-p from three meshes (bisection on the ratio of the two changes)."""
    r = (e128 - e160) / (e160 - e192)

    def g(p):
        return (128.0 ** -p - 160.0 ** -p) / (160.0 ** -p - 192.0 ** -p) - r
    lo, hi = 0.05, 30.0
    if g(lo) * g(hi) > 0:
        return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(lo) * g(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--q0154", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    bgc = {}
    res = dict(members={}, E={})
    for (N, k), (dp, dm) in sorted(members(a.q0154).items()):
        vp, vm = read_member(dp, bgc), read_member(dm, bgc)
        assert vp["seed"] == vm["seed"] == 20262000 + k, (vp["seed"], vm["seed"], k)
        assert vp["scale"] == 1.0 and vm["scale"] == -1.0, (vp["scale"], vm["scale"])
        assert vp["nx"][0] == N
        E = 0.5 * (vp["ratio"] + vm["ratio"]) - 1.0
        res["members"][f"{N}_{k}"] = [vp, vm]
        res["E"][f"{N}_{k}"] = E
        print(N, k, E, vp["ratio"], vm["ratio"], flush=True)
    E = res["E"]
    seeds = sorted({int(s.split("_")[1]) for s in E})
    res["dE_128_160"] = {k: E[f"160_{k}"] - E[f"128_{k}"] for k in seeds if f"160_{k}" in E}
    res["dE_160_192"] = {k: E[f"192_{k}"] - E[f"160_{k}"] for k in seeds if f"192_{k}" in E}
    res["p_seed"] = {k: order_p(E[f"128_{k}"], E[f"160_{k}"], E[f"192_{k}"]) for k in seeds if f"192_{k}" in E}
    s192 = [k for k in seeds if f"192_{k}" in E]
    m = {N: float(np.mean([E[f"{N}_{k}"] for k in s192])) for N in (128, 160, 192)}
    res["pairmean_over_seeds_with_192"] = dict(seeds=s192, E=m)
    p = order_p(m[128], m[160], m[192])
    res["p_pairmean"] = p
    if p is not None:
        # E(N) = E0 + C N^-p; E0 from the two finest
        C = (m[160] - m[192]) / (160.0 ** -p - 192.0 ** -p)
        E0 = m[192] - C * 192.0 ** -p
        res["extrap"] = dict(E0=E0, mesh_part_128=m[128] - E0)
    # P24 verdicts
    v = {}
    d1 = [res["dE_128_160"][k] for k in (1, 2, 3)]
    v["P24-1"] = dict(values=d1, holds=all(-7.2e-4 <= x <= -3.9e-4 for x in d1))
    e192_0 = E.get("192_0")
    v["P24-2"] = dict(E192_seed0=e192_0, sign_same=(res["dE_160_192"].get(0, 0) * res["dE_128_160"][0] > 0),
                      smaller=abs(res["dE_160_192"].get(0, 0)) < abs(res["dE_128_160"][0]),
                      holds=(e192_0 is not None and 1.70e-3 <= e192_0 <= 2.10e-3
                             and res["dE_160_192"][0] * res["dE_128_160"][0] > 0))
    v["P24-3"] = dict(p=p, seeds=s192, complete=(len(s192) == 4),
                      holds_on_available=(p is not None and 1.5 <= p <= 7.0))
    res["verdicts"] = v
    json.dump(res, open(os.path.join(a.out, "mesh_read.json"), "w"), indent=1, default=float)
    figstyle.use_style()
    P = figstyle.PAL
    fig, ax = plt.subplots(1, 1, figsize=(4.0, 3.0))
    fig.subplots_adjust(left=0.2, right=0.97, bottom=0.17, top=0.93)
    cols = [P["blue"], P["red"], P["green"], P["orange"]]
    for k in seeds:
        Ns = [N for N in (128, 160, 192) if f"{N}_{k}" in E]
        ax.plot([1e4 / N ** 2 for N in Ns], [1e3 * E[f"{N}_{k}"] for N in Ns], "o-", color=cols[k], label=f"seed {k}")
    ax.plot([1e4 / N ** 2 for N in (128, 160, 192)], [1e3 * m[N] for N in (128, 160, 192)], "k--", lw=1.0,
            label=f"mean of seeds {s192}")
    ax.set_xlabel(r"$10^4/N^2$")
    ax.set_ylabel(r"$10^3\,E$ (pair mean, var/lattice sum $-1$)")
    ax.legend(frameon=False, fontsize=8)
    figstyle.save(fig, os.path.join(a.out, "fig_mesh_read"))
    print(json.dumps({k: res[k] for k in ("dE_128_160", "dE_160_192", "p_seed", "pairmean_over_seeds_with_192",
                                          "p_pairmean", "verdicts")}, default=float, indent=1))
    print("extrap", res.get("extrap"))


if __name__ == "__main__":
    main()
