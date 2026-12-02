#!/usr/bin/env python3
"""Card check of branch core/tracks-acf (clauses K1 to K5 of JOURNAL-tracks-acf.md, entry 4).

    acf_card.py run LIST OUT --exe ATHENA_CPU     every case of the list but k5_* on one core
    acf_card.py judge CARD_DIR CPU_DIR --base DIR --plus DIR --minus DIR
                                                  (the three puncture runs of group B:
                                                   B_rst_A, B_cflp, B_cflm of the third test run)

Not yet run on a card batch directory: the names of its log files are taken by glob.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from acf_tests import nrpic_hst, adm_file     # noqa: E402


def cases(path):
    out = []
    for ln in open(path):
        s = ln.split("#")[0].split()
        if s:
            out.append((s[0], s[1], s[2:]))
    return out


def logs(d):
    txt = ""
    for p in glob.glob(os.path.join(d, "*")):
        if os.path.isfile(p) and os.path.getsize(p) < 5e6 and not p.endswith((".bin", ".rst", ".prt")):
            txt += open(p, errors="replace").read()
    return txt


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("list")
    r.add_argument("out")
    r.add_argument("--exe", required=True)
    j = sub.add_parser("judge")
    j.add_argument("card")
    j.add_argument("cpu")
    j.add_argument("--base", required=True)
    j.add_argument("--plus", required=True)
    j.add_argument("--minus", required=True)
    a = p.parse_args()
    if a.cmd == "run":
        for name, src, args in cases(a.list):
            if name.startswith("k5_"):
                continue
            d = os.path.join(os.path.abspath(a.out), name)
            os.makedirs(d, exist_ok=True)
            flag = "-r" if src.endswith(".rst") else "-i"
            with open(os.path.join(d, "athena.log"), "w") as fp:
                rc = subprocess.call([a.exe, flag, src, "-d", d] + args, stdout=fp,
                                     stderr=subprocess.STDOUT, cwd=d,
                                     env=dict(os.environ, OMP_NUM_THREADS="1"))
            print(name, rc, flush=True)
        return
    res = {}
    cd = lambda n: os.path.join(a.card, n)     # noqa: E731
    pd = lambda n: os.path.join(a.cpu, n)      # noqa: E731
    for n in ("k1_dcs", "k1_dcs_u", "k2_adp"):
        hc, hp = nrpic_hst(cd(n))[1], nrpic_hst(pd(n))[1]
        m = min(len(hc), len(hp))
        res[n] = {"identity_max": float(np.max(np.abs(hc[:, 8]/hc[:, 4] - 1))),
                  "rows": [int(len(hc)), int(len(hp))],
                  "np_sum_m_sum_mW_vs_cpu": float(np.max(np.abs(hc[:m, 2:5]/hp[:m, 2:5] - 1)))}
    hb, hp = nrpic_hst(cd("k2_adp_B"))[1], nrpic_hst(pd("k2_adp"))[1]
    hp = hp[hp[:, 0] >= hb[0, 0] - 1e-9]
    m = min(len(hb), len(hp))
    res["k2_adp_B"] = {"rows": [int(len(hb)), int(len(hp))],
                       "vs_cpu_straight": float(np.max(np.abs(
                           hb[:m][:, [2, 3, 4, 8]]/hp[:m][:, [2, 3, 4, 8]] - 1))),
                       "identity_max": float(np.max(np.abs(hb[:, 8]/hb[:, 4] - 1)))}
    cols = [2, 3, 5, 6, 8, 9]
    mc, mp = adm_file(cd("k3_adm"))[0], adm_file(pd("k3_adm"))[0]
    b, pl, mi = adm_file(a.base)[0], adm_file(a.plus)[0], adm_file(a.minus)[0]
    spread = np.maximum(np.abs(pl[-1, cols] - b[-1, cols]), np.abs(mi[-1, cols] - b[-1, cols]))
    res["k3_adm"] = {"record0_vs_cpu": float(np.max(np.abs(mc[0, cols]/mp[0, cols] - 1))),
                     "last_vs_cpu_abs": np.abs(mc[-1, cols] - mp[-1, cols]).tolist(),
                     "cpu_rounding_spread_abs": spread.tolist(),
                     "last_over_spread_max": float(np.max(
                         np.abs(mc[-1, cols] - mp[-1, cols])/np.maximum(spread, 1e-13)))}
    res["k4_fw"] = {"warning_lines": logs(cd("k4_fw")).count("### WARNING fastflow")}
    for n in sorted(os.listdir(a.card)):
        if n.startswith("k5_"):
            t = re.findall(r"cpu time used\s*=\s*([0-9.eE+-]+)", logs(cd(n)))
            res[n] = {"cpu_time_used_s": float(t[-1]) if t else None}
    json.dump(res, open(os.path.join(a.card, "acf_card.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
