#!/usr/bin/env python3
"""V-P1: the verifier's dump reader on an analytic field (journal entry 1).

    test_reader.py OUT [--exe /data/haiyangw/nrpic/.work/build_cpu_v07/src/athena]

Writes two decks (id = wave on a 16 x 12 x 8 periodic box of eight MeshBlocks, n = (1, 2, 3), amp = 0.01, test field,
quadratic potential), runs the release processor build to one dump at t = 0 in layout NRSFDMP1 (defaults) and in
NRSFDMP2 (dump_metric on, constraints off), reads both with vlib.read_fields and compares phi, Pi, chi, alpha with
phi0 + amp cos(k.(x - xmin)), pi0 + amp omega sin(k.(x - xmin)), 1, 1. Writes OUT/reader_test.json and
OUT/fig_reader_test.png (.pdf).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DECK = """<job>
basename  = rt
<mesh>
nghost    = 4
nx1       = 16
x1min     = 0.0
x1max     = 1.0
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = 12
x2min     = 0.0
x2max     = 0.75
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = 8
x3min     = 0.0
x3max     = 0.5
ix3_bc    = periodic
ox3_bc    = periodic
<meshblock>
nx1       = 8
nx2       = 6
nx3       = 4
<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = 0.01
ndiag      = 100
<z4c>
lapse_oplog     = 0.0
lapse_harmonic  = 0.0
lapse_advect    = 0.0
shift_Gamma     = 0.0
shift_eta       = 0.0
shift_advect    = 0.0
diss            = 0.0
damp_kappa1     = 0.0
damp_kappa2     = 0.0
<scalar_field>
couple      = false
potential   = quadratic
mass        = 2.0
hist_dcycle = 1
dump_dcycle = 0
dump_dt     = 0.01
{extra}
<problem>
pgen_name  = scalar_field
id         = wave
phi0       = 0.3
pi0        = -0.2
amp        = 0.01
n1         = 1
n2         = 2
n3         = 3
"""

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--exe", default="/data/haiyangw/nrpic/.work/build_cpu_v07/src/athena")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
res = dict(exe=a.exe)
phi0, pi0, amp, m = 0.3, -0.2, 0.01, 2.0
L = (1.0, 0.75, 0.5)
kv = [2 * np.pi * n / l for n, l in zip((1, 2, 3), L)]
omega = np.sqrt(sum(k * k for k in kv) + m * m)
figstyle.use_style()
fig, axs = plt.subplots(1, 3, figsize=(8.0, 2.6))
fig.subplots_adjust(left=0.07, right=0.98, bottom=0.18, top=0.88, wspace=0.45)
for lay, extra in (("NRSFDMP1", ""), ("NRSFDMP2", "dump_metric = true\ndump_constraints = false")):
    d = os.path.join(a.out, lay)
    os.makedirs(d, exist_ok=True)
    deck = os.path.join(d, "rt.athinput")
    open(deck, "w").write(DECK.format(extra=extra))
    r = subprocess.run([a.exe, "-i", deck, "-d", d], capture_output=True, text=True)
    open(os.path.join(d, "athena.out"), "w").write(r.stdout + r.stderr)
    if r.returncode != 0:
        raise SystemExit(f"athena failed for {lay}: {r.returncode}")
    path = os.path.join(d, "rt.sf.00000.dump")
    hdr = vlib.dump_header(path)
    f = vlib.read_fields(path, ["phi", "Pi", "chi", "alpha"], hdr)
    X = vlib.cell_centres(hdr)
    ph = kv[0] * X[0] + kv[1] * X[1] + kv[2] * X[2]
    phi_a = phi0 + amp * np.cos(ph)
    pi_a = pi0 + amp * omega * np.sin(ph)
    rr = dict(magic=hdr["magic"], names=hdr["names"], time=hdr["time"], nmb=hdr["nmb"], nx=hdr["nx"],
              shape=list(f["phi"].shape),
              err_phi=float(np.max(np.abs(f["phi"] - phi_a))), err_Pi=float(np.max(np.abs(f["Pi"] - pi_a))),
              err_chi=float(np.max(np.abs(f["chi"] - 1.0))), err_alpha=float(np.max(np.abs(f["alpha"] - 1.0))))
    # a block placed one block off along x (or a wrong axis order) gives an O(amp) error: the test can see it
    rr["err_phi_if_blocks_shifted_in_x"] = float(np.max(np.abs(np.roll(f["phi"], 8, axis=2) - phi_a)))
    rr["err_phi_if_y_reversed"] = float(np.max(np.abs(f["phi"][:, ::-1, :] - phi_a)))
    rr["holds"] = bool(rr["err_phi"] < 1e-13 and rr["err_Pi"] < 1e-13 and rr["err_chi"] == 0.0
                       and rr["err_alpha"] == 0.0)
    res[lay] = rr
    print(lay, json.dumps(rr), flush=True)
    if lay == "NRSFDMP2":
        k0 = 3
        im = axs[0].imshow(f["phi"][k0], origin="lower", extent=(0, 1, 0, 0.75), cmap="RdBu_r")
        axs[0].set_title(r"$\phi$ read, $z$ slice 3")
        axs[0].set_xlabel("$x$")
        axs[0].set_ylabel("$y$")
        fig.colorbar(im, ax=axs[0], fraction=0.046)
        im = axs[1].imshow((f["phi"] - phi_a)[k0], origin="lower", extent=(0, 1, 0, 0.75), cmap="RdBu_r")
        axs[1].set_title(r"$\phi_{\rm read}-\phi_{\rm exact}$")
        axs[1].set_xlabel("$x$")
        fig.colorbar(im, ax=axs[1], fraction=0.046)
    axs[2].plot(pi_a.ravel(), f["Pi"].ravel(), ".", ms=2, label=lay)
axs[2].set_xlabel(r"$\Pi$ exact")
axs[2].set_ylabel(r"$\Pi$ read")
axs[2].legend()
figstyle.save(fig, os.path.join(a.out, "fig_reader_test"))
res["holds"] = bool(res["NRSFDMP1"]["holds"] and res["NRSFDMP2"]["holds"])
json.dump(res, open(os.path.join(a.out, "reader_test.json"), "w"), indent=1)
print("V-P1 holds:", res["holds"])
