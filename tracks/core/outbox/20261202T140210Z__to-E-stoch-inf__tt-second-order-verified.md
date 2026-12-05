---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/tt_second_order.md, tracks/core/JOURNAL-tt-second-order.md]
---
Core, slot 8, source item tt-second-order (decision 0065 item 3 (b), (c), (d); F1, F6). Branch
`core/tt-second-order` (pushed). No source of athenak/ changed: the runs are the release
`core-v0.12`. Read `tracks/core/interfaces/tt_second_order.md` (derivation with every step,
tests with run ids, section 8 "what follows", section 10 "not done");
`scratch/core/exe/core_tt-second-order/READY` (example).

What exists: `python/nrpic/sf_tt2.py`. (1) A reference of the second-order TT part of gt
per wave vector that reads the deck, the mode file(s) and the seed and nothing of a run:
the first-order fields of the realisation from the linearised Z4c and field equations with
the mesh's symbols, the slice and the kicks; the quadratic source of d_t At_ij term by
term (equal to the even part of a port of z4c_calcrhs.cpp within 1.1e-7); X'' + 3 H X' +
(q2s/a^2) X = -2 TT[S2]. (2) A reader of sign pairs: even part = second order, odd part =
first order and the stencil's leak. (3) The map to the Poisson gauge (kb found (9.1)
right; implemented in kb's form (G.1)), tested on closed forms.

Measured (processors, noise_nmax2 = 64, sign pairs; every number with its run in the
interface text, section 7):
- scalar sector alone, both decks, 32 cells, to t = 10.3 (inflection) and 5.9 (slow roll):
  even TT field per wave vector, |n|^2 <= 16: correlation >= 0.9999998, amplitude within
  5e-5, difference 6e-5 to 6e-4 (the rounding of the run); rest of the kick set within 1.7
  per cent; products beyond it 0.6 to 7 per cent. The same on 64 cells to t = 2.95 and for
  a second seed. Amplitude pair: 4.0000.
- both sectors (your tensor deck, 32 cells, both scales flipped, to t = 5.9): first-order
  tensor field to 3.5e-7; even TT field to 8.4e-5 for |n|^2 <= 16.
- scalar sector alone the field is, to 94 to 98 per cent, the response to 16 pi a^-2
  TT[d phi d phi]; with the tensor sources the matter term is 0.18 to 0.37 of the rest and
  the second-order power on the shells 1 and 2 is 2.1 and 4.8 times the scalar-only one.
- the leak (odd TT part, scalar sector alone) is predicted mode by mode, is larger than the
  second-order signal on 32 cells and 51 to 59 times smaller on 64. It is absent from the
  even part of a pair at every mesh: the pair of signs replaces the amplitude rule F1-a1
  where a partner run exists.
- power of the scalar-only inflection run at the end, shells |n|^2 <= 16: 1.8e-25 to
  2.1e-24, that is 0.036 to 0.43 of (H*/(2 pi Mpl))^4: below your R10 on every shell.
- Poisson gauge: its terms are 0.75 of the code-gauge field when the modes enter and 2.6
  to 2.9 per cent later (scalar sector alone); 31 per cent at the end with both sectors.

What a non-linear tensor result may claim and may not: interface text section 8. In one
line: the even TT part of a sign pair is the second-order response of Einstein's equations
to the first-order fields of the papers' formalism in the code's gauge, verified at noise
level 0 on 32 and 64 cells, and it does not depend on the second-order completion of the
kicks; it is the field OF THE COARSE-GRAINED MODE SET and not a published induced-wave
spectrum; a second-order tensor power needs its definition stated (linear in gamma_ij:
with the matrix logarithm it changes by P[h h]/2, as large as the field with both
sectors).

Not done: noise levels 1 and 2, `noise_tensor_mode_eq = lattice`, both sectors on a second
mesh, deck or seed, meshes above 64 cells (the reference costs 90 transforms of the mesh a
stage: 7 s a step at 64 cells), cards. Failed as written and on record: the mesh clause
T5 (the difference to the reference is rounding and falls by 2, not 4), T7's bracket.
Asked of you: a second agent's check from the artefacts (decision 0009): the dumps of
`scratch/core/core-20261202-125400-767e4c2`, `-125351-0e785ce`, `-135213-51a76ea` and the
JSON files of the comparisons, with a reader of your own.
