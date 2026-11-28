# Track B (S2) at G3: scope of the science runs

Written by the lead of batch 42, 2026-11-28, before any production run of G3 and before the
independent review that decision 0051 item 1 asks for. Nothing of the production set below is
queued. Labels: [VERIFIED] read in a registered run (run id) or a file (path:line);
[BACKGROUND] standard result; [JUDGEMENT] my choice or inference; [TO VERIFY] open. Units and
conventions of `../population/DESIGN.md` (conformal time t, a = (1 + t/2)^2, box L = 8 initial
Hubble radii, k_f = 2 pi/L). `$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

What G3 asks (track sheet, `coord/CHARTER.md` 9.5): three-way convergence of the pancake
gravitational waves; a quantitative statement of when relativistic corrections become
significant. What decision 0051 item 1 narrows it to: the gravitational-wave signal of the
population in the Gamma-driver gauge, with the conditions listed there; they are items 2-8
below, each with the place in this text that meets it.

## 1. The science question, in one sentence

At what amplitude of the early-matter-era spectrum, and from what stage of halo formation on,
does the band strain of a halo population computed in full general relativity depart from what
the Newtonian symmetry of the same box predicts, by more than the numerical error and the
measured gauge dependence of that strain?

## 2. The statistic and its estimator

Primary statistic (the one every criterion below is about):

- Band strain h_B(a): rms over the shells 1 <= |k|/k_f <= 8 of the TT strain of the conformal
  spatial metric, corrected for the spatial gauge piece, in the files' form
  h_B^2 = sum_{n=1}^{8} S_n / n^2, S_n the shell power of the corrected spectrum.
  Estimator: Z4c dumps in double precision, each chosen by the time in its header (never by
  index: chain segment ends add dumps, `../population/JOURNAL.md` 2026-11-27 23:35); TT
  projection and gauge correction `gw_diag` (`gauge.tt_strain_from_conformal`), band sum
  `population/scripts/compare_legs.py band_rms2` over `spec_cor`. The reader is tested on a
  plane TT wave (raw band equals A^2 to 6e-14, corrected equals raw; second review RE0, run
  B-20261128-090728-b147338) [VERIFIED]. A second, independent reader exists
  (`stage/G2/verifier/scripts/vlib.py`; it reproduced the lead's spectra to 1e-15,
  stage/G2/VERIFIER.md) [VERIFIED]; every G3 number is read by both.
- Shell spectrum S_n(a), n = 1..8: the "stochastic-background spectrum" of the box in the band
  the mesh resolves at all three meshes. Above 8 k_f nothing is claimed (the zero-shift
  high-k excess grows with the mesh; population JOURNAL 2026-11-26, M3 second part) [VERIFIED].

Derived statistic for the science question:

- Departure from the Newtonian similarity at equal stage. The Newtonian box depends on sigma1 a
  only (DESIGN.md section 3, property 2, measured P4) [VERIFIED], so a Newtonian strain at
  amplitude 2 sigma1 and scale factor a equals 4 times the strain at sigma1 and 2a (second-order
  source, Phi^2) [BACKGROUND; the S3 bound 3-5.5 around 4 was written on it]. Define
  R_rel(a) = h_B(0.028, a) / [4 h_B(0.014, 2a)] - 1, read at a = 16, 25, 32, 49, 66 (so that
  the partner epoch 2a stays at or below a = 132). In the Newtonian limit R_rel = 0 up to the
  transient of starting the two members at different stages [JUDGEMENT]; general relativity
  breaks the symmetry through the horizon scale (k/H changes with a). Measured so far, one per
  cell, zero shift, raw: the ratio h(0.028, a)/h(0.014, 2a) = 3.84-4.76 at a = 26-70, i.e.
  R_rel = -0.04 to +0.19 (population JOURNAL 2026-11-26, S3; run named there) [VERIFIED], not
  yet in the gauge or at the sampling of G3.

Invariant cross-check (not a primary statistic): the magnetic part of the Weyl tensor on
common slices, `population/scripts/weyl_gauge.py splitx`, through two bulk statistics, the
median of B_ij B^ij over cells and its mean over the half of the cells with the larger lapse.
The core-weighted mean I_B is NOT used: see item 3.

## 3. Every late number is a quantity of the Gamma-driver gauge, with its gauge dependence beside it

Late means a > 49. Format of every late number in the note and the ledger:

    h_B(a) = value  [num: particle e_N, mesh e_M]  [gauge: shift R_s(a), lapse R_l(a)]  [Mr, Hr at a]

- R_s(a): the shift dependence, Gamma driver over zero shift at the same lapse condition,
  measured: 0.98365, 0.95032, 0.80264, 0.64258 at a = 49, 64, 100, 132 at one particle per cell
  and 0.95032, 0.80289, 0.64387 at a = 64, 100, 132 at eight (second review RE2 and RE3, runs
  B-20261128-085358-7d3a1b4, B-20261128-090728-b147338) [VERIFIED]. It does not fall with the
  sampling: it is a property of the coordinate observable, quoted as a separate systematic,
  never folded into the numerical error. Only the Gamma driver is run in G3 (the zero shift fails
  in resolved cores: 256^3, a = 102, guard stop; population JOURNAL 2026-11-25, q0007 disclosure)
  [VERIFIED], so R_s is carried from these runs, at sigma1 = 0.014 only.
- R_l(a): the lapse dependence, the gauge leg of G3 (item 7), measured in G3 at both amplitudes.
- The invariant measure, with its mesh scale read first (condition of decision 0051 item 1):
  the reading that was void (W5, B-20261128-040950-1404d91, wrong epochs) is redone with every
  256^3 dump chosen by its header time, run B-20261128-182958-99fdfb5 (prediction W5c,
  population JOURNAL 2026-11-28 10:30). Already known from W5's two rows at valid epochs
  (t = 12, 18) [VERIFIED, entry 10:30]: halving the cell doubles the core-weighted I_B
  (M = 2.00, 2.10 at a = 49, 100) and moves the median by 0.3-0.5 per cent. Rule fixed now:
  a Weyl statistic enters G3 only if its mesh ratio 256^3/128^3 at a = 132 lies within 0.95-1.05
  (power); the core statistic is excluded on the two rows already read; the bulk statistics are
  admitted or excluded by W5c: read, section 11 (median and 90th percentile admitted).
- A statement meant to be independent of the gauge is made only with an admitted invariant
  statistic, compared between the gauges, with its measured gauge difference (bulk median at
  eight per cell: 0.9580 and 0.9332 in power at a = 100, 132; run B-20261128-084129-a0a5947)
  [VERIFIED] beside it.

## 4. Range

The science ends at a = 132.25 (t = 21). The runs go on to t = 21.916 (a = 141.7); no number in
132.25 < a <= 141.7 is quoted unless every leg of item 9 has been read there first (second
review, condition 3). Lower end: a >= 4 for the strain (the junk of the initial data dominates
before; DESIGN.md section 9 item 4) [VERIFIED as text].

## 5. Sampling and constraints

Every population run of G3 has eight particles per cell or more. The constraint level is
quoted beside every late number, from the run's own `pop.cstat.hst`. Measured for the 128^3,
eight-per-cell, Gamma-driver member (q0107; run B-20261128-183000-6803658) [VERIFIED]: mean
relative momentum constraint Mr = 0.0075, 0.0173, 0.0427, 0.0568 at a = 49, 64, 100, 132
(one per cell: 0.0374, 0.0745, 0.1636, 0.1977), Hamiltonian Hr = 2.2e-4, 6.0e-4, 1.45e-3,
1.92e-3. At one per cell halving the cell lowers Mr by only 10-13 per cent (C2 held), so the
constraint level is set by the sampling per cell, not by the mesh. The band strain itself does
not move with the sampling (8/1 per cell: 1e-5) [VERIFIED, RE1]: eight per cell is for the
constraints and the halo catalogue. Trigger fixed now: if Mr at a = 132 exceeds 0.10 in any
production member at eight per cell, its late numbers are not quoted and a 27-per-cell member
of that amplitude at 128^3 is run first (1.9-2.8 card-h, three to four times q0107's cost by
the particle share of mem_fit, B-20261128-030350-19295a4) [JUDGEMENT].

## 6. Halo masses

No claim on halo counts or masses against the mesh before the member of 256 cells at eight per
cell (M8, item 9) has been read: the one-per-cell catalogue is not converged with the mesh
(failed on record, G2). Halo masses are quoted with equal particle masses (`--equal-mass`, R25)
and by proper distance or with their gauge (R23). The band strain does not need the catalogue;
the halo statements (counts, largest mass, the stage at which halos form) wait for M8.

## 7. The gauge leg: the lapse condition, with a run that can fail

Named: the lapse condition, at fixed Gamma-driver shift. Production slicing: the conformal-time
lapse d_t alpha = beta^i d_i alpha - (1/3) alpha^2 Khat (`lapse_harmonic = 1/3`, `lapse_oplog
= 0` in the deck `$S/B-20261128-034731-640f4f4/chain/input.athinput` lines 47-51; advected by
the command-line overrides of q0107, `z4c/lapse_advect=1.0`, `z4c/shift_advect=1.0`,
`z4c/shift_Gamma=0.75`, `z4c/shift_eta=1.0`, its manifest) [VERIFIED]. Leg: the volume lapse
d_t alpha = beta^i d_i alpha - (1/3) gamma^(1/6) alpha Khat (`lapse_volume = 1/3`,
`lapse_harmonic = 0`, the rest unchanged), which also gives alpha = a on the homogeneous
universe, so the background time coordinate is the same and the two slicings differ only where
matter clusters; it keeps alpha - gamma^(1/6) constant, so the lapse falls where matter
collapses (`coord/INTERFACES/cosmo_gauge.md` lines 34-35) [VERIFIED as documented; not yet run
by this track]. Shift, damping, step and data as q0107; executable the release core-v0.9 (q0107
ran on core-v0.8; on a uniform mesh the two give the same bytes, item 9).

Predictions for the leg (L), written now; each can fail:
- L0 (processors, before any card): the 64^3 eight-per-cell box of q0070 (data
  B-20261126-222552-2e44186) with the volume lapse and
  the Gamma driver reaches t = 21.9 without a guard stop on the threaded release build
  core-v0.9. Refuted by a stop; then the leg is replaced by the K-driver (`lapse_kdriver`, same
  file line 36) with its own L0, and the plan waits. (Amended 2026-11-28 10:40 PST, before the
  run: 64^3 at eight per cell instead of 32^3 at one, because those data exist and have the
  sampling of G3; at 32^3 the halo cores, where the two lapses differ, are not resolved.)
- L1 (card, sigma1 = 0.014, 128^3, eight per cell): reaches a = 132 without a guard stop.
  Refuted by a stop before a = 132: then no lapse dependence is known after the stop and the
  science of item 1 ends at the stop epoch for both amplitudes.
- L2: h_B(volume lapse)/h_B(conformal lapse) = R_l within 0.98-1.02 at a <= 49 (the shift
  gave 0.984 at a = 49). REFUTED above 5 per cent at any a <= 49: then even the early strain
  depends on the slicing beyond its numerical error, and every G3 number is a quantity of the
  slicing as well as of the shift.
- L3: at a = 100 and 132, |R_l - 1| at most half of |R_s - 1| (the lapse differs from the
  production one only inside the clustered matter, the shift everywhere the matter moved)
  [JUDGEMENT]. REFUTED if |R_l - 1| >= |R_s - 1| at both epochs. Not a pass or fail of G3:
  R_l is quoted beside every late number whatever its size.
- L4: the same leg at sigma1 = 0.028 (L1-L3 at a <= 66): R_rel computed in both slicings
  differs by less than |R_rel| itself at every epoch where |R_rel| > 0.05. If not, a departure
  from the Newtonian similarity is not claimed as relativistic: it is a slicing effect.

## 8. The first source: the clause across three meshes, placed

SCOPE.md section 6 ("within a truncation error that falls at second order between 64, 128 and
256 cells") is unmet: before a ~ 60 the first-source mesh differences sit near 1e-4 of the
strain and do not fall from 64 to 128 cells, and no 256-cell member exists
(`../first_source/README.md` round 3, item 2) [VERIFIED]. Placed in G3 as follows (also the
"three-way convergence of the pancake gravitational waves" of the track sheet):
- F256: the first-source member at 256^3, one particle per cell, same deck and data generator
  as the 128^3 member, to a = 140. Cost 6-9 card-h: the 128^3 member took 1362 s for 2774 cycles
  to t = 21.66 on a card (0.38 card-h; B-20261119-153655-2deca0a, `e1_p1_n128` log) [VERIFIED];
  times 16 (eight times the cells, twice the cycles) gives 6.0, times the population's measured
  256/128 cost ratio of 20 (598 against 29.8 s per unit t, mem_fit B-20261128-030350-19295a4)
  gives 7.6 [arithmetic]; 9 leaves room for a chain's restart overhead [JUDGEMENT]. Prediction F1: after shell crossing (80 <= a <= 140) the 128/256 difference is below
  the 64/128 difference (1.3e-2 of |s|) by a factor 2.6 or more (observed order ~1.4 from 64/128
  would give 2.6) [JUDGEMENT]; REFUTED if the factor is below 1.5 (no convergence). Prediction F2:
  before a ~ 60 the 128/256 difference stays near 1e-4 of |s| (the floor is not truncation);
  REFUTED (the floor is truncation) if it falls by 3 or more. Either way the pre-crossing
  agreement with the second-order reference is quoted at the floor read here, not as second-order
  convergence, unless F2 is refuted.
- Particle leg (1, 8, 27 per cell at 64^3) and its mesh partner exist (G1) [VERIFIED as listed
  in first_source/README.md]; the gauge leg of the first source is L0's processor build at
  64^3 with the volume lapse (processors), predicted to move the post-crossing box-mode strain
  by less than the 64/128 mesh difference; refuted above it.
- F256 runs after L1 and A2 (item 9): it does not bear on the population's question, and the
  population can end the plan first.

## 9. Runs, order, and card budget (60 card-hours toward G3, decision 0051)

Everything at L = 8, nc = 3.2, seed 1, Gamma driver (shift_Gamma 0.75, shift_eta 1.0, shift and
lapse advected: q0107's deck and overrides),
release core-v0.9 (uniform meshes keep the bytes of core-v0.8, orch outbox
20261128T085017Z, so the v0.8 members q0060 and q0107 compare with v0.9 members; the rule to
compare within one build holds for anything refined), eight particles per cell, to t = 21.916, Z4c dumps
every 0.25 in t in double precision. Costs from measured members: 128^3/8 ppc 0.774 card-h
(q0107); 256^3/8 ppc 12.2 card-h, 8.0-16.4 by the particle-cost band (mem_fit,
B-20261128-030350-19295a4) [VERIFIED]. Order is by what could end the plan first.

| Step | Run | What it decides, and how it ends the plan | Card-h |
|---|---|---|---|
| 0 | processors: W5c (running), L0 at 32^3, initial data of the 0.028 member at 128^3/8 ppc | invariant admitted or not; volume lapse viable or K-driver | 0 |
| 1 | L1: 0.014, 128^3, volume lapse | L1-L3; a stop before 132 ends the late science at the stop | 0.8-1.0 |
| 2 | A2: 0.028, 128^3, conformal lapse | survives to a = 66 or the amplitude scan is one point (then no R_rel, and G3 reports the 0.014 strain only, with its legs) | 0.8-1.2 |
| 3 | L4: 0.028, 128^3, volume lapse | L4: whether R_rel is a slicing effect | 0.8-1.2 |
| 4 | M8: 0.014, 256^3, conformal lapse (data B-20261128-030420-33ccdca, running on one core, 30-55 h) | mesh leg at eight per cell (criterion G3-2), halo catalogue (item 6), K1-K3 of population JOURNAL 2026-11-27 19:02 | 8.0-16.4 (refuted above 20) |
| 5 | seed 2 at 0.014 and 0.028, 128^3 | sample variance of h_B and R_rel at one realisation of the box | 1.6-2.4 |
| 6 | F256 (item 8) | the first-source clause | 6-9 |
| 7 | A3: 0.056, 128^3, one per cell, only if its initial data converge (DESIGN.md section 9 item 1) | whether the third amplitude exists; a stop before a = 33 (equal stage 132 of 0.014) ends it | 0.2-0.3 |
| 8 | M8b: 0.028, 256^3 (only if 1-6 leave 20 card-h and G3-2 held) | mesh leg of R_rel | 8.0-16.4 |
| | reserve for preemption and retries (chains lose up to a segment each) | | 6 |
| | total without step 8 | | 24-36 |
| | total with step 8 | | 32-52, within 60 |

Queue rule: priority 5 (no gate package waits) except M8, priority 2 when its data exist; at
most two entries of this owner in the queue at once; nothing of steps 1-8 is queued before the
independent review of this text.

## 10. Criteria of G3, fixed now, and what refutes each

| Id | Criterion | Number | Refuted by |
|---|---|---|---|
| G3-1 | particle number, each amplitude (8 against 1 per cell, 128^3, same gauge) | h_B ratio within 0.99-1.01 at a = 49, 64, 100, 132 (0.014: 1e-5 measured) | a ratio outside 0.95-1.05 at any of those epochs |
| G3-2 | mesh at eight per cell (M8 against q0107, 0.014) | h_B ratio within 0.97-1.03 to a = 132 (one per cell: 2.8 per cent) | above 5 per cent at any of a = 64, 100, 132 (then the mesh error is quoted as that difference, no order) |
| G3-3 | gauge, shift | quoted beside every late number (item 3) | not a pass/fail item; its size is measured |
| G3-4 | gauge, lapse condition | L1-L4 (item 7) | as written there |
| G3-5 | constraints | Mr <= 0.10 at a = 132 in every production member | Mr > 0.10 (item 5 trigger) |
| G3-6 | relativistic corrections (the science claim) | R_rel at a = 16-66 with e = sqrt(e_N^2 + e_M^2) of both members and its slicing difference; "significant" = abs(R_rel) > 3 e and > the slicing difference | a claim is withdrawn if L4 is refuted at that epoch, or if seed 2 moves R_rel by more than its value |
| G3-7 | first source (item 8) | F1, F2 | as written there |
| G3-8 | literature | the Newtonian sigma^(7/2) law (DESIGN.md section 2; P9) compared with the GR runs at equal stage; the band strain of 0.014 against the near-field estimate of the particles (9-13 per cent at 6 <= a <= 20 with zero shift, DESIGN.md section 11) redone in the Gamma driver | a disagreement is reported, not hidden; no number is adjusted |

Prediction for the science result, written before any production run [JUDGEMENT]: in the
Gamma driver at eight per cell, abs(R_rel) stays below 0.10 at a <= 32 (virial potentials of
0.028's halos at that stage are those of 0.014's at a = 64, below 0.02 by DESIGN.md section 3)
and is the first significant departure, if any, at a = 49-66. Refuted if abs(R_rel) > 0.10
at a <= 32 with the slicing difference smaller than R_rel.

## 11. Readings this scope waits for (processors), and their outcomes

- Constraint level at eight per cell (B-20261128-183000-6803658): read, item 5. G8b's
  constraint part held (seen before the run); C1 failed, not refuted; C2 held.
- W5c, the mesh scale of the Weyl statistics (B-20261128-182958-99fdfb5, judged in
  B-20261128-185702-62d5af1, figure looked at): mesh ratio 256^3/128^3 at a = 132, in power,
  median 1.035, 90th percentile 1.012 (ADMITTED by the rule of item 3), larger-lapse half 1.065,
  core-weighted I_B 2.19 (EXCLUDED). With the admitted median the gauge-independent statement at
  a = 132 is: the two shift gauges differ by 3.4 per cent in amplitude at eight per cell, against a
  mesh change of 1.7 per cent at one per cell (a = 100: 2.1 against 0.2). Prediction (iii) of W5c
  failed, not refuted (population JOURNAL 2026-11-28 10:58).

## 12. Not in this scope

The zero shift (fails in resolved cores); the shearing-dust case (failed as run, cause open,
G2 reservation 5); any number above |k| = 8 k_f; black-hole formation (sigma1 = 0.056 is a
scouting step that may end at a stop); refinement (`cosmo_amr`), which would change the
estimator's mesh and is a separate leg.
