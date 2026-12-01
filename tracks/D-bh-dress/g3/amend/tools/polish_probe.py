#!/usr/bin/env python3
"""Polished re-search of restart files on finer angular grids (g3/amend entry 14; decision 0057 item 3;
SCOPE_G3 A3's vacuum offsets and A4 S2's reproduction check).

Each restart file is continued for exactly one cycle on a processor executable with
fastflow/find_every = 1 (the finder searches once, at the end of that cycle), horizon 0 with the
release finder of the G3 decks (mass_tol 1e-5, 400 flow iterations, 100 polishing iterations,
diagnostics on), started from the radius stored in the file, on the angular grid of the variant:
  A16 = ntheta 16, lmax 8 (the grid of every G3 deck), A32 = ntheta 32, lmax 16,
  A48 = ntheta 48, lmax 24.
The restart output (output2) is replaced by an event log so that no restart file is written.
The machinery is puncture_drift/tools/probe_finder.py's (D-pre-4); only horizon 0 is searched.

    polish_probe.py RST [RST ...] --out DIR --tag NAME [--variants A16 A32] [--threads 2]
                    [--jobs 2] [--exe PATH]

Output: DIR/NAME/probes.json, one record per (file, variant): time of the file, time of the
search, found, reason, flow iterations, area mass, summary mass, spin, area, radii, wall time.
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/data/haiyangw/nrpic/wt/D-bh-dress/analysis/diag")
from slicemass import rst_open  # noqa: E402

EXE = "/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp"
VARIANTS = {"A16": {"ntheta": "16", "lmax": "8"},
            "A32": {"ntheta": "32", "lmax": "16"},
            "A48": {"ntheta": "48", "lmax": "24"}}
SUMCOLS = ["iter", "time", "mass", "Sx", "Sy", "Sz", "S", "area", "hrms", "hmean",
           "meanradius", "minradius"]


def probe_input(variant):
    p = {"find_every": "1", "metric_drvts": "interpolant", "verbose": "false",
         "diagnostics": "true", "mass_tol_0": "1.0e-5", "flow_iterations_0": "400",
         "polish_iterations_0": "100", "start_time_0": "0.0", "stop_time_0": "1.0e6"}
    p.update(VARIANTS[variant])
    txt = "<fastflow>\n" + "".join(f"{k} = {v}\n" for k, v in p.items())
    txt += "\n<output2>\nfile_type = log\n"
    return txt


def last_row(path, cols=None):
    if not os.path.exists(path):
        return None
    row = None
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        row = line
    if row is None:
        return None
    if cols is None:                      # status file: 15 numbers, then "# reason in words"
        q = row.split("#")[0].split()
        return dict(cycle=int(float(q[0])), time=float(q[1]), found=int(float(q[2])),
                    reason=int(float(q[3])), flow_iterations=int(float(q[4])), area=float(q[5]),
                    area_mass=float(q[6]), meanradius=float(q[7]), minradius=float(q[8]),
                    words=row.split("#")[-1].strip())
    return dict(zip(cols, map(float, row.split())))


def one(rst, variant, outdir, exe, threads):
    h = rst_open(rst, strict=True)
    run = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(rst))))
    base = os.path.basename(rst).split(".")[0]
    d = os.path.join(outdir, f"{run}_{os.path.basename(rst)[:-4]}_{variant}")
    os.makedirs(d, exist_ok=True)
    pin = os.path.join(d, "probe.athinput")
    with open(pin, "w") as f:
        f.write(probe_input(variant))
    cmd = [exe, "-r", rst, "-i", pin, "-d", d, f"time/nlim={h['ncycle'] + 1}",
           f"time/tlim={h['time'] + 10.0}"]
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_PROC_BIND="false",
               OPENBLAS_NUM_THREADS="1")
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        log.write("# cmd: " + " ".join(cmd) + "\n")
        log.flush()
        rc = subprocess.run(cmd, cwd=d, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    rec = dict(dump=f"{run}/{os.path.basename(rst)}", run=run, rst=rst, time_dump=h["time"],
               ncycle=h["ncycle"], dt=h["dt"], variant=variant, exit=rc, wall_s=time.time() - t0,
               exe=exe)
    st = last_row(os.path.join(d, f"{base}.horizon_status_0.txt"))
    sm = last_row(os.path.join(d, f"{base}.horizon_summary_0.txt"), SUMCOLS)
    rec["status"] = st
    rec["summary"] = sm
    rec["found"] = bool(st and st["found"] == 1)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rst", nargs="+")
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    ap.add_argument("--tag", required=True)
    ap.add_argument("--variants", nargs="+", default=["A16", "A32"])
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--exe", default=EXE)
    a = ap.parse_args()
    outdir = os.path.join(a.out, a.tag)
    os.makedirs(outdir, exist_ok=True)
    jpath = os.path.join(outdir, "probes.json")
    allrec = json.load(open(jpath)) if os.path.exists(jpath) else []
    todo = [(r, v) for r in a.rst for v in a.variants]
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = {ex.submit(one, r, v, outdir, a.exe, a.threads): (r, v) for r, v in todo}
        for f in cf.as_completed(futs):
            x = f.result()
            allrec = [y for y in allrec if (y["dump"], y["variant"]) != (x["dump"], x["variant"])] + [x]
            with open(jpath, "w") as fo:
                json.dump(allrec, fo, indent=1)
            st = x["status"] or {}
            print(f"{x['dump']} t={x['time_dump']:.3f} {x['variant']} found={x['found']} "
                  f"reason={st.get('reason')} area_mass={st.get('area_mass', float('nan')):.9f} "
                  f"r={st.get('meanradius', float('nan')):.5f} exit={x['exit']} wall={x['wall_s']:.0f}s",
                  flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
