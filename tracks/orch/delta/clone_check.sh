#!/usr/bin/env bash
# Is the tag self-contained? Build the serial processor executable from a FRESH CLONE of the
# handoff tag and compare its outputs with those of the release executable of this machine.
#
#   clone_check.sh <outdir> [tag]
#
# Needs: network access to the remote, the Kokkos clone of the main checkout (by reference),
# the release executable of the main checkout (REF_EXE, default .work/build_cpu_v14/src/athena).
# JOBS (default 6).
# Writes <outdir>/RESULT (one line per compared file, then the verdict). Removes nothing.
set -euo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); tag=${2:-delta-handoff-v0.14}
home=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
ref=${REF_EXE:-$home/.work/build_cpu_v14/src/athena}
[[ -x $ref ]] || { echo "no release executable: $ref" >&2; exit 2; }
git clone -q --branch "$tag" --depth 1 "$(git -C "$home" remote get-url origin)" "$out/clone"
git -C "$out/clone" submodule update -q --init --reference "$home/athenak/kokkos" athenak/kokkos
( cd "$out/clone" && git log -1 --format='clone at %H' && git status --short | wc -l ) > "$out/RESULT"
JOBS=${JOBS:-6} "$out/clone/scripts/build_cpu.sh" "$out/build_cpu" > "$out/build.out" 2>&1
new=$out/build_cpu/src/athena
run() {  # <label> <deck relative to the clone> [athena args]
  local label=$1 deck=$2; shift 2
  for side in ref new; do
    local exe=$ref; [[ $side == new ]] && exe=$new
    mkdir -p "$out/$label/$side"
    ( cd "$out/clone/$(dirname "$deck")" && "$exe" -i "$(basename "$deck")" -d "$out/$label/$side" "$@" ) \
      > "$out/$label/$side.log" 2>&1 || echo "$label $side: exit status $?" >> "$out/RESULT"
  done
  local n=0 bad=0 f
  while IFS= read -r f; do
    n=$((n+1))
    if cmp -s "$out/$label/ref/$f" "$out/$label/new/$f"; then echo "$label identical $f"
    else bad=$((bad+1)); echo "$label DIFFERS   $f"; fi
  done < <(cd "$out/$label/ref" && find . -type f | sort) >> "$out/RESULT"
  local m; m=$(cd "$out/$label/new" && find . -type f | wc -l)
  echo "$label: $n files of the release executable, $m of the clone's, $bad differ" >> "$out/RESULT"
  [[ $bad -eq 0 && $n -gt 0 && $n -eq $m ]]
}
ok=1
run adm  problems/tests/adm_mass_puncture.athinput || ok=0   # a vacuum deck WITH outputs (entry 1 of the journal)
run sf   problems/scalar/sr_stochastic_draws.athinput time/nlim=8 || ok=0
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$out/RESULT"; else echo "VERDICT: FAILS" >> "$out/RESULT"; fi
tail -n 4 "$out/RESULT"
[[ $ok -eq 1 ]]
