"""Time truncation carried by the reference of python/nrpic/sf_tt2.py: the reference at
the step of the code against the reference at half and at a quarter of it, at the same
times (a property of the reference alone; no run is read).

    python3 tt2_step.py <out> [--deck usr|sr] [--cells 32] [--tmax 3.0]

Writes step_<deck><cells>.json: per time the relative difference d of the second-order TT
coefficients (sets Q4, Q8, Q16) and of the first-order phi and gt between the steps, and
the same for the source evaluated by the port of the code's right-hand side
(source = "clone") against the formula at the step of the code.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tt2 as t2            # noqa: E402

SETS = {"Q4": (1, 16), "Q8": (17, 64), "Q16": (65, 256)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--deck", default="usr")
    ap.add_argument("--cells", type=int, default=32)
    ap.add_argument("--tmax", type=float, default=3.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = os.path.join(ROOT, "problems", "scalar")
    deck = t2.read_deck(os.path.join(d, a.deck + "_stochastic.athinput"),
                        [f"mesh/nx1={a.cells}"])
    model = t2.model_from_deck(deck, os.path.join(d, a.deck + "_stochastic_modes.txt"))
    refs = {}
    base = t2.Reference(**model)
    dt = base.dt
    refs[1] = base
    for f in (2, 4):
        refs[f] = t2.Reference(dt=dt/f, **model)
    refs["clone"] = t2.Reference(source="clone", **model)
    masks = {k: (base.proj.n2 >= lo) & (base.proj.n2 <= hi) for k, (lo, hi) in SETS.items()}
    rows = []
    ncyc = int(a.tmax/dt)
    for c in range(5, ncyc + 1, 5):
        s = {k: r.run([c*(k if isinstance(k, int) else 1)])[0] for k, r in refs.items()}
        row = dict(time=s[1]["time"])
        for k in (2, 4, "clone"):
            e = {q: t2.compare(s[1]["X"], s[k]["X"], mk)[2] for q, mk in masks.items()}
            e["phi"] = float(np.sqrt((np.abs(s[1]["sc"][0] - s[k]["sc"][0])**2).sum()
                                     / (np.abs(s[k]["sc"][0])**2).sum()))
            e["g"] = float(np.sqrt((np.abs(s[1]["g"] - s[k]["g"])**2).sum()
                                   / (np.abs(s[k]["g"])**2).sum()))
            row[str(k)] = {x: float(v) for x, v in e.items()}
        rows.append(row)
        print(f"t {row['time']:.3f} step/2: Q4 {row['2']['Q4']:.2e} Q8 {row['2']['Q8']:.2e} "
              f"Q16 {row['2']['Q16']:.2e} phi {row['2']['phi']:.2e} g {row['2']['g']:.2e} | "
              f"step/4: Q4 {row['4']['Q4']:.2e} | clone: Q4 {row['clone']['Q4']:.2e} Q8 "
              f"{row['clone']['Q8']:.2e}", flush=True)
    with open(os.path.join(a.out, f"step_{a.deck}{a.cells}.json"), "w") as fp:
        json.dump(dict(deck=a.deck, cells=a.cells, dt=dt, rows=rows), fp, indent=1)


if __name__ == "__main__":
    main()
