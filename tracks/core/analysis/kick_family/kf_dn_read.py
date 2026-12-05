#!/usr/bin/env python3
"""Reader of the delta-N measurement of the item kick-family: Track E's reader of
kick2/dn_pairs (origin/track/E-stoch-inf at 0069a815a,
tracks/E-stoch-inf/kick2/dn_pairs/scripts/dn_read.py), copied through git, with two changes:
the directory of Track E's modules (g3/, zeta/, repro/figs/figures/, python/) is taken from
the environment variable KF_E_TRK (a snapshot of that commit made with git archive), and
the fixed y range of figure panel (b) is dropped.  "on" is here the member whose runs are
in the directory given by --run (o<p|m><i>), "off" Track E's members without the option
(f<p|m><i>, linked there by kf_dn_run.py).  Track E's text follows.

Reader of kick2/dn_pairs (JOURNAL.md entry 1): delta-N statistics of the paired set, option on minus off.

    dn_read.py OUT --run <dir of the P32 run> [--seeds 0-7] [--procs 4] [--lead-json <zeta_tests.json>]

Per seed i the four members op<i>, om<i> (noise_kick_consistent on, s = +1, -1) and fp<i>, fm<i> (option absent),
per dump k = 0..4 (t = k tlim/4, N - N* = 0, 2.5, 5, 7.5, 10):
  R^NR  g3/read_seed.r_nr (the G3 linear extraction);
  zeta  -1/2 ln(chi/<chi>) + DN(phi, v) - <...>, v = Pi/H_cell, H_cell = -K/3, DN = map_rk4 of zeta/zeta_reader.py
        (4000 RK4 steps, phi_e of the lead's zeta_tests.json) through the G3 table (g3/zeta_table.table_map), as
        g3/read_pilot.py does; checked against the full map on EVERY cell (max |table - full| per member and dump);
  moments of zeta and R (variance, skewness, excess kurtosis), tail counts beyond +-2 and +-3 own sd;
  odd/even parts O = (X+ - X-)/2, E = (X+ + X-)/2 per option, and the local coefficient a = slope of E - <E> on
  O^2 - <O^2> (zeta_reader Z2, pairs_g3); first-order identity rms(O_on - O_off)/rms(O_off) for zeta, phi, chi;
  the change of the even part dE = E_on - E_off, its rms against rms(E_off), the part of it the local term
  Delta a (O^2 - <O^2>) explains.
Pair statistics: per option the mean over the two signs; paired difference on - off per seed; mean, sd and s.e.
over seeds. Health: the members' con.hst (read_pilot.health) and the option's log line in on members only.
Writes OUT/dn_pairs.json, OUT/seed_<i>.json, OUT/fig_dn_pairs.{png,pdf}.
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.environ["KF_E_TRK"]                                         # tracks/E-stoch-inf of the snapshot
sys.path.insert(0, os.path.join(TRK, "g3"))
sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
sys.path.insert(0, os.path.abspath(os.path.join(TRK, "..", "..", "python")))
import read_pilot as RP  # noqa: E402  (deck_value, lead_namespace, health)
import read_seed as RS  # noqa: E402  (r_nr, sigma_lin_of)
import zeta_table as ZT  # noqa: E402
import figlib as fl  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

TLIM = 10.437508874065651
DUMPS = "0,1,2,3,4"                  # P32: t = k tlim / 4; the last one is the G3 reading time N_f = N* + 10 (tlim)
LEAD = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261125-161456-8d3f43c/zeta_tests.json"
DECK = os.path.join(TRK, "g2prod", "inputs", "usr_prod.athinput")


def moments(x):
    c = x - x.mean()
    v = float(np.mean(c * c))
    return v, float(np.mean(c ** 3) / v ** 1.5), float(np.mean(c ** 4) / v ** 2 - 3.0)


def tails(x):
    c = x - x.mean()
    s = c.std()
    return {f"n{'p' if sg > 0 else 'm'}{nu:g}": int(np.sum(sg * c > nu * s)) for nu in (2.0, 3.0) for sg in (1, -1)}


def slope(e, o):
    q = o * o
    q = q - q.mean()
    e = e - e.mean()
    return float(np.sum(e * q) / np.sum(q * q))


def read_member(run, k, cfg):
    table_dumps = (max(cfg["dumps"]),)     # the G3 table at the reading time only
    path = os.path.join(run, f"usr.sf.{k:05d}.dump")
    R, h, N = RS.r_nr(path, 1)
    _, f = fl.ll.read_dump(path, ["phi", "Pi", "chi", "K"])
    H = -f["K"] / 3.0
    v = f["Pi"] / H
    phi = f["phi"].ravel()
    vv = v.ravel()
    ns = cfg["ns"]
    full = ns["map_rk4"](phi, vv)
    lnchi = -0.5 * np.log(f["chi"] / f["chi"].mean())
    zf = lnchi.ravel() + full
    zf = zf - zf.mean()
    sig_lin, _ = RS.sigma_lin_of(path[:-len(".dump")] + ".modes", N)
    rec = dict(t=float(h["time"]), N=int(N), R=R.ravel().copy(), zf=zf, phi=phi.copy(), chi=f["chi"].ravel().copy(),
               v_min=float(vv.min()), sigma_lin=sig_lin, table_dev=float("nan"), table_corr=float("nan"))
    if k in table_dumps:          # the G3 table (validated at N_f only; smoke test: it fails at N* + 2.5, JOURNAL entry 2)
        dnt, tinfo = ZT.table_map(ns["map_rk4"], phi, vv)
        z = lnchi.ravel() + dnt
        rec.update(z=z - z.mean(), table_dev=float(np.max(np.abs(dnt - full))), table_corr=tinfo["corr"])
    else:                         # the full map (map_rk4 on every cell) is the reading where the table is not used
        rec["z"] = zf
    return rec


def seed_job(job):
    i, run, cfg = job
    cfg = dict(cfg)
    cfg["ns"] = RP.lead_namespace(cfg["src"], cfg["lam"], cfg["vev"], cfg["phi_e"], 4000)
    names = {(o, s): f"{o}{s}{i:03d}" for o in "of" for s in "pm"}
    out = dict(seed=i, members={}, dumps=[])
    for (o, s), nm in names.items():
        d = os.path.join(run, nm)
        h = RP.health(d)
        log = open(os.path.join(d, "athena.log")).read()
        out["members"][nm] = dict(health=h, option_line=("noise_kick_consistent" in log))
    for k in cfg["dumps"]:
        M = {key: read_member(os.path.join(run, nm), k, cfg) for key, nm in names.items()}
        rec = dict(k=k, t=M[("o", "p")]["t"], sigma_lin=M[("o", "p")]["sigma_lin"], reading="table" if k == max(cfg["dumps"]) else "full",
                   table_dev_max=max(m["table_dev"] for m in M.values()),
                   v_min=min(m["v_min"] for m in M.values()), per_option={})
        P = {}
        for o in "of":
            p, m = M[(o, "p")], M[(o, "m")]
            st = {}
            for var in ("z", "R"):
                mp, mm = moments(p[var]), moments(m[var])
                st[var] = dict(var=0.5 * (mp[0] + mm[0]), skew=0.5 * (mp[1] + mm[1]), exkurt=0.5 * (mp[2] + mm[2]),
                               skew_p=mp[1], skew_m=mm[1])
                O, E = 0.5 * (p[var] - m[var]), 0.5 * (p[var] + m[var])
                st[var]["a"] = slope(E, O)
                st[var]["sd_O"] = float(O.std())
                st[var]["sd_E"] = float(E.std())
                P[(o, var)] = (O, E)
            tp, tm = tails(p["z"]), tails(m["z"])
            st["z"]["tails_p"], st["z"]["tails_m"] = tp, tm
            for var in ("phi", "chi", "zf"):
                P[(o, var)] = (0.5 * (p[var] - m[var]), 0.5 * (p[var] + m[var]))
            st["zf_a"] = slope(P[(o, "zf")][1], P[(o, "zf")][0])
            st["zf_skew"] = 0.5 * (moments(p["zf"])[1] + moments(m["zf"])[1])
            rec["per_option"][o] = st
        diff = {}
        for var in ("z", "R", "phi", "chi"):
            Oo, Eo = P[("o", var)]
            Of, Ef = P[("f", var)]
            dO = float(np.std(Oo - Of) / np.std(Of))
            dE = Eo - Ef
            row = dict(odd_rel=dO, dE_rms_over_E=float(np.std(dE) / np.std(Ef)))
            if var in ("z", "R"):
                da = slope(dE, Of)
                q = Of * Of - np.mean(Of * Of)
                resid = dE - dE.mean() - da * q
                row.update(da=da, local_frac=float(1.0 - np.var(resid) / np.var(dE)) if np.var(dE) > 0 else float("nan"))
            diff[var] = row
        so, sf = rec["per_option"]["o"], rec["per_option"]["f"]
        diff["zf"] = dict(da=so["zf_a"] - sf["zf_a"], dskew=so["zf_skew"] - sf["zf_skew"])    # full map, every dump
        for var in ("z", "R"):
            diff[var].update(dvar_rel=so[var]["var"] / sf[var]["var"] - 1.0, dskew=so[var]["skew"] - sf[var]["skew"],
                             dexkurt=so[var]["exkurt"] - sf[var]["exkurt"],
                             da_rel=(so[var]["a"] - sf[var]["a"]) / sf[var]["a"])
        dt = {key: (so["z"]["tails_p"][key] - sf["z"]["tails_p"][key], so["z"]["tails_m"][key] - sf["z"]["tails_m"][key])
              for key in so["z"]["tails_p"]}
        diff["z"]["dtail_counts"] = dt
        diff["z"]["dtail_max_abs"] = int(max(max(abs(a), abs(b)) for a, b in dt.values()))
        rec["diff"] = diff
        if k == max(cfg["dumps"]):                            # cell scatter for the figure (one seed suffices)
            Of = P[("f", "z")][0]
            dE = P[("o", "z")][1] - P[("f", "z")][1]
            sel = np.random.default_rng(i).choice(Of.size, 4000, replace=False)
            np.savez(os.path.join(cfg["out"], f"cells_seed{i}.npz"), O=Of[sel], dE=dE[sel],
                     Ef=P[("f", "z")][1][sel], OR=P[("f", "R")][0][sel], dER=(P[("o", "R")][1] - P[("f", "R")][1])[sel])
        out["dumps"].append(rec)
        print(f"seed {i} dump {k} t={rec['t']:.3f} a_z(off)={sf['z']['a']:.6e} da_z={diff['z']['da']:.3e} "
              f"a_R(off)={sf['R']['a']:.6e} da_R={diff['R']['da']:.3e} odd_rel={diff['z']['odd_rel']:.2e} "
              f"tabdev={rec['table_dev_max']:.1e} reading={rec['reading']}", flush=True)
    with open(os.path.join(cfg["out"], f"seed_{i}.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    return out


def agg(vals):
    x = np.asarray(vals, float)
    n = x.size
    sd = float(x.std(ddof=1)) if n > 1 else float("nan")
    return dict(mean=float(x.mean()), sd=sd, se=sd / np.sqrt(n) if n > 1 else float("nan"), n=n, values=x.tolist())


def summary(seeds):
    S = dict(n_seeds=len(seeds), seeds=[s["seed"] for s in seeds], dumps=[])
    for idx in range(len(seeds[0]["dumps"])):
        rows = [s["dumps"][idx] for s in seeds]
        D = dict(k=rows[0]["k"], t=rows[0]["t"], sigma_lin=agg([r["sigma_lin"] for r in rows]),
                 table_dev_max=max(r["table_dev_max"] for r in rows), reading=rows[0]["reading"])
        D["d_zf_da"] = agg([r["diff"]["zf"]["da"] for r in rows])
        D["d_zf_dskew"] = agg([r["diff"]["zf"]["dskew"] for r in rows])
        for o in "of":
            for var in ("z", "R"):
                for q in ("var", "skew", "exkurt", "a", "sd_O", "sd_E"):
                    D[f"{o}_{var}_{q}"] = agg([r["per_option"][o][var][q] for r in rows])
        for var in ("z", "R"):
            for q in ("da", "da_rel", "dskew", "dvar_rel", "dexkurt", "odd_rel", "dE_rms_over_E", "local_frac"):
                D[f"d_{var}_{q}"] = agg([r["diff"][var][q] for r in rows])
        for var in ("phi", "chi"):
            D[f"d_{var}_odd_rel"] = agg([r["diff"][var]["odd_rel"] for r in rows])
            D[f"d_{var}_dE_rms_over_E"] = agg([r["diff"][var]["dE_rms_over_E"] for r in rows])
        D["dtail_max_abs"] = max(r["diff"]["z"]["dtail_max_abs"] for r in rows)
        D["map_part_da"] = agg([r["diff"]["z"]["da"] + r["diff"]["R"]["da"] for r in rows])     # D3
        D["state_share_off"] = agg([r["per_option"]["f"]["R"]["a"] / (r["per_option"]["f"]["z"]["a"] + r["per_option"]["f"]["R"]["a"]) for r in rows])
        D["state_share_on"] = agg([r["per_option"]["o"]["R"]["a"] / (r["per_option"]["o"]["z"]["a"] + r["per_option"]["o"]["R"]["a"]) for r in rows])
        S["dumps"].append(D)
    return S


def figure(S, out, seeds, cells_dir=None):
    cells_dir = cells_dir or out
    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH * 1.25, 3.1))
    t = np.array([D["t"] for D in S["dumps"]])
    # (a) |Delta a| against the reading time: zeta (full map, conserved once the modes are frozen) and the state R
    for key, lab, c, mk in (("d_zf_da", r"$\Delta a_\zeta$ (full map)", fs.SERIES[0], "o"),
                            ("d_R_da", r"$\Delta a_{\mathcal{R}}$", fs.SERIES[1], "s")):
        tmin = 0.5 if key == "d_R_da" else 4.0    # zeta: the delta-N map is not valid at N* + 2.5 (JOURNAL entry 3)
        sel = [j for j, D in enumerate(S["dumps"]) if D["t"] > tmin]
        for j in sel:
            D = S["dumps"][j]
            v = np.array(D[key]["values"])
            ax[0].plot(np.full(v.size, t[j]) + (0.12 if key == "d_R_da" else -0.12), np.abs(v), mk, ms=2.5, color=c,
                       alpha=0.35, mfc=c if np.mean(v) > 0 else "none")
        m = np.array([S["dumps"][j][key]["mean"] for j in sel])
        ax[0].plot(t[sel], np.abs(m), "-", color=c, lw=1.2, label=lab + " (filled: $>0$)")
    ax[0].set_yscale("log")
    ax[0].set_xlabel(r"reading time $t \simeq N - N_*$")
    ax[0].set_ylabel(r"$|$on $-$ off$|$ of the local coefficient")
    ax[0].legend(fontsize=6.5, frameon=False)
    # (b) paired differences per seed at N_f (table map, the G3 reading), in units of a_zeta(off)
    Dl = S["dumps"][-1]
    az = Dl["f_z_a"]["mean"]
    x = np.arange(S["n_seeds"])
    for key, sgn, lab, c, mk in (("d_z_da", 1, r"$\Delta a_\zeta$", fs.SERIES[0], "o"),
                                 ("d_R_da", -1, r"$-\Delta a_{\mathcal{R}}$", fs.SERIES[1], "s"),
                                 ("map_part_da", 1, r"$\Delta(a_\zeta + a_{\mathcal{R}})$", fs.SERIES[3], "^")):
        y = sgn * np.array(Dl[key]["values"]) / az
        ax[1].plot(x + {"d_z_da": -0.15, "d_R_da": 0.0, "map_part_da": 0.15}[key], y * 1e4, mk, ms=4, color=c,
                   label=lab + r"$/a_\zeta$: " + f"{sgn * Dl[key]['mean'] / az * 1e4:.4f} $\\pm$ {Dl[key]['se'] / az * 1e4:.4f}")
    ax[1].axhline(0.0, **fs.THIN)
    ax[1].set_xlabel("seed index i (rng seed 20262000 + i)")
    ax[1].set_ylabel(r"on $-$ off at $N_f$ [$10^{-4}\,a_\zeta$]")
    ax[1].legend(fontsize=6, frameon=False)
    # (c) cells of the first seed: change of the even part of zeta against O^2
    c0 = np.load(os.path.join(cells_dir, f"cells_seed{seeds[0]}.npz"))
    q = c0["O"] ** 2 - np.mean(c0["O"] ** 2)
    ax[2].plot(q, c0["dE"] - c0["dE"].mean(), ".", ms=1.5, color=fs.SERIES[0], alpha=0.5, label=r"cells (4000 of $32^3$)")
    da = Dl["d_z_da"]["values"][0]
    qq = np.linspace(q.min(), q.max(), 2)
    ax[2].plot(qq, da * qq, **fs.REF_LINE, label=r"$\Delta a_\zeta\,(O^2 - \langle O^2\rangle)$")
    ax[2].set_xlabel(r"$O_\zeta^2 - \langle O_\zeta^2 \rangle$ (seed %d, $N_f$)" % seeds[0])
    ax[2].set_ylabel(r"$E_\zeta^{\rm on} - E_\zeta^{\rm off}$")
    ax[2].legend(fontsize=6.5, frameon=False)
    for a_, lab in zip(ax, "abc"):
        a_.set_title(f"({lab})", loc="left", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_dn_pairs"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--run", required=True)
    ap.add_argument("--seeds", default="0-7")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--lead-json", default=LEAD)
    ap.add_argument("--dumps", default=DUMPS, help="dump indices to read (comma list); the G3 table map at the largest")
    ap.add_argument("--figure-only", default=None, help="redraw the figure from <dir>/dn_pairs.json and its cells files")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.figure_only:
        S = json.load(open(os.path.join(a.figure_only, "dn_pairs.json")))
        figure(S, a.out, S["seeds"], cells_dir=a.figure_only)
        return
    lo, hi = (int(x) for x in a.seeds.split("-"))
    L = json.load(open(a.lead_json))
    deck = dict(lam=RP.deck_value(DECK, "scalar_field", "lambda"), vev=RP.deck_value(DECK, "scalar_field", "vev"))
    for key in deck:
        assert deck[key] == L["deck"][key], key
    cfg = dict(src=os.path.join(TRK, "zeta", "zeta_reader.py"), lam=deck["lam"], vev=deck["vev"], phi_e=L["phi_e"],
               out=a.out, dumps=[int(x) for x in a.dumps.split(",")])
    jobs = [(i, a.run, cfg) for i in range(lo, hi + 1)]
    with Pool(a.procs) as pool:
        seeds = pool.map(seed_job, jobs)
    S = summary(seeds)
    S["health"] = dict(finite=all(m["health"]["finite"] for s in seeds for m in s["members"].values()),
                       t_last_min=min(m["health"]["t_last"] for s in seeds for m in s["members"].values()),
                       max_Hp=max(m["health"]["max_Hp"] for s in seeds for m in s["members"].values()),
                       max_M=max(m["health"]["max_M"] for s in seeds for m in s["members"].values()),
                       option_line_on=all(s["members"][f"o{x}{s['seed']:03d}"]["option_line"] for s in seeds for x in "pm"),
                       option_line_off=any(s["members"][f"f{x}{s['seed']:03d}"]["option_line"] for s in seeds for x in "pm"))
    with open(os.path.join(a.out, "dn_pairs.json"), "w") as fp:
        json.dump(S, fp, indent=1)
    Dl = S["dumps"][-1]
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: v[kk] for kk in ("mean", "se")})
                      for k, v in Dl.items() if k.startswith(("d_", "map_part", "f_z_a", "f_R_a", "o_R_a", "o_z_a", "state"))
                      or k in ("t", "table_dev_max", "dtail_max_abs")}, indent=1))
    print(json.dumps(S["health"]))
    figure(S, a.out, [s["seed"] for s in seeds])


if __name__ == "__main__":
    main()
