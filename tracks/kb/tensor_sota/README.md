# kb/tensor_sota: tensor modes in stochastic inflation and in simulations of inflation

Batch 47 (2026-12-01), decision 0057 item 5. Helper package of owner kb; no card time.

## What is here

| Path | What |
|---|---|
| `SOTA_TENSOR.md` | the deliverable: per paper what was computed, set-up, result with locator and label; table "what a simulation with tensor sources should reproduce"; consequences for Track E and core |
| `JOURNAL.md` | predictions P1-P5 (reading) and L1a-L1d (reference run) written before, outcomes after |
| `scripts/linear_tensor_ref.py` | linear reference: tensor mode equation of arXiv:2401.08530 and the Mukhanov-Sasaki equation from Bunch-Davies on the quadratic set-up of arXiv:2512.14649; leading-order and Stewart-Lyth comparisons; tensor vs scalar noise variance in the traceless extrinsic curvature with paper A's sources and paper B's window |
| `scripts/apply.py` | claim writer (copy of `claims3/scripts/apply.py`, plus `"id": "@k"` for the claim made by action k), takes the kb writer lock itself |
| `plans/plan_claims.json` | the 17 claims (937-953) entered into `kb-data/db/kb.sqlite` |
| `results/results.json`, `results/modes.csv` | outputs of run kb-20261201-124725-05470c0 (copies) |
| `results/claims_after.tsv` | state of claims 937-953 after run kb-20261201-125258-29e241f |
| `figures/fig_linear_spectra.{png,pdf}`, `figures/fig_noise_ratio.{png,pdf}` | figures of run kb-20261201-124725-05470c0 (looked at) |

## Runs

- kb-20261201-124725-05470c0 (scouting, local, 1 core, ~30 s): linear reference L1; outputs in
  `scratch/kb/kb-20261201-124725-05470c0/`.
- kb-20261201-125258-29e241f (scouting, local, 1 core): claims 937-953 written; before/after records
  in `scratch/kb/kb-20261201-125258-29e241f/`.

## How to rerun

```bash
cd /data/haiyangw/nrpic/wt/kb
harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --launcher local \
  --package tracks/kb/tensor_sota --cores 1 -- \
  python tracks/kb/tensor_sota/scripts/linear_tensor_ref.py --out '$NRPIC_RUN_DIR'
# options: --eps0 0.01 --H0 1e-5 --nmodes 25 --ncross-min 6 --ncross-max 10 --s 5 --sigma 1
```

Do not rerun `plans/plan_claims.json`: it adds claims, a second run would duplicate them.

## Findings in one paragraph

No published simulation implements the tensor stochastic sources of arXiv:2401.08530 (paper B and
Launay's thesis say so at their locators; Florio and Shellard put all tensor modes into the initial
data; the lattice SIGW work of Caravano et al. has no metric perturbations). The linear results are
the reference: P_T = 2 H^2/(pi^2 M_Pl^2) at crossing (Tasinato, analytic stochastic derivation),
Stewart-Lyth corrections, r = 16 eps, n_T = -2 eps; run kb-20261201-124725-05470c0 reproduces them
to the stated orders on paper B's quadratic set-up and shows that paper A's tensor source puts
about 6/eps1 ~ 500 times the variance of the scalar source into the traceless extrinsic curvature.

## Requests

- **E-stoch-inf**: (1) fix in the specification the normalisation and reality of the tensor draw and
  the sign of the source relative to the K~_ij and A_ij equations (claim 943: paper A L774 vs thesis
  2610.32592 chap_SIGR L577 and chap_SIbeyondGR L534); (2) keep the tensor option switchable so that
  paper B's anisotropic spectra (specAK) are reproduced with it off; (3) take rows 1-8 of the table in
  SOTA_TENSOR.md as acceptance tests, and own or rewrite `scripts/linear_tensor_ref.py` as the
  reference; (4) decide whether a Florio-Shellard reproduction (tensor initial data, rows 9-10) is in
  scope of the "figure by figure" reproduction.
- **core**: a tensor initial-data option (random TT field with MS spectrum and phase) is needed for
  rows 9-10 if Track E puts them in scope; a TT projector consistent with the evolution stencil for
  the extraction (SOTA_TENSOR.md section 3).
- **kb lead**: ingest the four sources fetched today (2201.10333, 2309.08497, astro-ph/9707278,
  gr-qc/9302019; `kb ingest arxiv`, embed, snapshot when /data allows: 93 per cent used on
  2026-12-01); take claims 937-953 into the next snapshot; a second agent should check claims
  937-953 at their locators (decision 0049 item 6 practice); push this package.
