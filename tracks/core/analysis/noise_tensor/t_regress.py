#!/usr/bin/env python3
"""Test R of tracks/core/JOURNAL-noise-tensor.md, scalar-field part: with the option
absent the decks of the scalar field write the bytes of release core-v0.10.

    python3 t_regress.py OUTDIR [--base ATHENA] [--new ATHENA] [--workers 4]

Every deck of problems/scalar/ that existed in core-v0.10 is run for 12 cycles (records
every cycle, dumps at cycles 0, 6, 12, a mesh restart file at cycle 6; the three
stochastic decks and the level-2 deck also continued from that restart file) with the
executable of the release and with the new one; every output file except the log is
compared byte for byte.  Restart files hold the path of their own directory and unset
header words: for them the fields of the scalar field's side file (*.rst.sf) are
compared instead, and the mesh restart file by the classes of analysis/release/
regress_v04.py.  Writes OUTDIR/summary.json and OUTDIR/fig_regress.{pdf,png}."""
import argparse
import filecmp
import glob
import os
import sys

import common

sys.path.insert(0, os.path.join(common.HERE, "..", "release"))
import regress_v04 as rg      # noqa: E402

DECKS = {
    "sr": ("sr_stochastic.athinput", ["sr_stochastic_modes.txt"], True),
    "usr": ("usr_stochastic.athinput", ["usr_stochastic_modes.txt"], True),
    "srg": ("sr_stochastic_gauge.athinput", ["sr_stochastic_modes.txt"], True),
    "l2": ("sr_stochastic_l2.athinput", ["sr_stochastic_modes.txt"], True),
    # the deck names a mode file its own test driver writes; any file with its shells
    # serves a byte comparison
    "noise_ms": ("noise_ms.athinput", [("sr_stochastic_modes.txt", "modes.txt")], False),
    "noise_power": ("noise_power.athinput", [], False),
    "kg_wave": ("kg_wave.athinput", [], False),
    "kg_wave_smr": ("kg_wave_smr.athinput", [], False),
    "plane": ("plane.athinput", [], False),
    "flrw_slowroll": ("flrw_slowroll.athinput", [], False),
    "flrw_dust_field": ("flrw_dust_field.athinput", [], False),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--base", default=common.EXE_V10)
    ap.add_argument("--new", default=common.EXE_NEW)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    only = [x for x in a.only.split(",") if x]
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    cases, skipped = [], {}
    for name, (deck, files, restart) in DECKS.items():
        src = os.path.join(common.PROB, deck)
        with open(src) as fp:
            txt = fp.read()
        if only and name not in only:
            continue
        if "particle_file" in txt:
            skipped[name] = "deck needs a particle file (no scalar noise in it)"
            continue
        dst = os.path.join(out, f"{name}.athinput")
        with open(dst, "w") as fp:
            # a deck with an output block of its own is run as it is (AthenaK takes one
            # history or restart block)
            fp.write(txt if "<output" in txt
                     else txt + "\n<output9>\nfile_type = rst\ndcycle    = 6\n")
        for lab, exe in (("base", a.base), ("new", a.new)):
            rd = os.path.join(out, name, lab)
            os.makedirs(rd, exist_ok=True)
            for f in files:
                src, dn = f if isinstance(f, tuple) else (f, f)
                d = os.path.join(rd, dn)
                if not os.path.lexists(d):
                    os.symlink(os.path.join(common.PROB, src), d)
            args = ["time/nlim=12"]
            if "dump_dcycle" in txt:
                args.append("scalar_field/dump_dcycle=6")
            elif "dump_dt" in txt:
                args.append("scalar_field/dump_dt=0.25")
            cases.append((exe, rd, dst, args))
    walls = []
    status = {}
    import concurrent.futures as cf

    def one(c):
        try:
            return common.run_case(*c)
        except RuntimeError as exc:
            return repr(exc)
    with cf.ThreadPoolExecutor(max_workers=a.workers) as pool:
        walls = list(pool.map(one, cases))
    for c, w in zip(cases, walls):
        status[os.path.relpath(c[1], out)] = w
    # continued runs
    cont = []
    for name, (deck, files, restart) in DECKS.items():
        if not restart or name in skipped:
            continue
        for lab, exe in (("base", a.base), ("new", a.new)):
            rst = sorted(glob.glob(os.path.join(out, name, lab, "rst", "*.00001.rst")))
            if not rst:
                continue
            rd = os.path.join(out, name + "_restart", lab)
            os.makedirs(rd, exist_ok=True)
            for f in files:
                src, dn = f if isinstance(f, tuple) else (f, f)
                d = os.path.join(rd, dn)
                if not os.path.lexists(d):
                    os.symlink(os.path.join(common.PROB, src), d)
            # the restart file under the same relative name in both run directories (its
            # path goes into the parameter record of the continued run)
            for src, dname in ((rst[0], "start.rst"), (rst[0] + ".sf", "start.rst.sf")):
                d = os.path.join(rd, dname)
                if os.path.exists(src) and not os.path.lexists(d):
                    os.symlink(src, d)
            cont.append((exe, rd, "start.rst", []))
    with cf.ThreadPoolExecutor(max_workers=a.workers) as pool:
        w2 = list(pool.map(one, cont))
    for c, w in zip(cont, w2):
        status[os.path.relpath(c[1], out)] = w

    summ = {"base": a.base, "new": a.new, "sha256": {"base": common.sha256(a.base),
                                                     "new": common.sha256(a.new)},
            "skipped": skipped, "status": status, "cases": {}}
    total = {"identical": 0, "a": 0, "b": 0, "a+b": 0, "other": 0}
    for name in sorted(set(os.path.relpath(c[1], out).split(os.sep)[0]
                           for c in cases + cont)):
        da, db = os.path.join(out, name, "base"), os.path.join(out, name, "new")
        res = rg.compare(name, da, db)
        # the side file of the scalar field next to a mesh restart file names nothing of
        # its directory: plain byte comparison (rg.classify treats *.rst only)
        for f in list(res["other"]):
            if f.endswith(".rst.sf") and os.path.exists(os.path.join(da, f)) and \
               os.path.exists(os.path.join(db, f)) and \
               filecmp.cmp(os.path.join(da, f), os.path.join(db, f), shallow=False):
                res["other"].remove(f)
                res["identical"].append(f)
        ok = all(isinstance(status.get(os.path.join(name, lab)), float)
                 for lab in ("base", "new"))
        res["runs_ok"] = ok
        summ["cases"][name] = res
        for k in total:
            total[k] += len(res[k])
    summ["total"] = total
    summ["PASS"] = bool(total["other"] == 0 and total["identical"] > 0
                        and all(c["runs_ok"] and c["compared"] > 0
                                for c in summ["cases"].values()))
    common.dump_json(summ, os.path.join(out, "summary.json"))
    fs = common.style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(fs.FULL_WIDTH, 3.0))
    names = list(summ["cases"])
    bottom = [0]*len(names)
    for i, k in enumerate(("identical", "a", "b", "a+b", "other")):
        v = [len(summ["cases"][n][k]) for n in names]
        ax.bar(range(len(names)), v, bottom=bottom, color=fs.SERIES[i], label=k)
        bottom = [x + y for x, y in zip(bottom, v)]
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=60, ha="right", fontsize=7)
    ax.set_ylabel("files compared")
    ax.legend(fontsize=7, ncol=5)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_regress"))
    print("total", total, "PASS" if summ["PASS"] else "FAIL")
    for n, c in summ["cases"].items():
        print(n, {k: len(c[k]) for k in total}, "runs ok" if c["runs_ok"] else "RUN FAILED",
              c["other"][:4])


if __name__ == "__main__":
    main()
