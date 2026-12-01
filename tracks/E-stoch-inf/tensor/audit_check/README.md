# tensor/audit_check: second-agent check of the audit's amplitude finding

Owner E-stoch-inf, helper package of batch 48 (2026-12-01). Checks one finding of
`tracks/E-stoch-inf/tensor/spec/AUDIT.md` section 3 (paper B's real-space figures lie a factor
(2 pi)^(3/4) = 3.97 per order in the noise amplitude above this program's runs; a factor 2.5 in the
second-order Hamiltonian plateau unexplained) without having written the audit. No card time.

Verdict and wording for the working note: `CHECK.md`. Predictions and outcomes, in order:
`JOURNAL.md` (entry 1, the derivation, was committed before the audit was read).

## Files

| File | What |
|---|---|
| `CHECK.md` | the verdict: derivation, spectra vs real space, the ten rows recomputed, the factor 2.5, wording for the note |
| `JOURNAL.md` | predictions before each run, outcomes after, failures kept |
| `norm_check.py` | lattice check of the draw prefactors of arXiv:2502.06783 lines 880/881 against (dk/2pi)^(3/2): variance and two spectrum estimators (numpy only) |
| `amp_rows.py` | own NRSFDMP2 reader; the ten "ours" rows of AUDIT.md section 3 from the dumps and records (R^NR from chi and gt_ij, lap E tested on a synthetic field) |
| `run_tests.sh` | six 64^3 processor runs of the C64S deck (Z1 base, Z2 s=1/2, Z3 s=0, B1 BSSN [failed at start, see run_bssn.sh], C1 Courant 1/8, L2 level 2), release core-v0.10 |
| `run_bssn.sh`, `decks/sr_paper_bssn.athinput` | B1 again, from a copy of repro/scope's deck with `use_z4c = false` added |
| `tests_read.py` | plateaus and time-matched ratios of the test records, figure (P1's Fig. 8a values only from the command line) |
| `run_scaled.sh` | S4, B4, B0: the C64S set-up at P1's apparent amplitude in Z4c and BSSN, and the BSSN residual |
| `band_read.py` | pixel reading of P1's band figures (renders the paper-source PDFs into the run directory; nothing committed) |
| `summary.py` | implied amplitude factor P1/ours per quantity |
| `run_seeds.sh`, `seeds_read.py` | seed scatter of the early USR one-point widths |

## Runs (manifests in `tracks/E-stoch-inf/runs/<run_id>/`, outputs in `scratch/E-stoch-inf/<run_id>/`)

All on processors (release core-v0.10 serial build for the simulations); no card time. Disk on /data:
about 3.1 GB in all (the 64^3 runs; analyses below 2 MB each).

| Run | What | Disk |
|---|---|---|
| E-20261201-144142-7ca0542 | NC first pass (round-trip estimator off by N^3, my defect; variance part valid) | 0.2 MB |
| E-20261201-144208-d15fac1 | NC rerun: `norm_check.png`, `results.json` (section 1 of CHECK.md) | 0.2 MB |
| E-20261201-144630-eb61ebc | 64^3 tests Z1, Z2, Z3, L2 (complete), C1 (stopped at N = 1.16 by me to free cores), B1 (failed at start: parameter not in deck) | 0.97 GB |
| E-20261201-144918-70aba34 | B1 (BSSN) from `decks/sr_paper_bssn.athinput` | 0.19 GB |
| E-20261201-152111-b18ce53 | `amp_rows.py`: the ten rows, `rows.json`, `fig_rows.png` | 0.3 MB |
| E-20261201-152248-5502b82 | `band_read.py`: pixel readings of P1 Figs. 2, 4 (`bands.json`; rendered P1 PNGs stay there, not committed) | 1.5 MB |
| E-20261201-152411-0ea9d3a | `tests_read.py` on the finished tests (first reading) | 0.2 MB |
| E-20261201-152513-067a4d4 | `summary.py`: implied factor per quantity, `fig_factor.png` | 0.2 MB |
| E-20261201-152103-fae3aad | `run_scaled.sh`: S4 (Z4c), B4 (BSSN) at noise_mode_scale = (2pi)^{3/4}, B0 (BSSN, s = 0) | 0.57 GB |
| E-20261201-155334-cd44000 | `tests_read.py` final, with S4, B4, B0: `tests.json`, `fig_tests.png` | 0.3 MB |
| E-20261201-152621-a6d5ea6 | `run_seeds.sh`: USR deck at 64^3, three seeds, dumps to N = 2.31 | 1.4 GB |
| E-20261201-160044-bceeea9 | `seeds_read.py`: `seeds.json`, `fig_seeds.png` | 0.2 MB |

## How to rerun

From the worktree root, with the worktree's `.venv`:

    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/E-stoch-inf/tensor/audit_check \
      --cores 1 --purpose "..." -- python tracks/E-stoch-inf/tensor/audit_check/norm_check.py --out '$NRPIC_RUN_DIR'
    ... -- python tracks/E-stoch-inf/tensor/audit_check/amp_rows.py --out '$NRPIC_RUN_DIR'      (reads ~5 GB of dumps)
    ... --cores 6 -- bash tracks/E-stoch-inf/tensor/audit_check/run_tests.sh                    (~35 min, C1 ~65 min)
    ... --cores 1 -- bash tracks/E-stoch-inf/tensor/audit_check/run_bssn.sh
    ... --cores 3 -- bash tracks/E-stoch-inf/tensor/audit_check/run_scaled.sh                   (~32 min)
    ... -- python tracks/E-stoch-inf/tensor/audit_check/tests_read.py --out '$NRPIC_RUN_DIR' \
          --scaled-run <run id of run_scaled.sh> --p1-h 2e-11 --p1-m 1.6e-5
    ... -- python tracks/E-stoch-inf/tensor/audit_check/band_read.py --out '$NRPIC_RUN_DIR'
    ... -- python tracks/E-stoch-inf/tensor/audit_check/summary.py --out '$NRPIC_RUN_DIR' --tests-run <id> --p1-h 2e-11 --p1-m 1.6e-5
    ... --cores 3 -- bash tracks/E-stoch-inf/tensor/audit_check/run_seeds.sh                    (~35 min)
    ... -- python tracks/E-stoch-inf/tensor/audit_check/seeds_read.py --out '$NRPIC_RUN_DIR' --seeds-run <id>

(The run ids of the inputs to the analyses are defaults inside the scripts; pass others to rerun on new runs.)

P1's figures were looked at by rendering the paper source's PDFs with `pdftoppm` into
`scratch/E-stoch-inf/tmp/audit_check/p1fig/` (not committed; values read by eye are approximate).

## Requests

See `CHECK.md` section 6.
