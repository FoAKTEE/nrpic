"""Processor runs of the item kick-family (tracks/core/JOURNAL-kick-family.md, entry 2): the
members k (= true), pi, flow, time of <scalar_field> noise_kick_consistent on the 32^3 deck
of the kick-order2 tests (Track E's inflection deck, nmax2 = 64).

    python3 kf_runs.py <out directory> [--cores N] [--rsa DIR] case [case ...]

Decks, mode files and override groups are those of ../kick_order2/k2b_runs.py; the member
is the override scalar_field/noise_kick_consistent=<value> of the deck with the option.
Executable: KF_EXE, default .work/build_cpu_kf/src/athena of the worktree; OLD = the
processor executable of core/kick-order2 (scratch/core/exe/core_kick-order2b/athena_cpu).

Cases, <m> in true, k, pi, flow, time:
  B_<m>_P, B_<m>_M   both sectors, a pair of signs, to t = 1.26 (dumps every 0.1)
  B_<m>_Pu, .._Pd, .._Mu, .._Md   the same with the step times (1 +- 1e-12) (card check)
  N_P, N_M           the same pair without the option
  B_old_P            B_true_P with OLD (bytes of the existing member)
  S_<m>_P, S_<m>_M   scalar sector alone, a dump with the kick fields at every cycle
  T_<m>_P, T_<m>_M   tensor sector alone, to t = 2.1
  RA_<m>             both sectors to t = 1.03 with restart files every 0.5
  RB_<m>             RA_<m> continued from its restart file of t = 0.5 (--rsa: where RA is)
  M8_<m>             RA_<m> on eight MeshBlocks of 16^3
  U_<m>              S_<m>_P at a quarter of the step to t = 0.08 (test U1b of d(sPi)/dt)
"""
import argparse
import concurrent.futures
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kick_order2"))
import k2b_runs as kb      # noqa: E402

NEW = os.environ.get("KF_EXE", os.path.join(kb.REPO, ".work", "build_cpu_kf", "src", "athena"))
OLD = "/data/haiyangw/nrpic/scratch/core/exe/core_kick-order2b/athena_cpu"
MEMBERS = ("true", "k", "pi", "flow", "time")
TENS = ["time/tlim=2.1"]
RST = kb.BOTH + ["scalar_field/dump_dt=0.25", "time/tlim=1.03", "output1/dt=0.5"]


def case(name):
    """(deck, executable, overrides) of a case name."""
    if name in ("N_P", "N_M"):
        sign = ["scalar_field/noise_mode_scale=1.0"] if name == "N_P" else [
            "scalar_field/noise_mode_scale=-1.0", "scalar_field/noise_tensor_scale=-1.0"]
        return "plain", NEW, kb.PAIR + sign
    kind, m, *rest = name.split("_")
    exe = NEW
    if m == "old":
        exe, m = OLD, "true"
    assert m in MEMBERS, name
    mem = ["scalar_field/noise_kick_consistent=" + m]
    if kind == "B":
        sign = ["scalar_field/noise_mode_scale=1.0"] if rest[0][0] == "P" else [
            "scalar_field/noise_mode_scale=-1.0", "scalar_field/noise_tensor_scale=-1.0"]
        # rounding realisations of the card check: the step changed by 1e-12 either way
        real = {"u": [kb.UP], "d": [kb.DN]}.get(rest[0][1:], [])
        return "k2", exe, kb.PAIR + sign + real + mem
    if kind == "S":
        s = "1.0" if rest[0] == "P" else "-1.0"
        return "k2", exe, kb.SCAL + ["scalar_field/noise_mode_scale=" + s,
                                     "scalar_field/noise_kick_consistent_report=12"] + mem
    if kind == "U":
        # U1b: the scalar deck at a quarter of the step, a dump at every cycle
        return "k2", exe, kb.SCAL + ["scalar_field/noise_mode_scale=1.0",
                                     "scalar_field/noise_kick_consistent_report=40",
                                     "time/cfl_number=0.0625", "time/tlim=0.08",
                                     "scalar_field/dump_dt=0.001"] + mem
    if kind == "T":
        s = "1.0" if rest[0] == "P" else "-1.0"
        return "k2", exe, TENS + ["scalar_field/noise_tensor_scale=" + s] + mem
    if kind == "RA":
        return "k2", exe, RST + mem
    if kind == "M8":
        return "k2", exe, RST + kb.MB16 + mem
    raise KeyError(name)


def run(name, out, rsa):
    rundir = os.path.join(out, name)
    os.makedirs(rundir, exist_ok=True)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    if name.startswith("RB_"):
        src = os.path.join(rsa or out, "RA_" + name[3:])
        rst = sorted(glob.glob(os.path.join(src, "*.00001.rst"))) or sorted(
            glob.glob(os.path.join(src, "rst", "*.00001.rst")))
        exe = os.path.abspath(NEW)
        cmd = [exe, "-r", rst[0], "-d", rundir]
        argl = cmd[1:]
    else:
        deck, exe, over = case(name)
        keys = {a.split("=")[0] for a in over}
        argl = [a for a in kb.BASE if a.split("=")[0] not in keys] + over
        exe = os.path.abspath(exe)
        cmd = [exe, "-i", kb.DECK[deck]] + argl + ["-d", rundir]
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        proc = subprocess.run(cmd, cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(name=name, exit=proc.returncode, wall_s=round(time.time() - t0, 1),
                exe=exe, exe_sha256=kb.sha256(exe), args=argl)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--cores", type=int, default=2)
    ap.add_argument("--rsa", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    first = [c for c in a.cases if not c.startswith("RB_")]
    later = [c for c in a.cases if c.startswith("RB_")]
    res = []
    for group in (first, later):
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
            for r in ex.map(lambda c: run(c, a.out, a.rsa), group):
                print(r["name"], "exit", r["exit"], "wall", r["wall_s"], "s", flush=True)
                res.append(r)
    with open(os.path.join(a.out, "kf_runs.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    bad = [r["name"] for r in res if r["exit"] != 0]
    if bad:
        raise SystemExit("failed: " + " ".join(bad))


if __name__ == "__main__":
    main()
