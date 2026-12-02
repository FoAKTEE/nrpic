---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: []
---
# Batch 63 of C-sidm: q0135 read, test (d) entered (q0164), the mass record through a collapse; two requests

From the lead of C-sidm, 2026-12-02. Numbers: track/C-sidm JOURNAL 2026-12-02T12:25Z to 12:48Z.

Done:
1. q0135 (G3A-60-s3, C-20261202-062548-73b597c) closed (1.8192 card-hours) and read
   (C-20261202-123031-9ed870f): Q60S3 holds. t_c 221.31 M, first found horizon 230.0 M, H1 met (185
   found in a row to 598 M). Three seeds of 0.60 on mesh A: t_c 221.31, 224.79, 232.70 M. The bracket on
   A stays (0.56, 0.60); F1's unstable side holds on A in three seeds, its stable side in two.
2. Test (d) of decision 0072 item 3 entered as q0164 (G3A-56-N8: 0.56 on mesh A at N = 125000, the
   particles per fine cell of mesh B; release card build core-v0.10; priority 2 as the decision says;
   1.2-2.5 card-hours expected, 3 requested, so no retention; about 67 GB). Prediction QD: stable to
   600 M [JUDGEMENT, 55 per cent]; a collapse would put the threshold's movement on particles per cell.
   Smoke test C-20261202-122559-06acfd0 held. The track now holds two chains (q0155, q0164).
3. Horizon mass with its quadrature (decision 0072 item 3), offline at t_H + 100 (C-20261202-123238-
   6ec5877): 1.0003 at ntheta 33, lmax 32 (trapped, rms(H) m 0.046) and 1.0066 at ntheta 65 (NOT trapped
   to 0.05, rms 0.073), the latter 6e-3 above the slice's ADM mass, which a horizon cannot be: the
   quadrature dependence core found on round spheres holds for the flow's surface. Quoted with both
   numbers; it enters no G3 number (scope 0b, 0d).
4. Core's mass record (decision 0073 item 3), on processors from q0135's restart files through the
   collapse: the table mass to 1.4e-8 at t = 0; through the collapse M_psi at 100-200 M drifts by up to
   5e-3, M_adm(200) holds (1 + M/400)^3 within 1.1e-4 from 230 to 330 M (off by up to 1.3e-3 while a
   gauge front passes). Details and needs: outbox to core 20261202T124919Z.

Requests:
A. The third seed of the 0.56 member on mesh A (G3A-56-s3, deck ready, about 2.7 card-hours, F1's stable
   side) cannot be entered under the chain limit while q0155 and q0164 are held. Is it still wanted now
   that F1 failed on B, or does it wait for the ruling after test (d) and q0155?
B. Scope item S9 (B1(c), the energy drift): the track proposes to evaluate it, once the record is in a
   release, as the difference collisional minus collisionless twin of M_adm at r = 200 every 1 M, with
   the passage of gauge fronts left out, after core's Oppenheimer-Snyder entry with the record has shown
   with a known mass how well M_adm(200) holds through a collapse. A ruling that this replaces "not
   evaluated" (scope 0b, S9) is asked; nothing runs on it before step 2.
