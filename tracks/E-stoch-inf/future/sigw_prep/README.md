# future/sigw_prep: the two potentials of the published induced-wave lattice calculation as tables

Helper package of Track E, batch 67 (2026-12-02). Decision 0077 item 1 step (ii) and the first half of step (iv);
scope text `../plan/sigw/SPEC.md`. Processors only (release core-v0.12 `athena_cpu`, one core per member), no card
time, nothing entered in the queue. Read `JOURNAL.md` first (derivation, predictions before every run, outcomes,
failed predictions kept), then this file, then `CARDS.md` (what the 256-cell card pairs will need).

Sources, read as text through `python3 -I` readers of `kb-data/raw/arxiv` (never copied): P = 2604.03628v2
`main.tex` (the induced-wave paper: table P:L390-436), U = 2410.23942v3 `main.tex` (USR on the lattice I, the paper
whose models P reuses, P:L359: template U:L148-158, join width U:L178, reconstruction and anchor U:L245-264, spectrum
U:L312-337, box U:L475-480), B = 1811.11158 (steepest growth, B:L111); kb's reading of the lattice set-up
(origin/kb/main `tracks/kb/outbox/20261202T181517Z__to-E-stoch-inf__lattice-setup-behind-2604.03628.md`; it agrees
with U on the box and the joins and names 2506.11797 as the InflationEasy code paper, 2506.11795 as lattice paper II).

## 1. What was built [VERIFIED in the runs named]

- **The potentials.** eta_H(N) of the table's rows with tanh joins (U's template, generalised to the four stages of
  the large-NG row), integrated exactly to eps(N), H(N), phi(N), V(N) (Hamilton-Jacobi relations, JOURNAL entry 1),
  then tabulated as V(phi) - V0 at equally spaced phi with 20 nodes across the narrowest join (Case I 8496 nodes,
  h = 6.76e-6; large NG 16004 nodes, h = 1.25e-5), `v_offset` = V0 = 0.119125 (decision 0075 item 5). Code units: G =
  c = 1, time 1/H(N*), a(N*) = 1, N* = N_in - 2 (U:L480), field flipped (Pi > 0), box 2 pi/L = 0.22 k_ref (U:L478).
- **Normalisation and what fixes it.** The tree-level peak power P_max = 1e-3 at the row's Delta N (Case I 1.73,
  large NG 0.596), with U's anchor (phi = 3.5, phi_N = -0.11, V = 3.2e-9) placed at the start of U's lattice, N_CMB =
  N* (D = 2). With D free no value in [0.5, 80] reaches 1e-3 for Case I (largest at D = 2, 0.6 per cent short), so V
  is rescaled by 1.005931 (Case I; JOURNAL entries 2, 4). k_ref = a(N_in) H(N_in) = 7.311 (Case I), 7.304 (large NG)
  a*H*.
- **Joins.** Case I: width 0.5 (U:L178, kb's reading agrees). Large NG: not printed anywhere (kb); with width 0.5 the
  row's peak is about 2.4 decades too low (JOURNAL entry 3), so one width for all three joins is FITTED to the peak at
  Delta N(1e-3): w = 0.2069. The row's other amplitudes then test it: slope 0.0877 against the printed 0.088. With
  that width eta_H peaks at 6.9 and falls to -4.9: the row's eta = 8 and -5 are never reached (`fig/fig_bg_runs.png`).
- **How much the joins matter (the task's "halved and doubled").** Case I: w = 0.25 gives a peak 5.18 times higher,
  w = 1.0 a peak 8.3 times lower (and moved to 22 k_ref). Large NG around the fit: w/2 x 8.8, 2w / 60. The width is
  as important as Delta N.
- **Decks**, F6 form (every lattice mode |n| <= N/2 - 1 in its vacuum state on the slice, window at 3/4 k_Nyq with
  sharpness 10, kicks off; the form of `future/round2`) and the kicked twin (window and kicks at horizon crossing,
  sigma = 1, s = 5), at 32^3, 64^3 and 256^3 for both rows: `inputs/sigw_<row>_<form>_n<N>.athinput`, tables
  `inputs/<row>/table_<row>_h.txt`, mode files `inputs/<row>/modes_<row>_n<nmax2>.txt` (nmax2 = 225, 961, 16129). Sign
  pairs by `scalar_field/noise_mode_scale=+1/-1`, seed 20261202. Lean dump of 16 variables (phi Pi chi K gt_ij At_ij),
  5 dumps at t = k tlim/4, tlim = t(N = 5).

## 2. Checks (predicted in JOURNAL entries 1-3; outcomes in entries 4-5)

| Check | Result | Run |
|---|---|---|
| Background in the exact V(phi) reproduces eta(N) | 1.8e-11 (Case I), 6.5e-11 (large NG) | E-20261202-185017-0407700 |
| Background in OUR table reproduces eta(N) (tolerance 1e-3 stated; the joins limit it) | 7.4e-7 at N = 1.80 (Case I), 7.0e-5 at N = 0.61 (large NG): both at the end-of-USR join; 2h: 5.9e-6, 5.3e-4 | same |
| Same, the code's homogeneous run (release) | 1.74e-5 at N = 1.81 (Case I); 1.18e-3 at N = 0.58 (large NG, the end-of-USR join of width 0.207; below 1e-4 outside N in [0, 2.2]) | E-20261202-184742-b4e0032, E-20261202-192634-7ccfca8, read by E-20261202-194634-8c4bd46 |
| Peak height and the row's Delta N | 1e-3 by construction; row check at 1e-4 ... 1: peaks within 0.004 dex (Case I) and 0.002 dex (large NG) of the row up to 1e-2, 0.015 and 0.017 dex at 1; fitted slopes 0.2895 and 0.0877 against 0.29 and 0.088 | E-20261202-185017-0407700 |
| UV slope stated by U:L183 (k^{2 eta_III}) | Case I -0.996 (k^-1); large NG -11.1 just above the peak (k^-10), then a plateau (slope -0.03 above 60 k_ref, the "beginning of a plateau" of P:L526; outside every box) | same |
| IR slope (bound 4 of B:L111) | steepest after the dip 4.37 (Case I), 4.44 (large NG) at about 3 k_dip: above the bound and above my 4.2 (failed as written) | same |
| Node spacing: halving h moves the peak | 1.2e-7 (Case I), 2.9e-7 (large NG) relative | same |
| Release against repaired table build (`core_defects`) on the deck | <Pi> 3.8e-11 relative, <phi> 8.0e-13 (Case I); 2.3e-11 and 9.4e-13 (large NG) | same |
| First order (odd part) against the realisation's own linear field, per shell | Case I F6 within 4.0e-3 on |n|^2 <= 56, kicked within 1.5e-3; large NG F6 within 1.09e-2, kicked within 2.47e-2 (bound 3e-2 on |n| <= 4); the top shells of F6 (just above the slice window) up to x 4.98 (Case I), x 4.3 (large NG). Large NG only: a k-independent offset of the low shells after the constant-roll stage, +7.5e-3 (F6), +1.8e-2 (kicked); at half amplitude 2.3e-3 and 4.7e-3 (full/half 3.2 and 3.8: nonlinear, amplitude squared, above an amplitude-independent 6e-4 and 3e-4); cause not diagnosed (entry 6) | same; half amplitude E-20261202-194934-2e3d68e read by E-20261202-200050-07d2dee |
| Constraints | <|H|/[H]> <= 5.1e-7 in all; <|M|/[M]> peaks at the end-of-USR join: Case I 0.35 (F6), 0.040 (kicked); large NG 0.195 (F6), 0.034 (kicked); then 5e-4 to 4e-3. At half amplitude the F6 peak is the same 0.195 (a first-order violation), the kicked one halves (second order) | same |
| Even TT part | finite at every dump in all six pairs; falls by 16.2 and 16.5 from full to half amplitude (second order);  above 10 x the odd part's TT leak on every lower-half shell for large NG, on 42 % (F6) and 27 % (kicked) of them for Case I (the leak wins above k ~ 8 code units); max TT power of gt at the last dump 1.2e-16, 1.9e-23 (Case I F6, kicked), 2.2e-14, 2.0e-13 (large NG); sizes not judged (no reference) | E-20261202-194634-8c4bd46 |

Not done: the 64^3 processor pairs (decks written; about 2.6 h each on one core, 16 x a 32^3 member of 9.7 min); the
cause of the large-NG offset and of the F6 momentum-constraint violation (both measured, entry 6);
any comparison with core's second-order reference (it does not exist yet, decision 0077 step iii); the kicked twins
at 256^3; the delta-N map of the members (the end surface is proposed in CARDS.md section 4).

## 3. Files

| Path | What |
|---|---|
| `scripts/sigw_model.py` | eta(N) of the rows, trajectory, Hamilton-Jacobi reconstruction, code units, table writer and its cubic-Hermite twin (difference form of core's `table_potential.md`), backgrounds in the model and in the table, Mukhanov-Sasaki modes |
| `scripts/reconstruct.py` | the registered reconstruction: normalisation, row check, slopes, join widths, tables (h, h/2, 2h), backgrounds, table peaks, mode files, figures (`--figures-only RUNDIR[,RUNDIR]`) |
| `scripts/make_decks.py` | decks (both forms, every mesh) from `results/reconstruct.json` |
| `scripts/run_list.sh` | processor members of a list (`label exe deck args`; exe `v12` release, `defects` repaired table build) |
| `scripts/read_pairs.py` | sign-pair reader: R per wave vector from the odd part, paired ratio against the lockstep linear field, constraints, even TT part, homogeneous runs against eta(N), release against repaired build |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `inputs/` | tables, mode files, decks, `decks.json`, member lists `proc32_caseI.list`, `proc32_largeNG.list`, `proc32_largeNG_half.list` |
| `results/reconstruct.json` | results of run E-20261202-185017-0407700 (copied) |
| `results/read_pairs.json` | results of the corrected final reading, run E-20261202-200050-07d2dee (entries 5, 6) |
| `fig/` | figures of the registered runs (copied), each looked at |
| `CARDS.md` | the 256^3 card pairs: entries, cost, memory, disk, dump times, end surface, gate |

## 4. How to rerun

    harness/bin/nrpic-run submit --kind scouting --gate G3 --package tracks/E-stoch-inf/future/sigw_prep --cores 4 \
      -- bash -c 'OMP_NUM_THREADS=1 python3 tracks/E-stoch-inf/future/sigw_prep/scripts/reconstruct.py "$NRPIC_RUN_DIR" --workers 4 --meshes 32,64,256'
    # copy tables, mode files and results.json into inputs/ and results/, then:
    .venv/bin/python tracks/E-stoch-inf/future/sigw_prep/scripts/make_decks.py tracks/E-stoch-inf/future/sigw_prep/results/reconstruct.json tracks/E-stoch-inf/future/sigw_prep/inputs --run <run id>
    harness/bin/nrpic-run submit ... -- bash -c 'MAXJ=4 bash tracks/E-stoch-inf/future/sigw_prep/scripts/run_list.sh tracks/E-stoch-inf/future/sigw_prep/inputs/proc32_<row>.list "$NRPIC_RUN_DIR"'
    harness/bin/nrpic-run submit ... -- bash -c 'python3 tracks/E-stoch-inf/future/sigw_prep/scripts/read_pairs.py --run <dir1>,... --inputs ... --recon ... --out "$NRPIC_RUN_DIR" --pairs caseI_f6,caseI_kick,largeNG_f6,largeNG_kick --bg ...'

## 5. Registered runs (manifests in `tracks/E-stoch-inf/runs/<id>/`, outputs in `scratch/E-stoch-inf/<id>/`)

| Run | What | Status |
|---|---|---|
| E-20261202-183137-1aae4b0 | first reconstruction (Case I complete; large NG failed: background past eps = 1 at large D) | failed, recorded (entry 3) |
| E-20261202-185017-0407700 | reconstruction of both rows (the one quoted) | completed |
| E-20261202-184742-b4e0032 | Case I members at 32^3 (pairs F6 and kicked, backgrounds on release and repaired build) | completed |
| E-20261202-191809-5d19000 | first reading of the Case I members | completed |
| E-20261202-192634-7ccfca8 | large-NG members at 32^3 (pairs F6 and kicked, backgrounds on release and repaired build) | completed |
| E-20261202-194634-8c4bd46 | reading of the members of both rows (entry 5) | completed |
| E-20261202-194934-2e3d68e | half-amplitude large-NG pairs (noise_mode_scale +-0.5; entry 5 H1) | completed |
| E-20261202-195953-8818e1a | first reading with the half pairs: counted the amplitude twice in the linear reference (entry 6) | completed, superseded, not quoted |
| E-20261202-200050-07d2dee | corrected reading of all six pairs and four backgrounds (`results/read_pairs.json`, `fig/fig_pairs.png`, `fig/fig_constraints.png`, `fig/fig_bg_runs.png`) | completed (the one quoted) |

Debug passes that are not results (unregistered, in `scratch/E-stoch-inf/tmp/`): `sigw_smoke` (script check, entry 2),
`sigw_deckcheck`, `sigw_deckcheck2` (three-cycle start-up checks of a Case I and a large-NG deck).

## 6. Requests

- **core** (step iii of decision 0077): the reference's inputs per deck are here: tables, mode files, decks, and the
  code-unit numbers in `results/reconstruct.json` (k_ref, L, H*, eps*, V0, phi0, pi0, tlim); the band of each deck is
  |n|^2 <= (N/2 - 1)^2 with the F6 window at sigma = 0.75 pi N/L, sharpness 10. The F6 slice gives the shells just
  above the window a momentum W0' R (W0 ~ 1e-2, W0' ~ 0.2 at the top of 32^3): the reference should use the same
  slice (A = W0 R, B = W0' R + W0 R'), not the bare vacuum, on those shells.
- **kb**: the large-NG row's join widths and its anchor are not printed (kb post item 2); if lattice paper II
  (2506.11795) or the code paper's example inputs print either, a post would replace the fitted width 0.2069.
- **core** (same step): the large-NG pairs carry a nonlinear offset of the first-order part of the low shells (+0.75 %
  F6, +1.8 % kicked, amplitude squared; entry 6); a second-order reference that includes the third-order odd part, or
  states that it does not, would say whether it is physics of the row or of the code. The F6 slice violates the
  momentum constraint at first order (<|M|/[M]> 0.2-0.35 at the end of USR, the same at half amplitude).
- **lead**: CARDS.md (2.9 card-hours for the four 256^3 members by the measured step cost, above the 2.4 of decision
  0077; disk 43 GB of dumps plus 51 GB of restart files unless `<output1>` is dropped).
