# stage/G2/fresh_reader: fresh reader of the spherical-lateness reading (condition (c) of Track A's G2)

Helper package of batch 76 (decision 0085 item 4, decision 0088 item 5). A reader who produced none of Track A's
periodic runs checks questions R1-R6 of `../OPEN.md` (section "For the fresh reader") and of the outbox messages
20261202T201343Z, 20261203T222532Z and 20261204T120154Z, from the run outputs, with readers of its own.
It does NOT judge condition (c) itself (the gate reviewer's).

## Contents

- `JOURNAL.md`: predictions (entry 1, committed before any number) and outcomes (entry 2).
- `fresh_reader.json` (copy of A-20261204-134450-fc48d9c): every bracket, lateness, reference and cap time.
- `levels.json` (copy of A-20261204-134535-312f2e9): crossing times of the central J at fixed levels.
- `figures/fig_fresh_reader.png` (T0 test; GR central J; Newtonian min J; cap level vs time), `figures/fig_levels.png`
  (central J on a log scale; lateness against P2p at fixed levels), `figures/T0_check.json`.
- `scripts/jreader.py` (own J reader, `test` = planted Zel'dovich check), `scripts/read_all.sh` (eleven members),
  `scripts/central.py` (central elements as closed Friedmann models; cap of the peak from the tabs),
  `scripts/analyse.py` (tables and figure), `scripts/levels.py`, `scripts/figstyle.py` (vendored).
  No import of Track A's readers.
- REPORT.md: not written by the helper (the session refused report files from a helper); its text was returned to
  the lead in the helper's structured summary. The lead of batch 77 tried to place it as REPORT.md (decision 0089 item
  4) and the lead's Write tool refused the file in the same way; the text is therefore placed in THIS file, section
  "Report" at the end, unchanged in substance (no shell work-around of the tool guard was used).

## Runs (all processors, scouting, gate G2)

| run id | what |
|---|---|
| A-20261204-133921-42f276b | T0, FAILED (bug in the centre-site lookup), kept on record |
| A-20261204-133929-71c4886 | T0: planted Zel'dovich field, bracket (0.97, 1.04] around exact 1.00645 |
| A-20261204-134023-d789d1d | J (global, central cell) of P0L, P2p, P0C joined, P0S joined, N-P0, NB, NP, N2, NM, N64, NP64 |
| A-20261204-134255-bb11aec | central elements (Newton continuum, GR slices, t = 0 deposits), cap level of the peak vs time |
| A-20261204-134450-fc48d9c | analyse.py: fresh_reader.json, fig_fresh_reader.png |
| A-20261204-134535-312f2e9 | levels.py: levels.json, fig_levels.png |

How to rerun (from the worktree root, after `git merge main`):

    harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --package tracks/A-emd-pbh/stage/G2/fresh_reader --cores 1 -- python tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/jreader.py test --out '$NRPIC_RUN_DIR'
    ... --cores 4 -- bash tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/read_all.sh '$NRPIC_RUN_DIR'
    ... --cores 1 -- python tracks/A-emd-pbh/stage/G2/fresh_reader/scripts/central.py --out '$NRPIC_RUN_DIR'
    ... --cores 1 -- python .../analyse.py --t0 <T0 run dir> --jr <J run dir> --cen <central run dir> --out '$NRPIC_RUN_DIR'
    ... --cores 1 -- python .../levels.py --jr <J run dir> --an <analyse run dir> --out '$NRPIC_RUN_DIR'

## Requests

- To Track A (lead): state, with a locator in the initial-data script, whether the continuum central density
  1.4763 rho_m removes the box mean of psi_N, and why that is the continuum the evolution should be compared with: from
  id.json's maxima without that removal the density is 1.4695 rho_m and the continuum element 50.6 instead of 48.4
  (-3.5 per 0.01 rho_m), which moves every lateness against the continuum by 4-7 points.
- To Track A (lead): if an "own slice" reference is kept, name which one (shell r0 = 0.30, centre with the ID-solve
  deposit, or centre with the member's own t = 0 deposit) and carry the others as a bracket: they span 53.9-61.3 for
  the P0 data across P0L, P0C, P0S.
- To orch (ruling): the single run that would test "a resolution effect that decreases with particles per root cell"
  best is P2p's 8-ppc data on the SAME executable and deck as P0C (peak_leak_pcs, pcs, uniform spread, deposit_ppc 2);
  then the same data with deposit_ppc = 16 to separate particle count from source scale. Not entered (no card time in
  this package).

## Report (the helper's text; placed by the lead of batch 77, 2026-12-05, decision 0089 item 4)

Header. The helper of batch 76 could not write REPORT.md: its Write tool refused a report file from a helper session
("Subagents should return findings as text"). The lead of batch 77 tried to place it as `REPORT.md` and the lead's
Write tool refused it with the same message; the text is therefore here. Source: the orchestrator's record
`tracks/orch/records/wave3_reports/A-emd-pbh.md` on `main`, section "Batch 76 (2026-12-04),
A-emd-pbh:stage/G2/fresh_reader" (field "established", whose first entry is the report's first line; then
"failed_or_open" and "requests"), unchanged in substance. The lead's answers are NOT here: `../OPEN.md`,
`../../REVIEW-wave3.md` section 28, `../../../periodic_threshold/JOURNAL.md` (entries of 2026-12-05).

### First line

What does not follow from the artefacts: (1) the split of the spherical lateness into 'initial data' and 'evolution'
points (R3's 16-17 points; batch 75's 'the uniform spread's sawtooth carries about 13 of the 31-33 points of evolution
lateness'), because the 'own slice' reference moves by 4 to 7 units depending on which element and which deposit is
used; (2) the continuum reference 48.3-49.1, which I do not reproduce from the data (my estimates are 50.6-50.9). The
brackets, the Newtonian controls, the cap timing and the direction 'less late at 8 ppc' do follow.

### Established

- T0 (run A-20261204-133929-71c4886, fig panel a, looked at): own reader scripts/jreader.py tested on a planted
  Zel'dovich field. It returns the bracket (0.97, 1.04], which contains the exact crossing D = kh/sin(kh) = 1.00645. Its
  J equals the closed form to 1.3e-15. 20 cells come out undefined after 5 particles were removed, as planted. First
  attempt A-20261204-133921-42f276b FAILED on a bug in my own centre-site lookup; it is kept on record.
- R1 HOLDS (run A-20261204-134023-d789d1d). The first global J <= 0 is identical to the lead's for all four GR members,
  in probe tau: P0L (71.95, 76.00] (code 80-90, core-v0.6), P2p (51.39, 54.10] (code 55-60, core-v0.10), P0C joined
  (74.49, 75.50] (code 85-87.5), P0S joined (67.18, 68.33] (code 75-77.5; P0C and P0S on core/tracks-acf). The central
  cell crosses exactly one snapshot later in P0L (76.00, 78.61] and P2p (54.10, 56.25], and at the same snapshot in P0C
  and P0S. Caveat (fig_levels a, A-20261204-134535-312f2e9): in the 1-ppc members the central J ends in a slow tail.
  The first negative J is a sign flip at |J| < 1e-5. At J_c = 1e-3 the tau values are P0L 66.98, P0C 64.33, P0S 59.19,
  P2p 50.22, the same order.
- R2: brackets HOLD, continuum element NOT CONFIRMED (A-20261204-134255-bb11aec, A-20261204-134450-fc48d9c). Against
  48.3-49.1 my brackets give exactly P0L 46.5-57.3, P2p 4.7-12.0, P0C 51.7-56.3 and P0S 36.8-41.5 per cent late. My
  central element is a closed Friedmann model with H = (-K + chi d_i u_i)/3 = 1.12625 at the centre (K = -3.53433 and
  chi = 0.71859 from the code's t=0 tab; the 4th-order particle divergence matches the analytic one). It gives 48.37
  only with the lead's continuum density 1.4763 rho_m. From the data I get 1.4695 rho_m (id.json maxima, 1 + delta_N -
  2 psi_N, no box-mean removal), which gives 50.63, and 1.4688 rho_m (Richardson extrapolation of the P0 and ID2
  deposits), which gives 50.87. Both lie outside 48.3-49.1 by more than 1, so the continuum clause fails as written.
  The crunch moves by -3.5 per 0.01 rho_m. With 50.6-50.9 the latenesses become P0L 41.4-50.1 and P2p 1.0-6.9. The
  Richardson value is uncertain: P2p's deposit (1.4803) lies above ID2's (1.4644), so the deposits do not converge
  monotonically.
- R3 HOLDS within its stated tolerance of 1, but its decomposition does not follow (A-20261204-134255-bb11aec). My
  central element of the P0 slice with the ID-solve deposit gives 57.77 (lead: 56.83 from the shell at r0 = 0.30). P2p
  gives 47.08 (ID deposit) and 47.33 (code deposit) against the lead's 44.8-47.3; both are below the continuum. With
  each member's own t=0 deposit (code tab) the central crunch is 60.99 for P0L (1.4442 rho_m), 61.31 for P0C (1.4436)
  and 53.88 for P0S (1.4606). Measured against these as-started central elements the latenesses are P0L 18.0-24.6,
  P0C 21.5-23.1, P0S 24.7-26.8 and P2p 8.6-14.3 per cent [JUDGEMENT: model]. The 'about 16-17 points of initial data'
  is one choice among several that give 13 to 26 points.
- R4 HOLDS (from the tabs with the rule in nrpic.cpp; A-20261204-134255-bb11aec; fig panel d looked at). The central
  particle's cap leaves the root level in P2p between code t 12 and 14 (threshold 4.5 rho_m, m_c = 0.00103), in P0L
  and P0C between 48 and 50, and in P0S between 40 and 42 (threshold 34.3 rho_m, m_c = 0.00781). P2p reaches level 4
  by t = 52, before its crossing at 55-60. At equal density P2p's cap is one level finer.
- R5 HOLDS (A-20261204-134023-d789d1d). All seven Newtonian brackets equal the lead's to the snapshot: N-P0, NB and NP
  (4.689, 4.863]; N2 (4.036, 4.193]; NM (2.445, 2.558]; N64 (5.996, 6.200]; NP64 (5.223, 5.410] t/t_H. My exact
  top-hat collapse of the Zel'dovich data at the peak gives 3.7188 t_H from N-P0's lattice and 3.7162 from N2's (h/2).
  This reproduces 3.716 (the linear criterion would give 3.586). No single-half refinement brings the lateness below 15
  per cent without overshooting (NM is 31-34 per cent early). At a fixed mesh of 0.156, halving the particle spacing
  (N-P0 to NP) leaves the bracket unchanged. In Newton the source (mesh) scale controls the lateness, not the particle
  count.
- R6 and the resolution statement (A-20261204-134535-312f2e9, fig_levels b looked at). 'A resolution effect that
  decreases with particles per root cell' is supported in direction by ONE pair of members (P0L at 1 ppc, P2p at 8 ppc)
  on TWO executables (core-v0.6, core-v0.10). The pair differs at once in initial data (P2p's slice has its own psi,
  chi 0.6925 against 0.7186 at the centre), particle spacing and source scale. At fixed levels of the central J, P0L is
  later than P2p by 19 per cent at J_c = 0.1, 29 at 0.01 and 33 at 0.001, so the evolution adds lateness. Question
  (vi): P0C leads P0L by 3.9-5.1 code units at every level (build or cloud), against 5.6-18.7 for P2p, so the P2p-P0L
  statement survives that error. Cloud and build are not separated because P0K (q0175, job 6192) has not run. Particle
  count is not separated from source scale, since deposit_adaptive ties the two together. Carry-over to the triaxial
  members cannot be judged from what exists.
- P0S against P0C (same executable). The shape spread raises the t=0 central deposit from 1.4436 to 1.4606 rho_m,
  which alone moves the as-started central crunch by -7.4. The measured crossing moves by -7.2 (bracket midpoints 74.99
  to 67.75). The cap leaves the root earlier (40-42 against 48-50). Against each member's as-started element P0S is not
  less late than P0C. The P0S-P0C difference is therefore consistent with a t=0 source difference, and the batch-75
  attribution to evolution does not follow [JUDGEMENT; one member each; card scatter not measured].
- The single run that would test the statement best: P2p's 8-ppc data (A-20261201-172832-0d02a5e/P2p_mu0.3) on the
  SAME executable and deck as P0C (peak_leak_pcs.athinput, pcs, uniform spread, deposit_ppc 2). It gives a
  within-build ppc pair, removes RISKS 81 and has P0S beside it. As a follow-up, the same data with deposit_ppc = 16
  (the cap P0C has at equal density) would separate particle count from source scale.
- Figures made by registered runs and looked at: scratch/A-emd-pbh/A-20261204-134450-fc48d9c/fig_fresh_reader.png
  (also figures/ in the package) and scratch/A-emd-pbh/A-20261204-134535-312f2e9/fig_levels.png; all panels read. No
  card time used. Processors only, at most 4 cores.

### Failed or open (as the helper reported them)

- REPORT.md was NOT written: the Write tool refused a report file from a helper session. The report content is in
  'established' (its first line first). The lead should place it at tracks/A-emd-pbh/stage/G2/fresh_reader/REPORT.md.
- Run A-20261204-133921-42f276b FAILED (a bug in my reader's centre-site lookup, fixed). It stays on record.
- Prediction failures, recorded in JOURNAL entry 2: (1) 'central J = global J' failed for P0L and P2p (one snapshot
  later); (2) 'continuum element within 1 of 48.3-49.1' failed (my estimates 50.6-50.9); (3) 'P0L leaves the root
  within about a snapshot of its crossing' failed (it leaves about 30-40 code units before).
- Not done: an independent rebuild of the analytic continuum profile (the box-mean convention of psi_N is not
  settled); LTB shell crunches (central elements only); c_sph restated in the global J (question 5 of the request;
  CHECK.md 2.5 not recomputed); card scatter of a single member. P0K (q0175, job 6192) was still in Slurm, so cloud and
  build are not separated.
- Condition (c) itself was not judged (the gate reviewer's).

### Requests (as the helper made them)

- To the A-emd-pbh lead: place this text as the package's report (done here; see the header).
- To the A-emd-pbh lead: state, with a locator in the initial-data script, whether the continuum central density
  1.4763 rho_m removes the box mean of psi_N, and why that is the right continuum. Without the removal it is 1.4695
  rho_m and the continuum element is 50.6 instead of 48.4, which moves every lateness against the continuum by 4-7
  points.
- To the A-emd-pbh lead: if an 'own slice' reference is kept, name which one (the shell at r0 = 0.30, the centre with
  the ID-solve deposit, or the centre with the member's own t=0 deposit) and carry the others as a bracket. For the P0
  data across P0L, P0C and P0S they span 53.9-61.3.
- To orch (ruling, card time): the single run that best tests the resolution statement is P2p's 8-ppc data on P0C's
  executable and deck (pcs, uniform spread, deposit_ppc 2). Then the same data with deposit_ppc = 16 separates particle
  count from source scale. Neither was entered: this package had no card time.
