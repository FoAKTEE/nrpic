# future/round1 journal (Track E): predictions before each run, outcomes after

## entry-1 (2026-12-01 11:00 PST, lead of E, batch 49): predictions of the smoke test and of the four card entries, before any run

Card build of the release: /data/haiyangw/nrpic/.work/build_gpu_v10/src/athena; branch build (scouting):
scratch/core/exe/core_noise-tensor/athena_gpu (sha256 df1e1dae..., the build of q0137). Cost basis: q0137 (job 6006)
115 s SR128T, 138 s USR128T, 129 s USR128S; USF256 0.66 card-hours at nmax2 = 4096 (repro/figs/CARD_COSTS.md).

- S0 smoke (processors, release core-v0.10, `smoke.sh`, 32^3, nmax2 = 64, 2 cycles, 1 core, under 1 GB in scratch):
  both decks and the seed and half-amplitude overrides start and run 2 cycles with rc = 0. Refuted by an unknown or
  refused parameter.
- E-f1-amp128 (release, 4 members, expected 0.14 card-hours, requested 0.4; about 11 GB on /data):
  (a) all four complete with five dumps carrying gt_ij and At_ij;
  (b) SR128S's R^NR shell spectra at the last dump within 1e-3 of q0137's SR128T (same seed; the tensor sector moves
      the scalar by about 1e-6 per T9(b); the card builds are not byte-reproducible);
  (c) F1-a1 (PLAN 6, A-B1): Q = P_TT(s=1)/P_TT(s=1/2) per |n|^2 shell at the last dump. SR: Q in [15, 17] on every
      shell |n|^2 <= 4 and on the axis and diagonal classes up to |n| = 4 (tensor/check (3b): 16.0,
      resolution-independent there); Q falls towards 4 (leak) on at least some (n,n,0)/generic shells above |n| = 16.
      USR: Q in [15, 17] on at least 80 per cent of the shells |n|^2 <= 256 (the scalar power is 1e7 times SR's, so
      the induced part, which scales as its square, should dominate the leak, which scales as its first power)
      [JUDGEMENT: the reviewer's static-symbol estimate failed for evolved runs; this is the guess to be refuted].
  Refuted by: SR Q outside [14, 18] at |n|^2 <= 4; USR with fewer than 50 per cent of those shells in [15, 17].
- E-f3c-seeds128 (release, 4 USR seeds 20261116-19, 11 dumps, expected 0.15 card-hours, requested 0.4; about
  24 GB): all complete; with `plan/f3/momsplit.py` the median r_M on super-Hubble shells (k < 0.1 aH) at the dumps
  nearest N = 4, 5, 6 lies in 0.5-1 for every seed (as at 64^3, run E-20261201-144726-86d8701), and the standard
  error of that median over the four seeds is below 10 per cent of it (F3-c holds). Refuted by a seed outside
  [0.3, 1.2] or the standard error above 10 per cent.
- E-f1-mesh256s (release, USR at 256^3 with the 128^3 member's modes, nmax2 = 1024, s = 1; expected 0.6
  card-hours, requested 1.0; about 18 GB): completes in one job (under an hour); R^NR shell spectra at the last dump
  within 1e-2 of USR128S of E-f1-amp128 for |n| <= 16 (same modes and seed; the scalar's 128/256 mesh error at
  those shells is below 1e-2 in the ladder, repro/figs Fig. 7). Its TT reading waits for its s = 1/2 partner
  (E-f1-mesh256h, queued when one of these entries has left the queue): F1-a3, induced part at 128^3 and 256^3
  within 10 per cent where both are "induced".
- E-f1t-half128 (SCOUTING, branch build, SR128Th and USR128Th, both sectors at noise_mode_scale = 0.5; expected
  0.08 card-hours, requested 0.3; about 6 GB): T8(a) for the injected tensor amplitudes as in q0137 (lattice
  reference within 1e-3 for |n|^2 <= 256: the tensor draws do not depend on the scalar scale); per shell,
  P_TT(T, s=1) - P_TT(T, s=1/2) equals P_TT(S, s=1) - P_TT(S, s=1/2) of E-f1-amp128 within 10 per cent where the
  latter exceeds 1e-2 of P_TT(T, s=1) (the injected and the scalar-sourced parts add in power at this order; their
  cross term averages out over a shell). Refuted by a difference above 30 per cent on those shells. Not a gate
  result (decision 0061 item 1).
- S0 outcome (11:00 PST, run E-20261201-190001-7106d73): HOLDS; sr128_s, usr128_s, the seed and the half-amplitude overrides start on the release processor build and run 2 cycles with rc = 0; no unknown parameter.
- Queued 11:01 PST, priority 2 (shared queue; nine entries of other owners wait ahead, two cards shared FIFO
  with another user): q0146 E-f1t-half128 (branch, scouting, 0.3 card-h requested, ~6 GB), q0147 E-f1-amp128 (release,
  0.4, ~11 GB), q0148 E-f3c-seeds128 (release, 0.4, ~24 GB), q0149 E-f1-mesh256s (release, 1.0, ~18 GB); production
  entries preregistered at this entry. Total requested 2.1 card-hours, about 59 GB on /data. Next (not queued: at most
  four at a time): E-f1-mesh256h (`inputs/f1_mesh256h.list`, 1.0, ~18 GB).

## entry-2 (2026-12-01 14:36 PST, lead of E, batch 52): q0146 ended; what of entry 1 can be judged

- q0146 E-f1t-half128: job 6024 COMPLETED (14:17:48-14:22:02 PST, 4 min 14 s, 0.07 card-hours; SR128Th rc 0 at
  14:19:44, USR128Th rc 0 at 14:22:02), run E-20261201-210218-c5e2b57 closed (55 files, 5.4 GB checksummed). Its
  executable `scratch/core/exe/core_noise-tensor/athena_gpu` has the sha256 of the release's card executable
  `scratch/core/exe/core_nrpic_v11/athena_gpu` (df1e1dae...): ruling requested that it counts as a release run.
- T8(a) of SR128Th (entry 1: "lattice reference within 1e-3 for |n|^2 <= 256"), read with tensor/check/t8card.py,
  run E-20261201-223206-d97fc46 (`t8/fig_t8card.png` looked at): HOLDS, rms 7.09e-6 at every dump after t = 0 (q0137's
  SR128T: 7.1e-6): the tensor draws do not depend on the scalar scale, as predicted.
- Not predicted, read on the way: the reader's ratio r = Delta[h^TT]/Delta[R] has its median over shells with more
  than ten modes at 3.94 times 16 eps1 (q0137 at s = 1: 0.985), i.e. 4.00 x 0.985 as the quartered scalar power
  requires; but the first shells give r_meas/r_ref = 0.39/0.175 = 2.2 instead of 4 (panel b). Cause not named
  [TO VERIFY]: a part of the reader's low-shell Delta[R] that does not scale with the scalar amplitude is the first
  thing to test (read USR128Th and SR128Th's R^NR against q0137's members at the same seed, shell by shell).
- The F1 difference prediction (tensor-on minus scalar-only at s = 1 and 1/2) waits for q0147 (E-f1-amp128).
- q0149 removed from the queue at 14:35 PST (round2 entry 2: four entries waiting at most; it returns with its
  s = 1/2 partner).
- Correction (14:38 PST, same session): the "2.2 instead of 4" above compared SR128Th's first shell with the reference
  r_ref, not with q0137's SR128T at the same seed. Against SR128T the per-shell ratio is 4.0000000 on the first shell
  (0.391675/0.097919) and on the last (0.862128/0.215532) (t8card.json of E-20261201-223206-d97fc46 and
  E-20261201-185141-cfbc687): the quartered scalar power holds shell by shell; the first shell's distance from r_ref
  is its 3-mode sampling, the same in q0137. The open item is withdrawn.

## entry-3 (2026-12-01 14:44 PST, lead of E, batch 52): the F1 pair reader and its analytic test (before q0147 runs)

`scripts/f1pair.py` (PLAN.md section 6 A-B1: Q per shell and direction class, the kind induced/leak/mixed, the solved
P_ind; built on tensor/check/tt_power.py). Prediction for `f1pair.py selftest` (32^3, synthetic TT fields h(s) = s A
+ s^2 B on disjoint shells and a mixed set with B = i c A, c = 0.7): A1 Q = 4 and A2 Q = 16 on the linear and quadratic
shells, A3 Q = (1 + c^2)/(1/4 + c^2/16) = 7.69 on the mixed ones, A4 the solved P_ind equal to c^2 P_A, all within
1e-9; all four direction classes present. Refuted by any deviation above 1e-9.
- Outcome (14:41 PST, run E-20261201-224044-aa9af83, `fig_f1pair_selftest.png` looked at: Q at 4, 16 and 5.31 on
  the three shell sets, every class on its line): HOLDS. A1 and A2 deviation 0.0, A3 8.9e-16, A4 7.8e-16 relative;
  classes axis 4, diagonal 2, face 3, generic 14 shells. One slip of mine in the prediction: the number 7.69 written
  for A3 is wrong arithmetic; the formula (1 + c^2)/(1/4 + c^2/16) gives 5.31 at c = 0.7, which is what the test
  checks. The reader is ready for q0147 (`f1pair.py pair OUT --one SR128S/sr.sf.NNNNN.dump --half SR128Sh/...`).

## entry-4 (2026-12-02 13:05 UTC, lead of E, batch 59): q0147 and q0148 ended; read against entry 1

- q0147 E-f1-amp128: job 6049 COMPLETED (8 min 07 s, 0.14 card-hours), run E-20261202-052337-ff9c6f1 closed (81 files,
  11.4 GB). (a) HOLDS: four members, five dumps each with gxx..gzz and Axx..Azz (the release names the conformal
  metric gxx, not gt_xx: the first read, E-20261202-124725-7b191e7, failed on that name; f1pair.py now reads either).
  (b) NOT READ this session (R^NR shell spectra against q0137's SR128T): open.
  (c) read with f1pair.py and f1pair_fig.py, run E-20261202-124838-841cc95, `fig_f1pair_q0147.png` looked at.
  SR: HOLDS. Q = 15.9999, 15.9994, 16.0008, 15.9940 on the four shells |n|^2 <= 4; axis and body-diagonal shells
  to |n| = 4 all in [15, 17] (6 of 6); every face/generic shell above |n| = 16 has Q in [3, 6] (648 of 648, median
  4.002): the scalar-only TT power is induced (quadratic) below |n| ~ 10 and the stencil's first-order leak above
  |n| ~ 13, with the axis and diagonal classes induced to |n| = 32, where the static leak vanishes.
  USR: FAILED (refuted as written). Only 33 per cent of the class-shells with |n|^2 <= 256 have Q in [15, 17] (31
  per cent with the classes summed; refutation threshold 50 per cent); median 8.5, range 3.9-19.7. The figure shows
  the same shape as SR: Q = 16 to |n| ~ 8, a fall to the leak value 4 on face/generic shells from |n| ~ 12, the
  axis and diagonal classes near 16 with scatter. My judgement that the 1e7 larger scalar power would make the
  induced part dominate the leak at every resolved shell was wrong: the crossover moved by only ~20 per cent in |n|.
  No cause is named (the ratio induced/leak per shell was not measured, only Q); what it means for decision 0065
  item 3(c): the scalar-induced TT power of a 128^3 USR run is separable from the leak only on |n| <~ 8 and on the
  axis and diagonal classes; the 256^3 member (E-f1-mesh256s/h) is the test of whether the crossover moves with
  the mesh as a leak should.
- q0148 E-f3c-seeds128: job 6065 COMPLETED (8 min 51 s, 0.15 card-hours), run E-20261202-081408-4d2e534 closed (129
  files, 20.2 GB); read with f3c_seeds.py, run E-20261202-124940-fe973d0, `fig_f3c_seeds.png` looked at.
  Median r_M over injected shells with k < 0.1 aH, four seeds: N = 4.05: 0.76940-0.76956; N = 5.04:
  0.88317-0.88322; N = 6.03: 1.8267-1.8306. Standard error of the seed mean 4e-5, 1.4e-5 and about 1e-3 of the mean.
  F3-c as written FAILED: at N = 6 every seed is above 1.2 (refutation bound) although N = 4 and 5 lie in
  [0.5, 1]. The standard-error clause holds trivially and was not a discriminating clause: r_M per shell is a ratio
  of two linear responses of the same modes (the linear identity F3-P1), so it does not depend on the seed at this
  order; the seed scatter measures nothing but the second-order part. Panel (a) shows the cause of the N = 6
  median: a branch of shells at 0.03 < k/aH < 0.1 with r_M of 1-2.3, rising with k, which the 64^3 one-seed reading
  did not hold (its super-Hubble set at N = 6 had fewer shells). Not a cause named; the reading for F3 is that the
  momentum split on super-Hubble shells of a USR run at 128^3 is of order one (0.77-1.83) and seed independent to
  1e-3. Decision 0069 does not apply here (first-order quantity).
- Card-hours of the two entries together: 0.29 (requested 0.8).

## entry-5 (2026-12-02 13:40 UTC, lead of E, batch 59): prediction for the F1-a3 pair at 256^3 (before entry)

E-f1-mesh256s and E-f1-mesh256h (lists f1_mesh256s/h.list, deck usr256_s.athinput with dump_vars, release core-v0.12
card build, nmax2 = 1024, the 128^3 member's modes and seed; 2 x 1.0 card-hours requested, about 7 GB each).
Read with f1pair.py and f1pair_fig.py at the last dump, the same as entry 4.
- (a) Both complete; five lean dumps each with phi, Pi, chi, K, gxx..gzz.
- (b) Crossover shell |n|_x (the first face/generic shell, in |n|, whose Q falls below 8) moves outward by a factor
  1.6 to 2.4 from 128^3 (about 11, entry 4 figure) to 256^3 if the low Q is the stencil's first-order leak (its symbol
  falls with the mesh spacing); axis and diagonal classes stay at 16 within [14, 18] to |n| = 32.
- (c) On the shells below both crossovers, Q at 256^3 equals Q at 128^3 within 0.5 (the induced part is resolved).
Refuted by |n|_x moving by less than a factor 1.3 (the low Q would then not be the leak) or by (c) failing.

## entry-6 (2026-12-02 17:23 UTC, lead of E, batch 66): the 256^3 pair rewritten as a SIGN PAIR (before entry)

Decision 0074 items 4(c) and 5(b): the 256^3 members run as a sign pair with the metric and the traceless curvature in
their dumps; the amplitude pair of entry 5 (s = 1, 1/2) is withdrawn unrun and entry 5 is superseded by this entry.
Entries E-f1-pair256p and E-f1-pair256m (lists f1_pair256p/m.list, deck usr256_pair.athinput: usr256_s with
Axx..Azz added to dump_vars; release core-v0.12 card build; noise_mode_scale = +1 and -1, the 128^3 member's mode file
nmax2 = 1024 and seed; priority 2; 1.0 card-hours requested each, about 0.6 expected each from q0147; disk 10.7 GB
each, 21.5 GB the pair, 7.5 GB above the 14 GB of the approval because of the six curvature components 4(c) names).
Comparison set: the s = 1 USR member of q0147 (run E-20261202-052337-ff9c6f1, 128^3, same modes and seed), read at
the same last dump time. E = (h(+) + h(-))/2 and O = (h(+) - h(-))/2 of the TT part of the conformal metric per wave
vector; shell power per |n| class as in f1pair.py.
- Smoke (processors, 32^3, 2 cycles, both signs, run before entry): rc 0 for both, a t = 0 lean dump whose names are
  the sixteen of dump_vars in order. Refuted by an unknown-name stop or other names.
- (a) Both members complete; five lean dumps each with the sixteen variables.
- (b) First order is the stencil leak alone (scalar sector only): the O power on face/generic shells with
  16 < |n| <= 32 at the last dump lies below the 128^3 s = 1 member's TT power on the same shells (which is the leak
  there: Q = 4.00 in entry 4) by a factor of at least 30 (core's U5: the leak symbol falls by 55.8 in amplitude from
  32 to 64 cells; at k dx near 1 the factor per halving is smaller) [JUDGEMENT]. Refuted below a factor 10.
- (c) The E power on the shells |n|^2 <= 4 at the last dump equals the 128^3 s = 1 member's TT power there (induced:
  Q = 16.00 in entry 4) within 10 per cent: same draws, the second-order source of low q is fed by first-order modes
  to |n| = 32 whose 128^3 stencil error is a few per cent [JUDGEMENT]. Refuted above 25 per cent.
- (d) On face/generic shells E exceeds O out to |n| >= 18 (the 128^3 crossover of Q below 8 was near 11: a move by
  at least 1.6). Refuted if the first face/generic shell with O > E lies below |n| = 14 (a move by less than 1.3).
- What is claimed after the read, by decision 0074 item 4(b) only: E is the second-order response of the field
  equations to the first-order fields of the coarse-grained mode set in geodesic slicing, independent of the kicks'
  completion, with its power per shell in the code's gauge; it is not called the scalar-induced GW spectrum. The
  per-vector comparison with sf_tt2 at 256^3 is not promised (the reference costs about 90 mesh transforms a stage;
  core's tt_second_order.md section 10).
- Smoke HELD (run E-20261202-172426-d99d4e8): rc 0 for both signs; t = 0 dump names phi Pi chi K gxx..gzz Axx..Azz in order.

## entry-7 (2026-12-04 11:52 UTC, lead of E, batch 75): q0169 and q0170 ended; the reader pair256.py and its test (before any read)

- q0169 E-f1-pair256p: job 6170, run E-20261203-230847-1d537e6; q0170 E-f1-pair256m: job 6151, run
  E-20261203-075439-80616ef. Both `rc=0`, "Terminating on time limit" at t = 10.437508874065651, cycle 1702, five lean
  dumps 00000-00004 each with the sixteen names of dump_vars in order, last dump at the same t as the 128^3 member's
  usr.sf.00004.dump (header read). Closed this session (24 files each, 17.92 GB each with two restart files of 3.24 GB;
  entry 6 said 10.7 GB each for the dumps alone, which is what the five dumps hold). Peak card memory 19243 MiB each,
  wall 1922 s of evolution each (footer of athena.log).
- Reader `scripts/pair256.py` (written now): E = (g(+) + g(-))/2 - delta, O = (g(+) - g(-))/2 of the conformal metric,
  TT part with the stencil projector of nghost 4 (tensor/check/tt_power.py, the projector of f1pair.py, so the 128^3
  numbers of entry 4 are on the same footing), shell power per |n|^2 and direction class for E, O, the cross term
  X = Re sum TT(E) TT(O)* and the reference member's P_TT; P(+) = P_E + P_O + 2X, P(-) = P_E + P_O - 2X.
- Prediction of `pair256.py selftest` (32^3, synthetic fields written as two NRSFDMP2 dumps of two MeshBlocks each, so
  the block assembly is exercised): h(s) = s A + s^2 B + s^2 C with A, B TT on every shell and C a pure trace plus a
  stencil-longitudinal part. (T1) P_E equals the planted TT power of B and P_O that of A on every class-shell within
  1e-12 relative; (T2) C leaves no trace in P_E (it is removed by the projector); (T3) P_E + P_O + 2X equals the power
  of the reference dump h(+1) read directly within 1e-12; (T4) the four classes partition every shell. Refuted by any
  deviation above 1e-10.
- The read is judged against entry 6 (a)-(d) as written; nothing in them is changed after the outputs exist.
- Self-test outcome (run E-20261204-115336-33314b7, `fig_pair256_selftest.png` looked at: E and O on the diagonal
  against the planted powers, every class-shell deviation below 1e-13): HOLDS. T1 P_E vs B 3.9e-14, P_O vs A 6.3e-15;
  T2 the TT power of C 5.6e-35 against a smallest planted B power of 5.7e-8; T3 P(+) rebuilt 3.9e-15; T4 the four
  classes partition all 463 shells (axis 16, diag 16, face 16, generic 444). A 16^3 dry check of the script ran
  unregistered before it (same verdicts) and is not evidence.

## entry-8 (2026-12-04 12:00 UTC, lead of E, batch 75): the 256^3 sign pair read against entry 6, as written

Read: run E-20261204-115347-ede0262 (`pair256.py read` + `judge`; inputs the last dumps of USR256P, USR256M and the
128^3 USR128S member of q0147, all at t = 10.437508874065651; `pair256.json`, `pair256_judge.json`, `fig_pair256.png`
looked at). Shell powers per class to |n|^2 <= 16384 (256^3) and 4096 (128^3).
- (a) HOLDS: both members rc 0, five lean dumps each with the sixteen names (entry 7).
- (b) HOLDS: on the 648 face/generic class-shells with 16 < |n| <= 32 the 128^3 member's TT power over the 256^3 O
  power is 465 (minimum) to 2637, median 2301, band ratio 2301; all 648 above 30, none below 10. The first-order part
  of a scalar-only run is the stencil leak, and it falls by more than two orders of magnitude in power per halving
  of the spacing on these shells.
- (c) HOLDS: E on the four shells |n|^2 = 1, 2, 3, 4 equals the 128^3 member's TT power to 2.3e-4, 4.0e-4, 4.2e-5,
  4.0e-4 (largest 4.0e-4 against the 10 per cent written). My reason for allowing 10 per cent (a stencil error of a
  few per cent in the 128^3 source modes) did not show: the induced power of the lowest shells is the same on the
  two meshes to 4e-4. Beyond the prediction: on the axis and body-diagonal classes to |n|^2 = 1024, where the static
  leak vanishes, P_E(256)/P_TT(128) lies in 0.947-1.186 (axis) and 0.955-1.104 (diag) [not judged; read off the json].
- (d) HOLDS: the first face/generic shell (in |n|) with O > E is |n|^2 = 553, |n| = 23.5 (generic), against about 11
  for the Q < 8 crossover at 128^3 (entry 4): a move by 2.1 for a halved spacing. Below |n| = 32, 278 of 860
  face/generic class-shells have O > E.
- Seen in the figure, not predicted and not explained: E itself has a bump on face/generic shells at |n| ~ 20-32
  (rising to about 1e-29 before the fall beyond |n| ~ 50, where no source pair of |n| <= 32 reaches); whether it is
  the stencil leak of the second-order conformal factor (not inside sf_tt2, CLAUDE.md core-v0.13 "not done") or
  induced power is not decided by this pair. No cause named.
- What is claimed (decision 0074 item 4(b), as entry 6 wrote): E is the second-order response of the field equations
  to the first-order fields of the coarse-grained mode set in geodesic slicing, with its power per shell in the code's
  gauge; it is not called the scalar-induced GW spectrum. On the lowest shells and on the axis/diagonal classes it is
  the same at 128^3 and 256^3 (to 4e-4 and to 0.95-1.19 respectively); on face/generic shells above |n| ~ 11 the
  128^3 TT power is the first-order leak and the 256^3 pair separates E from it out to |n| = 23.5.
- Cost: 32.2 min of card per member (16:55:48-17:28:00 and 09:40:46-10:12:59 PST), 1.07 card-hours for the pair
  (requested 2.0; entry 6 expected 0.6 each); peak card memory 19243 MiB each (athena.log footer). Disk 17.92 GB per
  member, of which 2 x 3.24 GB restart files (entry 6 counted the dumps only, 10.7 GB).

## entry-9 (2026-12-05 16:10 UTC, lead of E, batch 77): the second amplitude at 256^3 for U1 (before entry)

Decision 0089 item 3: U1 of check256/CHECK.md section 4 item 1 (on the low shells and on the axis and body classes the
odd part of the sign pair is NOT the stencil leak; its order in the noise amplitude is not determined). Entries
E-f1-half256p and E-f1-half256m: lists inputs/f1_half256p.list and f1_half256m.list, deck usr256_pair.athinput
unchanged (sha256 1dc904b1...), noise_mode_scale = +0.5 and -0.5, same seed, mode file and executable as q0169/q0170
(.work/build_gpu_v12, sha256 07a75f7c...: the comparison is made on one build); priority 2; 1.0 card-hours requested
each, 0.54 expected each (manifests of q0169/q0170: 0.5369 each), 1.07 the two; peak card memory 19243 MiB each; disk
17.92 GB each (five dumps 10.7 GB and two restart files 3.24 GB), 35.8 GB the two.

Quantities, at the last dump (t = 10.437508874065651, the time of the s = +-1 pair) per wave vector, TT part of
h = gt - delta: Eh = (h(+1/2) + h(-1/2))/2, Oh = (h(+1/2) - h(-1/2))/2, beside E and O of the s = +-1 pair. With
h(s) = sum_k s^k h_k (noise_mode_scale scales slice and sources together, coord/INTERFACES/scalar_field_2.md line 74;
the sign partner is "exactly minus", noise_draws.md line 94): O = h1 + h3 + h5, Oh = h1/2 + h3/8 + h5/32,
E = h2 + h4, Eh = h2/4 + h4/16; so h1 = (8 Oh - O)/3 + O(h5), h3 = (4/3)(O - 2 Oh) + O(h5), h2 = (16 Eh - E)/3,
h4 = (4/3)(E - 4 Eh). Per class-shell R_O = P(Oh)/P(O), R_E = P(Eh)/P(E). A part of pure order k gives R = 4^-k in
power: first order 0.25, second 0.0625, third 0.0156, an s-independent part 1. U1 set as the check defined it: all
classes with |n|^2 <= 40, and the axis and body classes with 40 < |n|^2 <= 1024 (80 class-shells).

What each candidate order of the odd part on the U1 set would mean:
- (i) First order (R_O = 1/4): a TT field linear in the noise where the static stencil leak vanishes by symmetry (on
  axis and body vectors the first-derivative symbol is parallel to n and the Hessian symbol lies in span(n n, delta),
  so the TT projection of every linear scalar-sector term is zero) or is negligible (|n| <= 6). A linear,
  translation-invariant scheme gives no first-order TT there, so this would point to a linear mechanism outside the
  static symbol (the kicks inside the Runge-Kutta stages, the slice, a term that is not translation-invariant): a
  lattice artefact (it falls by about 2.2 in power per halving, check), to be located with core on processors (a
  single axis-vector sign pair at 32^3 would show it); E is unaffected (the pair separates it at every order).
- (ii) Third order (R_O = 1/64): the odd nonlinear response (products of three first-order fields, or the
  second-order field carried by an odd homogeneous offset of the first-order fields, which would make O nearly
  parallel to E, as the check saw: |cos| 0.88 on the low shells). Physics of the coarse-grained set if it is
  mesh-converged; then the 128^3 "A128" on these shells is not first order but -h3/2 - 3h4/4 and its ratio 1.6-5 to
  O256 is not a mesh ratio of one quantity.
- (iii) Even order inside O (R_O = 1/16; the "fourth power" of decision 0089's wording): impossible if the sign flip is
  exact; seen, it would mean something is not flipped by noise_mode_scale, E would carry an odd part too, and the
  premise of every pair reading of this track would fail.
- (iv) Independent of s (R_O near 1): the rounding difference of two members; it has no sign relation to A128.

Prediction [JUDGEMENT]: (i). Reason: on the U1 set the signed per-vector cosine of O256 against A128 = 4h(1/2) - h(1)
of the 128^3 amplitude pair has median 0.99999 (74 of 80 class-shells >= 0.96, minimum 0.56), and only the first
order enters A128 with a positive coefficient (A128 = h1 - h3/2 - 3h4/4 - 7h5/8); a fourth-order share of A128, bounded
from the 128^3 ratio 16 P(h(1/2))/P(h(1)) of the even-dominated power, is at most 0.65 and has median 0.17 (run
E-20261205-160933-194e5ab, `u1_stats.json`, `fig_u1_stats.png` looked at). Against it: the symbol argument of (i).
- (P1) On the U1 set the median of R_O lies in [0.20, 0.30] and at least 75 per cent of the 80 class-shells lie in
  [0.18, 0.35]; P(h3)/P(h1) from the four members has median below 0.1 there.
  Refuted if the median of R_O lies outside [0.18, 0.35]. Read as (ii) if it lies in [0.010, 0.025], as (iii) in
  [0.045, 0.090], as (iv) above 0.6; a median between the bands is a mixture, given as P(h3)/P(h1) per class.
- (K1, control: the leak is linear) Face and generic class-shells with 16 < |n| <= 32: median R_O in [0.23, 0.27].
  Refuted outside [0.20, 0.30].
- (K2, control: no first-order field above the mode set |n|^2 <= 1024) All classes with 32 < |n| <= 40: median R_O
  in [0.012, 0.022]. Refuted outside [0.008, 0.035].
- (K3, control: second order) R_E on |n|^2 <= 16 within [0.058, 0.067] on every class-shell, and median R_E on face
  and generic class-shells with 20 < |n| <= 32 within [0.055, 0.070]. Refuted outside.
- (a) Both members rc 0, five lean dumps each with the sixteen names, last dump at t = 10.437508874065651 (cycle 1702).
Reader: not yet written. Before any read, a four-member reader (check256.py's NRSFDMP2 reader and continuum
projector, plus the stencil projector of pair256.py for the face/generic rows) is tested on synthetic members with
planted h1..h4 (recovered to 1e-10). Nothing in (P1), (K1)-(K3) changes after the outputs exist.

## entry-10 (2026-12-05 16:15 UTC (commit time), lead of E, batch 77): entry 8 reworded after the second agent's read (decision 0089 item 3)

check256/CHECK.md (runs E-20261204-134902-94ecb55, E-20261204-135530-3566e60) recomputed (a)-(d) of entry 6 from the
dumps with its own reader: all four hold as written. Four sentences of entry 8 are superseded (entry 8 itself is left
as written; this entry is the wording any later text uses):
1. (b) names its transverse-traceless projector: 128^3 TT power over the 256^3 odd power on the 648 face/generic
   class-shells with 16 < |n| <= 32 is minimum 465, median 2301 with the stencil projector (nghost 4, pair256.py) and
   minimum 61.6 (n2 = 940), median 1536 with the continuum projector (check256.py); all above 30 either way.
2. "The first-order part of a scalar-only run is the stencil leak" holds on face and generic shells above |n| of about
   15 only. On the low shells (|n|^2 <= 40, all classes) and on the axis and body classes at every |n| <= 32 the odd
   part is NOT the leak: 128^3 over 256^3 is 1.6 to 5 in power (U1, open; entry 9 enters the second amplitude).
3. The "bump" of E at |n| 20-32 is mesh-converged induced power: E256 over the 128^3 second-order part B128 on the 524
   face/generic class-shells with 20 < |n| <= 32 has median 0.986 (p10-p90 0.949-1.018); there is no bump per vector
   (the shoulder of a fall that flattens from about |n|^-4.6 to |n|^-3, the check's [JUDGEMENT] on its figure).
4. The pair separates the even from the odd part at every shell (by the sign symmetry); |n| = 23.5 is where the odd
   power overtakes the even, not a limit of the separation. Like for like at 128^3 (A128 > B128) the crossover is
   |n| = 11.40, a move by 2.06.
Also corrected (CHECK.md section 4 item 5): E-20261204-120607-ee229ba recomputed (c) and (d) from pair256.json, not
from the dumps; check256 is the first recomputation of all four from the dumps.

## entry-11 (2026-12-06 13:57 UTC (date), lead of E, batch 78): q0179 and q0180 ended; the four-member reader u1read.py and its test (before any read)

- q0179 E-f1-half256p: job 6252, run E-20261205-161035-ef2ab3d; q0180 E-f1-half256m: job 6253, run
  E-20261205-161037-c720b39. batch.list.status: `rc=0` for both (09:12:10 and 09:44:31 PST 2026-12-05); five lean dumps
  usr.sf.00000-00004.dump each (2147484056 bytes, as the s = +-1 pair), peak card memory 19243 MiB each (athena.log
  footer), 1702 MeshBlock-cycles each. Closed this session (nrpic-run finish).
- Reader `scripts/u1read.py` (written now): check256.py's NRSFDMP2 reader and coefficients (FFT/N^3, half-cell phase),
  its continuum TT projector (tt_chunk) and, with the same function, the stencil projector of nghost 4 (unit vectors
  kappa/|kappa|, kappa_i = qh(2 pi n_i/N), tensor/check/tt_power.py); only the sub-cube |n_i| <= 40 of the coefficients
  is projected. Classes as in check256.py (axis, face, body, generic). E, O, Eh, Oh and h1..h4 by the formulas of entry 9.
- How entry 9 is applied (fixed now, before the outputs are read): (P1) on the U1 set with the continuum projector (the
  check defined U1 with it); (K1) with the stencil projector (entry 9: "the stencil projector of pair256.py for the
  face/generic rows"); (K2), (K3) with the continuum projector. Every clause is also printed with the other projector;
  where the two verdicts differ the journal says so and the as-written verdict is the one named here.
- Prediction of `u1read.py selftest` (32^3, four synthetic members g = delta + sum_k s^k h_k with planted random
  symmetric tensors h1..h4, trace and longitudinal parts included, one-MeshBlock NRSFDMP2 dumps with phi and Pi before
  the metric, read back through the run path): (S1) the TT shell power of the recovered h1..h4 equals that of the
  planted ones on every class-shell, both projectors, within 1e-10; (S2) per vector within 1e-10 of the shell maximum;
  (S3) pure orders give R_O = 1/4 (h1 alone) and 1/64 (h3 alone), R_E = 1/16 (h2) and 1/256 (h4) within 1e-10; (S4)
  the projectors agree on axis and body classes within 1e-12 and differ on face/generic. Refuted by any deviation above
  these. A 16^3 dry check ran unregistered before this entry (all held, largest 2.0e-12); it is not evidence.

## entry-12 (2026-12-06 14:08 UTC (date), lead of E, batch 78): U1 read against entry 9 as written

Self-test of the reader (entry 11): run E-20261206-135942-a883df2, `fig_u1read_selftest.png` looked at (planted and
recovered powers on the diagonal; R_O of the pure orders flat at 1/4 and 1/64): HOLDS. S1 1.2e-12, S2 1.3e-12, S3
5.1e-12 (all below 1e-10); S4 projectors equal on axis/body to 3.3e-16 and 15 per cent apart on face/generic.
Read: run E-20261206-140329-b2a0172 (`u1read.json`, `u1read_judge.json`, `fig_u1read.png` looked at), the four last
dumps at t = 10.437508874065651, cycle 1702 (names and times checked in the reader).
- (a) HOLDS: both members rc 0; five lean dumps each with the sixteen names; last dump at t = 10.437508874065651, cycle
  1702 (headers of all ten dumps read).
- (P1) REFUTED (continuum projector, as fixed in entry 11; the stencil projector gives the same to 1e-9): on the 80
  class-shells of the U1 set R_O = P(Oh)/P(O) has median 1.027 (min 0.80, max 1.27), none in [0.18, 0.35]; per class
  axis 0.99 (32), body 0.98 (18), face 1.18 (4), generic 1.16 (26). By the bands of entry 9 this is reading (iv),
  "independent of s". My prediction (first order, R_O = 1/4) failed.
- (K1) REFUTED as written: face/generic 16 < |n| <= 32, median R_O 0.335 (p10 0.283, p90 0.586; stencil projector;
  continuum 0.335), outside [0.20, 0.30]. In the figure R_O falls from about 1 at |n| ~ 10 to 0.28 at |n| = 32: the
  linear leak (1/4) mixed with the same amplitude-independent part as on U1.
- (K2) REFUTED as written: all classes 32 < |n| <= 40, median R_O 0.993 (p10 0.965, p90 1.023), not near 1/64: above
  the mode set the odd part is the amplitude-independent part alone; no third-order odd part shows above it.
- (K3) HOLDS: R_E on the 15 class-shells |n|^2 <= 16 lies in 0.0623-0.0625 (1/16 = 0.0625), median on face/generic
  20 < |n| <= 32 0.0627. The even part is second order to 0.4 per cent on the lowest shells.
- Beyond the clauses (read off the json, not predicted): the per-vector cosine of Oh against O has median 0.9996 on U1
  (p10 0.9966), 0.9957 on K1, 0.9935 on K2: the half-amplitude pair carries the SAME odd field as the full-amplitude
  pair, at the same size. So it is not "the rounding difference of two members" as entry 9 (iv) worded it (two
  independent rounding differences would have a cosine near 0, and no sign relation to A128, whose signed cosine with
  O256 is 0.99999, batch 77). P(h3)/P(h1) by the formulas of entry 9 is 0.339 on U1 and 0.341 on K2; a pure
  amplitude-independent odd field X gives h1 = 7X/3, h3 = -4X/3, i.e. 16/49 = 0.327. Size: P(O)/P(E) median 1.7e-3 on
  U1 (1.5e-7 to 9.1e-2), O per vector 1.4e-34 to 6.5e-31.
- What U1 is, by the candidates of entry 9: none of (i)-(iii); (iv) by its scaling (R_O = 1 to 3 per cent in the median)
  but deterministic, i.e. an odd part that depends on the SIGN of noise_mode_scale and not on its size. [JUDGEMENT, no
  run has tested it] One mechanism that would give exactly this: the rounding of numbers near 1 is asymmetric (the
  spacing of doubles is 2.2e-16 above 1 and 1.1e-16 below), so a rounding bias of g_ij = delta_ij + h_ij, alpha, chi
  follows the sign pattern of the first-order field and not its amplitude; flipping s flips the pattern (an odd part),
  halving s keeps it (R_O = 1, cosine 1), and the 128^3 amplitude pair (both s > 0) carries it as 4b - b = 3b with a
  positive sign, as A128 does. Its level, O per vector about 1e-33 (summed over the shells a real-space field of order 1e-14 to 1e-13,
  some hundred ulp after 1702 cycles), is that of accumulated rounding. Not named as the cause.
- The single processor run that locates it (not run; prediction to be written before it runs): one registered list at
  32^3 on the release processor build (the usr256_pair deck reduced to 32^3, nmax2 = 36), six members s = +-1, +-1/2,
  +-2^-10, read with u1read on |n| <= 6 and the axis/body classes. A sign-pattern rounding term predicts P(O) the same
  at all three amplitudes (cosine near 1) while P(E) falls by 2^20 at 2^-10; any order k of the noise predicts
  P(O) ~ s^(2k). Processors are deterministic, so it also separates the card's nondeterminism from the arithmetic.
- What changes in the record: entry 10 item 2 ("on the low shells and on the axis and body classes the odd part is NOT
  the leak") stands; its open order is now answered "no order in the amplitude": the odd part there is an
  amplitude-independent term at 1.7e-3 of the even power (median), below every statement made about E. The even part E
  (the quoted quantity) is untouched: K3 holds to 0.4 per cent.
