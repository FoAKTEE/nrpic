# g3/scope_check: the lead's check of the G3 scope review (batch 45)

Checks findings B1-B3 of `../scope_review/SCOPE_REVIEW.md` with readers of the lead's own, and
reads L0. Predictions and outcomes: `JOURNAL.md`. Result: `../../scope/SCOPE_G3.md` section 13.

| Run | Script | What | Outcome |
|---|---|---|---|
| B-20261129-085358-f37c591 | check_b123.py | first attempt | FAILED (KeyError on raw-only rows), on record |
| B-20261129-085431-cd54fdf | check_b123.py | K1-K4: factor a, q, bracket (raw, wrong input), linear transient | K1, K4 hold; K2 part 1 refuted; K3 refuted (my input) |
| B-20261129-085800-8eb4cc6 | exact_rrel.py | K2', K3': R_rel in the exact band from 20 dumps; bracket from corrected rows | K2' failed, not refuted; K3' holds |
| B-20261129-085401-c5c3943 | newton_band.py | K5b: Newtonian pair in the band | holds (|R^N| <= 0.012) |
| B-20261129-085404-660493a | read_l0.py | L0, L0b, first reading | L0 flag wrong (history cadence), superseded |
| B-20261129-085851-76a4214 | read_l0.py | L0, L0b | L0 holds; L0b (i) holds, (ii) refuted |
| B-20261129-084952-09bf2f4 | population/scripts/analyze.py | --gw newton_s028 (the review's missing reading) | running at session end |

Figures (looked at): check_b123.png, exact_rrel.png, newton_band.png, read_l0.png in the run
directories under `/data/haiyangw/nrpic/scratch/B-emd-gw/`.
