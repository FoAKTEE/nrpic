# kb/gauge_tt2: the gauge of the second-order TT field; Track E's open questions; F12/F13 formulations

Batch 59 (2026-12-02), helper package of owner kb; decisions 0065 item 3(d), 0069 item 2(e),
0058 items F12, F13 and 1(c); 0 card-hours.

## What is here

| Path | What |
|---|---|
| `GAUGE.md` | deliverable (1): verdict on core's equation (9.1) (kick_second_order.md section 9) first, with locators; what the literature says for the synchronous gauge; proposals for core's text |
| `TRACK_E.md` | deliverable (2): the STOLAS lattice of Starobinsky's linear potential in units of the kink mode (range, box, window, coarse-graining, variance); the factor between the review 2109.01398 and Kohri-Terada |
| `FORMULATIONS.md` | deliverable (3): F12 second part (well-posed formulations beyond GR, what a stochastic source needs) and F13 (path-integral status, steps for the full 3+1 noise) |
| `JOURNAL.md` | predictions (entries 0, 1) before reading and before runs; outcomes (entry 2), the refuted P9 included; close (entry 3) |
| `scripts/gauge_check.py` | run G: exact second-order coordinate change on plane waves (sympy + numpy), exponential form, code-variable extraction, radiation-era comparison with Inomata-Terada and the E terms |
| `scripts/stolas_kt.py` | run S: STOLAS geometry and linear lattice variance; review vs Kohri-Terada kernel, F(n_UV), IR coefficient (imports run R's `future_work/scripts/future_refs.py`) |
| `scripts/make_plan.py`, `plans/plan_claims.json`, `scripts/apply.py` | claims 990-1006 and their writer (copy of future_work's, origin changed; takes the kb writer lock) |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `results/gauge_check.json`, `results/stolas_kt.json`, `results/claims_after.tsv` | copies of the run outputs |
| `figures/fig_gauge_check.{png,pdf}`, `figures/fig_stolas_kt.{png,pdf}` | figures of runs G and S (looked at) |

## Runs (all local, 1 core, scouting)

- G kb-20261202-092018-22535c4 (7 s): gauge check. Outputs `scratch/kb/kb-20261202-092018-22535c4/`.
- S kb-20261202-092032-3a4a920 (4 s): STOLAS and normalisation. Outputs `scratch/kb/kb-20261202-092032-3a4a920/`.
- C kb-20261202-092511-c4fd35c: claims 990-1006 written to `kb-data/db/kb.sqlite` (13 fulltext with
  every locator row resolved and verified, 4 judgement; other claim rows unchanged). In snapshot kb-20261202-4b450e2 since kb lead batch 62 (1000 superseded by 1007, 996 relocated, 1004 annotated).
- Smoke runs of G (12 cells) and S went to `scratch/kb/tmp/gauge_smoke/`, a dry run of the plan to
  `scratch/kb/tmp/gauge_claims_dry/` (not used).

## How to rerun

```bash
cd /data/haiyangw/nrpic/wt/kb
harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --launcher local \
  --package tracks/kb/gauge_tt2 --cores 1 -- \
  .venv/bin/python tracks/kb/gauge_tt2/scripts/gauge_check.py --out '$NRPIC_RUN_DIR' --n 16
#   same with scripts/stolas_kt.py --out '$NRPIC_RUN_DIR'
```
Do not rerun `plans/plan_claims.json`: it adds claims; a second run would duplicate them.

## Findings in one paragraph

Core's (9.1) is right: an exact second-order coordinate change reproduces it to 2e-15, it is
De Luca et al.'s general rule specialised to synchronous -> Poisson, and with core's item 1 it is
the exponential form of Domenech-Sasaki / Domenech-Pi-Wang, extended here to scalar x tensor and
tensor x tensor terms (G.1 in GAUGE.md, simpler for an analysis tool). The kernel paper is in the
Poisson gauge with h = 2X. The published "TT gauge agrees with Newtonian" results dropped the
terms with E; kept, they grow as x ln^2 x in the radiation era unless the residual gauge is fixed
inside the horizon; the measured strain is the Newton-gauge TT field (2512.15704). Nothing in the
corpus computes the synchronous second-order TT field during inflation. STOLAS's Starobinsky run
covers 0.70-22.5 k0 with a sharp window at 0.1 aH and its sigma_zeta = 0.095 equals the linear
variance of the modes |n| <= 31-32. The review's tail formulas are about 4 times Kohri-Terada
(not 81/16), its own chain is exact. Well-posed beyond-GR formulations exist for 4-derivative
scalar-tensor theory at weak coupling (modified harmonic / puncture gauges) and for vacuum
polynomial EFTs; none for the unitary-gauge EFT of inflation, beyond-Horndeski or non-quasi-dS;
the path-integral derivation exists only in fixed dS or with linear metric perturbations.

## Requests

- **core**: (1) section 9 of kick_second_order.md: drop the [TO VERIFY] on (9.1) and on the kernel's
  gauge (GAUGE.md "What core's section 9 can now say"); (2) for the analysis tool of decision 0071
  item 3 use (G.1) on ln(gt), which needs E, E', psi, h of one dump; run G's plane-wave fields are
  a test case for it; (3) state in any second-order TT result that the zero-shift TT field contains
  the E terms.
- **E-stoch-inf**: (1) never compare the run's second-order TT field with the Kohri-Terada kernel; feed
  the kernel P_zeta only; (2) before any second-order TT statement, measure the E terms of (9.1) on a
  dump; (3) F4-c: STOLAS's like-for-like is the variance over 0.70-22.5 k0 (TRACK_E.md section 1); its
  0.095 is the linear lattice value, so the NR/linear ratio over the same modes is the comparison;
  (4) use KT (or the review's chain with L739), not the review's tail formulas, for amplitudes.
- **kb lead**: ingest 2512.15704, 2006.03450, 1909.12708 (fetched today, raw store only); take claims
  990-1006 into the next snapshot; have a second agent check them at their locators.
- **orch**: the F12/F13 survey (FORMULATIONS.md) is what decision 0058 item 1(c) asks for; no
  implementation is proposed.
