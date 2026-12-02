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
  `population/scripts/compare_legs.py band_rms2` over `spec_cor`. [AMENDED 2026-11-29, A1: this
  estimator is withdrawn; the files' form carries a factor a and a shell weight q.] The reader is tested on a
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
  R_rel(a) = h_B(0.028, a) / [4 h_B(0.014, 2a)] - 1 [AMENDED 2026-11-29, A1, A3: with h_B the
  exact per-mode band power, and the claim made for Delta R = R_rel - R_rel^N; AMENDED 2026-12-01,
  A11, A12: R_rel^N is R^{N,wave}, read on the analysis mesh ng = 128], read at a = 16, 25, 32, 49, 66 (so that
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
  (power) [AMENDED 2026-11-29, A4: replaced by the rule of a third of the gauge difference]; the core statistic is excluded on the two rows already read; the bulk statistics are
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
constraints and the halo catalogue. Trigger fixed now [AMENDED 2026-11-29, A6: read over each member's science window]: if Mr at a = 132 exceeds 0.10 in any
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
- [Outcome 2026-11-29, A10: L0 HOLDS; L0b (ii) refuted, indicative.]
- L4: the same leg at sigma1 = 0.028 (L1-L3 at a <= 66) [AMENDED 2026-11-29, A2, A5: thresholds]: R_rel computed in both slicings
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
- [AMENDED 2026-11-29, A8: F2 is judged as mesh and particles together; F256 runs independently
  of the population's outcome, after step 1.] F256 runs after L1 and A2 (item 9): it does not bear on the population's question, and the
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

[AMENDED 2026-11-29, A10: the order and step 1 below are replaced by the amended order; the table is
kept as written on 2026-11-28; its sums are corrected in A9.]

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

[AMENDED 2026-11-29, A5, A7: G3-1, G3-2, G3-3, G3-5, G3-6, G3-8 changed; G3-4b added.
AMENDED 2026-12-01, A11, A12: G3-6 is judged against R^{N,wave} (A11) with the error e of A12
(the reference's own error and the seed scatter of Delta R added); what G3-6 can state is written
in A12 in plain words.]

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

[AMENDED 2026-11-29, N4 of the review: the prediction below was written after S3 had been seen and
the existing band data meet it; it describes the data. The test is the shift leg, A2.]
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

## 13. Amendments of 2026-11-29 (lead of batch 45), after the independent review

Review: `../g3/scope_review/SCOPE_REVIEW.md` (findings B1-B3 blocking, S1-S5, N1-N6); ruling
`coord/DECISIONS/0054` item 5. Checked with numbers of my own in `../g3/scope_check/` (JOURNAL
entries 2026-11-29 00:49-00:59, predictions committed before each run). The wording of sections
1-12 above is kept as written on 2026-11-28; where it is replaced, a bracketed pointer names the
amendment here. `$S` as above.

**A1 (B1, the estimator; CONFIRMED and widened).** The files' form sum_n S_n/n^2 equals
c_f a q times the band power, with c_f = k_f^2/(32 pi rho_c) and a shell weight q: the shell
index n = rint(|k|/k_f) divides each mode's k^2 by n^2 k_f^2, which is 2 for the off-axis modes of
shell 1. Measured q = 1.10-1.43, depending on the gauge and the epoch (rows of
B-20261128-085358-7d3a1b4) [VERIFIED, B-20261129-085431-cd54fdf]. A synthetic pair with
h(0.028, a) = 4 h(0.014, 2a) exactly gives R_rel = 2^(-1/2) - 1 = -0.2929 through the files' form
(same run). Amended definition: **h_B^2 is the exact per-mode band power**, the sum over the
modes with 1 <= rint(|k|/k_f) <= 8, Nyquist planes out, of the TT strain power (raw and
corrected), as `stage/G2/gate_review/review_check2.py bands` ("exact") and the verifier's
`vlib.tt_power` compute it. Neither the files' form nor the files' form divided by c_f a is used
for any G3 number: the second still carries q, which differs between the two members by up to
10 per cent (1.300 against 1.429 at a = 66) and moves R_rel by up to 0.047 (K2',
B-20261129-085800-8eb4cc6). Reader test before any G3 number (RE-R): two synthetic TT fields with
h(2 sigma, a) = 4 h(sigma, 2a) give R_rel = 0 to 1e-12 through the reader actually used.
Measured with the named estimator, 128^3, 1 ppc, raw strain (the existing members: 0.014 in the
driver; 0.028 at zero shift to a = 25, in the driver from t = 8): R_rel = -0.003, +0.026, -0.025,
+0.179, +0.023 at a = 16, 25, 32, 49, 66 [VERIFIED, B-20261129-085800-8eb4cc6]. The shift ratio of
item 3 in the named estimator (corrected band, driver over zero shift): R_s = 0.983, 0.947,
0.768, 0.591 at a = 49, 64, 100, 132 (the files' form gave 0.984, 0.950, 0.803, 0.643) [VERIFIED,
same run]; every later quotation of R_s uses these.

**A2 (B2, the shift; CONFIRMED, sharper).** If the shift's effect on the band followed coordinate
time and not the stage, it would put R_s(a)/R_s(2a) - 1 into R_rel: +0.006, +0.020, +0.049,
+0.268, +0.577 at a = 16, 25, 32, 49, 66 in the named estimator (the review's files'-form numbers
reproduced within 0.006) [VERIFIED, B-20261129-085800-8eb4cc6]. The measured +0.179 at a = 49 lies
inside that bracket; +0.023 at a = 66 rules the coordinate-time hypothesis out there. New item
7b, G3-4b, the shift leg inside the driver family, at one particle per cell (ruling 0054 item 5),
128^3, all else as q0107 (shift_Gamma 0.75, shift and lapse advected), release core-v0.9:
- S-a: 0.028 in the driver from t = 0, shift_eta = 1.0 (also the 0.028 member of G3-1 at 1 ppc).
- S-b: 0.014, shift_eta = 2.0 (partner: gd1, B-20261124-210431-6bf48af, eta 1).
- S-c: 0.028, shift_eta = 2.0.
Prediction (written now, before the runs) [JUDGEMENT: 1/eta is the gauge's own clock in
coordinate time]: |R_rel(eta = 2) - R_rel(eta = 1)| <= 0.05 at a <= 32; at a = 49-66 the
difference is at least 0.06 (the shift dependence of the band grows from a ~ 50 on, R_s = 0.983 at
a = 49, 0.947 at 64). REFUTED in its first part if the difference exceeds 0.05 at any a <= 32:
then R_rel is a property of the shift gauge at every epoch and no departure is claimed at all.
A departure at a = 49-66 is claimed only if the eta difference is below |Delta R|/3 (A5).
Survival (written now): S-a and S-c reach a >= 66 (t >= 14.25) without a guard stop, as the 0.028
box did in the driver from t = 8 (to a = 143, population JOURNAL 2026-11-25 18:51); REFUTED by a
stop before a = 66 (then R_rel at eta = 2 ends at the stop). S-b reaches t = 21.916.

**What the track can and cannot claim about a relativistic effect after a = 50 (stated plainly).**
The band strain after a ~ 50 depends on the shift at the 5 to 41 per cent level in amplitude
(R_s = 0.947 at a = 64, 0.768 at 100, 0.591 at 132, named estimator) and the departure sought is
of order 0.18 (a = 49) or less. The only gauge-independent statistic admitted (A4) measures the
bulk curvature, which carries about 1 per cent of the band's k^4-weighted TT power at a = 100-132
(review P8), so it does not measure the band.
- The track CAN claim: (i) values of the band strain and of R_rel after a = 50 as quantities of
  the Gamma-driver gauge (Gamma 0.75, eta 1, advected), each with R_s, the eta difference (A2) and
  R_l (lapse leg) beside it; (ii) a bound: if |Delta R| stays below the measured gauge spread,
  "no departure from the Newtonian similarity larger than the gauge spread X is seen in this gauge
  family"; (iii) at a <= 32, where R_s = 1 to 0.017 and the coordinate-time bracket is <= 0.05, a
  departure in Delta R, if the eta leg holds there and A5's threshold is met.
- The track CANNOT claim: that any departure of the band strain from the Newtonian similarity
  after a = 50 is a relativistic (physical) effect. Unless the eta leg shows R_rel to change by
  less than a third of its size there (A2), no departure after a = 50 is called relativistic, and
  even then it is reported as "in the Gamma-driver family", since a gauge-invariant measure of the
  band does not exist in the track. A physical statement after a = 50 needs an invariant band
  observable (for example the electric and magnetic Weyl parts filtered to |k| <= 8 k_f and shown
  to converge with the mesh), which is outside this scope and goes to G4 or later.

**A3 (B3, the Newtonian reference; CONFIRMED in part).** The derived statistic is
Delta R(a) = R_rel^GR(a) - R_rel^N(a); a departure is claimed for Delta R, not for R_rel.
- R_rel^N, quasi-static: the Newtonian-mode pair of the same box and particles (128^3, L = 8;
  newton_s014 B-20261124-172958-fc4a2cf, newton_s028 B-20261124-172958-73b0662) through the code's
  own near-field source (`population/scripts/analyze.py` TTBox.source, h = F/(a k^2), exact band):
  -0.002, -0.003, -0.010, -0.001, +0.005, +0.012, +0.011 at a = 4, 8, 16, 25, 32, 49, 66
  [VERIFIED, B-20261129-085401-c5c3943; qs/a^2 constant to 0.5 per cent in the linear regime]. The
  code's Newtonian near field obeys the similarity in the band to 0.012.
- R_rel^{N,wave}: the same Newtonian source sequence propagated by the linear tensor equation of
  the matter era from h = h' = 0 at tau0 = 2 (the procedure of the brief's S2 question: N-body plus
  the TT formula). Not yet computed; a constant source alone gives +0.158, -0.008, -0.067, +0.012,
  +0.018 at a = 16-66 (weighted by the measured shell power; shell 1 at a = 16: +0.183)
  [VERIFIED, B-20261129-085431-cd54fdf]. It is a processor reference built from AthenaK output
  (decision 0010 allows it): step 0 of A10.
- The GR band at a = 16 gives R_rel = -0.003, not the +0.158 of the constant-source transient: the
  code's early TT strain does not follow that model, cause untested (review B3.2) [VERIFIED].
  Step 0 reads the band TT power of both GR members at t = 0 and a <= 4 (review N6).
- Rule: at a <= 32 a departure is claimed only against both references, i.e. |Delta R| larger than
  3e (A5) and larger than |R_rel^{N,wave} - R_rel^N|. At a = 16 that difference is about 0.16
  until R_rel^{N,wave} is computed, so no claim at a = 16 before step 0.
- The Newtonian mode's -21/+36 per cent in the near-field energy after collapse (review P4') is
  all-k, k^2-weighted, 64^3, L = 4; in the band of the G3 box the pair holds the similarity to
  0.012 (above). That P4' finding is not carried into G3.
- The 0.028 Newtonian member's analysis the review could not do (`analyze.py --gw newton_s028`):
  started as B-20261129-084952-09bf2f4 (one core); its output is the energy measure of the box,
  not the band strain, and is not needed for A3 (the band is read above).

**A4 (S1, Weyl admission; ACCEPTED).** A Weyl statistic is admitted for a comparison only if its
256^3/128^3 mesh change, at the sampling of that comparison, is at most a third of the difference
it is compared with. The bulk median (mesh change 3.5 per cent in power at a = 132, 1 ppc, against
a shift difference of 6.7 per cent, 8 ppc) fails this (0.52); the statement of section 11 becomes:
"the bulk curvature of the two shift gauges differs by 3.4 per cent in amplitude at a = 132 at
eight per cell, with a mesh change of 1.7 per cent at one per cell: not resolved by the rule,
indicative". It is not used for the band strain. The inference of population JOURNAL
2026-11-28 10:58 ("the band strain's 36 per cent gauge dependence is almost all coordinate") is
withdrawn.

**A5 (S2, significance; ACCEPTED).** Significant = |Delta R| > 3e and > 3 times each measured
gauge difference of R_rel (slicing, L4; shift, A2), with
e = sqrt(e_N^2 + e_M(0.014)^2 + e_M(0.028)^2 + e_seed^2). The 0.028 mesh error is measured (M8b, or
R_rel at 64^3 against 128^3 at both amplitudes at one per cell, 0.1 card-h); without it no claim
at a >= 49. L4's criterion becomes "the slicing difference of R_rel is below |Delta R|/3".

**A6 (S3, constraints; ACCEPTED).** Each member's largest Mr over the epochs its science uses
(a <= 132 for 0.014; a <= 66 for 0.028) is quoted. A late number is usable if its change between 1
and 8 per cell at that epoch is below a third of its quoted error (h_B: 1e-5, RE1). Halo counts,
masses and the Weyl statistics are read per epoch before they are quoted. If Mr > 0.10 at eight per
cell anywhere in a member's window, a 27-per-cell member of that amplitude is run first. Measured
for L0 (64^3, 8 ppc, volume lapse): Mr = 0.108 at a = 132 (B-20261129-085851-76a4214); at 128^3,
8 ppc, conformal lapse: 0.057 (B-20261128-183000-6803658).

**A7 (S4, criteria that could not fail).** G3-1 for 0.028: S-a (1 ppc, driver from t = 0) against
A2 (8 ppc). G3-2: "if refuted, the mesh error is quoted as the difference and no order is
claimed". G3-3: replaced for R_rel by G3-4b (the shift leg, A2); R_s stays quoted. G3-5: A6.
G3-6: A3 and A5. G3-8 gets a number: the band strain of 0.014 against the particles' near-field
estimate in the driver gauge within 15 per cent at 6 <= a <= 20 (zero shift: 9-13 per cent,
DESIGN.md section 11); refuted above 25 per cent.

**A8 (S5, first source; ACCEPTED).** F2 is judged as mesh and particles together unless a 128^3
member at eight per cell or a 256^3 member on the 128^3 particle lattice separates them. F256 runs
independently of the population's outcome (it is the track sheet's own G3 criterion), after
step 1 below.

**A9 (N1-N6).** N1: the table of item 9 sums to 24.2-37.5 card-h without step 8 and 32.2-53.9 with
it (printed 24-36 and 32-52); with step 1 below (0.6-0.9) 24.8-38.4 and 32.8-54.8, within 60.
N2: step 0's "L0 at 32^3" was amended to 64^3 at eight per cell in item 7; L0 has run and HOLDS
(exit 0, t = 21.916, no guard stop; B-20261128-185816-4861ad2, read in B-20261129-085851-76a4214).
L0b (i) holds (<alpha>/a = 1.0005 at t = 8); L0b (ii) refuted, indicative only (alpha_min/a at
t = 21 is 0.874 with the volume lapse against 0.850 in the zero-shift q0070). N3: the "3.84-4.76"
of item 2 is the full-box rms with the 0.028 member in the driver from t = 8, not zero shift; the
band values are those of A1. N4: see the bracket at the science prediction. N5: the GR initial data
of the two amplitudes are separate nonlinear constraint solves, not scaled copies; that difference
is part of what R_rel measures, and R_rel^N (same particles) does not contain it. N6: step 0.

**A10 (order and first step; replaces item 9's order, its costs kept).**
- Step 0 (processors, now): RE-R reader test; band TT power of the GR members at t = 0 and a <= 4
  (N6); R_rel^{N,wave} (A3); the 0.028 initial data at 128^3, eight per cell, for A2.
- Step 1 (cards, one per cell, priority 2, four entries, about 0.8-1.2 card-h): S-a, S-b, S-c
  (A2) and L1' = L1 at one per cell (0.014, volume lapse, partner gd1; the band legs L2 and L3 of
  item 7). It decides whether any departure can be claimed after a ~ 40 (A2), and whether the band
  depends on the slicing before a = 49 (L2). L2 and L3 of item 7 are read on L1' against gd1 in the
  named estimator (A1); L1's survival criterion stays with the eight-per-cell member of step 2.
- Step 2: A2 (0.028, 8 ppc) and L1 (8 ppc), then L4 (0.028, volume lapse, 1 ppc), seed 2.
- Step 3: M8. F256 at any point after step 1 (A8). A3 and M8b last.
- If step 1 refutes A2's first part, L4, seed 2 at 0.028, A3 and M8b lose their purpose for the
  science question (10-19 card-h saved), and G3 reports the 0.014 band strain with its legs.

**A11 (outcomes of step 0, 2026-12-01, lead of batch 46; no criterion is loosened; predictions and
outcomes in `../g3/step01/JOURNAL.md`).**
- RE-R (A1) passed: R_rel of a synthetic similar pair through the step-1 reader is 2e-15 (RE-R2:
  0.1 to 3e-15) [VERIFIED, B-20261201-124722-8226f3c]; the 7e-12 of the first run was float64
  cancellation in my synthetic 1 + h (B-20261201-124332-b13d2bc).
- N6: the raw band power is exactly zero at t = 0 in both GR members, and P(0.028)/P(0.014) at equal
  a is 19.5 to 16.4 over a = 1.27-3.53 (second order; no first-order leak of the scalar sector)
  [VERIFIED, B-20261201-124340-b919c7c].
- R^{N,wave} of A3, per mode (not per shell): -0.208, +0.013, -0.002, -0.035, -0.004, +0.164, +0.050
  at a = 4, 8, 16, 25, 32, 49, 66; R^{N,qs} from the same script reproduces K5b within 0.002
  [VERIFIED, B-20261201-124716-b4fcace]. The constant-source estimate of A3 (+0.158 at a = 16) is
  WITHDRAWN: it put all of shell n at |k| = n k_f [JUDGEMENT on the cause]. The GR zero-shift pair
  gives R_rel = -0.199, +0.023, +0.004 at a = 4, 8, 16, following R^{N,wave} within 0.011 [VERIFIED,
  B-20261201-130237-fcf6527, figure in its rerun].
- Amended rule of A3 (effective now): Delta R is taken against R^{N,wave}. The two references differ
  by 0.008 at a = 16 (not 0.16), so A3's embargo on a = 16 is lifted; at a = 49 the GR value of
  batch 45 (+0.179, members mixed in the shift) is matched by R^{N,wave} = +0.164: the excess there
  is a propagation effect present with Newtonian sources, not a relativistic correction. The
  science prediction of item 10 ("the first significant departure, if any, at a = 49-66") is
  therefore expected to fail [JUDGEMENT]; it is judged on step 1 and A2 as written.
- R_rel in the raw band is read only between members in the same shift gauge: batch 45's a = 25
  value (+0.026: 0.028 at zero shift against 0.014 in the driver) is not used; the zero-shift pair
  gives -0.074 there, and the driver pair (S-a against gd1) comes from step 1.

## 14. Amendment of 2026-12-01 (lead of batch 49), after the independent check of section 13

Check: `../g3/scope_check2/CHECK.md` (a reader who wrote none of section 13; runs
B-20261201-141229-a17e8db, -141359-c3ea71b, -142636-0c4d0c6); ruling `coord/DECISIONS/0061` item 8:
step 2 is queued once the check's R1-R4 are in this scope. They are A12 below; R5 is answered in
A12 as a duty before the step-2 numbers are read. Nothing is loosened.

**A12 (R1-R4 of the check; written before any step-2 entry).**

*What the track's result at G3 will be, in plain words.* The G3 result of Track B is the
agreement of the relativistic band strain of the box (Gamma-driver gauge: shift_Gamma 0.75,
eta 1, advected; 128^3, L = 8) with the Newtonian wave reference of the same particles (their
Newtonian source propagated by the linear tensor equation of the matter era, A11), stated as
Delta R(a) = R_rel^GR(a) - R^{N,wave}(a) at a = 16-66 and as h_GR/h_wave per member, each with its
error e(a) as defined below. **No relativistic departure is claimed from these runs, whatever they
show.** The step-1 residual is already below every threshold A5 allows (CHECK.md section 4), and
step 2 can only add terms to the threshold; so the statement the runs support is a bound,
"in the Gamma-driver family at 128^3 the band of the pair follows the Newtonian-propagated band
of the same particles to |Delta R| < X(a)", with X(a) given by the measured terms. The track does
NOT write that the band strain or R_rel is gauge invariant, that the driver's 5-10 per cent
absolute excess over h_wave near the late stage is relativistic, or that the zero-shift excess is
radiation (CHECK.md section 5) [JUDGEMENT, agreed with the check]. The question of item 1 ("when
do relativistic corrections become significant") is answered "not in this box to a = 66, at X",
and the bound means something only beside an expected size of the leading relativistic
correction (R5, below).

*R1: the reference's own error enters e.* A5's error becomes
e = sqrt(e_N^2 + e_M(0.014)^2 + e_M(0.028)^2 + e_seed^2 + e_ref^2), with e_ref the error of
R^{N,wave} itself:
- propagation scheme <= 5e-4 (W-a), interpolation and cadence <= 1e-4 (W-b);
- analysis mesh: R^{N,wave}(ng 128) - R^{N,wave}(ng 64) = +0.0001, -0.0005, -0.0003, -0.0064,
  -0.0081, +0.0068, -0.0218 at a = 4, 8, 16, 25, 32, 49, 66 [VERIFIED, B-20261201-141229-a17e8db,
  `own_wave.json` key `W-c ng128 - ng64`, read by me]. At a = 66 this is half the step-1 residual;
- Newtonian particle mesh (the same particles on a 64^3 Fourier mesh, processors): not yet run;
  it enters e_ref when run [TO VERIFY: that `run_newton.sh`/`pop_newton128.athinput` accept a
  64^3 mesh with the 128^3 particle file; a deck change only].
Rule: **Delta R is quoted on the analysis mesh ng = 128** (the mesh of the GR members, whose band
is read on their full 128^3 dumps), with the ng = 64 value beside it; the ng 128/64 difference is
the analysis-mesh term of e_ref. Step 1 then reads, eta 1, 1 ppc, raw exact band:
Delta R = +0.009, +0.009, +0.004, -0.017, -0.026, +0.009, -0.024 at a = 4, 8, 16, 25, 32, 49, 66
(ng 64: +0.009, +0.008, +0.004, -0.024, -0.034, +0.015, -0.045) [VERIFIED, arithmetic on the two
keys of the same file].

*R2: the seed term is measured on Delta R, not on R_rel.* The realisation scatter of this
few-mode band is common to R_rel^GR and R^{N,wave} (half-mode jackknife of R^{N,wave}: std 0.011 to
0.068, W-f), so e_seed = |Delta R(seed 2) - Delta R(seed 1)|/sqrt 2 per epoch, which needs both a
GR seed-2 pair and a **Newtonian seed-2 pair** at 128^3, L = 8, 1 ppc, on processors, with the deck
and build of the seed-1 pair (B-20261124-172958-fc4a2cf, -73b0662: `pop_newton128.athinput`,
`.work/build_cpu_v06`, about 12.6 h on one core each), its particles the `particles_newton.nrp`
of the seed-2 GR initial data. The GR seed-2 members alone are not used for e_seed. Seed 2 runs at
one particle per cell, not eight (item 9): its partners are the step-1 pair S-a/gd1 at 1 ppc, and
the band moved by 1e-5 between 1 and 8 ppc (G3-1 at 0.014, RE1) [JUDGEMENT: a fifth of the card
cost for the same information; if A2 shows G3-1 to fail at 0.028, seed 2 at 0.028 is rerun at 8 ppc].

*R3: the 64^3/128^3 pair at both amplitudes is in step 2.* e_M(0.028) and the mesh change of
R_rel are measured directly: R_rel at 64^3 (both members) against R_rel at 128^3 (S-a/gd1), all in
the driver (eta 1, conformal-time lapse), release core-v0.9 card build. The 64^3 members carry
eight particles per cell (2 097 152 particles, the number of the 128^3/1 ppc partners): 0.014 from
the data B-20261126-222552-2e44186 (L0's data), 0.028 from new data (processors, this session).
e_M(0.028) is then the 64/128 change of R_rel (not the quadrature sum of two band changes, which
assumed uncorrelated errors). Whether the two particle sets coincide is not claimed (the Newtonian
particle files of 64^3/8 ppc and 128^3/1 ppc differ from byte 17; ordering or positions, not
checked) [TO VERIFY]; the band is insensitive to sampling at the 1e-5 level (RE1).

*R4: the outcomes of step 1 (cards, 1 ppc, 128^3, 0.798 card-h; `../g3/step01/JOURNAL.md`
05:42-06:04; second reading in CHECK.md).*
- Survival (A2) HOLDS: S-a and S-c reach a = 143 without a guard stop; S-b and L1' reach
  t = 21.916 (B-20261201-123634-1957b7e, -123636-e64750e, -123637-2834ac3, -123638-e75338d).
- A2 first part HOLDS (|R_rel(eta 2) - R_rel(eta 1)| <= 0.0010 at a = 16-32, bound 0.05); A2 second
  part FAILED (0.0008, 0.0017 at a = 49, 66, predicted >= 0.06): the damping does not move R_rel at
  any epoch (B-20261201-134455-b3b4cef; check: within 0.0009). The eta leg does not probe the
  shift's presence (R_s); after a = 25 nothing measures the shift's share of R_rel directly, so no
  bound after a ~ 30 carries a shift term (CHECK.md B2).
- L2 FAILED, NOT REFUTED (R_l = 0.979 at a = 16, 0.968 at 25, outside 0.98-1.02, inside 5 per cent);
  L3 HOLDS (|R_l - 1| = 0.0003 at a = 100, 132). R_l (corrected exact band, 0.014) = 0.979, 0.968,
  0.982, 0.999, 0.998, 1.000, 1.000 at a = 16, 25, 32, 49, 64, 100, 132 (B-20261201-135554-ff56904;
  check within 0.0005).
- Delta R against R^{N,wave}: as in R1 above. h_GR/h_wave (driver, raw band, 1 ppc) = 1.015, 1.014,
  1.013, 1.005, 1.015, 1.054, 1.086, 1.043 at a = 4-132 (0.014) and 1.027, 1.022, 1.009, 0.992,
  1.018, 1.105, 0.998 at a = 4-66 (0.028) [VERIFIED by the check, B-20261201-142636-0c4d0c6].
- The science prediction of item 10: its first part (|R_rel| < 0.10 at the read epochs a = 16-32)
  holds at 1 ppc (R_rel(eta 1) = +0.002, -0.059, -0.038); its second part ("first significant
  departure at a = 49-66") is judged after step 2 and is expected to fail (A11).
- Pointers: G3-6 (section 10) and the derived statistic (section 2) now name A11 and A12.

*R5 (a duty, not a criterion): before the step-2 numbers are read, the lead writes into this
section the expected size of the leading relativistic correction to the band at a = 16-66, with
a locator (paper source line or kb locator). Not done in this session.*

*Step 2 as queued (replaces A10's step-2 line; costs measured on step 1 and q0107):*

| Entry | Run | Partner | Reads | Card-h | Disk |
|---|---|---|---|---|---|
| L1 | 0.014, 128^3, 8 ppc, volume lapse, driver eta 1 (data B-20261124-135029-3fe13f6) | q0107 (B-20261128-034731-640f4f4) | item 7 L1 survival; R_l at 8 ppc | 0.8-1.0 | ~85 GB |
| L4 | 0.028, 128^3, 1 ppc, volume lapse, driver eta 1 (data B-20261123-014850-7b7d986) | S-a; with L1' at 2a | slicing difference of R_rel (A5) | 0.2-0.3 | ~45 GB |
| M64a | 0.014, 64^3, 8 ppc, driver eta 1, conformal lapse (data B-20261126-222552-2e44186) | gd1 | R3 | 0.05-0.15 | ~11 GB |
| M64b | 0.028, 64^3, 8 ppc, as M64a (data: processors, this session) | S-a | R3 | 0.05-0.15 | ~11 GB |
| A2 | 0.028, 128^3, 8 ppc, driver eta 1 (data B-20261201-124121-61d2b30, running) | S-a (G3-1), q0107 at 2a | G3-1 at 0.028; R_rel at 8 ppc | 0.8-1.2 | ~85 GB |
| S2a, S2b | seed 2, 0.014 and 0.028, 128^3, 1 ppc, driver eta 1 (data: processors, this session) | gd1, S-a; Newtonian seed-2 pair | e_seed (R2) | 0.4-0.6 | ~90 GB |
| processors | Newtonian seed-2 pair (R2); Newtonian 64^3 leg (R1) | seed-1 Newtonian pair | e_seed, e_ref | 0 | ~100 GB |

Total 2.3-3.4 card-h, about 0.43 TB on /data. At most four step-2 entries wait at a time
(batch 49), priority 2, build `.work/build_gpu_v09` (the build of step 1 and of M8; uniform meshes
keep the bytes of core-v0.8 to core-v0.10). Predictions are written in `../g3/step2/JOURNAL.md`
before each entry.

**A13 (R5, the expected size of the leading relativistic correction; written 2026-12-02 01:39 PST by
the lead of batch 60, before any step-2 card member is read).** Sources: the knowledge base's
answer (kb outbox 2026-12-02T05:53Z, `g3-r5-matter-era-tensor-correction`, its run
kb-20261202-055029-7484dd1) and the paper line it cites, read by me at the line.

1. *The term and its size* [VERIFIED at the lines]. In a matter era the second-order source
   function of the scalar-induced tensor is constant, f_MD = 6/5 (Kohri and Terada,
   arXiv:1804.08577v2, `2ndOrderGW_rev.tex` L406), and the induced amplitude carries
   I_MD(x) = 6(x^3 + 3x cos x - 3 sin x)/(5x^3) (L411), which tends to the quasi-static (Newtonian-
   gauge) value 6/5 for x = k eta -> infinity. The relative horizon-scale correction is
   delta(x) = 3(x cos x - sin x)/x^3 = -3 j1(x)/x, envelope 3/x^2 [the identity is arithmetic, mine].
   On this box (L = 8 initial Hubble radii, a = (1 + t/2)^2, eta = t + 2 = 2 sqrt(a) in units of
   the initial Hubble time, k = n k_f, so x = (pi/2) n sqrt(a)) the envelope of shell n = 1 is
   0.076, 0.049, 0.038, 0.025, 0.018 at a = 16, 25, 32, 49, 66; of n = 2 a quarter of that, of n = 8
   below 1.2e-3 [arithmetic; the kb's table gives 7.6e-2 and 1.8e-2 for n = 1 at a = 16 and 66,
   1.9e-2 and 4.6e-3 for n = 2, 1.2e-3 and 2.9e-4 for n = 8]. Shell 1 carries 53-79 per cent of the
   band power of the 0.028 member at a = 4-8 (B-20261201-141229-a17e8db, `shell1_power_fraction_028`),
   so the band's term is close to shell 1's.
2. *Where this term sits in the comparison* [VERIFIED for the operator; JUDGEMENT for the reading].
   The Newtonian wave reference propagates the Newtonian source by
   h'' + (4/tau) h' + k^2 h = k^2 h_qs (A11; `g3/step01/scripts/newton_wave.py`, and the check's
   exact Green's function `g3/scope_check2/scripts/own_wave.py`), whose solution for a constant
   source from rest at tau -> 0 is exactly h_qs (1 + delta(x)). So delta(x) is NOT a departure the
   comparison Delta R = R_rel^GR - R^{N,wave} can show: it is inside R^{N,wave} by construction. Its
   effect on the statistic is R^{N,wave} - R^{N,qs} (the reference with and without the
   propagation), which for seed 1 on ng 64 is -0.206, +0.017, +0.008, -0.034, -0.009, +0.154,
   +0.041 at a = 4, 8, 16, 25, 32, 49, 66 (B-20261201-124716-b4fcace, keys R_wave and R_qs;
   arithmetic mine). It is larger than the constant-source envelope of item 1 at a = 49 because the
   source is not constant there (the band power of the 0.028 member falls by a factor 5.0 between
   a = 32 and 66, amplitude 2.2, P28 in B-20261201-135554-ff56904) [JUDGEMENT].
3. *What remains for Delta R* [JUDGEMENT, from the kb's item 3]. Beyond item 1, the TT part of the
   metric on a slice depends on the slicing at second order (arXiv:1912.00785v3 `gw_TT.tex`
   L266-271; arXiv:2111.09163v2 `prd_v1.tex` L74-76, L187, L516-540, as read by the kb): the
   Gamma-driver slices of the box and the Newtonian-gauge reference may differ by terms quadratic
   in the scalars, of the order of the second-order scalar products themselves. No paper in the
   corpus gives their size for this set-up, and no N-body-versus-GR comparison of the tensor sector
   was found (kb item 4). The track therefore has NO prediction for a nonzero Delta R; the lapse
   leg (L4) and the shift leg (A2, eta) are the only measured slicing terms.
4. *What the bound will mean.* A measured |Delta R| < X(a) says that the full-GR band follows the
   Newtonian-propagated band, horizon-scale propagation included, to X(a); it is informative about
   the propagation term because that term moves R by 0.03-0.21 (item 2), and step 1 already gives
   |R_rel^GR - R^{N,qs}| up to 0.197 (a = 4) and 0.169 (a = 49) against |Delta R| <= 0.045 (ng 64)
   [arithmetic on B-20261201-135554-ff56904 and B-20261201-124716-b4fcace]. It says nothing about the
   size of the slicing-dependent second-order terms of item 3 beyond "smaller than X(a) in this
   gauge family". This is the reading the G3 text will use; nothing is loosened.
