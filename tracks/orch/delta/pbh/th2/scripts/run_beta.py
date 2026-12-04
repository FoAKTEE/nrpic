"""Abundance rung by rung through the analysis modules: conditioned Gaussian lattice members (tail strata in
nu = Cbar_l,G(x_0; r0)/sigma, mixture weight), the map of the rung, peaks, averaged criterion, estimator (2.8).

  python run_beta.py OUT --inin DIR --amp 1e-2 [--per 16] [--nproc 16]
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "analysis")))
import abundance as ab      # noqa: E402
import allocation as al     # noqa: E402
import compaction as cp     # noqa: E402
import peaks as pk          # noqa: E402
import threshold as th      # noqa: E402
import weights as wt        # noqa: E402

import th2_lat as T         # noqa: E402
from run_inin import TAGS   # noqa: E402

RUNGS = ("R0", "R1f", "R2f", "R3")
BOX = 2.0*np.pi
_L = None
_DENS = None
_RAD = None


def _member(arg):
    seed, nu_t, stratum = arg
    lat = _L
    rng = np.random.default_rng(seed)
    zg, _ = lat.draw2(rng)
    nu_own = lat.cmap(zg)/lat.sig_c
    nu, s = wt.conditioned_member(nu_own, lat.kappa, nu_t)
    zc = zg + s*lat.sig_c*lat.xi_zc/lat.sig_c2
    w = wt.mixture_weight(nu, _DENS)
    out = dict(seed=seed, nu_t=float(nu_t), stratum=int(stratum), w=float(w), nu_max=float(nu.max()),
               zg0=float(zc[0, 0, 0]))
    for r in RUNGS:
        z, nb = T.rung_map(zc, r)
        z = z - z.mean()
        spec = cp.Spectrum(z, BOX)
        fp = pk.find_peaks(spec, radii=_RAD, min_value=0.45, do_polish=True)
        y = y1 = 0.0
        ncoll = n2 = 0
        best = None
        for p in fp["peaks"]:
            c = th.classify(p, k_star=lat.n_p, criterion="averaged")
            if c["collapse"]:
                ncoll += 1
                y += c["mass_ratio"]
                if c["type"] == 2:
                    n2 += 1
                else:
                    y1 += c["mass_ratio"]
            if best is None or p["cbl"] > best["cbl"]:
                best = p
        out[r] = dict(y=y, y_type1=y1, ncoll=ncoll, ntype2=n2, npeaks=len(fp["peaks"]), nedge=len(fp["edge"]),
                      trapped=nb,
                      cbl=float(best["cbl"]) if best else np.nan, cbar_nl=float(best["cbar_nl"]) if best else np.nan,
                      r_m=float(best["r_m"]) if best else np.nan, cl_max=float(best["cl_max"]) if best else np.nan,
                      zbar_rm=float(best["zbar_rm"]) if best else np.nan)
    return out


def main():
    global _L, _DENS, _RAD
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--inin", required=True)
    ap.add_argument("--amp", required=True)
    ap.add_argument("--per", type=int, default=12)
    ap.add_argument("--nproc", type=int, default=16)
    ap.add_argument("--lo", type=float, default=0.58)
    ap.add_argument("--hi", type=float, default=0.93)
    ap.add_argument("--ng", type=int, default=128)
    ap.add_argument("--nmax", type=int, default=32)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pmax = float(a.amp)
    tag = TAGS[pmax]
    d = np.load(os.path.join(a.inin, f"inin_{tag}.npz"))
    lat = T.Lattice(a.ng, a.nmax, np.log(d["ks"]), np.log(d["pk"]))
    lo = np.floor(a.lo/lat.sig_c*4)/4
    hi = np.ceil(a.hi/lat.sig_c*4)/4
    strata = al.TailStrata(lo, hi, 0.25)
    counts = np.full(strata.k, a.per)
    counts[-1] = max(2, a.per//4)
    dens = al.TailDensity(strata, counts)
    rng = np.random.default_rng(int(round(pmax*1e6)))
    st, nt = dens.allocate(rng)
    _L, _DENS = lat, dens
    _RAD = lat.r0*1.1**np.arange(-5, 6)
    args = [(777000 + i, nt[i], st[i]) for i in range(st.size)]
    with Pool(a.nproc) as pool:
        mem = pool.map(_member, args, chunksize=1)
    n_h = ab.n_hubble(BOX**3, lat.n_p)
    w = np.array([m["w"] for m in mem])
    res = dict(pmax=pmax, tag=tag, sig_c=lat.sig_c, sig_z=lat.sig_z, r0=lat.r0, n_members=len(mem), n_hubble=n_h,
               strata_lo=float(lo), strata_hi=float(hi), per=a.per,
               sum_rule=dict(mean_w=float(w.mean()), se=float(w.std()/np.sqrt(w.size))),
               w_max=float(w.max()), w_bound=float(a.ng**3/dens.c.min()))
    for r in RUNGS:
        y = np.array([m[r]["y"] for m in mem])
        y1 = np.array([m[r]["y_type1"] for m in mem])
        hit = y > 0
        e = ab.estimate(w, y, st, n_h=n_h)
        e1 = ab.estimate(w, y1, st, n_h=n_h)
        row = dict(beta=float(e["beta"]), se=float(e["se"]), n_eff=float(e["n_eff"]), n_events=int(e["n_events"]),
                   beta_type1=float(e1["beta"]), n_type2=int(sum(m[r]["ntype2"] for m in mem)),
                   n_edge=int(sum(m[r]["nedge"] for m in mem)), trapped=int(sum(m[r]["trapped"] for m in mem)),
                   events_by_stratum=[int(x) for x in e["events_s"]])
        if hit.any() and (~hit).any():
            f = ab.fit_probit(nt, hit)
            row.update(nu_c=f["nu_c"], w_c=f["w_c"], beta_patch=f["beta_patch"],
                       nu_c_se=float(np.sqrt(abs(f["cov_nuc_lnwc"][0, 0]))))
            row["log10_beta_patch"] = float(al.log_ndtr(-f["nu_c"]/np.sqrt(1 + f["w_c"]**2))/np.log(10))
            bs = ab.bootstrap_log10(w, y, st, n_h=n_h, nboot=1000)
            row["log10_beta_boot"] = [float(x) for x in bs["quantiles"]]
            # threshold in the peak's own Cbar_l (non-linear zeta) and mean mass
            cb = np.array([m[r]["cbl"] for m in mem])
            ok = np.isfinite(cb)
            if hit[ok].any() and (~hit[ok]).any():
                fc = ab.fit_probit(cb[ok], hit[ok])
                row.update(cbl_c=fc["nu_c"], cbl_w=fc["w_c"])
            row["mean_mass_ratio"] = float(y[hit].mean())
            row["r_m_kp_mean"] = float(np.nanmean([m[r]["r_m"] for m, h_ in zip(mem, hit) if h_])*lat.n_p)
        res[r] = row
        print(tag, r, json.dumps({k: v for k, v in row.items() if k != "events_by_stratum"}), flush=True)
    res["lowest_strata_events"] = {r: res[r]["events_by_stratum"][:2] for r in RUNGS}
    json.dump(res, open(os.path.join(a.out, f"beta_{tag}.json"), "w"), indent=1)
    json.dump(mem, open(os.path.join(a.out, f"beta_members_{tag}.json"), "w"))


if __name__ == "__main__":
    main()
