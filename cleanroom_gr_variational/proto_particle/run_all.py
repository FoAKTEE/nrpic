"""Master runner for Pillar 1 clean-room verification suite (particle-neon)."""
import os
import sys
import time
import traceback


class Tee:
    def __init__(self, *files):
        self.files = files

    def write(self, obj):
        for f in self.files:
            f.write(obj)
            f.flush()

    def flush(self):
        for f in self.files:
            f.flush()


def main():
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_output.log")
    with open(log_path, "w") as lf:
        sys.stdout = Tee(sys.__stdout__, lf)
        sys.stderr = Tee(sys.__stderr__, lf)
        t0 = time.time()
        print("=========================================================================")
        print("  Pillar 1 Clean-Room Verification Suite (particle-neon)")
        import numpy as np
        import scipy
        print(f"  numpy={np.__version__}, scipy={scipy.__version__}")
        print("=========================================================================")
        failures = []
        for name in [
            "test1_covariant_conservation_and_horizon",
            "test2_flatspace_reciprocity_and_amr",
            "test3_weakfield_orbit_selftorque",
            "test4_strongfield_plunge_qnm",
        ]:
            try:
                mod = __import__(name)
                mod.main()
            except Exception:
                failures.append(name)
                print(f"\n[FAIL] {name}:")
                traceback.print_exc()
        dt = time.time() - t0
        print("\n=========================================================================")
        if not failures:
            print(f"  ALL 4 PILLAR 1 VERIFICATION TESTS PASSED in {dt:.2f} s")
        else:
            print(f"  FAILED ({len(failures)}): {failures} after {dt:.2f} s")
        print("=========================================================================")
        if failures:
            sys.exit(1)


if __name__ == "__main__":
    main()
