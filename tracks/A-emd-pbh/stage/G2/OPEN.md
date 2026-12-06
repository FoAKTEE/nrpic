# What G2 of A-emd-pbh still lacks (lead of batch 62, 2026-12-02 ~03:05 PST; updated by the leads of batch 63, ~04:40 PST, batch 64, ~06:22 PST, batch 68, ~12:20 PST, batch 72, ~19:10 PST, batch 74, 2026-12-03 ~14:40 PST, batch 75, 2026-12-04 ~04:10 PST, batch 77, 2026-12-05 ~08:40 PST, and batch 78, 2026-12-06 ~06:10 PST)

Gate G2 was NOT passed on the independent review (coord/GATES.md; decision 0047; GATE_REVIEW.md) and stays not passed.
The second review is limited to conditions (a)-(d) of decision 0047 item 2 ((e) is done). Rulings: 0051 item 4, 0052
items 2-3, 0054 item 2 and 0055 item 3 (a gate result comes from a run started by the build that continues
deposit_adaptive exactly, or one never continued), 0056 items 1-3, 0057 item 3 and 0059 item 1 (a horizon mass states
the finder's angular grid, 17/16 or finer for a result, repeated offline from a restart file), 0061 item 7 (condition
(c) is not judged on a member whose spherical counterpart is a third late), 0064 items 5-7 (cap and particles per cell
of every member; two chains per owner; disk), 0069 item 5 ((b) needs no rerun of the older chain), 0072 item 7 (core's
continuous spread of capped clouds, one source session this round), 0073 item 2 (the spread with the cubic cloud only; Track A's
first test approved as scouting at priority 2, no gate result before core's card check q0163). Journals: periodic_threshold/JOURNAL.md from
"2026-12-01 09:22 PST" to the batch-62 entries (2026-12-02 02:56-03:04 PST); threshold_ball/JOURNAL.md entries 23-24.

## Card runs and processor runs (release core-v0.10 unless said; in-run finder grid ntheta 16, lmax 8)

| what | run id | queue / state at 03:05 PST | read by / outcome |
|---|---|---|---|
| RR1 = S1L-F again, (b), (d) | A-20261201-123639-06316f0 | DONE (q0124 + q0138, 1.05 card-hours) | A-20261202-054047-714cd8a: first find 169.28, ratio outside 0.514, t = 180 repeated on 17/16 and 32/16 within 0.07 per cent |
| RR3 = S1L to t = 75, (c) | A-20261201-154523-15ee648 | DONE (0.38 card-hours) | crossing (6.19, 6.45] t_H; 0 of 56 searches accepted |
| RR2 = S1L-q to t = 360, (b) quarter clause, (c) | A-20261202-062750-f188241 | DONE (q0139, 3 jobs, 1.7525 card-hours, continued twice under v0.10), closed batch 64 | reader A-20261202-141539-0ec39e9: crossing (340, 345] = (34.77, 35.28] t_H, the v0.8 bracket (i HOLDS); 512 searches t = 40-360, found 0, every one reason 4 after 2 iterations (A-20261202-141735-b0c4680; iii holds in the weak sense) |
| DL = ball d0.42, mesh B, faces at 64, (a) | A-20261202-102910-0e8d04c | DONE (q0140, one job 6072, 0.7003 card-hours, never continued), closed batch 64 | readers A-20261202-141538-e0e59ca, A-20261202-141656-539be16: DL1 HOLDS (outer part 2.6-4.0x smaller), DL2 HOLDS (detection and inner part identical), DL3 REFUTED at t = 20 (line 13-32 equal); (a) as written 0.973 |
| P2p = P0's peak at 8 particles per root cell, (c) | A-20261202-125122-f42448f | DONE (q0144, jobs 6080 + 6088, 0.8394 card-hours; continued once at t = 104.47 under v0.10, after every snapshot used), closed batch 68 | readers A-20261202-200859-69ca8b4 (a2_invariant --n 128), A-20261202-201217-df7324a (p2p_pair.py, beside P0L and the Newtonian controls): first J <= 0 on the probe proper time (51.39, 54.10] (P0L (71.95, 76.00]); 4.7-12.0 per cent late against the GR continuum (P0L 46.5-57.3), 8.6-20.8 against its own slice (P0L 26.6-33.7). (ii') HOLDS; the 03:02 expectation REFUTED; the 12:08 expectation's basis (P2p follows its fixed-mesh twin NP64, 40.6-45.6) REFUTED; the cap clause's premise withdrawn (the cap of P2p's peak is one level finer than P0L's at every density above a few rho_m) |
| RR2-F2 = the finder offline on RR2's restart file at t = 343.9 (inside the crossing bracket), (b), 0075 item 8 | A-20261202-200938-c531c8c | DONE, closed batch 68 (processors, v0.10 threaded build, 3 cores, grids 16/8 and 17/16) | G1-G3 HOLD (deck rule reason 4 as in the run; start_scan + trapped_tol reason 8; every round sphere r = 0.01-0.3 positive); G3's low-confidence clause REFUTED (the sphere integrals are smaller at 343.9 than at 360) |
| S0 = the spread at t = 0 on processors (core/tracks-acf athena_cpu; P0 and P2p data; cic uniform, pcs uniform, pcs shape) | A-20261202-122719-9f59c46 (first attempt A-20261202-122611-49d79c6 FAILED: key not in the deck) | DONE, closed (batch 63) | steps 16.6 and 7.8 times smaller with the shape spread (S0a' holds); the peak source RISES 1.1 per cent (S0c' REFUTED); the filtered integral moves by 9.4e-6 (asked of core); journal 2026-12-02 04:37 |
| P0S + P0C = the spread pair (pcs both; shape against uniform), (c) | A-20261202-220619-cbbdd1b (q0165, job 6109, 0.90 card-hours) | RAN, BOTH CUT by the 27-min wall before the crossing: P0S at t = 32.27, P0C at t = 53.30 (shape spread 0.51 s per cycle on the card, uniform 0.29). P0C continued on the same build (0074 item 9): q0172, A-20261203-181313-c67390c, job 6156, to t = 97.5, 0.36 card-hours. P0S continued on its own build (0083 item 6): q0174, A-20261204-012854-2a002f8, job 6176, from t = 32.27 to 97.5 in one job (0.89 card-hours; not cut), closed batch 75. P0K, the cic twin of P0C on core-v0.13 (0083 item 6): q0175 DONE, run A-20261204-062923-b2aaa21, job 6192 (28 min, 0.47 card-hours; first attempt A-20261204-041718-91b75c0 preempted after 24 min, closed as failed; processor smoke test A-20261203-222124-75985a3), closed batch 77 | PS2' HOLDS (card t = 0 tabs equal processor S0); PJ1 REFUTED: P0C 4.5-5.1 code units AHEAD of P0L at t = 35-55 (cloud or build, not separated), the lead closing to 3.4 by t = 75; PJ2 HOLDS: P0S ahead of P0C by 0.94 at t = 30 and growing (A-20261203-030330-be45d4d); P0C's first J <= 0 in code (85.0, 87.5], probe tau (74.49, 75.50] (A-20261203-221538-974ef8f, joined parts): PS1' P0C HOLDS, P0C-cont FAILED late by one snapshot (A-20261203-221809-55ce82c). Batch 75: P0S's first J <= 0 in code (75.0, 77.5], probe tau (67.18, 68.33] (joined reader A-20261204-115456-b8eca29), FOUR snapshots before P0C on the same executable; lead at equal min J 8.4 at t = 70, rising (A-20261204-115545-4a29881). PS1' P0S HOLDS (earlier by 1-5 snapshots, tau in [64, 74]); PSc2 HOLDS (8.3, 10.2 per cent below P0C at t = 32.5, 35); PSc1 FAILED early (predicted code (80, 87.5]). Batch 77 (readers A-20261205-161116-f2ce0d8, A-20261205-161846-7176a08): P0K's first J <= 0 in code (85.0, 87.5], probe tau (74.25, 75.18], and P0K EQUALS P0L to 1e-14..3e-13 relative at every P0L snapshot t = 10-90: PK1 FAILED as written and is refuted in favour of the cloud (P0C's mid-time lead over P0L is the cubic cloud's, not the build's). Latenesses: section "Latenesses against the references" below (the batch-75 "own slice" numbers alone are withdrawn, 0089 item 4) |
| P2C-a = P2p's 8-ppc data on P0C's executable and deck (pcs, uniform spread, deposit_ppc 2), (c) | A-20261205-171255-c7546e2 | DONE (q0183, job 6258, one job, 0.93 card-hours, cut by its wall at t = 46.99), closed batch 78. Continuation from its own restart file at t = 46.99 on the same executable (0090 item 8, up to 3.2 card-hours): q0186, entered 06:06 PST, submitted at once as run A-20261206-140611-8a7d4a7 (job 6308), one job, priority 2, ~10 GB | reader A-20261206-140044-af63d85 (a2_invariant --n 128): no J <= 0 to t = 45 (min J 0.0153); comparison A-20261206-140412-4eab712 (p2c_compare.py, figure looked at): PC2 REFUTED, P2C-a's min J ABOVE P2p's by 20, 49, 100, 252 per cent at t = 10, 20, 30, 40; at equal min J it LAGS P2p by 2.0, 4.3, 6.2, 7.7, 8.5 at t = 10-45, while at 1 ppc P0C LEADS P0K by 0.8-5.1 (the sign of the cloud's effect reverses between 1 and 8 ppc). PC1 (crossing in (52.5, 62.5]) not reached; PC1' (written before q0186): (62.5, 75.0] |
| ID2 (GR data at mesh and lattice 128) | A-20261201-172359-61173d5 | DONE | (i), (ii) HOLD |
| NB, N2, N-P0, N-q128 (Newton) | A-20261201-172403-ac06e1b, -182112-b4bcbab, -125233-f505653, -124942-504bda2 | DONE | both measures: table below |
| NP (Newton, particles halved) | A-20261202-054520-4963fc5 | DONE, closed | REFUTED as predicted at 21:45: (4.689, 4.863] t_H, the same J bracket as N-P0 |
| NM (Newton, mesh halved twice) | A-20261202-055650-2153618 | DONE, closed | REFUTED as written: (2.445, 2.558] t_H, 32 per cent EARLY against the continuum |
| J reader of every Newtonian control | A-20261202-105640-a3215a1, A-20261202-105929-b9e7a1b, summary A-20261202-110046-9bb3966 | DONE, closed | predictions of 02:56 and 03:00 HOLD; fig_newton_measures.png |
| N64 (Newton, P0's particles on a 64^3 mesh: the root-cap scale) | A-20261202-110311-b59d53d | DONE, closed | HOLDS: J (5.996, 6.200] t_H, 64.3 per cent late (reader A-20261202-111003-bda1e6d) |
| NP64 (Newton, ID2's 128^3 particles on a 64^3 mesh: P2p's twin) | A-20261202-110312-33d57a0 | DONE, closed | REFUTED: J (5.223, 5.410] t_H, 42.8 per cent, four snapshots before N64 (reader A-20261202-113647-b9f7be5; summary A-20261202-113803-fdcfd09) |

## State of the conditions, and what each waits for today

| condition (0047 item 2) | state | met? | waits for (queue ids) |
|---|---|---|---|
| (a) section-3 ratio < 0.1 at detection, whole exterior, every normalisation, both meshes (decision 0075 item 8: stays as written and not met; not re-normalised) | Approved and not yet built: the smooth-profile bracket pair (0056 item 3: 1.7 card-hours with DL, of which DL used 0.70). DL (faces at 64) read in batch 64: the OUTER leg of 0051 item 4 now holds (outer part 0.0089 of box E(0) at detection against 0.0323 with faces at 32; 2.6-4.0x smaller at every row 40-48); the INNER part is identical to RT2a-B's (0.9723 of the exterior E at detection) and did not fall with the mesh (RB6). As written: B 0.977, DL 0.973, A 0.907 | **NOT MET** (inner leg) | the smooth-profile bracket pair (APPROVED by 0056 item 3, about 1.0 card-hours left of its 1.7; not built: data with a smoothed edge, deck, smoke test and predictions first; one chain slot of A is free, P2p holds the other) |
| (b) finder finds the trapped surface on the restart files, no false acceptance | triaxial part met on v0.10 by RR1 (found from 169.28, repeated offline on 16/8, 17/16, 32/16); periodic chain's part: decision 0069 item 5 rules that RR1 plus the reading of P0L6's restart files, each labelled with its build, suffices (no rerun) | **MET AS WRITTEN** (judgement for the reviewer): RR2 ended; 512 searches t = 40-360, found 0, all reason 4 after 2 iterations. Strong form at BOTH restart files RR2 has after its first crossing (decision 0075 item 8): t = 343.9 (RR2-F2, A-20261202-200938-c531c8c, grids 16/8 and 17/16) and t = 360 (RR2-F, A-20261202-142005-3900379): the offline repeat reproduces the run's search, start_scan + trapped_tol 0.05 ends at reason 8, every round sphere r = 0.01-0.3 about the centre has a positive expansion integral | nothing: waits only for the second review. No file before the crossing is needed (0075 item 8) |
| (c) cause of the lag of the triaxial crossing named within the class | Newtonian controls (six spherical, re-read by the fresh reader, R5 HOLDS): the lateness is a resolution effect of the SOURCE scale (mesh), converging at about first order when particles and mesh are refined together (64.3 -> 27.6 at h_m = h_p; 29.0 -> 11.2 at h_m = h_p/2); at fixed mesh the particle spacing does not move it (N-P0 = NP); NM overshoots. GR: P0L (1 ppc) and P2p (8 ppc) differ in data sampling, particle spacing and (through deposit_adaptive) source scale at once; the direction "less late at 8 ppc" is supported by ONE pair (fresh reader R6). Batch 77: (i) P0K (cic, core-v0.13) equals P0L (cic, core-v0.6) to 3e-13, so the build carries nothing on this deck and P0C's mid-time lead over P0L is the cubic cloud's (question (vi) answered; RISKS 81 does not apply between v0.6 and v0.13 on cic decks); at the crossing pcs and cic fall in the same snapshot ((85.0, 87.5]). (ii) The continuum reference is the density at the PEAK, 1.4763 rho_m (crunch 48.36-49.05; decision 0090 item 8, accepted, no second reader); the latenesses below are against it. (iii) WITHDRAWN (0089 item 4): the split of the lateness into "initial data" and "evolution" points and "the uniform spread's sawtooth carries about 13 points"; the "own slice" reference is named below with the other two carried as a bracket. (iv) Batch 78, P2C-a read to t = 45 (q0183): at 8 ppc the cubic cloud LAGS the linear one (8.5 code units at equal min J at t = 45, growing), at 1 ppc it LEADS (5.1 at t = 50): the cloud's effect changes sign with the particle count, and at 8 ppc it is already a quarter to a third of P2p's 25-32.5-unit lead over P0K at the crossing. Its crossing (continuation q0186) is what PC1 judges | **NOT JUDGED** (0061 item 7; 0089 item 4: not judged, the second review not asked) | q0186 (P2C-a's continuation to its crossing, one job, priority 2); then, only after it is read, the deposit_ppc = 16 variant (0089 item 4) |
| (d) one triaxial phase-1 run to a found horizon with the bound met | RR1 on v0.10: horizon from 169.28; ratio outside the horizon at detection 0.514 (bound 0.1) | **NOT MET** | a member with a finer source: RR1 with the spread option and the cubic cloud (after q0165 is read and q0163 judged; about 1.1 card-hours), or S1L's data at 8 particles per root cell (P2p shows the spherical member at 8 ppc within about a tenth of the continuum; cost not estimated: P2p took 0.84 card-hours to t = 105); neither is queued (batch 68 enters nothing) |
| (e) corrections | done in batch 31 | MET | |

## Latenesses against the references (batch 77; reference fixed by decision 0090 item 8 in batch 78)

Probe-tau brackets of the first global J <= 0 (fresh reader R1, A-20261204-134023-d789d1d; P0K A-20261205-161116-f2ce0d8).
The continuum reference is the density at the PEAK of the analytic profile, 1.4763 rho_m (box mean of psi_N removed, as
the data were built), crunch 48.36-49.05 (analytic or finite-difference divergence of the slice; run
A-20261205-161711-036e9f1); decision 0090 item 8 accepts it without a second reader. Every lateness is quoted against it.
Named once, as such: the value at the CELL CENTRE nearest the peak (r = 0.27 on the 64^3 mesh) is 1.4695 rho_m (crunch
50.63-51.36); it tends to the peak value as h^2 and is a property of the mesh, not a reference (against it P0L would be
40.1-50.1 and P2p 0.0-6.9 per cent; same run).

| member (ppc, cloud, build) | probe tau | late against the continuum (peak, 1.4763) | vs own slice: bracket of three |
|---|---|---|---|
| P0L (1, cic, v0.6) | (71.95, 76.00] | 46.7-57.1 | 18.0-33.7 |
| P0K (1, cic, v0.13) = P0L to 3e-13 | (74.25, 75.18] | 51.4-55.4 | not computed (P0's slice: as P0L, 2.5-unit snapshots) |
| P0C (1, pcs uniform, tracks-acf) | (74.49, 75.50] | 51.9-56.1 | 21.5-32.8 |
| P0S (1, pcs shape, tracks-acf) | (67.18, 68.33] | 37.0-41.3 | 16.3-26.8 |
| P2p (8, cic uniform, v0.10) | (51.39, 54.10] | 4.8-11.9 | 8.6-20.8 |
| P2C-a (8, pcs uniform, tracks-acf) | no crossing to t = 45 (cut at 46.99; q0186 continues it) | not yet (PC1' expects ~20-45) | not computed |

"Own slice" (0089 item 4 (ii)): the named one is the LTB crunch of the r0 = 0.30 shell from the slice's METRIC (56.83 for
P0's data; CHECK.md 2.2, reproduced to the printed digits by the derivation check), because it is the evolution of what
the member starts from and does not depend on a deposit; carried as a bracket with it are the central closed-Friedmann
element with the ID-solve deposit (P0 57.77) and with each member's own t = 0 deposit (P0L 60.99, P0C 61.31, P0S 53.88;
P2p 47.08-47.33 for its own slice) (fresh reader A-20261204-134255-bb11aec, A-20261204-134450-fc48d9c,
fresh_reader.json). The brackets of the last column are over those three. No split of the lateness into "initial data"
and "evolution" parts is stated: the as-started references move by 4-7 units with the element and the deposit chosen.

## Condition (c): what the fresh reader confirmed and what it did not (batch 76; 0089 item 4; text in fresh_reader/README.md, section "Report")

Confirmed from the artefacts with its own reader (tested on a planted Zel'dovich field, A-20261204-133929-71c4886):
R1 the first-crossing brackets of all four GR members equal the lead's; R4 the cap timing (P2p leaves the root at code
12-14, P0L/P0C at 48-50, P0S at 40-42; one level finer than P0L at equal density); R5 all seven Newtonian brackets and the
continuum 3.716 t_H (3.7188/3.7162 by its own top hat); R3 within its tolerance of 1; R6 the DIRECTION "less late at 8
ppc", supported by ONE pair on two executables (batch 77: the build part of that caveat is now bounded, P0K = P0L to
3e-13 across v0.6 and v0.13). Question (vi): the P2p-P0L statement survives the cloud-or-build difference (3.9-5.1 code
units against 5.6-18.7).
Not confirmed: (1) the continuum reference 48.3-49.1 (the reader's 50.6-50.9 from 1.4695 and a Richardson value of
deposits); batch 77 shows both densities remove the box mean and differ in the evaluation point, and names A with its
reason; decision 0090 item 8 (batch 78) accepts A, the peak value, as the one reference (no bracket any more); (2) the split into "initial data" and "evolution" points
(R3's 16-17, batch 75's 13 points of sawtooth): withdrawn; (3) that the P0S-P0C difference is evolution: the reader finds
it consistent with the t = 0 source difference (1.4436 -> 1.4606 rho_m moves the as-started crunch by -7.4, the crossing
by -7.2) [its JUDGEMENT; not tested]. Not done by the reader: an independent rebuild of the continuum profile (done in
batch 77 by the lead, so it is not independent), LTB shell crunches, c_sph in the global J (CHECK.md 2.5; RISKS 74), card
scatter of one member. Particle count is not separated from source scale (deposit_adaptive ties them): P2C-a and then the
deposit_ppc = 16 variant do that. Condition (c) stays NOT JUDGED.

### Item (c) after batch 78: the lateness against particles per root cell and against the cloud

Shown [VERIFIED, one member each, runs named in the tables above]: (1) at one particle per root cell the build carries
nothing (P0K = P0L to 3e-13, core-v0.6 and core-v0.13) and the cloud moves the mid-time collapse but hardly the crossing
(P0K and P0C cross in the same snapshot, code (85.0, 87.5]; against the peak 51.4-55.4 and 51.9-56.1 per cent); the shape
spread (P0S) moves the crossing by four snapshots (37.0-41.3); (2) with the linear cloud, eight particles per root cell
make the member far less late (P2p 4.8-11.9 against P0L/P0K 46.7-57.1); (3) with the cubic cloud at eight particles per
root cell the member LAGS its linear twin by 8.5 code units at t = 45 and the lag still grows (P2C-a against P2p), while at
one particle the cubic cloud LEADS by up to 5.1: the cloud's effect on the timing changes sign between 1 and 8 ppc.
Not shown: (i) P2C-a's crossing and lateness (q0186); (ii) why the sign changes (no run in which a cause could have
failed; candidates in periodic_threshold/JOURNAL.md 2026-12-06 06:05, untested); (iii) particle count separated from the
source scale (deposit_adaptive ties them: the deposit_ppc = 16 variant, not entered before P2C-a is read); (iv) a second
member of any pair (card scatter of one member); (v) a builds-and-deck identity for v0.10 against tracks-acf on the pcs
deck. So the statement "the lateness falls with particles per root cell" holds for the linear cloud (one pair) and is
open for the cubic cloud until q0186 is read. Condition (c) stays NOT JUDGED.

## Every Newtonian control in both crossing measures (A-20261202-110046-9bb3966; risk 70 closed)

The GR readers (a2_invariant.py) use the minimum over the lattice of J = det(dx/dq) (forward differences); the
Newtonian readers used the axis separations. Restated in both (t/t_H; lateness against the continuum central collapse
3.716 t_H for the spherical peak):

| control | h_p | h_m | separation | J | lateness in J |
|---|---|---|---|---|---|
| N-P0 | 0.3125 | 0.156 | (4.863, 5.041] | (4.689, 4.863] | +29.0 (26.2-30.9) per cent |
| NB (box 40) | 0.3125 | 0.156 | (4.863, 5.041] | (4.689, 4.863] | +28.7 (26.2-30.9) |
| NP | 0.156 | 0.156 | (4.689, 4.863] | (4.689, 4.863] | +27.6 (26.2-30.9) |
| N2 | 0.156 | 0.078 | (4.036, 4.193] | (4.036, 4.193] | +11.2 (8.6-12.8) |
| NM | 0.3125 | 0.078 | (2.445, 2.558] | (2.445, 2.558] | -32.2: early |
| N64 | 0.3125 | 0.3125 | (6.200, 6.409] | (5.996, 6.200] | +64.3 (61.4-66.9) |
| NP64 | 0.156 | 0.3125 | (5.223, 5.410] | (5.223, 5.410] | +42.8 (40.6-45.6) |
| N-z128 (S1L) | 0.3125 | 0.156 | (3.588, 3.734] | (3.588, 3.734] | triaxial |
| N-z (S1L) | 0.3125 | 0.3125 | (4.520, 4.689] | (4.520, 4.689] | triaxial |
| N-q128 (S1L-q) | 0.3125 | 0.156 | (29.283, 29.869] | (29.283, 29.869] | triaxial |

Consequences: every c of S1L and S1L-q stands (their Newtonian references have one bracket in both measures). The
spherical reference moves one snapshot earlier in J (N-P0, NB); the code's c_sph (CHECK.md 2.5: 0.985-1.067, read
with the central cell's J) rises by about 0.08 if its GR bracket is unchanged in the global J [TO VERIFY by the fresh
reader]. The batch-49 judgement "under-resolution of the peak by the particle lattice and its deposit" holds for Newton
in this form: a resolution effect of the peak, converging when particle spacing and mesh are refined together; neither
half alone is the cause (NP64 refuted the intermediate reading of 03:02 that the mesh alone carries it).

## Level cap and particles per cell of every member (0064 item 5; core outbox 2026-12-01 21:28Z)

Under deposit_adaptive the cap of each particle is root + floor(log2(cbrt(N_root rho / rho_m / deposit_ppc))) clipped
to [deposit_min_level, deposit_max_level]; where the leaf is finer than the cap each root cell of the CIC cloud is
spread uniformly over its leaf cells (order zero), which makes the 1-2 per cent steps at the root-cell faces.
- Periodic GR members (decks peak_leak / peak_leak_f / peak_leak6; deposit_adaptive = true, deposit_ppc = 2.0, CIC, no
  compensation, root 64^3, h_root = 0.3125): P0L, P0L6, S1L, S1L-h, S1L-q, S1L-F, RR1, RR2, RR3: 64^3 particles, ONE per
  root cell, cap at the root level at t = 0 everywhere; it leaves the root only where the density has grown by the
  factor the formula needs [TO VERIFY from a run: the first cycle at which the peak's cap leaves the root level].
- P2p: 128^3 particles, EIGHT per root cell, same deck: cap at the root level for rho < 4 rho_m (core), so the peak is
  root-capped at t = 0 as in P0L. SM3 (2026-12-01): its t = 0 steps did not fall (1.9 and 2.4 per cent). During the
  collapse, by the same formula, its cap is one level finer than P0L's at every density above a few rho_m (batch 68:
  the premise of the 21:46 cap clause, "P2p does not test the deposit scale", is withdrawn) [TO VERIFY by the fresh
  reader, item (4): the cycle at which each member's peak leaves the root level].
- Newtonian controls (a2_newton.athinput, Fourier Poisson): no cap, CIC on a uniform mesh: 1/8 particle per mesh cell in
  N-P0, NB, N2; one in NP; 1/64 in NM; one in N64; eight in NP64.
- Ball members (threshold_ball, conv_ball; nested static meshes): no deposit_adaptive, PCS with compensation, one
  particle per cell of the local level (B-N8 eight). The root-face steps do not exist there.
Which gate results depend on the steps: (a) no. (b) RR1's found/not-found: no [JUDGEMENT: found on three grids, two
start radii]. (c) yes: by the Newtonian twins the root-capped source scale and the particle count both carry the GR
spherical lateness; P2p and the spread test decide it. (d) possibly: 0.514 is measured on a staircase source; the third spread member tests it.

## Horizon masses and their angular grid (0057 item 3, 0059 item 1)

Ball: repeated on 32/16 (FG, +2.3e-4). Periodic box: RR1 at t = 180 repeated on 17/16 and 32/16 (+0.07, +0.04 per cent
from 16/8; A-20261202-054047-714cd8a). Every RR1 mass is "16/8 in run, within 0.07 per cent of 17/16 and 32/16 at
t = 180"; other box masses (P0L6, S1L-F on v0.8) enter no result.

## Results that rest on chains continued with deposit_adaptive under builds older than core-v0.10

S1L (A2 crossing, FD files), P0L6 (DR), S1L-q (A2Q), S1L-F ((b), (d)): RR1 and RR3 replace S1L-F and S1L; RR2 replaced
S1L-q in batch 64 (same crossing bracket (340, 345]; c = 1.37-1.68 stands on v0.10); P0L6 is not rerun (0069 item 5: its restart files serve (b) with their build stated; no number of
its physics enters a package). Not touched: P0L, S1L-h, every ball member, the Szekeres runs.

## For the fresh reader who checks the spherical-lateness reading (it ran in batch 76: package fresh_reader/, findings above; the list stays as the record of what was given)

Give a verifier who made none of them, as artefacts and not as conclusions:
1. Data: P0 `scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3/`, ID2 `.../A-20261201-172359-61173d5/ID2_mu0.3/`, P2p
   `.../A-20261201-172832-0d02a5e/P2p_mu0.3/` and the slice reader runs A-20261201-180611-3441b3f, A-20261201-182037-14dd0ae.
2. GR members: P0L (A-20261122-235305-4ea0aa5, read by P0X in A-20261201-125233-f505653/P0L_inv), P2p
   (A-20261202-125122-f42448f; its run directory and peak.traj*.bin; read by A-20261202-200859-69ca8b4 and
   A-20261202-201217-df7324a), and the spread test: P0C joined across its continuation (first part A-20261202-220619-cbbdd1b/P0C to t = 53.30, q0172's
   A-20261203-181313-c67390c/P0C_cont from 53.30, SAME core/tracks-acf card build; joined reader A-20261203-221538-974ef8f,
   pair reader A-20261203-221809-55ce82c), P0S joined likewise (first part A-20261202-220619-cbbdd1b/P0S to t = 32.27,
   q0174's A-20261204-012854-2a002f8/P0S_cont from 32.27, same build; joined reader A-20261204-115456-b8eca29, pair
   reader A-20261204-115545-4a29881), P0K
   (cic twin of P0C on core-v0.13, when it has run). RISKS 81: members are compared only within one build; P0L ran on
   core-v0.6, P2p and RR1-RR3 on v0.10, P0S/P0C on core/tracks-acf (v0.12 base), P0K on v0.13.
3. Newtonian controls: N-P0 `.../A-20261201-125233-f505653/N-P0/`, NB `.../A-20261201-172403-ac06e1b/NB/`, N2
   `.../A-20261201-182112-b4bcbab/N2/`, NP `.../A-20261202-054520-4963fc5/NP/`, NM `.../A-20261202-055650-2153618/NM/`,
   N64 `.../A-20261202-110311-b59d53d/N64/`, NP64 `.../A-20261202-110312-33d57a0/NP64/`.
4. Readers to rerun or replace with their own: `periodic_threshold/scripts/{a2_crossing,crossing_check,a2_invariant,
   id_slice,newton_measures}.py`, `stage/G2/derivation_check/scripts/p0l_check.py` (shell passages from peak.traj*.bin,
   lattice 128 for P2p, tracked tags of P2p_mu0.3/track.json).
5. Predictions to judge against: periodic_threshold/JOURNAL.md 2026-12-01 09:22 (P2p (ii)), 10:06 (ii'), 21:45 (NP,
   NM), 21:46 (cap clause), 2026-12-02 03:02 (P2p expectation, N64, NP64), 03:04 (spread test).
6. Questions: (i) recompute every first crossing in the global J and in the central cell's J, and the lateness against
   3.716 t_H (Newton) and against each GR slice's own exact crunch and the continuum (48.3-49.1); (ii) is the
   Newtonian lateness a matter of the mesh and not of the particle spacing (N-P0/NP/N2/NM, N64/NP64)? (iii) does P2p's
   lateness against its own slice stay near P0L's 33.5 per cent (cap at the root) or fall; (iv) c_sph in the global J
   on both sides; (v) is "under-resolution of the peak by the root-capped source" named for the GR member, or not;
   (vi) the spread pair: does P0C's 5-unit mid-time lead over P0L (closing to 3.4 by t = 75, crossing inside P0L's
   bracket) come from the cloud or from the build (P0K separates them), and does any P2p-P0L statement survive with
   the build difference counted as an error of that size (RISKS 81)?

## When the second review can be asked for

Not yet (0089 item 4: the second review is not asked for): (a) has its outer leg of 0051 item 4 shown (DL) but not its
inner leg, and stays as written (0075 item 8); (b) is met as written (RR2; strong form at t = 343.9 and 360, the two
restart files after the crossing); (c) is not judged: the fresh reader has run (batch 76), its findings are answered in
batch 77 (P0K read, the decomposition withdrawn), the continuum reference is fixed (0090 item 8), P2C-a is read to t = 45
(PC2 refuted; batch 78) and its continuation q0186 is entered; its cause in GR is not named before P2C-a's crossing is read; (d) is not
met on v0.10 (0.514).

## Failed criteria and predictions that stay on record

Batch 78: PC2 (P2C-a's min J below P2p's by 0-35 per cent at t = 10-40; measured 20-252 per cent ABOVE: refuted at every
time; I carried the sign of the cloud's effect from 1 ppc to 8 ppc, and it reverses). The right-panel title of
fig_p2c_compare.png (A-20261206-140412-4eab712) is cut at the edge (cosmetic, recorded, not rerun).
Batch 77: PK1 (P0K within 5 per cent of P0C at t = 10-50; measured 4-70 per cent above P0C and equal to P0L to 3e-13:
the cubic cloud, not the build, carries P0C's mid-time lead; I had argued that a wider cloud delays the collapse); CR2's
clause "the data file's central particle agrees with the spline value to 1e-6" (5.2e-4: the masses were not formed
with fields.bin's psi to better than a few 1e-4). The batch-75 statements "about 13 of the 31-33 points are the
sawtooth" and R3's "16-17 points of initial data" are WITHDRAWN (0089 item 4). The fresh reader's own failed predictions
(central J = global J for P0L and P2p; its continuum within 1 of 48.3-49.1; P0L's cap leaving the root near its crossing)
are in fresh_reader/JOURNAL.md entry 2.
Batch 75: PSc1 (P0S's first J <= 0 predicted in code (80.0, 87.5], probe tau [72.0, 75.5]; measured (75.0, 77.5],
(67.18, 68.33]: I extrapolated the lead over P0C linearly from t = 20-30; it accelerates). The figure title of
fig_spread_partial.png (A-20261204-115545-4a29881) still says "P0S cut at t = 32.27": a fixed string, recorded.
Batch 74: P0C-cont (first J <= 0 predicted in code (72.5, 85.0], probe tau [64, 74]; measured (85.0, 87.5],
(74.49, 75.50]: the mid-time lead over P0L closes late; I had subtracted it whole).
Batch 72: PJ1 (P0C within 2 per cent of P0L at t = 10-50; measured 4-41 per cent below, 5 code units ahead); the 04:37
premise "P0C is P0L redone on this build" (true at t = 0, not for the evolution); q0165's wall (27 min each) too short
for both members (pcs and the shape spread cost 1.7 and 3.0 times P0L's card step). Batch 68: the P2p expectation of 2026-12-02 03:02 ([56, 63]; measured (51.39, 54.10]); the basis of the 12:08 expectation
(P2p follows its fixed-mesh Newtonian twin NP64: P2p 4.7-12.0 per cent against the continuum, NP64 40.6-45.6); the
premise of the 2026-12-01 21:46 cap clause (withdrawn); RR2-F2 G3's low-confidence clause (sphere integrals smaller at
t = 343.9 than at 360). Batch 64: DL3 (predicted the x-line rms over 13-32 at t = 20 at least 2x lower with faces at 64; measured equal within
0.7 per cent: the line violation there is made inside before the faces' signal arrives). Batch 62: NP (predicted [3.95, 4.45], measured (4.689, 4.863]); NM (predicted [4.60, 5.10], measured (2.445, 2.558];
its clause's reading "the mesh alone cures most of it" withdrawn: NM overshoots); NP64 (predicted within one snapshot
of N64, measured four earlier); the 03:02 reading "a matter of the mesh, not of the particles" withdrawn. Batch 56: my J clause of the NB check
(J crossed one snapshot earlier); the checker's N2 number ("below ~10 per cent"; 8.6-12.8, interpolated 12.5); batch 49:
N-P0 (predicted [3.4, 4.2] t_H, measured (4.863, 5.041]); P2p (i) (56.8 predicted, 46.57 measured); SM3 (both numbers);
the P0X addendum's 1.2-1.3 and the lower end 27 of "27-34 per cent" withdrawn; the S1L entry 1.06 of DERIVATION_C.md's
table; batch 46: P0X; batch 44: R1's first-find clause, R2, R3 both clauses, RB5's first clause, RB6, RB7's second
clause, reader run A-20261129-060027-bf7d4b3; batch 41: RA2 at 45.75, q0108 FAILED at the guard; batch 40: F1 (window and
stall clauses), F3, RX first attempt; batch 34: SM-q's start-up step clause, OB's total clause, LF's null, OH's agreement
clause, C3-G reading withdrawn; earlier C3, A2, C1 (ii) horizon part of the card run, T4, T5, T6, K, K2, K3, F1, F2, G,
AZ1, D2-D4, A2X's bound, P17's lapse clause, P18 for N256 at tau 10 and 40, P21 at tau 20, H's t = 0 clause, FP4, FP6.

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
