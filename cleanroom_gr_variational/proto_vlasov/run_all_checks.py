"""
Master runner for Pillar 2 (Einstein-Vlasov-Boltzmann) Slurm verification suite.
Executes Tests 01-04 and writes structured metrics to results.json.
"""

import json
import os
import sys
import time
import traceback

from test_01_symplectic_liouville import run_test_01
from test_02_amr_thb_conservation import run_test_02
from test_03_covariant_ap_boltzmann import run_test_03
from test_04_coupled_einstein_vlasov_spherical import run_test_04


def main():
    t0 = time.time()
    all_results = {}
    failures = []

    for name, fn in [
        ("test_01_symplectic_liouville", run_test_01),
        ("test_02_amr_thb_conservation", run_test_02),
        ("test_03_covariant_ap_boltzmann", run_test_03),
        ("test_04_coupled_einstein_vlasov_spherical", run_test_04),
    ]:
        try:
            all_results[name] = fn()
        except Exception as exc:
            failures.append((name, str(exc)))
            print(f"!!! {name} FAILED: {exc}")
            traceback.print_exc()

    elapsed = time.time() - t0
    all_results["wall_time_seconds"] = round(elapsed, 2)
    all_results["failures"] = failures

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out_path, "w") as f:
        json.dump(all_results, f, indent=2)

    print("=" * 76)
    if failures:
        print(f"FINISHED WITH {len(failures)} FAILURE(S) in {elapsed:.2f} s: {failures}")
        sys.exit(1)
    print(f"ALL PILLAR 2 VERIFICATION TESTS PASSED in {elapsed:.2f} s!")
    print(f"Results written to: {out_path}")
    print("=" * 76)


if __name__ == "__main__":
    main()
