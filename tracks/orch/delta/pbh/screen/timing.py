#!/usr/bin/env python
"""Test S3: seeds per second of the screen (JOURNAL.md entry 2, P-S3).

    timing.py OUT --deck D [--mode-file F] [--sign S] --device cpu|cuda [--batches 32,64,...] [--nseed N]
              [--reference 200] [--synthetic NGRID,NMAX2]

Times the reference route (twin + weights.nu_field) on `--reference` seeds and `Batched.records` for each batch
size on at least `--nseed` seeds (after a warm-up batch; the card is synchronised). With `--synthetic` the set-up
is a mesh NGRID^3 with every wave vector up to NMAX2 and a flat shell table (timing only: the cost does not
depend on the table's values). Threads: NUMBA_NUM_THREADS (processors). Writes OUT/timing_<device>[_tag].json.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import screen as sc                               # noqa: E402
import make_shift as ms                           # noqa: E402


def synthetic(ngrid, nmax2):
    n, n2 = ms.mode_set(nmax2)
    a = np.full(n.shape[0], 1.0 / np.sqrt(4.0 * n.shape[0]))
    return dict(n=n, n2=n2, a_n=a, b_n=a.copy(), ngrid=ngrid, length=2 * np.pi, nmax2=nmax2,
                sep=int(np.ceil(ngrid / np.sqrt(nmax2))), kernel="flat", r0=None, sign=1.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--deck")
    ap.add_argument("--mode-file")
    ap.add_argument("--sign", type=float, default=1.0)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--batches", default="32,128,512,2048")
    ap.add_argument("--nseed", type=int, default=20000)
    ap.add_argument("--reference", type=int, default=200)
    ap.add_argument("--synthetic", default="")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import torch
    threads = int(os.environ.get("NUMBA_NUM_THREADS", "1"))
    torch.set_num_threads(threads)
    if a.synthetic:
        ng, nm2 = (int(v) for v in a.synthetic.split(","))
        S = synthetic(ng, nm2)
    else:
        S = sc.setup(a.deck, a.mode_file, a.sign)
    res = dict(device=a.device, threads=threads, ngrid=S["ngrid"], nmax2=S["nmax2"], nmodes=int(S["n"].shape[0]),
               host=os.uname().nodename, synthetic=bool(a.synthetic), rows=[])
    if a.device == "cuda":
        res["card"] = torch.cuda.get_device_name(0)
    seed0 = 5 * 10 ** 12
    if a.reference:
        t = time.perf_counter()
        for s in range(a.reference):
            sc.record_reference(seed0 + s, S)
        dt = time.perf_counter() - t
        res["reference_seeds_per_s_one_core"] = a.reference / dt
        print(f"reference route: {a.reference / dt:.1f} seeds/s (one process)", flush=True)
    bt = sc.Batched(S, a.device, threads)
    if not a.synthetic:
        sc.self_check(bt, S, [seed0, seed0 + 1])

    def sync():
        if a.device == "cuda":
            torch.cuda.synchronize()

    for b in [int(v) for v in a.batches.split(",")]:
        try:
            bt.records(np.arange(seed0, seed0 + b, dtype=np.uint64))          # warm-up, compile, allocate
            sync()
            nb = max(1, int(np.ceil(a.nseed / b)))
            # the parts: draws + fill, FFT, reductions
            t0 = time.perf_counter()
            for i in range(nb):
                bt.records(np.arange(seed0 + i * b, seed0 + (i + 1) * b, dtype=np.uint64))
            sync()
            dt = time.perf_counter() - t0
            t1 = time.perf_counter()
            for i in range(nb):
                bt.nu(np.arange(seed0 + i * b, seed0 + (i + 1) * b, dtype=np.uint64))
            sync()
            dt_nu = time.perf_counter() - t1
            t2 = time.perf_counter()
            for i in range(nb):
                bt.normals(np.arange(seed0 + i * b, seed0 + (i + 1) * b, dtype=np.uint64)) if a.device == "cpu" else \
                    bt.fd.draws(bt.cuda.to_device(np.arange(seed0 + i * b, seed0 + (i + 1) * b, dtype=np.uint64)),
                                bt.args[0], bt.cuda.device_array((b, S["n"].shape[0], 4), dtype=np.float64))
            sync()
            dt_dr = time.perf_counter() - t2
            row = dict(batch=b, nseed=nb * b, seeds_per_s=nb * b / dt, seeds_per_s_per_core=nb * b / dt / threads
                       if a.device == "cpu" else None, s_draws=dt_dr / (nb * b), s_draws_fft=dt_nu / (nb * b),
                       s_all=dt / (nb * b))
            if a.device == "cuda":
                row["peak_MiB"] = torch.cuda.max_memory_allocated() / 2 ** 20
            res["rows"].append(row)
            print(f"batch {b:6d}: {row['seeds_per_s']:.4g} seeds/s  (per seed: draws {row['s_draws'] * 1e6:.1f} us, "
                  f"draws+FFT {row['s_draws_fft'] * 1e6:.1f} us, all {row['s_all'] * 1e6:.1f} us)"
                  + (f"  peak {row['peak_MiB']:.0f} MiB" if a.device == "cuda" else f"  {threads} threads"), flush=True)
            bt.buf = None
        except RuntimeError as exc:                 # out of card memory at the largest batch: recorded
            res["rows"].append(dict(batch=b, error=str(exc)[:200]))
            print(f"batch {b}: {str(exc)[:120]}", flush=True)
            bt.buf = None
            if a.device == "cuda":
                torch.cuda.empty_cache()
    best = max((r for r in res["rows"] if "seeds_per_s" in r), key=lambda r: r["seeds_per_s"])
    res["best"] = best
    print(f"best: batch {best['batch']}, {best['seeds_per_s']:.4g} seeds/s on {a.device} ({threads} threads)")
    name = f"timing_{a.device}{'_' + a.tag if a.tag else ''}.json"
    json.dump(res, open(os.path.join(a.out, name), "w"), indent=1)


if __name__ == "__main__":
    main()
