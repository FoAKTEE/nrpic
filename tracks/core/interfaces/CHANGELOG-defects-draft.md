# Changelog draft: branch `core/defects` (on `core/tracks-acf`, release core-v0.12)

## Changes WITHOUT an option (read first)

1. **Every run with `potential = table` (or `potential_<I> = table`) changes its bytes.** The
   cubic Hermite polynomial of the table is evaluated in differences of the node values
   (`interfaces/table_potential.md` section 2). Before, V' carried an error eps V0/h whatever
   the slope (3e-8 to 8e-8 on Track E's flat table, of either sign from stage to stage; with
   the kicks on the run ended in a fault), and V'' an error eps V0/h^2. Measured size of the
   change: quartic table wave deck 3e-14 of <phi>, <Pi> over 320 cycles; two fields with a
   table field 1e-14 to 2.5e-14; Track E's homogeneous table decks: journal entry 6. Runs with
   closed-form potentials and runs without a scalar field: bytes of core-v0.12 (regression
   75 of 75; the decks of `problems/scalar`: journal entry 6).
2. **A run whose lockstep data of the stochastic sources are not finite stops at the end of
   that cycle with status 3** (guard report with the reason and the entry), for every
   potential; before, such a run went on (kicks off), was stopped a cycle later through the
   fields (kicks on), or faulted (table). Off with `<z4c_guard> stop_nonfinite = false`.
3. **`<particles> deposit_cap_spread = shape` with `deposit_shape = cic` stops at start-up**
   (status 1, one line naming pcs and tsc; decision 0073 item 2(a)); the branch printed a note.
   With pcs or tsc: bytes of `core_tracks-acf`.

## Options

None new.

## Python

`nrpic.scalar_field`: `read_potential_table`, `table_eval`, `potential("table", ...)`,
`potential_d2("table", ...)` (new: no twin of the table existed; no twin test changed).
`nrpic.sf_tt2.poisson_terms`: docstring only (which form defines the Poisson-gauge field).

## Interface texts

New `table_potential.md`; changed `tt_second_order.md` (sections 2, 5, 7, 8, 10: the u2 stencil
leak named as the cause of the 2e-3 floor on 16 < |n|^2 <= 64; (G.1) defines the Poisson-gauge
field, its difference to (9.1) the lattice uncertainty; the leak sentence corrected),
`deposit.md` section 8 (cic + shape stops).

## Not done

The conservative source filter at level faces (NEXT_SOURCE item 17): design and tests in
`JOURNAL-defects.md` entry 5, no source. The guard's test of the scalar field's own variables.
The u2 term inside `sf_tt2` comparisons. The card check (q0168) is queued, not judged.
