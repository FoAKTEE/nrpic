# kb/future_work: survey per future-work item of the two stochastic-inflation papers

Batch 48a (2026-12-01), decision 0058 (items F1-F13). Helper package of owner kb; no card time.
Builds on `tracks/kb/tensor_sota/` (F2, F10 and the tensor parts of F1, F6, F7; claims 937-953).

## What is here

| Path | What |
|---|---|
| `SURVEY.md` | the deliverable: per item F1-F13 the reference results with locators and labels, a line "reference exists", what a like-for-like run needs; closing table |
| `JOURNAL.md` | predictions P1-P8 (reading), R-A1..R-B3 (run R), claim-run prediction; outcomes; corrections |
| `scripts/future_refs.py` | run R: radiation-era SIGW with the Kohri-Terada kernel (delta, flat, log-normal, broken power law, Starobinsky linear spectrum) and strong-order test of EM, RK4 with held increments and the printed / sign-reversed SRK step of arXiv:2107.12735 |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `scripts/make_plan.py`, `plans/plan_claims.json` | the 34 claims (954-987) and how they were written |
| `scripts/apply.py` | claim writer (copy of tensor_sota's, origin changed), takes the kb writer lock |
| `results/results.json`, `results/sigw_*.csv` | outputs of run R (copies) |
| `results/claims_after.tsv` | state of claims 954-987 after run C |
| `figures/fig_future_refs.{png,pdf}` | figure of run R (looked at): (a) delta-peak kernel check, (b) shapes vs published tails, (c) Starobinsky spectrum and Omega_GW, (d) strong orders |

## Runs

- kb-20261201-133140-7d6c2c8 (run R; scouting, local, 1 core, 71 s): reference calculations; outputs in
  `scratch/kb/kb-20261201-133140-7d6c2c8/`.
- kb-20261201-134435-ae382d4 (run C; scouting, local, 1 core): claims 954-987 written to
  `kb-data/db/kb.sqlite` (31 fulltext checked with every locator row resolved, 3 judgements; the other 953
  claim rows unchanged, others.json agree). Not yet in a snapshot: `kb show` needs `--db .../kb.sqlite`.
- A smoke run of `future_refs.py --quick` and a dry run of the plan went to `scratch/kb/tmp/` before
  registration (not used; journal entries 2 and 5).

## How to rerun

```bash
cd /data/haiyangw/nrpic/wt/kb
harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --launcher local \
  --package tracks/kb/future_work --cores 1 -- \
  python tracks/kb/future_work/scripts/future_refs.py --out '$NRPIC_RUN_DIR'      # --quick: 800 paths
```
Do not rerun `plans/plan_claims.json`: it adds claims; a second run would duplicate them.

## Findings in one paragraph

Of the thirteen items, exact references exist for F1 and F6 after inflation (Kohri-Terada kernel,
reproduced to 7e-14 and 0.82224356 in run R), F2/F10 (linear tensors, tensor_sota), F3 at linear order
(Artigas et al.: anisotropic momentum constraint and growing non-adiabatic pressure in USR), F5/F8 in the
separate-universe limit (exponential tail rate pi^2/(4 mu^2)), F7 at tree level (Maldacena's tensor and
mixed three-point functions; f_NL = 5/2 in USR) and F9 (linear SDEs); published simulations to compare
with exist for F4 (Starobinsky's linear potential: exact linear spectrum plus STOLAS and a shear-free
lattice), F5 (lattice and stochastic delta N; the lattices omit metric perturbations, which 2606.14853 shows
spoils freezing) and F11 only in its approximated form; nothing exists for inflation-era SIGW from
stochastic NR, tensor or mixed bispectra from 3D runs, F12 beyond long wavelength, or F13. Run R also finds
that the SRK tableau printed in arXiv:2107.12735 (beta2 = (1, -1, 0)) is first order for a time-dependent
noise amplitude, the sign-reversed one reaching order 2, and that the SIGW tail formulas of the review
arXiv:2109.01398 come out a factor 4-5 above the Kohri-Terada normalisation when applied with P_R.

## Requests

- **E-stoch-inf**: (1) for the plan (decision 0058 item 3) take the reference column of SURVEY.md's table;
  for F4 consider Starobinsky's linear potential first (H0 = 1e-5 as paper B, exact linear spectrum, two
  published nonlinear statistics); (2) do not use the tail amplitudes of 2109.01398 for SIGW; use the KT
  kernel (`scripts/future_refs.py`, functions `kernel`, `omega_numeric`), or own a rewrite of it; (3) for F11
  a one-point Langevin reference of paper A's two equations is needed (decision 0058 asks for it outside the
  source tree); (4) for F8 note the patch count of a 256 box (about 2.6e5 Hubble patches at the end).
- **core**: for F9 (source item) do not copy the SRK tableau of arXiv:2107.12735 as printed: with
  beta2 = (1, -1, 0) and c1 = (1, 0, 0) it is first order for a time-dependent amplitude; beta2 = (-1, 1, 0)
  gives order 2 on run R's linear problems and 1.93 with a cubic drift; E(I_(1)^2) is h, not h^2. Test the
  step on run R's problems (`strong_test`). Roessler's original table is not read (not on arXiv). Note that
  with frozen draws and a smooth window the forcing is not white noise; order loss would show only as the
  window sharpness s grows.
- **kb lead**: ingest astro-ph/0210603 and 1811.11158 (fetched today), take claims 954-987 into the next
  snapshot, have a second agent check them at their locators (decision 0049 item 6 practice); resolve the
  2109.01398 normalisation question (TO VERIFY in SURVEY F1) if a reader has time.
