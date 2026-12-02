#!/usr/bin/env python3
"""Test F of tracks/core/JOURNAL-noise-tensor.md (entry 4): the tensor-only lattice runs
of t_runs.py at noise_tensor_scale = 1e-3 and Courant 0.25, 0.125, against the same runs
at scale 1 (--ref: output directory of t_runs.py).

    python3 t_floor.py OUTDIR --ref DIR [--exe ATHENA]

Writes OUTDIR/summary.json and OUTDIR/fig_floor.{pdf,png}."""
import argparse
import os

import common
from common import np, sf, st
import t_runs as tr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--exe", default=common.EXE_NEW)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    sr, fa = common.DECK["sr"], common.file_args("sr")
    base = fa + tr.TONLY + tr.a(time__tlim=tr.TEND, scalar_field__dump_dt=0.5,
                                scalar_field__noise_tensor_mode_eq="lattice",
                                scalar_field__noise_tensor_modes_dump="true",
                                scalar_field__noise_tensor_scale=1e-3)
    runs = {"la25s": base, "la12s": base + tr.a(time__cfl_number=0.125)}
    wall = common.run_many([(a.exe, os.path.join(out, "runs", k), sr, v)
                            for k, v in runs.items()], workers=2)
    n, n2 = sf.mode_set(tr.NMAX2)
    bp, bc = st.amplitudes(common.SEED, n)
    res = {k: tr.tensor_error(os.path.join(out, "runs", k), "srt", n, n2, bp, bc, True)
           for k in runs}
    for k in ("c_la25", "c_la12"):
        res[k] = tr.tensor_error(os.path.join(a.ref, "runs", k), "srt", n, n2, bp, bc, True)
    end = {k: v[-1]["e"] for k, v in res.items()}
    summ = dict(wall=dict(zip(runs, wall)), e_end=end,
                ratio_end_scale1=end["c_la25"]/end["c_la12"],
                ratio_end_scale1e3=end["la25s"]/end["la12s"],
                e_max={k: max(r["e"] for r in v[1:]) for k, v in res.items()},
                series={k: [(r["time"], r["e"]) for r in v] for k, v in res.items()})
    summ["held"] = bool(12 <= summ["ratio_end_scale1e3"] <= 20 and end["la12s"] < 3e-6
                        and 1.3e-5 <= end["la25s"] <= 2.3e-5)
    common.dump_json(summ, os.path.join(out, "summary.json"))
    fs = common.style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(fs.COLUMN_WIDTH + 1.0, 3.3))
    lab = {"c_la25": ("scale 1, Courant 0.25", 0, "-"), "c_la12": ("scale 1, 0.125", 0, "--"),
           "la25s": (r"scale $10^{-3}$, 0.25", 1, "-"), "la12s": (r"scale $10^{-3}$, 0.125", 1, "--")}
    for k, (text, c, ls) in lab.items():
        ax.semilogy([r["time"] for r in res[k]][1:], [r["e"] for r in res[k]][1:],
                    color=fs.SERIES[c], ls=ls, label=text)
    ax.set_xlabel(r"$t\,H_*$")
    ax.set_ylabel("mesh against lockstep, rms relative")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_floor"))
    print({k: v for k, v in summ.items() if k != "series"})


if __name__ == "__main__":
    main()
