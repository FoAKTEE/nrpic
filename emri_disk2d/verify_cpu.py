#!/usr/bin/env python3
"""
Verify CPU+MPI sanity checks for emri_disk_2d (run inside a single-task Slurm allocation):
  1. Single-BH disk equilibrium (q=0, tlim=5.0 M, 8 MPI ranks)
  2. Dynamic AMR + moving secondary + circular-orbit identity + 1-vs-4 MPI parity (Q=100, tlim=2.5 M)
  3. Restart continuity from t=1.25 M -> t=2.5 M (4 MPI ranks)
"""

import argparse
import os
import shutil
import subprocess
from pathlib import Path
import numpy as np

RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/cpu_checks")
CPU_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_cpu/src/athena")
MPI_BIN = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/bin/mpirun"
MPI_LIB = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/lib"
GCC_LIB = "/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354/lib64"

STRIP_ENV_VARS = (
    "SLURM_NTASKS",
    "SLURM_NPROCS",
    "SLURM_TASKS_PER_NODE",
    "SLURM_STEP_ID",
    "SLURM_STEPID",
    "SLURM_STEP_NUM_TASKS",
    "SLURM_PMIX_MAPPING_SERV",
    "SLURM_PMIXP_ABORT_AGENT_PORT",
    "PMIX_NAMESPACE",
    "PMIX_RANK",
    "PMIX_SERVER_URI",
    "PMIX_SERVER_URI2",
    "PMIX_SERVER_URI3",
    "PMIX_SERVER_URI21",
    "PMIX_SECURITY_MODE",
    "PMIX_GDS_MODULE",
    "PMI_FD",
    "PMI_JOBID",
    "PMI_RANK",
    "PMI_SIZE",
)


def parse_hst(path: Path):
    cols = []
    rows = []
    with open(path, "r") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                if "[1]=time" in s:
                    for tok in s.split():
                        if "=" in tok:
                            cols.append(tok.split("=", 1)[1])
                continue
            rows.append([float(x) for x in s.split()])
    arr = np.asarray(rows, dtype=np.float64)
    return cols, arr


def build_mpi_env():
    env = os.environ.copy()
    for key in list(env.keys()):
        if key.startswith(("SLURM_", "PMIX_", "PMI_")):
            env.pop(key, None)
    env["LD_LIBRARY_PATH"] = f"{MPI_LIB}:{GCC_LIB}:" + env.get("LD_LIBRARY_PATH", "")
    env["OMP_NUM_THREADS"] = "1"
    env["OMPI_MCA_pml"] = "ob1"
    env["OMPI_MCA_btl"] = "self,vader"
    return env


def spawn_case(nranks: int, rdir: Path, args: list[str]):
    env = build_mpi_env()
    cmd = [
        MPI_BIN,
        "--oversubscribe",
        "--bind-to",
        "none",
        "-np",
        str(nranks),
        str(CPU_EXE),
        *args,
        "-d",
        str(rdir),
    ]
    log_path = rdir / "stdout.log"
    print(f"Running ({nranks} ranks) in {rdir}: {' '.join(cmd)}", flush=True)
    lf = open(log_path, "w")
    proc = subprocess.Popen(cmd, cwd=rdir, env=env, stdout=lf, stderr=subprocess.STDOUT, text=True)
    return proc, lf, log_path


def wait_case(proc, lf, log_path: Path, rdir: Path):
    rc = proc.wait()
    lf.close()
    if rc != 0:
        print(log_path.read_text()[-4000:])
        raise RuntimeError(f"Run failed in {rdir} with rc={rc}")


def run_case(nranks: int, rdir: Path, args: list[str]):
    proc, lf, log_path = spawn_case(nranks, rdir, args)
    wait_case(proc, lf, log_path, rdir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse-c1-c2", action="store_true",
                    help="Reuse already-completed C1 and C2 outputs and run C3 restart check")
    args = ap.parse_args()

    # Clean previous outputs in directories that will be re-run
    clean_subs = ["C3_Q100_restart"] if args.reuse_c1_c2 else [
        "C1_single_bh_eq", "C2_Q100_np1", "C2_Q100_np4", "C3_Q100_restart", "C2_Q100_np2"
    ]
    for sub in clean_subs:
        sdir = RUN_ROOT / sub
        if not sdir.exists():
            continue
        for pat in ["*.hst", "*.log", ".nfs*"]:
            for p in sdir.glob(pat):
                try:
                    p.unlink()
                except OSError:
                    pass
        for d in ["bin", "rst"]:
            if (sdir / d).exists():
                shutil.rmtree(sdir / d)

    # 1. Single-BH equilibrium (8 ranks)
    c1 = RUN_ROOT / "C1_single_bh_eq"
    if not args.reuse_c1_c2:
        run_case(8, c1, ["-i", str(c1 / "input.athinput")])
    cols1, a1 = parse_hst(c1 / "emri_disk.user.hst")
    idx = {c: i for i, c in enumerate(cols1)}
    mdisk0 = a1[0, idx["M_disk"]]
    mdisk1 = a1[-1, idx["M_disk"]]
    rel_dm = abs(mdisk1 - mdisk0) / mdisk0
    hr_final = a1[-1, idx["hr_num"]] / mdisk1
    wmax = np.max(a1[:, idx["W_max"]])
    print(
        f"[C1] M_disk: {mdisk0:.6e} -> {mdisk1:.6e} (rel={rel_dm:.3e}), "
        f"H/R={hr_final:.5f}, W_max={wmax:.4f}, nmb={a1[-1, idx['nmb_tot']]:.0f}",
        flush=True,
    )
    assert np.all(np.isfinite(a1)), "Non-finite values in C1"
    assert rel_dm < 1.0e-2, f"Disk mass drift too large: {rel_dm}"
    assert abs(hr_final - 0.07) < 0.01, f"H/R drifted: {hr_final}"
    assert wmax < 2.0, f"Unphysical W_max: {wmax}"

    # 2. Moving secondary Q=100: 1 rank vs 4 ranks (run concurrently within 16-CPU allocation)
    c2_1 = RUN_ROOT / "C2_Q100_np1"
    c2_4 = RUN_ROOT / "C2_Q100_np4"
    if not args.reuse_c1_c2:
        p1, l1, lp1 = spawn_case(1, c2_1, ["-i", str(c2_1 / "input.athinput")])
        p4, l4, lp4 = spawn_case(4, c2_4, ["-i", str(c2_4 / "input.athinput")])
        wait_case(p1, l1, lp1, c2_1)
        wait_case(p4, l4, lp4, c2_4)

    cols2, a2_1 = parse_hst(c2_1 / "emri_disk.user.hst")
    _, a2_4 = parse_hst(c2_4 / "emri_disk.user.hst")
    idx2 = {c: i for i, c in enumerate(cols2)}
    assert a2_1.shape == a2_4.shape, f"Shape mismatch np1 vs np4: {a2_1.shape} vs {a2_4.shape}"
    # Combined abs+rel metric prevents near-zero symmetric sums (e.g. T_grav(0)~6e-5 with 1e-14 ULP)
    # from inflating relative error while strictly enforcing <1e-11 across all columns.
    rel_parity = np.max(np.abs(a2_1 - a2_4) / np.maximum(np.abs(a2_1), 1.0e-2))
    mdisk_parity = np.max(np.abs(a2_1[:, idx2["M_disk"]] - a2_4[:, idx2["M_disk"]]) /
                          np.abs(a2_1[:, idx2["M_disk"]]))
    omega_orb = 1.0 / (10.0 ** 1.5)
    tgrav0 = a2_4[0, idx2["T_grav_tot"]]
    tnewt0 = a2_4[0, idx2["T_newt_tot"]]
    tgrav = a2_4[-1, idx2["T_grav_tot"]]
    tnewt = a2_4[-1, idx2["T_newt_tot"]]
    pgrav = a2_4[-1, idx2["P_grav_tot"]]
    circ_err = abs(pgrav - omega_orb * tgrav) / max(abs(pgrav), 1.0e-30)
    t_ratio = tgrav / tnewt if abs(tnewt) > 0.0 else float("nan")
    r2_end = np.hypot(a2_4[-1, idx2["x2_pos"]], a2_4[-1, idx2["y2_pos"]])
    r2_exact = 10.0 / (1.0 + 0.01)
    r2_err = abs(r2_end - r2_exact) / r2_exact
    nmb_min = np.min(a2_4[:, idx2["nmb_tot"]])
    nmb_max = np.max(a2_4[:, idx2["nmb_tot"]])
    print(
        f"[C2] 1-vs-4 MPI scaled diff={rel_parity:.3e} (M_disk rel={mdisk_parity:.3e}), "
        f"P/(Omega*T)-1={circ_err:.3e}, r2_err={r2_err:.3e}, nmb in [{nmb_min:.0f}, {nmb_max:.0f}]\n"
        f"     T_grav(0)={tgrav0:.6e}, T_newt(0)={tnewt0:.6e}; "
        f"T_grav(end)={tgrav:.6e}, T_newt(end)={tnewt:.6e}, T_grav/T_newt={t_ratio:.4f}",
        flush=True,
    )
    assert rel_parity < 1.0e-11 and mdisk_parity < 1.0e-12, f"MPI parity mismatch: {rel_parity}, {mdisk_parity}"
    assert circ_err < 1.0e-10, f"Circular orbit power/torque identity violated: {circ_err}"
    assert r2_err < 1.0e-12, f"Orbit radius mismatch: {r2_err}"
    assert tgrav * tnewt > 0.0 and 0.3 < t_ratio < 2.0, (
        f"GR vs Newtonian torque sanity check failed: T_grav={tgrav}, T_newt={tnewt}, ratio={t_ratio}"
    )

    # 3. Restart continuity from C2_Q100_np4 midpoint t=1.25 M -> t=2.5 M
    rst_files = sorted((c2_4 / "rst").glob("*.rst"))
    assert len(rst_files) >= 2, f"Expected >=2 rst files, found {rst_files}"
    rst_mid = rst_files[1] if len(rst_files) >= 3 else rst_files[0]
    print(f"[C3] Found rst_files={[p.name for p in rst_files]}, restarting from {rst_mid.name}", flush=True)
    c3 = RUN_ROOT / "C3_Q100_restart"
    run_case(4, c3, ["-r", str(rst_mid)])
    _, a3 = parse_hst(c3 / "emri_disk.user.hst")
    t3 = a3[:, 0]
    mask = np.isin(np.round(a2_4[:, 0], 6), np.round(t3, 6))
    a2_sub = a2_4[mask]
    assert a2_sub.shape == a3.shape, f"Restart row mismatch: {a2_sub.shape} vs {a3.shape}"
    rst_rel = np.max(np.abs(a2_sub - a3) / np.maximum(np.abs(a2_sub), 1.0e-2))
    print(f"[C3] Restart continuity max scaled diff over t={t3[0]:.2f}..{t3[-1]:.2f} M: {rst_rel:.3e}", flush=True)
    assert rst_rel < 1.0e-11, f"Restart continuity mismatch: {rst_rel}"
    print("ALL CPU CHECKS PASSED!", flush=True)


if __name__ == "__main__":
    main()
