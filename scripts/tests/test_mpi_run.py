#!/usr/bin/env python3
"""Test of scripts/mpi_run.sh (several MPI ranks with mpirun or with srun; decision 0087
item 6, HANDOFF-DELTA.md section 8 item 4).

    python3 scripts/tests/test_mpi_run.py --mpi EXE --particles FILE --mpirun PROGRAM --out DIR
    python3 scripts/tests/test_mpi_run.py --out DIR                 (the fake part only)

Real part (an MPI processor build EXE of AthenaK, Open MPI's mpirun PROGRAM, two ranks; the
deck and the command line of the MPI smoke test of the releases,
tracks/core/analysis/release/mpi_smoke_v08.py, problems/tests/restart_outputs.athinput):
  A, A2  the smoke test's own command line, twice:
         PROGRAM --bind-to none -np 2 EXE -i deck -d DIR/<A|A2> particles/particle_file=FILE
  B      scripts/mpi_run.sh DIR/B deck particles/particle_file=FILE   with NP=2
  P5: every output file of A (logs and restart files apart, as in the smoke test) is in A2
  and in B with the same bytes. A2 is the control: where a two-rank run does not repeat
  itself, B cannot be judged in that file and the test says so.
Fake part (the fake Slurm of harness/tests/rc_fixture.py, a recorder in front of srun,
sbatch and a fake mpirun; a fake executable), P6: the launcher lines and
MPICH_GPU_SUPPORT_ENABLED are the ones written below for
  S1  srun inside a job, processor build        S2  no mpirun, outside a job, four cards
  S3  srun outside a job, processor build       S4  BATCH=1, four cards: the job and its step
  S5  mpirun, one card per rank (gpu_bind.sh)   S6  mpirun, processor build (the smoke line)
  S7  a restart file as input                   S8  refusals (NP=0, no launcher, no executable)
Writes DIR/summary.json and DIR/fig_mpi_run.{pdf,png}; exit status 0 if every expectation holds.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SD = os.path.join(REPO, "scripts")
DECK = os.path.join(REPO, "problems", "tests", "restart_outputs.athinput")
BIND = os.path.join(REPO, "tracks", "core", "analysis", "mpi", "gpu_bind.sh")
sys.path.insert(0, os.path.join(REPO, "harness", "tests"))
import rc_fixture as RC  # noqa: E402  (fake Slurm programs only)

STAMP = "20260101-000000"
RECORDER = r'''#!/usr/bin/python3 -I
import json, os, sys
D = "@DIR@"
a = sys.argv[1:]
rec = {"case": open(os.path.join(D, "case")).read().strip(), "what": "@WHAT@", "argv": a,
       "mpich": os.environ.get("MPICH_GPU_SUPPORT_ENABLED"), "in_job": os.environ.get("SLURM_JOB_ID") is not None}
with open(os.path.join(D, "calls.jsonl"), "a") as f:
    f.write(json.dumps(rec) + "\n")
if "@WHAT@" == "mpirun":          # drop the launcher's options, run the rest once
    two = {"--bind-to", "-np", "--map-by", "-x"}
    i = 0
    while i < len(a) and a[i].startswith("-"):
        i += 2 if a[i] in two else 1
    os.execv(a[i], a[i:])
os.execv("@REAL@", ["@REAL@"] + a)
'''
FAKE_DATE = """#!/bin/bash
if [[ $# -eq 1 && $1 == +%Y%m%d-%H%M%S ]]; then echo @STAMP@; else exec /usr/bin/date "$@"; fi
"""
SKIP = ("SLURM_", "SBATCH_", "NRPIC_", "ATHENA_", "CPU_", "MPI", "MPICH_", "OMPI_")
SKIP_NAMES = {"PARTITION", "CPUS", "TIME", "JOB_NAME", "GPU_REQUEST", "BATCH", "NP", "GPUS_PER_RANK", "SRUN_EXTRA"}


def write_exe(path, text):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, 0o755)


def clean_env():
    return {k: v for k, v in os.environ.items() if not k.startswith(SKIP) and k not in SKIP_NAMES}


def outputs(d):
    """Output files of a run, as the smoke test takes them: no logs, no restart files; here also
    without what the script adds beside athena's outputs (the copy of the deck, card samples, the
    job's own files)."""
    out = {}
    for p in glob.glob(os.path.join(d, "**", "*"), recursive=True):
        rel = os.path.relpath(p, d)
        if os.path.isdir(p) or rel.endswith(".log") or rel.startswith("rst") or rel.endswith(".gpumem.csv") \
                or rel == os.path.basename(DECK) or rel.startswith("slurm-"):
            continue
        out[rel] = p
    return out


def table(path):
    import numpy as np
    rows = []
    for ln in open(path, errors="replace"):
        if ln.strip() and not ln.startswith("#"):
            try:
                rows.append([float(v) for v in ln.split()])
            except ValueError:
                pass
    return np.array(rows)


def real_part(a, out, S, ch):
    pf = "particles/particle_file=" + os.path.abspath(a.particles)
    mpi = os.path.abspath(a.mpi)
    res = {}
    for name in ("A", "A2"):
        d = os.path.join(out, name)
        os.makedirs(d)
        cmd = [a.mpirun, "--bind-to", "none", "-np", "2", mpi, "-i", DECK, "-d", d, pf]
        t0 = time.time()
        with open(os.path.join(d, "athena.log"), "w") as f:
            rc = subprocess.run(cmd, cwd=d, stdout=f, stderr=subprocess.STDOUT, env=clean_env()).returncode
        res[name] = {"rc": rc, "cmd": cmd, "wall_s": round(time.time() - t0, 1)}
    d = os.path.join(out, "B")
    env = dict(clean_env(), ATHENA_EXE=mpi, NP="2", MPIRUN=a.mpirun)
    t0 = time.time()
    r = subprocess.run(["bash", os.path.join(SD, "mpi_run.sh"), d, DECK, pf], env=env, cwd=out,
                       capture_output=True, text=True)
    log = open(os.path.join(d, "athena.log")).read() if os.path.exists(os.path.join(d, "athena.log")) else ""
    cmdline = next((ln for ln in log.splitlines() if ln.startswith("# cmd: ")), "")
    res["B"] = {"rc": r.returncode, "wall_s": round(time.time() - t0, 1), "cmd_line_of_the_log": cmdline,
                "tail": (r.stdout + r.stderr)[-600:]}
    fa, fa2, fb = outputs(os.path.join(out, "A")), outputs(os.path.join(out, "A2")), outputs(os.path.join(out, "B"))
    rd = lambda p: open(p, "rb").read()
    files = {}
    for k in sorted(fa):
        files[k] = {"bytes": os.path.getsize(fa[k]),
                    "A2_equal": k in fa2 and rd(fa[k]) == rd(fa2[k]), "B_equal": k in fb and rd(fa[k]) == rd(fb[k])}
    nrst = {n: len(glob.glob(os.path.join(out, n, "rst", "*.rst"))) for n in ("A", "A2", "B")}
    res.update(files=files, extra_files_in_B=sorted(set(fb) - set(fa)), restart_files=nrst)
    S["real"] = res
    na2 = sum(not v["A2_equal"] for v in files.values())
    nb = sum(not v["B_equal"] for v in files.values())
    undecided = [k for k, v in files.items() if not v["A2_equal"]]
    refuting = [k for k, v in files.items() if v["A2_equal"] and not v["B_equal"]]
    ch["P5: the three runs end with status 0 (A %d, A2 %d, B %d)" % (res["A"]["rc"], res["A2"]["rc"], res["B"]["rc"])] = (
        res["A"]["rc"] == res["A2"]["rc"] == res["B"]["rc"] == 0)
    ch["P5 control: the smoke line repeats itself byte for byte on two ranks, %d of %d files" % (
        len(files) - na2, len(files))] = len(files) > 0 and na2 == 0
    ch["P5: scripts/mpi_run.sh writes the bytes of the smoke line, %d of %d files (differing where the control "
       "holds: %s; not decidable: %s)" % (len(files) - nb, len(files), refuting, undecided)] = (
        len(files) > 0 and not refuting and not undecided)
    ch["P5: B has no output file that A has not (%s), and as many restart files (%s)" % (
        res["extra_files_in_B"], nrst)] = not res["extra_files_in_B"] and nrst["A"] == nrst["B"] == nrst["A2"] > 0
    want = "# cmd: %s --bind-to none -np 2 %s -i %s -d %s %s" % (a.mpirun, mpi, DECK, d, pf)
    ch["P5: the launcher line in B's log is the smoke line"] = cmdline == want
    return files


def fake_part(out, S, ch):
    w = os.path.join(out, "fake")
    fb, st = os.path.join(w, "fakebin"), os.path.join(w, "slurmstate")
    os.makedirs(fb)
    os.makedirs(st)
    for fn, text in (("sbatch", RC.FAKE_SBATCH), ("squeue", RC.FAKE_SQUEUE), ("srun", RC.FAKE_SRUN),
                     ("nvidia-smi", RC.FAKE_NVSMI)):
        write_exe(os.path.join(fb, fn + (".real" if fn in ("sbatch", "srun") else "")), text.replace("@STATE@", st))
    for fn in ("sbatch", "srun", "mpirun"):
        write_exe(os.path.join(fb, fn), RECORDER.replace("@WHAT@", fn).replace("@DIR@", w)
                  .replace("@REAL@", os.path.join(fb, fn + ".real")))
    write_exe(os.path.join(fb, "date"), FAKE_DATE.replace("@STAMP@", STAMP))
    exe = os.path.join(w, "athena_mpi")
    write_exe(exe, RC.FAKE_ATHENA)
    deck = os.path.join(w, "deck.athinput")
    open(deck, "w").write("<job>\nbasename = fake\n<output1>\nfile_type = hst\ndt = 1.0\n")
    rst = os.path.join(w, "fake.00003.rst")
    open(rst, "w").write("rst3\n")
    env0 = dict(clean_env(), ATHENA_EXE=exe, OMP_NUM_THREADS="1")
    env0["PATH"] = fb + os.pathsep + env0["PATH"]
    mpirun = os.path.join(fb, "mpirun")
    script = os.path.join(SD, "mpi_run.sh")
    R, X = {}, {}

    def run(case, args, env):
        open(os.path.join(w, "case"), "w").write(case)
        r = subprocess.run(["bash", script] + args, env=dict(env0, **env), cwd=w, capture_output=True, text=True, timeout=90)
        t0 = time.time()                       # a job of the fake sbatch runs in the background
        while time.time() - t0 < 60:
            jobs = [j for j in os.listdir(st) if j.isdigit()]
            if all(os.path.exists(os.path.join(st, j, "end")) for j in jobs):
                break
            time.sleep(0.2)
        R[case] = {"rc": r.returncode, "out": (r.stdout + r.stderr)[-600:]}

    def got(case):
        return [(r["what"], r["argv"], r["mpich"]) for r in map(json.loads, open(os.path.join(w, "calls.jsonl")))
                if r["case"] == case]

    card = dict(GPUS_PER_RANK="1", NP="4", CPUS="16", PARTITION="gpuA100x4",
                SLURM_EXTRA="--account=abc-delta-gpu --mem=240g", CPU_SLURM_EXTRA="--account=WRONG-cpu")
    d = w + "/S1"
    run("S1", [d, deck], dict(MPI_LAUNCH="srun", SLURM_JOB_ID="4242", SLURM_EXTRA="--account=WRONG"))
    X["S1"] = [("srun", ["-n", "2", "-c", "1", exe, "-i", deck, "-d", d], "0")]
    d = w + "/S2"
    run("S2", [d, deck, "time/nlim=20"], dict(card, MPIRUN="no_such_mpirun", SRUN_EXTRA="--gpu-bind=verbose,per_task:1"))
    X["S2"] = [("srun", ["-p", "gpuA100x4", "-t", "00:30:00", "-J", "athena-mpi", "--account=abc-delta-gpu", "--mem=240g",
                         "-n", "4", "-c", "16", "--gpus-per-task=1", "--gpu-bind=verbose,per_task:1",
                         exe, "-i", deck, "-d", d, "time/nlim=20"], "1")]
    d = w + "/S3"
    run("S3", [d, deck], dict(MPI_LAUNCH="srun", CPU_SLURM_EXTRA="--account=abc-delta-cpu --mem=32g", TIME="00:10:00",
                              SLURM_EXTRA="--account=WRONG-gpu", MPICH_GPU_SUPPORT_ENABLED="1"))
    X["S3"] = [("srun", ["-p", "cpu", "-t", "00:10:00", "-J", "athena-mpi", "--account=abc-delta-cpu", "--mem=32g",
                         "-n", "2", "-c", "1", exe, "-i", deck, "-d", d], "0")]
    d = w + "/S4"
    run("S4", [d, deck], dict(card, BATCH="1", MPI_LAUNCH="srun", TIME="47:45:00", JOB_NAME="box512"))
    snap = f"{d}/athena.{STAMP}.exe"
    X["S4"] = [("sbatch", ["--parsable", "-p", "gpuA100x4", "-n", "4", "-c", "16", "--gpus-per-task=1", "-t", "47:45:00",
                           "-J", "box512", "-o", d + "/slurm-%j.out", "--account=abc-delta-gpu", "--mem=240g",
                           f"--export=ALL,BATCH=0,ATHENA_EXE={snap},NRPIC_SCRIPTS={SD},MPI_LAUNCH=srun",
                           script, d, deck], None),
               ("srun", ["-n", "4", "-c", "16", "--gpus-per-task=1", snap, "-i", deck, "-d", d], "1")]
    d = w + "/S5"
    run("S5", [d, deck], dict(GPUS_PER_RANK="1", MPIRUN=mpirun, MPIRUN_EXTRA="--map-by :OVERSUBSCRIBE"))
    X["S5"] = [("mpirun", ["--bind-to", "none", "-np", "2", "--map-by", ":OVERSUBSCRIBE", BIND, exe, "-i", deck, "-d", d], None)]
    d = w + "/S6"
    run("S6", [d, deck, "particles/particle_file=/abs/p.nrp"], dict(MPIRUN=mpirun))
    X["S6"] = [("mpirun", ["--bind-to", "none", "-np", "2", exe, "-i", deck, "-d", d, "particles/particle_file=/abs/p.nrp"], None)]
    d = w + "/S7"
    run("S7", [d, rst], dict(MPIRUN=mpirun, NP="3"))
    X["S7"] = [("mpirun", ["--bind-to", "none", "-np", "3", exe, "-r", rst, "-d", d], None)]
    run("S8a", [w + "/S8a", deck], dict(MPIRUN=mpirun, NP="0"))
    run("S8b", [w + "/S8b", deck], dict(MPI_LAUNCH="mpirun", MPIRUN="no_such_mpirun"))
    run("S8c", [w + "/S8c", deck], dict(MPIRUN=mpirun, ATHENA_EXE=""))
    T = {}
    for c in X:
        g = got(c)
        T[c] = {"got": g, "want": [list(x) for x in X[c]], "rc": R[c]["rc"],
                "as_expected": [list(x) for x in g] == [list(x) for x in X[c]] and R[c]["rc"] == 0}
        ch[f"P6 {c}: {len(g)} launcher calls, the lines and MPICH_GPU_SUPPORT_ENABLED written beforehand"] = T[c]["as_expected"]
    ch["P6 S4: the step of the job ran to the footer of the log (exit=0)"] = (
        os.path.exists(w + "/S4/athena.log") and "# exit=0" in open(w + "/S4/athena.log").read())
    ch["P6 S8: NP=0, a missing mpirun with MPI_LAUNCH=mpirun and no executable are refused, nothing launched"] = (
        all(R[c]["rc"] != 0 and not got(c) for c in ("S8a", "S8b", "S8c")) and "NP='0'" in R["S8a"]["out"]
        and "no program 'no_such_mpirun'" in R["S8b"]["out"] and "set ATHENA_EXE" in R["S8c"]["out"])
    S["fake"] = {"cases": T, "runs": R}
    return T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mpi", help="MPI processor build of AthenaK (omit: fake part only)")
    ap.add_argument("--particles", help="particle file of problems/tests/restart_outputs.athinput")
    ap.add_argument("--mpirun", default="mpirun")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=False)
    S, ch = {}, {}
    T = fake_part(out, S, ch)
    files = real_part(a, out, S, ch) if a.mpi else None
    S["checks"] = ch
    S["verdict"] = "PASS" if all(ch.values()) else "FAIL"
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
        f.write("\n")
    for k, v in ch.items():
        print("%-150s %s" % (k[:150], "held" if v else "FAILED"))

    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    import numpy as np
    fs.use_style()
    blue, orange = fs.SERIES[0], fs.SERIES[1]
    fig, axs = plt.subplots(1, 3, figsize=(8.4, 4.4), gridspec_kw=dict(width_ratios=[1.2, 1.15, 0.55]))
    fig.subplots_adjust(left=0.19, right=0.985, bottom=0.13, top=0.90, wspace=0.62)
    ax = axs[0]
    if files:
        names = list(files)
        for i, k in enumerate(names):
            for j, key in enumerate(("A2_equal", "B_equal")):
                ax.plot(j, i, "s", ms=11, color=blue if files[k][key] else orange, alpha=0.85)
                ax.text(j, i, "=" if files[k][key] else "x", ha="center", va="center", fontsize=7, color="white")
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["smoke line again\n= smoke line", "mpi_run.sh\n= smoke line"], fontsize=6.5)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(["%s (%d B)" % (k, files[k]["bytes"]) for k in names], fontsize=5.5)
        ax.set_xlim(-0.6, 1.6)
        ax.set_ylim(len(names) - 0.5, -0.5)
        ax.set_title("two ranks, byte comparison per file", fontsize=8)
        ax = axs[1]
        for name, col, ls, mk, lab in (("A", fs.PAL["blue"], "-", "o", "smoke line"), ("A2", fs.PAL["red"], "--", "", "smoke line again"),
                                       ("B", fs.PAL["green"], "none", "x", "scripts/mpi_run.sh")):
            p = os.path.join(out, name, "rso.cons.hst")
            if os.path.exists(p):
                t = table(p)
                ax.plot(t[:, 0], np.abs(t[:, 1]), color=col, ls=ls, marker=mk, ms=3.5, label=lab)
        ax.set_yscale("log")
        ax.set_xlabel("t")
        ax.set_ylabel("|column 2 of rso.cons.hst|", fontsize=8)
        ax.tick_params(axis="both", which="both", labelsize=6.5)
        ax.legend(loc="best", fontsize=6.5)
        ax.set_title("the conservation record of the three runs", fontsize=8)
    else:
        for ax in axs[:2]:
            ax.text(0.5, 0.5, "real part not run", ha="center", va="center", transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
    ax = axs[2]
    cs = list(T)
    for i, c in enumerate(cs):
        ax.plot(0, i, "s", ms=13, color=blue if T[c]["as_expected"] else orange, alpha=0.85)
        ax.text(0, i, str(len(T[c]["got"])), ha="center", va="center", fontsize=7, color="white")
    ax.set_xticks([0])
    ax.set_xticklabels(["launcher lines\nas written"], fontsize=6.5)
    ax.set_yticks(range(len(cs)))
    ax.set_yticklabels(cs, fontsize=7)
    ax.set_xlim(-0.6, 0.6)
    ax.set_ylim(len(cs) - 0.5, -0.5)
    ax.set_title("fake Slurm", fontsize=8)
    fs.save(fig, os.path.join(out, "fig_mpi_run"))
    plt.close(fig)
    print("TEST", S["verdict"])
    return 0 if S["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
