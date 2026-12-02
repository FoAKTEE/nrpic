#!/usr/bin/env python3
"""Harvest, validate, and summarize all completed EMV extremal BH formation campaigns."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path
import numpy as np


EXTREMAL_COLS = [
    "cycle", "time", "dt", "nmb_total", "np_active", "np_frozen",
    "M0_active", "Qp_active", "Q_em", "E_E", "E_B", "max_B",
    "max_divE", "rms_divE", "max_divB", "rms_H", "rms_M",
    "max_H", "alpha_min", "chi_min", "ah_found", "ah_M_irr",
    "ah_Q", "ah_M_cr", "ah_chi_q", "ah_chi_s", "ah_chi_kn",
    "ah_eps_ext", "ah_alpha_mean", "ah_alpha_min",
]

SPHERE_COLS = [
    "cycle", "time", "r_s", "area", "R_areal", "Q_S", "P_S",
    "th_out_mean", "th_out_max", "th_in_mean", "m_H", "m_EM",
    "comp_2mR", "alpha_mean", "chi_mean", "M0_enc", "Qp_enc",
]

HEM_COLS = [
    "iter", "time", "area", "R_areal", "M_irr", "Q_AH", "P_AH",
    "S_AH", "M_CR", "chi_Q", "chi_S", "chi_KN", "eps_ext",
    "alpha_mean", "alpha_min", "meanradius", "hrms", "a20",
]


def read_table(path: Path, ncols: int) -> np.ndarray:
    if not path.exists():
        return np.zeros((0, ncols), dtype=np.float64)
    rows = []
    for ln in path.read_text().splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        if len(toks) < ncols:
            continue
        rows.append([float(toks[i]) for i in range(ncols)])
    if not rows:
        return np.zeros((0, ncols), dtype=np.float64)
    return np.asarray(rows, dtype=np.float64)


def parse_stdout_meta(path: Path) -> dict:
    meta: dict = {"completed": False, "nmb_created": 0, "nmb_deleted": 0}
    if not path.exists():
        return meta
    txt = path.read_text(errors="ignore")
    if "Terminating on time limit" in txt or "Terminating on cycle limit" in txt:
        meta["completed"] = True
    m_amr = re.search(r"(\d+)\s+MeshBlocks created,\s+(\d+)\s+deleted by AMR", txt)
    if m_amr:
        meta["nmb_created"] = int(m_amr.group(1))
        meta["nmb_deleted"] = int(m_amr.group(2))
    m_sol = re.search(
        r"EMV_EXTREMAL radial solver:\s*M0=(\S+)\s+Q_tot=(\S+)\s+M_ADM=(\S+)\s+Q/M_ADM=(\S+)\s+psi\(0\)=(\S+)",
        txt,
    )
    if m_sol:
        meta["init_M0"] = float(m_sol.group(1))
        meta["init_Qtot"] = float(m_sol.group(2))
        meta["init_MADM"] = float(m_sol.group(3))
        meta["init_Q_over_MADM"] = float(m_sol.group(4))
        meta["init_psi0"] = float(m_sol.group(5))
    m_ax = re.search(
        r"EMV_EXTREMAL axisym_table:.*M0=(\S+)\s+Q_tot=(\S+)\s+M_ADM=(\S+)\s+J_ADM=(\S+)",
        txt,
    )
    if m_ax:
        meta["init_M0"] = float(m_ax.group(1))
        meta["init_Qtot"] = float(m_ax.group(2))
        meta["init_MADM"] = float(m_ax.group(3))
        meta["init_JADM"] = float(m_ax.group(4))
        meta["init_Q_over_MADM"] = meta["init_Qtot"] / max(meta["init_MADM"], 1e-30)
    return meta


def find_log_path(rdir: Path, name: str) -> Path:
    stdo = rdir / "stdout.log"
    if stdo.exists():
        return stdo
    log_dir = Path("/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs")
    matches = sorted(log_dir.glob(f"prod_{name}_*.log"), key=lambda p: p.stat().st_mtime)
    return matches[-1] if matches else stdo


def summarize_run(rdir: Path) -> dict:
    name = rdir.name
    meta = parse_stdout_meta(find_log_path(rdir, name))
    ext = read_table(rdir / f"{name}.extremal.hst", len(EXTREMAL_COLS))
    hem = read_table(rdir / f"{name}.horizon_em_0.txt", len(HEM_COLS))
    sph = read_table(rdir / f"{name}.spheres.hst", len(SPHERE_COLS))

    if len(ext) == 0:
        return {"name": name, "status": "missing", **meta}

    c = {k: i for i, k in enumerate(EXTREMAL_COLS)}
    t_arr = ext[:, c["time"]]
    t_final = float(t_arr[-1])
    q_em = ext[:, c["Q_em"]]
    q_p = ext[:, c["Qp_active"]]
    q0 = float(q_em[0]) if abs(q_em[0]) > 1e-30 else float(q_p[0])
    qp0 = float(q_p[0])

    rel_dq_em = float(np.max(np.abs(q_em - q_em[0]) / max(abs(q_em[0]), 1e-30)))
    rel_dq_p = float(np.max(np.abs(q_p - qp0) / max(abs(qp0), 1e-30)))

    valid_hem = hem[np.isfinite(hem[:, 8]) & np.isfinite(hem[:, 9])] if len(hem) > 0 else hem

    # Late-time constraint averages (last 25% of evolution)
    i_late = max(0, int(0.75 * len(ext)))
    rms_H_init = float(ext[0, c["rms_H"]])
    rms_H_late = float(np.mean(ext[i_late:, c["rms_H"]]))
    rms_H_max = float(np.max(ext[:, c["rms_H"]]))
    rms_M_late = float(np.mean(ext[i_late:, c["rms_M"]]))
    rms_divE_max = float(np.max(ext[:, c["rms_divE"]]))

    # Outer r_s = 16.0 sphere final values
    r16 = sph[np.abs(sph[:, 2] - 16.0) < 1e-6] if len(sph) > 0 else np.zeros((0, len(SPHERE_COLS)))
    m_em16_0 = float(r16[0, 11]) if len(r16) > 0 else float("nan")
    m_em16_f = float(r16[-1, 11]) if len(r16) > 0 else float("nan")
    q_s16_f = float(r16[-1, 5]) if len(r16) > 0 else float("nan")

    rec: dict = {
        "name": name,
        "status": "complete" if (meta["completed"] or t_final >= 30.0) else "incomplete",
        "t_final": t_final,
        "nmb_min": int(np.min(ext[:, c["nmb_total"]])),
        "nmb_max": int(np.max(ext[:, c["nmb_total"]])),
        "nmb_final": int(ext[-1, c["nmb_total"]]),
        "np_active_0": int(ext[0, c["np_active"]]),
        "np_active_end": int(ext[-1, c["np_active"]]),
        "np_frozen_end": int(ext[-1, c["np_frozen"]]),
        "M0": float(ext[0, c["M0_active"]]),
        "Q_p0": qp0,
        "Q_em0": float(q_em[0]),
        "init_MADM": meta.get("init_MADM", m_em16_0),
        "init_Q_over_MADM": meta.get("init_Q_over_MADM", qp0 / max(m_em16_0, 1e-30)),
        "init_JADM": meta.get("init_JADM", 0.0),
        "rel_dQ_em": rel_dq_em,
        "rel_dQ_p": rel_dq_p,
        "rms_H_init": rms_H_init,
        "rms_H_late": rms_H_late,
        "rms_H_max": rms_H_max,
        "rms_M_late": rms_M_late,
        "rms_divE_max": rms_divE_max,
        "alpha_min_end": float(ext[-1, c["alpha_min"]]),
        "chi_min_end": float(ext[-1, c["chi_min"]]),
        "E_E_init": float(ext[0, c["E_E"]]),
        "E_E_end": float(ext[-1, c["E_E"]]),
        "E_B_end": float(ext[-1, c["E_B"]]),
        "E_B_max": float(np.max(ext[:, c["E_B"]])),
        "max_B_peak": float(np.max(ext[:, c["max_B"]])),
        "m_EM_r16_init": m_em16_0,
        "m_EM_r16_end": m_em16_f,
        "Q_S_r16_end": q_s16_f,
        "ah_formed": len(valid_hem) > 0,
        "n_ah_rows": int(len(valid_hem)),
    }

    if len(valid_hem) > 0:
        hc = {k: i for i, k in enumerate(HEM_COLS)}
        # Average last few AH outputs (post-ringdown steady window) for clean plateau values
        tail_n = min(5, len(valid_hem))
        tail = valid_hem[-tail_n:, :]
        rec.update({
            "t_ah_first": float(valid_hem[0, hc["time"]]),
            "t_ah_last": float(valid_hem[-1, hc["time"]]),
            "post_ah_M": float(valid_hem[-1, hc["time"]] - valid_hem[0, hc["time"]]),
            "ah_R_areal": float(np.mean(tail[:, hc["R_areal"]])),
            "ah_M_irr": float(np.mean(tail[:, hc["M_irr"]])),
            "ah_Q": float(np.mean(tail[:, hc["Q_AH"]])),
            "ah_S": float(np.mean(tail[:, hc["S_AH"]])),
            "ah_M_cr": float(np.mean(tail[:, hc["M_CR"]])),
            "ah_chi_Q": float(np.mean(tail[:, hc["chi_Q"]])),
            "ah_chi_S": float(np.mean(tail[:, hc["chi_S"]])),
            "ah_chi_KN": float(np.mean(tail[:, hc["chi_KN"]])),
            "ah_eps_ext": float(np.mean(tail[:, hc["eps_ext"]])),
            "ah_alpha_mean": float(np.mean(tail[:, hc["alpha_mean"]])),
            "ah_alpha_min": float(np.mean(tail[:, hc["alpha_min"]])),
            "ah_r_mean": float(np.mean(tail[:, hc["meanradius"]])),
            "ah_hrms": float(np.mean(tail[:, hc["hrms"]])),
            "ah_a20_end": float(valid_hem[-1, hc["a20"]]),
            "ah_a20_peak": float(valid_hem[np.argmax(np.abs(valid_hem[:, hc["a20"]])), hc["a20"]]),
        })
    else:
        for k in (
            "t_ah_first", "t_ah_last", "post_ah_M", "ah_R_areal", "ah_M_irr",
            "ah_Q", "ah_S", "ah_M_cr", "ah_chi_Q", "ah_chi_S", "ah_chi_KN",
            "ah_eps_ext", "ah_alpha_mean", "ah_alpha_min", "ah_r_mean",
            "ah_hrms", "ah_a20_end", "ah_a20_peak",
        ):
            rec[k] = float("nan")

    # Save innermost sphere diagnostic & bound-charge estimate if no AH
    if len(sph) > 0:
        t_last_sph = sph[-1, 1]
        late_s = sph[np.abs(sph[:, 1] - t_last_sph) < 1e-6]
        r5 = late_s[np.abs(late_s[:, 2] - 5.0) < 1e-6]
        rec["Qp_enc_r5_end"] = float(r5[0, 16]) if len(r5) > 0 else float("nan")
        rec["M0_enc_r5_end"] = float(r5[0, 15]) if len(r5) > 0 else float("nan")
    return rec


def richardson_order_32_64_96(fc: float, fm: float, ff: float) -> float:
    """Solve (2^p - 1)/(1 - 1.5^(-p)) = |fc - fm|/|fm - ff| for 3-level convergence order p."""
    dcm = abs(fc - fm)
    dmf = abs(fm - ff)
    if not (math.isfinite(dcm) and math.isfinite(dmf)) or dmf <= 1e-14:
        return float("nan")
    target = dcm / dmf
    min_ratio = math.log(2.0) / math.log(1.5)
    if target <= min_ratio * 1.001:
        return 0.0
    lo, hi = 0.01, 10.0
    def g(p: float) -> float:
        return (2.0**p - 1.0) / (1.0 - 1.5**(-p))
    if g(hi) <= target:
        return hi
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if g(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-base", default="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")
    ap.add_argument("--out-dir", default="/home/schmidt/ssci-haiyangw/nrpic/extremal_bh_formation_paper/paper/data")
    args = ap.parse_args()

    run_base = Path(args.run_base)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    runs = {}
    for d in sorted(run_base.iterdir()):
        if not d.is_dir():
            continue
        if (d / f"{d.name}.extremal.hst").exists():
            runs[d.name] = summarize_run(d)

    # Derived campaign analysis: convergence order (R1:32, A4:64, R3:96 => r_cm=2, r_mf=1.5, r_cf=3)
    derived: dict = {}
    if all(k in runs for k in ("R1_coarse", "A4_q095", "R3_fine")):
        c, m, f = runs["R1_coarse"], runs["A4_q095"], runs["R3_fine"]
        ln15 = math.log(1.5)
        ln30 = math.log(3.0)
        p_H_cm = math.log2(c["rms_H_init"] / max(m["rms_H_init"], 1e-30))
        p_H_mf = math.log(m["rms_H_init"] / max(f["rms_H_init"], 1e-30)) / ln15
        p_H_cf = math.log(c["rms_H_init"] / max(f["rms_H_init"], 1e-30)) / ln30
        p_H_late = math.log(c["rms_H_late"] / max(f["rms_H_late"], 1e-30)) / ln30
        p_divE_cm = math.log2(c["rms_divE_max"] / max(m["rms_divE_max"], 1e-30))
        p_divE_mf = math.log(m["rms_divE_max"] / max(f["rms_divE_max"], 1e-30)) / ln15
        p_divE_cf = math.log(c["rms_divE_max"] / max(f["rms_divE_max"], 1e-30)) / ln30
        d_chi_cm = abs(c["ah_chi_Q"] - m["ah_chi_Q"])
        d_chi_mf = abs(m["ah_chi_Q"] - f["ah_chi_Q"])
        p_chi = richardson_order_32_64_96(c["ah_chi_Q"], m["ah_chi_Q"], f["ah_chi_Q"])
        p_mcr = richardson_order_32_64_96(c["ah_M_cr"], m["ah_M_cr"], f["ah_M_cr"])
        derived["campaign_R"] = {
            "p_H_init_cm": p_H_cm,
            "p_H_init_mf": p_H_mf,
            "p_H_init_cf": p_H_cf,
            "p_H_late_cf": p_H_late,
            "p_divE_cm": p_divE_cm,
            "p_divE_mf": p_divE_mf,
            "p_divE_cf": p_divE_cf,
            "d_chiQ_cm": d_chi_cm,
            "d_chiQ_mf": d_chi_mf,
            "p_chiQ": p_chi,
            "p_Mcr": p_mcr,
        }
    if all(k in runs for k in ("A4_q095", "G1_mixed_slicing")):
        a, g = runs["A4_q095"], runs["G1_mixed_slicing"]
        derived["gauge_invariance"] = {
            "dQ_AH_rel": abs(a["ah_Q"] - g["ah_Q"]) / max(abs(a["ah_Q"]), 1e-30),
            "dM_CR_rel": abs(a["ah_M_cr"] - g["ah_M_cr"]) / max(abs(a["ah_M_cr"]), 1e-30),
            "dchi_Q": abs(a["ah_chi_Q"] - g["ah_chi_Q"]),
            "dalpha_AH_mean": abs(a["ah_alpha_mean"] - g["ah_alpha_mean"]),
            "alpha_AH_A4": a["ah_alpha_mean"],
            "alpha_AH_G1": g["ah_alpha_mean"],
        }

    payload = {"runs": runs, "derived": derived}
    (out_dir / "campaign_summary.json").write_text(json.dumps(payload, indent=2))

    # Write flat CSV ledger
    csv_cols = [
        "name", "status", "t_final", "init_M0", "init_MADM", "Q_em0",
        "init_Q_over_MADM", "rel_dQ_em", "rms_H_init", "rms_H_late",
        "rms_divE_max", "ah_formed", "t_ah_first", "post_ah_M",
        "ah_M_cr", "ah_Q", "ah_S", "ah_chi_Q", "ah_chi_S", "ah_chi_KN",
        "ah_eps_ext", "ah_alpha_mean", "ah_r_mean", "E_B_max",
    ]
    with (out_dir / "campaign_ledger.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=csv_cols, extrasaction="ignore")
        w.writeheader()
        for nm in sorted(runs):
            row = {k: runs[nm].get(k, "") for k in csv_cols}
            w.writerow(row)

    print(f"Harvested {len(runs)} runs into {out_dir}")
    for nm, r in sorted(runs.items()):
        ah_s = (
            f"AH t={r['t_ah_first']:.1f}->{r['t_ah_last']:.1f}M chiQ={r['ah_chi_Q']:.4f} "
            f"chiKN={r['ah_chi_KN']:.4f} eps={r['ah_eps_ext']:.4f}"
            if r["ah_formed"]
            else f"noAH alp_min={r['alpha_min_end']:.4f}"
        )
        print(
            f"  {nm:18s} {r['status']:10s} t={r['t_final']:5.1f} Q/M0={r['init_Q_over_MADM']:.3f} "
            f"|dQ|/Q={r['rel_dQ_em']:.1e} rmsH={r['rms_H_late']:.2e} {ah_s}"
        )
    if derived:
        print("Derived:", json.dumps(derived, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
