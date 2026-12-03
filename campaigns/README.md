# Variational NRPIC 8x NVIDIA B200 Production Campaigns

Owner: `@gpu-runs`

## 1. Build & Run Directories

- **8x B200 CUDA + CUDA-aware OpenMPI Binary (`sm_100`)**:
  `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena`
- **CPU + OpenMPI Binary (`x86-64-v3`)**:
  `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_cpu/src/athena`
- **Incremental Slurm Build Helper**:
  [build_var_nrpic.sh](../scripts/build_var_nrpic.sh) (always executed via `srun -p highmem --cpus-per-task=16 --mem=64G`)
- **8-GPU NVLink CUDA-Aware MPI Launcher**:
  [mpirun_b200.sh](../scripts/mpirun_b200.sh) (`openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx`, `pml=ob1`, `btl=self,vader,smcuda`, `--kokkos-map-device-id-by=mpi_rank`)
- **Production Run Root**:
  `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/`
- **Pre-generated Deterministic $10^5\text{--}2\times 10^6$ Particle Initial Conditions**:
  `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/ic_cache/` ([gen_wu_most_and_sidm_ics.py](../scripts/gen_wu_most_and_sidm_ics.py))

## 2. Production Campaign Suites & Harvested Datasets (`campaigns/data/`)

| Suite | Orchestrator Script | Harvested JSON / CSV Outputs | Slurm Jobs (`gb211`) | Scientific Scope |
| :--- | :--- | :--- | :--- | :--- |
| **Suite 1** | [campaign_suite1_scaling.py](../scripts/campaign_suite1_scaling.py) | `data/suite1_gpu_scaling.{json,csv}`, `data/suite1_mpi_parity.json` (`38/38` runs) | `2460408` | Strong scaling ($N_p = 10^6$, $1\text{--}8$ GPUs), weak scaling ($2.5\times 10^5$/GPU to $2\times 10^6$), particle scaling ($10^5\text{--}2\times 10^6$ across `wu_most_std`, `var_nrpic`, `var_sidm`, `var_emv_dec`), and 1-GPU vs 8-GPU MPI parity |
| **Suite 2** | [campaign_suite2_wu_most.py](../scripts/campaign_suite2_wu_most.py) | `data/suite2_wu_most_repro.{json,csv}`, `data/suite2_var_ablation.{json,csv}` (`40/40` runs, `17` pairs) | `2471250`, `2483389`, `2483835` | Wu & Most (`arXiv:2611.12831`) benchmarks (`WM-1` Kerr, `WM-2` OS $N_p=998{,}592$ & $10^6$, `WM-3` Prolate $e=0.9$, `WM-4a/b/d` ST clusters/migration/MC scaling, `WM-5` Jeans binary collapse) + paired variational vs standard ablations |
| **Suite 3** | [campaign_suite3_sidm_3d.py](../scripts/campaign_suite3_sidm_3d.py) | `data/suite3_sidm_3d.{json,csv}` (`20/20` runs) | `2460457` | 3D randomized-IC relativistic SIDM collapse ($y_c = 0.780$ + 4 3D conformal clumps + triaxial/rotational shear) across $\sigma_{\mathrm{sc}}/m \in \{0, 10, 40, 100, 300, 1500\}\,M$, calibrating binary MC vs AP Max-Entropy Jüttner AW ($H$-theorem, $10^{-15}$ 4-momentum conservation, triaxial sphericalization) |
| **Suite 4** | [campaign_suite4_dec_gpg_extremal.py](../scripts/campaign_suite4_dec_gpg_extremal.py) | `data/suite4_dec_gpg_extremal.{json,csv}` (`34/34` runs) | `2461327`, `2471190` | Staggered DEC + stage-ray Esirkepov vs collocated CIC local $\nabla_h\cdot\mathcal{E} - 4\pi\rho_{\mathcal{Q}}$ & $\nabla_h\cdot\mathcal{B}$, GPG vs $1+\log$ slicing, extremal ladder pushing $|Q|/M \to 0.999+$, Kehle–Unger dynamical barrier scan, and 3D Kerr–Newman / prolate collapse |
| **Suite 5** | [campaign_suite5_emri.py](../scripts/campaign_suite5_emri.py) | `data/suite5_emri_variational.{json,csv}` (`8/8` runs) | `2461399` | 3D covariant variational EMRI ($q = 10^{-3}, R_0 = 6.25M$) comparing B-spline ITD + Picard-GLRK + $C^4$ puncture subtraction + regular-field KO against spherical-Gaussian variational GR-PIC, non-variational lagged NRPIC, and matched $q=0$ vacuum twins |

## 3. Telemetry Definitions Note (`suite1_gpu_scaling.{json,csv}`)

- In `weak_scaling` rows (`64 -> 512` AMR MeshBlocks, $N_p = 2.5\times 10^5 \to 2\times 10^6$), `scaled_speedup` (`0.9387` at 8 GPUs for `var_nrpic`: `2.11e6 / 2.25e6` aggregate particle-steps/s) measures aggregate node throughput retention relative to 1 GPU when the centrally concentrated Shapiro–Teukolsky cluster occupies a fixed inner subset of MeshBlocks while outer AMR volume expands $8\times$; per-GPU step-time weak efficiency is recorded separately in `weak_efficiency` (`T_1 / T_G = 0.1173` at $G=8$), alongside fixed-problem strong scaling (`speedup = 4.14x` for `var_nrpic` and `4.41x` for `wu_most_std` from $1\to 8$ GPUs at $N_p = 10^6$).

