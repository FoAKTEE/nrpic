#!/bin/bash
# Card smoke members of the M1 decks, one after the other on the card of this step:
#   smoke.sh OUTDIR N AMP[,AMP...] [athena overrides...]
# e.g. smoke.sh $NRPIC_RUN_DIR 128 1e-3,2e-3,5e-3,1e-2      (whole members)
#      smoke.sh $NRPIC_RUN_DIR 256 1e-2 time/nlim=600        (capped)
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
OUT=$1; N=$2; AMPS=$3; shift 3
fail=0
for a in ${AMPS//,/ }; do
  echo "=== member p$a n$N $*"
  bash "$HERE/run_member.sh" "$HERE/../inputs/pbh_caseI_p${a}_n${N}.athinput" "$OUT/p${a}_n${N}" "$@" || fail=1
done
exit $fail
