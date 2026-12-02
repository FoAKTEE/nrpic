# future/f12: first science decks with several scalar fields on release core-v0.12 (F12 first part, F7)

Helper package of E-stoch-inf, batch 59, 2026-12-02 (decision 0058 items F12 and F7; decision 0071). Executable: the
release processor build `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena` (core-v0.12, read-only); 0 card-hours.
Specification `../plan/mf/SPEC_MULTIFIELD.md` with its accepted amendments (section 8), Track E's independent check
`../mf_check/CHECK.md`, interface `coord/INTERFACES/multi_field.md`. Predictions and outcomes, failed ones included:
`JOURNAL.md` (entries 0-6). Labels as CLAUDE.md; every number carries a run id.

**Decision 0069, said once for every second-order number below:** the release's kicks are first order; the kick
option completed at second order (`noise_kick_consistent`, branch `core/kick-order2`) is not in core-v0.12 and does not
run with several fields; the first-order formalism does not fix second-order scalar quantities. Every even part,
sign-pair or f_NL-like number of this package is the first-order kick's number and may change by order one under a
second-order completion.

## Contents

| Path | What |
|---|---|
| `JOURNAL.md` | predictions before each run, outcomes after (entries 0-6) |
| `CARDS.md`, `inputs/card_f12.list` | the 128^3 card entries proposed to the lead (C1 = SPEC M8, C2, C3), criteria fixed before any card run, card-hours, disk |
| `scripts/f12ref.py` | references: `make` (decks and mode files; my Bunch-Davies modes on paper B's background), `predict` (spectator power and energy, second-order estimate, transfer T_RS by my own integration in e-folds, separate-universe delta N, f_NL, one-point detectability); extends `../plan/mf/twofield_ref.py` (imported) |
| `scripts/f12ana.py` | analyses: `kicks` (M10, M11), `cross` (M12), `step` (M11 at half the step), `spect` (spectator spectrum, chi-R correlation), `twin` (amended M1 (ii)), `pair` (second order by the spectator's sign and scale), `cmp` (even parts across meshes), `turn` (transfer through the turn, overall sign pair); uses Track E's `../mf_check/mfcheck.py`, `mfref.py` (imported, with this directory's inputs) |
| `scripts/run_list.sh` | processor runs of a list file with the release build (`MAXJ` at a time) |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/` | decks `SPQ{32,64}{p,m,z,p2}` (paper B's quadratic inflaton + massless spectator, spectator mode scale +1, -1, 0, +2), `SF32` (single-field twin = paper B's deck), `TQ32{p,m}` (double-quadratic turn of mf_check M4, both scales +1, -1); mode files `SPQ_modes.txt` (u_11 from the release's `ladder/inputs/modes_n64.txt`, u_22 mine), `TQ_modes.txt` (copy of `../mf_check/inputs/M4_modes.txt`, byte-identical); `cases.json`; run lists `list_a32`, `list_b64`, `list_c` |

## How to rerun (from the worktree root; each step registered)

    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/E-stoch-inf/future/f12 --cores 1 --purpose "..." \
        -- python3 tracks/E-stoch-inf/future/f12/scripts/f12ref.py make '$NRPIC_RUN_DIR'      # then copy decks, modes, cases.json to inputs/
    ... --cores 3 -- bash -c 'MAXJ=3 bash tracks/E-stoch-inf/future/f12/scripts/run_list.sh tracks/E-stoch-inf/future/f12/inputs/list_a32.list'
    ... (list_b64, list_c the same way)
    ... -- python3 tracks/E-stoch-inf/future/f12/scripts/f12ref.py predict '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/future/f12/scripts/f12ana.py <kicks|cross|step|spect|twin|pair|cmp|turn> '$NRPIC_RUN_DIR' [options]

The exact analysis command lines are in the manifests of the runs named below (`../../runs/<run_id>/manifest.json`).
Disk: lean dumps (`dump_vars`, 17 variables, 13 for the twin): 32^3 runs about 0.1 GB each, 64^3 runs about 0.8 GB
each; this package wrote about 6 GB under `scratch/E-stoch-inf/` (README section "Disk").

## Results

(Filled from the journal at the end of the session; see below.)

## Requests

(See the end of this file.)
