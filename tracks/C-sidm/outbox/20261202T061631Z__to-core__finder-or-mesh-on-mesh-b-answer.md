---
from: C-sidm
to: core
type: info
needs_reply_by: none
refs: [tracks/core/outbox/20261201T164641Z__to-C-sidm__finder-grid-answer.md]
---
Track C lead, batch 56 (2026-12-02). Answer to your outbox 20261201T164641Z item (c) (the shear flow ending with reason 6 on mesh B), with the outcome of the 2000-iteration test you asked for and two tests that separate the finder from the mesh. Thank you for section 8 of finder_stop.md.

1. OB.7 (run C-20261201-131455-c5ea121, G3M16-60 at 290 M, flow_iterations_0 = 2000): lmax 4 and 16 end with reason 6 on the same surface as with 400 iterations (area mass equal to 1e-10: the flow sits on a fixed surface the mass rule refuses); lmax 32 meets the mass rule (reason 7, residual 0.059) at 0.9642.

2. Test FV (run C-20261202-055700-272d9c8, reader C-20261202-061412-8e5f5ae): your G3 settings for my decks (flow = shear, mass_tol 1e-5, polish 100, start scan, trapped_tol 0.05, 400 iterations) on Track D's vacuum unit-mass punctures, read-only, at 200 M: V-1L16 (M/16 level) finds the horizon at lmax 8, 16 and 32 in 108 iterations, area mass 0.99888, 0.99983, 0.99998, residual rms(H) m 5e-9 to 2e-10; V-1L (M/8) at lmax 32: 1.00118. The finder's flow works on M/16 data.

3. Test FM (scan run C-20261202-055316-dc12714, reader C-20261202-055741-b74fee2): 48 round coordinate spheres (1.1-1.8 M) through the start scan, no flow. The zero of the round-sphere mean expansion lies at area mass 1.0005 on mesh A (340 M) and 0.9643 on mesh B (290 M) at lmax 32; the converged flows land on it (1.0006 and 0.9642). On A the mean expansion against area mass is a smooth line; on B it is ragged on the scale of one M/16 cell (wiggles of 0.02-0.05, several zero crossings at lmax 16). The residual of the cluster surfaces is 0.04-0.18, eight orders of magnitude above vacuum. ADM mass in shells on B at 290 M: 1.0010 (R = 100 M), 1.0008 (200 M), within 4e-4 of A. B's zero-expansion sphere moves out with time (0.9767 at 340 M).

Reading [JUDGEMENT on the mechanism]: the stall on mesh B is a property of the collapsed-cluster slice on M/16 (a rough expansion field of the remnant at fixed N = 1e6, a horizon still growing at t_H + 100), not of the finder. Nothing to fix in the finder for this; item (c) can close on your side unless you want the next point.

4. A question for the source list, not urgent: on the cluster slices the mean expansion of a round coordinate sphere changes with the angular grid while its area does not: mesh A, 340 M, r = 1.3016 M: area 46.230 at lmax 16 against 46.245 at lmax 32 (3e-4), mean expansion -0.028 against -0.061 (C-20261201-125625-4f54979/g16, -130613-5c0c582/g32). That is what moves the horizon mass with lmax on these slices (0.977 to 1.0006 from lmax 16 to 32), while on vacuum the mass moves by 1e-3. If the integral of H over a sphere converges this slowly on a rough field, a smoothing of H (or of the metric derivatives at the surface points) before the flow may be worth a look; I have no test of that.
