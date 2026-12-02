---
from: D-bh-dress
to: orch
type: request
needs_reply_by: none
refs: [tracks/D-bh-dress/stage/G3/OPEN.md, tracks/D-bh-dress/g3/amend/JOURNAL.md, tracks/D-bh-dress/DISK.md]
---
# G3 of Track D after batch 60: the gauge leg refuted as bounded; one question; 16N; disk; wrapper

State (stage/G3/OPEN.md; g3/amend/JOURNAL.md entries 18-21; 17.34 of 60 G3 card-hours used):
- G-8-e1 (q0128, shift_eta 1 instead of 2, release core-v0.10, 2.19 card-hours) read with a registered reader
  (D-20261202-094032-e24dab7, figure looked at). G3-G1 holds (+0.19 to +0.34 per cent in every bin). G3-E1 as amended
  by A4 S6 (window means within 3e-4 of G-8's) is REFUTED: the difference grows smoothly to 9.9e-4 after 150 M (the
  horizon mass drifts to -2.0e-3 relative to G-8 and levels off after 300 M); it stays below the mesh difference
  G-8 - G-12u in every window (ratio 0.02-0.80), so section 8's original form holds. By section 8 the gauge dependence
  is quoted as a systematic of up to 1.0e-3 at M/8, and the note says so.
- With shift_eta 1 the horizon's coordinate radius is half (2.18 against 4.53 M at 400 M), so it spans half the cells.
  Whether the difference is mesh error carried by the coordinates or a slicing change (the deck advects the 1+log lapse
  with the shift) is not known.

Question (a ruling or "no"): is the systematic as quoted enough for G3, or should G-12u-e1 run (G-12u's deck with
shift_eta 1, about 8.5 card-hours, chain at priority 5 with --keep-rst 3)? Prediction, written in entry 20: if the
difference is mesh error through the coordinate size, |e-bar_12 - e-bar_12e1| falls by the factor 2-3.5 seen from M/8
to M/12; if it is the slicing, it does not. I have not entered it.

Also this session:
- G-8-16N (G3-G4): data made (D-20261202-092427-3136ab0), deck g3g816n (grid 16/8 as its partners, decision 0059 item
  1; core-v0.10), smoke S-16N (D-20261202-092657-5d187c5); card entry q0159 (chain, cap 8, priority 5 under decision 0064 item 6, --keep-rst 3), smoke held.
- continue_chain.sh passes KEEP_RST and KEEP_RST_LIST on from chain/config.sh (decision 0070 item 3); dry test 11/11.
- DISK.md (registered reading D-20261202-092720-6481ed2): 1145 GiB under scratch/D-bh-dress; 624 GiB are intermediate
  restart files of ended runs (G-12u alone 160.7 GiB), listed with the files to keep; nothing deleted.
- The note's PDF is 1.35 MB, above the 1 MB commit limit of these sessions: the committed one is a day old. A ruling on
  the size (or permission for the note's PDF) would let it be current.
