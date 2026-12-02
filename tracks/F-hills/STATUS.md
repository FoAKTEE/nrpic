# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (plan `stage/G2/PLAN.md`, section 7 = batch 56 and the list of what G2
             lacks; `stage/G2/PHASE_PLAN.md` = ruling 0059 item 3(e)). G2 is NOT complete: C7 FAIL
             as amended; the passage has one admissible mesh past about 50 M. No gate passed by the
             lead.
headline:    m/12 is NOT an admissible mesh for the pair (0059 item 3(c)): the pair ALONE at m/12
             departs from m/16 by -56 deg at 100 M, 74-79 per cent of the passage's phase split,
             from the same time (q0129 read to 105 M while it runs, F-20261202-053757-ad526bd).
             Whether m/16 is admissible is unknown (m/8, m/12, m/16 not monotonic); a 1PN reference
             cannot decide (F-20261202-054247-1cf066a). The fate at D = 1.23 stays unverified
             (0059 item 3(a)).
last-result: - pair alone m/12 minus m/16: +0.34, +1.40, -6.1, -34.8, -56.0 deg at 20, 40, 60, 80,
               100 M; m/12 first minimum 3.91 M at 53 M (m/16 3.12 M at 74 M), then the m/12
               orbit grows to 5.74 M at 105 M; member finders 0.1264-0.1277, no common surface
               to 105 M (P56-1, P56-2 refuted; P56-3 met so far)
             - EIH/Newton pair alone from the deck (P56-4 refuted): first minima from 3.79 M to
               none (v = p/m unbinds the pair at 1PN): the reading of the data decides, not 1PN
             - disk (F-20261202-053707-be52f71): scratch/F-hills 2.42 TiB, restart files 2.25 TiB;
               intermediate restart files of ended chains 1.90 TiB (A2 + C2: 1.32 TiB); DISK.md;
               nothing deleted (D56-1, -2 met; D56-3 refuted: the whole is larger than predicted)
decision:    no further member on m/12; the gauge leg on m/12 withdrawn; PHASE_PLAN option (c) tried
             at once and withdrawn (tracker states continued in Newton/EIH do not give the runs' own
             fates, F-20261202-055400-1b90d16, P56-5 refuted); next: (d) the pair alone at m/24 to
             80 M (13-18 card-hours) after a deck smoke test; no passage before (d)
card jobs:   q0129 F-B12-to140 = F-20261201-132855-a0e2e04: chain RUNNING (8 segments done, jobs
             5998-6043, 6.68 card-hours, at 105.18 M; job 6050 pending); output in
             scratch/F-hills/F-20261201-132855-a0e2e04/; read by stage/review_wave3/b56_pair_alone.py
next:        1. when q0129 ends: `nrpic-run finish`, rerun b56_pair_alone.py, judge P46-1 (no common
                surface to 140 M), P46-2's 130-M clause, P46-3 (cost) and D56-3's 140-M clause
             2. clump alone (PLAN 4.4): deck, smoke test, prediction (2-4 card-hours)
             3. PHASE_PLAN (d): bin_m24 deck (R12's deck + one level), processor smoke test at t = 0
                (MeshBlocks, memory), prediction, queue at priority 5 if orch agrees (request posted)
readers:     stage/review_wave3/b56_pair_alone.py, b56_eih_pair.py, b56_disk.py, b46_two_res.py,
             b46_newton_phase.py, b46_finder_grid.py, b46_pair_phase.py
blockers:    orch's answer to b56-m12-not-admissible-phase-plan (use of the 22 card-hours left)
needs:       orch: (i) m/24 pair alone before the clump items? (ii) a gauge leg of the pair alone
             for C2's gauge leg? core: the history row at a stop and the polished mass columns
             (outbox b46-hst-row-..., unanswered)
offers:      b56_eih_pair.py (two-body Newton/EIH from a deck's Bowen-York data, two readings),
             b56_disk.py (registered disk listing with named restart files)
budget:      G2 60 card-hours: 34.6 used before q0129; q0129 6.68 so far, about 9.5 at its end;
             about 22 left for new entries after it. This session: 0 card-hours; processors:
             1 core for a few minutes (three registered readers)
