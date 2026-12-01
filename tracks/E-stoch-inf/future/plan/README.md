# Package future/plan (Track E, batch 48, 2026-12-01)

The plan of the future-work programme F1-F13 that decision 0058 item 3 asks for, and the work it
needed first. The plan itself is `../PLAN.md` (one level up, the path the decision names); this
directory holds what supports it. Predictions and outcomes: `JOURNAL.md` (entries 1-6).

## What is here

| Path | What |
|---|---|
| `../PLAN.md` | the plan: per item kind of result, scenarios with locators, reference, criteria fixed now, runs with card-hours and disk, what it waits for, order; requests; how to review it |
| `f9/SPEC_F9.md` | F9: the measurement of the step order of the release's kicks against the window sharpness (section 1), the exact frozen-draw reference X = W R, the derived strong-order-1.5 conditions C1-C9 for additive noise, the RK4-SRA scheme, what core would build and when |
| `f9/run_scan.sh`, `inputs/f9_sr32.athinput`, `inputs/f9_usr32.athinput` | the step-order scan (32^3, paper B decks, release core-v0.10 serial processor build) |
| `f9/order_read.py` | reader of the scan: per-pair differences and orders, figure `fig_f9_order` |
| `f9/srk_ref.py`, `f9/test_srk_ref.py` | Python reference: SRK class, order conditions, five tableaux, exact references, window-forcing problem; tests R1-R4 and figure `fig_f9_ref` |
| `mf/SPEC_MULTIFIELD.md` | several scalar fields with their stochastic sources: equations in the code's variables, noise and correlation through the n x n mode matrix, kicks, constraints, slice, tests M0-M8 |
| `mf/twofield_ref.py`, `mf/test_twofield.py` | linear n-field reference (background, mode matrix, spectra, Wronskian, kick factors, single-field check); tests MF1-MF5 and figure `fig_mf_ref` |
| `f3/momsplit.py`, `f3/fig_momsplit.py` | F3 reading from existing dumps: split of the momentum constraint per shell (anisotropic d_j At_ij vs isotropic (2/3) d_i K, matter term, code residual); figure `fig_f3_momsplit` |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |

## Runs (all registered; outputs under `/data/haiyangw/nrpic/scratch/E-stoch-inf/<run id>/`)

| Run id | What | Status |
|---|---|---|
| E-20261201-144554-f7a5540 | F9 step-order scan, 24 members, 4 cores, 404 MB, 64 min | completed |
| E-20261201-144726-86d8701 | F3 reading of M64S/M64U dumps (run E-20261123-020704-2b99463) | completed |
| E-20261201-145059-61bab9a, E-20261201-145203-e0fe3ef | F3 figure and judgements (second: shorter title) | completed |
| E-20261201-145013-421cae9, E-20261201-145207-75c14e8 | F9 reference tests R1-R4 (15/15) and figure | completed |
| E-20261201-145534-0ee1eea | two-field reference, first run: MF1 failed as written | failed (exit 1), kept |
| E-20261201-145608-053a3e5, E-20261201-145630-9e270d5 | two-field reference with amended MF1a/MF1b; figure with readable axis | completed |
| E-20261201-155005-5e56879 | F9 order reading of the scan, figure `fig_f9_order` | completed |

## Results in short

- F9 (measured): the release's kicks keep fourth order in the step (4.00-4.08, SR and USR) at paper
  B's s = 5; order and accuracy are lost only for lambda = s H dt above about 0.5-1; the papers' set-ups
  have lambda = 0.031-0.061. No stochastic-integrator source item is needed now (decision 0060 item 7).
  Two predictions failed and stay on record (JOURNAL entry 6).
- F9 reference: the release's way (source at every stage) is fourth order for a smooth window and
  fails (errors of the size of the answer) when lambda = s H dt exceeds about 1; paper B's way (step
  integral held over the stages) is second order everywhere; the tableau printed in the paper that paper B
  cites violates order condition C7 and is strong order 1 for time-dependent noise; RK4-SRA (this
  package) is strong order 1.5-2 with a fourth-order drift.
- F3 (new, scouting, one realisation at 64^3): in USR the anisotropic term of the momentum constraint
  carries a share comparable with the isotropic one on super-Hubble shells (median r_M 0.5-1 from
  N = 3.5 to 7); in slow roll it is below 1.1e-5 from N = 5 on.
- Several fields: linear reference passes MF1a/b-MF5 (spectator power within 0.54 per cent of
  (H_k/2 pi)^2, single-field limit to 1.2e-10, double-quadratic turn within 0.75 per cent of delta N).

## How to rerun

From the worktree root, with the worktree's `.venv`:

    harness/bin/nrpic-run submit --kind scouting --gate G3 --purpose "..." --launcher local --cores 4 \
      --package tracks/E-stoch-inf/future/plan -- bash tracks/E-stoch-inf/future/plan/f9/run_scan.sh '$NRPIC_RUN_DIR' 4
    ... -- python3 tracks/E-stoch-inf/future/plan/f9/order_read.py <scan run dir> '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/future/plan/f9/test_srk_ref.py '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/future/plan/mf/test_twofield.py '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/future/plan/f3/momsplit.py '$NRPIC_RUN_DIR'
    ... -- python3 tracks/E-stoch-inf/future/plan/f3/fig_momsplit.py <momsplit run dir> '$NRPIC_RUN_DIR'

The scan takes about 65 minutes on 4 cores (2.5 s per cycle per member at 32^3 on one core; this is
slow for 32^3 and not investigated). The references take under a minute each; the F3 reading two
minutes.

## Requests

To core:
1. Several scalar fields per `mf/SPEC_MULTIFIELD.md` (decision 0060 item 7: next source item after
   core-v0.11); please derive the n-field kicks independently (as for the tensor sector) and say
   where your derivation differs.
2. F9: no source item now - JOURNAL entry 6 confirms fourth order at the papers' sharpness (decision
   0060 item 7); the scheme of `f9/SPEC_F9.md` sections 3-4 is ready if a Markovian or sharp-window
   model is ever needed.
3. A "slice only" switch for the tensor sector (tensor part of the initial slice on, later tensor
   kicks off) for the like-for-like run with Florio-Shellard (`../PLAN.md` F6).
4. A choice of dumped variables (or a lean dump) to keep 256^3 dumps below 3.6 GB.
5. Not a request, an observation: the 32^3 SR deck runs at about 2.5 s per cycle on one core of the
   serial release build (E-20261201-144554-f7a5540, `*/athena.log`), slow for 32^3 cells; with
   `hist_dcycle = con_dcycle = 1` the constraint record is computed every cycle. Not investigated.

To kb:
1. STOLAS's coarse-graining (cell size, window) of 2405.10692 for F4-c.
2. A published two-field spectrum with parameters (double inflation or a code paper) for F12.
3. A spectator/curvaton case with an analytic delta-N f_NL for F7-c.
4. The units of Florio-Shellard's Delta_k = L/30 (paper A's M_Pl is read as reduced, `../PLAN.md` F11).
5. The mapping of Artigas et al.'s (2504.05937) anisotropic momentum-constraint variable to
   d_j At_ij in the geodesic slicing (F3).
6. Correction: SURVEY.md F9 (lines 309-310) says AthenaK holds the source over the stages; that holds
   for the `power` model only; `mukhanov_sasaki` evaluates the source at every stage
   (`athenak/src/scalar_field/scalar_field_noise.cpp` L43-69, L769-794).

To the lead of E-stoch-inf: copy the requests to core and kb into the outbox; send `../PLAN.md` to the
independent reader of decision 0058 item 3 before any Round C entry.
