#!/usr/bin/env python3
"""Card check of the tensor stochastic sources (prediction K of tracks/core/
JOURNAL-noise-tensor.md; list card.list).

    python3 t_card.py OUTDIR --card DIR_OF_THE_CARD_RUN --cpu DIR_OF_THE_PROCESSOR_RUN

K1 card against processor on the tensor-only lattice deck (k1_la32 against run c_la25 of
   t_runs.py): TT coefficients of gt per dump, mesh against lockstep on the card, the
   constraint record;
K2 on the card, the scalar-only deck against the tensor deck with noise_tensor_scale = 0:
   every file of the scalar field byte for byte;
K3 quadratic deck at 128^3 (nmax2 = 1024) with both sectors: tensor-to-scalar ratio per
   shell against the realisation's linear ratio and against 16 eps1 at crossing; mesh
   against lockstep;
K4 inflection deck at 128^3 with both sectors against its scalar-only twin; cost of the
   tensor sector from the two logs.
Writes OUTDIR/summary.json and figures."""
import argparse
import filecmp
import glob
import os
import re

import common
from common import np, sf, st
import t_runs as tr


def zcps(log):
    """zone-cycles per second of an AthenaK log"""
    with open(log) as fp:
        m = re.findall(r"zone-cycles/\w+_second = ([0-9.e+-]+)", fp.read())
    return float(m[-1]) if m else None


def find_log(d):
    for nm in ("athena.log", "log.txt", "run.log", "stdout.txt"):
        if os.path.exists(os.path.join(d, nm)):
            return os.path.join(d, nm)
    c = sorted(glob.glob(os.path.join(d, "*.log")) + glob.glob(os.path.join(d, "*.out")))
    return c[0] if c else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--card", required=True)
    ap.add_argument("--cpu", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    fs = common.style()
    import matplotlib.pyplot as plt
    summ = {}
    cd = lambda nm: os.path.join(a.card, nm)      # noqa: E731

    # ---- K1
    n, n2 = sf.mode_set(64)
    bp, bc = st.amplitudes(common.SEED, n)
    fc = tr.dumps(cd("k1_la32"), "srt")
    fp_ = tr.dumps(os.path.join(a.cpu, "runs", "c_la25"), "srt")
    rows = []
    for x, y in zip(fc, fp_):
        gx, _ = st.dump_tensors(sf.read_dump(x))
        gy, _ = st.dump_tensors(sf.read_dump(y))
        tx, ty = st.tt_modes(gx, n), st.tt_modes(gy, n)
        num = np.abs(tx["c_plus"] - ty["c_plus"])**2 + np.abs(tx["c_cross"] - ty["c_cross"])**2
        den = np.abs(ty["c_plus"])**2 + np.abs(ty["c_cross"])**2
        rows.append((sf.read_dump(x)["time"], float(np.sqrt(num.sum()/den.sum()))))
    err = tr.tensor_error(cd("k1_la32"), "srt", n, n2, bp, bc, True)
    ca = np.loadtxt(os.path.join(cd("k1_la32"), "srt.sf.con.hst"))
    cb = np.loadtxt(os.path.join(a.cpu, "runs", "c_la25", "srt.sf.con.hst"))
    m = min(len(ca), len(cb))
    late = cb[:m, 0] > 0.5
    k1 = dict(dumps=[len(fc), len(fp_)], coeff_card_vs_cpu_max=max(r[1] for r in rows),
              e_card_max=max(r["e"] for r in err[1:]),
              con_H_rel=float(np.abs(ca[:m, 3][late]/cb[:m, 3][late] - 1.0).max()),
              con_M_rel=float(np.abs(ca[:m, 6][late]/cb[:m, 6][late] - 1.0).max()))
    k1["held"] = bool(len(fc) == len(fp_) and k1["coeff_card_vs_cpu_max"] < 1e-9
                      and k1["e_card_max"] <= 1e-5 and k1["con_H_rel"] < 1e-6
                      and k1["con_M_rel"] < 1e-6)
    summ["K1"] = k1

    # ---- K2
    ra, rb = cd("k2_sc32"), cd("k2_s032")
    names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(ra, "sr.sf.*")))
    diff = [f for f in names if not (os.path.exists(os.path.join(rb, f)) and
            filecmp.cmp(os.path.join(ra, f), os.path.join(rb, f), shallow=False))]
    summ["K2"] = dict(files_compared=len(names), differing=diff,
                      held=bool(len(names) > 20 and not diff))

    # ---- K3
    R = {"k3": (None, cd("k3_sr128"))}
    summ["K3"] = tr.t8(R, out, fs, plt, "k3", 1024, 256, "_128")
    n, n2 = sf.mode_set(1024)
    bp, bc = st.amplitudes(common.SEED, n)
    e3 = tr.tensor_error(cd("k3_sr128"), "srt", n, n2, bp, bc, False, 256)
    summ["K3"]["tensor_e_end"] = e3[-1]["e"]
    summ["K3"]["tensor_e_low_end"] = e3[-1]["e_low"]

    # ---- K4
    R = {"iA": (None, cd("k4_usr128s")), "iB": (None, cd("k4_usr128"))}
    summ["K4"] = tr.t9(R, n, n2, out, fs, plt, 256, "_128")
    la, lb = find_log(cd("k4_usr128s")), find_log(cd("k4_usr128"))
    if la and lb and zcps(la) and zcps(lb):
        summ["K4"]["zone_cycles_per_second"] = dict(scalar_only=zcps(la), with_tensor=zcps(lb))
        summ["K4"]["cost_factor"] = zcps(la)/zcps(lb)
    common.dump_json(summ, os.path.join(out, "summary.json"))
    for k, v in summ.items():
        print(k, "held" if v.get("held") else "NOT HELD",
              {x: y for x, y in v.items() if x not in ("rows", "series")})


if __name__ == "__main__":
    main()
