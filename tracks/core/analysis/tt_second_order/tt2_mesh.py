"""Mesh dependence and summary of the comparisons of tt2_compare.py (tests T2, T3, T5, T6).

    python3 tt2_mesh.py <out> <name>=<json> ...

Each json is the output of tt2_compare.py for one pair.  Writes summary.json (per pair:
the worst and best values of rho, ratio and d per set over the dumps of 0.5 <= t <= 3 and
over all later dumps, the first-order differences, the leak) and fig_tt2_mesh.png (d of
the even TT field against time for every pair, per set; the rms of the leak).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle  # noqa: E402

SETS = ("Q4", "Q8", "Q16")


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    data = {}
    for arg in sys.argv[2:]:
        name, path = arg.split("=", 1)
        data[name] = json.load(open(path))
    summ = {}
    for name, r in data.items():
        s = dict(cells=r["cells"], floor_per_mode=r["floor_per_mode"])
        for lab, lo, hi in (("t0.5-3", 0.45, 3.0), ("t>3", 3.0, 1e9)):
            rows = [d for d in r["dumps"] if lo <= d["time"] <= hi]
            if not rows:
                continue
            e = {}
            for q in SETS:
                # dumps where the measured field is 30 times above the rounding estimate
                ok = [d for d in rows if d["even"][q]["rms_meas"] > 30.0*r["floor_per_mode"]]
                if not ok:
                    e[q] = dict(judged=0)
                    continue
                f = lambda k: [d["even"][q]["full"][k] for d in ok]
                e[q] = dict(judged=len(ok), of=len(rows), t_first=ok[0]["time"],
                            rho_min=min(f("rho")), ratio_min=min(f("ratio")),
                            ratio_max=max(f("ratio")), d_max=max(f("d")), d_min=min(f("d")),
                            d_matter_only=[min(d["even"][q]["matter_only"]["d"] for d in ok),
                                           max(d["even"][q]["matter_only"]["d"] for d in ok)],
                            d_no_matter_min=min(d["even"][q]["no_matter"]["d"] for d in ok),
                            gauge_over_x=[min(d["gauge"][q]["total"]/d["gauge"][q]["x_meas"]
                                              for d in ok),
                                          max(d["gauge"][q]["total"]/d["gauge"][q]["x_meas"]
                                              for d in ok)],
                            d_poisson_max=max(d["gauge"][q]["poisson"]["d"] for d in ok))
            first = {k: max(d["first"][k] for d in rows) for k in rows[0]["first"]}
            leak = dict(rho_min=min(d["leak"]["rho"] for d in rows),
                        ratio=[min(d["leak"]["ratio"] for d in rows),
                               max(d["leak"]["ratio"] for d in rows)],
                        d_max=max(d["leak"]["d"] for d in rows),
                        rms=[rows[0]["leak"]["rms_meas"], rows[-1]["leak"]["rms_meas"]])
            s[lab] = dict(even=e, first_max=first, leak=leak)
        summ[name] = s
    # mesh pairs: same deck at 32 and 64 cells, at common times
    for a_, b_ in (("US32", "US64"), ("SR32", "SR64")):
        if a_ in data and b_ in data:
            ta = {round(d["time"], 4): d for d in data[a_]["dumps"]}
            rows = []
            for d in data[b_]["dumps"]:
                t = round(d["time"], 4)
                if t in ta:
                    rows.append(dict(
                        time=d["time"],
                        leak_rms_ratio=ta[t]["leak"]["rms_meas"]/d["leak"]["rms_meas"],
                        **{f"d_{q}_ratio": ta[t]["even"][q]["full"]["d"]
                           / d["even"][q]["full"]["d"] for q in SETS},
                        **{f"rms_{q}_ratio": ta[t]["even"][q]["rms_meas"]
                           / d["even"][q]["rms_meas"] for q in SETS}))
            summ[a_ + "/" + b_] = rows
    with open(os.path.join(out, "summary.json"), "w") as fp:
        json.dump(summ, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 4, figsize=(13.0, 3.4))
    cols = dict(US32="C0", US64="C3", SR32="C1", SR64="C2", US32x2="C4")
    for ax, q in zip(axs[:3], SETS):
        for name, r in data.items():
            t = np.array([d["time"] for d in r["dumps"]])
            dd = np.array([d["even"][q]["full"]["d"] for d in r["dumps"]])
            fl = np.array([r["floor_per_mode"]/max(d["even"][q]["rms_pred"], 1e-300)
                           for d in r["dumps"]])
            ax.semilogy(t, dd, "-", color=cols.get(name, "k"), label=name)
            ax.semilogy(t, fl, ":", color=cols.get(name, "k"), lw=0.8)
        ax.set_ylim(1e-6, 1e2)
        ax.set_xlabel("$t$ [$1/H_*$]")
        ax.set_ylabel(f"$d$ of the even TT field, {q}")
        ax.set_title("dots: rounding estimate/reference", fontsize=8)
    axs[0].legend(fontsize=7)
    for name, r in data.items():
        t = np.array([d["time"] for d in r["dumps"]])
        axs[3].semilogy(t, [d["leak"]["rms_meas"] for d in r["dumps"]], "-",
                        color=cols.get(name, "k"), label=name)
        axs[3].semilogy(t, [d["leak"]["rms_pred"] for d in r["dumps"]], "k:", lw=0.8)
    axs[3].set_xlabel("$t$ [$1/H_*$]")
    axs[3].set_ylabel("rms odd TT coefficient (the leak)")
    axs[3].set_xlim(0, 3.2)
    axs[3].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_tt2_mesh.png"), dpi=140)


if __name__ == "__main__":
    main()
