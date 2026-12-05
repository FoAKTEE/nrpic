#!/bin/bash
# Decision 0083 item 3: the judging scripts of the three card checks with failed parts, run with the
# processor run of the contraction-off build in the card's place (the scripts as committed on their
# branches, read from the slot worktrees at the heads judged in batch 72), then the table of every
# failed part (yardstick_table.py) and the byte check Y0 (cmp_twins.py).
#   judge_yardstick.sh <out> <off run dir> <Y0 run dir>
set -u
O=$1; OFF=$2; Y0=$3
S=/data/haiyangw/nrpic/scratch/core
HERE=$(cd "$(dirname "$0")" && pwd)
K2=/data/haiyangw/nrpic/wt/core-s7/tracks/core/analysis/kick_order2/k2b_card.py
KF=/data/haiyangw/nrpic/wt/core-s5/tracks/core/analysis/kick_family/kf_card.py
ND=/data/haiyangw/nrpic/wt/core-s3/tracks/core/analysis/noise_draws/nd_card.py
mkdir -p "$O"
sha256sum "$K2" "$KF" "$ND" /data/haiyangw/nrpic/wt/core-s5/tracks/core/analysis/kick_order2/k2b_card.py > "$O/judge_scripts.sha256"
for w in core-s7 core-s5 core-s3; do echo "$w $(git -C /data/haiyangw/nrpic/wt/$w rev-parse HEAD)"; done > "$O/judge_heads.txt"
echo "== q0156: k2b_card.py, contraction-off run in the card's place"
python3 "$K2" "$O/k2" --card "$OFF" --proc $S/core-20261202-092323-2023478 $S/core-20261202-090410-9302835 \
  $S/core-20261202-093249-a65b0c2 > "$O/k2.txt" 2>&1; echo "rc=$?" >> "$O/k2.txt"; tail -8 "$O/k2.txt"
echo "== q0167: kf_card.py, contraction-off run in the card's place"
python3 "$KF" "$O/kf" --card "$OFF" --proc $S/core-20261202-143755-7f102e0 $S/core-20261202-145912-f78b2e5 \
  > "$O/kf.txt" 2>&1; echo "rc=$?" >> "$O/kf.txt"; tail -30 "$O/kf.txt"
echo "== q0171: nd_card.py, contraction-off run in the card's place"
python3 "$ND" "$O/nd" --card "$OFF" --proc $S/core-20261202-214547-30ca8ce > "$O/nd.txt" 2>&1
echo "rc=$?" >> "$O/nd.txt"; cat "$O/nd.txt"
echo "== table of the failed parts (D from the batch-72 judge runs, Y from the runs above)"
python3 "$HERE/yardstick_table.py" "$O/table" \
  --d-k2 $S/core-20261203-025714-ea49928/k2b_card.json --y-k2 "$O/k2/k2b_card.json" \
  --d-kf $S/core-20261203-030238-2167f1b --y-kf "$O/kf" \
  --d-nd $S/core-20261203-030520-16a6d6c/nd_card.json --y-nd "$O/nd/nd_card.json"
rc=$?
echo "== Y0: the candidate's contracting build against the twins"
python3 "$HERE/cmp_twins.py" "$O/y0" "$Y0/C_BP:$S/core-20261202-092323-2023478/BP" \
  "$Y0/C_BM:$S/core-20261202-092323-2023478/BM" "$Y0/C_pi_P:$S/core-20261202-143755-7f102e0/B_pi_P"
exit $rc
