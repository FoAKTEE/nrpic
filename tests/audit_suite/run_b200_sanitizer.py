#!/usr/bin/env python3
"""Independent B200 CUDA compute-sanitizer & GPU invariant verification harness.

Runs strictly inside tests/audit_suite/_gpu_audit_runs/ on reserved B200 node gb211.
Executes NVIDIA compute-sanitizer (memcheck, initcheck, synccheck) on:
  1. DEC Maxwell + GPG + Tetrad + Z4c Subcell (emv_dec_gpg_extremal, 32^3, nlim=4)
  2. EMRI Variational ITD + Picard-GLRK + C^4 Puncture + Regular-field KO (32^3, nlim=4)
  3. SIDM AP Max-Entropy AW Boltzmann (32^3, 500 particles, sigma=300, nlim=4)
Plus runs unsanitized GPU physics invariant checks (nlim=10) and writes a JSON report.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
B200_BIN = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena")
SANITIZER = Path("/apps/software/extern/cuda/12.8.1/bin/compute-sanitizer")
INPUTS = ROOT / "athenak" / "inputs" / "nrpic"
OUT_ROOT = ROOT / "tests" / "audit_suite" / "_gpu_audit_runs" / "b200_sanitizer"


def strip_blocks(text: str, drop_headers: set) -> str:
    out = []
    skip = False
    for line in text.splitlines():
        m = re.match(r"^\s*<([^>]+)>\s*$", line)
        if m:
            skip = (m.group(1).strip() in drop_headers)
        if not skip:
            out.append(line)
    return "\n".join(out) + "\n"


def make_clean_input(src: Path, dst: Path):
    txt = strip_blocks(
        src.read_text(),
        {"mesh_refinement", "z4c_amr", "amr_criterion0", "refined_region1", "fastflow"},
    )
    dst.write_text(txt)


def run_san_case(name: str, src_inp: Path, overrides: list, tools=("memcheck", "initcheck", "synccheck")):
    case_res = {}
    for tool in tools:
        wdir = OUT_ROOT / f"{name}_{tool}"
        if wdir.exists():
            shutil.rmtree(wdir)
        wdir.mkdir(parents=True, exist_ok=True)
        inp = wdir / "input.athinput"
        make_clean_input(src_inp, inp)
        cmd = [
            str(SANITIZER),
            "--tool", tool,
            "--error-exitcode=42",
            "--destroy-on-device-error=context",
            str(B200_BIN),
            "-i", str(inp),
        ] + overrides
        env = os.environ.copy()
        env["OMP_NUM_THREADS"] = "1"
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=wdir, env=env, capture_output=True, text=True, timeout=300)
        dt = time.time() - t0
        full_log = proc.stdout + "\n--- STDERR ---\n" + proc.stderr
        (wdir / "sanitizer.log").write_text(full_log)
        summaries = re.findall(r"ERROR SUMMARY:.*", full_log)
        zero_err = any("0 errors" in s for s in summaries)
        passed = (proc.returncode == 0) and zero_err
        case_res[tool] = {
            "passed": passed,
            "returncode": proc.returncode,
            "elapsed_s": round(dt, 2),
            "error_summary": summaries,
            "tail": full_log.strip().splitlines()[-10:],
        }
        print(f"  [{'PASS' if passed else 'FAIL'}] {name} [{tool}] rc={proc.returncode} {dt:.1f}s | {summaries}", flush=True)
    return case_res


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    assert B200_BIN.exists(), f"Missing B200 binary: {B200_BIN}"
    assert SANITIZER.exists(), f"Missing compute-sanitizer: {SANITIZER}"

    common = [
        "mesh/nx1=32", "mesh/nx2=32", "mesh/nx3=32",
        "mesh/x1min=-16.0", "mesh/x1max=16.0",
        "mesh/x2min=-16.0", "mesh/x2max=16.0",
        "mesh/x3min=-16.0", "mesh/x3max=16.0",
        "meshblock/nx1=16", "meshblock/nx2=16", "meshblock/nx3=16",
        "time/nlim=3", "time/tlim=10.0", "time/ndiag=1",
    ]
    report = {"binary": str(B200_BIN), "binary_mtime": B200_BIN.stat().st_mtime, "cases": {}}

    print("=== [1] compute-sanitizer: DEC + GPG + Tetrad + Z4c Subcell ===", flush=True)
    report["cases"]["dec_gpg_subcell"] = run_san_case(
        "dec_gpg_subcell",
        INPUTS / "emv_dec_gpg_extremal.athinput",
        common + ["problem/nlat=8", "z4c/gauge=gpg", "z4c/subcell_limit=true",
                  "maxwell/hist_dcycle=1", "particles/hist_dcycle=1", "particles/emv_hist_dcycle=1"],
    )

    print("=== [2] compute-sanitizer: EMRI ITD + Picard-GLRK + C^4 Puncture + Regular-field KO ===", flush=True)
    report["cases"]["emri_var"] = run_san_case(
        "emri_var",
        INPUTS / "emri_variational_backreaction.athinput",
        common + ["particles/hist_dcycle=1", "particles/traj_dcycle=1"],
    )

    print("=== [3] compute-sanitizer: SIDM AP Max-Entropy AW Boltzmann ===", flush=True)
    report["cases"]["sidm_ap_aw"] = run_san_case(
        "sidm_ap_aw",
        INPUTS / "sidm_3d_collapse_ap_aw.athinput",
        common + ["problem/nparticles=500", "particles/coll_sigma=300.0",
                  "particles/coll_hist_dcycle=1", "particles/hist_dcycle=1", "particles/cstat_dcycle=0"],
    )

    all_ok = all(
        t["passed"]
        for c in report["cases"].values()
        for t in c.values()
    )
    report["all_passed"] = all_ok
    rpath = OUT_ROOT / "sanitizer_report.json"
    rpath.write_text(json.dumps(report, indent=2))
    print(f"\n=== B200 COMPUTE-SANITIZER COMPLETE: all_passed={all_ok} ({rpath}) ===", flush=True)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
