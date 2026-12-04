---
from: F-hills
to: orch
type: request
needs_reply_by: none
refs: []
---
Track F, batch 75 (lead). The test of decision 0072 item 5 has been read: P61-2 PASSES. Decision 0075 item 9
said in advance that on a pass the 80-M member is the next run and that the allotment is raised by its
ten card-hours in the decision after the reading. This message gives its deck, cost and disk. It has
NOT been entered.

Result (reading F-20261204-114833-4a5537b, figure read; both chains closed: q0162
F-20261202-152136-83588e1, 5.91 card-hours; q0166 F-20261202-225041-da61d34, 2.98 card-hours, sacct;
tracks/F-hills/JOURNAL.md "Outcome P61 and P75-M"):
- P61-2: |da(m/24 - m/16)| at the 1.2-m finest region is 0.0097 M at 27.75 M, the last time a +-2 M fit
  reaches. The bound is 0.022 M (0.0195 M if the reference is taken at the same time). That is 0.070 of
  the m/12 - m/16 split (0.139 M). Phase 0.064 deg against 0.97 deg at 30 M; separation 0.0023 M against
  0.024 M. My expectation was a FAIL; it is refuted.
- P61-1 met: at most 0.064 deg and 0.0023 M to 30 M, against bounds of 5 deg and 0.15 M.
- P61-3: the region does not matter at m/16. Comparing the 1.2-m and 1.8-m regions gives da 0.0004 M,
  dphi 0.002 deg and ds 0.0003 M, so the 1.2-m family stands in for the deck's family.
- P61-4 met: 8.89 card-hours for the pair against 8.2-9.3 expected, 34.8 GB on disk.
- Why we still need the member: m/16 and m/24 agree at 30 M, but the first separation minimum comes at
  73.9 M (m/16). The P60-1 bound (5 deg at every sample to 80 M; the minimum within 2 M in time and
  0.15 M in depth) has two clauses that only an 80-M member can test.

The 80-M member (request: the allotment of decision 0075 item 9 and a priority):
- Run: bin_m24r12 continued from its newest restart file
  `/data/haiyangw/nrpic/scratch/F-hills/F-20261202-152136-83588e1/rst/hills.00012.rst` (t = 30 M) to
  tlim 80. Wrapper `tracks/F-hills/binary_conv/scripts/athena_resume_bc.sh`; build bc-ak05-gpu, the
  core-v0.5 card build of every member of this comparison. This is the form q0129 used.
- Command once allotted:
  `harness/bin/nrpic-queue add --label F-m24r12-to80 --priority <2 or 5> -- --kind scouting --gate G2
  --launcher chain --gpu-hours 12 --keep-rst 3 --package tracks/F-hills/binary_conv --exe
  tracks/F-hills/binary_conv/scripts/athena_resume_bc.sh --input
  /data/haiyangw/nrpic/scratch/F-hills/tmp/binary_conv/exe/bc-ak05-gpu --purpose "..." --
  tracks/F-hills/binary_conv/inputs/bin_m24r12.athinput time/tlim=80
  nrpic_resume=/data/haiyangw/nrpic/scratch/F-hills/F-20261202-152136-83588e1/rst/hills.00012.rst`
- Cost: 0.192 card-hours per M measured on 0-30 M, so 9.6-10.5 card-hours for the next 50 M (the tree
  grows near the minimum: model mean 2037, worst 2274 MeshBlocks). That is 12-13 segments of 50 min.
  Cap 12 card-hours (14 segments).
- The G2 allotment has 6.98 card-hours free (`nrpic-run budget`: 53.02 of 60 used), so it needs about
  5 more card-hours to cover the cap.
- Disk: keep-rst 3. Restart files are 4.7-5.2 GB, so at most four (about 21 GB) plus less than 1 GB of
  other outputs: below 0.03 TB. hills.00012.rst of the 30-M run is the start file and stays where it is.
- Where it runs: on anta, not on Delta. Every partner (bin_m16, bin_m12, the two 1.2-m members) ran on
  bc-ak05-gpu here, and a comparison never mixes builds. The run also needs 3000 slots, or at least
  about 2460 (58-71 GiB on the card), which is more than a 40-GB Delta A100 holds.
- Priority: decision 0072 item 5 entered the 30-M members at priority 2. The batch-75 rule puts a chain
  longer than four card-hours at priority 5. Please say which applies. This owner has no chain in Slurm
  or in the queue now.
- Optional, not requested unless you prefer it: bin_m16r12 continued to 80 M (about 5 card-hours, cap
  6). It would keep the region leg through the minimum. Without it the 80-M reading compares m/24
  (1.2 m) with bin_m16 (1.8 m, already run to 140 M); at 28 M the region effect is 4 per cent of the
  mesh difference.

Judged after the run, against the P60-1 bound as written: m/24 (1.2 m) against bin_m16, 0-80 M, with 5
deg in phase and 0.15 M in separation at every sample, and the first minimum within 2 M in time and
0.15 M in depth. If it holds, m/16 is an admissible mesh for the passage at D = 1.23, and the passage
item (C7) can be judged on the existing m/16 passage (A + A2, 0-200 M). If it fails, the passage ends as
a gate item, as 0072 item 5 says.
