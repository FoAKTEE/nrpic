#!/usr/bin/env python3
"""Calculations of the independent review of scope/SCOPE_G3.md: predictions P1-P8 of
../JOURNAL.md (2026-11-28 11:51 PST). Reads only finished registered outputs; writes
review_calc.json and review_calc.png/.pdf into OUTDIR.

    python3 review_calc.py OUTDIR

Inputs (fixed paths under scratch/B-emd-gw, all closed runs):
  B-20261128-085358-7d3a1b4/rows.jsonl, review_check2.json  second G2 review: band per dump, R_s
  B-20261125-115558-2ab4161/analysis_gr_gd.json             0.014, 128^3, 1 ppc, Gamma driver
  B-20261124-131918-e71996f/analysis_gr_s028.json           0.028, 128^3, 1 ppc, zero shift, t < 8
  B-20261126-022403-82f6e69/analysis_gr_s028gd.json         0.028, Gamma driver from t = 8 (q0044)
  B-20261126-011415-449c8ce/s028_gd/pop.cstat.hst           0.028 constraint history (q0044)
  B-20261128-183000-6803658/constraints.json                0.014 constraint levels (lead's reader)
  tracks/B-emd-gw/population/results/analysis_n128.json     Newtonian mode, 128^3, both amplitudes
"""
import json
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import spherical_jn, spherical_yn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle as fs    # noqa: E402
import matplotlib                   # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt     # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
L = 8.0
KF = 2*np.pi/L
RHO_C = 3.0/(8.0*np.pi)
C_FORM = KF**2/(32*np.pi*RHO_C)      # files' form = C_FORM * q * a * exact
NB = 8
A_EVAL = (16.0, 25.0, 32.0, 49.0, 66.0)


def load(fn):
    d = json.load(open(fn))
    return d[0] if isinstance(d, list) else d


def loginterp(x, xs, ys):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    if x < xs.min()*0.999 or x > xs.max()*1.001:
        return np.nan
    return float(np.interp(np.log(x), np.log(xs), ys))


# ---------------------------------------------------------------- P1: the files' form ----------
def p1():
    rows = [json.loads(l) for l in open(f"{S}/B-20261128-085358-7d3a1b4/rows.jsonl")]
    out = []
    for r in rows:
        out.append({"member": r["member"], "a": r["a"], "form_over_exact": r["raw_form"]/r["raw_exact"],
                    "q": r["raw_form"]/r["raw_exact"]/(C_FORM*r["a"])})
    g = sorted([x for x in out if x["member"] == "gd1"], key=lambda x: x["a"])
    lo, hi = g[0], g[-1]
    res = {"C_FORM": C_FORM, "rows": out,
           "gd1_ratio_132_over_25": hi["form_over_exact"]/lo["form_over_exact"], "a_ratio": hi["a"]/lo["a"],
           "q_range": [min(x["q"] for x in out), max(x["q"] for x in out)]}
    res["refuted"] = not (4.5 <= res["gd1_ratio_132_over_25"] <= 6.0)
    return res


# ---------------------------------------------------------------- spectra of the GR members -----
def member_series(js):
    """a, files'-form band F = sum_{n<=8} spec_n/n^2, a-free band F/a, full rms, per dump (raw)."""
    a, F, rms, spec = [], [], [], []
    for d in js["dumps"]:
        s = np.asarray(d["spec_raw"], float)
        n = np.arange(len(s))
        m = (n >= 1) & (n <= NB)
        a.append(d["a"])
        F.append(float((s[m]/n[m]**2).sum()))
        rms.append(d["rms_raw"])
        spec.append(s)
    o = np.argsort(a)
    a = np.array(a)[o]
    return {"a": a, "F": np.array(F)[o], "Ffree": np.array(F)[o]/a, "rms": np.array(rms)[o],
            "spec": [spec[i] for i in o]}


def merge028():
    zs = load(f"{S}/B-20261124-131918-e71996f/analysis_gr_s028.json")
    gd = load(f"{S}/B-20261126-022403-82f6e69/analysis_gr_s028gd.json")
    A, B = member_series(zs), member_series(gd)
    keep = A["a"] < B["a"].min()*0.999
    out = {k: np.concatenate([A[k][keep], B[k]]) for k in ("a", "F", "Ffree", "rms")}
    out["spec"] = [s for s, kk in zip(A["spec"], keep) if kk] + B["spec"]
    out["switch_a"] = float(B["a"].min())
    return out


def p2(m28, m14):
    rows = []
    for i, a in enumerate(m28["a"]):
        if a < 12 or 2*a > m14["a"].max():
            continue
        r = {"a": float(a)}
        for key, lab in (("F", "form"), ("Ffree", "free"), ("rms", "rms")):
            ref = loginterp(2*a, m14["a"], m14[key])
            v = m28[key][i]
            if key in ("F", "Ffree"):
                r[f"R_{lab}"] = float(np.sqrt(v/ref)/4 - 1)
            else:
                r[f"R_{lab}"] = float(v/ref/4 - 1)
        r["R_form_pred_from_free"] = (1 + r["R_free"])/np.sqrt(2) - 1
        rows.append(r)
    at = {}
    for a0 in A_EVAL:
        at[str(a0)] = {k: loginterp(a0, [r["a"] for r in rows], [r[k] for r in rows])
                       for k in ("R_free", "R_form", "R_rms", "R_form_pred_from_free")}
    dev = max(abs(r["R_form"] - r["R_form_pred_from_free"]) for r in rows)
    return {"rows": rows, "at": at, "max_dev_form_vs_pred": dev, "refuted": bool(dev > 0.03),
            "switch_a_of_0028": m28["switch_a"]}


# ---------------------------------------------------------------- P3: shift bracket ------------
RS_A = [2.3, 36.049, 49.057, 64.065, 100.08, 132.34]
RS_R1 = [1.0, 1.0, 0.98365, 0.95032, 0.80264, 0.64258]      # 1 ppc, corrected, files' form
RS_R1_LO = [1.0, 0.9981, 0.98365, 0.95032, 0.80264, 0.64258]  # RD1 lower edge at a <= 36


def p3(rc2):
    late = {round(e["a"]): e for e in rc2["ratios"] if "R1_cor_form" in e}
    chk = {k: (late[k]["R1_cor_form"], late[k]["R8_cor_form"]) for k in late}
    out = {"check_R1_R8_from_json": chk, "at": {}, "curve": []}
    for a0 in list(A_EVAL) + list(np.linspace(12, 66.2, 60)):
        h = loginterp(a0, RS_A, RS_R1)/loginterp(2*a0, RS_A, RS_R1) - 1
        hl = loginterp(a0, RS_A, RS_R1_LO)/loginterp(2*a0, RS_A, RS_R1_LO) - 1
        if a0 in A_EVAL:
            out["at"][str(a0)] = {"H_clock": h, "H_clock_RD1_lo": hl}
        else:
            out["curve"].append([float(a0), h])
    out["refuted_as_concern"] = bool(out["at"]["66.0"]["H_clock"] < 0.05)
    return out


# ---------------------------------------------------------------- P4: Newtonian pair -----------
def p4():
    """Newtonian-mode near field at equal stage. The 128^3 L = 8 pair has GW rows for 0.014 only
    (analysis_n128.json), so the pair is fid/amp2 at 64^3, L = 4 (JOURNAL 11:55, P4')."""
    R = os.path.join(ROOT, "tracks/B-emd-gw/population/results")
    fid = [c for c in json.load(open(os.path.join(R, "analysis_fid.json"))) if c["name"] == "fid"][0]
    amp = json.load(open(os.path.join(R, "analysis_amp2.json")))
    amp = amp[0] if isinstance(amp, list) else amp
    cols = fid["gw"]["columns"]
    ia, iq = cols.index("a"), cols.index("Omega_qs")
    r1 = np.array(fid["gw"]["rows"], float)
    r2 = np.array(amp["gw"]["rows"], float)
    s_ratio = amp["meta"]["sigma1_realized"]/fid["meta"]["sigma1_realized"]
    rows = []
    for row in r2:
        a = row[ia]
        if a < 12 or 2*a > r1[:, ia].max() or row[iq] <= 0:
            continue
        q1 = loginterp(2*a, r1[:, ia], np.log(np.maximum(r1[:, iq], 1e-300)))
        rows.append({"a": float(a), "RN_qs": float(np.sqrt(row[iq]/(8*np.exp(q1))) - 1)})
    vals = [r["RN_qs"] for r in rows]
    at = {str(a0): loginterp(a0, [r["a"] for r in rows], vals) for a0 in A_EVAL}
    return {"pair": "fid/amp2, 64^3, L = 4", "sigma1_ratio": s_ratio, "rows": rows, "at": at,
            "range": [min(vals), max(vals)], "max_abs": max(abs(v) for v in vals),
            "refuted": bool(max(abs(v) for v in vals) <= 0.05)}


# ---------------------------------------------------------------- P5: wave transient ----------
def g_exact(x, x0):
    """g'' + (4/x) g' + g = 1, g(x0) = g'(x0) = 0: g = 1 + A j1(x)/x + B y1(x)/x."""
    def u(f, fp, xx):
        return f(1, xx)/xx, (fp(1, xx)*xx - f(1, xx))/xx**2
    j, jp = u(spherical_jn, lambda n, z: spherical_jn(n, z, derivative=True), x0)
    y, yp = u(spherical_yn, lambda n, z: spherical_yn(n, z, derivative=True), x0)
    A, B = np.linalg.solve([[j, y], [jp, yp]], [-1.0, 0.0])
    return 1 + A*spherical_jn(1, x)/x + B*spherical_yn(1, x)/x


def g_ode(x, x0):
    sol = solve_ivp(lambda s, z: [z[1], 1 - z[0] - 4*z[1]/s], (x0, x), [0.0, 0.0], rtol=1e-11, atol=1e-13)
    return sol.y[0, -1]


def p5(m14):
    test = []
    for n in (1, 4, 8):
        k = n*KF
        for a in (4.0, 16.0, 64.0):
            x0, x = 2*k, 2*k*np.sqrt(a)
            test.append(abs(g_exact(x, x0) - g_ode(x, x0)))
    out = {"exact_vs_ode_maxdiff": float(max(test)), "at": {}, "per_shell": {}}
    for a0 in A_EVAL:
        i = int(np.argmin(np.abs(m14["a"] - 2*a0)))
        s = m14["spec"][i]
        n = np.arange(1, NB + 1)
        p = s[1:NB + 1]/n**2                      # power of h per shell up to a constant
        r = np.array([g_exact(2*nn*KF*np.sqrt(a0), 2*nn*KF)/g_exact(2*nn*KF*np.sqrt(2*a0), 2*nn*KF) for nn in n])
        out["per_shell"][str(a0)] = (r - 1).tolist()
        out["at"][str(a0)] = float(np.sqrt((p*r**2).sum()/p.sum()) - 1)
    out["refuted"] = bool(any(abs(v) > 0.05 for k, v in out["at"].items() if float(k) >= 25))
    return out


# ---------------------------------------------------------------- P6: constraints --------------
def p6():
    c = np.loadtxt(f"{S}/B-20261126-011415-449c8ce/s028_gd/pop.cstat.hst", comments="#")
    t, mr = c[:, 0], c[:, 15]
    keep = np.r_[t[1:] > t[:-1], True]           # last row of a repeated time
    t, mr = t[keep], mr[keep]
    a = (1 + t/2)**2
    cj = json.load(open(f"{S}/B-20261128-183000-6803658/constraints.json"))
    r14 = {round(r["a"]): r for r in cj["rows"]}
    out = {"Mr028_1ppc": {str(x): loginterp(x, a, mr) for x in (49.0, 66.0, 100.0, 132.0, 141.0)},
           "Mr014": {str(k): {m: r14[k].get(f"Mr_{m}") for m in ("gd1", "gd8")} for k in r14}}
    ratio132 = r14[132]["Mr_gd8"]/r14[132]["Mr_gd1"]
    out["ratio_8_over_1_0014_a132"] = ratio132
    out["Mr028_8ppc_a132_est"] = out["Mr028_1ppc"]["132.0"]*ratio132
    out["Mr028_8ppc_a132_est_range"] = [out["Mr028_1ppc"]["132.0"]*r14[132]["Mr_gd8_over_gd1"],
                                        out["Mr028_1ppc"]["132.0"]*0.354]
    out["stage_check_028_a66_over_014_a132_1ppc"] = out["Mr028_1ppc"]["66.0"]/r14[132]["Mr_gd1"]
    out["refuted"] = bool(out["Mr028_1ppc"]["132.0"] < 0.25)
    out["series"] = {"a": a.tolist(), "Mr": mr.tolist()}
    return out


# ---------------------------------------------------------------- P7: budget --------------------
def p7():
    steps = {"1 L1": (0.8, 1.0), "2 A2": (0.8, 1.2), "3 L4": (0.8, 1.2), "4 M8": (8.0, 16.4),
             "5 seed 2": (1.6, 2.4), "6 F256": (6.0, 9.0), "7 A3": (0.2, 0.3), "reserve": (6.0, 6.0)}
    lo = sum(v[0] for v in steps.values())
    hi = sum(v[1] for v in steps.values())
    return {"steps": steps, "without_8": [lo, hi], "with_8": [lo + 8.0, hi + 16.4],
            "printed_without_8": [24, 36], "printed_with_8": [32, 52],
            "refuted": bool(abs(hi - 36) < 0.05 and abs(hi + 16.4 - 52) < 0.05)}


# ---------------------------------------------------------------- P8: band share ---------------
def p8():
    js = load(f"{S}/B-20261125-115558-2ab4161/analysis_gr_gd.json")
    out = {}
    for d in js["dumps"]:
        if "spec_cor" not in d:
            continue
        s = np.asarray(d["spec_cor"], float)
        n = np.arange(len(s))
        ok = n >= 1
        b = ok & (n <= NB)
        out[f"{d['a']:.2f}"] = {"share_k4": float((s[b]*n[b]**2).sum()/(s[ok]*n[ok]**2).sum()),
                                "share_k2": float(s[b].sum()/s[ok].sum()),
                                "share_power": float((s[b]/n[b]**2).sum()/(s[ok]/n[ok]**2).sum())}
    late = {k: v for k, v in out.items() if float(k) >= 95}
    out_l = {"all": out, "late": late}
    out_l["refuted"] = bool(any(v["share_k4"] > 0.3 for v in late.values()))
    return out_l


# ---------------------------------------------------------------- detectability ---------------
def detect(r3):
    """3 e_R with e_R = sqrt(2) e_M(2a) from the G2 envelopes of the 256/128 band ratio, 1 ppc,
    Gamma driver (GATE_REVIEW part 2 P4: 1.1 per cent to a = 64, 2.8 per cent to a = 132)."""
    rows = []
    for a0 in A_EVAL:
        eM = 0.011 if 2*a0 <= 64.5 else 0.028
        rows.append({"a": a0, "e_M_partner": eM, "three_e_R": 3*np.sqrt(2)*eM,
                     "H_clock": r3["at"][str(a0)]["H_clock"]})
    return rows


def figure(od, r1, r2, r3, r4, r5, r6, det):
    fs.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(10.0, 7.4))
    P = fs.PAL
    a2 = [r["a"] for r in r2["rows"]]
    x = ax[0, 0]
    c = np.array(r3["curve"])
    x.fill_between(c[:, 0], 0*c[:, 1], c[:, 1], color=P["yellow"], alpha=0.35, lw=0,
                   label="shift bracket (H_clock)")
    x.plot(a2, [r["R_free"] for r in r2["rows"]], "-", color=P["blue"], label="GR, band, a-free")
    x.plot(a2, [r["R_form"] for r in r2["rows"]], "--", color=P["red"], label="GR, band, files' form")
    x.plot(a2, [r["R_rms"] for r in r2["rows"]], ":", color="k", label="GR, full rms (S3)")
    x.plot([r["a"] for r in r4["rows"]], [r["RN_qs"] for r in r4["rows"]], "-", color=P["green"],
           label="Newtonian mode, near field (64$^3$, $L$ = 4)")
    x.plot([float(k) for k in r5["at"]], list(r5["at"].values()), "s", color="0.4", ms=4,
           label="linear wave transient")
    x.axhline(0, color="0.6", lw=0.6)
    x.axvline(r2["switch_a_of_0028"], color="0.7", lw=0.6, ls="--")
    x.set_xlabel(r"$a$ of the $\sigma_1=0.028$ member")
    x.set_ylabel(r"$R_{\rm rel}$")
    x.set_ylim(-0.45, 0.6)
    x.legend(loc="upper left", fontsize=7.5, ncol=2)
    x.text(0.98, 0.04, "(a)", transform=x.transAxes, ha="right")

    x = ax[0, 1]
    for mem, col in (("gd1", P["blue"]), ("gd8", P["red"]), ("zs1", P["green"]), ("zs8", P["yellow"])):
        rr = sorted([r for r in r1["rows"] if r["member"] == mem], key=lambda r: r["a"])
        x.plot([r["a"] for r in rr], [r["form_over_exact"] for r in rr], "o-", color=col, ms=3.5, label=mem)
    aa = np.linspace(20, 140, 50)
    x.plot(aa, C_FORM*aa, "-", color="0.5", lw=0.8, label=r"$k_f^2 a/(32\pi\rho_c)$")
    x.set_xlabel(r"$a$")
    x.set_ylabel("files' form / band power")
    x.legend(fontsize=7.5)
    x.text(0.98, 0.04, "(b)", transform=x.transAxes, ha="right")

    x = ax[1, 0]
    s6 = r6["series"]
    st = np.array(s6["a"])*2.0
    x.plot(st, s6["Mr"], "-", color=P["red"], label=r"0.028, 1 ppc (at stage $2a$)")
    for mem, col, lab in (("gd1", P["blue"], "0.014, 1 ppc"), ("gd8", P["green"], "0.014, 8 ppc")):
        pts = sorted((float(k), v[mem]) for k, v in r6["Mr014"].items() if v.get(mem) is not None)
        x.plot([p[0] for p in pts], [p[1] for p in pts], "o-", color=col, ms=3.5, label=lab)
    x.plot([264.0], [r6["Mr028_8ppc_a132_est"]], "*", color=P["red"], ms=10, label="0.028, 8 ppc, a = 132 (est.)")
    x.axhline(0.10, color="k", lw=0.8, ls="--")
    x.set_xscale("log")
    x.set_yscale("log")
    x.set_xlabel(r"stage: $a\,\sigma_1/0.014$")
    x.set_ylabel(r"mean relative momentum constraint $M_r$")
    x.legend(fontsize=7.5, loc="lower right")
    x.text(0.02, 0.92, "(c)", transform=x.transAxes)

    x = ax[1, 1]
    aa = [d["a"] for d in det]
    x.plot(aa, [d["three_e_R"] for d in det], "o-", color=P["blue"], label=r"$3e$ (mesh, both members)")
    x.plot(aa, [d["H_clock"] for d in det], "s-", color=P["yellow"], label="shift bracket (H_clock)")
    x.plot(aa, [abs(r2["at"][str(a)]["R_free"]) for a in aa], "^-", color="k", label=r"$|R_{\rm rel}|$ measured, 1 ppc")
    x.plot([16, 32], [0.10, 0.10], "-", color=P["red"], lw=2, label="scope's prediction bound")
    x.set_xlabel(r"$a$ of the $\sigma_1=0.028$ member")
    x.set_ylabel("size")
    x.legend(fontsize=7.5, loc="upper left")
    x.text(0.98, 0.04, "(d)", transform=x.transAxes, ha="right")
    fig.tight_layout()
    fs.save(fig, os.path.join(od, "review_calc"))


def main():
    od = sys.argv[1]
    os.makedirs(od, exist_ok=True)
    rc2 = json.load(open(f"{S}/B-20261128-085358-7d3a1b4/review_check2.json"))
    m14 = member_series(load(f"{S}/B-20261125-115558-2ab4161/analysis_gr_gd.json"))
    m28 = merge028()
    r1, r2, r3, r4 = p1(), p2(m28, m14), p3(rc2), p4()
    r5, r6, r7, r8 = p5(m14), p6(), p7(), p8()
    det = detect(r3)
    out = {"P1": r1, "P2": r2, "P3": r3, "P4": r4, "P5": r5, "P6": r6, "P7": r7, "P8": r8, "detect": det}
    json.dump(out, open(os.path.join(od, "review_calc.json"), "w"), indent=1, default=float)
    figure(od, r1, r2, r3, r4, r5, r6, det)
    print(f"P1 C_FORM={C_FORM:.5f} gd1 form/exact ratio 132/25 = {r1['gd1_ratio_132_over_25']:.3f} "
          f"(a ratio {r1['a_ratio']:.3f}); q range {r1['q_range'][0]:.3f}-{r1['q_range'][1]:.3f}; refuted={r1['refuted']}")
    for a0 in A_EVAL:
        k = str(a0)
        print(f"a={a0:5.1f} R_free={r2['at'][k]['R_free']:+.4f} R_form={r2['at'][k]['R_form']:+.4f} "
              f"R_rms={r2['at'][k]['R_rms']:+.4f} | H_clock={r3['at'][k]['H_clock']:+.4f} "
              f"(RD1 lo {r3['at'][k]['H_clock_RD1_lo']:+.4f}) | RN_qs={r4['at'][k]:+.4f} | "
              f"wave={r5['at'][k]:+.4f} shells={np.round(r5['per_shell'][k], 4).tolist()}")
    print(f"P2 max|R_form - pred| = {r2['max_dev_form_vs_pred']:.4f}; refuted={r2['refuted']}; "
          f"0.028 switches to the driver at a = {r2['switch_a_of_0028']:.2f}")
    print(f"P3 check R1/R8 from json: {r3['check_R1_R8_from_json']}; refuted_as_concern={r3['refuted_as_concern']}")
    print(f"P4' {r4['pair']} sigma1 ratio {r4['sigma1_ratio']:.6f}; RN range {r4['range']}; max |RN| {r4['max_abs']:.4f}; refuted={r4['refuted']}")
    print(f"P5 exact vs ode {r5['exact_vs_ode_maxdiff']:.2e}; refuted={r5['refuted']}")
    print(f"P6 Mr(0.028, 1 ppc) {r6['Mr028_1ppc']}; 8/1 at 132 (0.014) {r6['ratio_8_over_1_0014_a132']:.3f}; "
          f"est Mr(0.028, 8 ppc, 132) {r6['Mr028_8ppc_a132_est']:.4f} range {r6['Mr028_8ppc_a132_est_range']}; "
          f"stage check {r6['stage_check_028_a66_over_014_a132_1ppc']:.3f}; refuted={r6['refuted']}")
    print(f"P7 without 8: {r7['without_8']}, with 8: {r7['with_8']} (printed 24-36, 32-52); refuted={r7['refuted']}")
    print(f"P8 late shares: {r8['late']}; refuted={r8['refuted']}")
    for d in det:
        print(f"detect a={d['a']}: 3e={d['three_e_R']:.4f} H_clock={d['H_clock']:.4f}")


if __name__ == "__main__":
    main()
