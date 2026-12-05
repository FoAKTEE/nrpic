# Horizon finder: what the stopping rule means, polishing iterations, the excision guard

Owner core. Release **core-v0.8** (branch `core/restart-finder`, batch 18, 2026-11-25,
merged into `core/nrpic` at b755cdcf; item 2 of `tracks/core/NEXT_SOURCE.md`). Ready to be
copied to `coord/INTERFACES/finder_stop.md` by the release clerk. Requests served: Track D
`finder-stopping-rule` (items 1 and 2) and `ah-excision-growth-guard` (items 1 to 3).
Evidence and every number: `tracks/core/JOURNAL-restart-finder.md` (entries 2, 6, 7, 9
and the outcomes after them); scripts `tracks/core/analysis/restart_finder/finder_test.py`,
`finder_probe.py`, `card_check.py`; deck `problems/tests/finder_polish.athinput`.
Executables of the release: `/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v08/` (READY
there); the branch's own `scratch/core/exe/core_restart-finder/` holds builds of the same
source.

## 1. Two options, both off when absent

```
<fastflow>
polish_iterations_<n> = N    # integer >= 0; absent or 0: as before
<particles>
ah_exc_max_growth = g        # real > 0; absent: 4
```

Both are read only when the input holds them: a run without them has the parameter dump
and every output of release core-v0.7 (byte regression, section 6). To set one on the
command line of a fresh start the input must declare it (`polish_iterations_0 = 0` is
"off"); from release core-v0.9 a run continued with `-r` may add it on the command line
(`restart_parameters.md`).

## 2. What the stopping rule of the finder is [VERIFIED by reading `z4c/fastflow.cpp`: `Find`, `InitialGuess`, `FastFlowLoop`]

Every search starts from a sphere: all coefficients of the surface above l = 0 are set
to zero, and the radius is the mean radius of the last accepted surface (`last_a0`,
kept in the restart file) or, the first time and after a failed search,
`initial_radius_<n>`; a horizon tied to a puncture (`use_puncture_<n>`, as
`puncture_setup` writes it) starts instead from the puncture mass (between m/2 and m).
The search repeats the flow step and ends, found, at the first iteration whose
irreducible mass differs from the iteration before by less than `mass_tol_<n>`: an
absolute change of the mass between two flow iterations, not an error of the mass.
Defaults: 1e-2 from the finder itself, 1e-5 times the puncture mass from
`puncture_setup`. Consequences:

- The shape of the reported surface has been rebuilt from a sphere by as many flow
  steps as the rule allowed. The reported mass lies several tolerances from the
  converged one: with `mass_tol` 1e-5 from 2 M outside the search ends after 48 to 50
  iterations 6.0e-5 to 6.8e-5 below the converged mass, on Track D's vacuum puncture at
  cells of M/8 (section 5, T5b) [VERIFIED].
- A run with such a tolerance can sit on a plateau and jump between plateaus (Track D:
  two plateaus 1.3e-4 apart at `mass_tol` 1e-5 [number of Track D, run
  D-20261124-172508-c847ee4, not recomputed here]; why it switches is not established).
- A converged mass needs either `mass_tol` at 1e-8 or below with `flow_iterations` of a
  few hundred or more (the tight rule: 129 iterations for 1e-9 on that puncture), or the
  new option.

`<fastflow> polish_iterations_<n> = N`: after the mass rule is first met the flow goes
on for N iterations, and the surface is accepted at the first iteration after them at
which the mass rule holds again. A flow that is still moving when the polishing ends
goes on, and the search ends not found at `flow_iterations_<n>` (reason 6 of the status
file); N at or above `flow_iterations_<n>` is refused at start-up. The other failure
checks of the loop stay active during the polishing. With N = 0 the rule is the old
one. Use it with the tolerance of `puncture_setup` (1e-5 m) or a smaller one, not with
the finder's default of 1e-2: a mass change below 1e-2 per iteration is not convergence
(section 5, T5a). Recommended: `polish_iterations_<n> = 100`, `flow_iterations_<n> =
400` or more.

A first form of the option accepted the surface at the end of the polishing whatever
the flow was doing; in the first 2 M of a puncture, while its horizon jumps outwards, it
wrote surfaces with a residual of 0.12 to 1.5 as found (run
core-20261125-135110-7966158, journal entry 14). It was replaced before publication.

A rule on the residual (column 9) was not added: the residual of an accepted surface
depends on the cells, on the angular grid and on the slice: 1.3e-3 to 1.9e-2 on the
puncture of `problems/tests/finder_polish.athinput` in its first 2 M (that run) and
7e-9 on Track D's puncture at late times [their number], both at cells of M/8. No
single threshold serves both.

**The summary file repeats itself when a search fails.**
`<base>.horizon_summary_<n>.txt` gets a line at every search; when the search is not
found the line holds the values of the last accepted surface again (a constant mass
over several lines is the sign). Whether a search was found, why not, and how many
flow iterations it took are in `<base>.horizon_status_<n>.txt`, written with
`<fastflow> diagnostics = true` (columns: cycle, time, found, reason, flow iterations,
area, mass of the last surface evaluated, ...). A tool that reads horizon masses to
1e-4 reads the status file too [VERIFIED by reading `FastFlow::Write` and by that run].

Columns of the summary file: column 1, headed "iter", is the stage of the integrator at
which the finder is called (4 with rk4 at every search), neither the cycle nor the
number of flow iterations; column 9 ("hrms") is the area mean of the
squared expansion of the accepted surface; column 12 is the smallest coordinate radius.

**"Found" does not mean a vanishing expansion** (added 2026-11-28 after Track F's
question `finder-found-flag-and-branches`) [VERIFIED by reading `FastFlowLoop` and
`SurfaceIntegrals`, identical in core-v0.5 and core-v0.8]. Column 10 of the status file
(`mean_expansion`) and column 10 of the summary file (`hmean`) are the surface
**integral** of the expansion, sum of dA H, not its mean: a length; divide by the area
16 pi m^2 for the mean. Found (column 3 = 1, reason 0) means only: the mass rule above,
finite area and integral, |integral| <= `hmean_tol_<n>`, mean radius > 0, mass > 1e-10.
`hmean_tol_<n>` is 100 when absent, and it is an abort test applied at every flow
iteration (reason 3), not an acceptance test: a small value stops searches whose first
iterations are far from the horizon. Track F saw surfaces "found" with |integral| up to
23.7 at area masses about one (a mean expansion of about 0.47). The acceptance test on
the expansion is `trapped_tol_<n>` of release core-v0.9 (`finder_box.md`, section 3:
rms(H) times area mass, column 16); without it, read column 10 / (16 pi m) as a screen
(the mean H times m, a lower bound of the rms one).

**A search happens only between `start_time_<n>` and `stop_time_<n>`** (added
2026-11-28, decision 0049 item 3, Track C `finder-start-stop-defaults`) [VERIFIED by
reading `z4c/fastflow.cpp` lines 177 to 179, 482, 576, 771 at ad54460e, identical in
core-v0.8]. When absent they are the largest double and -1, so the finder never searches:
the summary file has its header only, and no status file is written even with
`diagnostics = true`. `puncture_setup = true` sets 0 and 1e30 for each puncture's
horizon; every other deck that uses the finder (`nrpic_cf` without `puncture_setup`,
`nrpic_cosmo`) names both, for example `start_time_0 = 0.0`, `stop_time_0 = 1.0e30`
(`finder_box.md`, section 0; Track C's runs C-20261128-021146-0f3b8f2 without them and
C-20261128-021714-46cc308 with them).

**Angular resolution** [numbers of Track D, runs D-20261124-130935-fdca920 and
D-20261124-140606-286a302; not recomputed by core]: with the grid of `puncture_setup`
(`ntheta = 16`, `lmax = 8`) the mass of a puncture horizon at r about 2.2 M is 1.80e-4
to 1.85e-4 below that of `ntheta = 32`, `lmax = 16`, the same at cells of M/4, M/8 and
M/16: an offset of the angular truncation that cancels in differences taken on one
grid and does not cancel against an exact mass. A track that reads a horizon mass to
1e-4 (Track A's threshold scan, Track F's punctures) states its angular grid or uses
the finer one.

## 3. The guard on horizon excision [VERIFIED by reading `particles/nrpic.cpp`, `NrpicPush`]

With `<particles> ah_exc_factor = f > 0` a particle inside f times the smallest
coordinate radius of a found horizon is removed (reason 3 of `<base>.removed.bin`). A
horizon is used for this only while

    smallest radius < ah_exc_max_growth x initial_radius_<n>     (4 x when absent)

so that a search that ends on a spurious large surface cannot empty a cluster.
`initial_radius_<n>` is the input value (1 when absent), also for a horizon tied to a
puncture, whose search does not start from it. The consequence that Track D met (run
D-20261121-203150-15f2bad, `initial_radius_0 = 0.8`): a black hole that grows past four
times that radius loses its horizon excision for good, and its matter is then removed
by the lapse rule further in. Remedies: `ah_exc_max_growth` above the growth expected (the guard radius is then
`ah_exc_max_growth x initial_radius`), or, as before, a larger `initial_radius_<n>`
(Track D's run ES-FLK, 1.6). The guard is relative to the radius of the input, not to
the last accepted radius: a guard that follows the surface would let a search
that creeps outwards take the cluster after all [JUDGEMENT; not implemented]. After a
restart the rule waits for the first successful search of the continued run (the radius
is not in the restart file), as before.

## 4. What `<base>.z4c.user.hst` integrates near a hole [VERIFIED by reading `outputs/history.cpp`, `LoadZ4cHistoryData`]

The nine columns after time and step are sums over all cells of the mesh of cell volume
times sqrt(det gamma) times: C^2, H^2, M^2, Z^2, M_x^2, M_y^2, M_z^2, Theta^2, and 1 (the
proper volume). A cell enters only if its conformal factor chi is at or above `<z4c>
excise_chi` (0.0625 when absent): cells with chi below that, the region around a
puncture, are left out of every column, the volume included. chi = 0.0625 lies inside
the horizon of a puncture, so the norms include the cells between that cut and the
horizon, where the constraints are largest: near a hole the columns measure mostly that
shell and not the exterior. For constraint norms outside a horizon use the region
diagnostic (`<particles> region_dcycle`, `cosmo_amr.md`) or a mesh dump.

## 5. Tests (processors; registered runs, outputs under `scratch/core/<run id>/`)

**T5a, the first 2 M of a puncture** (run core-20261125-141832-01d4aee, judgement and
figure again in core-20261125-144217-15cea77; `finder_test.py`; deck
`problems/tests/finder_polish.athinput`: mass 1, finest cells M/8, finder every four
cycles, 16 searches; final threaded build, two threads). Between t = 0.5 and 1.1 M the
horizon of this deck jumps from a smallest radius of 0.465 M to 0.61 M, and at t = 1.75
and 1.875 the flow does not settle below 1e-5: a hard case, chosen because it is short.

| Rule | Searches found, of 16 | Flow iterations of a found search | Mass against the tight rule where both are found |
|---|---|---|---|
| tight: `mass_tol` 1e-9, 4000 iterations allowed | 10 | 19 to 53 | reference |
| `mass_tol` 1e-5, `polish_iterations` 100 | 10, the same ten | 107 to 112 | within 6.3e-8 |
| `mass_tol` 1e-5 (rule of `puncture_setup`, as in core-v0.7) | 12 | 7 to 12; 220 and 53 at the two extra ones | within 2.3e-5 at the ten |
| `mass_tol` 1e-2, `polish_iterations` 100 | 16 | 102 to 105 | within 6.3e-8 at the ten |
| `mass_tol` 1e-2 (default of the finder) | 16 | 2 | 7e-4 to 5.4e-2 off |

What the table says: with the tolerance of `puncture_setup` the option makes the
accepted masses those of the tight rule and accepts nothing unconverged; it gives up at
the six searches where the tight rule gives up too (iteration limit), two of which the
mass rule alone accepts (t = 0.75, a surface 9.8e-3 off its neighbours in mass; t =
1.875, a surface on the trend). With the finder's default tolerance the option accepts
unconverged surfaces during the jump (residual 0.12, 1.5, 0.5 at t = 0.625, 0.75,
0.875, written as found): do not combine it with 1e-2. One prediction failed: I
expected the tight rule and the polished 1e-5 rule to be found at every search after
the jump; they are not at t = 1.75 and 1.875 (journal entry 17). Without the option
every output equals release core-v0.7 byte for byte (8 files).
Figure: `fig_finder_test.png` of run core-20261125-144217-15cea77.

**T5b, a settled puncture** (Track D's V-1L, vacuum, cells M/8; each restart dump
continued for one cycle with four searches on the grid of the run, ntheta 16, lmax 8;
`finder_probe.py`). First form of the rule, eleven dumps from t = 100 to 500 M, run
core-20261125-131950-1fb387d:

| Search | Iterations | Mass against the tight rule, eleven dumps |
|---|---|---|
| tight rule: `mass_tol` 1e-9, from 1 M | 129 | reference (1.000979 to 1.000997) |
| `mass_tol` 1e-2, 100 polishing iterations, from the stored radius | 102 | +5.9e-9 to +6.3e-9 |
| the same from 2 M outside | 102 | -3.4e-8 to -4.5e-8 |
| `mass_tol` 1e-5 from 2 M outside (Track D's production rule) | 48 to 50 | -6.0e-5 to -6.8e-5 |

The mass of the tight rule itself moves by 1.8e-5 from dump to dump: that is the
slice, and the polished search follows it. Figure: `fig_finder_probe.png` of the run.
The published (corrected) rule with the recommended setting on four of the dumps:
section 6.

**T6, the guard** (same deck and runs as T5a; 2000 test particles falling in,
`ah_exc_factor = 0.8`): without the option, and with `ah_exc_max_growth = 4.0` written
out, 237 particles are removed inside the horizon and every output file is the same
byte for byte; with `ah_exc_max_growth = 0.4` (guard radius 0.4 M, inside the horizon of
0.465 to 0.633 M) none is removed inside the horizon.

**Cost** (processors, two threads, the mesh of T5a): 7.7 ms per flow iteration (462.7 s
with 24 312 iterations against 290.7 s with 1963), 6.4 ms from the polished run; 100
polishing iterations cost about 0.7 s per search, where a cycle of that deck costs
4.5 s. On a card: not measured yet (section 6).

**Byte regression** with no new option set: 75 of 75 items identical to release
core-v0.7 (final serial build, run core-20261125-142602-33f4005).

## 6. The published rule on Track D's dumps; what is open

Run core-20261125-144142-5858c3d (final threaded build, four of the dumps of T5b,
t = 100, 250, 400, 500 M; prediction P18, held):

| Search | Iterations | Mass against the tight rule, four dumps |
|---|---|---|
| `mass_tol` 1e-5, 100 polishing iterations, from the stored radius | 102 to 111 | +6.0e-9 to +6.3e-9 |
| the same from 2 M outside | 148 to 150 | +6.0e-9 to +6.1e-9 |
| `mass_tol` 1e-2, 100 polishing iterations, from 2 M outside | 102 | -3.4e-8 to -4.5e-8 |

Found at every dump. Figure: `fig_finder_probe.png` of the run.

**On a card** (card build of source 01d4aeeb, run core-20261126-070946-7971fde, shared-queue
entry q0049, job 5364; judged by run core-20261126-114747-a6f2385, journal entries 21 to 23;
the deck `problems/tests/finder_polish.athinput`, 16 searches in 2 M, ntheta 16):

| Rule | Card against processors (same deck, same particles) | Wall time on the card |
|---|---|---|
| `mass_tol` 1e-5, 100 polishing iterations | same searches found; masses within 2.2e-16 [VERIFIED] | 14.5 s (3489 flow iterations) |
| `mass_tol` 1e-9 (tight) | same searches found; masses within 3.3e-16 [VERIFIED] | 83.2 s (24 312) |
| `mass_tol` 1e-5 without polishing (the rule of `puncture_setup`) | **differs**: from the search after one that failed at its cap the masses differ by up to 8.8e-6, and at two of sixteen searches the card accepts a surface where the processors find none [VERIFIED] | 7.8 s (1437) |

Cost of polishing on a card: 3.3e-3 s per flow iteration on this grid (512 points), so 0.33 s
per search for 100 polishing iterations [VERIFIED, one run; cost per iteration scales with
the number of surface points, JUDGEMENT]. The polished search on the card is within 6.3e-8 of
the card's tight search at the ten searches where both are found.

What it means for users [JUDGEMENT, consistent with every number of the run, mechanism not
isolated]: without polishing, a card run and a processor run of the same deck can give
finder masses that differ beyond 1e-8 and even disagree on whether a horizon is found; with
100 polishing iterations (or a tight `mass_tol`) they agree to the last bits on this test.
Compare finder results between builds only with polishing on.

## 7. Not tested, not done

- A horizon that grows through the guard radius during a run (Track D's ES-FL at
  219.5 M with `ah_exc_max_growth` above 4; Track D's long card test of the guard, not run
  by core): the test here sets the guard radius inside the horizon from the start. The comparison is the same line of source evaluated at
  every step [JUDGEMENT]. Track D's deck to 240 M is a card run of Track D.
- Polishing with a moving puncture, a common horizon of a pair
  (`punc_pair_a_<n>`), a horizon in matter, several ranks, a periodic box.
- A stop on the residual (rejected, section 2); a guard relative to the last accepted
  radius (not implemented).
- The angular offset of section 2 is Track D's measurement, not repeated.

## 8. The angular grid of the finder: defaults, what they cost in mass, recommended values (batch 46, 2026-12-01; decision 0057 item 3)

**Defaults** [VERIFIED by reading `z4c/fastflow.cpp` lines 59-61]: `<fastflow> ntheta = 5`
(Gauss-Legendre points in theta; nphi = 2 ntheta, so 50 surface points) and `lmax = 4`. Both
are global to every horizon of a run, not per horizon. Many decks of the program set them
(the Oppenheimer-Snyder deck ntheta 16, lmax 8; Track D's V-1L the same); a deck without
them gets 5 and 4.

**Test FG** (run core-20261201-125949-0be431b, `tracks/core/analysis/finder_grid/grid_probe.py`,
release threaded build `core_nrpic_v10/athena_cpu_omp`; prediction and outcome in
`tracks/core/JOURNAL.md`, 2026-12-01): Track D's settled vacuum puncture V-1L (mass 1, cells
M/8, dumps at 100 and 500 M), one polished search per grid (mass_tol 1e-5, 100 polishing
iterations), centred and with the finder's centre 0.25 M off the puncture:

| (ntheta, lmax) | surface points | area mass, centred (100 M / 500 M) | minus (17,16) |
|---|---|---|---|
| (5, 4) default | 50 | 0.995262 / 0.995253 | -5.8e-3 |
| (9, 8) | 162 | 1.000079 / 1.000070 | -9.5e-4 |
| (13, 12) | 338 | 1.000820 / 1.000811 | -2.1e-4 |
| (17, 16) | 578 | 1.001032 / 1.001023 | 0 |

The surface is the same at every grid (mean radius 2.178377 at 500 M, equal to 1e-7); its
area is not (49.789 at (5,4), 50.368 at (17,16)): the default grid under-counts the area of a
round, converged, centred horizon by 1.15 per cent, i.e. the mass by 0.58 per cent
[VERIFIED for this case]. Where in the source that happens is not yet read [TO VERIFY:
`integrals[iarea]`, near line 1696]. Moving the finder's centre by 0.25 M adds 5e-4 at the
default grid and 7e-6 at (17,16). At M/8 the default-grid error is about five times the mesh
error (the converged-grid mass is 1.0010) and of the other sign. Track C's case (0.886 to
0.977 from (5,4) to (17,16), runs C-20261129-085915-d16e623, C-20261129-090225-d2723cc) is
larger because its surfaces did not converge (reason 7) and are resolved by fewer cells
[JUDGEMENT]; the vacuum number is a lower bound on the grid part.

**Track C's collapsed core, converged surfaces** (added in batch 48, 2026-12-01, from Track
C's message of 13:21Z; Track C's runs, not re-run by core): G3A-60 at 340 M on mesh A (M/8),
`flow = shear`, mass_tol 1e-5, polishing, start scan, trapped_tol 0.05, ntheta = lmax + 1
(runs C-20261129-085915-d16e623, -090225-d2723cc, C-20261201-125625-4f54979,
-130613-5c0c582): area mass 0.8859 (lmax 4), 0.9417 (8), 0.9662 (12), 0.9773 (16), 0.9860
(20), 0.9933 (24), 0.9982 (28, found), 1.0006 (32, found), 1.0023 (36, found), against an
ADM mass of the same slice in shells at 100-200 M of 1.0012 (run C-20261201-125719-05de10b).
So on a horizon of mean coordinate radius 1.0 to 1.4 M at M/8 **the default grid under-reads
by about 11 per cent**, (17,16) by about 2 per cent, and **lmax about 32 is needed for 2e-3**.
The vacuum recommendation (17,16) is therefore a floor, not a rule: decision 0059 item 1
gives a collapsed cluster the grid its track finds converged (Track C: 33 and 32). Cost on a
card at (33,32), scaled from section 5 by the number of points (2 x 33^2 = 2178 against 512)
[JUDGEMENT, not timed]: about 1.4e-2 s per flow iteration, about 1.4 s for a search of 100
iterations; a search every 2 M is a small part of a run whose cycle costs 0.1 s or more and
whose step is 1e-2 M or less (one search per 200 cycles or more). Open (Track C's item 2,
not investigated by core): on mesh B (M/16 inside 1.95 M) the shear flow ends with reason 6
at every lmax >= 8 where lmax 4 converges.

**Recommended values** for every horizon mass that enters a result:
```
<fastflow>
ntheta = 17
lmax   = 16
```
and, as decision 0057 item 3 asks, one offline repeat from a restart file on a finer grid
(ntheta 21, lmax 20): continue the restart file for one cycle with `fastflow/ntheta=21
fastflow/lmax=20 fastflow/find_every=1` on the command line (`grid_probe.py` does this for
four grids). State the grid with every mass. With (13,12) the mass is 2.1e-4 below (17,16)
on this case; with (9,8) 9.5e-4; with the default 5.8e-3.

**Cost.** On a card, 3.3e-3 s per flow iteration at 512 points (section 5); scaling with the
number of points [JUDGEMENT], (17,16) costs about 3.7e-3 s per iteration, about 0.4 s for a
polished search of about 100 iterations, 11.6 times the points of the default. On processors
the search was not separable from reading the restart file in FG (306 s per case, 195 s of
it reading 2.6 GB). In a run with `find_every` 16 or more the finder stays a small part of
the step; a run that searches every cycle should be timed first.

**For the README of the next release** (text for `scratch/core/exe/core_nrpic_v11/READY`):
"Horizon finder grid: the defaults `<fastflow> ntheta = 5, lmax = 4` under-count the area
mass of a converged, centred Schwarzschild horizon by 0.58 per cent at cells M/8 (run
core-20261201-125949-0be431b; (9,8): 0.095 per cent, (13,12): 0.021 per cent, against (17,16)).
Set `ntheta = 17, lmax = 16` in every deck whose horizon mass enters a result, state the grid
with the mass, and repeat the mass once offline from a restart file on (21,20).
`interfaces/finder_stop.md` section 8."

## 9. Start-up warning when the finder's angular grid is not the deck's (package tracks-acf, batch 62; decision 0059 item 1; branch `core/tracks-acf`; release core-v0.13)

`FastFlow::FastFlow` (first horizon, rank 0) prints one line to the log, `### WARNING
fastflow: the angular grid of the horizon finder is not the deck's: ntheta = N (...), lmax =
L (...) ...`, when `ntheta` or `lmax` of `<fastflow>` was not set in the deck (the finder's
own values 5 and 4, values a problem generator sets, as `puncture_setup` of `nrpic_cf` does
[seen in `problems/tests/finder_polish.athinput`: 16 and 8], or such values carried by a
restart file) AND the grid is below ntheta 17, lmax 16. No default is changed, no output
but the log changes; the line holds none of the words by which the byte regression picks
log lines. How "not the deck's" is known: a value the code added carries the comment
"Default value added at run time" in the parameter dump, also after a restart; the
constructor reads the dump.
Tests (puncture deck with a `<fastflow>` block; run core-20261202-113643-d613eaa): deck without the keys: one line; both keys in the deck: none; only `ntheta = 17` in the deck: one; two horizons: one; a restart of the first: one; a restart of the second: none; a restart of the first with 17 and 16 on the command line: none. Byte
regression run core-20261202-121135-156e029 on the final build, 75 of 75 items identical with release core-v0.12 (before the rewording of the warning: core-20261202-112132-473b42e, the same). Not tested on a card (K4 of the card check).
