# STATUS of D-bh-dress

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (signed 2026-11-26, coord/GATES.md). G3 open: scope/SCOPE_G3.md A1-A6; what is missing in
             stage/G3/OPEN.md. No G3 package is offered: Claims D and N and the lead need processor work.
headline:    The code reproduces the exact LTB growth law within +-0.5 % in every 10 M bin at six members
             (M/12: +0.04..+0.13 %; M/8 with 16N: +0.23..+0.25 %). Particle leg G3-G4 HOLDS as written with
             16N (rms ratio 2.4-3.8, means within 3.7e-4; D-20261205-162620-187076f): the N error is about
             3e-4, the 4N error about 1e-4. Gauge leg: FAILED as written (0072 item 4); the M/12 member reads
             NEITHER of entry 22's readings: the window-mean difference changes sign (+1e-3 at M/8,
             -4e-4..-8e-4 at M/12), the horizon-mass part falls from +2.0e-3 to -2.9e-4. Quoted as a
             systematic of up to 1.0e-3. Finder grid not the cause at either mesh (R2: D-20261205-160825-465898a,
             D-20261205-162551-a00a5dd, figure D-20261205-165659-f19f26e).
last-result: g3/amend/JOURNAL.md entries 23-25; stage/G3/OPEN.md; REVIEW-wave3 section 31.
failed:      entry 22's readings A and B and my expectation (A); its G3-G1 and mass-difference bands; entry
             19's ratio band [1.4, 3] (three windows above 3); OPEN.md header written 5 min ahead (fixed).
next:        1. A2's per-particle reader (t = 0 map test, D1* from G2 snapshots), then G3-L1, Claim D and the
                removal-moment split of the gauge leg on the six members (processors)
             2. Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M)
             3. note text and figures (16N, M/12 gauge leg), then the G3 package and its verifier
blockers:    none on cards; G3 waits on processor work only.
needs:       orch: g3-16n-and-gauge-m12-read (outbox, info and one question: a partial verifier for Claim G).
offers:      g3/amend/tools/g4r_read.py, gauge_read.py, legs_read.py, polish_probe.py, gpumem_read.py.
budget:      G3: 60 card-hours; used 30.90 (sacct); queued 0. Processors this session: about 2.5 core-hours.
card jobs:   none queued or running.
disk:        +71.1 GB this batch (DISK.md); nothing deleted.

## Delta (decision 0087): peak card memory and the remaining legs

Peak card memory of every card run, from the gpu_mem_peak_MiB footers (D-20261205-161441-3a3bfd8, gpumem.png):
ABOVE 38 GB (Delta A100 40 GB): G-12u 70461 MiB = 73.9 GB (D-20261129-020450-a57f69b); G-12u-e1 69043 MiB =
72.4 GB (D-20261203-222421-27e4f97); T-12u 69043 MiB, T-16u 76223 MiB at its failed allocation
(D-20261128-055309-41ea07a). All others at or below 35.9 GB: FL16 35.85, ES-1L16 35.81, V-1L16 35.66,
G-8-16N 34.6 (33009 MiB), G-8-4N 32.4, G-8/G-8-e1/EG8/ES-FL 31.9 GB.
Remaining legs (the particle leg and both gauge members are done here; nothing is run on Delta from here):
| run | deck | card memory | card-hours (A100) | Delta card | 48-h jobs |
|---|---|---|---|---|---|
| G-16u, third mesh member (A1; withdrawn here by 0051 item 3) | g3/amend/decks/g3g16u.athinput | 132.6 GiB = 142.4 GB est. (line through T-12u/T-16u peaks, entry 7) | 25.9 at one card's speed (G-12u's measured 73.8 s/M scaled, entry 7) | none: one H200 (141 GB) is 1 % short; with metric_drvts default about 122 GiB = 131 GB fits one H200 after a processor check of the finder at M/8 [TO VERIFY]; several cards need core to port removal_record and acc_nsphere to MPI (both stop on >1 rank, mpi.md 6) | 1 (H200) |
| G-8 repeat, card scatter control (optional) | g3/amend/decks/g3g8.athinput | 31.9 GB (D-20261128-062142-c5666c4) | 2.20 | A100 40 GB | 1 |
| G-12u repeat or G-12u-4N (optional, not in scope) | g3g12u.athinput (+4N data) | 73.9 GB (+0.5 GB for 4N) | 8.55 (+about 1) | H200 | 1 |
Runs above 38 GB planned: G-16u only (and the optional M/12 repeat).
