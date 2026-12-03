#!/usr/bin/env python3
"""Independent verification harness for @lit-theory deliverables.

Audits:
  1. Presence and authenticity of downloaded arXiv TeX/e-print sources in refs_db/.
  2. Cross-checks every arXiv ID referenced in docs/theory_wellposedness_subcell.md
     and docs/wu_most_benchmarks.md against refs_db/ raw TeX files.
  3. Extracts key equations, parameter tables, grid/particle counts, and theorems
     from the raw TeX sources (Wu & Most 2611.12831, Gavassino papers,
     Velasco-Romero & Teyssier 2604.07339, Dumbser et al., Kehle & Unger, East)
     to enable direct line-by-line human/agent mathematical verification.

Strictly read-only outside tests/.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import tarfile
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
REFS_DB = ROOT / "refs_db"
THEORY_DOC = ROOT / "docs" / "theory_wellposedness_subcell.md"
WU_MOST_DOC = ROOT / "docs" / "wu_most_benchmarks.md"

REQUIRED_ARXIV_IDS = [
    "2611.12831",  # Wu & Most
    "2604.07339",  # Velasco-Romero & Teyssier subcell
    "2307.06629",  # Dumbser et al.
    "2406.15798",  # Dumbser et al.
    "2402.10190",  # Kehle & Unger
    "2511.20567",  # East
]

ARXIV_RE = re.compile(r"(?<!\d)(\d{4}\.\d{4,5})(?:v\d+)?(?!\d)")


def read_tex_from_path(path: Path) -> Dict[str, str]:
    """Return {virtual_name: text} for raw .tex files or tar/gz e-print archives."""
    out: Dict[str, str] = {}
    if path.is_dir():
        for tex in sorted(path.rglob("*.tex")):
            try:
                out[str(tex.relative_to(REFS_DB))] = tex.read_text(errors="replace")
            except OSError:
                pass
        for arc in sorted(path.rglob("*")):
            if arc.is_file() and (
                arc.suffix in {".gz", ".tgz", ".tar"}
                or arc.name.endswith(".tar.gz")
            ):
                out.update(read_tex_from_path(arc))
        return out

    name = str(path.relative_to(REFS_DB)) if path.is_relative_to(REFS_DB) else path.name
    try:
        if tarfile.is_tarfile(path):
            with tarfile.open(path, "r:*") as tf:
                for member in tf.getmembers():
                    if member.isfile() and member.name.endswith(".tex"):
                        f = tf.extractfile(member)
                        if f is not None:
                            out[f"{name}::{member.name}"] = f.read().decode("utf-8", errors="replace")
            return out
    except Exception:
        pass

    if path.suffix == ".gz":
        try:
            with gzip.open(path, "rb") as gf:
                raw = gf.read()
            text = raw.decode("utf-8", errors="replace")
            if "\\documentclass" in text or "\\begin{document}" in text or "\\section" in text:
                out[name] = text
        except Exception:
            pass
    elif path.suffix == ".tex":
        try:
            out[name] = path.read_text(errors="replace")
        except OSError:
            pass
    return out


def discover_refs_db() -> Tuple[Dict[str, List[str]], Dict[str, str], List[str]]:
    """Index all TeX sources in refs_db by arXiv ID and return suspicious files."""
    if not REFS_DB.exists():
        return {}, {}, [f"MISSING directory: {REFS_DB}"]

    tex_blobs = read_tex_from_path(REFS_DB)
    by_id: Dict[str, List[str]] = {}
    suspicious: List[str] = []

    # Check raw files for HTML error stubs / empty files
    for p in sorted(REFS_DB.rglob("*")):
        if not p.is_file():
            continue
        sz = p.stat().st_size
        if sz == 0:
            suspicious.append(f"EMPTY file: {p.relative_to(REFS_DB)}")
            continue
        if p.suffix in {".tex", ".txt", ".html", ".gz", ".tar"}:
            try:
                head = p.read_bytes()[:256]
                if b"<!DOCTYPE html" in head or b"<html" in head.lower() or b"404 Not Found" in head:
                    suspicious.append(f"HTML/404 stub: {p.relative_to(REFS_DB)} ({sz} bytes)")
            except OSError:
                pass

    for vname in sorted(tex_blobs):
        ids = set(ARXIV_RE.findall(vname))
        # Also inspect first 4000 chars of TeX for arXiv id or author keywords
        snippet = tex_blobs[vname][:15000]
        if not ids:
            ids = set(ARXIV_RE.findall(snippet))
        for aid in ids:
            by_id.setdefault(aid, []).append(vname)
        if "gavassino" in vname.lower() or "gavassino" in snippet.lower():
            by_id.setdefault("Gavassino", []).append(vname)

    return by_id, tex_blobs, suspicious


def extract_title_author(tex: str) -> Tuple[str, str]:
    t = re.search(r"\\title(?:\[[^\]]*\])?\{(.*?)\}", tex, re.S)
    a = re.search(r"\\author(?:\[[^\]]*\])?\{(.*?)\}", tex, re.S)
    title = re.sub(r"\s+", " ", t.group(1)).strip()[:180] if t else "<no \\title>"
    author = re.sub(r"\s+", " ", a.group(1)).strip()[:140] if a else "<no \\author>"
    return title, author


def grep_tex_patterns(tex_blobs: Dict[str, str], keys: List[str], patterns: List[str], max_hits: int = 8) -> List[str]:
    hits: List[str] = []
    rx = re.compile("|".join(patterns), re.I)
    for k in keys:
        text = tex_blobs.get(k, "")
        for idx, line in enumerate(text.splitlines(), 1):
            if rx.search(line):
                hits.append(f"{k}:{idx}: {line.strip()[:180]}")
                if len(hits) >= max_hits:
                    return hits
    return hits


def audit_doc(doc_path: Path, by_id: Dict[str, List[str]]) -> Dict:
    res = {"path": str(doc_path), "exists": doc_path.exists()}
    if not doc_path.exists():
        return res
    text = doc_path.read_text(errors="replace")
    cited_ids = sorted(set(ARXIV_RE.findall(text)))
    missing_from_refs = [aid for aid in cited_ids if aid not in by_id]
    res["bytes"] = len(text)
    res["lines"] = len(text.splitlines())
    res["cited_arxiv_ids"] = cited_ids
    res["cited_missing_from_refs_db"] = missing_from_refs
    res["has_equations"] = len(re.findall(r"\$\$|\\begin\{(?:equation|align)", text))
    res["has_gavassino"] = "gavassino" in text.lower()
    res["has_wu_most"] = "2611.12831" in text or "wu" in text.lower()
    res["has_subcell"] = "2604.07339" in text or "subcell" in text.lower()
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    by_id, tex_blobs, suspicious = discover_refs_db()
    missing_req = [aid for aid in REQUIRED_ARXIV_IDS if aid not in by_id]

    papers_summary: Dict[str, Dict] = {}
    for aid, vnames in sorted(by_id.items()):
        entries = []
        for v in vnames[:6]:
            title, author = extract_title_author(tex_blobs[v])
            entries.append({
                "source": v,
                "chars": len(tex_blobs[v]),
                "title": title,
                "author": author,
            })
        papers_summary[aid] = {"count": len(vnames), "samples": entries}

    # Key extraction checks for Wu & Most (2611.12831), Gavassino, and 2604.07339
    extracts = {}
    if "2611.12831" in by_id:
        extracts["wu_most_2611_12831"] = grep_tex_patterns(
            tex_blobs,
            by_id["2611.12831"],
            [r"particle", r"10\^\{?[56]\}?", r"grid|resolution|dx|nx", r"\\begin\{table", r"section\{"],
            max_hits=30,
        )
    if "Gavassino" in by_id:
        extracts["gavassino"] = grep_tex_patterns(
            tex_blobs,
            by_id["Gavassino"],
            [r"information current", r"E\^\\mu|E\^\{?\\mu", r"symmetric hyperbolic", r"causality", r"reduction of order"],
            max_hits=25,
        )
    if "2604.07339" in by_id:
        extracts["subcell_2604_07339"] = grep_tex_patterns(
            tex_blobs,
            by_id["2604.07339"],
            [r"subcell|MOOD|PAD|NAD|DMP|a posteriori|fallback", r"\\section\{"],
            max_hits=25,
        )

    report = {
        "refs_db_exists": REFS_DB.exists(),
        "total_tex_sources": len(tex_blobs),
        "indexed_ids": sorted(by_id.keys()),
        "missing_required_ids": missing_req,
        "gavassino_count": len(by_id.get("Gavassino", [])),
        "suspicious_files": suspicious,
        "papers_summary": papers_summary,
        "theory_doc": audit_doc(THEORY_DOC, by_id),
        "wu_most_doc": audit_doc(WU_MOST_DOC, by_id),
        "key_extracts": extracts,
    }

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2))

    print("=== LIT-THEORY AUDIT SUMMARY ===")
    print(f"refs_db TeX sources indexed: {report['total_tex_sources']}")
    print(f"Indexed arXiv IDs / groups : {report['indexed_ids']}")
    print(f"Missing required arXiv IDs : {report['missing_required_ids']}")
    print(f"Gavassino TeX sources      : {report['gavassino_count']}")
    print(f"Suspicious/stub files      : {len(suspicious)}")
    for s in suspicious[:10]:
        print(f"  [!] {s}")
    for key in ("theory_doc", "wu_most_doc"):
        d = report[key]
        print(f"{key}: exists={d['exists']} lines={d.get('lines', 0)} eqs={d.get('has_equations', 0)} "
              f"cited={len(d.get('cited_arxiv_ids', []))} missing_in_refs_db={d.get('cited_missing_from_refs_db', [])}")

    ok = (
        report["refs_db_exists"]
        and not missing_req
        and report["gavassino_count"] >= 2
        and not suspicious
        and report["theory_doc"]["exists"]
        and report["wu_most_doc"]["exists"]
    )
    print(f"PRELIMINARY STRUCTURAL CHECK: {'PASS' if ok else 'NEEDS REVIEW / INCOMPLETE'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
