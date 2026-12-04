#!/usr/bin/env bash
# Port check of release core-v0.14 on Delta (journal entry 40): with the multi-rank option absent the
# release says every output keeps the bytes of core-v0.13. Runs the v13 and v14 builds of this checkout
# (serial processor builds, same compiler and flags) on the same decks and compares every output file.
#
#   v14_bytes.sh <outdir>          REF_EXE (v13) and NEW_EXE (v14) override the executables.
#
# Decks (from the repository root): the clone check's two (adm_mass_puncture; sr_stochastic_draws,
# 8 cycles) and the M1 production deck at P_max = 1e-2, 128^3, 2 cycles (the program's own deck:
# independent draws, table potential, mode file). Writes <outdir>/RESULT and the verdict. Removes nothing.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd)
home=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd); cd "$home"
ref=${REF_EXE:-$home/.work/build_cpu_v13/src/athena}; new=${NEW_EXE:-$home/.work/build_cpu_v14/src/athena}
ulimit -c 0
{ echo "ref $ref $(sha256sum < "$ref" | cut -c1-16)"; echo "new $new $(sha256sum < "$new" | cut -c1-16)"; } > "$out/RESULT"
run() {  # <label> <here|root> <deck relative to the repository> [athena args]
  # here: run from the deck's directory (decks under problems/ name their mode files relative to it, as
  # in clone_check.sh); root: from the repository root (the M1 decks name theirs relative to the root)
  local label=$1 where=$2 deck=$3; shift 3
  for side in ref new; do
    local exe=$ref; [[ $side == new ]] && exe=$new
    mkdir -p "$out/$label/$side"
    if [[ $where == here ]]; then
      ( cd "$(dirname "$deck")" && "$exe" -i "$(basename "$deck")" -d "$out/$label/$side" "$@" )
    else "$exe" -i "$deck" -d "$out/$label/$side" "$@"; fi > "$out/$label/$side.log" 2>&1 \
      || echo "$label $side: exit status $?" >> "$out/RESULT"
  done
  local n=0 bad=0 f
  while IFS= read -r f; do
    n=$((n+1))
    if cmp -s "$out/$label/ref/$f" "$out/$label/new/$f"; then echo "$label identical $f"
    else bad=$((bad+1)); echo "$label DIFFERS   $f"; fi
  done < <(cd "$out/$label/ref" && find . -type f | sort) >> "$out/RESULT"
  local m; m=$(cd "$out/$label/new" && find . -type f | wc -l)
  echo "$label: $n files of v13, $m of v14, $bad differ" >> "$out/RESULT"
  [[ $bad -eq 0 && $n -gt 0 && $n -eq $m ]]
}
ok=1
run adm here problems/tests/adm_mass_puncture.athinput || ok=0
run sf  here problems/scalar/sr_stochastic_draws.athinput time/nlim=8 || ok=0
run m1  root tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p1e-2_n128.athinput time/nlim=2 || ok=0
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$out/RESULT"; else echo "VERDICT: FAILS" >> "$out/RESULT"; fi
grep -c identical "$out/RESULT" | sed 's/^/identical files: /'; tail -n 4 "$out/RESULT"
[[ $ok -eq 1 ]]
