# Sourced by t_a.sh and t_b.sh: the two decks of the MPI-reduction tests and a runner.
#   G  tracks/orch/delta/pbh/bench/decks/bench_test_cpu.athinput (radiation fluid, lapse_kdriver = 1,
#      32^3 in eight MeshBlocks of 16^3) on g32_off.nrcosmo2, 40 steps, binary dumps of Z4c and of the
#      fluid's primitives every 10 cycles
#   A  problems/cosmo_amr/flrw_tracker.athinput (dust lattice with noise, adaptive refinement following a
#      tracker across a face, 27 root MeshBlocks of 8^3) with lapse_kdriver = 1, 60 steps, binary dumps of
#      Z4c every 20 cycles
# Needs: S (this directory), WT (worktree root), DATA (output of make_data.sh), LANE (job id of the lane).
dumps_g=$'\n<output8>\nfile_type = bin\nvariable = z4c\ndcycle = 10\n\n<output9>\nfile_type = bin\nvariable = mhd_w\ndcycle = 10\n'
dumps_a=$'\n<output8>\nfile_type = bin\nvariable = z4c\ndcycle = 20\n'
make_decks() {   # <dir>
  { cat "$WT/tracks/orch/delta/pbh/bench/decks/bench_test_cpu.athinput"; printf '%s' "$dumps_g"; } > "$1/g.athinput"
  { cat "$WT/problems/cosmo_amr/flrw_tracker.athinput"; printf '%s' "$dumps_a"; } > "$1/a.athinput"
  HUB=$(/usr/bin/python3 -c "import json,sys; print(repr(json.load(open(sys.argv[1]))['hubble']))" "$DATA/g32.json")
}
# CPU pool: the last 16 processors this process may use (the registered step spans the allocation)
pool() { /usr/bin/python3 -c 'import os; c = sorted(os.sched_getaffinity(0)); print(" ".join(map(str, c[-16:])))'; }
# run <outdir> <exe> <np> <cpus,comma> <G|A> [key=value ...]
run() {
  local out=$1 exe=$2 np=$3 cpus=$4 deck=$5; shift 5
  mkdir -p "$out"
  if [[ $deck == G ]]; then
    set -- "$D0/g.athinput" problem/id_file="$DATA/g32_off.nrcosmo2" problem/hubble="$HUB" time/nlim=40 "$@"
  else
    ln -sf "$DATA/lat/particles.nrp" "$out/particles.nrp"
    set -- "$D0/a.athinput" z4c/lapse_kdriver=1.0 time/nlim=60 "$@"
  fi
  MEMG=${MEMG:-8} "$WT/tracks/core/analysis/fluid_cosmo/run_case.sh" --np "$np" --lane "$LANE" --cpus "$cpus" \
      "$out" "$exe" "$@"
  local rc=$?
  echo "$(date -Is) $out np=$np cpus=$cpus exit $rc $(grep -h 'Elapsed (wall' "$out/time.txt" 2>/dev/null | awk '{print $NF}')"
  return $rc
}
