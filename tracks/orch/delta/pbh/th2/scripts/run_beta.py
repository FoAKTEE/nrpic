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
MINV = 0.55
_L = None
_DENS = None
_RAD = None


class FastCbl:
    """Cbar_l(x, r) of a compaction.Spectrum restricted to the modes |n_i| <= ncut (the rest of the non-linear
    field's spectrum is negligible for LOCATING the maximum; every number that enters a criterion is then
    computed by the analysis module with the full spectrum at the located point)."""

    def __init__(self, spec, ncut=40):
        n = spec.n
        i1 = np.flatnonzero(np.abs(spec._n1) <= ncut)
        i3 = np.flatnonzero(spec._n3 <= ncut)
        self.n = n
        self.n1 = spec._n1[i1].astype(float)
        self.n3 = spec._n3[i3].astype(float)
        self.zk = spec.zk[np.ix_(i1, i1, i3)]*spec._wz[i3][None, None, :]/n**3
        self.k = spec.kmag[np.ix_(i1, i1, i3)]
        self.k[self.k == 0] = 1e-30

    def __call__(self, c, r):
        e0 = np.exp(2j*np.pi*self.n1*c[0]/self.n)
        e1 = np.exp(2j*np.pi*self.n1*c[1]/self.n)
        e2 = np.exp(2j*np.pi*self.n3*c[2]/self.n)
        y = self.k*r
        j2 = np.where(y > 1e-3, (3.0/y**3 - 1.0/y)*np.sin(y) - 3.0*np.cos(y)/y**2, y*y/15.0)
        return float(4.0*np.einsum("ijk,i,j,k->", (self.zk*j2), e0, e1, e2).real)


def quick_polish(spec, cand, maxiter=400):
    """peaks.polish on the mode-restricted sum (the module's polish costs 20 to 40 s per candidate on a 128^3
    map). Same simplex and stopping rule as peaks.polish. Tested against it: journal entry 4."""
    from scipy import optimize
    fc = FastCbl(spec)
    x0 = np.concatenate([cand["x"], [np.log(cand["r_m"])]])
    simplex = np.vstack([x0] + [x0 + d for d in np.diag([0.2, 0.2, 0.2, 0.02])])
    res = optimize.minimize(lambda p: -fc(p[:3], np.exp(p[3])), x0, method="Nelder-Mead",
                            options=dict(initial_simplex=simplex, xatol=1e-5, fatol=1e-12, maxiter=maxiter))
    cand["x"] = res.x[:3]
    cand["r_m"] = float(np.exp(res.x[3]))
    cand["value_fit"] = float(-res.fun)
    return cand


def _polish_test(arg):
    """One conditioned member: quick polish against the module's polish (R3 map)."""
    seed, nu_t = arg
    import copy
    import time
    lat = _L
    rng = np.random.default_rng(seed)
    zg, _ = lat.draw2(rng)
    zc = lat.condition(zg, nu_t)
    z, _ = T.rung_map(zc, "R3")
    spec = cp.Spectrum(z - z.mean(), BOX)
    t0 = time.time()
    fp = pk.find_peaks(spec, radii=_RAD, min_value=MINV, do_polish=False, do_characterise=False)
    out = []
    for c in fp["peaks"]:
        t1 = time.time()
        a = quick_polish(spec, copy.deepcopy(c))
        t2 = time.time()
        a = pk.characterise(spec, a)
        t3 = time.time()
        b = pk.characterise(spec, pk.polish(spec, copy.deepcopy(c)))
        t4 = time.time()
        out.append(dict(cbl=(a["cbl"], b["cbl"]), cbar_nl=(a["cbar_nl"], b["cbar_nl"]), r_m=(a["r_m"], b["r_m"]),
                        t_find=t1 - t0, t_quick=t2 - t1, t_char=t3 - t2, t_full=t4 - t3))
    return out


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
        fp = pk.find_peaks(spec, radii=_RAD, min_value=MINV, do_polish=False, do_characterise=False)
        fp["peaks"] = [pk.characterise(spec, quick_polish(spec, c)) for c in fp["peaks"]]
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
    ap.add_argument("--polish-test", action="store_true")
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
    _RAD = lat.r0*1.1**np.arange(-4, 6)
    if a.polish_test:
        with Pool(a.nproc) as pool:
            pt = pool.map(_polish_test, [(555000 + i, v) for i, v in enumerate(np.linspace(lo, hi, 16))])
        rows = [r for x in pt for r in x]
        d1 = max(abs(r["cbar_nl"][0] - r["cbar_nl"][1]) for r in rows)
        d2 = max(abs(r["cbl"][0] - r["cbl"][1]) for r in rows)
        d3 = max(abs(r["r_m"][0]/r["r_m"][1] - 1) for r in rows)
        out = dict(n=len(rows), max_d_cbar_nl=d1, max_d_cbl=d2, max_d_rm_rel=d3,
                   t_find=float(np.mean([r["t_find"] for r in rows])), t_quick=float(np.mean([r["t_quick"] for r in rows])), t_char=float(np.mean([r["t_char"] for r in rows])),
                   t_full=float(np.mean([r["t_full"] for r in rows])))
        print("polish test", json.dumps(out), flush=True)
        json.dump(dict(summary=out, rows=rows), open(os.path.join(a.out, f"polish_test_{tag}.json"), "w"), indent=1)
        return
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
