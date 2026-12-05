"""Runs B, C, D: conditioned (or screened) lattice members of M1 at P_max = 1e-2, the main peak of each located
and analysed with crit_lib (nothing of analysis/{peaks,compaction,threshold}.py).

    python run_members.py OUT --set th2            TH-2's own 86 members (seed, nu_t of its member file; its Lattice)
    python run_members.py OUT --set grid --n 384 --lo 5.0 --hi 9.5 [--bands 32,16]
    python run_members.py OUT --set screen --strata 5,6,7,8 [--per 32]     screened seeds (the code's own draws)

Per member and per map (rung R0: zeta = zeta_g; R3: zeta = -2 ln(1 - zeta_g/2); band: the Gaussian field with all
shells |n| <= 32 or truncated to |n| <= 16 before the map): crit_lib.study_map.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crit_lib as cl  # noqa: E402

PBH = os.path.normpath(os.path.join(HERE, "..", ".."))
REPO = os.path.normpath(os.path.join(PBH, "..", "..", "..", ".."))
R0 = 0.7225
N = 128
_G = {}


def _clean(o):
    out = {}
    for k, v in o.items():
        if isinstance(v, (np.floating, np.integer, np.bool_)):
            v = v.item()
        out[k] = v
    return out


def _maps(zc, bands, rungs, lowpass):
    res = {}
    for b in bands:
        zb = zc if b == 32 else lowpass(zc, b * b)
        for rung in rungs:
            if rung == "R0":
                z, nb = zb, 0
            else:
                z, nb = cl.fmap(zb)
            t0 = time.time()
            o, fld, (mm, s) = cl.study_map(z, R0, extra_mcut=(64, 256))
            o["trapped"] = nb
            o["t"] = time.time() - t0
            res[f"{rung}_b{b}"] = (_clean(o), fld, mm, s, z)
    return res


def _finish(rec, res, keep_prof, sphere):
    for key, (o, fld, mm, s, z) in res.items():
        rec[key] = o
        if sphere and key == "R3_b32":
            rg = o["rbar"] * np.arange(161) / 160
            zs = cl.sphere_profile(z - z.mean(), o["x"], rg, fld.h)
            ars, _ = cl.areal_from_samples(rg, zs)
            rec["sphere_A_rbar"] = float(ars[-1])
            p = cl.profile(mm, s, rg[1:])
            rec["sphere_max_dzbar"] = float(np.abs(zs[1:] - p["zbar"]).max())
        if keep_prof and key.endswith("b32"):
            r = o["rbar"] * np.arange(0, 385) / 240
            pf = cl.profile(mm, s, r)
            p8 = cl.profile(mm, s, r, mcut=64)
            rec["prof_" + key] = dict(r=r.tolist(), zbar=pf["zbar"].tolist(), cl=pf["cl"].tolist(),
                                      cl8=p8["cl"].tolist(), zbar8=p8["zbar"].tolist(), cbl=pf["cbl"].tolist())
    return rec


def w_th2(arg):
    i, seed, nu_t, bands, rungs, keep, sphere = arg
    lat = _G["lat"]
    rng = np.random.default_rng(seed)
    zg, _ = lat.draw2(rng)
    nu_own = lat.cmap(zg) / lat.sig_c
    s = float(nu_t - nu_own[0, 0, 0])
    zc = zg + s * lat.sig_c * lat.xi_zc / lat.sig_c2
    rec = dict(i=i, seed=int(seed), nu_t=float(nu_t), zg0=float(zc[0, 0, 0]),
               nu_max=float((nu_own + s * lat.kappa).max()))

    def lowpass(z, mcut):
        zk = np.fft.fftn(z)
        zk[lat.m > mcut] = 0.0
        return np.fft.ifftn(zk).real

    return _finish(rec, _maps(zc, bands, rungs, lowpass), keep, sphere)


def w_grid(arg):
    i, seed, nu_t, bands, rungs, keep, sphere = arg
    g = _G["gauss"]
    rng = np.random.default_rng(seed)
    zg = g.draw(rng)
    zc = g.condition(zg, nu_t)
    cmap = np.fft.ifftn(np.fft.fftn(zc) * g.w).real
    rec = dict(i=i, seed=int(seed), nu_t=float(nu_t), zg0=float(zc[0, 0, 0]), nu_max=float(cmap.max() / g.sig_c),
               nu_0=float(cmap[0, 0, 0] / g.sig_c))
    return _finish(rec, _maps(zc, bands, rungs, g.lowpass), keep, sphere)


def w_screen(arg):
    i, seed, stratum, s_full, bands, rungs, keep, sphere = arg
    g = _G["gauss"]
    S = _G["screen"]
    import weights as wt
    amp_a, amp_b = wt.draws_twin(int(seed), S["n"], os.path.join(REPO, "python"))
    c = (S["xr"] * amp_a + 1j * S["xi"] * amp_b) * cl.TWO_PI ** -1.5
    zg = np.fft.ifftn(wt._fill(c, S["n"], N)).real * N ** 3
    cmap = np.fft.ifftn(np.fft.fftn(zg) * g.w).real
    rec = dict(i=i, seed=int(seed), stratum=int(stratum), s_full_file=float(s_full),
               nu_max=float(cmap.max() / g.sig_c), sig_z_member=float(zg.std()))
    return _finish(rec, _maps(zg, bands, rungs, g.lowpass), keep, sphere)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--set", required=True, choices=["th2", "grid", "screen"])
    ap.add_argument("--n", type=int, default=384)
    ap.add_argument("--lo", type=float, default=5.0)
    ap.add_argument("--hi", type=float, default=9.5)
    ap.add_argument("--seed0", type=int, default=880000)
    ap.add_argument("--bands", default="32")
    ap.add_argument("--rungs", default="R0,R3")
    ap.add_argument("--nproc", type=int, default=16)
    ap.add_argument("--keep-prof", type=int, default=16)
    ap.add_argument("--sphere", type=int, default=8)
    ap.add_argument("--strata", default="5,6,7,8")
    ap.add_argument("--per", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--modes", default=os.path.join(PBH, "screen", "inputs", "m1_p1e-2_n128_Nf.modes"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    bands = [int(v) for v in a.bands.split(",")]
    rungs = a.rungs.split(",")
    rows = np.atleast_2d(np.loadtxt(a.modes))
    t0 = time.time()
    meta = dict(set=a.set, bands=bands, rungs=rungs, r0=R0, n=N)
    if a.set == "th2":
        sys.path.insert(0, os.path.join(PBH, "th2", "scripts"))
        import th2_lat as T
        d = np.load(os.path.join(PBH, "th2", "results", "inin_1e-2.npz"))
        lat = T.Lattice(N, 32, np.log(d["ks"]), np.log(d["pk"]))
        _G["lat"] = lat
        mem = json.load(open(os.path.join(PBH, "th2", "results", "beta_members_1e-2.json")))
        args = [(i, m["seed"], m["nu_t"], bands, rungs, i % max(1, len(mem) // max(a.keep_prof, 1)) == 0,
                 i < a.sphere) for i, m in enumerate(mem)]
        work = w_th2
        meta.update(sig_c=lat.sig_c, sig_z=lat.sig_z)
    else:
        g = cl.Gauss(N, rows[:, 0].astype(np.int64), rows[:, 1] ** 2 + rows[:, 2] ** 2, 1024, R0)
        _G["gauss"] = g
        meta.update(sig_c=g.sig_c, sig_z=g.sig_z)
        if a.set == "grid":
            nu = a.lo + (a.hi - a.lo) * (np.arange(a.n) + 0.5) / a.n
            args = [(i, a.seed0 + i, float(nu[i]), bands, rungs, i % max(1, a.n // max(a.keep_prof, 1)) == 0,
                     i < a.sphere) for i in range(a.n)]
            work = w_grid
        else:
            sys.path.insert(0, os.path.join(PBH, "analysis"))
            import make_shift as ms
            nvec, n2 = ms.mode_set(1024)
            pos = {int(v): k for k, v in enumerate(rows[:, 0].astype(np.int64))}
            idx = np.array([pos[int(v)] for v in n2])
            _G["screen"] = dict(n=nvec, xr=-rows[idx, 1], xi=-rows[idx, 2])        # sign -1: zeta = -R (M1 entry 16)
            st = json.load(open(os.path.join(PBH, "screen", "results", "strata_m1_p1e-2_full.json")))
            want = [int(v) for v in a.strata.split(",")]
            args = []
            for row in st["strata"]:
                if row["stratum"] not in want:
                    continue
                seeds = row["seeds"][:a.per]
                sf = row.get("s_full", [np.nan] * len(seeds))
                for k, sd in enumerate(seeds):
                    args.append((len(args), sd, row["stratum"], sf[k] if k < len(sf) else np.nan, bands, rungs,
                                 False, False))
            work = w_screen
            meta["strata_keys"] = sorted(st["strata"][0].keys())
    if a.limit:
        args = args[:a.limit]
    print(f"{len(args)} members, set {a.set}, bands {bands}, rungs {rungs}, sigma_c {meta['sig_c']:.6f}", flush=True)
    with Pool(a.nproc) as pool:
        mem = []
        for k, rec in enumerate(pool.imap_unordered(work, args, chunksize=1)):
            mem.append(rec)
            if (k + 1) % 32 == 0:
                print(f"  {k + 1} members, {time.time() - t0:.0f} s", flush=True)
    mem.sort(key=lambda r: r["i"])
    meta["wall_s"] = time.time() - t0
    json.dump(dict(meta=meta, members=mem), open(os.path.join(a.out, f"members_{a.set}.json"), "w"))
    # a short table on the log
    for key in [f"{r}_b{b}" for b in bands for r in rungs]:
        x = np.array([m[key]["X"] for m in mem])
        ab = np.array([m[key]["A_rbar"] for m in mem])
        ash = np.array([m[key]["A_rsh"] for m in mem])
        cv = np.array([m[key]["conv"] for m in mem])
        print(f"{key}: X {x.min():.3f}..{x.max():.3f}; A_rbar mean {ab.mean():.4f} sd {ab.std():.4f}; A_rsh mean "
              f"{ash.mean():.4f} sd {ash.std():.4f}; A_rbar >= 0.4: {(ab >= 0.4).sum()} of {len(mem)}; "
              f"not converged {int((~cv).sum())}; mean time {np.mean([m[key]['t'] for m in mem]):.1f} s", flush=True)
    print(f"wall {meta['wall_s']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
