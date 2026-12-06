# Independent audit: 2D GR EMRI–disk inspiral (paper, code, SKS‑2017)

**Verdict:** the viscosity core (stress tensor, trace‑free projection, auxiliary‑tensor law, 3+1 fluxes and sources, wave speeds, IMEX, sink algebra) is correct and matches SKS‑2017. I found two must‑fix items: a sign error in the paper's radial angular‑momentum balance, and a disk‑profile/viscosity mismatch in the only campaign that uses the new viscosity. Thirteen should‑fix items follow.

**Scope:** this was a static read of all listed `.tex`/`.md`/`.bib` and C++ files plus `gen_emri_disk2d.py`. Nothing was compiled or run, and no run output was inspected. Web search was denied, so bibliography checks rest on my recall. `emri_disk2d/verify_sks_visc_cpu.py` was not audited. Paths are relative to the repo root; `paper/` means `emri_disk2d_paper/paper/sections/`, and `pgen` means `athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp`.

---

## CRITICAL

### C1. Sign error in the radial Killing balance
- **Where:** `paper/sink_torques_fluxes.tex:128–133`.
- **What:** all five terms carry plus signs. With the paper's own definitions, `J̇_adv` and `J̇_visc` are inward fluxes (lines 121–123) and the three cumulative terms are extractions from the gas (lines 135–139). Integrating the divergence law (113–118) over `r_H < r' < r` in steady state gives opposite signs for the two groups.
- **Code agrees with the corrected form:** `emri_disk2d/plot_sink_study.py:528–530` uses `j_grav = -prof[:,12]/j0`, `j_sink = -prof[:,14]/j0`. The pgen accumulates extractions with positive sign (`pgen:1763,1765,1768`, `1813–1816`).
- **Fix (paper):**
  ```latex
  \dot J_{\rm adv}(r)+\dot J_{\rm visc}(r)-\dot J^{\rm cum}_{\rm grav}(r)
  -\dot J^{\rm cum}_{\rm sink}(r)-\dot J^{\rm cum}_{\rm cool}(r)=\dot J_{\rm bh1}
  ```
- **Fix (script):** `j_net` at `plot_sink_study.py:530` omits cooling (radprof column 17), so it cannot close when `beta_cool > 0`. Add `j_cool = -prof[:,16]/j0` and include it.
- **Also:** define the undefined sources in line 117: `S_sink,φ = λ_s ρ h u_φ`, `S_cool,φ = ℒ_cool u_φ`.

### C2. The SKS‑viscosity campaign runs constant ν on a Σ ∝ r^(−1/2) disk
- **Where:** `emri_disk2d/gen_emri_disk2d.py:1626–1669` (`write_agndisk_sks_lr200`).
- **What:** it passes `visc_alpha=0.0`, constant `visc_nu0` (1613, 1633–1634), `const_mdot_feed=True` (1641), and no `sigma_slope`, so the default 0.5 applies (line 50; `pgen:2155`).
- **Why it matters:** thin‑disk steady state has `v_r = −(3/(Σ r^½)) ∂_r(νΣ r^½)`. For constant ν and Σ ∝ r^(−1/2) this is zero. The initial condition and collar instead impose `v_r = −1.5ν/r` (`pgen:577–584`, `1054–1058`), and the manifest records `mdot0_target = 3πν₀` (1615).
- **Consequences:**
  - The disk evolves secularly; `(2/3)r²/ν` is about 220 orbits at r = 10M for α = 0.1.
  - The collar feeds `3πν₀Σ_eq(r_damp)`, which matches neither the disk nor `mdot0_target`.
  - Steady‑state balance checks and Ṁ₀ normalisations are therefore off.
- **The generator's own rule says otherwise:** lines 731, 756, 760 state constant ν ⇒ `sigma_slope=0.0`, and lines 965, 1164, 1381 follow it. Lines 557–559 and 683–685 have the same mismatch in older campaigns.
- **Fix:** pass `sigma_slope=0.0` at line 1634. A more general fix in `pgen:583` is `vr_visc = -3.0*nu_eq*(0.5 + s_nu - ed.sigma_slope)/(r*ut)` with `s_nu = 0` for constant ν and ½ for α‑viscosity.
- **Paper statement affected:** `paper/spacetime_disk.tex:58` ("matched to the viscous accretion rate of the unperturbed disk") is false for this configuration.

---

## MAJOR

### M1. The primary is not centred, so ℒ_ξ h⁽¹⁾ ≠ 0
- **Where:** `paper/sink_torques_fluxes.tex:64`; `pgen:188–269`, `873–892`.
- **What:** the paper says the term vanishes "for a centered primary". `EvalOrbitDual` places BH1 at `−r₁(cos φ, sin φ)` with `r₁ = r_orb q/(1+q)`, boosted. `EvalGRGravForce2` uses h⁽²⁾ only.
- **Effect:** the missing term is the indirect (reflex) torque. It is the same order as the m = 1 part of the included h⁽²⁾ torque, since `M₁r₁ = M₂r₂`.
- **Fix:** add `−½α√γ T^{μν} ℒ_ξ h⁽¹⁾_{μν}` using the Dual4 derivatives from `EvalSoftSksPert`. Alternatively pin BH1 at the origin, or drop "exact" and bound the term.
- **Related:** `ℓ₂ = x₂U₂y − y₂U₂x` is taken about the centre of mass, the Kerr formula (line 104) uses M₁ about the primary, and Ω_orb uses M. These are O(q) inconsistencies.

### M2. The inspiral torque is ambiguous
- **Where:** `paper/sink_torques_fluxes.tex:59–61`, `107–109`; `pgen:891`.
- **What:** line 108 uses `T^GR_grav`, which is never defined. The candidates are the lever‑arm torque `T_grav,tot` and the Killing torque `∫dT^GR_grav,gas`.
- **Effect:** they differ by `−∫[(x−x₂)×f + ½α√γ·rot_sum]dA`, which is O(v₂²): about 10% at r_orb = 10M. The boosted h⁽²⁾ is not a central force.
- **Fix:** define `T^GR_grav ≡ ∫ dT^GR_grav,gas` (radprof column 13 at r_max), which is the conservation‑consistent reaction. Otherwise report both and their difference.

### M3. The "zero‑offset" torque is biased by the Γ_rel clamp
- **Where:** `pgen:813–814` (`gamma_rel = fmax(1.0, …)`); `paper/sink_torques_fluxes.tex:98`.
- **What:** U₂ is normalised in g⁽¹⁾(x₂), but fluid `u_μ` is lowered with the full local metric. For comoving gas `h⁽²⁾_{iμ}U₂^μ = −A·U₂ᵢ`, so `Γ_rel = √(1−A) < 1` legitimately, and the unclamped offset cancels.
- **Effect:** the clamp leaves a bias of about `−(A/2)Ṁ₂ℓ₂`. With `A ≈ 2M₂/ε₂` this is roughly 1.4% of `Ṁ₂ℓ₂` at Q = 200 and 0.3% at Q = 1000, in both `δT_acc` and `T_spin`.
- **Fix (preferred):** use the locally normalised reference `Û^μ = U₂^μ/√(−g_{μν}(x)U₂^μU₂^ν)`, `Û_i = g_{iμ}(x)Û^μ`, `Γ_rel = −Û^μu_μ`. This is ≥ 1 without a clamp and gives exactly zero for comoving gas at every x.
- **Fix (minimal):** remove the `fmax`.
- **Paper:** replace "vanish to machine precision" with what the code actually achieves.

### M4. U₂ means two different things
- **Where:** `paper/spacetime_disk.tex:19–23`; `pgen:381`; `emri_disk2d_paper/NOTATION.md`.
- **What:** h⁽²⁾ is correctly built in code from the flat covector `γ₂(−1, v₂)`, which is required for the rest‑frame Schwarzschild form. The paper writes it with `U_{2μ}`, which the sink section and NOTATION.md define as g⁽¹⁾‑normalised.
- **Fix:** introduce `Ū_{2μ} = γ₂(−1, v₂ⁱ)` with `η^{μν}Ū_{2μ}Ū_{2ν} = −1` and use it in lines 19–23.

### M5. Collar and initial data target zero viscous stress
- **Where:** `pgen:1059–1076` (`Teq_dd = −ζ(γ+u_eq u_eq)` at 1066); `pgen:2274–2300`.
- **What:** the target velocity includes the viscous drift but the target stress is zero. `J̇_visc` is driven toward zero inside the collar and jumps at `r_damp`. The initial condition has a 1/ζ start‑up transient.
- **Fix:** do not relax the viscous slots in the collar; the IMEX step restores them. Otherwise target `𝒯_eq = −ζΔ_eq + σ_eq` with the Keplerian shear. Apply the same to the initial data.

### M6. Paper and appendix describe α‑viscosity; the campaign uses constant ν₀
- **Where:** `paper/viscosity.tex:100`; `paper/appendix_parameters.tex:12–27`.
- **What:** the scaling `νζ = α_v ζ₀ (h/r)²(M/r)` holds only for ν = α(h/r)²√(Mr). The runs have `νζ = ν₀ζ₀M^½ r_eff^(−3/2)`.
- **Fix:** state the prescription actually used. Add the missing table entries: CFL 0.40, feed radius, damping rate, surface‑density slope.

### M7. `EvalDiskEquilibrium` is wrong for a₁ ≠ 0
- **Where:** `pgen:507–592`, `2160`.
- **What:**
  - `G_p` uses dP/dR in Kerr–Schild cylindrical radius where the Boyer–Lindquist balance needs dP/dr_BL (a factor r_BL/R).
  - `r_isco` is hard‑coded to 6.0.
  - The Kerr mass is `m_tot`, not M₁.
- **Fix:** multiply `G_p` by `R/r_BL`, compute `r_isco(a₁)` from Bardeen–Press–Teukolsky, and use M₁. The a₁ = 0 baseline is unaffected.

### M8. Picard primitive recovery can fail silently
- **Where:** `athenak/src/eos/primitive_solver_hyd.hpp:494–594`; `paper/viscosity.tex:139`.
- **What:** at most 8 iterations, tolerance 1e‑13, no non‑convergence flag. In capped cells the contraction is about `f_cap = 0.1`, giving roughly 1e‑8, which is not "machine precision".
- **Fix:** record or count non‑converged cells and feed them to the first‑order flux correction. Soften the sentence.
- **Latent issues in the same file:**
  - `PrimToConsPt` (201–253) omits the viscous terms.
  - `SetSpeciesLimits(±1e20)` is applied only for `IdealGas`; any other EOS would clamp 𝒯_ij to [0, 1].
  - It is called after `SetSpeciesAtmosphere`.

### M9. The relaxation step is first order in time
- **Where:** `athenak/src/dyn_grmhd/dyn_grmhd.cpp:793–819`; `paper/viscosity.tex:132–137`; `paper/numerical_methods.tex:7,11`.
- **What:** backward Euler per stage with a lagged `Δ_ij`. The combined amplification is `1 − z + (11/12)z² + …`.
- **Fix:** say so explicitly; the text currently reads as if SSP‑RK3 order carries over. "Unconditionally stable" and "exact steady state" are correct.

### M10. The sink‑torque decomposition has an unmentioned residual
- **Where:** `paper/sink_torques_fluxes.tex:86–97`.
- **What:** the full identity is
  `∫(xṠ_y − yṠ_x)dA = δT_acc + Ṁ₂ℓ₂ + T_spin + ∫ṁ₂(Δx₂U₂y − Δy₂U₂x)dA`.
  The last term is missing.
- **Fix:** state the identity so that radprof `Jdot_sink_cum` can be reconciled with the history columns.

### M11. Incorrect or overclaimed sink statements
- **Line 28:** `Δ^α_ν ∇_μ T^{μν}_ideal = 0` is false as written; it equals `−Δ^α_ν∇_μΠ^{μν}`. The correct statement is that the source `Q^ν = −λ_sρh u^ν` satisfies `Δ^α_ν Q^ν = 0`.
- **Line 45, "strictly invariant":** 𝒯_ij is invariant only to `O(f_drain·δ𝒯_stage)`, because the sink uses stage‑start primitives (`pgen:1080–1114`).
- **Line 45, "identically":** removal uses `1 − e^(−gΔt)` with a cap, while diagnostics use the rate `g`. They agree to O(gΔt).
- The implementation itself is consistent with the stated covariant law.

### M12. Positivity‑limiter bypass is all‑or‑nothing
- **Where:** `athenak/src/dyn_grmhd/dyn_grmhd_fofc.cpp:543`.
- **What:** the limiter is skipped only if `nscal_ <= visc_off_ + visc_cnt_`. With any extra passive scalar it also runs on the signed viscous slots.
- **Fix:** skip per slot, as lines 146 and 167 already do.

### M13. 2D reduction and resolution caveats
- **Vertical derivatives:** `paper/spacetime_disk.tex:3` says "vertical metric derivatives vanish". This is false: `∂_zγ_xz` and `∂_zγ_yz` are nonzero at z = 0, and the pgen correctly keeps them in K_ij (`pgen:397–462`). Reword to "odd‑parity components vanish".
- **Dropped term:** the one term actually dropped, `2𝒯_zz ∂_z v^z`, should be stated as a model assumption.
- **Q = 1000:** `ε₂ = 0.35M` is half the Hill radius (0.69M), and `r_s = 0.17M` is about 2.8 cells at Δx = M/16. Minidisk and accretion‑torque claims there are softening‑ and resolution‑limited.
- **Relaxation rate:** `ζ₀ = 5` gives a relaxation time of 0.2/Ω, which is not much shorter than wake time scales. Run a ζ₀ convergence test.

---

## MINOR

**Numerics and code**
- `paper/numerical_methods.tex:11` says the MC limiter "reduces identically" to centred differences. It does not where Cartesian velocity components have extrema (x = 0, y = 0, y = ±√2x, x = ±√2y for Keplerian flow). There it clips to first order over about two cells, an error of roughly ½(Δx/r)Ω.
- `athenak/src/dyn_grmhd/gr_visc_is.hpp:226` switches the stress off discontinuously at `ρ ≤ 2ρ_floor`. The paper does not mention this.
- `SetTmunu` (`dyn_grmhd.cpp:417–479`) omits the viscous stress. This is harmless on a fixed metric but would be a bug with an evolved one.
- `pgen:44,48–51` include `particles/nrpic_sks.hpp` for `Dual4`, `PolyC4`, `dpart`, `dsqrt`. This contradicts "independent of the particle module"; move them to a neutral header.

**Name hygiene**
- The only hits in `emri_disk2d_paper/` are `WRITING_GUIDE.md:40–41`, the forbidden‑names list itself.
- If this report is saved in that directory it will add hits, so keep it out of any zero‑mention grep.

**Notation**
- Undefined symbols: `Ω_K` (`spacetime_disk.tex:56`), `r₂`, `r_cut,H`, `w_cut`, `T_newt` (`sink_torques_fluxes.tex:62`), `ρ_floor,s`, `Δt_sub`.
- Overloaded symbols:
  - T: temperature, stress tensor, torque, period.
  - `τ̃` (energy), `τ̃⁰` (tensor) and `τ⁰`.
  - γ, γ_s, Γ, Γ_rel.
  - h, h/r, h_μν.
  - s: entropy and sink subscript.
  - ε and ε₂.
- `Δ^{kl} = γ^{kl} − ṽ^kṽ^l` (`viscosity.tex:66`) is the 3×3 inverse of Δ_kl, not the γ‑raised projector. Say so.
- `Π^j_i` in line 123 is the 4D mixed component, `Π^{(3+1)j}_i − β^jS_visc,i/α`. Say so.

**Wording**
- "Exact … Schwarzschild structure outside the softening core" (`spacetime_disk.tex:23`): Plummer softening changes the potential at all radii by O(ε₂²/d²).
- q = 1/200 and 1/1000 with h/r = 0.07 are super‑thermal (q/q_th ≈ 15 and 3). "Type‑I" (line 110) and "extreme mass ratio" will draw referee comment.

**Typesetting**
- Overfull boxes in `main.log`: 24 pt at line 49, 4.6 pt at line 113, 14 pt in the appendix table.
- The appendix numbers conflict with WRITING_GUIDE's no‑decimals rule.

**Bibliography (`emri_disk2d_paper/paper/references.bib`, from recall)**

| Entry | Issue | Confidence |
|---|---|---|
| `Dempsey_2020` | ApJ 891, 108 is, as I recall, "Pileups and Migration Rates for Planets in Low‑mass Disks", arXiv:1908.02326. The title and eprint (1912.01592) look wrong. | fairly high on title, moderate on eprint |
| `Fujibayashi_2018` | DOI suffix: I recall `aabafd`, the file has `aac08e`. | moderate |
| `Miranda_2020` | Eprint: I recall 1911.01428, the file has 1911.04497. Uncited. | moderate |
| `Patel_2026` | arXiv:2611.09582 postdates my knowledge. | cannot verify |
| `Kovtun_2019` | BibTeX "missing number" warning; use `volume={2019}, number={10}`. | certain |
| `Radice_2017`, `Miranda_2020` | Uncited. | certain |
| `Novikov_1973` | The ℓ₂ formula is Bardeen, Press & Teukolsky (1972), Eq. 2.13; add and cite it. | high |

- Add `primaryClass` to the eprint entries.
- The other 19 entries match my recall on authors, journal, volume, page, year and arXiv ID.

---

## VERIFIED CORRECT

**Against SKS‑2017 (and consistent with Fujibayashi 2018 Sec. 2)**
- Stress tensor sign, `T_ab = ρh u_a u_b + P g_ab − ρhν τ⁰_ab`, with `Π = −η τ^{0,TF}`.
- SKS's implied bulk viscosity 2η/3 and pressure shift ρhνζ. `Γ α_v ζ₀ ≈ 0.8` confirms the paper's negative‑pressure concern.
- `σ = ℒ_u Δ`.
- Auxiliary‑tensor law including `−D̃Δ_ij v^k∂_kζ` and `−(αζ/W)D̃(𝒯+ζΔ)`, equivalent to SKS's `−ρα√γ ζ τ⁰_ij`.
- Lie‑term indices in `dyn_grmhd.cpp:797–801`.

**Trace‑free projection and limiter**
- Orthogonality closure.
- `g^{μν}𝒜_μν = Δ^{kl}𝒜_kl`.
- `Δ^{kl}Δ_kl = 3`.
- Navier–Stokes limit.
- Norm, cap and bound `|Π| ≤ f_cap ρh`.

**Dispersion and wave speeds**
- Both dispersion relations and their limits.
- `c_visc² = (4/3)νζ w_hor` in HLLE/LLF with `csq ≤ 0.99`.
- Time step uses c = 1.

**3+1 pieces**
- `E_visc`, `S_visc,i`, `Π^{ij}`.
- Flux identities, including `F_τ = F_{S_l}ṽ^l`.
- `ComputeViscT4uu`.
- Geometric sources and the K_ij sign.
- `Decompose4MetricToADM`.
- Riemann‑side handling in `flux_dyn_grmhd.hpp`.

**Scheme**
- IMEX fixed point and stability.
- Excision and floor resets to `𝒯 = −ζγ`.
- Flux‑correction skip of viscous slots.
- Mass‑flux upwinding of the slots.
- Conserved prolongation.
- 4‑slot packing.

**Sink, cooling, torques**
- Sink updates and rates (`α/W`, `hW − 1`, kernel, drain cap) match between `EvalSink2Rates`, the source terms, the diagnostics and the paper.
- Isentropy algebra.
- `r_⊥,2`.
- Cooling source (`W²`, `W u_i`) and `J̇_cool`.
- Force density `½α√γ T^{μν}∂_i h⁽²⁾_{μν}`.
- ℒ_ξ rotation terms.
- `δM₂ = −U₂^μδp_μ`.
- Code for `δT_acc` and `T_spin` matches the paper.
- Radprof flux definitions and signs.

**Kerr and metric**
- ℓ₂ formula with dimensionless a₁, and its Newtonian and ISCO limits.
- Ω_orb.
- Force‑balance quadratic.
- Equation of state and `T_eq`.
- Isotropic A and B.
