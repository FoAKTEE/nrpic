#!/usr/bin/env python3
"""Render all five publication figures for the manuscript."""
from pathlib import Path
import runpy
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

SCRIPTS = [
    "fig1_noether_worldtube_horizon.py",
    "fig2_selftorque_amr_plunge.py",
    "fig3_vlasov_thb_boltzmann.py",
    "fig4_dec_curved_emv.py",
    "fig5_extremal_collapse.py",
]


def main():
    for name in SCRIPTS:
        print(f"=== Running {name} ===", flush=True)
        runpy.run_path(str(SCRIPT_DIR / name), run_name="__main__")
    print("=== All 5 figures rendered cleanly ===", flush=True)


if __name__ == "__main__":
    main()
