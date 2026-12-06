# 4D-Covariant Trace-Free SKS-2017 Simplified Israel–Stewart Shear Viscosity for 2D Relativistic EMRI–AGN Disk Inspirals

## 1. Overview & Motivation

This document records the formulation, implementation, compiler bug root-cause & fix, verification/convergence benchmarks, float64 CPU-vs-GPU parity, 1–8 B200 GPU weak scaling, block-quantized AMR hierarchy, and 8-GPU low-resolution 200-orbit AGN-disk EMRI campaign (`agndisk_sks_lr200`) on branch `feat/emri-disk-2d`.

**Why Scheme A (4D-Covariant Trace-Free Simplified Israel–Stewart, Shibata, Kiuchi & Sekiguchi 2017 / Fujibayashi et al. 2018)?**
- Parabolic Navier–Stokes viscosity is acausal and ill-posed in general relativity, and flat-2D spatial viscous prescriptions break general covariance near the Kerr ISCO.
- Full BDNK relativistic hydrodynamics requires evolving all 4-velocity time derivatives and second-order hydrodynamic frames with strict frame-parameter tuning, making it substantially more expensive for 200–1000 orbit cold supersonic ($M \sim 15$) thin-disk AMR simulations.
- Our Scheme A implementation evolves the 4D-covariant simplified Israel–Stewart auxiliary tensor $\mathcal{T}_{\mu\nu} = \tilde{\tau}^0_{\mu\nu} - \zeta \Delta_{\mu\nu}$ (4 equatorial spatial components $\mathcal{T}_{xx}, \mathcal{T}_{xy}, \mathcal{T}_{yy}, \mathcal{T}_{zz}$ stored as signed passive conserved densities $\tilde{D}\mathcal{T}_{ij}$), eliminating all time derivatives and Christoffel symbols from the viscous evolution equation, projecting out the exact 4D rest-frame trace $\Delta^{\alpha\beta}\mathcal{T}_{\alpha\beta}$ to prevent unphysical bulk dissipation and negative pressure shifts in cold gas, and capping the Lorentz-invariant stress ratio via $f_{\mathrm{cap}}$ for shock stability.

**NRPIC / Particle Independence:**
- Neither the SKS-2017 viscous solver, `emri_disk_2d.cpp`, `gr_visc_bench.cpp`, nor the paper (`emri_disk2d_paper/`) includes or references `particles/` or NRPIC.
- Upstream AthenaK `driver.cpp` and `pgen.cpp` contain guarded `nrpic::` hooks from the shared repository that are completely inert at runtime for this project; no NRPIC code path executes or affects any result here.

---

## 2. Modified & Added Source Files

| File | Role |
|---|---|
| `athenak/src/dyn_grmhd/gr_visc_is.hpp` | 4D-covariant trace-free projection `ComputeViscStress3p1`, causality speed $c_{\mathrm{long}}$, stress-ratio limiter $f_{\mathrm{cap}}$, spatially varying $\nu(\mathbf{x}), \zeta(\mathbf{x})$ with smooth horizon taper $w_{\mathrm{hor}}$, and `PackAuxTensor`. |
| `athenak/src/eos/primitive_solver_hyd.hpp` | Static `KOKKOS_INLINE_FUNCTION SolveViscPointC2P` (in-place Picard-wrapped C2P with 0.5 under-relaxed fallback for `it >= 8`, up to 32 iterations, cold-gas pressure scaling `max(p_prev, 1e-2 * rho * mb)`, zero-stress reset on failure/floor, `PICARD_UNCONVERGED` diagnostic counter, startup causality warning). |
| `athenak/src/eos/primitive-solver/primitive_solver.hpp` | Reordered passive-scalar copy `Y[s] -> prim[PYF+s]` before `prim[PRH..PVZ]` writes to prevent CUDA 12.8.1 StackColoring aliasing. |
| `athenak/src/dyn_grmhd/rsolvers/flux_dyn_grmhd.hpp` | Free template `AddViscSideFlux<dir>` adding viscous momentum/energy fluxes and causal viscous characteristic wave speeds to HLLE + mass-flux upwinding for $\tilde{D}\mathcal{T}_{ij}$. |
| `athenak/src/dyn_grmhd/dyn_grmhd.cpp` | Free helper `EvalViscCoordVel`, MC slope-limited $\partial_a v^k$ (with one-sided excision fallback), Lie-derivative source term, viscous curvature source term, and pointwise semi-implicit backward-Euler relaxation update. |
| `athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp` | Free helper `EvalADMCoordVelXY`, 4D-covariant isentropic secondary sink (`sink_2_mode=0`), locally normalized $\hat{U}_2^\mu$ zero-offset excess accretion torque, total viscous-fluid gravitational torque with primary reflex term, and 17-column radial Killing angular momentum flux diagnostics (including $-\dot{J}^{\mathrm{cum}}_{\mathrm{cool}}$). |
| `athenak/src/pgen/dyn_grmhd/gr_visc_bench.cpp` | Standalone benchmark problem generator (`shear_wave`, `shear_gauss`, `sound_wave`, `shock_tube`, `taylor_green`, `kh_turb`) with exact telegraph eigenmode initial conditions and fatal check for missing `visc_zeta_const`. |
| `scripts/mpirun_b200.sh` | Appends (`>>`) to `stdout.log` and guards `gpu_mem.log` header across checkpoint resumes so C2P-error history is never truncated. |
| `emri_disk2d/run_visc_solver_suite.py` | End-to-end verification, convergence, float64 CPU-vs-GPU parity, 1–8 B200 GPU weak-scaling, and `cz-figure-style` plotting harness. |
| `emri_disk2d/verify_sks_visc_cpu.py` | EMRI–disk CPU+MPI verification (`V1, V1b, V2a, V2b, V3` restart continuity). |
| `emri_disk2d/run_emri_smoke_test.py` | 2-orbit 1-GPU B200 EMRI–disk smoke test (`Q=200, M/16`) + 2×2 verification figure. |
| `emri_disk2d/gen_emri_disk2d.py` | `--agndisk-lr200` generator for the 8-GPU low-resolution 200-orbit campaign (`S01..S08`). |
| `emri_disk2d/plot_sink_study.py` | Live monitor & publication figure generator updated for 22-col `sink_diag.hst`, 17-col `radprof.dat` (with $-\dot{J}_{\mathrm{cool}}$), dynamic `Q` pairs, and `S01..S08`. |

---

## 3. CUDA 12.8.1 (`sm_100`) StackColoring Miscompilation Root Cause & Fix

During initial B200 GPU testing of `T4a` and `T5a`, GPU runs corrupted the four viscous scalar slots `s_00..s_03` while CPU runs produced exact results. Disassembling `dyn_grmhd.cpp.o` with `cuobjdump --dump-ptx` proved the compiler bug:
- `nvcc 12.8.1` (`-O3`, `sm_100`) outlined a nested `[&]` lambda (`solve_c2p`) inside `PrimitiveSolverHydro::ConsToPrim` and merged the loop-scoped `Real prim_new[NPRIM]` with `Real Y[MAX_SPECIES]` inside `PrimitiveSolver::ConToPrim` onto identical stack offsets (`%rd2+0..47`), overwriting `s_00..s_03` with `(dens, velx, vely, velz)` on every non-excised cell on GPU.
- **Fixes applied**:
  1. Replaced the nested `[&]` lambda and `prim_new[NPRIM]` with static `KOKKOS_INLINE_FUNCTION SolveViscPointC2P` performing in-place `ps_.ConToPrim(prim_pt, ...)` with 5 scalar previous iterates and zero-initialized stack arrays.
  2. Reordered `Y[s] -> prim[PYF+s]` stores before `prim[PRH..PVZ]` in `primitive_solver.hpp`.
  3. Eliminated all remaining nested `[&]` lambdas in device kernels (`AddViscSideFlux<dir>`, `EvalViscCoordVel`, `EvalADMCoordVelXY`) and hoisted sibling-scope stack arrays (`vp[3], vm[3]`).
- **Verification (`T7_cpu_gpu_parity`, float64 `.bin`, `plm`)**:
  - Strong viscous shock (active `f_cap = 0.1` + FOFC): `max|GPU - CPU| = 1.819e-12`
  - 2D Taylor–Green vortex: `max|GPU - CPU| = 2.842e-14`
  - 2D curved Kerr–Schild disk (excision + cooling): `max|GPU - CPU| = 2.887e-14`

---

## 4. Audit-Clean Verification, Convergence & Parity Ledger (`visc_solver_suite_results.json`)

All runs below used the exact rebuilt CPU and B200 binaries with **0 C2P errors**, **0 `PICARD_UNCONVERGED`**, **0 NaNs**, and **0 cold-floor disk cells** (`double_precision = true` binary output throughout).

### 4.1 1D & 2D Flat-Space and Curved-Spacetime Benchmarks

| Test | Setup (strictly causal) | Key Metric | Measured Values & Unbiased 3-Level Richardson Orders |
|---|---|---|---|
| **T1a** 1D Shear Wave | $\nu=10^{-2}, \zeta=50, A=10^{-4}, N=32..256$ | $L_1(v_y)$ vs exact telegraph | `4.73e-3, 1.38e-3, 5.48e-4, 1.55e-4`; orders `[1.78, 1.33, 1.82]`; $\gamma_d$ rel err `9.21e-6` |
| **T1b** 1D Gaussian Shear | $\nu=10^{-2}, \zeta=50, v_0=0.1, N=64..512$ | 3-level Richardson $L_1(v_y)$ | `1.70e-3, 5.04e-4, 1.28e-4`; orders **`[1.75, 1.98]`** |
| **T2** 1D Viscous Sound Wave | $\nu=2\times 10^{-3}, \zeta=200, \Gamma=4/3, N=32..256$ | $\gamma_{\mathrm{num}}$ vs exact TF `0.052652` (traceful `0.078957`) | rel err `8.27e-3, 1.87e-3, 4.60e-4, 1.23e-4`; orders **`[2.15, 2.02, 1.90]`** |
| **T3a** 1D Strong Viscous Shock | $P_L/P_R=1333, \zeta=25, f_{\mathrm{cap}}=0.1, N=512$ | Robustness & $yy=zz$ symmetry | `tyy_tzz_sym_err = 0.0`, 0 C2P errs, 0 `PICARD_UNCONVERGED` for $\nu=0, 2\times 10^{-3}, 10^{-2}$ |
| **T3b** 1D Moderate Viscous Shock | $P_L/P_R=10, \nu=5\times 10^{-3}, \zeta=50, N=128..1024$ | 3-level Richardson $L_1(\rho), L_1(v^x)$ | $\rho$: **`[1.08, 1.04]`**; $v^x$: **`[1.00, 0.81]`** |
| **T4a** 2D Taylor–Green Vortex | $\nu=5\times 10^{-3}, \zeta=25, v_0=0.05, N=32..256$ | 3-level Richardson $L_1(\mathbf{v})$, $E_{\mathrm{tot}}$ drift | orders **`[1.52, 1.60]`**; $E_k$ rate err `7.17e-3 -> 1.49e-3`; `.hst` energy drift `5.45e-14` |
| **T4b** 2D Viscous KH Roll-Up | $\mathrm{Re}_L=500, \mathrm{Re}_a=12.5, \nu=4\times 10^{-4}, N=128..512$ | 3-level Richardson enstrophy & fields | $Z = 1.2265, 1.2274, 1.2276$ (`Z_rich_ord = 2.07`); `rich_ord_v = 1.81`, `rich_ord_rho = 1.08` |
| **T5a** Curved Kerr–Schild Disk (Spatial) | Uniform L3 annulus $r\in[6,15]\,M$, $\zeta_0=5$, `base_nx=128,256,512` ($\Delta x = M/4, M/8, M/16$) | Area-wtd median $|\tau_{r\phi}/\sigma_{\mathrm{GR}}-1|$ & profile Richardson | `1.840% -> 1.747% -> 1.721%`; profile Richardson order **`2.27`** (`d48=3.86e-4, d816=8.02e-5`) |
| **T5b** Curved Kerr–Schild Disk ($\zeta_0$) | Uniform L3 `M/8` annulus, $\zeta_0 \in \{2.5, 5, 10\}$ | Area-wtd median $|\tau_{r\phi}/\sigma_{\mathrm{GR}}-1|$ | **`3.783% -> 1.747% -> 0.983%`** ($\propto \zeta_0^{-1}$) |

### 4.2 Float64 CPU-vs-GPU Parity (`T7_cpu_gpu_parity`, `plm`)

| Case | `max|GPU - CPU|` (all 8 vars) | `dens` | `velx` | `vely` | `press` | `s_00` | `s_01` | `s_02` | `s_03` |
|---|---|---|---|---|---|---|---|---|---|
| `shock_strong_cap` (1D, `f_cap=0.1`, FOFC) | `1.819e-12` | `2.75e-14` | `6.22e-15` | `0.00e+00` | `1.95e-14` | `1.82e-12` | `0.00e+00` | `4.62e-14` | `4.62e-14` |
| `taylor_green_2d` (2D, periodic) | `2.842e-14` | `1.11e-15` | `1.60e-16` | `1.95e-16` | `1.11e-15` | `2.49e-14` | `5.19e-15` | `2.84e-14` | `2.49e-14` |
| `ks_disk_curved` (2D, KS excision + cooling) | `2.887e-14` | `2.89e-14` | `3.77e-15` | `3.33e-15` | `4.44e-16` | `1.24e-14` | `7.83e-15` | `1.33e-14` | `2.66e-15` |

### 4.3 Multi-GPU Weak Scaling (`T6b`, `gb211` Single-Node NVLink, 3 Repeats × 1000 Cycles, 2.10M Cells/GPU, `128^2` MB)

| GPUs | Total Cells | Ideal Throughput (zc/s) | Ideal Eff. | SKS-2017 Throughput (zc/s) | SKS-2017 Eff. | Viscous Overhead |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2.10M | `1.080e8 ± 1.02e4` | `100.00% ± 0.01%` | `4.842e7 ± 4.23e3` | `100.00% ± 0.01%` | `+122.9%` (`2.23x`) |
| 2 | 4.19M | `1.939e8 ± 1.85e5` | `89.81% ± 0.09%` | `9.206e7 ± 6.84e4` | `95.05% ± 0.07%` | `+110.6%` (`2.11x`) |
| 4 | 8.39M | `3.643e8 ± 3.03e6` | `84.37% ± 0.70%` | `1.783e8 ± 5.20e4` | `92.07% ± 0.03%` | `+104.3%` (`2.04x`) |
| 8 | 16.78M | `7.123e8 ± 2.03e6` | `82.48% ± 0.23%` | `3.501e8 ± 2.37e6` | **`90.37% ± 0.61%`** | `+103.5%` (`2.03x`) |

- **1-GPU AMR EMRI–Disk Overhead (`T6a`, `Q=200, M/16, 64^2` MB, 0.5 orbit)**:
  - Ideal: `46.9 orb/hr` (`5.265e7 zc/s`)
  - SKS-2017: **`25.6 orb/hr`** (`2.738e7 zc/s`, zone-cycle overhead `+92.3%`, wall overhead `+83.1%`).

---

## 5. Block-Quantized AMR Hierarchy (`agndisk_sks_lr200`)

With domain $[-128\,M, 128\,M]^2$, root grid `base_nx = 128` ($\Delta x_0 = 2\,M$), and MeshBlock size `mb_nx = 64` (2×2 root blocks of width $128\,M$), MeshBlock-level refinement quantizes static nested boxes to integer multiples of parent block widths:

| Physical Level $\ell$ | Grid Spacing $\Delta x_\ell$ | Actual Static Half-Width around BH1 | Coverage Role |
|---:|---:|---:|---|
| 0 | $2\,M$ | $128\,M$ | Root domain (entirely refined to $\ell \ge 1$) |
| 1 | $1\,M$ | $128\,M$ | Outer collar ($r_{\mathrm{damp}} = 96\,M, r_{\mathrm{feed}} = 116\,M$) |
| 2 | $M/2$ | $64\,M$ | Outer disk wake |
| 3 | $M/4$ | $32\,M$ | Mid-disk & $r_{\mathrm{orb}} = 20\,M$ spiral arms |
| 4 | $M/8$ | $16\,M$ | Inner disk & $r_{\mathrm{orb}} = 10\,M$ spiral arms |
| 5 | $M/16$ | $8\,M$ + moving BH2 tracking box | Primary horizon ($r \le 8\,M$) + moving secondary Hill sphere & sink |

---

## 6. EMRI–Disk Verification & 8-GPU 200-Orbit Campaign (`agndisk_sks_lr200`)

- **Production Matrix (`S01..S08`, `gb211`, 8 × NVIDIA B200, 1 GPU per case, `M/16`, `64^2` MB, `200` orbits, $h/r = 0.07$, $\sigma_\Sigma = 0$, $\beta_{\mathrm{cool}} = 0.1$, $\zeta_0 = 5$, $f_{\mathrm{cap}} = 0.1$, $r_s = 0.25\,r_{\mathrm{H}}$, $\gamma_s = 1.0$, covariant isentropic `sink_2_mode = 0`)**:
  - `S01..S04` ($r_{\mathrm{orb}} = 10\,M$, $T_{\mathrm{orb}} = 198.69\,M$): $(Q, \alpha_{\mathrm{v}}) = (200, 0.10), (200, 0.03), (1000, 0.10), (1000, 0.03)$ on GPUs 0–3.
  - `S05..S08` ($r_{\mathrm{orb}} = 20\,M$, $T_{\mathrm{orb}} = 561.99\,M$): $(Q, \alpha_{\mathrm{v}}) = (200, 0.10), (200, 0.03), (1000, 0.10), (1000, 0.03)$ on GPUs 4–7.
- **EMRI–Disk CPU+MPI Verification (`verify_sks_visc_cpu.py`)**:
  - `V1` axisymmetric Kerr–Schild disk (`t = 25 M`): 4D trace-free rel `1.367e-15`; `r=[6,10]M` median $|\tau_{r\phi}/\sigma_{\mathrm{GR}} - 1| = 4.56\%$ (`0.95440`); outward viscous angular-momentum transport $\dot{J}_{\mathrm{visc}} = -4.818\times 10^{-2} < 0$, $\dot{J}_{\mathrm{adv}} = +5.169\times 10^{-2}$, $\dot{J}^{\mathrm{cum}}_{\mathrm{cool}} = +1.904\times 10^{-2}$; `0` C2P errors, `0` NaNs, `0` cold-floor cells.
  - `V1b` differential uncooled viscous entropy heating (`viscous - inviscid` over `t=[15,25]M`, `r=[8,13]M`): `Q_num / Q_GR = 1.0073` (`+0.73%` vs exact GR; `Q_num / Q_Newt = 1.1051`).
  - `V2a` (`Q = 200`, `sink_2_mode = 0`, `r_s = 0.25 r_H`, `gamma_s = 1.0`): circular orbit identity `circ_err = 3.070e-14`, `Mdot_grav / Mdot_bar = 1.0066`, zero comoving offset `|T_exc_gr - T_exc_nw| / (Mdot * ell2) = 8.133e-3`.
  - `V2b` (`Q = 1000`): `circ_err = 8.806e-16`, `Mdot_grav / Mdot_bar = 1.0014`, `|T_exc_gr - T_exc_nw| / (Mdot * ell2) = 3.937e-3`.
  - `V3` restart continuity (`V2a` restarted from `emri_disk.00001.rst` at `t = 7.5 M -> 15.0 M`): `user.hst` max rel diff `1.763e-13`, `sink_diag.hst` max rel diff `2.165e-13`, cell-by-cell `mhd_w.bin` primitives diff **`0.000e+00`**, viscous tensor `T_ij` (`s_00..s_03`) diff **`0.000e+00`**.
- **2-Orbit 1-GPU B200 EMRI Smoke Test (`run_emri_smoke_test.py`)**:
  - `Q = 200`, $\alpha_{\mathrm{v}} = 0.10$, $r_{\mathrm{orb}} = 10\,M$, $M/16$ (`64^2` MB), 2.0 orbits (`tlim = 397.38 M`) completed in `312.8 s` (**`23.0 orb/hr`**); `0` C2P errors, `0` `PICARD_UNCONVERGED`, `0` NaNs, `0` disk cold-floor cells outside $r_2 > 0.5\,r_{\mathrm{H}}$ (2 transient adiabatic expansion-fan cells directly behind the Mach-15 circumsecondary bow shock); final `Mdot2_grav/Mdot0 = 5.551`, `T_grav/J0 = 0.138`; 2×2 verification figure saved to `figures/fig_emri_smoke_verify.png`.
- **8-GPU Production Campaign Launch (`agndisk_sks_lr200`)**:
  - `JOB1 = 2579827` (`sbatch emri_disk2d/agndisk_sks_lr200.sbatch`, 8 × B200 GPUs on `gb211`, 24h wall limit, `-t 23:30:00` graceful checkpoint).
  - `JOB2 = 2579828` (`--dependency=afterany:2579827`, automatic `.rst` continuation for any remaining `r_orb = 20 M` orbits).

---

## 7. Auxiliary-Tensor Hardening Fix (`S05` `orb = 40.88` Blowup Root Cause & Recovery)

During `agndisk_sks_lr200` Segment 1, `S05_Q200_a010_r20_M16` ($Q=200, \alpha_{\mathrm{v}}=0.10, r_{\mathrm{orb}}=20\,M$) diverged at $t = 22{,}974\,M$ (`orb = 40.88`) with `PICARD_UNCONVERGED` and `Dye = D * T_xx` reaching `-2.85e16 -> -1.90e17` in a low-density gap/shock cell (`D = 7.2e-5`), while `S02` showed an elevated `disk max|T_ij| = 1.10e2` at `rho = 1.6e-4`. Three compounding mechanisms were identified and fixed:
1. **Rarefaction density-ratio amplification** (`dyn_grmhd.cpp`): `S_expl_dd` previously scaled the explicit Lie-derivative stretching by pre-flux `D_prim`, so cells undergoing sharp rarefactions (`D_new << D_prim`) amplified $\mathcal{T}_{ij}$ by $D_{\mathrm{prim}}/D_{\mathrm{new}}$. Fixed by scaling `S_expl_dd` with `D_src = fmin(D_prim, D_new)` (and zeroing `S_expl_dd` for `D_new <= 2 * vol * dfloor`).
2. **Unbounded auxiliary tensor $\mathcal{T}_{ij}$ in saturated shocks / AMR boundaries** (`gr_visc_is.hpp`, `dyn_grmhd.cpp`, `primitive_solver_hyd.hpp`): `f_cap = 0.1` capped only the output stress $\Pi_{\mu\nu}$ in `ComputeViscStress3p1`, leaving the evolved $\mathcal{T}_{ij}$ uncapped when $|\partial_a v^c| \gg \lambda_{\mathrm{rel}} = (\alpha/W)\zeta$ or across conserved AMR prolongation jumps. Added `LimitAuxTensorCovariant`, which decomposes $\mathcal{T}_{ij} = \tau^{0,\mathrm{TF}}_{ij} + (\delta_{\mathrm{tr}} - \zeta)\Delta_{ij}$ covariantly and bounds $\|\tau^{0,\mathrm{TF}}\| \le \tau_{\max} = \min(\max(5 f_{\mathrm{cap}}/\nu, 20\zeta), 5\times 10^3)$ and $|\delta_{\mathrm{tr}}| \le \min(\tau_{\max}, \max(5\zeta, 10))$ (a bit-for-bit no-op on all smooth and moderate-shear flows, applied post-IMEX in `dyn_grmhd.cpp` and pre-Picard in `SolveViscPointC2P`).
3. **Zero-stress reset on `!picard_conv`** (`primitive_solver_hyd.hpp`): `SolveViscPointC2P` now also triggers on `!picard_conv`, falling back cleanly to ideal C2P with the exact zero-stress auxiliary state $\mathcal{T}_{ab} = -\zeta \Delta_{ab} = -\zeta(\gamma_{ab} + u_a u_b)$.

- **Post-Hardening Float64 CPU-vs-GPU Parity (GPU 4, `plm`, 0 C2P/Picard/NaN errors)**:
  - `shock_strong_cap` (1D, `f_cap=0.1`, FOFC): `max|GPU - CPU| = 4.661e-12`
  - `taylor_green_2d` (2D periodic): `max|GPU - CPU| = 2.487e-14`
  - `ks_disk_curved` (2D Kerr–Schild excision + cooling): `max|GPU - CPU| = 3.164e-14`
- **Post-Hardening CPU+MPI Verification (`verify_sks_visc_cpu.py`, `V1`–`V3`)**:
  - `V1`: 4D trace rel `1.546e-15`, `r=[6,10]M` `tau_rphi/sigma_GR = 0.95440` (`4.56%`), `Jdot_visc = -4.8178e-2`, `Jdot_adv = +5.1686e-2`, `Jdot_cool = +1.9036e-2`.
  - `V1b`: differential viscous heating `Q_num / Q_GR = 1.0073` (`Q_num / Q_Newt = 1.1051`).
  - `V2a` / `V2b`: `circ_err = 1.447e-13` / `1.866e-14`, `Mdot_grav / Mdot_bar = 1.0067` / `1.0014`, zero comoving offset `7.84e-3` / `3.94e-3`.
  - `V3`: `.rst` restart continuity `user.hst = 0.000e+00`, `sink_diag.hst = 0.000e+00`, `mhd_w_prim = 0.000e+00`, `mhd_w_visc_Tij = 0.000e+00` (exact bit-for-bit continuity).
- **`S05` Recovery**: Cleanly rolled `S05_Q200_a010_r20_M16` back to its uncontaminated `orb = 40.00` checkpoint (`emri_disk.00004.rst`, contaminated post-40.0 outputs archived to `pre_fix_blowup_backup/`) and resumed on GPU 4 with the hardened binary; verified cleanly past the former `orb = 40.88` blowup to `orb > 44.6` with `0` C2P/Picard/NaN/floor errors and `W_max = 2.14`.

