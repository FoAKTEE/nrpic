"""Byte tests of the multi-field branch (tracks/core/JOURNAL-multi-field.md): T0 and the
lean dump.

  python3 mf_bytes.py <outdir> --base ATHENA --new ATHENA [--old ATHENA] [--cores N]

1. regress: the 75 items of analysis/release/regress_v04.py, --base against --new.
2. decks: every deck of problems/scalar/ that the base executable knows, 8 cycles, base
   against new: every output file but the log.
3. n0: sr_stochastic with `nfields = 1` in the deck against the deck as it is (new).
4. lean: a full dump against a dump with `dump_vars` (single field with tensor sources;
   two fields): every column of the lean dump holds the bytes of the full dump's column.
5. builds (with --old, the executable the multi-field tests ran with): two multi-field
   cases, old against new: every output file.
6. window: (1 + tanh x)/2 against 1/(1 + exp(-2x)) at the window arguments of the shells
   of the release decks, compiled with the compiler of the build (g++ -O2).
"""
import concurrent.futures
import filecmp
import json
import os
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
PROB = os.path.join(REPO, "problems", "scalar")

from nrpic import scalar_field as sf      # noqa: E402

RELEASE_DECKS = ["flrw_dust_field", "flrw_slowroll", "kg_wave", "kg_wave_smr", "noise_ms",
                 "noise_power", "plane", "sr_stochastic", "sr_stochastic_gauge",
                 "sr_stochastic_l2", "sr_stochastic_tensor", "usr_stochastic",
                 "usr_stochastic_tensor"]


def deck_args(deck):
    """absolute paths for the files a deck names relatively"""
    args = []
    for line in open(deck):
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        key, val = [x.strip() for x in line.split("#")[0].split("=", 1)]
        if key in ("noise_mode_file", "noise_tensor_mode_file", "table_file") \
                and val not in ("none", "") and not os.path.isabs(val):
            args.append(f"scalar_field/{key}={PROB}/{val}")
    return args


def run(exe, rundir, deck, args):
    os.makedirs(rundir, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        p = subprocess.run([exe, "-i", deck] + args + ["-d", rundir], cwd=rundir,
                           stdout=log, stderr=subprocess.STDOUT, env=env)
    return p.returncode


def compare(d1, d2):
    """files of two run directories (all levels) but the logs and the decks: (number
    compared, list of those that differ or exist in one only)"""
    def listing(d):
        out = []
        for root, _, files in os.walk(d):
            for f in files:
                if f == "athena.log" or f.endswith(".athinput"):
                    continue
                out.append(os.path.relpath(os.path.join(root, f), d))
        return sorted(out)
    l1, l2 = listing(d1), listing(d2)
    bad = sorted(set(l1) ^ set(l2))
    for f in sorted(set(l1) & set(l2)):
        if not filecmp.cmp(os.path.join(d1, f), os.path.join(d2, f), shallow=False):
            bad.append(f)
    return len(set(l1) | set(l2)), bad


def with_line(deck, out, line, block="scalar_field"):
    """copy of a deck with one more line in a block"""
    lines = open(deck).read().split("\n")
    i = lines.index(f"<{block}>")      # the block line itself, not a mention in a comment
    lines.insert(i + 1, line)
    open(out, "w").write("\n".join(lines))
    return out


def columns(fname):
    """names and raw bytes of every variable of a one-MeshBlock NRSFDMP2 dump"""
    with open(fname, "rb") as fp:
        assert fp.read(8) == b"NRSFDMP2"
        nmb, nx1, nx2, nx3, nvar, _, _ = struct.unpack("<7q", fp.read(56))
        fp.read(8)
        names = [fp.read(16).rstrip(b"\0").decode() for _ in range(nvar)]
        assert nmb == 1
        fp.read(32 + 48)
        size = 8*nx1*nx2*nx3
        return {n: fp.read(size) for n in names}, os.path.getsize(fname)


def main():
    out = sys.argv[1]
    argv = sys.argv[2:]

    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default
    base, new, old = opt("--base"), opt("--new"), opt("--old")
    cores = int(opt("--cores", "5"))
    os.makedirs(out, exist_ok=True)
    res = {}

    # 2. decks, 3. n0, 4. lean, 5. builds: all runs first, on `cores` cores
    jobs = []
    cyc = ["time/nlim=8"]
    for d in RELEASE_DECKS:
        deck = os.path.join(PROB, d + ".athinput")
        for tag, exe in (("base", base), ("new", new)):
            jobs.append((exe, os.path.join(out, "decks", d, tag), deck, deck_args(deck) + cyc))
    sr = os.path.join(PROB, "sr_stochastic.athinput")
    os.makedirs(os.path.join(out, "n0"), exist_ok=True)
    n0 = with_line(sr, os.path.join(out, "n0", "sr_nfields1.athinput"), "nfields = 1")
    jobs.append((new, os.path.join(out, "n0", "run"), n0, deck_args(sr) + cyc))
    # lean dumps: single field with tensor sources, and two fields
    srt = os.path.join(PROB, "sr_stochastic_tensor.athinput")
    sp = os.path.join(PROB, "mf_spectator.athinput")
    lean1 = "phi, Pi, chi, K, Axx, noise0, Thxy, Hmag, Mz"
    lean2 = "phi2 Pi2 phi K noise1"
    full = ["scalar_field/dump_noise=true", "scalar_field/dump_magnitudes=true",
            "scalar_field/dump_metric=true", "time/nlim=4", "scalar_field/dump_dt=0.09"]
    os.makedirs(os.path.join(out, "lean"), exist_ok=True)
    srt_t = with_line(srt, os.path.join(out, "lean", "srt_full.athinput"),
                      "dump_tensor = true") if "dump_tensor" not in open(srt).read() else srt
    d1 = with_line(srt_t, os.path.join(out, "lean", "srt_lean.athinput"),
                   "dump_vars = " + lean1)
    d2 = with_line(sp, os.path.join(out, "lean", "sp_lean.athinput"), "dump_vars = " + lean2)
    tfull = full + (["scalar_field/dump_tensor=true"] if srt_t == srt else [])
    jobs.append((new, os.path.join(out, "lean", "srt_full"), srt_t, deck_args(srt) + tfull))
    jobs.append((new, os.path.join(out, "lean", "srt_lean"), d1, deck_args(srt) + tfull))
    jobs.append((new, os.path.join(out, "lean", "sp_full"), sp, deck_args(sp) + full))
    jobs.append((new, os.path.join(out, "lean", "sp_lean"), d2, deck_args(sp) + full))
    if old:
        for name in ("mf_desitter", "mf_double_quadratic"):
            deck = os.path.join(PROB, name + ".athinput")
            for tag, exe in (("old", old), ("new", new)):
                jobs.append((exe, os.path.join(out, "builds", name, tag), deck,
                             deck_args(deck) + ["time/nlim=12", "scalar_field/dump_dt=0.25"]))
    with concurrent.futures.ThreadPoolExecutor(max_workers=cores) as pool:
        status = list(pool.map(lambda j: run(*j), jobs))
    res["exit_status_nonzero"] = [j[1] for j, s in zip(jobs, status) if s != 0]

    res["decks"] = {}
    for d in RELEASE_DECKS:
        n, bad = compare(os.path.join(out, "decks", d, "base"),
                         os.path.join(out, "decks", d, "new"))
        res["decks"][d] = dict(files=n, different=bad)
    n, bad = compare(os.path.join(out, "n0", "run"),
                     os.path.join(out, "decks", "sr_stochastic", "new"))
    res["n0"] = dict(files=n, different=bad)

    res["lean"] = {}
    for tag, base_name in (("srt", "sr"), ("sp", "mfsp")):
        ff = sorted(f for f in os.listdir(os.path.join(out, "lean", tag + "_full"))
                    if f.endswith(".dump"))
        rec = dict(dumps=len(ff), columns_equal=True, names=None, sizes=None)
        for f in ff:
            cf_, sf_ = columns(os.path.join(out, "lean", tag + "_full", f))
            cl, sl = columns(os.path.join(out, "lean", tag + "_lean", f))
            rec["names"] = list(cl)
            rec["full_names"] = list(cf_)
            rec["sizes"] = [sf_, sl]
            rec["columns_equal"] &= all(cl[n] == cf_[n] for n in cl)
        d = sf.read_dump(os.path.join(out, "lean", tag + "_lean", ff[-1]))
        rec["python_reads"] = sorted(d["fields"]) == sorted(rec["names"])
        res["lean"][tag] = rec

    if old:
        res["builds"] = {}
        for name in ("mf_desitter", "mf_double_quadratic"):
            n, bad = compare(os.path.join(out, "builds", name, "old"),
                             os.path.join(out, "builds", name, "new"))
            res["builds"][name] = dict(files=n, different=bad)

    # 6. window
    src = os.path.join(out, "window.cpp")
    open(src, "w").write(r'''
#include <cmath>
#include <cstdio>
#include <cstring>
#include <cstdint>
int main() {
  int ndiff = 0, n = 0; double worst = 0.0;
  for (int n2 = 1; n2 <= 1024; ++n2) {
    for (int it = 0; it <= 40; ++it) {
      const double a = std::exp(0.25*it);
      const double x = 5.0*std::log(a/std::sqrt(static_cast<double>(n2)));
      const double w1 = 0.5*(1.0 + std::tanh(x));
      const double w2 = 1.0/(1.0 + std::exp(-2.0*x));
      std::uint64_t b1, b2; std::memcpy(&b1, &w1, 8); std::memcpy(&b2, &w2, 8);
      ++n; if (b1 != b2) { ++ndiff; }
      if (w2 > 0.0 && std::fabs(w1/w2 - 1.0) > worst) { worst = std::fabs(w1/w2 - 1.0); }
    }
  }
  int nslice = 0, dslice = 0;   // the slice at t = 0 (a = 1) of the shells up to 64
  for (int n2 = 1; n2 <= 64; ++n2) {
    const double x = 5.0*std::log(1.0/std::sqrt(static_cast<double>(n2)));
    const double w1 = 0.5*(1.0 + std::tanh(x));
    const double w2 = 1.0/(1.0 + std::exp(-2.0*x));
    ++nslice; if (w1 != w2) { ++dslice; }
  }
  std::printf("%d %d %.3e %d %d\n", n, ndiff, worst, nslice, dslice);
  return 0;
}
''')
    exe = os.path.join(out, "window")
    subprocess.run(["g++", "-O2", "-o", exe, src], check=True)
    tok = subprocess.run([exe], capture_output=True, text=True, check=True).stdout.split()
    res["window"] = dict(evaluations=int(tok[0]), bits_differ=int(tok[1]),
                         worst_relative=float(tok[2]), slice_shells=int(tok[3]),
                         slice_shells_differ=int(tok[4]))

    # 1. regress (last: it takes the cores for itself)
    reg = os.path.join(out, "regress")
    p = subprocess.run([sys.executable, os.path.join(REPO, "tracks", "core", "analysis",
                                                     "release", "regress_v04.py"),
                        "--base", base, "--new", new, "--out", reg, "--cores", str(cores)],
                       capture_output=True, text=True)
    res["regress_exit"] = p.returncode
    res["regress_tail"] = p.stdout.strip().splitlines()[-6:]
    sj = os.path.join(reg, "summary.json")
    if os.path.exists(sj):
        s = json.load(open(sj))
        res["regress_verdict"] = s.get("verdict")
    with open(os.path.join(out, "results_bytes.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))

    # figure: number of files compared and of those that differ, per item
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle
    figstyle.use_style()
    labels = list(res["decks"]) + ["n0 (nfields = 1)"] + \
        (["build: " + k for k in res["builds"]] if old else [])
    tot = [res["decks"][d]["files"] for d in res["decks"]] + [res["n0"]["files"]] + \
        ([res["builds"][k]["files"] for k in res["builds"]] if old else [])
    dif = [len(res["decks"][d]["different"]) for d in res["decks"]] + \
        [len(res["n0"]["different"])] + \
        ([len(res["builds"][k]["different"]) for k in res["builds"]] if old else [])
    fig, ax = plt.subplots(figsize=(6.0, 4.2), constrained_layout=True)
    y = np.arange(len(labels))
    ax.barh(y, tot, color="0.75", label="output files compared")
    ax.barh(y, dif, color="C3", label="files that differ")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=6)
    ax.set_xlabel("files")
    ax.legend(fontsize=7)
    fig.savefig(os.path.join(out, "fig_t0_bytes.png"), dpi=150)


if __name__ == "__main__":
    main()
