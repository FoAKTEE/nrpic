"""Run E: the compaction of the same lattice peaks under three constructions (JOURNAL entry 6).

    python run_weightings.py OUT --C <directory of run C> [--limit N] [--nproc 16]

R (reader): angular mean of zeta, closed form. G (geometric): area-weighted shell mean of the Ricci scalar of
e^{2 zeta} delta, areal radius from the proper area. S (separate): plain shell mean of the Ricci scalar, areal
radius from the angular mean of zeta. Primed: the box mean of the curvature removed under the construction's
own weight. Each on the full field and on the field low-passed to |n| <= 8. Centre, rbar, r_sh: run C's.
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
R0 = 0.7225
N = 128
NFINE, RFAC = 160, 1.6
_G = {}


def derivs(z):
    """Spectral Laplacian and |grad|^2 of a periodic map (box 2 pi)."""
    n = z.shape[0]
    zk = np.fft.rfftn(z)
    k1 = np.rint(np.fft.fftfreq(n, 1.0 / n))
    k3 = np.arange(n // 2 + 1, dtype=float)
    ks = [k1[:, None, None], k1[None, :, None], k3[None, None, :]]
    lap = np.fft.irfftn(-(ks[0] ** 2 + ks[1] ** 2 + ks[2] ** 2) * zk, s=z.shape)
    g2 = np.zeros_like(z)
    for k in ks:
        kk = np.where(np.abs(k) == n // 2, 0.0, k)          # no first derivative of the Nyquist mode
        g2 += np.fft.irfftn(1j * kk * zk, s=z.shape) ** 2
    return lap, g2


def shell_mean(f, c, r):
    """Angular mean of the map f on spheres of radii r about the centre c (index units)."""
    fld = cl.Field(f)
    mm, s = fld.shell_sums(c)
    q = np.sqrt(mm.astype(float))
    out = np.empty(r.size)
    for i in range(0, r.size, 64):
        out[i:i + 64] = cl.kj0(r[i:i + 64, None] * q[None, :]) @ s
    return out, (mm, s)


def cum_d3(f, r3):
    """int_0^r f d(R^3), trapezoid."""
    return np.concatenate([[0.0], np.cumsum(0.5 * (f[1:] + f[:-1]) * np.diff(r3))])


def constructions(z, c, rbar, rmarks):
    """All constructions of one map about one centre. rmarks: dict name -> radius where values are recorded."""
    z = z - z.mean()
    lap, g2 = derivs(z)
    e2 = np.exp(2.0 * z)
    ric = -(4.0 * lap + 2.0 * g2) / e2
    nall = int(round(NFINE * RFAC))
    r = rbar * np.arange(nall + 1) / NFINE
    fz = cl.Field(z)
    mm, s = fz.shell_sums(c)
    p = cl.profile(mm, s, r)
    zb, u = p["zbar"], p["u"]
    e2b, _ = shell_mean(e2, c, r)
    lapb, _ = shell_mean(lap, c, r)
    g2b, _ = shell_mean(g2, c, r)
    ricb, _ = shell_mean(ric, c, r)
    # box means and the identities
    m_g2 = float(g2.mean())
    m_coord = float(ric.mean())
    m_area = float(-2.0 * m_g2 / e2.mean())
    ez = np.exp(z)
    o = dict(m_g2=m_g2, m_ric=m_coord, id0=float(m_coord / (g2 / e2).mean()),
             id3=float((ez ** 3 * ric).mean() / (ez * g2).mean()), m_e2=float(e2.mean()), sig_z=float(z.std()))
    rr = r * np.exp(zb)                                   # reader's (and S's) areal radius
    ra = r * np.sqrt(e2b)                                 # G's areal radius
    with np.errstate(invalid="ignore", divide="ignore"):
        c_r = (2.0 / 3.0) * (1.0 - (1.0 + u) ** 2)
        # reader through the same quadrature (test): R of the angular mean
        dzb = u / np.where(r > 0, r, 1.0)
        ric_zb = -np.exp(-2.0 * zb) * (4.0 * lapb + 2.0 * dzb ** 2)   # <lap zeta>_shell = lap of the angular mean
        c_r2 = cum_d3(ric_zb, rr ** 3) / (9.0 * rr)
        ric_a = -(4.0 * lapb + 2.0 * g2b) / e2b
        c_g = cum_d3(ric_a, ra ** 3) / (9.0 * ra)
        c_gp = cum_d3(ric_a - m_area, ra ** 3) / (9.0 * ra)
        c_s = cum_d3(ricb, rr ** 3) / (9.0 * rr)
        c_sp = cum_d3(ricb - m_coord, rr ** 3) / (9.0 * rr)
        cs = dict(R=(c_r, rr), R2=(c_r2, rr), G=(c_g, ra), Gp=(c_gp, ra), S=(c_s, rr), Sp=(c_sp, rr))
        av = {}
        for k, (cx, rx) in cs.items():
            cx[0] = 0.0
            a = cum_d3(cx, rx ** 3) / rx ** 3
            a[0] = 0.0
            av[k] = a
    dsh = g2b - dzb ** 2                                  # angular variance of the gradient on the shell
    for nm, rm in rmarks.items():
        for k, (cx, _) in cs.items():
            o[f"C{k}_{nm}"] = float(np.interp(rm, r, cx))
            o[f"A{k}_{nm}"] = float(np.interp(rm, r, av[k]))
        o[f"D_{nm}"] = float(np.interp(rm, r, dsh))
    i0 = int(round(0.3 * NFINE))
    for k in ("R", "G", "Gp", "S", "Sp"):
        cx = cs[k][0]
        j = i0 + int(np.argmax(cx[i0:]))
        o[f"rown_{k}"], o[f"Cown_{k}"], o[f"Aown_{k}"] = float(r[j] / rbar), float(cx[j]), float(av[k][j])
    o["dRA_min"] = float(np.diff(ra).min() / (r[1] - r[0]))    # G's type II: areal radius not monotone
    return o


def work(arg):
    i, seed, nu_t, per = arg
    g = _G["gauss"]
    rng = np.random.default_rng(seed)
    zc = g.condition(g.draw(rng), nu_t)
    rec = dict(i=i, seed=int(seed), nu_t=float(nu_t), zg0=float(zc[0, 0, 0]))
    for rung in ("R0", "R3"):
        z = zc if rung == "R0" else cl.fmap(zc)[0]
        c = np.array(per[rung]["x"], float)
        rbar = per[rung]["rbar"]
        rec[rung] = constructions(z, c, rbar, dict(rbar=rbar, rsh=per[rung]["rsh"]))
        z8 = g.lowpass(z - z.mean(), 64)
        rec[rung + "_8"] = constructions(z8, c, rbar, dict(rbar=rbar, rsh=per[rung]["rsh_m64"]))
        rec[rung]["X"] = per[rung]["X"]
        rec[rung]["chk"] = max(abs(rec[rung]["AR_rsh"] - per[rung]["A_rsh"]),
                               abs(rec[rung]["AR_rbar"] - per[rung]["A_rbar"]))
        rec[rung + "_8"]["chk"] = max(abs(rec[rung + "_8"]["AR_rsh"] - per[rung]["A_rsh_m64"]),
                                      abs(rec[rung + "_8"]["AR_rbar"] - per[rung]["A_rbar_m64"]))
    return rec


def binned(nu, y, edges):
    return [float(np.mean(y[(nu >= lo) & (nu < hi)])) for lo, hi in zip(edges[:-1], edges[1:])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--C", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--nproc", type=int, default=16)
    ap.add_argument("--modes", default=os.path.join(PBH, "screen", "inputs", "m1_p1e-2_n128_Nf.modes"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = np.atleast_2d(np.loadtxt(a.modes))
    g = cl.Gauss(N, rows[:, 0].astype(np.int64), rows[:, 1] ** 2 + rows[:, 2] ** 2, 1024, R0)
    _G["gauss"] = g
    memc = json.load(open(os.path.join(a.C, "members_grid.json")))["members"]
    keep = ("x", "rbar", "rsh", "rsh_m64", "X", "A_rsh", "A_rbar", "A_rsh_m64", "A_rbar_m64")
    args = [(m["i"], m["seed"], m["nu_t"], {r: {k: m[f"{r}_b32"][k] for k in keep} for r in ("R0", "R3")})
            for m in memc]
    if a.limit:
        args = args[::max(1, len(args) // a.limit)][:a.limit]
    t0 = time.time()
    print(f"{len(args)} members; sigma_c {g.sig_c:.6f}", flush=True)
    with Pool(a.nproc) as pool:
        mem = []
        for k, rec in enumerate(pool.imap_unordered(work, args, chunksize=1)):
            mem.append(rec)
            if (k + 1) % 64 == 0:
                print(f"  {k + 1} members, {time.time() - t0:.0f} s", flush=True)
    mem.sort(key=lambda r: r["i"])
    # the same member as run C?
    zg0 = {m["i"]: m["zg0"] for m in memc}
    print(f"max |zg0 - run C| = {max(abs(m['zg0'] - zg0[m['i']]) for m in mem):.1e}", flush=True)
    nu = np.array([m["nu_t"] for m in mem])
    edges = np.arange(5.0, 9.51, 0.75)
    res = dict(n=len(mem), edges=edges.tolist())
    for key in ("R0", "R3", "R0_8", "R3_8"):
        o = [m[key] for m in mem]

        def col(k):
            return np.array([x[k] for x in o], float)

        X = np.array([m[key[:2]]["X"] for m in mem])
        t = {}
        t["id0"] = [float(col("id0").min()), float(col("id0").max())]
        t["id3"] = [float(col("id3").min()), float(col("id3").max())]
        t["m_g2"] = [float(col("m_g2").mean()), float(col("m_g2").std())]
        t["quad"] = float(max(np.abs(col("CR2_rbar") - col("CR_rbar")).max(),
                              np.abs(col("CR2_rsh") - col("CR_rsh")).max()))
        t["D_rsh"] = [float(col("D_rsh").mean()), float(col("D_rsh").std())]
        t["chk_runC"] = float(col("chk").max())
        print(f"\n{key}: identities: mean(R)/mean(e^-2z |grad z|^2) in [{t['id0'][0]:.4f}, {t['id0'][1]:.4f}]; "
              f"mean(e^3z R)/mean(e^z |grad z|^2) in [{t['id3'][0]:.4f}, {t['id3'][1]:.4f}]; box <|grad z|^2> "
              f"{t['m_g2'][0]:.4f} +- {t['m_g2'][1]:.4f}; shell D(r_sh) {t['D_rsh'][0]:.4f} +- {t['D_rsh'][1]:.4f}; "
              f"closed form against quadrature (max) {t['quad']:.1e}; reader's averages against run C (max) "
              f"{t['chk_runC']:.1e}")
        for nm in ("rsh", "rbar"):
            for k in ("G", "Gp", "S", "Sp"):
                d = col(f"C{k}_{nm}") - col(f"CR_{nm}")
                t[f"dC_{k}_{nm}"] = [float(d.mean()), float(d.std())]
            print(f"   C_X - C_R at {nm}: " + "; ".join(
                f"{k} {t[f'dC_{k}_{nm}'][0]:+.4f} +- {t[f'dC_{k}_{nm}'][1]:.4f}" for k in ("G", "Gp", "S", "Sp")))
        for k in ("R", "G", "Gp", "S", "Sp"):
            for nm in ("rsh", "rbar", "own"):
                y = col(f"A{k}_{nm}") if nm != "own" else col(f"Aown_{k}")
                hit = y >= 0.4
                f = cl.fit_probit(nu, hit)
                sl = float(np.polyfit(X, y, 1)[0])
                t[f"A_{k}_{nm}"] = dict(mean=float(y.mean()), sd=float(y.std()), bins=binned(nu, y, edges),
                                        n_ge=int(hit.sum()), slope_X=sl, nu_c=f["nu_c"], w_c=f["w"],
                                        se_nu_c=f["se_nu_c"])
                print(f"   A_{k} inside {nm:4s}: mean {y.mean():+.4f} sd {y.std():.4f}; bins of nu_t "
                      + " ".join(f"{v:+.3f}" for v in t[f"A_{k}_{nm}"]["bins"])
                      + f"; slope against X {sl:+.3f}; >= 2/5: {int(hit.sum())} of {len(o)}; probit nu_c "
                      f"{f['nu_c']:.3f} +- {f['se_nu_c']:.3f} w_c {f['w']:.3f}")
        for k in ("R", "G", "Gp", "S", "Sp"):
            t[f"own_{k}"] = dict(r_over_rbar=[float(col(f"rown_{k}").mean()), float(col(f"rown_{k}").std())],
                                 C=[float(col(f"Cown_{k}").mean()), float(col(f"Cown_{k}").std())],
                                 at_edge=int((col(f"rown_{k}") > RFAC - 0.011).sum()))
        print("   own radius (largest C_X on 0.3 to 1.6 rbar): " + "; ".join(
            f"{k} r/rbar {t[f'own_{k}']['r_over_rbar'][0]:.3f} +- {t[f'own_{k}']['r_over_rbar'][1]:.3f}, C "
            f"{t[f'own_{k}']['C'][0]:.3f} +- {t[f'own_{k}']['C'][1]:.3f}, at the edge {t[f'own_{k}']['at_edge']}"
            for k in ("R", "G", "Gp", "S", "Sp")))
        t["G_typeII"] = int((col("dRA_min") < 0).sum())
        print(f"   members whose areal radius R_A is not monotone inside 1.6 rbar: {t['G_typeII']}")
        res[key] = t
    json.dump(dict(meta=dict(nfine=NFINE, rfac=RFAC, wall_s=time.time() - t0), summary=res, members=mem),
              open(os.path.join(a.out, "weightings.json"), "w"), default=float)
    print(f"wall {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
