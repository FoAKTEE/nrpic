#!/usr/bin/env python3
"""Gap G-A (JOURNAL entry 1): paper B's Figs. 2-6 at backreaction level 2 (AL2S, AL2U) against the
level-0 figures of repro/figs (RSF256, USF256; release, shells) and the level-0 mesh runs (AL0S, AL0U).

Inputs: the level-2 figure jsons made by repro/figs' fig_contrasts.py / fig_spectra.py (unchanged) in
--l2figs; the committed level-0 jsons in repro/figs/fig/; the npz of the dump passes (level 2: --pass;
level 0: the registered passes named below). Checks A1-A5 of JOURNAL entry 1, and the rows of the
audit's amplitude table (tensor/audit_check/CHECK.md section 3) recomputed with the level-2 widths
against P1's pixel readings (bands.json of run E-20261201-152248-5502b82).
Writes compare_l2.json and fig_l2_compare.{png,pdf}.

Usage: compare_l2.py --pass L2PASSRUN --l2figs DIR --out DIR
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "..", "figs")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FIGS, "figures"))
import figlib as fl  # noqa: E402
import runs as rr  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
FAC = (2.0 * np.pi) ** 0.75
L0 = {  # level-0 npz at N_f: release on shells, and on the mesh (same seed)
    "sr": dict(shells=f"{SCR}/E-20261124-225826-0bf3842/RSF256c/d00034.npz",
               mesh=f"{SCR}/E-20261124-133251-42e8aab/AL0S/d00017.npz"),
    "usr": dict(shells=f"{SCR}/E-20261124-130628-6790851/USF256/d00040.npz",
                mesh=f"{SCR}/E-20261124-133251-42e8aab/AL0U/d00020.npz"),
}
BANDS = f"{SCR}/E-20261201-152248-5502b82/bands.json"


def jl(p):
    return json.load(open(p))


def width_ratios(j2, j0):
    """half-width ratios level 2 / level 0 at common dump times."""
    t2, t0 = np.array(j2["times"]), np.array(j0["times"])
    out = {}
    for q in ("dphi", "dPi", "dK", "R"):
        h2, h0 = np.array(j2[f"pct_{q}_half68"]), np.array(j0[f"pct_{q}_half68"])
        rows = []
        for i, t in enumerate(t2):
            k = int(np.argmin(np.abs(t0 - t)))
            if abs(t0[k] - t) < 1e-3 and h0[k] > 0:
                rows.append((float(j2["efolds"][i]), float(h2[i] / h0[k])))
        r = np.array(rows)
        late = r[r[:, 0] > 0.5]
        out[q] = dict(N=r[:, 0].tolist(), ratio=r[:, 1].tolist(), final=float(r[-1, 1]),
                      max_dev_after_N05=float(np.max(np.abs(late[:, 1] - 1.0))),
                      final_l2=float(h2[-1]), final_l0=float(h0[-1]))
    for q in ("dphi", "R"):
        out[q]["N95_l2"] = j2.get(f"pct_{q}_N95")
        out[q]["N95_l0"] = j0.get(f"pct_{q}_N95")
    return out


def shell_ratio(z2, z0):
    n2 = z2["shell_n2"]
    cnt = z2["shell_count"]
    assert np.array_equal(n2, z0["shell_n2"])
    sel = (cnt > 10) & (n2 <= 64 * 64)
    r = z2["specR_mean"][sel] / z0["specR_mean"][sel] - 1.0
    k = np.sqrt(n2[sel].astype(float))
    return k, r


def p1_rows(j2s, j2u):
    """The audit's amplitude rows with the level-2 widths (P1 pixel / ours)."""
    b = jl(BANDS)
    out = []

    def ours(j, q, n, end):
        N = np.array(j["efolds"])
        h = np.array(j[f"pct_{q}_half68"])
        if end:
            return float(N[-1]), float(h[-1])
        return float(n), float(np.interp(n, N, h))

    for key, j, q, nmax in (("SR dphi/phi_b", j2s, "dphi", 7.0), ("SR dPi/Pi_b", j2s, "dPi", 7.0),
                            ("SR dK/K_b", j2s, "dK", 7.0), ("SR R^NR", j2s, "R", 7.0),
                            ("USR dphi/phi_b", j2u, "dphi", 9.0), ("USR dPi/Pi_b", j2u, "dPi", 9.0),
                            ("USR dK/K_b", j2u, "dK", 9.0), ("USR R^NR", j2u, "R", 9.0)):
        for rd in b[key]["reads"]:
            end = rd["N"] > nmax
            nn, w = ours(j, q, rd["N"], end)
            out.append(dict(row=key, p1_N=rd["N"], p1_pixel=rd["half_width"], our_N=nn, ours_l2=w,
                            ratio=rd["half_width"] / w, ratio_over_fac=rd["half_width"] / w / FAC))
    # USR R^NR 100 per cent band at the end, (max - min)/2, against the audit check's P1 pixel 18.27
    pr = j2u["pct_R"]
    out.append(dict(row="USR R^NR 100% (max-min)/2", p1_pixel=18.27, our_N=float(pr["N"][-1]),
                    ours_l2=0.5 * (pr["p100"][-1] - pr["p0"][-1]),
                    ratio=18.27 / (0.5 * (pr["p100"][-1] - pr["p0"][-1]))))
    out[-1]["ratio_over_fac"] = out[-1]["ratio"] / FAC
    return out


def records(lab2, lab0, n0=0.75, n1=2.0):
    c2 = fl.read_con_joined(rr.con_paths(lab2))
    c0 = fl.read_con_joined(rr.con_paths(lab0))
    out = {}
    for col, name in ((3, "avgH"), (6, "avgM"), (24, "avgH0")):
        sel = (c2[:, 2] >= n0) & (c2[:, 2] <= n1)
        v0 = np.interp(c2[sel, 2], c0[:, 2], c0[:, col])
        r = c2[sel, col] / v0
        out[name] = dict(median_ratio=float(np.median(r)), max_dev=float(np.max(np.abs(r - 1))),
                         plateau_l2=float(np.median(c2[sel, col])),
                         plateau_l0=float(np.median(v0)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pass", dest="passrun", required=True)
    ap.add_argument("--l2figs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    F0 = os.path.join(FIGS, "fig")
    F2 = a.l2figs
    res = {}
    j2s, j0s = jl(f"{F2}/fig2_l2_sr_contrast.json"), jl(f"{F0}/fig2_sr_contrast.json")
    j2u, j0u = jl(f"{F2}/fig4_l2_usr_contrast.json"), jl(f"{F0}/fig4_usr_contrast.json")
    res["A1_A2_widths"] = dict(sr=width_ratios(j2s, j0s), usr=width_ratios(j2u, j0u))
    # A3 spectra at N_f
    res["A3"] = {}
    curves = {}
    for case, last in (("sr", f"{a.passrun}/AL2Sc/d00017.npz"), ("usr", f"{a.passrun}/AL2U/d00020.npz")):
        z2 = np.load(last)
        d = {}
        for ref in ("shells", "mesh"):
            z0 = np.load(L0[case][ref])
            k, r = shell_ratio(z2, z0)
            d[f"vs_l0_{ref}"] = dict(max_abs=float(np.max(np.abs(r))),
                                     max_abs_half=float(np.max(np.abs(r[k <= 32]))),
                                     rms=float(np.sqrt(np.mean(r * r))))
            curves[(case, ref)] = (k, r)
        jn = jl(f"{F2}/fig{'3' if case == 'sr' else '5'}_l2_{case}_spec.json")["last"]
        j0 = jl(f"{F0}/fig{'3' if case == 'sr' else '5'}_{case}_spec.json")["last"]
        d["nr_vs_lin_l2"] = dict(max_abs=jn["max_abs_r_lin"], max_abs_half=jn["max_abs_r_lin_half"],
                                 rms=jn["rms_r_lin"], frac_within_env=jn["frac_within_env"],
                                 per_mode_rel_rms=jn.get("per_mode_rel_rms"))
        d["nr_vs_lin_l0"] = dict(max_abs=j0["max_abs_r_lin"], max_abs_half=j0["max_abs_r_lin_half"],
                                 rms=j0["rms_r_lin"], frac_within_env=j0["frac_within_env"])
        res["A3"][case] = d
    # A4 Fig. 6
    res["A4"] = {}
    for case, f2, f0 in (("sr", "fig6a_l2_sr_Kspec.json", "fig6a_sr_Kspec.json"),
                         ("usr", "fig6b_l2_usr_Kspec.json", "fig6b_usr_Kspec.json")):
        k2, k0 = jl(f"{F2}/{f2}"), jl(f"{F0}/{f0}")
        med = []
        for m in k2["plotted_medians"]:
            m0 = min(k0["plotted_medians"], key=lambda x: abs(x["N"] - m["N"]))
            med.append(dict(N=m["N"], N0=m0["N"], Kt_over_K=m["Kt_over_K"], Kt_over_K_l0=m0["Kt_over_K"],
                            Q_over_K=m["Q_over_K"], Q_over_K_l0=m0["Q_over_K"], K_p1=m["K_p1"],
                            K_p1_l0=m0["K_p1"]))
        N2 = np.array(k2["efolds_all"])
        fb = np.array(k2["Q_below_K_frac_by_dump"])
        res["A4"][case] = dict(medians=med, K_last_over_max=k2["K_last_over_max"],
                               K_last_over_max_l0=k0["K_last_over_max"],
                               Q_over_K_last=k2["Q_over_K_last"], Q_over_K_last_l0=k0["Q_over_K_last"],
                               Kt_last_over_N45=k2["Kt_last_over_N45"],
                               Kt_last_over_N45_l0=k0["Kt_last_over_N45"],
                               K_last_over_N55=k2["K_last_over_N55"],
                               Q_below_K_frac=dict(N=N2.tolist(), frac=fb.tolist()),
                               Q_below_K_frac_l0=dict(N=k0["efolds_all"], frac=k0["Q_below_K_frac_by_dump"]))
    # A5 records
    res["A5"] = dict(sr_vs_RSF256=records("AL2S", "RSF256"), sr_vs_AL0S=records("AL2S", "AL0S"),
                     usr_vs_USF256=records("AL2U", "USF256"), usr_vs_AL0U=records("AL2U", "AL0U"))
    # the audit's amplitude rows with level 2
    res["p1_rows_l2"] = p1_rows(j2s, j2u)
    with open(os.path.join(a.out, "compare_l2.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    for k in ("A1_A2_widths",):
        for case in ("sr", "usr"):
            for q, v in res[k][case].items():
                print(case, q, "final l2/l0 %.5f maxdev %.2e" % (v["final"], v["max_dev_after_N05"]),
                      "N95", v.get("N95_l2"), v.get("N95_l0"))
    print("A3", json.dumps(res["A3"], indent=0))
    print("A5", json.dumps(res["A5"]))
    for r in res["p1_rows_l2"]:
        print("%-28s N %.2f P1 %.3e ours %.3e P1/ours %.3f /fac %.3f" % (
            r["row"], r["our_N"], r["p1_pixel"], r["ours_l2"], r["ratio"], r["ratio_over_fac"]))
    figure(res, curves, os.path.join(a.out, "fig_l2_compare"))


def figure(res, curves, path):
    import matplotlib
    matplotlib.use("Agg")
    import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig, ax = plt.subplots(2, 3, figsize=(10.5, 6.2))
    for j, case in enumerate(("sr", "usr")):
        w = res["A1_A2_widths"][case]
        a_ = ax[j, 0]
        for q, col in (("dphi", PAL["blue"]), ("dK", PAL["red"]), ("R", PAL["green"]),
                       ("dPi", PAL["orange"])):
            a_.plot(w[q]["N"], np.array(w[q]["ratio"]) - 1.0, "o-", ms=2.5, lw=0.8, color=col, label=q)
        a_.axhline(0, color="k", lw=0.6)
        a_.set_ylabel("68% half-width: level 2 / level 0 - 1")
        a_.set_title(("Quadratic (AL2S vs RSF256)" if case == "sr" else "Inflection (AL2U vs USF256)"),
                     fontsize=8)
        a_.legend(fontsize=6, ncol=2)
        a_ = ax[j, 1]
        for ref, col in (("shells", PAL["blue"]), ("mesh", PAL["red"])):
            k, r = curves[(case, ref)]
            a_.plot(k, np.abs(r) + 1e-12, ".", ms=1.5, color=col,
                    label=f"vs level 0 on {ref}" + (" (release, Figs. 3/5)" if ref == "shells" else " (AL0)"))
        a_.set_yscale("log")
        a_.set_ylabel(r"$|\Delta_{\rm L2}/\Delta_{\rm L0}-1|$ per shell at $N_f$")
        a_.legend(fontsize=6, markerscale=4)
        a_ = ax[j, 2]
        m = res["A4"][case]["medians"]
        a_.semilogy([x["N"] for x in m], [max(x["Kt_over_K"], 1e-40) for x in m], "o-", color=PAL["blue"],
                    ms=3, label=r"$\tilde K/K$ level 2")
        a_.semilogy([x["N0"] for x in m], [max(x["Kt_over_K_l0"], 1e-40) for x in m], "x--",
                    color=PAL["blue"], ms=4, label="level 0")
        a_.semilogy([x["N"] for x in m], [max(x["Q_over_K"], 1e-40) for x in m], "o-", color=PAL["red"],
                    ms=3, label=r"$Q/K$ level 2")
        a_.semilogy([x["N0"] for x in m], [max(x["Q_over_K_l0"], 1e-40) for x in m], "x--",
                    color=PAL["red"], ms=4, label="level 0")
        a_.set_ylim(1e-12, 1e2)
        a_.set_ylabel("median over injected shells")
        a_.legend(fontsize=6)
    for a_ in ax[1, :]:
        a_.set_xlabel(r"$\langle\mathcal{N}\rangle$")
    ax[1, 1].set_xlabel(r"$k/k_{\rm min}$")
    ax[0, 1].set_xlabel(r"$k/k_{\rm min}$")
    fig.tight_layout()
    fig.savefig(path + ".png", dpi=150)
    fig.savefig(path + ".pdf")


if __name__ == "__main__":
    main()
