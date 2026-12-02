# draws: pairs of runs that differ in the ensemble of the draws alone (Track E lead, batch 70)

Decisions 0078 item 2, 0079 items 1-2, 0080 item 2(d). Processors only (scouting, decision 0013), 0 card-hours.
Executable `scratch/core/exe/core_noise-draws/athena_cpu` (branch core/noise-draws on core/union-v13; option
`<scalar_field> noise_draws = pair | independent`; READY of that directory). Readers are Track E's own
(`kick2/dn_pairs/scripts/dn_read.py` functions, the G3 table map, the con.hst record), not core's.

## Entry 1 (2026-12-02 14:20 PST): design and prediction, before any run

Design. The pair ensemble (one complex draw per pair of opposite wave vectors, paper B as printed, our default) is
the eight seeds x two signs already run by kick2/dn_pairs, members `fp00i`, `fm00i` of run
E-20261202-124925-ab2a243 (the G3 deck at 32^3, band |n| <= 8, seeds 20262000-20262007, s = +1 and -1, option
absent, executable core_kick-order2b, whose bytes with no option are those of core-v0.12). New here: the same 16
members with `noise_draws = independent` (`inputs/usr_prod_draws.athinput` = the G3 deck plus that one line;
`inputs/draws32.list`, members `ip00i`, `im00i`), and one control `cp000` (`noise_draws = pair` on the new
executable, seed 0, s = +1). Same seed = same first draw; the second draw (dof 256 of stream 3) is new, so a seed's
two members are different but correlated realisations.

Derivation I rely on (core's, decision 0080 item 2, restated so it can fail here): at first order every mode of the
code evolves by a real linear map of its (phi, Pi, metric) values at the kicks, and all kicks of a mode use the same
draw. With one draw a mode is c xi, with two Re(c) xi1 + Im(c) xi2: the same expected |c|^2 for every field and the
same same-point covariance Re(c d*) between any two fields. So every ONE-POINT moment of first-order fields (var of
phi, Pi, chi, K, zeta at first order, their covariances at a point) has the same expectation; what differs is the
cross-spectrum's imaginary part, odd in k: the box mean of the momentum density Pi D_i phi and everything built on
it (the box mean of the momentum constraint; nonlocal second-order terms that couple a field to another's gradient).

Predictions (D1-D6), judged on the eight seeds at the G3 reading time N_f (dump 4) and, where stated, every dump:

- D1 (control): cp000's dumps (`usr.sf.0000k.dump`, `.modes`) and `usr.sf.hst`, `usr.sf.con.hst` equal fp000's
  byte for byte. Refuted by any differing byte.
- D2 (one-point first order): pair-averaged var(zeta), var(phi), var(Pi) differ between ensembles by a paired
  relative amount within 2 s.e. of zero. Scale: var(zeta) per-seed sd 4.1 per cent in the pair ensemble
  (dn_pairs.json: 4.413e-3, sd 1.81e-4), so the s.e. of a paired difference is about 1.5-2 per cent and the test
  resolves 3-4 per cent only. The (V) excess (+0.30 per cent at 128^3) is ten times below that: for (V) the test
  is the derivation plus a bound, not a measurement. Refuted at > 3 s.e.
- D3 (local coefficient and skewness): a_zeta = 6.7575e-3 (per-seed sd 7.3e-6, 0.11 per cent; dn_pairs) is set by the
  local end-surface map (a_zeta + a_R = 6.9466e-3, a function of the fields at a point) and by the state a_R =
  1.89e-4 (sd 3.9 per cent). I expect the map's part unchanged to 0.1 per cent and a_R unchanged within 2 s.e. of a
  paired difference (about 2-3 per cent of a_R); the skewness (= 6 a sigma to 1 per cent) moves with sigma by
  realisation only: Delta skew / skew within 2 s.e. Tail counts beyond +-2 and +-3 own sd: ensemble means within
  2 s.e. Refuted: |Delta a_R| > 3 s.e. or Delta of the map's part > 0.3 per cent.
- D4 (box mean of the momentum constraint, con.hst columns 22-24): pair members carry a homogeneous residual whose
  sign is the same in every seed for at least one component (mean over seeds > 5 s.e. from zero); s = +1 and -1
  give the same value (it is quadratic in the amplitude). Independent members: the mean over seeds within 3 s.e. of
  zero in every component. Refuted if the pair mean is < 3 s.e. or the independent mean > 3 s.e. from zero.
- D5 (local momentum-constraint norm, columns 7 <|M|/[M]>, 9 <|M|>/<[M]>, 15 rms|M|): the same in both ensembles
  within 2 s.e. of a paired relative difference at every dump, and |<M>|/rms|M| < 0.1 in the pair members at N_f
  (core: the local norm is the same; then the box mean must be a small part of it). Refuted: a paired relative
  difference > 3 s.e. and > 2 per cent.
- D6 (box mean of the momentum density from the dumps, <Pi D_i phi> with spectral derivatives): pair > 5 s.e. from
  zero along the axis of D4, independent within 3 s.e.; 8 pi times it equals the con.hst box mean to a few per cent
  (core: one per cent).

What would change the track's statements: a failure of D2 or D3 (a one-point or delta-N statistic of G3 that moves
with the ensemble); a failure of D5 (the F4 residual and the constraint norms of G2 would then depend on it).
