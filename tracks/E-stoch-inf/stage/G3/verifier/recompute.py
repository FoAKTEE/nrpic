#!/usr/bin/env python3
"""Fresh verifier of G3 (Track E): inventory of the G3 boxes and zeta of every box with the verifier's own map.

    recompute.py OUT [--procs 5] [--spot 20] [--spot-big 500] [--only N]

1. Inventory: every member log under scratch/E-stoch-inf/*/*/athena.*.log whose command line runs the G3 deck
   (usr_prod.athinput, 128^3, noise_nmax2 = 1024); a member counts if its log ends on the time limit with exit 0 and
   its dump 00001 holds t = tlim. Pairing from each member's own command line (rng_seed, noise_mode_scale,
   noise_level, lapse_kdriver). Written to OUT/inventory.json.
2. Per seed (a task): the final dumps of its members (level 0 +/-, and level 2 +/- where they exist), read with
   vlib.read_fields; zeta = -1/2 ln(chi/<chi>) + DN(phi, v) - <.>, v = Pi/(-K/3), DN from vlib.DNTable (own RK4 in N
   on a Chebyshev grid), spot-checked against vlib.dn_dop853; R^NR = (chi - <chi>)/(2 <chi>) + (<H>/<Pi>)(phi - <phi>);
   one-point statistics of zeta and R; the state d phi, d Pi; the even part per pair (A5); cell-by-cell comparison
   with the track's saved zeta (float32) wherever a reading of the track holds it; level 2 against its level-0 twin.
   Written to OUT/seeds/s<seed>.json (and histograms in .npz).
"""
import argparse
import glob
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
BASE_SEED = 20262000
EDGES = np.linspace(-6.0, 6.0, 241)


def inventory():
    logs = sorted(glob.glob(f"{SCR}/E-*/*/athena.*.log"))
    mem = []
    for lg in logs:
        deck, over = vlib.member_cmd(lg)
        if deck is None or not deck.endswith("g2prod/inputs/usr_prod.athinput"):
            continue
        if over.get("mesh/nx1") != "128" or over.get("scalar_field/noise_nmax2") != "1024":
            continue
        d = os.path.dirname(lg)
        rec = dict(dir=d, log=lg, run=d.split("/")[-2], label=d.split("/")[-1],
                   seed=int(over.get("job/rng_seed", "-1")),
                   scale=float(over.get("scalar_field/noise_mode_scale", "1.0")),
                   level=int(over.get("scalar_field/noise_level", "0")),
                   kdriver=float(over.get("z4c/lapse_kdriver", "0")),
                   overrides=over, completed=vlib.log_completed(lg))
        dump = os.path.join(d, "usr.sf.00001.dump")
        rec["dump"] = dump if os.path.exists(dump) else None
        if rec["completed"] and rec["dump"]:
            deckp = parse_deck_file(os.path.join(d, "usr_prod.athinput"))
            tl = float(over.get("time/tlim", deckp["time"]["tlim"]))
            h = vlib.dump_header(dump)
            rec["dump_time"], rec["tlim"] = h["time"], tl
            rec["ok"] = abs(h["time"] - tl) < 1e-9 and h["nx"] == (128, 128, 128) and h["nmb"] == 1
        else:
            rec["ok"] = False
        mem.append(rec)
    return mem


def parse_deck_file(p):
    return vlib.parse_deck(open(p).read())


def deck_params(member):
    d = parse_deck_file(os.path.join(member["dir"], "usr_prod.athinput"))
    o = member["overrides"]
    g = lambda blk, key: float(o.get(f"{blk}/{key}", d[blk][key]))
    return dict(lam=g("scalar_field", "lambda"), vev=g("scalar_field", "vev"), phi0=g("problem", "phi0"),
                pi0=g("problem", "pi0"), tlim=g("time", "tlim"))


def track_zeta_index():
    """{member dir: path of the track's saved zeta}, from the per-box json of the track's readings."""
    idx = {}
    for js in glob.glob(f"{SCR}/E-*/*.json") + glob.glob(f"{SCR}/E-*/E-*/*.json"):
        base = os.path.basename(js)[:-5]
        npy = os.path.join(os.path.dirname(js), base + "_zeta.npy")
        if not os.path.exists(npy):
            continue
        try:
            j = json.load(open(js))
        except Exception:
            continue
        if isinstance(j, dict) and "run" in j:
            idx.setdefault(os.path.normpath(j["run"]), []).append(npy)
    return idx


def sigma_lin_of(member):
    """sqrt(sum over lattice vectors 0 < |n|^2 <= 1024 of |R_n|^2 / L^3) from the lockstep record of dump 00001; also
    the Gaussian prediction of the relative s.d. of the box variance, sqrt(2 sum P^2)/sum P."""
    d = np.loadtxt(os.path.join(member["dir"], "usr.sf.00001.modes"), comments="#")
    n2 = d[:, 0].astype(int)
    R2 = d[:, 1] ** 2 + d[:, 2] ** 2
    r = np.arange(-32, 33)
    X, Y, Z = np.meshgrid(r, r, r, indexing="ij")
    s = (X * X + Y * Y + Z * Z).ravel()
    cnt = np.bincount(s[(s > 0) & (s <= 1024)], minlength=1025)
    Pv = R2 / (2 * np.pi) ** 3
    tot = float((Pv * cnt[n2]).sum())
    return np.sqrt(tot), float(np.sqrt(2 * (Pv ** 2 * cnt[n2]).sum()) / tot)


def box(member, par, bgc, nspot, rng, tzidx):
    t0 = time.time()
    f = vlib.read_fields(member["dump"], ["phi", "Pi", "chi", "K", "alpha"])
    phi, Pi, chi, K, al = (f[k].ravel() for k in ("phi", "Pi", "chi", "K", "alpha"))
    Hc = -K / 3.0
    v = Pi / Hc
    pot = vlib.Potential(par["lam"], par["vev"])
    tab = vlib.DNTable(pot, bgc["phi_e"], phi, v)
    dn = tab(phi, v)
    z = -0.5 * np.log(chi / chi.mean()) + dn
    z -= z.mean()
    R = (chi - chi.mean()) / (2 * chi.mean()) + (Hc.mean() / Pi.mean()) * (phi - phi.mean())
    R -= R.mean()
    sl, cv_pred = sigma_lin_of(member)
    out = dict(label=member["label"], run=member["run"], seed=member["seed"], scale=member["scale"],
               level=member["level"], sigma_lin=sl, var_rel_sd_gauss=cv_pred,
               rms_alpha_minus_1=float(np.sqrt(np.mean((al - 1) ** 2))),
               rms_dK_over_K=float(np.std(K) / abs(K.mean())), n_v_nonpositive=int(np.sum(v <= 0)),
               table=dict(pa=tab.pa, pb=tab.pb, va=tab.va, vb=tab.vb, n=tab.n))
    # spot check of the table against DOP853 at random cells
    ii = rng.choice(phi.size, nspot, replace=False)
    dd = vlib.dn_dop853(pot, bgc["phi_e"], phi[ii], v[ii], tab.pref)
    diff = dn[ii] - dd
    diff -= np.median(diff)    # a constant offset cancels in zeta; what matters is the cell-to-cell part
    out["spot_n"] = int(nspot)
    out["spot_max_abs"] = float(np.max(np.abs(diff)))
    out["zeta"] = vlib.one_point(z, sl)
    out["R"] = vlib.one_point(R, sl)
    out["dphi"] = vlib.one_point(phi - phi.mean())
    out["dPi"] = vlib.one_point(Pi - Pi.mean())
    out["means"] = dict(phi=float(phi.mean()), Pi=float(Pi.mean()), K=float(K.mean()), chi=float(chi.mean()))
    out["corr_zeta_R"] = float(np.corrcoef(z, R)[0, 1])
    out["hist_zeta"] = np.histogram(z / np.sqrt(out["zeta"]["var"]), EDGES)[0].tolist()
    tz = [p for d in member.get("alt_dirs", [member["dir"]]) for p in tzidx.get(os.path.normpath(d), [])]
    if tz:
        zt = np.load(tz[0]).astype(float).ravel()
        dz = z - (zt - zt.mean())
        out["track_zeta"] = dict(path=tz[0], n_copies=len(tz), max_abs=float(np.max(np.abs(dz))),
                                 rms=float(np.sqrt(np.mean(dz * dz))))
    out["wall_s"] = time.time() - t0
    return out, z, R, phi, Pi


def pair_even(zp, zm):
    O = 0.5 * (zp - zm)
    E = 0.5 * (zp + zm)
    E = E - E.mean()
    q = O * O - np.mean(O * O)
    return float(np.sum(E * q) / np.sum(q * q)), float(np.sqrt(np.mean(O * O)))


def task(args):
    seed, members, bgc, nspot, out_dir, tzidx = args
    rng = np.random.default_rng(seed)
    res = dict(seed=seed, boxes={})
    fields = {}
    for key, m in sorted(members.items()):
        par = deck_params(m)
        o, z, R, phi, Pi = box(m, par, bgc, nspot[key], rng, tzidx)
        res["boxes"][key] = o
        fields[key] = (z, R)
    for lev in (0, 2):
        kp, km = f"L{lev}+", f"L{lev}-"
        if kp in fields and km in fields:
            az, oz = pair_even(fields[kp][0], fields[km][0])
            aR, oR = pair_even(fields[kp][1], fields[km][1])
            res[f"pair_L{lev}"] = dict(a_zeta=az, a_R=aR, rms_O_zeta=oz, rms_O_R=oR)
    for sgn in "+-":
        if f"L2{sgn}" in fields and f"L0{sgn}" in fields:
            d = fields[f"L2{sgn}"][0] - fields[f"L0{sgn}"][0]
            sl = res["boxes"][f"L0{sgn}"]["sigma_lin"]
            res[f"L2minusL0{sgn}"] = dict(rms_over_sigma_lin=float(np.sqrt(np.mean(d * d)) / sl),
                                          corr=float(np.corrcoef(fields[f"L2{sgn}"][0], fields[f"L0{sgn}"][0])[0, 1]))
    json.dump(res, open(os.path.join(out_dir, "seeds", f"s{seed}.json"), "w"), indent=1)
    return seed, {k: v["wall_s"] for k, v in res["boxes"].items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--procs", type=int, default=5)
    ap.add_argument("--spot", type=int, default=20)
    ap.add_argument("--spot-big", type=int, default=500)
    ap.add_argument("--only", type=int, default=0, help="process only the first N seeds (test)")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "seeds"), exist_ok=True)
    mem = inventory()
    ok = [m for m in mem if m["ok"] and m["kdriver"] == 0.0]
    groups = {}
    for m in ok:
        groups.setdefault((m["seed"], m["level"], m["scale"]), []).append(m)
    inv = dict(n_logs=len(mem), n_ok=len([m for m in mem if m["ok"]]),
               n_ok_kdriver=len([m for m in mem if m["ok"] and m["kdriver"] != 0.0]),
               duplicates={f"{k}": [x["dir"] for x in v] for k, v in groups.items() if len(v) > 1},
               members=[{k: m[k] for k in ("dir", "run", "label", "seed", "scale", "level", "kdriver", "completed",
                                           "ok")} for m in mem])
    # override sets other than seed and scale must be identical within a level
    sig = {}
    for m in ok:
        o = {k: v for k, v in m["overrides"].items()
             if k not in ("job/rng_seed", "scalar_field/noise_mode_scale")}
        sig.setdefault(m["level"], set()).add(json.dumps(o, sort_keys=True))
    inv["override_sets_per_level"] = {str(k): [json.loads(s) for s in v] for k, v in sig.items()}
    # deck file contents (the copy in each member directory) must be identical
    decks = {}
    for m in ok:
        decks.setdefault(open(os.path.join(m["dir"], "usr_prod.athinput")).read(), []).append(m["dir"])
    inv["n_distinct_deck_copies"] = len(decks)
    seeds = sorted({m["seed"] for m in ok})
    inv["seeds_level0"] = sorted({m["seed"] for m in ok if m["level"] == 0})
    inv["seeds_level2"] = sorted({m["seed"] for m in ok if m["level"] == 2})
    inv["complete_pairs_level0"] = [s for s in inv["seeds_level0"]
                                    if (s, 0, 1.0) in groups and (s, 0, -1.0) in groups]
    inv["complete_pairs_level2"] = [s for s in inv["seeds_level2"]
                                    if (s, 2, 1.0) in groups and (s, 2, -1.0) in groups]
    json.dump(inv, open(os.path.join(a.out, "inventory.json"), "w"), indent=1)
    print(f"logs {inv['n_logs']}, ok {inv['n_ok']} (kdriver {inv['n_ok_kdriver']}), pairs L0 "
          f"{len(inv['complete_pairs_level0'])}, L2 {len(inv['complete_pairs_level2'])}, duplicates "
          f"{len(inv['duplicates'])}, deck copies {inv['n_distinct_deck_copies']}", flush=True)
    # background (own) and the end surface
    m0 = groups[(BASE_SEED, 0, 1.0)][0]
    par = deck_params(m0)
    pot = vlib.Potential(par["lam"], par["vev"])
    bg = vlib.Background(pot, par["phi0"], par["pi0"])
    e = bg.at_N(15.0)
    f_ = bg.at_N(10.0)
    bgc = dict(phi_e=float(e["phi"]), N_e=15.0, t_e=float(e["t"]), phi_f=float(f_["phi"]), Pi_f=float(f_["Pi"]),
               H_f=float(f_["H"]), t_f=float(f_["t"]), tlim=par["tlim"])
    json.dump(bgc, open(os.path.join(a.out, "background.json"), "w"), indent=1)
    print("background", bgc, flush=True)
    tzidx = track_zeta_index()
    big = {BASE_SEED: "L0+", BASE_SEED + 1: "L0+", BASE_SEED + 77: "L0-", BASE_SEED + 120: "L0-"}
    tasks = []
    for s in seeds:
        mm = {}
        for lev in (0, 2):
            for sc, sg in ((1.0, "+"), (-1.0, "-")):
                g = groups.get((s, lev, sc))
                if g:   # duplicates have identical dumps (checksums, journal entry 4); the first is read
                    gs = sorted(g, key=lambda x: x["dir"])
                    mm[f"L{lev}{sg}"] = dict(gs[0], alt_dirs=[x["dir"] for x in gs])
        nspot = {k: (a.spot_big if big.get(s) == k else a.spot) for k in mm}
        tasks.append((s, mm, bgc, nspot, a.out, tzidx))
    if a.only:
        tasks = tasks[:a.only]
    t0 = time.time()
    with Pool(a.procs) as pool:
        for s, w in pool.imap_unordered(task, tasks):
            print(f"seed {s} done {w} at {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
