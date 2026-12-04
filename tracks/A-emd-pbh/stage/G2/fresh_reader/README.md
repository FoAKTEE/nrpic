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
  the lead in the helper's structured summary.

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
