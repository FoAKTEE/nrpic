#!/usr/bin/env bash
# Dry test of continue_chain.sh: the retention of restart files (KEEP_RST, KEEP_RST_LIST) is passed on
# from the chain's config.sh and from nowhere else (decision 0070 item 3). Submits nothing (--dry-run).
# Two fake chains (run ids of the year 2099, never registered): A with KEEP_RST=3 and a list in
# config.sh, B without retention. The caller's environment carries KEEP_RST=7 and a list of its own,
# which must reach neither. Fixtures are made under scratch/D-bh-dress and tracks/D-bh-dress/runs and
# removed at the end by their literal paths. Exit 0 when every check holds.
set -uo pipefail
WT=$(git rev-parse --show-toplevel) || exit 2
cd "$WT" || exit 2
SCR=/data/haiyangw/nrpic/scratch/D-bh-dress
K=$SCR/tmp/keep_test
mkdir -p "$K"
printf '#!/bin/sh\nexit 0\n' > "$K/fakeexe"; chmod +x "$K/fakeexe"
printf '<job>\nbasename = g3x\n' > "$K/deck.athinput"
fail=0
mk() {  # run_id, keep lines
  local run=$1 keep=$2 d=$SCR/$1
  mkdir -p "$d/chain" "$d/rst" "tracks/D-bh-dress/runs/$run"
  cp "$K/deck.athinput" "$d/chain/input.athinput"; cp "$K/fakeexe" "$d/chain/athena"
  echo QUEUED > "$d/chain/STATUS"; echo 1 > "$d/chain/segment"
  {
    printf 'SCRIPT=%q\nSCRIPTS=%q\nEXE_SRC=%q\n' "$WT/scripts/submit_chain.sh" "$WT/scripts" "$K/fakeexe"
    printf 'ATHENA_WALL=00:50:00\nSLURM_TIME=00:59:00\nCPUS=1\nPARTITION=preempt\n'
    printf 'MAX_SEGMENTS=5\nJOB_NAME=%s\nSLURM_EXTRA=\nCHECK_CMD=\nPROC_NAME=nrc-keeptest\n' "$run"
    printf 'MAX_OUTSIDE_KILLS=2\nMAX_TERM_IN_A_ROW=20\n'
    [[ -n $keep ]] && printf '%s\n' "$keep"
    printf 'EXTRA_ARGS=( output2/dt=10 )\n'
  } > "$d/chain/config.sh"
  printf '{"run_id": "%s", "launcher": "chain", "status": "submitted", "command": ["scripts/submit_chain.sh", "%s", "%s"]}\n' \
    "$run" "$d" "$K/deck.athinput" > "tracks/D-bh-dress/runs/$run/manifest.json"
}
mk D-20990101-000000-0000000 $'KEEP_RST=3\nKEEP_RST_LIST=g3x.00004.rst\\ g3x.00009.rst'
mk D-20990101-000001-0000000 ''
outA=$(KEEP_RST=7 KEEP_RST_LIST=g3x.00001.rst tracks/D-bh-dress/g2long/tools/continue_chain.sh --dry-run D-20990101-000000-0000000 2>&1); rcA=$?
outB=$(KEEP_RST=7 KEEP_RST_LIST=g3x.00001.rst tracks/D-bh-dress/g2long/tools/continue_chain.sh --dry-run D-20990101-000001-0000000 2>&1); rcB=$?
echo "--- A (config.sh: KEEP_RST=3, list g3x.00004.rst g3x.00009.rst; caller: KEEP_RST=7) rc=$rcA"; echo "$outA"
echo "--- B (config.sh: no retention; caller: KEEP_RST=7) rc=$rcB"; echo "$outB"
chk() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fail=1; fi; }
chk "A exit 0" '[[ $rcA == 0 ]]'
chk "A passes KEEP_RST=3" '[[ $outA == *" KEEP_RST=3 "* ]]'
chk "A passes the list of config.sh" '[[ $outA == *"KEEP_RST_LIST=g3x.00004.rst\\ g3x.00009.rst "* ]]'
chk "A drops the caller value 7" '[[ $outA != *"KEEP_RST=7"* ]]'
chk "A drops the caller list" '[[ $outA != *"g3x.00001.rst"* ]]'
chk "A unsets the caller env for the script (env -u)" '[[ $outA == *"env -u KEEP_RST -u KEEP_RST_LIST"* ]]'
chk "A passes MAX_TERM_IN_A_ROW" '[[ $outA == *"MAX_TERM_IN_A_ROW=20"* ]]'
chk "B exit 0" '[[ $rcB == 0 ]]'
chk "B passes no KEEP_RST value" '[[ $outB != *"KEEP_RST="* ]]'
chk "B unsets the caller env for the script (env -u)" '[[ $outB == *"env -u KEEP_RST -u KEEP_RST_LIST"* ]]'
chk "B says every file is kept" '[[ $outB == *"retention: none in config.sh"* ]]'
# removal of the fixtures by literal paths
rm -r /data/haiyangw/nrpic/scratch/D-bh-dress/D-20990101-000000-0000000
rm -r /data/haiyangw/nrpic/scratch/D-bh-dress/D-20990101-000001-0000000
rm -r tracks/D-bh-dress/runs/D-20990101-000000-0000000
rm -r tracks/D-bh-dress/runs/D-20990101-000001-0000000
rm -r /data/haiyangw/nrpic/scratch/D-bh-dress/tmp/keep_test
echo "result: $([[ $fail == 0 ]] && echo ALL PASS || echo FAILED)"
exit $fail
