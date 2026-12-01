#!/usr/bin/env python3
"""
Master Slurm Verification Runner for Pillar 3:
Relativistic Einstein-Maxwell-Vlasov (EMV) for Extremal Critical Collapse (|Q|/M -> 1).
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback
from typing import Any, Dict

from dec_3d_curved_emv import (
    run_3d_dec_curved_emv_test,
    run_amr_coarse_fine_dec_test,
    run_hyperbolic_divergence_cleaning_test,
    run_near_extremal_horizon_crossing_test,
)
from spherical_1p1_emv_collapse import (
    run_1plog_trumpet_degeneracy_test,
    run_gpg_self_consistent_convergence_test,
    run_majumdar_papapetrou_extremal_test,
    run_near_extremal_critical_collapse_suite,
)


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    log_path = os.path.join(base_dir, "slurm_run.log")
    out_path = os.path.join(base_dir, "verification_results.json")

    log_f = open(log_path, "w", encoding="utf-8")

    def log(msg: str) -> None:
        print(msg, flush=True)
        log_f.write(msg + "\n")
        log_f.flush()

    t0 = time.time()
    summary: Dict[str, Any] = {}

    try:
        log("1. Running 3D Curved-Space DEC Vlasov-Maxwell Test...")
        summary["dec_3d_curved"] = run_3d_dec_curved_emv_test()
        log(f"   -> {summary['dec_3d_curved']}")

        log("2. Running 2-Level AMR Coarse-Fine DEC Refluxing Test...")
        summary["amr_coarse_fine_dec"] = run_amr_coarse_fine_dec_test()
        log(f"   -> {summary['amr_coarse_fine_dec']}")

        log("3. Running Covariant Maxwell-Z4c Hyperbolic Divergence Cleaning Test...")
        summary["hyperbolic_div_cleaning"] = run_hyperbolic_divergence_cleaning_test()
        log(f"   -> {summary['hyperbolic_div_cleaning']}")

        log("4. Running Stationary Near-Extremal RN (|Q|/M = 0.999) Horizon Crossing Test...")
        summary["near_extremal_horizon_crossing"] = run_near_extremal_horizon_crossing_test()
        log(f"   -> {summary['near_extremal_horizon_crossing']}")

        log("5. Running Exact Bonnor-Majumdar-Papapetrou Extremal Throat Equilibrium Test...")
        summary["majumdar_papapetrou_equilibrium"] = run_majumdar_papapetrou_extremal_test()
        log(f"   -> {summary['majumdar_papapetrou_equilibrium']}")

        log("6. Running Bona-Masso 1+log Extremal Trumpet Degeneracy Test...")
        summary["one_plus_log_trumpet_degeneracy"] = run_1plog_trumpet_degeneracy_test()
        log(f"   -> {summary['one_plus_log_trumpet_degeneracy']}")

        log("7. Running Self-Consistent 1+1 Spherical GPG EMV Convergence Test...")
        summary["gpg_self_consistent_convergence"] = run_gpg_self_consistent_convergence_test()
        log(f"   -> {summary['gpg_self_consistent_convergence']}")

        log("8. Running Near-Extremal Critical Collapse Bisection & Scaling Suite...")
        summary["near_extremal_critical_collapse"] = run_near_extremal_critical_collapse_suite()
        log(f"   -> {summary['near_extremal_critical_collapse']}")

        summary["wall_time_sec"] = time.time() - t0
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, sort_keys=True)

        # Strict quantitative pass assertions
        assert summary["dec_3d_curved"]["max_continuity_err"] < 1e-13
        assert summary["dec_3d_curved"]["max_curved_gauss_err"] < 1e-12
        assert summary["dec_3d_curved"]["max_curved_divB_err"] < 1e-13
        assert summary["dec_3d_curved"]["max_liouville_div_err"] < 1e-9
        assert summary["amr_coarse_fine_dec"]["max_amr_continuity_err"] < 1e-13
        assert summary["amr_coarse_fine_dec"]["max_amr_gauss_err"] < 1e-12
        assert summary["hyperbolic_div_cleaning"]["div_clean_suppression_ratio"] < 0.05
        assert summary["near_extremal_horizon_crossing"]["crossed_horizon"] == 1.0
        assert summary["near_extremal_horizon_crossing"]["max_killing_E_rel_err"] < 1e-9
        assert summary["majumdar_papapetrou_equilibrium"]["chi_99_well_balanced_max_force"] < 1e-12
        assert summary["gpg_self_consistent_convergence"]["convergence_order_400_800"] > 1.7
        assert summary["gpg_self_consistent_convergence"]["charge_abs_err_Nr800"] < 1e-13
        assert summary["near_extremal_critical_collapse"]["mod_R2"] > 0.99
        assert summary["near_extremal_critical_collapse"]["ext_R2"] > 0.99
        assert summary["near_extremal_critical_collapse"]["ext_p_star"] > summary["near_extremal_critical_collapse"]["mod_p_star"]
        assert summary["near_extremal_critical_collapse"]["rad_ext_sub_max_sigma"] < 1.0 < summary["near_extremal_critical_collapse"]["rad_ext_sup_max_sigma"]
        assert summary["near_extremal_critical_collapse"]["throat_lambda1_qm_0p99999"] < 0.05 * summary["near_extremal_critical_collapse"]["throat_lambda1_qm_0p98"]
        assert summary["near_extremal_critical_collapse"]["throat_lambda1_qm_0p99999"] > 0.0
        assert summary["near_extremal_critical_collapse"]["origin_bspline_pou_err"] < 1e-15
        assert summary["near_extremal_critical_collapse"]["origin_trapezoid_charge_err"] < 1e-14

        log(f"\nALL PILLAR 3 VERIFICATION TESTS PASSED in {summary['wall_time_sec']:.2f}s!")
        log(f"Saved metrics to {out_path}")
    except Exception:
        tb = traceback.format_exc()
        log("ERROR TRACEBACK:\n" + tb)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, sort_keys=True)
        log_f.close()
        sys.exit(1)

    log_f.close()


if __name__ == "__main__":
    main()
