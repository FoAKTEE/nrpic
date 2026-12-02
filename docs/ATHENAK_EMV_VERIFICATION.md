# AthenaK 3+1 Einstein–Maxwell–Vlasov (EMV) Verification Report

## 1. Overview & Verified Architecture

This document records the build configuration, Slurm execution commands, problem-generator test suites, defect fixes, and quantitative CPU OpenMP + CUDA GPU verification results for the native $3+1$ **Einstein–Maxwell–Vlasov (EMV)** stack in AthenaK (`G = c = 1`, signature `(-,+,+,+)`, Gaussian / Heaviside-$4\pi$ electromagnetic units matching `Z4c`):

- **Curved-Spacetime $3+1$ Maxwell Solver (`athenak/src/maxwell/`)**:
  - Evolves weight-$+1$ densitized spatial fields $\mathcal{E}^i = \sqrt{\gamma}\,E^i$, $\mathcal{B}^i = \sqrt{\gamma}\,B^i$ together with covariant hyperbolic divergence-cleaning scalars $(\Psi, \Phi)$.
  - Two-pass constitutive curl discretization via covector $1$-forms $\mathfrak{E}_k = (\alpha/\sqrt{\gamma})\gamma_{kl}\mathcal{E}^l + \epsilon_{klm}\beta^l\mathcal{B}^m$ and $H_k = (\alpha/\sqrt{\gamma})\gamma_{kl}\mathcal{B}^l - \epsilon_{klm}\beta^l\mathcal{E}^m$, guaranteeing exact discrete $\partial_i(\epsilon^{ijk}\partial_j V_k) = 0$ on arbitrary non-diagonal curved $3$-metrics.
  - Exact weight-$+1$ vector-density Lie shift transport, 2nd/4th/6th-order centered finite differences with Kreiss–Oliger dissipation, outgoing Sommerfeld radiative boundary conditions, and additive electromagnetic stress-energy assembly $T^{\rm tot}_{\mu\nu} = T^{\rm kin}_{\mu\nu} + T^{\rm EM}_{\mu\nu}$ across all `Tmunu` modes (`u_tmunu`, `step_density`, `stage_extrap`).
- **Structure-Preserving Charged Kinetic Pusher & Esirkepov Deposition (`athenak/src/particles/nrpic_emv.{hpp,cpp}`)**:
  - Symplectic 2-stage 4th-order Gauss–Legendre (`gl4`) and implicit `midpoint` integrators in canonical Darboux coordinates $(x^i, p_i)$ ($p_i = u_i + q A_i$ or minimal-coupling Lorentz force on evolved mesh $(\mathcal{E}^i, \mathcal{B}^i)$), with $C^2$ quintic Hermite, cubic Hermite, and cubic B-spline metric/field interpolation.
  - Cell-split ray-integral 3D curved-spacetime Esirkepov current deposition satisfying the discrete continuity identity $\rho_{\mathcal{Q}}^{n+1} - \rho_{\mathcal{Q}}^n + \Delta t\,\nabla_h\cdot\mathcal{J}^{n+1/2} = 0$ to machine roundoff on general curved meshes.
  - Stage-accurate Lagrangian deposition (`Particles::NrpicEmvStageDeposit` in `before_stagen`) refreshing `padm->adm` (`Z4cToADM`) and `met1` on every Runge–Kutta stage, plus Majumdar–Papapetrou (`emv_well_balanced_mp`) critical $|Q| = M$ cancellation.
- **Unified EMV Verification Problem Generator & Input Decks**:
  - Problem generator: `ProblemGenerator::EmvTests` (`pgen_name = emv_tests`) in `athenak/src/pgen/nrpic/emv_tests.cpp`, registered in `athenak/src/pgen/pgen.{hpp,cpp}`.
  - Input decks (`athenak/inputs/nrpic/`):
    1. `emv_01_wave_minkowski.athinput` — 3D vacuum EM wave in shifted Minkowski spacetime (4th/6th-order convergence & $\partial_i\mathcal{E}^i, \partial_i\mathcal{B}^i$ conservation).
    2. `emv_01_wave_curved.athinput` — 3D vacuum EM wave in non-diagonal curved Weyl static metric (`curved_weyl`) and general curved static metric with hyperbolic divergence cleaning (`curved_general`).
    3. `emv_02_particle_gyro_curved.athinput` — Relativistic charged particle GL4 cyclotron convergence and Killing/canonical momentum conservation in flat and static curved inhomogeneous backgrounds.
    4. `emv_02_esirkepov_continuity.athinput` — 3D curved-spacetime multi-particle cloud crossing cell & MeshBlock boundaries, verifying exact discrete Esirkepov charge continuity.
    5. `emv_03_rn_extremal_orbit.athinput` — Near-extremal Reissner–Nordström black hole ($|Q|/M = 0.999$) in horizon-penetrating Cartesian Kerr–Schild coordinates: radial electrostatic hover, circular orbit frequency, and outer-horizon plunge.
    6. `emv_04_coupled_collapse.athinput` — Fully coupled dynamical $3+1$ Z4c + Maxwell + charged Vlasov spherical collapse from exact nonlinear radial ADM Hamiltonian constraint initial data matched to exterior isotropic Reissner–Nordström.
    7. `emv_05_neutral_regression.athinput` — Dynamical $3+1$ Z4c + self-gravitating neutral massive NRPIC regression test (`charge = 0`), paired with `problems/tests/tracer_mesh_circular.athinput`.

---

## 2. Clean Slurm Build Commands & Executables

All builds and verification runs were executed strictly on reserved Slurm compute nodes via `run_on_slurm.sh` without touching pre-existing `build_cpu`, `build_omp`, or `build_gpu` directories.

### 2.1 CPU OpenMP Build (`build_emv_cpu`)
- **Compiler & Stack**: GCC `12.3.0`, CMake `3.30.2`, Kokkos `4.7.2` (`OpenMP` backend, `-O3 -DNDEBUG -g -march=x86-64-v3`).
- **Slurm Build Job**: `Job 2414869` (full clean build) and `Job 2415742` (incremental zero-warning build) on `ga129`.
- **Executable**: `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emv_cpu/src/athena` (`334 MiB`).
- **Exact CMake Invocation**:
  ```bash
  CMAKE_BIN="/weka/apps/software/spack/gcc/12.3.0/cmake/3.30.2-humeipmg6xokqiehtg54xp6sf3geaorc/bin/cmake"
  GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
  SCRATCH_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv"

  bash /home/schmidt/ssci-haiyangw/.gemini/config/skills/hpc-login-node-guardrail/scripts/run_on_slurm.sh \
    --mode gpu --name emv_build_cpu --time 00:30:00 -- bash -c "
      export PATH=\"\$(dirname ${CMAKE_BIN}):${GCC_DIR}/bin:\${PATH}\"
      export LD_LIBRARY_PATH=\"${GCC_DIR}/lib64:\${LD_LIBRARY_PATH:-}\"
      ${CMAKE_BIN} -S /home/schmidt/ssci-haiyangw/nrpic/athenak \
        -B ${SCRATCH_ROOT}/build_emv_cpu \
        -G 'Unix Makefiles' \
        -DPROBLEM=built_in_pgens \
        -DAthena_ENABLE_MPI=OFF \
        -DAthena_ENABLE_OPENMP=ON \
        -DCMAKE_CXX_COMPILER=${GCC_DIR}/bin/g++ \
        -DCMAKE_C_COMPILER=${GCC_DIR}/bin/gcc \
        -DKokkos_ENABLE_SERIAL=OFF \
        -DKokkos_ENABLE_OPENMP=ON \
        -DKokkos_ENABLE_CUDA=OFF \
        -DCMAKE_BUILD_TYPE=RelWithDebInfo \
        -DCMAKE_CXX_FLAGS_RELWITHDEBINFO='-O3 -DNDEBUG -g -march=x86-64-v3'
      ${CMAKE_BIN} --build ${SCRATCH_ROOT}/build_emv_cpu --parallel 16
    "
  ```

### 2.2 CUDA GPU Builds (`build_emv_gpu` for Ampere `sm_80` & `build_emv_gpu_b200` for Blackwell `sm_100`)
- **Compiler & Stack**: CUDA `12.8.93` (`nvcc_wrapper` + host GCC `12.3.0`), CMake `3.30.2`, Kokkos `4.7.2` (`SERIAL;CUDA`).
- **Slurm Build Jobs**:
  - `Job 2414869` / `Job 2415742` (`ga129`, NVIDIA A100-SXM4-80GB, `Kokkos_ARCH_AMPERE80=ON`): `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emv_gpu/src/athena` (`141 MiB`).
  - `Job 2416026` (`gb213`, NVIDIA B200 183 GB, `Kokkos_ARCH_BLACKWELL100=ON`): `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emv_gpu_b200/src/athena` (`142 MiB`).
- **Exact CMake Invocation (Blackwell B200)**:
  ```bash
  CUDA_HOME="/apps/software/extern/cuda/12.8.1"
  bash /home/schmidt/ssci-haiyangw/.gemini/config/skills/hpc-login-node-guardrail/scripts/run_on_slurm.sh \
    --mode gpu --partition b200 --cpus 16 --mem 64G --name emv_b200_gpu_verify --time 00:25:00 -- bash -c "
      ${CMAKE_BIN} -S /home/schmidt/ssci-haiyangw/nrpic/athenak \
        -B ${SCRATCH_ROOT}/build_emv_gpu_b200 \
        -G 'Unix Makefiles' \
        -DPROBLEM=built_in_pgens \
        -DAthena_ENABLE_MPI=OFF \
        -DAthena_ENABLE_OPENMP=OFF \
        -DCMAKE_CXX_COMPILER=${SCRATCH_ROOT}/build_emv_gpu_b200/nvcc_wrapper_pinned \
        -DCMAKE_C_COMPILER=${GCC_DIR}/bin/gcc \
        -DCUDAToolkit_ROOT=${CUDA_HOME} \
        -DCMAKE_BUILD_RPATH='${CUDA_HOME}/lib64;/usr/local/cuda-12.8/targets/x86_64-linux/lib' \
        -DKokkos_ENABLE_SERIAL=ON \
        -DKokkos_ENABLE_CUDA=ON \
        -DKokkos_ARCH_BLACKWELL100=ON \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_CXX_FLAGS_RELEASE='-O3 -DNDEBUG'
      ${CMAKE_BIN} --build ${SCRATCH_ROOT}/build_emv_gpu_b200 --parallel 16
    "
  ```

### 2.3 Slurm Verification Job Summary

| Slurm Job ID | Node / Hardware | Backend | Scope & Result |
| :--- | :--- | :--- | :--- |
| `2414869` | `ga129` (AMD EPYC + A100) | CPU + GPU (`AMPERE80`) | Full clean CMake build of `build_emv_cpu` and `build_emv_gpu` (`0` errors) |
| `2415827` | `ga129` (16 OpenMP threads) | CPU OpenMP | **Full 5-suite verification (`16/16` checks `PASS`)** |
| `2416026` | `gb213` (NVIDIA B200 183 GB + Intel Xeon Platinum 8592+) | CUDA GPU (`BLACKWELL100`) + Xeon AVX-512 | **Full 5-suite CUDA GPU verification (`16/16` checks `PASS` in ~22s) + Xeon bit-for-bit neutral regression (`PASS`)** |

---

## 3. Quantitative Physics Verification Results (All 5 Suites)

### Suite 1: 3D Vacuum Electromagnetic Wave Convergence & Constraint Conservation

Decks: `athenak/inputs/nrpic/emv_01_wave_minkowski.athinput` and `athenak/inputs/nrpic/emv_01_wave_curved.athinput`.
- **1A / 1B (Shifted Minkowski)**: Exact oblique 3D circularly polarized vacuum wave $\mathbf{k} = 2\pi(1,1,1)$ advected with non-zero shift $\beta^i = (0.12, -0.07, 0.05)$ and lapse $\alpha = 1.1$ on $[0,1]^3$.
- **1C (`curved_weyl`)**: Exact curved-spacetime wave solution on a static non-diagonal Weyl metric $\gamma_{ij} = e^{2\mu(x)}\delta_{ij} + \text{off-diag}(x)$, $\alpha(x) = e^{\mu(x)}$ where $g^{00} = -e^{-2\mu}$ and $g^{ij}$ has exact harmonic wave modes despite spatial curvature and off-diagonal metric components.
- **1D (`curved_general` + Divergence Cleaning)**: Non-uniform lapse, conformal factor, and shift with a seeded initial Gaussian/sinusoidal Gauss-law violation $\partial_i\mathcal{E}^i(0) \neq 0$ damped exponentially by hyperbolic $\Psi$ cleaning ($\kappa_E = 2.5$).

| Subtest | Scheme & Grid | CPU OpenMP (`Job 2415827`) | CUDA GPU B200 (`Job 2416026`) | $\max|\partial_i\mathcal{E}^i|$ (GPU) | $\max|\partial_i\mathcal{B}^i|$ (GPU) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1A Shifted Minkowski** | FD4, $N=16\to 32\to 64$ ($t=0.4$) | $L_2$: `4.5429e-4 -> 2.8787e-5 -> 1.8054e-6`<br>**$p_{16\to 32}=3.9801$, $p_{32\to 64}=3.9950$** | $L_2$: `4.5429e-4 -> 2.8787e-5 -> 1.8054e-6`<br>**$p_{16\to 32}=3.9801$, $p_{32\to 64}=3.9950$** (`1.47s` at $64^3$) | `6.595e-14` | `6.728e-14` | **PASS** |
| **1B Shifted Minkowski** | FD6, $N=16\to 24\to 32$ ($t=0.25$) | $L_2$: `9.2733e-6 -> 8.2781e-7 -> 1.4820e-7`<br>**$p_{16\to 24}=5.9589$, $p_{24\to 32}=5.9796$** | $L_2$: `9.2733e-6 -> 8.2781e-7 -> 1.4820e-7`<br>**$p_{16\to 24}=5.9589$, $p_{24\to 32}=5.9796$** (`1.30s` at $32^3$) | `4.352e-14` | `4.055e-14` | **PASS** |
| **1C Curved Non-Diag Metric** | FD4, $N=16\to 32\to 64$ ($t=0.25$) | $L_2$: `2.8954e-4 -> 1.8347e-5 -> 1.1506e-6`<br>**$p_{16\to 32}=3.9801$, $p_{32\to 64}=3.9950$** | $L_2$: `2.8954e-4 -> 1.8347e-5 -> 1.1506e-6`<br>**$p_{16\to 32}=3.9801$, $p_{32\to 64}=3.9950$** (`1.30s` at $64^3$) | `5.845e-14` | `5.806e-14` | **PASS** |
| **1C Curved Non-Diag Metric** | FD6, $N=16\to 24\to 32$ ($t=0.20$) | $L_2$: `7.5655e-6 -> 6.7536e-7 -> 1.2091e-7`<br>**$p_{16\to 24}=5.9589$, $p_{24\to 32}=5.9797$** | $L_2$: `7.5655e-6 -> 6.7536e-7 -> 1.2091e-7`<br>**$p_{16\to 24}=5.9589$, $p_{24\to 32}=5.9797$** (`1.20s` at $32^3$) | `3.669e-14` | `3.484e-14` | **PASS** |
| **1D Curved Div Cleaning** | FD6, $32^3$, $\kappa_E=2.5$ ($t=1.5$) | $\text{RMS}(\partial_i\mathcal{E}^i)_f / \text{RMS}(\partial_i\mathcal{E}^i)_0 = \mathbf{0.18156}$ | $\text{RMS}(\partial_i\mathcal{E}^i)_f / \text{RMS}(\partial_i\mathcal{E}^i)_0 = \mathbf{0.18156}$ (`1.20s`) | damped $5.51\times$ | `2.809e-14` | **PASS** |

---

### Suite 2: Relativistic Charged Particle GL4 Symplectic Invariance & Curved Esirkepov Continuity

Decks: `athenak/inputs/nrpic/emv_02_particle_gyro_curved.athinput` and `athenak/inputs/nrpic/emv_02_esirkepov_continuity.athinput`.
- **2A (Relativistic Cyclotron & Curved Static Invariants)**: Integrates a relativistic charged particle ($q/m = 1$, $u_y = 1.2, u_z = 0.3$, $B_z = 1.2$) to $t = 20$ with `emv_pusher = gl4` and `emv_interp = quintic`, measuring exact cyclotron position error for $\Delta t \in \{0.05, 0.025\}$ and conservation of Killing energy $E_{\rm kill} = -p_0$ and canonical momenta $(P_y, P_z)$ in a curved static background with inhomogeneous $\alpha(x), \psi(x), \beta^i(x), \Phi_E(x), A_y(x)$.
- **2B (3D Curved-Spacetime Esirkepov Continuity)**: Evolves a neutral-sum multi-species relativistic charged cloud ($N_p = 160$, opposite charges crossing cell and MeshBlock faces in 3D curved spacetime with non-zero shift) over 40 cycles, checking total charge conservation $\sum \rho_{\mathcal{Q}}\,\Delta V$ and pointwise cell-by-cell continuity $\max|\rho_{\mathcal{Q}}^{n+1} - \rho_{\mathcal{Q}}^n + \Delta t\,\nabla_h\cdot\mathcal{J}^{n+1/2}|$.

| Subtest | Metric / Observable | CPU OpenMP (`Job 2415827`) | CUDA GPU B200 (`Job 2416026`) | Threshold | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **2A Flat Relativistic Gyro** | Position error ($\Delta t=0.05 \to 0.025$) | `2.3445e-08 -> 1.4655e-09` (**$p = 3.9998$**) | `2.3445e-08 -> 1.4655e-09` (**$p = 3.9998$**) | $p > 3.80$ | **PASS** |
| **2A Flat Symplectic Invariants** | $|\Delta E/E_0|$, $|\Delta P_{\rm can}|$ ($\Delta t=0.025$) | `1.536e-15`, `3.775e-15` | `1.396e-15`, `2.887e-15` | $< 10^{-12}$ | **PASS** |
| **2A Curved Static Inhomogeneous** | $|\Delta E_{\rm kill}/E_0|$, $|\Delta P_y|$, $|\Delta P_z|$ | `8.868e-09`, `1.973e-11`, `0.000e+00` | `8.868e-09`, `1.973e-11`, `0.000e+00` | $< 10^{-6}, 10^{-8}, 10^{-12}$ | **PASS** |
| **2B Curved 3D Esirkepov** | $\max|\rho_{\mathcal{Q}}|$, $|Q_{\rm tot}|$, $\max|\text{Cont.\ Res.}|$ | `20.022`, `1.145e-16`, **`4.690e-13`** | `20.022`, `6.939e-17`, **`3.979e-13`** | $< 10^{-11}$ | **PASS** |

---

### Suite 3: Charged Particles & Rings Around Static Near-Extremal Reissner–Nordström BH ($|Q|/M = 0.999$)

Deck: `athenak/inputs/nrpic/emv_03_rn_extremal_orbit.athinput`.
Background: Exact static Reissner–Nordström spacetime ($M = 1$, $Q/M = 0.999$, outer horizon $R_+ = M + \sqrt{M^2 - Q^2} = 1.04471018\,M$) in horizon-penetrating Cartesian Kerr–Schild coordinates on a $48^3$ mesh with exact densitized radial Coulomb field $\mathcal{E}^i = Q x^i / r^3$, $\mathcal{B}^i = 0$.

| Subtest ($|Q|/M = 0.999$) | Analytical Benchmark | CPU OpenMP (`Job 2415827`) | CUDA GPU B200 (`Job 2416026`) | Status |
| :--- | :--- | :--- | :--- | :--- |
| **3A Electrostatic Hover ($r_0 = 4M$)** | Exact static balance $q/m = (M/Q)/\sqrt{f(r_0)}$ ($t=15M$) | $|\Delta r|/r_0 = \mathbf{1.0768\times 10^{-6}}$, $|\Delta E_{\rm kill}|/E_0 = \mathbf{8.774\times 10^{-13}}$ | $|\Delta r|/r_0 = \mathbf{1.0768\times 10^{-6}}$, $|\Delta E_{\rm kill}|/E_0 = \mathbf{8.774\times 10^{-13}}$ | **PASS** |
| **3B Circular Orbit ($r_0 = 5M, q/m = 0.5$)** | Exact $\Omega_{\rm exact} = 0.058552219\,M^{-1}$ ($t=25M$, $8$-particle ring) | $\Omega_{\rm num} = 0.058552236$, **$|\Delta\Omega|/\Omega = 3.021\times 10^{-7}$**, $|\Delta r|/r_0 = 1.775\times 10^{-8}$ | $\Omega_{\rm num} = 0.058552236$, **$|\Delta\Omega|/\Omega = 3.021\times 10^{-7}$**, $|\Delta r|/r_0 = 1.775\times 10^{-8}$ | **PASS** |
| **3C Outer-Horizon Plunge** | Inward plunge from $r_{\rm init} = 2.20\,M$ across $R_+ = 1.04471\,M$ ($t=4.5M$) | $r_{\rm final} = \mathbf{0.86167\,M} < R_+$ (smooth, finite, $\partial_i\mathcal{B}^i = 0$) | $r_{\rm final} = \mathbf{0.86167\,M} < R_+$ (smooth, finite, $\partial_i\mathcal{B}^i = 0$) | **PASS** |

---

### Suite 4: Fully Coupled Dynamical $3+1$ Z4c + Maxwell + Charged Vlasov Spherical Collapse

Deck: `athenak/inputs/nrpic/emv_04_coupled_collapse.athinput`.
Initial data: Compact $C^4$ spherically symmetric charged Vlasov cloud ($R_c = 3.0$) initialized by solving the exact nonlinear radial ADM Hamiltonian constraint ODE
$$\psi''(r) + \frac{2}{r}\psi'(r) = -\frac{2\pi\rho_M(r)}{\psi(r)} - \frac{Q_{\rm enc}(r)^2}{4 r^4 \psi(r)^3}$$
with RK4 shooting matched $C^1$-smoothly to the exact exterior isotropic Reissner–Nordström metric ($\psi_{\rm ext}(r) = \sqrt{(1 + M_{\rm ADM}/2r)^2 - Q^2/4r^2}$) and Majumdar–Papapetrou lapse $\alpha = \psi^{-2}$. Evolved with fully coupled dynamic `Z4c` + `Maxwell` (`couple = true`, `evolve = true`) + charged `Particles` (`emv_pusher = gl4`, `emv_deposit = esirkepov`, `emv_stage_deposit = true`).

#### 4A. Coupled $T^{\rm kin}_{\mu\nu} + T^{\rm EM}_{\mu\nu}$ ADM Constraint Convergence ($q/m = 0.85, M_0 = 0.30, |Q|/M_{\rm ADM} = 0.8712$)

| Resolution ($[-8,8]^3$) | `rms_H` (with $T^{\rm EM}_{\mu\nu}$) | `rms_H_without_EM` (omitting $T^{\rm EM}_{\mu\nu}$) | `rms_M` (Momentum Constraint) | CPU Wall (`s`) | GPU B200 Wall (`s`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| $N = 24^3$ | `8.4244e-04` | `1.4403e-03` | `7.5489e-04` | `2.42` | `1.03` |
| $N = 32^3$ | `4.4260e-04` | `1.2803e-03` | `2.6005e-04` | `4.17` | `1.03` |
| $N = 48^3$ | **`1.2750e-04`** ($9.84\times < \text{no-EM}$) | `1.2543e-03` (stalls without $T^{\rm EM}_{\mu\nu}$!) | **`4.8007e-05`** | `8.91` | `1.08` |

- Coupled Hamiltonian constraint convergence order: **$p_{32\to 48} = 3.069$** ($p_{24\to 48} = 2.724$), with `rms_H` on $48^3$ **$9.84\times$ smaller** than `rms_H_without_EM`, proving active, self-consistent $T^{\rm kin}_{\mu\nu} + T^{\rm EM}_{\mu\nu}$ source coupling in `Z4c`. Momentum constraint `rms_M` converges with **$p_{32\to 48} = 4.16$** ($p_{24\to 48} = 3.97$). Identical to 12+ digits between CPU OpenMP and CUDA GPU.

#### 4B. Dynamical Collapse vs. Extremal $|Q|/M_{\rm ADM} = 1$ Majumdar–Papapetrou Balance vs. Over-Charged Dispersal ($M_0 = 0.40, t = 4.0$)

| Dynamical Regime | $q/m$ | $|Q|/M_{\rm ADM}$ | $\Delta R_{\rm rms} = R_{\rm rms}(4) - R_{\rm rms}(0)$ | $\alpha_{\min}(0) \to \alpha_{\min}(4)$ | `rms_H` ($32^3$) | GPU Wall (`s`) | Physical Outcome |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Sub-Extremal Collapse** | `0.25` | `0.27914` | **`-0.27603`** | `0.72745 -> 0.69118` | `1.6232e-03` | `1.28` | Gravitational collapse ($\Delta R_{\rm rms} < 0$, lapse deepens) |
| **Extremal MP Critical Balance** | `1.00` (`wb=true`) | **`1.00000`** | **`-0.004346`** ($63.5\times$ smaller!) | `0.71890 -> 0.72803` | `6.0550e-04` | `1.34` | Static Majumdar–Papapetrou equilibrium ($|Q| = M_{\rm ADM}$) |
| **Over-Charged Dispersal** | `1.40` | `1.26759` | **`+0.23024`** | `0.71055 -> 0.74164` | `1.1106e-03` | `1.31` | Electrostatic repulsion exceeds gravity ($\Delta R_{\rm rms} > 0$) |

---

### Suite 5: Neutral NRPIC / Z4c Zero-Regression Suite (`charge = 0`)

Decks: `problems/tests/tracer_mesh_circular.athinput` (static Kerr–Schild circular orbit at $r = 8M$) and `athenak/inputs/nrpic/emv_05_neutral_regression.athinput` (dynamic $3+1$ Z4c puncture + self-gravitating massive neutral particle pair).
Tested in two ways:
1. **Internal Neutral vs. `q = 0` EMV Parity**: Comparing default neutral NRPIC (`emv = false`, `<maxwell>` omitted) against EMV-enabled NRPIC (`emv = true`, `q_over_m = 0.0`) on both CPU OpenMP (`Job 2415827`) and CUDA GPU (`Job 2416026`).
2. **Pre-EMV Binary Parity (`build_omp/src/athena`)**: Direct comparison of `build_emv_cpu/src/athena` and `build_emv_gpu_b200/src/athena` against the untouched pre-EMV `build_omp/src/athena` binary on Intel Xeon Platinum 8592+ (`Job 2416026`).

| Regression Deck | `max_traj_diff` (`emv=false` vs `emv=true, q=0`) [CPU / GPU] | `max_traj_diff` vs. Pre-EMV `build_omp` [CPU Xeon / GPU B200] | Pre-EMV Byte-Exact `.traj.bin` (CPU Xeon) | Status |
| :--- | :--- | :--- | :--- | :--- |
| `tracer_mesh_circular` ($t=20M$) | `1.389e-14` / `9.518e-15` | **`0.000e+00`** / `5.214e-15` | **`True` (`0.000e+00` `.hst` & `.traj` diff)** | **PASS** |
| `z4c_nrpic_massive` (10 RK4 Z4c cycles) | `5.551e-16` / `6.661e-16` | **`1.110e-16`** / `3.488e-16` | $0.5\,\text{ULP}$ (`-march=x86-64-v3` vs `-march=native`) | **PASS** |

---

## 4. Integration & Numerical Defects Caught and Fixed During Verification

1. **Null-Pointer Guard in `Z4c::ADMConstraints` (`athenak/src/z4c/z4c_adm.cpp`)**: Guarded `pmbp->pscalar != nullptr` before accessing `pscalar` inside `Z4c::ADMConstraints` when `Maxwell` and `Particles` are active without `ScalarField`.
2. **Maxwell Courant Timestep Clamp in `Driver` (`athenak/src/driver/driver.cpp`)**: Clamped `pmesh->dt` by `cfl_no * pmaxwell->dtnew` during dynamic evolution so standalone static-metric Maxwell runs (`pz4c == nullptr`) obey `pmaxwell->NewTimeStep` (`dt_lightspeed`).
3. **CUDA 12.8 Device-Lambda Local-Type Linkage in `nrpic_emv.cpp` (`athenak/src/particles/nrpic_emv.cpp`)**: Hoisted function-local `struct EmvIdx6` to `namespace particles` scope so `nvcc` device-lambda instantiation succeeds cleanly under CUDA 12.8 (`AMPERE80` and `BLACKWELL100`).
4. **`<maxwell>` Input-Block Whitelist (`athenak/src/parameter_input.cpp`)**: Registered `"maxwell"` in `ParameterInput::CheckBlockNames()` so input decks with `<maxwell>` pass startup validation without warnings.
5. **Derived-Variable Slice Indexing (`athenak/src/outputs/derived_variables.cpp`)**: Incremented `i_dv` consistently across `SetDerivedVariables` when `maxwell` derived diagnostics are output alongside other physics modules.
6. **Stage-1 Metric Refresh in `Particles::NrpicEmvStageDeposit` (`athenak/src/particles/nrpic_emv.cpp:1242–1250`)**: `Particles::NrpicSaveMetric` swaps `met0 <-> met1` at the start of each cycle (leaving `met1` all zeros at `cycle = 0` and stale $t^{n-1}$ for `cycle >= 1`), and `Z4c::ConvertZ4cToADM` only updates `padm->adm` on the final RK stage when `pdyngr == nullptr`. Moving `if (pmy_pack->pz4c != nullptr) pmy_pack->pz4c->Z4cToADM(pmy_pack); NrpicFillMetric(met1);` above `if (cs <= 0.0)` eliminated the cycle-0 stage-1 `-NaN` in `NrpicEmvDepositInstantaneous` and made dynamic $3+1$ Z4c + Maxwell + charged Vlasov stage deposition exact across all RK4 stages.

---

## 5. Reproducing the Full Verification Suite on Slurm

```bash
# Full 5-suite CUDA GPU + Xeon CPU regression run on an idle B200 node (~25s runtime once built):
bash /home/schmidt/ssci-haiyangw/.gemini/config/skills/hpc-login-node-guardrail/scripts/run_on_slurm.sh \
  --mode gpu --partition b200 --cpus 16 --mem 64G --name emv_verify_gpu --time 00:15:00 -- \
  /home/schmidt/ssci-haiyangw/venvs/viz/bin/python3 -u \
  /home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/f6282844-13d0-4ddd-8b6e-432cec1518d1/scratch/run_emv_verification.py \
  --backend gpu \
  --exe /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emv_gpu_b200/src/athena \
  --ref-exe /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_omp/src/athena \
  --out-dir /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emv_verify_gpu \
  --json-out /home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/f6282844-13d0-4ddd-8b6e-432cec1518d1/scratch/emv_gpu_results.json
```
