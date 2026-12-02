#!/bin/bash
# F8 diagnostics of the 32^3 failures of E-20261202-092234-1e045ef (JOURNAL entry 4), release core-v0.12
# processor build, 1 core, to t = 1.0 (51 cycles):
#   D1  free control L01 with the three kicks off (initial slice kept)
#   D2  free control with y* = 0.1 instead of 1e-3 (Pi_b 100 times larger; own mode file)
#   D3  free control with noise_mode_scale = 0 (no slice perturbations, no kicks)
#   D4  free control with the slice off for the kicks' first window (slice_window = false? no:)
#       instead: noise_level = 1 (box means as the background of the sources)
set -u
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
F8=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f8
O="$NRPIC_RUN_DIR"
PY=/data/haiyangw/nrpic/wt/E-stoch-inf/.venv/bin/python
mkdir -p "$O/inputs_y01"
OMP_NUM_THREADS=1 $PY "$F8/scripts/make_deck.py" --out "$O/inputs_y01" --y0 0.1 > "$O/inputs_y01/make_deck.log" 2>&1
run() {
  local name=$1 deck=$2; shift 2
  mkdir -p "$O/$name"
  ( cd "$O/$name" && OMP_NUM_THREADS=1 "$EXE" -i "$deck" time/tlim=1.0 "$@" > athena.log 2>&1 )
  echo "$name rc=$?"
}
run D1 "$F8/inputs/f8l32_s0.1.athinput" scalar_field/noise_kick_pi=false scalar_field/noise_kick_k=false scalar_field/noise_kick_a=false
run D2 "$O/inputs_y01/f8l32_s0.1.athinput"
run D3 "$F8/inputs/f8l32_s0.1.athinput" scalar_field/noise_mode_scale=0.0
run D4 "$F8/inputs/f8l32_s0.1.athinput" scalar_field/noise_level=1
