#!/usr/bin/env python3
"""repro/seeds, JOURNAL entry 1, checks A and B: seed U3 (777003) of repro/gaps (run
E-20261202-090231-ad63ace) run again before the fifty new seeds.

A (MODE orig, the ten seeds' deck and command line): every file of the original U3 directory
  (dumps, .modes, both records, both restart files and their .sf companions) must be byte-identical;
  athena.out must be identical after removing the wall-clock fields (elapsed=, cpu time, zone-cycles/
  cpu_second).
B (MODE lean, inputs/usr_lean.athinput): the records usr.sf.hst, usr.sf.con.hst and the ten .modes files
  must be byte-identical; each dump's header fields (MeshBlock count, nx1-3, cycle, time) must equal the
  original's, its variables must be exactly phi, Pi, K, and each array must equal the original's bit for
  bit; the reader's half-widths (tensor/audit_check/amp_rows.py: contrast, half68, unchanged) must be
  identical; no restart file may exist.
Writes bytecheck.json; exit status 0 only if A and B hold.
Usage: bytecheck.py --orig DIR --a DIR --b DIR --out DIR
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tensor", "audit_check"))
from amp_rows import Dump, contrast, half68  # noqa: E402

TIMING = re.compile(r"^(elapsed=\S+ )|^cpu time used.*$|^zone-cycles/cpu_second.*$|^particle-updates.*$")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def files(d):
    out = []
    for root, _, fs in os.walk(d):
        for f in fs:
            out.append(os.path.relpath(os.path.join(root, f), d))
    return sorted(out)


def log_lines(path):
    return [TIMING.sub("", ln.rstrip("\n")) for ln in open(path)]


def header(path):
    with open(path, "rb") as f:
        magic = f.read(8)
        nmb, nx1, nx2, nx3, nvar, cyc, nnoise = struct.unpack("<7q", f.read(56))
        t = struct.unpack("<d", f.read(8))[0]
    return dict(magic=magic.decode(), nmb=nmb, nx=(nx1, nx2, nx3), nvar=nvar, cycle=cyc, time=t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {"orig": a.orig, "A": {}, "B": {}}
    # ---- A
    fo = files(a.orig)
    fa = files(a.a)
    res["A"]["files_orig"] = len(fo)
    res["A"]["missing"] = sorted(set(fo) - set(fa))
    res["A"]["extra"] = sorted(set(fa) - set(fo))
    diff = []
    for f in fo:
        if f not in fa or f == "athena.out":
            continue
        if sha(os.path.join(a.orig, f)) != sha(os.path.join(a.a, f)):
            diff.append(f)
    res["A"]["byte_different"] = diff
    res["A"]["log_equal_without_clock"] = log_lines(os.path.join(a.orig, "athena.out")) == \
        log_lines(os.path.join(a.a, "athena.out"))
    res["A"]["compared"] = len([f for f in fo if f in fa])
    res["A"]["holds"] = (not res["A"]["missing"] and not diff and res["A"]["log_equal_without_clock"])
    # ---- B
    recs = ["usr.sf.hst", "usr.sf.con.hst"] + [f for f in fo if f.endswith(".modes")]
    bdiff = [f for f in recs if not os.path.exists(os.path.join(a.b, f))
             or sha(os.path.join(a.orig, f)) != sha(os.path.join(a.b, f))]
    res["B"]["records_compared"] = len(recs)
    res["B"]["records_different"] = bdiff
    dumps = [f for f in fo if f.endswith(".dump")]
    dres = []
    ok = True
    for f in dumps:
        ho, hb = header(os.path.join(a.orig, f)), header(os.path.join(a.b, f))
        do, db = Dump(os.path.join(a.orig, f)), Dump(os.path.join(a.b, f))
        same_head = (ho["nmb"], ho["nx"], ho["cycle"], ho["time"]) == (hb["nmb"], hb["nx"], hb["cycle"], hb["time"])
        names_ok = db.names == ["phi", "Pi", "K"]
        bits = {}
        widths = {}
        for v in ("phi", "Pi", "K"):
            xo, xb = do.read(v), db.read(v)
            bits[v] = bool(np.array_equal(xo.view(np.int64), xb.view(np.int64)))
            wo, wb = half68(contrast(xo)), half68(contrast(xb))
            widths[v] = [float(wo), float(wb), bool(wo == wb)]
        good = bool(same_head) and names_ok and all(bits.values()) and all(w[2] for w in widths.values())
        ok = ok and good
        dres.append(dict(file=f, header_equal=same_head, names=db.names, bits_equal=bits, widths=widths,
                         bytes_orig=os.path.getsize(os.path.join(a.orig, f)),
                         bytes_lean=os.path.getsize(os.path.join(a.b, f)), holds=good))
    res["B"]["dumps"] = dres
    res["B"]["restart_files"] = [f for f in files(a.b) if ".rst" in f]
    res["B"]["bytes_dir"] = sum(os.path.getsize(os.path.join(a.b, f)) for f in files(a.b))
    res["B"]["bytes_orig_dir"] = sum(os.path.getsize(os.path.join(a.orig, f)) for f in fo)
    res["B"]["holds"] = ok and not bdiff and not res["B"]["restart_files"] and len(dumps) == 10
    res["holds"] = res["A"]["holds"] and res["B"]["holds"]
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "bytecheck.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k: res[k] for k in ("holds",)}), json.dumps(res["A"]))
    print("B records different:", bdiff, "restart files:", res["B"]["restart_files"],
          "dumps holding:", sum(d["holds"] for d in dres), "of", len(dres),
          "bytes lean/orig:", res["B"]["bytes_dir"], res["B"]["bytes_orig_dir"])
    sys.exit(0 if res["holds"] else 1)


if __name__ == "__main__":
    main()
