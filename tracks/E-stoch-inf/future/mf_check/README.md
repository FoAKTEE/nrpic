# future/mf_check: Track E's independent check of core's several scalar fields

Helper package of E-stoch-inf, batch 51a (2026-12-01; decision 0062 item 1(b) and (c)); finished 2026-12-01: verdict
"blocking for a release: none", core's slice confirmed (CHECK.md sections 1 and 3). It checks core's branch
`core/multi-field` (executable `scratch/core/exe/core_multi-field/athena_cpu`, COMMIT 1bf92df8, read-only; nothing
built) with Track E's own decks, mode files, readers and references, processors only (0 card-hours). The verdicts are
in `CHECK.md`; predictions and outcomes in `JOURNAL.md`; the derivation of item 1 in `DERIVATION.md`. Nothing of
core's `python/nrpic/` or `tracks/core/analysis/` is imported or run.

| Path | What |
|---|---|
| `CHECK.md` | verdict on the slice first; per test my number beside core's (held / failed as written / not run); the blocking line; dated amendments proposed to `../plan/mf/SPEC_MULTIFIELD.md` |
| `DERIVATION.md` | linearised Hamiltonian and momentum constraints for n fields on the slice; which slice satisfies them on a turning trajectory; the residual of the specification's reading (32 pi W Pi'_perp . Q) |
| `JOURNAL.md` | entries 1-6+: predictions before each run, outcomes after (failed ones kept) |
| `mfref.py` | own reference: quadratic-form potentials with bilinear couplings, background in code units, Bunch-Davies mode matrices (imports `../plan/mf/twofield_ref.py`), mode file writer in core's format, independent DOP853 integration after t* (option: M_IJ diagonal, the review's B5 control), window, hemisphere, draws (Track E's Philox re-implementation `noise/ref/philox_ref.py`; dof 0, 3, 4), placement on the mesh, the two candidate slices, the linearised constraints |
| `make_cases.py` | Track E's decks and mode files: S2 (two fields, bilinear coupling, turn 0.53 H at the slice), M4 (double quadratic, turn 2-4 e-folds after the last crossing), T3 (three rolling fields), SP (inflaton and massless spectator) with its single-field twin SP1 |
| `make_tensor.py` | tensor mode file of S2 from Track E's tensor solver (`tensor/spec/ref/tensor_ref.py`) on the two-field background |
| `mfcheck.py` | analyses: `predict`, `slice` (item 1), `kicks`, `cross` (review B5), `con` (M5), `spect` (M1-M3, M7), `ratio` (order of M1), `m4`, `bytes`, `hist`, `lean` (item 3), `tensor` (item 4) |
| `figstyle.py` | copy of `harness/style/figstyle.py` |
| `scripts/run_list.sh` | runs a list of processor runs (one core each, `MAXJ` at a time); executable keys `mf` (branch) and `nt` (tensor candidate) |
| `inputs/` | decks, mode files, `cases.json`, run lists `smoke`, `list_s2`, `list_b` to `list_h` (JOURNAL entries 2-10); deck variants `S2q` (noise_mode_scale_1, _2 in the deck), `S2_lean`, `M4_lean`, `S2_rst`, `S2T` (tensor sources), `SPq` (spectator deck with the mode-scale keys), `sr64_scalar_nf1` (Track E's SR deck with `nfields = 1`) |

## How to rerun

From the worktree root, every run registered (`--package tracks/E-stoch-inf/future/mf_check`); outputs under
`scratch/E-stoch-inf/<run_id>/` (disk /data, about 1.5 GB in all for this package):

    harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --package tracks/E-stoch-inf/future/mf_check \
        --cores 1 -- python3 tracks/E-stoch-inf/future/mf_check/make_cases.py '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... --cores 6 -- bash -c 'MAXJ=6 bash tracks/E-stoch-inf/future/mf_check/scripts/run_list.sh tracks/E-stoch-inf/future/mf_check/inputs/list_s2.list'
    harness/bin/nrpic-run submit ... -- python3 tracks/E-stoch-inf/future/mf_check/mfcheck.py slice '$NRPIC_RUN_DIR' --plus <S2 +1> --minus <S2 -1> --case S2
    ... mfcheck.py kicks|cross OUT --run <dir> --case S2|T3;  con OUT --runs ... --labels p1 m1 p05 m05 ncp ncm f1m f2m;
    ... spect OUT --run2 <SPp> --run1 <SP1>;  m4 OUT --runs <M4> --labels 32;  tensor OUT --run <S2T> --twin <p1>;
    ... bytes OUT --a ... --b ... --labels ... [--after T];  hist OUT --full R0 --cont R1 --after 1;  lean OUT --full p1 --lean L

The run ids of every verdict are in `CHECK.md` and in the manifests under `../../runs/`.

## Requests

See `CHECK.md`, section "Requests".
