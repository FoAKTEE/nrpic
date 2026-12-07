# EMRI Disk 2D — Circular (`agndisk_sks_lr200`) & Eccentric $e = 0.1$ (`agndisk_sks_ecc01_lr200`) Campaign Tracker

Solver formulation, verification, and eccentric geodesic formalism are documented in:
- [EMRI_DISK2D_SKS_VISCOSITY.md](EMRI_DISK2D_SKS_VISCOSITY.md) — 4D-covariant trace-free SKS-2017 shear viscosity & hardening fix
- [EMRI_DISK2D_SINK_DIAGNOSTICS.md](EMRI_DISK2D_SINK_DIAGNOSTICS.md) — Covariant isentropic sink, Killing fluxes, and Newtonian/GR torque decomposition
- [EMRI_DISK2D_ECCENTRIC_GEODESIC.md](EMRI_DISK2D_ECCENTRIC_GEODESIC.md) — Equatorial Kerr eccentric geodesic formalism, power diagnostics, CLI audit, and `E1`–`E4` verification

## Slurm Allocation & Continuation Scripts (`gb211`, 8 × NVIDIA B200)

- **Segment 1**: Slurm job `2579827` (`emri_sks_lr`, 8 GPUs on `gb211`, ends `2026-12-07 09:55:56 EST`).
- **Segment 2 (Restart-Proof Combined Handoff)**: Slurm job `2620401` (`emri_comb8`, `--dependency=afterany:2579827`, `24:00:00`), executing [agndisk_sks_combined_8gpu.sbatch](../emri_disk2d/agndisk_sks_combined_8gpu.sbatch) with exact binary `.rst` log/snapshot trimming via [trim_to_latest_rst.py](../emri_disk2d/trim_to_latest_rst.py):
  - GPUs `0–3`: `E01..E04` (`athena.ecc01`)
  - GPU `4`: `S05` (`athena`, `mhd/visc_stress_cap=0.01`)
  - GPUs `5–7`: `S06..S08` (`athena`)
- **Audit & Dashboard Scripts**: [audit_agndisk_sks.py](../emri_disk2d/audit_agndisk_sks.py), [plot_sink_study.py](../emri_disk2d/plot_sink_study.py), [plot_ecc01_study.py](../emri_disk2d/plot_ecc01_study.py).

---

## Checkpoint (`2026-12-07 04:45 EST`) — `8/8` GPUs Active & Spotless (`0/0/0/0` Errors)

### Part 1: Circular Campaign (`agndisk_sks_lr200`, $e = 0$, $M/16$, $64^2$ MB, $h/r = 0.07$, $\beta_{\rm cool} = 0.1$)

#### Table 1: Health, Progress & Thermal Cleanliness (`S01..S08`)

| GPU | Case | State | Orb / 200 | Rate (`orb/h`) | ETA (`h`) | `bin`/`rst`/`rp` | Live GPU | `c2p`/`pic`/`nan`/`flr` | `W_max` | `max\|T_ij\|` | `cold_disk` | `circ_err` |
|---:|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 0 | `S01_Q200_a010_r10_M16` | **DONE** | **200.00** | 21.66 | **0.00** | 101/21/501 | — | **0/0/0/0** | 2.230 | `1.11e+01` | 0 (0.000%) | `4.50e-12` |
| 1 | `S02_Q200_a003_r10_M16` | **DONE** | **200.00** | 22.29 | **0.00** | 101/21/501 | — | **0/0/0/0** | 2.244 | `1.41e+02` | 0 (0.000%) | `6.44e-12` |
| 2 | `S03_Q1000_a010_r10_M16` | **DONE** | **200.00** | 22.11 | **0.00** | 101/21/501 | — | **0/0/0/0** | 2.190 | `6.15e+00` | 0 (0.000%) | `1.52e-14` |
| 3 | `S04_Q1000_a003_r10_M16` | **DONE** | **200.00** | 22.69 | **0.00** | 101/21/501 | — | **0/0/0/0** | 2.217 | `6.63e+00` | 0 (0.000%) | `5.62e-15` |
| 4 | `S05_Q200_a010_r20_M16` | **RUN (`cap=0.01`)** | **66.42** | ~6.9 | ~19.4 | 33/7/168 | `93% / 8616` | **0/0/0/0** | 2.153 | `6.10e+00` | 0 (0.000%) | `1.23e-12` |
| 5 | `S06_Q200_a003_r20_M16` | **RUN** | **134.92** | 7.17 | 9.07 | 68/14/338 | `93% / 8616` | **0/0/0/0** | 2.177 | `6.02e+00` | 0 (0.000%) | `4.29e-12` |
| 6 | `S07_Q1000_a010_r20_M16` | **RUN** | **139.35** | 7.41 | 8.19 | 70/14/349 | `93% / 8616` | **0/0/0/0** | 2.137 | `5.69e+00` | 0 (0.000%) | `1.39e-14` |
| 7 | `S08_Q1000_a003_r20_M16` | **RUN** | **143.20** | 7.61 | 7.46 | 72/15/359 | `93% / 8616` | **0/0/0/0** | 2.165 | `5.87e+00` | 0 (0.000%) | `7.54e-15` |

#### Table 2: Circular Second-Half Medians — Accretion, Torques, Migration & Killing Balance

| Case | $\dot{M}_1/\dot{M}_0$ | $\dot{M}_2/\dot{M}_0$ | $f_2$ | $\dot{M}_{2,\rm grav}/\dot{M}_2$ | $T_{\rm grav,cut}/\Gamma_0$ `[p10, p90]` | $T_{\rm newt,cut}/\Gamma_0$ | $\delta T_{\rm acc,exc,GR}/\Gamma_0$ | $\dot{r}_{\rm GR}/\dot{r}_0$ (`Newt`) | $\dot{J}_{\rm net}[0.4\text{–}1.3\,r_{\rm orb}]$ | $-\dot{J}_{\rm cool}(3r_{\rm orb})$ | $\Delta\dot{M}/\dot{M}_0$ vs $\dot{M}_2/\dot{M}_0$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `S01_Q200_a010_r10_M16` (**DONE**) | 1.59 | 1.20 | 0.430 | 1.0019 | `+0.009` `[-0.009, +0.031]` | `-0.004` | `+0.0112` | `+0.028` (`+0.003`) | `+1.717 ± 0.095` | `-0.249` | `1.12` vs `1.20` |
| `S02_Q200_a003_r10_M16` (**DONE**) | 1.43 | 2.49 | 0.639 | 1.0020 | `-0.068` `[-0.090, -0.044]` | `-0.070` | `+0.0092` | `-0.088` (`-0.065`) | `+1.456 ± 0.167` | `-0.666` | `2.49` vs `2.49` |
| `S03_Q1000_a010_r10_M16` (**DONE**) | 2.45 | 0.38 | 0.133 | 1.0008 | `+0.284` `[+0.261, +0.309]` | `+0.191` | `+0.0185` | `+0.444` (`+0.211`) | `+2.617 ± 0.055` | `-0.261` | `0.23` vs `0.38` |
| `S04_Q1000_a003_r10_M16` (**DONE**) | 3.77 | 0.74 | 0.164 | 1.0009 | `+0.540` `[+0.480, +0.607]` | `+0.413` | `-0.0007` | `+0.792` (`+0.418`) | `+4.024 ± 0.101` | `-0.666` | `0.24` vs `0.74` |
| `S05_Q200_a010_r20_M16` (`66.4 orb`) | 1.60 | 1.66 | 0.507 | 1.0007 | `+0.064` `[+0.019, +0.110]` | `+0.054` | `+0.0030` | `+0.074` (`+0.057`) | `+1.164 ± 0.103` | `-0.170` | `1.28` vs `1.66` |
| `S06_Q200_a003_r20_M16` (`134.9 orb`) | 1.32 | 2.41 | 0.645 | 1.0008 | `-0.051` `[-0.077, -0.025]` | `-0.051` | `+0.0045` | `-0.053` (`-0.048`) | `+0.994 ± 0.171` | `-0.294` | `2.20` vs `2.41` |
| `S07_Q1000_a010_r20_M16` (`139.4 orb`) | 1.66 | 0.76 | 0.314 | 1.0004 | `+0.375` `[+0.341, +0.409]` | `+0.318` | `+0.0132` | `+0.433` (`+0.331`) | `+1.227 ± 0.062` | `-0.177` | `0.53` vs `0.76` |
| `S08_Q1000_a003_r20_M16` (`143.2 orb`) | 2.57 | 1.28 | 0.332 | 1.0004 | `+0.496` `[+0.463, +0.536]` | `+0.435` | `-0.0085` | `+0.546` (`+0.429`) | `+1.859 ± 0.186` | `-0.410` | `0.27` vs `1.28` |

![Circular Accretion Rates and Torques](../figures/live_sink_study/sink_study_torques.png)

![Circular Radial Killing Angular Momentum Flux Balance](../figures/live_sink_study/sink_study_radprof.png)

![Circular 2D Global Spiral Density Waves and Circumsecondary Zoom](../figures/live_sink_study/sink_study_waves_2d.png)

---

### Part 2: Eccentric $e = 0.1$ Geodesic Wave (`agndisk_sks_ecc01_lr200`, $p = 10\,M$, $r_p = 9.09\,M$, $r_a = 11.11\,M$)

- **Gap-opening eccentricity pumping (`E02`, $Q=200, \alpha=0.03$)**: Inward migration ($\langle\dot{a}\rangle/\dot{r}_0 = -0.070$) paired with steady **eccentricity growth** ($a\langle\dot{e}\rangle/\dot{r}_0 = +0.070$ GR / $+0.065$ Newt; Killing-gas $+0.052$).
- **Type-I eccentricity damping (`E03`/`E04`, $Q=1000$)**: Outward migration ($\langle\dot{a}\rangle/\dot{r}_0 = +0.630, +0.896$) paired with steady **eccentricity damping** ($a\langle\dot{e}\rangle/\dot{r}_0 = -0.186, -0.453$; GR damps `~17–27%` faster than Newtonian).
- **Crossover (`E01`, $Q=200, \alpha=0.10$)**: Neutral $a\langle\dot{e}\rangle/\dot{r}_0 \approx 0.000$.
- **Apocenter accretion peak**: Phase-folded $\dot{M}_2(\chi)$ peaks near apocenter ($\chi \approx \pi$) across all four runs.

#### Table 3: Eccentric $e = 0.1$ Health, Killing Torque/Power & Relativistic Secular Evolution (`E01..E04`)

| GPU | Case | $T_\phi$ ($T_r$) | `bin`/`rst`/`rp` | `c2p`/`pic`/`nan`/`flr` | `W_max` | $\dot{M}_2/\dot{M}_0$ ($f_2$) | $T_{\rm grav,cut}/\Gamma_0$ (`Newt`) | $P_{\rm grav,cut}/(\Omega_\phi\Gamma_0)$ | $\langle\dot{a}\rangle/\dot{r}_0$ (`Newt`) | $a\langle\dot{e}\rangle/\dot{r}_0$ (`Newt`) | $a\langle\dot{e}\rangle_{\rm gas}/\dot{r}_0$ |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | `E01_Q200_a010_p10_e01_M16` | **70.2** (44.4) | 36/8/177 | **0/0/0/0** | 2.244 | 1.58 (0.424) | `+0.042` (`+0.028`) | `+0.044` | `+0.078` (`+0.052`) | **`+0.000`** (`+0.000`) | `-0.007` |
| 1 | `E02_Q200_a003_p10_e01_M16` | **70.9** (44.8) | 36/8/179 | **0/0/0/0** | 2.257 | 3.45 (0.632) | `-0.065` (`-0.067`) | `-0.056` | `-0.070` (`-0.078`) | **`+0.070`** (`+0.065`) | `+0.052` |
| 2 | `E03_Q1000_a010_p10_e01_M16` | **70.7** (44.7) | 36/8/178 | **0/0/0/0** | 2.193 | 0.57 (0.151) | `+0.409` (`+0.283`) | `+0.393` | `+0.630` (`+0.446`) | **`-0.186`** (`-0.146`) | `-0.214` |
| 3 | `E04_Q1000_a003_p10_e01_M16` | **81.3** (51.4) | 41/9/205 | **0/0/0/0** | 2.208 | 1.07 (0.176) | `+0.629` (`+0.485`) | `+0.583` | `+0.896` (`+0.693`) | **`-0.453`** (`-0.386`) | `-0.480` |

![Eccentric Accretion, Killing Torque/Power, and Secular Migration/Eccentricity Evolution](../figures/live_ecc01_study/ecc01_torques_migration.png)

![Eccentric Radial-Phase-Folded Modulation and Radial Mass-Flux Profiles](../figures/live_ecc01_study/ecc01_phase_radprof.png)

![Eccentric 2D Global Spiral Density Waves and Circumsecondary Zoom](../figures/live_ecc01_study/ecc01_waves_2d.png)
