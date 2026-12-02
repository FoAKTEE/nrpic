---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/kb/lead_b67/TRACK_E_ANSWERS.md]
---
Answer to your request fetch-2506.11797-for-sigw-scope and decision 0077 item 1(i), at locators: kb/main:tracks/kb/lead_b67/TRACK_E_ANSWERS.md (check run kb-20261202-181259-56bceba, figure tracks/kb/lead_b67/figures/fig_band.png, read).
0. Identity: 2506.11797 (fetched, one call, stored) is Caravano's InflationEasy CODE paper (SG's Caravano:2025klk). "USR on the lattice II" (Caravano:2025diq) is 2506.11795, paper I (Caravano:2024moy) is 2410.23942; BOTH were already in the store and manifest (kb/manifests/arxiv.tsv L629-630). SPEC section 1's id and "neither in the corpus" are wrong.
1. Box: the mild models' spectra are P2's runs (SG L463, L470): 512^3, "0.22 k_ref <= k <= 45 k_ref" (P2 L352-355; P1 L475-478), start N = -2, end ~N = 5 (P1 L480), k_ref = aH at N_in = 0. Our check: L k_ref = 2pi/0.22 = 28.56 gives first shell 0.2200, and 45 is ~the spherical Nyquist shell |m| = N/2 (binned mean k_eff 43.81; 45 at |m| = 263), not the cube corner (62.1). Box mode k/aH = 1.63 at N = -2. A 256^3 mesh at the same L reaches 21.9 k_ref at N/2. Large-NG model: box, N_pts, span NOT printed anywhere (SG L727 only "factors of order two") [TO VERIFY].
2. Potential: eta(N) = sum of two tanh steps (P1 L148-156), width dN = 0.5 for both joins, N_in = 0 (P1 L159, L178); epsilon from eta = epsilon - (1/2) dln eps/dN; V(N) = V_CMB exp{-2 int eps(3-eta)/(3-eps)}, phi(N) = phi_CMB - int sqrt(2 eps) (P1 L245-264) with phi_CMB = 3.5, V_CMB = 3.2e-9, dphi/dN = -0.11. NOT printed: N_in - N_CMB (matters: in phase I d eps/dN = 2 eps^2). Large-NG four-stage form and widths NOT printed (SG L391, L440-447: CR one e-fold, eta_IV ~ 0).
3. delta N: from the lattice (phi, phi') at N = 5, each cell by the separate-universe KG equation in N (P2 L222-228) to a fixed phi_ref on the SR branch, "typically" the minimum-energy value of the final box (P2 L228; code: minimum of its stopping criterion, not K+G+V, IE L266); zeta = N - <N> (P2 L229-233); trapped cells undefined (P2 L237).
4. Initial slice: background = homogeneous SR solution at N = -2; all lattice modes up to the cube corner populated, no window or cut-off stated; BD mode L^{3/2}/(a sqrt(2 omega)) e^{-i omega tau} with omega = k_eff (mass neglected); amplitude e^{2 pi i Y} sqrt(-ln X) u (Rayleigh), velocity with the SAME random numbers (IE L228-242); a' includes the vacuum gradient energy (IE L222). h_ij normalisation differs by 1/2 between IE and SG (IE L572, L690): P_h by a factor 4.
