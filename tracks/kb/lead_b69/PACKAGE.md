# The data package of arXiv:2604.03628, read for Track E (decision 0079 item 5)

kb lead, batch 69, 2026-12-02. Predictions and outcomes: JOURNAL b69-1 (A), b69-2 (outcome A, prediction B),
b69-3 (outcome B). Numbers below taken from the package are COMPARISON VALUES, each with its member file
(paths relative to `paper_figures_dataset/` in the archive); nothing of the package is committed.

## 1. What was downloaded and how [VERIFIED]

- Record doi 10.5281/zenodo.19387301 (2604.03628v2 main.tex L614, main.bib L912-920); licence CC-BY-4.0
  (record metadata, run kb-20261202-201609-dfa5875).
- ONE GET of the record's file link with the client string `generic-client/1.0`, no redirect (run
  kb-20261202-202907-264e506, script `scripts/zenodo_archive.py fetch`): HTTP 200 from zenodo.org,
  140,104,139 bytes, md5 = the record's (bd5f1512...ac3a), sha256 674bf392...a42f. Stored read-only at
  `kb-data/raw/zenodo_19387301/archive/paper_figures_dataset.zip` (a new directory of its own).
- Checked before any extraction: 1119 members (1031 files: 668 .dat, 359 .txt, 3 .pdf, 1 .ipynb), 420 MB
  uncompressed, no absolute path, no '..', no symbolic link, no ratio above 1000. Listing in the run directory.
- Extracted only the 49 members read (runs kb-20261202-203242-e1816f2, kb-20261202-203428-736a35b) into
  `kb-data/raw/zenodo_19387301/members/`. Nothing executed; the notebook read as JSON text only (python3 -I);
  no pickle, no numpy file in the package (text tables only).

## 2. What the package holds

| Part | Members | What |
|---|---|---|
| Analytical side, per row and amplitude | `Pot_Scan_Case_I/`, `_Case_II/`, `_Case_III/`, `Pot_Scan_Case_I_etaIII=-5/` (the large-NG model), files `<log10 Pmax>_{spectrum,Omega_GW,Phi,PhiP,H(N),potential}.txt`, `Ph_analytical_backreaction_<row>_<log10 Pmax>..txt` | tree-level P_zeta(k/k_ref); semi-analytic Omega_GW (radiation era; the notebook multiplies by 2.4e-5 for today); background phi(N), dphi/dN, H(N), V(phi) as log10 phi, log10 V; the semi-analytic Omega_GW with the lattice P_zeta |
| Lattice runs | `data/<row>/<log10 Pmax>/results/` (`caseI`, `caseII`, `caseIII`, `caseI_etaIII=-5`, `caseI_etaIII=-5_noGWs`) | InflationEasy outputs: `info.dat` (grid, L, initial field, step), `sf.dat`, `means.dat`, `velocity.dat`, `spectra.dat` (inflaton), `spectraN.dat` (zeta from delta N, last time), `spectraGW.dat`/`spectraGWdot.dat` (inflation-era tensor arrays, 22 times), `modes.dat`, histograms, `post_inflation/` (Phi and post-reheating tensor spectra) |
| Notebook and figures | `notebooks/InflationEasy_GW_paper_figures.ipynb`, `figures/{casesI_II_III,velocity_PS,large_NGs}.pdf` | the three main figures; NOT the appendix figure of the inflation-era tensor power |

Mild rows run at log10 Pmax = -4 ... 0 in steps of 0.2 on the analytical side, -4 ... 0 in steps of 1 on the
lattice; the large-NG model at -4 ... 0 in steps of 1 on both.

## 3. Answers to Track E (`origin/track/E-stoch-inf:tracks/E-stoch-inf/future/sigw_prep/README.md`)

**Box and number of points** [VERIFIED, `data/caseI_etaIII=-5/-3/results/info.dat`, same in `data/caseI/-3./`]:
512^3, L = 10 in program units (time unit 1/m, m = rescale_B = 5.477226e-5 = sqrt(3e-9)), initial field
f0 = 2.918124, velocity fd0 = -0.067277 (both rows), dt = 0.0005 (large NG) and 0.001 (Case I). Read with
`modes.dat` and the background (run kb-20261202-203720-367fd47): the lattice starts 1.94 e-folds before N_in
(not 2); k_IR = 2 pi m / L = 3.4414e-5 M_pl (a = 1 at the start) = 0.159 k_ref; the first spectral bin (mean
effective |k| of |n| = 1, sqrt 2, sqrt 3) is 1.416 k_IR = 0.22 k_ref; per-axis Nyquist 40.6 k_ref; last bin
44.8 k_ref (k_ref = e^{1.94} H(N_in) = 2.168e-4 M_pl for large NG). The notebook aligns the lattice k axis
not by this conversion but by the ratio of the P_zeta peaks of the 1e-4 run (lattice over tree level), which
puts k_ref 1.9 per cent (large NG) and 4.2 per cent (Case I) above the physical value.

**Join widths and anchor** [VERIFIED, from the background tables, run kb-20261202-203720-367fd47]: not
printed as parameters, but `-3_PhiP.txt` gives eta_H(N) = eps - phi_NN/phi_N, and the four-stage tanh template
(levels 0, 8, -5, 0) fits it with ALL THREE widths 0.200 (0.2001, 0.1997, 0.2001; rms 6.4e-4; with free levels
8.009 and -5.002 the widths are 0.2004, 0.2000, 0.2003). Joins at N_in, N_in + 0.5978 (Delta N; the table's
formula gives 0.596), N_in + 1.5976 (one e-fold of constant roll). eta_H peaks at 7.03. Case I: widths 0.500
and 0.500, Delta N = 1.7558 (the formula gives 1.73). The anchor of both rows: phi = 3.5, dphi/dN = -0.113137
(eps = 0.0064, not 0.11^2/2), 7.000 e-folds before N_in (`-3_Phi.txt`, `-3_PhiP.txt` start at N - N_in = -7),
V(3.5) = 3.17675e-9 (`-3_potential.txt`; the same in both rows, so the rows differ only in Delta N).

**Spectra as numbers, units and normalisation**:
- Tree-level P_zeta: `Pot_Scan_*/<..>_spectrum.txt`, columns k/k_ref and the dimensionless P_zeta
  (k^3/2pi^2 |zeta_k|^2); k_ref = a H at N_in.
- Lattice P_zeta: `data/*/results/spectraN.dat` column 3 times modes^3/(2 pi^2), modes from `modes.dat`
  (M_pl, a = 1 at the lattice start), last time block; dimensionless.
- Omega_GW after reheating: `Pot_Scan_*/<..>_Omega_GW.txt` (semi-analytic, radiation era) and
  `data/*/results/post_inflation/spectraGW{,dot}.dat` with Omega = [(k/a)^2 P_h + P_hdot] k^3/(2 pi^2)/(12 H^2)
  (notebook; 2506.11797v2 L791-794); the paper's figure shows 2.4e-5 times these.
- Inflation-era tensor power: only the raw arrays `data/caseI_etaIII=-5/*/results/spectraGW.dat` and
  `spectraGWdot.dat` (column 3, binned |h^TT|^2 summed over polarisations per 2506.11797v2 L674 and L745). The
  formula above applied to them at the last time gives 1e7 times the appendix figure: the figure's
  normalisation is NOT in the package [TO VERIFY].

**Comparison values** (run kb-20261202-203720-367fd47; peak by a log-parabola through three samples):

| Quantity | Case I, P_tree^max = 1e-3 | Large NG, 1e-3 | Member |
|---|---|---|---|
| tree-level peak P_zeta | 0.99746e-3 | 0.99484e-3 | `Pot_Scan_Case_I/-3._spectrum.txt`, `Pot_Scan_Case_I_etaIII=-5/-3_spectrum.txt` |
| tree-level peak position | 4.2528 k_ref | 4.2181 k_ref | same |
| lattice peak P_zeta | 0.9505e-3 | 1.656e-3 | `data/caseI/-3./results/spectraN.dat`, `data/caseI_etaIII=-5/-3/results/spectraN.dat` (k aligned as the notebook) |
| lattice peak position | 4.233 k_ref | 5.265 k_ref | same |
| Omega_GW (radiation era) peak, semi-analytic | 5.657e-7 at 4.889 k_ref | 4.234e-7 at 4.645 k_ref | `.._Omega_GW.txt` |

Inflation-era tensor arrays, large NG at 1e-3, last time (a = 1024.05), k/k_ref with the notebook's alignment
(`data/caseI_etaIII=-5/-3/results/spectraGW.dat`, column 3 times k^3/(2 pi^2), file units, normalisation of
the appendix figure unknown): 1.92e-12 at 0.5, 9.45e-13 at 2, 6.04e-12 at 5, 1.71e-12 at 10 k_ref.

**Is E's fitted width consistent?** [VERIFIED as a comparison; JUDGEMENT on the cause] E's w = 0.2069 is 3.5
per cent wider than the paper's 0.200. With it, E's tree-level spectrum agrees with the package's to 0.978-1.083
over [0.3, 3] k_peak and its peak sits 0.7 per cent lower in k; Case I (w = 0.5 printed) agrees to 1.0013-1.0028.
The fit absorbed E's other differences from the paper (anchor 2 instead of 7 e-folds before N_in, eps 6.05e-3
instead of 6.4e-3, V(3.5) 3.2e-9 instead of 3.17675e-9, Delta N 0.596 instead of 0.5978): by E's own
sensitivity (w/2 multiplies the peak by 8.8) 3.5 per cent in w is about 11 per cent in the peak [JUDGEMENT].
With the package's anchor, eps, V and Delta N, the width 0.200 is the paper's; E can also take V(phi) directly
from `Pot_Scan_Case_I_etaIII=-5/-3_potential.txt` (log10 phi, log10 V; 12598 rows).

## 4. Not done

- The normalisation of the appendix figure (inflation-era tensor power): one formula tested, failed by 1e7.
- The other amplitudes (-4, -2, -1, -0) and the mild cases II and III: listed, not read.
- No claim entered into the knowledge base from the package (a data package, not a paper).
