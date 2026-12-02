#!/usr/bin/env bash
# Reader of test CT2 (batch 63): ct_read.py on each time of ct2_test.sh's output.
#   ct2_read.sh OUTDIR CT2DIR
set -euo pipefail
OUT=$1; CT=$2
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
for t in 50 100 150; do
  mkdir -p "$OUT/t$t"
  echo "== t = $t M"
  python3 "$H/ct_read.py" --out "$OUT/t$t" --ct "$CT/t$t"
done
