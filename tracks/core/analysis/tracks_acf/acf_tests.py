#!/usr/bin/env python3
"""Processor tests of the package tracks-acf (JOURNAL-tracks-acf.md, predictions of entry 2).

Groups (each a set of short AthenaK runs on one core, at most --workers at a time):
  S   problems/tests/deposit_cap_spread.athinput (static flat metric, two refinement
      levels, clouds capped at the root level): cic, tsc, pcs with deposit_cap_spread =
      uniform and shape; shape again with MeshBlocks of 8 cells; with --exe-omp the pcs
      case on the threaded build.  Conservation identity, sums per lattice cell against
      uniform, one MeshBlock division against the other.
  U   the same deck with a regular lattice of particles: the deposit is uniform.
  R   the deck with deposit_adaptive = true, pcs, shape: straight to t = 4 against a run
      continued from the restart file of t = 2.
  K   four refinement levels (16^3 leaf cells per lattice cell), 2000 particles in the
      finest region: wall time per deposit, uniform against shape, cic and pcs.
  A   Track A's periodic member at t = 0 (deck analysis/b52/peak_leak_A.athinput, its P0
      data): the deposited density on the x line, cic, tsc, pcs, uniform against shape.
  W   start-up warning of the horizon finder (problems/tests/finder_polish.athinput).
  B   problems/tests/adm_mass_puncture.athinput: mesh and stencil, angular points with
      the centre off the puncture, a restart that appends.
  C   Track C's table cluster (b = 0.1, Z = 0.56, 10^6 particles) at t = 0: M_psi against
      the table mass, M_adm, the particle column.

Usage: acf_tests.py OUT --exe ATHENA [--exe-omp ATHENA_OMP] [--groups S,U,...]
                    [--workers 6] [--analyse-only]
"""
import argparse
import concurrent.futures as cf
import glob
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle as fs          # noqa: E402
from nrpic.athena_bin import read_bin     # noqa: E402

DCS = os.path.join(ROOT, "problems/tests/deposit_cap_spread.athinput")
ADM = os.path.join(ROOT, "problems/tests/adm_mass_puncture.athinput")
FPO = os.path.join(ROOT, "problems/tests/finder_polish.athinput")
ADECK = os.path.join(ROOT, "tracks/core/analysis/b52/peak_leak_A.athinput")
A_ID = "/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3/fields.bin"
A_NRP = ("/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3/"
         "particles_track.nrp")
C_DECK = ("track/C-sidm", "tracks/C-sidm/longruns/inputs/"
          "G3A_tmb01_Z0p5600_N1e6_s1_kin.athinput")


# ---------------------------------------------------------------- decks and runs
def deck_set(text, block, key, value):
    """sets key = value in <block>: replaces the line if there, else adds it after the
    block header; adds the block at the end if it is missing"""
    lines = text.split("\n")
    hdr = "<%s>" % block
    out, inb, done, seen = [], False, False, False
    for ln in lines:
        s = ln.split("#")[0].strip()
        if s.startswith("<"):
            if inb and not done:
                out.append("%s = %s" % (key, value))
                done = True
            inb = (s == hdr)
            seen = seen or inb
            out.append(ln)
            continue
        if inb and not done and re.match(r"^%s\s*=" % re.escape(key), s):
            out.append("%s = %s" % (key, value))
            done = True
            continue
        out.append(ln)
    if inb and not done:
        out.append("%s = %s" % (key, value))
        done = True
    if not seen:
        out += [hdr, "%s = %s" % (key, value)]
    return "\n".join(out)


def deck_drop_block(text, block):
    out, skip = [], False
    for ln in text.split("\n"):
        s = ln.split("#")[0].strip()
        if s.startswith("<"):
            skip = (s == "<%s>" % block)
        if not skip:
            out.append(ln)
    return "\n".join(out)


def make_deck(path, base_text, sets=(), drop=()):
    t = base_text
    for b in drop:
        t = deck_drop_block(t, b)
    for (bk, v) in sets:
        b, k = bk.split("/")
        t = deck_set(t, b, k, v)
    with open(path, "w") as fp:
        fp.write(t + "\n")
    return path


def run(d, exe, args, threads=1):
    os.makedirs(d, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_PROC_BIND="false")
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as fp:
        rc = subprocess.call([exe] + args + ["-d", d], stdout=fp, stderr=subprocess.STDOUT,
                             cwd=d, env=env)
    return {"dir": d, "rc": rc, "wall_s": round(time.time() - t0, 2),
            "cmd": [exe] + args}


def run_all(jobs, workers):
    """jobs: list of (name, callable); returns {name: result}"""
    res = {}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn): name for name, fn in jobs}
        for f in cf.as_completed(futs):
            res[futs[f]] = f.result()
            print(futs[f], res[futs[f]].get("rc"), res[futs[f]].get("wall_s"), flush=True)
    return res


def write_nrp(path, d):
    with open(path, "wb") as f:
        f.write(b"NRPIC001")
        f.write(struct.pack("<q", len(d)))
        np.ascontiguousarray(d, dtype="<f8").tofile(f)
        np.zeros(len(d), dtype="<i4").tofile(f)


def read_nrp(path):
    with open(path, "rb") as f:
        assert f.read(8) == b"NRPIC001"
        n = struct.unpack("<q", f.read(8))[0]
        return np.fromfile(f, dtype="<f8", count=7*n).reshape(n, 7)


def nrpic_hst(d):
    for p in sorted(glob.glob(os.path.join(d, "*.hst"))):
        with open(p) as fp:
            if fp.readline().startswith("# NRPIC history"):
                return p, np.atleast_2d(np.loadtxt(p, comments="#"))
    # a continued run appends to a file it does not head again
    for p in sorted(glob.glob(os.path.join(d, "*.nrpic.hst"))):
        return p, np.atleast_2d(np.loadtxt(p, comments="#"))
    raise RuntimeError("no NRPIC history in " + d)


def leaf_cells(path, var="tmunu_E"):
    """every leaf cell of a bin file of a refined mesh: sort key (level, k, j, i global),
    cell centres, cell size, value"""
    b = read_bin(path, assemble=False)
    iv = b["variables"].index(var)
    par = b["params"]["mesh"]
    lo = np.array([float(par["x1min"]), float(par["x2min"]), float(par["x3min"])])
    keys, xs, hs, vs = [], [], [], []
    for blk in b["blocks"]:
        dat = np.asarray(blk["data"][iv], dtype=float)
        n3, n2, n1 = dat.shape
        x1a, x1b, x2a, x2b, x3a, x3b = blk["bounds"]
        h = np.array([(x1b - x1a)/n1, (x2b - x2a)/n2, (x3b - x3a)/n3])
        x = x1a + (np.arange(n1) + 0.5)*h[0]
        y = x2a + (np.arange(n2) + 0.5)*h[1]
        z = x3a + (np.arange(n3) + 0.5)*h[2]
        Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
        gi = np.rint((X - lo[0])/h[0] - 0.5).astype(np.int64)
        gj = np.rint((Y - lo[1])/h[1] - 0.5).astype(np.int64)
        gk = np.rint((Z - lo[2])/h[2] - 0.5).astype(np.int64)
        lev = int(blk["level"])
        keys.append((((lev << 14) + gk << 14) + gj << 14) + gi)
        xs.append(np.stack([X, Y, Z], axis=-1).reshape(-1, 3))
        hs.append(np.full(dat.size, h[0]))
        vs.append(dat.ravel())
    key = np.concatenate([k.ravel() for k in keys])
    o = np.argsort(key)
    return (key[o], np.concatenate(xs)[o], np.concatenate(hs)[o], np.concatenate(vs)[o],
            lo, b)


# ---------------------------------------------------------------- group S, U, R, K
def blob(path, n, sigma, usig, mass, seed, clip=None):
    rng = np.random.default_rng(seed)
    d = np.empty((n, 7))
    x = rng.normal(0.0, sigma, (4*n, 3))
    if clip is not None:
        x = x[np.all(np.abs(x) < clip, axis=1)]
    d[:, 0:3] = x[:n]
    d[:, 3:6] = rng.normal(0.0, usig, (n, 3))
    d[:, 6] = mass
    write_nrp(path, d)


def group_s(a, out):
    base = open(DCS).read()
    ic = os.path.join(out, "blob.nrp")
    blob(ic, 40000, 1.5, 0.3, 1.0e-4, 5)
    jobs = []
    for shp in ("cic", "tsc", "pcs"):
        for spread in ("uniform", "shape"):
            for mb in ((16, 8) if spread == "shape" else (16,)):
                name = "S_%s_%s_mb%d" % (shp, spread, mb)
                d = os.path.join(out, name)
                os.makedirs(d, exist_ok=True)
                deck = make_deck(os.path.join(d, "deck.athinput"), base, [
                    ("particles/deposit_shape", shp),
                    ("particles/deposit_cap_spread", spread),
                    ("particles/particle_file", ic), ("time/nlim", "2"),
                    ("meshblock/nx1", mb), ("meshblock/nx2", mb), ("meshblock/nx3", mb)],
                    drop=("output1",))
                jobs.append((name, lambda d=d, deck=deck: run(d, a.exe, ["-i", deck])))
    if a.exe_omp:
        name = "S_pcs_shape_mb16_omp4"
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        deck = make_deck(os.path.join(d, "deck.athinput"), base, [
            ("particles/particle_file", ic), ("time/nlim", "2")], drop=("output1",))
        jobs.append((name, lambda d=d, deck=deck: run(d, a.exe_omp, ["-i", deck],
                                                      threads=4)))
    return jobs


def analyse_s(out):
    res = {}
    cells = {}
    for d in sorted(glob.glob(os.path.join(out, "S_*"))):
        name = os.path.basename(d)
        _, h = nrpic_hst(d)
        r = {"identity_max": float(np.max(np.abs(h[:, 8]/h[:, 4] - 1.0))),
             "rows": int(len(h))}
        f = sorted(glob.glob(os.path.join(d, "bin", "*.bin")))
        key, x, hh, v, lo, _ = leaf_cells(f[0])
        cells[name] = (key, x, hh, v, lo)
        r["E_min"] = float(v.min())
        r["n_leaf"] = int(len(v))
        res[name] = r
    h_root = 0.5
    for shp in ("cic", "tsc", "pcs"):
        u = cells.get("S_%s_uniform_mb16" % shp)
        s = cells.get("S_%s_shape_mb16" % shp)
        s8 = cells.get("S_%s_shape_mb8" % shp)
        if u is None or s is None:
            continue

        def lat(c):
            key, x, hh, v, lo = c
            idx = np.floor((x - lo)/h_root + 1e-9).astype(np.int64)
            flat = (idx[:, 2]*64 + idx[:, 1])*64 + idx[:, 0]
            return np.bincount(flat, weights=v*hh**3, minlength=64**3)
        lu, ls = lat(u), lat(s)
        res["S_%s_shape_mb16" % shp]["lattice_sum_vs_uniform_max_rel"] = float(
            np.max(np.abs(ls - lu))/lu.max())
        res["S_%s_shape_mb16" % shp]["leaf_differs_from_uniform_max_rel"] = float(
            np.max(np.abs(s[3] - u[3]))/u[3].max())
        if s8 is not None:
            assert np.array_equal(s[0], s8[0])
            res["S_%s_shape_mb8" % shp]["vs_mb16_max_rel"] = float(
                np.max(np.abs(s[3] - s8[3]))/s[3].max())
            res["S_%s_shape_mb8" % shp]["vs_mb16_identical_cells"] = int(
                np.sum(s[3] == s8[3]))
    o = cells.get("S_pcs_shape_mb16_omp4")
    s = cells.get("S_pcs_shape_mb16")
    if o is not None and s is not None:
        res["S_pcs_shape_mb16_omp4"]["vs_serial_max_rel"] = float(
            np.max(np.abs(s[3] - o[3]))/s[3].max())
    return res


def group_u(a, out):
    base = open(DCS).read()
    ic = os.path.join(out, "lattice.nrp")
    g = (np.arange(80) + 0.5)*0.25 - 10.0
    Z, Y, X = np.meshgrid(g, g, g, indexing="ij")
    d = np.zeros((X.size, 7))
    d[:, 0], d[:, 1], d[:, 2] = X.ravel(), Y.ravel(), Z.ravel()
    d[:, 6] = 1.0e-6
    write_nrp(ic, d)
    jobs = []
    for shp, spread in (("cic", "shape"), ("tsc", "shape"), ("pcs", "shape"),
                        ("pcs", "uniform")):
        name = "U_%s_%s" % (shp, spread)
        dd = os.path.join(out, name)
        os.makedirs(dd, exist_ok=True)
        deck = make_deck(os.path.join(dd, "deck.athinput"), base, [
            ("particles/deposit_shape", shp), ("particles/deposit_cap_spread", spread),
            ("particles/particle_file", ic), ("time/nlim", "0")], drop=("output1",))
        jobs.append((name, lambda dd=dd, deck=deck: run(dd, a.exe, ["-i", deck])))
    return jobs


def analyse_u(out):
    res = {}
    for d in sorted(glob.glob(os.path.join(out, "U_*"))):
        f = sorted(glob.glob(os.path.join(d, "bin", "*.bin")))
        key, x, hh, v, lo, _ = leaf_cells(f[0])
        m = np.all(np.abs(x) < 6.0, axis=1)
        res[os.path.basename(d)] = {
            "rel_spread_inside_6": float((v[m].max() - v[m].min())/v[m].mean()),
            "mean": float(v[m].mean()), "expected": 1.0e-6/0.25**3,
            "n_cells": int(m.sum()), "levels": sorted(set(np.round(hh[m], 6).tolist()))}
    return res


def group_r(a, out):
    base = open(DCS).read()
    ic = os.path.join(out, "blob.nrp")
    if not os.path.exists(ic):
        blob(ic, 40000, 1.5, 0.3, 1.0e-4, 5)

    def pair():
        A, B = os.path.join(out, "R_A"), os.path.join(out, "R_B")
        os.makedirs(A, exist_ok=True)
        deck = make_deck(os.path.join(A, "deck.athinput"), base, [
            ("particles/deposit_adaptive", "true"), ("particles/deposit_max_level", "31"),
            ("particles/particle_file", ic), ("time/tlim", "4.0"),
            ("output1/dt", "2.0")], drop=("output2",))
        ra = run(A, a.exe, ["-i", deck])
        rst = sorted(glob.glob(os.path.join(A, "rst", "*.rst")))
        rb = run(B, a.exe, ["-r", rst[1]])
        return {"rc": (ra["rc"], rb["rc"]), "wall_s": ra["wall_s"] + rb["wall_s"],
                "rst": rst[1], "A": ra, "B": rb}
    return [("R", pair)]


def analyse_r(out):
    pa, ha = nrpic_hst(os.path.join(out, "R_A"))
    pb, hb = nrpic_hst(os.path.join(out, "R_B"))
    la = [ln for ln in open(pa) if not ln.startswith("#")]
    lb = [ln for ln in open(pb) if not ln.startswith("#")]
    t0 = hb[0, 0]
    tail = [ln for ln in la if float(ln.split()[0]) >= t0 - 1e-12]
    n = min(len(tail), len(lb))
    same = sum(1 for i in range(n) if tail[i] == lb[i])
    sa = ha[ha[:, 0] >= t0 - 1e-12][:n]
    sb = hb[:n]
    den = np.maximum(np.abs(sa), 1e-300)
    return {"t_restart": float(t0), "rows_compared": int(n), "rows_identical_text": same,
            "rows_A_tail": len(tail), "rows_B": len(lb),
            "max_rel_diff": float(np.max(np.abs(sa - sb)/den)),
            "identity_max_A": float(np.max(np.abs(ha[:, 8]/ha[:, 4] - 1.0))),
            "prt_has_NRPDEP01": any(b"NRPDEP01" in open(p, "rb").read()
                                    for p in glob.glob(os.path.join(out, "R_A", "rst",
                                                                    "*.prt"))[:1])}


def group_k(a, out):
    base = open(DCS).read()
    for lev, w in ((3, 1.9), (4, 0.9)):
        for k in ("x1", "x2", "x3"):
            base = deck_set(base, "refined_region%d" % lev, k + "max", w)
            base = deck_set(base, "refined_region%d" % lev, k + "min", -w)
        base = deck_set(base, "refined_region%d" % lev, "level", lev)
    ic = os.path.join(out, "core2000.nrp")
    blob(ic, 2000, 0.3, 0.01, 1.0e-4, 11, clip=0.8)
    jobs = []
    for shp, spread in (("cic", "nodep"), ("cic", "uniform"), ("cic", "shape"),
                        ("tsc", "uniform"), ("tsc", "shape"),
                        ("pcs", "uniform"), ("pcs", "shape")):
        name = "K_%s_%s" % (shp, spread)
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        sets = [("particles/deposit_shape", shp), ("particles/particle_file", ic),
                ("time/nlim", "4"), ("particles/deposit_cap_spread",
                                     "uniform" if spread == "nodep" else spread)]
        if spread == "nodep":
            sets.append(("particles/deposit", "false"))
        deck = make_deck(os.path.join(d, "deck.athinput"), base, sets,
                         drop=("output1", "output2"))
        jobs.append((name, lambda d=d, deck=deck: run(d, a.exe, ["-i", deck])))
    return jobs


def analyse_k(out, runs):
    res = {}
    t0 = runs.get("K_cic_nodep", {}).get("wall_s")
    for name, r in sorted(runs.items()):
        if not name.startswith("K_"):
            continue
        e = {"wall_s": r["wall_s"], "rc": r["rc"]}
        if t0 is not None and name != "K_cic_nodep":
            # one deposit at start-up and one per cycle (4 cycles), 2000 particles
            e["s_per_deposit"] = (r["wall_s"] - t0)/5.0
            e["us_per_particle_deposit"] = 1e6*(r["wall_s"] - t0)/(5.0*2000)
            try:
                _, h = nrpic_hst(r["dir"])
                e["identity_max"] = float(np.max(np.abs(h[:, 8]/h[:, 4] - 1.0)))
            except Exception as exc:           # noqa: BLE001
                e["identity_error"] = repr(exc)
        res[name] = e
    return res


# ---------------------------------------------------------------- group A
A_VARIANTS = {
    "A_cic_u": ["particles/nfilter=0", "particles/filter_compensate=false"],
    "A_cic_s": ["particles/nfilter=0", "particles/filter_compensate=false",
                "particles/deposit_cap_spread=shape"],
    "A_tsc_u": ["particles/nfilter=0", "particles/filter_compensate=false",
                "particles/deposit_shape=tsc"],
    "A_tsc_s": ["particles/nfilter=0", "particles/filter_compensate=false",
                "particles/deposit_shape=tsc", "particles/deposit_cap_spread=shape"],
    "A_pcs_u": ["particles/nfilter=0", "particles/filter_compensate=false",
                "particles/deposit_shape=pcs"],
    "A_pcs_s": ["particles/nfilter=0", "particles/filter_compensate=false",
                "particles/deposit_shape=pcs", "particles/deposit_cap_spread=shape"],
    "A_deck": [],
    "A_deck_pcs_s": ["particles/deposit_shape=pcs", "particles/deposit_cap_spread=shape"],
}


def group_a(a, out):
    base = open(ADECK).read()
    deck = make_deck(os.path.join(out, "A_deck.athinput"), base, [
        ("output2/data_format", "%23.16e"), ("output4/data_format", "%23.16e"),
        ("particles/deposit_cap_spread", "uniform")], drop=("output7",))
    common = ["problem/id_file=" + A_ID, "particles/particle_file=" + A_NRP, "time/nlim=0",
              "fastflow/start_time_0=1000.0", "particles/traj_ntrack=0"]
    jobs = []
    for name, extra in A_VARIANTS.items():
        d = os.path.join(out, name)
        jobs.append((name, lambda d=d, extra=extra: run(d, a.exe, ["-i", deck] + common
                                                        + extra)))
    return jobs


def read_tab(path, col):
    names = None
    with open(path) as fp:
        for line in fp:
            if line.startswith("# gid"):
                names = line[1:].split()
                break
    data = np.loadtxt(path, comments="#")
    return data[:, names.index("x1v")], data[:, names.index(col)]


def analyse_a(out):
    res, lines = {}, {}
    hroot = 20.0/64.0
    for name in A_VARIANTS:
        d = os.path.join(out, name, "tab")
        try:
            x, e = read_tab(os.path.join(d, "peak.tmunu_E.00000.tab"), "tmunu_E")
            _, chi = read_tab(os.path.join(d, "peak.z4c.00000.tab"), "z4c_chi")
        except Exception as exc:               # noqa: BLE001
            res[name] = {"error": repr(exc)}
            continue
        rho = e*chi**(-1.5)
        lines[name] = (x, e, rho)
        r = {"E_peak": float(e[np.argmin(np.abs(x))])}
        jm = {}
        for xf in (-0.625, -0.3125, 0.3125, 0.625):
            il = np.where(x < xf)[0][-1]
            ir = np.where(x > xf)[0][0]
            jm["%.4f" % xf] = float(abs(rho[ir] - rho[il])/(0.5*(rho[ir] + rho[il])))
        r["jump_rho_c_at_root_faces"] = jm
        r["jump_0.3125_mean"] = 0.5*(jm["-0.3125"] + jm["0.3125"])
        r["jump_0.6250_mean"] = 0.5*(jm["-0.6250"] + jm["0.6250"])
        m = np.abs(x) < 1.25
        dr = np.abs(np.diff(rho[m]))/(0.5*(rho[m][1:] + rho[m][:-1]))
        r["max_jump_between_leaf_points_inside_1.25"] = float(dr.max())
        r["median_jump_between_leaf_points_inside_1.25"] = float(np.median(dr))
        idx = np.floor((x + 10.0)/hroot + 1e-9).astype(int)
        sp = []
        for c in np.unique(idx[np.abs(x) < 2.5]):
            mm = (np.abs(x) < 2.5) & (idx == c)
            if mm.sum() >= 2:
                sp.append(float((rho[mm].max() - rho[mm].min())/rho[mm].mean()))
        r["max_rel_spread_inside_root_cells"] = max(sp)
        try:
            _, h = nrpic_hst(os.path.join(out, name))
            r["identity"] = float(abs(h[0, 8]/h[0, 4] - 1.0))
            r["int_E"] = float(h[0, 8])
        except Exception as exc:               # noqa: BLE001
            r["identity_error"] = repr(exc)
        res[name] = r
    for name in ("A_cic_s", "A_tsc_s", "A_pcs_s"):
        u = name[:-1] + "u"
        if name in lines and u in lines:
            res[name]["max_rel_dev_from_uniform_inside_1.25"] = float(np.max(np.abs(
                lines[name][2]/lines[u][2] - 1.0)[np.abs(lines[u][0]) < 1.25]))
    return res, lines


# ---------------------------------------------------------------- group W
def group_w(a, out):
    """the puncture deck of group B with a <fastflow> block (the finder's default times
    never search): the constructor of the finder is all that is tested"""
    base = open(ADM).read()
    base = deck_set(base, "fastflow", "num_horizons", "1")
    decks = {
        "W_a": make_deck(os.path.join(out, "W_a.athinput"), base),
        "W_b": make_deck(os.path.join(out, "W_b.athinput"), base,
                         [("fastflow/ntheta", "17"), ("fastflow/lmax", "16")]),
        "W_c": make_deck(os.path.join(out, "W_c.athinput"), base,
                         [("fastflow/ntheta", "17")]),
        "W_d": make_deck(os.path.join(out, "W_d.athinput"), base,
                         [("fastflow/num_horizons", "2")]),
    }

    def seq():
        r = {}
        for n in ("W_a", "W_b", "W_c", "W_d"):
            r[n] = run(os.path.join(out, n), a.exe, ["-i", decks[n], "time/nlim=4"])
        ra = sorted(glob.glob(os.path.join(out, "W_a", "rst", "*.rst")))
        rb = sorted(glob.glob(os.path.join(out, "W_b", "rst", "*.rst")))
        if ra:
            r["W_e"] = run(os.path.join(out, "W_e"), a.exe, ["-r", ra[-1], "time/nlim=6"])
            r["W_g"] = run(os.path.join(out, "W_g"), a.exe,
                           ["-r", ra[-1], "time/nlim=6", "fastflow/ntheta=17",
                            "fastflow/lmax=16"])
        if rb:
            r["W_f"] = run(os.path.join(out, "W_f"), a.exe, ["-r", rb[-1], "time/nlim=6"])
        return {"rc": {k: v["rc"] for k, v in r.items()},
                "wall_s": sum(v["wall_s"] for v in r.values())}
    return [("W", seq)]


def analyse_w(out):
    res = {}
    bad = ("Error", "norm", "defect", "L1", "Potential", "Acceleration")
    for d in sorted(glob.glob(os.path.join(out, "W_?"))):
        log = os.path.join(d, "athena.log")
        if not os.path.exists(log):
            continue
        lns = [ln for ln in open(log, errors="replace") if "WARNING fastflow" in ln]
        res[os.path.basename(d)] = {
            "warning_lines": len(lns),
            "holds_a_log_key": any(k in ln for ln in lns for k in bad),
            "text": lns[0].strip() if lns else ""}
    return res


# ---------------------------------------------------------------- group B, C
def adm_file(d):
    f = glob.glob(os.path.join(d, "*.adm_mass.txt"))
    return np.atleast_2d(np.loadtxt(f[0], comments="#")), f[0]


def ref_offset(center, r, n=96):
    """(M_adm, M_psi) of psi = 1 + 1/(2|x|) on the sphere of radius r about `center`,
    by Gauss-Legendre quadrature of the analytic integrand"""
    ct, w = np.polynomial.legendre.leggauss(n)
    ph = (np.arange(2*n) + 0.5)*np.pi/n
    CT, PH = np.meshgrid(ct, ph, indexing="ij")
    ST = np.sqrt(1 - CT**2)
    nx, ny, nz = ST*np.cos(PH), ST*np.sin(PH), CT
    X, Y, Z = center[0] + r*nx, center[1] + r*ny, center[2] + r*nz
    R = np.sqrt(X*X + Y*Y + Z*Z)
    psi = 1 + 0.5/R
    dn = -0.5*(X*nx + Y*ny + Z*nz)/R**3          # n . grad psi
    W = w[:, None]*np.pi/n
    return (float(r*r/(16*np.pi)*np.sum(W*(-8*psi**3*dn))),
            float(-r*r/(2*np.pi)*np.sum(W*dn)))


def group_b(a, out):
    base = open(ADM).read()
    jobs = []
    for nx, mb in ((24, 24), (48, 24), (96, 48)):
        for ns in (4, 8):
            name = "B_n%d_s%d" % (nx, ns)
            d = os.path.join(out, name)
            os.makedirs(d, exist_ok=True)
            deck = make_deck(os.path.join(d, "deck.athinput"), base, [
                ("mesh/nx1", nx), ("mesh/nx2", nx), ("mesh/nx3", nx),
                ("meshblock/nx1", mb), ("meshblock/nx2", mb), ("meshblock/nx3", mb),
                ("z4c/adm_mass_nstencil", ns), ("time/nlim", "0")], drop=("output2",))
            jobs.append((name, lambda d=d, deck=deck: run(d, a.exe, ["-i", deck])))
    for nt in (4, 6, 8, 12, 16, 24):
        name = "B_off_nt%02d" % nt
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        deck = make_deck(os.path.join(d, "deck.athinput"), base, [
            ("mesh/nx1", 96), ("mesh/nx2", 96), ("mesh/nx3", 96),
            ("meshblock/nx1", 48), ("meshblock/nx2", 48), ("meshblock/nx3", 48),
            ("z4c/adm_mass_ntheta", nt), ("z4c/adm_mass_center_x1", "3.0"),
            ("z4c/adm_mass_center_x2", "2.0"), ("z4c/adm_mass_center_x3", "1.0"),
            ("time/nlim", "0")], drop=("output2",))
        jobs.append((name, lambda d=d, deck=deck: run(d, a.exe, ["-i", deck])))

    def pair():
        A, B = os.path.join(out, "B_rst_A"), os.path.join(out, "B_rst_B")
        os.makedirs(A, exist_ok=True)
        os.makedirs(B, exist_ok=True)
        deck = make_deck(os.path.join(A, "deck.athinput"), base, [("time/nlim", "8")])
        ra = run(A, a.exe, ["-i", deck])
        rst = sorted(glob.glob(os.path.join(A, "rst", "*.rst")))
        # the continued run finds the file of the earlier segment, with records beyond
        # its starting cycle (as after a kill): they are removed and written again
        shutil.copy(os.path.join(A, "adm.adm_mass.txt"), os.path.join(B, "adm.adm_mass.txt"))
        pick = [r for r in rst if r.endswith("00001.rst")] or rst[:1]
        rb = run(B, a.exe, ["-r", pick[0]])
        return {"rc": (ra["rc"], rb["rc"]), "wall_s": ra["wall_s"] + rb["wall_s"],
                "rst": pick[0]}
    jobs.append(("B_rst", pair))
    # two rounding realisations of the straight run: the step changed by one part in
    # 1e12 either way (decisions 0063 item 2, 0068); the card check is judged against them
    for tag, cfl in (("B_cflp", "0.25000000000025"), ("B_cflm", "0.24999999999975")):
        d = os.path.join(out, tag)
        os.makedirs(d, exist_ok=True)
        deck = make_deck(os.path.join(d, "deck.athinput"), base, [
            ("time/nlim", "8"), ("time/cfl_number", cfl)], drop=("output2",))
        jobs.append((tag, lambda d=d, deck=deck: run(d, a.exe, ["-i", deck])))

    def pair_periodic():
        A, B = os.path.join(out, "B_rstp_A"), os.path.join(out, "B_rstp_B")
        os.makedirs(A, exist_ok=True)
        os.makedirs(B, exist_ok=True)
        sets = [("time/nlim", "8")]
        for k in ("ix1_bc", "ox1_bc", "ix2_bc", "ox2_bc", "ix3_bc", "ox3_bc"):
            sets.append(("mesh/" + k, "periodic"))
        deck = make_deck(os.path.join(A, "deck.athinput"), base, sets)
        ra = run(A, a.exe, ["-i", deck])
        rst = sorted(glob.glob(os.path.join(A, "rst", "*.rst")))
        shutil.copy(os.path.join(A, "adm.adm_mass.txt"), os.path.join(B, "adm.adm_mass.txt"))
        pick = [r for r in rst if r.endswith("00001.rst")] or rst[:1]
        rb = run(B, a.exe, ["-r", pick[0]])
        return {"rc": (ra["rc"], rb["rc"]), "wall_s": ra["wall_s"] + rb["wall_s"],
                "rst": pick[0]}
    jobs.append(("B_rstp", pair_periodic))
    return jobs


def analyse_b(out):
    res = {}
    radii = (10.0, 20.0, 40.0)
    for d in sorted(glob.glob(os.path.join(out, "B_n*_s*"))):
        m, _ = adm_file(d)
        e = {}
        for g, r in enumerate(radii):
            e["r%d" % r] = {"M_adm": m[0, 2 + 3*g], "M_psi": m[0, 3 + 3*g],
                            "err_adm": m[0, 2 + 3*g] - (1 + 0.5/r)**3,
                            "err_psi": m[0, 3 + 3*g] - 1.0}
        res[os.path.basename(d)] = e
    for d in sorted(glob.glob(os.path.join(out, "B_off_nt*"))):
        m, _ = adm_file(d)
        e = {}
        for g, r in enumerate(radii):
            ra, rp = ref_offset((3.0, 2.0, 1.0), r)
            e["r%d" % r] = {"M_adm": m[0, 2 + 3*g], "M_psi": m[0, 3 + 3*g],
                            "ref_adm": ra, "ref_psi": rp,
                            "err_adm": m[0, 2 + 3*g] - ra, "err_psi": m[0, 3 + 3*g] - rp}
        res[os.path.basename(d)] = e
    for tag in ("B_rst", "B_rstp"):
      A, B = os.path.join(out, tag + "_A"), os.path.join(out, tag + "_B")
      if os.path.exists(os.path.join(B, "adm.adm_mass.txt")):
          ta = open(os.path.join(A, "adm.adm_mass.txt")).read()
          tb = open(os.path.join(B, "adm.adm_mass.txt")).read()
          ma, mb = adm_file(A)[0], adm_file(B)[0]
          n = min(len(ma), len(mb))
          res[tag] = {"bytes_equal": ta == tb, "records_A": int(len(ma)),
                          "records_B": int(len(mb)),
                          "cycles_B": [int(c) for c in mb[:, 0]],
                          "header_lines_B": sum(1 for ln in tb.split("\n")
                                                if ln.startswith("#")),
                          "max_rel_diff": float(np.max(np.abs(ma[:n, 1:] - mb[:n, 1:])
                                                       / np.maximum(np.abs(ma[:n, 1:]),
                                                                    1e-300)))}
    A = os.path.join(out, "B_rst_A")
    for tag in ("B_cflp", "B_cflm"):
        d = os.path.join(out, tag)
        if os.path.isdir(d) and os.path.isdir(A):
            ma, mb = adm_file(A)[0], adm_file(d)[0]
            cols = [2, 3, 5, 6, 8, 9]
            res[tag] = {"max_rel_diff_last_record": float(np.max(np.abs(
                ma[-1, cols] - mb[-1, cols])/np.abs(ma[-1, cols]))),
                "dt_rel": float(mb[-1, 1]/ma[-1, 1] - 1.0)}
    return res


def group_c(a, out):
    txt = subprocess.check_output(["git", "-C", ROOT, "show",
                                   "origin/%s:%s" % C_DECK]).decode()
    d = os.path.join(out, "C_t0")
    os.makedirs(d, exist_ok=True)
    blocks = [m for m in re.findall(r"^<(output\d+)>", txt, flags=re.M)]
    rst = []
    for b in blocks:
        seg = txt.split("<%s>" % b)[1].split("<")[0]
        if re.search(r"file_type\s*=\s*rst", seg):
            rst.append(b)
    deck = make_deck(os.path.join(d, "deck.athinput"), txt, [
        ("z4c/adm_mass_nrad", "5"), ("z4c/adm_mass_radius_4", "10.0"),
        ("z4c/adm_mass_radius_0", "25.0"),
        ("z4c/adm_mass_radius_1", "50.0"), ("z4c/adm_mass_radius_2", "100.0"),
        ("z4c/adm_mass_radius_3", "200.0"), ("z4c/adm_mass_ntheta", "24"),
        ("time/nlim", "0")], drop=tuple(rst))
    return [("C_t0", lambda: run(d, a.exe, ["-i", deck]))]


def analyse_c(out):
    d = os.path.join(out, "C_t0")
    m, _ = adm_file(d)
    deck = open(os.path.join(d, "deck.athinput")).read()
    tab = re.search(r"^comp0_file\s*=\s*(\S+)", deck, flags=re.M).group(1)
    nrp = re.search(r"^particle_file\s*=\s*(\S+)", deck, flags=re.M).group(1)
    meta = json.load(open(tab[:-4] + ".json"))
    p = read_nrp(nrp)
    rr = np.sqrt(np.sum(p[:, 0:3]**2, axis=1))
    res = {"table_json_keys": {k: v for k, v in meta.items()
                               if isinstance(v, (int, float))},
           "rest_mass_particles": float(p[:, 6].sum()), "r_max_particles": float(rr.max())}
    log = open(os.path.join(d, "athena.log"), errors="replace").read()
    res["log_mass_lines"] = [ln.strip() for ln in log.split("\n")
                             if re.search(r"M_?ADM|ADM mass|adm_mass|M_adm", ln)][:6]
    for g, r in enumerate((25.0, 50.0, 100.0, 200.0, 10.0)):
        if 2 + 3*g >= m.shape[1]:
            continue
        res["r%d" % r] = {"M_adm": m[0, 2 + 3*g], "M_psi": m[0, 3 + 3*g],
                          "m_out": m[0, 4 + 3*g],
                          "m_out_from_file": float(p[rr > r, 6].sum()),
                          "M_adm_over_psi_cubed": m[0, 2 + 3*g]
                          / (1 + m[0, 3 + 3*g]/(2*r))**3}
    return res


# ---------------------------------------------------------------- figures
def figures(out, res, a_lines):
    fs.use_style()
    import matplotlib.pyplot as plt
    col = {"cic": fs.PAL["blue"], "tsc": fs.PAL["yellow"], "pcs": fs.PAL["red"]}
    if a_lines:
        fig, ax = plt.subplots(2, 3, figsize=(fs.FULL_WIDTH, 5.0), sharex=True)
        for c_, shp in enumerate(("cic", "tsc", "pcs")):
            for nm, cc, lab in (("A_%s_u" % shp, fs.PAL["blue"], "uniform (core-v0.12)"),
                                ("A_%s_s" % shp, fs.PAL["red"], "shape")):
                if nm not in a_lines:
                    continue
                x, e, rho = a_lines[nm]
                m = np.abs(x) < 1.25
                ax[0, c_].plot(x[m], rho[m], color=cc, lw=0.9, label=lab)
                if nm.endswith("s") and ("A_%s_u" % shp) in a_lines:
                    ax[1, c_].plot(x[m], rho[m]/a_lines["A_%s_u" % shp][2][m] - 1.0,
                                   color=cc, lw=0.9)
            for k in range(-4, 5):
                ax[0, c_].axvline(k*0.3125, color="0.6", lw=0.4, ls=":")
                ax[1, c_].axvline(k*0.3125, color="0.6", lw=0.4, ls=":")
            ax[0, c_].set_title("%s, no filter" % shp.upper(), fontsize=9)
            ax[1, c_].set_xlabel("x")
        ax[0, 0].set_ylabel(r"$\rho_c = E\,\chi^{-3/2}$ at t = 0")
        ax[1, 0].set_ylabel("shape over uniform, minus 1")
        ax[0, 0].legend(fontsize=6, loc="lower center")
        fig.subplots_adjust(left=0.09, right=0.99, bottom=0.09, top=0.94, wspace=0.28,
                            hspace=0.1)
        fs.save(fig, os.path.join(out, "fig_acf_trackA"))
        fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.0))
        for nm, cc, lab in (("A_deck", fs.PAL["blue"], "deck (cic, 2 passes, compensation)"),
                            ("A_deck_pcs_s", fs.PAL["red"], "deck with pcs and shape")):
            if nm in a_lines:
                x, e, rho = a_lines[nm]
                m = np.abs(x) < 1.25
                ax[0].plot(x[m], e[m], color=cc, lw=1.0, label=lab)
                ax[1].plot(x[m][1:], np.abs(np.diff(e[m]))/e[m][1:], color=cc, lw=0.8)
        for k in range(-4, 5):
            ax[0].axvline(k*0.3125, color="0.6", lw=0.4, ls=":")
            ax[1].axvline(k*0.3125, color="0.6", lw=0.4, ls=":")
        ax[0].set_xlabel("x")
        ax[1].set_xlabel("x")
        ax[0].set_ylabel("E at t = 0")
        ax[1].set_ylabel("relative step between leaf points")
        ax[1].set_yscale("log")
        ax[0].legend(fontsize=6, loc="lower center")
        fig.subplots_adjust(left=0.09, right=0.99, bottom=0.15, top=0.96, wspace=0.25)
        fs.save(fig, os.path.join(out, "fig_acf_trackA_deck"))
    if "S" in res or "K" in res or "U" in res:
        fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 3.0))
        s = res.get("S", {})
        names = [n for n in sorted(s)]
        ax[0].bar(range(len(names)), [max(s[n]["identity_max"], 1e-17) for n in names],
                  color=[col[n.split("_")[1]] for n in names])
        ax[0].set_yscale("log")
        ax[0].axhline(1e-12, color="k", ls="--", lw=1.0)
        ax[0].set_xticks(range(len(names)))
        ax[0].set_xticklabels([n[2:] for n in names], rotation=90, fontsize=5)
        ax[0].set_ylabel(r"$|\int E\sqrt{\gamma}\,dV / \sum mW - 1|$")
        k = res.get("K", {})
        kn = [n for n in sorted(k) if "us_per_particle_deposit" in k[n]]
        ax[1].bar(range(len(kn)), [k[n]["us_per_particle_deposit"] for n in kn],
                  color=[col[n.split("_")[1]] for n in kn])
        ax[1].set_xticks(range(len(kn)))
        ax[1].set_xticklabels([n[2:] for n in kn], rotation=90, fontsize=6)
        ax[1].set_ylabel(r"wall time per particle and deposit ($\mu$s)")
        ax[1].set_yscale("log")
        u = res.get("U", {})
        un = sorted(u)
        ax[2].bar(range(len(un)), [max(u[n]["rel_spread_inside_6"], 1e-17) for n in un],
                  color=[col[n.split("_")[1]] for n in un])
        ax[2].set_yscale("log")
        ax[2].axhline(1e-12, color="k", ls="--", lw=1.0)
        ax[2].set_xticks(range(len(un)))
        ax[2].set_xticklabels([n[2:] for n in un], rotation=90, fontsize=6)
        ax[2].set_ylabel("(max - min)/mean of E, regular lattice")
        fig.subplots_adjust(left=0.09, right=0.99, bottom=0.36, top=0.96, wspace=0.42)
        fs.save(fig, os.path.join(out, "fig_acf_deposit"))
    b = res.get("B")
    if b:
        fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 3.0))
        for ns, ls in ((4, "--"), (8, "-")):
            for q, cc in (("err_adm", fs.PAL["red"]), ("err_psi", fs.PAL["blue"])):
                for r, mk in ((10, "o"), (40, "s")):
                    hh, ee = [], []
                    for nx in (24, 48, 96):
                        e = b.get("B_n%d_s%d" % (nx, ns))
                        if e:
                            hh.append(96.0/nx)
                            ee.append(abs(e["r%d" % r][q]) + 1e-17)
                    ax[0].plot(hh, ee, ls=ls, marker=mk, ms=3, color=cc, lw=1.0,
                               label="%s r=%d, %d points" % (q[4:], r, ns))
        ax[0].set_xscale("log")
        ax[0].set_yscale("log")
        ax[0].set_xlabel("cell size")
        ax[0].set_ylabel("|M - exact|, centred puncture")
        ax[0].legend(fontsize=4.5, ncol=1)
        for r, cc in ((10, fs.PAL["red"]), (20, fs.PAL["yellow"]), (40, fs.PAL["blue"])):
            nt, ea, ep = [], [], []
            for n in (4, 6, 8, 12, 16, 24):
                e = b.get("B_off_nt%02d" % n)
                if e:
                    nt.append(n)
                    ea.append(abs(e["r%d" % r]["err_adm"]) + 1e-17)
                    ep.append(abs(e["r%d" % r]["err_psi"]) + 1e-17)
            ax[1].plot(nt, ea, "-o", ms=3, color=cc, lw=1.0, label="M_adm, r = %d" % r)
            ax[1].plot(nt, ep, "--s", ms=3, color=cc, lw=1.0, label="M_psi, r = %d" % r)
        ax[1].set_yscale("log")
        ax[1].set_xlabel("points in theta")
        ax[1].set_ylabel("|M - reference|, centre off by (3, 2, 1)")
        ax[1].legend(fontsize=5)
        c = res.get("C")
        if c:
            rr = [25, 50, 100, 200]
            ax[2].plot(rr, [c["r%d" % r]["M_psi"] for r in rr], "-o", ms=3,
                       color=fs.PAL["blue"], label="M_psi")
            ax[2].plot(rr, [c["r%d" % r]["M_adm"] for r in rr], "-s", ms=3,
                       color=fs.PAL["red"], label="M_adm")
            ax[2].plot(rr, [c["r%d" % r]["M_adm_over_psi_cubed"] for r in rr], ":^",
                       ms=3, color=fs.PAL["yellow"], label="M_adm / psi^3")
            ax[2].set_xscale("log")
            ax[2].set_xlabel("r")
            ax[2].set_ylabel("Track C's table cluster, t = 0")
            ax[2].legend(fontsize=6)
        fig.subplots_adjust(left=0.09, right=0.99, bottom=0.16, top=0.96, wspace=0.4)
        fs.save(fig, os.path.join(out, "fig_acf_adm_mass"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--exe", required=True)
    p.add_argument("--exe-omp", default=None)
    p.add_argument("--groups", default="S,U,R,K,A,W,B,C")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--analyse-only", action="store_true")
    a = p.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    groups = a.groups.split(",")
    runs = {}
    rj = os.path.join(out, "runs.json")
    if os.path.exists(rj):
        runs = json.load(open(rj))
    if not a.analyse_only:
        jobs = []
        for g, fn in (("S", group_s), ("U", group_u), ("R", group_r), ("A", group_a),
                      ("W", group_w), ("B", group_b), ("C", group_c)):
            if g in groups:
                jobs += fn(a, out)
        runs.update(run_all(jobs, a.workers))
        if "K" in groups:                      # timing: one run at a time
            runs.update(run_all(group_k(a, out), 1))
        json.dump(runs, open(rj, "w"), indent=1, default=str)
    res, a_lines = {"exe": a.exe, "exe_omp": a.exe_omp}, None
    for g, fn in (("S", analyse_s), ("U", analyse_u), ("R", analyse_r), ("W", analyse_w),
                  ("B", analyse_b), ("C", analyse_c)):
        if g in groups:
            try:
                res[g] = fn(out)
            except Exception as exc:           # noqa: BLE001
                res[g + "_error"] = repr(exc)
    if "K" in groups:
        res["K"] = analyse_k(out, runs)
    if "A" in groups:
        res["A"], a_lines = analyse_a(out)
    res["exit_codes"] = {k: v.get("rc") for k, v in runs.items()}
    name = "summary.json" if set(groups) >= set("SURKAWBC") else \
        "summary_%s.json" % "".join(groups)
    json.dump(res, open(os.path.join(out, name), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))
    figures(out, res, a_lines)


if __name__ == "__main__":
    main()
