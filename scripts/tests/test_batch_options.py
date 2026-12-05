#!/usr/bin/env python3
"""Options of the batch system in scripts/gpu_run.sh, gpu_batch.sh, submit_chain.sh and
cpu_run.sh: the argument lists before and after the change for the port to NCSA Delta
(decision 0087 item 6; HANDOFF-DELTA.md section 8 item 2), without Slurm and without AthenaK.

    python3 scripts/tests/test_batch_options.py --base REV --out DIR

REV is the commit whose scripts are "today" (read with git show into DIR/base/). The scripts
of REV, the scripts of this checkout and a mutant of the latter run one after the other in the
SAME directory DIR/w (moved aside to DIR/w_<phase> afterwards), so every path in an argument
list is the same string in each phase; a fake `date` answers the one format that enters a
file name (athena.<stamp>.log) with a constant. Slurm is the fake of harness/tests/rc_fixture.py
(its sbatch starts the job at once in the background, its srun runs the command, its
nvidia-smi fails); a recorder in front of sbatch and srun appends every argument list, and
the SBATCH_* and MPICH_* variables it sees, to DIR/calls.jsonl.

Part 1 (the hard condition): with none of the new variables set, every sbatch and srun
argument list is string for string that of REV, and so is chain/config.sh:
  A  gpu_run.sh BATCH=1, defaults            B  gpu_run.sh blocking (srun), defaults
  C  as A, D as B, with PARTITION, CPUS, TIME, JOB_NAME, SLURM_EXTRA and an athena argument
  E  gpu_run.sh blocking with a restart file as input
  F  gpu_batch.sh, two runs, defaults        G  gpu_batch.sh with PARTITION, TIME, JOB_NAME
  H  submit_chain.sh, defaults: start and the hand-over from inside the job
  I  submit_chain.sh with PARTITION, CPUS, SLURM_TIME, JOB_NAME, SLURM_EXTRA, KEEP_RST and
     SBATCH_ACCOUNT, SBATCH_MEM_PER_NODE in the caller's environment (removed before sbatch)
  J  gpu_run.sh BATCH=1 with SBATCH_ACCOUNT in the caller's environment (left, as in REV)
  K  cpu_run.sh where it is called: no sbatch, no srun
Control: the mutant (default card request --gpus-per-node=1) must differ in A, B, F, H;
otherwise this test could not fail.

Part 2 (the new variables; expected lists written out below): GPU_REQUEST in the three
scripts (one word, two words, none), CPUS and SLURM_EXTRA in gpu_batch.sh, a chain that
keeps GPU_REQUEST in config.sh and reads it from there in the hand-over whatever the job's
environment says, and cpu_run.sh through srun and sbatch (CPU_LAUNCH).

Writes DIR/summary.json and DIR/fig_batch_options.{pdf,png}; exit status 0 if every
expectation holds.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "harness", "tests"))
import rc_fixture as RC  # noqa: E402  (fake Slurm programs only; make_repo is not used)

NAMES = ("gpu_run.sh", "gpu_batch.sh", "submit_chain.sh", "_athena_job.sh", "cpu_run.sh", "omp_places.py")
STAMP = "20260101-000000"

RECORDER = r'''#!/usr/bin/python3 -I
# records the argument list (and SBATCH_*, MPICH_* of the environment), then runs the fake
import json, os, sys
D = "@DIR@"
rd = lambda n: open(os.path.join(D, n)).read().strip()
rec = {"phase": rd("phase"), "case": rd("case"), "what": "@WHAT@", "argv": sys.argv[1:],
       "env": {k: v for k, v in sorted(os.environ.items()) if k.startswith(("SBATCH_", "MPICH_"))},
       "slurm_extra": os.environ.get("SLURM_EXTRA")}
with open(os.path.join(D, "calls.jsonl"), "a") as f:
    f.write(json.dumps(rec) + "\n")
if "@WHAT@" == "sbatch" and os.environ.get("FAKE_INERT") == "1":   # a job id, no job
    p = os.path.join(D, "inert_count")
    n = int(open(p).read()) + 1 if os.path.exists(p) else 9000
    open(p, "w").write(str(n))
    print(n)
    sys.exit(0)
os.execv("@REAL@", ["@REAL@"] + sys.argv[1:])
'''

FAKE_DATE = """#!/bin/bash
# constant for the stamp of a log name; the real date for everything else
if [[ $# -eq 1 && $1 == +%Y%m%d-%H%M%S ]]; then echo @STAMP@; else exec /usr/bin/date "$@"; fi
"""

DECK_RST = "<job>\nbasename = fake\n<output1>\nfile_type = rst\ndt = 1.0\n"
DECK_PLAIN = "<job>\nbasename = fake\n<output1>\nfile_type = hst\ndt = 1.0\n"
SKIP_ENV = ("SLURM_", "SBATCH_", "NRPIC_QUEUE_", "MAX_", "PROC_NAME", "ATHENA_", "KEEP_RST", "CPU_", "MPI")
SKIP_NAMES = {"PARTITION", "CPUS", "TIME", "JOB_NAME", "GPU_REQUEST", "BATCH", "THREADS", "PLACES", "BIND",
              "CHECK_CMD", "NP", "GPUS_PER_RANK", "SRUN_EXTRA", "FAKE_INERT"}


def write_exe(path, text):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, 0o755)


class Bench:
    """One phase: DIR/w with the scripts under test, the fake programs and the cases' directories."""

    def __init__(self, out, phase, script_src, mutate=False):
        self.out, self.phase = out, phase
        self.w = os.path.join(out, "w")
        os.makedirs(self.w, exist_ok=False)
        self.sd = os.path.join(self.w, "scripts")
        self.fb = os.path.join(self.w, "fakebin")
        self.st = os.path.join(self.w, "slurmstate")
        for d in (self.sd, self.fb, self.st):
            os.makedirs(d)
        for n in NAMES:
            src = os.path.join(script_src, n)
            if not os.path.exists(src):
                continue
            text = open(src).read()
            if mutate:
                text = text.replace("--gres=gpu:1}", "--gpus-per-node=1}")
            write_exe(os.path.join(self.sd, n), text)
        for fn, text in (("sbatch", RC.FAKE_SBATCH), ("squeue", RC.FAKE_SQUEUE), ("sacct", RC.FAKE_SACCT),
                         ("scancel", RC.FAKE_SCANCEL), ("srun", RC.FAKE_SRUN), ("nvidia-smi", RC.FAKE_NVSMI)):
            write_exe(os.path.join(self.fb, fn + (".real" if fn in ("sbatch", "srun") else "")),
                      text.replace("@STATE@", self.st))
        for fn in ("sbatch", "srun"):
            write_exe(os.path.join(self.fb, fn), RECORDER.replace("@WHAT@", fn).replace("@DIR@", out)
                      .replace("@REAL@", os.path.join(self.fb, fn + ".real")))
        write_exe(os.path.join(self.fb, "date"), FAKE_DATE.replace("@STAMP@", STAMP))
        self.exe = os.path.join(self.w, "athena")
        write_exe(self.exe, RC.FAKE_ATHENA)
        self.deck_rst = os.path.join(self.w, "deck_rst.athinput")
        self.deck = os.path.join(self.w, "deck_plain.athinput")
        open(self.deck_rst, "w").write(DECK_RST)
        open(self.deck, "w").write(DECK_PLAIN)
        os.makedirs(os.path.join(self.w, "in"))
        self.rst = os.path.join(self.w, "in", "fake.00007.rst")
        open(self.rst, "w").write("rst7\n")
        open(os.path.join(out, "phase"), "w").write(phase)
        env = {k: v for k, v in os.environ.items() if not k.startswith(SKIP_ENV) and k not in SKIP_NAMES}
        env.update(PATH=self.fb + os.pathsep + env["PATH"], ATHENA_EXE=self.exe, OMP_NUM_THREADS="1")
        self.env = env

    def wait_jobs(self, timeout=90):
        t0 = time.time()
        while time.time() - t0 < timeout:
            jobs = sorted(j for j in os.listdir(self.st) if j.isdigit())
            if all(os.path.exists(os.path.join(self.st, j, "end")) for j in jobs):
                time.sleep(0.5)       # a job may submit its successor just before it ends
                if sorted(j for j in os.listdir(self.st) if j.isdigit()) == jobs:
                    return True
            time.sleep(0.2)
        return False

    def run(self, case, script, args, env=None, chain=None, timeout=90):
        open(os.path.join(self.out, "case"), "w").write(case)
        r = subprocess.run(["bash", os.path.join(self.sd, script)] + args, env=dict(self.env, **(env or {})),
                           cwd=self.w, capture_output=True, text=True, timeout=timeout)
        ok = self.wait_jobs(timeout)
        res = {"rc": r.returncode, "out": (r.stdout + r.stderr)[-1500:], "jobs_ended": ok}
        if chain:
            c = os.path.join(chain, "chain")
            t0 = time.time()
            while time.time() - t0 < timeout and env and env.get("FAKE_INERT") != "1":
                s = open(os.path.join(c, "STATUS")).read().strip() if os.path.exists(os.path.join(c, "STATUS")) else ""
                if s in ("DONE", "FAILED", "STOPPED"):
                    break
                time.sleep(0.2)
            res["jobs_ended"] = self.wait_jobs(timeout)
            res["chain_status"] = open(os.path.join(c, "STATUS")).read().strip()
            res["config"] = open(os.path.join(c, "config.sh")).read()
        return res

    def close(self):
        self.wait_jobs()
        os.rename(self.w, os.path.join(self.out, "w_" + self.phase))


def calls(out, phase, case):
    rows = []
    p = os.path.join(out, "calls.jsonl")
    if os.path.exists(p):
        for ln in open(p):
            r = json.loads(ln)
            if r["phase"] == phase and r["case"] == case:
                rows.append({k: r[k] for k in ("what", "argv", "env", "slurm_extra")})
    return rows


TODAY = dict(PARTITION="gpuA100x4", CPUS="16", TIME="00:20:00", JOB_NAME="first",
             SLURM_EXTRA="--account=abc-delta-gpu --mem=60g")
CHAIN = dict(ATHENA_WALL="00:01:00", MAX_SEGMENTS="3")


def part1(b):
    """The cases with none of the new variables set; returns {case: result}."""
    w, R = b.w, {}
    R["A"] = b.run("A", "gpu_run.sh", [w + "/A", b.deck], dict(BATCH="1"))
    R["B"] = b.run("B", "gpu_run.sh", [w + "/B", b.deck])
    R["C"] = b.run("C", "gpu_run.sh", [w + "/C", b.deck, "time/nlim=20"], dict(TODAY, BATCH="1"))
    R["D"] = b.run("D", "gpu_run.sh", [w + "/D", b.deck, "time/nlim=20"], TODAY)
    R["E"] = b.run("E", "gpu_run.sh", [w + "/E", b.rst])
    for c, env in (("F", {}), ("G", dict(PARTITION="gpuA100x4", TIME="00:20:00", JOB_NAME="list"))):
        lst = os.path.join(w, c + ".list")
        open(lst, "w").write(f"{w}/{c}/r1 {b.deck}\n{w}/{c}/r2 {b.deck} time/nlim=3\n")
        R[c] = b.run(c, "gpu_batch.sh", [lst], env)
    R["H"] = b.run("H", "submit_chain.sh", [w + "/H", b.deck_rst], CHAIN, chain=w + "/H")
    R["I"] = b.run("I", "submit_chain.sh", [w + "/I", b.deck_rst, "time/tlim=9"],
                   dict(CHAIN, PARTITION="gpuA100x4", CPUS="16", SLURM_TIME="47:45:00", JOB_NAME="chainI",
                        SLURM_EXTRA="--account=abc-delta-gpu --mem=60g", KEEP_RST="2",
                        SBATCH_ACCOUNT="abc-delta-gpu", SBATCH_MEM_PER_NODE="60G"), chain=w + "/I")
    R["J"] = b.run("J", "gpu_run.sh", [w + "/J", b.deck], dict(BATCH="1", SBATCH_ACCOUNT="abc-delta-gpu"))
    R["K"] = b.run("K", "cpu_run.sh", [w + "/K", b.deck], dict(THREADS="1", PLACES="none"))
    return R


def part2(b):
    """The new variables, with the argument lists expected for each; returns (results, expected)."""
    w, sd, R, X = b.w, b.sd, {}, {}
    job = sd + "/_athena_job.sh"

    def tail(d, deck, *extra, snap=True):          # what gpu_run.sh hands to _athena_job.sh
        exe = f"{d}/athena.{STAMP}.exe" if snap else b.exe
        return [job, d, f"{d}/athena.{STAMP}.log", exe, "-i", deck, "-d", d] + list(extra)

    acct = ["--account=abc-delta-gpu", "--mem=60g"]
    d = w + "/N1"
    R["N1"] = b.run("N1", "gpu_run.sh", [d, b.deck, "time/nlim=20"],
                    dict(TODAY, BATCH="1", GPU_REQUEST="--gpus-per-node=1"))
    X["N1"] = [("sbatch", ["--parsable", "-p", "gpuA100x4", "--gpus-per-node=1", "-c", "16", "-t", "00:20:00",
                           "-J", "first", "-o", d + "/slurm-%j.out"] + acct + tail(d, b.deck, "time/nlim=20"))]
    d = w + "/N2"
    R["N2"] = b.run("N2", "gpu_run.sh", [d, b.deck, "time/nlim=20"], dict(TODAY, GPU_REQUEST="--gpus-per-node=1"))
    X["N2"] = [("srun", ["-p", "gpuA100x4", "--gpus-per-node=1", "-c", "16", "-t", "00:20:00", "-J", "first"]
                + acct + tail(d, b.deck, "time/nlim=20", snap=False))]
    d = w + "/N3"
    R["N3"] = b.run("N3", "gpu_run.sh", [d, b.deck], dict(GPU_REQUEST="none"))
    X["N3"] = [("srun", ["-p", "preempt", "-c", "1", "-t", "00:30:00", "-J", "athena"] + tail(d, b.deck, snap=False))]
    d = w + "/N4"
    R["N4"] = b.run("N4", "gpu_run.sh", [d, b.deck], dict(GPU_REQUEST="--gpus=1 --gpu-bind=closest"))
    X["N4"] = [("srun", ["-p", "preempt", "--gpus=1", "--gpu-bind=closest", "-c", "1", "-t", "00:30:00",
                         "-J", "athena"] + tail(d, b.deck, snap=False))]
    # gpu_batch.sh: CPUS, SLURM_EXTRA, GPU_REQUEST; the runs in the job see no card (the fake nvidia-smi
    # fails) and open a step with the CPUS and GPU_REQUEST the job inherited. SLURM_EXTRA is not in that
    # step HERE: the fake sbatch of rc_fixture.py drops every SLURM_* variable from the job's environment,
    # SLURM_EXTRA among them (a real sbatch hands the caller's environment on); the recorder notes whether
    # each call saw the variable, and the check below tests exactly that
    lst = w + "/N5.list"
    open(lst, "w").write(f"{w}/N5/r1 {b.deck}\n")
    R["N5"] = b.run("N5", "gpu_batch.sh", [lst], dict(PARTITION="gpuA100x4", CPUS="16", GPU_REQUEST="--gpus-per-node=1",
                                                       SLURM_EXTRA="--account=abc-delta-gpu --mem=60g"))
    d = w + "/N5/r1"
    X["N5"] = [("sbatch", ["--parsable", "-p", "gpuA100x4", "--gpus-per-node=1", "-c", "16", "-t", "00:45:00",
                           "-J", "batch", "-o", lst + ".slurm-%j.out"] + acct
                + [f"--export=ALL,ATHENA_EXE={lst}.exe,NRPIC_SCRIPTS={sd}", sd + "/gpu_batch.sh", lst]),
               ("srun", ["-p", "gpuA100x4", "--gpus-per-node=1", "-c", "16", "-t", "00:30:00", "-J", "athena"]
                + [job, d, f"{d}/athena.{STAMP}.log", lst + ".exe", "-i", b.deck, "-d", d])]
    lst = w + "/N6.list"
    open(lst, "w").write(f"{w}/N6/r1 {b.deck}\n")
    R["N6"] = b.run("N6", "gpu_batch.sh", [lst], dict(CPUS="4"))
    d = w + "/N6/r1"
    X["N6"] = [("sbatch", ["--parsable", "-p", "preempt", "--gres=gpu:1", "-c", "4", "-t", "00:45:00", "-J", "batch",
                           "-o", lst + ".slurm-%j.out", f"--export=ALL,ATHENA_EXE={lst}.exe,NRPIC_SCRIPTS={sd}",
                           sd + "/gpu_batch.sh", lst]),
               ("srun", ["-p", "preempt", "--gres=gpu:1", "-c", "4", "-t", "00:30:00", "-J", "athena",
                         job, d, f"{d}/athena.{STAMP}.log", lst + ".exe", "-i", b.deck, "-d", d])]
    # chains
    d = w + "/N7"
    R["N7"] = b.run("N7", "submit_chain.sh", [d, b.deck_rst],
                    dict(CHAIN, PARTITION="gpuA100x4", CPUS="16", SLURM_TIME="47:45:00", JOB_NAME="chainN7",
                         GPU_REQUEST="--gpus-per-node=1", SLURM_EXTRA="--account=abc-delta-gpu --mem=60g",
                         SBATCH_ACCOUNT="abc-delta-gpu", SBATCH_MEM_PER_NODE="60G"), chain=d)
    seg = ["--parsable", "-p", "gpuA100x4", "--gpus-per-node=1", "-c", "16", "-t", "47:45:00", "-J", "chainN7",
           "-o", d + "/chain/slurm-%j.out"] + acct + [sd + "/submit_chain.sh", "--job", d]
    X["N7"] = [("sbatch", seg), ("sbatch", seg)]
    for c, start_env, want in (("N8", dict(GPU_REQUEST="--gpus-per-node=1"), ["--gpus-per-node=1"]),
                               ("N9", {}, ["--gres=gpu:1"]), ("N10", dict(GPU_REQUEST="none"), [])):
        d = w + "/" + c
        R[c] = b.run(c, "submit_chain.sh", [d, b.deck_rst], dict(CHAIN, FAKE_INERT="1", **start_env), chain=d)
        # the job, played by hand, with another card request in its environment: the hand-over must
        # ask as config.sh says
        r2 = b.run(c, "submit_chain.sh", ["--job", d], dict(FAKE_INERT="1", SLURM_JOB_ID="9000", GPU_REQUEST="--bogus"))
        R[c]["job_rc"] = r2["rc"]
        seg = (["--parsable", "-p", "preempt"] + want + ["-c", "1", "-t", "00:59:00", "-J", "chain-" + c,
               "-o", d + "/chain/slurm-%j.out", sd + "/submit_chain.sh", "--job", d])
        X[c] = [("sbatch", seg), ("sbatch", seg)]
    # cpu_run.sh through the batch system
    d = w + "/N11"
    R["N11"] = b.run("N11", "cpu_run.sh", [d, b.deck, "time/nlim=5"],
                     dict(CPU_LAUNCH="srun", THREADS="2", TIME="00:10:00",
                          CPU_SLURM_EXTRA="--account=abc-delta-cpu --mem=16g", SLURM_EXTRA="--account=WRONG"))
    X["N11"] = [("srun", ["-p", "cpu", "-c", "2", "-t", "00:10:00", "-J", "athena-cpu", "--account=abc-delta-cpu",
                          "--mem=16g", sd + "/cpu_run.sh", d, b.deck, "time/nlim=5"])]
    d = w + "/N12"
    R["N12"] = b.run("N12", "cpu_run.sh", [d, b.deck], dict(CPU_LAUNCH="sbatch", THREADS="2", CPU_PARTITION="cpuq"))
    X["N12"] = [("sbatch", ["--parsable", "-p", "cpuq", "-c", "2", "-t", "00:30:00", "-J", "athena-cpu",
                            "-o", d + "/slurm-%j.out", sd + "/cpu_run.sh", d, b.deck])]
    for c in ("N11", "N12"):
        log = os.path.join(w, c, "athena.log")
        R[c]["log"] = open(log).read() if os.path.exists(log) else ""
    return R, X


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", required=True, help="commit whose scripts are the reference ('today')")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=False)
    base = os.path.join(out, "base")
    os.makedirs(base)
    for n in NAMES:
        r = subprocess.run(["git", "-C", REPO, "show", f"{a.base}:scripts/{n}"], capture_output=True, text=True)
        if r.returncode == 0:
            open(os.path.join(base, n), "w").write(r.stdout)
    S = {"base": subprocess.run(["git", "-C", REPO, "rev-parse", a.base], capture_output=True, text=True).stdout.strip()}

    P = {}
    for phase, src, mut in (("old", base, False), ("new", os.path.join(REPO, "scripts"), False),
                            ("mutant", os.path.join(REPO, "scripts"), True)):
        b = Bench(out, phase, src, mutate=mut)
        P[phase] = part1(b)
        if phase == "new":
            R2, X2 = part2(b)
        b.close()
    cases1 = sorted(P["old"])
    ch, table = {}, {}
    for c in cases1:
        o, n, m = calls(out, "old", c), calls(out, "new", c), calls(out, "mutant", c)
        same = o == n
        table[c] = {"calls_old": len(o), "calls_new": len(n), "identical": same, "mutant_differs": m != o,
                    "sbatch": sum(x["what"] == "sbatch" for x in o), "srun": sum(x["what"] == "srun" for x in o),
                    "old": o, "new": n}
        cfg = ""
        if "config" in P["old"][c]:
            same_cfg = P["old"][c]["config"] == P["new"][c]["config"]
            table[c]["config_identical"] = same_cfg
            cfg = ", chain/config.sh identical" if same_cfg else ", chain/config.sh DIFFERS"
            same = same and same_cfg and P["old"][c]["chain_status"] == P["new"][c]["chain_status"] == "DONE"
        ch[f"P1 {c}: {len(o)} calls before, {len(n)} after, argument lists and SBATCH_* seen identical{cfg}"] = (
            same and P["old"][c]["rc"] == P["new"][c]["rc"] == 0)
    ch["P1: the cases emit what they are meant to (A 1 sbatch; B, D, E 1 srun; F, G 1 sbatch + 2 srun; "
       "H, I 2 sbatch; K none)"] = (
        [(table[c]["sbatch"], table[c]["srun"]) for c in "ABCDEFGHIJK"]
        == [(1, 0), (0, 1), (1, 0), (0, 1), (0, 1), (1, 2), (1, 2), (2, 0), (2, 0), (1, 0), (0, 0)])
    ch["P1 I: a chain's sbatch sees no SBATCH_* (before and after)"] = all(
        x["env"] == {} for ph in ("old", "new") for x in calls(out, ph, "I"))
    ch["P1 J: gpu_run.sh leaves SBATCH_ACCOUNT to sbatch (before and after)"] = all(
        x["env"] == {"SBATCH_ACCOUNT": "abc-delta-gpu"} for ph in ("old", "new") for x in calls(out, ph, "J"))
    ch["P1c control: the mutant differs from the base in A, B, F, H (the test can fail)"] = all(
        table[c]["mutant_differs"] for c in "ABFH")
    t2 = {}
    for c in sorted(X2, key=lambda s: int(s[1:])):
        got = [(x["what"], x["argv"]) for x in calls(out, "new", c)]
        want = [(wh, av) for wh, av in X2[c]]
        t2[c] = {"got": got, "want": want, "as_expected": got == want}
        ch[f"P2 {c}: {len(got)} calls, the argument lists written beforehand"] = got == want
    n5 = calls(out, "new", "N5")
    ch["P2 N5: sbatch saw SLURM_EXTRA; the step in the job did not (the fake sbatch drops SLURM_* from the job)"] = (
        len(n5) == 2 and n5[0]["slurm_extra"] == "--account=abc-delta-gpu --mem=60g" and n5[1]["slurm_extra"] is None)
    ch["P2 N7: the chain keeps GPU_REQUEST in config.sh, ends DONE, and its sbatch sees no SBATCH_*"] = (
        "GPU_REQUEST=--gpus-per-node=1\n" in R2["N7"]["config"] and R2["N7"]["chain_status"] == "DONE"
        and all(x["env"] == {} for x in calls(out, "new", "N7")))
    ch["P2 N9: a chain started without GPU_REQUEST has no such line in config.sh"] = (
        "GPU_REQUEST" not in R2["N9"]["config"])
    ch["P2 N11: cpu_run.sh through srun ran to its footer on the job's cores (places=cores, proc_bind=close)"] = (
        R2["N11"]["rc"] == 0 and "# exit=0" in R2["N11"]["log"] and "threads=2 proc_bind=close places=cores" in R2["N11"]["log"])
    ch["P2 N12: cpu_run.sh through sbatch: the job ran to its footer"] = (
        R2["N12"]["rc"] == 0 and "# exit=0" in R2["N12"]["log"])
    ch["every fake job ended"] = all(v["jobs_ended"] for ph in P.values() for v in ph.values()) and all(
        v["jobs_ended"] for v in R2.values())
    S.update(part1=table, part2=t2, checks=ch, verdict="PASS" if all(ch.values()) else "FAIL",
             results={"part1": P, "part2": R2})
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
        f.write("\n")
    for k, v in ch.items():
        print("%-118s %s" % (k, "held" if v else "FAILED"))

    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 4.0), gridspec_kw=dict(width_ratios=[1.25, 1.0]))
    fig.subplots_adjust(left=0.07, right=0.985, bottom=0.13, top=0.90, wspace=0.28)
    ax = axs[0]
    for i, c in enumerate(cases1):
        t = table[c]
        for j, (lab, okv, txt) in enumerate((
                ("after = before", t["identical"] and t.get("config_identical", True), f"{t['calls_new']}/{t['calls_old']}"),
                ("mutant = before", not t["mutant_differs"], "same" if not t["mutant_differs"] else "differs"))):
            none = t["calls_old"] == 0
            col = "0.6" if none else (fs.SERIES[0] if okv else fs.SERIES[1])
            ax.plot(j, i, "s", ms=17, color=col, alpha=0.85)
            ax.text(j, i, "none" if none else txt, ha="center", va="center", fontsize=6.5, color="white")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["changed scripts: calls\nafter / before (blue: lists equal)",
                        "mutant (control:\nmust differ)"], fontsize=7)
    ax.set_yticks(range(len(cases1)))
    ax.set_yticklabels(cases1)
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(len(cases1) - 0.5, -0.5)
    ax.set_title("no new variable set: sbatch and srun argument lists", fontsize=8.5)
    ax = axs[1]
    c2 = list(t2)
    for i, c in enumerate(c2):
        ax.plot(0, i, "s", ms=17, color=fs.SERIES[0] if t2[c]["as_expected"] else fs.SERIES[1], alpha=0.85)
        ax.text(0, i, str(len(t2[c]["got"])), ha="center", va="center", fontsize=7, color="white")
    ax.set_xticks([0])
    ax.set_xticklabels(["calls, equal to the\nlists written beforehand"], fontsize=7.5)
    ax.set_yticks(range(len(c2)))
    ax.set_yticklabels(c2)
    ax.set_xlim(-0.6, 0.6)
    ax.set_ylim(len(c2) - 0.5, -0.5)
    ax.set_title("new variables (blue: as expected)", fontsize=8.5)
    fs.save(fig, os.path.join(out, "fig_batch_options"))
    plt.close(fig)
    print("TEST", S["verdict"])
    return 0 if S["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
