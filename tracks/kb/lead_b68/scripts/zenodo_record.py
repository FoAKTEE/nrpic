#!/usr/bin/env python3
"""Fetch ONE public metadata record (description and file list only) and list it.

kb lead batch 68, decision 0078 item 3: the record of the data package that arXiv:2604.03628
names at main.tex L614 (bib key Caravano:2026data, doi 10.5281/zenodo.19387301, main.bib L912-920).
One plain GET of the record's JSON metadata; no file of the package is downloaded; no redirect is
followed; the request carries a generic client string and nothing of the user or the project. The
response is untrusted data: saved as bytes into the run directory (a new empty directory outside
the tracked paths), parsed as JSON by this script (which lives outside that directory), never
executed. Output: record.json (raw), files.tsv (key, size, checksum), description.txt (the
record's description with tags stripped), summary.json.
"""
import argparse
import hashlib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request

URL = "https://zenodo.org/api/records/19387301"
UA = "generic-client/1.0"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, f"redirect to {newurl} refused", headers, fp)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if os.listdir(a.out) and set(os.listdir(a.out)) - {"run.log", ".nrpic"}:
        sys.exit("output directory not empty")
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with opener.open(req, timeout=60) as r:
            code = r.status
            body = r.read(20_000_000)
    except urllib.error.HTTPError as e:
        print(json.dumps({"url": URL, "http_error": e.code, "reason": str(e.reason)}))
        sys.exit(2)
    raw = os.path.join(a.out, "record.json")
    with open(raw, "wb") as f:
        f.write(body)
    rec = json.loads(body.decode("utf-8"))
    files = rec.get("files") or []
    rows = []
    for fe in files:
        key = fe.get("key") or fe.get("filename")
        size = fe.get("size") or fe.get("filesize")
        rows.append((str(key), int(size) if size is not None else -1, str(fe.get("checksum", ""))))
    with open(os.path.join(a.out, "files.tsv"), "w") as f:
        f.write("key\tsize_bytes\tchecksum\n")
        for k, s, c in rows:
            f.write(f"{k}\t{s}\t{c}\n")
    md = rec.get("metadata", {})
    desc = md.get("description", "") or ""
    text = html.unescape(re.sub(r"<[^>]+>", " ", desc))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s*\n\s*", "\n", text).strip()
    with open(os.path.join(a.out, "description.txt"), "w") as f:
        f.write(text + "\n")
    summary = {
        "url": URL, "user_agent": UA, "http_status": code,
        "sha256_record_json": hashlib.sha256(body).hexdigest(), "bytes": len(body),
        "title": md.get("title"), "doi": rec.get("doi") or md.get("doi"),
        "publication_date": md.get("publication_date"), "version": md.get("version"),
        "license": (md.get("license") or {}).get("id") if isinstance(md.get("license"), dict) else md.get("license"),
        "n_files": len(rows), "total_bytes": sum(s for _, s, _ in rows if s >= 0),
        "files": [{"key": k, "size_bytes": s} for k, s, _ in rows],
    }
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))
    print("--- description ---")
    print(text[:6000])


if __name__ == "__main__":
    main()
