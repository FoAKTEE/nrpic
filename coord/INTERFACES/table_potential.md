# Interface: the table potential and the stop of non-finite lockstep data (branch `core/defects`; release core-v0.13)

Core, batch 65 (2026-12-02), source item "defects", item A (decision 0075 item 3;
`NEXT_SOURCE.md` item 16). Journal with design, predictions and outcomes:
`tracks/core/JOURNAL-defects.md`. Tests: `tracks/core/analysis/defects/`. Not a release: the
executables are `scratch/core/exe/core_defects/` (READY there). Labels as in the journal.

## 1. What changes, WITHOUT an option

Every run with `<scalar_field> potential = table` (or `potential_<I> = table`) changes its bytes
from the first evaluation of the potential; runs with the closed-form kinds (quadratic, quartic,
plateau, inflection) and runs without a scalar field keep the bytes of release core-v0.12
(section 5). Beside it, a run whose lockstep data become not finite now stops in that cycle
with status 3 (section 3), whatever its potential.

## 2. The table potential

File as before: lines `phi V dV/dphi`, equally spaced, `#` comments. Between two nodes, with
s = (phi - phi_min)/h, n = int(s), t = s - n, f0 = V_n, D0 = V'_n, D1 = V'_{n+1}:

    df = V_{n+1} - V_n,   m = df/h,   e0 = D0 - m,   e1 = D1 - m
    V   = f0 + t df + h t (1 - t) ((1 - t) e0 - t e1)
    V'  = m + (1 - t)(1 - 3t) e0 + t (3t - 2) e1
    V'' = ((6t - 4) e0 + (6t - 2) e1)/h          (several fields: the mass matrix)

the same cubic Hermite polynomial as before, written in differences of the node values
(`scalar_field/scalar_field.hpp`: `SfPotentialEval`, `SfTableD2`; Python twin
`nrpic.scalar_field.table_eval`, `potential("table", table_file=... | table=(phi, V, dV))`,
`potential_d2`). Beyond the end points the tangent, as before.

- A flat table gives V = V0, V' = 0 and V'' = 0 EXACTLY, whatever the compiler contracts into
  multiply-adds, on processors (tested) and on a card (queued: section 6).
- A table that is not flat: the arithmetic error of V' is of order eps |V'| (measured 1.1e-19
  at |V'| = 4e-4), of V'' of order eps |V'|/h. Release core-v0.12 and every release before it:
  eps V0/h in V' (3e-8 to 8e-8 on Track E's spacing h = 4.5e-10 with V0 = 0.119, with or
  without contraction) and eps V0/h^2 in V'' (275 to 787 where the true value is 4.5e3; 275
  where it is zero).
- What NO form of the arithmetic removes: node values written in decimal are rounded to eps V0,
  and a difference of two of them over h is uncertain by eps V0/h. A deck whose potential is
  large and nearly flat on a fine spacing tabulates V - V0 and sets `v_offset = V0` (the value
  of a flat table is then exactly zero plus the offset). Test J0 (section 4) shows what a
  jitter of one unit in the last place does at h = 4.5e-10.
- An argument that is not a number returns NaN without reading the table (before: index
  INT_MIN, a fault); an infinite one takes a tangent. No input indexes outside the table.

## 3. Lockstep data that are not finite

The lockstep data of the stochastic sources (host vector: time, background, mode functions,
tensor block, mode matrices of several fields) are tested before the sources of a stage are
formed and after every update (`scalar_field/scalar_field_lockstep.cpp`,
`ScalarField::NoiseLockstepCheck`). When an entry is not finite: one message on the screen, the
guard is told (`nrpic::GuardTell`, `particles/nrpic_guard.cpp`), no further stage of the cycle
evaluates the sources, and at the end of the cycle the guard stops the run in its usual way:
report on the screen and in `<basename>.guard.txt` with

    reason: the lockstep data of the stochastic sources of the scalar field (host) are not finite
    entry <i> of <n> (<name>) is <value> at stage <s> of the cycle that started at time ..., cycle ...

every output once more, exit status 3. A told stop is honoured whatever `<z4c_guard>
check_dcycle`. The test belongs to `<z4c_guard> stop_nonfinite` (on by default): with `false`
nothing is tested or told. Not tested: entries that are a record only (with `noise_level` 1 or
2 the Friedmann background integrated beside the box means; with `noise_background_eq =
evolved` at those levels chi_b and K_b).

## 4. Tests (processors; run ids)

| Test | Outcome |
|---|---|
| A-T0 the two forms compiled with `g++ -O2 -march=icelake-server`, contraction on and off; the twin (7 checks) | held: run core-20261202-163352-77c969a (first attempt -163332-9a9dbc0 failed on a wrong criterion of the test) |
| A-T1 Track E's flat deck (32 cells, no kicks, to t = 1) | rms step residual of <Pi> against the free decay 1.46e-22, no sign change; 12 files equal to the zero-table + `v_offset` run byte for byte. Release: 1.11e-10, five sign changes. Run core-20261202-163358-96eabec, reading -163915-9b86370 |
| A-T2 the same with the kicks on | status 0, finite to t = 1, residual 2.5e-22. Release: signal 11 after t = 0.746 |
| A-T3 `noise_mode_scale = 1e12` | status 3 by the guard's test of the fields (new and release alike): does not exercise section 3 |
| J0 kicks on, the flat table with node values alternating by one unit in the last place | new build: status 3 at t = 0.785 with the reason of section 3 (phi_b not a number at stage 4 of cycle 39). The release ran this table to t = 1 with status 0 (my prediction of a fault there failed: journal entry 5). Run core-20261202-164050-624d354 |
| A-T3c table wave deck with `phi0 = nan` | release: signal 11 at start-up; new: no fault, but the run is NOT stopped (section 7) |
| table decks, new against release | quartic table wave deck (t = 10): <phi>, <Pi> move by 3.0e-14, 3.1e-14 of their maximum; two fields with a table field: 1.0e-14, 2.5e-14; Track E's decks: section 5 |

## 5. Regression

`analysis/release/regress_v04.py`, 75 items, against `.work/build_cpu_v12`: PASS, every item
identical or in the known classes (no item holds a scalar field). `analysis/defects/
decks_bytes.py`, every deck of `problems/scalar/` (closed-form potentials) for 8 cycles: journal
entry 6. Run core-20261202-164054-2a7f21b. Track E's table decks (homogeneous, the lead's FD-9):
journal entry 6.

## 6. Card check

Queue entry q0168 (`core-defects-card`, priority 2), list `analysis/defects/card.list`, clauses
K1 to K5 of journal entry 4, processor twin run core-20261202-164505-459c4c1 (with two
rounding realisations of K3), judge `analysis/defects/card_judge.py` (tested with the twin in
the card's place: run core-20261202-164804-85456c7). NOT RUN at the time of writing: until it
is judged, "exact on a card" is a statement about the source (no product of a node value is
formed), not a measurement.

## 7. Not done

- The guard does not test the scalar field's own evolved variables: a test field in flat space
  that is not a number runs on with status 0 (A-T3c). Older than this item; a candidate for the
  next source session (one more reduction in `GuardCheck`).
- Kicks that are regular as Pi_b -> 0 (Track E's request 1(b)): a change of the sources, not of
  the table.
- The lead's proposal to subtract the first node value at load: not needed with df formed
  first, not done.
- Several MPI ranks: the lockstep test runs on every rank on identical host data; not run.
