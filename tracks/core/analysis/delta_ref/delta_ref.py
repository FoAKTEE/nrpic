#!/usr/bin/env python3
"""Reference set of the 75 byte-regression items for the port to another machine (test D3 of
HANDOFF-DELTA.md section 6; decision 0087 item 4), and the per-item comparison used to judge it.

The twelve set-ups and their 75 items are those of tracks/core/analysis/release/regress_v04.py
(geo, boris, dep, east, os, jeans, binary, c1 to c5): every output file except the log, and for
jeans and binary the result lines of the log.

    delta_ref.py reference --exe E --exe-nofma F --out DIR [--cores N]
        on the machine that makes the reference: runs the set-ups with E (the released serial
        processor build) into DIR/default/ and with F (the same source built with
        -ffp-contract=off, nothing else changed) into DIR/nofma/; copies the input files into
        DIR/inputs/ (the fixed inputs of the regression and the particle files of c1 to c5 made
        here, so that another machine needs neither this machine's paths nor its numpy);
        compares the two per item (the yardstick Y of this machine); writes yardstick.tsv,
        yardstick.json, fig_yardstick.{png,pdf} and SHA256SUMS (every file under DIR).
    delta_ref.py run --exe E --inputs DIR/inputs --out OUT [--cores N]
        on the other machine: the same set-ups with the copied inputs.
    delta_ref.py compare --ref A --new B --out OUT
        per item D of B against A (e.g. Delta against DIR/default, or Delta's two builds for Delta's
        own yardstick), as a table and JSON.

Measure of one item (a pair of files), in this order:
  identical      the same bytes: D = 0.
  structure      sizes differ, a text token that is not a number differs, a parameter line other
                 than last_time differs: D = inf (not a rounding difference).
  text           .hst, .txt and the log's result lines: numbers compared column by column;
                 "scaled" = largest |a - b| of a column over the largest |a| or |b| of that column,
                 maximum over columns; "rel" = largest |a - b| / max(|a|, |b|) over single numbers.
  mesh           AthenaK `bin` mesh output: per variable, scaled = largest |a - b| over the
                 largest |a| or |b| of that variable (all MeshBlocks), maximum over variables; rel
                 as above.
  binary         other binary files (particle snapshots and trajectories, restart files .rst and
                 .prt, after the embedded parameter dump if any): read as 8-byte doubles at the one
                 of the eight byte offsets where the differing words are finite numbers of normal
                 size in both files; scaled = largest |a - b| of a differing word over the largest
                 |a| among all such words of the file; rel as above; words that differ and are not
                 numbers at any offset (integer counters, e.g.) are counted as "nonfloat".
A restart file that differs only in the 36 never-set bytes of the mesh header (regress_v04 class a)
and a parameter dump that differs only in last_time (class b) count as identical here.
The yardstick column of the table is "scaled"; the judgement of D3 is D <= 10 Y or D below 1e-13
(decisions 0083 item 5 and 0086 item 2).
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tracks", "core", "analysis", "release"))
sys.path.insert(0, os.path.join(REPO, "python"))
import regress_v04 as R   # noqa: E402

CASES = "geo,boris,dep,east,os,jeans,binary,c1,c2,c3,c4,c5"
NUM = re.compile(rb"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$|^[+-]?(nan|inf)$", re.I)


# ---------------------------------------------------------------- running the set-ups
def copy_inputs(dst, ic_fixed, ic2):
    os.makedirs(dst, exist_ok=True)
    shutil.copytree(ic_fixed, os.path.join(dst, "ic"), dirs_exist_ok=True)
    shutil.copytree(ic2, os.path.join(dst, "ic2"), dirs_exist_ok=True)


def run_all(exe, out, inputs, cases, cores):
    """the set-ups of regress_v04 with the inputs of `inputs` (ic/ fixed inputs, ic2/ particle
    files of c1 to c5); returns {case: [exit status, seconds]}"""
    import concurrent.futures as cf
    R.IC = os.path.join(inputs, "ic")
    spec = R.cases(os.path.join(inputs, "ic2"))
    st = {}
    with cf.ThreadPoolExecutor(max_workers=cores) as pool:
        futs = {pool.submit(R.run, os.path.abspath(exe), os.path.join(out, n), spec[n]): n for n in cases}
        for fut in cf.as_completed(futs):
            n = futs[fut]
            st[n] = list(fut.result())
            print("ran %-6s exit %d  %.1f s" % (n, st[n][0], st[n][1]), flush=True)
    return st


# ---------------------------------------------------------------- comparing one item
def _ratio(num, den):
    return float(num/den) if den > 0 else (0.0 if num == 0 else math.inf)


def cmp_text(la, lb):
    """two lists of lines (bytes); -> (kind, scaled, rel, n_values, n_diff)"""
    if len(la) != len(lb):
        return "structure", math.inf, math.inf, 0, 0, math.inf, 0.0
    cols = {}
    rel, nval, ndiff = 0.0, 0, 0
    for x, y in zip(la, lb):
        if x == y and x.lstrip().startswith(b"#"):
            continue
        tx, ty = x.split(), y.split()
        if len(tx) != len(ty):
            return "structure", math.inf, math.inf, nval, ndiff, math.inf, 0.0
        for j, (u, v) in enumerate(zip(tx, ty)):
            if NUM.match(u) and NUM.match(v):
                a, b = float(u), float(v)
                nval += 1
                c = cols.setdefault(j, [0.0, 0.0])
                c[1] = max(c[1], abs(a), abs(b))
                if a != b:
                    ndiff += 1
                    d = abs(a - b)
                    c[0] = max(c[0], d)
                    rel = max(rel, _ratio(d, max(abs(a), abs(b))))
            elif u != v:
                if x.strip().startswith(b"last_time") and y.strip().startswith(b"last_time"):
                    continue
                return "structure", math.inf, math.inf, nval, ndiff, math.inf, 0.0
    worst = max(cols.values(), key=lambda c: _ratio(c[0], c[1]), default=[0.0, 0.0])
    return "text", _ratio(worst[0], worst[1]), rel, nval, ndiff, float(worst[0]), float(worst[1])


def cmp_mesh(pa, pb):
    from nrpic.athena_bin import read_bin
    a, b = read_bin(pa, assemble=False), read_bin(pb, assemble=False)
    if a["variables"] != b["variables"] or len(a["blocks"]) != len(b["blocks"]):
        return "structure", math.inf, math.inf, 0, 0, math.inf, 0.0
    nv = len(a["variables"])
    dmax, amax = np.zeros(nv), np.zeros(nv)
    rel, nval, ndiff = 0.0, 0, 0
    for ba, bb in zip(a["blocks"], b["blocks"]):
        x, y = np.asarray(ba["data"], float), np.asarray(bb["data"], float)
        if x.shape != y.shape:
            return "structure", math.inf, math.inf, nval, ndiff, math.inf, 0.0
        x, y = x.reshape(nv, -1), y.reshape(nv, -1)
        d = np.abs(x - y)
        dmax = np.maximum(dmax, d.max(axis=1))
        amax = np.maximum(amax, np.maximum(np.abs(x), np.abs(y)).max(axis=1))
        m = d > 0
        nval += x.size
        ndiff += int(m.sum())
        if m.any():
            rel = max(rel, float((d[m]/np.maximum(np.abs(x[m]), np.abs(y[m]))).max()))
    i = max(range(nv), key=lambda k: _ratio(dmax[k], amax[k]))
    return "mesh", _ratio(dmax[i], amax[i]), rel, nval, ndiff, float(dmax[i]), float(amax[i])


def _sane(v):
    """a double of plausible physical size (0, or 1e-300 < |v| < 1e30); integer and text words read as doubles
    mostly fall outside, and are then counted as nonfloat"""
    av = np.abs(v)
    return np.isfinite(v) & ((av == 0) | ((av > 1e-300) & (av < 1e30)))


def cmp_binary(ra, rb):
    """data bytes of equal length; -> (kind, scaled, rel, n_values, n_diff, nonfloat)"""
    if len(ra) != len(rb):
        return "structure", math.inf, math.inf, 0, 0, 0, math.inf, 0.0
    best = None
    for off in range(8):
        n = (len(ra) - off)//8
        if n <= 0:
            continue
        x = np.frombuffer(ra, dtype="<f8", count=n, offset=off)
        y = np.frombuffer(rb, dtype="<f8", count=n, offset=off)
        diff = x.view("<u8") != y.view("<u8")
        good = _sane(x) & _sane(y)
        bad = int((diff & ~good).sum())
        if best is None or bad < best[0]:
            best = (bad, off, x, y, diff, good)
    bad, off, x, y, diff, good = best
    # bytes outside the 8-byte words of this offset (the head and the tail) must be equal
    tail = off + 8*len(x)
    if ra[:off] != rb[:off] or ra[tail:] != rb[tail:]:
        bad += 1
    m = diff & good
    amax = float(np.abs(x[good]).max()) if good.any() else 0.0
    if m.any():
        d = np.abs(x[m] - y[m])
        dmax = float(d.max())
        scaled = _ratio(dmax, amax)
        rel = float((d/np.maximum(np.abs(x[m]), np.abs(y[m]))).max())
    else:
        dmax = scaled = rel = 0.0
    return "binary", scaled, rel, int(len(x)), int(diff.sum()), bad, dmax, amax


def _row(kind, scaled=0.0, rel=0.0, nv=0, nd=0, bad=0, absd=0.0, mag=0.0):
    return dict(kind=kind, scaled=scaled, rel=rel, n_values=nv, n_diff=nd, nonfloat=bad, abs=absd, mag=mag)


def compare_item(pa, pb, name):
    """abs: the largest absolute difference in the worst column, variable or file; mag: the largest magnitude
    there (for the absolute floor of decision 0083 item 3(d))"""
    da, db = open(pa, "rb").read(), open(pb, "rb").read()
    if da == db:
        return _row("identical")
    cls, _ = R.classify(name, da, db)
    if cls in ("a", "b", "a+b"):
        return _row("identical (%s)" % cls)
    if da.startswith(b"Athena binary output"):
        k, s, r, nv, nd, ad, mg = cmp_mesh(pa, pb)
        return _row(k, s, r, nv, nd, 0, ad, mg)
    ta, rest_a = R.split_dump(da)
    tb, rest_b = R.split_dump(db)
    if (ta is None) != (tb is None):
        return _row("structure", math.inf, math.inf, absd=math.inf)
    if ta is not None and ta != tb:
        # lines that name a file differ between machines and run directories (particle_file, comp0_file, ...):
        # a line whose value holds a "/" in both dumps is not compared
        def keep(t):
            return [ln for ln in t.split(b"\n") if b"/" not in ln.split(b"#")[0]]
        k = cmp_text(keep(ta), keep(tb))[0]
        if k == "structure":
            return _row("structure", math.inf, math.inf, absd=math.inf)
        if rest_a == rest_b:
            return _row("identical (paths)")
    is_text = all(32 <= c < 127 or c in (9, 10, 13) for c in rest_a[:4096])
    if is_text:
        k, s, r, nv, nd, ad, mg = cmp_text(rest_a.split(b"\n"), rest_b.split(b"\n"))
        return _row(k, s, r, nv, nd, 0, ad, mg)
    k, s, r, nv, nd, bad, ad, mg = cmp_binary(rest_a, rest_b)
    return _row(k, s, r, nv, nd, bad, ad, mg)


def compare_dirs(ref, new, cases):
    rows = []
    for c in cases:
        a, b = os.path.join(ref, c), os.path.join(new, c)
        fa, fb = set(R.out_files(a)), set(R.out_files(b))
        for f in sorted(fa | fb):
            if f not in fa or f not in fb:
                rows.append(dict(case=c, item=f, why="missing in one run",
                                 **_row("structure", math.inf, math.inf, absd=math.inf)))
                continue
            row = dict(case=c, item=f)
            row.update(compare_item(os.path.join(a, f), os.path.join(b, f), f))
            rows.append(row)
        if c in R.LOGCASES:
            la = R.log_results(os.path.join(a, "athena.log"))
            lb = R.log_results(os.path.join(b, "athena.log"))
            k, s, r, nv, nd, ad, mg = ("identical", 0.0, 0.0, len(la), 0, 0.0, 0.0) if la == lb else cmp_text(
                [x.encode() for x in la], [x.encode() for x in lb])
            rows.append(dict(case=c, item="athena.log (%d result lines)" % len(la), **_row(k, s, r, nv, nd, 0, ad, mg)))
    return rows


def write_table(rows, out, title):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "yardstick.tsv"), "w") as f:
        f.write("# %s\n" % title)
        f.write("# scaled: largest difference over the largest magnitude of its column, variable or file; "
                "rel: largest difference of one number over its own magnitude (delta_ref.py docstring)\n")
        f.write("# abs, mag: largest absolute difference and largest magnitude in the worst column/variable/file; a "
                "quantity whose mag is below 1e-13 is judged in absolute difference (decision 0083 item 3(d))\n")
        f.write("case\titem\tkind\tscaled\trel\tabs\tmag\tn_values\tn_diff\tnonfloat\n")
        for r in rows:
            f.write("%s\t%s\t%s\t%.3e\t%.3e\t%.3e\t%.3e\t%d\t%d\t%d\n" % (
                r["case"], r["item"], r["kind"], r["scaled"], r["rel"], r["abs"], r["mag"], r["n_values"],
                r["n_diff"], r["nonfloat"]))
    json.dump(dict(title=title, items=rows), open(os.path.join(out, "yardstick.json"), "w"), indent=1,
              default=str)


def figure(rows, out, title):
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    kinds = ["identical", "text", "mesh", "binary", "structure"]
    col = dict(identical=fs.PAL["green"], text=fs.PAL["blue"], mesh=fs.PAL["orange"], binary=fs.PAL["red"],
               structure="k")
    fig, ax = plt.subplots(figsize=(fs.FULL_WIDTH*1.4, 3.0))
    fig.subplots_adjust(left=0.07, right=0.99, bottom=0.2, top=0.9)
    x = np.arange(len(rows))
    seen = set()
    for i, r in enumerate(rows):
        k = r["kind"].split(" ")[0]
        s = r["scaled"] if np.isfinite(r["scaled"]) else 1.0
        y = max(s, 1e-19) if s > 0 else 1e-19
        lab = k if k not in seen else None
        seen.add(k)
        ax.semilogy(i, y, ls="none", marker="o" if s > 0 else "x", ms=4, color=col.get(k, "grey"), label=lab)
        if r["rel"] > 0 and np.isfinite(r["rel"]):
            ax.semilogy(i, r["rel"], ls="none", marker="o", mfc="none", ms=4, color=col.get(k, "grey"), alpha=0.6)
    ax.axhline(1e-13, **fs.MASK_LINE)
    ax.set_ylim(3e-20, 3.0)
    ax.set_xlim(-1, len(rows))
    ticks, labels, last = [], [], None
    for i, r in enumerate(rows):
        if r["case"] != last:
            ticks.append(i)
            labels.append(r["case"])
            ax.axvline(i - 0.5, color="grey", lw=0.5, alpha=0.4)
            last = r["case"]
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, rotation=60, ha="right", fontsize=7)
    ax.set_ylabel("Y per item (filled: scaled; open: rel)")
    ax.set_title(title, fontsize=8)
    ax.legend(loc="upper left", fontsize=6, ncol=5)
    fs.save(fig, os.path.join(out, "fig_yardstick"))


def sha_list(top, out_path):
    lines = []
    for root, dirs, names in os.walk(top):
        dirs.sort()
        for nm in sorted(names):
            p = os.path.join(root, nm)
            if os.path.islink(p) or os.path.abspath(p) == os.path.abspath(out_path):
                continue
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for blk in iter(lambda: f.read(1 << 20), b""):
                    h.update(blk)
            lines.append("%s  %s" % (h.hexdigest(), os.path.relpath(p, top)))
    open(out_path, "w").write("\n".join(lines) + "\n")
    return len(lines)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("reference")
    p.add_argument("--exe", required=True)
    p.add_argument("--exe-nofma", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--cores", type=int, default=2)
    p.add_argument("--cases", default=CASES)
    p = sub.add_parser("run")
    p.add_argument("--exe", required=True)
    p.add_argument("--inputs", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--cores", type=int, default=2)
    p.add_argument("--cases", default=CASES)
    p = sub.add_parser("compare")
    p.add_argument("--ref", required=True)
    p.add_argument("--new", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--cases", default=CASES)
    p.add_argument("--title", default="")
    a = ap.parse_args()
    cases = a.cases.split(",")
    if a.cmd == "reference":
        out = os.path.abspath(a.out)
        inputs = os.path.join(out, "inputs")
        tmp_ic2 = os.path.join(out, "inputs", "ic2")
        R.make_ic(tmp_ic2)
        shutil.copytree(R.IC, os.path.join(inputs, "ic"), dirs_exist_ok=True)
        exe = {"default": os.path.abspath(a.exe), "nofma": os.path.abspath(a.exe_nofma)}
        status = {}
        for lab in ("default", "nofma"):
            status[lab] = run_all(exe[lab], os.path.join(out, lab), inputs, cases, a.cores)
        rows = compare_dirs(os.path.join(out, "default"), os.path.join(out, "nofma"), cases)
        title = "yardstick of anta: default build against -ffp-contract=off build, 75 regression items"
        write_table(rows, out, title)
        figure(rows, out, title)
        meta = dict(exe=exe, sha256={k: R.sha256(v) for k, v in exe.items()}, status=status, cases=cases,
                    n_items=len(rows))
        json.dump(meta, open(os.path.join(out, "reference.json"), "w"), indent=1)
        n = sha_list(out, os.path.join(out, "SHA256SUMS"))
        ok = all(s[0] == 0 for st in status.values() for s in st.values())
        print("items %d  identical %d  structure %d  files hashed %d  all exit 0: %s" % (
            len(rows), sum(r["kind"].startswith("identical") for r in rows),
            sum(r["kind"] == "structure" for r in rows), n, ok))
        return 0 if ok else 1
    if a.cmd == "run":
        st = run_all(a.exe, os.path.abspath(a.out), os.path.abspath(a.inputs), cases, a.cores)
        json.dump(st, open(os.path.join(a.out, "status.json"), "w"), indent=1)
        return 0 if all(s[0] == 0 for s in st.values()) else 1
    rows = compare_dirs(os.path.abspath(a.ref), os.path.abspath(a.new), cases)
    title = a.title or "D of %s against %s" % (a.new, a.ref)
    write_table(rows, a.out, title)
    figure(rows, a.out, title)
    return 0


if __name__ == "__main__":
    sys.exit(main())
