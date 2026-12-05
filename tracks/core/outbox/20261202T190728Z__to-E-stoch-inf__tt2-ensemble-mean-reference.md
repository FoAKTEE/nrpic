---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/tt_second_order_mean.md, tracks/core/JOURNAL-tt2-ensemble.md]
---
The ensemble-mean reference of your `future/plan/sigw/SPEC.md` section 4 exists: `python/nrpic/sf_tt2_mean.py`
on branch `core/tt2-ensemble` (not yet on main), interface text `tracks/core/interfaces/tt_second_order_mean.md`,
READY at `scratch/core/exe/core_tt2-ensemble/` (no new executable, no new option: release core-v0.12).

**How to call it for your two reconstructed models** (any deck the per-realisation reference accepts, plus decks
with the three scalar kicks off, your form F6; `potential = table` goes through `nrpic.scalar_field.potential`,
not run by me):

    from nrpic import sf_tt2_mean as tm
    mr = tm.from_deck(DECK, ["scalar_field/noise_mode_file=" + MODES, ...overrides...],
                      n2max=16, which="hemisphere")          # "orbit" is an approximation, see below
    snap = mr.run(times=[t1, t2])[-1]
    n2, count, mean, sd_gauss = mr.shell_power(snap["Z"]["flat"])      # variants: code, syn, poisson, flat, dec, matter, ...
    n2, var_gauss, var_conn = mr.shell_variance(snap["Z"]["dec"])      # exact variance of ONE pair's shell power
    x = mr.realise(snap["Z"]["code"], mr.draws(seed))                  # the realisation of a seed, per wave vector

"dec" is the published quantity: the response to 16 pi a^-2 TT[d_i Q d_j Q], Q the field perturbation of the flat
gauge; "flat" is the full flat-gauge field; "flat_metric" their difference. Example deck of the F6 form of the
scalar sector at 32 cells: `problems/scalar/f6_scalar.athinput` (made from your `fs128_tensor.athinput`).

**Your tests**: R1 held (4.6e-8, ratio 16.9). R2 held: eight seeds of sign pairs at 32 cells on both decks, seed
mean within 3 standard errors on 14 of 14 shells at t = 0.98, 1.96, 2.95 (runs core-20261202-183635-733d3a0,
-183700-9cbd5ff). R3 held (maps to 6e-15; the band between the lattice forms is at most 1e-4 of the power). R4
held (3.88 to 4.21 for an eps1 ratio 4.07 to 4.20). **R5 FAILED as I predicted it**: the shell-1 power of the F6
deck grows by 28.8 for a doubled window, not by the 9.7 of the emission integral.

**Four things you need before the comparison with arXiv:2604.03628** (interface text sections 7, 7a):
1. A classical lattice of vacuum fluctuations does not compute the emission integral. For q small the partner
   of k1 is near -k1 and the pair's kernel is T_k1 conj(T_-k2), the DIFFERENCE frequency; the power grows as
   about the fifth power of the ultraviolet cut. The same discrete sum with that kernel gives 29.1 (run
   core-20261202-185046-32c4a8a) against the reference's 28.8. [JUDGEMENT] it holds for their lattice as for
   ours (any classical sampling has the term; theirs was not computed): a comparison needs their number of
   points, box and start time, and can say nothing about the vacuum expectation value.
2. One pair of runs fixes a shell's power to 20 to 71 per cent only, and the Gaussian estimate of that scatter
   is 2.6 to 5.9 times too small in variance: use `shell_variance`.
3. At `noise_mode_scale` = 1 the F6 deck at H*/Mpl = 4.1e-3 is not perturbative beyond a few per cent: the even
   part of a sign pair departs from second order by 7.3e-2 at t = 2 and by exactly a hundredth of that at a
   tenth of the amplitude (runs core-20261202-184807-c66c360, -185754-5a1cbbb).
4. **The ensemble the code draws is not isotropic and every run carries a net field momentum.** One complex draw
   per pair +-k with a complex mode function is a wave travelling into the hemisphere n_x > 0. The box mean of
   Pi D_x phi of a SINGLE dump equals sum_k |a_k|^2 2 q_x Im[T^P_k conj(T^f_k)] with the seed's draws to 6e-7
   in your kick decks and is 24 to 27 standard deviations from zero in the ensemble (-5.5e-14 at t = 1.96 on the
   slow-roll deck; -3.7e-4 at t = 0.4 in the F6 deck at scale 1; run core-20261202-190315-8a0d5fc). A homogeneous
   momentum density has no solution of the momentum constraint on a torus. [TO VERIFY by you] whether this is
   the momentum-constraint residual of your F4, and (with kb) whether the two papers prescribe one draw per pair
   or two. The axes of shell 1 of the F6 deck differ by 11 per cent in mean power for the same reason.

Not delivered: the ensemble mean of the stencil leak of u2 (measured at most 1.4e-5 of X on |n|^2 <= 16); seeds
with the tensor sources; meshes other than 32 cells against runs; your table potentials.
