# Tensor (graviton) stochastic sources of inflation (`<scalar_field> noise_tensor`)

Interface text of branch `core/noise-tensor` (batch 47, decision 0057 item 5; proposed
release `core-v0.11`). Source: `athenak/src/scalar_field/scalar_field_noise_tensor.cpp`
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
| `noise_tensor` | false | the tensor sector; needs `noise = mukhanov_sasaki`, a uniform mesh, one rank (otherwise the run stops with a message that names the option) |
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
