#!/usr/bin/env python3
"""Peak card memory of every card run of Track D, from the footers of its job logs (decision 0087 item 3:
Delta's A100 cards hold 40 GB; runs above 38 GB on the card need an H200, an A40 or several cards).

Every log under scratch/D-bh-dress/<run_id>/ (chain segment logs and batch member logs) whose footer carries
`gpu_mem_peak_MiB=<n>` (written by scripts/_athena_job.sh) is read; per run: the largest peak over its logs,
the number of logs, the deck named in its manifest and the first words of its purpose. Threshold: 38 GB =
38e9 bytes = 36240 MiB (also reported against 38 GiB = 38912 MiB and against 40 GB = 38147 MiB).

Outputs: gpumem.json, gpumem.csv, gpumem.png (peak per run, the thresholds drawn).
Usage: gpumem_read.py [--out DIR]
"""
import argparse
import glob
import json
import os
import re

S = "/data/haiyangw/nrpic/scratch/D-bh-dress"
TRACK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PEAK = re.compile(r"gpu_mem_peak_MiB=(\d+)")
T38 = 38e9 / 2 ** 20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for rd in sorted(glob.glob(os.path.join(S, "D-*"))):
        rid = os.path.basename(rd)
        logs = set()
        for pat in ("*.log", "chain/*.log", "*/*.log"):
            logs.update(glob.glob(os.path.join(rd, pat)))
        peaks = []
        for f in sorted(logs):
            try:
                with open(f, errors="replace") as fh:
                    fh.seek(0, 2)
                    n = fh.tell()
                    fh.seek(max(0, n - 4096))
                    tail = fh.read()
            except OSError:
                continue
            m = PEAK.findall(tail)
            if m:
                peaks.append((int(m[-1]), os.path.relpath(f, rd)))
        if not peaks:
            continue
        man = os.path.join(TRACK, "runs", rid, "manifest.json")
        deck, purpose, exe = None, "", None
        if os.path.exists(man):
            M = json.load(open(man))
            deck = (M.get("input") or {}).get("file")
            purpose = " ".join(str(M.get("purpose", "")).split()[:14])
            exe = (M.get("code") or {}).get("exe")
        pk, where = max(peaks)
        rows.append(dict(run=rid, peak_MiB=pk, peak_GB=pk * 2 ** 20 / 1e9, peak_GiB=pk / 1024, n_logs=len(peaks),
                         log_of_peak=where, deck=deck, exe=exe, purpose=purpose,
                         above_38GB=bool(pk > T38), above_40GB=bool(pk * 2 ** 20 > 40e9),
                         per_log=[dict(log=w, peak_MiB=p) for p, w in peaks]))
    with open(os.path.join(a.out, "gpumem.json"), "w") as f:
        json.dump(dict(threshold_MiB_38GB=T38, runs=rows), f, indent=1)
    with open(os.path.join(a.out, "gpumem.csv"), "w") as f:
        f.write("run,peak_MiB,peak_GB,n_logs,above_38GB,deck,purpose\n")
        for r in rows:
            f.write(f"{r['run']},{r['peak_MiB']},{r['peak_GB']:.2f},{r['n_logs']},{r['above_38GB']},{r['deck']},"
                    f"\"{r['purpose']}\"\n")
    for r in rows:
        print(f"{r['run']:28s} {r['peak_MiB']:6d} MiB {r['peak_GB']:6.2f} GB logs {r['n_logs']:3d} "
              f"{'ABOVE 38 GB' if r['above_38GB'] else '':11s} {r['deck']}  | {r['purpose'][:70]}")
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import figstyle
    import matplotlib
    matplotlib.use("Agg")
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 0.28 * len(rows) + 1.6))
    y = range(len(rows))
    ax.barh(list(y), [r["peak_GB"] for r in rows], color=["C3" if r["above_38GB"] else "C0" for r in rows])
    ax.set_yticks(list(y))
    ax.set_yticklabels([f"{r['run']}  {os.path.basename(r['deck'] or '')}" for r in rows], fontsize=6.5)
    ax.axvline(38, color="C3", ls="--", lw=0.9, label="38 GB (Delta A100 usable, decision 0087)")
    ax.axvline(40, color="k", ls=":", lw=0.9, label="40 GB (Delta A100)")
    ax.axvline(80, color="0.5", ls=":", lw=0.9, label="80 GB (this machine's A100)")
    ax.set_xlabel("peak card memory over the run's job logs [GB = 1e9 bytes]")
    ax.invert_yaxis()
    ax.legend(fontsize=7, loc="lower right")
    ax.set_title("Track D card runs: peak card memory from the log footers", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "gpumem.png"), dpi=130)


if __name__ == "__main__":
    main()
