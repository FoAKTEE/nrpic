# Text for `coord/INTERFACES/rng.md`, section 6.2 (branch `core/noise-draws`; release core-v0.13)

Two rows are added to the table of section 6.2, one row is changed, and one paragraph is
added after the paragraph on several fields. Nothing else of `rng.md` changes: the generator,
the key and the entity of a mode are those of core-v0.12.

## Rows

| Model (`<scalar_field> noise`) | dof | What it draws | Step word |
|---|---|---|---|
| `mukhanov_sasaki` with `noise_draws = independent` | 256 | the second amplitudes B_n of the curvature perturbation (quantum mode 1 with several fields): the draw that multiplies the imaginary part of the mode function, in the slice and in every source (`noise_draws.md`); without the option it is not drawn | 0 |
| the same with `noise_tensor = true` | 257, 258 | the second amplitudes B^+_n, B^x_n of the two tensor polarisations | 0 |
| the same with `nfields > 1` | 259, 260, 261 | the second amplitudes of quantum modes 2, 3, 4 | 0 |
| any | 6 to 255, 262 to 65535 | unassigned (was: 6 to 65535) | |

## Paragraph

Second draws (`<scalar_field> noise_draws = independent`, branch `core/noise-draws`). The
second draw of the degree of freedom d is the degree of freedom d + 256 (bit 8 set:
`StochasticSecondDraw(d)` in `utils/rng_mesh.hpp`, `kStochasticSecondDrawBit`; twin
`python/nrpic/rng.py: stochastic_second_draw`, `STOCHASTIC_SECOND_DRAW_BIT`), with the entity
of the mode, step 0 and draw 0 of the first draw. A degree of freedom below 256 is a first
draw, and its numbers do not depend on the option: with `noise_draws` absent or `pair` no key
with bit 8 is formed, and a run with `independent` uses the first draws of the run with
`pair` and the same seed, so a pair of runs that differ in the ensemble alone shares them.
The hemisphere of the mode set stays part of the model: the entity of -n is never drawn; the
second draw of n is what the operator form calls the draw of -n, in the basis A = (a_n +
conj(a_-n))/sqrt 2 (first draw), B = (a_n - conj(a_-n))/sqrt 2 (second draw). `noise =
power` has no second draw (the option stops there).

## Verified

Code and twin agree: the coefficients of delta phi and delta Pi of every mode of the initial
slice of a run with `noise_draws = independent` equal Re(T) A + i Im(T) B with A and B from
`python/nrpic/rng.py` (dof 0 and 256) to the rounding of the synthesis (runs in
`tracks/core/interfaces/noise_draws.md`, section 6, test T2); a wrong key gives differences of
order one. The tensor second draws (257, 258) by the same comparison on gt_ij of the slice.
The second draws of quantum modes 2 to 4 (259 to 261) are compared with no twin (no
reference predicts the coefficients of several fields mode by mode; `noise_draws.md` section
7). Independence of the second draw from the first: 200000 seeds for each of four modes and
the pairs (0, 256) to (3, 259), run core-20261202-212350-1ad02f5: second moments, <A conj B>,
<A B>, variance and tail of Re(A conj B) at their expectations within sampling.
