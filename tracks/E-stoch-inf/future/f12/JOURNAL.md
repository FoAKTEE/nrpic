# JOURNAL of future/f12 (F12 first part and F7: first decks with several scalar fields on release core-v0.12)

Helper of E-stoch-inf, batch 59, 2026-12-02. Labels as CLAUDE.md. Predictions are written here before each run;
outcomes after it, failed ones included. Every number carries a run id.

## Entry 0 (2026-12-02 01:10 PST): plan

Executable under test: the release processor build `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`
(core-v0.12, read-only); 0 card-hours. Decks:
- SPQ: paper B's quadratic deck exactly as Track E runs it (`../plan/inputs/f9_sr32.athinput`: m, phi*, Pi*, seed
  20261115, nmax2 = 64, window s = 5, sigma = 1) with a massless spectator chi at rest (V_2 = 0, chi_b = Pi_chi = 0);
  32^3 and 64^3 with the same mode set; spectator mode scale s2 in {+1, -1, 0, +2} (the sign pair and the scaling);
  single-field twin SF32 (nfields absent, the release's mode file).
- TQ: mf_check's M4 deck (double quadratic m2 = 9 m1, turn peak about 4.75 e-folds after t*), both mode scales +1
  and -1 (the overall sign pair), 32^3.
- Lean dumps (`dump_vars`) of 17 variables (13 for the twin).

Tests: M10-M12 (SPEC_MULTIFIELD section 8, A2) on SPQ; spectator spectrum against its own linear field and against
the expectation with the sampling error; first-order cross-correlation of chi with R; second order: even part in s2
of the delta-N map against an estimate from the spectator's energy density; TQ: transfer T_RS per shell, mesh against
my own integration in e-folds and against delta N. Decision 0069 caveat on every second-order number.

## Entry 1 (2026-12-02 01:12 PST): prediction for the make step

My Bunch-Davies integration of the inflaton (start at k = 1000 aH, background integrated backward from (phi*, Pi*),
amplitude H*/m_Pl = (H*/Mpl)/sqrt(8 pi) with H*/Mpl = 9.4869151038149e-06 of `ladder/scripts/ladder_lib.py` L35)
reproduces u_11 = (Pi/H) R of the release's mode file `ladder/inputs/modes_n64.txt` within 1e-5 relative at every
shell (the release file starts its modes far earlier; a start at 1000 aH leaves about 1/(2 * 1000^2) = 5e-7 of the
other branch). Refuted if any shell is off by more than 1e-4: then my background or my normalisation of the code's
units is wrong, and the spectator's mode file (same machinery) cannot be trusted. A factor sqrt(8 pi) = 5.01 or 8 pi
would show a units error. Off-diagonal elements of my mode matrices: exactly 0 (M_12 = 0).

Outcome of entry 1 (run E-20261202-090824-d0f51fc): FAILED AS WRITTEN. The complex u_11 differs from the release's by
up to |u/u_rel - 1| = 1.52 (same for du): a global phase per shell, not an amplitude. The moduli agree to 5.9e-7 at
every shell. The phase of a Bunch-Davies mode is a convention (the origin of conformal time in exp(-i k tau); the
release's file starts its modes at another time), so the raw complex comparison was the wrong criterion; it says
nothing about the normalisation, which the moduli fix. Not a cause to change the spectator's mode file: the phase of
u_22 relative to u_11 only picks which realisation the draws give, not its statistics. The phase-invariant parts
(|u|, |du|, du/u) are added to the check and the step is rerun (prediction for the rerun: all three within 1e-5).
