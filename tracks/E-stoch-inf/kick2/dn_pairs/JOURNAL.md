# JOURNAL of kick2/dn_pairs (helper of Track E, batch 59, 2026-12-02)

Decision 0069 item 2(c) (paired set, option on and off at the same random numbers), decision 0071 item 3 (processor
scouting, after the check). Everything here is SCOUTING. 0 card-hours.

## Entry 0 (2026-12-02 04:42 PST): what I read, and the blocking line

- `kick2/check/CHECK.md` line 108: "Blocking for a paired set with the option on and off: none." Conditions (lines
  110-113): one rank, one pack, uniform periodic mesh, nfields = 1, noise_level 0 or 1, cell numbers with factors 2,
  3, 5, 7; the card build has run in no test. The G3 deck meets them (level 0, one MeshBlock). So I run.
- Executable: `scratch/core/exe/core_kick-order2b/athena_cpu` (sha256 7fca989e..., equal to its SHA256SUMS), the
  round-2 build that READY says to prefer. One executable for both members of a pair (option absent = bytes of
  core-v0.12, READY section "READ FIRST").
- G3 numbers I predict against (locators): skew(zeta) 0.019713, sigma_lin 0.49399, var 0.24439, R_skew 0.000892
  (E-20261201-134431-f4001b0, `pairs/pairs.json`); skew_map 0.02059, a_map = a_zeta + a_R = 6.948e-3, a_zeta =
  6.647e-3, a_R = 3.01e-4, the state's share 0.043 of skew_map, reach of (T) on the state 0.0026 at 3 s.e.
  (`stage/G3/GATE_REVIEW.md` lines 147-151, 218-224); (V) +0.00303 +- 0.00060 (`pairs.json` V).
- 32^3 band |n| <= 8 (nmax2 = 64), the same deck: a_zeta 0.006763, a_R 0.000184, sigma of zeta 0.01684 at s = 1/4
  (so about 0.0674 at s = 1), intrinsic skewness of zeta at s = 1: 0.00270, of the state 7.35e-5, v at N_f 2.83e-7,
  sigma of d phi 4.77e-9 at s = 1/4 (E-20261125-161456-8d3f43c, `zeta_tests.json`, keys pairs.q, bg_Nf).
- Cost: 64^3 members to t = 1.0 took 880-950 s each (two at a time; E-20261202-094829-c91e484 status.txt), so a
  64^3 member to tlim = 10.44 costs about 2.6 h of one core and a 64^3 seed (4 members) does not fit the package.
  32^3 members of the same deck to tlim took about 600 s on core-v0.7 (E-20261125-153148-cfad424, zp4 07:31 to
  07:41). 48^3 has no mode file at its band (nmax2 = 144) and costs about 5 times a 32^3 member. Choice: 32^3,
  band |n| <= 8 = N/4 (the G3 ratio), the G3 amplitude s = +-1, seeds 20262000-20262007 (the first eight G3 seeds;
  the counter-based streams give the modes |n| <= 8 the same random numbers as in the 128^3 G3 members).

## Entry 1 (2026-12-02, before any run): design and predictions

Set P32 (`inputs/pairs32.list`, `inputs/gen_list.py`): 8 seeds x 2 signs x {option on, option absent} = 32
members, 32^3, one MeshBlock, dumps at t = 0, tlim/4, ..., tlim (N* + 0, 2.6, 5.2, 7.8, 10), constraint fields
off as in G3, no restart files. Disk: 5 dumps x 4.46 MB + records, about 23 MB a member, 0.75 GB in all.
Reader (`scripts/dn_read.py`, to be written while the runs go): per member and dump, R^NR (g3/read_seed.r_nr),
zeta = -1/2 ln(chi/<chi>) + DN(phi, v) with the G3 table map (g3/zeta_table.table_map of zeta/zeta_reader.map_rk4,
phi_e of E-20261125-161456-8d3f43c), checked against the full map on every cell (32768 cells: affordable); per
seed the pair means (both signs) of variance, skewness, excess kurtosis, F_pm(2), F_pm(3) at the own sd; the odd
and even parts O = (X+ - X-)/2, E = (X+ + X-)/2 and the local coefficient a = slope of E - <E> on O^2 - <O^2>
(as zeta_reader Z2 and pairs_g3) for zeta and R; then the paired differences on minus off, mean and s.e. over the
8 seeds.

Physics behind the predictions [JUDGEMENT]. At N_f the code's fields are nearly linear (sd of d phi 2e-8 at s = 1,
32^3); zeta is large only through the map's 1/v (v = 2.8e-7). The option changes only second-order scalar parts
(K, and through K Pi, phi, chi), in every stage while modes are kicked (N* to about N* + 2.1 for |n| <= 8, i.e.
while Pi_b, and so eps = 4 pi v^2, is still large). It leaves the first-order (odd) fields unchanged (core 1e-10,
CHECK row 13). In the zeta formula the state's second-order part enters with opposite signs in R and in zeta
(GATE_REVIEW R2: skew(zeta) = skew_map - skew(state) to 8e-6), so I expect the change of zeta's non-Gaussianity to
be minus the change of the state's.

Predictions (each with what refutes it):

- D1 (identity of the first order). For every seed and sign, odd parts of phi, chi and zeta with the option equal
  those without to < 1e-8 of their rms at N_f; the box sd of zeta of a pair (both signs pooled) differs by < 1e-6
  relative. Refuted above 1e-6 of the rms (then the option changes first order and the pair is not a paired
  comparison of second order).
- D2 (the state moves at order "a fraction of itself"). Delta a_R = a_R(on) - a_R(off) at N_f is between 5 and 50
  per cent of a_R(off) (a_R(off) about 1.8e-4 at 32^3: |Delta a_R| between 1e-5 and 1e-4); central guess 20 per
  cent, sign not predicted. Basis: CHECK row 16 (second-order phi changes by 4 to 46 per cent at t <= 1.2) and that
  the state is phi's second order seen through 1/v. Refuted if |Delta a_R| < 1 per cent of a_R (the completion is
  washed out by N_f) or > 100 per cent (the completion dominates the state's non-Gaussianity).
- D3 (zeta follows the state). Delta a_zeta = - Delta a_R within 10 per cent of Delta a_R, so Delta(a_zeta + a_R),
  the map's part, is zero to that precision; Delta skew(zeta) = 6 sigma_lin Delta a_zeta, between 4e-6 and 4e-5 in
  magnitude at 32^3 (0.15 to 1.5 per cent of skew(zeta) 0.0027). Refuted if |Delta(a_zeta + a_R)| > 0.3 |Delta a_R|
  (then the option reaches zeta other than through the state's second-order field, e.g. through v or the local
  expansion in a way R^NR does not see).
- D4 (variance does not move). The pair-mean variance of zeta changes by |Delta var / var| < 1e-5 (fourth order,
  (a sigma)^2 Delta a / a, about 1e-7, plus third-order terms, which the code's tiny fields make negligible).
  Hence the +0.30 per cent excess of (V) does not move with the option. Refuted if |Delta var/var| > 1e-4 at more
  than 3 paired s.e.
- D5 (kurtosis and tails). Delta excess kurtosis < 1e-5 in magnitude; tail fractions at nu = 2 and 3 change by at
  most one or two cells per box (32768 cells), i.e. mostly exactly zero: at 32^3 the tails cannot resolve the
  option, only the moments and a can. Refuted if any box's F_pm(3) count changes by more than 3 cells.
- D6 (paired errors are small). The scatter over seeds of Delta a_R is below 20 per cent of |Delta a_R| (the
  random numbers are the same; what scatters is the realisation of the first-order field the correction multiplies),
  so the mean over 8 seeds has an s.e. below 7 per cent of itself. Refuted if the s.e. exceeds 30 per cent of the
  mean (then many more pairs are needed, at 32^3 and at 128^3).
- D7 (time). Delta a_R / a_R is set by N* + 2.6 (the second dump, just after the last kick at N* + 2.1 for |n| <=
  8) and changes by less than a factor 2 from there to N_f. Refuted if it changes sign or by more than a factor 3
  between N* + 2.6 and N_f.
- D8 (sizing). If D2-D6 hold, translate to 128^3 by: a_R(off) 3.0e-4 at band 32 (G3), the same fractional change
  (assumption, to be tested by the 128^3 set itself), Delta skew(zeta) = -6 sigma_lin Delta a_R with sigma_lin =
  0.494; and a per-pair scatter of Delta a that falls with the number of independent modes (32^3 to 128^3: 64 times
  more modes, scatter 8 times smaller). Expect that 2 to 4 seeds at 128^3 (8 to 16 members, about 0.07 card-hours
  each with the option, so 0.6 to 1.2 card-hours) measure Delta skew to a tenth of itself, and that Delta skew at
  128^3 is 1e-4 to 3e-4 (0.5 to 1.5 per cent of skew(zeta), 4 to 12 per cent of the G3 reach 0.0026).

Decision 0069 applies to every number here: any statistic of the curvature perturbation beyond first order depends
on the second-order completion of the kicks; these runs measure that dependence for two members of the family
(first-order kick, core's consistent member), a lower bound on the systematic (CHECK.md part 5).

## Entry 2 (2026-12-02 05:15 PST): run P32 under way; smoke test of the reader on seed 0 (not the result)

Run E-20261202-124925-ab2a243 (P32) started 04:49 PST, six members at a time. Members take 593-600 s with the option
and 552-553 s without (+7.5 per cent, as core's 6-8 per cent). Each member also writes two restart files (t = 0 and
tlim, 12.3 MB each: output1/dt = 100 does not stop the first and last; G3's lists did the same), so about 46 MB a
member and 1.5 GB for the 32 members (on /data, under scratch/E-stoch-inf/E-20261202-124925-ab2a243).

Smoke test of `scripts/dn_read.py` on seed 0 (the first four members), output in scratch/E-stoch-inf/tmp/
dn_pairs_smoke (not registered: a test of the script; the numbers of record come from the registered analysis of
all seeds). What it showed, and what I changed before the registered run:
- The G3 table map is not valid at N* + 2.5 (second dump): max |table - full map| = 7.9e2 there (cells are not in a
  thin band about a line in (phi, v) while the modes are still being kicked); at N*, N* + 5, + 7.5, + 10 it is
  1.4e-8, 1.4e-8, 7.4e-9, 5.1e-9 (the G3 bar is 1e-8; at N_f it holds). Change: the table is used at N_f only (the G3
  reading time, as G3 did), the full map (map_rk4, 4000 steps, every cell) at the other dumps and also at N_f as a
  check (Delta a_zeta and Delta skew from both are recorded).
- I saw seed 0's numbers at N_f before the other seeds were read (so nothing below is a blind prediction): Delta a_zeta
  = +8.8e-7 (1.3e-4 of a_zeta = 6.758e-3), Delta a_R = -8.8e-7 (-0.47 per cent of a_R = 1.88e-4), Delta(a_zeta + a_R)
  = 3e-10, Delta skew(zeta) = +3.5e-7, Delta var/var = 5e-10, odd parts identical to 1.1e-8 (R, phi) and 1.8e-8 (zeta)
  of their rms, no tail count changed. The even part of chi changes by 29 per cent rms, of phi by 0.48 per cent.
  If the other seeds agree, D2 is refuted on its lower clause (the state moves by less than 1 per cent of itself),
  D3 holds by a wide margin, D4, D5 hold, and D7 fails as worded for a_R (a_R itself changes sign between N* + 5 and
  N* + 7.5) while Delta a_zeta is constant from N* + 5 on.

## Entry 3 (2026-12-02 06:05 PST): outcomes of P32 (8 seeds), judged against entry 1

Runs: P32 E-20261202-124925-ab2a243 (32 members, all exit 0, 3382 s on 6 cores, 1.51 GB); analysis
E-20261202-134629-b109c3c (`dn_pairs.json`, `sizing.json`, copied to `results/`); figure redrawn without the zeta
reading at N* + 2.5, E-20261202-135914-acbcc70 (`fig/fig_dn_pairs.png`, looked at: panel (a) |Delta a| against the
reading time, (b) the paired differences per seed at N_f, (c) the change of zeta's even part against O^2, seed 0);
smoke test of the proposed lean card decks E-20261202-133827-3662f9f. Health of all 32 members: finite, reached
tlim, max <|H - <H>|/[H]> 5.9e-11, max <|M|/[M]> 0.018; the option's log line in every on member and in no off one.
Numbers at N_f = N* + 10 (G3 table map; mean +- s.e. over 8 seeds; sd in brackets):

| quantity | option absent | on - off |
|---|---|---|
| var(zeta) (pair mean) | 4.4130e-3 | relative +6.1e-10 +- 0.7e-10 |
| skew(zeta) | 2.6868e-3 | +3.442e-7 +- 0.061e-7 (1.28e-4 of itself) |
| excess kurtosis(zeta) | -3.4e-3 +- 1.8e-2 | +3.5e-9 +- 0.4e-9 |
| a_zeta | 6.7575e-3 | +8.656e-7 +- 0.075e-7 (sd 0.21e-7), relative +1.281e-4 +- 0.011e-4 |
| a_R (the state) | 1.8906e-4 | -8.656e-7 +- 0.076e-7, relative -0.459 +- 0.010 per cent |
| a_zeta + a_R (the map's part) | 6.9466e-3 | -8e-11 +- 25e-11 |
| state share a_R/(a_zeta + a_R) | 0.027216 | 0.027091 with the option |
| tail counts beyond +-2, +-3 own sd | | no count changed in any of the 32 members |
| odd parts, rms(O_on - O_off)/rms(O_off) | | zeta 1.8e-8, R and phi 1.15e-8, chi 4.7e-9 |
| even parts, rms(E_on - E_off)/rms(E_off) | | zeta 1.9e-4, R and phi 4.9e-3, chi 0.33 |
| part of the change of E that is local (Delta a O^2) | | zeta 0.44, R 0.45 |

Against time (full map; t = N - N*): Delta a_zeta = 8.664e-7 (N* + 5), 8.659e-7 (+ 7.5), 8.660e-7 (+ 10, full map;
8.656e-7 with the table); Delta a_R/a_R = +0.019 per cent at N* + 2.5 (R only), +2.4 per cent (+ 5), -1.2 per cent
(+ 7.5), -0.46 per cent (+ 10) while a_R itself goes -0.848, -3.44e-3, +7.6e-5, +1.89e-4. At N* + 2.5 the delta-N
map is not a reading (full map: var(zeta) 3.7, excess kurtosis 8.5e3: the map is evaluated on cells still being
kicked; the table there misses the full map by 7.9e2): no zeta number at N* + 2.5 is used.

Judgements:
- D1 HOLDS against its refutation bar (1e-6); its stated number (< 1e-8) is missed by a factor 1.15 to 1.8 for R,
  phi and zeta (chi 4.7e-9 meets it). The box sd of zeta changes by 3e-10 (bar 1e-6).
- D2 REFUTED (lower clause): the state's coefficient moves by -0.46 per cent of itself, below the 1 per cent bar and
  a factor 10 to 100 below my 5-50 per cent. The early-time order-one changes (CHECK row 16; even phi 4-46 per cent at
  t <= 1.2) do not survive into the field's second order at N_f: there the even part of phi moves by 0.49 per cent
  rms. Reading [JUDGEMENT, not tested]: core's member puts the Hamiltonian residual into K (the local expansion),
  which reaches phi only through the friction term K Pi while Pi_b is still large, and the later non-linear growth of
  phi's second order (USR) is the same in both members; chi's even part, which the option moves by 33 per cent,
  enters zeta weakly because zeta at N_f is dominated by d phi / v with v = 2.8e-7.
- D3 HOLDS for the relation, by a wide margin: Delta(a_zeta + a_R) = -8e-11 +- 2.5e-10 against |Delta a_R| = 8.7e-7
  (1e-4 of it; bar 0.3), so the option reaches zeta only through the state's second-order field, and Delta skew(zeta)
  = 6 sigma_lin Delta a_zeta (3.45e-7 against 3.44e-7 measured). Its magnitude (4e-6 to 4e-5) is REFUTED with D2:
  3.4e-7, 1.28e-4 of the skewness.
- D4 HOLDS: Delta var/var = 6.1e-10 +- 0.7e-10. The +0.30 per cent excess of (V) does not move with the option
  (2e-7 of it at 32^3).
- D5 HOLDS: Delta excess kurtosis 3.5e-9; no tail count changed.
- D6 HOLDS: the per-seed sd of Delta a_zeta is 2.5 per cent of the mean (s.e. of 8 seeds 0.87 per cent). Pairing
  is what makes this measurable: the seed-to-seed sd of a_zeta itself is 7.3e-6, 8.5 times the effect, so
  independent seeds would need about 2 (7.3e-6 / 8.7e-8)^2 = 1.4e4 seeds per arm for a tenth.
- D7 REFUTED as worded for a_R (Delta a_R / a_R changes sign between N* + 5 and N* + 7.5, because a_R itself does);
  the conserved quantity is Delta a_zeta, constant from N* + 5 to N_f to 0.1 per cent.
- D8 REFUTED as to size: the 128^3 translation gives Delta skew = 2.6e-6 (T2: same Delta a_zeta) to 4.1e-6 (T1: same
  fractional change of a_R, a_R(128) = 3.01e-4), not 1e-4 to 3e-4: 0.013 to 0.021 per cent of the G3 skewness
  0.0197, 0.10 to 0.16 per cent of the G3 reach on the state (0.0026), 0.35 to 0.55 of the G3 standard error of the
  skewness itself (7.4e-6 on 128 pairs). Seeds for a tenth: 3 (the minimum I allow) under both scatter scalings
  (S1: the 32^3 scatter; S2: 1/8 of it); 12 members (on and off on one build) about 0.75 card-hours, or 6 members
  (on only, G3's off members reused) about 0.39 card-hours; 4.4 GB lean (`sizing.json`).

What this does and does not say. [SCOUTING] On 32^3 boxes with the band |n| <= 8, two members of the family of
second-order completions (the first-order kick and core's consistent member, K) give delta-N statistics at N_f that
differ by 1.3e-4 of the skewness, 6e-10 of the variance and 3.5e-9 in the excess kurtosis, entirely through the
state's second-order field. It does not say: (i) that the same holds for the G3 band at 128^3 (the kicks of |n| 9 to
32 happen at N* + 2.2 to 3.5, where Pi_b is smaller; the translation T1/T2 is an assumption, and the 128^3 set of
CARDS.md measures it); (ii) anything about other members: a member that puts the Hamiltonian residual into Pi (CHECK
part 5, member (a)) acts on phi's velocity, the variable zeta is most sensitive to at N_f, and could move the
statistics far more [JUDGEMENT]; the two-member bracket is a lower bound on the systematic (decision 0069 item 2);
(iii) anything beyond the one reading time and end surface of G3. Decision 0069: every statistic of the curvature
perturbation beyond first order quoted from these boxes depends on the second-order completion; here that dependence
is measured for one pair of members and is small.

Prediction for the 128^3 set of CARDS.md (P128, written before any 128^3 member exists): Delta a_zeta between 4e-7
and 2e-6 and positive in every seed; Delta(a_zeta + a_R) below 1e-3 of |Delta a_zeta|; Delta var/var below 1e-8;
sd of Delta a_zeta over 3 seeds below 10 per cent of the mean; Delta skew(zeta) between 1.2e-6 and 6e-6. Refuted if
Delta a_zeta lies outside 2e-7 to 4e-6 or changes sign between seeds (then the band |n| 9 to 32 matters and 32^3
does not size the set), or if the map part exceeds 1e-2 of Delta.
