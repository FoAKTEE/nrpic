#!/usr/bin/env bash
# Test F4 of source item C1: the plane wave of F3 across one static level.
#
#   t_f4.sh <outdir> <athena executable (MPI)> <lane job id> <ranks> <f3_wave_n32.nrcosmo2>
#           <transfer_mu0.txt> <run directory of the uniform 32-cell run of t_f3.sh> [key=value ...]
#
# Deck decks/f4_wave_smr.athinput: root (32, 8, 8), the MeshBlocks of [lambda/2, lambda) refined once
# (2 coarse and 16 fine MeshBlocks of 8^3), the step of the uniform run. Then f3_analyse.py on the
# uniform run and this one.
set -uo pipefail
ulimit -c 0
out=${1:?}; exe=${2:?}; lane=${3:?}; np=${4:?}; f32=${5:?}; table=${6:?}; ref=${7:?}; shift 7
# <ranks> may be N:CPULIST (one core per rank, see run_case.sh --cpus)
cpus=(); [[ $np == *:* ]] && { cpus=(--cpus "${np#*:}"); np=${np%%:*}; }
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$out"; cd "$out"
python3 "$here/f3_prep.py" "$f32" "$out/w32.nrcosmo2" 8 > "$out/prep.txt" || exit 1
fail=0
"$here/run_case.sh" --np "$np" --lane "$lane" "${cpus[@]}" "$out/smr" "$exe" "$here/decks/f4_wave_smr.athinput" \
    problem/id_file="$out/w32.nrcosmo2" "$@" || fail=1
grep -h "Total number of MeshBlocks\|zone-cycles/cpu_second\|cpu time used\|FATAL" -A1 "$out/smr/athena.log" | cut -c1-200 | head -12
tail -1 "$out/smr/athena.log"
python3 "$here/f3_analyse.py" "$out" "$table" n32="$ref" smr="$out/smr" | tee "$out/f4.txt" || fail=1
exit $fail
