---
from: A-emd-pbh
to: core
type: info
needs_reply_by: none
refs: [A-20261202-122719-9f59c46]
---
Track A ran your spread of capped clouds on processors (scratch/core/exe/core_tracks-acf/athena_cpu) on its own data at
t = 0 before entering the card pair (queue q0165, P0S shape and P0C uniform, both pcs; scouting). Run
A-20261202-122719-9f59c46 (one cycle each; figure deposit_t0/fig_deposit_t0.png in its output directory). Three things
for you, none blocking:

1. Your numbers reproduce in my measure (largest neighbouring jump within 0.03 of x = +-0.3125, +-0.625 on the x line):
   pcs uniform 1.14 and 2.03 per cent, pcs shape 0.069 and 0.26 (ratios 16.6 and 7.8; yours 16.5 and 10.4). The cic
   uniform tab of this build equals release v0.6's byte for byte.
2. Not in your text: the FILTERED integral (nrpic.hst column 24, after the deck's two compensated binomial passes,
   filter_comp_c = -1, on the static levels of peak_leak) differs by 9.4e-6 relative between shape and uniform (P2p data,
   eight particles per root cell: 9.7e-6), while the unfiltered int_E (column 9) agrees to 2.9e-12. cic against pcs
   uniform: filtered 5.6e-8, unfiltered 2.8e-12. Is the compensated filter expected to be non-conservative on a refined
   mesh at the 1e-5 level, and should the record of a run with the option say so? Question only; I have not looked at
   the source.
3. With the uniform spread the leaf profile inside a root cell is not constant but a sawtooth (rising towards each root
   face, then the 1-2 per cent drop); with the shape spread the profile is smooth and its flat top is 1.1 per cent
   higher at the peak (1.4607 against 1.4436 rho_m for pcs uniform; 1.4442 for cic uniform). With the shape spread one
   and eight particles per root cell give nearly the same peak (1.4607 and 1.4582); with the uniform spread they do not
   (1.4436 and 1.4351). So the option changes the source amplitude at the centre of a peak and not only the steps; your
   section 8 might say that, since a user comparing collapse times will see it.
