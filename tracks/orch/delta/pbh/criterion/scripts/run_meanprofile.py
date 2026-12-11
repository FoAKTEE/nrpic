"""Run A: the averaged criterion and the other candidates on the spherical MEAN profile of M1 (P_max = 1e-2).

    python run_meanprofile.py OUT [--shells m1/results/shells_p1e-2.npz] [--modes screen/inputs/m1_p1e-2_n128_Nf.modes]

Mean profile of a Gaussian field conditioned on Cbar_l,G(0; r0) = a: zeta_g(r) = a cov(zeta_bar(r), Y)/var(Y), i.e.
shell sums S_m = a w_m Gbar(q_m r0)/var(Y) with w_m = mult_m |X_m|^2 / L^3. Families: R0 (zeta = zeta_g) and R3
(zeta = -2 ln(1 - zeta_g/2) applied to the spherical field, exact for that field). For every amplitude a:
the radius rbar that maximises Cbar_l[zeta] over r (the pipeline's), the radius r_sh of the largest C_l (the
literature's r_m), the areal and coordinate averages of C inside both, and each candidate's critical amplitude.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crit_lib as cl  # noqa: E402

PBH = os.path.normpath(os.path.join(HERE, "..", ".."))
L3 = cl.TWO_PI ** 3
LEVELS = (0.38, 0.39, 0.392, 0.396, 0.4, 0.404, 0.408, 0.41, 0.42)


def cum_areal(r, z, u):
    c = (2.0 / 3.0) * (1.0 - (1.0 + u) ** 2)
    r3 = r[None, :] ** 3 * np.exp(3.0 * z)
    seg = 0.5 * (c[:, 1:] + c[:, :-1]) * np.diff(r3, axis=1)
    cum = np.concatenate([np.zeros((z.shape[0], 1)), np.cumsum(seg, axis=1)], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = cum / r3
    out[:, 0] = 0.0
    return out


def cum_coord(r, f):
    """(3/r^3) int_0^r f r'^2 dr' for rows of f."""
    r3 = r[None, :] ** 3
    seg = 0.5 * (f[:, 1:] + f[:, :-1]) * np.diff(r3, axis=1)
    cum = np.concatenate([np.zeros((f.shape[0], 1)), np.cumsum(seg, axis=1)], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = cum / r3
    out[:, 0] = 0.0
    return out


def first_up(a, g, level):
    """Smallest a with g >= level (linear interpolation in a); None if none."""
    idx = np.nonzero(g >= level)[0]
    if idx.size == 0:
        return None
    i = idx[0]
    if i == 0:
        return float(a[0])
    return float(a[i - 1] + (level - g[i - 1]) * (a[i] - a[i - 1]) / (g[i] - g[i - 1]))


def at(a, g, a0):
    return float(np.interp(a0, a, g))


def family(tag, r, zb1, u1, amps, rung, r0, i0, sig):
    """Curves over the amplitude a of the Gaussian collective variable. zb1, u1: unit-amplitude profile."""
    zg = amps[:, None] * zb1[None, :]
    ug = amps[:, None] * u1[None, :]
    if rung == "R0":
        z, u = zg, ug
    else:
        arg = 1.0 - 0.5 * zg
        if np.any(arg <= 0):
            raise ValueError("amplitude grid reaches the pole of the map")
        z, u = -2.0 * np.log(arg), ug / arg
    clv = -(4.0 / 3.0) * u
    cbl = cum_coord(r, clv)                                   # Cbar_l[zeta](r)
    ar = cum_areal(r, z, u)
    cc = cum_coord(r, cl.c_of_cl(clv))
    na = amps.size
    ib = np.argmax(cbl[:, 1:], axis=1) + 1                    # rbar
    ish = np.argmax(clv[:, 1:], axis=1) + 1                   # r_sh
    rows = np.arange(na)
    dr = r[1] - r[0]
    # sub-grid shell maximum and curvature (parabola through three nodes)
    ish_c = np.clip(ish, 1, r.size - 2)
    fm, f0, fp = clv[rows, ish_c - 1], clv[rows, ish_c], clv[rows, ish_c + 1]
    den = fm - 2 * f0 + fp
    t = np.where(den < 0, 0.5 * (fm - fp) / den, 0.0)
    rsh = r[ish_c] + t * dr
    clm = f0 - 0.125 * (fp - fm) ** 2 / np.where(den < 0, den, -1e300)
    d2 = den / dr ** 2
    qlin = -rsh ** 2 * d2 / (4.0 * clm)
    cm = cl.c_of_cl(clm)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = qlin / ((1.0 - 0.375 * clm) * (1.0 - 0.75 * clm))
    dcq = np.array([cl.delta_c(v) if (np.isfinite(v) and v > 0) else 2.0 / 3.0 for v in q])
    out = dict(a=amps, X=cbl[rows, ib], X0=cbl[:, i0], rbar=r[ib], rsh=rsh, clm=clm, cm=cm, qlin=qlin, q=q,
               delta_c_q=dcq, zeta0=z[:, 0], A_rbar=ar[rows, ib], A_r0=ar[:, i0], A_rsh=ar[rows, ish],
               Cc_rbar=cc[rows, ib], Cc_r0=cc[:, i0], Cc_rsh=cc[rows, ish], type2=clm > cl.CL2)
    res = dict(rung=rung)
    type1 = clm <= cl.CL2
    a2 = first_up(amps, clm, cl.CL2)
    res["a_typeII"] = a2
    for nm in ("A_rbar", "A_r0", "A_rsh"):
        g = np.where(type1, out[nm], -np.inf)
        jm = int(np.argmax(g))
        res[nm] = dict(max=float(g[jm]), a_at_max=float(amps[jm]),
                       cross={f"{lv:g}": first_up(amps, g, lv) for lv in LEVELS})
        ac = res[nm]["cross"]["0.4"]
        if ac is not None:
            j = int(np.searchsorted(amps, ac))
            lo, hi = max(j - 3, 0), min(j + 3, na - 1)
            res[nm]["dlnA_dlna_at_cross"] = float((np.log(out[nm][hi]) - np.log(out[nm][lo]))
                                                  / (np.log(amps[hi]) - np.log(amps[lo])))
            res[nm]["at_cross"] = {k: at(amps, out[k], ac) for k in ("X", "X0", "rbar", "rsh", "clm", "cm", "q",
                                                                    "qlin", "zeta0", "Cc_rbar", "Cc_rsh", "A_rbar",
                                                                    "A_rsh")}
    cand = dict(A1=res["A_rbar"]["cross"]["0.4"] or a2, A2=res["A_rsh"]["cross"]["0.4"] or a2,
                B=first_up(amps, np.where(type1, cm - dcq, 1.0), 0.0), S587=first_up(amps, clm, 0.8724163728681704),
                L0=first_up(amps, out["X0"], 0.883), L1=first_up(amps, out["X"], 0.883),
                Z=first_up(amps, out["zeta0"], 0.8214), T2=a2)
    res["a_c"] = cand
    res["nu_c"] = {k: (v / sig if v is not None else None) for k, v in cand.items()}
    res["at_a_c"] = {k: ({kk: at(amps, out[kk], v) for kk in ("X", "X0", "clm", "cm", "q", "qlin", "zeta0", "rbar",
                                                             "rsh", "A_rbar", "A_rsh", "Cc_rbar", "Cc_rsh")}
                         if v is not None else None) for k, v in cand.items()}
    return out, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--shells", default=os.path.join(PBH, "m1", "results", "shells_p1e-2.npz"))
    ap.add_argument("--modes", default=os.path.join(PBH, "screen", "inputs", "m1_p1e-2_n128_Nf.modes"))
    ap.add_argument("--nfine", type=int, default=2000)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = np.load(a.shells)
    n2, mult, x2 = d["n2"], d["mult"], np.abs(d["X_f"]) ** 2
    rows = np.atleast_2d(np.loadtxt(a.modes))
    srcs = {"32": (n2[n2 <= 1024], mult[n2 <= 1024], x2[n2 <= 1024]),
            "64": (n2, mult, x2)}
    # the code's own lockstep shell factors at N_f (band 32) with the build's multiplicities
    m_code = rows[:, 0].astype(np.int64)
    lut = dict(zip(n2.tolist(), mult.tolist()))
    srcs["32code"] = (m_code, np.array([lut[int(v)] for v in m_code]), rows[:, 1] ** 2 + rows[:, 2] ** 2)
    amps = np.arange(0.30, 1.3001, 0.0005)
    result, curves = {}, {}
    for key, (mm, mu, xx) in srcs.items():
        q = np.sqrt(mm.astype(float))
        w = mu * xx / L3
        # r0: maximum of var(Cbar_l) over r
        rs = np.linspace(0.5, 1.0, 5001)
        var = np.array([np.sum(w * (4.0 * cl.kj2(q * x)) ** 2) for x in rs])
        j = int(np.argmax(var))
        r0, sig = float(rs[j]), float(np.sqrt(var[j]))
        s1 = w * 4.0 * cl.kj2(q * r0) / var[j]                       # unit amplitude: Cbar_l,G(r0) = 1
        r = r0 * np.arange(int(a.nfine * 1.6) + 1) / a.nfine
        p = cl.profile(mm, s1, r)
        res = dict(r0=r0, r0_kp=4 * r0, sigma_y=sig, sigma_zeta=float(np.sqrt(w.sum())),
                   check_cbl_r0=float(p["cbl"][a.nfine]),
                   sigma_cl_max=float(np.sqrt(max(np.sum(w * ((4.0 / 3.0) * cl.kyj1(q * x)) ** 2)
                                                  for x in np.linspace(0.5, 1.2, 141)))))
        # also through the library's lambda family (independent code path from `family`)
        lib = cl.analyse_profile(mm, s1, r0, nfine=480, lam_grid=amps, levels=(0.4,))
        res["lib"] = {k: (v if not isinstance(v, (np.floating, np.bool_)) else v.item()) for k, v in lib.items()}
        for rung in ("R0", "R3"):
            out, rr = family(key, r, p["zbar"], p["u"], amps, rung, r0, a.nfine, sig)
            res[rung] = rr
            curves.update({f"{key}_{rung}_{k}": v for k, v in out.items()})
        curves[f"{key}_r"] = r
        curves[f"{key}_zb1"], curves[f"{key}_u1"] = p["zbar"], p["u"]
        result[key] = res
        g, m3 = res["R0"], res["R3"]
        print(f"[{key}] r0 k_p = {4 * r0:.4f}  sigma_Y = {sig:.6f}  sigma_zeta = {res['sigma_zeta']:.5f}", flush=True)
        for rung, x in (("R0", g), ("R3", m3)):
            print(f"  {rung}: a_c " + " ".join(f"{k}={v:.4f}" if v else f"{k}=None" for k, v in x["a_c"].items()))
            print(f"  {rung}: nu_c " + " ".join(f"{k}={v:.3f}" if v else f"{k}=None" for k, v in x["nu_c"].items()))
            for nm in ("A_rsh", "A_r0", "A_rbar"):
                y = x[nm]
                print(f"    {nm}: max {y['max']:.5f} at a = {y['a_at_max']:.4f}; type II at {x['a_typeII']:.4f}; "
                      f"slope at 2/5: {y.get('dlnA_dlna_at_cross')}; crossings " + json.dumps(y["cross"]))
            ac = x["at_a_c"]
            for k in ("A2", "A1", "B"):
                if ac[k]:
                    print(f"    at {k}: " + " ".join(f"{kk}={vv:.4f}" for kk, vv in ac[k].items()))
    json.dump(result, open(os.path.join(a.out, "meanprofile.json"), "w"), indent=1, default=float)
    np.savez_compressed(os.path.join(a.out, "meanprofile_curves.npz"), **curves)


if __name__ == "__main__":
    main()
