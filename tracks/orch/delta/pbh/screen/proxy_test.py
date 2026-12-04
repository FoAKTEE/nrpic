#!/usr/bin/env python
"""Test S4: the cheap stratum variable s' (low band on a sub-lattice, `screen.py --proxy Q,G`) against the full
s = max over all mesh cells of the full nu field (JOURNAL.md entry 6, P-S4).

    proxy_test.py OUT --deck D --mode-file F --sign S --kernel gbar --r0 R --proxies 64,32:256,64 \\
                  [--seed0 A --nseed N | --strata FILE.json] [--procs 16]

For every seed: s and smin of the full field (batched route on processors, the deck's whole mode set and mesh)
and s', smin' of each proxy. With --strata the seeds are those of a strata file of `screen.py strata` (the
members), and the file OUT/<name>_full.json repeats it with the full s of every member added.
Writes OUT/proxy_test.json; prints per proxy: variance fraction, mean and rms of s - s', its extremes, the
correlation, and the same for the minimum tail.
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import screen as sc                               # noqa: E402

_G = {}


def _work(args):
    seeds, kw, proxies = args
    if "bt" not in _G:
        _G["bt"] = [sc.Batched(sc.setup(**kw), "cpu", 1)] + [sc.Batched(sc.setup(proxy=p, **kw), "cpu", 1) for p in proxies]
    out = np.empty((len(seeds), 2 * len(_G["bt"])))
    for i, s in enumerate(seeds):
        one = np.array([s], dtype=np.uint64)
        for j, bt in enumerate(_G["bt"]):
            r, _ = bt.records(one)
            out[i, 2 * j], out[i, 2 * j + 1] = r["smax"][0], r["smin"][0]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--deck", required=True)
    ap.add_argument("--mode-file", required=True)
    ap.add_argument("--sign", type=float, default=1.0)
    ap.add_argument("--kernel", default="gbar")
    ap.add_argument("--r0", type=float, default=None)
    ap.add_argument("--proxies", required=True)
    ap.add_argument("--seed0", type=int, default=10 ** 13)
    ap.add_argument("--nseed", type=int, default=2000)
    ap.add_argument("--strata", default=None)
    ap.add_argument("--tail", default="max")
    ap.add_argument("--procs", type=int, default=16)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    kw = dict(deck=a.deck, mode_file=a.mode_file, sign=a.sign, kernel=a.kernel, r0=a.r0)
    proxies = a.proxies.split(":")
    full = sc.setup(**kw)
    info = [sc.setup(proxy=p, **kw)["proxy"] for p in proxies]
    st = None
    if a.strata:
        st = json.load(open(a.strata))
        seeds = [sd for row in st["strata"] for sd in row["seeds"]]
    else:
        seeds = list(range(a.seed0, a.seed0 + a.nseed))
    parts = [seeds[i::a.procs] for i in range(a.procs)]
    with Pool(a.procs) as pool:
        res = pool.map(_work, [(p, kw, proxies) for p in parts if p])
    vals = np.empty((len(seeds), 2 * (1 + len(proxies))))
    for i, r in enumerate(res):
        vals[i::a.procs] = r
    out = dict(deck=full["deck"], mode_file=full["mode_file"], mode_file_sha256=full["mode_file_sha256"],
               ngrid=full["ngrid"], nmax2=full["nmax2"], nmodes=int(full["n"].shape[0]), sigma_y=full["sigma_y"],
               nseed=len(seeds), proxies=[])
    print(f"full CV: {full['ngrid']}^3, {full['n'].shape[0]} wave vectors, sigma_Y = {full['sigma_y']:.6e}; "
          f"{len(seeds)} seeds; s mean {vals[:, 0].mean():.3f}, max {vals[:, 0].max():.3f}")
    for j, (p, inf) in enumerate(zip(proxies, info)):
        row = dict(proxy=p, **inf)
        for name, c in (("max", 0), ("min", 1)):
            d = vals[:, c] - vals[:, 2 * (j + 1) + c]
            row[name] = dict(mean=float(d.mean()), rms=float(np.sqrt((d ** 2).mean())), sd=float(d.std()),
                             lo=float(d.min()), hi=float(d.max()),
                             corr=float(np.corrcoef(vals[:, c], vals[:, 2 * (j + 1) + c])[0, 1]))
        out["proxies"].append(row)
        m = row["max"]
        print(f"proxy {p:>8s}: variance fraction {inf['variance_fraction']:.6f}; s - s': mean {m['mean']:+.4f} sd {m['sd']:.4f} "
              f"range [{m['lo']:+.4f}, {m['hi']:+.4f}] corr {m['corr']:.5f}; min tail: mean {row['min']['mean']:+.4f} sd {row['min']['sd']:.4f}")
    out["seeds"] = [int(s) for s in seeds]
    out["values"] = vals.tolist()
    json.dump(out, open(os.path.join(a.out, "proxy_test.json"), "w"))
    if st:
        k, c = 0, 0 if a.tail == "max" else 1
        for row in st["strata"]:
            nb = len(row["seeds"])
            row["s_full"] = [float(v) for v in vals[k:k + nb, c]]
            k += nb
            if nb:
                d = np.array(row["s_full"]) - np.array(row["s"])
                print(f"stratum [{row['lo']:.2f}, {row['hi']}): {nb} members, full s - s': mean {d.mean():+.4f}, "
                      f"range [{d.min():+.4f}, {d.max():+.4f}]")
        name = os.path.splitext(os.path.basename(a.strata))[0] + "_full.json"
        json.dump(st, open(os.path.join(a.out, name), "w"), indent=1)


if __name__ == "__main__":
    main()
