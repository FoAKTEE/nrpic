"""Both sectors at once: the example deck of the option against its twin without it
(entry 10 of JOURNAL-kick-order2.md).

    python3 k2_example.py <out directory> [executable]

Runs problems/scalar/usr_stochastic_consistent.athinput (noise_kick_consistent = true) and
problems/scalar/usr_stochastic_tensor.athinput (option absent) with the same executable
(default: the processor build of branch core/kick-order2, or K2_EXE) to t = 1.26 with a
dump every 0.1, from the directory of the decks (their mode files are named relatively),
and compares the momentum diagnostic and the fields of the dumps.
"""
import concurrent.futures
import glob
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import figstyle as fs          # noqa: E402
import k2_tensor as kt                    # noqa: E402

DECKS = {"with": "usr_stochastic_consistent.athinput", "without": "usr_stochastic_tensor.athinput"}
OVER = ["time/tlim=1.26", "scalar_field/dump_dt=0.1"]


def run(name, out, exe):
    rundir = os.path.join(out, name)
    os.makedirs(rundir, exist_ok=True)
    t0 = time.time()
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        proc = subprocess.run([exe, "-i", DECKS[name]] + OVER + ["-d", rundir],
                              cwd=os.path.join(REPO, "problems", "scalar"), stdout=log,
                              stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="1"))
    return name, proc.returncode, round(time.time() - t0, 1)


def rms(a):
    return float(np.sqrt((a**2).mean()))


def main():
    out = sys.argv[1]
    exe = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.environ.get(
        "K2_EXE", os.path.join(REPO, ".work", "build_cpu_nt", "src", "athena")))
    os.makedirs(out, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(lambda n: run(n, out, exe), DECKS))
    for n, rc, w in res:
        print(n, "exit", rc, "wall", w, "s")
    if any(rc != 0 for _, rc, _ in res):
        sys.exit(1)
    d = {n: [sf.read_dump(f) for f in sorted(glob.glob(os.path.join(out, n, "*.sf.?????.dump")))]
         for n in DECKS}
    rows = []
    for dw, do in zip(d["with"], d["without"]):
        assert dw["cycle"] == do["cycle"]
        row = dict(time=float(dw["time"]), cycle=int(dw["cycle"]))
        for n, dd in (("with", dw), ("without", do)):
            _, _, mm = kt.dump_fields(dd)
            row["finite_" + n] = bool(all(np.isfinite(v).all() for v in dd["fields"].values()))
            row["M_" + n] = float(np.sqrt((mm**2).sum(axis=0).mean()))
            m0 = mm - mm.mean(axis=(1, 2, 3), keepdims=True)
            row["M0_" + n] = float(np.sqrt((m0**2).sum(axis=0).mean()))
            h = dd["fields"]["H"]
            row["H0_" + n] = rms(h - h.mean())
        fw, fo = dw["fields"], do["fields"]
        for key in ("phi", "K", "chi", "gxy"):
            den = rms(fo[key] - fo[key].mean())
            row["rel_" + key] = rms(fw[key] - fo[key])/den if den > 0 else 0.0
        rows.append(row)
    with open(os.path.join(out, "k2_example.json"), "w") as fp:
        json.dump(dict(rows=rows, exe=exe, runs=[dict(name=n, exit=rc, wall_s=w)
                                                 for n, rc, w in res]), fp, indent=1)
    print("  time   rms M with  without  ratio | without box mean: with  without  ratio |"
          " rms H: with  without | rel. change of phi  K  chi  gt_xy")
    for r in rows:
        print("%6.3f  %.3e  %.3e  %.3f | %.3e  %.3e  %.3f | %.3e  %.3e | %.2e  %.2e  %.2e"
              "  %.2e" % (r["time"], r["M_with"], r["M_without"],
                          r["M_with"]/r["M_without"], r["M0_with"], r["M0_without"],
                          r["M0_with"]/r["M0_without"], r["H0_with"], r["H0_without"],
                          r["rel_phi"], r["rel_K"], r["rel_chi"], r["rel_gxy"]))
    fs.use_style()
    import matplotlib.pyplot as plt
    t = np.array([r["time"] for r in rows])
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH*1.5, 3.4))
    ax = axs[0]
    ax.semilogy(t, [r["M_without"] for r in rows], "o-", color="k", label="option absent")
    ax.semilogy(t, [r["M_with"] for r in rows], "s-", color=fs.PAL["blue"],
                label="noise_kick_consistent")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms $M_a$, both sectors, one run")
    ax.legend(fontsize=7)
    ax = axs[1]
    ax.semilogy(t, [r["H0_without"] for r in rows], "o-", color="k", label="option absent")
    ax.semilogy(t, [r["H0_with"] for r in rows], "s-", color=fs.PAL["blue"],
                label="noise_kick_consistent")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms $H - \langle H\rangle$")
    ax.legend(fontsize=7)
    ax = axs[2]
    for key, lab, col in (("phi", r"$\phi$", "blue"), ("gxy", r"$\tilde\gamma_{xy}$", "red"),
                          ("K", r"$K$", "green"), ("chi", r"$\chi$", "yellow")):
        ax.semilogy(t[1:], [max(r["rel_" + key], 1e-18) for r in rows[1:]], "o-",
                    color=fs.PAL[col], label=lab)
    ax.set_xlabel(r"$t$")
    ax.set_ylabel("rel. rms change of the perturbation")
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_k2_example"))
    plt.close(fig)


if __name__ == "__main__":
    main()
