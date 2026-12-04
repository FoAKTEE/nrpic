"""One-point statistics rung by rung on the box's mode set: cumulants, one loop, Edgeworth tails, and the tail of
Cbar_l(r0) for the all-order map by conditioned Monte Carlo.

  python run_pdf.py OUT --inin DIR --amps 1e-2,... [--nproc 16] [--nres 384] [--nfree 256]
"""
import argparse
import json
import os
from multiprocessing import Pool

import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, PchipInterpolator

import th2_lat as T
from run_inin import TAGS

HERE = os.path.dirname(os.path.abspath(__file__))
M1OP = os.path.normpath(os.path.join(HERE, "..", "..", "m1", "results", "onepatch_m1.json"))
RUNGS = ("R0", "R1f", "R2f", "R3")
_L = None
_NU = None


def _free(seed):
    """Unconditioned antithetic pair: moments of zeta and Cbar_l of the R3 map, and the shell power of zeta."""
    rng = np.random.default_rng(seed)
    lat = _L
    out = dict(mz=np.zeros(5), mc=np.zeros(5), pk=np.zeros(lat.nmax*2 + 1), trapped=0)
    cnt = np.bincount(np.rint(lat.q).astype(int).ravel(), minlength=lat.ng)[:lat.nmax*2 + 1]
    for zg in lat.draw2(rng):
        for sgn in (1.0, -1.0):
            z, nb = T.rung_map(sgn*zg, "R3")
            out["trapped"] += nb
            z = z - z.mean()
            zk = np.fft.fftn(z)
            c = np.fft.ifftn(zk*lat.W).real
            for k in range(1, 5):
                out["mz"][k] += np.mean(z**k)/4
                out["mc"][k] += np.mean(c**k)/4
            pw = (np.abs(zk)**2).ravel()/lat.ng**6
            out["pk"] += np.bincount(np.rint(lat.q).astype(int).ravel(), weights=pw, minlength=lat.ng)[:lat.nmax*2 + 1]/4
    out["cnt"] = cnt
    return out


def _cond(seed):
    """Conditioned pair of residual fields: X_R(nu) = Cbar_l[zeta_R](0) on the nu grid."""
    rng = np.random.default_rng(seed)
    lat = _L
    res = []
    for zg in lat.draw2(rng):
        cg0 = float((lat.wreal*zg).sum())
        x = np.zeros((len(RUNGS), _NU.size))
        tr = np.zeros(_NU.size, int)
        base = zg - cg0*lat.xi_zc/lat.sig_c2
        for j, nu in enumerate(_NU):
            zc = base + nu*lat.sig_c*lat.xi_zc/lat.sig_c2
            for i, r in enumerate(RUNGS):
                z, nb = T.rung_map(zc, r)
                x[i, j] = float((lat.wreal*z).sum())
                if r == "R3":
                    tr[j] = nb
        res.append((x, tr))
    return res


def inv_monotone(x, nu, c):
    """nu at which the increasing function x(nu) equals c (monotone cubic); 0 below the range, inf above."""
    xm = np.maximum.accumulate(x)
    keep = np.concatenate([[True], np.diff(xm) > 1e-13*(abs(xm[-1]) + 1e-300)])
    f = PchipInterpolator(xm[keep], nu[keep], extrapolate=False)
    out = f(c)
    out[c <= xm[0]] = 0.0
    out[c >= xm[keep][-1]] = np.inf
    return out


def cumulants(m):
    m1, m2, m3, m4 = m[1:5]
    k2 = m2 - m1*m1
    k3 = m3 - 3*m2*m1 + 2*m1**3
    k4 = m4 - 4*m3*m1 - 3*m2*m2 + 12*m2*m1*m1 - 6*m1**4
    return k2, k3, k4


def run_amp(pmax, out, inin, nproc, nres, nfree, ng=128, nmax=32):
    global _L, _NU
    tag = TAGS[pmax]
    d = np.load(os.path.join(inin, f"inin_{tag}.npz"))
    lat = T.Lattice(ng, nmax, np.log(d["ks"]), np.log(d["pk"]))
    _L = lat
    res = dict(pmax=pmax, tag=tag, ng=ng, nmax=nmax, r0=lat.r0, sig_z=lat.sig_z, sig_c=lat.sig_c,
               var_c_over_pmax=lat.sig_c2/pmax, var_z_over_pmax=lat.sig_z2/pmax)
    n3 = ng**3
    a2, a3 = T.A2, T.A3
    # ---- tree cumulants of the local map (exact lattice sums)
    A = lat.xi_zc
    k3c = 6*a2*float((lat.wreal*A*A).sum())
    D = np.fft.fftn(lat.wreal*A)
    k4c = 24*a3*float((lat.wreal*A**3).sum()) + 48*a2*a2*float((lat.p*np.abs(D)**2).sum())
    res["tree_local"] = dict(S3_z=6*a2, S4_z=48*a2*a2 + 24*a3, S3_c=k3c/lat.sig_c2**2, S4_c=k4c/lat.sig_c2**3)
    # ---- in-in shape dependence: S3 = (18/5) E_pp[W1 W2 W3 f]
    tri, nl = d["tri"], d["nlist"]
    pts = np.log(nl[tri])
    lin = LinearNDInterpolator(pts, d["f"])
    near = NearestNDInterpolator(pts, d["f"])
    linb = LinearNDInterpolator(pts, d["fbulk"])
    nearb = NearestNDInterpolator(pts, d["fbulk"])
    rng = np.random.default_rng(1234)
    idx = np.flatnonzero(lat.band.ravel())
    pr = lat.p.ravel()[idx]/lat.sig_z2
    ns = 150000
    i1, i2 = rng.choice(idx, ns, p=pr), rng.choice(idx, ns, p=pr)
    f1 = np.rint(np.fft.fftfreq(ng, 1.0/ng)).astype(int)
    v1 = np.stack(np.unravel_index(i1, lat.p.shape), 1)
    v2 = np.stack(np.unravel_index(i2, lat.p.shape), 1)
    n1v, n2v = f1[v1], f1[v2]
    n3v = -(n1v + n2v)
    q1, q2, q3 = [np.sqrt((x*x).sum(1).astype(float)) for x in (n1v, n2v, n3v)]
    ok = q3 > 0
    srt = np.sort(np.stack([q1[ok], q2[ok], q3[ok]], 1), axis=1)
    lp = np.log(srt)

    def interp(l_, n_):
        v = l_(lp)
        bad = ~np.isfinite(v)
        v[bad] = n_(lp[bad])
        return v
    fv, fbv = np.zeros(ns), np.zeros(ns)
    fv[ok], fbv[ok] = interp(lin, near), interp(linb, nearb)
    w1, w2, w3 = [4.0*T.spherical_jn(2, q*lat.r0) for q in (q1, q2, q3)]
    okf = ok.astype(float)
    r_c = lat.sig_z2**2/lat.sig_c2**2
    ein = dict(
        S3_z_inin=float(3.6*np.mean(fv*okf)), S3_z_local_check=float(3.6*(5/12)*np.mean(okf)),
        S3_c_inin=float(3.6*np.mean(fv*w1*w2*w3)*r_c), S3_c_local_check=float(3.6*(5/12)*np.mean(w1*w2*w3)*r_c),
        S3_c_inin_se=float(3.6*np.std(fv*w1*w2*w3)*r_c/np.sqrt(ns)),
        S3_z_bulk=float(3.6*np.mean(fbv*okf)), S3_c_bulk=float(3.6*np.mean(fbv*w1*w2*w3)*r_c),
        fnl_eff_z=float(np.mean(fv*okf)/np.mean(okf)), fnl_eff_c=float(np.mean(fv*w1*w2*w3)/np.mean(w1*w2*w3)))
    res["inin_weighted"] = ein
    s3c = ein["S3_c_inin"]/ein["S3_c_local_check"]*res["tree_local"]["S3_c"]     # exact local sum x shape ratio
    s3z = ein["S3_z_inin"]/ein["S3_z_local_check"]*res["tree_local"]["S3_z"]
    s4c, s4z = res["tree_local"]["S4_c"], res["tree_local"]["S4_z"]
    res["S3_c"], res["S3_z"], res["S4_c"], res["S4_z"] = s3c, s3z, s4c, s4z
    # ---- one loop of the map on the discrete modes
    pp = np.fft.fftn(lat.xi_zz**2).real/n3
    p22 = 2*a2*a2*pp
    p13 = 6*a3*lat.sig_z2*lat.p
    qi = np.rint(lat.q).astype(int).ravel()
    one = {}
    for n in (1, 2, 3, 4, 6, 8, 16, 32):
        sel = (lat.m == n*n).ravel()
        one[str(n)] = dict(p22_over_p=float(p22.ravel()[sel].mean()/lat.p.ravel()[sel].mean()),
                           p13_over_p=float(6*a3*lat.sig_z2))
    # P22 with the in-in kernel K = (3/5) f(k, q, |k - q|) for n = (n,0,0)
    f1g = f1
    for n in (1, 2, 4):
        qv = np.stack(np.unravel_index(idx, lat.p.shape), 1)
        nq = f1g[qv]
        nk = np.array([n, 0, 0])
        nr = nk[None, :] - nq
        qa = np.sqrt((nq*nq).sum(1).astype(float))
        qb = np.sqrt((nr*nr).sum(1).astype(float))
        inb = (qb > 0) & (qb <= nmax)
        lpp = np.log(np.sort(np.stack([np.full(inb.sum(), float(n)), qa[inb], qb[inb]], 1), axis=1))
        kv = lin(lpp)
        bad = ~np.isfinite(kv)
        kv[bad] = near(lpp[bad])
        pa = lat.p.ravel()[idx][inb]
        pb = np.exp(np.interp(np.log(qb[inb]/lat.n_p), np.log(d["ks"]), np.log(d["pk"])))/(4*np.pi*qb[inb]**3)
        pk0 = lat.p[n, 0, 0]
        one[str(n)]["p22_inin_kernel_over_p"] = float(2*np.sum((0.6*kv)**2*pa*pb)/pk0)
        one[str(n)]["p22_local_direct_over_p"] = float(2*np.sum(a2*a2*pa*pb)/pk0)
    sig_c2_1l = float(((lat.p + p22 + p13)*lat.W**2).sum())
    sig_z2_1l = float((lat.p + p22 + p13).sum() - p22.ravel()[0])
    res["one_loop"] = dict(shells=one, var_c_ratio=sig_c2_1l/lat.sig_c2, var_z_ratio=sig_z2_1l/lat.sig_z2)
    # ---- unconditioned Monte Carlo of the all-order map
    with Pool(nproc) as pool:
        fr = pool.map(_free, [10000 + i for i in range(nfree//2)])
    mz = np.mean([f["mz"] for f in fr], 0)
    mc = np.mean([f["mc"] for f in fr], 0)
    pk = np.mean([f["pk"] for f in fr], 0)
    cnt = fr[0]["cnt"]
    kz, kc = cumulants(mz), cumulants(mc)
    # per-pair scatter for errors
    s3s = np.array([cumulants(f["mc"])[1]/cumulants(f["mc"])[0]**2 for f in fr])
    plin = np.bincount(qi, weights=lat.p.ravel(), minlength=ng)[:pk.size]
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = pk/plin
    res["mc_free"] = dict(n_fields=4*len(fr), var_z_ratio=kz[0]/lat.sig_z2, var_c_ratio=kc[0]/lat.sig_c2,
                          S3_z=kz[1]/kz[0]**2, S4_z=kz[2]/kz[0]**3, S3_c=kc[1]/kc[0]**2, S4_c=kc[2]/kc[0]**3,
                          S3_c_se=float(s3s.std()/np.sqrt(len(fr))),
                          trapped=int(sum(f["trapped"] for f in fr)),
                          power_ratio={str(n): float(ratio[n]) for n in (1, 2, 3, 4, 6, 8, 16, 32)})
    # ---- conditioned Monte Carlo: tails of Cbar_l
    cmax = 1.05
    _NU = np.arange(0.0, cmax/lat.sig_c + 2.0, 0.5)
    with Pool(nproc) as pool:
        cr = pool.map(_cond, [20000 + i for i in range(nres//2)])
    xs = np.array([x for pair in cr for (x, tr) in pair])           # (nfield, nrung, nnu)
    trp = np.array([tr for pair in cr for (x, tr) in pair])
    cgrid = np.linspace(0.02, cmax, 207)
    tails = {}
    for i, r in enumerate(RUNGS):
        nus = np.array([inv_monotone(row, _NU, cgrid) for row in xs[:, i, :]])
        qv = T.qgauss(nus)
        tails[r] = qv.mean(0)
        tails[r + "_se"] = qv.std(0)/np.sqrt(qv.shape[0])
    mean_x, std_x = xs.mean(0), xs.std(0)
    nu_c = cgrid/lat.sig_c
    s3s_, s4s2 = s3c*lat.sig_c, s4c*lat.sig_c2
    tails["R1"] = T.edgeworth_tail(nu_c, s3s_)
    sig1 = np.sqrt(sig_c2_1l)
    tails["R2"] = T.edgeworth_tail(cgrid/sig1, s3s_, s4s2)
    tails["R2_tree_sigma"] = T.edgeworth_tail(nu_c, s3s_, s4s2)

    def fail(nm, fac=2.0):
        with np.errstate(invalid="ignore", divide="ignore"):
            rr = tails[nm]/tails["R3"]
        bad = ~((rr > 1/fac) & (rr < fac))
        bad &= nu_c > 1.0
        return float(nu_c[bad][0]) if bad.any() else None
    res["nu_fail_factor2"] = {k: fail(k) for k in ("R0", "R1", "R2", "R1f", "R2f")}
    res["nu_fail_10pc"] = {k: fail(k, 1.1) for k in ("R0", "R1", "R2", "R1f", "R2f")}
    neg = lambda nm: (float(nu_c[(tails[nm] <= 0) & (nu_c > 1)][0]) if ((tails[nm] <= 0) & (nu_c > 1)).any() else None)
    res["nu_negative"] = dict(R1=neg("R1"), R2=neg("R2"))
    res["nu_internal"] = dict(R1=float((6.0/abs(s3s_))**(1/3.0)),
                              R2=float(np.sqrt(abs(s3s_)*4.0/abs(s4s2 + 1e-300))) if s4s2 else None)
    res["tail_at_nu"] = {str(v): {k: float(np.interp(v, nu_c, tails[k])) for k in ("R0", "R1", "R2", "R1f", "R2f", "R3")}
                         for v in (3, 4, 5, 6, 7, 8, 9) if v <= nu_c[-1]}
    res["trapped_cells_by_nu"] = {str(float(n)): int(t) for n, t in zip(_NU, trp.sum(0)) if t > 0}
    # ---- zeta itself: R3 analytic, R4 from the M1 agent's one-patch reference
    xz = np.arange(1.0, 10.01, 0.25)
    mean3 = mz[1]*0 + (kz[0]*0)        # mean of the map: computed below from the Gaussian integral
    gh, gw = np.polynomial.hermite_e.hermegauss(40)
    gw = gw/np.sqrt(2*np.pi)
    okn = 1 - 0.5*lat.sig_z*gh > 0          # nodes beyond the pole (trapped patches) carry weight < 1e-20
    mean3 = float(np.sum(gw[okn]*(-2*np.log(1 - 0.5*lat.sig_z*gh[okn]))))
    zt = xz*lat.sig_z + mean3
    zeta = dict(x=xz, R0=T.qgauss(xz), R3=T.qgauss(2*(1 - np.exp(-zt/2))/lat.sig_z),
                R1=T.edgeworth_tail(xz, s3z*lat.sig_z),
                R2=T.edgeworth_tail(xz*lat.sig_z/np.sqrt(sig_z2_1l), s3z*lat.sig_z, s4z*lat.sig_z2))
    try:
        op = json.load(open(M1OP))[f"{tag}_n{nmax}"]
        zeta["R4_x"] = np.array([t["x"] for t in op["tail"]])
        zeta["R4"] = np.array([t["p"] for t in op["tail"]])
        zeta["R4_se"] = np.array([t["se"] for t in op["tail"]])
        res["m1_sigma_lattice_sum"] = op["sigma_lattice_sum"]
    except Exception as e:      # amplitudes the M1 agent has not run
        res["m1_note"] = repr(e)
    np.savez(os.path.join(out, f"pdf_{tag}.npz"), cgrid=cgrid, nu=nu_c, nu_grid=_NU, mean_x=mean_x, std_x=std_x,
             rungs=np.array(RUNGS), **{"tail_" + k: v for k, v in tails.items()}, **{"zeta_" + k: v for k, v in zeta.items()},
             power_ratio=ratio, plin=plin, cnt=cnt)
    json.dump(res, open(os.path.join(out, f"pdf_{tag}.json"), "w"), indent=1)
    print(tag, json.dumps({k: res[k] for k in ("sig_z", "sig_c", "var_c_over_pmax", "tree_local", "inin_weighted", "one_loop",
                                               "mc_free", "nu_fail_factor2", "nu_fail_10pc", "nu_negative", "nu_internal",
                                               "tail_at_nu")}, indent=None), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--inin", required=True)
    ap.add_argument("--amps", default="1e-2")
    ap.add_argument("--nproc", type=int, default=16)
    ap.add_argument("--nres", type=int, default=384)
    ap.add_argument("--nfree", type=int, default=256)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for s in a.amps.split(","):
        run_amp(float(s), a.out, a.inin, a.nproc, a.nres, a.nfree)
