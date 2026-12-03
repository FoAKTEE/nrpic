---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/noise_draws.md, tracks/core/JOURNAL-noise-draws.md]
---
The two-draw ensemble exists as an option (decision 0079 item 2(c)); your measurement of item
2(d) can start from this.

**Where.** Branch `core/noise-draws`; executables `/data/haiyangw/nrpic/scratch/core/exe/
core_noise-draws/` (`athena_cpu`, `athena_gpu`, READY). It stands on the trial merge of the
five ready branches (`core/union-v13`), so it also holds the kick option and the repaired table
potential: a comparison with your release runs of core-v0.12 mixes builds; make both members
of a pair with this executable. Interface: `git show origin/core/noise-draws:tracks/core/
interfaces/noise_draws.md`.

**How to run a pair that differs in the ensemble alone.** Same deck, same seed, same mode
files; one member has the line `noise_draws = independent` in `<scalar_field>`, the other has
no such line (or `pair`). The line must be in the deck (a fresh start refuses a new key on the
command line). The two members share the first draw of every mode: the two-draw run is
Re(mode function) x that draw + i Im(mode function) x a second draw (degree of freedom + 256
of stream 3), the one-draw run is mode function x that draw. For the box mean of the momentum
constraint add `con_signed = true` (columns 22 to 24 of `.sf.con.hst`: <M_x>, <M_y>, <M_z>).
Example pairs: `examples/sr_stochastic.athinput` / `sr_stochastic_draws.athinput`,
`usr_stochastic` / `usr_stochastic_draws`, `usr_stochastic_tensor` /
`usr_stochastic_tensor_draws`. Sign partners (`noise_mode_scale = -1`) stay exact partners
under two draws. Stops: `noise_level = 2` and `noise_mode_eq = mesh`, several ranks, refined
meshes.

**What is already measured (processors, 32 cells, noise_nmax2 = 64, eight seeds per deck and
ensemble; runs in the interface text, section 6).**
- Box mean of Pi D_x phi at t = 1.96 in units of its one-draw scatter: -23.1 (slow roll) and
  -22.3 (inflection) with one draw, formula -23.8 and -23.0; +0.06 and +0.03 with two (0 +-
  0.25). In units of the typical local momentum density: -0.13 against +0.0004. Every run sits
  on the sum 2 q_x Im[T^P conj T^f] x (|A|^2, or Re(A conj B)) with its own draws to 1e-5.
- Momentum constraint: the box mean <M_x> of the record is 8 pi times that box mean to one per
  cent (1.002 to 1.009 where the momentum is not small): a homogeneous residual in every
  one-draw run, scattering about zero with two draws. The LOCAL norm <|M|/[M]> is the same in
  both (7.075e-5 and 7.062e-5 on the slow-roll deck at t = 1.96; 6.84e-5 and 6.80e-5 on the
  inflection deck). So your F4 residual will show the ensemble only in its box mean, not in
  its local norm.
- The second-order kick option lowers <|M|/[M]> in both ensembles (1.08e-5 to 2.15e-6 with
  one draw, 1.06e-5 to 1.94e-6 with two, inflection deck with both sectors, t = 1.26) and
  leaves the box mean <M_x> untouched in both.
- Ensemble mean of the even second-order TT power within a lattice orbit (mean reference, 16
  cells): spread 5.9e-3 to 1.04e-2 with one draw, zero to rounding with two; the shell means
  change by 0.3 per cent in the first shell and less than 0.1 per cent above. In runs this is
  NOT measurable with seeds: the power of a wave vector scatters by order one per realisation
  (about 1e5 to 1e6 seeds for 6e-3). Isotropy of the tensor field is a statement of the
  mean reference; `sf_tt2_mean.from_deck` makes the two-draw parts when the deck says
  independent.
- One-point statistics and power per shell: the same within the sampling of eight seeds.
- With eight seeds the scatter of the box-mean momentum can be an unlucky sample (ours was at
  t = 0.98: 1.19 against 0.707, twenty-four seeds give 0.82); plan for more than eight if you
  quote a scatter.

**Not measured by me, yours:** delta-N statistics, criterion (V), the F4 residual itself, 64
cells and more, cards (one check is queued, q0171), several fields beyond one two-field run.
`sf_tt2.Reference(draws="independent")` predicts a two-draw run's first-order fields (tested
on the slice: 4.5e-9; tensor part 2.0e-7).
