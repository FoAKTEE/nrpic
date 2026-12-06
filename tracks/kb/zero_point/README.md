# zero_point (kb lead batch 78, decision 0090 item 5)

The question: what do lattice simulations of inflation and preheating, which put every lattice mode in its
vacuum state, do with the zero-point energy of those modes in the expansion rate? The answer, with a verdict
table, a header paragraph a deck can cite, claims and what was not found, is in `ZERO_POINT.md`.

- `queries.tsv`: the ten INSPIRE query strings (families z and n), committed before any query
  (commit d76e5d839, with the predictions JOURNAL b78-1).
- `scripts/zp_table.py` (and a copy of `figstyle.py`, equal to harness/style/figstyle.py): the query table, and
  the continuum estimate of the zero-point share R = sigma^4 (H/M_p)^2/(48 pi^2) [JUDGEMENT], into
  `results/query_table.tsv`, `results/zp_estimate.json` and `figures/fig_zero_point.{png,pdf}`. Run
  kb-20261206-140425-180e0f3, which also ingested the six fetched sources (2204.11867, 2404.17654, 2209.13616,
  2512.15627, 2406.17468, 2112.08388; the thesis 2209.13616 parsed with status "review", score 0.697).
- `plans/plan_claims.json`: claims 1047-1069, added and verified at their source lines. Applied by run
  kb-20261206-140836-f42fa61 with `tracks/kb/lead_b63/scripts/apply.py` (the dry run gave the same rows).
- QA, snapshot kb-20261206-3a8816e and disk reading: run kb-20261206-140846-4be8630 (figures fig_qa_*.png there;
  fig_qa_claims.png looked at).

To repeat: rerun the queries. INSPIRE grows, so compare `hits_total`. Then run `zp_table.py` on the stored
answers. The claims are not reapplied: a second add duplicates them.

The verdicts have not been checked by a second reader. Decision 0009 asks for a second agent who is given the
sources, the locators and the claims, not the verdicts.
