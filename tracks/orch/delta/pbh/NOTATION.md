# Notation: Primordial black holes from inflation in full general relativity

The notation dictionary of the PRX manuscript `note/main.tex` (3.6, 3.7). Outside the manuscript
directory (7.1). Only macros defined in the manuscript preamble; no new packages.

## Symbols

| Symbol | Macro | Definition | First defined |
|---|---|---|---|
| $N$ | | number of e-folds, $\dd N = H\dd t$ | Sec. II |
| $\epsilon_1$, $\eta_H$ | | Hubble-flow parameters, $\epsilon_1=-\dot H/H^2$, $\eta_H = -\ddot\phi/(H\dot\phi)$ | Sec. II |
| $\zeta$ | | curvature perturbation: the perturbation of the local number of e-folds to a uniform-density (here uniform-field) surface | Sec. II |
| $\zeta_{\rm g}$ | | its Gaussian (linear) part | Sec. II |
| $\Pz(k)$ | `\Pz` | dimensionless power spectrum of the curvature perturbation | Sec. II |
| $P_{\max}$ | | peak value of the tree-level $\Pz$ | Sec. II |
| $k_{\rm p}$ | | wave number of the peak | Sec. II |
| $\mathcal{C}(r)$ | | compaction function | Sec. II |
| $\Cl$ | `\Cl` | linear part of the compaction function, $-\tfrac43 r\zeta'$ | Sec. II |
| $\Cbar$ | `\Cbar` | volume average of $\Cl$ inside $r$ | Sec. II |
| $r_{\rm m}$ | | radius of the maximum of $\mathcal C$ | Sec. II |
| $\beta$ | | mass fraction of black holes at formation | Sec. II |
| $f_{\rm NL}$, $g_{\rm NL}$, $\tau_{\rm NL}$ | `\fnl` | local non-Gaussianity parameters | Sec. IV |
| $\nu$ | | linear compaction of a patch in units of its standard deviation | App. B |
| $\chi$ | | conformal factor of the spatial metric, $\gamma_{ij}=\tilde\gamma_{ij}/\chi$ | App. A |
| $\delta\phi$ | | field perturbation on the simulation slice | Sec. IV |

## Named results

| Name | What it is | Where |
|---|---|---|
| the separate-universe map | $\zeta = -2\ln(1-\zeta_{\rm g}/2)$, exact for Case I after the first transition | Sec. IV, App. C |
| the exact sampling weight | the translation-mixture weight of a conditioned realization | App. B |
| the ladder | the sequence Gaussian, Edgeworth in $f_{\rm NL}$, Edgeworth with $g_{\rm NL}$ and one loop, the quadratic map, the cubic map, the separate-universe map to all orders, numerical relativity | Sec. V |
| the averaged criterion | collapse when the volume-averaged compaction inside $r_{\rm m}$ exceeds $2/5$ | Sec. VI |

## Preamble macros

| Macro | Meaning |
|---|---|
| `\Pz` | $\mathcal P_\zeta$ |
| `\Cl` | $\mathcal C_{\rm l}$ |
| `\Cbar` | $\bar{\mathcal C}_{\rm l}$ (never with a further subscript: write the subscript out) |
| `\fnl` | $f_{\rm NL}$ |
| `\dd` | the differential, for every differential |
| `\Mpl` | reduced Planck mass |
| `\tbd` | red placeholder for a result not yet obtained (removed before submission) |

## Renames

| Old | New | Reason |
|---|---|---|
| model M1 | Case I | literature name; M1 is a project label |
| R0-R4 | named orders (Gaussian, ..., separate-universe map) | project labels |
| member | realization | expert dictionary |

## Overlaps kept on purpose

| Symbol | Meanings | Why they stay apart in the text |
|---|---|---|
| $\sigma$ | standard deviation of $\Cbar$; of $\zeta$ | always subscripted ($\sigma_\zeta$) when it is the curvature perturbation |
