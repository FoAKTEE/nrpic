#!/usr/bin/env bash
# Dry test of the retention pass-through of the two chain wrappers of C-sidm (batch 60; decision
# 0070 item 3): longruns/scripts/continue_chain.sh and longruns/seq/qitem.sh must pass KEEP_RST and
# KEEP_RST_LIST on when they start scripts/submit_chain.sh again, or the continued chain keeps every
# restart file from then on.
#
#   tracks/C-sidm/longruns/scripts/wrapper_drytest.sh <out_dir>
#
# Builds three fake chains under <out_dir> (nothing in Slurm, no real run touched; fake run ids of the
# year 2099, a fake executable, a deck copied from longruns/inputs), runs both wrappers with --dry-run
# and the test variables (CC_TEST_*, QI_TEST_*), and checks the printed command lines:
#   K1 config.sh with KEEP_RST=3 and a list          -> KEEP_RST=3 KEEP_RST_LIST=<list> passed on
#   K2 config.sh without, manifest resources 4, "0,5" -> KEEP_RST=4 KEEP_RST_LIST=0,5 passed on
#   K3 neither                                        -> no KEEP_RST in the command line
# Exit 0 when all six checks hold, 1 otherwise. Writes only under <out_dir>.
set -uo pipefail
out=${1:?usage: wrapper_drytest.sh <out_dir>}
WT=$(git rev-parse --show-toplevel) || exit 1
cd "$WT" || exit 1
CC=$WT/tracks/C-sidm/longruns/scripts/continue_chain.sh
QI=$WT/tracks/C-sidm/longruns/seq/qitem.sh
DECK_REL=tracks/C-sidm/longruns/inputs/G3M16_tmb01_Z0p5200_N1e6_s1_kin.athinput
mkdir -p "$out/scr" "$out/runs" || exit 1
printf '#!/bin/sh\necho fake athena\n' > "$out/fake_athena"; chmod +x "$out/fake_athena"
cp "$WT/$DECK_REL" "$out/deck.athinput"

make_case() {  # id keep keep_list mkeep mkeep_list chain_status manifest_status
  local id=$1 k=$2 kl=$3 mk=$4 mkl=$5 cst=$6 mst=$7 R=$out/scr/$1
  mkdir -p "$R/chain" "$R/rst" "$out/runs/$id"
  cp "$out/fake_athena" "$R/chain/athena"
  cp "$out/deck.athinput" "$R/chain/input.athinput"
  : > "$R/rst/cc.00007.rst"; : > "$R/rst/cc.00007.rst.prt"
  echo "$cst" > "$R/chain/STATUS"; echo 3 > "$R/chain/segment"
  {
    printf 'SCRIPT=%q\nSCRIPTS=%q\nEXE_SRC=%q\n' "$WT/scripts/submit_chain.sh" "$WT/scripts" "$out/fake_athena"
    printf 'ATHENA_WALL=00:50:00\nSLURM_TIME=00:59:00\nCPUS=1\nPARTITION=preempt\nMAX_SEGMENTS=10\n'
    printf 'JOB_NAME=%q\nSLURM_EXTRA=%q\nCHECK_CMD=%q\nPROC_NAME=nrc-dry\nMAX_OUTSIDE_KILLS=2\nMAX_TERM_IN_A_ROW=20\n' "$id" "" ""
    [[ -n $k ]] && printf 'KEEP_RST=%q\nKEEP_RST_LIST=%q\n' "$k" "$kl"
    printf 'EXTRA_ARGS=( )\n'
  } > "$R/chain/config.sh"
  python3 -I - "$out/runs/$id/manifest.json" "$id" "$R" "$out/deck.athinput" "$mk" "$mkl" "$mst" <<'PY'
import json, sys
p, rid, rdir, deck, mk, mkl, mst = sys.argv[1:8]
res = {"segments_max": 10}
if mk:
    res["keep_rst"] = int(mk)
    res["keep_rst_list"] = mkl or None
json.dump({"run_id": rid, "status": mst, "launcher": "chain",
           "command": ["scripts/submit_chain.sh", rdir, deck], "resources": res}, open(p, "w"), indent=2)
PY
}

ids=(C-20990101-000001-aaaaaa1 C-20990101-000002-aaaaaa2 C-20990101-000003-aaaaaa3)
# continue_chain.sh: chain cut (STATUS FAILED), manifest still open (submitted)
make_case "${ids[0]}" 3 "0,3,6,9" "" "" FAILED submitted
make_case "${ids[1]}" "" "" 4 "0,5" FAILED submitted
make_case "${ids[2]}" "" "" "" "" FAILED submitted
bad=0
check() {  # label text must_have must_not
  local lab=$1 txt=$2 has=$3 hasnot=$4
  if [[ -n $has ]] && ! grep -qF -- "$has" <<< "$txt"; then echo "FAIL $lab: '$has' missing"; bad=1; return; fi
  if [[ -n $hasnot ]] && grep -qF -- "$hasnot" <<< "$txt"; then echo "FAIL $lab: '$hasnot' present"; bad=1; return; fi
  echo "PASS $lab"
}
for i in 0 1 2; do
  t=$(CC_TEST_SCR=$out/scr CC_TEST_RUNS=$out/runs bash "$CC" --dry-run "${ids[$i]}" 2>&1)
  echo "--- continue_chain.sh --dry-run ${ids[$i]}"; echo "$t"
  run_line=$(grep -F "would run:" <<< "$t")
  case $i in
    0) check "CC-K1 info" "$t" "from chain/config.sh: KEEP_RST=3 KEEP_RST_LIST=0,3,6,9" ""
       check "CC-K1 command" "$run_line" "KEEP_RST=3" "" ;;
    1) check "CC-K2 info" "$t" "from manifest resources: KEEP_RST=4 KEEP_RST_LIST=0,5" ""
       check "CC-K2 command" "$run_line" "KEEP_RST=4" "" ;;
    2) check "CC-K3 info" "$t" "retention: none" ""
       check "CC-K3 command" "$run_line" "submit_chain.sh" "KEEP_RST=" ;;
  esac
done
# qitem.sh resume: the manifest closed as failed, a queue.txt of three resume items
for i in 0 1 2; do
  python3 -I -c 'import json,sys; m=json.load(open(sys.argv[1])); m["status"]="failed"; json.dump(m, open(sys.argv[1],"w"))' \
    "$out/runs/${ids[$i]}/manifest.json"
done
{
  echo "# fake queue of the dry test"
  for i in 0 1 2; do echo "DRY$i resume 2 ${ids[$i]} nrc-dry $DECK_REL - dry test"; done
} > "$out/queue.txt"
for i in 0 1 2; do
  t=$(QI_TEST_SCR=$out/scr QI_TEST_RUNS=$out/runs QI_TEST_QUEUE=$out/queue.txt bash "$QI" "DRY$i" --dry-run 2>&1)
  echo "--- qitem.sh DRY$i --dry-run"; echo "$t"
  case $i in
    0) check "QI-K1" "$t" "KEEP_RST=3 KEEP_RST_LIST=0,3,6,9" "" ;;
    1) check "QI-K2" "$t" "KEEP_RST=4 KEEP_RST_LIST=0,5" "" ;;
    2) check "QI-K3" "$t" "none (every restart file kept)" "KEEP_RST=" ;;
  esac
done
echo "result: $([[ $bad == 0 ]] && echo PASS || echo FAIL)"
exit $bad
