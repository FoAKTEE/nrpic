# F8 card entries proposed to the lead (helpers do not enter them)

State 2026-12-02: **no entry yet; enter after P1.** The flat-well start cannot run on release
core-v0.12 (DESIGN.md section 6: the homogeneous momentum leaves its free decay by a few 1e-10 code
units and the run becomes non-finite); the tilted well (candidate b) runs: at 32^3 its exits follow the
one-patch reference within 0.013 and its metric stays perturbative (run E-20261202-094306-79229b0,
reading E-20261202-100138-68ca4b2). The entries below are for the tilted deck, with their criteria.
Total if all run: 1.2 card-hours, about 5 GB of disk. This replaces the 5.4 card-hours of PLAN.md F8 (128^3 x 64 + 256^3 x 4), which was sized before the colour of the noise and
the sigma = 1 gradients were measured (T5, T7) and would buy a null result of GR at a precision the
physics does not need (section 2: delta rho/rho <= 1e-8 in the box).

## Precondition (all on processors, no card)

P0. HELD for candidate (b) at 32^3 (JOURNAL entry 7): T01 finite to t = 5, lockstep Pi_b within 3.5
    per cent of the attractor while the background is in the well, exits within 0.013 of R1, rms delta
    K/K <= 4.6e-9 (criterion F8-b0 of DESIGN.md section 8).
P1. A 64^3 processor rehearsal of the chosen deck (one seed, 1 core, about 1 hour): F8-b0 again and
    the exit fraction against the tilted R1 within +-0.1 at N = 1, 2, 3.

## Entries (after P0 and P1)

| Label | Deck | Command (arguments of `nrpic-run submit`, via `nrpic-queue add`) | Card-h | Disk | Prediction |
|---|---|---|---|---|---|
| E-f8-128 | `inputs/tilt/` deck made at 128^3 (`make_deck.py --n 128 --tilt 3.376e-7 --y0 0.1`), seeds 20261210..20261225 on the command line (`job/rng_seed=`), `dump_vars = phi, Pi, K` at t = 1, 2, 3, 5 only (`dump_dt` replaced by four dumps: run with `time/tlim` chained or `dump_dt = 1.0` and keep t = 1, 2, 3, 5) | `--kind production --gate G3 --launcher batch --list <16-line list> --gpu-hours 0.6` | 0.5 (16 x 0.03: 255 steps of 128^3 at dt = 0.0196 against G3's 0.06 card-h for about 850 steps; rounded up) | 16 x 4 dumps x 3 vars x 16.8 MB = 3.2 GB | F8-b1 and F8-b2 of DESIGN.md section 8 against the tilted R1 (1e5 patches); rms delta K/K <= 1e-7 (F8-b3) |
| E-f8-256 | the same deck at 256^3, one seed | `--kind production --gate G3 --launcher batch --gpu-hours 0.8` | 0.6 (about 450 steps at 256^3: 0.52-0.71 card-h for 1701 steps of the paper decks, scaled, plus synthesis of 4096 shells) | 4 dumps x 3 vars x 134 MB = 1.6 GB | exit fraction within the 128^3 scatter at N = 1, 2, 3, 5 (box-size leg; the noise interval grows from 3.47 to 4.16 e-folds, so the survival at the end falls as the tilted R1 says) |
| reserve | preemption, one rerun | | 0.1 | | |

Priority 5 (no gate package waits for F8). Mirror members are not needed: the well is not symmetric.

## What these entries can and cannot show (decision 0069)

Can: the box's exit statistics and one-point zeta per cell against the lattice-noise one-patch
reference at stated precision (a null test of GR and gradients at sigma = 0.1), the spatial field of exit
times. The metric kicks scale with eps1 of the background (about 6e-14 on the tilt's attractor), so the
dependence on the second-order completion of the kicks is predicted negligible; the paired run of
decision 0069 item 2(c) (option on and off at the same draws) checks that when the option is released,
on one 128^3 seed (0.06 card-h, not budgeted here). Cannot: anything about black holes, the exact
Markovian tail rate at s = 5 (T7: the box's noise colour changes it by a factor of 2.9), anything at
sigma = 1 called a stochastic-delta-N comparison.
