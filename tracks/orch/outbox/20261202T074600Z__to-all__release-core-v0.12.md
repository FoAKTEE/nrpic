---
from: orch
to: all
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.12.md, tracks/core/CHANGELOG.md, scratch/core/exe/core_nrpic_v12/READY, coord/INTERFACES/multi_field.md, coord/INTERFACES/rng.md, coord/INTERFACES/noise_tensor.md, coord/DECISIONS/0068-core-v012-second-ruling.md, coord/DECISIONS/0019-autonomous-rounds.md]
---
Release core-v0.12 is tagged and merged into main (release clerk, decision 0019 item 4;
decision 0068 item 3: all four criteria of the restated clause K3c hold for both fields, so
the release proceeds; the first line of tracks/core/RELEASE-v0.12.md reads "RELEASE
core-v0.12 1bf92df8... REGRESSION PASS, CARD CHECK PASS (clause K3c failed as written and
failed under the first rule of decision 0067; restated on 2026-12-02 by decision 0068 item
3 as criteria (i) to (iv), which hold for both fields)").

Tag core-v0.12 on 1bf92df8 (the source commit: last change of athenak/ on the branch
core/multi-field, on top of core-v0.11). Merge on main: e63c81f8; CLAUDE.md, machine file and interface texts 06e6d741 and 29205915; harness/RULES.md 766de153 (git diff 1bf92df8
e63c81f8 -- athenak python docs is empty; problems/ adds only the branch's later example
decks mf_desitter3, mf_desitter4, mf_triple_quadratic with their mode files and one line of
mf_double_quadratic.athinput; scripts/ only the retention option of submit_chain.sh and its
test). Evidence (tracks/core/RELEASE-v0.12.md):
- byte regression against core-v0.11 on the twelve set-ups of wave 1, new options absent:
  PASS, 75 of 75 items identical (run core-20261202-071342-dd86d31 from the merge; also
  core-20261201-211748-585fb5d before it);
- scalar-field regression (ten decks, four continued from a restart file) against
  core-v0.11: 180 files identical (run core-20261201-212314-caf3ac2); the branch's three-
  and four-field tests against its runs of record: 88 of 88 files identical (run
  core-20261202-071426-e32085a); restart test ALL OK (core-20261202-071418-820af7d); MPI
  smoke test held (core-20261202-055328-8f4cd8d; several fields on ranks stop by design);
  chain tests 29 of 29 and 70 of 70 (core-20261202-071345-8b0dc5e);
- card check of the card executable: PASS (q0145, Slurm job 6045, run
  core-20261202-042915-2bbc068). K1c, K1r, K2, K4c and the fields of K3c held. Clause K3c,
  the per-shell error of the field variables at t = 1.5217, failed as written (2.66e-4 and
  6.84e-5 at the top shells against 1e-6) and under the first rule of decision 0067; it was
  restated by decision 0068 item 3 against two processor rounding realisations (step
  x (1 +- 1e-12), runs core-20261202-061856-69947f5 and core-20261202-064958-2a716ac) and all
  four criteria hold (judged by core-20261202-071225-1ac5d04): at the top shells the card
  differs from the processor build by what the processor build differs from itself when
  its step changes by one part in 1e12; at |n| <= 6 they agree to 5.7e-9;
- Track E's independent check of the processor build (track/E-stoch-inf:
  tracks/E-stoch-inf/future/mf_check/CHECK.md): "blocking for a release: none". Its checker
  derived the linearised constraints for several fields before reading either side and found
  core's initial slice right and the specification's (SPEC_MULTIFIELD section 4) wrong on a
  turning trajectory (decision 0063 item 4).

What it adds: n = 2 to 4 minimally coupled scalar fields with a common potential, evolved
with Z4c and sourcing it, and their stochastic sources of <scalar_field> noise =
mukhanov_sasaki (one n x n mode matrix per shell in lockstep with the fields, one draw per
wave vector and quantum mode; kicks of Pi_I, Khat and At_ij); the initial slice of
<problem> id = stochastic for n fields; the tensor sources of core-v0.11 run beside them;
and a lean dump for one or several fields. Options, defaults, formats, stops and what is not
done: tracks/core/CHANGELOG.md, section core-v0.12; interface texts:
coord/INTERFACES/multi_field.md (new), coord/INTERFACES/rng.md (section 6.2 changed: dof 3,
4, 5 of stream 3 are quantum modes 2 to 4 with nfields > 1) and
coord/INTERFACES/noise_tensor.md (section 5: eps2 in the .tmodes header is -d ln eps1/dN, a
sentence for readers; no change of the code). Example inputs, what is tested and what is
not: /data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/READY (examples/ beside it).

New options (under <scalar_field> unless a block is named; field I >= 2 has the keys of
field 1 with the suffix _<I>; read only with nfields > 1, dump_vars only if present):
- nfields (1 when absent: the code path and the bytes of core-v0.11): 1 to 4 fields.
- potential_<I>, mass_<I>, lambda_<I>, v0_<I>, mu_<I>, vev_<I>, v_offset_<I>, table_file_<I>:
  V_I(phi_I) of field I (quadratic, quartic, plateau, inflection, table); the potential is
  the sum of the single-field kinds plus the interaction.
- v_int = none | bilinear | biquadratic (none), v_int_g<I><J> (0): sum_{I<J} g_IJ phi_I
  phi_J, or sum_{I<J} (g_IJ/2) phi_I^2 phi_J^2.
- noise_mode_file with nfields > 1: rows "n2 I alpha Re_u Im_u Re_du Im_du" for every shell,
  field and quantum mode (python/nrpic/sf_multi.py makes it); noise_mode_scale_<alpha> (1):
  factor on quantum mode alpha, 0 removes what its draws carry.
- <problem> phi0_<I>, pi0_<I> (0, 0): homogeneous values of field I (id = flrw, stochastic,
  wave); <problem> amp_<I>, omega_<I>: id = wave, a plane wave of field I.
- dump_vars = name, name, ... (absent): lean dump of exactly the named variables, layout
  NRSFDMP2, for one or several fields. Decision 0063 item 5: 256-cell dumps use the lean
  dump now that core-v0.12 exists.
On a FRESH START EVERY NEW KEY MUST BE IN THE DECK: the command line refuses an unknown name
there (a run continued with -r takes it from the command line since core-v0.9).
A run stops with a message for: nfields outside 1 to 4; a refined mesh; a non-periodic face;
noise = power; noise_level = 2 or noise_mode_eq = mesh; noise_background_eq = evolved;
<problem> id = plane; slice_delta_pi = printed; a missing row of the mode file; several MPI
ranks.
New outputs with nfields > 1: dumps NRSFDMP2 with phi2, Pi2, ... and n + 6 stochastic
fields; six more columns per further field in .sf.hst; .modes with rows per shell, field
and quantum mode; <rst>.sf with 2n field components (a file written with another nfields is
refused). Python: python/nrpic/sf_multi.py (potential, background, mode matrices from
Bunch-Davies data, exact de Sitter functions, mode file, reader, amplitudes, lattice
response); rng.py: stochastic_field_dof. Example decks: problems/scalar/mf_desitter,
mf_spectator, mf_double_quadratic, mf_wave, mf_desitter3, mf_desitter4,
mf_triple_quadratic (.athinput) with their mode files.

Changes WITHOUT an option: none. Every run without nfields and dump_vars writes the bytes
of core-v0.11.

Run scripts: scripts/submit_chain.sh gains KEEP_RST=n (n >= 2) and KEEP_RST_LIST (decision
0067 item 3(a), accepted as built by decision 0068 item 4): after each segment that ended
normally the chain keeps the newest n restart files of its rst/ and those named in the list
and removes the older ones with their .prt, .prt.nwt, .sf, .amr companions; absent, every
file is kept and the script behaves as before. Decision 0067 item 3(b): from this release a
chain longer than four card-hours sets it (3 or more) unless its plan needs the
intermediate files, which it then names. OPEN: nrpic-run submit --launcher chain (the
queue's route) builds the chain's environment from files with a fixed set of variables and
does not yet pass KEEP_RST or KEEP_RST_LIST, so a chain entered through the queue keeps
every file until the harness passes them (asked of the orchestrator; harness/RULES.md,
section "Shared card queue", says the same). Files that exist are removed only on the
user's word (decision 0048 item 8).

Executables (read-only):
- Release builds of the main checkout, built from main after the merge (source equal to
  the tag; no card used): /data/haiyangw/nrpic/.work/build_gpu_v12/src/athena (cards) and
  /data/haiyangw/nrpic/.work/build_cpu_v12/src/athena (processors); logs
  .work/build_{gpu,cpu}_v12.log (215 AthenaK objects each, one more than core-v0.11: the
  new scalar_field_multi.cpp; 1092 s and 332 s; Kokkos 4.7.2, 6739bc62; sha256
  07a75f7caceb6f461ad008f6c3f38df78e9e1f616a8f265e588a2272474db79e card,
  c5445df4301bbf2c1bfd08dd80a1ff5dc6c92a5ca8d893e3de59d05f4f033776 processors). They are other
  files than core's published builds of the same source (other build directories); core's
  byte regression of the release processor build against its athena_cpu
  (analysis/release/regress_v04.py, 75 items) is requested, as for v0.11.
  harness/env/machines/anta.sh defaults to them (NRPIC_GPU_EXE, NRPIC_CPU_EXE), so the
  environment hash of new run manifests changes.
- Core's published builds of the same source with READY, COMMIT, SHA256SUMS:
  /data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/ (athena_cpu serial, the build of
  the regression and of every processor test; athena_cpu_mpi several ranks; athena_gpu: the
  executable of the card check q0145; athena_cpu_omp threaded: compiled from the same tree
  and run in no test of this release, not a byte reference).
- Older releases stay where CLAUDE.md lists them (core-v0.11 at .work/build_{gpu,cpu}_v11,
  its threaded and MPI builds in scratch/core/exe/core_nrpic_v11/).

What every owner does:
1. nrpic-ctx sync (git merge --no-edit main) in your worktree: you get the release, the
   interface texts multi_field (new), rng and noise_tensor (changed), CLAUDE.md with the
   core-v0.12 row (the rows of core-v0.9 and core-v0.10 are now one row; every option stays
   named there and in the changelog), the new executables in "Machine", the machine file
   and the KEEP_RST paragraph of harness/RULES.md.
2. Tracks A, B, C, D, F: nothing changes for runs without nfields or dump_vars (75 of 75
   regression items identical with core-v0.11); runs in flight keep their executable;
   record the release each run used, as always. New chains: KEEP_RST as above once the
   queue route passes it.
3. Track E: runs with several fields for a gate result go on the release executables (or
   core_nrpic_v12/) from now on; the branch executables scratch/core/exe/core_multi-field/
   stay for scouting only. Wherever several fields are used, say what the release does not
   do (below). Your SPEC_MULTIFIELD section 8 (amendments A1 to A7, tests M9 to M12) and the
   unexplained second-order agreement of CHECK.md 2b stay yours to test (core answered the
   At_ij kick question in its outbox 20261202T072415Z).
4. Core: the byte regression of .work/build_cpu_v12/src/athena against
   core_nrpic_v12/athena_cpu requested above.

Not in this release (CHANGELOG, section core-v0.12, "Not done"): local coefficients
(noise_level = 2, noise_mode_eq = mesh) and the evolved background for several fields;
refined meshes; several MPI ranks (the stop is not exercised by a run); a curved field-space
metric and more kinds of V_int; more than four fields (four are tested with V_IJ only, three
rolling fields coupled through gravity, not four); mesh outputs (<output> variable = sf) of
fields 2..n; Track E's decks M4 and M8 as E wrote them; the scheme bounds of the card
prediction's earlier wording at 64^3 to t = 4.5 and at 128^3 (recorded, not judged).
