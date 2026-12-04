# Journal: estimators of the power spectrum, bispectrum and cumulants of the NR output (PBH program on Delta)

Worktree `wt/pbh-ng`, branch `delta/pbh-ng` (from `delta/port`). Scope: techpaper Sec. 6
(`techpaper/sections/06-measurement.tex`), DESIGN.md section 15 items 3 and 4. Every prediction is written
here BEFORE its run; outcomes after, failures kept, no prediction rewritten after its run. Labels as in
DESIGN.md: [VERIFIED] read at the path or computed in the named registered run; [ESTIMATE]; [JUDGEMENT];
[TO VERIFY]. Times are CST.

## Entry 0 (2026-12-04 09:25): what was read, and the layout

- Read: AGENT_RULES.md; techpaper sections 01, 03, 06, 07; DESIGN.md 2.1, 4, 5, 15; orchestrator journal
  entries 15, 16, 23, 26, 30; the M1 agent's journal on `delta/pbh-m1` (entries 0, 4, 5, 7; read only).
- Dump layout [VERIFIED `athenak/src/scalar_field/scalar_field_diag.cpp` lines 35-51, and the parser
  `analysis/track_e/g3/zeta_verify/scripts/zv_lib.py` read_dump]: NRSFDMP2 = 8 bytes magic, 7 int64
  (nmb, nx1, nx2, nx3, nvar, cycle, nnoise), 1 double (time), nvar names of 16 bytes, then per MeshBlock
  4 int64 (level, lx1, lx2, lx3), 6 doubles (extent), nvar arrays of nx3*nx2*nx1 doubles, x fastest.
  A lean dump `dump_vars = phi,Pi,chi,K` at 128^3 in 8 MeshBlocks of 64^3 is therefore
  72 + 4*16 + 8*(80 + 4*64^3*8) = 67 109 640 bytes.
- The reader (DESIGN (2.1)): zeta = -(1/2) ln(chi/<chi>) + Delta N_bg(phi, y = -3 Pi/K; phi_e) - <.>, with
  Track E's `zv_lib.efolds_to_surface` (fixed-step RK4 in N with a Newton last step) evaluated through Track
  E's table `zeta_table.table_map`; end surface phi_e = lockstep background at N* + 15 for M0 (Track E's
  choice, `analyse_pairs.py`), and the M1 agent's choice for M1 (asked for in the report).
  zeta_S = -(1/2) ln(chi/<chi>), delta phi = phi - <phi>.
- M1 decks exist on `delta/pbh-m1`: `tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p{1e-3,2e-3,5e-3,1e-2}_n{128,256}.athinput`
  with lean dumps (phi Pi chi K, 8 dumps of 67.1 MB at 128^3), 0.022 card-hours per 128^3 member, 0.47 per
  256^3 member [VERIFIED that journal, entries 4, 5, 7]. The task's 100 s and 26 min are the same numbers
  rounded up (79 s, 28 min).
- The M0 deck `problems/scalar/usr_stochastic_draws.athinput` has `noise_nmax2 = 64`: at 128^3 the box's
  mode set is |n| <= 8 only (2108 wave vectors without n = 0 [ESTIMATE, counted in entry 2]).
- Layout: `ng/estimators.py` (P, B, f_NL, templates, cumulants), `ng/ngreader.py` (dump -> zeta, zeta_S,
  delta phi), `ng/synthetic.py`, `ng/scripts/` (validation, counts, measurement, figures), `ng/tests/`,
  `ng/results/`, `ng/fig/`.

## Entry 1 (2026-12-04 09:28): prediction P-NG-1 before the M0 plain members (card queue)

Set: 16 plain members of `problems/scalar/usr_stochastic_draws.athinput` at 128^3, MeshBlocks 64^3, seeds
20270101 to 20270116, overrides `scalar_field/dump_dt=0.75 scalar_field/dump_metric=false
scalar_field/dump_vars=phi,Pi,chi,K` and the absolute mode-file path; tlim = 10.5 (the deck's). Queue
tasks `40-ng-m0-s<seed>`, one registered nrpic-run each.

Disk estimate, before: dumps at t = 0, 0.75, ..., 10.5 are 15 dumps of 67 109 640 bytes = 1.007 GB per
member, 16.1 GB for the set (the pipeline test's full dump was 369 MB for one time: 22 variables).
Card time: 856 cycles, 101 s evolve in the pipeline test with one dump; 15 lean dumps add a few seconds:
105 to 125 s per member, 0.5 card-hours for the set.

Predicted: (a) all 16 exit 0 with 856 cycles; (b) each run directory holds usr.sf.00000 to 00014.dump of
67 109 640 bytes each, the last at time 10.5 exactly, names phi, Pi, chi, K in that order; (c) wall 105 to
125 s on an A100; (d) all dumps finite, chi > 0, K < 0 in every cell.
Refuted if: any member exits non-zero; the dump count or size differs (then the dump schedule or the
comma-separated `dump_vars` override does not do what I read in the source); the last dump is not at tlim
(then N_f has to be taken from the dump before, and the decks need a tlim that is a multiple of dump_dt).
