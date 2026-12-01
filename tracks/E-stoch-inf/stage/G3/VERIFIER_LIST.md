# What the fresh verifier of G3 recomputes (lead of E, batch 49, 2026-12-01; decision 0061 item 6)

Give the verifier this file, `spec/scope/SCOPE.md` sections 4d and 4d.9 (criteria A1-A14, fixed before production;
"G3 met" is A13), and the run outputs; not EVIDENCE.md's Result column, not `g3/JOURNAL.md`'s outcomes, not the note.
Run outputs are under `/data/haiyangw/nrpic/scratch/E-stoch-inf/<run id>/` (checksummed; the full checksum pass of
`nrpic-stage verify E-stoch-inf G3 --full` is in `VERIFY_RESULTS.md` once committed). The verifier writes its own
reader of the dumps (format: `docs/FORMATS.md`, scalar-field dump section; Track E's `ladder/scripts/ladder_lib.py` may
be read, not imported) and tests it on an analytic field before use.

| # | Recompute | From (raw) | Criterion to judge (SCOPE 4d/4d.9) |
|---|---|---|---|
| V1 | zeta per cell at N_f for at least two members (one pair), by delta N to the uniform-field end surface with an own one-patch integrator; compare cell by cell with Track E's map on a slice | dumps of the pilot E-20261126-002413-65295f3 and one card member listed in g3 entry 21 (b000/b001) | A3 (reader), table map rule (<= 1e-8) |
| V2 | (V): variance of zeta over the 256 boxes, pair-averaged, against the one-patch reference variance and against the box's own lattice sum | all 256 boxes (g3 entry 21 lists the card runs; readings E-20261127-232843-3bf1357 ... E-20261201-132556-0445852 hold Track E's per-box zeta only for comparison) | A2 first and second clause |
| V3 | (T): skewness, excess kurtosis, F_pm(3), F_pm(4), A(3), A(4), each with the pair-level standard error | same | A2 tail items, 3 combined s.e. |
| V4 | the reference: one-patch delta N variance and skewness at sigma = 0.01 (own integrator, at least 1e6 paths), and the importance-sampled F(4) | reference runs E-20261125-152832-c301e92, E-20261125-163825-ca2ebaa, E-20261125-160658-855db8c (samples) | A1, A9 with A14 (a), A10 |
| V5 | R39: variance change of the reference from sigma = 0.01 to 0.1 with the same random numbers | E-20261125-160722-a6d1f26, E-20261201-131547-dad2014 | reported (decision 0060 item 3) |
| V6 | A4: variance of d phi and d varpi at N_f over the one-patch state with the unit map varpi_ref = sqrt(8 pi) H* Pi_code, phi_ref = sqrt(8 pi) phi_code | E-20261201-164232-8de7071 inputs (box dumps at N_f) | A4 (stated with errors) |
| V7 | A5 even part of a mirrored pair: quadratic coefficient a of zeta and of R^NR | E-20261201-134431-f4001b0 inputs (pairs) | reported |
| V8 | level 2 (A11): 16 pairs at level 2 against their level-0 twins, variance and skewness change | card runs of g3 entry 21 (level-2 members) | reported |
| V9 | G3-C and G3-R: factors of the even parts at three amplitudes; resolution 128/160 departure factors | cards E-20261126-030044-6933f21, E-20261126-041110-0a78c93 | 4d.4 + A6, 4d.5 + A7 |
| V10 | Table XVII of the note (ledger "Tail statistics") against V2-V9 | `repro/note/manuscript/tables/ledger.csv` of run E-20261201-190515-3c07e93 | every row |

Failed items on record that the verifier should see stated, not hidden: (V) first clause failed (5 combined s.e.);
P5-3; entry 4's d varpi skewness; TB-1; the batch-47 process faults (REVIEW-wave3 part M.4).
