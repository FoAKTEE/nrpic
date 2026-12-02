# kick2/family_check: second-agent check of the selection argument for the kick family

Helper package of E-stoch-inf, batch 65 (2026-12-02); decision 0075 item 1(b). Checked: section 8.8 of core's
`kick_second_order.md` (branch `core/kick-family`: equations 8.2 to 8.5, the answer (i) to (iv), the delta-N table)
and the leading-order calculation `kf_predict.py` (its outputs, run core-20261202-145333-086be0e). Processors only,
0 card-hours. The verdicts are in `CHECK.md`; the own derivation, committed before section 8.8 was opened, is
`DERIVATION.md` (commit cf95490a8).

## What is here

| File | What |
|---|---|
| `DERIVATION.md` | own derivation from the papers' long-wavelength systems (P1 SIeq, P0 SImine): what second-order kick of Pi, K, chi each slicing, carrier and amplitude implies; which members can come from a slicing |
| `CHECK.md` | verdict per claim of 8.8 (HOLDS / HOLDS WITH A CHANGE / NOT SHOWN), assumptions A1-A4 at their locators, gradient sizes, numbers, the predictor's factor, the sentence for a note, the blocking line |
| `JOURNAL.md` | entries 0-3: what was read and when, predictions before every run, outcomes (failed ones included) |
| `scripts/read_lines.py`, `scripts/grep_src.py` | readers of the paper sources (run with `python3 -I`; the sources are data) |
| `scripts/run_list.sh` | runs a list `<name> <deck> [overrides]` with `scratch/core/exe/core_kick-family/athena_cpu`, one core each |
| `scripts/fc_dn.py` | own reading of Delta a_zeta per mirrored pair (Track E's G3 table map; nothing of core's code) |
| `scripts/fc_terms.py` | sizes of the gradient terms and of the multipliers of the second-order kick on a dense-dump pair |
| `scripts/fc_fig.py` | figure and summary of the members |
| `scripts/fc_read.sh` | the registered reading: fc_dn, fc_terms, fc_fig |
| `inputs/seed2.list` | item 5: seed 2 of the members flow and time (4 runs) |
| `inputs/test2.list` | item 4: test (h), homogeneous initial slice, absent/k/pi/flow/time (10 runs); (d) dense-dump absent pair (2 runs) |
| `inputs/level2.list`, `inputs/usr_prod_l2.athinput` | item 3: P1's level-2 backreaction against level 0 on the mesh mode equation (4 runs); the deck is the G3 deck with the two keys the command line must find (`noise_mode_eq`, `noise_background_eq`) |
| `fig/` | figures copied from the registered runs (looked at) |

Borrowed (Track E's own code, written independently of core): `kick2/check/scripts/k2lib.py` (dump reader,
stencils, Ricci scalar of the code), `g3/read_pilot.py` and `g3/zeta_table.py` (the delta-N map). Nothing of core's
`python/nrpic/` or `tracks/core/analysis/` is imported or run.

## How to rerun (from the worktree root; each line a registered run)

    harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --package tracks/E-stoch-inf/kick2/family_check \
      --cores 4 --purpose "..." -- env MAXJ=4 bash tracks/E-stoch-inf/kick2/family_check/scripts/run_list.sh \
      tracks/E-stoch-inf/kick2/family_check/inputs/seed2.list '$NRPIC_RUN_DIR'                      # 10 min
    ... --cores 6 -- env MAXJ=6 bash .../scripts/run_list.sh .../inputs/test2.list '$NRPIC_RUN_DIR'    # 20 min
    ... --cores 4 -- env MAXJ=4 bash .../scripts/run_list.sh .../inputs/level2.list '$NRPIC_RUN_DIR'   # 12 min
    ... --cores 4 -- env PROCS=4 bash .../scripts/fc_read.sh '$NRPIC_RUN_DIR' <test2 run dir> <level2 run dir>

## Runs (all registered; processors only, 0 card-hours)

| run | what | wall | disk |
|---|---|---|---|
| E-20261202-163121-0369441 | seed 2 of flow and time, both signs (4 members, 4 cores) | 10 min | 181 MB |
| E-20261202-164143-d7bf136 | test (h): homogeneous initial slice, absent/k/pi/flow/time pairs; (d): dense-dump absent pair (12 members, 6 cores) | 20 min | 678 MB |
| E-20261202-170151-9b435a1 | level-2 pair, FAILED at start-up (a key the deck did not hold), on record | 0 s | 84 kB |
| E-20261202-170230-822b879 | level-2 ablation pair: level 2 and level 0 on the mesh mode equation (4 members, 4 cores) | 10 min | 189 MB |
| E-20261202-170244-db7c776 | first reading (without level 2), 2 cores | 5 min | 0.4 MB |
| E-20261202-171218-f498ab7 | final reading: Delta a per member, terms, figures (4 cores) | 4 min | 0.4 MB |

Total 1.05 GB under `scratch/E-stoch-inf/`; nothing superseded but the first reading (same numbers as the final one).

## Results (details, verdicts and locators in CHECK.md)

- The algebra of section 8.8 holds term by term (8.2-8.5, member table, flow = k + lambda (pi - k)).
- The selection "up to the slicing" holds only once the noise carrier (Pi) and background noise coefficients (level
  0) are also fixed; P1 prints another carrier and runs with local coefficients (level 2), which moves a_zeta by
  +4.43e-3 of itself on the 32^3 deck, 12 times the {k, time} separation (3.67e-4).
- pi and flow come from no slicing (no d_t I_R term); pi is "the noise carried by K".
- Own reader reproduces core's delta-N table to every digit; a third seed gives flow -6.536e-5 +- 0.095e-5,
  time - k +2.477e-6 +- 0.044e-6.
- The predictor's factor 2.3-2.5 (pi), 1.6 (flow) is not the initial slice: without it the first-order variance and
  Delta a move by 0.2 and 5 per cent.
- At sigma = 1 the dropped gradient terms are 11-16 per cent (Laplacian) and 11-90 per cent (3-curvature) of the kept
  ones while the band is kicked.
- Blocking for stating the selection argument in a note: the wording only (CHECK.md section 0 and 8).

## Requests

See `CHECK.md`, section 9 (to core through Track E's lead: five text corrections of 8.8, two optional members; to
Track E's lead: the sentence of section 8 with its conditions; to the orchestrator: none).
