# Journal: the trial merge `core/union-v13` and the two-draw ensemble `core/noise-draws`

Session of batch 69 (2026-12-02, slot `wt/core-s3`), owner core. Decision 0079 items 2(c)
and 3. Times from `date` (PST). Labels: [VERIFIED], [BACKGROUND], [JUDGEMENT], [TO VERIFY].

## Entry 1 (12:31 PST): the trial merge, and what the regression should show

Done before this entry: `git switch -c core/union-v13 origin/core/nrpic` (ff947da12), `git merge
main` (b2dd2e8d2), then in the order of the task `origin/core/tracks-acf` (763932dd0),
`origin/core/defects` (d19327257), `origin/core/kick-order2` (b82a87c14),
`origin/core/kick-family` (c8ef5d43d), `origin/core/tt2-ensemble` (108e62bec). One conflict in
the whole chain, none in source: `tracks/core/DISK.md` (core/nrpic's section "Batch 64" and
core/defects' section "Batch 65" appended at the same place; both kept, in that order). The
processor executable built in 193 s (`.work/build_cpu_union`, g++ 11.4.0, Kokkos Serial).

Prediction U1 (byte regression, `tracks/core/analysis/release/regress_v04.py`, twelve set-ups,
against `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`): 75 of 75 items identical
(geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10).
Reason: the one change of the five branches that acts without an option on a field value is
the table potential of core/defects, and no regression set-up has `potential = table`; the
lockstep check of core/defects only stops runs whose lockstep data are not finite; the
branches' other changes are behind options (`deposit_cap_spread`, `adm_mass`,
`noise_kick_consistent`), or Python. Refuted by one item of class "other".

Prediction U2 (one example deck per branch against that branch's published executable, all
output files except the log): byte for byte in every case, because the later merges touch other
functions: (a) `core_tracks-acf`: `examples/deposit_cap_spread.athinput` (pcs, 4 cycles);
(b) `core_defects`: `examples/f8l32_s0.1.athinput` to t = 1 with the flat table (the repaired
table potential, the same source in the union); (c) `core_kick-order2b`:
`examples/usr_stochastic_consistent.athinput` to t = 1.26; (d) `core_kick-family`:
`examples/usr_stochastic_consistent_time.athinput` to t = 1.26. Where it could fail: (c),
because core/kick-family rewrote the entry of the kick option (`Kick2Member`, "true is k, whose
arithmetic is untouched") after `core_kick-order2b` was published, and (b)/(c)/(d) through the
lockstep check that core/defects added to `NoiseStage` and `NoiseUpdate`. A difference in any
data byte refutes U2 for that branch and is reported, not repaired here.
