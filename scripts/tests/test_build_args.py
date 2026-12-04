#!/usr/bin/env python3
"""The cmake argument list of scripts/_build.sh before and after the change for the port to
NCSA Delta (decision 0087 item 6; HANDOFF-DELTA.md section 8 item 3), without building.

    python3 scripts/tests/test_build_args.py --base REV --out DIR --stamps GLOB [GLOB ...]

REV is the commit whose _build.sh is "today". A fake `cmake` records its arguments (a
configure call creates <build dir>/Makefile; a --build call does nothing), so nothing is
compiled. The base script and the changed one run one after the other in the same directory
DIR/w (moved aside afterwards): every path in an argument list is the same string.

(a) nothing new set: the recorded cmake calls of the two scripts are equal for the kinds
    gpu, cpu, omp with the default build directory, DEBUG, PROBLEM, CMAKE_EXTRA (today's way
    to an MPI build among them), HOST_ARCH, CUDA_HOME, OMP_OPT, and a second call of one
    case (no configure, by either script).
(b) existing build directories, read and never written: every file GLOB/.configure_args
    (the stamp _build.sh compares to decide whether cmake runs again) is copied to
    DIR/stamps/. The options it was made with are read back from it; then
      - the changed script prints its list for that very directory (ARGS_ONLY=1): equal to
        the copy, line for line;
      - a scratch directory seeded with the copy (the build directory's path replaced) and a
        Makefile is given to the base script and to the changed one: neither configures
        again (the fake cmake sees only --build). A stamp that the BASE script would
        configure again (made by an older _build.sh) is reported and not counted against
        the change.
(c) the new variables, expected lists written below: GPU_ARCH, MPI=1 (processor and card
    build; the card-aware library of a Cray environment, PE_MPICH_GTL_*), GTL_ACCEL,
    CUDA_HOME from the nvcc on PATH where the default toolkit directory is absent, and
    ARGS_ONLY (creates nothing).

Writes DIR/summary.json and DIR/fig_build_args.{pdf,png}; exit status 0 if every expectation
holds.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

FAKE_CMAKE = r'''#!/usr/bin/python3 -I
import json, os, sys
D = "@DIR@"
rd = lambda n: open(os.path.join(D, n)).read().strip()
a = sys.argv[1:]
with open(os.path.join(D, "cmake_calls.jsonl"), "a") as f:
    f.write(json.dumps({"phase": rd("phase"), "case": rd("case"), "argv": a}) + "\n")
if "-B" in a:                                   # a configure call
    b = a[a.index("-B") + 1]
    os.makedirs(b, exist_ok=True)
    open(os.path.join(b, "Makefile"), "w").write("# fake\n")
'''
FAKE_NVCC = "#!/bin/sh\necho 'Cuda compilation tools, release 12.8, V12.8.93'\n"
NFIX = {"gpu": 19, "cpu": 18, "omp": 19}        # lines of a stamp before those of CMAKE_EXTRA
NEWVARS = ("GPU_ARCH", "MPI", "GTL_ACCEL", "ARGS_ONLY", "CUDA_DEFAULT")


def write_exe(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, 0o755)


def base_env(fakebin):
    env = {k: v for k, v in os.environ.items()
           if k not in NEWVARS + ("PROBLEM", "DEBUG", "JOBS", "CUDA_HOME", "HOST_ARCH", "CMAKE_EXTRA", "RECONFIGURE",
                                  "ATHENAK_SRC", "OMP_OPT") and not k.startswith("PE_MPICH_GTL_")}
    env["PATH"] = fakebin + os.pathsep + env["PATH"]
    return env


def from_stamp(lines):
    """Kind and options a .configure_args was made with."""
    kind = "gpu" if "-DKokkos_ENABLE_CUDA=ON" in lines else ("omp" if "-DAthena_ENABLE_OPENMP=ON" in lines else "cpu")
    env = {"ATHENAK_SRC": lines[1]}
    for ln in lines[:NFIX[kind]]:
        m = re.match(r"-DPROBLEM=(.*)$", ln)
        if m and m.group(1) != "built_in_pgens":
            env["PROBLEM"] = m.group(1)
        m = re.match(r"-DCUDAToolkit_ROOT=(.*)$", ln)
        if m:
            env["CUDA_HOME"] = m.group(1)
    if "-DKokkos_ENABLE_DEBUG=ON" in lines:
        env["DEBUG"] = "1"
    m = re.match(r"-DKokkos_ARCH_(.*)=ON$", lines[9])
    if m:
        env["HOST_ARCH"] = m.group(1)
    if kind == "omp" and "-DCMAKE_CXX_FLAGS_RELWITHDEBINFO=-O2 -g" in lines:
        env["OMP_OPT"] = "debug"
    if len(lines) > NFIX[kind]:
        env["CMAKE_EXTRA"] = " ".join(lines[NFIX[kind]:])
    return kind, env


class Bench:
    def __init__(self, out, phase, script_text):
        self.out, self.phase = out, phase
        self.w = os.path.join(out, "w")
        os.makedirs(self.w, exist_ok=False)
        self.fb = os.path.join(self.w, "fakebin")
        write_exe(os.path.join(self.fb, "cmake"), FAKE_CMAKE.replace("@DIR@", out))
        self.script = os.path.join(self.w, "scripts", "_build.sh")
        write_exe(self.script, script_text)
        self.src = os.path.join(self.w, "athenak")          # a stand-in source tree (never compiled)
        for rel in ("kokkos/CMakeLists.txt", "src/pgen/foo/bar.cpp"):
            p = os.path.join(self.src, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write("# stand-in\n")
        self.tk = os.path.join(self.w, "tk", "cuda", "12.8")      # a toolkit as a module system lays it out
        write_exe(os.path.join(self.tk, "bin", "nvcc"), FAKE_NVCC)
        open(os.path.join(out, "phase"), "w").write(phase)
        self.env = base_env(self.fb)

    def run(self, case, kind, bdir=None, env=None, path_first=None):
        open(os.path.join(self.out, "case"), "w").write(case)
        e = dict(self.env, **(env or {}))
        if path_first:
            e["PATH"] = path_first + os.pathsep + e["PATH"]
        r = subprocess.run(["bash", self.script, kind] + ([bdir] if bdir else []), env=e, cwd=self.w,
                           capture_output=True, text=True, timeout=120)
        return {"rc": r.returncode, "out": r.stdout, "err": r.stderr[-800:]}

    def close(self):
        os.rename(self.w, os.path.join(self.out, "w_" + self.phase))


def cmake_calls(out, phase, case):
    p = os.path.join(out, "cmake_calls.jsonl")
    rows = []
    if os.path.exists(p):
        for ln in open(p):
            r = json.loads(ln)
            if r["phase"] == phase and r["case"] == case:
                rows.append(r["argv"])
    return rows


def part_a(b):
    w, R = b.w, {}
    R["gpu"] = b.run("gpu", "gpu", w + "/b_gpu")
    R["gpu_again"] = b.run("gpu_again", "gpu", w + "/b_gpu")
    R["cpu"] = b.run("cpu", "cpu", w + "/b_cpu")
    R["omp"] = b.run("omp", "omp", w + "/b_omp")
    R["gpu_default_dir"] = b.run("gpu_default_dir", "gpu")
    R["gpu_debug"] = b.run("gpu_debug", "gpu", w + "/b_gpu_dbg", dict(DEBUG="1"))
    R["cpu_problem"] = b.run("cpu_problem", "cpu", None, dict(PROBLEM="foo/bar"))
    R["gpu_env"] = b.run("gpu_env", "gpu", w + "/b_gpu_env",
                         dict(CUDA_HOME="/usr/local/cuda-12.6", HOST_ARCH="ZEN3", CMAKE_EXTRA="-DX=1 -DY=two"))
    R["omp_debug"] = b.run("omp_debug", "omp", w + "/b_omp_o2", dict(OMP_OPT="debug"))
    R["cpu_mpi_extra"] = b.run("cpu_mpi_extra", "cpu", w + "/b_cpu_mpi", dict(CMAKE_EXTRA="-DAthena_ENABLE_MPI=ON"))
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--stamps", nargs="+", required=True,
                    help="globs of build directories whose .configure_args are checked (read only)")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=False)
    base_text = subprocess.run(["git", "-C", REPO, "show", f"{a.base}:scripts/_build.sh"], capture_output=True,
                               text=True, check=True).stdout
    new_text = open(os.path.join(REPO, "scripts", "_build.sh")).read()
    S = {"base": subprocess.run(["git", "-C", REPO, "rev-parse", a.base], capture_output=True, text=True).stdout.strip()}
    ch = {}

    # the stamps, copied before anything runs
    sdir = os.path.join(out, "stamps")
    os.makedirs(sdir)
    stamps = []
    for g in a.stamps:
        for d in sorted(glob.glob(g)):
            p = os.path.join(d, ".configure_args")
            if os.path.isfile(p):
                name = re.sub(r"[^A-Za-z0-9._-]+", "_", os.path.abspath(d)).strip("_")
                text = open(p).read()
                open(os.path.join(sdir, name + ".configure_args"), "w").write(text)
                stamps.append({"dir": os.path.abspath(d), "name": name, "text": text,
                               "mtime_ns": os.stat(p).st_mtime_ns})

    P, seeded = {}, {}
    for phase, text in (("old", base_text), ("new", new_text)):
        b = Bench(out, phase, text)
        P[phase] = part_a(b)
        for i, s in enumerate(stamps):          # (b) a scratch directory seeded with the copy
            lines = s["text"].rstrip("\n").split("\n")
            kind, env = from_stamp(lines)
            sd = os.path.join(b.w, f"seed{i:02d}")
            os.makedirs(sd)
            open(os.path.join(sd, ".configure_args"), "w").write(s["text"].replace(s["dir"], sd))
            open(os.path.join(sd, "Makefile"), "w").write("# seeded\n")
            case = f"seed{i:02d}"
            r = b.run(case, kind, sd, env)
            calls = cmake_calls(out, phase, case)
            seeded.setdefault(s["name"], {})[phase] = {
                "rc": r["rc"], "configure_calls": sum("-B" in c for c in calls), "build_calls": sum("--build" in c for c in calls),
                "err": r["err"] if r["rc"] else ""}
        if phase == "new":
            # (b) the list for the very directory, nothing touched
            for s in stamps:
                lines = s["text"].rstrip("\n").split("\n")
                kind, env = from_stamp(lines)
                r = b.run("args_only", kind, s["dir"], dict(env, ARGS_ONLY="1"))
                s["kind"], s["options"] = kind, {k: v for k, v in env.items() if k != "ATHENAK_SRC"}
                s["args_only_equal"] = r["rc"] == 0 and r["out"] == s["text"]
                s["lines"] = len(lines)
                s["untouched"] = os.stat(os.path.join(s["dir"], ".configure_args")).st_mtime_ns == s["mtime_ns"]
            # (c) the new variables
            w, src = b.w, b.src
            C, X = {}, {}

            def common(bd, mpi="OFF", arch="ICX"):
                return ["-S", src, "-B", bd, "-G", "Unix Makefiles", "-DPROBLEM=built_in_pgens",
                        f"-DAthena_ENABLE_MPI={mpi}", "-DAthena_ENABLE_OPENMP=OFF", f"-DKokkos_ARCH_{arch}=ON",
                        "-DKokkos_ENABLE_DEBUG=OFF", "-DKokkos_ENABLE_DEBUG_BOUNDS_CHECK=OFF"]

            def gpu(bd, cuda="/usr/local/cuda-12.6", garch="AMPERE80"):
                return [f"-DCMAKE_CXX_COMPILER={bd}/nvcc_wrapper_pinned", f"-DCUDAToolkit_ROOT={cuda}",
                        "-DKokkos_ENABLE_SERIAL=ON", "-DKokkos_ENABLE_CUDA=ON", f"-DKokkos_ARCH_{garch}=ON",
                        "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG"]

            cpu = ["-DCMAKE_CXX_COMPILER=g++", "-DCMAKE_C_COMPILER=gcc", "-DKokkos_ENABLE_SERIAL=ON",
                   "-DKokkos_ENABLE_CUDA=OFF", "-DCMAKE_BUILD_TYPE=RelWithDebInfo",
                   "-DCMAKE_CXX_FLAGS_RELWITHDEBINFO=-O2 -g"]
            gtl = {"PE_MPICH_GTL_DIR_nvidia80": "-L/opt/cray/pe/mpich/8.1.32/gtl/lib",
                   "PE_MPICH_GTL_LIBS_nvidia80": "-lmpi_gtl_cuda"}
            link = "-DCMAKE_EXE_LINKER_FLAGS=-L/opt/cray/pe/mpich/8.1.32/gtl/lib -lmpi_gtl_cuda"
            ao = dict(ARGS_ONLY="1", ATHENAK_SRC=src)
            bd = w + "/n"                         # never created: every case below only prints
            cases = [
                ("h200", "gpu", dict(ao, GPU_ARCH="HOPPER90", HOST_ARCH="SPR"), None,
                 common(bd, arch="SPR") + gpu(bd, garch="HOPPER90")),
                ("mpi_cpu", "cpu", dict(ao, MPI="1", **gtl), None, common(bd, mpi="ON") + cpu),
                ("mpi_gpu_cray", "gpu", dict(ao, MPI="1", HOST_ARCH="ZEN3", **gtl), None,
                 common(bd, mpi="ON", arch="ZEN3") + gpu(bd) + [link]),
                ("mpi_gpu_no_cray", "gpu", dict(ao, MPI="1"), None, common(bd, mpi="ON") + gpu(bd)),
                ("gpu_cray_no_mpi", "gpu", dict(ao, **gtl), None, common(bd) + gpu(bd)),
                ("mpi_gpu_accel90", "gpu", dict(ao, MPI="1", GTL_ACCEL="nvidia90", GPU_ARCH="HOPPER90",
                                                PE_MPICH_GTL_DIR_nvidia90="-L/x90", PE_MPICH_GTL_LIBS_nvidia90="-lgtl90", **gtl),
                 None, common(bd, mpi="ON") + gpu(bd, garch="HOPPER90") + ["-DCMAKE_EXE_LINKER_FLAGS=-L/x90 -lgtl90"]),
                ("mpi_extra_last", "gpu", dict(ao, MPI="1", CMAKE_EXTRA="-DMPI_CXX_COMPILER=/x/mpicxx", **gtl), None,
                 common(bd, mpi="ON") + gpu(bd) + [link, "-DMPI_CXX_COMPILER=/x/mpicxx"]),
                ("cuda_from_path", "gpu", dict(ao, CUDA_DEFAULT=w + "/no_such_toolkit"), os.path.join(b.tk, "bin"),
                 common(bd) + gpu(bd, cuda=b.tk)),
                ("cuda_home_wins", "gpu", dict(ao, CUDA_DEFAULT=w + "/no_such_toolkit", CUDA_HOME="/usr/local/cuda-12.6"),
                 os.path.join(b.tk, "bin"), common(bd) + gpu(bd)),
            ]
            for name, kind, env, pf, want in cases:
                r = b.run("c_" + name, kind, bd, env, path_first=pf)
                got = r["out"].rstrip("\n").split("\n") if r["out"] else []
                C[name] = {"rc": r["rc"], "got": got, "want": want, "as_expected": r["rc"] == 0 and got == want,
                           "err": r["err"]}
            r = b.run("c_mpi_bad", "cpu", bd, dict(ao, MPI="yes"))
            C["mpi_bad_value"] = {"rc": r["rc"], "as_expected": r["rc"] != 0 and "MPI='yes' must be 1 or 0" in r["err"]}
            # no toolkit anywhere: PATH without any nvcc
            clean_path = os.pathsep.join(p for p in b.env["PATH"].split(os.pathsep)
                                         if not os.path.exists(os.path.join(p, "nvcc")))
            r = b.run("c_no_cuda", "gpu", bd, dict(ao, CUDA_DEFAULT=w + "/no_such_toolkit", PATH=clean_path))
            C["no_toolkit"] = {"rc": r["rc"], "as_expected": r["rc"] != 0 and "no nvcc is on PATH" in r["err"]}
            C["args_only_creates_nothing"] = {"as_expected": not os.path.exists(bd)
                                              and not cmake_calls(out, "new", "args_only")
                                              and not any(cmake_calls(out, "new", "c_" + n[0]) for n in cases)}
        b.close()

    for c in sorted(P["old"]):
        o, n = cmake_calls(out, "old", c), cmake_calls(out, "new", c)
        ch[f"P3 {c}: {len(o)} cmake calls before, {len(n)} after, equal argument lists"] = (
            o == n and len(o) > 0 and P["old"][c]["rc"] == P["new"][c]["rc"] == 0)
    ch["P3: the first call of a case configures and builds, the second only builds (both scripts)"] = all(
        [("-B" in x) for x in cmake_calls(out, ph, "gpu")] == [True, False]
        and [("-B" in x) for x in cmake_calls(out, ph, "gpu_again")] == [False] for ph in ("old", "new"))
    ch["P4: %d stamps of existing build directories found, none of them touched" % len(stamps)] = (
        len(stamps) >= 2 and all(s["untouched"] for s in stamps))
    old_ok = [s for s in stamps if seeded[s["name"]]["old"]["configure_calls"] == 0 and seeded[s["name"]]["old"]["rc"] == 0]
    older = [s["dir"] for s in stamps if s not in old_ok]
    ch["P4: the changed script prints for every directory the lines of its stamp (ARGS_ONLY), %d of %d "
       "(stamps the base script itself would configure again are left out: %d)" % (
           sum(s["args_only_equal"] for s in old_ok), len(old_ok), len(older))] = (
        len(old_ok) >= 2 and all(s["args_only_equal"] for s in old_ok))
    ch["P4: a directory seeded with a stamp is not configured again by the changed script (only --build), %d of %d" % (
        sum(seeded[s["name"]]["new"]["configure_calls"] == 0 and seeded[s["name"]]["new"]["build_calls"] == 1
            for s in old_ok), len(old_ok))] = all(
        seeded[s["name"]]["new"]["configure_calls"] == 0 and seeded[s["name"]]["new"]["build_calls"] == 1
        and seeded[s["name"]]["new"]["rc"] == 0 for s in old_ok)
    ch["P4: where the base script would configure again, so does the changed one (same behaviour), %d stamps" % len(older)] = all(
        seeded[s["name"]]["new"]["configure_calls"] == seeded[s["name"]]["old"]["configure_calls"]
        and seeded[s["name"]]["new"]["rc"] == seeded[s["name"]]["old"]["rc"] for s in stamps if s not in old_ok)
    for name, v in C.items():
        ch[f"new variables, {name}: as written beforehand"] = v["as_expected"]
    S.update(stamps=[{k: v for k, v in s.items() if k != "text"} for s in stamps], seeded=seeded,
             stamps_the_base_would_reconfigure=older, part_a={ph: {c: {"rc": v["rc"], "err": v["err"] if v["rc"] else ""}
                                                                  for c, v in P[ph].items()} for ph in P},
             part_c=C, checks=ch, verdict="PASS" if all(ch.values()) else "FAIL")
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
        f.write("\n")
    for k, v in ch.items():
        print("%-130s %s" % (k, "held" if v else "FAILED"))

    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(8.6, 7.4), gridspec_kw=dict(width_ratios=[0.7, 1.5, 0.7]))
    fig.subplots_adjust(left=0.12, right=0.985, bottom=0.07, top=0.95, wspace=1.15)
    blue, orange = fs.SERIES[0], fs.SERIES[1]

    def grid(ax, rows, cols, cell, title):
        for i, r in enumerate(rows):
            for j in range(len(cols)):
                okv, txt = cell(r, j)
                ax.plot(j, i, "s", ms=min(13.0, 380.0 / max(len(rows), 1)), color="0.6" if okv is None else (blue if okv else orange),
                        alpha=0.85)
                ax.text(j, i, txt, ha="center", va="center", fontsize=5.5, color="white")
        ax.set_xticks(range(len(cols)))
        ax.set_xticklabels(cols, fontsize=6.5)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r if isinstance(r, str) else r["label"] for r in rows], fontsize=6.5)
        ax.set_xlim(-0.6, len(cols) - 0.4)
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.set_title(title, fontsize=8)

    ca = sorted(P["old"])
    grid(axs[0], ca, ["calls equal\n(after/before)"],
         lambda c, j: (cmake_calls(out, "old", c) == cmake_calls(out, "new", c),
                       "%d/%d" % (len(cmake_calls(out, "new", c)), len(cmake_calls(out, "old", c)))),
         "(a) nothing new set")
    ok_names = {s["name"] for s in old_ok}
    rows = [dict(s, label=os.path.basename(s["dir"])[:22] + " (%s)" % s["kind"]) for s in stamps]
    grid(axs[1], rows, ["list = stamp\n(lines)", "configures\nagain (base)", "configures\nagain (changed)"],
         lambda s, j: ((s["args_only_equal"] if s["name"] in ok_names else None, str(s["lines"])) if j == 0 else
                       ((seeded[s["name"]]["old" if j == 1 else "new"]["configure_calls"] == 0),
                        "no" if seeded[s["name"]]["old" if j == 1 else "new"]["configure_calls"] == 0 else "yes")),
         "(b) stamps of existing build directories")
    cc = list(C)
    grid(axs[2], cc, ["as written\nbeforehand"], lambda c, j: (C[c]["as_expected"], "ok" if C[c]["as_expected"] else "no"),
         "(c) new variables")
    fs.save(fig, os.path.join(out, "fig_build_args"))
    plt.close(fig)
    print("TEST", S["verdict"])
    return 0 if S["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
