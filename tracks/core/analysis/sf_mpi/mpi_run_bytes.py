#!/usr/bin/env python3
"""Batch 77 (decision 0089 item 2): the rank tools of release core-v0.14 now start their ranks
through scripts/mpi_run.sh.  This script shows on processors that the rank tests they drive
write the bytes they wrote before the change; the release's own outputs are the reference.

    python3 tracks/core/analysis/sf_mpi/mpi_run_bytes.py OUT --serial EXE --mpi EXE --ref-ranks DIR \
        --ref-twins DIR [--cores 4]

Part A (t_mpi.py): the 2- and 4-rank cases of the byte group at 32 cells (eight MeshBlocks
of 16^3; slow-roll and inflection decks, noise levels 0 and 1, 50 steps; on several ranks
box_sums is ordered, its only value there), with the case names, decks and keys of
t_mpi.group_bytes, run by t_mpi.Runner (now through mpi_run.sh).  Reference: the same cases of
the release's rank tests, --ref-ranks (run core-20261204-121624-19135a5, r4_ranks).
Part B (athena_gpu_ranks.sh): the three card decks of the card check (examples/card of the
release) on 2 ranks through the wrapper as a batch line runs it (scripts/_athena_job.sh
<run> <run>/athena.<stamp>.log athena_gpu_ranks.sh -i <deck> -d <run> sfmpi_np=2), with
SFMPI_EXE = the processor MPI build.  Reference: the processor twins with 2 ranks made for the
card check, --ref-twins (run core-20261204-003028-84f2121, twin_P2_<name>), and for SR1 and US0
also the byte group's 2-rank case of the release with the same keys.
Every file of the reference must be present with the same bytes and no further output file
(logs, the deck copy, the launcher's files are not outputs).  Writes OUT/summary.json and
OUT/fig_mpi_run_bytes.{pdf,png}; exit status 0 if everything holds.
"""
import argparse
import datetime
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t_mpi  # noqa: E402

REPO = t_mpi.REPO
WRAPPER = os.path.join(HERE, "athena_gpu_ranks.sh")
JOB = os.path.join(REPO, "scripts", "_athena_job.sh")
CARD = {"SR1": ("sr32L1_m2", "sr"), "US0": ("usr32L0_m2", "usr"), "UT0": (None, "usrt")}


def compare(ref_dir, new_dir, skip=()):
    """(per-file equality over the reference's outputs, extra output files in new_dir)"""
    ref = {k: v for k, v in t_mpi.outputs(ref_dir).items() if k not in skip}
    new = {k: v for k, v in t_mpi.outputs(new_dir).items() if k not in skip}
    rd = lambda p: open(p, "rb").read()          # noqa: E731
    per = {k: (k in new and rd(ref[k]) == rd(new[k])) for k in sorted(ref)}
    return per, sorted(set(new) - set(ref))


def cmd_line(log):
    for ln in open(log, errors="replace"):
        if ln.startswith("# cmd: "):
            return ln[len("# cmd: "):].strip()
    return None


def part_a(a, out, S):
    R = t_mpi.Runner(os.path.join(out, "ranks"), a.serial, a.mpi, a.cores)
    S["mpirun"] = R.mpirun
    jobs = []
    for deck in ("sr_stochastic", "usr_stochastic"):
        for level in (0, 1):
            base = "%s32L%d" % (deck.split("_")[0], level)
            k = {**t_mpi.mesh_keys(32, 16), **t_mpi.stoch_keys(level)}
            for nr in (2, 4):
                jobs.append((base + "_m%d" % nr, deck, k, "m%d" % nr))
    st = R.many(jobs)
    rows = {}
    for name, *_ in jobs:
        d, ref = os.path.join(R.out, name), os.path.join(a.ref_ranks, name)
        per, extra = compare(ref, d)
        same_deck = open(os.path.join(d, "deck.athinput")).read() == open(os.path.join(ref, "deck.athinput")).read()
        old = json.load(open(os.path.join(ref, "DONE")))["cmd"].split()
        new = (st[name].get("launch") or "").split()
        nr = st[name]["ranks"]
        # the release's line: <mpirun> --bind-to none --oversubscribe -np N <exe> -i <deck> -d <case>;
        # mpi_run.sh writes --oversubscribe after -np N: the same words, the case paths aside
        want = [R.mpirun, "--bind-to", "none", "-np", str(nr), "--oversubscribe", a.mpi,
                "-i", os.path.join(d, "deck.athinput"), "-d", d]
        rows[name] = dict(status=st[name]["status"], seconds=round(st[name]["seconds"], 1), equal=sum(per.values()),
                          of=len(per), differ_or_missing=[k for k, v in per.items() if not v], extra=extra,
                          same_deck_text=same_deck, launch=st[name].get("launch"), release_cmd=" ".join(old),
                          launch_as_expected=(new == want),
                          # the release's words before the executable, in another order
                          release_options_same=sorted(new[:6]) == sorted(old[:6]),
                          per_file=per)
    S["part_a"] = rows
    return all(r["status"] == 0 and r["equal"] == r["of"] > 0 and not r["extra"] and r["same_deck_text"]
               and r["launch_as_expected"] and r["release_options_same"] for r in rows.values())


def part_b(a, out, S):
    rows = {}
    ok = True
    for name, (ranks_case, base) in CARD.items():
        deck = os.path.join(a.card_dir, "card_%s.athinput" % name)
        d = os.path.join(out, "wrapper", "K_%s_r2" % name)
        os.makedirs(d, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        outer = os.path.join(d, "athena.%s.log" % ts)
        env = dict(os.environ, SFMPI_EXE=a.mpi, NRPIC_SCRIPTS=os.path.join(REPO, "scripts"))
        for v in ("MPI_LAUNCH", "MPIRUN_EXTRA", "GPUS_PER_RANK", "NP", "ATHENA_EXE", "BATCH"):
            env.pop(v, None)
        if S.get("mpirun"):
            env["MPIRUN"] = S["mpirun"]
        # as scripts/gpu_run.sh inside a job: the deck copied beside the outputs, athena.log -> the line's log
        subprocess.run(["cp", deck, d], check=True)
        if os.path.lexists(os.path.join(d, "athena.log")):
            os.remove(os.path.join(d, "athena.log"))
        os.symlink(os.path.basename(outer), os.path.join(d, "athena.log"))
        rc = subprocess.run([JOB, d, outer, WRAPPER, "-i", deck, "-d", d, "sfmpi_np=2"], env=env).returncode
        inner = os.path.realpath(os.path.join(d, "athena.log"))
        skip = ("card_%s.athinput" % name,)
        refs = {"twin_P2": os.path.join(a.ref_twins, "twin_P2_%s" % name)}
        if ranks_case:
            refs["ranks_" + ranks_case] = os.path.join(a.ref_ranks, ranks_case)
        cmp_ = {}
        for rn, rdir in refs.items():
            per, extra = compare(rdir, d, skip)
            cmp_[rn] = dict(ref=rdir, equal=sum(per.values()), of=len(per),
                            differ_or_missing=[k for k, v in per.items() if not v], extra=extra, per_file=per)
        want = [S.get("mpirun"), "--bind-to", "none", "-np", "2", "--map-by", ":OVERSUBSCRIBE", a.mpi,
                "-i", deck, "-d", d]
        il = cmd_line(inner) if os.path.exists(inner) else None
        footer = [ln for ln in open(outer, errors="replace") if ln.startswith("# exit=")]
        # the published wrapper of the release started its ranks with Open MPI of anta by path
        prog = (il or "").split()[:1]
        r = dict(status=rc, outer_log=os.path.basename(outer), inner_log=os.path.basename(inner),
                 two_logs=os.path.basename(inner) != os.path.basename(outer),
                 outer_cmd=cmd_line(outer), inner_cmd=il, launch_as_expected=(il or "").split() == want,
                 release_program=(prog == [t_mpi.MPIRUN_ANTA]) if os.path.exists(t_mpi.MPIRUN_ANTA) else None,
                 outer_footer=footer[-1].strip() if footer else None, compare=cmp_)
        r["holds"] = (rc == 0 and r["two_logs"] and r["launch_as_expected"] and r["release_program"] is not False
                      and bool(footer)
                      and footer[-1].startswith("# exit=0")
                      and all(c["equal"] == c["of"] > 0 and not c["extra"] for c in cmp_.values()))
        ok = ok and r["holds"]
        rows[name] = r
    S["part_b"] = rows
    return ok


def figure(out, S):
    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    labels, frac, notes = [], [], []
    for name, r in S["part_a"].items():
        labels.append("t_mpi %s" % name)
        frac.append((r["equal"], r["of"], len(r["extra"])))
        notes.append("line %s; release's mpirun %s" % ("as expected" if r["launch_as_expected"] else "OTHER",
                                                       "yes" if r["release_options_same"] else "NO"))
    for name, r in S["part_b"].items():
        for rn, c in r["compare"].items():
            labels.append("wrapper K_%s_r2 vs %s" % (name, rn))
            frac.append((c["equal"], c["of"], len(c["extra"])))
            notes.append("logs %s; line %s; release's mpirun %s" % (
                "2" if r["two_logs"] else "SHARED", "as expected" if r["launch_as_expected"] else "OTHER",
                {True: "yes", False: "NO", None: "n/a"}[r["release_program"]]))
    n = len(labels)
    fig, ax = plt.subplots(figsize=(7.2, 0.26 * n + 1.3))
    fig.subplots_adjust(left=0.36, right=0.68, bottom=0.14, top=0.90)
    ax.set_xlim(0, max(of for _, of, _ in frac) + 4)
    for i, (e, of, x) in enumerate(frac):
        good = e == of and x == 0 and of > 0
        ax.barh(i, of, color=fs.PAL["red"], alpha=0.35, height=0.7)
        ax.barh(i, e, color=fs.PAL["blue"] if good else fs.PAL["red"], height=0.7)
        ax.text(of + 0.3, i, "%d/%d%s" % (e, of, "" if x == 0 else ", %d extra" % x), va="center", fontsize=6)
        ax.text(1.02, i, notes[i], va="center", fontsize=5.5, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=6)
    ax.set_ylim(n - 0.5, -0.5)
    ax.set_xlabel("output files with the reference's bytes")
    ax.set_title("rank tools through scripts/mpi_run.sh against the release's bytes", fontsize=8)
    fs.save(fig, os.path.join(out, "fig_mpi_run_bytes"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--mpi", required=True)
    ap.add_argument("--ref-ranks", required=True)
    ap.add_argument("--ref-twins", required=True)
    ap.add_argument("--card-dir", required=True)
    ap.add_argument("--cores", type=int, default=4)
    a = ap.parse_args()
    for k in ("serial", "mpi", "ref_ranks", "ref_twins", "card_dir"):
        setattr(a, k, os.path.abspath(getattr(a, k)))
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    S = {"serial": a.serial, "mpi": a.mpi, "ref_ranks": a.ref_ranks, "ref_twins": a.ref_twins,
         "exe_sha256": {k: subprocess.run(["sha256sum", v], capture_output=True, text=True).stdout.split()[0]
                        for k, v in (("serial", a.serial), ("mpi", a.mpi))},
         "wrapper": WRAPPER, "mpi_run": t_mpi.MPI_RUN}
    ok_a = part_a(a, out, S)
    ok_b = part_b(a, out, S)
    S["verdict"] = {"part_a": "PASS" if ok_a else "FAIL", "part_b": "PASS" if ok_b else "FAIL"}
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1, default=str)
        f.write("\n")
    for name, r in S["part_a"].items():
        print("A %-12s status %d  %d/%d files = release, extra %s, deck text same %s, line as expected %s, "
              "release's mpirun and options %s" % (name, r["status"], r["equal"], r["of"], r["extra"],
                                                   r["same_deck_text"], r["launch_as_expected"],
                                                   r["release_options_same"]))
    for name, r in S["part_b"].items():
        print("B K_%s_r2  status %d  two logs %s  line as expected %s  release's mpirun %s  footer %s" %
              (name, r["status"], r["two_logs"], r["launch_as_expected"], r["release_program"], r["outer_footer"]))
        for rn, c in r["compare"].items():
            print("    vs %-18s %d/%d files, differ %s, extra %s" % (rn, c["equal"], c["of"],
                                                                    c["differ_or_missing"], c["extra"]))
    figure(out, S)
    print("TEST", "PASS" if ok_a and ok_b else "FAIL")
    return 0 if ok_a and ok_b else 1


if __name__ == "__main__":
    sys.exit(main())
