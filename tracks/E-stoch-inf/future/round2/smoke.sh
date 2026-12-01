#!/bin/bash
# future/round2 (JOURNAL entry 1, S1): parser and start-up check of the FS deck on the release processor build
# core-v0.11 at 32^3 (same box: the mode file serves every resolution), 4 cycles, 1 core: the F6 form (slice window
# at 3/4 k_Nyq, no kicks) at the scale of A = 1 and A = 1000 (ARGS: S1 S1000 = noise_tensor_scale values) and the
# F10 form (kicks on, window at horizon crossing, nmax2 = (3/8 N)^2) at A = 1000. Prints rc and the tensor history.
set -e
EXE=/data/haiyangw/nrpic/.work/build_cpu_v11/src/athena
D=tracks/E-stoch-inf/future/round2/inputs
O="$NRPIC_RUN_DIR"
S1=$1
S1000=$2
M="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 time/nlim=4"
F6="scalar_field/noise_nmax2=225 scalar_field/noise_sigma=30.674426604524562 scalar_field/noise_sharpness=2.5132741228718345"
F10="scalar_field/noise_kick_tensor=true scalar_field/noise_sigma=1.0 scalar_field/noise_sharpness=5.0 scalar_field/noise_nmax2=144"
run() {
  local c=$1; shift
  mkdir -p "$O/$c"
  set +e
  ( cd "$O/$c" && OMP_NUM_THREADS=1 $EXE -i "$OLDPWD/$D/fs128_tensor.athinput" $M "$@" > athena.log 2>&1 )
  local rc=$?
  set -e
  echo "$c rc=$rc"; tail -2 "$O/$c/athena.log"; head -4 "$O/$c"/fs.sf.tens.hst 2>/dev/null || true
}
run F6A1 $F6 scalar_field/noise_tensor_scale=$S1
run F6A1000 $F6 scalar_field/noise_tensor_scale=$S1000
run F10A1000 $F10 scalar_field/noise_tensor_scale=$S1000
