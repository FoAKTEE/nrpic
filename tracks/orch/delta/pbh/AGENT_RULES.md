# Rules for every agent of the PBH program on Delta (read fully before the first command)

Repository: /work/hdd/bfvt/hwang57/nrpic (main checkout, branch delta/port: DO NOT commit there).
Each agent works in its own worktree and branch: `git worktree add wt/<name> -b delta/<name> delta/port`.

## Science process
- Write a prediction (number + what refutes it) in your JOURNAL.md BEFORE every run or test; record
  the outcome after, failed ones included, never rewrite a prediction after its run.
- Every number you report comes from a registered run (below) or a derivation in your notes.
- Look at every figure you make (open the PNG) before you cite it.
- Your section of the technical paper (`tracks/orch/delta/pbh/techpaper/sections/<your file>.tex`,
  owner in its first line) is yours to write as the work happens; do not edit other sections or
  DESIGN.md: propose text in your journal/report. Cite by arXiv id; no third-party text copied in.
- Literature: do NOT fetch arXiv or the web from this machine. Derive what you need; mark any
  literature statement \verify{...} with the paper you believe it is in; the orchestrator sends the
  list to the knowledge base on anta.

## Compute (strict)
- Never compute on the login node (no numpy, no python numerics, no builds there).
- `source /work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/current.env` gives two interactive lanes,
  renewed hourly (empty for a few minutes between holders: re-read the file):
  - `LANE_cpuint`: one 64-core processor node. `srun --jobid=$LANE_cpuint --overlap -N1 -n1 -c <cores>
    --mem=<GB>g <cmd> < /dev/null`.
  - `LANE_a100int`: one A100x4 node (64 cores, 4 cards; journal entry 31). Processor-only steps may also go
    there: `srun --jobid=$LANE_a100int --overlap -w <node> -N1 -n1 -c <cores> --mem=<GB>g ...`.
    On 2026-12-04 the cluster was saturated (journal entry 33): a lane can be empty for hours; plan for it.
  - Your core cap is in your brief; seven agents share these nodes.
- Cards: production-like and multi-minute card runs go through the CARD QUEUE, not direct srun:
  `tracks/orch/delta/enqueue.sh --gpu a100 --raw <prio>-<name> <walltime_s> '<command>'` (see the
  script's header; the command runs from wt/prod with CUDA_VISIBLE_DEVICES=$CARD; make it a
  registered nrpic-run, see journal entry 23 for the form). Short tests (< 5 min) may use one card
  directly: check it is free first (`srun --jobid=$LANE_a100int --overlap -w <node> -N1 -n1
  --gpus-per-node=4 --gpu-bind=none -c 1 --mem=1g nvidia-smi`), pin `-w <node>`, `--gpus=1`, and use
  a card at 0 MiB (journal entry 26: a shared card killed a benchmark).
- Interactive allocations end on the hour: chunk long work so it can resume.
- Batch jobs: do not submit; write the sbatch file and `sbatch --test-only` output; the orchestrator
  submits (accounts: bfvt-delta-gpu for cards, bbgx-delta-cpu for processors).

## Registration
- From the MAIN checkout, inside an srun step: `cd /work/hdd/bfvt/hwang57/nrpic && harness/bin/nrpic-run
  submit --kind scouting --gate G0 --cores N --purpose '<what, which prediction>' -- <cmd using
  '$NRPIC_RUN_DIR'>`. It strips SLURM_* variables; an srun inside it needs `--jobid=<lane>` explicitly
  (and `--mpi=cray_shasta` for MPI). Output goes to scratch/orch/<run id>/.

## Git
- Path-limited commits only: `git commit -- <paths>` (other processes stage manifests). If git says
  "Unable to write index" or "cannot lock ref", wait a few seconds and retry; never commit from a
  half-updated merge (journal entry 30).
- Merge delta/port into your branch before you start and before you report. Push your branch.
- Commit trailer:
  Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01RFWVJYpvwgTxCKTkxwVeCV

## Core role on Delta (journal entry 35, the user's decision of 2026-12-04)
Source items S6 and C1 are written on Delta by agents in the CORE ROLE, on branches `delta/core-<item>`
from `delta/port` at release core-v0.14. Only those agents, and only for their item, edit `athenak/src/`
and the item's Python twin; they follow core's rules (tracks/core/HANDOFF.md, RELEASE-v0.14.md: an option
absent gives the bytes of the release; byte regression; card check against two yardsticks, decision 0083;
interface text under tracks/core/interfaces/). The program's agent that asked for the item supplies the
references and checks the implementation independently (decision 0010, consequence 1).

## Never
- edit `athenak/src/` (only core writes it, decision 0010; on Delta: the core-role agents above); `pkill`/`killall` (kill by PID or step
  id); delete other agents' files, registered run outputs, results or data (your own temporary files
  may go: core dumps, probe scripts, your own redundant queue tasks; say so in your report; the user,
  journal entry 39; `ulimit -c 0` before every run); contact anyone outside; put personal details anywhere.
