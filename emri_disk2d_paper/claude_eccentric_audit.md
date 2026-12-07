## Verdict

As the tree stands now, I found no remaining error in the eccentric-geodesic formalism or its implementation: nothing wrong in A.1–A.4, and no sign or normalization error in B.1–B.3. It is still not ready to launch E01–E04 or to carry a publication claim, for four reasons:

- Verification is unfinished and the binary is unpinned (C1).
- The e=0 path has no regression against the old binary (M1).
- One paper claim about the two torque definitions is wrong, and the Newtonian comparison is incomplete (M2, M3).
- The secular-rate analysis exists only as an uncalled function (M4).

Scope caveats:
- **Nothing was executed.** Shell access was declined, so every number is hand-evaluated or read from a file on disk.
- **The tree changed during the audit.** The fixes from `emri_disk2d_paper/claude_eccentric_audit.md` landed while I was reading; line numbers refer to the files as last read.
- **Those fixes are correct.** I rechecked the cancellation-free discriminant, the `A_X` guard, the μ-normalized secular law, the mode-1 removed four-velocity, the |x₂| in/out split, and the host-only orbit evaluation.

## CRITICAL

No critical defect in the mathematics or the code. One launch gate:

**C1. Verification incomplete and unrecorded; binary unpinned.**
- **Verification state:** `runs/emri_disk2d/ecc_geodesic_verify/` holds an E1 executable and an E2 run at cycle 0. There is no E3, no E4, and no `verify_ecc_summary.json`, because the summary is written only after all four pass (`emri_disk2d/verify_ecc_geodesic.py:640`). `docs/EMRI_DISK2D_ECCENTRIC_GEODESIC.md:71` is still a placeholder.
- **Source not committed:** the header is untracked and the pgen is modified, so the `git_commit` written into the manifest (`emri_disk2d/gen_emri_disk2d.py:1964`) names a commit without the eccentric code. No executable checksum is recorded.
- **Shared build tree [TO VERIFY]:** `build_emri_disk2d_b200/src/` now holds `athena`, `athena.pre_eccentric` and `athena.ecc01`. S05–S08 resume with `src/athena` (`gen_emri_disk2d.py:19`, `:1799`); whether that is still the binary they started with needs a checksum comparison.
- **Fix:** commit, rebuild, and record sha256 plus `git describe --dirty` in the manifest. Write each test's JSON as it passes. Launch only after E1–E4 pass on that binary, and fill docs §5.

## MAJOR

**M1. Circular backward compatibility is asserted, not tested.**
- E2 is labelled a regression but compares against nothing from the old code (`verify_ecc_geodesic.py:358-401`); it checks the helical identity and restart only.
- The in/out split radius is now |x₂| = r_orb/(1+q) (`athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp:1641-1647`, `:2244-2250`). If the committed code split at r_orb, columns [9],[10] changed definition relative to S01–S04. [TO VERIFY]
- So E-versus-S differences mix eccentricity with code revision.
- **Fix:** run the E2 input with `athena.pre_eccentric` and require bit-identical `mhd_w` and identical sink_diag columns [1]–[22] apart from [9],[10]. Add an e=0 control case run with `athena.ecc01`.

**M2. Direct and Killing torques differ by a factor of 9 in the only data on disk, and the paper misdescribes the difference.**
- **Data:** row t=0 of `runs/emri_disk2d/ecc_geodesic_verify/E2_circ_full/emri_disk.sink_diag.hst` gives T_grav_tot = 2.816e-3, T_grav_gas_tot = 3.101e-4, T_newt_tot = −5.80e-5.
- **Paper claim:** `emri_disk2d_paper/paper/sections/sink_torques_fluxes.tex:78` attributes the difference to the reflex torque and "velocity-squared corrections".
- **Diagnosis [JUDGEMENT], not run-tested:** the lever-arm torque carries the first-order gravitomagnetic term T^{0i}∂h⁽²⁾_{0i} coupled to the radial mass flux, of size about M₂v₂Ṁ_in. In the Killing torque this term cancels by axisymmetry at leading order.
- **Size check (hand):** the same row has Mdot_bh1 = 3.34, about 230 times the target 3πν₀ = 0.0146. That gives roughly 5e-3, the right size. In steady state it would be about 2e-5 for Q=200, which is small against the gravitational torque but not obviously against δT_acc.
- **Test:** recompute both torques with r < 6 M masked, or follow the gap as the inflow transient decays. The diagnosis is refuted if the gap does not scale with Mdot_bh1.
- **Fix:** reword line 78. Use only Killing columns [23]–[26] for migration and secular rates. Check which column the S01–S04 migration figures used.

**M3. The Newtonian benchmark omits the indirect term.**
- `emri_disk_2d.cpp:1097-1098` computes only x₂×F₂ and v₂·F₂, while the Killing rates include the primary reflex (`:1072-1089`).
- The complete relative-orbit rates are T = x₂×F₂ + x₁×F₁ and P = v₂·F₂ + v₁·F₁.
- `emri_disk2d/kerr_ecc_geodesic.py:361-378` divides both by the same μ, so a GR/Newtonian ratio mixes relativistic corrections with the missing indirect term.
- **Fix:** put the indirect Newtonian torque and power in the free slots 26 and 27 with the same mask, and add them before calling `secular_rates`.

**M4. The secular-rate analysis is not codified, and the sampling is awkward for it.**
- `secular_rates` (`kerr_ecc_geodesic.py:328`) has no caller, so the column-to-argument mapping exists nowhere in code.
- ė is a 1/e-amplified difference that vanishes when P = ΩT (`:370`, `sink_torques_fluxes.tex:159`), so window leakage in ⟨P⟩ and ⟨T⟩ goes straight into ė.
- `hst_dt = 0.02 T_φ` (`gen_emri_disk2d.py:1910`) gives about 79.1 samples per T_r, not commensurate, and tlim = 200 T_φ is about 126.4 T_r (hand: T_r ≈ 1.582 T_φ).
- **Fix:** write an analysis routine that:
  - cuts whole radial periods using column [34] with edge interpolation;
  - drops the ramp and a relaxation interval;
  - takes [24]+[12] for torque and [26]+[31] for power;
  - reports per-period scatter.
- Also set `hst_dt = T_r/80` and tlim to an integer number of T_r.

## MINOR / POLISH

**Code**
1. **Spinning primary (latent; a₁=0 in all runs).**
   - The circular branch places the secondary at |x_rel| = r_orb (`emri_disk_2d.cpp:354-400`) with Ω for Boyer–Lindquist radius r_orb (`:2371`).
   - The eccentric branch uses √(r²+a²) (`athenak/src/pgen/dyn_grmhd/kerr_ecc_geodesic.hpp:499`). So e=0 and e→0⁺ disagree, with a frequency mismatch of about ¾a²/r².
   - The geodesic uses spin length a₁M (`kerr_ecc_geodesic.hpp:495`) while the metric uses a₁M₁(t) (`emri_disk_2d.cpp:428`).
   - Fix before any a₁≠0 run: route e=0 through the Kerr–Schild map and use one spin length.
2. **Mode 1 is not zero-offset.** `dm2_grav` (`emri_disk_2d.cpp:994`) lacks the pressure term that `:993` and `:1693` remove. Subtract `vol*fac*press*alpha*u2hat_u[0]` in mode 1, or document it. Production uses mode 0.
3. **Newton loop and table validation.** The loop returns no convergence flag (`kerr_ecc_geodesic.hpp:452-469`). Only the dt/dχ series is validated, not dφ/dχ (`:399-417`).
4. **Banner after restart return.** The geodesic banner (`emri_disk_2d.cpp:2546`) sits after the restart return (`:2447`), so resumed segments never log the constants.
5. **Radial-profile stride.** `static radprof_call_count` (`emri_disk_2d.cpp:1796`) resets on restart and shifts the stride phase.
6. **Host/device comments disagree.** `kerr_ecc_geodesic.hpp:5` and docs line 59 say host and device; `emri_disk_2d.cpp:251` says host-only. `EvalKerrEccState` keeps `KOKKOS_INLINE_FUNCTION` (`kerr_ecc_geodesic.hpp:433`) and would read a host global if called in a kernel.
7. **Header nits.**
   - `GeoReal` depends on include order (`kerr_ecc_geodesic.hpp:22`).
   - `EvalKerrEccState` reads back its own output references (`:486-506`).
   - The `B_X <= 0` guard (`:146`) is stricter than the a₁≥0 root needs.
   - The message "eccentricity too high" (`:414`) also fires near the separatrix.
8. **Lengths frozen at p.** Hill, sink, softening and cut radii are fixed at p (`emri_disk_2d.cpp:2381`, `:2384`, `:1638`). This matches the paper, but the sink is 0.275 of the pericenter tidal radius; say so.

**Verification suite**

9. `norm_err` is vacuous: the velocity is normalized with the same metric it is checked against (`verify_ecc_geodesic.py:185-189`).
10. **Untested paths.**
    - E1 tests a transcription of the metric (`:111-135`), not `EvalSoftSksPert`.
    - No assert covers the ramp derivatives (`emri_disk_2d.cpp:270-282`, `:304-309`), since the short input sets `t_ramp_orbits=0.0` (`verify_ecc_geodesic.py:308`).
    - χ₀≠0 and φ₀≠0 are untested.
11. The E2 helical metric divides by instantaneous |P| (`:388`), so a zero crossing fails spuriously. The t=0 row already sits at 3.8e-12 against a 1e-11 limit (hand multiplication). Normalize by max|P|.
12. The E3 bounds of 60% and 5% (`:485`) test only sign and order, and `gpu_sd_diff` is printed but never asserted (`:469`).

**Generator and campaign**

13. Renamed manifest keys (`gen_emri_disk2d.py:1926-1939` versus `:1725-1728`) break `plot_sink_study.py:206`, `:209`, `:269`, `plot_sep_sweep_monitor.py:173`, `:176`, and `analyze_and_plot.py:312`. Add alias keys.
14. E01–E04 inputs otherwise match S01–S04 (levels, 64² blocks, M/16, CFL 0.40, sink, cooling, ν₀). The time unit is T_φ(e=0.1), about 1.5% longer than T_orb (Newtonian estimate). It enters tlim, cadences, the ramp, the sink rate (`emri_disk_2d.cpp:910`) and the collar rate (`:1199`).
15. `--reservation=ssci-haiyangw-nov2026` (`gen_emri_disk2d.py:2053`): it is now December; confirm it is still active.

**Paper, notation, docs**

16. `sink_torques_fluxes.tex:20` writes λ_s = γ_s Ω_orb, but the code uses Ω_φ for e>0.
17. **Inline relations that should be displayed:** `sink_torques_fluxes.tex:45`, `:84`, `:123`, `:134`, `:162`, `:179`, `:185` and `spacetime_disk.tex:103`. `WRITING_GUIDE.md` itself has no inline-equation rule; I applied the usual convention.
18. **Symbol overloads:** T (temperature, torque, stress-energy), P (pressure, power), h (enthalpy, h_{μν}, h/r), γ (determinant, γ₂, γ_s, γ_damp), 𝓛 (Lie derivative and cooling luminosity), L (L̃ and the domain width in `appendix_parameters.tex:28`).
19. **`NOTATION.md` inconsistencies.**
    - Line 27 defines r_H with r_orb; the paper evaluates it at p_orb (`sink_torques_fluxes.tex:67`).
    - Line 32 calls ξ a Killing vector of the primary background; the paper uses the flat background about the barycenter (`:69`).
    - `E_rel` and `J_rel` are missing.
20. No forbidden project names appear in `paper/**/*.tex`. I found no number-rule violations in the two sections. The guide outline covers the eccentric material.
21. The docs use τ̃ where the paper uses τ̂.

## Checked and found correct

| Item | Where | Result |
|---|---|---|
| A.1 quadratic, roots, ℰ, L̃ | `kerr_ecc_geodesic.hpp:133-184`, `spacetime_disk.tex:28-41` | Coefficients, both root branches, and p³(B²−AC) = 4a₁²·`disc_core` verified algebraically |
| A.1 separatrix | `kerr_ecc_geodesic.hpp:170` | 𝒥(0)>0 reduces to p > 6+2e at a₁=0 |
| A.2 map and sign of a | `kerr_ecc_geodesic.hpp:252-254`, `:499-500` | l = dt + dr − a dφ, consistent with `EvalSoftSksPert` |
| A.3 ODEs and Fourier signs | `kerr_ecc_geodesic.hpp:237-254`, `:389-397` | c_k = −b_k/k, s_k = +a_k/k, c₀ = −Σc_k |
| A.3 Newton edge cases | `kerr_ecc_geodesic.hpp:441-469`, `:420-426` | t=0, t≈nT_r and χ₀≠0 (including negative) are continuous |
| A.3 time derivatives | `kerr_ecc_geodesic.hpp:482-506` | First and second derivatives and Cartesian accelerations correct |
| A.4 barycentric embedding and ramp | `emri_disk_2d.cpp:266-351` | Weights, ramp derivatives and O(q) consistency correct |
| B.1 Killing power and torque | `emri_disk_2d.cpp:1048-1089` | Signs and ½α√γ correct; reflex term included |
| B.1 helical identity | E2 row t=0 | Holds to about 4e-12 for the Killing, direct and Newtonian pairs |
| B.1 Hill-cut mask | `emri_disk_2d.cpp:1638`, `:2252` | Same mask on P and T, fixed radius |
| B.2 accretion power | `emri_disk_2d.cpp:1692-1696` | Zero for comoving gas in mode 0; Newtonian limit Ḋ v₂·(v−v₂) |
| B.3 inversion, J_geo, limits | `kerr_ecc_geodesic.py:328-379`, `sink_torques_fluxes.tex:134-170` | 2×2 inverse, closed form, e→0 and Newtonian limits correct |
| B.3 mass convention | code, paper, `NOTATION.md:16-20` | μ and M used consistently |
| C.1 lambdas and reducer | `emri_disk_2d.cpp:46-57`, `:1424`, `:1438`, `:1725` | `[&]` lambdas are host-only; 28-slot reducer and MPI count correct |
| C.1 restart | `emri_disk_2d.cpp:2358-2376`, `:2447` | Table rebuilt deterministically; inversion is stateless |
| C.1 refinement coverage | `emri_disk_2d.cpp:2427-2438`, `gen_emri_disk2d.py:153-205` | r_a + tracking radius = 14.07 < 14.5; `<refined_region6>` at pericenter |

I wrote nothing to the repository. The E2 run in the verification directory is not mine and was still in progress when I read it.
ities are displayed;
    - chained 3+1 identities inline (`sink:171`, `:177`), where $F^j_{S_i,\rm visc}$ is undefined.
16. **Mixed display blocks:**
    - `tex:8-13` mixes the dimensionless $\tilde r$ with the dimensional $r_p$;
    - `sink:8-12` mixes definitions with a constraint;
    - `sink:135-139` mixes results with the definition of $J_{\rm geo}$.
    - "Exact" appears about 20 times, and "proving" is used in `sink:28`.
17. **Guide and notation files:**
    - `WRITING_GUIDE.md:14`, `:16`: the outline omits the eccentric material.
    - Add `agndisk_sks_ecc01_lr200`, `kerr_ecc_geodesic`, `KerrEccTable`, `EvalKerrEccState`, `EccDual1`, `Dual4` and `verify_ecc_geodesic` to the forbidden list. The current list has no hits in the paper.
    - `NOTATION.md` lacks $X$, $A_X$, $B_X$, $C_X$, $\tilde\Delta$, $t_{\rm KS}$, $\phi_{\rm KS}$, $\mathbf x_{\rm rel}$, $k^\mu$, $w_{\rm cut}$, $r_{\rm cut,H}$, $\hat U_{2t}$.
    - The new bibliography entries (Darwin 1959, Cutler 1994, Glampedakis 2002) are correct.
