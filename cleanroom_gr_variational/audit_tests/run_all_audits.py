#!/usr/bin/env python3
"""
Master Clean-Room Adversarial Audit Suite Runner (`@verifier-carbon`).
Logs full quantitative results and any tracebacks to audit_tests/audit_suite_output.txt.
"""

import sys
import os
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LOG_PATH = os.path.join(HERE, "audit_suite_output.txt")


class Tee:
    def __init__(self, f1, f2):
        self.f1 = f1
        self.f2 = f2

    def write(self, data):
        self.f1.write(data)
        self.f2.write(data)
        self.f1.flush()
        self.f2.flush()

    def flush(self):
        self.f1.flush()
        self.f2.flush()


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        sys.stdout = Tee(sys.__stdout__, lf)
        sys.stderr = Tee(sys.__stderr__, lf)
        try:
            from test_01_noether_conservation import run_test_01
            from test_02_self_force_and_weak_field import run_test_02
            from test_03_boltzmann_ap_audit import run_test_03
            from test_04_emv_gauss_extremal_audit import run_test_04

            ok = True
            ok = run_test_01() and ok
            ok = run_test_02() and ok
            ok = run_test_03() and ok
            ok = run_test_04() and ok
            print("=" * 76)
            print(f"ALL 4 INDEPENDENT ADVERSARIAL AUDIT SUITES PASSED: {ok}")
            print("=" * 76)
            if not ok:
                sys.exit(1)
        except Exception:
            traceback.print_exc()
            sys.exit(1)


if __name__ == "__main__":
    main()
