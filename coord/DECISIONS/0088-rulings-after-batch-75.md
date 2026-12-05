# 0088 Rulings after batch 75 (amends 0006): release core-v0.14 is made; the measured card memory changes the sizing for Delta; Track F's 80-M member

Status: ACCEPTED · 2026-12-04 (05:32 PST) · orchestrator (decision 0017)

To the next gate: F 70. The other allotments stand.

1. Release `core-v0.14` is made (core, batch 75; first line of
   `tracks/core/RELEASE-v0.14.md`: RELEASED; merge of `core/sf-mpi` into `core/nrpic` at
   1dd5d86ce). The card check q0176 (run core-20261204-013510-aa2eb3b, job 6177) held in
   every clause AS WRITTEN (judge core-20261204-114835-c4949e4; largest D/Y 1.11 in the
   fields, 1.75 in the histories); no standing rule was needed. With its option absent on
   one rank: 75 of 75 regression items and 180 of 180 scalar-field files keep the bytes
   of core-v0.13; nothing acts without an option. On 2, 4 and 8 ranks at 32 cells with
   `box_sums = ordered` every output equals one rank's byte for byte on the merged tree;
   at 64 cells the evidence is the branch's own run on the same source tree (the merged
   tree's 64-cell part was stopped as too slow: stated in the release file, accepted).
   Not in it: the consistent kicks, the mesh mode equation and noise level 2, refined
   meshes on several ranks; more than 8 ranks; a run on several CARDS of a stochastic
   deck beyond what q0176 covered. The clerk tags and merges (batch 76).

2. The card memory is MEASURED, and the estimate this program used was low. A stochastic
   scalar-field box takes 1057 MiB + 1139 bytes per cell on the card (Track E, run
   E-20261204-120352-9b9e4da, fitted on 128^3 to 256^3; 19243 MiB measured at 256^3).
   Extrapolated from the fit: 320^3 35.8 GiB, 384^3 61 GiB, 512^3 143 GiB, 1024^3
   1140 GiB. The cluster plan's "64 GB at 512^3" (60 variables) was low by a factor 2.3,
   and the handoff of this morning carried it ("512^3 on one H200", "1024^3 on one H200
   node"): both texts are corrected. On Delta: one A100 (40 GB) holds up to about 320^3;
   one H200 up to about 500^3; a 512^3 box needs several cards (four A100 by the fit at
   36.9 of 39.6 GiB a card, tight and untested, or two H200); 1024^3 exceeds one H200
   node. Other measured peaks: Track F's pair and passage decks 57 to 119 GiB (run
   F-20261204-114833-4a5537b; none fits one A100, the finest fits one H200); core's
   Oppenheimer-Snyder deck with the mass record 55.8 GB; Track A's planned runs 10 to
   15 GB. The fit is of ONE deck family and MeshBlock size; the port test D10 re-measures
   it on Delta, with larger MeshBlocks as one of its members (fewer ghost cells per cell).

3. Consequence for the programs. P1 at 128^3 and 256^3 (26 card-hours, 0.26 TB) and P4
   (10080 boxes, 354 card-hours, 1.69 TB) fit one A100 each member and are the first
   production on Delta after the port tests (`tracks/E-stoch-inf/future/delta/PLAN.md`;
   costs re-made by Track E from measured members and lower than the plan's 20 + 22 and
   800). P1's 512^3 members with `noise_kick_consistent` cannot run anywhere today: the
   option needs one rank and the box needs several cards. New source item S6 (the
   consistent kicks on several ranks) joins the plan's list, after S2. P2 and P3 at 512^3
   need several cards as well as S2.

4. Track F (amends 0006). The test of decision 0072 item 5 PASSES: P61-2, |da| of the
   m/24 member against m/16 at the 1.2-m finest region is 0.0097 M at 27.75 M against the
   bound 0.022 M (reading F-20261204-114833-4a5537b); P61-1 and P61-3 hold; the lead's own
   expectation (a failure) is refuted and on record; the clause said "at 30 M" where the
   fit reaches 27.75 M: recorded as a wording defect, the reading stands. As announced in
   decision 0075 item 9 the allotment toward G2 rises by the member's ten card-hours, from
   60 to 70. The 80-M member is entered now, on THIS machine (its partners ran on one build
   here and it needs 58 to 71 GiB on the card): one chain, cap 12 card-hours, `--keep-rst
   3` with the restart files its plan names, priority 5 by the rule for chains above four
   card-hours, prediction P60-1 written first. C7 stays FAIL until it is read.

5. Track A. P0S (the shape spread) is read to its crossing: code time (75.0, 77.5],
   four snapshots before P0C on the same executable (readers A-20261204-115456-b8eca29,
   A-20261204-115545-4a29881); PSc1 failed early (a linear extension of a lead that
   accelerates), PSc2 and PS1' hold. Condition (c) stays not judged: the fresh reader runs
   in batch 76; P0K (q0175) is in Slurm. For Delta: the run list
   `periodic_threshold/lists/delta_spherical_ppc.list` (8, 27, 64 particles per root
   cell; 12 to 40 card-hours; 10 to 14 GB on the card) IS Track A's first production step
   there, after D1, D2, D4, D6(a) and D8 for the card list `tracks_acf`.

6. Track E. The 256^3 sign pair (q0169, q0170) is read and the four predictions of round1
   entry 6 hold as written (reader E-20261204-115347-ede0262; recomputed by
   E-20261204-120607-ee229ba). A second agent reads the pair from the dumps before the
   note cites it (batch 76). `stage/DRAWS.md` carries the findings of the second-agent
   check and the prior work of the knowledge base's search; the second reader of that
   search is still owed before a paper claims F1 or F2.

7. Run scripts for another machine (branch `core/delta-port`, Fable, batch 75): one way to
   pass the batch system's options (`GPU_REQUEST`, `CPUS`, `SLURM_EXTRA` in every card
   script), `MPI=1` and `GPU_ARCH` in the build, `scripts/mpi_run.sh` for mpirun or srun,
   `CPU_LAUNCH` for processor jobs. Both hard conditions held: with nothing new set the
   scripts emit the same 16 sbatch and srun calls as before in eleven cases (run
   core-20261204-120813-b220f2a) and the same cmake argument lists, so that no release
   build directory would be rebuilt (run core-20261204-120957-5f99f1b). Its deviation from
   the task (the card-aware MPI switch is exported only for card runs) is accepted. Core's
   lead merges it into `core/nrpic` (batch 76); it reaches `main` with the release.
   Nothing of it has run on a real second machine.

8. The reference set of this machine for the port test D3 exists (run
   core-20261204-130354-7ffe92b; records `tracks/core/analysis/delta_ref/`): 3.8 GB to
   copy to Delta, which is the user's step. Core's reading of the Oppenheimer-Snyder run
   with the mass record (q0173): predictions OS-M (b), (c), (e) failed and stay on
   record; the cause of the drift of the record is not named.

9. Pace. 21 per cent of the week at 05:26 PST. Batch 76 (five sessions, none of them a
   source session) closes today's amount; the source session for S2 is Saturday's.
