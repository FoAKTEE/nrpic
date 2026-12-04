# `paper-writing-emri` Skill Update & Manuscript Audit Note

Audit of the EMRI 2D working manuscript ([`paper/manuscript/main.tex`](../manuscript/main.tex)) against the updated [`paper-writing`](../../../../.gemini/config/skills/paper-writing/SKILL.md) skill extracted from `paper-writing-emri.skill`. Keep this note outside `paper/manuscript/` per Rule 7.1 alongside [`story_1000w.md`](./story_1000w.md).

---

## 1. Summary of `paper-writing` Skill Updates

All five files from `paper-writing-emri.skill` were installed into `~/.gemini/config/skills/paper-writing/`. In `scripts/check_manuscript.py`, the cluster's `tectonic` fallback (`~/.local/bin/tectonic -X compile main.name --keep-logs` when `latexmk` is absent) was preserved inside `compile_report()`; all other skill files match the archive byte-for-byte.

| Rule | Update in `paper-writing-emri.skill` | Operational Effect on This Paper |
|---|---|---|
| **1.3** | Added `govern` (`governs`, `governed`, `governing`) and `establish` (`establishes`, `established`, `establishing`) to the forbidden AI-cliché lexicon. | Replace with *set*, *fix*, *drive*, *shape*, *control*, *show*, *derive*, *build*, or *form*. |
| **2.4** | Close the Introduction with one compact summary paragraph (one-sentence summary of the paper plus one physics sentence per subsequent main section); leave out scenario-slice details and multi-sentence `(i)–(iii)` / itemized recaps. | Replace the four-item `enumerate` list in `introduction.tex:10-16` with one compact prose paragraph. |
| **2.5** | Keep the abstract lean and conceptual: name the physical bridge directly, drop equation-level ansatz details, inherited solver mechanics, wrapper meta-packaging, default setup qualifiers, and causal filler (`the resulting ...`). One parenthetical constant regime tag (e.g., `($\gamma=1$)`) is the sole math exception. | Tighten `title.tex:9` to remove `govern`, drop numerical-mechanics phrasing, and align claims once 1000-orbit runs enter. |
| **2.6** | Build each Conclusions paragraph as a one-sentence summary followed by either a direct logical stream or a parallel logic outlay; drop parenthetical setup clauses and secondary quantitative multipliers; keep at most one memorable exact factor or regime tag. | Replace the numbered `Four physical rules emerge` list in `conclusions.tex:4-11` and strip parenthetical equations in `conclusions.tex:13-15`. |
| **3.3** | Strict inline- and displayed-equation discipline: only simple definitions (`=`, `\equiv`) may appear inline, with at most **3** inline equations per paragraph and **zero** inline non-definitional relations (`<`, `>`, `\propto`, `\simeq`, `\sim`, `\lesssim`, `\ll`, `\to`). Displayed blocks allow **one equation per line** and **at most 4 equations per homogeneous block**. | Unpack 23 inline-equation hits across all 8 section files and split the two side-by-side equations in `methods.tex:30`. |
| **5.3** | No author-named prose citations (`Dittmann and Ryan showed ...` -> direct physical fact with trailing `\cite{...}`), no announcer/drumroll sentences (`One rule sets the sign.`), plain openers for general properties, no domain pleonasms (`spinning Kerr black hole`), and no empty causal filler. | Rewrite author-named sentences in `introduction.tex:6` and `conclusions.tex:13`, plus meta-choreography openers. |
| **5.5–5.6** | Prefer concrete physical subjects and nouns over spectral/diagnostic machinery (`Comparing ...` / `Normalizing ...`); allow tight physical cause-and-effect `-ing` clauses with concrete nouns while keeping editorializing tails at zero. | Shift diagnostic-action subjects in `torques.tex` and `convergence.tex` to physical actors (the disk, the secondary, the stream). |
| **7.5** | Flag leftover temporary review markup (`\com`, `\sout`, `ulem`). | Currently clean (zero hits). |
| **9.1** | Do not repeat curve colors, line styles, or marker descriptions in captions when the figure's own legend already labels them. | Trim redundant `(dashed blue)`, `(solid)`, `(dashed)`, `(open symbols: sink)` text in `morphology.tex:41` and `torques.tex:14`. |
| **9.4** | Legends with `frameon=False` replace in-panel `ax.text` / `ax.annotate` curve labels; keep shared legends once and restrict in-panel text to position markers or scale bars. | Manuscript figure scripts already comply; keep enforced on all upcoming Wave 1 / Wave 2 figures. |

---

## 2. Live `check_manuscript.py` Audit Results (`main.tex`)

Executed on Slurm compute node `csr053` (`agentic`, job `2535460`) with `python3 check_manuscript.py --main main.tex --compile` scanning `main.tex`, all 8 `\input` section files, `WRITING_GUIDE.md`, and `NOTATION.md`.

- **Compilation (`tectonic`)**: passed cleanly — **`0` undefined references**, **`0` undefined citations**, **`0` overfull `\hbox` warnings**.
- **Rule checks**: **3 of 24 checks** reported candidates (21 checks clean).

| Check | Rule | Hits | Exact Locations & Root Cause |
|---|---|---:|---|
| Inline equations (`>3` per paragraph or non-definitional relation inline) | **3.3** | **23** | `introduction.tex:8,10`; `methods.tex:9,26,28,45,51`; `morphology.tex:18,20,22,36,45`; `torques.tex:9,18,20,27`; `convergence.tex:34,36`; `conclusions.tex:7,13,15`; `appendix_parameters.tex:4,6`. Mix of true non-definitional relations (`\nu \propto r^{1/2}`, `r < a`, `q \ll 1`, `\dot{a}/a \simeq 2\Tgrav/J`, `\Rhill \simeq H`, `K \ll 1`, `\Gzero \propto Q^{-2}`, `\chi_1 > 0`) and multiple case labels (`Q = 50`, `Q = 100`, ...) counted toward the 3-equation paragraph cap. |
| Displayed equations (multi-equation line or `>4`-equation block) | **3.3** | **1** | `methods.tex:30` places two equations on one line separated by `\qquad`: `\Mdot_0 = 3\pi\,\nu(r)\,\Sigma_{\rm ss}(r), \qquad v_{r,{\rm ss}}(r) = -\frac{3\nu(r)}{2 r u^t}`. |
| Forbidden AI-cliché verbs (`govern`, `establish`) | **1.3** | **6** | `title.tex:9` (`govern`), `methods.tex:28` (`govern`), `methods.tex:34` (`establishes`), `morphology.tex:27` (`establishes`), `conclusions.tex:13` (`established`), `conclusions.tex:15` (`establish`). |
| All remaining 21 automated checks | 2.5, 3.4, 3.5, 3.7, 4.1, 4.3, 5.1, 5.3, 5.6, 5.7, 6, 7.5–7.7, 9.1, 9.3 | **0** | Clean on this pass. (Manual checks below cover narrative rules 2.4, 2.5, 2.6, 5.3 author-naming, 5.5 physical subjects, and 9.1 caption-legend duplication.) |

---

## 3. Section-by-Section Revision Plan & Concrete Rewrites

### 3.1 `sections/title.tex` (Abstract — Rules 1.3, 2.5, 5.3, 5.5)

**Issues found:**
1. Uses forbidden verb `govern` (`where the event horizon and the innermost stable circular orbit govern the inner flow`).
2. Lists numerical implementation details (`explicit conservative shear viscosity, covariant rest-frame cooling, constant-mass-flux outer feeding, and dynamic adaptive mesh refinement tracking both black holes`) instead of keeping only the physical bridge and setup essentials.
3. Carries minor scope/filler wording (`Over two hundred orbits, ...`, `smooth linear spiral wakes`, `substantial preferential accretion`).

**Target tightened draft (200-orbit baseline voice; extend final result sentences once Wave 1/Wave 2 enter):**
> Compact objects embedded in active galactic nuclei disks exchange angular momentum with ambient gas, altering their inspirals and imprinting phase shifts onto low-frequency gravitational waves. While Newtonian circumbinary surveys have mapped migration, disk eccentricity, and preferential accretion down to one-percent mass ratios, extreme-mass-ratio black hole binaries orbit close to the primary event horizon, where the innermost stable circular orbit and relativistic gravity shape the inner flow. We construct two-dimensional general-relativistic viscous hydrodynamic simulations of thin accretion disks around circular black hole binaries spanning inverse mass ratios from fifty to one hundred thousand on a superposed horizon-penetrating primary and boosted isotropic secondary spacetime. Across two hundred orbits, tidal torques carve deep, mildly eccentric gaps crossed by coherent horizon-feeding streams at mass ratios of fifty and one hundred, cutting gravitational torques below linear scaling and inverting the inner-to-outer torque balance. At a mass ratio of one thousand, viscous diffusion sustains a steady partial gap whose torque sits on the inverse-square scaling, which continues down to one hundred thousand where the disk density matches the single-black-hole baseline. Adding a secondary accretion sink drains the circumsecondary minidisk, deepens the gap, and channels over one-third of the total accretion onto the secondary, pulling the net torque toward zero. Resolving the Hill sphere down to one-sixteenth of the gravitational radius captures the bow shock, minidisk, and plunge stream required for quantitative migration torques in the gap-opening regime.

*(Note: when Wave 2 finishes 1000 orbits, update the second half of this abstract in the same lean voice to state the constant-mass-flux $\nu$ vs. $\alpha$ $f_2$ split and the viscosity-driven inspiral-to-outspiral sign reversal at $Q = 1000$.)*

---

### 3.2 `sections/introduction.tex` (Rules 2.4, 3.3, 5.3)

**Issues found:**
1. **Rule 5.3 (author-named citations, L6):** `"In particular, Dittmann and Ryan~\cite{DittmannRyan2024} swept circular binaries..."` and `"Their simulations revealed that..."` name authors in prose instead of stating physical results directly with trailing `\cite{...}`.
2. **Rule 3.3 (L8 & L10):** L8 packs 6 inline `=` expressions (`a = 10M`, `G = c = 1`, `r_+ = 2M`, `r_{\rm ISCO} = 6M`) plus `\lesssim`; L10 triggers 8 inline `=` counts from repeated `$Q = ...$` tags.
3. **Rule 2.4 (L10–16):** Uses `"Our main results are fourfold:"` followed by a 4-item `\begin{enumerate}` list instead of one compact summary paragraph.

**Concrete edits:**
- Rewrite **L6** as direct physics sentences:
  > Two-dimensional Newtonian hydrodynamic surveys of circumbinary accretion disks show that binary orbital evolution tracks mass ratio, disk thickness, and viscosity~\cite{Munoz2019,Duffell2020,DittmannRyan2022,DittmannRyan2024}. Down to mass ratios of one percent, binaries can expand their orbits when gravitational torques weaken relative to accretion, disk eccentricity modulates accretion variability, and constant kinematic viscosity produces higher secondary accretion fractions than Shakura--Sunyaev $\alpha$-viscosity~\cite{DittmannRyan2024}.
- In **L8**, keep only geometric units `(G = c = 1)` inline if needed, state radii in plain words (`at an orbital separation of ten gravitational radii, where the event horizon lies at two gravitational radii and the innermost stable circular orbit at six`), and move `$Q \lesssim 100$` into words (`down to one-percent mass ratios`).
- Replace **L10–16** with **one compact summary paragraph** (Rule 2.4: 1 sentence summarizing the paper + 1 sentence per main section III, IV, V):
  > We simulate two-dimensional general-relativistic viscous accretion disks around circular black hole binaries spanning inverse mass ratios from fifty to one hundred thousand alongside the single-black-hole baseline. In the disk structure, viscous transport paired with a horizon-to-ISCO density taper separates the flow into deep eccentric gaps with horizon-crossing streams at low mass ratios, a steady partial gap at one thousand, and linear spiral wakes at one hundred thousand (Sec.~\ref{sec:morphology}). Across four decades in amplitude, gravitational torques follow the linear inverse-square scaling down to one hundred thousand before dropping below it with inverted inner-to-outer torque signs once deep gaps open, while a secondary accretion sink lowers the minidisk pressure and pulls the Hill-cut torque toward zero (Sec.~\ref{sec:torques}). Adaptive mesh refinement down to one-sixteenth of the gravitational radius resolves the bow shock, circumsecondary minidisk, and horizon plunge stream, fixing quantitative near-secondary torques in the gap-opening regime (Sec.~\ref{sec:convergence}).

---

### 3.3 `sections/methods.tex` (Rules 1.3, 3.3, 5.3, 5.5 + Secondary Sink Prescription)

**Issues found:**
1. **Rule 1.3:** `govern` (L28) -> replace with `set` or `model`; `establishes` (L34) -> replace with `forms` or `reaches`.
2. **Rule 5.3 (L4):** `"Understanding how gas torques evolve... We construct each component below and collect all physical and numerical parameters in Appendix~\ref{app:params}."` is meta-choreography; open directly with the physical system (`We model an equatorial thin accretion disk in a time-dependent binary black hole spacetime and track the resulting gravitational torques and horizon accretion rates; all run parameters appear in Appendix~\ref{app:params}.`).
3. **Rule 3.3 (L30, displayed equation):** Split `\Mdot_0` and `v_{r,{\rm ss}}` onto two separate lines inside `align`:
   ```latex
   \begin{align}
     \Mdot_0 &= 3\pi\,\nu(r)\,\Sigma_{\rm ss}(r), \\
     v_{r,{\rm ss}}(r) &= -\frac{3\nu(r)}{2 r u^t},
   \end{align}
   ```
4. **Rule 3.3 (L9, L26, L28, L32, L45, L51–55):** Unpack dense inline definitions into focused homogeneous `align` blocks (each `<= 4` lines, 1 equation per line):
   - **L9**: promote $M = M_1 + M_2$, $q = M_2/M_1$, $Q = 1/q$, $r_1 = a q/(1+q)$, $r_2 = a/(1+q)$ (or split binary definitions from orbital frequency $\Omorb$, $\Torb$) into two clean 2–3-line displayed blocks, leaving $r_+ = 2M_1$ and $r_{\rm ISCO} = 6M_1$ in a separate coordinate-scale sentence or block.
   - **L26**: display $h = H/R = c_s/v_{\rm K}$ and $T_{\rm eq}(r)$ together (or state $\Gamma = 5/3$ in prose as `ideal adiabatic index five-thirds`), leaving `<= 2` inline definitions in prose.
   - **L28 & L32**: display the two viscosity laws ($\nu(r) = \nu_0$ and $\nu(r) = \alpha h^2 \sqrt{Mr}$) as one 2-line displayed block and state `proportional to $r^{1/2}$` / `falls as $r^{-1/2}$` in prose instead of inline `\propto r^{1/2}`.
   - **L45**: display $r_{\rm cut,H}$ alongside the Hill-cut factor $1 - \exp(-r_2^2/r_{\rm cut,H}^2)$ and write `inner ($r < a$) and outer ($r > a$)` without inequality symbols (`inner and outer disk regions separated at the orbital radius`).
   - **L51–55**: display $f_2$ and $l_0$ cleanly, write `extreme-mass-ratio limit` in words instead of `$q \ll 1$`, and display $\dot{a}/a \simeq 2\Tgrav / J$ if kept as a formula.
5. **Secondary sink prescription documentation (L51 gap):** Currently L51 mentions only `"a smooth secondary accretion sink drains excess surface density inside a small core radius around the secondary at rate \Mdot_2"`. Expand this into a precise subsection or paragraph documenting what is implemented in `emri_disk_2d.cpp`:
   - Inside coordinate distance $r_2 < r_{\rm sink}$ ($0.35M$, matching $\epsilon_2$, equal to $0.234\,\Rhill$ at $Q=100$ and $0.186\,\Rhill$ at $Q=50$) and above threshold $\rho_{\rm floor,sink} = 10\,\rho_{\rm floor}$, all conserved densities $(D, S_i, \tau)$ are drained uniformly over each substep $\Delta t$ by fraction $f_{\rm drain} = (1 - \rho_{\rm floor,sink}/\rho)(1 - e^{-\gamma_{\rm sink}\Delta t})$ with quartic kernel $\gamma_{\rm sink}(r_2) = \Gamma_{\rm sink}\Omorb (1 - r_2^2/r_{\rm sink}^2)^2$ ($\Gamma_{\rm sink} = 0.5$).
   - **Physical meaning:** Because $(D, S_i, \tau)$ scale by the same factor, local coordinate velocity and temperature stay fixed—the relativistic analogue of a **standard (non-torque-free)** constant-velocity Newtonian sink ($\partial_t(\Sigma\mathbf{v}) = \mathbf{v}\,\partial_t\Sigma$), rather than a spinless torque-free sink~\cite{Dempsey2020,DittmannRyan2024}.
   - **Scope note:** Only the mass drain rate $\Mdot_2$ and gravitational torques $\Tgrav, \Tcut$ are recorded in the history stream; direct accretion angular-momentum transfer $\dot{L}_{\rm acc}$ removed by the sink is not separately integrated in the current runs (an important caveat when relating $\Tcut$ and $f_2$ to total $\Jdot$).

---

### 3.4 `sections/morphology.tex` (Rules 1.3, 3.3, 9.1)

**Issues found:**
1. **Rule 1.3 (L27, Fig. 2 caption):** Replace `establishes` with `forms` (`forms a persistent horizon-feeding stream by fifty orbits`).
2. **Rule 3.3 (L18, L20, L22, L36, L45):**
   - Replace inline relations with prose: `r \simeq 15M` -> `past fifteen gravitational radii`; `q \gtrsim 10^{-2}` -> `at mass ratios of one percent and above`; `\Rhill \simeq H` -> `the Hill radius matches the disk scale height`; `K \ll 1` -> `well below unity`; `r \simeq 16M` -> `outside sixteen gravitational radii`.
   - Reduce `=` count in L36 (8 inline `=`) and L45 (4 inline `=`) to `<= 3` by writing `single-black-hole baseline` (instead of `$q = 0$`) and grouping mass-ratio mentions (`at mass ratios of fifty and one hundred`, or `$Q \in \{50, 100\}$`).
3. **Rule 9.1 (L41, Fig. 3 caption):** Cut `(dashed blue)` from `"including the $Q = 100$ secondary-sink model (dashed blue)"` because the panel legend already shows the blue dashed curve.

---

### 3.5 `sections/torques.tex` (Rules 3.3, 5.5, 9.1)

**Issues found:**
1. **Rule 3.3 (L9, L18, L20, L27):**
   - L9 & L20: remove inline `\Gzero \propto Q^{-2}` (cite `the linear Type-I scale \Gzero` or write `inverse-square Type-I scaling`) and inline `r < a`, `r > a` (`inner and outer disk regions separated at the orbital radius`).
   - L9, L18, L20, L27: replace repeated `$Q = ...$` and `$q = 0$` tags with prose (`at mass ratios of fifty and one hundred`, `the single-black-hole baseline`) or set notation `$Q \in \{50, 100\}$` so every paragraph stays at `<= 3` inline equations.
2. **Rule 9.1 (L14, Fig. 4 caption):** Remove legend-duplicated style descriptions:
   > Gravitational torques and accretion rates over two hundred orbits (Table~\ref{tab:params}), including the $Q = 100$ sink model. Top left: Hill-cut relativistic torque $\Tcut/\Gzero$. Top right: time-averaged torque magnitudes over the second hundred orbits versus inverse mass ratio $Q$ alongside the linear Type-I scaling. Bottom left: inner, outer, total relativistic, Newtonian, and sink-model torques at $Q = 100$. Bottom right: primary accretion rate $\Mdot_1$ across $Q$ and secondary accretion rate $\Mdot_2$ in the sink run.
3. **Rule 5.5 (L4, L9, L22):** Shift diagnostic openers (`Figure~\ref{fig:torques} summarizes...`, `Normalizing the Hill-sphere-cut relativistic torque... reveals...`, `Comparing the full relativistic torque... separates...`) to physical subjects (`Gas torques and accretion rates separate into linear and gap-opened regimes across two hundred orbits (Fig.~\ref{fig:torques}).`).

---

### 3.6 `sections/convergence.tex` (Rules 2.3, 2.8, 3.3, 5.5)

**Issues found:**
1. **Rule 3.3 (L34, L36):** Replace `\Rhill \gtrsim H`, `Q \lesssim 1000`, `Q \gtrsim 10^4`, `\Rhill < H`, and `W_{\max} \simeq 2.1$--$2.3` with plain physical prose (`whenever the Hill radius equals or exceeds the disk scale height`, `above ten thousand`, `stays bounded near two`).
2. **Rule 5.5 (L25):** Replace `Comparing $M/4$, $M/8$, and $M/16$ at $Q = 100$ separates...` with `Coarse and fine grids at a hundred-to-one mass ratio agree outside the Hill sphere while diverging inside the minidisk.`
3. **Rule 2.3 / 2.8 (structural note):** Sec. V.A (`Fig. 5`, Hill-sphere and horizon flow structure) carries core physical structure, whereas the routine numerical conservation/Lorentz-factor/mesh-block diagnostics in Sec. V.B (`Fig. 6`) belong in End Matter or Supplemental Material if targeting Physical Review Letters / short PRD format.

---

### 3.7 `sections/conclusions.tex` (Rules 1.3, 2.6, 3.3, 5.3)

**Issues found:**
1. **Rule 1.3 (L13, L15):** `established by Dittmann and Ryan` and `will establish whether` violate Rule 1.3.
2. **Rule 5.3 (L13):** Author-named citation `Dittmann and Ryan~\cite{DittmannRyan2024}`; rewrite as a direct physical statement with trailing `\cite{DittmannRyan2024}`.
3. **Rule 2.6 & 3.3 (L4–15):** Uses `"Four physical rules emerge from the completed suite:"` + `\begin{enumerate}` and packs 4–8 inline math expressions (`\Gzero \propto Q^{-2}`, `\nu = \nu_0`, `\nu \propto r^{1/2}`, `\Sigma_{\rm ss} \propto r^{-1/2}`, `\chi_1 > 0`) into L7, L13, L15.

**Concrete restructured outline (Rule 2.6: one-sentence summary + logical stream / parallel logic outlay):**
- **Paragraph 1 (horizon fueling across gaps — logical stream):** *Viscous angular momentum transport sustains black hole accretion across deep tidal gaps.* When the Hill sphere outgrows the disk scale height, tidal torques evacuate a mildly eccentric cavity, yet explicit shear viscosity continuously feeds gas over the outer wall into a narrow stream that plunges directly across the primary event horizon rather than starving the central black hole.
- **Paragraph 2 (torque scaling and sign reversal — parallel logic outlay):** *Disk mass ratio separates gravitational migration into linear Type-I scaling and gap-suppressed outspiral.* At thousand-to-one and weaker mass ratios, shallow spiral wakes keep the inner positive torque dominant over the outer negative pull along the inverse-square Type-I scale, whereas deep gaps at hundred-to-one and fifty-to-one invert both signs and leave a net positive outer-edge torque an order of magnitude below the linear scale.
- **Paragraph 3 (secondary sink and Newtonian connection — logical stream):** *Secondary accretion competes directly with outer-disk torques in setting migration direction.* Draining gas inside the secondary core cuts the minidisk pressure, deepens the gap, and channels over one-third of the total mass flow onto the secondary, pulling the net Hill-cut torque from outspiral toward zero—matching the preferential-accretion and eccentricity-driven variability mechanisms seen in Newtonian circumbinary surveys~\cite{Munoz2019,Duffell2020,DittmannRyan2024} while extending them cleanly to an absorbing event horizon at $r_+ = 2M_1$.
- **Paragraph 4 (resolution rule & open physical questions):** *Resolving the Hill sphere fixes quantitative torques whenever tidal clearing opens a gap, while the disk scale height sets wake launching at extreme mass ratios.* Ongoing thousand-orbit high-resolution simulations at constant outer mass supply will test whether shifting from constant kinematic viscosity to Shakura--Sunyaev $\alpha$-viscosity and lowering viscosity magnitude shifts the gap-opening threshold down to thousand-to-one mass ratios and alters preferential accretion; incorporating primary black hole spin, orbital eccentricity, and three-dimensional magnetohydrodynamic turbulence remains open for predicting gravitational-wave dephasing.

---

### 3.8 `sections/appendix_parameters.tex` (Rules 2.9, 3.3)

**Issues found:**
1. **Rule 3.3 (L4 & L6):** L4 triggers `14 inline equations (>3)` and L6 triggers `5 inline equations (>3)`.
2. **Fix:** Move shared baseline constants (`\Gamma = 5/3`, `\chi_1 = 0`, `a = 10M`, `\Torb`, `\epsilon_2`, `h`, `\beta_{\rm cool}`, `r_{\rm cut}`, `n_{\rm cut}`, `r_{\rm exc}`, `r_+`, `r_{\rm damp}`, `r_{\rm sink}`, `\Gamma_{\rm sink}`) into a compact homogeneous 4-line table header or two short 4-equation displayed groups (spacetime/grid constants separate from disk/sink constants), leaving L4 and L6 as clean narrative prose introducing Table~\ref{tab:params}. Update the bottom block of Table~\ref{tab:params} with measured final values once Wave 1 (already finished 1000 orbits) and Wave 2 finish.

---

## 4. Figure & Caption Checklist (Rules 9.1–9.4)

- **Existing scripts audited (`emri_disk2d/analyze_and_plot.py`, `emri_disk2d/plot_m16_mdot_torque.py`):**
  - All legends in manuscript figures (`fig1`–`fig6`) and `fig_m16_mdot_torque_all_sinks.pdf` already use `frameon=False` (Rule 9.3) and place zero `ax.text` / `ax.annotate` labels next to curves (Rule 9.4).
  - The only `ax.text` calls in `analyze_and_plot.py` (`L801`, `L820`) sit on bar tops inside the non-manuscript B200 scaling/budget plot (`fig6_gpu_scaling_and_500orb_budget.png`).
- **Action items before final Wave 2 figures:**
  1. Remove legend-duplicated style descriptions in Fig. 3 (`morphology.tex:41`) and Fig. 4 (`torques.tex:14`) captions (Rule 9.1).
  2. When promoting the 1000-orbit Wave 1 + Wave 2 figures (`fig_m16_mdot_torque_all_sinks.pdf` and 2D density mosaic updates) into `paper/manuscript/figures/`, keep all curve labels solely in `frameon=False` legends, keep captions `<= 5` typeset lines, and avoid repeating curve colors/styles in captions.

---

## 5. Per-Paper Layer (`WRITING_GUIDE.md`, `NOTATION.md`) & Wave 1 / Wave 2 Integration

### 5.1 Updates Needed in `paper/WRITING_GUIDE.md` & `paper/NOTATION.md`
- **`WRITING_GUIDE.md` (Allowed numbers & Project names, Rule 7.7):**
  - Add $Q = 10^4$ and Wave 2 viscosity values ($\alpha_0 = 0.03, 0.01$; $\alpha = 0.10, 0.03$) to Allowed numbers.
  - Add internal Wave 1 / Wave 2 identifiers to `## Project names (7.7)` so `check_manuscript.py` guards against accidental leaks: `prod1000_wave1_nu01`, `prod1000_wave2_visc_sweep`, `emri_w1_1k`, `emri_w2_visc`, `W1_`, `W2_`, `P1_`, `P2_`, `P3_`, `P4_`, `P5_`.
- **`NOTATION.md`:**
  - Add explicit entries for the secondary sink variables: $r_{\rm sink}$ (sink radius), $\Gamma_{\rm sink}$ (dimensionless sink rate in units of $\Omorb$), $\gamma_{\rm sink}(r_2)$ (radial sink profile), $w_s$ (quartic kernel), $\rho_{\rm floor,sink}$ (sink density floor), and $\Mdot_{\rm out}$ (outer-collar mass inflow rate).

### 5.2 Integrating Wave 1 (Completed 1000 Orbits) & Wave 2 (Ongoing Viscosity Sweep)
Once Wave 2 (`job 2496428`, currently at `591–640 / 1000` orbits) completes:
1. Promote the Wave 1 (`1000` orbits at $M/16$ with constant-$\Mdot_0$ feeding across $Q = 50, 100, 1000, 10^4, \infty$, including $Q=50, 100$ sinks and $Q=100$ $\alpha$-viscosity) and Wave 2 ($\alpha_0 = 0.03, 0.01$ const-$\nu$ vs. $\alpha = 0.10, 0.03$ Shakura--Sunyaev) results into a dedicated results section or expanded Secs. III–IV covering:
   - **Constant-$\Mdot_0$ outer feeding vs. decaying 200-orbit pilot**: show how steady outer supply locks $\Mdot_{\rm out}/\Mdot_0$ and brings $Q = 1000$ to negative Type-I inspiral ($\Tcut/\Gzero \approx -0.151$) at $\alpha_0 = 0.10$ by removing the initial radial slope bias.
   - **Viscosity-driven gap opening & migration sign reversal at $Q = 1000$**: lowering $\nu$ to $\alpha_0 = 0.03$ and $0.01$ opens a deep annular gap at $Q = 1000$ and flips $\Tcut/\Gzero$ from Type-I inspiral (`-0.16`) to positive outspiral (`+0.23` / `+0.19` through ~600 orbits).
   - **Preferential accretion $f_2$ hierarchy**: document the flat steady plateaus across viscosity magnitude and prescription ($Q = 100$: $f_2 \approx 0.934$ at $\alpha_0 = 0.01$ $\nu$, $0.845$ at $\alpha_0 = 0.03$ $\nu$ vs. $0.829$ at $\alpha = 0.03$ SS, and $0.575$ vs. $0.548$ at $\alpha_0 = 0.10$ in Wave 1; $Q = 50$: $f_2 \approx 0.872$ at $\alpha_0 = 0.03$ $\nu$, $0.741$ at $\alpha_0 = 0.10$ $\nu$, $0.719$ at $\alpha = 0.10$ SS), alongside the caveat that our sink drains conserved momentum at fixed local velocity rather than using a torque-free prescription.
2. Re-run `python3 ~/.gemini/config/skills/paper-writing/scripts/check_manuscript.py --main main.tex --compile` on Slurm after all manuscript edits and iterate until **`0 of 24 checks`** have hits and all figures/captions pass visual inspection.
