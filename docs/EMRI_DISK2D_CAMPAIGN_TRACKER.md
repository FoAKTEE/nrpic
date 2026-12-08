# EMRI Disk 2D — Circular (`agndisk_sks_lr200`) & Eccentric $e = 0.1$ (`agndisk_sks_ecc01_lr200`) Campaign Tracker

Solver formulation, verification, and eccentric geodesic formalism are documented in:
- [EMRI_DISK2D_SKS_VISCOSITY.md](EMRI_DISK2D_SKS_VISCOSITY.md) — 4D-covariant trace-free SKS-2017 shear viscosity & hardening fix
- [EMRI_DISK2D_SINK_DIAGNOSTICS.md](EMRI_DISK2D_SINK_DIAGNOSTICS.md) — Covariant isentropic sink, Killing fluxes, and Newtonian/GR torque decomposition
- [EMRI_DISK2D_ECCENTRIC_GEODESIC.md](EMRI_DISK2D_ECCENTRIC_GEODESIC.md) — Equatorial Kerr eccentric geodesic formalism, power diagnostics, CLI audit, and `E1`–`E4` verification

## Slurm Allocation & Continuation Scripts (`gb211`, 8 × NVIDIA B200)

- **Active Job**: Slurm job `2620401` (`emri_comb8`, `10h 49m` elapsed, `13h 11m` remaining on `gb211`), executing [agndisk_sks_combined_8gpu.sbatch](../emri_disk2d/agndisk_sks_combined_8gpu.sbatch) with exact binary `.rst` trimming via [trim_to_latest_rst.py](../emri_disk2d/trim_to_latest_rst.py).
- **Status (`2026-12-07 20:16 EST`)**: **`11/12` runs DONE at `200.00` orbits with `0/0/0/0` errors** (`4/4` eccentric `E01..E04` + `7/8` circular `S01..S04, S06..S08`). GPUs `0–3` and `5–7` are free; GPU `4` is running `S05` (`157.08` orbits — confirmed full-domain grid-scale viscous noise post `orb ~ 146`, `W_max = 20.015`, `J_cool = -7.480`; clean steady window through `~145` orbits).
- **Audit & Dashboard Scripts**: [audit_agndisk_sks.py](../emri_disk2d/audit_agndisk_sks.py), [plot_sink_study.py](../emri_disk2d/plot_sink_study.py), [plot_ecc01_study.py](../emri_disk2d/plot_ecc01_study.py).

---

## Milestone (`2026-12-07 20:16 EST`) — `4/4` Eccentric & `7/8` Circular DONE (`200.00` Orbits)

### Part 1: Circular Campaign (`agndisk_sks_lr200`, $e = 0$, $M/16$, $64^2$ MB, $h/r = 0.07$, $\beta_{\rm cool} = 0.1$)

#### Table 1: Health, Progress & Thermal Cleanliness (`S01..S08`)

| GPU | Case | State | Orb / 200 | `bin`/`rst`/`rp` | Live GPU | `c2p`/`pic`/`nan`/`flr` | `W_max` | `max\|T_ij\|` | `cold_disk` | `hot_disk` | `circ_err` |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | `S01_Q200_a010_r10_M16` | **DONE** | **200.00** | 101/21/501 | `0% / free` | **0/0/0/0** | 2.230 | `1.11e+01` | 0 (0.000%) | 0.000% | `4.50e-12` |
| 1 | `S02_Q200_a003_r10_M16` | **DONE** | **200.00** | 101/21/501 | `0% / free` | **0/0/0/0** | 2.244 | `1.41e+02` | 0 (0.000%) | 0.025% | `6.44e-12` |
| 2 | `S03_Q1000_a010_r10_M16` | **DONE** | **200.00** | 101/21/501 | `0% / free` | **0/0/0/0** | 2.190 | `6.15e+00` | 0 (0.000%) | 0.000% | `1.52e-14` |
| 3 | `S04_Q1000_a003_r10_M16` | **DONE** | **200.00** | 101/21/501 | `0% / free` | **0/0/0/0** | 2.217 | `6.63e+00` | 0 (0.000%) | 0.000% | `5.62e-15` |
| 4 | `S05_Q200_a010_r20_M16` | **RUN (grid noise)** | 157.08 | 79/17/395 | `97% / 8618` | `0/0/0/974` | 20.015 | `1.66e+02` | 60785 (11.041%) | 45.515% | `1.35e-12` |
| 5 | `S06_Q200_a003_r20_M16` | **DONE** | **199.98** | 103/23/501 | `0% / free` | **0/0/0/0** | 2.177 | `5.96e+00` | 0 (0.000%) | 0.000% | `4.81e-12` |
| 6 | `S07_Q1000_a010_r20_M16` | **DONE** | **199.98** | 103/22/501 | `0% / free` | **0/0/0/0** | 2.137 | `5.65e+00` | 0 (0.000%) | 0.000% | `1.33e-14` |
| 7 | `S08_Q1000_a003_r20_M16` | **DONE** | **199.98** | 103/22/501 | `0% / free` | **0/0/0/0** | 2.167 | `5.88e+00` | 0 (0.000%) | 0.000% | `6.83e-15` |

#### Table 2: Circular Final Second-Half Medians — Accretion, Torques, Migration & Killing Balance

| Case | $\dot{M}_1/\dot{M}_0$ | $\dot{M}_2/\dot{M}_0$ | $f_2$ | $\dot{M}_{2,\rm grav}/\dot{M}_2$ | $T_{\rm grav,cut}/\Gamma_0$ `[p10, p90]` | $T_{\rm newt,cut}/\Gamma_0$ | $\delta T_{\rm acc,exc,GR}/\Gamma_0$ | $\dot{r}_{\rm GR}/\dot{r}_0$ (`Newt`) | $\dot{J}_{\rm net}[0.4\text{–}1.3\,r_{\rm orb}]$ | $-\dot{J}_{\rm cool}(3r_{\rm orb})$ | $\Delta\dot{M}/\dot{M}_0$ vs $\dot{M}_2/\dot{M}_0$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `S01_Q200_a010_r10_M16` (**DONE**) | 1.59 | 1.20 | 0.430 | 1.0019 | `+0.009` `[-0.009, +0.031]` | `-0.004` | `+0.0112` | `+0.028` (`+0.003`) | `+1.717 ± 0.095` | `-0.249` | `1.12` vs `1.20` |
| `S02_Q200_a003_r10_M16` (**DONE**) | 1.43 | 2.49 | 0.639 | 1.0020 | `-0.068` `[-0.090, -0.044]` | `-0.070` | `+0.0092` | `-0.088` (`-0.065`) | `+1.456 ± 0.167` | `-0.666` | `2.49` vs `2.49` |
| `S03_Q1000_a010_r10_M16` (**DONE**) | 2.45 | 0.38 | 0.133 | 1.0008 | `+0.284` `[+0.261, +0.309]` | `+0.191` | `+0.0185` | `+0.444` (`+0.211`) | `+2.617 ± 0.055` | `-0.261` | `0.23` vs `0.38` |
| `S04_Q1000_a003_r10_M16` (**DONE**) | 3.77 | 0.74 | 0.164 | 1.0009 | `+0.540` `[+0.480, +0.607]` | `+0.413` | `-0.0007` | `+0.792` (`+0.418`) | `+4.024 ± 0.101` | `-0.666` | `0.24` vs `0.74` |
| `S05_Q200_a010_r20_M16` (`157.1 orb`*) | 1.27 | 1.31 | 0.512 | 1.0007 | `+0.054` `[+0.013, +0.122]` | `+0.046` | `+0.0033` | `+0.065` (`+0.049`) | `+1.077 ± 0.367` | `-7.480` | `4.45` vs `1.31` |
| `S06_Q200_a003_r20_M16` (**DONE**) | 1.16 | 2.16 | 0.651 | 1.0008 | `-0.046` `[-0.070, -0.023]` | `-0.046` | `+0.0041` | `-0.048` (`-0.043`) | `+0.883 ± 0.148` | `-0.273` | `2.10` vs `2.16` |
| `S07_Q1000_a010_r20_M16` (**DONE**) | 1.54 | 0.71 | 0.315 | 1.0004 | `+0.353` `[+0.321, +0.386]` | `+0.301` | `+0.0124` | `+0.408` (`+0.312`) | `+1.140 ± 0.048` | `-0.166` | `0.57` vs `0.71` |
| `S08_Q1000_a003_r20_M16` (**DONE**) | 2.27 | 1.15 | 0.336 | 1.0004 | `+0.472` `[+0.436, +0.513]` | `+0.415` | `-0.0076` | `+0.520` (`+0.409`) | `+1.667 ± 0.113` | `-0.381` | `0.56` vs `1.15` |

![Circular Accretion Rates and Torques](../figures/live_sink_study/sink_study_torques.png)

![Circular Radial Killing Angular Momentum Flux Balance](../figures/live_sink_study/sink_study_radprof.png)

![Circular 2D Global Spiral Density Waves and Circumsecondary Zoom](../figures/live_sink_study/sink_study_waves_2d.png)

---

### Part 2: Eccentric $e = 0.1$ Geodesic Wave (`agndisk_sks_ecc01_lr200`, $p = 10\,M$ — **`4/4 DONE`**)

- **Gap-opening eccentricity pumping (`E02`, $Q=200, \alpha=0.03$)**: Steady inward migration ($\langle\dot{a}\rangle/\dot{r}_0 = -0.056$) paired with confirmed **eccentricity growth** ($a\langle\dot{e}\rangle/\dot{r}_0 = +0.054$ GR / $+0.051$ Newt; Killing-gas $+0.042$).
- **Type-I eccentricity damping (`E03`/`E04`, $Q=1000$)**: Steady outward migration ($\langle\dot{a}\rangle/\dot{r}_0 = +0.481, +0.677$) paired with strong **eccentricity damping** ($a\langle\dot{e}\rangle/\dot{r}_0 = -0.141, -0.340$; GR damps `+27%` / `+17%` faster than Newtonian).
- **Crossover (`E01`, $Q=200, \alpha=0.10$)**: Neutral $a\langle\dot{e}\rangle/\dot{r}_0 = -0.0004$ (GR) / $-0.0006$ (Newt).

#### Table 3: Eccentric $e = 0.1$ Final `200.00 T_phi` Results (`E01..E04` — All **DONE**)

| GPU | Case | State | $T_\phi$ ($T_r$) | `bin`/`rst`/`rp` | `c2p`/`pic`/`nan`/`flr` | `W_max` | $\dot{M}_2/\dot{M}_0$ ($f_2$) | $T_{\rm grav,cut}/\Gamma_0$ (`Newt`) | $P_{\rm grav,cut}/(\Omega_\phi\Gamma_0)$ | $\langle\dot{a}\rangle/\dot{r}_0$ (`Newt`) | $a\langle\dot{e}\rangle/\dot{r}_0$ (`Newt`) | $a\langle\dot{e}\rangle_{\rm gas}/\dot{r}_0$ |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | `E01_Q200_a010_p10_e01_M16` | **DONE** | **200.0** (126.4) | 102/22/502 | **0/0/0/0** | 2.247 | 1.21 (0.425) | `+0.032` (`+0.020`) | `+0.033` | `+0.059` (`+0.038`) | **`-0.0004`** (`-0.0006`) | `-0.005` |
| 1 | `E02_Q200_a003_p10_e01_M16` | **DONE** | **200.0** (126.4) | 102/22/502 | **0/0/0/0** | 2.257 | 2.57 (0.634) | `-0.051` (`-0.053`) | `-0.044` | `-0.056` (`-0.062`) | **`+0.054`** (`+0.051`) | `+0.042` |
| 2 | `E03_Q1000_a010_p10_e01_M16` | **DONE** | **200.0** (126.4) | 102/22/502 | **0/0/0/0** | 2.193 | 0.43 (0.152) | `+0.312` (`+0.214`) | `+0.300` | `+0.481` (`+0.337`) | **`-0.141`** (`-0.111`) | `-0.161` |
| 3 | `E04_Q1000_a003_p10_e01_M16` | **DONE** | **200.0** (126.4) | 102/23/502 | **0/0/0/0** | 2.211 | 0.80 (0.178) | `+0.475` (`+0.366`) | `+0.441` | `+0.677` (`+0.522`) | **`-0.340`** (`-0.290`) | `-0.362` |

![Eccentric Accretion, Killing Torque/Power, and Secular Migration/Eccentricity Evolution](../figures/live_ecc01_study/ecc01_torques_migration.png)

![Eccentric Radial-Phase-Folded Modulation and Radial Mass-Flux Profiles](../figures/live_ecc01_study/ecc01_phase_radprof.png)

![Eccentric 2D Global Spiral Density Waves and Circumsecondary Zoom](../figures/live_ecc01_study/ecc01_waves_2d.png)
