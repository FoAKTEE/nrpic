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
| `scripts/f4_read.py` | reading of the runs: R^NR per injected mode (the extraction of repro/figs dumppass.py), paired leg against the realisation's own linear field, lockstep against f4ref, background, constraints; figures `fig_f4_paired`, `fig_f4_ref`, `fig_f4_step`, `fig_f4_con` |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/` | tables `table_w0p01.txt`, `table_w0p02.txt`; mode files `modes_<box>_<w>_n<nmax2>.txt`; decks `S32_*`, `R32_*`, `S64_w02_c05` with their `.json` (background numbers); lists `smoke.list`, `proc32.list` |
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

(filled from the registered runs: journal entries 3 and 4)

## 5. How to rerun

From the worktree root, with the worktree's venv:

    harness/bin/nrpic-run submit --kind scouting --gate G3 --package tracks/E-stoch-inf/future/f4 --cores 1 \
      --purpose "..." -- bash -c 'OMP_NUM_THREADS=1 python3 tracks/E-stoch-inf/future/f4/scripts/test_f4ref.py; \
      OMP_NUM_THREADS=1 python3 tracks/E-stoch-inf/future/f4/scripts/ref_design.py "$NRPIC_RUN_DIR" --workers 1'
    python3 tracks/E-stoch-inf/future/f4/scripts/make_deck.py --box S --nx 32 --nmax2 64 --w 0.02 --cfl 0.05 \
      --tlim 5.0 --name S32_w02_c05 --out tracks/E-stoch-inf/future/f4/inputs
    harness/bin/nrpic-run submit ... --cores 5 -- bash -c 'MAXJ=5 bash tracks/E-stoch-inf/future/f4/scripts/run_list.sh \
      tracks/E-stoch-inf/future/f4/inputs/proc32.list'
    harness/bin/nrpic-run submit ... --cores 1 -- bash -c 'python3 tracks/E-stoch-inf/future/f4/scripts/f4_read.py \
      --run <proc run dir> --names S32_w02_c10,S32_w02_c05,S32_w02_c025,S32_w01_c025,R32_w02_c05 \
      --decks S32_w01_c025:S32_w01_c025b --out "$NRPIC_RUN_DIR"'

## 6. Requests

- kb: (a) the time at which STOLAS's lattice stops in the Starobinsky case (which shells received noise: the
  sphere |n| <= 32, or all 64^3 modes) and the value of phi0, at lines of 2405.10692v2 or its code paper; the
  card comparison F4-c depends on it (CARDS.md, sigma over the two sets); (b) whether STOLAS's figure L728 bins
  include n < 4 (their "consistent for n >~ 4", L757). I did not fetch anything.
- core: none blocking. Note for core [JUDGEMENT]: the processor build costs 2.7 s per cycle at 32^3 with 64
  shells (1.2e4 zone-cycles per second, run E-20261202-091317-dddb1e2), so 64^3 decks are card-only in practice.
- lead: CARDS.md (order, card-hours, disk, criteria); the delta-N reader for F4-c must use the deck's table
  potential (f4ref.Potential twin), not a closed-form potential.
