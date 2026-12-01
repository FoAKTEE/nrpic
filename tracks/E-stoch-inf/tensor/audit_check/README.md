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
| `tests_read.py` | plateaus and time-matched ratios of the test records, figure |

## Runs (manifests in `tracks/E-stoch-inf/runs/<run_id>/`, outputs in `scratch/E-stoch-inf/<run_id>/`)

| Run | What | Disk |
|---|---|---|
| E-20261201-144142-7ca0542 | NC, first pass: round-trip estimator off by N^3 (my defect), variance part valid | 0.1 MB |
| E-20261201-144208-d15fac1 | NC rerun, estimator fixed: `norm_check.png`, `results.json` | 0.1 MB |
| E-20261201-144630-eb61ebc | the six 64^3 tests (B1 failed at start) | records, one t=0 dump each |
| E-20261201-144918-70aba34 | B1 (BSSN) | records |
| (see CHECK.md) | `amp_rows.py` and `tests_read.py` analyses | < 1 MB |

## How to rerun

From the worktree root, with the worktree's `.venv`:

    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/E-stoch-inf/tensor/audit_check \
      --cores 1 --purpose "..." -- python tracks/E-stoch-inf/tensor/audit_check/norm_check.py --out '$NRPIC_RUN_DIR'
    ... -- python tracks/E-stoch-inf/tensor/audit_check/amp_rows.py --out '$NRPIC_RUN_DIR'      (reads ~5 GB of dumps)
    ... --cores 6 -- bash tracks/E-stoch-inf/tensor/audit_check/run_tests.sh                    (~35 min, C1 ~65 min)
    ... --cores 1 -- bash tracks/E-stoch-inf/tensor/audit_check/run_bssn.sh
    ... -- python tracks/E-stoch-inf/tensor/audit_check/tests_read.py --out '$NRPIC_RUN_DIR'

P1's figures were looked at by rendering the paper source's PDFs with `pdftoppm` into
`scratch/E-stoch-inf/tmp/audit_check/p1fig/` (not committed; values read by eye are approximate).

## Requests

See `CHECK.md` section 6.
