#!/usr/bin/env python3
"""Judge of the card check of core/defects (JOURNAL-defects.md entry 4, clauses K1 to K5).

  card_judge.py <card run dir> <processor run dir of card_cpu.sh> <outdir>

The card directory holds one directory per line of card.list (scripts/gpu_batch.sh) and
<list>.status or rc lines in the batch log; exit statuses are read from "<name> rc=<n>" lines
of any *.status / rc.txt file found there, else from the guard file and the log.
"""
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "python"))
sys.path.insert(0, str(HERE))
from read_a import read_hst, residual   # noqa: E402
from nrpic import figstyle              # noqa: E402
figstyle.use_style()
import matplotlib                       # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt         # noqa: E402


def hst(d, name):
    f = sorted(glob.glob(os.path.join(d, name, "*.sf.hst")))
    return read_hst(f[0]) if f else None


def log_has(d, name, words):
    p = os.path.join(d, name, "athena.log")
    txt = open(p, errors="replace").read() if os.path.exists(p) else ""
    for g in glob.glob(os.path.join(d, name, "*.log")) + glob.glob(os.path.join(d, name, "*.out")):
        txt += open(g, errors="replace").read()
    return {w: bool(w in txt) for w in words}


def reldiff(a, b, key):
    n = min(len(a[key]), len(b[key]))
    return float(np.max(np.abs(a[key][:n] - b[key][:n]))/max(np.max(np.abs(b[key][:n])), 1e-300))


def main():
    card, cpu, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    res, ok = {}, {}
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1))
    # K1, K2: the flat table on the card
    for cl, name in (("K1", "k1_flat"), ("K2", "k2_kicks")):
        hc, hp = hst(card, name), hst(cpu, name)
        t, pi, r = residual(hc)
        fin = bool(np.all(np.isfinite(pi)))
        res[cl] = dict(rows=int(len(t)), t_end=float(t[-1]), finite=fin,
                       rms_residual=float(np.sqrt(np.mean(r**2))),
                       sign_changes=int(np.count_nonzero(np.diff(np.sign(pi)))),
                       card_vs_cpu_Pi=reldiff(hc, hp, "<Pi>"))
        ok[cl] = fin and res[cl]["rms_residual"] < 1e-20 and res[cl]["sign_changes"] == 0 \
            and abs(t[-1] - 1.0) < 1e-9
        if cl == "K1":
            ok[cl] = ok[cl] and res[cl]["card_vs_cpu_Pi"] < 1e-12
        axs[0].semilogy(t[1:], np.abs(r) + 1e-40, lw=0.9, label=f"{name}, card")
        tp, pp, rp = residual(hp)
        axs[0].semilogy(tp[1:], np.abs(rp) + 1e-40, "--", lw=0.9, label=f"{name}, processor")
    axs[0].axhline(1e-20, color="0.5", lw=0.7, ls=":")
    axs[0].set_xlabel("$t$")
    axs[0].set_ylabel(r"step residual of $\langle\Pi\rangle$")
    axs[0].legend(fontsize=6)
    # K3: card against processor within ten times the spread of two processor realisations
    for name, keys in (("k3_wave", ("<phi>", "<Pi>")), ("k3_mf", ("<phi2>", "<Pi2>"))):
        hc, hp = hst(card, name), hst(cpu, name)
        hpp, hpm = hst(cpu, name + "_p"), hst(cpu, name + "_m")
        row = {}
        good = True
        for k in keys:
            spread = max(reldiff(hpp, hp, k), reldiff(hpm, hp, k))
            d = reldiff(hc, hp, k)
            row[k] = dict(card_vs_cpu=d, spread_of_processor_realisations=spread,
                          bound=10.0*max(spread, 1e-14))
            good = good and d <= row[k]["bound"]
            n = min(len(hc[k]), len(hp[k]))
            axs[1].semilogy(hp["time"][:n], np.abs(hc[k][:n] - hp[k][:n]) + 1e-20, lw=0.9,
                            label=f"{name} {k}: card - processor")
            n2 = min(len(hpp[k]), len(hp[k]))
            axs[1].semilogy(hp["time"][:n2], np.abs(hpp[k][:n2] - hp[k][:n2]) + 1e-20, ":",
                            lw=0.9, label=f"{name} {k}: step (1 + 1e-12)")
        res["K3_" + name] = row
        ok["K3_" + name] = good
    axs[1].set_xlabel("$t$")
    axs[1].set_ylabel("difference to the processor run")
    axs[1].legend(fontsize=5)
    # K4: the non-finite stop; K5: the refused option
    g = sorted(glob.glob(os.path.join(card, "k4_jitter", "*.guard.txt")))
    txt = open(g[0]).read() if g else ""
    h4 = hst(card, "k4_jitter")
    res["K4"] = dict(guard_file=bool(g), reason=next((ln for ln in txt.splitlines()
                                                      if ln.startswith("reason")), ""),
                     last_time=float(h4["time"][-1]) if h4 is not None else None,
                     **log_has(card, "k4_jitter", ("Terminating on the NRPIC guard",
                                                   "Segmentation", "lockstep")))
    ok["K4"] = bool(g) and res["K4"]["Terminating on the NRPIC guard"] \
        and not res["K4"]["Segmentation"] and res["K4"]["last_time"] is not None \
        and 0.6 <= res["K4"]["last_time"] <= 0.95
    res["K5"] = dict(**log_has(card, "k5_cic", ("deposit_cap_spread = shape needs deposit_shape",
                                         "Terminating")))
    ok["K5"] = res["K5"]["deposit_cap_spread = shape needs deposit_shape"] \
        and not res["K5"]["Terminating"]
    fig.tight_layout()
    fig.savefig(out / "fig_defects_card.png", dpi=200)
    fig.savefig(out / "fig_defects_card.pdf")
    ok = {k: bool(v) for k, v in ok.items()}
    res["ok"] = ok
    res["all"] = all(ok.values())
    (out / "card_judge.json").write_text(json.dumps(res, indent=1))
    for k in ok:
        print(k, "HELD" if ok[k] else "FAILED", json.dumps(res[k]))
    print("ALL", res["all"])


if __name__ == "__main__":
    main()
