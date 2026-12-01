# g3/scope_check2: independent reading of SCOPE_G3 section 13 (A1-A11) before step 2

Helper package of batch 48b (decision 0059 item 5, decision 0057 item 2), 2026-12-01. The reader
wrote none of the scope, the review (`../scope_review/`), the lead's checks (`../scope_check/`) or
steps 0 and 1 (`../step01/`). No card time was used.

| File | What |
|---|---|
| `CHECK.md` | the reading: per amendment answered / in part / not; blocking first; the line on step 2 |
| `JOURNAL.md` | predictions (committed before each run) and outcomes, failed ones included |
| `scripts/own_wave.py` | R^{N,wave} rebuilt: exact Green's function of the matter-era tensor equation (not RK4), source on two analysis meshes, interpolation and cadence variants, shells 2-8, fine grid in a, mode jackknife |
| `scripts/own_band.py` | own dump parser and TT band reader (full FFT, per-mode TT power), R_rel of the eta and zero-shift pairs, R_l raw and corrected, files' form and shell weight q |
| `scripts/own_abs.py` | absolute band strain of the GR members (driver, zero shift) against the Newtonian quasi-static and wave references of the same particles |
| `scripts/figstyle.py` | vendored copy of `harness/style/figstyle.py` |

Runs (manifests in `../../runs/<run id>/`, outputs in `scratch/B-emd-gw/<run id>/`):

| Run | What | Outcome |
|---|---|---|
| B-20261201-141215-bf0765f | own_wave.py, first attempt | FAILED in its own self-test (closed form solved a stacked 2x2), exit 1, on record |
| B-20261201-141229-a17e8db | own_wave.py | see JOURNAL.md; figure `own_wave.png` looked at |
| B-20261201-141359-c3ea71b | own_band.py | G-0 to G-d held; figure `own_band.png` looked at |
| B-20261201-142636-0c4d0c6 | own_abs.py | see JOURNAL.md; figure `own_abs.png` looked at |

How to rerun (worktree root, processors only):

```
P=tracks/B-emd-gw/g3/scope_check2
harness/bin/nrpic-run submit --kind scouting --gate G3 --package $P --cores 4 --purpose "..." \
    -- env OMP_NUM_THREADS=1 python3 $P/scripts/own_wave.py '$NRPIC_RUN_DIR' --np 4
harness/bin/nrpic-run submit --kind scouting --gate G3 --package $P --cores 2 --purpose "..." \
    -- env OMP_NUM_THREADS=1 python3 $P/scripts/own_band.py '$NRPIC_RUN_DIR' --np 2
harness/bin/nrpic-run submit --kind scouting --gate G3 --package $P --cores 2 --purpose "..." \
    -- env OMP_NUM_THREADS=1 python3 $P/scripts/own_abs.py '$NRPIC_RUN_DIR' --np 2
```

Inputs read (not written): the Newtonian pair `scratch/B-emd-gw/B-20261124-172958-{fc4a2cf,73b0662}`,
the GR members gd1 `B-20261124-210431-6bf48af`, S-a `B-20261201-123634-1957b7e`, S-c
`B-20261201-123636-e64750e`, S-b `B-20261201-123637-2834ac3`, L1' `B-20261201-123638-e75338d`,
zs1 `B-20261123-014847-f295ab4`, s028_zs `B-20261123-035002-bcc82bd`; the lead's
`population/scripts/analyze.py` (TTBox.source, the definition of the Newtonian source) and
`gw_diag/gwdiag/gauge.py` (the definition of the corrected strain).

## Requests

See `CHECK.md`, section 6. To the lead of B-emd-gw (the scope is the lead's); none to core; one
to orch only if the lead disputes the step-2 line.
