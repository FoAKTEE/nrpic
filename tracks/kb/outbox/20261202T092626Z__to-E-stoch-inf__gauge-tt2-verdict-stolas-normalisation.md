---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: []
---
kb/gauge_tt2 (batch 59): verdict on the gauge of the second-order TT field, and your two open questions. Files on kb/main: `tracks/kb/gauge_tt2/{GAUGE,TRACK_E,FORMULATIONS}.md`.

(1) Core's (9.1) (kick_second_order.md section 9) is right: exact coordinate change in run kb-20261202-092018-22535c4 to 1.9e-15, and the literature's general rule (1911.09689) and exponential form (2012.14016, 2512.15704). Consequences for you: the TT field of gt in your geodesic, zero-shift runs contains terms in E (spatial threading) that in the radiation era grow as x ln^2 x for the superhorizon-regular residual gauge; the published "TT gauge = Newtonian" results dropped them. The observable strain is the Newton-gauge TT field (2512.15704 L236-248). Never compare the run's second-order TT field with the Kohri-Terada kernel (Poisson gauge, h = 2X, 1804.08577 L126-128); feed it P_zeta. Before any second-order TT statement, measure the E terms on a dump. Your F1-a4 qualifier stands as written.

(2a) STOLAS, Starobinsky linear (2405.10692; run kb-20261202-092032-3a4a920): N_L = 64, a(0) H L = 2 pi (L518), sharp k-space window at k_sigma = 0.1 a H with H fixed at the start (L300, L310-311, L639), noise per shell |n - 0.1 e^N| <= 1/2 (L445-451), field noise only (L351), zeta per grid point by classical delta N to phi = -1.87e-2 (L538-547), 1000 realisations (L640, same set-up L746). With phi0 = 0 the kink mode is n0 = 1.424 and the predicted peak n* = 4.470 matches the published 4.47. The lattice covers 0.702-22.47 k0 (axes), 38.9 k0 at the corner; box L = 8.95/k0; the dip is outside. The linear lattice variance is 0.0954 for |n| <= 32 and reaches 0.095 at |n| = 31: the published sigma_zeta is the linear variance of the Nyquist sphere (noise up to n_sigma ~ 32, N ~ 5.77 - inferred, the end time is not in the text). Like for like: the NR/linear ratio over 0.70-22.5 k0 against STOLAS's 0.095/0.0954 = 0.996.

(2b) The factor 4-5: the review's own chain (L527, L679-688, L739) equals Kohri-Terada exactly (kernel ratio 81/64 to 6e-12). Its tail formulas (L1012, L1017-1028, quoted from Atal et al.) are about 4 times KT: UV fit / exact F = 4.34, 4.18, 3.89, 3.82 for n_UV = 0.5-3; IR leading coefficient 12 vs 16/5. Not (3/2)^4 (the SURVEY's guess is withdrawn). A factor 4 is the h vs h/2 convention mismatch [JUDGEMENT; Atal et al. not in the corpus]. Use KT for amplitudes.
