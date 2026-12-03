#!/usr/bin/env python3
"""Independent verifier for GPU compute-sanitizer, 1-GPU vs 8-GPU MPI parity,
and @gpu-runs production campaign telemetry (1e5-1e6 scaling, Wu & Most match,
SIDM, DEC+GPG extremal EMV, EMRI).

Strictly read-only outside variational-nrpic/tests/.
Run on gb211 (b200 reservation) for GPU tests, or highmem for data-only audit.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

ROOT = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
OUT_ROOT = ROOT / "tests" / "audit_suite" / "_gpu_audit_runs"
BUILD_B200 = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena")
BUILD_CPU = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_cpu/src/athena")
SANITIZER = Path("/apps/software/extern/cuda/12.8.1/bin/compute-sanitizer")
CAMPAIGNS_DATA = ROOT / "campaigns" / "data"


def parse_hst(path: Path) -> Tuple[List[str], np.ndarray]:
    """Parse AthenaK/NRPIC whitespace history file (.hst, .maxwell.hst, .emv.hst)."""
    cols: List[str] = []
    rows: List[List[float]] = []
    for line in path.read_text(errors="replace").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            found = re.findall(r"\[\d+\]=(\S+)", s)
            if found:
                cols = found
            continue
        vals = [float(x) for x in s.split()]
        rows.append(vals)
    arr = np.asarray(rows, dtype=np.float64) if rows else np.zeros((0, 0), dtype=np.float64)
    return cols, arr


def compare_hst_pair(f1: Path, f8: Path) -> Dict:
    c1, a1 = parse_hst(f1)
    c8, a8 = parse_hst(f8)
    if a1.shape != a8.shape:
        return {
            "match": False,
            "reason": f"shape mismatch: 1-GPU {a1.shape} vs 8-GPU {a8.shape}",
            "cols_1": c1,
            "cols_8": c8,
        }
    if a1.size == 0:
        return {"match": False, "reason": "empty history file"}
    if not (np.all(np.isfinite(a1)) and np.all(np.isfinite(a8))):
        return {"match": False, "reason": "NaN/Inf detected in history output"}

    diff = np.abs(a1 - a8)
    scale = np.maximum(np.maximum(np.abs(a1), np.abs(a8)), 1.0)
    rel = diff / scale
    per_col = {}
    for j in range(a1.shape[1]):
        name = c1[j] if j < len(c1) else f"col_{j}"
        per_col[name] = {
            "max_abs": float(np.max(diff[:, j])),
            "max_rel": float(np.max(rel[:, j])),
            "final_1gpu": float(a1[-1, j]),
            "final_8gpu": float(a8[-1, j]),
        }
    return {
        "rows": int(a1.shape[0]),
        "cols": int(a1.shape[1]),
        "global_max_abs": float(np.max(diff)),
        "global_max_rel": float(np.max(rel)),
        "per_col": per_col,
    }


def run_compute_sanitizer(
    binary: Path,
    athinput: Path,
    tools: List[str],
    extra_args: List[str],
    workdir: Path,
) -> Dict:
    """Run NVIDIA compute-sanitizer tools on the B200 binary."""
    workdir.mkdir(parents=True, exist_ok=True)
    results = {}
    for tool in tools:
        tdir = workdir / f"san_{tool}"
        if tdir.exists():
            shutil.rmtree(tdir)
        tdir.mkdir(parents=True, exist_ok=True)
        cmd = [
            str(SANITIZER),
            "--tool", tool,
            "--error-exitcode=42",
            "--destroy-on-device-error=context",
            str(binary),
            "-i", str(athinput),
        ] + extra_args
        env = os.environ.copy()
        env.setdefault("CUDA_VISIBLE_DEVICES", "0")
        proc = subprocess.run(cmd, cwd=str(tdir), env=env, capture_output=True, text=True)
        err_summary = re.findall(r"ERROR SUMMARY:.*", proc.stdout + "\n" + proc.stderr)
        results[tool] = {
            "returncode": proc.returncode,
            "passed": proc.returncode == 0 and any("0 errors" in s for s in err_summary),
            "error_summary": err_summary,
            "stdout_tail": proc.stdout.splitlines()[-25:],
            "stderr_tail": proc.stderr.splitlines()[-25:],
        }
        (tdir / "sanitizer.log").write_text(proc.stdout + "\n--- STDERR ---\n" + proc.stderr)
    return results


def run_1gpu_vs_8gpu_parity(
    binary: Path,
    athinput: Path,
    extra_args: List[str],
    mpi_launcher: List[str],
    workdir: Path,
    rel_tol: float = 1e-11,
) -> Dict:
    """Execute identical problem on 1 GPU vs 8 GPUs (MPI) and compare all .hst files."""
    d1 = workdir / "run_1gpu"
    d8 = workdir / "run_8gpu"
    for d in (d1, d8):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    env1 = os.environ.copy()
    env1["CUDA_VISIBLE_DEVICES"] = "0"
    cmd1 = mpi_launcher + ["-n", "1", str(binary), "-i", str(athinput)] + extra_args
    p1 = subprocess.run(cmd1, cwd=str(d1), env=env1, capture_output=True, text=True)
    (d1 / "run.log").write_text(p1.stdout + "\n--- STDERR ---\n" + p1.stderr)

    env8 = os.environ.copy()
    env8.pop("CUDA_VISIBLE_DEVICES", None)
    cmd8 = mpi_launcher + ["-n", "8", str(binary), "-i", str(athinput)] + extra_args
    p8 = subprocess.run(cmd8, cwd=str(d8), env=env8, capture_output=True, text=True)
    (d8 / "run.log").write_text(p8.stdout + "\n--- STDERR ---\n" + p8.stderr)

    res: Dict = {
        "rc_1gpu": p1.returncode,
        "rc_8gpu": p8.returncode,
        "hst_comparisons": {},
        "passed": False,
    }
    if p1.returncode != 0 or p8.returncode != 0:
        res["stderr_1gpu_tail"] = p1.stderr.splitlines()[-20:]
        res["stderr_8gpu_tail"] = p8.stderr.splitlines()[-20:]
        return res

    hst1 = {p.name: p for p in sorted(d1.glob("*.hst"))}
    hst8 = {p.name: p for p in sorted(d8.glob("*.hst"))}
    common = sorted(set(hst1) & set(hst8))
    res["files_1gpu"] = sorted(hst1.keys())
    res["files_8gpu"] = sorted(hst8.keys())

    all_ok = len(common) > 0 and set(hst1) == set(hst8)
    for name in common:
        cmp_res = compare_hst_pair(hst1[name], hst8[name])
        cmp_res["within_tol"] = (
            "global_max_rel" in cmp_res and cmp_res["global_max_rel"] <= rel_tol
        )
        res["hst_comparisons"][name] = cmp_res
        all_ok = all_ok and cmp_res["within_tol"]
    res["passed"] = all_ok
    return res


def check_json_tree_finite(obj, path: str = "") -> List[str]:
    bad: List[str] = []
    if isinstance(obj, float):
        if not math.isfinite(obj):
            bad.append(f"{path}={obj}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            bad.extend(check_json_tree_finite(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad.extend(check_json_tree_finite(v, f"{path}[{i}]"))
    return bad


def audit_campaigns_data(data_dir: Path) -> Dict:
    """Scan campaigns/data/ JSON and CSV files for completeness, finiteness, and particle counts."""
    if not data_dir.exists():
        return {"exists": False, "files": []}

    summary: Dict = {
        "exists": True,
        "json_files": {},
        "csv_files": {},
        "non_finite_hits": [],
        "max_particle_count_found": 0,
    }

    for jf in sorted(data_dir.rglob("*.json")):
        rel = str(jf.relative_to(data_dir))
        try:
            raw = jf.read_text(errors="replace")
            data = json.loads(raw)
        except Exception as exc:
            summary["json_files"][rel] = {"parse_error": str(exc)}
            continue
        non_fin = check_json_tree_finite(data, rel)
        summary["non_finite_hits"].extend(non_fin)

        # Search for particle counts
        np_found = []
        def scan_np(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if re.search(r"n_?part|nprtcl|n_?particles|num_particles", k, re.I) and isinstance(v, (int, float)):
                        np_found.append(int(v))
                    else:
                        scan_np(v)
            elif isinstance(o, list):
                for x in o:
                    scan_np(x)
        scan_np(data)
        max_np = max(np_found) if np_found else 0
        summary["max_particle_count_found"] = max(summary["max_particle_count_found"], max_np)
        summary["json_files"][rel] = {
            "bytes": jf.stat().st_size,
            "top_keys": list(data.keys())[:15] if isinstance(data, dict) else f"list[{len(data)}]",
            "non_finite_count": len(non_fin),
            "particle_counts": sorted(set(np_found))[:10],
        }

    for cf in sorted(data_dir.rglob("*.csv")):
        rel = str(cf.relative_to(data_dir))
        try:
            with cf.open("r", newline="") as fp:
                rows = list(csv.DictReader(fp))
            bad = []
            for idx, r in enumerate(rows):
                for k, v in r.items():
                    if v is None:
                        continue
                    if v.strip().lower() in {"nan", "inf", "-inf", "+inf"}:
                        bad.append(f"{rel}:row{idx}:{k}={v}")
            summary["non_finite_hits"].extend(bad)
            summary["csv_files"][rel] = {
                "rows": len(rows),
                "columns": list(rows[0].keys()) if rows else [],
                "non_finite_count": len(bad),
            }
        except Exception as exc:
            summary["csv_files"][rel] = {"parse_error": str(exc)}

    return summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["campaigns", "sanitizer", "parity"], required=True)
    ap.add_argument("--binary", type=Path, default=BUILD_B200)
    ap.add_argument("--input", type=Path, default=None)
    ap.add_argument("--extra-args", nargs="*", default=[])
    ap.add_argument("--tools", nargs="+", default=["memcheck", "initcheck", "synccheck"])
    ap.add_argument("--mpi-launcher", nargs="+", default=["mpirun", "--allow-run-as-root"])
    ap.add_argument("--rel-tol", type=float, default=1e-11)
    ap.add_argument("--tag", type=str, default="default")
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    if args.mode == "campaigns":
        report = audit_campaigns_data(CAMPAIGNS_DATA)
    elif args.mode == "sanitizer":
        if args.input is None:
            raise SystemExit("--input required for sanitizer mode")
        report = run_compute_sanitizer(
            args.binary, args.input, args.tools, args.extra_args, OUT_ROOT / f"san_{args.tag}"
        )
    elif args.mode == "parity":
        if args.input is None:
            raise SystemExit("--input required for parity mode")
        report = run_1gpu_vs_8gpu_parity(
            args.binary, args.input, args.extra_args, args.mpi_launcher, OUT_ROOT / f"parity_{args.tag}",
            rel_tol=args.rel_tol,
        )
    else:
        raise SystemExit(f"unknown mode {args.mode}")

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
