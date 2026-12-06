# future/delta: Track E's run lists for NCSA Delta (decision 0087)

Lead of E, batch 75 (2026-12-04). Read `PLAN.md` (what runs, where, cost, disk, readers, order) and `JOURNAL.md`
(entry 1 smoke of the P1 deck, entry 2 the predictions of every set, entry 3 the memory fit). Nothing here ran on
Delta.

| File | What |
|---|---|
| `inputs/p1_base.athinput` | P1 deck: G3 inflection deck, two draws in the deck (pair by command line), consistent kick member by command line, 17 dump variables, no restart output |
| `inputs/p4_base.athinput` | P4 deck: G3 deck, one draw, first-order kicks, 5 dump variables, no restart output |
| `gen_lists.py OUT --root ROOT` | writes p1_192_{one,two}_{a,b}.list (48 each; P1 moved from 128^3 to 192^3 by the band rule, batch 78), p1_256_{one,two}.list (16 each), p4_00..29.list (336 each) for a clone at ROOT |
| `smoke_p1.sh`, `check_lists.sh` | processor smoke of the P1 deck; list count, path check and P4 deck start (runs E-20261204-120007-b8af249, E-20261204-120301-f804cc1) |
| `mem_fit.py` | peak card memory a + b N^3 from athena.log footers (run E-20261204-120352-9b9e4da) |
