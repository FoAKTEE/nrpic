# Journal of future/f11 (F11: statistics on uniform-field slices against paper A's Langevin equations)

Helper of Track E, batch 59 (2026-12-02). Predictions before each run; outcomes after, failed ones kept.
Paper A = arXiv:2401.08530v2 (`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`, cited
`A L<line>`); paper B = arXiv:2512.14649v2 (`PRD_v2.tex`, `B L<line>`). Nothing of either is committed.

## Entry 1 (2026-12-02 01:50 PST): the reader tests TA-TE on analytic fields

Disclosure first: `scripts/test_reader.py` was executed twice as a debugging pass before this entry was
written (unregistered, output `scratch/E-stoch-inf/tmp/f11_dbg/`, not cited anywhere): the first crashed (the
check of the exact solver against DOP853 looked for a crossing after the end of the integration; cells of
paper A's tuned background that lose a few per cent of their speed at N_b = 2 reach the slope late), the
second ran. I saw its TA, TB, TC and TD numbers. The predictions for TA and TB(i) below come from the
derivation of COMPARE.md section 3 but are NOT blind; those for the lapse (alpha) with exact and with
finite-difference tangents, for TE and for the exact-solver floor at 160000 steps are blind (code added after
the debugging pass).

Set-up: 16^3 separate-universe (SU) cells on paper A's tuned background in code units from N_b = 2 (t = 0,
H = 1), delta phi = 0.002 Pi_0 g1(x), delta Pi = 0.008 Pi_0 g2(x), zeta_0 = 0.02 g3(x) (g smooth, |n| <= 2,
unit rms); dumps every dt in {0.4, 0.2, 0.1, 0.05} to t = 4.5; slices phi* = phi_b(t*), t* = 1, 2, 3.

Predictions:
- TA (dump cadence): max |dN_reader - dN_exact| <= 1.1 (27/384) dt^4 for dt >= 0.1 (pure USR: phi - phi_inf ~
  e^{-3 H t}, cubic Hermite error phi''''h^4/384 divided by the speed), order between 3.8 and 4.2 from 0.4 to
  0.1; at 0.05 a floor set by the exact solver (expected below 1e-7 with 160000 steps). The 'none' flag equals
  the set of cells whose exact crossing time is after the last dump, exactly. Refuted: error above 1.1x the
  bound, order below 3.5, or a flag mismatch.
- Lapse alpha = phidot_b(T*)/Pi(t_x): with tangents from the field equation (dpi) max relative error <= 1e-3 at
  dt = 0.4 and <= 5e-6 at 0.1; with finite-difference tangents (Catmull-Rom) <= 5e-2 at 0.4 and <= 2e-3 at
  0.1 (central difference of e^{-3t}: relative tangent error (3 dt)^2/6). Refuted: either bound exceeded.
- TB(i) (time-shifted copies, adiabatic): R_zeta from any geodesic dump equals the exact uniform-field dN
  (both mean-subtracted) to rel <= 1e-5, curl fraction <= 1e-5. TB(ii) (independent delta phi, delta Pi, USR):
  the gradient form at a dump is NOT the later uniform-field dN: rel > 0.1 whenever the slice is more than half
  an e-fold after the dump; this is why F11 reads the slice, not the gradient form.
- TC: flags of the four hand-made series equal the expected ones (a none/backward/recross false; b backward;
  c none; d recross), t_x(a) = 2 to 1e-10.
- TD: the SU map from a dump to phi* equals the exact dN to <= 1e-5.
- TE: the scalar part (1/4) Lap^-1 d_i d_j (gt_ij - delta_ij) of an analytic E equals Lap E/3 to <= 1e-12.
