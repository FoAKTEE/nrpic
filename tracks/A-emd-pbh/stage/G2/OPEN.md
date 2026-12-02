# What G2 of A-emd-pbh still lacks (lead of batch 56, 2026-12-01 ~21:50 PST)

Gate G2 was NOT passed on the independent review (coord/GATES.md; decision 0047; GATE_REVIEW.md) and stays not passed.
The second review is limited to conditions (a)-(d) of decision 0047 item 2 ((e) is done). Rulings: 0051 item 4, 0052
items 2-3, 0054 item 2 and 0055 item 3 (a gate result comes from a run started by the build that continues
deposit_adaptive exactly, or one never continued), 0056 items 1-3, 0057 item 3 and 0059 item 1 (a horizon mass states
the finder's angular grid, 17/16 or finer for a result, repeated offline from a restart file), 0061 item 7 (condition
(c) is not judged on a member whose spherical counterpart is a third late), 0064 items 5-7 (deposit steps: state the
cap and the particles per cell of every member; two chains per owner; disk). Journals: periodic_threshold/JOURNAL.md
from "2026-12-01 09:22 PST" to the batch-56 entries (21:38-21:46 PST); threshold_ball/JOURNAL.md entries 23-24.

## Runs (release core-v0.10 unless said; in-run finder grid ntheta 16, lmax 8 in every box and ball deck)

| what | run id | state at 21:50 PST | read by / outcome |
|---|---|---|---|
| RR1 = S1L-F again, (b), (d) | A-20261201-123639-06316f0 | DONE (q0124 + q0138, 2 jobs, 1.05 card-hours, to t = 205) | A-20261202-054047-714cd8a: (i)-(iv) HOLD; first find 169.28, ratio outside 0.514, mass 5.829; t = 180 repeated on 17/16 and 32/16 within 0.07 per cent |
| RR3 = S1L to t = 75, (c) | A-20261201-154523-15ee648 | DONE (0.38 card-hours) | crossing (6.19, 6.45] t_H; 0 of 56 searches accepted |
| RR2 = S1L-q to t = 360, (c), (b) quarter clause | registered at dispatch | q0139 waiting (4 segments, ~2 card-hours) | RR2 predictions 04:35 |
| DL = ball d0.42, mesh B, faces at 64, (a) | registered at dispatch | q0140 waiting (3 segments) | threshold_ball entry 23 DL1-DL3 |
| P2p = P0's peak at 8 particles per root cell, (c) | registered at dispatch | q0144 waiting (3 segments, ~1-1.5 card-hours) | P2p (ii'), and the interpretation clause of 21:46 (cap at the root level) |
| ID2 (GR data, mesh and lattice 128), (c) | A-20261201-172359-61173d5 | DONE | (i), (ii) HOLD |
| NB (Newton, box 40), (c) | A-20261201-172403-ac06e1b | DONE, closed | HOLDS: (4.863, 5.041] t_H, as N-P0; no box effect |
| N2 (Newton, particles and mesh halved), (c) | A-20261201-182112-b4bcbab | DONE, closed | HOLDS: (4.036, 4.193] t_H; lateness 32.4 -> 12.5 per cent; lead's own reader A-20261202-053908-7d13e37 gives the same bracket |
| NP (Newton, particles halved only) | A-20261202-054520-4963fc5 | running (processors, 3 threads, ~3 h) | predictions 21:45: [3.95, 4.45] t_H |
| NM (Newton, mesh halved only) | A-20261202-055650-2153618 | running (processors, 3 threads) | predictions 21:45: [4.60, 5.10] t_H |

## State of the conditions

| condition (0047 item 2) | state | met? | waits for |
|---|---|---|---|
| (a) section-3 ratio < 0.1 at detection, whole exterior, every normalisation, both meshes | unchanged since batch 46 (B 0.977, A 0.907 as written; inner part does not fall with the mesh) | **NOT MET** | DL (q0140); the smooth-profile bracket pair (0056 item 3; not built) |
| (b) finder finds the trapped surface on the restart files, no false acceptance | RR1 on v0.10: found from 169.28 in run, and offline on its t = 180 file on 16/8, 17/16, 32/16 from two start radii; nothing accepted before detection; RR3: 0 of 56 to t = 75 | **PARTLY**: the triaxial part is met on a v0.10 run never continued under an old build; the periodic chain's part (P0L6, found at t = 140 in FD with 4000 iterations) rests on files of a chain continued under v0.6 (0055 item 3) | RR2 (q0139) for the quarter-amplitude no-false-acceptance clause; a decision whether P0L6's files must be redone on v0.10 (request to orch) |
| (c) cause of the lag of the triaxial crossing named within the class | Newtonian spherical control: the lateness falls with the resolution (N2 32.4 -> 12.5 per cent) and is not a box effect (NB): under-resolution VERIFIED for Newton, its halves (particles or mesh) not separated (NP, NM). GR: initial-data part shown (ID2, P2p slice); evolution part not tested (P2p). | **NOT JUDGED** (0061 item 7) | P2p (q0144); NP, NM; then RR2/RR3 crossings and the triaxial remainder |
| (d) one triaxial phase-1 run to a found horizon with the bound met | RR1 on v0.10: horizon from 169.28; ratio outside the horizon at detection 0.514 (bound 0.1) | **NOT MET** | a finer-peak triaxial member (P2p's settings, or deposit_ppc = 1, on S1L's data) if P2p shows the lateness is resolution |
| (e) corrections | done in batch 31 | MET | |

## Level cap and particles per cell of every member (0064 item 5; core outbox 2026-12-01 21:28Z)

Core's answer [VERIFIED by core, runs core-20261201-211734-fc546cb, -212149-463cdb6, -212509-8033304]: under
deposit_adaptive the cap of each particle is root + floor(log2(cbrt(N_root rho / rho_m / deposit_ppc))) clipped to
[deposit_min_level, deposit_max_level]; where the leaf is finer than the cap, each root cell of the CIC cloud is spread
uniformly over its leaf cells (order zero), which makes the 1-2 per cent steps at root-cell faces; no prolongation.
- Periodic GR members, decks peak_leak / peak_leak_f / peak_leak6 (deposit_adaptive = true, deposit_ppc = 2.0,
  deposit_min_level = 0, deposit_max_level = 31, CIC, no compensation, root mesh 64^3, h_root = 0.3125):
  P0L (A-20261122-235305-4ea0aa5), P0L6 (A-20261125-044641-7d5bd16), S1L (A-20261123-025907-97bab8d), S1L-h
  (A-20261126-125306-0653547), S1L-q (A-20261128-011607-3e2d530), S1L-F (A-20261128-012211-c9cedc1), RR1, RR2, RR3:
  64^3 particles, ONE particle per root cell; the cap is the root level at t = 0 everywhere (core: the formula falls
  below the root level and is clipped to it) and leaves it only where the density has grown by the factor the formula
  needs [TO VERIFY from the run: the first cycle at which the peak's cap leaves the root level].
- P2p: 128^3 particles, EIGHT per root cell, same deck: cap at the root level for rho < 4 rho_m (core), so at t = 0
  (peak 1.48 rho_m) the peak is root-capped as in P0L.
- Newtonian controls N-z128, N-P0, N-q128, NB, N2, NP, NM (a2_newton.athinput, Fourier Poisson): no deposit_adaptive,
  no cap, CIC on a uniform mesh: 1/8 particle per mesh cell (two mesh cells per particle spacing) in N-P0, NB, N2;
  one per mesh cell in NP; 1/64 in NM.
- Ball members (threshold_ball, conv_ball; nested static meshes): no deposit_adaptive, PCS with compensation c = 1/6,
  one particle per cell of the local level (conv_ball/DESIGN.md (d)); B-N8 eight. The root-face steps do not exist
  there.

Which gate results depend on the steps: (a) no (ball members only). (b) the found/not-found of RR1 [JUDGEMENT: no;
the horizon is found on three grids and from two start radii in a deposit at its own cap]. (c) yes in part: the GR
spherical lateness of P0L (33.5 per cent) and every S1L crossing were made with the peak deposited as a root-cell
average; but the Newtonian control, which has no cap and no steps, is as late at the same particle lattice (31-36 per
cent), so the steps are not needed for most of the lateness [JUDGEMENT on two runs; NP and NM test the halves].
(d) possibly: the region ratio of 0.514 is measured on a staircase source; not tested [TO VERIFY with a member at
deposit_ppc = 1].

## Horizon masses and their angular grid (0057 item 3, 0059 item 1)

Ball: repeated on 32/16 (FG, +2.3e-4). Periodic box: RR1 at t = 180 repeated on 17/16 and 32/16 (+0.07, +0.04 per cent
from 16/8; A-20261202-054047-714cd8a). Every RR1 mass is "16/8 in run, within 0.07 per cent of 17/16 and 32/16 at
t = 180"; other box masses (P0L6, S1L-F on v0.8) enter no result.

## Results that rest on chains continued with deposit_adaptive under builds older than core-v0.10

S1L (A2 crossing, FD files), P0L6 (DR), S1L-q (A2Q), S1L-F ((b), (d)): RR1 and RR3 replace S1L-F and S1L; RR2 replaces
S1L-q when it runs; P0L6 (DR) has no rerun. Not touched: P0L, S1L-h, every ball member, the Szekeres runs.

## For a fresh reader (asked by the lead's spec when N2 and P2p have both ended)

N2 has ended; P2p has not been dispatched (q0144 waiting). The list is written when P2p ends; HANDOFF.md holds its
draft (paths of N2, NB, ID2, P2p's slice, P2p's run, NP, NM, the readers and the journal entries to check).

## When the second review can be asked for

Not yet: (a) has no leg of 0051 item 4 shown; (b) waits for RR2's quarter clause; (c) is not judged until P2p (and NP,
NM) have run; (d) is not met on v0.10 (0.514).

Measure mismatch found in batch 56 (periodic_threshold JOURNAL 21:57): the Newtonian controls were read with the axis
separation (a2_crossing.py), the GR members with J (a2_invariant.py); on NB they differ by one snapshot (3.6 per cent of
t). Every c of DERIVATION_C.md and the 31-36 per cent of N-P0 are to be restated in the J measure before (c) is judged.

Failed criteria and predictions that stay on record: batch 56: my J clause of the NB check (J crossed one snapshot
earlier); the checker's N2 number ("below ~10 per cent";
measured 8.6-12.8, interpolated 12.5); batch 49: N-P0 (predicted [3.4, 4.2] t_H, measured (4.863, 5.041]); P2p (i)
(56.8 predicted, 46.57 measured); SM3 (both numbers); the P0X addendum's 1.2-1.3 and the lower end 27 of "27-34 per
cent" withdrawn; the S1L entry 1.06 of DERIVATION_C.md's table; batch 46: P0X; batch 44: R1's first-find clause, R2,
R3 both clauses, RB5's first clause, RB6, RB7's second clause, reader run A-20261129-060027-bf7d4b3; batch 41: RA2 at
45.75, q0108 FAILED at the guard; batch 40: F1 (window and stall clauses), F3, RX first attempt; batch 34: SM-q's
start-up step clause, OB's total clause, LF's null, OH's agreement clause, C3-G reading withdrawn; earlier C3, A2, C1
(ii) horizon part of the card run, T4, T5, T6, K, K2, K3, F1, F2, G, AZ1, D2-D4, A2X's bound, P17's lapse clause,
P18 for N256 at tau 10 and 40, P21 at tau 20, H's t = 0 clause, FP4, FP6.

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
