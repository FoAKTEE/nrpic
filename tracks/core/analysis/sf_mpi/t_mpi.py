#!/usr/bin/env python3
"""Tests of the scalar field and its stochastic sources on several MPI ranks (source item
sf-mpi; predictions P0 to P7 in tracks/core/JOURNAL-sf-mpi.md, entry 1).

    t_mpi.py OUT --serial EXE --mpi EXE [--groups bytes,restart,pair,draws,sectors,stops,timing]
                 [--cores 6] [--cells 32,64]

Every case is one AthenaK run of a deck of problems/scalar with keys changed (the deck is
written into the case directory).  Names: <deck><cells>L<level>_<tag>, tag s1l the serial
build with the reductions of core-v0.13 (legacy), m1l the MPI build on one rank, legacy,
m1o the MPI build on one rank with box_sums = ordered, m<N> the MPI build on N ranks.
All cases of a comparison share the division into MeshBlocks.  A run on more ranks than
the session may use cores (--cores) is pinned to that many cores (not a timing).
Output: OUT/summary.json (per group: checks with true or false, numbers), figures by
fig_mpi.py from that file and the dumps.

Launcher (batch 77, decision 0089 item 2): a run on N >= 2 ranks starts through
scripts/mpi_run.sh (ATHENA_EXE = the --mpi build, NP = N, CPUS = 1, GPUS_PER_RANK = 0),
which writes mpirun where the program exists and srun where it does not (Cray MPICH, NCSA
Delta).  With mpirun the line is that of release core-v0.14, "mpirun --bind-to none -np N
--oversubscribe <exe> -i <deck> -d <case>" (MPIRUN_EXTRA, default --oversubscribe); the
program is --mpirun, else $MPIRUN, else Open MPI of anta (MPIRUN_ANTA) if it exists, else
mpirun on PATH; none of them: srun (SRUN_EXTRA, default --overcommit, so that a
job of fewer tasks than N still starts N [TO VERIFY ON DELTA]).  MPI_LAUNCH chooses by hand.
One rank (the MPI build without a launcher) and the serial builds run as before.  Logs of a
case on N ranks: athena.log -> athena.<stamp>.log (header, athena's output, footer with the
exit status; scripts/_athena_job.sh) and launch.log (the launcher's own lines); neither is
an output that a comparison reads.
"""
import argparse
import concurrent.futures as cf
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DECKS = os.path.join(REPO, "problems", "scalar")
MPI_RUN = os.path.join(REPO, "scripts", "mpi_run.sh")
MPIRUN_ANTA = "/home/emost/codes/openmpi/bin/mpirun"     # Open MPI of anta, off the harness PATH
# files a launcher writes into a case directory beside athena's outputs (never compared)
LAUNCH_FILES = re.compile(r"^(launch\.log|athena\.\d{8}-\d{6}\.(log|gpumem\.csv|exe)|slurm-\d+\.out)$")


def find_mpirun(given=None):
    """the mpirun program, or None (then scripts/mpi_run.sh starts the ranks with srun).
    Order: --mpirun, $MPIRUN, Open MPI of anta (the MPI the release's builds link and the
    release's line named), mpirun on PATH.  Open MPI of anta comes before PATH because the
    harness PATH of anta holds /usr/bin/mpirun, the system's Open MPI 4.1.2 (run
    core-20261205-161212-0c45891 started its ranks with it: same bytes, other program)."""
    for c in (given, os.environ.get("MPIRUN"), MPIRUN_ANTA, shutil.which("mpirun")):
        if c and (shutil.which(c) or (os.path.isfile(c) and os.access(c, os.X_OK))):
            return shutil.which(c) or c
    return None


# ---------------------------------------------------------------- decks
def set_key(text, block, key, value):
    """deck text with <block> key = value (replaced if the block has it, else added)"""
    lines = text.split("\n")
    b0 = None
    for n, ln in enumerate(lines):
        if ln.strip() == "<%s>" % block:
            b0 = n
            break
    if b0 is None:
        return text.rstrip("\n") + "\n\n<%s>\n%s = %s\n" % (block, key, value)
    n = b0 + 1
    while n < len(lines) and not lines[n].lstrip().startswith("<"):
        s = lines[n].split("#")[0]
        if "=" in s and s.split("=")[0].strip() == key:
            lines[n] = "%s = %s" % (key, value)
            return "\n".join(lines)
        n += 1
    lines.insert(b0 + 1, "%s = %s" % (key, value))
    return "\n".join(lines)


def make_deck(deck, keys):
    text = open(os.path.join(DECKS, deck + ".athinput")).read()
    # files named in the deck: absolute paths
    for ln in text.split("\n"):
        s = ln.split("#")[0]
        if "=" in s and s.split("=")[0].strip().endswith("_file"):
            k, v = s.split("=")[0].strip(), s.split("=", 1)[1].strip()
            if not os.path.isabs(v):
                text = set_key(text, "scalar_field", k, os.path.join(DECKS, v))
    for (block, key), value in keys.items():
        text = set_key(text, block, key, value)
    return text


def mesh_keys(cells, block):
    k = {}
    for d in "123":
        k[("mesh", "nx" + d)] = cells
        k[("meshblock", "nx" + d)] = block
    return k


# ---------------------------------------------------------------- runs
class Runner:
    def __init__(self, out, serial, mpi, cores, nofma=None, mpirun=None):
        self.out, self.serial, self.mpi, self.cores = out, serial, mpi, cores
        self.nofma = nofma
        self.mpirun = find_mpirun(mpirun)
        self.lock = threading.Condition()
        self.free = cores
        self.pin = None
        try:
            p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "omp_places.py"),
                                str(cores)], capture_output=True, text=True).stdout
            ids = [s.strip("{} \n").split(",")[0] for s in p.strip().split("},")]
            if len(ids) == cores and all(i.isdigit() for i in ids):
                self.pin = ",".join(ids)
        except Exception:
            self.pin = None
        self.done = {}

    def run(self, name, deck, keys, tag, restart=None, extra=()):
        """tag: s1 serial build, m<N> MPI build on N ranks; returns (status, seconds)"""
        d = os.path.join(self.out, name)
        if os.path.exists(os.path.join(d, "DONE")):
            return json.load(open(os.path.join(d, "DONE")))
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        if restart is None:
            src = os.path.join(d, "deck.athinput")
            open(src, "w").write(make_deck(deck, keys))
            args = ["-i", src, "-d", d]
        else:
            src = restart
            args = ["-r", restart, "-d", d]
        args += list(extra)
        nr = 1 if tag in ("s1", "n1") else int(tag[1:])
        env = dict(os.environ, OMP_NUM_THREADS="1")
        logname = "athena.log"
        if tag == "s1":
            cmd = [self.serial] + args
        elif tag == "n1":
            cmd = [self.nofma] + args
        elif nr == 1:
            cmd = [self.mpi] + args
        else:
            # several ranks: scripts/mpi_run.sh <case> <deck | rst> [extra] (same athena arguments:
            # -i|-r <src> -d <case> [extra]); it writes athena.log itself
            cmd = [MPI_RUN, d, src] + list(extra)
            env.pop("BATCH", None)
            env.update(ATHENA_EXE=self.mpi, NP=str(nr), CPUS="1", GPUS_PER_RANK="0",
                       MPIRUN_EXTRA=os.environ.get("MPIRUN_EXTRA", "--oversubscribe"),
                       SRUN_EXTRA=os.environ.get("SRUN_EXTRA", "--overcommit"))
            if self.mpirun:
                env["MPIRUN"] = self.mpirun
            logname = "launch.log"
            if nr > self.cores and self.pin:
                cmd = ["taskset", "-c", self.pin] + cmd
        need = min(nr, self.cores)
        with self.lock:
            while self.free < need:
                self.lock.wait()
            self.free -= need
        try:
            t0 = time.time()
            with open(os.path.join(d, logname), "w") as f:
                rc = subprocess.run(cmd, cwd=d, stdout=f, stderr=subprocess.STDOUT, env=env).returncode
            dt = time.time() - t0
        finally:
            with self.lock:
                self.free += need
                self.lock.notify_all()
        res = dict(status=rc, seconds=dt, cmd=" ".join(cmd), ranks=nr,
                   pinned=bool(nr > self.cores and self.pin))
        if logname == "launch.log":
            # the line that started the ranks, as scripts/_athena_job.sh wrote it into the log
            try:
                res["launch"] = next((ln[len("# cmd: "):].strip() for ln in
                                      open(os.path.join(d, "athena.log"), errors="replace")
                                      if ln.startswith("# cmd: ")), None)
            except OSError:
                res["launch"] = None
        json.dump(res, open(os.path.join(d, "DONE"), "w"))
        return res

    def many(self, jobs):
        """jobs: list of (name, deck, keys, tag[, restart, extra]); all at once within the cores"""
        with cf.ThreadPoolExecutor(max_workers=max(1, len(jobs))) as pool:
            futs = {j[0]: pool.submit(self.run, *j) for j in jobs}
            return {k: f.result() for k, f in futs.items()}


def outputs(d):
    out = {}
    for p in glob.glob(os.path.join(d, "**", "*"), recursive=True):
        rel = os.path.relpath(p, d)
        if os.path.isdir(p) or rel in ("athena.log", "DONE", "deck.athinput") or rel.startswith("rst") \
                or LAUNCH_FILES.match(rel):
            continue
        out[rel] = p
    return out


def same_files(d1, d2, only=None):
    """(list of differing or missing names, number compared)"""
    o1, o2 = outputs(d1), outputs(d2)
    names = sorted(set(o1) | set(o2))
    if only:
        names = [n for n in names if only(n)]
    bad = [n for n in names if n not in o1 or n not in o2
           or open(o1[n], "rb").read() != open(o2[n], "rb").read()]
    return bad, len(names)


def read_dump(path):
    """{name: array (nx3, nx2, nx1) of the whole mesh}, header"""
    with open(path, "rb") as f:
        magic = f.read(8).decode()
        nmb, nx1, nx2, nx3, nvar, cycle, nnoise = np.fromfile(f, "<i8", 7)
        t = np.fromfile(f, "<f8", 1)[0]
        if magic == "NRSFDMP2":
            names = [f.read(16).split(b"\0")[0].decode() for _ in range(nvar)]
        else:
            names = ["phi", "Pi", "chi", "K", "alpha", "H", "Mx", "My", "Mz", "E"] + \
                    ["noise%d" % n for n in range(nnoise)]
        blocks = []
        for _ in range(nmb):
            loc = np.fromfile(f, "<i8", 4)
            np.fromfile(f, "<f8", 6)
            dat = np.fromfile(f, "<f8", nvar*nx1*nx2*nx3).reshape(nvar, nx3, nx2, nx1)
            blocks.append((loc, dat))
    n1 = (max(b[0][1] for b in blocks) + 1)*nx1
    n2 = (max(b[0][2] for b in blocks) + 1)*nx2
    n3 = (max(b[0][3] for b in blocks) + 1)*nx3
    full = np.zeros((nvar, n3, n2, n1))
    for loc, dat in blocks:
        full[:, loc[3]*nx3:(loc[3]+1)*nx3, loc[2]*nx2:(loc[2]+1)*nx2, loc[1]*nx1:(loc[1]+1)*nx1] = dat
    return {nm: full[v] for v, nm in enumerate(names)}, dict(cycle=int(cycle), time=float(t), nmb=int(nmb))


def dump_diff(p1, p2):
    """per variable: max |difference|, and that over the rms of the variable about its mean
    (over its largest magnitude if it is uniform)"""
    a, _ = read_dump(p1)
    b, _ = read_dump(p2)
    out = {}
    for k in a:
        if k not in b or a[k].shape != b[k].shape:
            out[k] = None
            continue
        d = float(np.max(np.abs(a[k] - b[k])))
        sc = float(np.std(a[k]))
        if sc == 0.0:
            sc = float(np.max(np.abs(a[k]))) or 1.0
        out[k] = [d, d/sc]
    return out


def table(path):
    rows = []
    for ln in open(path, errors="replace"):
        if ln.strip() and not ln.startswith("#"):
            try:
                rows.append([float(v) for v in ln.split()])
            except ValueError:
                pass
    return np.array(rows)


def hist_diff(p1, p2):
    """largest relative difference per column (values both below 1e-300 count as equal)"""
    t1, t2 = table(p1), table(p2)
    if t1.shape != t2.shape:
        return dict(shape=[list(t1.shape), list(t2.shape)])
    den = np.maximum(np.abs(t1), np.abs(t2))
    r = np.where(den > 1e-300, np.abs(t2 - t1)/np.maximum(den, 1e-300), 0.0)
    return dict(max_rel=float(np.nanmax(r)), per_column=[float(v) for v in np.nanmax(r, axis=0)],
                rows=int(t1.shape[0]))


def is_dump(n):
    return n.endswith(".dump")


def stoch_keys(level, nlim=50):
    return {("time", "nlim"): nlim, ("time", "tlim"): 1000.0,
            ("scalar_field", "dump_dt"): -1.0, ("scalar_field", "dump_dcycle"): 25,
            ("scalar_field", "hist_dcycle"): 1, ("scalar_field", "con_dcycle"): 1,
            ("scalar_field", "noise_level"): level}


# ---------------------------------------------------------------- groups
def group_bytes(R, cells_list, res):
    """P0 (MPI build on one rank), P1 slice, P2 level 0, P3 level 1"""
    ck, num = {}, {}
    jobs, combos = [], []
    for deck in ("sr_stochastic", "usr_stochastic"):
        for cells in cells_list:
            for level in (0, 1):
                base = "%s%dL%d" % (deck.split("_")[0], cells, level)
                k = {**mesh_keys(cells, 16), **stoch_keys(level)}
                ko = dict(k)
                ko[("scalar_field", "box_sums")] = "ordered"
                jobs.append((base + "_s1l", deck, k, "s1"))
                if cells == 32:
                    jobs.append((base + "_m1l", deck, k, "m1"))
                jobs.append((base + "_m1o", deck, ko, "m1"))
                for nr in (2, 4, 8):
                    jobs.append((base + "_m%d" % nr, deck, k, "m%d" % nr))
                combos.append((base, cells, level))
    st = R.many(jobs)
    res["status"] = {k: [v["status"], round(v["seconds"], 1)] for k, v in st.items()}
    ck["all runs ended with status 0"] = all(v["status"] == 0 for v in st.values())
    for base, cells, level in combos:
        d = lambda t: os.path.join(R.out, base + "_" + t)   # noqa: E731
        n = {}
        if cells == 32:
            bad, nf = same_files(d("s1l"), d("m1l"))
            ck["%s: MPI build on one rank writes the %d files of the serial build (differ: %s)"
               % (base, nf, bad)] = not bad and nf > 0
        for nr in (2, 4, 8):
            bad, nf = same_files(d("m1o"), d("m%d" % nr))
            ck["%s: %d ranks write the %d files of one rank with box_sums = ordered (differ: %s)"
               % (base, nr, nf, bad)] = not bad and nf > 0
        # against the legacy one-rank run: slice, final dump, histories
        o = outputs(d("s1l"))
        dumps = sorted(k for k in o if is_dump(k))
        for nr in (4,):
            dd = {}
            for name in dumps:
                dd[name] = dump_diff(o[name], os.path.join(d("m%d" % nr), name))
            n["dump_diff_legacy_vs_%d_ranks" % nr] = dd
            field = ("phi", "Pi", "chi", "K", "gxx", "Axx")
            s0 = max((dd[dumps[0]].get(v) or [0, 0])[0] for v in field)
            sl = max((dd[dumps[-1]].get(v) or [0, 0])[1] for v in field)
            n["slice_max_abs_diff_fields"] = s0
            n["final_max_rel_diff_fields"] = sl
            if level == 0:
                ck["%s: slice fields on %d ranks identical to the legacy one-rank run" % (base, nr)] = (s0 == 0.0)
                ck["%s: fields after 50 steps on %d ranks identical to the legacy one-rank run "
                   "(level 0, lapse 1)" % (base, nr)] = (sl == 0.0)
            for h in (".sf.hst", ".sf.con.hst"):
                hn = [k for k in o if k.endswith(h)]
                if hn:
                    n["hist_legacy_vs_%d_ranks%s" % (nr, h)] = hist_diff(
                        o[hn[0]], os.path.join(d("m%d" % nr), hn[0]))
        num[base] = n
    res["checks"], res["numbers"] = ck, num


def group_restart(R, res):
    """P5: written on 2 ranks (and on 1), continued on 1, 2, 4, 8"""
    ck = {}
    deck, cells, level = "sr_stochastic", 32, 1
    k = {**mesh_keys(cells, 16), **stoch_keys(level)}
    k[("scalar_field", "box_sums")] = "ordered"
    k[("output1", "file_type")] = "rst"
    k[("output1", "dcycle")] = 25
    full = "rst_full_m2"
    st = R.many([(full, deck, k, "m2"), ("rst_full_m1", deck, k, "m1")])
    bad, nf = same_files(os.path.join(R.out, full), os.path.join(R.out, "rst_full_m1"))
    ck["uninterrupted: 2 ranks write the %d files of one rank (differ: %s)" % (nf, bad)] = not bad
    rsts = {}
    for w in ("m2", "m1"):
        c = sorted(glob.glob(os.path.join(R.out, "rst_full_" + w, "rst", "*.00001.rst")))
        rsts[w] = c[0] if c else None
    res["restart_files"] = rsts
    # the restart files themselves (mesh file and .sf): 2 ranks against 1
    if rsts["m2"] and rsts["m1"]:
        a, b = open(rsts["m2"] + ".sf", "rb").read(), open(rsts["m1"] + ".sf", "rb").read()
        ck["<rst>.sf written on 2 ranks has the bytes of the one written on 1 rank (%d bytes)" % len(a)] = (a == b)
    jobs = []
    for w, readers in (("m2", (1, 2, 4, 8)), ("m1", (4,))):
        if rsts[w]:
            for nr in readers:
                jobs.append(("rst_from_%s_on_m%d" % (w, nr), None, None, "m%d" % nr, rsts[w]))
    if rsts["m2"]:
        jobs.append(("rst_from_m2_on_s1", None, None, "s1", rsts["m2"]))
    st2 = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in dict(st, **st2).items()}
    ck["all runs ended with status 0"] = all(v["status"] == 0 for v in dict(st, **st2).values())
    fo = outputs(os.path.join(R.out, full))
    for name, *_ in jobs:
        d = os.path.join(R.out, name)
        o = outputs(d)
        bad = []
        for n_ in sorted(o):
            if n_ not in fo:
                bad.append(n_ + " (not in the uninterrupted run)")
            elif n_.endswith(".hst") or n_.endswith(".txt"):
                # the continued run appends to a fresh file: its rows are the last rows of the full one
                a = [ln for ln in open(o[n_]) if not ln.startswith("#")]
                b = [ln for ln in open(fo[n_]) if not ln.startswith("#")]
                if not a or a != b[len(b) - len(a):]:
                    bad.append(n_)
            elif open(o[n_], "rb").read() != open(fo[n_], "rb").read():
                bad.append(n_)
        ck["%s: %d files of the continued run equal those of the uninterrupted 2-rank run (differ: %s)"
           % (name, len(o), bad)] = not bad and len(o) > 0
    res["checks"] = ck


def group_pair(R, res):
    """P4: sign pair on 4 ranks against one rank"""
    ck, num = {}, {}
    deck, cells = "usr_stochastic", 32
    jobs = []
    for sgn, nm in ((1.0, "p"), (-1.0, "m")):
        for tag, o in (("m1", True), ("m4", False)):
            k = {**mesh_keys(cells, 16), **stoch_keys(0)}
            k[("scalar_field", "noise_mode_scale")] = sgn
            if o:
                k[("scalar_field", "box_sums")] = "ordered"
            jobs.append(("pair_%s_%s" % (nm, tag), deck, k, tag))
    st = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in st.items()}
    for nm in "pm":
        bad, nf = same_files(os.path.join(R.out, "pair_%s_m1" % nm), os.path.join(R.out, "pair_%s_m4" % nm))
        ck["member %s: 4 ranks write the %d files of one rank (differ: %s)" % (nm, nf, bad)] = not bad and nf > 0
    odd = {}
    for tag in ("m1", "m4"):
        dp = sorted(glob.glob(os.path.join(R.out, "pair_p_" + tag, "*.dump")))[-1]
        dm = sorted(glob.glob(os.path.join(R.out, "pair_m_" + tag, "*.dump")))[-1]
        a, _ = read_dump(dp)
        b, _ = read_dump(dm)
        odd[tag] = 0.5*(a["phi"] - b["phi"])
        num["odd_rms_" + tag] = float(np.std(odd[tag]))
        num["even_rms_" + tag] = float(np.std(0.5*(a["phi"] + b["phi"])))
    ck["odd part of phi of the pair on 4 ranks equals that on one rank bit for bit (rms %.3e)"
       % num["odd_rms_m1"]] = bool(np.array_equal(odd["m1"], odd["m4"]))
    res["checks"], res["numbers"] = ck, num


def group_draws(R, res):
    """P6: the two ensembles on 4 ranks against one rank; signed box mean of M"""
    ck, num = {}, {}
    deck, cells = "usr_stochastic_draws", 32
    jobs = []
    for draws in ("pair", "independent"):
        for tag, o in (("m1", True), ("m4", False)):
            k = {**mesh_keys(cells, 16), **stoch_keys(0)}
            k[("scalar_field", "noise_draws")] = draws
            k[("scalar_field", "con_signed")] = "true"
            if o:
                k[("scalar_field", "box_sums")] = "ordered"
            jobs.append(("draws_%s_%s" % (draws, tag), deck, k, tag))
    st = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in st.items()}
    for draws in ("pair", "independent"):
        d1, d4 = (os.path.join(R.out, "draws_%s_%s" % (draws, t)) for t in ("m1", "m4"))
        bad, nf = same_files(d1, d4)
        ck["%s: 4 ranks write the %d files of one rank (differ: %s)" % (draws, nf, bad)] = not bad and nf > 0
        for t, d in (("m1", d1), ("m4", d4)):
            h = glob.glob(os.path.join(d, "*.sf.con.hst"))
            tb = table(h[0]) if h else np.zeros((1, 27))
            num["%s_%s_signed_M_last" % (draws, t)] = [float(v) for v in tb[-1, 21:24]]
            num["%s_%s_signed_M_all" % (draws, t)] = tb[:, [0, 21, 22, 23]].tolist()
    for draws in ("pair", "independent"):
        ck["%s: signed box mean of M on 4 ranks equals that on one rank bit for bit" % draws] = (
            num[draws + "_m1_signed_M_last"] == num[draws + "_m4_signed_M_last"])
    res["checks"], res["numbers"] = ck, num


def group_sectors(R, res):
    """tensor sector, tensor with two draws, several fields, the power model, the evolved
    background, an evolving lapse: 4 ranks (2 for the power model) against one rank"""
    ck = {}
    cases = [("tensor", "sr_stochastic_tensor", {}, 4, 16),
             ("tensor_draws", "usr_stochastic_tensor_draws", {}, 4, 16),
             ("multi", "mf_double_quadratic", {("scalar_field", "hist_dcycle"): 1,
                                               ("scalar_field", "con_dcycle"): 1}, 4, 16),
             ("power", "noise_power", {("scalar_field", "hist_dcycle"): 1}, 2, 16),
             ("bg_evolved", "sr_stochastic", {("scalar_field", "noise_background_eq"): "evolved"}, 4, 16)]
    # an evolving lapse: group "gauge" (the first attempt here, lapse_oplog = 2 on the slow-roll
    # deck, ended on one rank and on four with the guard's status 3: not a test)
    jobs = []
    for name, deck, extra, nr, blk in cases:
        k = dict(mesh_keys(32, blk))
        k.update({("time", "nlim"): 30, ("time", "tlim"): 1000.0})
        if deck != "noise_power":
            k.update({("scalar_field", "dump_dt"): -1.0, ("scalar_field", "dump_dcycle"): 15})
        k.update(extra)
        ko = dict(k)
        ko[("scalar_field", "box_sums")] = "ordered"
        jobs.append(("sec_%s_m1" % name, deck, ko, "m1"))
        jobs.append(("sec_%s_m%d" % (name, nr), deck, k, "m%d" % nr))
        jobs.append(("sec_%s_s1l" % name, deck, k, "s1"))
    st = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in st.items()}
    ck["all runs ended with status 0"] = all(v["status"] == 0 for v in st.values())
    num = {}
    for name, deck, extra, nr, blk in cases:
        d1, dn, ds = (os.path.join(R.out, "sec_%s_%s" % (name, t)) for t in ("m1", "m%d" % nr, "s1l"))
        bad, nf = same_files(d1, dn)
        ck["%s: %d ranks write the %d files of one rank with box_sums = ordered (differ: %s)"
           % (name, nr, nf, bad)] = not bad and nf > 0
        o = outputs(ds)
        dumps = sorted(k_ for k_ in o if is_dump(k_))
        if dumps:
            dd = dump_diff(o[dumps[-1]], os.path.join(dn, dumps[-1]))
            num[name + "_final_dump_legacy_vs_ranks"] = dd
    res["checks"], res["numbers"] = ck, num


def group_gauge(R, res):
    """a lapse that evolves (deck sr_stochastic_gauge, lapse_harmonic = 0.05): 4 ranks against
    one rank, and against the legacy one-rank run with the two yardsticks"""
    deck = "sr_stochastic_gauge"
    k = dict(mesh_keys(32, 16))
    k.update({("time", "nlim"): 50, ("time", "tlim"): 1000.0, ("scalar_field", "dump_dt"): -1.0,
              ("scalar_field", "dump_dcycle"): 25})
    ko = dict(k)
    ko[("scalar_field", "box_sums")] = "ordered"
    k1 = dict(k)
    k1[("time", "cfl_number")] = CFL_UP
    jobs = [("gauge_m1o", deck, ko, "m1"), ("gauge_m4", deck, k, "m4"), ("gauge_s1l", deck, k, "s1"),
            ("gauge_y1", deck, k1, "s1")]
    if R.nofma:
        jobs.append(("gauge_y2", deck, k, "n1"))
    st = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in st.items()}
    d = lambda t: os.path.join(R.out, "gauge_" + t)   # noqa: E731
    ck = {"all runs ended with status 0": all(v["status"] == 0 for v in st.values())}
    bad, nf = same_files(d("m1o"), d("m4"))
    ck["evolving lapse: 4 ranks write the %d files of one rank with box_sums = ordered (differ: %s)"
       % (nf, bad)] = not bad and nf > 0
    D, Y1 = field_dist(d("s1l"), d("m4")), field_dist(d("s1l"), d("y1"))
    Y2 = field_dist(d("s1l"), d("y2")) if R.nofma else {}
    ok, worst, rows = judge_yard(D, Y1, Y2)
    ck["evolving lapse: 4 ranks against the legacy one-rank run within ten times the larger "
       "yardstick (largest D/Y %.3g)" % worst] = ok
    a, _ = read_dump(sorted(glob.glob(os.path.join(d("m4"), "*.dump")))[-1])
    res["numbers"] = dict(rows=rows, worst_D_over_Y=worst,
                          lapse_min_max=[float(a["alpha"].min()), float(a["alpha"].max())])
    res["checks"] = ck


def group_stops(R, res):
    """options that are not ported stop with a message"""
    ck = {}
    cases = [("stop_kick2", "usr_stochastic_consistent", {}, "m2", "noise_kick_consistent"),
             ("stop_level2", "sr_stochastic_l2", {}, "m2", "noise_mode_eq = mesh"),
             ("stop_legacy", "sr_stochastic", {("scalar_field", "box_sums"): "legacy"}, "m2", "box_sums = legacy"),
             ("stop_kick2_ordered", "usr_stochastic_consistent", {("scalar_field", "box_sums"): "ordered"},
              "m1", "noise_kick_consistent")]
    jobs = []
    for name, deck, extra, tag, _ in cases:
        k = dict(mesh_keys(32, 16))
        k.update({("time", "nlim"): 2})
        k.update(extra)
        jobs.append((name, deck, k, tag))
    st = R.many(jobs)
    for name, deck, extra, tag, word in cases:
        log = open(os.path.join(R.out, name, "athena.log"), errors="replace").read()
        ck["%s: stops (status %d) and names %s" % (name, st[name]["status"], word)] = (
            st[name]["status"] != 0 and "FATAL" in log and word in log)
    res["checks"] = ck


def group_timing(R, res):
    """P7: wall time of 20 steps at 64 cells (16^3 MeshBlocks), one run at a time (20 steps:
    the 50-step runs of the byte group took 1020 s each on one rank beside five others)"""
    k = {**mesh_keys(64, 16), **stoch_keys(0, nlim=20)}
    k[("scalar_field", "dump_dcycle")] = 0
    out = {}
    for nr in (1, 2, 4, 6, 8):
        name = "time64_m%d" % nr
        r = R.run(name, "sr_stochastic", k, "m%d" % nr)
        log = open(os.path.join(R.out, name, "athena.log"), errors="replace").read()
        zc = None
        for ln in log.split("\n"):
            if "zone-cycles/cpu_second" in ln or "zone-cycles/wsecond" in ln or "cpu time used" in ln:
                out.setdefault("log_%d" % nr, []).append(ln.strip())
        out[str(nr)] = dict(seconds=r["seconds"], status=r["status"], pinned=r["pinned"], zc=zc)
    res["numbers"] = out
    t1 = out["1"]["seconds"]
    res["speedup"] = {n_: t1/out[n_]["seconds"] for n_ in ("2", "4", "6", "8")}
    res["checks"] = {"all runs ended with status 0": all(out[n_]["status"] == 0 for n_ in ("1", "2", "4", "6", "8"))}


FIELDS = ("phi", "Pi", "chi", "K", "gxx", "gxy", "Axx", "Axy")
CFL_UP = "0.25000000000025"      # 0.25 (1 + 1e-12): the second step realisation


def field_dist(d_ref, d_other):
    """{dump: {field: max |difference| / rms about the mean}} for the dumps of d_ref"""
    o = outputs(d_ref)
    out = {}
    for name in sorted(k for k in o if is_dump(k)):
        p2 = os.path.join(d_other, name)
        if not os.path.exists(p2):
            out[name] = None
            continue
        dd = dump_diff(o[name], p2)
        out[name] = {f: dd[f][1] for f in FIELDS if dd.get(f)}
    return out


def judge_yard(D, Y1, Y2, floor=1e-13, factor=10.0):
    """decision 0083 item 5: per dump and field D <= factor max(Y1, Y2); a quantity below
    the floor in D is at the rounding floor and holds.  Returns (ok, worst D/Y, rows)"""
    ok, worst, rows = True, 0.0, []
    for name in D:
        if D[name] is None:
            continue
        for f, d in D[name].items():
            y = max((Y1.get(name) or {}).get(f, 0.0), (Y2.get(name) or {}).get(f, 0.0))
            hold = (d <= floor) or (d <= factor*y)
            ratio = (d/y) if y > 0 else (0.0 if d == 0 else float("inf"))
            rows.append([name, f, d, (Y1.get(name) or {}).get(f, 0.0), (Y2.get(name) or {}).get(f, 0.0),
                         ratio, bool(hold)])
            if d > floor:
                worst = max(worst, ratio)
            ok = ok and hold
    return ok, worst, rows


def group_yard(R, cells_list, res):
    """N ranks against the legacy one-rank run at noise levels 0 and 1, judged against the two
    yardsticks (a second step realisation; a build without contraction).  Level 0 is here
    since the sectors group refuted "identical at level 0": the lapse of geodesic slicing is
    uniform but not exactly 1 after the first steps, so its box mean depends on the order"""
    ck, num = {}, {}
    jobs, combos = [], []
    for deck in ("sr_stochastic", "usr_stochastic"):
        for cells in cells_list:
            for level in (0, 1):
                base = "%s%dL%d" % (deck.split("_")[0], cells, level)
                k = {**mesh_keys(cells, 16), **stoch_keys(level)}
                k1 = dict(k)
                k1[("time", "cfl_number")] = CFL_UP
                jobs.append((base + "_s1l", deck, k, "s1"))
                jobs.append((base + "_m4", deck, k, "m4"))
                jobs.append((base + "_y1", deck, k1, "s1"))
                jobs.append((base + "_y2", deck, k, "n1"))
                combos.append(base)
    st = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in st.items()}
    for base in combos:
        d = lambda t: os.path.join(R.out, base + "_" + t)   # noqa: E731
        D, Y1, Y2 = field_dist(d("s1l"), d("m4")), field_dist(d("s1l"), d("y1")), field_dist(d("s1l"), d("y2"))
        ok, worst, rows = judge_yard(D, Y1, Y2)
        num[base] = dict(rows=rows, worst_D_over_Y=worst)
        ck["%s: 4 ranks against the legacy one-rank run within ten times the larger yardstick "
           "(largest D/Y %.3g)" % (base, worst)] = ok
    res["checks"], res["numbers"] = ck, num


CARD_CASES = [("SR1", "sr_stochastic", 1), ("US0", "usr_stochastic", 0),
              ("UT0", "usr_stochastic_tensor_draws", 0)]


def card_keys(level):
    k = {**mesh_keys(32, 16), **stoch_keys(level)}
    k[("scalar_field", "box_sums")] = "ordered"
    return k


def group_twins(R, res, deck_dir):
    """processor twins and the two yardsticks of the card check (card.list), prepared before
    the queue entry; the decks of the card runs are written into deck_dir"""
    os.makedirs(deck_dir, exist_ok=True)
    jobs = []
    for name, deck, level in CARD_CASES:
        k = card_keys(level)
        open(os.path.join(deck_dir, "card_%s.athinput" % name), "w").write(make_deck(deck, k))
        k1 = dict(k)
        k1[("time", "cfl_number")] = CFL_UP
        jobs.append(("twin_P_" + name, deck, k, "m1"))
        jobs.append(("twin_P2_" + name, deck, k, "m2"))
        jobs.append(("twin_Y1_" + name, deck, k1, "m1"))
        jobs.append(("twin_Y2_" + name, deck, k, "n1"))
    st = R.many(jobs)
    res["status"] = {k_: [v["status"], round(v["seconds"], 1)] for k_, v in st.items()}
    ck, num = {}, {}
    for name, deck, level in CARD_CASES:
        d = lambda t: os.path.join(R.out, "twin_%s_%s" % (t, name))   # noqa: E731
        bad, nf = same_files(d("P"), d("P2"))
        ck["%s: processors, 2 ranks write the %d files of one rank (differ: %s)" % (name, nf, bad)] = not bad
        Y1, Y2 = field_dist(d("P"), d("Y1")), field_dist(d("P"), d("Y2"))
        num[name] = dict(Y1=Y1, Y2=Y2)
    ck["all runs ended with status 0"] = all(v["status"] == 0 for v in st.values())
    res["checks"], res["numbers"] = ck, num


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--mpi", required=True)
    ap.add_argument("--groups", default="bytes,restart,pair,draws,sectors,stops")
    ap.add_argument("--cores", type=int, default=6)
    ap.add_argument("--cells", default="32,64")
    ap.add_argument("--nofma", default="")
    ap.add_argument("--deck-dir", default="")
    ap.add_argument("--mpirun", default="", help="the mpirun program (default: $MPIRUN, mpirun on "
                    "PATH, Open MPI of anta; none found: srun through scripts/mpi_run.sh)")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    R = Runner(out, os.path.abspath(a.serial), os.path.abspath(a.mpi), a.cores,
               os.path.abspath(a.nofma) if a.nofma else None, a.mpirun or None)
    sp = os.path.join(out, "summary.json")
    summary = json.load(open(sp)) if os.path.exists(sp) else {}
    summary["exe_sha256"] = {
        k: subprocess.run(["sha256sum", v], capture_output=True, text=True).stdout.split()[0]
        for k, v in (("serial", R.serial), ("mpi", R.mpi))}
    summary["pin"] = R.pin
    summary["launcher"] = dict(script=MPI_RUN, mpirun=R.mpirun, mpi_launch=os.environ.get("MPI_LAUNCH"))
    for g in a.groups.split(","):
        res = {}
        if g == "bytes":
            group_bytes(R, [int(c) for c in a.cells.split(",")], res)
        elif g == "restart":
            group_restart(R, res)
        elif g == "pair":
            group_pair(R, res)
        elif g == "draws":
            group_draws(R, res)
        elif g == "sectors":
            group_sectors(R, res)
        elif g == "stops":
            group_stops(R, res)
        elif g == "timing":
            group_timing(R, res)
        elif g == "gauge":
            group_gauge(R, res)
        elif g == "yard":
            group_yard(R, [int(c) for c in a.cells.split(",")], res)
        elif g == "twins":
            group_twins(R, res, os.path.abspath(a.deck_dir))
        summary[g] = res
        json.dump(summary, open(sp, "w"), indent=1, default=str)
        for k, v in res.get("checks", {}).items():
            print("%-4s [%s] %s" % ("ok" if v else "FAIL", g, k), flush=True)
    ok = all(v for g in summary.values() if isinstance(g, dict) for v in g.get("checks", {}).values())
    print("ALL OK" if ok else "SOME FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
