# 0068 Release core-v0.12: the first rule gave "held"; a second test with a sound rule

Status: ACCEPTED · 2026-12-01 (22:55 PST) · orchestrator (decision 0017)

The allotments stand.

1. The test of decision 0067 item 2 ran (run core-20261202-061856-69947f5, judged by
   core-20261202-064220-2d87ae6) and gives outcome (b) as the rule was written: its
   second part holds (card minus processor per mode at most 2.45e-9 and 6.9e-10 of
   the rms), its first part fails in 27 of 116 and 16 of 88 shells. The release
   stayed held, rightly. The orchestrator's prediction of outcome (a) failed and is
   on record.
2. The first part of that rule was ill-posed, and the fault is the orchestrator's:
   it compared, shell by shell, two differences that are both random and of the same
   size, so about a fifth of the shells fall below one third by chance whatever the
   cause. Core's lead named this weak point in its own prediction before the run.
   What the run did show: the processor build answers a change of its step by one
   part in 1e12 with per-shell differences as large as the card's (at the top shells
   8.6e-4 and 8.6e-5 between the two processor runs, 2.66e-4 and 6.84e-5 between
   card and processor), and the three sets of per-shell differences have one
   distribution (medians 1.55e-5, 1.47e-5, 1.61e-5; run core-20261202-064338-5c239fd).
   That reading was made after the numbers were seen and is not used as a rule.
3. The release is decided by a second rounding realisation with a rule fixed now. One
   more processor run of the same case with the step changed by one part in 1e12 the
   other way; dR' is its per-shell difference from the processor run, dC the card's
   difference from the processor run, dR the first realisation's. For each of the two
   field variables, over the 214 shells: (i) the median of |dC| is at most three
   times the median of |dR'|; (ii) the largest |dC| is at most three times the larger
   of the largest |dR| and the largest |dR'|; (iii) card minus processor per mode
   stays below 1e-8 of the rms over all shells; (iv) in the shells |n| <= 6 the
   largest |dC| is below 1e-7. If all four hold for both variables the release
   proceeds: clause K3c is recorded as failed as written and as failed under the
   first rule of 0067, and is restated, dated, as (i) to (iv). If any fails the
   release stays held and the difference is searched as a defect. Expectation,
   written so that it can fail: all four hold; (i) fails if the new realisation
   happens to differ from the processor run by less than a third of what the first
   one did, which would mean the spread of rounding is not what one realisation
   suggested.
4. The retention option for restart files (`KEEP_RST`, `KEEP_RST_LIST`; commit
   3b8c07ce on `core/nrpic`; 29 of 29 and 70 of 70 checks, run
   core-20261202-064455-e9bd4bf) is accepted as built. The usage text at the top of
   `scripts/submit_chain.sh` is core's to write (the batch text that said otherwise
   was wrong); the line in `harness/RULES.md` is added by the orchestrator when the
   option reaches main.
