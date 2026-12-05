#!/usr/bin/env bash
# Compile the PRX note and the technical record with the TeX Live under /projects (installed 2026-12-04,
# Delta journal entry 47). Run on a compute node (processor lane), not on the login node:
#   srun --jobid=$LANE_cpuint --overlap -N1 -n1 -c 2 --mem=4g tracks/orch/delta/pbh/build_papers.sh [note|techpaper|all]
# PDFs and auxiliary files go to <paper>/build/ (ignored by git); the log's warnings summary to stdout.
set -uo pipefail
export PATH=/projects/bfvt/hwang57/tex/texlive/bin/x86_64-linux:$PATH
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); rc=0
for p in ${1:-all}; do
  [[ $p == all ]] && set -- note techpaper || set -- "$p"
  for d in "$@"; do
    ( cd "$here/$d" && mkdir -p build && BIBINPUTS="$here/$d:$here/note:" latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex > build/latexmk.out 2>&1 )
    r=$?; rc=$((rc | r))
    echo "== $d: exit $r; $(ls -la "$here/$d/build/main.pdf" 2>/dev/null | awk '{print $5" bytes"}')"
    grep -E "^! |Undefined|undefined|Warning: (Citation|Reference)|multiply" "$here/$d/build/main.log" 2>/dev/null | sort | uniq -c | sort -rn | head -15
  done
done
exit $rc
