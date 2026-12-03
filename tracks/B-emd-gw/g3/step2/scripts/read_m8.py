#!/usr/bin/env python3
"""Early reading of M8 (q0127; 0.014, 256^3, 8 ppc, Gamma driver) at the dumps it has reached.

Raw exact per-mode band power (|k| <= 8 k_f, the reader of A1: review_check2.measure_arrays,
dumps chosen by header time) of M8 against its particle partner q0060 (256^3, 1 ppc,
B-20261126-105021-6343c13; K2) and its mesh partner q0107 (128^3, 8 ppc,
B-20261128-034731-640f4f4; G3-2), at every M8 dump with t > 0; a partner without a dump at that
time is log-interpolated in a between the two dumps around it (read_step1.bracket/interp).
Writes m8_early.json and m8_early.png/pdf into the output directory only.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "step01", "scripts"))
import read_step1 as r1                                   # noqa: E402
import matplotlib                                         # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                           # noqa: E402

S = r1.S
M = {"M8": f"{S}/B-20261201-143118-79d4c7a/bin",
     "q0060": f"{S}/B-20261126-105021-6343c13/bin",
     "q0107": f"{S}/B-20261128-034731-640f4f4/bin"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=2)
    ap.add_argument("--coarse", action="store_true",
                    help="cause test: q0107 at the M8 times interpolated from its dumps at integer t only "
                         "(the cadence of q0060) against its own neighbouring dumps")
    ap.add_argument("--final", action="store_true",
                    help="M8 ended (batch 72): K2 at common integer-t dumps only, G3-2 at integer t and "
                         "the last dump, K1 from the segment logs and pop.cstat.hst, G3-5 (Mr at a = 132)")
    o = ap.parse_args()
    if o.coarse:
        return coarse(o)
    if o.final:
        return final(o)
    times = [th for th, fn in r1.index(M["M8"]) if th > 1e-6]
    plan, sel = [], {}
    for t in times:
        for m, d in M.items():
            b = r1.bracket(d, t)
            if b is None:
                continue
            sel[(m, t)] = b
            plan += [(fn, False) for th, fn in b]
    rows = r1.measure(plan, o.np)
    res = []
    for t in times:
        a = float(r1.rc.vlib.scale(t))
        rec = {"t": t, "a": a}
        for m in M:
            if (m, t) in sel:
                rec["P_" + m] = r1.interp([rows[fn] for th, fn in sel[(m, t)]], a, "raw_exact")
        if "P_q0060" in rec:
            rec["K2_amp_ratio_M8_q0060"] = float(np.sqrt(rec["P_M8"]/rec["P_q0060"]))
        if "P_q0107" in rec:
            rec["G32_amp_ratio_M8_q0107"] = float(np.sqrt(rec["P_M8"]/rec["P_q0107"]))
        res.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump({"rows": res, "dirs": M}, open(os.path.join(o.out, "m8_early.json"), "w"), indent=1)
    r1.fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for m, mk in (("M8", "o"), ("q0060", "s"), ("q0107", "^")):
        xs = [r["a"] for r in res if "P_" + m in r]
        ax[0].semilogy(xs, [r["P_" + m] for r in res if "P_" + m in r], mk + "-", label=m)
    ax[0].set_xlabel("a")
    ax[0].set_ylabel(r"band power $h_B^2$ (raw, exact, $|k|\leq 8k_f$)")
    ax[0].legend(fontsize=8)
    ax[0].set_title("M8 early dumps and partners")
    for key, mk, lab in (("K2_amp_ratio_M8_q0060", "s", "M8 / q0060 (8 vs 1 ppc, 256^3)"),
                         ("G32_amp_ratio_M8_q0107", "^", "M8 / q0107 (256^3 vs 128^3, 8 ppc)")):
        xs = [r["a"] for r in res if key in r]
        ax[1].plot(xs, [r[key] for r in res if key in r], mk + "-", label=lab)
    ax[1].axhspan(0.97, 1.03, color="0.9", label="G3-2 band 0.97-1.03")
    ax[1].axhline(1.0, c="k", lw=0.6)
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"amplitude ratio $h_B/h_B$")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(o.out, f"m8_early.{ext}"), dpi=130)


def coarse(o):
    d = M["q0107"]
    rows_all = r1.index(d)
    times = [th for th, fn in r1.index(M["M8"]) if th > 1e-6]
    plan = []
    sel = {}
    for t in times:
        fine = r1.bracket(d, t)
        ints = [(th, fn) for th, fn in rows_all if abs(th - round(th)) < 0.02]   # header times are 0.25 n + 0.008
        lo = [x for x in ints if x[0] <= t + 0.02]
        hi = [x for x in ints if x[0] > t + 0.02]
        crs = [lo[-1]] if abs(lo[-1][0] - t) < 1e-6 else [lo[-1], hi[0]]
        sel[t] = (fine, crs)
        plan += [(fn, False) for th, fn in fine + crs]
    rows = r1.measure(plan, o.np)
    res = []
    for t in times:
        a = float(r1.rc.vlib.scale(t))
        fine, crs = sel[t]
        pf = r1.interp([rows[fn] for th, fn in fine], a, "raw_exact")
        pc = r1.interp([rows[fn] for th, fn in crs], a, "raw_exact")
        rec = {"t": t, "a": a, "P_fine": pf, "P_coarse": pc, "fine_files": [fn for th, fn in fine],
               "coarse_files": [fn for th, fn in crs], "amp_ratio_fine_over_coarse": float(np.sqrt(pf/pc))}
        res.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump({"rows": res}, open(os.path.join(o.out, "m8_coarse.json"), "w"), indent=1)
    r1.fs.use_style()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot([r["a"] for r in res], [r["amp_ratio_fine_over_coarse"] for r in res], "o-",
            label="q0107: neighbouring dumps / dumps at integer t")
    ax.axhline(1.0, c="k", lw=0.6)
    ax.set_xlabel("a")
    ax.set_ylabel("amplitude ratio")
    ax.set_title("interpolation over 1.0 in t, early band")
    ax.legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(o.out, f"m8_coarse.{ext}"), dpi=130)


def hst(fn):
    """pop.cstat.hst rows, the last row of each time kept (restarts repeat rows)."""
    rows = np.loadtxt(fn, ndmin=2)
    out = []
    for r in rows:
        while out and out[-1][0] >= r[0]:
            out.pop()
        out.append(r)
    return np.array(out)


def warm_job(args):
    """Read the dump once sequentially (64 MiB blocks) so that the memory map of the reader finds it in the
    page cache: cold mapped reads of these dumps ran at about 1.3 MB/s per process (first try of batch 72,
    B-20261203-030023-2aa3b50, stopped), sequential reads at disk speed (harness/RULES.md, large dumps)."""
    with open(args[0], "rb") as f:
        while f.read(1 << 26):
            pass
    return r1.job(args)


def measure_warm(plan, npr):
    from multiprocessing import Pool
    want = {}
    for fn, c in plan:
        want[fn] = want.get(fn, False) or c
    jobs = sorted(want.items())
    print(f"{len(jobs)} dumps, each read sequentially before it is mapped", flush=True)
    with Pool(npr) as p:
        rows = p.map(warm_job, jobs, chunksize=1)
    return {r["file"]: r for r in rows}


def final(o):
    """Batch 72: the ended member against K1, K2 (integer t), G3-2 (to the last dump) and G3-5."""
    import glob
    import re
    run = os.path.dirname(M["M8"])
    # K1: memory, end time, guard, K_max after t = 9
    peaks = {}
    for fn in sorted(glob.glob(os.path.join(run, "chain", "seg*.log"))):
        m = re.findall(r"gpu_mem_peak_MiB=(\d+)", open(fn, errors="replace").read())
        if m:
            peaks[os.path.basename(fn)] = int(m[-1])
    ev = open(os.path.join(run, "chain", "events.log")).read()
    tend = [float(x) for x in re.findall(r"finished: time=([0-9.]+)", ev)]
    k1 = {"peak_MiB_by_segment": peaks, "peak_GiB_max": max(peaks.values())/1024.0 if peaks else None,
          "t_end": max(tend) if tend else None, "guard_file": os.path.exists(os.path.join(run, "pop.guard.txt"))}
    hs = {m: hst(os.path.join(os.path.dirname(d), "pop.cstat.hst")) for m, d in M.items()}
    c = hs["M8"]
    late = c[c[:, 0] > 9.0]
    k1["K_max_after_t9_max"] = float(late[:, 4].max())
    k1["a_end"] = float(r1.rc.vlib.scale(c[-1, 0]))
    # G3-5: Mr (column 16) at a = 132 for the three members
    g35 = {}
    for m, cc in hs.items():
        a = np.array([float(r1.rc.vlib.scale(x)) for x in cc[:, 0]])
        i = int(np.argmin(np.abs(a - 132.0)))
        g35[m] = {"a": float(a[i]), "Mr": float(cc[i, 15])}
    print(json.dumps({"K1": k1, "G3-5": g35}), flush=True)
    # bands
    idx = r1.index(M["M8"])
    times = [th for th, fn in idx if th > 1e-6 and abs(th - round(th)) < 0.02]
    if idx[-1][0] not in times:
        times.append(idx[-1][0])
    plan, sel = [], {}
    for t in times:
        for m, d in M.items():
            b = r1.bracket(d, t)
            if b is None or (m == "q0060" and len(b) != 1):    # K2: common dumps only (09:26 rule)
                continue
            sel[(m, t)] = b
            plan += [(fn, False) for th, fn in b]
    rows = measure_warm(plan, o.np)
    res = []
    for t in times:
        a = float(r1.rc.vlib.scale(t))
        rec = {"t": t, "a": a}
        for m in M:
            if (m, t) in sel:
                rec["P_" + m] = r1.interp([rows[fn] for th, fn in sel[(m, t)]], a, "raw_exact")
        if "P_q0060" in rec:
            rec["K2_amp_ratio_M8_q0060"] = float(np.sqrt(rec["P_M8"]/rec["P_q0060"]))
        if "P_q0107" in rec:
            rec["G32_amp_ratio_M8_q0107"] = float(np.sqrt(rec["P_M8"]/rec["P_q0107"]))
        res.append(rec)
        print(json.dumps(rec), flush=True)
    k2 = [r["K2_amp_ratio_M8_q0060"] for r in res if "K2_amp_ratio_M8_q0060" in r and r["a"] <= 132.3]
    g32 = {round(r["a"], 2): r["G32_amp_ratio_M8_q0107"] for r in res if "G32_amp_ratio_M8_q0107" in r}
    summary = {"K1": k1, "G3-5": g35,
               "K2_max_abs_dev": float(max(abs(x - 1) for x in k2)) if k2 else None, "K2_n": len(k2),
               "G32_at_judged": {k: v for k, v in g32.items() if k in (64.0, 100.0, 132.25)},
               "G32_max_abs_dev_to_132": float(max(abs(v - 1) for k, v in g32.items() if k <= 132.3)),
               "G32_last": [res[-1]["a"], res[-1].get("G32_amp_ratio_M8_q0107")]}
    print(json.dumps(summary), flush=True)
    json.dump({"rows": res, "summary": summary, "dirs": M}, open(os.path.join(o.out, "m8_final.json"), "w"),
              indent=1)
    r1.fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
    for m, mk in (("M8", "o"), ("q0060", "s"), ("q0107", "^")):
        xs = [r["a"] for r in res if "P_" + m in r]
        ax[0].loglog(xs, [r["P_" + m] for r in res if "P_" + m in r], mk + "-", ms=4, label=m)
    ax[0].set_xlabel("a")
    ax[0].set_ylabel(r"band power $h_B^2$ (raw, exact, $|k|\leq 8k_f$)")
    ax[0].legend(fontsize=8)
    ax[0].set_title("M8 (256$^3$, 8 ppc) and partners")
    for key, mk, lab in (("K2_amp_ratio_M8_q0060", "s", "K2: M8 / q0060 (8 vs 1 ppc, 256$^3$)"),
                         ("G32_amp_ratio_M8_q0107", "^", "G3-2: M8 / q0107 (256$^3$ vs 128$^3$, 8 ppc)")):
        xs = [r["a"] for r in res if key in r]
        ax[1].plot(xs, [r[key] for r in res if key in r], mk + "-", ms=4, label=lab)
    ax[1].axhspan(0.97, 1.03, color="0.9", label="G3-2 band 0.97-1.03")
    ax[1].axhline(0.98, c="C0", lw=0.6, ls=":")
    ax[1].axhline(1.02, c="C0", lw=0.6, ls=":", label="K2 band 0.98-1.02")
    for x in (64, 100, 132.25):
        ax[1].axvline(x, c="0.6", lw=0.5)
    ax[1].axhline(1.0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"amplitude ratio")
    ax[1].legend(fontsize=7)
    for m, ls in (("M8", "-"), ("q0060", "--"), ("q0107", ":")):
        cc = hs[m]
        a = np.array([float(r1.rc.vlib.scale(x)) for x in cc[:, 0]])
        ax[2].plot(a, cc[:, 15], ls, label=f"{m}: Mr (col 16)")
    ax[2].axhline(0.10, c="k", lw=0.7, ls=":", label="G3-5 bound 0.10")
    ax[2].axvline(132.0, c="0.6", lw=0.5)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel(r"$M_r$")
    ax[2].legend(fontsize=7)
    ax[2].set_title(f"K1: peak {k1['peak_GiB_max']:.1f} GiB, K_max(t>9) {k1['K_max_after_t9_max']:.2e}")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(o.out, f"m8_final.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
