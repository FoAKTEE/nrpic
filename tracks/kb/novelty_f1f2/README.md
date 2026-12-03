# novelty_f1f2 (kb lead batch 74, decision 0085 item 3(c))

Search outside the corpus for prior statements of findings F1 and F2 (coord/PLAN-cluster-stochastic-inflation.md
section 2). Result: NOVELTY.md (verdicts F1 PARTLY, F2 PARTLY, locators, query list, citations, objections).

- queries.tsv: the 35 INSPIRE query strings (sent with nrpic-fetch-arxiv --inspire-query, --size 25).
- scripts/query_table.py (+ figstyle.py copy): table and figure from the stored answers; run kb-20261203-222737-1a856f2.
- results/query_table.tsv, figures/fig_queries.{png,pdf}: its outputs (copied from scratch/kb/<run>/).
- plans/plan_claims.json: claims 1032-1046 (add + verify), applied by run kb-20261203-223537-fdab0df with
  tracks/kb/lead_b63/scripts/apply.py.
- figures/fig_qa_*.png: QA after the session (run kb-20261203-223547-3f82ab3, snapshot kb-20261203-84422b5).
Repeat: rerun the queries (the answers change as INSPIRE grows; compare hits_total), then query_table.py.
