# draws/check journal (Track E helper, batch 74)

Second-agent check of the two-draw ensemble of release core-v0.13 (`<scalar_field> noise_draws`),
decision 0080 item 2(c). Processors only, at most 6 cores, 0 card-hours.

## Entry 0 (2026-12-03 14:15 PST): order of work

Merged main (2cfc1e73d). Read before writing my derivation: CLAUDE.md, CHARTER to "Owners",
decisions 0010, 0016-0019, 0080; the knowledge base's reading of the papers
(`origin/kb/main:tracks/kb/lead_b68/DRAWS.md`); the lead's `stage/DRAWS.md` and `draws/JOURNAL.md`.
NOT read yet: core's `JOURNAL-noise-draws.md`, `coord/INTERFACES/noise_draws.md`,
`coord/INTERFACES/rng.md` section 6.2 (changed by the release), the source. `DERIVATION.md`
is committed first.

## Entry 1 (2026-12-03 14:35 PST): prediction for the Monte Carlo check of the algebra

Run: `scripts/mc_derivation.py` (numpy, one core, seconds). Lattice 16^3 in index space, a
complex (u, p) per |k| chosen at random with a fixed Im(u p^*) per shell, three ensembles: (i),
(ii) in the operator form (2.2), (ii) in the form (7.2) with the first draw kept.
Prediction: every number of the formulas of DERIVATION.md sections 3-5 and 9 items 5-6 is met
within 4 Monte Carlo standard errors: power per mode equal in the three; Im of the per-mode
cross-spectrum on H = Im(u p^*) in (i), 0 in both forms of (ii); same-point covariances equal;
<Pi d_x phi> mean and variance of (5.2); coherence 1 vs cos^2; Var Re(phi Pi^*) Re^2 vs
Re^2 + Im^2/2. The two forms of (ii) agree with each other within 4 s.e. on every statistic.
Refuted by any statistic beyond 5 s.e.
