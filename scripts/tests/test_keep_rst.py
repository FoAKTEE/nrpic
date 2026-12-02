#!/usr/bin/env python3
"""Test of the retention option KEEP_RST (and KEEP_RST_LIST) of scripts/submit_chain.sh
(decision 0067 item 3(a)) without Slurm and without AthenaK.

    python3 scripts/tests/test_keep_rst.py --out DIR --base REV

REV is the commit whose scripts/submit_chain.sh is the script before the option (the
reference for "absent: behaviour unchanged"); it is read with git show into DIR/old/.
A fake `sbatch` (records its arguments, prints a job id, starts nothing) and a fake
`squeue` (no job) come first in PATH; each Slurm job is played by calling
`submit_chain.sh --job RUNDIR` while the chain is QUEUED. The fake executable takes its
next action from DIR/<scenario>/plan:
  wall    a restart file rst/fake.NNNNN.rst with the companions .prt, .prt.nwt, .sf,
          .amr, a cycle line, "Terminating on wall clock limit"
  tlim    the same with "Terminating on time limit"
  jobterm_broken  SIGTERM to the job (preemption); on the forwarded signal it writes a
          BROKEN restart file (as an executable killed while writing) and exits 143
and, given -r FILE, first reads FILE: a file holding BROKEN gives "restart file is
broken" before "Setup complete" and exit 1 (the chain renames it .bad and takes the next
newest). Every file it starts from is recorded in DIR/<scenario>/used.log.
Scenarios:
  A0_absent_new / A0_absent_old  no KEEP_RST: the new and the old script give the same
          statuses, jobs, files, config.sh and events (timestamps and paths normalised)
  A1_env_only   KEEP_RST in the jobs' environment, not at start: nothing removed
  B_keep3       KEEP_RST=3: after every segment the newest three, with companions
  C_list        KEEP_RST=2, KEEP_RST_LIST='fake.00010.rst,30': newest two plus the two named
  D_broken      KEEP_RST=2, a preempted segment leaves a broken newest file: no removal
                after the signal; the next segment falls back to the next-newest, which
                exists; the .bad file is kept
  E_outside     KEEP_RST=2, KEEP_RST_LIST=xkeep.rst, decoys inside and outside rst/:
                same names outside rst/, a sibling run, a subdirectory, a directory named
                *.rst, a symbolic link to a file outside, names with '*' and a space, a
                file named like the first word of that name, a non-restart file
  F_refused     KEEP_RST=1, 0, abc, KEEP_RST_LIST without KEEP_RST, list entries with a
                directory: refused at start, no job, no chain state
  G_guard       the functions prune_restarts/rst_listed of the script, run on their own
                under set -u with RUNDIR unset, empty, "/", relative: nothing removed;
                with an absolute RUNDIR (control) the old files go; every rm in them is
                `rm -f -- "<variable>"`
Writes DIR/summary.json and DIR/fig_keep_rst.{pdf,png}; exit status 0 if every expectation
holds.
"""
import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
CHAIN = os.path.join(REPO, "scripts", "submit_chain.sh")
COMP = ("prt", "prt.nwt", "sf", "amr")

FAKE_SBATCH = """#!/usr/bin/env bash
n=$(( $(cat "$FAKE_DIR/sbatch_count" 2>/dev/null || echo 0) + 1 ))
echo "$n" > "$FAKE_DIR/sbatch_count"
echo "$*" >> "$FAKE_DIR/sbatch_calls.log"
echo "$((900000 + n))"
"""
FAKE_SQUEUE = """#!/usr/bin/env bash
exit 0
"""
FAKE_EXE = """#!/bin/bash
# fake AthenaK for scripts/tests/test_keep_rst.py
rfile=
while [[ $# -gt 0 ]]; do [[ $1 == -r ]] && rfile=$2; shift; done
if [[ -n $rfile ]]; then
  echo "$(basename "$rfile")" >> "$FAKE_DIR/used.log"
  if [[ ! -f $rfile ]] || grep -q BROKEN "$rfile"; then
    echo "### FATAL ERROR: restart file is broken: $rfile"; exit 1
  fi
else
  echo "-i" >> "$FAKE_DIR/used.log"
fi
act=$(head -n 1 "$FAKE_DIR/plan"); sed -i 1d "$FAKE_DIR/plan"
n=$(( $(cat "$FAKE_DIR/cycle" 2>/dev/null || echo 0) + 10 )); echo "$n" > "$FAKE_DIR/cycle"
echo "Setup complete, entering main loop..."
write_rst() {
  mkdir -p rst; local f=rst/fake.$(printf %05d "$n").rst
  echo "restart $n" > "$f"
  for s in prt prt.nwt sf amr; do echo "companion $n" > "$f.$s"; done
}
case $act in
  wall) write_rst; echo "time=1.0e+00 cycle=$n"; echo; echo "Terminating on wall clock limit" ;;
  tlim) write_rst; echo "time=2.0e+00 cycle=$n"; echo; echo "Terminating on time limit" ;;
  jobterm_broken)
        on_term() { mkdir -p rst; echo BROKEN > "rst/fake.$(printf %05d "$n").rst"; exit 143; }
        trap on_term TERM
        kill -TERM "$(ps -o ppid= -p $PPID | tr -d ' ')"
        for i in $(seq 100); do sleep 0.1; done; exit 9 ;;
esac
exit 0
"""
INPUT = """<job>
basename = fake
<output1>
file_type = rst
dt = 1.0
"""


def write_exec(path, text):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP)


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return default


def listing(rundir):
    d = os.path.join(rundir, "rst")
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def rst_numbers(names):
    return sorted(int(m.group(1)) for x in names
                  for m in [re.fullmatch(r"fake\.(\d{5})\.rst", x)] if m)


def base_env(d, exe, fakebin):
    env = dict(os.environ)
    for k in list(env):
        if k.startswith(("SLURM_", "SBATCH_", "PROC_NAME", "MAX_", "ATHENA_WALL", "KEEP_RST",
                         "NRPIC_QUEUE_")):
            del env[k]
    env.update(PATH=fakebin + os.pathsep + env["PATH"], FAKE_DIR=d, ATHENA_EXE=exe,
               ATHENA_WALL="00:01:00")
    return env


def run_scenario(out, name, plan, fakebin, chain=CHAIN, start_env=None, job_env=None,
                 decoys=None):
    """decoys(d, rundir) is called after the first job (so that no segment starts from one)"""
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=False)
    rundir = os.path.join(d, "run")
    exe = os.path.join(d, "fake_athena")
    write_exec(exe, FAKE_EXE)
    with open(os.path.join(d, "plan"), "w") as f:
        f.write("\n".join(plan) + "\n")
    inp = os.path.join(d, "in.athinput")
    with open(inp, "w") as f:
        f.write(INPUT)
    env = base_env(d, exe, fakebin)
    env.update(start_env or {})
    r = subprocess.run(["bash", chain, rundir, inp], env=env, capture_output=True, text=True)
    res = {"start_rc": r.returncode, "start_out": r.stdout + r.stderr, "statuses": [],
           "after_job": [], "job_rc": []}
    c = os.path.join(rundir, "chain")
    jobs = 0
    jenv0 = base_env(d, exe, fakebin)
    jenv0.update(job_env or {})
    while read(os.path.join(c, "STATUS")).strip() == "QUEUED" and jobs < 20:
        jobs += 1
        time.sleep(0.02)      # distinct modification times of the files of each job
        jenv = dict(jenv0, SLURM_JOB_ID=str(800000 + jobs))
        jr = subprocess.run(["bash", chain, "--job", rundir], env=jenv, capture_output=True,
                            text=True)
        res["job_rc"].append(jr.returncode)
        res["statuses"].append(read(os.path.join(c, "STATUS")).strip())
        res["after_job"].append(listing(rundir))
        if decoys and jobs == 1:
            res["decoys"] = decoys(d, rundir)
    res["events"] = read(os.path.join(c, "events.log")).splitlines()
    res["final_reason"] = [x for x in res["events"] if "STATUS" in x][-1] if res["events"] else ""
    res["sbatch_calls"] = int(read(os.path.join(d, "sbatch_count"), "0").strip() or 0)
    res["used"] = read(os.path.join(d, "used.log")).split()
    res["config"] = read(os.path.join(c, "config.sh"))
    res["chain_exists"] = os.path.isdir(c)
    res["final_rst"] = listing(rundir)
    st = subprocess.run(["bash", chain, "--status", rundir], env=jenv0, capture_output=True,
                        text=True) if os.path.isdir(c) else None
    res["status_out"] = (st.stdout + st.stderr) if st else ""
    return res


def companions_ok(names):
    """every fake.NNNNN.rst has its four companions, and no companion is left alone"""
    s = set(names)
    for x in names:
        m = re.fullmatch(r"(fake\.\d{5}\.rst)\.(prt|prt\.nwt|sf|amr)", x)
        if m and m.group(1) not in s:
            return False
    return all(all(f"{x}.{c}" in s for c in COMP)
               for x in names if re.fullmatch(r"fake\.\d{5}\.rst", x))


def normalise(text, d):
    text = text.replace(d, "<D>")
    return re.sub(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ", "", text, flags=re.M)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", required=True, help="commit of the script before KEEP_RST")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    fakebin = os.path.join(out, "fakebin")
    os.makedirs(fakebin, exist_ok=True)
    write_exec(os.path.join(fakebin, "sbatch"), FAKE_SBATCH)
    write_exec(os.path.join(fakebin, "squeue"), FAKE_SQUEUE)
    # the script before the option, beside the job helper it calls
    old = os.path.join(out, "old", "scripts")
    os.makedirs(old, exist_ok=True)
    for fn in ("submit_chain.sh", "_athena_job.sh"):
        txt = subprocess.run(["git", "-C", REPO, "show", f"{a.base}:scripts/{fn}"],
                             capture_output=True, text=True, check=True).stdout
        write_exec(os.path.join(old, fn), txt)
    old_chain = os.path.join(old, "submit_chain.sh")

    S, checks = {}, {}
    plan6 = ["wall"] * 6 + ["tlim"]

    # A0: absent, the new script against the old one
    S["A0_absent_new"] = run_scenario(out, "A0_absent_new", plan6, fakebin)
    S["A0_absent_old"] = run_scenario(out, "A0_absent_old", plan6, fakebin, chain=old_chain)
    n, o = S["A0_absent_new"], S["A0_absent_old"]
    checks["A0: every restart file and companion kept (7 x 5 files)"] = (
        rst_numbers(n["final_rst"]) == [10, 20, 30, 40, 50, 60, 70]
        and len(n["final_rst"]) == 35 and companions_ok(n["final_rst"]))
    checks["A0: new = old: statuses, jobs, files after every job"] = (
        n["statuses"] == o["statuses"] == ["QUEUED"] * 6 + ["DONE"]
        and n["sbatch_calls"] == o["sbatch_calls"] == 7 and n["after_job"] == o["after_job"]
        and n["used"] == o["used"])

    def norm_cfg(r, nm):
        d = os.path.join(out, nm)
        t = normalise(r["config"], d)
        return re.sub(r"^(SCRIPT|SCRIPTS|PROC_NAME)=.*$", r"\1=<x>", t, flags=re.M)

    checks["A0: new = old: config.sh (paths normalised), no KEEP_RST line"] = (
        norm_cfg(n, "A0_absent_new") == norm_cfg(o, "A0_absent_old")
        and "KEEP_RST" not in n["config"])
    ev_n = [re.sub(r"nrc-[0-9a-f]{8}", "nrc-x", normalise(x, os.path.join(out, "A0_absent_new")))
            .replace("submit_chain.sh", "S") for x in n["events"]]
    ev_o = [re.sub(r"nrc-[0-9a-f]{8}", "nrc-x", normalise(x, os.path.join(out, "A0_absent_old")))
            .replace("submit_chain.sh", "S") for x in o["events"]]
    checks["A0: new = old: events.log (timestamps, paths normalised), no retention line"] = (
        ev_n == ev_o and not any("retention" in x for x in n["events"]))
    checks["A0: new = old: --status, first two lines; no retention line"] = (
        n["status_out"].split("\n")[:2] == o["status_out"].split("\n")[:2]
        and "retention" not in n["status_out"])

    # A1: KEEP_RST only in the environment of the jobs
    S["A1_env_only"] = run_scenario(out, "A1_env_only", plan6, fakebin,
                                    job_env={"KEEP_RST": "2", "KEEP_RST_LIST": "10"})
    r = S["A1_env_only"]
    checks["A1: retention from the jobs' environment ignored: all 35 files kept"] = (
        len(r["final_rst"]) == 35 and r["statuses"][-1] == "DONE"
        and not any("retention" in x for x in r["events"]))

    # B: KEEP_RST=3
    S["B_keep3"] = run_scenario(out, "B_keep3", plan6, fakebin, start_env={"KEEP_RST": "3"})
    r = S["B_keep3"]
    want = [[10], [10, 20], [10, 20, 30], [20, 30, 40], [30, 40, 50], [40, 50, 60],
            [50, 60, 70]]
    checks["B: after every segment the newest three restart files"] = (
        [rst_numbers(x) for x in r["after_job"]] == want and r["statuses"][-1] == "DONE")
    checks["B: companions removed with their file, kept with it"] = all(
        companions_ok(x) and len(x) == 5 * len(rst_numbers(x)) for x in r["after_job"])
    checks["B: each segment started from the newest file"] = (
        r["used"] == ["-i"] + [f"fake.{k:05d}.rst" for k in (10, 20, 30, 40, 50, 60)])
    checks["B: KEEP_RST in config.sh, in --status, removals in events.log"] = (
        "KEEP_RST=3" in r["config"] and "retention: KEEP_RST=3" in r["status_out"]
        and sum("retention KEEP_RST=3" in x for x in r["events"]) == 4)

    # C: newest two plus the listed ones
    S["C_list"] = run_scenario(out, "C_list", plan6, fakebin,
                               start_env={"KEEP_RST": "2", "KEEP_RST_LIST": "fake.00010.rst,30"})
    r = S["C_list"]
    checks["C: newest two plus fake.00010.rst and number 30"] = (
        rst_numbers(r["final_rst"]) == [10, 30, 60, 70] and companions_ok(r["final_rst"])
        and len(r["final_rst"]) == 20 and r["statuses"][-1] == "DONE")

    # D: a broken newest file
    S["D_broken"] = run_scenario(out, "D_broken", ["wall", "wall", "wall", "jobterm_broken",
                                                   "wall", "tlim"], fakebin,
                                 start_env={"KEEP_RST": "2"})
    r = S["D_broken"]
    aj = r["after_job"]
    checks["D: no removal after the signal (the broken 40 beside 20 and 30)"] = (
        rst_numbers(aj[3]) == [20, 30, 40] and r["statuses"][3] == "QUEUED")
    checks["D: fallback from the broken 40 to 30, which still existed"] = (
        r["used"][-3:] == ["fake.00040.rst", "fake.00030.rst", "fake.00050.rst"]
        and any("fake.00040.rst is broken" in x for x in r["events"]))
    checks["D: the .bad file kept; the two newest kept at the end"] = (
        "fake.00040.rst.bad" in r["final_rst"] and rst_numbers(r["final_rst"]) == [50, 60]
        and r["statuses"][-1] == "DONE")
    # at every moment a segment could start, the two newest regular files existed
    checks["D: after every job at least two restart files"] = all(
        len(rst_numbers(x)) >= 2 for x in aj[1:])

    # E: nothing outside rst/, literal names only
    def decoys(d, rundir):
        rst = os.path.join(rundir, "rst")
        os.makedirs(os.path.join(rst, "sub"), exist_ok=True)
        os.makedirs(os.path.join(rst, "olddir.rst"), exist_ok=True)
        os.makedirs(os.path.join(d, "other", "rst"), exist_ok=True)
        files = {
            os.path.join(rundir, "fake.00010.rst"): "outside rst/, same name",
            os.path.join(d, "other", "rst", "fake.00010.rst"): "another run",
            os.path.join(rst, "sub", "fake.00001.rst"): "subdirectory",
            os.path.join(rst, "olddir.rst", "inner"): "inside a directory named *.rst",
            os.path.join(d, "outside_target.rst"): "target of a link",
            os.path.join(rst, "x*.rst"): "literal star (old: removed)",
            os.path.join(rst, "xkeep.rst"): "listed (kept)",
            os.path.join(rst, "old file.rst"): "a space (old: removed)",
            os.path.join(rst, "old"): "first word of 'old file.rst' (kept)",
            os.path.join(rst, "notes.txt"): "not a restart file (kept)",
        }
        for p, t in files.items():
            with open(p, "w") as f:
                f.write(t + "\n")
        link = os.path.join(rst, "link.00005.rst")
        os.symlink(os.path.join(d, "outside_target.rst"), link)
        old_t = time.time() - 3600
        for p in list(files) + [os.path.join(rst, "olddir.rst")]:
            os.utime(p, (old_t, old_t))
        os.utime(link, (old_t, old_t), follow_symlinks=False)
        return sorted(files) + [link]

    S["E_outside"] = run_scenario(out, "E_outside", ["wall"] * 4 + ["tlim"], fakebin,
                                  start_env={"KEEP_RST": "2", "KEEP_RST_LIST": "xkeep.rst"},
                                  decoys=decoys)
    r = S["E_outside"]
    d = os.path.join(out, "E_outside")
    rd = os.path.join(d, "run")
    present = {p: os.path.lexists(p) for p in r["decoys"]}
    removed_ok = {"x*.rst", "old file.rst"}
    checks["E: every decoy outside rst/ and in its subdirectories untouched"] = all(
        present[p] for p in r["decoys"]
        if os.path.dirname(p) != os.path.join(rd, "rst"))
    checks["E: in rst/ the old '*' and space names removed by their literal names"] = (
        not os.path.lexists(os.path.join(rd, "rst", "x*.rst"))
        and not os.path.lexists(os.path.join(rd, "rst", "old file.rst")))
    checks["E: in rst/ listed, link, directory, 'old', notes.txt kept; link target intact"] = (
        all(present[p] for p in r["decoys"] if os.path.dirname(p) == os.path.join(rd, "rst")
            and os.path.basename(p) not in removed_ok)
        and os.path.islink(os.path.join(rd, "rst", "link.00005.rst"))
        and read(os.path.join(d, "outside_target.rst")) == "target of a link\n"
        and os.path.isdir(os.path.join(rd, "rst", "olddir.rst")))
    checks["E: newest two fake restart files with companions at the end"] = (
        rst_numbers(r["final_rst"]) == [40, 50] and r["statuses"][-1] == "DONE"
        and companions_ok(r["final_rst"]))

    # F: refused at start
    refused = {}
    for nm, envx in {"F1_one": {"KEEP_RST": "1"}, "F2_zero": {"KEEP_RST": "0"},
                     "F3_word": {"KEEP_RST": "abc"}, "F4_negative": {"KEEP_RST": "-3"},
                     "F5_list_alone": {"KEEP_RST_LIST": "10"},
                     "F6_list_dir": {"KEEP_RST": "2", "KEEP_RST_LIST": "../x.rst"},
                     "F7_list_glob": {"KEEP_RST": "2", "KEEP_RST_LIST": "*.rst"}}.items():
        rr = run_scenario(out, nm, ["tlim"], fakebin, start_env=envx)
        refused[nm] = rr
        checks[f"{nm}: refused at start, no job, no chain state"] = (
            rr["start_rc"] != 0 and "KEEP_RST" in rr["start_out"] and rr["sbatch_calls"] == 0
            and not rr["chain_exists"])
    S.update(refused)

    # G: the functions on their own, under set -u
    src = read(CHAIN)
    funcs = ""
    for fn in ("rst_listed", "prune_restarts"):
        m = re.search(r"^%s\(\) \{.*?^\}\n" % fn, src, flags=re.S | re.M)
        funcs += m.group(0) if m else ""
    rm_lines = [x.strip() for x in funcs.splitlines() if re.search(r"\brm\b", x)]
    checks["G: every rm in the functions removes one quoted variable, with --"] = (
        len(rm_lines) == 2 and all(re.search(r'rm -f -- "\$(path|comp)"', x) for x in rm_lines))
    gd = os.path.join(out, "G_guard")
    guard = {}
    for case, setup in {"unset": "unset RUNDIR", "empty": "RUNDIR=''", "root": "RUNDIR=/",
                        "relative": "RUNDIR=.", "control": 'RUNDIR="$PWD"'}.items():
        wd = os.path.join(gd, case)
        os.makedirs(os.path.join(wd, "rst"))
        for k in range(1, 6):
            p = os.path.join(wd, "rst", f"g.{k:05d}.rst")
            with open(p, "w") as f:
                f.write("x\n")
            os.utime(p, (1e9 + k, 1e9 + k))
        script = ("set -uo pipefail\nRST_COMPANIONS=(prt prt.nwt sf amr)\n"
                  "log_event() { echo \"$*\" >> \"$LOGF\"; }\n" + funcs +
                  f"KEEP_RST=2\n{setup}\nprune_restarts\necho rc=$?\n")
        gr = subprocess.run(["bash", "-c", script], cwd=wd, capture_output=True, text=True,
                            env=dict(os.environ, LOGF=os.path.join(wd, "log.txt")))
        guard[case] = {"left": sorted(os.listdir(os.path.join(wd, "rst"))),
                       "out": gr.stdout + gr.stderr, "log": read(os.path.join(wd, "log.txt"))}
    S["G_guard"] = guard
    checks["G: RUNDIR unset, empty, '/', relative: nothing removed"] = all(
        len(guard[c]["left"]) == 5 for c in ("unset", "empty", "root", "relative"))
    checks["G: control with an absolute RUNDIR removes the three oldest"] = (
        guard["control"]["left"] == ["g.00004.rst", "g.00005.rst"])

    S["checks"] = checks
    S["verdict"] = "PASS" if all(checks.values()) else "FAIL"
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
        f.write("\n")
    for k, v in checks.items():
        print("%-80s %s" % (k, "held" if v else "FAILED"))

    # figure: restart files present after each segment, and the files of D per segment
    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10.0, 3.8), constrained_layout=True)
    for i, (nm, lab) in enumerate((("A0_absent_new", "absent (new script)"),
                                   ("A0_absent_old", "absent (old script)"),
                                   ("B_keep3", "KEEP_RST=3"),
                                   ("C_list", "KEEP_RST=2 + 2 listed"),
                                   ("D_broken", "KEEP_RST=2, broken newest"),
                                   ("E_outside", "KEEP_RST=2 + decoys"))):
        y = [len(rst_numbers(x)) for x in S[nm]["after_job"]]
        ax[0].plot(range(1, len(y) + 1), y, ["o", "x", "s", "D", "^", "v"][i] + "-",
                   color=fs.SERIES[i % len(fs.SERIES)], ms=5, mfc="none", label=lab)
    ax[0].set_xlabel("segment (one Slurm job each)")
    ax[0].set_ylabel("restart files fake.NNNNN.rst in rst/")
    ax[0].legend(frameon=False, fontsize=7)
    r = S["D_broken"]
    allnum = sorted({k for x in r["after_job"] for k in rst_numbers(x)} | {40})
    for j, x in enumerate(r["after_job"]):
        nums = rst_numbers(x)
        for k in allnum:
            if k in nums:
                broken = (k == 40 and j == 3)      # written on the signal in segment 4
                ax[1].plot(j + 1, k, "s", color=fs.SERIES[1] if broken else fs.SERIES[0],
                           ms=9)
            elif f"fake.{k:05d}.rst.bad" in x:
                ax[1].plot(j + 1, k, "x", color=fs.SERIES[1], ms=9, mew=2)
    ax[1].plot([], [], "s", color=fs.SERIES[0], label="restart file present")
    ax[1].plot([], [], "s", color=fs.SERIES[1], label="broken restart file present")
    ax[1].plot([], [], "x", color=fs.SERIES[1], label="renamed .bad (broken)")
    ax[1].annotate("broken 40 written\non SIGTERM", (4, 40), xytext=(1.2, 52), fontsize=7,
                   arrowprops=dict(arrowstyle="->", lw=0.6))
    ax[1].set_xlabel("segment of scenario D (KEEP_RST=2)")
    ax[1].set_ylabel("file number")
    ax[1].set_xlim(0.5, len(r["after_job"]) + 0.5)
    ax[1].legend(frameon=False, fontsize=7, loc="lower right")
    fs.save(fig, os.path.join(out, "fig_keep_rst"))
    plt.close(fig)
    print("TEST", S["verdict"])
    return 0 if S["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
