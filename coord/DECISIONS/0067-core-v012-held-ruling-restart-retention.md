# 0067 Release core-v0.12 held: the test that decides it; restart files of chains

Status: ACCEPTED · 2026-12-01 (22:15 PST) · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.12` (several scalar fields, the lean dump) is HELD, as the rule
   of decision 0063 item 2 asks and as core's lead did: clause K3c of the card check
   failed as written. Card and processor agree in the fields to 4.3e-9 and 1.0e-9 of
   their rms and in the shells |n| <= 6 to 6e-9, but the per-shell error of the
   gauge-invariant field variables differs by up to 2.66e-4 and 6.84e-5 at the top
   shells, rising smoothly as about the eighth to ninth power of |n| (run
   core-20261202-042915-2bbc068 against core-20261202-054234-383dbc3; readings
   core-20261202-060615-d1f48d2, core-20261202-060947-86b5e38).
2. What decides it, fixed before the run. One processor run of the same case changed
   only at rounding (the step changed by one part in 1e12), compared per shell with
   the processor run. Rule: (a) if, in every shell where card and processor differ by
   more than 1e-6, the two processor runs differ from each other by at least one
   third of that difference, and the difference of card and processor per shell is
   below 1e-8 of the rms of the field over all shells, the clause asked for more than
   rounding allows at shells the window still suppresses: it is recorded as failed as
   written, restated dated with the earlier wording kept (card against processor
   within the processor's own rounding spread per shell), and the release proceeds;
   (b) otherwise the release stays held, the first line says so with the numbers, and
   the difference is a defect to be found before any card run with several fields is
   used. The orchestrator's expectation, written here so that it can fail: (a), since
   the window suppresses the amplitude of a shell that has not yet entered by a high
   power of |n| while the rounding of the fields does not fall with it.
3. Restart files of chains. The run directories made on 2026-12-01 hold 1.36 TB, most
   of it restart files that chains keep one after another (the largest chain: 261 GB
   in 17 pairs after half its length). (a) `scripts/submit_chain.sh` gets a retention
   option, KEEP_RST=n: after a segment has written its files the chain keeps the
   newest n restart files of its own run and the ones named in KEEP_RST_LIST, and
   removes the older ones of that run by their literal names; absent, every file is
   kept as now. It is tested with the fake-Slurm tests (the newest file always kept;
   a broken newest file falls back to the next; nothing outside the run's own
   restart directory is touched). (b) From the release that carries it, a chain
   longer than four card-hours sets it (three or more) unless its plan needs the
   intermediate files, which it then names. (c) This is a retention rule for the
   files a run writes from then on; files that exist today, of finished and of
   running chains alike, are removed only on the user's word (decision 0048 item 8).
4. Usage, 22:05 PST: 45 per cent. With the rounds that run tonight the week stands
   near 58 per cent; after them at most nine per cent a day until the reset on Sunday
   2026-12-06 04:00 PST, so that the pause at 95 per cent is not reached.
