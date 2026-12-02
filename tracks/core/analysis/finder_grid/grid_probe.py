#!/usr/bin/env python3
"""Angular grid of the horizon finder against a known mass (decision 0057 item 3; Track C's
outbox 20261129T090511Z). Restart dumps of a settled vacuum puncture (Track D's V-1L, mass
1, cells M/8, ntheta 16 and lmax 8 in its deck) are continued for one cycle with the finder
grid (ntheta, lmax) of each case, two horizons searched once at the end of that cycle:
  h0  centred on the puncture (origin)
  h1  centre displaced by --offset M along x (a surface the finder must represent off its
      own centre, as a horizon away from the finder's centre in a track run)
both with mass_tol 1e-5, 100 polishing iterations, 400 flow iterations, from r = 1 M.
Writes DIR/grid.json and DIR/fig_finder_grid.{pdf,png}; prints one line per dump, grid
and horizon.
    grid_probe.py --exe ATHENA --out DIR [--threads 2] [--jobs 3] [--offset 0.25] RST [RST ...]
"""
import argparse
import concurrent.futures as cf
import glob
import json
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
COLS = ["iter", "time", "mass", "Sx", "Sy", "Sz", "S", "area", "hrms", "hmean",
        "meanradius", "minradius"]
GRIDS = [(5, 4), (9, 8), (13, 12), (17, 16)]


def rst_header(path):
    """time, dt and cycle of a restart file (as in restart_finder/finder_probe.py)."""
    with open(path, "rb") as f:
        b = f.read(1 << 20)
    i = b.find(b"<par_end>")
    o = i + len(b"<par_end>\n") + 4 + 4 + 72 + 76 + 76
    t, dt = struct.unpack_from("<dd", b, o)
    (nc,) = struct.unpack_from("<i", b, o + 16)
    return dict(time=t, dt=dt, ncycle=nc)


def probe_input(ntheta, lmax, offset):
    p = {"find_every": "1", "num_horizons": "2", "verbose": "false", "diagnostics": "true",
         "ntheta": str(ntheta), "lmax": str(lmax)}
    for n, cx in ((0, 0.0), (1, offset)):
        p.update({"mass_tol_%d" % n: "1.0e-5", "polish_iterations_%d" % n: "100",
                  "flow_iterations_%d" % n: "400", "initial_radius_%d" % n: "1.0",
                  "start_time_%d" % n: "0.0", "stop_time_%d" % n: "1.0e6",
                  "center_x_%d" % n: repr(cx), "center_y_%d" % n: "0.0",
                  "center_z_%d" % n: "0.0", "use_puncture_%d" % n: "-1",
                  "flow_alpha_beta_const_%d" % n: "1.0", "hmean_tol_%d" % n: "100.0"})
    txt = "<fastflow>\n" + "".join("%s = %s\n" % kv for kv in p.items())
    return txt + "\n<output2>\nfile_type = log\n"


def one(rst, grid, out, exe, threads, offset):
    h = rst_header(rst)
    d = os.path.join(out, "%s_t%d_l%d" % (os.path.basename(rst)[:-4], grid[0], grid[1]))
    os.makedirs(d, exist_ok=True)
    pin = os.path.join(d, "probe.athinput")
    with open(pin, "w") as f:
        f.write(probe_input(grid[0], grid[1], offset))
    cmd = [exe, "-r", rst, "-i", pin, "-d", d, "time/nlim=%d" % (h["ncycle"] + 1),
           "time/tlim=%.6f" % (h["time"] + 10.0)]
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_PROC_BIND="false",
               OPENBLAS_NUM_THREADS="1")
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        log.write("# cmd: " + " ".join(cmd) + "\n")
        log.flush()
        rc = subprocess.run(cmd, cwd=d, env=env, stdout=log,
                            stderr=subprocess.STDOUT).returncode
    wall = time.time() - t0
    recs = []
    for n in (0, 1):
        rec = dict(dump=os.path.basename(rst), time_dump=h["time"], ntheta=grid[0],
                   lmax=grid[1], horizon=n, offset=(0.0 if n == 0 else offset), exit=rc,
                   wall_s=wall, found=False)
        rows = [ln.split() for f in glob.glob(os.path.join(d, "*.horizon_summary_%d.txt" % n))
                for ln in open(f) if ln.strip() and not ln.startswith("#")]
        if rows:
            rec.update(dict(zip(COLS, map(float, rows[-1]))))
            rec["found"] = (rec["mass"] == rec["mass"])
        st = [ln.split("#")[0].split()
              for f in glob.glob(os.path.join(d, "*.horizon_status_%d.txt" % n))
              for ln in open(f) if ln.strip() and not ln.startswith("#")]
        if st:
            rec["status"] = st[-1]
            rec["found"] = rec["found"] and (int(float(st[-1][2])) == 1)
        recs.append(rec)
    return recs


def figure(out, recs):
    import numpy as np
    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.6))
    dumps = sorted({r["dump"] for r in recs})
    cols = fs.series_colors(max(2, len(dumps)))
    for c, dump in zip(cols, dumps):
        for n, ls, mk in ((0, "-", "o"), (1, "--", "s")):
            rr = sorted([r for r in recs if r["dump"] == dump and r["horizon"] == n
                         and r["found"]], key=lambda r: r["lmax"])
            if not rr:
                continue
            l = np.array([r["lmax"] for r in rr]); m = np.array([r["mass"] for r in rr])
            lab = "%s, %s" % (dump, "centred" if n == 0 else "offset %.2f M" % rr[0]["offset"])
            axs[0].plot(l, m, ls=ls, marker=mk, color=c, ms=4, label=lab)
            axs[1].semilogy(l[:-1], np.maximum(abs(m[:-1] - m[-1]), 1e-12), ls=ls,
                            marker=mk, color=c, ms=4, label=lab)
    axs[0].axhline(1.0, color="0.5", lw=0.8, ls=":")
    axs[0].set_xlabel("lmax (ntheta = lmax + 1)"); axs[0].set_ylabel("area mass / M")
    axs[0].ticklabel_format(axis="y", useOffset=False)
    axs[1].set_xlabel("lmax (ntheta = lmax + 1)")
    axs[1].set_ylabel("|mass - mass at lmax 16|")
    axs[0].legend(fontsize=6.5); axs[1].legend(fontsize=6.5)
    fig.tight_layout()
    return fs.save(fig, os.path.join(out, "fig_finder_grid"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rst", nargs="+")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--offset", type=float, default=0.25)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs = [(r, g) for r in a.rst for g in GRIDS]
    recs = []
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        for rr in ex.map(lambda j: one(j[0], j[1], a.out, a.exe, a.threads, a.offset), jobs):
            recs.extend(rr)
    with open(os.path.join(a.out, "grid.json"), "w") as f:
        json.dump(recs, f, indent=1)
    for r in recs:
        print("%s ntheta %2d lmax %2d h%d found %s mass %s meanradius %s wall %.0f s" % (
            r["dump"], r["ntheta"], r["lmax"], r["horizon"], r["found"], r.get("mass"),
            r.get("meanradius"), r["wall_s"]))
    figure(a.out, recs)


if __name__ == "__main__":
    main()
