# Card entries proposed for F4.1 (for the lead of Track E; not queued by this package)

Helper future/f4, batch 59 (2026-12-02). Release core-v0.12 card executable (`.work/build_gpu_v12/src/athena`).
Decks under `inputs/cards/` (made by `scripts/make_deck.py`; tables and mode files beside them). Numbers below
come from run E-20261202-092356-32d075a (`ref_design.json`, the linear reference) unless another run is named;
card costs are estimates [JUDGEMENT] scaled from PLAN.md section 0 and F6 (128^3: 0.04 card-h for 692 steps,
0.21 s per step; 256^3: 0.52-0.71 card-h for 1384 steps at cfl 0.25, `repro/figs/CARD_COSTS.md`), times 1.3 for
the lean dumps and the history records. The step condition dt <= w/2 (dt/w = 0.49 in every deck) rests on the
32^3 step ladder (JOURNAL entries 6 and 7, reading E-20261202-103351-2d96586): at dt/w = 0.49 the lockstep is within
1.9e-6 of the reference, the paired leg within 6.4e-4 at |n| <= 4, and the Hamiltonian spike at the kink is 6e-11;
the spike is set by dt/w (two members with dt/w = 0.49 and dt differing by 2 agree within 4 per cent).

## What is compared, and why this box [VERIFIED unless marked]

- STOLAS (2405.10692v2) puts its n = 1 mode at a(0) H L = 2 pi with N = 0 at the initial condition (L518), a 64^3
  lattice (L370, L746), noise on shells up to about n_sigma = 32 [JUDGEMENT of kb and mine: the end time is not
  printed; kb outbox 20261202T092626Z item 2a reaches the same conclusion independently], zeta per grid point by
  classical delta N to phi = -1.87e-2 (L538-547), 1000 realisations (L640 per kb), sigma_zeta = 0.095 (L760).
- Box S of this package starts the deck at STOLAS's (phi_i, varpi_i) with our 2 pi box and a* = 1: our
  fundamental IS STOLAS's n = 1 (k = 0.702 k0) and noise_nmax2 = 1024 at 128^3 is the sphere |n| <= 32 (paper B's
  k_max = N/4 design). The linear one-point variance of that mode set is 0.09542 (sphere) against 0.0979 for all
  64^3 modes; STOLAS's 0.095 is the sphere value to 0.4 per cent (run above; kb run kb-20261202-092032-3a4a920
  finds 0.0954). So one box is like-for-like in k range; no second box is needed for F4-c (this supersedes the
  "second box near 0.34-22 k0" of PLAN.md A-B2, which assumed the plan's R box).
- Differences that remain and are not removed by the box: STOLAS's window is a sharp shell at sigma = 0.1 (noise
  enters 2.3 e-folds after crossing; field noise only, L351) against the smooth tanh window at sigma = 1 with R and
  dR kicks (papers A/B); STOLAS is separate-universe delta N (no gradients after the noise, no metric
  perturbations); our kink is smoothed (w below). Each is named in the comparison, none is assumed small.
- Decision 0069: sigma_zeta beyond its linear value, and any non-Gaussian statistic of zeta, depends on the
  second-order completion of the kicks; at sigma_zeta ~ 0.1 the second-order part is of order sigma_zeta^2 ~ 1e-2
  of the variance, the size of what F4-c can resolve. The F4-c number is therefore stated as "first-order kicks
  (option absent)", and a paired member with `noise_kick_consistent` belongs in the 0069 item 2(c) set once that
  option is released.

## Entries, in the order proposed

| # | Label | Deck | Members | Steps | Card-h | Disk (lean dumps) |
|---|---|---|---|---|---|---|
| 1 | E-f4-s128 | `cards/S128_w005_c05.athinput` (box S, 128^3, nmax2 1024, w = 0.005, cfl 0.05, dt = 2.45e-3, tlim 9.5) | 4 seeds: `job/rng_seed` = 20261211, 20261212, 20261213, 20261214 | 3871 each | 4 x 0.28 = 1.1 | 10 dumps x 252 MB x 4 = 10 GB |
| 2 | E-f4-s128b | `cards/S128_w0025_c025.athinput` (same, w = 0.0025, cfl 0.025) | seed 20261211 (paired with #1, F4-b) | 7742 | 0.58 | 2.5 GB |
| 3 | E-f4-s64 | `cards/S64_w005_c025.athinput` (box S, 64^3, nmax2 256, w = 0.005, cfl 0.025) | seed 20261211 (mesh leg 64/128 on |n| <= 16) | 3871 | 0.05 | 10 x 32 MB = 0.3 GB |
| 4 | E-f4-r256 | `cards/R256_w01_c20.athinput` (box R, 256^3, nmax2 4096, w = 0.01, cfl 0.2, dt = 4.9e-3, tlim 8.5) | 4 seeds as #1 | 1735 each | 4 x 1.1 = 4.4 | 5 dumps x 2.0 GB x 4 = 40 GB |
| 5 | E-f4-r128 | `cards/R128_w01_c10.athinput` (box R, 128^3, nmax2 1024, w = 0.01, cfl 0.1) | 4 seeds as #1 (mesh partners of #4 on |n| <= 32) | 1735 each | 4 x 0.12 = 0.5 | 4 x 1.3 GB = 5 GB |

Entries 1-3 (1.7 card-h, 13 GB) are F4.1's like-for-like and its legs; 4-5 (4.9 card-h, 45 GB) are the plan's rise box
(0.0625-4 k0), worth running only after 1-3 have been read, and entry 5 (the 128^3 mesh leg) before entry 4: in box R
the shells below about 0.15 k0 sit next to Starobinsky's dip (0.038 k0), where the late power is ill-conditioned with
respect to the mode's velocity near the kink (d ln P / d(R'/R) = -379 at 0.0625 k0, -65 at 0.125 k0, -4 at 0.5 k0, at
0.2 e-folds before the kink; O(1) at every shell of box S; run E-20261202-112012-5b9bf42). The 32^3 box R members show
a paired deviation of +3.5 per cent (dt/w = 0.49) and +2.6 per cent (dt/w = 0.25) at |n|^2 = 1 (t = 6; JOURNAL entries
8 and 10), consistent with a k-independent velocity error of about 1e-4 R whose source (step in part, mesh not tested)
is not identified. Box R's tlim 8.5 is late enough (route 3: the power at N* + 8.5 within 2e-4 of N* + 12; at N* + 6
it is still 16-29 per cent low). PLAN.md budgets 3.0 card-hours for F4.1: entries 1-3 fit,
4-5 do not without the lead's decision. Lists (gpu_batch.sh format, one line per member, `<name> <deck>
job/rng_seed=<seed>`): `inputs/cards/s128a.list` (entry 1, seeds 20261211-12), `s128b.list` (entry 1, seeds
20261213-14), `s128w_s64.list` (entries 2 and 3), `r128.list` (entry 5). Each 128^3 member is about 0.28 card-h, so
entry 1 goes as two batches of two (0.56 card-h each, inside one hour). Command form, entry 1a:

    harness/bin/nrpic-queue add --label E-f4-s128a --priority 5 -- --kind production --gate G3 \
      --package tracks/E-stoch-inf/future/f4 \
      --purpose "F4.1 box S 128^3 seeds 1-2 (future/f4 CARDS.md entry 1)" --launcher batch \
      --list tracks/E-stoch-inf/future/f4/inputs/cards/s128a.list --gpu-hours 0.6 --wall 00:55:00

and the same with `s128b.list` (E-f4-s128b), `s128w_s64.list` (E-f4-s128w, 0.65 card-h) and `r128.list` (E-f4-r128,
0.5). Entry 4 (256^3, 1.1 card-h per member) is longer than one job: one chain entry per seed, restart files every
1.5 code times (4 GB each at 256^3 [JUDGEMENT]: keep two),

    harness/bin/nrpic-queue add --label E-f4-r256-s11 --priority 5 -- --kind production --gate G3 \
      --package tracks/E-stoch-inf/future/f4 --purpose "F4.1 box R 256^3 seed 1 (CARDS.md entry 4)" \
      --launcher chain --gpu-hours 1.3 --keep-rst 2 -- \
      tracks/E-stoch-inf/future/f4/inputs/cards/R256_w01_c20.athinput job/rng_seed=20261211

(check each with `nrpic-run submit --dry-run` first; the options of nrpic-run are the lead's to confirm).

## Criteria, fixed now (judged by `scripts/f4_read.py` extended to several seeds, plus the delta-N map for F4-c)

- F4-a1 (paired, sampling-free; the test of the code): per shell, NR power of R^NR over the realisation's own
  linear power (lockstep `.modes` x draws) at the last dump within 2 per cent at every shell and 1 per cent for
  k <= k_max/2 (PLAN A-B2), in every member of #1, #4. 32^3 box S: 6.98e-3 at the top shell, 6.4e-4 at |n| <= 4
  (dt/w = 0.49). For box R the shells with |d ln P/d(R'/R)| > 20 (k < 0.2 k0) are reported with that conditioning
  number beside them and judged only together with the mesh leg #5 (a deviation that falls with the mesh is
  discretisation; one that does not is a defect for core).
- F4-a2 (reference leg): per shell |P_NR/P_ref - 1| <= 0.01 + 3/sqrt(S M_n) with P_ref the Mukhanov-Sasaki
  reference with the deck's own table potential at the dump time (route 3); chi^2 over the shells k <= k_max/2 with
  variance 1/(S M_n) below its 99th percentile; and (added here) the M-weighted mean of P_NR/P_ref - 1 over all
  injected shells within 0.5 per cent + 3 standard errors, the standard error 1/sqrt(sum S M_n): 1.9e-3 for box S
  at 128^3 with 4 seeds (68 300 modes per seed; 5.4e-3 if only |n| <= 16 is used), 1.9e-3 for box R at 256^3 over
  |n| <= 32 (run E-20261202-093522-91dfbc3, `ref_design.json` R4 boxes). Against the exact
  formula L748-754: in box S the formula is within 0.45 per cent of P_ref for k >= 0.70 k0 (slow roll, R5), so the
  same tolerance applies; in box R it is not (+1.2 per cent at 0.1 k0, +4.7 below 0.03 k0): there the leg is
  judged against P_ref only and the formula's offset is stated beside it.
- F4-b (smoothing, paired at the same seed, sampling-free): #2 against #1 seed 20261211, per shell change of NR power
  below 0.5 per cent at every shell. Reference expectation: the w^2 law gives about 0.2 per cent at 22.5 k0 and
  below 0.1 per cent for k <= 18 k0 (R7: w = 0.005 changes P by -0.28 per cent at 22.5 k0, -0.04 per cent at k0).
  For box R (w = 0.01, k <= 4 k0) the reference change from w = 0.01 to 0.005 is <= 0.18 per cent (0.17 at
  0.0625 k0) [R7].
- F4-c (STOLAS, like-for-like in the k set): sigma_zeta of the delta-N map (each cell's (phi, Pi) of the last dump
  carried by the classical background equations of the deck's table potential to phi = -1.87e-2, as STOLAS's N_cl,
  L545-546; `scripts/f4_zeta.py`), divided by the realisation's own FROZEN linear sigma (the draws times f4ref's mode
  functions of the deck's table potential at N* + 9, summed over the injected modes: `sigma_lin_own_late`); not the
  lockstep sigma at the dump, which is not frozen yet (32^3 at t = 5: ratio 1.0013 against the lockstep, 1.00026
  against the frozen field, Z1 of JOURNAL entry 7; 64^3: 1.00047, entry 13). The mean over 4 seeds of that ratio against STOLAS's
  0.095/0.09542 = 0.9956, whose rounding of 0.095 allows 0.990-1.001: held if inside that interval widened by 2
  standard errors of our mean (the ratio is nearly sampling-free, so the interval is STOLAS's rounding). Reported also: sigma_NR itself against 0.095 with the seed-to-seed scatter (sampling of the
  realisation: relative sd of sigma_lin 1.5 per cent per seed in box S at 128^3, 0.75 per cent for the mean of 4;
  run E-20261202-093522-91dfbc3), skewness with its error
  against STOLAS's f_NL = (-1.44 +- 2.77)e-3 (L761). Stated as first-order kicks (decision 0069).
- Mesh leg (#3 against #1 seed 20261211, shells |n| <= 16 common), rewritten on the 32^3/64^3 pair (JOURNAL entry
  12, reading E-20261202-121930-bd96bc7): the paired deviation of the finer member is below the coarser member's at
  every common shell with |n| > N_coarse/8, and the two members' NR shell powers agree within 1e-3 for |n| <= N_coarse/8
  (32/64 at the same dt: 1.4e-4 for |n| <= 4; the top common shell fell 6.98e-3 -> 1.45e-4). The lowest shells'
  paired deviation is a time-integration term (identical on the two meshes at the same dt) and is not part of the
  mesh leg. Constraint norms are reported, not judged by the mesh: the momentum residual did not fall from 32^3 to
  64^3 (4.1e-3 -> 3.6e-3 at t = 3, peak 9.4e-3 with the extra shells; entry 12).
- Health (rewritten on the 32^3 numbers, JOURNAL entry 7, P7 failed as first written): exit 0; no non-finite value;
  `.sf.con.hst` <|H|/[H]> below 1e-9 at every record (32^3: 8.4e-13 before the kink, a spike at the crossing set by
  dt/w, 6e-11 at dt/w = 0.49, 1.0e-11 at 0.25, 8.9e-10 at 0.98, gone by t = 2; the same 1.0e-11 at 64^3: a
  time-integration term); <|M|/[M]> below 3e-2 at every record (box S: 2e-5 before the kink, 4.1e-3 at t = 3 at
  32^3 for every step and w, 9.4e-3 peak at 64^3 with |n| <= 16; box R: 1.5e-2 at t = 3.6). The momentum residual is
  not a mesh term (it did not fall from 32^3 to 64^3; entry 12); its source is open (candidate: the first-order
  kicks of K and A_ij), so it is a health bound, not a convergence test.

## Prediction entry for the lead's journal (written before any card run)

- #1: F4-a1 holds with the largest per-shell deviation 5e-3 or less (paper B's 256^3 USR: 5.0e-3 at every shell,
  `repro/figs/RESULTS.md` Fig. 5); F4-a2 holds; the weighted mean within 0.5 per cent; sigma_NR/sigma_lin,own = 1.000
  +- 0.01 per seed; F4-c holds unless the second-order part exceeds 1 per cent.
- #2: per-shell change below 0.3 per cent (F4-b holds).
- #4: F4-a1 holds above 0.2 k0; below it the paired deviation is of order 1 per cent at 0.0625 k0 if the velocity
  error falls with the mesh as the 32^3 -> 256^3 step and mesh suggest [JUDGEMENT, the weakest prediction here];
  against the exact formula the low shells sit 1 per cent above it (slow roll), which F4-a2 against P_ref does not
  count as a failure.
- #5 against the 32^3 processor members: the paired deviation at 0.0625 k0 falls below 1 per cent (128^3, dt/w =
  0.49). If it stays at 2-4 per cent, the source is neither mesh nor step and goes to core before #4 runs.
- What would refute the deck design: F4-a1 failing at the shells that exit during the kink (k ~ 1-3 k0) by more than
  the paired tolerance, with the w-pair (#2) changing them by more than the reference predicts: then the time step
  through the kink (dt/w = 0.49) is not enough on the card build and the entry is rerun at cfl/2 before any reading.
