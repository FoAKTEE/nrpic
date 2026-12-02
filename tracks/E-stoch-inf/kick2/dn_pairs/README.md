# kick2/dn_pairs: how the delta-N statistics depend on the second-order completion of the kicks (SCOUTING)

Helper of Track E, batch 59, 2026-12-02. Decision 0069 item 2(c), decision 0071 item 3. Processors only, 0
card-hours. Everything here is scouting: 32^3 boxes, not the G3 mesh. Predictions and outcomes: `JOURNAL.md`
(entries 1 and 3); proposed card entry: `CARDS.md`.

## Result (P32, 8 seeds, both signs, option on and absent at identical random numbers)

The G3 inflection deck at 32^3 with the band |n| <= 8 (nmax2 = 64, the G3 ratio k_max = N dk / 4), amplitude s = +-1,
seeds 20262000-20262007, executable `scratch/core/exe/core_kick-order2b/athena_cpu`; zeta read at the G3 reading time
N_f = N* + 10 with the G3 table map (map_rk4 of `zeta/zeta_reader.py`, phi_e of E-20261125-161456-8d3f43c; table
within 5.2e-9 of the full map on every cell). Runs: E-20261202-124925-ab2a243 (members), E-20261202-134629-b109c3c
(analysis, `results/dn_pairs.json`, `results/sizing.json`), E-20261202-135914-acbcc70 (figure).

| at N_f, mean +- s.e. over 8 seeds | option absent | on - off |
|---|---|---|
| variance of zeta (pair mean) | 4.4130e-3 | relative +6.1e-10 +- 0.7e-10 |
| skewness of zeta | 2.6868e-3 | +3.442e-7 +- 0.061e-7 (1.28e-4 of itself) |
| excess kurtosis of zeta | -3.4e-3 +- 1.8e-2 | +3.5e-9 +- 0.4e-9 |
| tail counts beyond +-2 and +-3 own sd | | none changed in any member |
| a_zeta (local coefficient of zeta's even part) | 6.7575e-3 | +8.656e-7 +- 0.075e-7 (+1.281e-4 relative; per-seed sd 2.5 per cent of the difference) |
| a_R (the state, R^NR) | 1.8906e-4 | -8.656e-7 +- 0.076e-7 (-0.459 +- 0.010 per cent) |
| a_zeta + a_R (the end-surface map's part) | 6.9466e-3 | -8e-11 +- 2.5e-10 |
| first-order (odd) parts | | equal to 1.8e-8 (zeta), 1.15e-8 (R, phi), 4.7e-9 (chi) of their rms |

![paired differences](fig/fig_dn_pairs.png)

`fig/fig_dn_pairs.png`: (a) |on - off| of the local coefficients against the reading time (zeta from N* + 5 on: the
delta-N map is no reading at N* + 2.5, where cells are still kicked); (b) per seed at N_f, in units of 1e-4 a_zeta:
Delta a_zeta, -Delta a_R and the map's part (zero); (c) the change of zeta's even part against O^2 for seed 0, with the
local term (44 per cent of the change is local).

Answers to the questions of the package:

1. What the option changes [VERIFIED for 32^3, band 8, runs above]: the skewness of zeta by +3.4e-7 (1.3e-4 of
   itself), the variance by 6e-10 of itself, the excess kurtosis by 3.5e-9, no tail count. My predictions (JOURNAL
   entry 1) expected 30 to 300 times more (D2, D3 magnitude, D8 refuted; D3 relation, D4, D5, D6 held).
2. How much of the "state" contribution moves: all of the change is in the state. The state's coefficient a_R moves
   by -0.46 per cent of itself and zeta's by exactly the opposite (the map's part a_zeta + a_R is unchanged to 1e-4 of
   the difference); the state's share of the delta-N skewness goes from 0.02722 to 0.02709. In G3 terms
   (GATE_REVIEW R2: map 0.0206, state -0.00089 at 128^3) the same fractional change would move the state's part by
   about 4e-6 [assumption T1, not measured at 128^3].
3. Whether the variance excess of (V) (+0.30 per cent) moves: no. Delta var / var = 6.1e-10, 2e-7 of the excess.
4. A 128^3 production set: 3 seeds x 2 signs x 2 options = 12 members, about 0.75 card-hours and 4.4 GB with lean
   dumps (`CARDS.md`), measures Delta a_zeta to better than a tenth if the per-seed scatter is no larger than at 32^3.
   Expected Delta skew at 128^3: 2.6e-6 to 4.1e-6 (two translations, `scripts/sizing.py`), 0.35 to 0.55 of the G3
   standard error of the skewness and 0.1 to 0.16 per cent of the G3 reach on the state.

Limits [JUDGEMENT]: one band (|n| <= 8) and one mesh; the band |n| 9 to 32 of G3 is kicked later and is not tested.
Two members of the family only (first-order kick, core's member with the Hamiltonian residual in K); a member that
puts it into Pi would act on phi's velocity, the quantity zeta is most sensitive to, and may move the statistics far
more: the bracket here is a lower bound (CHECK.md part 5). Decision 0069: every statistic of the curvature
perturbation beyond first order depends on the second-order completion of the kicks; for these two members and this
reading the dependence is the numbers above.

## Files

| path | what |
|---|---|
| `JOURNAL.md` | entry 0 (sources, choice of 32^3), 1 (design, predictions D1-D8), 2 (smoke test of the reader), 3 (outcomes, judgements, prediction P128) |
| `CARDS.md` | proposed card entry DN128 for the lead (not entered) |
| `inputs/gen_list.py`, `inputs/pairs32.list` | the 32 processor members |
| `inputs/usr_prod_k2.athinput` | the G3 deck with `noise_kick_consistent = true` (and its report of the first 4 calls) |
| `inputs/card128_on.athinput`, `inputs/card128_off.athinput`, `inputs/gen_card_list.py`, `inputs/card128.list` | proposed lean 128^3 decks and list |
| `scripts/run_list.sh` | runs a list on processors, one core per member |
| `scripts/dn_read.py` | reader: R^NR, zeta (G3 table map at the reading time, full map elsewhere and as check), pair moments, a_zeta, a_R, paired differences, figure |
| `scripts/sizing.py` | translation to 128^3: effect, scatter, seeds, card-hours, disk |
| `results/dn_pairs.json`, `results/sizing.json` | copies of the analysis outputs |
| `fig/fig_dn_pairs.png` | the figure |

## How to rerun (from the worktree root, processors)

    harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --package tracks/E-stoch-inf/kick2/dn_pairs \
      --cores 6 --purpose "..." -- env MAXJ=6 bash tracks/E-stoch-inf/kick2/dn_pairs/scripts/run_list.sh \
      tracks/E-stoch-inf/kick2/dn_pairs/inputs/pairs32.list '$NRPIC_RUN_DIR'                     # about 57 min on 6 cores
    harness/bin/nrpic-run submit ... --cores 6 -- bash -c 'python3 tracks/E-stoch-inf/kick2/dn_pairs/scripts/dn_read.py \
      "$NRPIC_RUN_DIR" --run <P32 run dir> --seeds 0-7 --procs 6 && python3 tracks/E-stoch-inf/kick2/dn_pairs/scripts/sizing.py \
      "$NRPIC_RUN_DIR" --dn "$NRPIC_RUN_DIR/dn_pairs.json"'                                       # about 11 min
    python3 tracks/E-stoch-inf/kick2/dn_pairs/scripts/dn_read.py OUT --run none --figure-only <analysis dir>

Disk written: 1.51 GB (P32, five dumps and two restart files a member), 2 MB analysis, 6 MB deck smoke test.

## Requests

- To the lead of Track E: enter DN128 of `CARDS.md` after core's card check q0156 is judged, or not at all if the
  lead takes the 32^3 bound as enough for now; quote the numbers above with "32^3, band |n| <= 8, two members" and the
  decision-0069 sentence. The note's statement on G3 can add: the second-order completion of core's member changes
  the delta-N skewness by about 1e-4 of itself at 32^3, far inside the G3 reach.
- To core: none for this package. (If a member with the Hamiltonian residual in Pi or in a local time shift is ever
  built, CHECK.md part 5, this package's list and reader measure it in an hour of processors.)
- To the orchestrator: none.
