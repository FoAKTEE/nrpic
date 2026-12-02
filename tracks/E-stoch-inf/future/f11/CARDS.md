# F11: card entries proposed to the lead (not entered; decision 0071 item 4)

Helper `future/f11`, 2026-12-02. Nothing here is in the queue: helpers of Track E add no queue entries. The lead
enters these, in the order below, only after the gate at the end holds. Criteria are fixed in COMPARE.md section
6; a prediction goes into the lead's journal before each entry runs. Executable: release core-v0.12 card build
(`/data/haiyangw/nrpic/.work/build_gpu_v12/src/athena`). Decks: `inputs/pa_s1.athinput` (sigma = 1, box 2 pi),
`inputs/pa_s05.athinput` (sigma = 0.5, box 4 pi), `inputs/pa_s01.athinput` (sigma = 0.1, box 20 pi): paper A's
tuned scenario as a table potential (exact), from N_b = 2 to N_b = 8 (tlim 6), seed in `<job> rng_seed`.

Dumps (tested on processors, JOURNAL entry 13, run E-20261202-103103-d14ebee): lean dumps
(`scalar_field/dump_vars`, here written into the deck because the value holds spaces) read dN at a cadence of 0.2
e-fold as well as the full dump at 0.1 (cell rms difference <= 5e-5, skewness to 0.0015), but the lapse on the
slices N_b <= 4 only to 3 per cent of its spread. Rule: entries with sigma = 0.1 (where the paired lapse agrees to
1 per cent) and the linear entry dump every 0.1; sigma = 1 and 0.5 and the 256^3 entries every 0.2 and state the
lapse error at N_b <= 4. Lean = `phi Pi chi K`; the linear entry keeps the conformal metric (`phi Pi chi K gxx gxy
gxz gyy gyz gzz`), which psi and R^NR need. Without the metric the reader drops the scalar-shear term of psi,
below 1e-7 of dN after N_b = 3 (member M64U, JOURNAL entry 5). A deck with the lean settings at 0.2:
`inputs/pa_s1_lean.athinput`; the other combinations are two lines of `make_deck.py`.

## Cost basis

[VERIFIED] PLAN.md section 0: a 128^3 G3 box (paper B USR, 10 e-folds, cfl 0.25) about 0.04 card-hours; a
256^3 paper-design run 0.52-0.71 card-hours at level 0 for 10 e-folds. These runs go 6 code times. sigma = 1: the
Courant step (cfl 0.25), 490 cycles at 128^3 and 980 at 256^3. sigma = 0.5: box 4 pi, cfl 0.25, 245 cycles at
128^3. sigma = 0.1: box 20 pi, the step is set by the window (lambda = s H dt <= 0.25, F9: dt = 0.049), cfl =
0.049 N/(20 pi) = 0.1 at 128^3 and 0.2 at 256^3, 122 cycles at both. [JUDGEMENT] cost scales with cycles x
cells and with the mode sum (nmax2 = (N/4)^2): sigma = 1 128^3 0.025, 256^3 0.4; sigma = 0.5 128^3 0.013;
sigma = 0.1 128^3 0.007, 256^3 0.05 card-hours; the table carries x 1.3.

Disk: 4 variables x 8 bytes x N^3 per dump: at 128^3 2.1 GB per box with 31 dumps (cadence 0.2) and 4.1 GB with
61 (0.1); 10.2 GB for the linear entry (10 variables, 0.1); 16.6 GB per 256^3 box (0.2).

## Entries, in order

| # | Label | Deck and overrides | Boxes | Card-h (x1.3) | Disk | What it decides |
|---|---|---|---|---|---|---|
| 1 | F11-A128 | pa_s01, 128^3 (mesh and meshblock nx 128), noise_nmax2 = 1024, noise_mode_file = modes_pa_s01_n1024.txt, time/cfl_number = 0.1, lean dump at 0.1; rng_seed 20261202, 20261203, 20261204, 20261205 | 4 | 0.04 | 16.4 GB | F11-a' over the band [2, 5.47]: lattice = a3tau per cell (rel rms <= 5e-3); the control-variate skewness of each box against R2 of the 128 band (R2, 128 band, a3: 0.452, 0.541, 0.397 at N_b = 4, 5, 6) |
| 2 | F11-B128 | pa_s1, 128^3, noise_nmax2 = 1024, modes_pa_s1_n1024.txt, lean dump at 0.2; the same four seeds | 4 | 0.13 | 8.4 GB | F11-b at sigma = 1: the paired differences lattice - a3tau of var and skewness, over four boxes (32^3: -0.076 +- 0.013, -0.0485 +- 0.0005, -0.011 +- 0.003 over three seeds) |
| 3 | F11-H128 | pa_s05, 128^3, noise_nmax2 = 1024, modes_pa_s05_n1024.txt, lean dump at 0.2; seeds 20261202, 20261203 | 2 | 0.03 | 4.2 GB | the sigma^2 scaling of the paired difference (attribution rule, COMPARE.md 5) (32^3: -0.019 at N_b = 4, one seed) |
| 4 | F11-N128 | as entry 1 from the deck pa_s01_l2 (noise_level = 2 and noise_mode_eq = mesh in the deck: a fresh start refuses them on the command line), seed 20261202 | 1 | 0.02 | 4.1 GB | the lattice side of the noise-completion bracket (local coefficients) beside the Langevin variants a3tau, a3, m1 (32^3: +0.12 in skewness at N_b = 5, 6 over level 0) |
| 5 | F11-L128 | pa_s1, 128^3, noise_nmax2 = 1024, modes_pa_s1_n1024.txt, scalar_field/noise_mode_scale = 1e-3, full dump (with the metric) at 0.1 | 1 | 0.03 | 10.2 GB | the reader at the production mesh (psi = -R^NR per cell within 1e-3) and the first-order excess of R3 lin (linear_lw: var ratio 1.41 at N_b = 6, 128^3) |
| 6 | F11-A256 | pa_s01, 256^3, noise_nmax2 = 4096 (mode file modes_pa_s01_n4096.txt, see below), time/cfl_number = 0.2, lean dump at 0.2; seeds 20261202, 20261203 | 2 | 0.13 | 33 GB | the band [2, 6.16] covers paper A's [2, 6]: the control-variate skewness against R2 (256 band) and R1 (published, via R2 - R1), and the mesh leg 128 -> 256 at sigma = 0.1 |
| 7 | F11-B256 | pa_s1, 256^3, noise_nmax2 = 4096, lean dump at 0.2; seeds 20261202, 20261203 | 2 | 1.0 | 33 GB | mesh leg at sigma = 1 (optional: only if entry 2 shows a paired skewness difference above its spread over the four boxes) |

Total without entry 7: 0.38 card-hours and 76 GB; with it 1.38 card-hours and 109 GB (PLAN.md F11 budget 2.1).
Entries 1-5 alone: 0.25 card-hours, 43 GB. Nothing is deleted by these entries; the reads keep per-cell npz files
of about 10 MB per 32^3 box and 0.7 GB per 128^3 box beside the dumps.

Before entry 6: `make_deck.py` writes modes up to nmax2 = 1024 only; add 4096 to `for nmax2 in (64, 256, 1024)`
(no other change; the existing files are written again byte for byte) and commit the file.

## What the processor members say about these entries (32^3 and 64^3, this package)

- Entry 1 (A128): at 32^3 the sigma = 0.1 lattice equals `a3tau` per cell to 1.5e-3 and in skewness to 0.001
  (P32b). At 128^3 the band reaches N_b = 5.47 and modes enter the window later; the paired criterion (F11-a') and
  the control-variate mean against R2's 128 band (a3: 0.452, 0.541, 0.397 at N_b = 4, 5, 6; R2 run
  E-20261202-094013-25df2d9) are what the entry decides. Its R3 per box: `langevin_box.py` at 128^3 has not been
  run (memory of the noise grid XI: 2 x 800 x 128^3 x 4 bytes = 13 GB; at 128^3 it needs a coarser noise grid or a
  chunked second pass, a change to the script before the read).
- Entry 2 (B128): the paired skewness difference lattice - a3tau at 32^3 is -0.076 +- 0.013, -0.0485 +- 0.0005,
  -0.011 +- 0.003 (three seeds); four seeds at 128^3 give it to +-0.007 or better, and the mesh leg 32 -> 128 at
  fixed sigma.
- Entry 3 (H128): the sigma^2 scaling held at 32^3 (P32h, one seed); kept because the 128 band holds modes that
  enter the window after N_b = 4.
- Entry 4 (N128): the level-2 lattice at 32^3 (P32N) raised skew(dN) by +0.12 at N_b = 5, 6 over level 0 on the
  same draws; the entry repeats it on the 128 band.
- Entry 5 (L128): the reader at 32^3 holds to 1e-4 (P32L); kept as the cheap check of the production mesh.
- Entry 6 (A256): the only box whose band covers paper A's [2, 6]; with the control variate (sd 0.006 at N_b = 6,
  32^3) two boxes compare with R2 and R1 at the 0.01 level in skewness at sigma = 0.1.
- 64^3: P64b (sigma = 0.1) repeats 32^3 (lattice = a3tau per cell to 1.5e-3) and shows that the completions of
  the noise separate by 0.3-0.9 in skewness once the band passes N_b = 3.05; entry 6 (band to 6.16) will see this
  at full size, entry 4 (level 2) is the lattice side of it.

## Gate before any entry (all on processors, in this package)

1. The processor members end without a guard stop: HELD for P32L, P32a, P32a2, P32a3, P32b, P32h, P32N (32^3);
   P64b (64^3, sigma = 0.1) HELD; P64a (64^3, sigma = 1) running when this was written (the lead checks its EXIT
   file and reads it with `scripts/analyse_member.sh`, README).
2. P32L: psi = -R^NR per cell within 1e-3: HELD (1e-4, E-20261202-094141-276887a).
3. R3 reproduces linear_lw's first-order excess on P32L: HELD (variance ratio 1.18, 1.28, 1.41, 1.45 against
   1.177, 1.282, 1.412, 1.445).
4. Censored fraction on the slice N_b = 6 below 5 per cent: HELD (no cell on any member).
5. The card dump settings: HELD for dN (cadence 0.2 lean against 0.1 full, cell rms <= 5e-5), REFUTED for the
   lapse at N_b <= 4 (3 per cent of its spread): the dump rule above (E-20261202-103103-d14ebee, JOURNAL entry 13).
6. Before entry 1: `langevin_box.py` able to run at 128^3 (see above); before entry 6: modes for nmax2 = 4096.
