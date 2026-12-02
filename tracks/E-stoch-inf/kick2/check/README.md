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

## Results (details and run ids in CHECK.md and JOURNAL.md)

- Derivation: core's residual (sec. 2-3) and constraint subsystem (sec. 4, without damping) agree term by term
  with mine (DERIVATION.md, committed before reading core's text).
- Predictor of U32TO (own synthesis from mode file, keys, deck): correlation 1.000000 at t = 0, 0.98914 to
  1.00000 at ten dumps to t = 5.01 (run E-20261202-091207-0a2afdd); both controls fail as they should.
- Scalar pair: even M predicted with correlation >= 0.99999 at 24 dumps (E-20261202-093448-843b0a0).
- Option: absent = release v12 bytes; kick part at k != 0 reduced to 0.14-0.9 % (6.5 % at t = 2.01); box mean
  untouched; MeshBlocks, lattice mode equation, restarts: hold (E-20261202-091559-2fd48c7 and analyses).
- Central claim: second-order K moves by 7-13x, second-order phi by 4-47 %, TT field not beyond rounding; the
  constraints leave 1 scalar + 2 TT functions free; no condition of the papers picks a member.
- Blocking for a paired set with the option on and off: none.

## Comparison with core's reference (read only after my results, `git show origin/core/kick-order2:python/nrpic/sf_kick2.py`)

Same method (first-order synthesis, sources from the code's operator, linear constraint subsystem per wave
vector). Differences of implementation, none of result: the first-order mesh amplitude is my per-vector lattice
ODE (core: the continuum W h of the shell); the slice's H is the full constraint of the + slice (core: the even
part of the +/- slices); time integration at the run's step with sources at the stage times (core: classical
RK4 on half-step nodes). Both give the same correlations to the fourth digit (CHECK.md row 6).

## Requests

See the section "Requests" of `CHECK.md` (to core and to the lead of Track E).
