# CARDS: card entries proposed by future/f12 (for the lead of E-stoch-inf; NOT queued by the helper)

Helper future/f12, batch 59, 2026-12-02. Decision 0071 item 4: helpers prepare card entries, the lead enters them in
one stated order. All on the release card build `/data/haiyangw/nrpic/.work/build_gpu_v12/src/athena` (core-v0.12).
List file: `inputs/card_f12.list` (decks of `inputs/`, mesh raised on the command line; every new key of
`multi_field.md` section 2 is already in the decks, the command line only changes existing keys). Criteria below are
fixed before any card run; the processor numbers they lean on carry run ids (README, JOURNAL).

## Cost basis

- Card speed of the same physics at 128^3 [VERIFIED]: core's card check q0145 ran `k4_dq128` (two rolling fields,
  128^3, nmax2 = 256, tlim = 4.5, lean dump every 1.5) in about 55 s of wall time on a card
  (`scratch/core/core-20261202-042915-2bbc068/batch.list.status`: 21:21:46 -> 21:22:41).
- Processor speed of my decks [VERIFIED, runs E-20261202-091438-467508a, E-20261202-091435-e7305f9]: SPQ at 32^3
  2.8 s per cycle (316-330 s to t = 5.5), at 64^3 22 s per cycle (about 82 min to t = 5.5) on one core of the serial
  release build. 64^3 on processors is the practical limit; 128^3 belongs on a card.
- Estimate per 128^3 run [JUDGEMENT, scaled from k4_dq128 by tlim]: TQ to t = 16.3 about 200 s, SPQ to t = 5.5 about
  70 s, plus dumps; with start-up and the queue's job overhead 0.05-0.1 card-hours per run.

## Entries (in the order proposed)

| Entry | Lines of `card_f12.list` | What it decides | Card-hours asked | Disk (dump_vars) |
|---|---|---|---|---|
| C1 `E-f12-m8` | `m8_tq64`, `m8_tq128` | SPEC M8: M4's turn deck at 64^3 and 128^3, same mode set (nmax2 = 36), paired reference; the resolution leg of part (2) | 0.25 (one batch, wall 00:30:00) | 64^3: 17 variables x 35.7 MB/variable-set ... 0.6 GB (17 dumps); 128^3: 13 variables, 218 MB per dump x 17 = 3.7 GB |
| C2 `E-f12-tq128m` | `tq128m` | the overall sign pair of C1's 128^3 member: even part (second order) of R through the turn at a second mesh | 0.1 (wall 00:20:00) | 3.7 GB |
| C3 `E-f12-spq128` | `spq128p`, `spq128m`, `spq128z`, `spq128p2` | spectator beside paper B's quadratic inflaton at 128^3 (same mode set, nmax2 = 64): third mesh of the spectator spectrum and of the second-order sign pair | 0.3 (wall 00:30:00) | 4 x 12 dumps x 218 MB = 10.5 GB |
| total | 7 runs | | 0.65 | about 18.5 GB |

Command for each (the lead's; `--after` to keep the stated order):

    harness/bin/nrpic-queue add --label E-f12-m8 --priority 5 -- --kind scouting --gate G2 --launcher batch \
      --list tracks/E-stoch-inf/future/f12/inputs/card_f12.list.C1 --exe /data/haiyangw/nrpic/.work/build_gpu_v12/src/athena \
      --gpu-hours 0.25 --wall 00:30:00 --package tracks/E-stoch-inf/future/f12 --purpose "f12 C1: SPEC M8 (turn deck 64^3, 128^3)"

(split `card_f12.list` into `.C1`, `.C2`, `.C3` by the comment lines, or enter the whole list as one entry of
0.65 card-hours; the helper did not split it to leave the choice to the lead.)

## Criteria, fixed now (2026-12-02), before any card run

C1 (M8; SPEC section 6 and A7):
- per-shell P_R after the turn (N > 5.75 after t*) against the paired reference: within 1e-2 at 64^3 and at 128^3;
  growth of the shell power through the turn within 2 per cent of the reference's (as M4);
- convergence: the largest per-shell deviation after the turn falls from 64^3 to 128^3 by at least 8 (order >= 3), or
  both are below 1e-4 (the lockstep floor of about 1e-4 of CHECK.md section 2a);
- the transfer T_RS per shell (mesh least squares over the shell's modes, N1 = 2.75 -> end) against my own
  integration within 1e-3 at every shell at 128^3 (`scripts/f12ana.py turn`, with `--p` the 128^3 run directory).
C2 (second order through the turn; decision 0069: first-order kick, the number depends on the completion):
- the ratio rms(even)/rms(odd) of R per mode at the last dump agrees between 32^3 (run of this package, README) and
  128^3 within 20 per cent if the second-order field is resolved by the mesh; a larger change is reported as "the
  even part is not converged in the mesh" and no second-order number of TQ is used.
C3 (spectator): the criteria of JOURNAL entry 2 at 128^3 (M2 own-field 1e-3/5e-3, chi-R correlation p > 0.01,
expectation p > 0.01), plus the mesh legs: per-shell spectator error against its own linear field at 128^3 below the
64^3 number; the even part of zeta at s2 = 1 (sign pair) at 128^3 within 10 per cent of 64^3 cell by cell in rms if
it is converged; the scale-2 test even(2)/even(1) = 4.00 +- 0.05.

## Not proposed

- A 256^3 turn ensemble (SPEC_MULTIFIELD section 8, 2.8 card-h) before C1's resolution leg holds.
- Any F7 f_NL run at physical amplitude: the delta-N f_NL of the double quadratic is O(1e-2) and its one-point
  skewness in a 128^3 box is about 1e-6 against a sampling scatter of order 1e-2 (README, part 2; predict run):
  not measurable; what a lattice can add is the paired, sampling-free second-order field (C2), not a bispectrum.
