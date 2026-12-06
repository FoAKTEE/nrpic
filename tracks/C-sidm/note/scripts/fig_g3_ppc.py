"""Figure and ledger table (gate G3, decision 0082 item 1(a); scope/SCOPE_G3.md section 0h): the
collapse time of the b = 0.1 thermal-core member Z(0) = 0.56, kicked 1 per cent inward, on mesh A
(M/8 finest) against the particle number N, at N/8, N/4, N/2 and N (seeds 1 and 2).

(a) central lapse, 20 M block means of alpha_c - alpha_c(0) up to t_c (or to the end of the run);
(b) t_c, the first linear crossing of alpha_min = 0.3, against N; a member with no crossing is drawn
    as a lower bound at its last time (arrow). Lines: the smallest slope the law L1 of scope 0h
    allows through N/8 (t_c = t_c(N/8) + 154.6 ln(8 N/N_full), fixed before the runs by N holding
    600 M), and the line through the N/8 and N/4 members (the law L1 fitted to them).

Reads g3a_read.json of the registered reader run common.RUNS["g3_read"] (checked against the
checksums that run recorded). A member whose run had not ended when the reader ran is labelled
PARTIAL in the reader's label and drawn open. Writes figures/fig_g3_ppc.{pdf,png} and
tables/ledger_g3.tex (one row per member with its run id).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as cm  # noqa: E402
import czstyle as cz  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

STEM = "fig_g3_ppc"
N_FULL = 1.0e6
# label of the reader -> (N, short name)
MEMBERS = {
    "G3A-56-N8": (125000, "N/8"),
    "G3A-56-N4": (250000, "N/4"),
    "G3A-56-N2-PARTIAL": (500000, "N/2"),
    "G3A-56-N2": (500000, "N/2"),
    "G3A-56": (1000000, "N, seed 1"),
    "G3A-56-s2": (1000000, "N, seed 2"),
}
B_MIN = 154.6       # scope 0h: (600 - 278.61) / ln 8, written before the N/4 and N/2 runs


def main():
    out = cm.out_dir("figures")
    tab_dir = os.path.join(os.path.dirname(out.rstrip("/")), "tables") \
        if os.path.basename(out.rstrip("/")) == "figures" else out
    os.makedirs(tab_dir, exist_ok=True)
    d = cm.load_json("g3_read", "g3a_read.json")
    ms = [m for m in d["members"] if m["label"] in MEMBERS]
    cz.use_style()
    cols = list(cz.PAL.values())

    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.9))
    for i, m in enumerate(ms):
        n, name = MEMBERS[m["label"]]
        partial = m["label"].endswith("PARTIAL")
        c = cols[i % len(cols)]
        y = np.array(m["dalpha_c_block20"])
        t = np.arange(len(y)) * 20.0 + 10.0
        lab = name + (f" (to {m['t_end']:.0f} M, run continuing)" if partial else "")
        ax[0].plot(t, y, "o-", ms=2.5, lw=1.0, color=c, mfc="none" if partial else c, label=lab)
        if m["t_c"] is not None:
            ax[1].plot(n, m["t_c"], "s", ms=6, color=c)
        else:
            ax[1].annotate("", xy=(n, m["t_end"] + 120.0), xytext=(n, m["t_end"]),
                           arrowprops=dict(arrowstyle="->", color=c, lw=1.2))
            ax[1].plot(n, m["t_end"], "o", ms=6, mfc="none" if partial else c, mec=c)
    ax[0].set_xlabel(r"$t/M$")
    ax[0].set_ylabel(r"$\alpha_c-\alpha_c(0)$, 20 $M$ means")
    ax[0].legend(loc="lower left", fontsize=6.5, frameon=False)
    ax[0].text(0.02, 0.96, "(a)", transform=ax[0].transAxes, va="top")

    t8 = next(m["t_c"] for m in ms if m["label"] == "G3A-56-N8")
    t4 = next(m["t_c"] for m in ms if m["label"] == "G3A-56-N4")
    nn = np.geomspace(1.0e5, 1.3e6, 50)
    ax[1].plot(nn, t8 + B_MIN * np.log(nn / 125000.0), "--", color="0.35", lw=1.0,
               label=r"smallest slope of L1")
    b_fit = (t4 - t8) / math.log(2.0)
    ax[1].plot(nn, t8 + b_fit * np.log(nn / 125000.0), ":", color="0.35", lw=1.0,
               label=r"L1 through $N/8$, $N/4$")
    ax[1].set_xscale("log")
    ax[1].set_xlabel(r"particle number $N$")
    ax[1].set_ylabel(r"$t_c/M$")
    ax[1].set_ylim(200, 950)
    ax[1].legend(loc="upper left", fontsize=6.5, frameon=False)
    ax[1].text(0.97, 0.04, "(b)", transform=ax[1].transAxes, ha="right")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"{STEM}.{ext}"), dpi=200)
    print(f"{STEM}: wrote {out}/{STEM}.pdf, .png; L1 fit slope {b_fit:.2f} M, "
          f"t_c(N/2) {t4 + b_fit * math.log(2):.1f} M, t_c(N) {t8 + b_fit * math.log(8):.1f} M")

    rows = []
    for m in sorted(ms, key=lambda x: (MEMBERS[x["label"]][0], x["label"])):
        n, name = MEMBERS[m["label"]]
        tc = f"{m['t_c']:.2f}" if m["t_c"] is not None else f"$>{m['t_end']:.0f}$"
        th = f"{m['t_H']:.1f}" if m["t_H"] is not None else "--"
        note = "partial" if m["label"].endswith("PARTIAL") else ""
        rows.append(f"{name} & {n:d} & {tc} & {th} & \\texttt{{{m['run']}}} {note}\\\\")
    with open(os.path.join(tab_dir, "ledger_g3.tex"), "w") as f:
        f.write("% written by scripts/fig_g3_ppc.py from g3a_read.json of run "
                f"{cm.RUNS['g3_read']}\n")
        f.write("\\begin{table*}\n\\caption{Ledger of Sec.~\\ref{sec:g3}: the member $Z(0)=0.56$ "
                "on the standard mesh, collapse time $t_c$ (lapse marker) and first found horizon $t_H$, "
                f"read by run \\texttt{{{cm.RUNS['g3_read']}}}.}}\n\\label{{tab:ledgerG3}}\n"
                "\\begin{ruledtabular}\n\\begin{tabular}{lrrrl}\n"
                "Member & $N$ & $t_c/M$ & $t_H/M$ & Run\\\\\n\\hline\n")
        f.write("\n".join(rows) + "\n")
        f.write("\\end{tabular}\n\\end{ruledtabular}\n\\end{table*}\n")
    print(f"{STEM}: wrote {tab_dir}/ledger_g3.tex ({len(rows)} rows)")
    cm.report_checks(STEM)


if __name__ == "__main__":
    main()
