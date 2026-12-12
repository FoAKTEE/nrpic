#!/usr/bin/env bash
# Test c of tracks/core/JOURNAL-delta-gauge.md: the release regression with the MPI executables, one rank.
#
#   t_c.sh <outdir> <lane job id> <base exe> <new exe>
#
# tracks/core/analysis/release/regress_v04.py on the nine set-ups that run on this machine (geo, boris,
# jeans, binary, c1 to c5; none sets lapse_kdriver). regress_v04.py starts the executable directly; here it
# gets for each executable a wrapper that starts it as one rank (srun -n 1 --mpi=cray_shasta in the lane)
# pinned to a free processor of the pool (a lock file per processor). Eight set-ups two at a time
# (16 GB a step), then binary alone (60 GB a step: the release executable's run needed more than 16 GB in
# JOURNAL-delta-c1.md entry 7). Exit 0 if both parts PASS.
set -uo pipefail
ulimit -c 0
out=${1:?}; LANE=${2:?}; base=${3:?}; new=${4:?}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); WT=$(cd "$S/../../../../.." && pwd)
PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
mkdir -p "$out/locks"
read -ra P <<< "$(/usr/bin/python3 -c 'import os; c = sorted(os.sched_getaffinity(0)); print(" ".join(map(str, c[-16:])))')"
wrap() {  # <name> <exe>
  cat > "$out/$1" <<EOW
#!/usr/bin/env bash
export MPICH_GPU_SUPPORT_ENABLED=0
for c in ${P[*]:0:4}; do
  exec 9>"$out/locks/cpu\$c"
  if flock -n 9; then
    exec /usr/bin/srun --jobid=$LANE --overlap -N1 -n1 -c 64 --cpu-bind=none --mem=\${MEMG:-16}g \\
        --mpi=cray_shasta --kill-on-bad-exit=1 taskset -c \$c "$2" "\$@"
  fi
  exec 9>&-
done
echo "no free processor" >&2; exit 99
EOW
  chmod +x "$out/$1"
}
wrap athena_base "$base"
wrap athena_new "$new"
fail=0
"$PY" "$WT/tracks/core/analysis/release/regress_v04.py" --base "$out/athena_base" --new "$out/athena_new" \
    --out "$out/r8" --cases geo,boris,jeans,c1,c2,c3,c4,c5 --cores 2 > "$out/r8.txt" 2>&1 || fail=1
MEMG=60 "$PY" "$WT/tracks/core/analysis/release/regress_v04.py" --base "$out/athena_base" \
    --new "$out/athena_new" --out "$out/rbin" --cases binary --cores 1 > "$out/rbin.txt" 2>&1 || fail=1
tail -n 15 "$out/r8.txt" "$out/rbin.txt"
exit $fail
