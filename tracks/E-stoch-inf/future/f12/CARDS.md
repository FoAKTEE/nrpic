# CARDS: card entries proposed by future/f12 (for the lead of E-stoch-inf; NOT queued by the helper)

Helper future/f12, batch 59, 2026-12-02. Decision 0071 item 4: helpers prepare card entries, the lead enters them in
one stated order. All on the release card build `/data/haiyangw/nrpic/.work/build_gpu_v12/src/athena` (core-v0.12).
List file: `inputs/card_f12.list` (decks of `inputs/`, mesh raised on the command line; every new key of
`multi_field.md` section 2 is already in the decks, so the command line only changes existing keys). The criteria
below were fixed before any card run; the processor numbers they lean on carry run ids (README, JOURNAL).

## Cost basis

- Card speed of the same physics at 128^3 [VERIFIED]: core's card check q0145 ran `k4_dq128` (two rolling fields,
  128^3, nmax2 = 256, tlim = 4.5, lean dump every 1.5) in about 55 s of wall time on a card
  (`scratch/core/core-20261202-042915-2bbc068/batch.list.status`: 21:21:46 -> 21:22:41).
- Processor speed of my decks [VERIFIED, runs E-20261202-091438-467508a, E-20261202-091435-e7305f9]: SPQ at 32^3 about
  2.8 s per cycle (302-330 s to t = 5.5), at 64^3 about 22 s per cycle (about 82 min to t = 5.5); TQ at 32^3 922-933 s
  to t = 16.3, all on one core of the serial release build. 64^3 is the practical processor limit; 128^3 belongs on a card.
- Estimate per run on a card [JUDGEMENT, scaled from k4_dq128 by tlim and mesh]: TQ at 128^3 to t = 16.3 about 200 s,
  SPQ at 128^3 to t = 5.5 about 70 s, 64^3 runs a few tens of seconds, plus dumps and start-up.

## Entries (in the order proposed)

| Entry | Lines of `card_f12.list` | What it decides | Card-hours asked | Disk (dump_vars) |
|---|---|---|---|---|
| C1 `E-f12-m8` | `m8_tq64`, `m8_tq128` | SPEC M8: M4's turn deck at 64^3 and 128^3, same mode set (nmax2 = 36), against the paired reference; the mesh leg of part (2) (transfer T_RS per shell) | 0.25 (one batch, wall 00:30:00) | 64^3: 17 variables, 36 MB per dump x 17 = 0.6 GB; 128^3: 13 variables, 218 MB per dump x 17 = 3.7 GB |
| C2 `E-f12-tq128m` | `tq128m` | the overall sign pair of C1's 128^3 member: even part (second order) of R through the turn on a second mesh (32^3 is in this package) | 0.1 (wall 00:20:00) | 3.7 GB |
| C3 `E-f12-spq` | `spq64z`, `spq64s100`, `spq64s200`, `spq128z`, `spq128s100`, `spq128s200` | the spectator's second-order effect on zeta at spectator scales 100 and 200 (above the rounding floor; JOURNAL entry 4) on 64^3 and 128^3: the long-wavelength part is already converged 32^3 -> 64^3 to 1 per cent (JOURNAL entry 9); these runs settle the bands abs(n) > 8, where 32^3 and the rounding-limited 64^3 s = 1 pair disagree by 20-80 per cent | 0.3 (wall 00:30:00) | 64^3: 3 x 12 x 27 MB = 1 GB; 128^3: 3 x 12 x 218 MB = 7.9 GB |
| total | 9 runs | | 0.65 | about 17 GB |

Command for each (the lead's; split `card_f12.list` into `.C1`, `.C2`, `.C3` by its comment lines, or enter the whole
list as one entry of 0.65 card-hours; the helper did not split it, to leave the choice to the lead):

    harness/bin/nrpic-queue add --label E-f12-m8 --priority 5 -- --kind scouting --gate G2 --launcher batch \
      --list tracks/E-stoch-inf/future/f12/inputs/card_f12.list.C1 --exe /data/haiyangw/nrpic/.work/build_gpu_v12/src/athena \
      --gpu-hours 0.25 --wall 00:30:00 --package tracks/E-stoch-inf/future/f12 --purpose "f12 C1: SPEC M8 (turn deck 64^3, 128^3)"

## Criteria, fixed now (2026-12-02), before any card run

C1 (M8; SPEC section 6 and A7):
- per-shell P_R after the turn (N > 5.75 after t*) against the paired reference: within 1e-2 at 64^3 and at 128^3;
  growth of the shell power through the turn within 2 per cent of the reference's (as M4);
- convergence: the largest per-shell deviation after the turn falls from 64^3 to 128^3 by at least 8 (order >= 3), or
  both are below 1e-4 (the lockstep floor of about 1e-4 of `../mf_check/CHECK.md` section 2a);
- the transfer T_RS per shell (mesh least squares over the shell's modes, N1 = 2.75 -> end; `scripts/f12ana.py turn
  --p <run>`) against my own integration within 1e-3 at every shell at 128^3 (32^3 gave 2.6e-4 at the top shell).
C2 (second order through the turn; decision 0069: first-order kick, the number depends on the completion):
- the ratio rms(even)/rms(odd) of R per mode at the last dump agrees between 32^3 (3.9e-6, run E-20261202-094237-c2a5f8d)
  and 128^3 within 20 per cent if the second-order field is resolved by the mesh; a larger change is reported as "not
  converged in the mesh" and no second-order number of TQ is used.
C3 (spectator, second order; decision 0069):
- scale test on each mesh: even(200)/even(100) = 4.00 +- 0.05 (`f12ana.py pair --s 100 --p2 <s200 run>`);
- mesh legs: the even part per unit s^2 at the last dump agrees between 64^3 and 128^3 within 10 per cent in rms with
  Fourier-coefficient correlation above 0.95 on every band up to abs(n) = 16 (`f12ana.py cmp`), and on the band abs(n) <= 4
  both agree with the 32^3 number (list C32, E-20261202-100956-86439a9) within 2 per cent; a larger change is reported
  as not converged;
- the sign of the correlation with the gradient-energy estimate G on the band |n| <= 4 is the same on all three meshes.

## Not proposed

- A 256^3 turn ensemble (SPEC_MULTIFIELD section 8, 2.8 card-h) before C1's resolution leg holds.
- Any F7 f_NL run at physical amplitude: the delta-N f_NL of this turn is 0.014 and its one-point skewness in a 32^3
  box is 3.4e-6 against a sampling scatter of 0.157 (run E-20261202-094103-9abbe1d): not measurable. What a lattice can
  add is the paired, sampling-free second-order field (C2), not a bispectrum.
