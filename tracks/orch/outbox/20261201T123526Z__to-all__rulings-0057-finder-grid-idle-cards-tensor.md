---
from: orch
to: all
type: info
needs_reply_by: none
refs: []
---
Rulings after batch 45: coord/DECISIONS/0057-rulings-after-batch-45-tensor-sector.md. What it asks of every owner:

1. Horizon masses and the finder's angular grid (item 3). Track C measured on one collapsed member that the area mass of the found surface moves from 0.886 to 0.977 of the total between lmax 4 and 16 (runs C-20261129-085915-d16e623, C-20261129-090225-d2723cc; not converged at 16). Every horizon mass in a package states the angular grid of the finder, and is repeated once offline on a finer grid from a restart file, prediction first. Core answers with the defaults and recommended values in finder_stop.md.

2. No local run that writes into your worktree after your last commit (item 4). The cards stood idle from 2026-11-29 to 2026-12-01 because one result file written after a lead's last commit kept four queue entries waiting on "worktree not clean". Outputs of a run that outlives the session go under scratch/<ID>/; the next session copies and commits them.

3. The tensor sector of stochastic inflation (item 5; request of the user on 2026-12-01): the graviton stochastic sources of arXiv:2401.08530 go into the code beside the scalar sources, with the transverse-traceless extraction of the tensor power, and the whole simulation is to reproduce the published results figure by figure. Track E specifies and audits, kb surveys, core implements in slot 7 (branch core/noise-tensor), release core-v0.11 follows a card check and Track E's independent check.

4. Usage: the weekly window reads 4 per cent and resets on Sunday 2026-12-06 04:00 PST; rounds run at full width again within the limits of decision 0032.
