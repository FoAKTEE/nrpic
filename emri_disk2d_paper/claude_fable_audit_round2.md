# Round-2 audit: SKS viscosity solver, CUDA fix, benchmark suite, Round-1 fixes

Paths are relative to `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d`. The audit was read-only, so the report is here and `emri_disk2d_paper/claude_fable_audit_round2.md` is still empty.

## 4. Verdict

- **8-GPU `agndisk_sks_lr200` campaign: GO, conditional on the pre-flight below.** I found no code defect that would invalidate the production runs.
- **Verification/scaling section in the paper: NO-GO as it stands.** One critical and several major findings concern what the suite claims versus what it measures. The solver results that do hold are listed under Area 2.

**Pre-flight for the campaign**
1. Run one CPU-versus-GPU comparison (finding M7). Nothing in the suite currently shows the StackColoring fix produces correct numbers on the GPU.
2. Check the reservation. `emri_disk2d/gen_emri_disk2d.py` (sbatch block in `write_agndisk_sks_lr200`, 1572–1776) uses `--reservation=ssci-haiyangw-nov2026 --nodelist=gb211`. Today is 2026-12-06 and I could not run `TZ=UTC scontrol show res`.
3. Fix `scripts/mpirun_b200.sh:49–53`: `{...} > "${LOG}"` truncates `stdout.log` on every resume, losing the C2P-error history. Use `>>` or a per-segment log name.
4. Plan a second segment for the `r_orb=20` cases. By my estimate they will not finish in one 24 h segment; the resume logic exists.

**Not verified**
- Nothing was compiled or run.
- I found no pre-fix copy of the Picard code, so "matches previous math" was checked by derivation, not by diff.
- Whether the CUDA miscompile is actually gone is a source-level judgement only.

## 1. CUDA fix and C2P/flux/source hygiene

- **(a) In-place Picard: correct.** Each iteration rebuilds `cons_work` from `cons_pt_old`, and `ConToPrim` overwrites every primitive (`athenak/src/eos/primitive_solver_hyd.hpp:413–451`). There is no stale state, and floor/error flags come from the last solve, as on the ideal path.
- **(b) Reordering: semantically identical.** `Y` is a local array and the stores go to distinct elements, all before `PrimToCon` (`athenak/src/eos/primitive-solver/primitive_solver.hpp:531–545`).
- **(c) No nested lambdas remain in device kernels.** The only `[&]` lambdas are host-side in `athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp:1332,1346`. `AddViscSideFlux<dir>`, `EvalViscCoordVel` and `EvalADMCoordVelXY` are free functions.

MINOR findings:
- **m1. `primitive_solver_hyd.hpp:420–423`:** `eta_eff <= 0` on iteration ≥ 1 declares convergence with primitives from the previous non-zero stress. Fix: re-solve from `cons_pt_old` before breaking, or allow the shortcut only at iteration 0.
- **m2. `primitive_solver_hyd.hpp:454`:** on C2P failure without floor flags, the viscous slots are left at `Y_atm = 0`, not −ζγ_ij. Fix: add `res.error != Error::SUCCESS ||` to the reset condition.
- **m3. `primitive_solver_hyd.hpp:661–662`:** unconverged Picard is acted on only in `floors_only` mode and is silently accepted in the final pass. Fix: add a reduction counter and print it with the C2P diagnostics.
- **m4. Residual stack pattern (unconfirmed risk):** sibling-scope arrays with disjoint lifetimes remain at `athenak/src/dyn_grmhd/dyn_grmhd.cpp:731,747,763` (`vp[3]`, `vm[3]`) and `primitive_solver_hyd.hpp:633–640`. Fix: hoist each to a single kernel-scope declaration.

## 2. Benchmark, convergence and weak-scaling suite

### CRITICAL

**C1. T5a is not a resolution-convergence study** (`emri_disk2d/run_visc_solver_suite.py:699–766`).
- "M/4" and "M/8" had identical refinement in r ∈ [6, 15] M, and their results are bit-identical. `r_lev4 = 14.5` already forces level 4 there, so `bh1_level = 3` or `4` changes nothing.
- The JSON `dx_min = 0.25` for "M4" is wrong; the actual value is 0.125.
- "M16" refines only |x|,|y| < 8, so the annulus is mixed L5/L4. The unweighted cell median over-weights L5, and the error rises from 1.75% to 2.76%.
- `r_lev` must be documented accurately. With `mb_nx = 64` the block-quantized half-widths are 128/64/32/16/8 M for L1–L5, not the nominal 64/36/22/14.5/4.5 in `gen_emri_disk2d.py`.
- Fix: refine the whole hierarchy (base `nx` 128, 256, 512), use an area-weighted median, record the real `dx` in the measurement annulus, and put the actual level boxes in the appendix.
- The campaign has the same hierarchy: the disk body is at M/8 inside 16 M and M/4 out to 32 M, while `emri_disk2d_paper/paper/sections/appendix_parameters.tex` lists only Δx_min = M/16.

### MAJOR

- **M1. `rel_tr4` is a tautology** (`run_visc_solver_suite.py:305–323`, `emri_disk2d/verify_sks_visc_cpu.py:220–228`). The script subtracts the trace and then checks that the trace is zero. Fix: drop it, or output the code's own τ^TF from `ComputeViscStress3p1` and test that.
- **M2. Acausal test parameters.**
  - T4a (ν = 5e-3, ζ = 100, `run_visc_solver_suite.py:561–626`) has c_s² + (4/3)νζ = 1.14.
  - T3a at ν = 1e-2, ζ = 50 has 1.18.
  - Both are silently clamped by `fmin(..., 0.99)` at `primitive_solver_hyd.hpp:803`.
  - Fix: pick ζ so the sum is below 1 (for example ζ = 20 for T4a), rerun, and add a startup check that aborts or warns.
- **M3. Convergence orders are overstated.** Self-convergence against the finest grid biases orders upward.

  | Test | Reported | Bias-corrected / comment |
  |---|---|---|
  | T1b | 1.78 / 1.90 | about 1.45–1.67 |
  | T3b ρ | 1.13 / 1.23 | about 0.4–0.9; v_x is not asymptotic |
  | T4a | 1.50 / 1.64 | about 1.1–1.35; rate error plateaus at 1.5e-3 |
  | T1a (vs exact) | 1.78, 1.33, 1.82 | mixed, yet the figure draws an N⁻² guide |

  Fix: use three-level Richardson orders. State that the per-stage backward-Euler relaxation (`dyn_grmhd.cpp:815–824`) is first order in time.
- **M4. T2 "orders" [1.98, 3.09, −0.28] are meaningless.** The error floors at about 3e-4, from float32 `.bin` output of ρ = 1 + 1e-4·cos (`athenak/src/outputs/binary.cpp:79`) and a non-eigenmode IC (`athenak/src/pgen/dyn_grmhd/gr_visc_bench.cpp:182–186`). Fix: add `double_precision = true` in `make_bench_input` (131–256), initialise the viscous eigenvector, and quote the rate error, not an order.
- **M5. T4b is not turbulence.** `fig_kh_turb_2d.png` shows one laminar billow per shear layer, with layer Re about 12–25. Fix: rename it viscous KH roll-up and remove the k⁻³ guide.
- **M6. The T5a J-balance panel does not show closure.** `Jdot_net_flatness_rel` is about 8.2–8.4, and J_net runs from +7.6 to −1.9 at t = 100 M, which is not a steady state. Fix: include the ∂_t J term, run to steady state, or remove the panel.
- **M7. No CPU-versus-GPU cross-check anywhere.** The 1D tests are CPU-only and the 2D tests GPU-only. Fix: run T3a (shock, stress cap active) and one short disk run on both builds with float64 output and compare.
- **M8. T6b timing is a single 250-cycle sample per point** (5–12 s main loop, `nlim_ws = 250`, lines 798–861). Fix: at least 3 repeats of at least 2000 cycles, discard start-up, and report the spread.

### MINOR

- **T6a overhead:** 99.1% is computed from wall time including about 3.5 s of start-up (768–791). The zone-cycle ratio is 52.68e6/25.07e6 = 2.10, so the overhead is 110%.
- **T6b figure:** the "Linear ideal" line is anchored to the viscous 1-GPU point (`zc_vs[0]`).
- **T6b scope:** all runs are on a single node with a laminar load; the text should say so.
- **`gr_visc_bench.cpp:135`:** silent `zeta_val` fallback to 50.0. Make it an error.
- **`run_visc_solver_suite.py:123`:** dead reversed regex.
- **`run_visc_solver_suite.py` plot stage (867–1046):** hard-coded `~/.gemini/...` and czstyle paths.
- **T4a `max_energy_drift = 1.3e-9`:** this is float32 output noise and excludes E_visc, so do not cite it as a conservation test.

### What holds, per test

| Test | Checked and correct | Usable in the paper |
|---|---|---|
| T1a | γ_d, `tau_xy_init` (0.39795148) | Yes, with honest orders |
| T1b | IC `W³ ∂_x v_y` | Yes; L1 plateau 4.07e-4 is finite-ζ plus O(v0²) |
| T2 | Cubic and roots (γ = 0.0526517, ω = 3.2450503) | Yes: measured γ within 0.03% of trace-free value, 50% off the traceful one |
| T3 | `tyy == tzz` exactly | As robustness only; the 0.1 stress cap is fully active |
| T4a | k² = 8π², rate 0.79271 | After M2 rerun |
| T4b | Enstrophy three-level order 2.07 | Yes, renamed |
| T5b | Errors 3.78 / 1.75 / 0.99%, roughly ∝ 1/ζ0 | Yes; the ζ0 = 2.5 point has start-up residual |
| T6b | Formula `zc_s/(ngpu*base_zc)`; efficiencies reproduce (0.82 ideal, 0.91 viscous at 8 GPUs) | After M8 |

## 3. Round-1 fixes

| Status | Findings |
|---|---|
| Fixed in code and paper | C1, C2, M1, M2, M3, M4, M6, M8, M9, M10, M11, M12, M13 |
| Partial | M5, M7, and latent parts of M8 |

- **M5 partial:** the collar is fixed, but initial data are still zero-stress (`emri_disk_2d.cpp:2359–2385`).
- **M7 partial:** the r_BL/R factor is fixed (618). `r_isco = 6.0` is still hard-coded (`gen_emri_disk2d.py:308`) and the Kerr mass is still `m_tot` (572). Both are harmless for the a₁ = 0 campaign.
- **M8 latent:** `SetSpeciesLimits` is applied only for IdealGas (`primitive_solver_hyd.hpp:190–194`), and `PrimToConsPt` (201–253) omits viscous terms but is unused.

**NRPIC independence**
- The solver, both pgens and the paper have no `particles/` include or mention.
- The build is not completely independent:
  - `athenak/src/driver/driver.cpp:29–30` includes two `particles/` headers and calls `nrpic::` hooks at 499, 595, 654 and 682.
  - `athenak/src/pgen/pgen.cpp:30` includes `particles/particles.hpp`, with a guarded restart hook at 637–639.
- All hooks are inert at runtime for this project (`athenak/src/particles/nrpic_guard.cpp:105–109`, `nrpic_refine.cpp:198–210`).
- The accurate claim is "no NRPIC code path affects the results", not "complete independence".
