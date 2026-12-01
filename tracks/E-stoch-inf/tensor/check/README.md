# tensor/check: Track E's independent check of core's tensor stochastic sources (stage/G2T)

Package of E-stoch-inf (decision 0057 item 5(c), batch 48). The specification, the reference and the tests fixed
before any implementation are in `../spec/` (SPEC.md, TESTS.md, `ref/`). This package reruns TESTS.md T0-T7 and
T10 on core's published processor executable of branch `core/noise-tensor`
(`scratch/core/exe/core_noise-tensor/athena_cpu`, COMMIT 30590b48, read-only) and on release core-v0.10, with Track E's
own readers and references only; T8 and T9 are queued for a card (q0137). Verdicts: `CHECK.md`. Predictions and
outcomes: `JOURNAL.md`. Nothing of core's `python/nrpic/` is imported.

| Path | What |
|---|---|
| `CHECK.md` | per test: held / failed as written / not run, my number beside core's; the blocking line for core-v0.11 |
| `JOURNAL.md` | entries 1-2 (lead, batch 47: the TT reader), 3- (this helper): predictions before each run, outcomes after |
| `tt_power.py` | own TT reader (lead, batch 47): TT projector, polarisation rule by cross products, shell spectra; `selftest` A1-A8 |
| `tcheck.py` | own checks: `predict` (reference numbers), `t0`/`t7` (bytes), `t1` (slice and kick against an own synthesis from the mode file, the Philox re-implementation `noise/ref/philox_ref.py` and the polarisation rule), `lin` (per-mode tensor amplitudes against the first-order lattice reference started from the mode file; T2, T6, T10, nghost 2/3, no-kick control), `con` (constraint pairs, T3/T4, item 3a), `sc` (T5 with `ladder_lib.curvature`), `tt` (TT power of scalar-only runs, item 3b) |
| `scripts/run_list.sh` | runs a list of processor runs (one core each, `MAXJ` at a time) with exe keys `v10` (core-v0.10) and `nt` (branch) |
| `inputs/sr64_scalar.athinput`, `inputs/sr64_tensor.athinput` | SR64 decks (64^3, nmax2 = 64); tensor lines with core's option names (READY), every option of the branch present so variants set it on the command line |
| `inputs/usr128_tensor.athinput` | inflection deck at 128^3 (nmax2 = 1024) with the tensor sources (card member of T9) |
| `inputs/modes_tensor_{sr,usr}_n1024.txt` | Track E's tensor mode files for nmax2 = 1024 (run E-20261201-145258-871c313) |
| `inputs/list_{a,b,c,e}.list` | processor run lists (A: T0, T1; B: tensor-only 32^3; C: scalar + tensor and untested options; E: 64^3 mesh pairs) |
| `inputs/card_t8t9.list` | card list of T8/T9 (queue entry q0137) |
| `outbox_draft/` | the verdict for core and orch, a draft for the lead's outbox |

## How to rerun

From the worktree root, every run registered (`harness/bin/nrpic-run submit ... --package tracks/E-stoch-inf/tensor/check`):

    MAXJ=2 bash tracks/E-stoch-inf/tensor/check/scripts/run_list.sh tracks/E-stoch-inf/tensor/check/inputs/list_b.list
    python3 tracks/E-stoch-inf/tensor/check/tcheck.py predict OUT --meshes 32 64
    python3 tracks/E-stoch-inf/tensor/check/tcheck.py t1 OUT --run <list A dir>/T1
    python3 tracks/E-stoch-inf/tensor/check/tcheck.py lin OUT --runs <B>/L3 <B>/L3b --labels L3 L3b --scales 1e-3 1e-3

The run ids and the exact commands of each verdict are in `CHECK.md` and in the manifests under `../../runs/`.

## Requests

See `CHECK.md` section "Requests" (filled at the end of the package).
