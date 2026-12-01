#!/usr/bin/env python3
"""Lead's own checks of the tensor/check package (batch 48; predictions stage/review48/JOURNAL.md LR48-1, LR48-2).

LR48-1: T7 bytes after the restart (T7r against SB): files of the same name, and history lines matched by cycle.
LR48-2: T9(c) from the constraint records alone (U32T against U32S, matched by cycle): ratio of the box means
<|H|/[H]> and <|M|/[M]> after N = 0.5.

Usage: lead_check48.py OUT --sb DIR --t7r DIR --u32t DIR --u32s DIR
"""
import argparse
import filecmp
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))


def hist_rows(path):
    rows = {}
    for line in open(path):
        if line.lstrip().startswith("#") or not line.strip():
            continue
        cyc = int(float(line.split()[1]))
        rows[cyc] = line.rstrip("\n")
    return rows


def t7(sb, t7r):
    files = sorted(f for f in os.listdir(t7r) if f.endswith((".dump", ".modes", ".tmodes")))
    same = [f for f in files if filecmp.cmp(os.path.join(sb, f), os.path.join(t7r, f), shallow=False)]
    out = dict(n_files=len(files), n_identical=len(same), differing=[f for f in files if f not in same])
    for h in ("sr.sf.hst", "sr.sf.con.hst", "sr.sf.tens.hst"):
        a, b = hist_rows(os.path.join(sb, h)), hist_rows(os.path.join(t7r, h))
        common = sorted(set(b) & set(a))
        out[h] = dict(lines_t7r=len(b), matched=len(common),
                      identical=sum(a[c] == b[c] for c in common))
    return out


def t9c(ut, us):
    def load(d):
        z = np.loadtxt(os.path.join(d, "usr.sf.con.hst"))
        return {int(r[1]): r for r in z}
    T, S = load(ut), load(us)
    cyc = sorted(set(T) & set(S))
    N = np.array([T[c][2] for c in cyc])
    rH = np.array([T[c][3] / S[c][3] for c in cyc])
    rM = np.array([T[c][6] / S[c][6] for c in cyc])
    sel = N >= 0.5
    iH, iM = np.argmax(np.where(sel, rH, -np.inf)), np.argmax(np.where(sel, rM, -np.inf))
    return dict(n_records=len(cyc), max_H_ratio=float(rH[iH]), N_at_max_H=float(N[iH]),
                max_M_ratio=float(rM[iM]), N_at_max_M=float(N[iM])), N, rH, rM


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--sb", required=True)
    ap.add_argument("--t7r", required=True)
    ap.add_argument("--u32t", required=True)
    ap.add_argument("--u32s", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    r7 = t7(a.sb, a.t7r)
    r9, N, rH, rM = t9c(a.u32t, a.u32s)
    doc = dict(LR48_1=r7, LR48_2=r9)
    json.dump(doc, open(os.path.join(a.out, "lead_check48.json"), "w"), indent=1)
    print(json.dumps(doc, indent=1))
    sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    ax.semilogy(N, rH, color=fs.SERIES[0], label=r"$\langle|H|/[H]\rangle_T/\langle|H|/[H]\rangle_S$")
    ax.semilogy(N, rM, color=fs.SERIES[1], label=r"$\langle|M|/[M]\rangle_T/\langle|M|/[M]\rangle_S$")
    ax.axhline(1.5, color="k", ls="--", lw=1.0, label="TESTS T9(c) bound 1.5")
    ax.axvline(0.5, color="grey", lw=1.0, alpha=0.5)
    ax.set_xlabel(r"$\mathcal{N}$ (record column 3)")
    ax.set_ylabel("tensor run over scalar-only twin")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_lead_t9c.{ext}"), dpi=150)


if __name__ == "__main__":
    main()
