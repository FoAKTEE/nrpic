"""Tables and figures from runs A (mean profile), B (TH-2's members), C (grid of conditioned members), D (screened
seeds). Every number of the journal's outcome entries is printed here, inside a registered run.

    python analyse.py OUT --A DIR [--B DIR] [--C DIR] [--D DIR]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import norm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crit_lib as cl  # noqa: E402

PBH = os.path.normpath(os.path.join(HERE, "..", ".."))
CL587 = 0.8724163728681704
NU_F1 = float(norm.isf(2.6e-15))            # Q(nu) = 2.6e-15 (f_PBH = 1 at 1e-12 M_sun, DESIGN 2.6)
CANDS = ["K0", "A1", "A2", "A2_16", "A2_8", "Bfull", "B16", "B8", "S587", "S587_8", "L0g", "L1g", "L1m", "Zg", "Zm",
         "T2", "T2_8"]
INF = float("inf")


def lam_c(o, name, const):
    """Critical scale of the family zeta -> lambda zeta for one candidate (collapse iff <= 1)."""
    if name == "K0":                         # the pipeline's decision at lambda = 1, coded as 0.5 / 2
        t2 = max(o["clmax_in"], o.get("cl_rin") or -INF) > cl.CL2
        return 0.5 if (t2 or o["A_rbar"] >= 0.4) else 2.0
    if name == "A1":
        return o["lamA_bar_0.4"]
    if name == "A2":
        return o["lamA_sh_0.4"]
    if name == "A2_8":
        return o["lamA_sh_0.4_m64"]
    if name == "A2_16":
        return o["lamA_sh_0.4_m256"]
    if name == "Bfull":
        return o["lamB"]
    if name == "B8":
        return o["lamB_m64"]
    if name == "B16":
        return o["lamB_m256"]
    if name == "S587":
        return CL587 / o["clm"]
    if name == "S587_8":
        return CL587 / o["clm_m64"]
    if name == "L0g":
        return 0.883 / o["X0"]
    if name == "L1g":
        return 0.883 / o["X"]
    if name == "L1m":
        return const["X"] / o["X"]
    if name == "Zg":
        return 0.8214 / (o["zpk"] - o["zmean"])
    if name == "Zm":
        return const["zeta0"] / (o["zpk"] - o["zmean"])
    if name == "T2":
        return o["lam2"]
    if name == "T2_8":
        return o["lam2_m64"]
    raise KeyError(name)


def probit_row(nu, lam):
    hit = np.asarray(lam) <= 1.0
    f = cl.fit_probit(nu, hit)
    row = dict(n_hit=int(hit.sum()), n=int(hit.size), nu_c=f["nu_c"], w_c=f["w"], se_nu_c=f["se_nu_c"],
               se_lnw=f.get("se_lnw", float("nan")), separated=f.get("sep", False))
    if np.isfinite(f["nu_c"]):
        ne = f["nu_c"] / np.sqrt(1.0 + f["w"] ** 2)
        row.update(nu_eff=float(ne), log10_Q=float(norm.logsf(ne) / np.log(10)), P_f1=float(1e-2 * (ne / NU_F1) ** 2))
    return row


def fmt(v, f="{:.3f}"):
    return "  -  " if v is None or not np.isfinite(v) else f.format(v)


def diagnose(o, curve, rung):
    """Diagnostics of a list of per-member results o (one rung, band 32)."""
    A = np.array([x["A_rbar"] for x in o])
    X = np.array([x["X"] for x in o])
    Ash = np.array([x["A_rsh"] for x in o])
    gsh = np.array([x["gmax_sh"] for x in o])
    gbar = np.array([x["gmax_bar"] for x in o])
    cc = np.array([x["Cc_rbar"] for x in o])
    diag = dict(
        slope_A_vs_X=float(np.polyfit(X, A, 1)[0]), slope_Cc_vs_X=float(np.polyfit(X, cc, 1)[0]),
        dln_Cc_dln_X=float(np.polyfit(np.log(X), np.log(cc), 1)[0]),
        dln_A_dln_X=float(np.polyfit(np.log(X), np.log(A), 1)[0]),
        resid_mean=float((A - curve(rung, "A_rbar", X)).mean()),
        resid_sd=float((A - curve(rung, "A_rbar", X)).std(ddof=1)),
        resid_sh_mean=float((Ash - curve(rung, "A_rsh", X)).mean()),
        resid_sh_sd=float((Ash - curve(rung, "A_rsh", X)).std(ddof=1)),
        gmax_sh_mean=float(np.nanmean(gsh)), gmax_sh_sd=float(np.nanstd(gsh)),
        gmax_sh_below_04=int((gsh < 0.4).sum()), gmax_bar_mean=float(np.nanmean(gbar)),
        gmax_bar_sd=float(np.nanstd(gbar)), gmax_bar_below_04=int((gbar < 0.4).sum()),
        lowpass16_rms=float(np.sqrt(np.mean([(x["A_rbar_m256"] - x["A_rbar"]) ** 2 for x in o]))),
        lowpass8_rms=float(np.sqrt(np.mean([(x["A_rbar_m64"] - x["A_rbar"]) ** 2 for x in o]))),
        lowpass8_mean=float(np.mean([(x["A_rbar_m64"] - x["A_rbar"]) for x in o])),
        rin_below_07=int(sum((x["rin"] < 0.7 * x["rsh"]) if x["rin"] == x["rin"] else False for x in o)),
        rin_nan=int(sum(x["rin"] != x["rin"] for x in o)),
        rsh_over_rbar_mean=float(np.mean([x["rsh"] / x["rbar"] for x in o])),
        rsh_over_rbar_sd=float(np.std([x["rsh"] / x["rbar"] for x in o])),
        rsh8_over_rbar_mean=float(np.mean([x["rsh_m64"] / x["rbar"] for x in o])),
        rsh8_over_rbar_sd=float(np.std([x["rsh_m64"] / x["rbar"] for x in o])),
        rsh_edge=int(sum(x["rsh_edge"] for x in o)), rbar_edge=int(sum(x["rbar_edge"] for x in o)),
        not_conv=int(sum(not x["conv"] for x in o)), trapped=int(sum(x["trapped"] for x in o)),
        rbar_kp_mean=float(4 * np.mean([x["rbar"] for x in o])),
        rbar_kp_sd=float(4 * np.std([x["rbar"] for x in o])),
        clm_minus_clm8_mean=float(np.mean([x["clm"] - x["clm_m64"] for x in o])),
        clm_minus_clm8_sd=float(np.std([x["clm"] - x["clm_m64"] for x in o])),
        qlin_mean=float(np.mean([x["qlin"] for x in o])), qlin_sd=float(np.std([x["qlin"] for x in o])),
        qlin8_mean=float(np.mean([x["qlin_m64"] for x in o])), qlin8_sd=float(np.std([x["qlin_m64"] for x in o])),
        cross_sh=int(sum(x["crossA_sh_0.4"] for x in o)), cross_bar=int(sum(x["crossA_bar_0.4"] for x in o)),
        cross_sh8=int(sum(x["crossA_sh_0.4_m64"] for x in o)))
    return diag


def load(d, name):
    return json.load(open(os.path.join(d, name)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--A", required=True)
    ap.add_argument("--B")
    ap.add_argument("--C")
    ap.add_argument("--D")
    ap.add_argument("--nofig", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = dict(nu_f1=NU_F1)
    mp = load(a.A, "meanprofile.json")
    cv = np.load(os.path.join(a.A, "meanprofile_curves.npz"))
    key = "32code"
    sig = mp[key]["sigma_y"]
    amps = cv[f"{key}_R0_a"]
    const = {r: mp[key][r]["A_rsh"]["at_cross"] for r in ("R0", "R3")}       # the model's own mean profile at A2
    res["const"] = const
    print(f"sigma_Y {sig:.6f}; nu(f=1) {NU_F1:.4f}; mean profile at the A2 crossing: R0 X {const['R0']['X']:.4f} "
          f"zeta0 {const['R0']['zeta0']:.4f}; R3 X {const['R3']['X']:.4f} zeta0 {const['R3']['zeta0']:.4f}")
    # ------------------------------------------------------------------ run A: slopes and the second crossing
    ra = {}
    for rung in ("R0", "R3"):
        d = {k: cv[f"{key}_{rung}_{k}"] for k in ("a", "X", "A_rbar", "A_rsh", "A_r0", "Cc_rsh", "Cc_rbar", "clm")}
        ac = mp[key][rung]["A_rsh"]["cross"]["0.4"]
        j = int(np.searchsorted(d["a"], ac))
        sl = {k: float((np.log(d[k][j + 5]) - np.log(d[k][j - 5])) / (np.log(d["a"][j + 5]) - np.log(d["a"][j - 5])))
              for k in ("A_rsh", "A_rbar", "Cc_rsh", "Cc_rbar", "X")}
        t1 = d["clm"] <= cl.CL2
        out = dict(slopes_at_A2=sl)
        for nm in ("A_rbar", "A_rsh"):
            g = d[nm]
            up = np.nonzero(t1 & (g >= 0.4))[0]
            out[nm + "_window"] = [float(d["a"][up[0]]), float(d["a"][up[-1]])] if up.size else None
            out[nm + "_at_typeII"] = float(g[t1][-1])
        ra[rung] = out
        print(f"A {rung}: d ln/d ln a at the A2 crossing: " + " ".join(f"{k} {v:.3f}" for k, v in sl.items())
              + f"; Cbar_areal >= 2/5 (type I) for a in: rbar {out['A_rbar_window']}, r_sh {out['A_rsh_window']};"
              f" at the type-II amplitude: rbar {out['A_rbar_at_typeII']:.4f}, r_sh {out['A_rsh_at_typeII']:.4f}")
    res["A"] = ra

    def curve(rung, y, x):
        """Mean-profile value of y at X = x."""
        return np.interp(x, cv[f"{key}_{rung}_X"], cv[f"{key}_{rung}_{y}"])

    # ------------------------------------------------------------------ run B: reproduction
    memB = None
    if a.B:
        B = load(a.B, "members_th2.json")
        memB = B["members"]
        ref = json.load(open(os.path.join(PBH, "th2", "results", "beta_members_1e-2.json")))
        rb = dict(n=len(memB), sig_c=B["meta"]["sig_c"])
        dz = max(abs(m["zg0"] - r["zg0"]) for m, r in zip(memB, ref))
        rb["max_dzg0"] = dz
        print(f"\nB: {len(memB)} members; max |zg0 - file| = {dz:.2e}")
        nu = np.array([m["nu_t"] for m in memB])
        for rung in ("R0", "R3"):
            o = [m[f"{rung}_b32"] for m in memB]
            X = np.array([x["X"] for x in o])
            A = np.array([x["A_rbar"] for x in o])
            Ash = np.array([x["A_rsh"] for x in o])
            rbar = np.array([x["rbar"] for x in o])
            fx = np.array([r[rung]["cbl"] for r in ref])
            fa = np.array([r[rung]["cbar_nl"] for r in ref])
            fr = np.array([r[rung]["r_m"] for r in ref])
            fn = np.array([r[rung]["npeaks"] for r in ref])
            fc = np.array([r[rung]["ncoll"] for r in ref])
            same = np.abs(X - fx) < 1e-4
            row = dict(n_same_peak=int(same.sum()), max_dX_same=float(np.abs(X - fx)[same].max()),
                       max_dA_same=float(np.abs(A - fa)[same].max()), rms_dA_same=float(np.sqrt(np.mean((A - fa)[same] ** 2))),
                       max_drbar_rel_same=float(np.abs(rbar / fr - 1)[same].max()),
                       n_dA_gt_2e3=int((np.abs(A - fa) > 2e-3).sum()),
                       file_events=int((fc > 0).sum()), file_npeaks_gt1=int((fn > 1).sum()),
                       file_main_ge_04=int((fa >= 0.4).sum()))
            k0 = np.array([lam_c(x, "K0", None) for x in o]) <= 1.0
            row["K0_main_peak"] = int(k0.sum())
            row["A_ge_04"] = int((A >= 0.4).sum())
            row["type2_main"] = int(sum(x["clmax_in"] > cl.CL2 for x in o))
            edges = np.arange(5.5, 9.01, 0.5)
            bins = []
            for lo, hi in zip(edges[:-1], edges[1:]):
                s = (nu >= lo) & (nu < hi)
                bins.append(dict(lo=float(lo), n=int(s.sum()), X=float(X[s].mean()), A=float(A[s].mean()),
                                 A_sd=float(A[s].std(ddof=1)), A_max=float(A[s].max()), Ash=float(Ash[s].mean()),
                                 Ash_sd=float(Ash[s].std(ddof=1)), k0=int(k0[s].sum()),
                                 fileA=float(fa[s].mean())))
            row["bins"] = bins
            pf = np.polyfit(X, A, 1)
            row["slope_A_vs_X"] = float(pf[0])
            row["sd_resid_line"] = float(np.std(A - np.polyval(pf, X), ddof=2))
            resid = A - curve(rung, "A_rbar", X)
            row["resid_meanprofile_mean"], row["resid_meanprofile_sd"] = float(resid.mean()), float(resid.std(ddof=1))
            row["resid_meanprofile_maxabs"] = float(np.abs(resid).max())
            row["probit_K0"] = probit_row(nu, np.where(k0, 0.5, 2.0))
            row["diag"] = diagnose(o, curve, rung)
            rb[rung] = row
            print(f"B {rung}: same peak as the file {row['n_same_peak']} of {len(o)}; on those max |dX| "
                  f"{row['max_dX_same']:.1e}, max |dCbar| {row['max_dA_same']:.1e} (rms {row['rms_dA_same']:.1e}), "
                  f"max |dr/r| {row['max_drbar_rel_same']:.1e}; all members with |dCbar| > 2e-3: {row['n_dA_gt_2e3']}")
            print(f"   file: events {row['file_events']}, members with more than one peak {row['file_npeaks_gt1']}, "
                  f"main peak >= 0.4: {row['file_main_ge_04']}; mine: Cbar(rbar) >= 0.4: {row['A_ge_04']}, K0 on the "
                  f"main peak {row['K0_main_peak']}, type II {row['type2_main']}")
            print("   bins of nu_t: " + "; ".join(f"[{b['lo']:.1f}) n={b['n']} X={b['X']:.3f} Cbar={b['A']:.4f}"
                                                 f"+-{b['A_sd']:.3f} (file {b['fileA']:.4f}) max {b['A_max']:.3f} "
                                                 f"K0 {b['k0']} | r_sh: {b['Ash']:.4f}+-{b['Ash_sd']:.3f}" for b in bins))
            print(f"   line fit Cbar = c + s X: s = {row['slope_A_vs_X']:.3f}, residual sd {row['sd_resid_line']:.4f}; "
                  f"against the mean-profile curve at the same X: mean {row['resid_meanprofile_mean']:+.4f}, sd "
                  f"{row['resid_meanprofile_sd']:.4f}, max |.| {row['resid_meanprofile_maxabs']:.4f}; probit of K0: "
                  f"nu_c {fmt(row['probit_K0']['nu_c'])} w_c {fmt(row['probit_K0']['w_c'])}")
            print("   diag: " + json.dumps({k: (round(v, 4) if isinstance(v, float) else v)
                                           for k, v in row["diag"].items()}))
        sp = [m for m in memB if "sphere_A_rbar" in m]
        if sp:
            d = np.array([m["sphere_A_rbar"] - m["R3_b32"]["A_rbar"] for m in sp])
            rb["sphere"] = dict(n=len(sp), max_abs=float(np.abs(d).max()),
                                max_dzbar=float(max(m["sphere_max_dzbar"] for m in sp)))
            print(f"B sphere route on {len(sp)} members (R3): max |dCbar| {np.abs(d).max():.2e}, max |d zeta_bar| "
                  f"{rb['sphere']['max_dzbar']:.2e}")
        res["B"] = rb

    # ------------------------------------------------------------------ run C: candidates
    memC = None
    if a.C:
        C = load(a.C, "members_grid.json")
        memC = C["members"]
        bands = C["meta"]["bands"]
        nu = np.array([m["nu_t"] for m in memC])
        rc = dict(n=len(memC), bands=bands, sig_c=C["meta"]["sig_c"])
        print(f"\nC: {len(memC)} members, nu_t {nu.min():.2f} to {nu.max():.2f}, bands {bands}")
        lam_all = {}
        for rung in ("R0", "R3"):
            for b in bands:
                o = [m[f"{rung}_b{b}"] for m in memC]
                lam_all[(rung, b)] = {c: np.array([lam_c(x, c, const[rung]) for x in o], float) for c in CANDS}
        for rung in ("R0", "R3"):
            tab = {}
            print(f"C {rung}, band 32: probit of 'lambda_c <= 1' against nu_t "
                  f"(nu_eff = nu_c/sqrt(1+w^2); P_f1 = 1e-2 (nu_eff/{NU_F1:.2f})^2)")
            print("   cand    hits  nu_c    +-     w_c    (se ln w)  nu_eff  log10Q   P_f1      sd ln lam | 5.0-6.5")
            for c in CANDS:
                lam = lam_all[(rung, 32)][c]
                row = probit_row(nu, lam)
                if c != "K0":
                    lo = (nu < 6.5)
                    pf = np.polyfit(nu, np.log(lam), 2)
                    row["sd_lnlam"] = float(np.std(np.log(lam) - np.polyval(pf, nu), ddof=3))
                    row["lam_at_nu"] = {f"{v:g}": float(np.exp(np.polyval(pf, v))) for v in (6.0, 7.0, 8.0)}
                tab[c] = row
                print(f"   {c:7s} {row['n_hit']:4d}  {fmt(row['nu_c'])}  {fmt(row['se_nu_c'])}  {fmt(row['w_c'])}  "
                      f"{fmt(row['se_lnw'], '{:.2f}')}     {fmt(row.get('nu_eff'))}  {fmt(row.get('log10_Q'), '{:.2f}')}  "
                      f"{fmt(row.get('P_f1'), '{:.2e}')}  {fmt(row.get('sd_lnlam'), '{:.4f}')}")
            rc[rung] = tab
            # fraction of K0 by bins: is it monotone?
            k0 = lam_all[(rung, 32)]["K0"] <= 1
            edges = np.arange(5.0, 9.51, 0.5)
            fr = [(float(lo), int(k0[(nu >= lo) & (nu < hi)].sum()), int(((nu >= lo) & (nu < hi)).sum()))
                  for lo, hi in zip(edges[:-1], edges[1:])]
            rc[rung + "_K0_bins"] = fr
            print("   K0 by half-unit bins of nu_t (hits/n): " + " ".join(f"{lo:.1f}:{k}/{n}" for lo, k, n in fr))
            o = [m[f"{rung}_b32"] for m in memC]
            A = np.array([x["A_rbar"] for x in o])
            X = np.array([x["X"] for x in o])
            Ash = np.array([x["A_rsh"] for x in o])
            gsh = np.array([x["gmax_sh"] for x in o])
            gbar = np.array([x["gmax_bar"] for x in o])
            cc = np.array([x["Cc_rbar"] for x in o])
            diag = diagnose(o, curve, rung)
            rc[rung + "_diag"] = diag
            print("   diag: " + json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in diag.items()}))
            # what predicts the averaged criterion's own threshold in X?  y = ln(lambda_c X)
            sh = {"cbl_f050/X": [x["cbl_f050"] / x["X"] for x in o], "cbl_f070/X": [x["cbl_f070"] / x["X"] for x in o],
                  "cbl_f085/X": [x["cbl_f085"] / x["X"] for x in o], "cbl_f120/X": [x["cbl_f120"] / x["X"] for x in o],
                  "cbl_f140/X": [x["cbl_f140"] / x["X"] for x in o],
                  "zeta0/X": [(x["zeta0"]) / x["X"] for x in o], "clm/X": [x["clm"] / x["X"] for x in o],
                  "clm8/X": [x["clm_m64"] / x["X"] for x in o], "rsh8/rbar": [x["rsh_m64"] / x["rbar"] for x in o],
                  "cl2/X2": [x["cl2_rbar"] / x["X"] ** 2 for x in o], "X": X.tolist(), "nu_t": nu.tolist()}
            reg = {}
            for cand, ck in (("A2", "crossA_sh_0.4"), ("A2_8", "crossA_sh_0.4_m64"), ("A1", "crossA_bar_0.4")):
                ok = np.array([bool(x[ck]) for x in o])
                y = np.log(lam_all[(rung, 32)][cand] * X)
                r = dict(n_cross=int(ok.sum()), mean_Xc=float(np.exp(y[ok].mean())) if ok.any() else None,
                         sd_ln_Xc=float(y[ok].std(ddof=1)) if ok.sum() > 2 else None,
                         sd_ln_Xc_all=float(y.std(ddof=1)))
                r["corr"] = {k: float(np.corrcoef(np.array(v)[ok], y[ok])[0, 1]) for k, v in sh.items()} \
                    if ok.sum() > 5 else {}
                # two-parameter linear fit on the best two UV-safe shape parameters
                if ok.sum() > 10:
                    names = ["cbl_f070/X", "cbl_f120/X", "zeta0/X"]
                    M = np.column_stack([np.ones(ok.sum())] + [np.array(sh[k])[ok] for k in names])
                    coef, *_ = np.linalg.lstsq(M, y[ok], rcond=None)
                    r["fit3"] = dict(names=names, coef=coef.tolist(), sd_resid=float(np.std(y[ok] - M @ coef, ddof=4)))
                reg[cand] = r
                print(f"   X_c = lambda_c X of {cand}: crossings {r['n_cross']} of {len(o)}; geometric mean "
                      f"{fmt(r['mean_Xc'], '{:.4f}')}, sd ln {fmt(r['sd_ln_Xc'], '{:.4f}')} (all, with type-II fallback: "
                      f"{r['sd_ln_Xc_all']:.4f}); corr with shape: "
                      + " ".join(f"{k} {v:+.2f}" for k, v in r["corr"].items())
                      + (f"; 3-parameter fit residual sd {r['fit3']['sd_resid']:.4f}" if "fit3" in r else ""))
            rc[rung + "_shape"] = reg
            # cutoff: band 16 against band 32 on the same realisation
            if 16 in bands:
                cut = {}
                for c in CANDS:
                    if c == "K0":
                        a32, a16 = lam_all[(rung, 32)][c] <= 1, lam_all[(rung, 16)][c] <= 1
                        cut[c] = dict(flips=int((a32 != a16).sum()))
                        continue
                    d = np.log(lam_all[(rung, 16)][c] / lam_all[(rung, 32)][c])
                    f32, f16 = lam_all[(rung, 32)][c] <= 1, lam_all[(rung, 16)][c] <= 1
                    cut[c] = dict(mean=float(d.mean()), sd=float(d.std(ddof=1)), rms=float(np.sqrt(np.mean(d * d))),
                                  flips=int((f32 != f16).sum()), probit16=probit_row(nu, lam_all[(rung, 16)][c]))
                rc[rung + "_cutoff"] = cut
                print("   cutoff (Gaussian band 16 against 32, same realisation): d ln lambda_c mean / rms / decisions "
                      "changed / nu_c(16):")
                print("     " + "; ".join(f"{c} {v['mean']:+.4f}/{v['rms']:.4f}/{v['flips']}/"
                                          f"{fmt(v['probit16']['nu_c'], '{:.2f}')}" if c != "K0" else
                                          f"K0 flips {v['flips']}" for c, v in cut.items()))
        res["C"] = rc
        res["C_lam"] = {f"{r}_b{b}": {c: v.tolist() for c, v in d.items()} for (r, b), d in lam_all.items()}
        res["C_nu"] = nu.tolist()

    # ------------------------------------------------------------------ run D: screened members
    if a.D:
        D = load(a.D, "members_screen.json")
        memD = D["members"]
        rows = []
        for m in memD:
            o = m["R3_b32"]
            row = dict(seed=m["seed"], stratum=m["stratum"], s_full=m["nu_max"], s_file=m["s_full_file"], X=o["X"],
                       rbar_kp=4 * o["rbar"], zeta_pk=o["zpk"] - o["zmean"], clm=o["clm"], clm8=o["clm_m64"],
                       A_rbar=o["A_rbar"], A_rsh8=o["A_rsh_m64"], gmax_sh8=o["gmax_sh_m64"], trapped=o["trapped"],
                       x=o["x"], conv=o["conv"], qlin8=o["qlin_m64"], rsh8_over_rbar=o["rsh_m64"] / o["rbar"],
                       zeta0=o["zeta0"], cross8=bool(o["crossA_sh_0.4_m64"]), rbar_edge=bool(o["rbar_edge"]))
            row["lam"] = {c: float(lam_c(o, c, const["R3"])) for c in CANDS}
            rows.append(row)
        ds = np.array([abs(r["s_full"] - r["s_file"]) for r in rows if r["s_file"] == r["s_file"]])
        print(f"\nD: {len(rows)} screened members (R3). max |s_full - strata file| = "
              f"{(ds.max() if ds.size else float('nan')):.2e} on {ds.size}")
        use = ["A1", "A2", "A2_8", "B8", "S587_8", "L1m", "Zm", "L1g", "T2_8"]
        print("   collapse (lambda_c <= 1) by stratum: " + "; ".join(
            f"s{st:02d}: " + " ".join(f"{c} {sum(r['lam'][c] <= 1 for r in rows if r['stratum'] == st)}" for c in use)
            + f" of {sum(r['stratum'] == st for r in rows)}" for st in sorted({r["stratum"] for r in rows})))
        res["D"] = dict(rows=rows, max_ds=float(ds.max()) if ds.size else None)
        core = ["A2_8", "B8", "L1m", "Zm"]
        for r in rows:
            v = np.array([r["lam"][c] for c in core])
            r["lam_min"], r["lam_max"] = float(v.min()), float(v.max())
            r["spread"] = float(np.log(v.max() / v.min()))
            r["ambiguous"] = bool(v.min() <= 1.0 < v.max())
        amb = [r for r in rows if r["ambiguous"]]
        print(f"   ambiguous among {core} (some say collapse, some not): {len(amb)} members")
        dd = dict(
            n=len(rows), rbar_kp_min=float(min(r["rbar_kp"] for r in rows)),
            rbar_kp_max=float(max(r["rbar_kp"] for r in rows)),
            rbar_kp_median=float(np.median([r["rbar_kp"] for r in rows])),
            ratio_min=float(min(r["X"] / (sig * r["s_full"]) for r in rows)),
            ratio_max=float(max(r["X"] / (sig * r["s_full"]) for r in rows)),
            trapped=int(sum(r["trapped"] for r in rows)), not_conv=int(sum(not r["conv"] for r in rows)),
            rbar_edge=int(sum(r["rbar_edge"] for r in rows)), ambiguous=len(amb),
            ambiguous_by_stratum={int(st): int(sum(r["ambiguous"] for r in rows if r["stratum"] == st))
                                  for st in sorted({r["stratum"] for r in rows})},
            sd_ln_A28_over_L1=float(np.std([np.log(r["lam"]["A2_8"] / r["lam"]["L1m"]) for r in rows], ddof=1)),
            mean_ln_A28_over_L1=float(np.mean([np.log(r["lam"]["A2_8"] / r["lam"]["L1m"]) for r in rows])),
            sd_ln_B8_over_L1=float(np.std([np.log(r["lam"]["B8"] / r["lam"]["L1m"]) for r in rows], ddof=1)),
            mean_ln_B8_over_L1=float(np.mean([np.log(r["lam"]["B8"] / r["lam"]["L1m"]) for r in rows])),
            sd_ln_Z_over_L1=float(np.std([np.log(r["lam"]["Zm"] / r["lam"]["L1m"]) for r in rows], ddof=1)),
            mean_ln_Z_over_L1=float(np.mean([np.log(r["lam"]["Zm"] / r["lam"]["L1m"]) for r in rows])),
            cross8=int(sum(r["cross8"] for r in rows)),
            hits={c: {int(st): int(sum(r["lam"][c] <= 1 for r in rows if r["stratum"] == st))
                      for st in sorted({r["stratum"] for r in rows})} for c in CANDS})
        res["D"]["summary"] = dd
        print("   summary: " + json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in dd.items()
                                           if k != "hits"}))
        print("   seed            str  s_full  X      r k_p  zpk    clm8   q8    rs/rb lam: "
              + " ".join(f"{c:>6s}" for c in use) + "  spread")
        for r in sorted(rows, key=lambda r: -r["X"]):
            print(f"   {r['seed']}  s{r['stratum']:02d}  {r['s_full']:.3f}  {r['X']:.4f} {r['rbar_kp']:.3f}  "
                  f"{r['zeta_pk']:.3f}  {r['clm8']:.3f}  {r['qlin8']:.2f}  {r['rsh8_over_rbar']:.3f}     "
                  + " ".join(f"{r['lam'][c]:6.3f}" for c in use) + f"  {r['spread']:.3f}"
                  + ("  AMB" if r["ambiguous"] else "") + ("" if r["cross8"] else "  noX")
                  + ("" if r["conv"] else "  NC"))
    json.dump(res, open(os.path.join(a.out, "analysis.json"), "w"), indent=1, default=float)
    if not a.nofig:
        import make_figs
        make_figs.make(a.out, mp, cv, key, memB, memC, res)


if __name__ == "__main__":
    main()
