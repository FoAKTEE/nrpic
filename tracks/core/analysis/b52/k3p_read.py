#!/usr/bin/env python3
"""Reading of the 64^3 case k3_dq64 of the multi-field card check (q0145) on processors
(run K3P, to t = 1.5) and, when given, card against processor (clause K3c of the rewrite
in tracks/core/JOURNAL.md, batch 52, 21:16Z).

Uses the reader of branch core/multi-field (mf_card.q_reading, mf_read) from a checkout
that holds it (the trial merge under scratch/core/tmp/trial_v012, or core/nrpic after the
merge): --mf DIR names its tracks/core/analysis/multi_field.

  k3p_read.py OUTDIR --cpu K3P_CASE_DIR --mf MF_DIR [--card CARD_CASE_DIR]

Per dump (t = 0, 1.5): Q_I against the lockstep, rms over the modes and per shell; with
--card also the rms difference of phi_1, phi_2 card minus processor over their rms at
the common dumps, and the largest absolute difference of the per-shell errors.
Writes summary.json and fig_k3p.png.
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
    p.add_argument("--cpu", required=True)
    p.add_argument("--mf", required=True)
    p.add_argument("--card", default=None)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sys.path.insert(0, a.mf)
    import mf_card                                   # noqa: E402
    import mf_read as mr                             # noqa: E402
    from mf_read import sf, plt                      # noqa: E402
    mfile = os.path.join(EX, "mf_dq_modes_n256.txt")
    qc = mf_card.q_reading(a.cpu, 64, 256, mfile)
    kk = np.array(qc["kk"])
    low = kk <= 6.0
    res = {"cpu": {"times": qc["times"], "e_q": qc["e_q"],
                   "e_low_last": [float(np.max(np.array(qc["shell"][f])[low]))
                                  for f in range(2)],
                   "e_all_last": [float(np.max(qc["shell"][f])) for f in range(2)]}}
    res["K3P_held"] = bool(max(res["cpu"]["e_low_last"]) <= 2e-5)
    if a.card:
        qd = mf_card.q_reading(a.card, 64, 256, mfile)
        fc = mr.dumps(a.card, "mfdq")
        fp = mr.dumps(a.cpu, "mfdq")
        rows = []
        for f_c, f_p in zip(fc, fp):
            A, B = sf.read_dump(f_c), sf.read_dump(f_p)
            if abs(A["time"] - B["time"]) > 1e-9:
                continue
            rows.append({"time": B["time"],
                         **{v: float(np.std(A["fields"][v] - B["fields"][v])
                                     / np.std(B["fields"][v])) for v in ("phi", "phi2")}})
        n = min(len(qd["shell"][0]), len(qc["shell"][0]))
        res["card"] = {"field_diff": rows,
                       "shell_err_absdiff_last": [
                           float(np.max(np.abs(np.array(qd["shell"][f][:n])
                                               - np.array(qc["shell"][f][:n]))))
                           for f in range(2)],
                       "note": "the card's last dump (t = 4.5) is later than K3P's (1.5): "
                               "per-shell errors compared only when the last dumps match"}
        res["K3c_fields_held"] = bool(all(max(r["phi"], r["phi2"]) <= 1e-6 for r in rows))
    with open(os.path.join(a.out, "summary.json"), "w") as fp_:
        json.dump(res, fp_, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "cpu"}, indent=1))
    print("cpu e_low_last", res["cpu"]["e_low_last"], "e_all_last", res["cpu"]["e_all_last"])
    fig, ax = plt.subplots(figsize=(4.8, 3.4), constrained_layout=True)
    for f in range(2):
        ax.loglog(kk, qc["shell"][f], "o" if f == 0 else "s", ms=3, mfc="none",
                  label=rf"processor $64^3$, $Q_{f+1}$, $t={qc['times'][-1]:.2f}$")
    ax.axhline(2e-5, color="k", lw=0.8, ls="--")
    ax.axvline(6.0, color="0.6", lw=0.5, ls=":")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"$Q_I$ on the mesh vs lockstep, per shell")
    ax.legend(fontsize=6)
    mr.save(fig, a.out, "fig_k3p")


if __name__ == "__main__":
    main()
