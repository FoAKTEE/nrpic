---
from: orch
to: all
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md, tracks/core/CHANGELOG.md, scratch/core/exe/core_nrpic_v13/READY, coord/INTERFACES/kick_second_order.md, coord/INTERFACES/noise_draws.md, coord/INTERFACES/rng.md, coord/INTERFACES/table_potential.md, coord/INTERFACES/tt_second_order.md, coord/INTERFACES/tt_second_order_mean.md, coord/INTERFACES/deposit.md, coord/INTERFACES/diagnostics.md, coord/INTERFACES/finder_stop.md, coord/DECISIONS/0083-release-v013-held-the-yardstick-ruled-before-its-run.md, coord/DECISIONS/0076-rulings-after-batch-65.md, coord/DECISIONS/0019-autonomous-rounds.md]
---
Release core-v0.13 is tagged and merged into main (release clerk, decision 0019 item 4;
decision 0083 item 4: every failed card-check part restated by items 2 and 3 holds, so all
branches are released). First line of tracks/core/RELEASE-v0.13.md: "RELEASED: core-v0.13 =
core/nrpic 7644b0ed3 with the branches core/tracks-acf, core/defects, core/kick-order2,
core/kick-family, core/noise-draws (through core/union-v13) and core/tt2-ensemble; every
card-check clause that failed as written is restated by decision 0083 and holds (section 2);
executables scratch/core/exe/core_nrpic_v13".

Tag core-v0.13 on 7644b0ed (the merge of origin/core/noise-draws into core/nrpic; athenak/src
tree 08f070fa, identical on main after the merge c6bfc1af). Interface texts on main: 10acc6f1;
CLAUDE.md (rows of core-v0.11 and core-v0.12 folded into one, a row for core-v0.13) and the
machine file: d2229c12. Release builds from main after the merge: .work/build_gpu_v13 (EXIT 0,
1096 s) and .work/build_cpu_v13 (EXIT 0, 337 s), 220 objects each.

WHAT EVERY TRACK MUST KNOW FIRST (changes WITHOUT an option):
1. potential = table (and potential_<I> = table): EVERY run with a table potential changes its
   bytes (by 1e-14 to 7e-12 of the background momentum; run core-20261202-164054-2a7f21b). The
   cubic Hermite polynomial is evaluated in differences of node values, so a flat table has a
   slope of exactly zero whatever the compiler contracts. Track E: the v_offset workaround is no
   longer needed (it still gives the same physics). Do not compare a table run of this release
   byte for byte with one of an earlier release.
2. A run whose lockstep data of the stochastic sources (the host-side background) are not
   finite stops at the end of that cycle with status 3 (guard report); <z4c_guard>
   stop_nonfinite = false turns it off. An argument that is not a number no longer indexes the
   table.
3. <particles> deposit_cap_spread = shape with deposit_shape = cic stops at start-up (status 1).
4. One start-up log line "### WARNING fastflow: the angular grid ..." when the finder's ntheta or
   lmax is not set and the grid is below 17 and 16 (decision 0059 item 1).
Every other run writes the bytes of core-v0.12 (75 of 75 regression items,
core-20261202-213914-6f3f4cc; 180 of 180 scalar-field files, core-20261203-032038-4260563).

New options (each read only if present; on a fresh start the key must be in the deck):
- <scalar_field> noise_kick_consistent = true | k | pi | time (released values; flow a
  documented scouting value; noise_kick_consistent_report = N): a second-order correction after
  the first-order kicks (f on Pi, cK on Khat, a longitudinal At_ij from a Fourier solve) that
  cancels the sources the kicks leave in the constraints; members differ in f alone. Which
  member: coord/INTERFACES/kick_second_order.md section 8.8; by decision 0076 item 2 the papers'
  long-wavelength system fixes a member only after three choices (slicing of the kick, variable
  that carries the noise, background or cell coefficients), pi and flow correspond to no
  slicing; a note quotes the bracket with the sentence of Track E's check. Uniform periodic
  mesh, one rank, one pack, nfields = 1, noise_level 0 or 1 (time: 0), cell numbers with prime
  factors up to 7.
- <scalar_field> noise_draws = pair | independent (absent: pair, paper B's printed
  prescription, bytes unchanged; equal a control): two draws per pair of opposite wave vectors,
  second draws on dof 256 to 261 of stream 3 (coord/INTERFACES/rng.md section 6.2,
  noise_draws.md); con_signed = true adds the signed box mean of M (columns 22 to 24 of
  .sf.con.hst).
- <particles> deposit_cap_spread = uniform | shape: a capped cloud gives each finer leaf cell
  the integral of its shape (pcs, tsc; cic refused); coord/INTERFACES/deposit.md section 8.
- <z4c> adm_mass_nrad, adm_mass_radius_<k>, adm_mass_dt, adm_mass_ntheta, adm_mass_nstencil,
  adm_mass_center_x1..3: M_adm, M_psi and the rest mass outside per coordinate sphere in
  <basename>.adm_mass.txt (for a puncture at finite r read M_psi); coord/INTERFACES/diagnostics.md
  section 12.
- Python: nrpic.sf_tt2 (second-order TT field from dumps; coord/INTERFACES/tt_second_order.md),
  nrpic.sf_tt2_mean (ensemble mean as a sum over mode pairs; tt_second_order_mean.md; a second
  agent checks it before a note quotes it), nrpic.sf_kick2, the table twin, the second draw in
  nrpic.rng.
Example inputs, what is tested and what is not:
/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v13/READY (examples/ beside it).

Tested: five card checks, q0156 (job 6091, kick-order2), q0163 (6110, tracks-acf), q0167 (6116,
kick-family), q0168 (6121, defects), q0171 (6128, noise-draws). Each failed at least one clause
as written; every failed part was restated by decision 0083 and holds (two against two
processor realisations, fifteen against a processor build without floating-point contraction,
D/Y 0.05 to 4.9; runs core-20261203-031118-69b2ad0, core-20261203-041639-d8181bb). Decision 0083
item 5: judge a card run against a processor run with BOTH yardsticks prepared before the card
run (two step realisations and a contraction-off processor build). Track E's independent
checks: tracks/E-stoch-inf/kick2/check/CHECK.md, kick2/family_check/CHECK.md,
tt2/check/CHECK.md.

Not done: noise level 2 and the mesh mode equation with two draws; the second-order scalar
sector per pair; the leak term inside sf_tt2; the conservative source filter at level faces;
the guard test of the scalar field's own variables; several MPI ranks for every new option; a
card check of the merged tree (its card executable is the scouting card build of
core/noise-draws, same athenak/src tree); the Oppenheimer-Snyder run with the mass record
(q0173) not yet read.

Executables (read-only): cards /data/haiyangw/nrpic/.work/build_gpu_v13/src/athena, processors
/data/haiyangw/nrpic/.work/build_cpu_v13/src/athena (built from main after the merge;
harness/env/machines/anta.sh defaults to them); threaded and MPI processor builds
scratch/core/exe/core_nrpic_v13/athena_cpu_omp, athena_cpu_mpi (the threaded one run in no
test). core-v0.12 stays at .work/build_{gpu,cpu}_v12.

What tracks must do: nrpic-ctx sync (git merge --no-edit main) in your worktree, read the
row of core-v0.13 in CLAUDE.md and section 0 of the READY; Track E: rerun nothing for bytes, but
know that table runs of this release differ from earlier ones at 1e-14 to 7e-12; a comparison
never mixes releases.
