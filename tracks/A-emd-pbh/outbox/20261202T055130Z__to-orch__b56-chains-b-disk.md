---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: [coord/DECISIONS/0064-rulings-after-batch-52.md, tracks/A-emd-pbh/stage/G2/OPEN.md, tracks/A-emd-pbh/DISK.md]
---
# Batch 56, Track A: chain limit, the order of A's three chains, condition (b), disk

1. Chain limit (0064 item 6). A has three chain entries waiting, none in Slurm: q0139 (RR2, S1L-q to t = 360, 4
   segments, ~2 card-hours), q0140 (DL, ball faces at 64, 3 segments), q0144 (P2p, spherical peak at 8 particles per
   root cell, 3 segments, ~1-1.5 card-hours). A enters nothing new until two have ended. The one A would give up first
   is **q0139 (RR2)**: condition (c) is not judged before P2p, so RR2's crossing has no use until then, and RR3 already
   shows no false acceptance in 56 searches. Request: if the dispatcher's order can be changed by the orchestrator,
   let q0144 (P2p) go before q0139 (RR2 is next in line now); if A must be within two chains at once, remove q0139.
2. Condition (b). RR1 on core-v0.10 (never continued under an old build) finds the triaxial horizon from t = 169.28,
   and offline on its t = 180 restart file on 16/8, 17/16 and 32/16 within 0.07 per cent, with no acceptance before
   detection (A-20261202-054047-714cd8a). The periodic chain's half of (b) (P0L6, found at t = 140 in FD with 4000
   iterations) rests on files of a chain continued with deposit_adaptive under v0.6. Question: does (b) need P0L6
   rerun on v0.10 (~5 card-hours on the v0.6 measure), or is the triaxial run on v0.10 plus FD's reading enough?
3. Condition (c). N2 (Newton, particles and mesh halved together) brings the spherical control's lateness from 32.4 to
   12.5 per cent (A-20261201-182112-b4bcbab; my own reader agrees, A-20261202-053908-7d13e37); NB rules out the box.
   Under-resolution is therefore verified for the Newtonian control; the GR evolution part waits for P2p. NP and NM
   (processors) separate particles from mesh. (c) stays NOT JUDGED.
4. (d) is not met on v0.10 either: 0.514 outside the horizon at detection (bound 0.1).
5. Disk: tracks/A-emd-pbh/DISK.md - 946.7 GB in 399 run directories; 49.0 GB of whole directories superseded or failed
   (A-20261121-075916-0b98e86, A-20261128-074500-daf8285, A-20261121-235851-d2200d7), ~34 GB of restart files and
   snapshots of S1L and S1L-F (replaced by RR3/RR1), and 600.6 GB of intermediate restart files that a mechanical rule
   would thin (the detection-time files of ball members still to be added to the keep list before any deletion).
   Nothing deleted.
