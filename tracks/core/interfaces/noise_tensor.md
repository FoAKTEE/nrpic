# Tensor (graviton) stochastic sources of inflation (`<scalar_field> noise_tensor`)

Interface text of release `core-v0.11` (branch `core/noise-tensor`, batch 47, decision
0057 item 5; merged into `core/nrpic` at 794cf797, source commit 01202bb7; record
`tracks/core/RELEASE-v0.11.md`). Source: `athenak/src/scalar_field/scalar_field_noise_tensor.cpp`
with hooks in the files of the scalar sources; Python: `python/nrpic/sf_tensor.py`.
Derivation and tests: `tracks/core/JOURNAL-noise-tensor.md`. Specification of Track E:
`tracks/E-stoch-inf/tensor/spec/SPEC.md` and `TESTS.md` (branch `track/E-stoch-inf`,
commit 1e4dafc80). Papers: P0 = arXiv:2401.08530 (section "Stochastic gravitons",
`Stochastic_Inflation.tex:734-781`), P1 = arXiv:2512.14649 (`PRD_v2.tex:375, 693`: the
tensor sources are named and not implemented there). Labels as in the journal.

## 1. What it is

Beside the scalar sources of `noise = mukhanov_sasaki` (`scalar_field.md` section 7,
`scalar_field_2.md`, `scalar_field_3.md`, `noise_level2.md`), the coarse-grained linear
graviton field enters the simulation: as a tensor part of the initial slice of `<problem>
id = stochastic` and as a source of the conformal trace-free extrinsic curvature in every
Runge-Kutta stage. Uniform periodic cubic mesh, one MPI rank, cards and processors. Off
when `noise_tensor` is absent or false: then no parameter is added, no stream is drawn
and every output has the bytes of `core-v0.10`.

## 2. Options (`<scalar_field>`; each is read only if the input has it)

| Option | Default | Meaning |
|---|---|---|
| `noise_tensor` | false | the tensor sector; needs `noise = mukhanov_sasaki` and a uniform mesh (otherwise the run stops with a message that names the option), and one MPI rank (on several ranks the scalar field itself stops the run, `scalar_field.cpp:68`, before the option is read) |
| `noise_tensor_mode_file` | required when on | text rows `|n|^2  Re h  Im h  Re dh/dtau  Im dh/dtau` for every shell of the mode set at the start, `#` comments; code units (section 4); written by `python/nrpic/sf_tensor.py` (`code_modes`, `write_mode_file`; driver `tracks/core/analysis/noise_tensor/make_modes.py`) |
| `noise_tensor_scale` | 1.0 | factor on the tensor mode functions, so on the slice and on the kick (amplitude scans, sign flips). 0: no tensor field is formed, the slice and the right-hand sides are untouched (the lockstep carries zeros) |
| `noise_kick_tensor` | true | false: the tensor part of the slice without the kick (control; the mode functions are still integrated) |
| `noise_tensor_mode_eq` | `shells` | `shells`: one mode function per shell with the continuum k = 2 pi |n|/L, as the scalar sources; `lattice`: one per wave vector with k^2 = the symbol of the centred second differences of the mesh, the operator Z4c applies to a transverse trace-free conformal metric (section 3.4) |
| `noise_tensor_modes_dump` | true with `shells`, false with `lattice` | record `<basename>.sf.NNNNN.tmodes` next to every dump (section 5) |
| `dump_tensor` | false | the five components `Thxx, Thxy, Thxz, Thyy, Thyz` of T^h_ij in the dumps (layout `NRSFDMP2`, after the scalar noise fields); T^h_zz = -T^h_xx - T^h_yy |
| (existing) `noise_mode_scale` | 1.0 | 0 with `noise_tensor`: a tensor-only run (scalar slice and kicks vanish) |
| (existing) `noise_kick_pi`, `noise_kick_k`, `noise_kick_a` | true | the scalar kicks; all false leaves the tensor kick alone on a slice with both sectors |
| (existing) `noise_projector` | `stencil` | also the wave vector of the polarisation tensors (section 3.2) |
| (existing) `noise_sigma`, `noise_sharpness`, `noise_nmax2`, `noise_level`, `noise_level2_background`, `noise_background_eq` | | window, mode set and background are those of the scalar sources |

## 3. Equations in the variables of the code

Conventions: G = c = 1, K = -3H, chi = (det gamma)^(-1/3), gt_ij = chi gamma_ij, At_ij =
chi (K_ij - gamma_ij K/3). A prime is the derivative in the proper time tau of the
background, d tau = alpha_b dt with alpha_b the box mean of the lapse.

### 3.1 Field and amplitudes

    h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_{s=+,x} eps^s_ij(n) h_n beta^s_n e^(i k_n.(x - x0)) ]

over the mode set of the scalar sources (hemisphere H: n_x > 0, or n_x = 0 and n_y > 0,
or n_x = n_y = 0 and n_z > 0; 0 < |n|^2 <= `noise_nmax2`; x0 the lower corner, cell
centres). beta^s_n = (z1 + i z2)/sqrt 2 with `(z1, z2) = rng::Normal2(key, 0)`,
`key = {seed, StochasticModeStream(dof), ModeEntity(n_x, n_y, n_z), 0}` and the named
degrees of freedom of `utils/rng_mesh.hpp` (twin: `python/nrpic/rng.py`):

| Name (C++ / Python) | dof | Draws |
|---|---|---|
| `kDofScalar` / `STOCHASTIC_DOF_SCALAR` | 0 | alpha_n of the curvature perturbation (unchanged) |
| `kDofTensorPlus` / `STOCHASTIC_DOF_TENSOR_PLUS` | 1 | beta^+_n |
| `kDofTensorCross` / `STOCHASTIC_DOF_TENSOR_CROSS` | 2 | beta^x_n |

One draw per mode serves the slice and the kicks; nothing of it is stored in a restart
file (the amplitudes are rebuilt from their keys). The scalar draws are the same with and
without the tensor sector.

### 3.2 Polarisation tensors

kappa = the wave vector of `noise_projector` (`stencil`: kappa_d = the symbol of the
centred first difference of the mesh at 2 pi n_d/N, `StencilWaveNumber`; `continuum`:
2 pi n_d/N), khat = kappa/|kappa|,

    e1 = (-kappa_y, kappa_x, 0)/sqrt(kappa_x^2 + kappa_y^2)     ((1, 0, 0) if n_x = n_y = 0)
    e2 = khat x e1
    eps^+_ij = e1_i e1_j - e2_i e2_j,     eps^x_ij = e1_i e2_j + e2_i e1_j

(Track E's rule, SPEC 6.2). Symmetric, trace-free, kappa_j eps^s_ij = 0, eps^s:eps^s' = 2
delta^ss'. The coefficient of -n is the complex conjugate of that of n. With the stencil
vector the centred divergence of every tensor field of this module vanishes to rounding.

### 3.3 Mode equation, window, source

    h'' + 3 H h' + (k^2/a^2) h = 0                       per mode function, complex
    dh/dt = alpha_b h',   dh'/dt = alpha_b (-3 H h' - (k^2/a^2) h)     as integrated
    W = (1 + tanh x)/2,   x = s ln(sigma a H/k)          the window of the scalar sources
    S_h = h W'' + (2 h' + 3 H h) W'
    T^h_ij(x) = L^(-3/2) sum 2 Re[ sum_s eps^s_ij S_h beta^s_n e^(i k.(x - x0)) ]
    d_t At_ij += -(1/2) alpha_b T^h_ij                   the only source

(P0:744-776 with the a^-2 that P0:752 drops and one complex conjugate; derivation in the
journal, entry 1: with no source in the metric equation the mesh field obeys gt_ij -
delta_ij = W h and At_ij = -(1/2)(W h)' at first order.) The mode functions are part of
the lockstep data of the scalar sources (same low-storage Runge-Kutta stages, data of
the stage time), behind them: four numbers per mode function. The kick is added to the
right-hand side of Z4c after `Z4c::CalcRHS` in the task `SF_Kick`, before the scalar
kick. gt_ij, chi, Khat, Theta, Gam^i, phi, Pi and the gauge have no tensor source. The
algebraic constraints (unit determinant, trace-free At) are those Z4c enforces at the end
of every step; the kick field is trace-free with respect to delta_ij.

H, a, eps1, eps2 are those of the background of the scalar kicks: `noise_level = 0` the
Friedmann lockstep (`noise_background_eq`), `1` the box means. **Level 2**: the papers
give no tensor prescription with local coefficients; the tensor sector then runs with
uniform coefficients from the background of `noise_level2_background` (box means by
default, `friedmann`). A spin-2 mode equation with local coefficients on the mesh is not
implemented. With `noise_mode_eq = mesh` the scalar path is unchanged and the tensor
sector follows `noise_tensor_mode_eq`.

Any lapse with a homogeneous background part can be used (as for the scalar sources,
`scalar_field_3.md`): the lockstep runs in the proper time of the background and the
kick carries alpha_b.

### 3.4 `noise_tensor_mode_eq = lattice`

At first order Z4c evolves a transverse trace-free gt_ij with -(1/2) gt^cd d_c d_d gt_ij,
second differences on the diagonal (`z4c_calcrhs.cpp:358, 444`); Gam^i stays zero. With
k^2 -> qq^2(n) = sum_a StencilSecondSymbol(2 pi n_a/N)/dx^2 per wave vector (start values
of the mode's shell, window with the continuum k of the shell) source and mesh field
obey the same discrete equation, and the mesh field equals W h_n up to the time
integration. With `shells` the mesh field differs from W h_q by the dispersion of the
stencil, largest at the top shells (1.8 per cent in k^2 at k dx = pi/2). The lockstep
then holds 4 numbers per wave vector (2.2e6 for `noise_nmax2 = 4096`).

### 3.5 Initial slice (`<problem> id = stochastic`)

After the scalar slice, on the active cells: gt_ij = (delta_ij + H_ij) det^(-1/3) with
H_ij the field of W h at t* (of h with `slice_window = false`); At_ij += -(1/2) B_ij,
B the field of W' h + W h' (of h'), then the trace with respect to gt removed; in
`Startup`, where the ghost cells exist, Gam^i = -D_j gt^ij with the centred first
difference of the mesh (second order in the amplitude) and an exchange of the ghost
cells of the spacetime variables. chi, Khat, phi, Pi are not touched.

## 4. Units and normalisation

Code units of the stochastic decks: G = 1, time and length in 1/H*, a* = 1. Each
polarisation is sqrt 2/Mpl times a canonical massless field: h_k = sqrt 2 v_k/(a Mpl), v
-> e^(-i k eta)/sqrt(2k), P_t = (2 k^3/pi^2)|h_k|^2 -> 2 H^2/(pi^2 Mpl^2). The code never
sees Mpl: the mode file holds h_q(code) = H*^(3/2) h_q(Mpl = 1) and dh/dtau(code) =
H*^(3/2) (H/H*) dh/dN at t*. Box variance of a realisation:

    <h_ij h_ij>_box = 4 L^-3 sum_{n in H} |W h_n|^2 (|beta^+_n|^2 + |beta^x_n|^2),   expectation 8 L^-3 sum_H |W h_n|^2 .

A mode function is defined up to a constant phase per shell; two mode files agree when
|h| and h'/h agree.

## 5. Outputs added when the option is on

| File | Content |
|---|---|
| `<basename>.sf.NNNNN.tmodes` (text, next to every dump; `noise_tensor_modes_dump`) | header: time, lockstep time, mode equation, scale; H, a, eps1, eps2, kick factor; rows per mode function: `|n|^2` (shells) or `n_x n_y n_z` (lattice, order of the mode set), Re h, Im h, Re h', Im h', Re and Im of S_h L^(-3/2), W, W', k^2 |
| `<basename>.sf.tens.hst` (text, with the records of `.sf.hst`) | [1] time [2] cycle [3] box mean of gtTF_ij gtTF_ij (gt minus a third of its delta-trace) [4] box mean of At_ij At_ij (delta-contracted) [5], [6] the sums of section 4 for this realisation's linear field and for -(1/2)(W h)' [7], [8] their expectations [9..12] linear P_t = (2 k^3/pi^2)|W h|^2 of four shells (first, next to nmax2/16, nmax2/4, last; named in the header) [13] lockstep time. In a tensor-only run [3] = [5] and [4] = [6] at first order |
| dumps (`dump_tensor`) | `Thxx .. Thyz` |
| restart side file `<rst>.sf` | the lockstep data are longer by four numbers per mode function; a restart file written without the option cannot be continued with it (the run stops: the stochastic sources do not match) |

The scalar records (`.sf.hst`, `.sf.con.hst`, `.modes`, dumps without `dump_tensor`)
keep their layout.

The sign of `eps2` in the `.tmodes` header (added 2026-12-02 at Track E's request, inbox 52):
it is eps2 = -d ln eps1/dN, the convention of the scalar sources' background
(`ScalarField::NoiseBackground` in `scalar_field_noise.cpp`: eps2 = 6 + 2 V'/(H Pi_b) -
2 eps1; with several fields, core-v0.12, the same with sum_I V_I' Pi_I and sum_I Pi_I^2 in
`scalar_field_multi.cpp`), printed from the background of the stage, not +d ln eps1/dN. A reader who rebuilds S_h from the header with the
other sign gets a wrong source (Track E's G2T verifier did: 2.2e-4 instead of 9.0e-16
against the record; run E-20261201-212203-22d634c). Harmless for the code, a trap for a
reader.

## 6. Extraction (`python/nrpic/sf_tensor.py`)

- `dump_tensors(dump)`: (gt_ij - delta_ij, At_ij) of a dump with `dump_metric = true`.
- `tt_modes(fields, n)`: per hemisphere mode the coefficients c^+_n, c^x_n = eps^s_ij
  X_ij(n)/2 (convention of section 3.1), the total sum_ij |X_ij|^2 and the remainder
  that is not transverse-traceless (trace, longitudinal and vector parts).
- `tt_power(fields, L)`: all wave vectors of the mesh; per shell the dimensionless
  spectra Delta = k^3/(2 pi^2) L^3 <.> of plus, cross, TT (2 plus + 2 cross), total and
  remainder, and the box variances with their sum rule. The integral of the TT spectrum
  over ln k is <h_ij h_ij>. Applied to a scalar-only run it reads the scalar-induced TT
  part of gt_ij and At_ij (second order, in the gauge of the run, above the first-order
  leakage of the stencil mismatch only at low shells; Track E's audit, section 4).
- `polarisation`, `wave_vector`, `second_symbol`, `amplitudes`, `synthesise`: the twin
  of the lattice conventions; `mode_functions`, `code_modes`, `write_mode_file`: the mode
  file; `reference`: SciPy integration of background and mode functions.
- In-run: `<basename>.sf.tens.hst` (section 5); the power per shell on the mesh is not
  computed in the run.

## 7. What is tested (processors; the card build in section 7.1)

Runs of `tracks/core/analysis/noise_tensor/` (32^3 cells, `noise_nmax2 = 64`, 1054 modes,
quadratic deck unless said); predictions and outcomes with the failed predictions:
`tracks/core/JOURNAL-noise-tensor.md`, entries 2 to 5. Figures: `analysis/noise_tensor/
fig/`. "e" = rms over modes and polarisations of the difference between the TT
coefficients of gt_ij on the mesh and L^(-3/2) W h beta of the run's own record, over
the rms of the latter.

| Statement | Evidence |
|---|---|
| Option absent: the bytes of `core-v0.10` | run core-20261201-134705-01202bb: 75 of 75 items of `analysis/release/regress_v04.py` identical; runs core-20261201-135519-fe2061b, core-20261201-140040-f9e5cf1, core-20261201-140129-8fa2dbc: 180 output files of ten scalar-field decks and four continued runs identical (`flrw_dust_field` not run: it needs a particle file) |
| `noise_tensor = true` with `noise_tensor_scale = 0`: the scalar outputs of the run without the option | run core-20261201-133628-edb953a (T0b): 16 of 16 files identical (history, constraint record, 7 dumps, 7 mode records); the option adds `.tmodes` and `.sf.tens.hst` |
| Scalar draws and scalar fields unchanged by the tensor sector | same run (T5): phi, Pi, chi, K at t = 0 and the six scalar noise fields at 7 dumps identical bits, `.modes` records identical; at t = 6 phi differs by 3.7e-7 of the rms of its perturbation (even part 2.5e-8), R^NR per mode by 9.4e-7 |
| Slice and kick field are the stated ones | same run (T1): At_ij within 3.4e-15 and T^h_ij within 2.5e-15 of their rms against the Python synthesis (own basis rule, own draws, record); gt_ij within 4.4e-16 absolute (5.0e-10 of the rms of h: rounding of a number near one) |
| Polarisation tensors, extraction | run core-20261201-133623-bba6f13: identities within 2.9e-15 for 548958 modes and four stencils; TT amplitudes of analytic fields recovered to 3.0e-15, a field without TT part has 1.2e-32 of its power in the TT part, sum rules 2.2e-16 |
| Mode file, normalisation with the Planck mass | runs core-20261201-133130-931d084, core-20261201-133625-7e352d2: exact de Sitter to 2.5e-11; r of the mode functions = 0.9828 to 0.9836 of 16 eps1 at crossing (quadratic); P_t = 0.989 to 0.996 of 2 H^2/pi^2 at crossing (both cases); against Track E's independent files |h| and h'/h within 2.6e-7 and 6.2e-7 (quadratic), 8.2e-6 and 3.3e-5 (inflection; the references start the modes at different times) |
| Linear regime, tensor only: the mesh follows W h | T2: `lattice` e at most 2.3e-5 during entry and 2.5e-6 from t = 2.5 on at Courant 0.25, falling by 14 to 17 on halving the step while the modes enter; `shells` 2.9e-4 at the end (dispersion of the top shells), 7.6e-6 for |n|^2 <= 16; lockstep h against SciPy 1.6e-4 at Courant 0.25, falling by 16.0. Run core-20261201-141852-08d810e (F): at scale 1e-3 the end value falls by 13.5 on halving (2.48e-6 to 1.84e-7); at scale 1 it ends on 6.2e-7, a floor of second order in the amplitude |
| Power on the mesh, sampling | T10: mesh <gtTF gtTF> over the realisation's own sum within 6e-6 (`lattice`) and 1.8e-4 (`shells`) after t = 1; realisation 0.84 sampling standard deviations above the expectation; linear P_t of the four recorded shells 1.81e-11 to 1.73e-11 (2 (H*/Mpl)^2/pi^2 = 1.82e-11) |
| Constraints | T3 (runs at scale 1, -1, 1/2, -1/2, 0; dumps at equal times): the odd part of M_i is a rounding floor that does not depend on the amplitude (1.5e-8 of rms(At)/dx at most at scale 1, 3.9e-11 at t = 0; Track E: absolute rms 6.5e-16 to 2.3e-14 on 32^3, the same within a factor 1.76 at s = 1 and s = 1e-3, so relative values 760 to 1240 times larger at s = 1e-3, and 4.7 to 6.4 times larger on 64^3 than on 32^3: runs E-20261201-155447-30e43bd, E-20261201-154640-665bb5f, E-20261201-162901-79228c8 of `tensor/check/CHECK.md` on `track/E-stoch-inf`); with `noise_projector = continuum` 1.5e-6 rising to 1e-2 (a first-order term); odd part of H equals chi_b IFFT[sum_a (kappa_a^2 - qq_a^2) gt_aa] within 6.3e-4 from t = 1 on (within 3.6e-14 absolute before); even parts at half amplitude 0.248 to 0.251 (H) and 0.2500 to 0.2503 (M) of those at full amplitude |
| Unit determinant, trace-free, transverse | T4: |det gt - 1| <= 1.3e-15, |gt^ij At_ij| <= 6.2e-16 max|At|, non-TT part of the odd part of gt 1.9e-16 of its power |
| Order in the step | T6 (scalar + tensor, Courant 0.25, 0.125, 0.0625, t = 4): differences of the tensor coefficients fall by 16.09 (order 4.01) |
| Exact restart | T7: straight run to t = 3 against the run continued from the restart file of cycle 30: 15 of 15 files identical (dumps, `.modes`, `.tmodes`, tails of the three records) |
| Tensor-to-scalar ratio of the quadratic deck | T8 (32^3, t = 6): mesh Delta[h^TT]/Delta[R^NR] per shell over the realisation's linear ratio within 1.8e-6 for |n|^2 <= 16 and 4e-4 for all 54 shells; lockstep ratio 0.175 to 0.183 = 0.9828 to 0.9836 of 16 eps1 at crossing |
| Inflection deck with both sectors | T9 (32^3, t = 10.43, against the scalar-only twin): runs to the end; tensor e 2.9e-4 at the end (7.6e-6 for |n|^2 <= 16); phi moved by at most 1.4e-6 of the rms of its perturbation; <|M|/[M]> up to 2.05 times and <|H|/[H]> up to 7.8 times the twin's (section 8) |
| Lapse that is not geodesic | G (`lapse_harmonic = 0.05`, alpha_b reaches 1.62 at t = 2.6, tensor only, `lattice`): e at most 3.8e-5, as with alpha = 1 |
| Levels 1 and 2 | L (scalar + tensor, `lattice`, t = 2): both run, e at most 2.8e-5 |
| MeshBlock division | B: one MeshBlock against eight: gt_ij and At_ij identical bits at t = 0 and t = 2 |
| TT reading of a scalar-only run | run core-20261201-143333-24eee53 (dumps of the scalar-only run of the battery): TT share of the power of gt_ij - delta_ij 2.5e-12 (t = 1) to 1.2e-9 (t = 6) with the stencil vector, at most 3 times that with the continuum vector; TT spectrum 5e-25 at the low shells, 4.4e9 or more below the spectrum of the run with tensor sources. Not established whether it is the scalar-induced field or discretisation (amplitude and resolution pairs not run) |
| Cost on a processor | 32^3, 122 steps: 335.5 s with both sectors against 331.7 s scalar only (one core, with dumps) |

### 7.1 Card build (release check q0136 and Track E's q0137)

Card run core-20261201-173333-701937c (queue q0136, Slurm job 6012, 6 min 19 s, list
`analysis/noise_tensor/card.list`, executable `scratch/core/exe/core_noise-tensor/
athena_gpu` = `core_nrpic_v11/athena_gpu`), read by core-20261201-195530-2e8ab13
(`t_card.py`); the constraint-record clause tested further by core-20261201-200454-5d71333,
core-20261201-200725-b0bd9df and core-20261201-201357-0d36ff3 (`analysis/b50/k1_con.py`).
Prediction K: `JOURNAL-noise-tensor.md` entry 3; judgement: `JOURNAL.md`, batch 50.

| Statement | Evidence |
|---|---|
| Card against processor, tensor only (`lattice`, 32^3, t = 6) | TT coefficients of gt per dump equal within 1.03e-10 rms relative (13 dumps); mesh against lockstep e on the card 2.3253981e-5 against 2.3253982e-5 on the processor. The constraint records differ by 5.5e-6 (<|H|/[H]>) and 2.5e-3 (<|M|/[M]>, at t = 5.7, where the record sits a few times above its rounding floor); a processor run whose step differs by 1e-12 differs from the processor by 2.4e-4 and 0.39 in the same records, so the card lies inside the processor's own spread. The clause "within 1e-6" of prediction K failed as written |
| Scale 0 on the card | 16 of 16 files of the scalar field byte-identical to the run without the option |
| Quadratic deck at 128^3 (`noise_nmax2 = 1024`, 854 shells, both sectors, t = 8.44) | mesh Delta[h^TT]/Delta[R^NR] over the realisation's linear ratio 0.999992 to 1.0000096 for |n|^2 <= 256 (0.99952 to 1.00062 over all shells); lockstep ratio 0.9822 to 0.9836 of 16 eps1 at crossing; tensor e 2.5e-4 at the end (5.4e-6 for |n|^2 <= 256) |
| Inflection deck at 128^3 against its scalar-only twin (t = 10.43) | both run to the end; tensor e 2.5e-4; phi moved by 6.2e-7 of the rms of its perturbation; <|H|/[H]> up to 28.9 and <|M|/[M]> up to 9.2 times the twin's (section 8); cost of the tensor sector: 13.60e6 against 14.54e6 zone-cycles per second (factor 1.07) on one A100 |
| Track E's own card run (witness) | run E-20261201-153921-9bc2b1f (q0137, same executable), read by E-20261201-185141-cfbc687 (`stage/G2T/CHECK_VERDICTS.md`): T8(a) lattice reference 7.1e-6 rms for |n|^2 <= 256, T8(c) median r/(16 eps1) = 0.9849, T9(b) scalar spectrum within 1.2e-6 per shell: held; T8(b) 7 of 854 shells beyond 3 sigma (Track E predicted about 2) and T9(c) (factor 1.5 on the constraint records) failed as written |
| Options exercised by Track E's processor check | `noise_kick_tensor = false` (t = 0 dump byte-identical, mesh within 1.5e-6 of a no-kick reference), `nghost` 2 and 3, `noise_background_eq = evolved` (tensor sector): held (run E-20261201-154640-665bb5f) |

## 8. Properties a user should know

- **The Hamiltonian-constraint diagnostic has a first-order term with tensors.**
  `Z4c::ADMConstraints` takes mixed second derivatives as products of first differences
  and diagonal ones as second differences, so a field transverse to the stencil vector
  leaves R_lin = sum_a (kappa_a^2 - qq_a^2) h_aa (test T3: measured equal to this
  within 6.3e-4). It is a truncation error of the diagnostic (sixth order at fixed k, 11
  per cent of k^2 h at k dx = pi/2 on an axis), not of the evolution: Z4c's own Ricci
  scalar has no such term and Theta is not sourced by it. In `.sf.con.hst` it lifts
  <|H|/[H]> where the scalar part is at its second-order level (inflection deck: up to
  7.8 times the scalar-only record, at values of 1e-12 to 1e-13).
- **Second-order terms.** <|M|/[M]> of a run with both sectors is up to twice the
  scalar-only one early on (tensor and scalar amplitudes are comparable there, r = 0.18);
  the tensor-only even parts scale with the square of the amplitude (T3).
- **With `shells` the mesh field is not W h_q at the top shells**: the mesh evolves with
  the stencil k^2 (2.9e-4 rms on 32^3 with k_max/dk = 8); `lattice` removes it.
- A mode file fixes the mode functions up to a constant phase per shell; realisations
  agree cell by cell only between runs that read the same file.

## 9. Not done, not tested

- A tensor mode equation with local coefficients (level 2): not implemented; at
  `noise_level = 2` the tensor sector runs with uniform coefficients (neither paper gives a
  tensor equation with local ones).
- Refined meshes and several MPI ranks: the option stops (uniform-mesh message of this
  module: not exercised by a run; ranks: the scalar field's own stop).
- Not exercised by a run of core: `noise_kick_tensor = false`, `noise_background_eq =
  evolved` and `nghost` 2 and 3 (Track E's check ran them: section 7.1). Not exercised by
  any run: `<problem> slice_window = false` with tensors, `noise_level2_background =
  friedmann` with tensors, the tensor sector with `noise_level = 2` beyond t = 2.
- `noise_kick_tensor = false` gives a tensor initial slice without later kicks (the mode
  functions are still integrated for the record): the set-up of lattice work that puts all
  tensor modes into the initial data, which Track E's comparison needs (decision 0060 item
  6).
- The scalar-induced tensor power: one scalar-only run was read (section 7); its
  separation from discretisation effects (amplitude pair, resolution pair) is not done.
- The power per shell on the mesh inside the run.
