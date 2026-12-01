"""F3 figure and numbers from the momentum-constraint split (momsplit.py output).

usage: fig_momsplit.py INDIR OUTDIR
INDIR holds momsplit_M64S.json and momsplit_M64U.json (run E-20261201-144726-86d8701). Writes
OUTDIR/f3_summary.json (per dump: N, medians over injected shells of r_M, of the identity ratio,
of the residuals; judgements of F3-P1..P4) and OUTDIR/fig_f3_momsplit.{png,pdf}.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import figstyle  # noqa: E402


def load(indir, lab):
    with open(os.path.join(indir, f"momsplit_{lab}.json")) as fp:
        return json.load(fp)


def per_dump(rec, nmax2, kmax_frac=0.5):
    PD = np.array(rec["cont"]["PD"])
    PI = np.array(rec["cont"]["PI"])
    rm = np.array(rec["cont"]["res_m"])
    rp = np.array(rec["cont"]["res_p"])
    rms = np.array(rec["sten"]["res_m"])
    PKt = np.array(rec["PKt"])
    PK = np.array(rec["PK"])
    PM = np.array(rec.get("PM", np.zeros_like(PD)))
    cnt = np.array(rec["count"])
    n2 = np.arange(len(PD))
    inj = (n2 >= 1) & (n2 <= nmax2) & (cnt > 0) & (PI > 0)
    low = inj & (np.sqrt(n2) <= kmax_frac*np.sqrt(nmax2))
    k = np.sqrt(n2)
    aH = rec["a"]*rec["H"]
    with np.errstate(divide="ignore", invalid="ignore"):
        rM = PD/PI
        idn = rM/(1.5*PKt/PK)
        res_cont = rm/PI
        res_sten = rms/PI
        res_plus = rp/PI
        resM = PM/PI
    return dict(N=rec["N_efold"], t=rec["time"], aH=aH, k=k[inj], kaH=k[inj]/aH, rM=rM[inj],
                med_rM=float(np.median(rM[inj])), med_idn_low=float(np.median(idn[low])),
                max_idn_dev_low=float(np.max(np.abs(idn[low] - 1))),
                max_res_sten_low=float(np.max(res_sten[low])), max_resM_low=float(np.max(resM[low])),
                max_res_cont_low=float(np.max(res_cont[low])),
                min_res_plus_low=float(np.min(res_plus[low])),
                med_rM_super=float(np.median(rM[inj & (k/aH < 0.1)])) if np.any(inj & (k/aH < 0.1)) else None,
                med_rM_sub=float(np.median(rM[inj & (k/aH > 1.0)])) if np.any(inj & (k/aH > 1.0)) else None,
                PK_low_max=float(np.max(PK[low])))


def main(indir, outdir):
    os.makedirs(outdir, exist_ok=True)
    summ = {}
    for lab in ("M64S", "M64U"):
        d = load(indir, lab)
        rows = [per_dump(r, d["nmax2"]) for r in d["records"]]
        summ[lab] = rows
    out = {"input_run": "E-20261201-144726-86d8701", "source_runs": "E-20261123-020704-2b99463 (M64S, M64U)",
           "dumps": {lab: [{k: v for k, v in r.items() if k not in ("k", "kaH", "rM")} for r in rows]
                     for lab, rows in summ.items()}}
    # judgements; the first dump (t = 0, initial slice) is excluded from P1/P4 where P_K is 0 by
    # construction on frozen shells
    S, U = summ["M64S"], summ["M64U"]
    j = {}
    worst_idn = max(r["max_idn_dev_low"] for r in S + U if r["t"] > 0)
    j["F3-P1 identity r_M = 1.5 P_Kt/P_K below k_max/2, max |dev|"] = worst_idn
    j["F3-P2 SR median r_M at last dump"] = S[-1]["med_rM"]
    j["F3-P2 SR median r_M at N >= 5 (max over dumps)"] = max(r["med_rM"] for r in S if r["N"] >= 5)
    j["F3-P3 USR min median r_M for N < 5 (dumps after t=0)"] = min(r["med_rM"] for r in U if 0 < r["N"] < 5)
    j["F3-P3 USR median r_M at last dump"] = U[-1]["med_rM"]
    j["F3-P4 max over dumps of max residual (stencil, s=-1) below k_max/2"] = max(r["max_res_sten_low"] for r in S + U if r["t"] > 0)
    j["F3-P4 max over dumps of code residual |M|^2/|I|^2 below k_max/2"] = max(r["max_resM_low"] for r in S + U if r["t"] > 0)
    j["sign check: min over dumps of residual with s=+1 below k_max/2"] = min(r["min_res_plus_low"] for r in S + U if r["t"] > 0)
    out["judgements"] = j
    with open(os.path.join(outdir, "f3_summary.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    for k, v in j.items():
        print(f"{k}: {v:.3e}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4))
    for ax, lab, title in ((axs[0], "M64S", "(a) quadratic (slow roll), 64$^3$"),
                           (axs[1], "M64U", "(b) inflection (USR), 64$^3$")):
        rows = summ[lab]
        Ns = np.array([r["N"] for r in rows])
        cmap = plt.get_cmap("viridis")
        for r in rows[1::2]:
            c = cmap((r["N"] - Ns.min())/(Ns.max() - Ns.min()))
            o = np.argsort(r["kaH"])
            ax.loglog(r["kaH"][o], r["rM"][o], ".", ms=1.5, color=c)
        sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(Ns.min(), Ns.max()))
        cb = fig.colorbar(sm, ax=ax, pad=0.01)
        cb.set_label(r"$N=\ln a$")
        ax.axvline(1.0, color="0.5", lw=0.8)
        ax.set_xlabel(r"$k/(aH)$")
        ax.set_ylabel(r"$r_M=\sum|\partial_j\tilde A_{ij}|^2/\sum|\frac{2}{3}\partial_i K|^2$")
        ax.set_title(title, fontsize=9)
        ax.set_ylim(1e-14, 1e2)
    ax = axs[2]
    cols = figstyle.series_colors(2)
    for i, (lab, name) in enumerate((("M64S", "quadratic"), ("M64U", "inflection"))):
        rows = summ[lab][1:]
        ax.semilogy([r["N"] for r in rows], [r["med_rM"] for r in rows], "o-", ms=3, color=cols[i],
                    label=f"{name}: median over shells")
        sup = [(r["N"], r["med_rM_super"]) for r in rows if r["med_rM_super"]]
        if sup:
            ax.semilogy(*zip(*sup), "--", color=cols[i], lw=0.9, label=f"{name}: shells with $k<0.1aH$")
    ax.set_xlabel(r"$N=\ln a$")
    ax.set_ylabel(r"median $r_M$")
    ax.set_title("(c) anisotropic share of the momentum constraint", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_f3_momsplit"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
