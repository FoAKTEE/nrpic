#!/usr/bin/env python3
"""Shared utilities for generating, launching, monitoring, and harvesting
AthenaK Variational NRPIC 8x B200 production campaigns.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import re
import subprocess
import time
from typing import Any

import numpy as np

REPO = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
CAMPAIGNS_DIR = REPO / "campaigns"
DATA_DIR = CAMPAIGNS_DIR / "data"
CONFIGS_DIR = CAMPAIGNS_DIR / "configs"
SBATCH_DIR = CAMPAIGNS_DIR / "sbatch"
MANIFESTS_DIR = CAMPAIGNS_DIR / "manifests"

SCRATCH_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv")
EXE_B200 = SCRATCH_ROOT / "build_var_nrpic_b200" / "src" / "athena"
EXE_CPU = SCRATCH_ROOT / "build_var_nrpic_cpu" / "src" / "athena"
RUNS_ROOT = SCRATCH_ROOT / "runs" / "variational_nrpic"
IC_CACHE = RUNS_ROOT / "ic_cache"
MPIRUN_B200 = REPO / "scripts" / "mpirun_b200.sh"

NRPIC_HST_COLS = [
    "time", "cycle", "np", "sum_m", "sum_mW",
    "sum_mux", "sum_muy", "sum_muz",
    "int_E", "int_Sx", "int_Sy", "int_Sz",
    "alpha_probe", "E_probe", "tau_probe", "alpha_min",
    "n_excised", "mass_excised", "n_escaped", "mass_escaped",
    "push_maxit", "push_unconv", "nmb",
    "int_E_filt", "int_Sx_filt", "int_Sy_filt", "int_Sz_filt",
]


def parse_numeric_table(path: Path) -> tuple[list[str], np.ndarray]:
    """Read whitespace-separated numeric table with optional [1]=col header comments."""
    if not path.exists():
        return [], np.zeros((0, 0), dtype=np.float64)
    col_names: list[str] = []
    rows: list[list[float]] = []
    expected_ncols: int | None = None
    for raw in path.read_text(errors="ignore").splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("#"):
            # Try AthenaK style: # [1]=time  [2]=dt ... or FastFlow style: # 1:iter 2:time 3:mass ...
            matches = re.findall(r"\[\d+\]=([^\s\[]+)", s)
            if matches:
                col_names = matches
            else:
                ff_matches = re.findall(r"(?:^|\s)\d+:([^\s:]+)", s.lstrip("#"))
                if ff_matches:
                    col_names = ff_matches
                elif not col_names and ("time" in s.lower() or "cycle" in s.lower()):
                    toks = s.lstrip("#").strip().split()
                    if len(toks) >= 2 and all(not t[0].isdigit() for t in toks[:2]):
                        col_names = toks
            continue
        toks = s.split()
        try:
            vals = [float(t) for t in toks]
        except ValueError:
            continue
        if expected_ncols is None:
            expected_ncols = len(vals)
        if len(vals) == expected_ncols:
            rows.append(vals)
    if not rows:
        return col_names, np.zeros((0, 0), dtype=np.float64)
    arr = np.asarray(rows, dtype=np.float64)
    return col_names, arr


def deduplicate_by_time(arr: np.ndarray, time_col: int = 0) -> np.ndarray:
    """Keep the latest record for each monotonically advancing time (handles restarts)."""
    if arr.ndim != 2 or len(arr) <= 1:
        return arr
    keep = [len(arr) - 1]
    t_min = arr[-1, time_col]
    for idx in range(len(arr) - 2, -1, -1):
        if arr[idx, time_col] < t_min - 1.0e-12:
            keep.append(idx)
            t_min = arr[idx, time_col]
    keep.reverse()
    return arr[keep]


def parse_nrpic_hst(path: Path) -> dict[str, np.ndarray]:
    _, arr = parse_numeric_table(path)
    if arr.size == 0:
        return {}
    arr = deduplicate_by_time(arr, time_col=0)
    # Filter out any trailing guard-abort step containing NaN/Inf or unphysical metric blowup
    check_cols = min(arr.shape[1], len(NRPIC_HST_COLS))
    finite_mask = np.all(np.isfinite(arr[:, :check_cols]), axis=1)
    if arr.shape[1] > 15:
        finite_mask &= (arr[:, 15] > -10.0) & (arr[:, 15] < 10.0)
    arr = arr[finite_mask]
    if arr.size == 0:
        return {}
    out: dict[str, np.ndarray] = {}
    for idx, name in enumerate(NRPIC_HST_COLS):
        if idx < arr.shape[1]:
            out[name] = arr[:, idx]
    return out


def parse_z4c_hst(run_dir: Path, basename: str) -> dict[str, np.ndarray]:
    """Parse Z4c constraint norms from <basename>.z4c.user.hst or <basename>.hst."""
    for cand in (
        run_dir / f"{basename}.z4c.user.hst",
        run_dir / f"{basename}.user.hst",
        run_dir / f"{basename}.hst",
    ):
        if cand.exists():
            cols, arr = parse_numeric_table(cand)
            if arr.size == 0:
                continue
            arr = arr[np.all(np.isfinite(arr) & (np.abs(arr) < 1.0e15), axis=1)]
            if arr.size == 0:
                continue
            arr = deduplicate_by_time(arr, time_col=0)
            res: dict[str, np.ndarray] = {}
            for idx, cname in enumerate(cols):
                if idx < arr.shape[1]:
                    res[cname] = arr[:, idx]
            if not res and arr.shape[1] >= 2:
                for idx in range(arr.shape[1]):
                    res[f"col_{idx}"] = arr[:, idx]
            return res
    return {}


def parse_horizon_summary(run_dir: Path, basename: str, h_idx: int = 0) -> dict[str, np.ndarray]:
    """Parse FastFlow <basename>.horizon_summary_<h_idx>.txt or .horizon_status_<h_idx>.txt.

    AthenaK FastFlow summary columns (12 cols):
      1:iter 2:time 3:mass 4:Sx 5:Sy 6:Sz 7:S 8:area 9:hrms 10:hmean 11:meanradius 12:minradius
    Pre-horizon rows contain `nan` in mass/area and must be filtered out before computing t_bh.
    """
    p_sum = run_dir / f"{basename}.horizon_summary_{h_idx}.txt"
    if p_sum.exists():
        cols, arr = parse_numeric_table(p_sum)
        if arr.size > 0 and arr.shape[1] >= 8:
            arr = deduplicate_by_time(arr, time_col=1)
            cmap = {c: i for i, c in enumerate(cols)}
            if "mass" in cmap and "area" in cmap:
                m_idx = cmap["mass"]
                a_idx = cmap["area"]
                s_idx = cmap.get("S", 6)
                valid = arr[
                    np.isfinite(arr[:, m_idx])
                    & np.isfinite(arr[:, a_idx])
                    & (arr[:, m_idx] > 0.0)
                    & (arr[:, a_idx] > 0.0)
                ]
                if len(valid) == 0:
                    return {}
                m_chr = valid[:, m_idx]
                area = valid[:, a_idx]
                m_irr = np.sqrt(np.maximum(area, 0.0) / (16.0 * math.pi))
                spin_mag = valid[:, s_idx] if s_idx < valid.shape[1] and np.all(np.isfinite(valid[:, s_idx])) else np.zeros(len(valid))
                chi_spin = spin_mag / np.maximum(m_chr * m_chr, 1.0e-30)
                out: dict[str, np.ndarray] = {
                    "iter": valid[:, cmap.get("iter", 0)],
                    "time": valid[:, cmap.get("time", 1)],
                    "M_chr": m_chr,
                    "mass": m_chr,
                    "area": area,
                    "M_irr": m_irr,
                    "S": spin_mag,
                    "chi": chi_spin,
                    "a_star": chi_spin,
                }
                for opt_k, dst_k in (
                    ("Sx", "Sx"),
                    ("Sy", "Sy"),
                    ("Sz", "Sz"),
                    ("hrms", "hrms"),
                    ("hmean", "hmean"),
                    ("meanradius", "r_mean"),
                    ("minradius", "r_min"),
                ):
                    if opt_k in cmap and cmap[opt_k] < valid.shape[1]:
                        out[dst_k] = valid[:, cmap[opt_k]]
                return out

            # Fallback for 12-column FastFlow files without header comments
            if arr.shape[1] == 12:
                valid = arr[
                    np.isfinite(arr[:, 2])
                    & np.isfinite(arr[:, 7])
                    & (arr[:, 2] > 0.0)
                    & (arr[:, 7] > 0.0)
                ]
                if len(valid) == 0:
                    return {}
                m_chr = valid[:, 2]
                area = valid[:, 7]
                m_irr = np.sqrt(np.maximum(area, 0.0) / (16.0 * math.pi))
                spin_mag = np.where(np.isfinite(valid[:, 6]), valid[:, 6], 0.0)
                chi_spin = spin_mag / np.maximum(m_chr * m_chr, 1.0e-30)
                return {
                    "iter": valid[:, 0],
                    "time": valid[:, 1],
                    "M_chr": m_chr,
                    "mass": m_chr,
                    "Sx": valid[:, 3],
                    "Sy": valid[:, 4],
                    "Sz": valid[:, 5],
                    "S": spin_mag,
                    "area": area,
                    "M_irr": m_irr,
                    "chi": chi_spin,
                    "a_star": chi_spin,
                    "hrms": valid[:, 8],
                    "hmean": valid[:, 9],
                    "r_mean": valid[:, 10],
                    "r_min": valid[:, 11],
                }

    p_stat = run_dir / f"{basename}.horizon_status_{h_idx}.txt"
    if p_stat.exists():
        _, arr = parse_numeric_table(p_stat)
        if arr.size > 0 and arr.shape[1] >= 8:
            found = arr[np.isfinite(arr[:, 2]) & (arr[:, 2] > 0.5) & np.isfinite(arr[:, 6]) & (arr[:, 6] > 0.0)]
            if len(found) > 0:
                found = deduplicate_by_time(found, time_col=1)
                return {
                    "cycle": found[:, 0],
                    "time": found[:, 1],
                    "found": found[:, 2],
                    "area": found[:, 6],
                    "M_irr": found[:, 7],
                    "r_mean": found[:, 8] if found.shape[1] > 8 else np.zeros(len(found)),
                }
    return {}


def read_nrpsnap(path: Path) -> dict[str, Any]:
    """Read NRPSNAP1 binary snapshot (<base>.part.NNNNN.bin)."""
    raw = path.read_bytes()
    if raw[:8] != b"NRPSNAP1":
        raise ValueError(f"{path}: unexpected magic {raw[:8]!r}")
    time_val = float(np.frombuffer(raw, dtype="<f8", count=1, offset=8)[0])
    n_part = int(np.frombuffer(raw, dtype="<i8", count=1, offset=16)[0])
    cycle = int(np.frombuffer(raw, dtype="<i8", count=1, offset=24)[0])
    off = 32
    rec = np.frombuffer(raw, dtype="<f8", count=7 * n_part, offset=off).reshape(n_part, 7)
    off += 56 * n_part
    tags = np.frombuffer(raw, dtype="<i4", count=n_part, offset=off)
    off += 4 * n_part
    species = np.frombuffer(raw, dtype="<i4", count=n_part, offset=off)
    off += 4 * n_part
    tau = np.frombuffer(raw, dtype="<f8", count=n_part, offset=off)
    return {
        "time": time_val,
        "N": n_part,
        "cycle": cycle,
        "x": rec[:, 0:3],
        "u": rec[:, 3:6],
        "m": rec[:, 6],
        "tags": tags,
        "species": species,
        "tau": tau,
    }


def compute_snapshot_morphometrics(snap: dict[str, Any]) -> dict[str, float]:
    """Compute radial mass quantiles, triaxial axis ratios, and velocity anisotropy."""
    x = snap["x"]
    u = snap["u"]
    m = snap["m"]
    pos_mask = m > 0.0
    if not np.any(pos_mask):
        return {}
    x = x[pos_mask]
    u = u[pos_mask]
    m = m[pos_mask]
    mtot = float(np.sum(m))
    com = np.sum(m[:, None] * x, axis=0) / max(mtot, 1.0e-30)
    dx = x - com[None, :]
    r = np.linalg.norm(dx, axis=1)
    order = np.argsort(r)
    r_sorted = r[order]
    mcum = np.cumsum(m[order]) / max(mtot, 1.0e-30)

    def r_quant(q: float) -> float:
        idx = min(len(r_sorted) - 1, int(np.searchsorted(mcum, q)))
        return float(r_sorted[idx])

    r10 = r_quant(0.10)
    r25 = r_quant(0.25)
    r50 = r_quant(0.50)
    r75 = r_quant(0.75)
    r90 = r_quant(0.90)
    r99 = r_quant(0.99)

    # Central coordinate rest-mass density inside r10
    vol10 = (4.0 / 3.0) * math.pi * max(r10, 1.0e-6) ** 3
    rho_core = 0.10 * mtot / vol10

    # Quadrupole inertia tensor inside r50
    ins50 = r <= max(r50, 1.0e-6)
    if np.sum(ins50) >= 10:
        xm = dx[ins50]
        mm = m[ins50]
        imat = np.sum(mm[:, None, None] * (xm[:, :, None] * xm[:, None, :]), axis=0)
        evals = np.sort(np.linalg.eigvalsh(imat))[::-1]
        b_over_a = math.sqrt(max(evals[1], 0.0) / max(evals[0], 1.0e-30))
        c_over_a = math.sqrt(max(evals[2], 0.0) / max(evals[0], 1.0e-30))
    else:
        b_over_a = 1.0
        c_over_a = 1.0

    # Radial vs tangential velocity dispersion anisotropy inside r90
    ins90 = (r > 1.0e-8) & (r <= max(r90, 1.0e-6))
    if np.sum(ins90) >= 10:
        rhat = dx[ins90] / r[ins90, None]
        u90 = u[ins90]
        m90 = m[ins90]
        ur = np.sum(u90 * rhat, axis=1)
        u2 = np.sum(u90 * u90, axis=1)
        ut2 = np.maximum(0.0, u2 - ur * ur)
        sig_r2 = float(np.sum(m90 * ur * ur) / np.sum(m90))
        sig_t2 = float(np.sum(m90 * ut2) / np.sum(m90))
        beta_anis = 1.0 - sig_t2 / max(2.0 * sig_r2, 1.0e-30)
        u_rms = math.sqrt(float(np.sum(m90 * u2) / np.sum(m90)))
    else:
        beta_anis = 0.0
        u_rms = 0.0

    return {
        "time": float(snap["time"]),
        "N_active": int(len(m)),
        "M0_active": mtot,
        "r10": r10,
        "r25": r25,
        "r50": r50,
        "r75": r75,
        "r90": r90,
        "r99": r99,
        "rho_core_r10": rho_core,
        "b_over_a_r50": b_over_a,
        "c_over_a_r50": c_over_a,
        "beta_anis_r90": beta_anis,
        "u_rms_r90": u_rms,
    }


def parse_athena_log(log_path: Path) -> dict[str, Any]:
    """Parse wall-clock performance, cycle counts, and GPU memory from stdout.log & gpumem.csv."""
    info: dict[str, Any] = {
        "log_exists": log_path.exists(),
        "completed": False,
        "exit_code": None,
        "wall_s": None,
        "cpu_time_used_s": None,
        "zone_cycles_per_s": None,
        "cycles_completed": None,
        "final_time": None,
        "peak_gpu_mem_mib": None,
        "mean_gpu_util_pct": None,
    }
    if not log_path.exists():
        return info
    txt = log_path.read_text(errors="ignore")
    if "Terminating on time limit" in txt or "Terminating on cycle limit" in txt:
        info["completed"] = True

    m_exit = re.search(r"# exit=(\d+)\s+end=\S+\s+t0=([0-9.]+)\s+t1=([0-9.]+)", txt)
    if m_exit:
        info["exit_code"] = int(m_exit.group(1))
        info["wall_s"] = float(m_exit.group(3)) - float(m_exit.group(2))

    m_cpu = re.search(r"cpu time used\s*=\s*([0-9.eE+-]+)", txt)
    if m_cpu:
        info["cpu_time_used_s"] = float(m_cpu.group(1))

    m_zc = re.search(r"zone-cycles/cpu_second\s*=\s*([0-9.eE+-]+)", txt)
    if m_zc:
        info["zone_cycles_per_s"] = float(m_zc.group(1))

    cyc_matches = re.findall(r"cycle=(\d+)\s+time=([0-9.eE+-]+)", txt)
    if cyc_matches:
        info["cycles_completed"] = int(cyc_matches[-1][0])
        info["final_time"] = float(cyc_matches[-1][1])

    gpumem = log_path.parent / "gpumem.csv"
    if gpumem.exists():
        peaks: dict[int, float] = {}
        utils: list[float] = []
        for ln in gpumem.read_text(errors="ignore").splitlines():
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            parts = [p.strip() for p in s.split(",")]
            if len(parts) >= 4:
                try:
                    gidx = int(parts[1])
                    mem_v = float(parts[2])
                    utl_v = float(parts[3])
                    peaks[gidx] = max(peaks.get(gidx, 0.0), mem_v)
                    if utl_v > 0.0:
                        utils.append(utl_v)
                except ValueError:
                    continue
        if peaks:
            info["peak_gpu_mem_mib"] = max(peaks.values())
            info["per_gpu_peak_mib"] = {str(k): v for k, v in sorted(peaks.items())}
        if utils:
            info["mean_gpu_util_pct"] = float(np.mean(utils))
    return info


def _sanitize_json_val(obj: Any) -> Any:
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _sanitize_json_val(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_json_val(v) for v in obj]
    return obj


def write_json_and_csv(
    json_path: Path,
    csv_path: Path,
    payload: dict[str, Any],
    rows: list[dict[str, Any]],
) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    clean_payload = _sanitize_json_val(payload)
    clean_rows = _sanitize_json_val(rows)
    json_path.write_text(json.dumps(clean_payload, indent=2, allow_nan=False))
    if clean_rows:
        fieldnames: list[str] = []
        for r in clean_rows:
            for k in r.keys():
                if k not in fieldnames and not isinstance(r[k], (dict, list)):
                    fieldnames.append(k)
        with csv_path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            w.writeheader()
            for r in clean_rows:
                w.writerow({k: ("" if r.get(k) is None else r.get(k, "")) for k in fieldnames})

