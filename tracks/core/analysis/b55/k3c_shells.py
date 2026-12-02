#!/usr/bin/env python3
"""Per-shell breakdown of clause K3c of q0145 (card against processor run K3P2 at the card's
t = 1.5217): which shells exceed the bound 1e-6 on |e_Q,card - e_Q,cpu|, from which |n| on,
and how large the per-shell errors themselves and the shell amplitudes are there.

  k3c_shells.py OUT --judge JUDGE_RUN_DIR --mf MF_DIR

JUDGE_RUN_DIR holds k3_card_first_two/ and k3_cpu_first_two/ (mf_card_judge.py). Writes
OUT/shells.json and OUT/fig_k3c_shells.png.
"""
import argparse
import json
import os
import sys

import numpy as np

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/examples"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--judge", required=True)
    p.add_argument("--mf", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sys.path.insert(0, a.mf)
    import mf_card                                   # noqa: E402
    from mf_read import plt                          # noqa: E402
    m256 = os.path.join(EX, "mf_dq_modes_n256.txt")
    qd = mf_card.q_reading(os.path.join(a.judge, "k3_card_first_two"), 64, 256, m256)
    qk = mf_card.q_reading(os.path.join(a.judge, "k3_cpu_first_two"), 64, 256, m256)
    kk = np.array(qd["kk"])
    res = {"times_card": qd["times"], "times_cpu": qk["times"], "fields": []}
    fig, ax = plt.subplots(figsize=(5.0, 3.5), constrained_layout=True)
    for f in range(2):
        ec, ep = np.array(qd["shell"][f]), np.array(qk["shell"][f])
        d = np.abs(ec - ep)
        over = d > 1e-6
        res["fields"].append(dict(
            field=f + 1, n_shells=int(len(kk)), n_over=int(over.sum()),
            first_n_over=float(kk[over].min()) if over.any() else None,
            max_absdiff=float(d.max()), n_at_max=float(kk[int(np.argmax(d))]),
            max_absdiff_n_le_6=float(d[kk <= 6.0].max()),
            max_absdiff_n_le_8=float(d[kk <= 8.0].max()),
            rel_of_err_at_max=float(d.max() / ep[int(np.argmax(d))]),
            max_rel_of_err=float(np.max(d / ep)),
            e_cpu_at_first_over=float(ep[over][np.argmin(kk[over])]) if over.any() else None))
        ax.loglog(kk, np.maximum(d, 1e-17), "o" if f == 0 else "s", ms=3, mfc="none",
                  label=rf"$|e_{{\rm card}}-e_{{\rm cpu}}|$, $Q_{f + 1}$")
    ax.axhline(1e-6, color="k", lw=0.8, ls="--", label="bound of K3c")
    ax.axvline(6.0, color="0.6", lw=0.5, ls=":")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"per-shell $Q_I$ error, card minus processor, $t=1.5217$")
    ax.legend(fontsize=6)
    fig.savefig(os.path.join(a.out, "fig_k3c_shells.png"), dpi=150)
    with open(os.path.join(a.out, "shells.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
