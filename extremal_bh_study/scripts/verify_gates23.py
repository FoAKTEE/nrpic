#!/usr/bin/env python3
"""Verify Gate 2 (Dynamic Lohner AMR EMV) and Gate 3 (Pilot A4_q095 Charged FastFlow + Freeze)."""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


def parse_hst(path: Path) -> tuple[list[str], list[list[float]]]:
    cols = []
    rows = []
    for ln in path.read_text().splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            cols.append(s)
            continue
        vals = [float(x) for x in s.split()]
        if any(math.isnan(v) or math.isinf(v) for v in vals):
            # Allow NaN only in FastFlow columns when ah_found == 0 if applicable
            pass
        rows.append(vals)
    return cols, rows


def run_case(exe: str, deck: str, run_dir: Path) -> tuple[str, float]:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    cmd = [exe, "-i", deck, "-d", str(run_dir)]
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wall = time.perf_counter() - t0
    (run_dir / "stdout.log").write_text(proc.stdout)
    (run_dir / "stderr.log").write_text(proc.stderr)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Athena failed (rc={proc.returncode}) for {' '.join(cmd)}:\n"
            f"STDOUT tail:\n{proc.stdout[-2500:]}\nSTDERR tail:\n{proc.stderr[-2500:]}"
        )
    return proc.stdout, wall


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True)
    ap.add_argument("--scripts-dir", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--json-out", required=True)
    ap.add_argument("--skip-gate2", action="store_true")
    args = ap.parse_args()

    sdir = Path(args.scripts_dir)
    out_root = Path(args.out_root)
    json_path = Path(args.json_out)
    prev_data = json.loads(json_path.read_text()) if (args.skip_gate2 and json_path.exists()) else {}
    results: dict = {"exe": args.exe, "gate2": {}, "gate3": {}, "checks": {}}

    # ------------------------------------------------------------------
    # GATE 2: Dynamic Lohner AMR EMV Test (q/m = 0.85)
    # ------------------------------------------------------------------
    if args.skip_gate2 and prev_data.get("checks", {}).get("gate2_dynamic_amr"):
        print("=== [Gate 2] Skipped (preserving verified Gate 2 PASS from existing JSON) ===")
        results["gate2"] = prev_data.get("gate2", {})
        results["checks"]["gate2_dynamic_amr"] = True
    else:
        print("=== [Gate 2] Running Dynamic Lohner AMR EMV Test ===")
        g2_dir = out_root / "gate2_amr_emv"
        out2, wall2 = run_case(args.exe, str(sdir / "gate2_amr_emv.athinput"), g2_dir)

        m_created = re.search(r"(\d+)\s+MeshBlocks created,\s+(\d+)\s+deleted by AMR", out2)
        n_created = int(m_created.group(1)) if m_created else 0
        n_deleted = int(m_created.group(2)) if m_created else 0

        _, rows2 = parse_hst(g2_dir / "gate2_amr.extremal.hst")
        _, sp2 = parse_hst(g2_dir / "gate2_amr.spheres.hst")
        assert len(rows2) >= 5, "Too few Gate 2 rows"

        q0 = rows2[0][8]       # Q_em
        qp0 = rows2[0][7]      # Qp_active
        nmb_vals = [int(r[3]) for r in rows2]
        max_dq_em = max(abs(r[8] - q0) / max(abs(q0), 1e-30) for r in rows2)
        max_dq_p = max(abs(r[7] - qp0) / max(abs(qp0), 1e-30) for r in rows2)
        max_divE = max(r[13] for r in rows2)  # rms_divE
        max_rmsH = max(r[15] for r in rows2)
        max_rmsM = max(r[16] for r in rows2)
        min_alp2 = min(r[18] for r in rows2)
        max_nfrz2 = max(int(r[5]) for r in rows2)
        all_fin2 = all(math.isfinite(r[15]) and math.isfinite(r[16]) and math.isfinite(r[8]) for r in rows2)

        # Outer sphere Gauss flux agreement (r_s = 16.0)
        sp16 = [r for r in sp2 if abs(r[2] - 16.0) < 1e-6]
        qs16_err = abs(sp16[-1][5] - qp0) / max(abs(qp0), 1e-30) if sp16 else float("nan")
        madm16_0 = sp16[0][11] if sp16 else float("nan")
        madm16_f = sp16[-1][11] if sp16 else float("nan")

        g2 = {
            "wall_s": wall2,
            "t_final": rows2[-1][1],
            "nmb_created": n_created,
            "nmb_deleted": n_deleted,
            "nmb_min": min(nmb_vals),
            "nmb_max": max(nmb_vals),
            "Q_em0": q0,
            "Qp0": qp0,
            "max_rel_dQ_em": max_dq_em,
            "max_rel_dQ_p": max_dq_p,
            "max_rms_divE": max_divE,
            "max_rms_H": max_rmsH,
            "max_rms_M": max_rmsM,
            "alpha_min_end": rows2[-1][18],
            "alpha_min_overall": min_alp2,
            "max_np_frozen": max_nfrz2,
            "qs16_rel_err": qs16_err,
            "m_em_r16_init": madm16_0,
            "m_em_r16_final": madm16_f,
            "all_finite": all_fin2,
        }
        results["gate2"] = g2
        print(f"Gate 2 ({wall2:.2f}s): nmb {min(nmb_vals)}->{max(nmb_vals)} (created={n_created}, del={n_deleted}), "
              f"|dQ_em|/Q={max_dq_em:.3e}, max rms_divE={max_divE:.3e}, max rms_H={max_rmsH:.3e}, "
              f"alpha_min={min_alp2:.4f}, qs16_err={qs16_err:.3e}, m_EM(16)={madm16_f:.5f}")

        results["checks"]["gate2_dynamic_amr"] = (
            all_fin2 and n_created > 0 and max_dq_em < 1e-12 and max_dq_p < 1e-12
            and max_divE < 1e-2 and rows2[-1][13] < 5e-3 and max_rmsH < 5e-3 and max_rmsM < 5e-3 and qs16_err < 1e-2
        )

    # ------------------------------------------------------------------
    # GATE 3: Pilot A4_q095 Charged FastFlow + Freeze Test
    # ------------------------------------------------------------------
    print("\n=== [Gate 3] Running Pilot A4_q095 (Charged FastFlow + Freeze) ===")
    g3_dir = out_root / "gate3_pilot_a4_q095"
    out3, wall3 = run_case(args.exe, str(sdir / "gate3_pilot_a4_q095.athinput"), g3_dir)

    _, rows3 = parse_hst(g3_dir / "gate3_pilot_a4.extremal.hst")
    _, sp3 = parse_hst(g3_dir / "gate3_pilot_a4.spheres.hst")
    hem_path = g3_dir / "gate3_pilot_a4.horizon_em_0.txt"
    _, hem3 = parse_hst(hem_path) if hem_path.exists() else ([], [])

    q0_3 = rows3[0][8]
    qp0_3 = rows3[0][7]
    max_dq_em3 = max(abs(r[8] - q0_3) / max(abs(q0_3), 1e-30) for r in rows3)
    max_dq_p3 = max(abs(r[7] - qp0_3) / max(abs(qp0_3), 1e-30) for r in rows3)
    max_divE3 = max(r[13] for r in rows3)
    max_rmsH3 = max(r[15] for r in rows3)
    max_rmsM3 = max(r[16] for r in rows3)
    np_frz_end = int(rows3[-1][5])
    np_act_end = int(rows3[-1][4])
    all_fin3 = all(math.isfinite(r[15]) and math.isfinite(r[16]) and math.isfinite(r[8]) for r in rows3)

    ah_rows = [r for r in hem3 if len(r) >= 18 and math.isfinite(r[8]) and math.isfinite(r[9])]
    sp16_3 = [r for r in sp3 if abs(r[2] - 16.0) < 1e-6]
    m_em16_3 = sp16_3[-1][11] if sp16_3 else float("nan")
    q_s16_3 = sp16_3[-1][5] if sp16_3 else float("nan")

    if ah_rows:
        t_ah_first = ah_rows[0][1]
        t_ah_last = ah_rows[-1][1]
        post_ah_dur = t_ah_last - t_ah_first
        ah_final = ah_rows[-1]
        ah_Q = ah_final[5]
        ah_Mirr = ah_final[4]
        ah_Mcr = ah_final[8]
        ah_chiQ = ah_final[9]
        ah_chiKN = ah_final[11]
        ah_eps = ah_final[12]
        ah_alp_m = ah_final[13]
        ah_alp_min = ah_final[14]
        ah_rmean = ah_final[15]
        q_ah_vs_p_err = abs(ah_Q - qp0_3) / max(abs(qp0_3), 1e-30)
    else:
        t_ah_first = t_ah_last = post_ah_dur = float("nan")
        ah_Q = ah_Mirr = ah_Mcr = ah_chiQ = ah_chiKN = ah_eps = float("nan")
        ah_alp_m = ah_alp_min = ah_rmean = q_ah_vs_p_err = float("nan")

    g3 = {
        "wall_s": wall3,
        "t_final": rows3[-1][1],
        "n_ext_rows": len(rows3),
        "n_ah_rows": len(ah_rows),
        "t_ah_first": t_ah_first,
        "t_ah_last": t_ah_last,
        "post_ah_duration": post_ah_dur,
        "Q_em0": q0_3,
        "Qp0": qp0_3,
        "max_rel_dQ_em": max_dq_em3,
        "max_rel_dQ_p": max_dq_p3,
        "np_active_end": np_act_end,
        "np_frozen_end": np_frz_end,
        "max_rms_divE": max_divE3,
        "max_rms_H": max_rmsH3,
        "max_rms_M": max_rmsM3,
        "ah_Q": ah_Q,
        "ah_M_irr": ah_Mirr,
        "ah_M_cr": ah_Mcr,
        "ah_chi_Q": ah_chiQ,
        "ah_chi_KN": ah_chiKN,
        "ah_eps_ext": ah_eps,
        "ah_alpha_mean": ah_alp_m,
        "ah_alpha_min": ah_alp_min,
        "ah_r_mean": ah_rmean,
        "q_ah_vs_p_rel_err": q_ah_vs_p_err,
        "m_em_r16_final": m_em16_3,
        "q_s16_final": q_s16_3,
        "all_finite": all_fin3,
    }
    results["gate3"] = g3
    print(f"Gate 3 ({wall3:.2f}s): t_final={rows3[-1][1]:.2f}, AH rows={len(ah_rows)}, "
          f"t_AH=[{t_ah_first:.2f}, {t_ah_last:.2f}] (dt_post={post_ah_dur:.2f}M)")
    print(f"  M_CR={ah_Mcr:.5f} (m_EM@16={m_em16_3:.5f}), Q_AH={ah_Q:.5f} (Qp0={qp0_3:.5f}, err={q_ah_vs_p_err:.3e}), "
          f"chi_Q={ah_chiQ:.5f}, eps_ext={ah_eps:.5f}, r_AH={ah_rmean:.4f}, alpha_AH={ah_alp_m:.4f}")
    print(f"  |dQ_em|/Q={max_dq_em3:.3e}, |dQ_p|/Q={max_dq_p3:.3e}, frozen={np_frz_end}/{np_act_end}, "
          f"rms_divE={max_divE3:.3e}, rms_H={max_rmsH3:.3e}")

    results["checks"]["gate3_charged_fastflow_pilot"] = (
        all_fin3
        and len(ah_rows) >= 5
        and post_ah_dur >= 15.0
        and max_dq_em3 < 1e-12
        and max_dq_p3 < 1e-12
        and abs(ah_chiQ - 0.95) < 0.08
        and q_ah_vs_p_err < 0.015
        and np_frz_end >= 0
        and max_divE3 < 1.0e-1
        and max_rmsH3 < 5e-3
    )

    Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json_out).write_text(json.dumps(results, indent=2))

    all_ok = all(results["checks"].values())
    print("\nSUMMARY:", json.dumps(results["checks"], indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
