#!/usr/bin/env python3
"""Download ONCE, check and list the published data archive of arXiv:2604.03628 (decision 0079 item 5).

kb lead batch 69. Record: doi 10.5281/zenodo.19387301 (2604.03628v2 main.tex L614, main.bib L912-920),
one file `paper_figures_dataset.zip`, 140,104,139 bytes, md5 bd5f1512792f69222df290116392ac3a, licence
CC-BY-4.0 (run kb-20261202-201609-dfa5875).

Subcommands (both run with `python3 -I`; this script lives outside the download directory):

  fetch --dest DIR --out RUNDIR
      ONE plain GET of the record's file link with a generic client string (nothing of the user or the
      project); a redirect is refused unless it stays on zenodo.org; the body is streamed into DIR/archive/
      (DIR must not exist or be empty), bounded at 150,000,000 bytes; size and md5 checked against the
      record; then the zip's central directory is listed and every member checked (no absolute path, no
      '..', no drive letter or backslash, no symbolic link, uncompressed total bounded at 4 GB, ratio per
      member bounded at 1000). Nothing is extracted, executed or imported. Writes RUNDIR/listing.tsv and
      RUNDIR/fetch.json.

  extract --dest DIR --out RUNDIR --member NAME [--member NAME ...]
      extracts ONLY the named members (after the same checks) into DIR/members/<name>, refusing to
      overwrite; records their sha256 in RUNDIR/extract.json.
"""
import argparse
import hashlib
import json
import os
import posixpath
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

URL = "https://zenodo.org/api/records/19387301/files/paper_figures_dataset.zip/content"
UA = "generic-client/1.0"
NAME = "paper_figures_dataset.zip"
SIZE = 140104139
MD5 = "bd5f1512792f69222df290116392ac3a"
MAX_BYTES = 150_000_000
MAX_UNCOMP_TOTAL = 4_000_000_000
MAX_RATIO = 1000.0


class SameHostRedirect(urllib.request.HTTPRedirectHandler):
    hops = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = urllib.parse.urlparse(newurl).hostname or ""
        SameHostRedirect.hops.append({"code": code, "to_host": host})
        if host != "zenodo.org" or len(SameHostRedirect.hops) > 1:
            raise urllib.error.HTTPError(req.full_url, code, f"redirect to host {host} refused", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_member(zi):
    """Return a list of problems with one member (empty when it is safe to extract)."""
    probs = []
    n = zi.filename
    if n.startswith("/") or n.startswith("\\"):
        probs.append("absolute")
    if "\\" in n:
        probs.append("backslash")
    if len(n) > 1 and n[1] == ":":
        probs.append("drive")
    parts = [p for p in n.split("/") if p]
    if any(p == ".." for p in parts):
        probs.append("dotdot")
    if posixpath.normpath(n).startswith(".."):
        probs.append("escapes")
    mode = (zi.external_attr >> 16) & 0xFFFF
    if mode and stat.S_ISLNK(mode):
        probs.append("symlink")
    if zi.compress_size > 0 and zi.file_size / zi.compress_size > MAX_RATIO:
        probs.append("ratio")
    if zi.flag_bits & 0x1:
        probs.append("encrypted")
    return probs


def listing(zpath):
    rows, total, bad = [], 0, []
    with zipfile.ZipFile(zpath) as z:
        for zi in z.infolist():
            p = check_member(zi)
            total += zi.file_size
            rows.append((zi.filename, zi.file_size, zi.compress_size, zi.is_dir(), ",".join(p)))
            if p:
                bad.append((zi.filename, p))
    return rows, total, bad


def cmd_fetch(a):
    os.makedirs(a.out, exist_ok=True)
    if os.path.exists(a.dest) and os.listdir(a.dest):
        sys.exit(f"destination {a.dest} not empty: refused (one download only)")
    adir = os.path.join(a.dest, "archive")
    os.makedirs(adir, exist_ok=False)
    zpath = os.path.join(adir, NAME)
    opener = urllib.request.build_opener(SameHostRedirect)
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept": "*/*"})
    t0 = time.time()
    md5, sha = hashlib.md5(), hashlib.sha256()
    nbytes = 0
    info = {"url": URL, "user_agent": UA, "dest": zpath}
    try:
        with opener.open(req, timeout=120) as r, open(zpath, "wb") as f:
            info["http_status"] = r.status
            info["final_host"] = urllib.parse.urlparse(r.geturl()).hostname
            info["content_type"] = r.headers.get("Content-Type")
            info["content_length"] = r.headers.get("Content-Length")
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                nbytes += len(chunk)
                if nbytes > MAX_BYTES:
                    raise RuntimeError("body larger than the bound: stopped")
                md5.update(chunk)
                sha.update(chunk)
                f.write(chunk)
    except urllib.error.HTTPError as e:
        info.update({"http_error": e.code, "reason": str(e.reason), "redirects": SameHostRedirect.hops})
        json.dump(info, open(os.path.join(a.out, "fetch.json"), "w"), indent=1)
        print(json.dumps(info, indent=1))
        sys.exit(2)
    info.update({"redirects": SameHostRedirect.hops, "bytes": nbytes, "md5": md5.hexdigest(),
                 "sha256": sha.hexdigest(), "seconds": round(time.time() - t0, 2),
                 "size_matches_record": nbytes == SIZE, "md5_matches_record": md5.hexdigest() == MD5})
    os.chmod(zpath, 0o444)
    ok = info["size_matches_record"] and info["md5_matches_record"]
    if ok:
        rows, total, bad = listing(zpath)
        info.update({"members": len(rows), "files": sum(1 for r in rows if not r[3]),
                     "uncompressed_total": total, "bad_members": bad,
                     "total_within_bound": total <= MAX_UNCOMP_TOTAL})
        with open(os.path.join(a.out, "listing.tsv"), "w") as f:
            f.write("name\tbytes\tcompressed\tis_dir\tproblems\n")
            for r in rows:
                f.write("\t".join(str(x) for x in r) + "\n")
        exts = {}
        for r in rows:
            if not r[3]:
                e = os.path.splitext(r[0])[1].lower() or "(none)"
                exts[e] = exts.get(e, 0) + 1
        info["extensions"] = exts
    json.dump(info, open(os.path.join(a.out, "fetch.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))
    if not ok:
        sys.exit("archive is not what the record says: stop")


def cmd_extract(a):
    os.makedirs(a.out, exist_ok=True)
    zpath = os.path.join(a.dest, "archive", NAME)
    rows, total, bad = listing(zpath)
    if bad or total > MAX_UNCOMP_TOTAL:
        sys.exit(f"archive fails the checks: {bad[:5]} total {total}")
    mdir = os.path.realpath(os.path.join(a.dest, "members"))
    os.makedirs(mdir, exist_ok=True)
    done = []
    with zipfile.ZipFile(zpath) as z:
        names = set(z.namelist())
        for m in a.member:
            if m not in names:
                sys.exit(f"no member {m!r}")
            zi = z.getinfo(m)
            if check_member(zi) or zi.is_dir():
                sys.exit(f"member {m!r} refused")
            target = os.path.realpath(os.path.join(mdir, m))
            if not target.startswith(mdir + os.sep):
                sys.exit(f"member {m!r} would land outside {mdir}")
            if os.path.exists(target):
                done.append({"member": m, "path": target, "sha256": hashlib.sha256(open(target, "rb").read()).hexdigest(),
                             "bytes": os.path.getsize(target), "note": "already extracted"})
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            data = z.read(m)
            with open(target, "wb") as f:
                f.write(data)
            os.chmod(target, 0o444)
            done.append({"member": m, "path": target, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    json.dump({"archive": zpath, "extracted": done}, open(os.path.join(a.out, "extract.json"), "w"), indent=1)
    print(json.dumps(done, indent=1))


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("fetch")
    f.add_argument("--dest", required=True)
    f.add_argument("--out", required=True)
    e = sp.add_parser("extract")
    e.add_argument("--dest", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--member", action="append", required=True)
    a = p.parse_args()
    {"fetch": cmd_fetch, "extract": cmd_extract}[a.cmd](a)


if __name__ == "__main__":
    main()
