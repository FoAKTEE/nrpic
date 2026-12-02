# future/f4: groundwork of item F4.1 (Starobinsky's linear potential with a kink)

Helper package of Track E, batch 59 (2026-12-02), decision 0058 item F4 and PLAN.md F4.1 with amendment A-B2
(section 6). Processors only, release core-v0.12; no card time spent; card entries are proposed in `CARDS.md`
for the lead (not queued). Predictions and outcomes: `JOURNAL.md`. Labels: [VERIFIED] read at the locator or
computed in a named run; [BACKGROUND]; [JUDGEMENT]; [TO VERIFY].

## 1. The scenario [VERIFIED at the lines of 2405.10692v2 `draft_JCAP.tex`, read in kb-data/raw, not copied]

| Item | Value | Locator |
|---|---|---|
| Potential | V = V0 + A_+(phi - phi0) for phi > phi0, V0 + A_-(phi - phi0) below | L683-692 |
| Parameters | H0 = 1e-5 Mpl (H0 = sqrt(V0/3)), A_+ = sqrt(9 H0^6/(4 pi^2 x 8.5e-10)), A_- = A_+/1700 | L718, L745 |
| Initial condition, end | (phi_i, varpi_i) = (1.93e-2 Mpl, -5.45e-7 Mpl^2), varpi = d phi/dt; end surface phi = -1.87e-2 Mpl | L745, L354 |
| Exact linear spectrum | P/P_IR = 9(Lambda-1)^2 (sin k - k cos k)^4/k^6 + [3(Lambda-1)/(2k^3)((k^2-1) sin 2k + 2k cos 2k) + Lambda]^2, Lambda = 1700, P_IR = 8.5e-10, k in units of the mode at the kink | L748-756 |
| STOLAS lattice | N_L = 64, sigma = 0.1, a(N=0) H L = 2 pi, noise on the shell \|n - n_sigma\| <= 1/2, spectrum in bins Delta ln n = 0.1 | L370, L639, L670, L518, L448-451 |
| STOLAS results | peak n_* = 4.47; one-point PDF Gaussian, sigma_zeta = 0.095, f_NL = (-1.44 +- 2.77)e-3; zeta from the classical e-folds after the lattice stops | L737, L758, L760, L545-546 |
| Not printed | phi0 (taken 0 [TO VERIFY]; consistent: n_* = 3.1388 exp(0.3541) = 4.4724, run in section 4); the time the lattice stops, so which shells got noise (kb: shells 1 to 32 [JUDGEMENT], kb outbox 20261202T055416Z item 1); the step | |

## 2. Files

| Path | What |
|---|---|
| `scripts/f4ref.py` | the linear reference: route 1 the paper's formula; route 2 my matching derivation (de Sitter, R and R' continuous at the kink, v' jumps by D v, D = 3(Lambda - 1)/(Lambda tau0)); route 3 background + Mukhanov-Sasaki in e-folds on the real potential (sharp kink split at the event phi = phi0, tanh-smoothed kink, or the twin of the code's table interpolation); lattice variances; table and code-unit helpers |
| `scripts/test_f4ref.py` | unit tests T1-T8 (identity of routes 1 and 2, limits, LR49-3 numbers, sigma over 0.0625-4 k0, table twin, code units, w^2 limit of the smoothing, hemisphere counts) |
| `scripts/ref_design.py` | registered reference run: R1-R7 of journal entry 1, freezing, smoothing, one-point variances for STOLAS's range and the boxes, per-shell sampling errors; figures `fig_f4_spectrum`, `fig_f4_design` |
| `scripts/make_deck.py` | writes a deck: table (tanh-smoothed kink, 25 rows per delta over phi0 +- 12 delta), mode file (f4ref, Bunch-Davies at k/aH = 100), input file with `dump_vars` |
| `scripts/run_list.sh` | runs a list of decks on the release processor build (key v12) or its threaded build (key omp) |
| `scripts/f4_read.py` | reading of the runs: R^NR per injected mode (the extraction of repro/figs dumppass.py), paired leg against the realisation's own linear field, lockstep against f4ref, background, constraints, step and smoothing pairs; figures `fig_f4_paired`, `fig_f4_ref`, `fig_f4_step`, `fig_f4_con` |
| `scripts/f4_zeta.py` | F4-c pipeline: delta-N map of zeta per cell to STOLAS's end surface with a vectorised twin of the code's table potential (checked against f4ref at five phi), sigma against the realisation's own linear sigma (lockstep and frozen), power outside the injected modes, skewness; figure `fig_f4_zeta` |
| `scripts/run_analysis.sh` | the registered reading: f4_read then f4_zeta over the processor runs (`F4_NAMES=a,b` for a subset) |
| `scripts/sens.py` | conditioning of the late power with respect to the mode's state near the kink (route 3), boxes R and S; figure `fig_f4_sens` |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/` | tables `table_w0p01.txt`, `table_w0p02.txt` (box S; written before tables were named by box), `table_R_w0p02.txt` (box R); mode files `modes_<box>_<w>_n<nmax2>.txt`; decks `S32_*`, `R32_w02_c05` (ran on box S's table: invalid as a test, JOURNAL entry 6), `R32b_*` (box R table), `S64_w02_c05`, with their `.json` (background numbers); lists `smoke.list`, `proc32.list`, `one_<name>.list` |
| `inputs/cards/` | the card decks of `CARDS.md`, their tables, mode files and batch lists |
| `CARDS.md` | the card entries proposed for the lead |

Boxes: **S** puts N* at STOLAS's initial condition, so the fundamental of the 2 pi box is STOLAS's n = 1 and the
kink mode is k0 = 1.4242 fundamentals; **R** puts N* 2.777 e-folds before the kink (k0 = 16 fundamentals), the box
of PLAN.md F4.1 (0.0625 to 4 k0 at 256^3).

## 3. Kink and step (what the code does at a discontinuous V')

- The table (`<scalar_field> potential = table`, athenak/src/scalar_field/scalar_field.cpp L106-139) holds V and V'
  at equally spaced nodes; between nodes the code takes the cubic Hermite polynomial, beyond the table the end
  tangent (scalar_field.hpp L66-104). The interpolant is C1: a discontinuous V' cannot be represented. Two nodes a
  spacing h apart, on the two lines with the two slopes and the kink at their midpoint, give V'(phi) = A_-(1 - t) +
  A_+ t (t = (phi - phi_a)/h): a linear ramp of V' over one spacing [VERIFIED by algebra: with d0 = h A_-, d1 = h A_+
  and f1 - f0 = h (A_+ + A_-)/2 the Hermite derivative (6t^2 - 6t) f0/h + (3t^2 - 4t + 1) d0/h + (6t - 6t^2) f1/h + (3t^2 - 2t) d1/h
  reduces to A_-(1 - t) + A_+ t]. So any table is a smoothed kink;
  the decks make the smoothing explicit and smooth (tanh in V', width delta = w |dphi/dN| at the kink, w in
  e-folds), tabulated finely (25 rows per delta), and the reference uses the same potential (its twin of the
  interpolation: test T5, V' within 5.1e-7 of dA of the tanh form).
- The Mukhanov-Sasaki equation of the code (scalar_field_noise.cpp L48) has eps2 = 6 + 2V'/(H Pi_b) - 2 eps1 in the
  friction: a jump of V' is a jump of the friction, not a delta function, so the mode functions are well posed
  through a sharp kink; the mesh, however, sees V'(phi(x)) cell by cell, and the perturbations respond to the
  kink through the different crossing times of the cells (the delta function V'' delta phi of linear theory).
  [JUDGEMENT] RK4 samples V' at stage times only: for a kink narrower than a step the stage sampling cannot
  represent the cell-to-cell shift of the crossing (a step in time integrated by the RK4 weights is piecewise
  constant in the crossing phase), so the response to the kink is wrong at order one; a smooth ramp resolved by
  the step converges at high order in dt/w. Hence the step condition dt < w (code time is about e-folds, H* = 1),
  tested by the step ladder of the processor set (journal entries 2 and 4).
- The smoothing changes the spectrum as w^2 (test T7: -1.49e-3 at k0 for w = 0.01, ratio 4.05 to w = 0.005).

## 4. Results

Reference (run E-20261202-092356-32d075a, unit tests T1-T8 PASS; JOURNAL entry 3) [VERIFIED]:
- My matching derivation is the paper's formula L748-754 (identity to 1.6e-52 at 60 digits; in double precision both
  forms cancel catastrophically below 0.05 k0). Small-k limit P/P_IR = 1 - 0.8 (Lambda - 1) k^2: the dip at 0.03834
  k0 (8.68e-13 P_IR); peak 6.4131e-3 at 3.1388 k0, i.e. n_* = 4.4724 with phi0 = 0 (paper 4.47, L758).
- The real slow-roll background shifts the spectrum from the de Sitter formula by +0.45 per cent at 0.70 k0 (box S's
  fundamental), +1.2 per cent at 0.1 k0, +4.7 per cent below 0.03 k0: box S may be judged against the formula with
  that offset stated, box R only against route 3.
- A tanh-smoothed kink of width w e-folds changes P by -15 w^2 for k <= 3 k0 and oscillates up to +-0.43 per cent
  (w = 0.01) at 4-18 k0, -1.07 per cent at 22.5 k0: w = 0.005 is the card value.
- STOLAS's sigma_zeta = 0.095 (L760) equals the linear lattice sum over the sphere |n| <= 32 of box S (0.09542) to
  0.4 per cent; all 64^3 modes give 0.0979. Box S at 128^3 with noise_nmax2 = 1024 is STOLAS's mode set if its
  noise reached the shells 1 to 32 [JUDGEMENT of kb and mine, TO VERIFY: the end time is not printed].

Processor set at 32^3, release core-v0.12 (runs E-20261202-092814-8ccf310, -092917-e7142a2, -092921-c84f9f6,
-094138-7070f1c; readings E-20261202-103351-2d96586 and E-20261202-114333-6e20365 (reading A, the same numbers plus
box R and t = 3); JOURNAL entries 5-7, 11):
- Paired leg (NR power of R per shell over the realisation's own linear power, sampling-free): max 6.98e-3 at the
  top shell (|n|^2 = 64, 5.6 k0; the same at every step: a mesh term), at most 2.8e-4 (cfl 0.025) to 1.5e-3
  (cfl 0.1) for |n| <= 4, the largest at |n|^2 = 1 with alternating sign over the step ladder.
- Lockstep against my route-3 reference with the deck's table: 4.65e-5, 1.93e-6, 7.83e-8 for cfl 0.1, 0.05, 0.025
  (order 4.6). Box mean of phi against my background within 3.1e-7.
- Exact-formula leg (one seed): every shell inside 0.01 + 3/sqrt(M_n); chi^2 = 9.37 for 14 shells.
- Smoothing pair (w = 0.01 against 0.02 at cfl 0.025): the code's change of the shell power (+0.52 per cent at 2-3
  k0) equals the reference's to 1.9e-4 (7.1e-4 at |n|^2 = 1).
- Constraints: <|H|/[H]> 8.4e-13 before the kink, a spike at the crossing set by dt/w (6e-11 at dt/w = 0.49,
  1.0e-11 at 0.25, 8.9e-10 at 0.98), gone by t = 2; <|M|/[M]> up to 4.1e-3 at t = 3 for every step (a mesh term).
- Delta-N map on STOLAS's end surface (t = 5): sigma_zeta = 0.0733 (the k range of a 32^3 box: |n| <= 8), 1.00026 of
  the realisation's frozen linear sigma (1.0082 already at t = 3); no power outside the injected modes (6e-16 of the
  variance), skewness 0.033. Statistics beyond first order rest on the second-order completion of the kicks (decision 0069), not in
  these runs.
- Box R: the first run (R32_w02_c05) used box S's table (H off by 0.358 per cent, JOURNAL entry 6); box R results
  from the reruns R32b in section 4b.

### 4b. Box R (k0 = 16 fundamentals; 0.0625-0.5 k0 at 32^3), runs E-20261202-104928-a55b75d (cfl 0.05) and
E-20261202-104948-88f5d6a (cfl 0.025), to t = 6; conditioning run E-20261202-112012-5b9bf42; JOURNAL entries 8, 10

- Lockstep against route 3: 1.9e-6 (cfl 0.05), 7.8e-8 (cfl 0.025); background H within 2e-14.
- Paired leg: +3.5 per cent at |n|^2 = 1 (0.0625 k0), +1.3, +0.9, +0.4 per cent at |n|^2 = 2, 3, 4 (cfl 0.05);
  +2.6, +0.9, +0.6, +0.4 per cent at cfl 0.025. Falls by 1.36 when the step is halved: the step is part of the cause,
  not all of it; the mesh was not varied in box R. Every shell carries the same -0.1 per cent offset at t = 4 (inside
  the USR phase), for both steps.
- Why only these shells: the late power of the shells near Starobinsky's dip (0.038 k0) is ill-conditioned with
  respect to the mode's velocity near the kink: d ln P / d(R'/R) = -379 (0.0625 k0), -65 (0.125 k0), -4 (0.5 k0) at
  0.2 e-folds before the kink, against O(1) for every shell of box S. The observed deviations correspond to one
  k-independent velocity error of about 1e-4 R [JUDGEMENT on the reading]. Its source is not identified.
- t = 6 is not the frozen state in box R (route 3: the power is still 16-29 per cent below its N* + 12 value; at
  N* + 8.5 within 2e-4): the card decks of box R stop at 8.5.
- 64^3 member S64_w02_c05 (box S, |n| <= 16, dt of S32_w02_c025; threaded processor build, 5 threads, 3447 s; run
  E-20261202-112149-a4a07f1, reading E-20261202-121930-bd96bc7, JOURNAL entries 9, 12): the paired deviation at the
  32^3 top shell falls 6.98e-3 -> 1.45e-4 (x48); the new top shell |n|^2 = 256 has 7.6e-3; the three lowest shells
  carry the same deviation on both meshes (-2.8e-4, -1.0e-4, +2.2e-4: a time-integration term of the shell crossing
  the window at the kink, dependent on dt and w); lockstep within 1.8e-7; Hamiltonian spike 1.01e-11 on both meshes;
  momentum residual not reduced (3.6e-3 against 4.1e-3 at t = 3; peak 9.4e-3): not a mesh term, source open.
  Delta-N map: sigma_zeta = 0.0854 for |n| <= 16, 1.00047 of the frozen linear sigma.
  The threaded build is run here as scouting (core: run in no test); 64^3 runs on one thread would take about 6 h.

## 5. How to rerun

From the worktree root, with the worktree's venv:

    harness/bin/nrpic-run submit --kind scouting --gate G3 --package tracks/E-stoch-inf/future/f4 --cores 1 \
      --purpose "..." -- bash -c 'OMP_NUM_THREADS=1 python3 tracks/E-stoch-inf/future/f4/scripts/test_f4ref.py; \
      OMP_NUM_THREADS=1 python3 tracks/E-stoch-inf/future/f4/scripts/ref_design.py "$NRPIC_RUN_DIR" --workers 1'
    python3 tracks/E-stoch-inf/future/f4/scripts/make_deck.py --box S --nx 32 --nmax2 64 --w 0.02 --cfl 0.05 \
      --tlim 5.0 --name S32_w02_c05 --out tracks/E-stoch-inf/future/f4/inputs
    harness/bin/nrpic-run submit ... --cores 5 -- bash -c 'MAXJ=5 bash tracks/E-stoch-inf/future/f4/scripts/run_list.sh \
      tracks/E-stoch-inf/future/f4/inputs/proc32.list'
    harness/bin/nrpic-run submit ... --cores 1 -- bash tracks/E-stoch-inf/future/f4/scripts/run_analysis.sh

    harness/bin/nrpic-run submit ... --cores 1 -- bash -c 'OMP_NUM_THREADS=1 python3 \
      tracks/E-stoch-inf/future/f4/scripts/sens.py "$NRPIC_RUN_DIR"'

(`run_analysis.sh` names the run directories; `f4_read.py --run DIR1,DIR2,... --names ... --decks
S32_w01_c025:S32_w01_c025b --out OUT` and `f4_zeta.py` with the same arguments, `--dump-index i` for another dump.)

## 6. Requests

- kb: (a) the time at which STOLAS's lattice stops in the Starobinsky case (which shells received noise: the
  sphere |n| <= 32, or all 64^3 modes) and the value of phi0, at lines of 2405.10692v2 or its code paper; the
  card comparison F4-c depends on it (CARDS.md, sigma over the two sets); (b) whether STOLAS's figure L728 bins
  include n < 4 (their "consistent for n >~ 4", L757). I did not fetch anything.
- core: none blocking for box S. For box R (not blocking now, before CARDS entry 4): the NR power of the shells
  near the dip departs from the code's own lockstep by a few per cent (section 4b), consistent with a velocity error of
  about 1e-4 R near the kink that falls only by 1.36 when the step is halved, and a uniform -0.1 per cent offset of
  every shell during the USR phase. Where could a k-independent difference between the mesh field and the lockstep
  mode enter near a jump of V' (the kick's background coefficients, the friction eps2 of the lockstep against the
  mesh's box mean, the R^NR combination)? The 128^3 card member (CARDS entry 5) is the mesh leg that would separate
  mesh from step. Cost note [VERIFIED in runs]: the release processor build takes 2.7 s per cycle at 32^3 with 64
  shells on one thread (run E-20261202-091317-dddb1e2); its threaded build 3.5 s per cycle at 64^3 with 256 shells on
  5 threads (run E-20261202-112149-a4a07f1).
- lead: CARDS.md (order, card-hours, disk, criteria; box R entry 5 before entry 4); the delta-N reader for F4-c
  must use the deck's table potential (`f4_zeta.TablePot`, the twin of the code's Hermite table), not a closed-form
  potential, and divide by the realisation's frozen linear sigma. A deck generator must take the table's code units
  from its own box (the R32_w02_c05 defect, JOURNAL entry 6; make_deck.py now refuses a mismatch).
