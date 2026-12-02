# QUEUE_ORDER: every proposed card entry of Track E, in the order the lead enters them

Lead of E-stoch-inf, batch 59, 2026-12-02 13:15 UTC. Decision 0071 items 3-4: helpers prepare entries, the lead enters
them in one stated order, at most four of this owner waiting at a time; first what the user asked for on 2026-12-01
(the tensor results and the comparison with the published lattice work), then F4, F12, F7, F8, F11. The paired mesh
set for the variance of gate G3 is already queued (q0152-q0154). Every 256-cell deck carries `dump_vars` (core-v0.12);
a chain sets `--keep-rst`. Card-hours are the entry's request; "exp." is the expected use where a cost basis exists.
Disk is what the entry writes on /data (nothing is deleted). Each entry's prediction is in the journal named in the
last column and is committed before the entry is added (production entries: `--preregistered <path>#entry-N`).

## A. Already in the shared queue (state 13:15 UTC)

| Queue id | Label | What | Card-h req. | Disk | State | Prediction |
|---|---|---|---|---|---|---|
| q0150 | E-t128-mech | G2T A10 and A6's s^2 pair on the card (0065 item 3(c), (e)) | 0.5 | 10 GB | submitted (job 6077, pending) | future/round2 JOURNAL entry 1 |
| q0151 | E-fs128-r1 | F6/F10 on the Florio-Shellard set-up (published lattice work) | 0.9 | 11 GB | waiting | future/round2 JOURNAL entries 2, 4 |
| q0152 | E-g3-mesh160 | variance step 1 of G3 (mesh 160) | ~0.6 | ~21 GB | waiting | g3/JOURNAL entry 24 |
| q0153 | E-g3-mesh192a | variance step 1 (mesh 192, seeds 0-1) | ~0.65 | ~21 GB | waiting | g3/JOURNAL entry 24 |
| q0154 | E-g3-mesh192b | variance step 1 (mesh 192, seeds 2-3) | ~0.65 | ~21 GB | waiting | g3/JOURNAL entry 24 |

Ended this session and read: q0147 (E-f1-amp128, 0.14 card-h) and q0148 (E-f3c-seeds128, 0.15 card-h), future/round1
JOURNAL entry 4.

## B. To enter, in this order (none entered this session: four of this owner were waiting)

| # | Label | List / deck | Build | Card-h req. (exp.) | Disk | Prediction (to commit first) | Condition |
|---|---|---|---|---|---|---|---|
| 1 | E-f1-mesh256s | `future/round1/inputs/f1_mesh256s.list` (deck `usr256_s.athinput`, dump_vars phi Pi chi K gxx..gzz; smoke E-20261202-125132-2e6eadc) | `.work/build_gpu_v12` | 1.0 (0.6) | 5 x 1.34 GB = 6.7 GB + end restart | round1 entry 1 (F1-a3) restated after entry 4: does the USR crossover from Q = 16 to Q = 4 (at |n| ~ 10 on 128^3) move outward with the mesh? A new entry 5 states it before entry | none |
| 2 | E-f1-mesh256h | `f1_mesh256h.list` (s = 1/2 partner) | v12 | 1.0 (0.6) | 6.7 GB | same entry | after #1 is submitted |
| 3 | E-fs128-r2 | Florio-Shellard deck of q0151 at mode scale 0.30 (kb's best reading of their A = 1000, sigma_h = 2.3e-2; kb post 2026-12-02 12:41) | v12 | 0.3 | ~3 GB | round2: a new entry after q0151 is read (compare at equal sigma_h, not equal A) | after q0151 is read |
| 4 | E-f4-s128a | `future/f4/inputs/cards/s128a.list` (box S, seeds 1-2) | v12 | 0.6 (0.56) | 5 GB | f4/CARDS.md "Prediction entry" copied into f4/JOURNAL | none |
| 5 | E-f4-s128b | `s128b.list` (seeds 3-4) | v12 | 0.6 | 5 GB | same | none |
| 6 | E-f4-s128w | `s128w_s64.list` (step leg w = 0.0025 and 64^3 mesh leg) | v12 | 0.65 | 2.8 GB | same | none |
| 7 | E-f12-m8 | `future/f12/inputs/card_f12.list` lines C1 (turn deck 64^3 and 128^3; SPEC M8) | v12 | 0.25 | 4.3 GB | f12/CARDS.md criteria C1 (fixed 2026-12-02) | split the list by its comment lines first |
| 8 | E-f12-tq128m | C2 (sign pair through the turn; second order: decision 0069) | v12 | 0.1 | 3.7 GB | criteria C2 | after #7 |
| 9 | E-f12-spq | C3 (spectator second order, scales 100 and 200, 64^3 and 128^3) | v12 | 0.3 | 8.9 GB | criteria C3 | after #7 |
| 10 | E-f7-* | F7 estimators: no entry proposed yet (helper future/f7 still running in this batch) | - | - | - | - | its CARDS.md |
| 11 | E-f8-128 | f8 tilted-well deck at 128^3, 16 seeds, dump_vars phi Pi K | v12 | 0.6 (0.5) | 3.2 GB | f8/DESIGN.md section 8 (F8-b1..b3) | precondition P1 of f8/CARDS.md (64^3 processor rehearsal) HELD first |
| 12 | E-f8-256 | same deck at 256^3, one seed, dump_vars | v12 | 0.8 (0.6) | 1.6 GB | same | after #11 is read |
| 13 | F11-A128 .. F11-L128 | future/f11/CARDS.md entries 1-5 (paper A's plateau, sigma = 0.1, 1, 0.5, level 2, linear) | v12 | 0.25 together | 43 GB | f11/CARDS.md table and COMPARE.md | gate item 6 of f11/CARDS.md (langevin_box at 128^3) |
| 14 | F11-A256 | f11 entry 6 (256^3, two seeds, dump_vars) | v12 | 0.13 | 33 GB | same | modes for nmax2 = 4096 made |
| 15 | E-f4-r128 | f4 `r128.list` (box R mesh partner) | v12 | 0.5 | 5 GB | f4/CARDS.md | after #4-#6 are read |
| 16 | E-f4-r256-s11..s14 | f4 entry 4: box R at 256^3, one chain per seed, `--keep-rst 2`, dump_vars in the deck | v12 | 4 x 1.3 | 40 GB | f4/CARDS.md | after #15 is read; the lead decides (outside F4.1's 3.0 card-h budget) |
| 17 | F11-B256 | f11 entry 7 (optional) | v12 | 1.0 | 33 GB | f11/CARDS.md | only if F11-B128 shows a paired skewness difference above its spread |

Totals for B #1-#14 without the conditional #15-#17: about 7.0 card-hours requested (about 5.4 expected) and about
130 GB. With #15-#17: about 13.7 card-hours and about 210 GB.

## C. Not yet proposable

- The paired production set with `noise_kick_consistent` on and off (decision 0069 item 2(c)): waits for core's card
  check of the option (0069 item 2(f)) and for the sizing of kick2/dn_pairs (running in this batch). kick2/check
  (CHECK.md "Blocking") names nothing that blocks it.
- The rest of T9 (0065 item 3(e)), if the anisotropic sector is to be claimed: after q0150 is read.
- A 256^3 two-field turn ensemble (2.8 card-h): after #7 holds.
