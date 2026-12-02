#!/usr/bin/env python3
"""Reader of test CT (batch 60; predictions CT.a-CT.c, JOURNAL 2026-12-02T09:51Z).

    python3 ct_read.py --out DIR --ct CTDIR

CTDIR the output of ct_test.sh: A/ and B/ each hold the bin dumps of tmunu and con of one cycle from
the t = 0 restart file of the 0.56 member (A: mesh M/8, B: mesh M/16; same particle file). Uses the
first tmunu and the first con dump of each (read with python/nrpic/athena_bin.py, leaf blocks only).
Volume averages (cell volume dV, coordinate volume) of E = tmunu_E and of |con_H|:
  - in cubes |x|_inf < S (S = 0.25, 0.5, 1, 2, 4 M);
  - in cube shells |x|_inf in [s, s + 0.125) for s from 0 to 6 M.
Shell width and cube sizes are multiples of mesh A's cell (M/8), so every A cell and its eight B
subcells fall into the same bin and the two meshes are compared over the same volumes (a first
version with 0.0625 M shells compared A cells against B cells at different |x|_inf and made a
spurious 2-4 per cent ratio; run C-20261202-100004-4b11acb, superseded).
  - the step across a level face s_f (1.95 M on B, 3.9 M on A and B): mean over [s_f - 0.25, s_f)
    against [s_f, s_f + 0.25) of the ratio E_B/E_A shell by shell.
Writes DIR/ct_read.json and DIR/fig_ct.png. Numbers only; verdicts in the journal.
"""
import argparse
import glob
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, "/data/haiyangw/nrpic/python")
from nrpic.athena_bin import read_bin  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--ct", required=True)
a = ap.parse_args()
try:
    from nrpic import figstyle
    if hasattr(figstyle, "apply"):
        figstyle.apply()
except Exception as e:
    print("figstyle not applied:", e)

DS = 0.125
SEDGES = np.arange(0.0, 6.0 + DS / 2, DS)
RBALL = [0.25, 0.5, 1.0, 2.0, 4.0]


def first(case, var):
    fs = sorted(f for f in glob.glob(os.path.join(a.ct, case, "**", "*.bin"), recursive=True)
                if read_bin(f, assemble=False)["variables"][0].startswith(var))
    if not fs:
        raise SystemExit(f"no {var} dump in {case}")
    return fs[0]


def reduce(path, var, absval=False):
    d = read_bin(path, assemble=False)
    iv = d["variables"].index(var)
    shell_v = np.zeros(len(SEDGES) - 1)
    shell_w = np.zeros(len(SEDGES) - 1)
    ball_v = np.zeros(len(RBALL))
    ball_w = np.zeros(len(RBALL))
    for b in d["blocks"]:
        x1, x2, y1, y2, z1, z2 = b["bounds"]
        q = b["data"][iv].astype(np.float64)
        if absval:
            q = np.abs(q)
        n3, n2, n1 = q.shape
        dx = (x2 - x1) / n1
        x = x1 + (np.arange(n1) + 0.5) * dx
        y = y1 + (np.arange(n2) + 0.5) * (y2 - y1) / n2
        z = z1 + (np.arange(n3) + 0.5) * (z2 - z1) / n3
        Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
        dV = dx * (y2 - y1) / n2 * (z2 - z1) / n3
        s = np.maximum(np.maximum(np.abs(X), np.abs(Y)), np.abs(Z))
        r = np.sqrt(X * X + Y * Y + Z * Z)
        if s.min() > SEDGES[-1] and r.min() > RBALL[-1]:
            continue
        k = np.digitize(s.ravel(), SEDGES) - 1
        ok = (k >= 0) & (k < len(shell_v))
        np.add.at(shell_v, k[ok], q.ravel()[ok] * dV)
        np.add.at(shell_w, k[ok], dV)
        for i, R in enumerate(RBALL):
            m = s < R
            ball_v[i] += q[m].sum() * dV
            ball_w[i] += m.sum() * dV
    return (shell_v / np.where(shell_w > 0, shell_w, np.nan), ball_v / ball_w, d["time"])


res = {}
for case in ("A", "B"):
    e_sh, e_ball, t = reduce(first(case, "tmunu"), "tmunu_E")
    h_sh, h_ball, _ = reduce(first(case, "con"), "con_H", absval=True)
    res[case] = {"time": t, "E_shell": e_sh.tolist(), "E_ball": e_ball.tolist(),
                 "H_shell": h_sh.tolist(), "H_ball": h_ball.tolist()}
smid = 0.5 * (SEDGES[1:] + SEDGES[:-1])
ratio = np.array(res["B"]["E_shell"]) / np.array(res["A"]["E_shell"])
steps = {}
for sf in (1.95, 3.9):
    lo = (smid >= sf - 0.25) & (smid < sf)
    hi = (smid >= sf) & (smid < sf + 0.25)
    steps[str(sf)] = {"ratio_below": float(np.nanmean(ratio[lo])), "ratio_above": float(np.nanmean(ratio[hi])),
                      "step": float(np.nanmean(ratio[hi]) - np.nanmean(ratio[lo]))}
res["summary"] = {"S_cube": RBALL,
                  "E_A_over_E_B_cube": (np.array(res["A"]["E_ball"]) / np.array(res["B"]["E_ball"])).tolist(),
                  "H_B_over_H_A_cube": (np.array(res["B"]["H_ball"]) / np.array(res["A"]["H_ball"])).tolist(),
                  "face_steps_EB_over_EA": steps}
json.dump(res, open(os.path.join(a.out, "ct_read.json"), "w"), indent=1)

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
for case, mk in (("A", "-"), ("B", "--")):
    ax[0].semilogy(smid, res[case]["E_shell"], mk, marker="o" if case == "A" else "x", ms=3, label=f"mesh {case}")
ax[0].set_xlabel("|x|_inf / M (cube shells of 0.125 M)")
ax[0].set_ylabel("deposited E at t = 0")
ax[0].legend()
ax[0].set_title("(a) deposited energy density")
ax[1].plot(smid, ratio, ".-")
for sf in (1.95, 3.9):
    ax[1].axvline(sf, color="grey", ls=":")
ax[1].axhline(1.0, color="k", lw=0.6)
ax[1].set_xlabel("|x|_inf / M")
ax[1].set_ylabel("E_B / E_A")
ax[1].set_title("(b) B over A; dotted: level faces")
ax[1].set_ylim(0.9, 1.1)
for case, mk in (("A", "-"), ("B", "--")):
    ax[2].semilogy(smid, np.abs(res[case]["H_shell"]), mk, marker="o" if case == "A" else "x", ms=3, label=f"mesh {case}")
ax[2].set_xlabel("|x|_inf / M")
ax[2].set_ylabel("<|con_H|> in the shell")
ax[2].legend()
ax[2].set_title("(c) Hamiltonian constraint at t = 0")
fig.tight_layout()
fig.savefig(os.path.join(a.out, "fig_ct.png"), dpi=130)
print(json.dumps(res["summary"], indent=1))
