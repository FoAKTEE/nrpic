#!/usr/bin/env python3
"""Download arXiv metadata (via /abs/) and LaTeX e-print sources (via /e-print/) into refs_db/."""

from __future__ import annotations

import gzip
import html
import io
import json
import re
import tarfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UA = "Mozilla/5.0 (X11; Linux x86_64) academic-nrpic-research/1.0"

PAPERS: list[tuple[str, str]] = [
    # (a) Wu & Most
    ("2611.12831", "wu_most_nrpic"),
    # (b) Lorenzo Gavassino: thermodynamic stability -> causality, information current,
    #     symmetric hyperbolicity, dispersion relations, EFT initial-data reduction of order,
    #     relativistic Boltzmann & diffusion fluctuations
    ("2105.14621", "gavassino_thermo_stability_causality"),
    ("2111.05254", "gavassino_dissipation_causality"),
    ("2207.14778", "gavassino_symhyp_quasihydro"),
    ("2210.05067", "gavassino_linear_symhyp"),
    ("2301.06651", "gavassino_bounds_transport"),
    ("2307.05987", "gavassino_dispersion_causality"),
    ("2309.00512", "gavassino_hydro_fluctuations_info_current"),
    ("2309.11703", "gavassino_classical_dispersion"),
    ("2401.13852", "gavassino_first_order_info_current"),
    ("2404.12327", "gavassino_gapless_kinetic"),
    ("2405.10878", "gavassino_stochastic_kinetic"),
    ("2501.12543", "gavassino_causal_bulk_viscosity"),
    ("2601.19464", "gavassino_diffusion_special_relativity"),
    ("2602.14541", "gavassino_eft_initial_data_reduction"),
    ("2604.07031", "gavassino_acausal_from_causal"),
    # (c) A posteriori subcell limiting / MOOD in hydrodynamics, Navier-Stokes, GR
    ("2209.06597", "velasco_romero_teyssier_part1"),
    ("2405.11063", "velasco_romero_teyssier_part2"),
    ("2604.07339", "velasco_romero_teyssier_part3"),
    ("2307.06629", "dumbser_subcell_1"),
    ("2406.15798", "dumbser_subcell_2"),
    # (d) Extremal black hole formation
    ("2402.10190", "kehle_unger_extremal"),
    ("2511.20567", "east_extremal"),
]


def http_get(url: str, retries: int = 4, sleep_base: float = 2.5) -> bytes:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 404:
                raise
            wait = sleep_base * (2**attempt)
            print(f"[warn] HTTP {e.code} for {url}, retrying in {wait:.1f}s...", flush=True)
            time.sleep(wait)
        except Exception as e:
            last_err = e
            wait = sleep_base * (2**attempt)
            print(f"[warn] Error {e} for {url}, retrying in {wait:.1f}s...", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"Failed GET {url}: {last_err}")


def parse_abs_html(arxiv_id: str, raw_html: bytes) -> dict:
    text = raw_html.decode("utf-8", errors="replace")

    def meta_all(name: str) -> list[str]:
        pat = re.compile(
            rf'<meta\s+name="{re.escape(name)}"\s+content="([^"]*)"',
            re.IGNORECASE,
        )
        return [html.unescape(m.group(1)).strip() for m in pat.finditer(text)]

    titles = meta_all("citation_title")
    authors = meta_all("citation_author")
    dates = meta_all("citation_date")
    online_dates = meta_all("citation_online_date")
    dois = meta_all("citation_doi")
    m_abs = re.search(
        r'<blockquote class="abstract mathjax">\s*<span class="descriptor">Abstract:</span>(.*?)</blockquote>',
        text,
        re.DOTALL | re.IGNORECASE,
    )
    abstract = ""
    if m_abs:
        abstract = re.sub(r"<[^>]+>", " ", html.unescape(m_abs.group(1)))
        abstract = re.sub(r"\s+", " ", abstract).strip()

    m_jref = re.search(
        r'<td class="tablecell jref">(.*?)</td>', text, re.DOTALL | re.IGNORECASE
    )
    jref = ""
    if m_jref:
        jref = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(m_jref.group(1)))).strip()

    m_subj = re.search(
        r'<td class="tablecell subjects">(.*?)</td>', text, re.DOTALL | re.IGNORECASE
    )
    subjects = ""
    if m_subj:
        subjects = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(m_subj.group(1)))).strip()

    return {
        "id": arxiv_id,
        "title": titles[0] if titles else "",
        "authors": authors,
        "date": dates[0] if dates else "",
        "online_date": online_dates[0] if online_dates else "",
        "doi": dois[0] if dois else "",
        "journal_ref": jref,
        "subjects": subjects,
        "abstract": abstract,
    }


def extract_eprint(raw_bytes: bytes, src_dir: Path) -> tuple[str, list[str]]:
    src_dir.mkdir(parents=True, exist_ok=True)
    # 1. Try tar (gzip, bzip2, xz, or uncompressed)
    try:
        with tarfile.open(fileobj=io.BytesIO(raw_bytes), mode="r:*") as tf:
            members = []
            for m in tf.getmembers():
                target = (src_dir / m.name).resolve()
                if not str(target).startswith(str(src_dir.resolve())):
                    continue
                if m.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                elif m.isfile():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    fobj = tf.extractfile(m)
                    if fobj is not None:
                        target.write_bytes(fobj.read())
                        members.append(m.name)
            return "tar", sorted(members)
    except tarfile.TarError:
        pass

    # 2. Check PDF header
    if raw_bytes[:5] == b"%PDF-":
        (src_dir / "paper.pdf").write_bytes(raw_bytes)
        return "pdf", ["paper.pdf"]

    # 3. Try single gzipped TeX or PDF
    if raw_bytes[:2] == b"\x1f\x8b":
        try:
            decomp = gzip.decompress(raw_bytes)
            if decomp[:5] == b"%PDF-":
                (src_dir / "paper.pdf").write_bytes(decomp)
                return "gz-pdf", ["paper.pdf"]
            (src_dir / "main.tex").write_bytes(decomp)
            return "gz-tex", ["main.tex"]
        except Exception:
            pass

    # 4. Plain TeX
    (src_dir / "main.tex").write_bytes(raw_bytes)
    return "plain-tex", ["main.tex"]


def fetch_one(arxiv_id: str, tag: str) -> dict:
    safe_dir = ROOT / f"arxiv_{arxiv_id.replace('/', '_')}"
    src_dir = safe_dir / "src"
    meta_path = safe_dir / "metadata.json"
    if meta_path.exists() and src_dir.exists() and any(src_dir.iterdir()):
        info = json.loads(meta_path.read_text())
        print(f"[skip] {arxiv_id} ({tag}): {info.get('metadata', {}).get('title', '')[:70]}", flush=True)
        return info

    safe_dir.mkdir(parents=True, exist_ok=True)
    # 1. Fetch abs HTML
    abs_url = f"https://arxiv.org/abs/{arxiv_id}"
    abs_bytes = http_get(abs_url)
    meta = parse_abs_html(arxiv_id, abs_bytes)
    time.sleep(1.2)

    # 2. Fetch e-print source
    ep_url = f"https://arxiv.org/e-print/{arxiv_id}"
    raw = http_get(ep_url)
    (safe_dir / "eprint.bin").write_bytes(raw)
    kind, files = extract_eprint(raw, src_dir)
    tex_files = [f for f in files if f.lower().endswith(".tex")]
    bib_files = [f for f in files if f.lower().endswith((".bib", ".bbl"))]
    info = {
        "id": arxiv_id,
        "tag": tag,
        "format": kind,
        "bytes": len(raw),
        "file_count": len(files),
        "tex_files": tex_files,
        "bib_files": bib_files,
        "files": files[:200],
        "metadata": meta,
    }
    meta_path.write_text(json.dumps(info, indent=2))
    print(
        f"[ok] {arxiv_id} ({tag}) | {kind} | {len(raw)//1024} KiB | tex={tex_files} | {meta['title'][:75]}",
        flush=True,
    )
    time.sleep(1.5)
    return info


def main() -> None:
    manifest = {}
    errors = {}
    for arxiv_id, tag in PAPERS:
        try:
            manifest[arxiv_id] = fetch_one(arxiv_id, tag)
        except Exception as exc:
            errors[arxiv_id] = str(exc)
            print(f"[FAIL] {arxiv_id} ({tag}): {exc}", flush=True)

    out = {"downloaded": manifest, "errors": errors}
    (ROOT / "manifest.json").write_text(json.dumps(out, indent=2))
    print(f"\n=== SUMMARY: {len(manifest)}/{len(PAPERS)} downloaded, {len(errors)} errors ===", flush=True)
    for pid, info in manifest.items():
        m = info["metadata"]
        print(f"  {pid:10s} | {m.get('date',''):10s} | {info['format']:9s} | {m.get('title','')}")
    if errors:
        print("=== ERRORS ===")
        for pid, msg in errors.items():
            print(f"  {pid}: {msg}")


if __name__ == "__main__":
    main()
