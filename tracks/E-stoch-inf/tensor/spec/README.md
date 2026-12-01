# tensor/spec: specification, references and tests of the stochastic graviton sources

Package of owner E-stoch-inf (decision 0057 item 5), helper session of 2026-12-01. Route
(decision 0010): Track E specifies and checks; core implements in `athenak/src/` on
`core/noise-tensor`; the capability is judged as the addendum `stage/G2T/` to Track E's G2.

## Contents

| Path | What |
|---|---|
| `SPEC.md` | equations with locators in paper A (arXiv:2401.08530, P0:734-781) and paper B (arXiv:2512.14649, P1:337-375, 548-575, 645-693); errata T1 (P0:752 lacks a^-2), T2 (double c.c.), T3 (polarisation norm); the "At only" split with its proof (2.4); mode equation in every time variable of the decks (3); Bunch-Davies start and normalisation (4); window (5); lattice polarisation rule and the discrete effects (6); random streams dof 1, 2 (7); initial slice (8); options (9); extraction (10) |
| `TESTS.md` | T0-T10, each with a numerical criterion and what refutes it, fixed before any implementation |
| `AUDIT.md` | the scalar reproduction against paper B figure by figure and paper A's checks; the amplitude factor (2 pi)^(3/4) of P1's real-space figures; what the tensor sector changes; gaps with their cost; no card entry queued (section 5 says why) |
| `JOURNAL.md` | predictions (entries 1, 2) and outcomes |
| `ref/tensor_ref.py` | own background (Friedmann + Klein-Gordon in e-folds, code units of the decks), exact de Sitter, window, Bunch-Davies tensor and scalar mode solver, lattice shells and hemisphere, stencil symbols qh and qq^2, polarisation rule of SPEC 6.2, mode-file writer. Imports nothing from `athenak/` or `python/nrpic/` |
| `ref/run_checks.py` | checks R1-R5, R9 of JOURNAL entry 1 (`checks.json`, `fig_checks.png`) |
| `ref/predictions.py` | R5b-R8, R10 and the tensor mode files (`predictions.json`, `modes_tensor_*.txt`, `modes_*.npz`, `fig_modes.png`, `fig_ratio.png`, `fig_power_aniso.png`) |
| `ref/audit_amp.py` | the arithmetic of AUDIT.md section 3 (`audit_amp.json`, `fig_audit_amp.png`) |
| `ref/figstyle.py` | copy of `harness/style/figstyle.py` |
| `fig/` | copies of the figures looked at (PNG) and the result json of each run |
| `modes/` | tensor mode files for the decks (SPEC 4.4), from run E-20261201-130014-3119a26 |
| `outbox_draft/to-core-orch__tensor-spec.md` | the post to core and orch (for the lead to copy into `tracks/E-stoch-inf/outbox/`) |

## How to rerun

From the worktree root, each as a registered processor run (outputs under `scratch/E-stoch-inf/<run_id>/`):

    harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "..." --launcher local --cores 1 \
        --package tracks/E-stoch-inf/tensor/spec -- python3 tracks/E-stoch-inf/tensor/spec/ref/run_checks.py '$NRPIC_RUN_DIR'
    ... --cores 5 ... -- python3 tracks/E-stoch-inf/tensor/spec/ref/predictions.py '$NRPIC_RUN_DIR' --procs 5
    ... --cores 1 ... -- python3 tracks/E-stoch-inf/tensor/spec/ref/audit_amp.py '$NRPIC_RUN_DIR'

Costs: checks about 10 min on one core, predictions about 15-20 min on five, audit under a second.

## Runs (see JOURNAL for outcomes)

| Run | What | State |
|---|---|---|
| E-20261201-125341-f0a2854 | checks, first attempt | failed (stopped by hand: a scale-free tolerance made the sourced system crawl) |
| E-20261201-130021-13d9216 | checks R1-R5, R9 | completed; R1-R5 held, R9 in part (entry 3) |
| E-20261201-130014-3119a26 | predictions R5b-R10, tensor mode files | completed; R6, R7, R10 held, R8 in part (entry 5) |
| E-20261201-130246-b7bcb69 | audit arithmetic (AUDIT.md section 3) | completed; prediction of entry 2 held (entry 4) |

## Requests

To core (source session on `core/noise-tensor`):
- R-T1: implement SPEC.md (sections 0, 2.3, 3-9) with the options of SPEC 9; option absent:
  bytes of core-v0.10 (T0).
- R-T2: confirm or correct the [TO VERIFY] of SPEC 6.3: that at linear order only the second
  difference (Dxx) acts on the TT part of gt in `z4c_calcrhs.cpp` (the dispersion qq^2 that T2's
  reference uses), and that `ADMConstraints` uses Dxx/Dxy as read (`z4c_adm.cpp:329-331`).
- R-T3: the tensor kick field T^h_ij in the `dump_noise` fields, and the tensor lockstep rows
  (h_q, dh_q/dtau, W_q per shell) in the lockstep output, for T1 and T10.
- R-T4: run T0-T10 before asking for a release, publish the branch executables with a READY
  that names an example deck per option (decision 0013), and report the numbers per test.

To the lead of E-stoch-inf:
- copy `outbox_draft/to-core-orch__tensor-spec.md` into `tracks/E-stoch-inf/outbox/` (timestamped
  name) and push the branch (this helper does not push);
- open `stage/G2T/` when core's branch exists, with TESTS.md as its criteria;
- the processor analyses of AUDIT.md section 5 (Figs. 2-6 from AL2S/AL2U; TT projection of the
  scalar-only dumps; BSSN control of Fig. 8; Fig. 1 at level 2) are not done here.

To kb: the state of the art of stochastic tensor sources and of scalar-induced tensors during
inflation (for the estimate R10 and the claim of P0:780), with locators.
