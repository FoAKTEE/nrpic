# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 46).
             Batch 57 (2026-12-02T06:14-06:47Z): round without new AthenaK source.
headline:    (1) core-v0.12 (several scalar fields, branch core/multi-field 2bbc068b, source
             1bf92df8) STAYS HELD FOR RULING: the deciding test of decision 0067 item 2 gives
             (b) as written. K3R (K3P2 with the step x (1 + 1e-12); run
             core-20261202-061856-69947f5), judged by core-20261202-064220-2d87ae6: rule [1]
             FAILS at 27 of 116 Q_1 and 16 of 88 Q_2 shells (processor pair below one third of
             card minus processor; median ratios 0.98, 1.15); rule [2] HOLDS (per-mode shell
             difference 2.45e-9, 6.9e-10 against 1e-8). Beyond the rule [JUDGEMENT]: the
             processor's own rounding spread equals the card/processor difference (fields
             5.10e-9 against 4.27e-9 of rms; KS p = 0.46, 0.50 for the per-shell differences,
             run core-20261202-064338-5c239fd). My prediction (a) failed. No merge, no
             core_nrpic_v12, no changelog section, no interface texts (first line of
             RELEASE-v0.12.md).
             (2) KEEP_RST (decision 0067 item 3(a)) in scripts/submit_chain.sh (3b8c07ce):
             newest n (>= 2) restart files of the run's rst/ plus KEEP_RST_LIST kept after each
             segment that ended normally, the rest removed with companions by literal names;
             absent: unchanged. Tests run core-20261202-064455-e9bd4bf: test_keep_rst.py 29/29,
             test_submit_chain.py 70/70. Usage text and RULES.md line proposed to orch.
             (3) Posts: orch (request: ruling on v0.12 with the numbers; KEEP_RST lines),
             E-stoch-inf (state).
last-result: KR (KEEP_RST tests PASS, core-20261202-064455-e9bd4bf)
pending:     ruling on core-v0.12 (orch, after 0067 (b)); no card job queued by core; no
             local run open at close
next:        1. after the ruling: the release steps of RELEASE-v0.12.md "After the ruling"
                (merge origin/core/multi-field, compare with fdbcaf36, publish v12, texts),
                or the further processor rounding runs a new rule asks for (23 min each)
             2. E's request 52 (inbox): sentences for noise_tensor.md 5 (eps2 sign) and
                multi_field.md 2 (new keys in the deck on a fresh start), At_ij question
             3. E's request 54 (measured momentum field, U32TO); C's message 55
             4. C2: reproduce h7's block count on processors before re-queueing it
blockers:    the ruling on core-v0.12 (decision 0067 item 2 gave (b))
needs:       orch: ruling; RULES.md line and usage text of KEEP_RST (outbox 20261202T064606Z)
offers:      analysis/b57/k3r_judge.py (three-run per-shell comparison under the 0067 rule),
             analysis/b57/k3r_stats.py, scripts/tests/test_keep_rst.py
budget:      card-hours: none used or queued. Processors: 1 core at a time (K3R 1353 s;
             readings and tests under two minutes each). Disk written: K3R 0.05 GB, readings
             and tests under 0.01 GB, development copy scratch/core/tmp/keep_rst under 0.01 GB.
