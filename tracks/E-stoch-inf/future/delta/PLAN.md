# Track E on NCSA Delta: run lists of programs P1 and P4

Lead of E, batch 75 (2026-12-04). Decision 0087; `HANDOFF-DELTA.md` sections 6 and 7 (port tests D1-D10, production
order: step 2 is P1, step 3 is P4); programs from `coord/PLAN-cluster-stochastic-inflation.md` section 4. **Nothing
here has been run on Delta.** Every cost below is a measurement on `anta`'s A100 80 GB with its run id, or is labelled
[ESTIMATE]; Delta's own seconds per cycle come from port test D10 and rescale the card-hours. Predictions for every set:
`JOURNAL.md` entry 2 (written before any run). Files of this package: `inputs/p1_base.athinput`,
`inputs/p4_base.athinput`, `gen_lists.py` (writes every list for a given clone root), `smoke_p1.sh`, `check_lists.sh`,
`mem_fit.py`.

## 1. Measured basis

| Quantity | Value | Source |
|---|---|---|
| 128^3 member, G3 deck, nmax2 = 1024 | 125.7 s wall, 0.0351 card-hours; peak card memory 3255 MiB | g3/JOURNAL.md (C6-1/G3P-1, job 5340); E-20261126-002413-65295f3 (b000 footer) |
| 160^3 member | 304 s, 0.085 card-hours; 5517 MiB | g3/JOURNAL.md (G3-R); E-20261126-041110-0a78c93, E-20261202-132526-884d9fe |
| 192^3 member | 0.175 card-hours (q0153: 0.70 for four); 8851 MiB | E-20261202-133728-43736bf |
| 256^3 member, 16-variable lean dumps x 5 | 32.2 min, 0.537 card-hours; 19243 MiB | E-20261203-230847-1d537e6, E-20261203-075439-80616ef (round1 entry 8) |
| consistent kick (noise_kick_consistent) | +6 to 8 per cent on processors, 12 per cent at 64^3; not timed on a card | coord/INTERFACES/kick_second_order.md section 8.3 |
| peak memory against cells | M = 1057 MiB + 1139 bytes per cell (residuals -2.4 to +1.2 per cent over 128^3-256^3) | E-20261204-120352-9b9e4da, `fig_mem_fit.png` (looked at), JOURNAL entry 3 |
| lean dump size | 8 bytes x variables x N^3: 16.8 MB a variable at 128^3, 134 MB at 256^3 (16 variables at 256^3: 2.15 GB measured) | E-20261203-230847-1d537e6 |
| zeta reading (G3 table map) | 16-23 s a member at 128^3 on one core | g3/JOURNAL.md TB-3 |
| deck and options parse and start | P1 deck with every draws x kick combination (7 members) rc 0; P4 deck rc 0, 5 dump names | E-20261204-120007-b8af249, E-20261204-120301-f804cc1 (JOURNAL entries 1-2) |

## 2. What fits which Delta card (from the fit; 5 per cent margin on the card)

| Mesh | Peak card memory (fit) | One A100 40 GB | One A40 48 GB | One H200 141 GB | Note |
|---|---|---|---|---|---|
| 128^3 | 3.3 GiB | yes | yes | yes | P1-128, P4 |
| 256^3 | 18.8 GiB (19243 MiB measured) | yes | yes | yes | P1-256 |
| 320^3 | 35.8 GiB | yes, barely (largest: about 325^3) | yes | yes | |
| 384^3 | 61.1 GiB | no | no | yes | or two A100 with MPI (core-v0.14) |
| 512^3 | 143.4 GiB | no | no | **no** (largest on one H200 about 500^3) | needs four A100 with MPI |
| 1024^3 | 1140 GiB | no | no | no | an H200 node (8 cards) or about 32 A100 |

[ESTIMATE, from the fit] The cluster plan's 64 GB for a 512^3 box (section 3 table, "60 variables") is low by a
factor of about 2.3 (143 GiB = 154 GB): the measured cost is about 140 doubles a cell (Z4c, the scalar field, RK4 registers, ghost zones). The
512^3 boxes of P1 (and of P2, P3) therefore need several cards, i.e. the stochastic module on several ranks
(`core/sf-mpi`, release core-v0.14). **The consistent kicks stop on several ranks** (kick_second_order.md; core's
sf-mpi note of 2026-12-04 item 1), so P1's 512^3 members with `noise_kick_consistent` cannot run on Delta or anywhere
until core makes that option run on several ranks (a distributed Fourier solve), or cuts its memory below about
133 GiB for one H200.

## 3. Program P1: the size of the second-order ambiguity (findings F1 and F2)

Common to every member: deck `inputs/p1_base.athinput` (the G3 inflection deck of Track E, `noise_level = 0`, geodesic
slicing, no restart output; `noise_draws = independent` in the deck so that a fresh start accepts the key; `con_signed
= true`); band nmax2 = 1024 (|n| <= 32) with `usr/inputs/modes_usr_n1024.txt`; dumps at t = 0 and tlim =
10.437508874065651 (N* + 10 e-folds); 17 dump variables phi, Pi, chi, K, alpha, gxx..gzz, Axx..Azz (zeta and R^NR
readers, the sign-pair TT reader, sf_tt2); release core-v0.13 card build, or core-v0.14 on ONE rank without
`box_sums` (same bytes as v0.13 by core's statement; never mix the two inside a set). Seeds 20262000 + i (G3's
first seeds, so the one-draw k-free twins exist in G3 and in kick2/dn_pairs).

| Set | Members | Seeds i | Signs | Draws | Kick member | Card memory | Card-hours a member (anta) | Lists (one job each) | Wall a job (anta speed) | Disk a member | Disk set | Card-hours set |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1-128-one | 96 | 0-15 | +1, -1 | pair (paper B's printed form) | k, time, pi | 3.3 GiB (+ < 0.2 GiB kick arrays) [ESTIMATE] | 0.038 (0.0351 + 8 per cent) | `p1_128_one.list` | 3.6 h | 0.57 GB (2 dumps x 17 x 16.8 MB) | 55 GB | 3.6 |
| P1-128-two | 96 | 0-15 | +1, -1 | independent | k, time, pi | same | 0.038 | `p1_128_two.list` | 3.6 h | 0.57 GB | 55 GB | 3.6 |
| P1-256-one | 16 | 0-3 | +1, -1 | pair | k, time | 18.8 GiB + up to 2 GiB [ESTIMATE] | 0.58 (0.537 + 8 per cent) | `p1_256_one.list` | 9.3 h | 4.57 GB (2 x 17 x 134 MB) | 73 GB | 9.3 |
| P1-256-two | 16 | 0-3 | +1, -1 | independent | k, time | same | 0.58 | `p1_256_two.list` | 9.3 h | 4.57 GB | 73 GB | 9.3 |
| P1-512 | 4 | 0 | +1, -1 | pair, independent | k | 143 GiB + kick arrays | about 9 a member on one card-equivalent (N^4 from 0.537) [ESTIMATE] | not written | - | 18.3 GB a dump | - | about 36 [ESTIMATE] |

P1-512 is **not runnable** (section 2). A substitute that runs after core-v0.14 and D9: the same four members with the
first-order kick (no `noise_kick_consistent`) on four A100 of one node with `box_sums = ordered`; it serves F1 (net
momentum at the papers' band) but not F2. Not listed until core-v0.14 is released and D9 holds.

Runnable P1 in total: 224 members, 25.8 card-hours at anta's speed, 256 GB, every member below 22 GiB on the card.
Why 256^3 drops `pi`: decision 0076 item 2 (`pi` corresponds to no slicing; it stays in the 128^3 set as the bracket
member).

## 4. Program P4: tails of zeta at 10^4 boxes

| Set | Members | Seeds i | Signs | Deck and options | Card memory | Card-hours a member | Lists | Wall a job | Disk a member | Disk set | Card-hours set |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P4 | 10080 (5040 sign pairs) | 0-5039 | +1, -1 | `inputs/p4_base.athinput`: the G3 deck, one draw per pair and first-order kicks as G3, band nmax2 = 1024, dumps at t = 0 and tlim with phi, Pi, chi, K, alpha | 3.3 GiB | 0.0351 | `p4_00.list` .. `p4_29.list`, 336 members each | 11.8 h | 0.168 GB | 1.69 TB | 354 |

Seeds 0-143 repeat G3's 288 boxes (run on release core-v0.7 at anta): a recorded, not blocking, comparison per pair
(machine and release differ; port test D3 says how such differences are judged). The tail statement stays the G3
statement (T) at about 35 times the boxes; the variance (V) is not part of P4 (G3 OPEN.md: its mesh dependence first).
Five dump variables are what the zeta table map and the health check read (`g3/read_pilot.py` reads phi, Pi, chi, K);
R^NR (`g3/read_seed.py`, which also wants gxx, gyy, gzz) is not read for P4. The reference side (one-patch delta N of
the same band, importance-sampled tail) is a processor job (`langevin/sdn/`, as for G3; `g3/pairs_g3.py --ref --tilt`).
Reading: about 30 s a member on one core, about 85 core-hours for 10080 members, in a `cpu`-partition job on Delta
(never on a login node).

## 5. Jobs, walls and the queue on Delta

- `scripts/gpu_batch.sh` runs a list in one job and has **no resume**: a job cut by preemption or the wall runs the
  whole list again. So: lists of at most 12 h (all of the above) on the non-preempt `gpuA100x4` partition (charge 1.0),
  wall 2 x the anta estimate until D10 gives Delta's speed; the preempt partitions (charge 0.5) only after core adds a
  resume (skip members whose status line says rc = 0; requested this batch) or with lists of about 2 h.
- The five-job cap stands on Delta (decision 0087 item 5): P4's 30 lists go through the queue five at a time.
- Account and memory options reach the scripts uniformly only after core's change (handoff section 8 item 2).
- Commands, on Delta, from the clone root ROOT, after the port tests named in section 6 hold [TO VERIFY there]:

      python3 tracks/E-stoch-inf/future/delta/gen_lists.py scratch/E-stoch-inf/delta_lists --root "$ROOT"
      harness/bin/nrpic-queue add --label E-p1-128-one --priority 5 -- --kind production --gate G3 --launcher batch \
        --list scratch/E-stoch-inf/delta_lists/p1_128_one.list --exe <Delta card build of the release> \
        --gpu-hours 5 --wall 08:00:00 --package tracks/E-stoch-inf/future/delta \
        --preregistered tracks/E-stoch-inf/future/delta/JOURNAL.md#entry-2 \
        --purpose "P1-128 one draw (future/delta/PLAN.md section 3)"

  and likewise `p1_128_two` (5 card-hours, 08:00:00), `p1_256_one` and `p1_256_two` (12 card-hours, 20:00:00 each),
  `p4_NN` (14 card-hours, 24:00:00 each). The lists must be written on Delta (`--root`), because AthenaK opens the
  mode file by the path it is given; the decks carry anta's path and every list line overrides it.

## 6. Order and prerequisites

1. Port tests D1, D2, D4, D5, D6(a) and D8 for the noise_draws and kick_family card lists (handoff section 6); D10
   gives seconds per cycle of this deck at 128^3 and 256^3 on an A100 40 GB (rescale the card-hours above).
2. `smoke_p1.sh` again with Delta's processor build (expected: the same rc, names and byte relations; not the same
   bytes as anta), and ONE P1-128 member on a Delta card with its memory footer (prediction: 3.3-3.6 GiB).
3. P1-128 (two lists), read; then P1-256 (two lists), read; then P4 in lists of 336.
4. Owed before a note quotes P1: the second reader of kb's novelty search (decision 0086 item 4) and the second-agent
   check of `sf_tt2_mean` (CLAUDE.md, core-v0.13); before P4 is quoted: nothing new (the readers are G3's, verified).
5. Owed by Track E to core before a 512^3 member rests on v0.14: the independent byte check of one G3 deck on four
   ranks against one rank with `box_sums = ordered` (core's request of 2026-12-04).

## 7. Readers (named now; each is run as a registered analysis with figures)

| Set | Question | Reader | State |
|---|---|---|---|
| P1 (a) | box-mean momentum constraint against 8 pi <Pi d_x phi>, one vs two draws | `draws/scripts/draws_read.py`, `draws/scripts/draws_extra.py` (con.hst columns 22-24) | exists; member names to map (`oKp000` ...) |
| P1 (b), (e) | a_zeta and its paired differences between kick members | `kick2/dn_pairs/scripts/dn_read.py` (G3 table map; paired by seed and sign) | exists for on/off pairs; extend to three members and two ensembles before reading |
| P1 (c) | parity-even one-point moments and tails per ensemble | `g3/read_pilot.py` (zeta), `g3/pairs_g3.py` | exists |
| P1 (d) | even and odd TT power of sign pairs, per kick member | `future/round1/scripts/pair256.py` (any N; tested on synthetic dumps, E-20261204-115336-33314b7) | exists |
| P1 | local f_NL from the bispectrum | `future/f7/bispec.py` | exists (tested on planted maps) |
| P4 (g) | the eight (T) items against one-patch delta N | `g3/read_pilot.py` with the table map (`g3/zeta_table.py`), `g3/pairs_g3.py` | exists |

## 8. Which planned members need more than 38 GB on the card

None of P1-128, P1-256 or P4 (largest 18.8 GiB measured, up to about 21 GiB with the consistent kick's arrays
[ESTIMATE]). Above 38 GB: every 384^3 box (61 GiB) and every 512^3 box (143 GiB: P1-512, P2, P3), which no single
Delta card holds at 512^3.
