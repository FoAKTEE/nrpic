#!/usr/bin/env python3
"""Test I of tracks/core/JOURNAL-noise-tensor.md (entry 6): the transverse-traceless
reading of a scalar-only run (scalar-induced tensor part and the first-order leakage of
the stencil) beside the run with tensor sources.

    python3 t_induced.py OUTDIR --ref DIR_OF_t_runs

Writes OUTDIR/summary.json and OUTDIR/fig_induced.{pdf,png}."""
import argparse
import os

import common
from common import np, sf, st
import t_runs as tr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--ref", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fa = tr.dumps(os.path.join(a.ref, "runs", "a0"), "sr")
    fb = tr.dumps(os.path.join(a.ref, "runs", "eB"), "srt")
    rows = []
    for f in fa:
        d = sf.read_dump(f)
        g, at = st.dump_tensors(d)
        ps, pc = st.tt_power(g, tr.LEN), st.tt_power(g, tr.LEN, projector="continuum")
        qs = st.tt_power(at, tr.LEN)
        rows.append(dict(time=float(d["time"]), share_stencil=ps["var_tt"]/ps["var_total"],
                         share_continuum=pc["var_tt"]/pc["var_total"],
                         share_At_stencil=qs["var_tt"]/qs["var_total"],
                         var_total=ps["var_total"]))
    ga, _ = st.dump_tensors(sf.read_dump(fa[-1]))
    gb, _ = st.dump_tensors(sf.read_dump(fb[-1]))
    ps, pc = st.tt_power(ga, tr.LEN), st.tt_power(ga, tr.LEN, projector="continuum")
    pt = st.tt_power(gb, tr.LEN)
    band = ps["n2"] <= 64
    late = [r for r in rows if r["time"] >= 0.99]
    summ = dict(rows=rows,
                share_stencil_max=max(r["share_stencil"] for r in late),
                share_continuum=[min(r["share_continuum"] for r in late),
                                 max(r["share_continuum"] for r in late)],
                tensor_over_scalar_only_tt_min=float((pt["tt"][band]/ps["tt"][band]).min()),
                end=dict(k=ps["k"][band], tt_scalar_only_stencil=ps["tt"][band],
                         tt_scalar_only_continuum=pc["tt"][band],
                         total_scalar_only=ps["total"][band], tt_with_tensors=pt["tt"][band]))
    summ["held"] = bool(summ["share_stencil_max"] < 1e-8
                        and 1e-9 <= summ["share_continuum"][0]
                        and summ["share_continuum"][1] <= 1e-3
                        and summ["share_continuum"][0] > summ["share_stencil_max"]
                        and summ["tensor_over_scalar_only_tt_min"] > 1e6)
    common.dump_json(summ, os.path.join(a.out, "summary.json"))
    fs = common.style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    k = ps["k"][band]
    ax[0].loglog(k, pt["tt"][band], color=fs.PAL["blue"], label="TT, with tensor sources")
    ax[0].loglog(k, ps["total"][band], color="k", lw=1.0, label="total, scalar only")
    ax[0].loglog(k, pc["tt"][band], color=fs.PAL["yellow"],
                 label="TT, scalar only, continuum vector")
    ax[0].loglog(k, ps["tt"][band], color=fs.PAL["red"],
                 label="TT, scalar only, stencil vector")
    ax[0].set_xlabel(r"$k/H_*$")
    ax[0].set_ylabel(r"$\Delta(k)$ of $\tilde\gamma_{ij}-\delta_{ij}$ at $t=6$")
    ax[0].legend(fontsize=6)
    t = [r["time"] for r in rows][1:]
    ax[1].semilogy(t, [r["share_stencil"] for r in rows][1:], color=fs.PAL["red"],
                   label="stencil vector")
    ax[1].semilogy(t, [r["share_continuum"] for r in rows][1:], color=fs.PAL["yellow"],
                   label="continuum vector")
    ax[1].set_xlabel(r"$t\,H_*$")
    ax[1].set_ylabel("TT share of the power, scalar-only run")
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_induced"))
    print({k_: v for k_, v in summ.items() if k_ not in ("rows", "end")})
    print([(round(r["time"], 2), "%.2e" % r["share_stencil"], "%.2e" % r["share_continuum"],
            "%.2e" % r["share_At_stencil"], "%.2e" % r["var_total"]) for r in rows])


if __name__ == "__main__":
    main()
