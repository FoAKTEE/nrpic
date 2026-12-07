# Final Manuscript Audit Report — 2026-12-07

**Paper:** *High-order symplectic integration and metric-conservative deposition for general-relativistic kinetic theory*  
**Directory:** `gr_highorder_pic_paper/`  
**Stage 7 Commit:** `73512047` (branch `feat/gr-lagrangian-vlasov`)

## 1. Automated Craft & Consistency Checks (`/paper-writing`)

Command run from `paper/`:
```bash
python3 check_manuscript.py --main main.tex --guide ../WRITING_GUIDE.md --notation ../NOTATION.md --scripts 'scripts/*.py'
```
- **Scope scanned:** `main.tex` + 9 section/appendix input files + 13 figure scripts (`scripts/*.py`).
- **Result:** **0 of 24 checks have candidates** (zero equation-density/block-length issues, zero inline non-definitional relations, zero boxed equations, zero `%` signs, zero main-text tables, zero abstract math/Unicode, zero AI-cliche/hype/announcer/participial-tail flags, zero local-file/hardware/commit leaks, zero forbidden internal names, zero framed legends, zero caption-length flags).

## 2. Compilation & Rendered PDF Inspection (`tectonic`)

- `paper/main.pdf`: **27 pages**, `main.log` **100% CLEAN** (0 overfull hboxes, 0 undefined references/citations, 0 errors).
- `paper/supplement.pdf`: **2 pages**, `supplement.log` **100% CLEAN** (0 overfull hboxes, 0 undefined references/citations, 0 errors).
- **Verified figure caption line counts (Rule 9.1 cap: 5 typeset lines):**
  - `FIG. 1` (p. 4): 5 lines (`fig_cycle.pdf`)
  - `FIG. 2` (p. 7): 3 lines (`fig_method_pusher_interp.pdf`)
  - `FIG. 3` (p. 10): 3 lines (`fig_method_backreaction.pdf`)
  - `FIG. 4` (p. 12): 3 lines (`fig_kerr_strong_orbits.pdf`)
  - `FIG. 5` (p. 13): 3 lines (`fig_kerr_lightring.pdf`)
  - `FIG. 6` (p. 14): 4 lines (`fig_kerr_quintic_mesh.pdf`)
  - `FIG. 7` (p. 16): 4 lines (`fig_filter_coupling_verify.pdf`)
  - `FIG. 8` (p. 17): 4 lines (`fig_multirate_speedup.pdf`)
  - `FIG. 9` (p. 18): 3 lines (`fig_prolate_spindle.pdf`)
  - `FIG. 10` (p. 19): 4 lines (`fig_st_clusters.pdf`)
  - `FIG. 11` (p. 20): 3 lines (`fig_binary_cluster.pdf`)
  - `FIG. 12` (p. 22): 4 lines (`fig_bh_backreaction.pdf`)
  - `FIG. 13` (p. 23): 4 lines (`fig_baseline_vs_highorder.pdf`)
- Updated figure PNGs and rendered PDF pages inspected visually for tick/label clarity, caption length, equation wrapping, and `cz-figure-style` compliance.

## 3. Peer Review & Sec. 10.2 Voice-Pass Summary

- **Stage 2 Story Reviews (`notes/2026-12-07_story_reviews.md`):** Two independent graduate-student reviews addressed prior to drafting (concrete failure hook, PIC-to-GR dictionary, physical intuition for spacetime subcycling and $C^2$ face-gradient continuity, zero mention of tetrad/Boris pushers).
- **Stage 7 PRX Voice Edit:** Corrected physics phrasing in `conclusions.tex` (`harmonic conductance vanishes` -> `harmonic face flux vanishes`), trimmed `FIG. 1` and `FIG. 3` captions to <= 5 typeset lines, removed pleonasms (`massless photons`, `massless null`, `null light rings`), distinguished Kerr `light-ring`/`spherical photon-shell` geometry, replaced hype verbs (`unlocking` -> `permits`, `shatters` -> `removes`), removed mis-cited Guiding Center--Boris entry (`Bacchini:2020cze`), and fixed table widths in Appendix B and `supplement.tex`.

## 4. Scope Isolation Verification (Zero Spacetime DGREM / Zero Collisional MFM)

- Verified **zero** occurrences of `DGREM`, `Boris` (excluding author given name Boris Daszuta in the AthenaK Z4c citation), `orthonormal tetrad`, `gravito-EM`, `Hopkins`, `MFM`, `AP-MFM`, `Cell-BGK`, or `Synge` across `main.tex`, `supplement.tex`, `sections/*.tex`, `references.bib`, and all 13 `scripts/*.py`.
- Removed internal iteration tags (`iter3`/`iter4`/`iter5`) from dataset filenames (`filter_curves.npz`, `quintic_kerr_diag.npz`, `stage_coupling_curves.npz`, `multirate_pareto_curves.npz`).
- Author metadata (`\orcidlink`, email, TAPIR/IQIM Caltech affiliation) matches latest Overleaf commit `cb1db75`.
- Standalone Overleaf staging branch `split-highorder-alone` created locally inside `.git/overleaf_prx` (fast-forwarded from `origin/main` `cb1db75`), verified via standalone `tectonic` compilation, and left unpushed for user approval (Rule 7.4).
