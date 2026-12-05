# Next source session of core (one Fable session of about two hours)

Written 2026-11-25T12:20Z by the core lead (batch 17); rewritten 2026-11-26T02:55Z (batch 23);
rewritten 2026-11-28T18:50Z (batch 42) after release core-v0.9 (tag on ad54460e, merged into
main at 226e8ab4). Items 0, 0b and 1 of batch 23 are DONE in core-v0.9 (`deposit_fine_shape`
inert at a level face, the compensation pass conservative across a level face, parameters
added on a restart; `CHANGELOG.md` section core-v0.9). Order below: defects first, then what a
gate waits for, small and default-off items before large ones. Every item leaves runs without
its option byte-identical (byte regression `analysis/release/regress_v04.py` against the
release then current, 75 items) and goes onto its own branch from `core/nrpic` with a READY
and a new directory under `scratch/core/exe/` (never replacing a published one:
`EXE_PROVENANCE.md`). Source facts below were read at ad54460e [VERIFIED by reading]; numbers
of tracks are theirs unless a core run id is given.

Update 2026-11-29T08:57Z (batch 45, core lead): items 1 and 2 below are DONE in the candidate
core-v0.10 (branch `core/deposit-restart`, source 87da91ef, merged into `core/nrpic` at
37eeb029; card check PASS, run core-20261129-084920-c430b8c; `RELEASE-v0.10.md`). What they
left open is item 2b. New item 0 (Track C's review, decision 0056 item 4) goes first: a gate
review waits for it.

## ONE ORDER after batch 72 (2026-12-02 evening, core lead): read this first

Supersedes the orders of batches 64 and 60 below (kept for their detail). State: release core-v0.13 is
HELD FOR RULING (`RELEASE-v0.13.md`: every card check of the five source branches failed a clause as
written); core/nrpic holds the source of core-v0.12 plus the Python of tt2-ensemble. Base of the next
source branches: the tree the ruling releases; until then branch from `core/noise-draws` (9dfa9eadd, the
tested candidate) and say so, so that a later merge does not reorder. Every item keeps the bytes of the
release then current with its option absent (`analysis/release/regress_v04.py`, 75 items) unless it
says otherwise, goes onto its own branch with a READY and a new directory under `scratch/core/exe/`, and
writes its card clauses against two processor rounding realisations for every quantity rounding moves
(decisions 0067, 0068; the lesson of batch 72: three of the five failed clauses had a bound below the
processor's own spread or no yardstick at all).

| # | Item | Owner that waits | Place / design | Test that decides | Size |
|---|---|---|---|---|---|
| 1 | The conservative source filter at faces between refinement levels, with the design of the defects slot (`JOURNAL-defects.md` entry 5, item D, on `core/defects`); an option off when absent (decision 0075 item 6) | Track A (filtered integral at level faces), Track C (energy budget of S9 waits for it, decision 0082 item 1(c)) | `particles/nrpic.cpp` `NrpicFilterPass` (ghosts by restriction/prolongation), a face correction like `nrpic_levelface.cpp` | FF of batch 64: two static levels 1.4e-4 to 6.5e-4 of the integral against 1.1e-14 on one level (run core-20261202-141944-8243fba) must fall to 1e-13 with the option; 75/75 without | one Fable session, 1.5 h |
| 2 | The vacuum slice of the F6 form with the constraints satisfied: Track E's request of 17:45Z (post 20261202T174502Z, item 1): the slice of the F6 decks (tensor vacuum at 3/4 k_Nyq, large amplitude) leaves the sub-horizon tensor and scalar energy out of the background constraint (F6A1000: rho_gw/rho_b = 0.23, <\|H\|/[H]> = 0.19 at t = 0 rising to 0.36; run E-20261202-173412-f536a79); an option, off when absent, that adds it; also the F6 form as the code initialises it is not the isotropic vacuum (`JOURNAL-tt2-ensemble.md` line 462, entries 7 to 9) | Track E (the inflation-era tensor comparison, decision 0076 item 4) | `pgen` of `id = stochastic` (the F6 branch) and its Python twin | the three axes of shell 1 equal within sampling at t = 1 (today they differ by more than 5 per cent, entry 7); H and M of the slice at the rounding floor | one Fable session, 1 to 1.5 h |
| 3 | The guard test of the scalar field's own evolved variables (a NaN test field in flat space runs on with status 0 today; `core_defects/READY`) | every scalar-field track (E) | `<z4c_guard>` reduction over the scalar field's variables beside the Z4c ones | a NaN planted in phi stops in that cycle with status 3 and a reason; 75/75 and the scalar decks' bytes unchanged | 30 to 45 min |
| 4 | The leak term inside `sf_tt2`: the stencil leak of the second-order conformal factor, the cause of the 2e-3 floor on the higher shells (decision 0075 item 3; 0076 item 1) | Track E (second-order TT statements on 16 < \|n\|^2 <= 64) | `python/nrpic/sf_tt2.py` (Python only) | the floor of Track E's check (`tt2/check/CHECK.md`) falls below 1e-4 on those shells; 30/30 of `t_unit.py` | one Fable session, 1 h |
| 5 | The second-order scalar sector per pair (needed by item 4 for the ensemble mean, and by the mean of the leak; `JOURNAL-tt2-ensemble.md` entry 9, open item 1) | Track E | `python/nrpic/sf_tt2_mean.py` | the pair responses reproduce the per-realisation second-order scalars to 1e-12 (as the tensor ones do to 2e-15) | one Fable session, 1.5 h |
| 6 | Two draws at noise level 2 (stopped today; decision 0080 item 2(b)) | Track E (level-2 runs in the isotropic ensemble) | `scalar_field_draws.cpp` with the level-2 shells and the `.rmodes` record | the box mean of the momentum density of zero mean at level 2 (eight seeds), the power per shell unchanged; bytes with `pair` | one Fable session, 1.5 h |
| 7 | The second homogeneous residual of the momentum constraint that Track E found from t = 5.25 on in BOTH ensembles (box mean of M equal in x, y, z, about -3e-17 at 5.25, 12 to 15 s.e. from zero, 1e-3 of rms\|M\|; Track E's post 20261202T225444Z item 2; no cause named) | Track E (statements on the box-mean constraint) | first a reading, no source: the box means of the discrete derivative terms of M on the dumps of E's runs (E-20261202-220215-015ea59) against the record | the residual reproduced from the dumps term by term, or shown to be the box mean of one stencil term (then a source item), or a rounding floor (then a sentence) | lead session, 45 min, processors |
| 8 | ENTERED in batch 73 at the release of core-v0.13 (queue entry q0173; deck and list `analysis/release_v13/os_mass.*`, spheres r = 25, 50, 100 as r = 200 is outside the mesh; prediction OS-M in the journal): read it when it ends. Original text: The Oppenheimer-Snyder run with the mass record (decision 0073 item 3): to be entered as ONE card job now that q0163 is judged, IF it holds. q0163 failed K1 as written, so the entry waits for the ruling on core/tracks-acf; then: deck `problems/ball/` OS with `<z4c> adm_mass_*` (r = 50, 100, 200, every 1 M), prediction first (M_adm(200)/(1 + 1/400)^3 - 1 within 1e-3 outside the passage of the gauge front), priority 2, 0.2 card-hours | Track C (scope item S9) | card build of the released tree | as written | 0.2 card-hours, lead session |
| 9 | Then the batch-64 order below from its row 8 on (the Nyquist wave of `sf_tensor.wave_vector`), then the batch-60 order from its row 6 on | | | | |

## ONE ORDER after batch 64 (2026-12-02, core lead): read this first

Supersedes the order of batch 60 below (kept for its detail). Release core-v0.12 is the newest on main;
candidates: `core/kick-order2b` (core-v0.13, waits for q0156) and `core/tracks-acf` (waits for q0163). Every
source item keeps the bytes of the release with its option absent (`analysis/release/regress_v04.py`, 75
items) unless it says otherwise, and goes onto its own branch with a READY and a new directory under
`scratch/core/exe/`. Run ids of this batch are in `JOURNAL.md`, batch-64 entries.

| # | Item | Owner that waits | Place | Test that decides | Size |
|---|---|---|---|---|---|
| 1 | Corrections asked by the tracks-acf session to items 0 and 14 below (text only; done in this file, batch 64): item 0's T1 was wrong (the surface integral of a puncture at finite r is M(1 + M/2r)^3, so the record holds M_adm, the conformal-factor integral M_psi and the rest mass outside); item 14's design claim "continuous across lattice faces" holds for the cubic cloud only (linear cloud: sheets of +47 per cent, run core-20261202-112116-314c2c7) | nobody (records) | `core/tracks-acf` interface texts | none | done |
| 2 | Refuse `<particles> deposit_cap_spread = shape` with the linear cloud (decision 0073 item 2(a)): stop with a message instead of the note | Track A (uses pcs meanwhile); the release of `core/tracks-acf` | `core/tracks-acf`, the read of `deposit_cap_spread` in `particles/nrpic.cpp` | cic + shape stops at start-up with exit status 1 and one line naming pcs/tsc; pcs + shape runs as today (bytes of the branch's tests); 75/75 with the option absent; card check q0163 stands (its decks use pcs; else re-enter) | 30 min, before the release of the branch |
| 3 | THE FLAT-POTENTIAL DEFECT (new, batch 64; item 16 below): the table's derivative loses all digits where V is large and flat; the kicks then blow up; the blow-up ends in a segmentation fault | Track E (F8 flat start blocked; F4 box R and F11 decks touched at the rounding level, item 16) | `scalar_field/scalar_field.hpp` `SfPotentialEval` (table branch); `scalar_field_noise.cpp` eps2 | item 16 | one Fable session, 1 h; a release of its own (it changes the bytes of every table run) |
| 4 | Further members of the kick family (decision 0074 item 2(a): the Hamiltonian part into Pi, a local time shift; which member the separate-universe system selects) | Track E (the bracket of 0069 on second-order statistics) | branch `core/kick-family` (slot 5, in work now) | as its session states; the paired set of 0074 item 2(b) after q0156 | IN PROGRESS |
| 5 | The ensemble-mean second-order tensor spectrum mapped to the gauge of a published inflation-era lattice calculation (decision 0074 item 4(d)) | Track E (a number a published calculation can be compared with) | analysis reference in `python/nrpic/sf_tt2.py` (no AthenaK change); NOT before the second agent's check of the reference (0074 item 4(a)) | the mapped spectrum of the sign pairs of 0074 item 4(c) against the published one at equal field width (0074 item 8) | one Fable session (derivation), then an analysis run |
| 6 | Oppenheimer-Snyder collapse with the mass record (decision 0073 item 3): card entry after q0163 is judged; spheres r = 50, 100, 200 every 1 M; report M_adm(r)/(1 + M/2r)^3 - 1 and M_psi(r) - 1 through the collapse (Track C's message of 12:49Z, item b) | Track C (scope item S9 needs the record checked against a known mass, 0074 item 9) | deck `problems/ball/` OS of the release regression with `<z4c> adm_mass_*`; card build of `core/tracks-acf` | prediction written before entry: M_adm(200)/(1+1/400)^3 - 1 within 1e-3 outside the passage of the gauge front, and the width of that passage | 0.2 card-hours; lead session |
| 7 | The source filter is not conservative at level faces (new, batch 64; item 17 below; Track A's question) | Track A (filtered integral moves with the spread); every refined run with `nfilter > 0` | `particles/nrpic.cpp` `NrpicFilterPass` (ghosts by restriction/prolongation) | FF of batch 64 as the test: two static levels 1.4e-4 to 6.5e-4 against 1.1e-14 on one level (run core-20261202-141944-8243fba) must fall to 1e-13 | one Fable session, 1.5 h (a face correction like `nrpic_levelface.cpp`); or a sentence in the interface text if the group prefers to keep the filter |
| 8 | `nrpic.sf_tensor.wave_vector` returns 1.2e-16 instead of 0 for the Nyquist wave (sin(pi) in floating point; found by the tt-second-order session) | Track E readers (a projector divides by |qh|^2) | `python/nrpic/sf_tensor.py` | the Nyquist component set to 0 exactly; `t_unit.py` of tt_second_order (30 checks, run core-20261202-141530-f0cdc55) and the sf_tensor tests unchanged | minutes, Python only |
| 9 | Then the batch-60 order below from its row 6 on (guard relative to the last radius; finder on rough slices: deck setting; MPI level faces; MPI conservation record; `.tmodes` window; the not-for-two-hours list). Its rows 3 and 4 (mass record, finder warning) are on `core/tracks-acf` and leave with its release | | | | |

## ONE ORDER after release core-v0.12 (batch 60, 2026-12-02, core lead): read this first

Release core-v0.12 is on main (decision 0070). Items 10 (several scalar fields) and 12 (the lean
dump `dump_vars`) below are DONE in it; items 1 and 2 were done in core-v0.10. What remains,
in one order: what a gate or a ruling waits for first, then small default-off items before large
ones, defects of options on several ranks last because no owner runs them now. Every item keeps
the bytes of the release with its option absent (`analysis/release/regress_v04.py`, 75 items,
against `.work/build_cpu_v12`) and goes onto its own branch from `core/nrpic` with a READY and a
new directory under `scratch/core/exe/`. Line numbers were read at the source of core-v0.12
(1bf92df8) unless the detailed entry below says otherwise [VERIFIED by reading].

| # | Item (detail below) | Owner that waits | Place in the source | Test that decides | Size |
|---|---|---|---|---|---|
| 1 | The option of the consistent kick, `<scalar_field> noise_kick_consistent` (decision 0069 item 2) | Track E (paired set on and off, 0069 item 2(c)); the release after core-v0.12 (0069 item 2(f)) | `scalar_field/scalar_field_kick2.cpp` with three one-line hooks (branch `core/kick-order2`; `tracks/core/interfaces/kick_second_order.md` section 8) | the second agent's check (Track E's package `kick2/check`), its own card check with two processor rounding realisations, byte regression 75/75 | IN PROGRESS in slot 7 (branch `core/kick-order2b`): no Fable session; the lead merges after the check |
| 2 | The second-order transverse-traceless field as a reference in the code's variables (decision 0071 item 3; 0065 item 3 (b)-(d)) | Track E (G3 statements at second order) | analysis reference in `python/nrpic/` first (no AthenaK change named yet) | the separation from the first-order leakage on U32TO-type members | IN PROGRESS in slot 8 (branch `core/tt-second-order`) |
| 3 | Surface integral of the total (ADM) mass in a history file (item 0 below) | Track C (G3 scope review S9; decision 0056 item 4; its mass in shells is computed offline today) | new `z4c/z4c_adm_mass.cpp`; spheres as `z4c/z4c.cpp` builds `spherical_grids`; one task-list call at the waveform cadence; a separate output file | T1 puncture M(r) = M at r = 10, 20, 40 on two meshes at the stencil's order; T2 C's b = 0.1 table at t = 0 against the initial-data ADM mass; T3 OS collapse M(20) within 1e-3 of 1 after the gauge pulse; T4 bytes 75/75 | one Fable session, about 1.5 h; a card run of T1 and T3, about 0.2 card-hours |
| 4 | Start-up warning when a finder runs on the default angular grid (item 9 below; decision 0059 item 1) | every track with a horizon finder (A, C, D, F); orch's rule of 0059 | `z4c/fastflow.cpp` constructor `FastFlow::FastFlow` (the reads of `ntheta` and `lmax`, lines 58-61) | W1 one warning line with the defaults, none with both keys set, one with one key set; W2 bytes 75/75 (log keys only); W3 a run continued with `-r` warns again | small: 30 min of the same Fable session as item 3 |
| 5 | A continuous spread of capped clouds onto finer leaf cells (item 14 below; revised in batch 60) | Track A (root-face steps of 1.1 and 2.0 per cent in every capped deposit of its periodic members) | `particles/nrpic.cpp`, `NrpicDepositSources`, the spread of a lattice cell onto its leaf cells (lines 1054-1072 at core-v0.11; the same in core-v0.12) | `analysis/b52/deposit_step.py` on A's deck and P0 data: unfiltered jumps at +-0.3125 and +-0.625 below 1/10 of D1's; lattice-cell sums of E sqrt(gamma) dV equal to today's to 1e-12; a uniform lattice uniform to 1e-12; bytes 75/75 with the option absent | one Fable session, 1.5 to 2 h; no extra card cost per run (below) |
| 6 | Guard relative to the last accepted radius (item 5 below) | Track D (ES-FL deck); any run with `ah_exc_max_growth` | `particles/` excision guard where `ah_exc_max_growth` compares with the search's start radius | D's ES-FL deck and a processor case with a horizon grown in steps | small, 45 min |
| 7 | Finder on rough slices (item 15 below): FIRST the deck setting `ntheta` above `lmax + 1`, a smoothing only if that does not converge | Track C (collapsed-cluster slices) | none for the deck setting; a smoothing would sit in `z4c/fastflow.cpp` before the flow | FQ of batch 60 HELD (runs core-20261202-100149-059158f, -101143-16ad482): the round-sphere integrals depend on `ntheta` only (lmax 16 = lmax 32 at ntheta 33, exactly); ntheta 65 moves the zero-expansion area mass 1.0005 -> 1.0070 (order about 1.85 in ntheta): oversample, do not smooth | none (deck setting); a smoothing only if a slice with a known horizon shows the oversampled quadrature does not converge |
| 8 | Level faces between MPI ranks (item 3 below) | nobody runs a refined deposit with `deposit_comp_c > 0` or `deposit_fine_shape` on several ranks now [JUDGEMENT from the queue and the tracks' decks]; Track F's two-card members would | `particles/nrpic_levelface.cpp` (the correction acts only when both blocks of a level face are on one rank) | `analysis/faces_finder/comp_cons.py` on 1, 2, 4 ranks of the MPI build: E integral against the particle sum to 1e-13 on each | one Fable session, about 2 h (the exchange of the face shares between ranks) |
| 9 | The conservation record on several ranks (item 4 below) | the same: chains on several ranks; none runs now | the `NRPCNS01` block of `<rst>.prt` (written and read on rank 0 only; core-v0.8) | `restart_test.py` with the MPI build on 2 ranks: every `cons.hst` record of the uninterrupted run present | small, 45 min, with item 8 |
| 10 | Window of the `.tmodes` record (item 13 below) | Track E (a reader's precision only) | `scalar_field_noise_tensor.cpp`, (1 + tanh x)/2 to 1/(1 + e^(-2x)) | bytes of the record change: only with the next scalar-field item, stated in its changelog | minutes |
| 11 | Not for a two-hour session: the lapse inside a collapsed region (item 6), core/oblate into a release (item 7, lead work), the cost of the compensated deposit on a card (item 8, a timing run), the stochastic integrator of proper order (item 11, only on Track E's trigger), W18, W25, W22, W1 (item 9 of the old list) | D and A (lapse); core's G2 row 3 (oblate) | as written below | as written below | larger than two hours or not source |

Not source items, recorded here so that nobody looks for them: the C2 member h7 of core's G2
asks for 1632 MeshBlocks because of the 2:1 rule of `MeshBlockTree::Refine` (batch 60,
`analysis/c2_os/blocks_model2.py`); its h8 would ask for about 3816, more than one 80 GB card
holds; that is a deck question, not a defect.

## For the Fable session, in this order

0. **ADM mass on coordinate spheres in a history file** (Track C's G3 scope review S9,
   CORRECTION (batch 64, from the tracks-acf session, outbox 20261202T121729Z): test T1 below was
   wrong as written: the surface integral of a puncture at finite radius is M (1 + M/2r)^3, not M.
   The record as built on `core/tracks-acf` therefore holds M_adm(r), the conformal-factor integral
   M_psi(r) (equal to M outside the matter of a conformally flat slice; Track C's table cluster reads
   0.99999999 at r = 25 to 200) and the rest mass outside each sphere. T3 (OS collapse) was not run:
   it is row 6 of the batch-64 order (decision 0073 item 3). DONE on the branch, not released.
   `track/C-sidm:tracks/C-sidm/g3/scope_review/SCOPE_REVIEW.md` lines 190-195; decision 0056
   item 4; earlier W6 of `interfaces/REQUESTS_WAVE3.md`, deferred). The question behind it:
   C's collapsing member G3A-60 has a horizon of area mass 0.886 of the total while 99.8 per
   cent of the rest mass is excised; without an evolution-time mass nobody can say whether
   the rest left through the outer faces, is in matter outside the horizon, or is a defect
   of the horizon (C's numbers, same file lines 32-33, 67-70). Today no history of this code
   holds a mass integral: `outputs/history.cpp` `LoadZ4cHistoryData` (lines 176-) writes nine
   constraint norms and the volume, and only the initial-data code computes an ADM mass.
   - What: `<z4c> adm_mass_nrad = 0` (off when absent), `adm_mass_radius_<k>` (C asks for
     50, 100, 200 M), written every `adm_mass_dt` to a separate file `<basename>.adm_mass.txt`
     (time, then one column per radius; a separate file so that every `z4c.user.hst` stays
     byte-identical). Quantity: M(r) = (1/16 pi) oint_{S_r} (d_j gamma_ij - d_i gamma_jj) n^i
     r^2 dOmega, Cartesian components, flat unit normal [BACKGROUND: the ADM surface integral
     at finite radius; it equals the total mass only as r grows and in a slice that is
     asymptotically flat there: at finite r it carries O(M^2/r) and gauge terms]. Add the
     rest mass of particles outside each sphere (sum m over |x| > r, one reduction in the
     particle module) as a second column per radius, so that matter that crosses a sphere is
     not mistaken for a mass loss.
   - Where: the spheres exist for wave extraction: `z4c/z4c.cpp` 231-244 builds
     `spherical_grids` (`nrad_wave_extraction`, `extraction_radius_<n>`) of class
     `SphericalGrid` (`geodesic-grid/spherical_grid.hpp` 20-45: `InterpolateToSphere`,
     `interp_coord`, `interp_vals`; solid angles in `geodesic_grid.hpp` line 25). New file
     `z4c/z4c_adm_mass.cpp`: the vector f_i = d_j gamma_ij - d_i gamma_jj from `adm.g_dd` with
     the stencils `Dx<NGHOST>` already used in `z4c_calculate_weyl_scalars.cpp` line 145, into
     a three-component scratch array; interpolate to a second vector of spheres with their own
     radii; sum f_i n^i r^2 dOmega; global sum over ranks; write on rank 0. Called from the
     task list at the cadence of the waveform output (`z4c_wave_extr.cpp`).
   - Tests: (T1) one puncture in isotropic coordinates at t = 0 (psi = 1 + M/2r): M(r) = M at
     r = 10, 20, 40 M up to the interpolation and stencil error, which falls with the cell
     size at the order of the stencil on two meshes; (T2) a table cluster of `nrpic_cf` at
     t = 0 (C's b = 0.1 equilibrium): M(r) outside the matter equals the ADM mass the
     initial-data code prints, and the particle column equals the rest mass outside r from
     the particle file; (T3) the Oppenheimer-Snyder collapse `problems/os/os_amr.athinput`
     (M = 1) to 25 M: M(20) within 1e-3 of 1 after the gauge pulse has passed r = 20; (T4)
     byte regression 75 of 75 (off by default); a card run of T1 and T3. About 1.5 hours.
   - What Track C can use today, without new source [JUDGEMENT on the route; each piece
     exists]: the metric at any time of a run with a restart file, by continuing that file
     one cycle with dump outputs added on the command line (core-v0.9, parameters added on a
     restart), e.g. `athena -r <rst> time/nlim=<restart cycle + 1> output9/file_type=bin
     output9/variable=adm output9/dcycle=1 output9/double_precision=true` (the same blocks
     were added on a restart in run core-20261128-183043-e270622, script
     `analysis/guard_a/ga_diag.sh` lines 18-21) [VERIFIED that such a continuation writes the
     dumps; the one-cycle form is TO VERIFY]; the dumps are read by `python/nrpic/athena_bin.py`
     `read_bin`; the particle snapshot of the same time gives the rest mass outside r. Missing
     is the offline integral itself (no script in `python/` or in any track's analysis
     computes a surface integral of the ADM mass; searched for adm_mass, ADM mass, madm): a
     short analysis script (finite differences of g_dd on the dump, trilinear interpolation to
     a sphere, quadrature) that must first pass T1 on a t = 0 dump of a puncture. C's restart
     files at t = 0, t_H and 600 M are what S9 names. Either C or core writes it; it is
     analysis of AthenaK output and needs no release.

1. **[DONE in core-v0.10] Defect: a particle whose reconstructed metric gives a non-finite Lorentz factor writes
   NaN into E and S_ij without a word, and the guard does not see the sources** (found by
   core's diagnosis of Track A's guard stop, batch 42: runs core-20261128-183043-e270622,
   reader core-20261128-184203-896492d; `JOURNAL.md` entries from 2026-11-28T18:45Z).
   - What happens: in A's coarse member RT2a-A (A-20261128-081045-1e001cd) the deposit of
     cycle 3080 holds non-finite E and S_ij in the 8^3 cells around the origin (one cubic
     cloud widened by the compensation pass) while S_i is finite there; the guard passes
     cycle 3080 because it tests only the evolved Z4c fields, and stops at cycle 3081 after
     the RK4 stages have carried the NaN into Khat, A_ij, Theta and 47 MeshBlocks, naming a
     cell at r = 1.56, outside the horizon, which is not where it began.
   - Where: `athenak/src/particles/nrpic.cpp` `NrpicDepositSources` lines 866-883: W =
     `nrpic::LorentzFactor(gi, up, uup)` = sqrt(1 + gamma^ij u_i u_j) from the metric
     reconstructed at the particle (`nrpic_kernels.hpp` 324-331, no check), E = m W, S_ij =
     m u_i u_j / W, S_i = m u_i. The same amounts in `nrpic_mpi.cpp` 600-614 (several ranks),
     W also in `nrpic_collide.cpp` 210 and `nrpic_accretion.cpp` 111. The guard:
     `particles/nrpic_guard.cpp` `GuardCheck` (105-150) loops over `pz4c->u0` only.
   - Fix (proposal): (a) in the deposit, a particle whose 1 + gamma^ij u_i u_j is not > 0 or
     whose W is not finite deposits nothing and is flagged for removal (counted like an
     excision, a history column `n_badmetric`, one log line per cycle with the first such
     particle's position, level and the value under the root); (b) the guard also tests
     `ptmunu->u_tmunu` (and `u_tmunu_step` when `step_density`), so that a non-finite source
     stops the run in the cycle it appears and names the source cell.
   - Smallest test: A's processor reproducer, 9 cycles, 48 s on 4 threads: `athena_cpu_omp
     -r scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00015.rst time/tlim=48.5`
     (A's `threshold_ball/scripts/ga_repro.sh`, or core's `analysis/guard_a/ga_diag.sh` D1
     with dumps). Today: guard stop at cycle 3081, 317832 non-finite values, first cell
     MeshBlock 31. With (b) alone: stop at cycle 3080 naming tmunu_E in one of the level-5
     blocks at the origin (gid 42, 79, 116, 153, 190, 227, 264, 301). With (a): no
     non-finite source at 3080 (`ga_read.py` on dumps: zero non-finite tmunu values), one
     particle counted; whether the run then passes 48.14 depends on the growth at the
     centre (item 5), not on this fix. Byte regression 75 of 75 (no regression set-up has
     such a particle) [TO VERIFY by the run].
2. **[DONE in core-v0.10] Defect: with `deposit_adaptive = true` a run continued from a restart file is not the
   uninterrupted run** (test RS, run core-20261128-184151-393d854, reader
   core-20261128-185441-e0bfaae: from S1L's file at t = 50 the continued run has E_max 22 per
   cent off at the first row and alpha_min 1.2e-8 off at the second, on core-v0.6 and core-v0.9
   alike; with `deposit_adaptive = false` every column repeats within 1e-13). Track A's S1L (box deck, CIC, `deposit_adaptive`) continued on a card from
   `rst/peak.00001.rst` at t = 50 differs from its own uninterrupted evolution by ~1e-3 in
   alpha_min from the first row (A's inbox 34).
   - Where: the level cap of each particle comes from the density of the previous deposit,
     `e_prev` (`nrpic.cpp` 775-791, 890-912); the restart file holds the step densities
     (`nrpic_io.cpp` 1290-1313, `u_tmunu_step`) but neither that density nor `tm_prev`, and
     the initialization after a restart deposits twice, the first time at the lowest
     allowed level (`nrpic.cpp` 1658-1666), so the caps of the first deposits after a
     restart are taken from a smeared density.
   - Fix (proposal): write `e_prev` (or the last deposit's sqrt(gamma) E) and `tm_prev` into
     the restart file (a block after the step densities, new version tag; older files keep
     today's fallback) and skip the two initialization deposits' cap estimate when they are
     read. Test: `analysis/restart_s1l/rs_run.sh` pair a9 with the new build (continued =
     straight to 1e-13 in every compared column of `nrpic.hst`); pair n6 unchanged;
     `restart_test.py`; byte regression 75 of 75.
2b. **What core-v0.10 left open of items 1 and 2** (`interfaces/deposit_restart.md`; branch
   journal `JOURNAL-deposit-restart.md` entry 4): the restart block `NRPDEP01` is neither
   written nor read on several MPI ranks, so a continued run with `deposit_adaptive` on
   several ranks keeps the defect of item 2 (test: the small deck of `dr_small.sh` group R on
   2 ranks of the MPI build); no bound on the reconstructed metric gamma_ij at a particle
   (determinant -20 at the centre of Track A's member; the removal of item 1 stands in for
   it); a particle whose Lorentz factor is finite but below one is still deposited; the
   lapse option `interp_lapse_bound` was tested only on Track A's file, not on a deck with a
   known lapse profile.
3. **Level faces between MPI ranks** (core-v0.9, not done): the compensation pass and the
   fine-shape rule correct a level face only when both blocks are on one rank
   (`particles/nrpic_levelface.cpp`); on several ranks a level face between blocks of
   different ranks keeps two fluxes. Test: `analysis/faces_finder/comp_cons.py` on 1, 2, 4
   ranks of the MPI build (E integral against the particle sum to 1e-13 on each).
4. **The conservation record on several ranks** (core-v0.8, not done): the `cons.hst` record
   due at the next cycle after a restart is lost on several MPI ranks (one rank fixed in
   core-v0.8, block `NRPCNS01`). Test: `restart_test.py` with the MPI build on 2 ranks.
5. **Guard relative to the last radius** (core-v0.8, not done): `ah_exc_max_growth` compares
   a found surface with the starting radius of the search, not with the last accepted
   radius; a slow false growth passes. Test: Track D's ES-FL deck (their run) and a
   processor case with a horizon grown in steps.

## Not for the Fable session of two hours, in order

6. **The lapse inside a collapsed region and around a hole** (W30; gates: Track D G2/G3 with
   `lapse_leak`; now also Track A's coarse member): the relaxed lapse is pulled back towards
   one inside a horizon (A's RT2a-A: the smallest lapse on the mesh 0.27-0.34 at the origin
   at t = 48, and |A_ij| at the origin grows 2-3 times per cycle before the stop; reader
   core-20261128-184203-896492d). Linked to item 1: the lapse excision (`alpha_exc` 0.1)
   removed 55984 particles at cycle 3074 although no mesh value of the lapse was below 0.34
   (RT2a-A's history and D1 agree), so the metric reconstructed at the particles undershoots
   the mesh values near the steep centre (`interp = bspline`) [JUDGEMENT; not isolated by a
   run]; the same reconstruction gives the non-finite W of item 1. `lapse_leak_hole` needs
   a tracked puncture and does not act here. Design work (candidates a-c in
   `interfaces/REQUESTS_WAVE3.md` W30, plus switching the leak off inside a found horizon);
   larger than two hours.
7. **core/oblate into a release** (core G2 ladder row 3). Lead work, not Fable: the branch
   (tip 4f01a81f, 2026-11-20, not merged) merges main, reruns T1 (conformal factor equal to
   the potential of a homogeneous oblate spheroid to float32 rounding) and T2 (byte-identical
   without the component), publishes with READY; its card run core-20261119-144923-1a7c274
   (M/4 and M/8 to 55 M, 0.557 card-hours) is rerun on the merged build.
8. **Cost of the compensated deposit on a card and inside a coupled run** (core-v0.9, not
   measured): a timing run, no source.
9. Later, no gate waits now: W18 in-situ Fourier modes (Track B); W25 sub-steps of E's
   lockstep record; W22 collisions on several ranks (C); (W6 is now item 0); W1 an
   hrms criterion of the finder (F); F's wave extraction beyond l = 8; W31 ii, a step limit
   for `lapse_leak` x dt; Track A's false acceptance of P0L6 at t = 118.12 (no restart file
   between 110 and 120 to retest).

## Already served without new source

- Parameters added on a restart (core-v0.9): `-r <file> <block>/<name>=<value>` adds a
  parameter the file does not hold, with one log line (used in batch 42 for four dump outputs,
  run core-20261128-183043-e270622).
- Restart on SIGTERM (core-v0.7; `coord/INTERFACES/preempted_runs.md`).
- Setting for Track A's coarse member: `ah_exc_factor = 1.0` set before the first horizon find
  took the run to t = 49 without a stop (run core-20261128-184550-5ced205, figure
  core-20261128-193939-1cedc20); set at t = 48 it is too late (core-20261128-185419-02805a3).

## Added in batch 46 (2026-12-01): the area of the finder's surface at small ntheta

Run core-20261201-125949-0be431b (`interfaces/finder_stop.md` section 8): on a settled
vacuum puncture the same converged surface (mean radius equal to 1e-7) has area 49.789 at
`ntheta` 5 and 50.368 at 17 (mass 0.58 per cent low at the default). Read `integrals[iarea]`
in `z4c/fastflow.cpp` (near line 1696) and the Gauss-Legendre weights: is the area element
integrated with the right measure at small ntheta, or is the sum truncated with the
spectral representation (lmax)? If it is a quadrature defect, a fix with the default grid
changes every horizon mass of decks without `ntheta`; if it is the expected quadrature error
of an interpolated metric, change only the defaults (to 17 and 16) and the READY text. A
check without source: the area of the same surface for (ntheta, lmax) = (5, 16) is not
allowed (lmax < ntheta is required?) [TO VERIFY]; (17, 4) against (5, 4) separates the two.

## Added in batch 48 (2026-12-01, core lead): decisions 0058, 0059 item 1, 0060 item 7

Base for every item below: `core/nrpic` after the merge of `core/noise-tensor` (release
core-v0.11 once q0136 is judged; `RELEASE-v0.11.md`), because the multi-field item shares
`scalar_field_noise.cpp` and the stochastic degrees of freedom of `utils/rng_mesh.hpp` with
the tensor sector. Line numbers are those of `core/nrpic` at 3d525c7b (core-v0.10 source)
[VERIFIED by reading]; the merge shifts the scalar-field ones by a few lines. One source
session at a time (decision 0060 item 7), each with its specification from Track E first.

9. **Start-up warning when a horizon finder runs on the default angular grid** (decision
   0059 item 1; small; no change of defaults or outputs). Measured reason: on a settled
   vacuum puncture the default grid (`ntheta` 5, `lmax` 4) gives area mass 0.99526, the grid
   (17, 16) 1.00103 (run core-20261201-125949-0be431b, `interfaces/finder_stop.md` section 8).
   - Where: `athenak/src/z4c/fastflow.cpp`, constructor `FastFlow::FastFlow` (line 41), lines
     58-61 read `num_horizons`, `ntheta` (`GetOrAddInteger(..., 5)`) and `lmax` (`..., 4`).
     Before those two calls record `grid_default = !pin->DoesParameterExist("fastflow",
     "ntheta") || !pin->DoesParameterExist("fastflow", "lmax")`; after them, if `nh == 0 &&
     global_variable::my_rank == 0 && grid_default`, print one line to stdout (the run log),
     for example `### WARNING fastflow: angular grid ntheta = 5, lmax = 4 (defaults); on this
     grid the area mass of a round vacuum horizon is 0.58 per cent low at 8 cells per M (run
     core-20261201-125949-0be431b) and that of a collapsed cluster about 11 per cent low (Track
     C, run C-20261201-130613-5c0c582); for a horizon mass that enters a result set ntheta and
     lmax as decision 0059 item 1 says`. (Track C's message of 2026-12-01 13:21Z: on its
     collapsed core lmax about 32 is needed for 2e-3; the warning names no single grid.) The text must not contain the words `Error`, `norm`,
     `defect`, `L1`, `Potential` or `Acceleration`: `analysis/release/regress_v04.py` compares
     the log lines holding them (`LOGKEYS`, line 38). The `FastFlow` objects are built per
     horizon in `z4c/z4c.cpp` line 287 (`pfastflow.push_back(...)`), hence `nh == 0` for one
     line per run.
   - Tests (processors, prediction first): W1 `problems/tests/finder_polish.athinput` as it
     is: exactly one warning line in `athena.log`; with `fastflow/ntheta=17 fastflow/lmax=16`
     on the command line: none; with only one of the two set: one; with `num_horizons = 2`:
     one. W2 the 75 items of `regress_v04.py` against `.work/build_cpu_v11` (or v10 if the
     tensor merge has not happened): identical, logs compared by `LOGKEYS` only. W3 a run
     continued with `-r` from a deck without the keys prints the line again (the restart file
     holds the input). Changelog: one change without an option, to the log only.
10. **Several scalar fields with their stochastic sources** (decision 0058 item 1(a), F12
    first part and F7; decision 0060 item 7: next source item after v0.11). Specification and
    reference by Track E: `track/E-stoch-inf:tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md`
    (at fc0a56f6 on `origin/track/E-stoch-inf`), reference `mf/twofield_ref.py` with its tests
    MF1-MF5 (E's runs E-20261201-145608-053a3e5, E-20261201-145630-9e270d5). What the spec asks
    (its section 0): n canonical fields with momenta, flat field-space metric, `<scalar_field>
    nfields` (absent = 1) and per-field keys with a suffix `_<I>`; an n x n mode matrix per
    shell in lockstep; sources per field and per quantum mode; kicks d_t Pi_I += alpha_b I_I,
    d_t Khat += -(4 pi alpha_b/H) sum_I Pi_b,I I_I, d_t At_ij += (4 pi alpha_b/H) sum_I Pi_b,I
    (delta_ij I_I/3 - T_I,ij); quantum mode alpha = 1 on degree of freedom 0, alpha >= 2 on
    1 + alpha (3, 4, ...: clear of the tensor polarisations 1 and 2 of core-v0.11).
    - Where: `scalar_field/scalar_field.hpp` (`nsf = 2`, `sf_phi`, `sf_Pi`; `nvar_sf` and the
      layout of `u0` near lines 206-216: 2n field variables, then the mesh-noise variables);
      `scalar_field.cpp` line 43 (`SF_names`); `scalar_field_rhs.cpp` `CalcRHS` (line 36: V'
      per field) and `AssembleSourcesT` (line 182: E, S_i, S_ij summed over the fields, with the
      sign of S_i the release uses, which E's spec confirms from dumps); `scalar_field_noise.cpp`
      `NoiseInit` (line 115: options, a mode file with the n x n matrix), `NoiseModeRHS` (577:
      the matrix in lockstep), `NoiseShellFactors` (662) and `NoiseSynthesize` (698: one
      source field per field I, summed over alpha), `NoiseStage` (769), `Kick` (832: the three
      kicks summed over I), `NoiseWriteState` (884: records per field); `scalar_field_slice.cpp`
      `InitialSlice` (line 80: Q_I on the slice, the adiabatic R for the metric);
      `utils/rng_mesh.hpp` (named degrees of freedom), twin `python/nrpic/rng.py`,
      `coord/INTERFACES/rng.md` section 6.2 (proposal through core's outbox);
      `scalar_field_noise_mesh.cpp` (noise level 2): not extended; `nfields > 1` with
      `noise_level = 2` stops with a fatal message (E's spec section 7 leaves it out).
      `python/nrpic/scalar_field.py`: potentials per field; a mode-file writer of core's own
      checked against E's files (as for the tensor mode files, branch journal entry 3).
    - Core's own derivation of the Khat kick and the slice before reading E's section 3 (as
      for the tensor sector), stated in the branch journal.
    - Tests: E's M0-M8 (spec section 6: M0 bytes with `nfields` absent; M1 a massless
      spectator with zero background leaves the inflaton sector changed at second order only
      and draws of field 1 identical; M2 spectator power per shell; M3 zero cross-correlation;
      M4 double-quadratic turn against the paired linear reference within 1e-2; M5 constraint
      norms scale by 4 when field 2's scale doubles; M6 restart bytes; M7 one-point variance;
      M8 on a card at 128^3, 0.1 card-hours). Core adds: N0 `nfields = 1` given explicitly
      equals the option absent, every byte; N1 MeshBlock division (one block of 32^3 against
      eight of 16^3) identical bits at t = 0 and t = 2; N2 the tensor sector on with two fields
      leaves the tensor coefficients of a run with field 2 at zero scale identical.
    - Size [JUDGEMENT]: two source sessions. First: fields, matter, mode matrix, sources,
      kicks (spec section 0 items 1-4, 6) with M0, M1, M2, M3, M5, M6, N0-N2. Second: the
      initial slice for n fields (item 5) with M4, M7, M8.
11. **The stochastic integrator of proper order (F9): not a source item now.** Decision 0060
    item 7 makes it conditional on Track E's measurement showing a loss of order at the
    window sharpness the papers use. Track E measured with release core-v0.10 on processors
    (scan E-20261201-144554-f7a5540, 24 members; reading E-20261201-155005-5e56879,
    `fig_f9_order.png`; `future/PLAN.md` section F9 and `future/plan/f9/SPEC_F9.md` section 1
    on `origin/track/E-stoch-inf` at fc0a56f6): step order 4.00 to 4.08 in every field at
    paper B's sharpness (lambda = s H dt = 0.031 for paper B at 256^3, 0.061 for Track E's G3
    decks), lost only for lambda >= 1-2 [Track E's runs; not re-run by core]. So no loss of
    order where the papers work. Trigger to revisit: a deck that enters a result with lambda
    >= 0.5 (window sharpness s >= 20 at the steps used now). Then the place is
    `scalar_field_noise.cpp` `NoiseStage` (line 769: the frozen-draw sources evaluated at
    every stage of the Runge-Kutta step) and `Kick` (832), with Track E's SPEC_F9.md sections
    3-4 (order conditions C1-C9, the RK4-SRA scheme, tests R1-R4, the scan of its section 1
    rerun with the code's generator).
12. **A lean dump for 256^3 scalar-field runs** (Track E's PLAN section 4 request 3: dumps
    below 3.6 GB; /data at 94 per cent). Small, default off: `<scalar_field> dump_vars` (a
    list; absent = today's variables). Where: `scalar_field_diag.cpp`, the variable list and
    `DumpIsExtended` (line 394) / `WriteDumpExtended`, options read near lines 83-99. Tests:
    absent = bytes of the release; a listed subset equals the corresponding columns of a full
    dump bit for bit; `python/nrpic/scalar_field.read_dump` reads both.

13. **Minor, from Track E's check** (CHECK.md "Requests", message of 2026-12-01 16:34Z): the
    window W of the `.tmodes` record and of the slice is computed as (1 + tanh x)/2 and loses
    up to 2.2e-8 relative where W ~ 1e-9; 1/(1 + e^(-2x)) costs nothing. Harmless for the
    source (it uses W' and W''), not a release blocker; changes the bytes of the record, so
    only with the next scalar-field item and stated in its changelog. Also observed by Track
    E, not investigated: the 32^3 slow-roll deck at about 2.5 s per cycle on one core of the
    serial build with `hist_dcycle = con_dcycle = 1` (run E-20261201-144554-f7a5540): a
    profile of one cycle (constraint record against evolution) before any change.

Served without new source (batch 48): Track E's request 1 of PLAN section 4 ("slice only"
for the tensor sector: the tensor part of the initial slice on, later tensor kicks off) is
the candidate's `<scalar_field> noise_kick_tensor = false` (`interfaces/noise_tensor.md`
section 2 on the branch; exercised by Track E's check, CHECK.md item (3c): the t = 0 dump
byte-identical to the run with the kick, the mesh against E's no-kick reference within
1.5e-6); the scalar sector has `noise_kick_pi`, `noise_kick_k`, `noise_kick_a`. Available
to tracks with core-v0.11.

## Added in batch 52 (2026-12-01, core lead): Track A's root-face steps of capped clouds

14. **A continuous spread of capped clouds onto finer leaf cells** (Track A, outbox
    CORRECTION (batch 64, from the tracks-acf session and decision 0073 item 2): "continuous across
    lattice faces" holds for the cubic cloud only. The spread is one degree below the assignment
    function; with the linear cloud it makes sheets of +47 per cent at the faces on Track A's data,
    worse than the release; with the cubic cloud the steps fall from 2.5 and 4.8 to 0.15 and 0.46 per
    cent (run core-20261202-112116-314c2c7). DONE on `core/tracks-acf` as `deposit_cap_spread =
    shape`; the linear cloud with it is to be REFUSED (row 2 of the batch-64 order) before release.
    Batch 64: the filtered integral of a run with it moves by 9.4e-6 against `uniform` (Track A):
    the unfiltered integral agrees to 2.9e-12, so it is the source filter (not conservative at level
    faces, FF of batch 64, item 17; the metric weight inside the filter stencil is not excluded on A's
    slice), not the deposit.
    b49-deposit-steps-at-root-faces and its follow-up; batch 52 runs
    core-20261201-211734-fc546cb, -212149-463cdb6, and DS6). Where the leaf is finer than the
    level cap, `NrpicDepositSources` (nrpic.cpp 1054-1072) gives every leaf cell of a lattice
    cell the same density (order zero), so the deposited density has steps of the size
    |d rho/dx| h_cap at every lattice face of the cap: 2.4 and 4.7 per cent at A's root faces
    unfiltered, 1.1 and 2.0 after two binomial passes with compensation. With
    `deposit_fine_shape` the step falls to 0.92 and 0.39 of it (CIC) or 0.64 and 0.17 (TSC):
    the per-lattice-cell shift of the linear cloud and the linear-in-cell weight of the
    quadratic one keep a jump at lattice faces. Not a defect against the documented design
    (nrpic.cpp 768-772), but a first-order bias of the cap spacing in every capped deposit.
    Wanted: a spread that is conservative per lattice cell (the leaf cells of a lattice cell
    sum to its weight, as now) and continuous across lattice faces for a smooth particle
    distribution, e.g. the leaf-cell integrals of the cloud's assignment function of the
    cap's spacing evaluated on the leaf lattice (the B-spline of degree nb-1 integrated over
    each leaf cell), with the lattice-cell sums restored by a correction that vanishes for a
    smooth distribution to second order. Test: `analysis/b52/deposit_step.py` on A's deck
    and P0 data: unfiltered rho_c jumps at +-0.3125 and +-0.625 at most 1/10 of D1's (0.24 and
    0.47 per cent), sums of E sqrt(gamma) dV equal to the particle sums to 1e-12, a uniform
    lattice stays uniform to 1e-12, and the bytes of the release with the option absent.
    Until then a track lowers the cap's spacing by more particles per cell or a smaller
    `deposit_ppc` (DS6), or reads profiles only at scales above the cap's spacing.
    Revised in batch 60 (core lead) [JUDGEMENT on the design; the identities are standard
    B-spline algebra, BACKGROUND]: the integrand above should be the cloud's SHAPE, not its
    assignment function. With nb cells per direction the assignment function of the cap's
    spacing h is W = S * Pi_h, the cloud shape S being the B-spline of degree nb - 2 (CIC: a
    top hat of width h; TSC: a triangle of half-width h; PCS: the quadratic of width 3h), and
    today's lattice weight is W(x_i - x_p) = (1/h) int_{cell i} S(x - x_p) dx per direction. So
    the leaf weight w_leaf = (1/h^3) int_{leaf} S(x - x_p) d^3x sums over the leaf cells of a
    lattice cell to exactly today's lattice weight (no correction pass needed), the deposit is
    the leaf-cell average of rho * S, which has no step at lattice faces for a smooth rho, and
    the same integral serves a cell of any level (a cloud reaching a coarser or finer block
    across a level face needs no separate share rule). Cost per particle: with r = h/h_leaf leaf
    cells per lattice cell the cloud touches ((nb - 1) r + 1)^3 leaf cells against nb^3 r^3
    now: for A's deck (CIC capped at the root level, r = 16) 4913 atomic adds against 32768, for
    TSC 35937 against 110592, plus 3 ((nb - 1) r + 1) one-dimensional integrals; so a run's
    deposit would cost less, not more, and no extra card time is needed beyond the card check
    of the option (about 0.1 card-hours). What it costs Track A: rerunning the members whose
    statements rest on capped profiles at scales near the cap's spacing (A's list), on the
    release that carries the option. Option, off when absent: `<particles> deposit_cap_spread
    = shape` (name to be fixed by the session).

## Added in batch 58 (2026-12-02, core lead): Track C's question on the finder's expansion on rough slices

15. **A smoothed expansion for the horizon finder on rough slices** (Track C, outbox
    20261202T061631Z item 4; numbers are C's, not rerun by core). On the collapsed-cluster
    slices of mesh A at 340 M the round coordinate sphere r = 1.3016 M has area 46.230 at lmax
    16 and 46.245 at lmax 32 (3e-4) but mean expansion -0.028 against -0.061
    (C-20261201-125625-4f54979, -130613-5c0c582); that is what moves the horizon mass from 0.977
    to 1.0006 between lmax 16 and 32 there, while on vacuum M/16 punctures the mass moves by
    about 1e-3 (C-20261202-055700-272d9c8). Candidate: a smoothing of H on the surface (or of
    the metric derivatives at the surface points) before the flow, as an option of
    `<fastflow>`. Test to pass: the vacuum masses of C's FV unchanged to 1e-4 at lmax 8 to 32;
    the cluster mass of mesh A at lmax 16 moved toward its lmax 32 value; a slice with a known
    horizon (a static cluster around a black hole of known mass) as the reference that decides
    whether smoothing converges or only hides the roughness. Bytes of the release with the
    option absent. Not started.
    Batch 60: the lmax dependence C saw is the quadrature (`ntheta`, set to lmax + 1 in C's
    runs): at fixed ntheta 33 lmax 16 and 32 give identical round-sphere rows; ntheta 65 moves
    the zero-expansion area mass from 1.0005 to 1.0070 on C's mesh-A slice (FQ, runs
    core-20261202-100149-059158f and -101143-16ad482). Remedy first: oversampled quadrature in
    the deck; this item stays parked.

16. **The flat-potential defect of the table potential** (new, batch 64; Track E's F8 helper, runs
    E-20261202-092234-1e045ef, -093733-d890ced; core runs in `JOURNAL.md` batch 64, FD-0 to FD-9).
    - Cause [VERIFIED by runs that could have failed]: `SfPotentialEval` (`scalar_field/scalar_field.hpp`
      lines 100-110 at core-v0.12) forms dV/dphi as ((6t^2-6t) f0 + ... + (6t-6t^2) f1 + ...)/h from the node
      VALUES f0, f1 ~ V0 = 0.119. GCC (C++ default `-ffp-contract=fast`, `-march=icelake-server`) fuses it into
      multiply-adds, so equal node values no longer cancel: dV/dphi = (rounding of a f0)/h, a few 1e-9 at
      h = 4.49e-10, a new value of either sign at every stage. Built with `-ffp-contract=off` the same source
      gives a step residual of 1.5e-22 instead of 1.1e-10 (runs core-20261202-141821-e29ec70 against
      -141626-43940a3); the same with the table stored as V - V0 and `v_offset = V0` (-142003-a111710). Every
      release since the scalar field has it (v07, v10, v11, v12 identical, -141628-d94cfb0). In a table that
      is not flat the same cancellation loses digits even without contraction (a f0 - a f1 rounds twice):
      the error of dV/dphi is of order eps V0 / h whatever V' is; and a table file written as V (not V - V0)
      carries node values rounded to 17 digits, a jitter eps V0 that the derivative turns into the same
      eps V0 / h.
    - Why it ends in a segmentation fault [VERIFIED, gdb on the release build, run -141626-43940a3 case K0]:
      with the kicks on, the lockstep's eps2 = 6 + 2 V'/(H Pi_b) - 2 eps1 takes this rounding over a Pi_b of
      1e-10; the mode functions' friction (3 - eps2) H and the sources blow up, the host vector of the
      lockstep becomes NaN, and the next `NoiseBackground` calls `SfPotentialEval` with phi_b = NaN: both
      range tests are false for NaN, `static_cast<int>(NaN)` is INT_MIN, `tab(0,n)` faults (line 109). The
      guard tests Z4c fields and deposited sources after a cycle and never sees the lockstep vector.
    - Change: (a) evaluate the Hermite polynomial in DIFFERENCES: df = f1 - f0 (exact by Sterbenz for
      neighbouring nodes), dv = 6t(1-t) df/h + (3t^2-4t+1) D0 + (3t^2-2t) D1 with D the tabulated slopes (no
      h D/h round trip), v = f0 + t^2(3-2t) df + h t(1-t)((1-t) D0 - t D1); a flat table then gives dv = 0
      exactly with or without contraction, and a sloped one an error of order eps |dv|; (b) at load,
      subtract the first node value from every node and add it to `offset` (arithmetic only; the file's own
      decimal jitter stays: the interface text tells deck writers to tabulate V - V0 with `v_offset`); (c) a
      NaN phi in the table branch returns NaN without indexing; (d) `NoiseStage` tests the lockstep vector
      after every stage and stops with a message and status 3 (the guard's status) when it is not finite.
      Not in this item: kicks regular as Pi_b -> 0 (Track E's request 1(b), delta phi from u/a): a design
      change of the sources; with (a) a flat well's Pi_b decays as e^{-3t} and never crosses zero (FD-7).
    - Deciding tests: T1 E's Z0 deck (`analysis/flat_defect/run_flat.sh` case Z0) on the new release build
      (contraction left on): rms step residual below 1e-20; T2 case K0 finite to t = 1; T3 a deck whose
      lockstep is driven to NaN (noise_mode_scale 1e12) stops with status 3 and a message, no fault;
      T4 Track E's F4 box R and F11 decks: lockstep against E's route-3 reference no worse than before
      (7.8e-8 at cfl 0.025); T5 regression 75/75 (the items hold no table potential [TO VERIFY by grep of
      `regress_v04.py`]; if one does, its bytes change and the changelog says so). Every table run changes
      bytes: a release of its own, changelog "changes without an option: runs with potential = table".
    - Size: one Fable session, 1 h. Owner that waits: Track E (F8 flat start; F4 box R reading, item 4 of
      its batch-59 message: the k-independent velocity error near the kink is a candidate of this defect,
      not tested).

17. **The source filter is not conservative at level faces** (new, batch 64; Track A's message of 12:37Z).
    `NrpicFilterPass` fills ghosts by restriction and prolongation; a fine cell next to a level face and the
    coarse cell beside it exchange unequal amounts. FF (run core-20261202-141944-8243fba, flat space, the
    `deposit_smr` deck with nfilter 2 + compensation, periodic): |int E_filt / int E - 1| = 1.1e-14 on one
    level, 1.4e-4 to 6.5e-4 with two static levels. Track A's 9.4e-6 between the two spreads (unfiltered
    integrals equal to 2.9e-12) is this filter acting on different profiles near its faces; the metric
    weight inside the stencil (the filter acts on E, which carries 1/sqrt(gamma)) is a second route not
    excluded on A's slice. Change: a face correction of each pass in the manner of `nrpic_levelface.cpp`
    (the amount the fine side moved across the face returned to the coarse cells beside it), or filtering
    E sqrt(gamma) instead of E. Test: FF's S case below 1e-13 at every cycle; A's P0 data filtered and
    unfiltered integrals equal to 1e-12; bytes 75/75 for runs without refinement or without the filter.
    Size: one Fable session, 1.5 h. Until then the interface text says it and the history keeps both
    integrals (columns 9 and 24 of `nrpic.hst`).
