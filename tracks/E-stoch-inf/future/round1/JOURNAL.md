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
