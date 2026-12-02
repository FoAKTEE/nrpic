# DRAWS: which statements of Track E could depend on the ensemble of the draws

Lead of E, batch 70 (2026-12-02). Decisions 0078 item 2, 0079 items 1-2, 0080 item 2(d). Our runs follow paper B's
printed prescription (one complex draw per pair of opposite wave vectors; decision 0079 item 2(a)); the two-draw
ensemble exists as an option on `core/noise-draws` (decision 0080 item 2). Measured here on processors, scouting, at
32^3 with the band |n| <= 8, the G3 deck, eight seeds x two signs per ensemble (`draws/JOURNAL.md` entries 1-2; runs
E-20261202-220215-015ea59 members, E-20261202-223858-697c3bf and E-20261202-225200-f7f7997 readings; pair members of
E-20261202-124925-ab2a243 shown byte-identical to the option's pair members, D1).

**Derivation** (core's, decision 0080 item 2, restated in draws entry 1 so the runs could refute it): at first order a
mode is c xi with one draw and Re(c) xi1 + Im(c) xi2 with two; every same-point covariance of first-order fields is
Re(a b*) in both, so every ONE-POINT moment of first-order fields has the same expectation. What differs is the odd,
imaginary part of the cross-spectrum: the box mean of the momentum density and what is built on it.

| Statement (where) | Can it depend on the ensemble? (derivation) | Measured here, independent vs pair (8 seeds, 32^3) | Status |
|---|---|---|---|
| Spectra per mode and shell; freezing (G1; G2 SR/USR spectra; note Figs. 3, 5) | no: first-order power per mode is the same in expectation | not re-measured | unchanged |
| One-point widths of phi, Pi, K, R (note Sec. III E; repro B4, B4c; A4) | no (same-point covariances) | var phi, var Pi: -2.97 +- 1.21 per cent at t >= 7.85 (2.45 s.e.), +4-5 +- 7-8 per cent at t = 2.65 | unchanged; one 2.45-s.e. deviation open at eight seeds |
| (V) of G3, variance of zeta over the one-patch reference (+0.30 +- 0.06 per cent) | first-order part: no; the measured excess is mesh-dependent at first order (G3 OPEN.md batch 70) and only 8.6e-5 of it scales with s^2 | var zeta -2.97 +- 1.21 per cent: the test resolves a few per cent, ten times the excess | unchanged by derivation; not testable by eight seeds at its own size |
| (T) of G3: skewness and tails of zeta, local coefficient a_zeta (end-surface map) | no for the map's part (a function of same-point fields) | a_zeta +1.0e-6 +- 4.1e-6 (1.5e-4 relative); map part unchanged to 2e-7; skewness -2.1 per cent (1.7 s.e., = the sigma change); tail counts within 1.2 s.e. | unchanged |
| State part of the delta-N skewness, a_R (G3 GATE_REVIEW R2; kick2 bracket) | possible in principle (nonlocal second order) | a_R -0.55 +- 2.2 per cent (0.25 s.e.) | no change seen at 32^3 |
| Box mean of the momentum constraint (F4 residual; G2 constraint records with con_signed) | YES: 8 pi times the box-mean momentum | pair: <M_x> 51 s.e. from zero at t = 2.65, = 8 pi <Pi D_x phi> to 0.3 per cent; independent: within 2.1 s.e. | depends: statements on it carry the ensemble (caveat of decision 0078 item 2 stays) |
| Local momentum-constraint norm <\|M\|/[M]>, rms\|M\| (G2 U-A4' halving and records; F4 local; kick2) | only through the box-mean part, which is at most 6 per cent of rms\|M\| (t = 0) and 5e-4 later | -2.8 to +1.9 per cent, every dump within 2.85 s.e. | unchanged within 3 per cent; the local residuals read so far are not explained by the net momentum (as core found) |
| A second homogeneous residual of M from t = 5.25 on, equal in x, y, z (found here) | not the momentum (present with both ensembles) | -3e-17 at t = 5.25, +3e-18 at N_f; 1e-3 of rms\|M\| | new, open; no cause named |
| Hamiltonian constraint norms (G2) | box mean is a same-point quadratic: no; local: no at first order | not measured | unchanged by derivation |
| First-order tensor power, ratio r, TT fraction (G2T T1-T10) | no (per mode) | not measured | unchanged |
| Isotropy of the mean second-order TT field; shell means (tt2/check, decision 0078 item 1, F1) | YES (0.6-1 per cent within an orbit, 0.3 per cent on the first shell; core) | not measurable with seeds (core: 1e5-1e6 seeds) | depends; ensemble-mean reference only |
| Early USR widths not reproduced (B4c, decision 0079 item 4) | no (one-point) | as row 2 | unchanged |
| Level-2 backreaction rows of the note | the option is not built at noise level 2 (decision 0080 item 2(b)) | not testable | open by construction |

Reading [JUDGEMENT]: nothing that gates G1, G2, G2T or G3 signed rests on a quantity the ensemble changes in
expectation, except the box mean of the momentum constraint (a constraint record, not a gate number) and the
isotropy of the second-order TT mean (not a signed claim). The one-point statistics move by at most a few per cent in
eight seeds (one 2.45-s.e. deviation in the variance, open). The isotropic box-mean residual of M at late times is a
new item for core's list.
