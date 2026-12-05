# The PRX manuscript (`note/`) and its records

- `note/` holds only the paper's inputs: `main.tex`, `refs.bib`, `Makefile`, and later figures and their
  scripts (paper-writing skill 7.1; `note/build/` is ignored).
- Records live here, one level up, never in the manuscript (skill 7.5): `WRITING_GUIDE.md` and
  `NOTATION.md` (the per-paper layer, read automatically by the skill's checker), `notes/story.md` (the
  story, the 300- and 1000-word versions, the reviewer reports), `ledger.md` (the registered run behind
  every number), and `techpaper/` (the technical record, which may name runs and machines).
- Program rules still hold: every number in the manuscript comes from a registered run named in
  `ledger.md`; a result enters only after a second agent has checked it; `\tbd{...}` marks what is not yet
  obtained; "first" is not written before the knowledge-base checks K1-K4 come back and the user has read
  them; references added from memory carry "to verify" in `refs.bib` until checked at their source.
- Build on a compute node: `srun --jobid=$LANE_cpuint --overlap -N1 -n1 -c 2 --mem=4g
  tracks/orch/delta/pbh/build_papers.sh note` (TeX Live under `/projects/bfvt/hwang57/tex`).
- Checks before a commit (skill Sec. 8), from `note/`:
  `python3 <skill>/scripts/check_manuscript.py --main main.tex`, where `<skill>` is the `paper-writing/` directory unpacked from `/u/hwang57/paper-writing-emri.skill` (a zip archive); then look at the rendered pages.
