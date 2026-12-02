# kick2/check: second-agent check of the second-order residual of the kicks and of `noise_kick_consistent`

Helper package of E-stoch-inf, batch 59 (2026-12-02); decision 0069 item 2(b), decision 0071 item 3.
Checked: core's derivation (`origin/core/kick-order2:tracks/core/interfaces/kick_second_order.md`) and the
option `<scalar_field> noise_kick_consistent` of the published executable
`scratch/core/exe/core_kick-order2/athena_cpu` (sha256 ce42dee0...). The verdicts are in `CHECK.md`.

## What is here

| File | What |
|---|---|
| `CHECK.md` | verdict per claim, blocking line, wording for a note |
| `DERIVATION.md` | own derivation of the residual and of its propagation, committed (3eb43ab1e) before core's text was read |
| `JOURNAL.md` | predictions before every run and outcomes, failed ones included |
| `scripts/k2lib.py` | own dump reader, sixth-order stencils, synthesis, the code's ADM constraint operators in numpy |
| `scripts/kpred.py` | predictor of the momentum-constraint field of a tensor-only run from mode file, keys and deck (part 2) |
| `scripts/kscal.py` | the same for the even part of a scalar pair, sources from the members' dumps (part 3) |
| `scripts/kopt.py` | tests of the option (part 4) and the second-order scalar comparison (part 5), figures |
| `scripts/run_kpred.sh`, `scripts/run_list.sh` | drivers of the registered runs |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/usr_tensor.athinput` | copy of Track E's inflection deck (G2T verifier), unchanged |
| `inputs/usr_tensor_k2.athinput` | the same with `noise_kick_consistent = true` (and its report of two calls) |
| `inputs/runs32.list`, `inputs/runs64.list` | the processor runs of parts 3 to 5 |
| `fig/` | figures (copied from the registered runs; looked at) |

Borrowed (Track E's own code, written independently of core): the Philox draws and the polarisation rule of
`stage/G2T/verifier/scripts/vlib.py`. Nothing of core's `python/nrpic/` (in particular not `sf_kick2.py`,
`sf_tensor.py`) is imported.

## How to rerun (from the worktree root; each line a registered run)

    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/E-stoch-inf/kick2/check --cores 4 \
        --purpose "..." -- bash tracks/E-stoch-inf/kick2/check/scripts/run_kpred.sh '$NRPIC_RUN_DIR' 5.5
    harness/bin/nrpic-run submit ... --cores 4 -- env MAXJ=4 bash tracks/E-stoch-inf/kick2/check/scripts/run_list.sh \
        tracks/E-stoch-inf/kick2/check/inputs/runs32.list '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... --cores 2 -- env MAXJ=2 bash tracks/E-stoch-inf/kick2/check/scripts/run_list.sh \
        tracks/E-stoch-inf/kick2/check/inputs/runs64.list '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... --cores 1 -- python3 tracks/E-stoch-inf/kick2/check/scripts/kscal.py \
        --plus <runs32>/SRp --minus <runs32>/SRm --out '$NRPIC_RUN_DIR' [--variant nosrc|nocoup]
    harness/bin/nrpic-run submit ... --cores 1 -- python3 tracks/E-stoch-inf/kick2/check/scripts/kopt.py \
        --runs <runs32> --runs64 <runs64> --pred <kpred run> --out '$NRPIC_RUN_DIR'

Run ids, results and disk: `CHECK.md` and the journal.

## Requests

See the section "Requests" of `CHECK.md` (to core and to the lead of Track E).
