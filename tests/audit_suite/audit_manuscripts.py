#!/usr/bin/env python3
"""Independent read-only manuscript & PDF typography audit harness.

Copies each target manuscript directory into an isolated scratch workspace inside
tests/audit_suite/_paper_tmp/ so the source manuscript directories are NEVER modified,
runs check_manuscript.py --main main.tex --compile (plus --all-negations), compiles
supplement.tex if present, checks LaTeX logs for overfull/undefined warnings, checks
figure scripts for cz-figure-style compliance (frameon=False, no bbox/framealpha,
no panel letters), renders every PDF page via PyMuPDF (fitz) to PNG for visual
inspection, and measures exact typeset caption line counts (must be <= 5 lines).

Run strictly on Slurm (e.g., srun -p highmem --cpus-per-task=4 --mem=16G).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
CHECKER = Path("/home/schmidt/ssci-haiyangw/.gemini/config/skills/paper-writing/scripts/check_manuscript.py")
SCRATCH = ROOT / "tests" / "audit_suite" / "_paper_tmp"

DEFAULT_PAPERS = [
    "covariant_gr_variational_paper",
    "extremal_bh_formation_paper",
]


def run_cmd(cmd: List[str], cwd: Path) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def parse_latex_log(log_path: Path) -> Dict:
    if not log_path.exists():
        return {"exists": False}
    text = log_path.read_text(errors="replace")
    overfull = re.findall(r"Overfull \\[hv]box.*", text)
    undef_ref = re.findall(r"LaTeX Warning: Reference .* undefined.*", text)
    undef_cite = re.findall(r"LaTeX Warning: Citation .* undefined.*", text)
    mult_lbl = re.findall(r"LaTeX Warning: Label .* multiply defined.*", text)
    missing_fig = re.findall(r"LaTeX Error: File .* not found.*", text)
    return {
        "exists": True,
        "overfull_count": len(overfull),
        "overfull_samples": overfull[:15],
        "undefined_ref_count": len(undef_ref),
        "undefined_refs": undef_ref[:15],
        "undefined_cite_count": len(undef_cite),
        "undefined_cites": undef_cite[:15],
        "multiply_defined_labels": mult_lbl[:15],
        "missing_files": missing_fig[:15],
    }


def inspect_pdf_pages_and_captions(pdf_path: Path, out_dir: Path, dpi: int = 180) -> Dict:
    """Render every page to PNG and measure typeset line counts of every FIG. caption."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return {"error": "PyMuPDF (fitz) not installed in current python"}

    if not pdf_path.exists():
        return {"error": f"PDF missing: {pdf_path}"}

    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    pages_png: List[str] = []
    captions: List[Dict] = []

    caption_start_re = re.compile(r"^(?:FIG\.|Figure)\s*\d+[\.:]", re.I)

    for pno in range(len(doc)):
        page = doc[pno]
        pix = page.get_pixmap(dpi=dpi)
        png_path = out_dir / f"page_{pno + 1:02d}.png"
        pix.save(str(png_path))
        pages_png.append(str(png_path))

        # Inspect text blocks for captions and count distinct visual lines
        d = page.get_text("dict")
        for blk in d.get("blocks", []):
            if blk.get("type", -1) != 0:
                continue
            lines = blk.get("lines", [])
            if not lines:
                continue
            full_text = " ".join(
                "".join(sp.get("text", "") for sp in ln.get("spans", []))
                for ln in lines
            ).strip()
            if caption_start_re.match(full_text):
                # Group lines by rounded y0 baseline (within 2.5 pt) so inline superscripts
                # or subscripts don't inflate the visual line count
                y_centers = sorted(round(0.5 * (ln["bbox"][1] + ln["bbox"][3]), 1) for ln in lines)
                merged_y: List[float] = []
                for yc in y_centers:
                    if not merged_y or abs(yc - merged_y[-1]) > 4.0:
                        merged_y.append(yc)
                n_visual_lines = len(merged_y)
                captions.append({
                    "page": pno + 1,
                    "visual_lines": n_visual_lines,
                    "exceeds_5_lines": n_visual_lines > 5,
                    "bbox": [round(v, 1) for v in blk["bbox"]],
                    "text_head": full_text[:180],
                })

    doc.close()
    return {
        "page_count": len(pages_png),
        "pages_png": pages_png,
        "captions": captions,
        "captions_over_5_lines": [c for c in captions if c["exceeds_5_lines"]],
    }


def audit_figure_scripts(scripts_dir: Path) -> Dict:
    """Check figure scripts for cz-figure-style rules, portability (no scratch paths), and zero forbidden words."""
    if not scripts_dir.exists():
        return {"exists": False, "scripts": []}
    issues = []
    checked = []
    forbid_re = re.compile(r"(/weka/|/scratch/|gb211|\bB200\b|\bH100\b|\bA100\b|\bGPU\b|\bCUDA\b|nvidia)", re.I)
    for py in sorted(scripts_dir.glob("*.py")):
        checked.append(py.name)
        text = py.read_text(errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            m_forb = forbid_re.search(line)
            if m_forb:
                issues.append(f"{py.name}:{lineno}: forbidden/non-portable token '{m_forb.group(0)}'")
            if stripped.startswith("#"):
                continue
            if re.search(r"frameon\s*=\s*True", stripped):
                issues.append(f"{py.name}:{lineno}: frameon=True")
            if re.search(r"\bframealpha\s*=", stripped):
                issues.append(f"{py.name}:{lineno}: framealpha used")
            if re.search(r"\bbbox\s*=\s*dict|\bbbox\s*=\s*\{", stripped):
                issues.append(f"{py.name}:{lineno}: bbox on text/annotation")
            if re.search(r"\.legend\(", stripped) and "frameon=False" not in stripped:
                if "legend.frameon" not in text and "cz_style" not in text and "apply_cz_style" not in text:
                    issues.append(f"{py.name}:{lineno}: legend() without frameon=False or rcParams")
    return {"exists": True, "scripts": checked, "issues": issues}


def audit_one_paper(paper_name: str) -> Dict:
    src_root = ROOT / paper_name
    if not src_root.exists():
        return {"paper": paper_name, "error": f"Directory not found: {src_root}"}

    dst_root = SCRATCH / paper_name
    if dst_root.exists():
        shutil.rmtree(dst_root)
    dst_root.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src_root, dst_root, ignore=shutil.ignore_patterns("scratch_pages", "*.aux", "*.bbl", "*.blg", "*.fdb_latexmk", "*.fls", "*.out", "*.toc"))

    paper_dir = dst_root / "paper"
    if not (paper_dir / "main.tex").exists():
        return {"paper": paper_name, "error": f"main.tex not found in {paper_dir}"}

    # 1. Run check_manuscript.py --main main.tex --compile
    rc_main, out_main, err_main = run_cmd(
        [sys.executable, str(CHECKER), "--main", "main.tex", "--compile"],
        cwd=paper_dir,
    )
    # 2. Run --all-negations (non-compiling fast scan)
    rc_neg, out_neg, err_neg = run_cmd(
        [sys.executable, str(CHECKER), "--main", "main.tex", "--all-negations"],
        cwd=paper_dir,
    )

    # Parse candidate summary line from check_manuscript.py
    summary_lines = [ln for ln in out_main.splitlines() if "candidate" in ln.lower() or "passed" in ln.lower() or "summary" in ln.lower() or "==" in ln]
    main_log = parse_latex_log(paper_dir / "main.log")

    # 3. Compile & check supplement.tex if present via check_manuscript.py --compile
    supp_res = {"exists": False}
    if (paper_dir / "supplement.tex").exists():
        rc_s, out_s, err_s = run_cmd(
            [sys.executable, str(CHECKER), "--main", "supplement.tex", "--compile"],
            cwd=paper_dir,
        )
        supp_res = {
            "exists": True,
            "returncode": rc_s,
            "log": parse_latex_log(paper_dir / "supplement.log"),
            "stdout_tail": out_s.splitlines()[-25:],
        }
        (SCRATCH / f"pages_{paper_name}").mkdir(parents=True, exist_ok=True)
        (SCRATCH / f"pages_{paper_name}" / "check_manuscript_supp.txt").write_text(out_s + "\n--- STDERR ---\n" + err_s)

    # 4. Render pages and measure caption lines
    pages_dir = SCRATCH / f"pages_{paper_name}"
    if pages_dir.exists():
        shutil.rmtree(pages_dir)
    main_pdf_audit = inspect_pdf_pages_and_captions(paper_dir / "main.pdf", pages_dir / "main")
    supp_pdf_audit = {}
    if (paper_dir / "supplement.pdf").exists():
        supp_pdf_audit = inspect_pdf_pages_and_captions(paper_dir / "supplement.pdf", pages_dir / "supplement", dpi=140)

    # 5. Audit figure scripts
    fig_scripts = audit_figure_scripts(paper_dir / "scripts")

    # Save full checker text outputs for reference
    (pages_dir / "check_manuscript_main.txt").write_text(out_main + "\n--- STDERR ---\n" + err_main)
    (pages_dir / "check_manuscript_negations.txt").write_text(out_neg + "\n--- STDERR ---\n" + err_neg)

    # Determine pass/fail
    hits_match = re.search(r"(\d+)\s+candidates?\s+across", out_main)
    zero_candidates = ("0 of " in out_main) or (hits_match is not None and int(hits_match.group(1)) == 0)
    passed = (
        rc_main == 0
        and zero_candidates
        and main_log.get("overfull_count", 1) == 0
        and main_log.get("undefined_ref_count", 1) == 0
        and main_log.get("undefined_cite_count", 1) == 0
        and len(main_log.get("missing_files", [])) == 0
        and len(main_pdf_audit.get("captions_over_5_lines", [])) == 0
        and len(fig_scripts.get("issues", [])) == 0
    )

    return {
        "paper": paper_name,
        "passed_automated_checks": passed,
        "checker_returncode": rc_main,
        "checker_summary_lines": summary_lines[-10:],
        "checker_stdout_tail": out_main.splitlines()[-35:],
        "main_log": main_log,
        "supplement": supp_res,
        "main_pdf_audit": main_pdf_audit,
        "supplement_pdf_audit": {
            "page_count": supp_pdf_audit.get("page_count", 0),
            "captions_over_5_lines": supp_pdf_audit.get("captions_over_5_lines", []),
        },
        "figure_scripts_audit": fig_scripts,
        "rendered_pages_dir": str(pages_dir),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--papers", nargs="+", default=DEFAULT_PAPERS)
    ap.add_argument("--json-out", type=Path, default=SCRATCH / "manuscript_audit_report.json")
    args = ap.parse_args()

    results = {}
    all_ok = True
    for p in args.papers:
        res = audit_one_paper(p)
        results[p] = res
        ok = res.get("passed_automated_checks", False)
        all_ok = all_ok and ok
        print(f"\n=== MANUSCRIPT AUDIT: {p} ===")
        if "error" in res:
            print(f"  ERROR: {res['error']}")
            continue
        print(f"  checker_rc={res['checker_returncode']}  automated_pass={ok}")
        for ln in res["checker_summary_lines"]:
            print(f"    {ln}")
        ml = res["main_log"]
        print(f"  main.log: overfull={ml.get('overfull_count')} undef_ref={ml.get('undefined_ref_count')} "
              f"undef_cite={ml.get('undefined_cite_count')} missing_files={len(ml.get('missing_files', []))}")
        pa = res["main_pdf_audit"]
        print(f"  main.pdf: {pa.get('page_count')} pages; {len(pa.get('captions', []))} captions detected; "
              f"over_5_lines={len(pa.get('captions_over_5_lines', []))}")
        for c in pa.get("captions", []):
            flag = " [EXCEEDS 5!]" if c["exceeds_5_lines"] else ""
            print(f"    p.{c['page']}: {c['visual_lines']} lines{flag} — {c['text_head'][:90]}")
        fs = res["figure_scripts_audit"]
        print(f"  figure scripts ({len(fs.get('scripts', []))}): {len(fs.get('issues', []))} style issues")
        for iss in fs.get("issues", [])[:10]:
            print(f"    [!] {iss}")
        print(f"  rendered PNGs -> {res['rendered_pages_dir']}")

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(results, indent=2))
    print(f"\nSaved full JSON report to {args.json_out}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
