#!/usr/bin/env python3
"""Independent CPU End-to-End Multi-Rank Verification Suite for variational-nrpic.

Runs strictly inside tests/audit_suite/_cpu_runs/ using the freshly built CPU MPI binary
(read-only on athenak/ and inputs/). Strips AMR/refined_region blocks into clean coarse
32^3 (8 MeshBlock) test configs so every test finishes in seconds and uses <1 GiB RAM.
Verifies:
  0. Standalone C++ header unit audit (audit_cpp_units.cpp) -> 21/21 PASS
  1. E1: DEC Maxwell (div_h B = 0, local div_h E - 4*pi*rho_Q, clean_e=clean_b=false)
         + GPG vs 1+log lapse + Tetrad + Z4c Subcell + 1-rank vs 2-rank MPI parity
  2. E2: EMRI 1-rank vs 2-rank MPI (np==0 collective safety, Variational ITD +
         Picard-GLRK + C^4 puncture + Regular-field KO)
  3. E3: SIDM AP Max-Entropy AW (4-momentum < 1e-13, H-theorem dS >= 0, 1r vs 2r parity)
"""

import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
CPU_BIN = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_cpu/src/athena")
INPUTS = ROOT / "athenak" / "inputs" / "nrpic"
AUDIT_DIR = ROOT / "tests" / "audit_suite"
RUN_ROOT = AUDIT_DIR / "_cpu_runs"
MPIRUN = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/bin/mpirun"

FAILURES = []


def check(cond, label, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"  [{tag}] {label}" + (f" | {detail}" if detail else ""), flush=True)
    if not cond:
        FAILURES.append(f"{label}: {detail}")


def strip_blocks(text: str, drop_headers: set) -> str:
    """Remove named <block> sections cleanly from an .athinput text."""
    out = []
    skip = False
    for line in text.splitlines():
        m = re.match(r"^\s*<([^>]+)>\s*$", line)
        if m:
            hdr = m.group(1).strip()
            skip = (hdr in drop_headers)
        if not skip:
            out.append(line)
    return "\n".join(out) + "\n"


def parse_hst(path: Path):
    """Parse AthenaK / NRPIC / Maxwell / Coll / Bench .hst file -> (cols, rows)."""
    cols = []
    rows = []
    with open(path, "r") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                found = re.findall(r"\[\d+\]=([^\s]+)", s)
                if found:
                    cols = found
                else:
                    # Also handle "# 1:cycle 2:time ..." format
                    found2 = re.findall(r"\d+:([^\s]+)", s)
                    if found2:
                        cols = found2
                continue
            parts = s.split()
            try:
                vals = [float(x) for x in parts]
            except ValueError:
                continue
            rows.append(vals)
    return cols, rows


def check_finite_rows(rows, label, cols=None, allow_ah_nan=False):
    ah_found_idx = None
    ah_cols = set()
    if allow_ah_nan and cols:
        for idx, c in enumerate(cols):
            if c == "ah_found":
                ah_found_idx = idx
            elif c.startswith("ah_"):
                ah_cols.add(idx)
    bad = 0
    for r in rows:
        no_ah = (ah_found_idx is not None and ah_found_idx < len(r) and r[ah_found_idx] == 0.0)
        for j, v in enumerate(r):
            if no_ah and j in ah_cols:
                continue
            if not math.isfinite(v):
                bad += 1
    check(bad == 0 and len(rows) > 0, f"{label} finite & non-empty", f"rows={len(rows)}, nonfinite={bad}")
    return bad == 0 and len(rows) > 0


def compare_hst(p1: Path, p2: Path, label: str, rtol: float = 1e-10, atol: float = 1e-12):
    c1, r1 = parse_hst(p1)
    c2, r2 = parse_hst(p2)
    if len(r1) == 0 or len(r1) != len(r2):
        check(False, f"{label} row count match", f"1r={len(r1)} vs 2r={len(r2)}")
        return
    max_rel = 0.0
    max_abs = 0.0
    worst_col = ""
    for i, (row1, row2) in enumerate(zip(r1, r2)):
        n = min(len(row1), len(row2))
        for j in range(n):
            cname = c1[j] if j < len(c1) else f"col{j}"
            if any(k in cname.lower() for k in ("wall", "zcs", "perf", "sec")):
                continue
            a, b = row1[j], row2[j]
            if math.isnan(a) and math.isnan(b):
                continue
            da = abs(a - b)
            dr = da / max(abs(a), abs(b), 1.0)
            if dr > max_rel:
                max_rel = dr
                max_abs = da
                worst_col = f"row{i}:{cname}({a:.6e} vs {b:.6e})"
    ok = (max_rel <= rtol) or (max_abs <= atol)
    check(ok, f"{label} 1r vs 2r parity", f"max_rel={max_rel:.3e}, max_abs={max_abs:.3e} at {worst_col}")


def run_athena(name: str, src_athinput: Path, overrides: list, nranks: int = 1, timeout: int = 240):
    workdir = RUN_ROOT / name
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    # Strip AMR / refined_region / fastflow blocks to guarantee uniform 32^3 (8 MeshBlocks)
    clean_text = strip_blocks(
        src_athinput.read_text(),
        {"mesh_refinement", "z4c_amr", "amr_criterion0", "refined_region1", "fastflow"},
    )
    local_inp = workdir / "input.athinput"
    local_inp.write_text(clean_text)

    cmd = [MPIRUN, "--mca", "plm", "isolated", "--oversubscribe", "-np", str(nranks), str(CPU_BIN)]
    cmd += ["-i", str(local_inp)] + overrides

    env = os.environ.copy()
    for k in list(env.keys()):
        if k.startswith(("PMIX_", "PMI_", "SLURM_STEP", "SLURM_PMIX")) or k in (
            "SLURM_PROCID", "SLURM_LOCALID", "SLURM_NTASKS", "SLURM_NPROCS", "SLURM_GTIDS"
        ):
            env.pop(k, None)
    env["OMP_NUM_THREADS"] = "2" if nranks == 1 else "1"
    env["OMP_PROC_BIND"] = "false"
    env["PMIX_MCA_psec"] = "native"
    env["OMPI_MCA_pml"] = "ob1"
    env["OMPI_MCA_btl"] = "self,vader"
    env["OMPI_MCA_opal_warn_on_missing_libcuda"] = "0"
    env["OMPI_MCA_orte_base_help_aggregate"] = "1"

    t0 = time.time()
    with open(workdir / "stdout.log", "w") as fout, open(workdir / "stderr.log", "w") as ferr:
        proc = subprocess.run(cmd, cwd=workdir, stdout=fout, stderr=ferr, timeout=timeout, env=env)
    dt = time.time() - t0
    ok = (proc.returncode == 0)
    out_tail = (workdir / "stdout.log").read_text().strip().splitlines()[-4:]
    err_tail = (workdir / "stderr.log").read_text().strip().splitlines()[-4:]
    check(ok, f"Run {name} ({nranks}r) exit=0", f"rc={proc.returncode}, elapsed={dt:.1f}s" + ("" if ok else f", err={err_tail}, out={out_tail}"))
    return workdir, ok


def run_standalone_cpp():
    print("\n=== [0] Standalone C++ Header Unit Audit ===", flush=True)
    exe = AUDIT_DIR / "_audit_cpp_units"
    cmd = [
        "g++", "-O3", "-std=c++17", "-DNRPIC_STANDALONE",
        "-I", str(ROOT / "athenak" / "src"),
        str(AUDIT_DIR / "audit_cpp_units.cpp"), "-o", str(exe), "-lm"
    ]
    c = subprocess.run(cmd, capture_output=True, text=True)
    check(c.returncode == 0, "Compile audit_cpp_units.cpp", c.stderr.strip()[:200])
    if c.returncode == 0:
        r = subprocess.run([str(exe)], capture_output=True, text=True)
        print(r.stdout, flush=True)
        check(r.returncode == 0, "Execute audit_cpp_units (21/21 checks)", f"rc={r.returncode}")


def test_e1_dec_gpg_subcell():
    print("\n=== [E1] DEC Maxwell + GPG vs 1+log + Tetrad + Z4c Subcell (1r & 2r MPI) ===", flush=True)
    inp = INPUTS / "emv_dec_gpg_extremal.athinput"
    base_ov = [
        "mesh/nx1=32", "mesh/nx2=32", "mesh/nx3=32",
        "mesh/x1min=-16.0", "mesh/x1max=16.0",
        "mesh/x2min=-16.0", "mesh/x2max=16.0",
        "mesh/x3min=-16.0", "mesh/x3max=16.0",
        "meshblock/nx1=16", "meshblock/nx2=16", "meshblock/nx3=16",
        "time/nlim=6", "time/tlim=10.0", "time/ndiag=2",
        "maxwell/hist_dcycle=1", "particles/hist_dcycle=1", "particles/emv_hist_dcycle=1",
        "problem/nlat=10",
    ]
    d1, ok1 = run_athena("e1_dec_gpg_1r", inp, base_ov + ["z4c/gauge=gpg", "z4c/subcell_limit=true"], nranks=1)
    d2, ok2 = run_athena("e1_dec_gpg_2r", inp, base_ov + ["z4c/gauge=gpg", "z4c/subcell_limit=true"], nranks=2)
    d3, ok3 = run_athena("e1_dec_1plog_1r", inp, base_ov + ["z4c/gauge=1+log", "problem/lapse_init=precollapse", "z4c/subcell_limit=true"], nranks=1)

    if ok1:
        print(f"    E1 outputs: {[p.name for p in sorted(d1.glob('*.hst'))]}", flush=True)
        em_files = sorted(d1.glob("*.maxwell.hst"))
        check(len(em_files) > 0, "E1 .maxwell.hst generated", str([p.name for p in em_files]))
        if em_files:
            cols, rows = parse_hst(em_files[0])
            print(f"    .maxwell.hst cols: {cols}", flush=True)
            if check_finite_rows(rows, "E1 .maxwell.hst"):
                cmap = {c: idx for idx, c in enumerate(cols)}
                for c in cols:
                    if any(k in c.lower() for k in ("divb", "dive", "gauss", "psi", "phi")):
                        idx = cmap[c]
                        vals = [abs(r[idx]) for r in rows if idx < len(r)]
                        vmax = max(vals)
                        print(f"    {c}: t0={vals[0]:.3e}, tend={vals[-1]:.3e}, max={vmax:.3e}", flush=True)
                        if "divb" in c.lower():
                            check(vmax < 1e-12, f"E1 {c} machine-precision (<1e-12)", f"max={vmax:.3e}")
                        elif "dive" in c.lower() or "gauss" in c.lower():
                            check(vmax < 1e-10, f"E1 {c} exact local Gauss (<1e-10)", f"max={vmax:.3e}")
                        elif c.lower() in ("max_psi", "max_phi", "rms_psi", "rms_phi"):
                            check(vmax == 0.0, f"E1 {c} zero Dedner cleaning", f"max={vmax:.3e}")
        for pat in ("*.emv.hst", "*.nrpic.hst", "*.extremal.hst"):
            fs = sorted(d1.glob(pat))
            if fs:
                c, r = parse_hst(fs[0])
                print(f"    {fs[0].name}: {len(r)} rows, cols={c[:10]}...", flush=True)
                check_finite_rows(r, f"E1 {fs[0].name}", cols=c, allow_ah_nan=("extremal" in pat))

    if ok1 and ok2:
        for pat in ("*.maxwell.hst", "*.emv.hst", "*.nrpic.hst", "*.extremal.hst"):
            f1 = sorted(d1.glob(pat))
            f2 = sorted(d2.glob(pat))
            if f1 and f2:
                compare_hst(f1[0], f2[0], f"E1 {f1[0].name}", rtol=1e-10, atol=1e-12)

    if ok1 and ok3:
        for pat in ("*.extremal.hst", "*.nrpic.hst"):
            f1 = sorted(d1.glob(pat))
            f3 = sorted(d3.glob(pat))
            if f1 and f3:
                c1, r1 = parse_hst(f1[0])
                c3, r3 = parse_hst(f3[0])
                alp_idx = [i for i, c in enumerate(c1) if "alp" in c.lower()]
                if alp_idx and r1 and r3:
                    ai = alp_idx[0]
                    a_gpg = r1[-1][ai]
                    a_1plog = r3[-1][ai]
                    check(abs(a_gpg - a_1plog) > 1e-3, "E1 GPG vs 1+log distinct lapse",
                          f"file={f1[0].name} col={c1[ai]}: gpg={a_gpg:.6f} vs 1+log={a_1plog:.6f}")
                    break


def test_e2_emri_multirank():
    print("\n=== [E2] EMRI 1-Rank vs 2-Rank MPI (np==0 collective safety + ITD + Picard-GLRK + C^4 Puncture) ===", flush=True)
    inp = INPUTS / "emri_variational_backreaction.athinput"
    ov = [
        "mesh/nx1=32", "mesh/nx2=32", "mesh/nx3=32",
        "mesh/x1min=-16.0", "mesh/x1max=16.0",
        "mesh/x2min=-16.0", "mesh/x2max=16.0",
        "mesh/x3min=-16.0", "mesh/x3max=16.0",
        "meshblock/nx1=16", "meshblock/nx2=16", "meshblock/nx3=16",
        "time/nlim=6", "time/tlim=20.0", "time/ndiag=2",
        "particles/hist_dcycle=1", "particles/traj_dcycle=1",
    ]
    d1, ok1 = run_athena("e2_emri_1r", inp, ov, nranks=1)
    d2, ok2 = run_athena("e2_emri_2r", inp, ov, nranks=2)
    if ok1 and ok2:
        print(f"    E2 outputs: {[p.name for p in sorted(d1.glob('*')) if p.suffix in ('.hst', '.txt')]}", flush=True)
        for pat in ("*.nrpic.hst", "*.bench.hst"):
            f1 = sorted(d1.glob(pat))
            f2 = sorted(d2.glob(pat))
            if f1 and f2:
                c1, r1 = parse_hst(f1[0])
                check_finite_rows(r1, f"E2 {f1[0].name} (1r)", cols=c1)
                compare_hst(f1[0], f2[0], f"E2 {f1[0].name}", rtol=1e-10, atol=1e-12)
        t1 = sorted(d1.glob("*.traj*"))
        t2 = sorted(d2.glob("*.traj*"))
        if t1 and t2:
            b1, b2 = t1[0].read_bytes(), t2[0].read_bytes()
            check(len(b1) > 0 and len(b1) == len(b2), f"E2 {t1[0].name} binary size parity", f"1r={len(b1)}B vs 2r={len(b2)}B")


def test_e3_sidm_ap_aw():
    print("\n=== [E3] SIDM AP Max-Entropy AW (4-mom cons & H-theorem, 1r & 2r MPI) ===", flush=True)
    inp = INPUTS / "sidm_3d_collapse_ap_aw.athinput"
    ov = [
        "mesh/nx1=32", "mesh/nx2=32", "mesh/nx3=32",
        "mesh/x1min=-16.0", "mesh/x1max=16.0",
        "mesh/x2min=-16.0", "mesh/x2max=16.0",
        "mesh/x3min=-16.0", "mesh/x3max=16.0",
        "meshblock/nx1=16", "meshblock/nx2=16", "meshblock/nx3=16",
        "time/nlim=6", "time/tlim=20.0", "time/ndiag=2",
        "particles/coll_sigma=300.0",
        "particles/coll_hist_dcycle=1", "particles/hist_dcycle=1", "particles/cstat_dcycle=0",
        "problem/nparticles=2000",
    ]
    d1, ok1 = run_athena("e3_sidm_1r", inp, ov, nranks=1)
    d2, ok2 = run_athena("e3_sidm_2r", inp, ov, nranks=2)
    if ok1:
        cf = sorted(d1.glob("*.coll.hst"))
        check(len(cf) > 0, "E3 .coll.hst generated", str([p.name for p in cf]))
        if cf:
            cols, rows = parse_hst(cf[0])
            print(f"    .coll.hst cols: {cols}", flush=True)
            if check_finite_rows(rows, "E3 .coll.hst"):
                cmap = {c: idx for idx, c in enumerate(cols)}
                for c in cols:
                    idx = cmap[c]
                    vals = [r[idx] for r in rows if idx < len(r)]
                    if any(k in c.lower() for k in ("ds", "de", "dp", "ap", "coll", "bad", "noroot")):
                        print(f"    {c}: min={min(vals):.3e}, max={max(vals):.3e}, last={vals[-1]:.3e}", flush=True)
                for ec in [c for c in cols if "rel_de" in c.lower() or "rel_dp" in c.lower()]:
                    vmax = max(abs(r[cmap[ec]]) for r in rows)
                    check(vmax < 1e-13, f"E3 {ec} < 1e-13", f"max={vmax:.3e}")
                for sc in [c for c in cols if "min_ds" in c.lower()]:
                    vmin = min(r[cmap[sc]] for r in rows)
                    check(vmin >= -1e-12, f"E3 {sc} >= 0 (H-theorem)", f"min={vmin:.3e}")
                for sc in [c for c in cols if "sum_ds" in c.lower()]:
                    vmax = max(r[cmap[sc]] for r in rows)
                    check(vmax > 0.0, f"E3 {sc} > 0 (active AP-AW entropy production)", f"max={vmax:.3e}")
    if ok1 and ok2:
        for pat in ("*.coll.hst", "*.nrpic.hst", "*.bench.hst"):
            f1 = sorted(d1.glob(pat))
            f2 = sorted(d2.glob(pat))
            if f1 and f2:
                compare_hst(f1[0], f2[0], f"E3 {f1[0].name}", rtol=1e-10, atol=1e-12)


def main():
    assert CPU_BIN.exists(), f"Missing CPU binary: {CPU_BIN}"
    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    run_standalone_cpp()
    test_e1_dec_gpg_subcell()
    test_e2_emri_multirank()
    test_e3_sidm_ap_aw()
    print(f"\n=== CPU E2E AUDIT COMPLETE: {len(FAILURES)} failures ===", flush=True)
    for f in FAILURES:
        print(f"  FAILURE: {f}", flush=True)
    sys.exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()
