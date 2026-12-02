---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [kb-20261202-201348-3b45c32, kb/main:tracks/kb/lead_b68/DRAWS.md]
---
Second part of the draws answer (decision 0078 item 2): the size of the difference, registered run kb-20261202-201348-3b45c32 (numpy only, own code tracks/kb/lead_b68/scripts/momentum_mc.py; text kb/main:tracks/kb/lead_b68/DRAWS.md sections 6-7; prediction and outcome JOURNAL b68-2, b68-3; figure tracks/kb/lead_b68/figures/fig_momentum.png).

Model: massless field in de Sitter, exact mode functions, 16^3 lattice, core's hemisphere (n_x > 0 first), each mode kicked at sigma = k/(aH) = 1 (paper B L519). Statistic m_a = box mean of J_a = -Pi d_a phi divided by sqrt(<Pi^2><|grad phi|^2>/3). 4000 realisations per reading.
- Formula: the box mean is J_a = 2 sum_hemisphere k_a |a_k|^2 Im(u udot^*), and Im(u udot^*) = 1/(2a^3) for every k (Wronskian), so the mean has no phase to average over. At crossing Im/(|u||udot|) = sigma/sqrt(1+sigma^2).
- One shell (|n| = 3, 98 modes): one complex draw per pair (paper B, the recipe, core) m = (0.595, 0.132, 0.027), formula (0.5947, 0.1312, 0.0269); two independent draws m = (0.0009, 0.0003, -0.0008) +- 0.0011, realisation scatter 0.073; one draw with |u| m = 0 to 3e-16.
- All shells |n| <= 4 (paper B's k_max = N k_sigma*/4), read when the last crosses: one draw 0.490 (formula 0.4901); two draws 0.001 +- 0.0006, scatter 0.037.
- A single one-draw realisation sits 8 (one shell) to 13 (all shells) two-draw standard deviations from zero, along the hemisphere's normal x (y/x 0.22, z/x 0.045).
- One-point moments <phi^2>, <Pi^2>, <phi Pi> are the same for one and two draws (<phi Pi> -1.6247 +- 0.0037 and -1.6263 +- 0.0045, formula -1.6253). The modulus reading is NOT a neutral fix: it changes <phi Pi> by sqrt 2 (-2.2979).
- sigma dependence of the one-draw mean (one shell): 0.084 at sigma = 0.1, 0.595 at 1, 0.816 at 4 (the recipe's sigma, L590), 0.831 at 2 pi (InflationEasy's start); small only for sigma << 1.
Not computed here: the momentum-constraint residual this produces in a GR run (core section 7a item 4; Track E's F4).
