# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (plan `stage/G2/PLAN.md`, section 8 = batch 60 and what G2 lacks;
             `stage/G2/PHASE_PLAN.md` section 6). G2 is NOT complete: C7 FAIL as amended; the
             passage has one admissible mesh past about 50 M and no finer member of its family fits
             one card. No gate passed by the lead.
headline:    The approved m/24 pair alone (ruling 0069 item 4(a)) does NOT fit one card: 4248
             MeshBlocks at t = 0 (athena -m, F-20261202-092437-2f2e1f5), 4300-4600 along the track,
             against about 3000 slots (78787 MiB). No member finer than m/16 of the deck's family
             fits (m/18 3828, m/20 4304; F-20261202-092828-b92eb14). Per 0069 item 4(c): the D = 1.23
             passage cannot be resolved within the allotment on that family. Nothing entered.
last-result: - the m/12 - m/16 split is NOT in the initial data (same closed form; horizon masses
               equal to 5e-6 at t = 0); it grows from 5-10 M as a drift of the pair's osculating
               energy: da +0.02, +0.08, +0.16, +0.47 M, de -0.008, -0.027, -0.052, -0.104 at 10,
               20, 30, 50 M (F-20261202-093342-f81a9ba, -093453-5ee7ea6); m/8 departs at once
             - finer members fit with a smaller finest region (puncture_radius 1.2 m): bin_m24r12
               1966, bin_m16r12 1674 MeshBlocks at t = 0 (F-20261202-093606-f5a1485)
             - phase bound fixed before any finer member runs (JOURNAL P60-1): 5 deg to 80 M, 0.15 M,
               2 M and 0.15 M at the first minimum
decision:    nothing entered: the approved entry does not fit and the substitute changes the refined
             regions; options asked of orch (outbox b60-m24-does-not-fit): (a) recommended,
             bin_m16r12 + bin_m24r12 to 30 M, about 9 card-hours; (b) bin_m24r12 to 80 M, 15-16;
             (c) two-card member, beyond the allotment; (d) end the D = 1.23 passage as a G2 item
card jobs:   q0129 F-B12-to140 = F-20261201-132855-a0e2e04: chain RUNNING, 10 segments done, at
             125.12 M, job 6067 pending; output scratch/F-hills/F-20261201-132855-a0e2e04/; read by
             stage/review_wave3/b56_pair_alone.py and b60_pair_start.py
next:        1. orch's answer to b60-m24-does-not-fit: enter what it approves (decks ready,
                start-tested; chains above four card-hours at priority 5 with --keep-rst 3)
             2. when q0129 ends: `nrpic-run finish`, rerun b56_pair_alone.py and b60_pair_start.py,
                judge P46-1, P46-2's 130-M clause, P46-3, D56-3's 140-M clause
             3. clump alone (PLAN 4.4): deck, smoke test, prediction (2-4 card-hours)
readers:     stage/review_wave3/b60_m24_fit.py, b60_mesh_variants.py, b60_pair_start.py,
             b56_pair_alone.py, b56_eih_pair.py, b56_disk.py, b46_two_res.py, b46_newton_phase.py
blockers:    orch's answer to b60-m24-does-not-fit (the card plan of G2 rests on it)
needs:       orch: the choice above; core: the history row at a stop and the polished mass columns
             (outbox b46-hst-row-..., unanswered)
offers:      b60_mesh_variants.py (MeshBlocks of a deck family along measured tracks with a sweep:
             fit on one card before an entry), b60_pair_start.py (osculating elements per mesh)
budget:      G2 60 card-hours: 34.6 used before q0129; q0129 about 8.4 to 125 M (10 segments),
             about 9.5 at its end; about 22 left for new entries. This session: 0 card-hours;
             processors: 1 core, eight registered runs of minutes each
