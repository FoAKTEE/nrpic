#!/usr/bin/env bash
set -euo pipefail
DIR="/home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov"
/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3 -u "${DIR}/run_all_checks.py" > "${DIR}/run.log" 2>&1
