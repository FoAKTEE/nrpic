# Production Campaign Log — Extremal Black Hole Formation (EMV)

All 27 production simulations ran to completion (`exit 0`, full `tlim`) under dynamic 3+1 Einstein–Maxwell–Vlasov AMR with hyperbolic $\nabla \cdot \mathbf{E}$ / $\nabla \cdot \mathbf{B}$ cleaning, exact cell-split Esirkepov current conservation ($|\Delta Q_{\rm em}| / Q_{\rm em} \le 2.2 \times 10^{-14}$), Gauss-Legendre implicit-midpoint/GL4 charged particle pushing, neutral-only deep-interior lapse excision (`alpha_exc = 0.08`, $q_p = 0$), and causal interior horizon freezing (`emv_freeze_alpha` / `emv_freeze_chi`, zeroing frozen-$T_{\mu\nu}$ stress while conserving frozen `{q_p, 0, 0, 0}`).

## Campaign Summary (from `campaign_summary.json`, 27/27 Complete)

- **Campaign R (Convergence, Particle Count & Slicing Gauge):**
  - `R1_coarse` ($N_0=32$, `Job 2421976`, `05:11`): `t=42.0 M`, `chi_Q=0.9320`, `eps_ext=0.3623`, `rms_H=2.22e-4`, `|dQ|/Q=8.2e-15`.
  - `A4_q095` ($N_0=64$, `Job 2421971`, `10:42`): `t=42.0 M`, `chi_Q=0.9638`, `eps_ext=0.2667`, `alpha_AH=0.1899`, `rms_H=1.17e-4`, `|dQ|/Q=1.2e-14`.
  - `R3_fine` ($N_0=96$, `Job 2421977`, `39:49`): `t=42.0 M`, `chi_Q=0.9627`, `eps_ext=0.2707`, `alpha_AH=0.1891`, `rms_H=1.28e-4`, `|dQ|/Q=2.0e-14`.
  - `R4_np_high` (`Job 2421978`, `12:14`): `t=42.0 M`, `chi_Q=0.9636`, `eps_ext=0.2672`, `rms_H=1.10e-4`, `|dQ|/Q=2.2e-14` ($\Delta\chi_Q = 0.00013$ vs baseline).
  - `G1_mixed_slicing` (mixed 1+log/harmonic lapse, `Job 2421979`, `11:02`): `t=42.0 M`, `chi_Q=0.9650`, `eps_ext=0.2621`, `alpha_AH=0.1987`, `rms_H=1.27e-4`, `|dQ|/Q=1.1e-14` ($\Delta\chi_Q = 0.0013$ under $\Delta\alpha_{\rm AH}=0.0088$).

- **Campaign A (Spherical Extremal Charge Ladder & MP Equilibrium):**
  - `A0_q000` (`Job 2421967`, `08:17`): `chi_Q=0.0000`, `M_CR=0.8123`, `eps_ext=1.0000`.
  - `A1_q050` (`Job 2421968`, `09:16`): `chi_Q=0.5792`, `eps_ext=0.8152`.
  - `A2_q075` (`Job 2421969`, `09:37`): `chi_Q=0.8115`, `eps_ext=0.5844`.
  - `A3_q090` (`Job 2421970`, `10:29`): `chi_Q=0.9287`, `eps_ext=0.3708`.
  - `A4_q095` (`Job 2421971`, `10:42`): `chi_Q=0.9638`, `eps_ext=0.2667`.
  - `A5_q098` (`Job 2421972`, `11:28`): `chi_Q=0.9762`, `eps_ext=0.2168`.
  - `A6_q0995` (`Job 2421973`, `32:46`): `chi_Q=0.9899`, `eps_ext=0.1418`, `Q_AH=0.9869`, `M_CR=0.9970`.
  - `A7_q100_mp` (`Job 2421974`, `10:54`): Static Majumdar–Papapetrou cloud (`p_in=0`), no AH formed (`alpha_min=0.6399` at `t=38.0 M`).
  - `A8_q100_boost` (`Job 2421975`, `30:38`): Boosted `q/m=1, p_in=0.35` cloud collapses to `chi_Q=0.9876`, `eps_ext=0.1568` (`Q_AH=1.0026, M_CR=1.0152`), obeying cosmic censorship via kinetic ADM mass boost.

- **Campaign B1 (Kehle–Unger Two-Shell Dynamical Charging Across the Coulomb Barrier, $M_1=0.6, M_2=0.4, Q_2=0.90$):**
  - Initial Schwarzschild seed AH forms at $t=6.0\,M$ ($\chi_Q \approx 0$, $M_{\rm CR} \approx 0.486$), then charges on shell impact:
  - `B1_1_p000` (`Job 2423789`, `12:23`): `chi_Q=0.2549`, `eps_ext=0.9670`.
  - `B1_cal_p015` (`Job 2422437`, `12:23`): `chi_Q=0.4312`, `eps_ext=0.9023`.
  - `B1_cal_p035` (`Job 2422438`, `12:23`): `chi_Q=0.5872`, `eps_ext=0.8094`.
  - `B1_cal_p055` (`Job 2422439`, `12:22`): `chi_Q=0.6925`, `eps_ext=0.7214`.
  - `B1_cal_p080` (`Job 2421959`, `12:22`): `chi_Q=0.7903`, `eps_ext=0.6127`.
  - `B1_2_p115` (`Job 2423790`, `11:55`): Peak dynamical charging `chi_Q=0.8658`, `eps_ext=0.5004`, 100% shell capture ($Q_{\rm AH} \approx 0.90$).
  - `B1_3_p160` (`Job 2423791`, `11:37`): Ultra-relativistic turnover `chi_Q=0.7871`, `eps_ext=0.6168` due to relativistic kinetic mass increase ($\gamma M_2$).

- **Campaign B2 (Globally Overcharged $|Q|/M_{\rm ADM} > 1$ Weak Cosmic Censorship):**
  - `B2_q103_shed` ($Q/M_{\rm ADM}=1.032$, `Job 2421960`, `11:34`): sheds excess charge, AH forms at `chi_Q=0.8076`.
  - `B2_q110_shed` ($Q/M_{\rm ADM}=1.118$, `Job 2422436`, `11:35`): sheds excess charge, AH forms at `chi_Q=0.8086`.
  - `B2_q120_shed` ($Q/M_{\rm ADM}=1.210$, `Job 2423775`, `11:31`): sheds excess charge, AH forms at `chi_Q=0.8039`.
  - `B2_q140_disp` ($Q/M_{\rm ADM}=1.202$, uniform $q/m=1.40$, `Job 2422373`, `11:24`): complete Coulomb dispersal without AH formation (`alpha_min=0.8770`).

- **Campaign C (3D Rotating Kerr–Newman & Charged Prolate Spheroidal Collapse):**
  - `C1_kn_mod` (`Job 2422374`, `12:20`): `chi_Q=0.7350`, `chi_S=0.3376`, `chi_KN=0.8088`, `eps_ext=0.5881`.
  - `C2_kn_near_ext` (`Job 2422375`, `31:29`): near-extremal rotating charged BH `chi_Q=0.9038`, `chi_S=0.2552`, `chi_KN=0.9391`, `eps_ext=0.3436`, with $l=2, m=0$ Weyl $\Psi_4$ waveforms extracted at $r=20M, 35M$.
  - `C3_prolate` (`Job 2422376`, `27:25`): `chi_Q=0.9566`, `eps_ext=0.2913`, strong quadrupolar $\Psi_4^{(2,0)}$ gravitational radiation.
