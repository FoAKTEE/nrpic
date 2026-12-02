# CARDS: what a production measurement of F7 needs (proposals for the lead; nothing entered by this helper)

Helper future/f7, batch 59, 2026-12-02. Decision 0071 item 4: helpers propose, the lead enters in the order of
`future/QUEUE_ORDER.md` (F7 after F4 and F12). Costs from measured runs: a 128^3 inflection member about 0.04
card-hours (SCOPE.md lines 252-253; PLAN.md F5 "128^3 (96 x 0.04 = 3.8 card-h)"); a 256^3 USR member with the full
band |n| <= 64, 1702 steps, 0.617 card-hours (usr/README.md line 155, run E-20261121-075255-8cf90e7). Precision
scales from this package's runs: at 128^3 one mirrored pair measures the combined local f_NL of zeta to 0.97 per
cent (0.011074 +- 0.000009 over 128 pairs, run E-20261202-130356-ab71a7a), one unpaired box to 4 per cent
(Gaussian error 0.00047 at f_NL = 0.011).

Every number these entries would produce is a statistic of zeta beyond first order: decision 0069 applies; each
entry's reading states it beside every value.

## What needs no card time

| # | What | Input | Cost | Gives |
|---|---|---|---|---|
| F7-0a | `read_g3.py` on the paired mesh set of G3 (q0152 mesh 160, q0153/q0154 mesh 192, four seeds both signs) once read by g3's reader with `--save-fields` | the queued runs' zeta and R^NR maps | processors, about 5 min per 16 pairs at 128^3 (scales as N^3 log N) | mesh dependence of the bispectrum f_NL (0.011074 at 128^3) and of the state's non-local shape (-0.000505, chi^2 12964/128); with 4 pairs per mesh the combined f_NL to about 0.5 per cent, the state to about 1 per cent |
| F7-0b | `read_g3.py` on kick2/dn_pairs' option-on/off pairs (processors, this round) | their zeta maps | processors | the completion dependence of the state's part at 32^3/64^3 (scouting) |

## Proposed card entries (in the order I would enter them)

### E-f7-kick128 (decision 0069 item 2(c); only after the option `noise_kick_consistent` is released and card-checked)

- Deck: the G3 baseline deck (`g2prod/inputs/usr_prod.athinput` at 128^3 as in `g3/inputs/base*.list`), seeds 20262000-20262007
  (pairs 0-7 of G3, s = +-1), with `<scalar_field> noise_kick_consistent = true`; the option-off members exist (G3).
- 16 runs x 0.04 = 0.64 card-hours (request 0.8); dumps at t = 0 and tlim only, `dump_vars = phi Pi chi K alpha gxx gxy
  gxz gyy gyz gzz` (11 variables, 2 x 0.18 GB per run): 6 GB.
- Reading: g3's reader (`read_pilot.py --save-fields`, table map) then `read_g3.py` on the 8 new pairs and the 8 old ones.
- Prediction entry (to be copied into f7/JOURNAL before entry): zeta's combined f_NL changes only through the state's part
  (-0.000505 with the first-order kick); the end-surface map's 0.01158 is unchanged. The per-pair scatter of the state's
  f_NL is 4.9e-6 (128 pairs, se 4.3e-7), so 8 pairs resolve a change of the state's part of 1 per cent of itself
  (5e-6) at 3 standard errors. Decision 0069 item 2 measured second-order phi changes of 4-46 per cent; I expect the
  state's f_NL to move by more than 10 per cent of itself and zeta's by less than 1 per cent. Refuted if the state's part
  does not change beyond 3 s.e. (then the completion does not reach this statistic) or zeta's moves by more than 4.5 per
  cent (more than the whole state part: then the map's part depends on the completion too).

### E-f7-usr256 (F7-b inside USR: squeezed configurations whose legs all exit during USR)

- Why: at 128^3 the band is |n| <= 32 and modes exit during USR for |n| >= 13 (journal entry 1), so every configuration
  inside USR has k1/k3 >= 0.4. Squeezed USR configurations (k1/k3 <= 1/4 with |n| >= 13) need |n|_max >= 52: 256^3 with
  the full band |n| <= 64 (`usr/inputs/modes_usr_n4096.txt`, noise_nmax2 = 4096).
- Deck: `usr/inputs/usr_256.athinput` family (the G2 production deck U256) with mirrored seeds, dump_dt = tlim,
  `dump_vars = phi Pi chi K alpha gxx gxy gxz gyy gyz gzz` (the lean deck `future/round1/inputs/usr256_s.athinput` lacks
  alpha, which g3's reader uses, and has nmax2 = 1024: neither fits this entry as it stands).
- 4 mirrored pairs = 8 runs x 0.62 card-hours = 4.9 card-hours (request 6, a batch of 8 or two of 4); disk 8 x 2 x 1.48 GB
  = 24 GB (two dumps per run) plus end restart files only if the chain needs them.
- Reading: g3's reader at 256^3 (cost about 8 times the 128^3 one), then `read_g3.py` with edges extended to 64 and an
  edge at 13 (a `--edges` option is to be added; the bins of this package stop at 32).
- Prediction entry: the USR-squeezed subset gives the same local value as all configurations (about 0.0111 at the same
  N_e; the box differs, so the absolute value is re-measured), not 5/2: the smooth end erases the USR value
  (1712.09998v2 nonattr7.tex L124-125, L689-697). Precision: about 0.35 per cent per pair on the combined value (8 times
  the modes of 128^3), so 4 pairs give 0.2 per cent; the USR-squeezed subset alone about 1-2 per cent. Refuted if the
  USR-squeezed subset exceeds the combined value by more than 3 s.e. (a USR remnant survives the end).

### E-f7-tens128 (F7-d): NOT proposed now

Reading R2 (journal entry 4) found the tensor-on boxes consistent with zero and the induced mixed signal 2.6 x 10^6
times below the kicked tensor field; R2b (entry 5) measured that induced signal on 16 existing scalar-only G3 pairs to
0.2 per cent at no card cost. A mirrored tensor-on pair set (`noise_mode_scale = -1` and `noise_tensor_scale = -1` for the m
member; pair means cancel every term odd in the first-order fields) would only be needed for statistics that need the
tensor sources, e.g. <zeta h h> (the modulation of the kicked tensors by zeta), which this package has no estimator for
yet. Cost if wanted later: 8 runs x 0.05 = 0.4 card-hours, 1.5 GB with lean dumps.

### F7-0c (no card time): the remaining G3 pairs

`read_g3_tensor.py --pairs 16-127` on the existing final dumps (about 15 minutes on 4 cores) gives the induced mixed
amplitude to about 0.08 per cent and a per-configuration shape of the induced <zeta zeta h> (the reader would first save
the per-configuration even part, which it does not yet).

## Not proposed

- More 128^3 boxes for the amplitude of zeta's f_NL: the 128 existing pairs already give 0.085 per cent.
- Any slow-roll (SR) tensor or mixed bispectrum entry: the expected tree-level amplitude is of order P_T^2 (kb survey F7),
  far below what a box resolves (journal entry 1); R2 bounds it from the existing boxes.
- The F12 turn at physical amplitude (already REJECTED in PLAN.md section 8, A-F12).
