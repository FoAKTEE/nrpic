# JOURNAL of F-hills

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T14:55Z  session F-hills lead (wave 1, after the four helpers)  commits 1e2c30f..(this session)

Helpers' journals: `novelty/JOURNAL.md`, `newton3/JOURNAL.md`, `geodesic_binary/JOURNAL.md`,
`three_punctures/JOURNAL.md` (predictions and outcomes of their 60 registered runs).

### Predictions of the lead's checks (written before the runs)

- V1, rerun of newton3's unit tests (`newton3/scripts/run_tests.py`): all 10 pass, as in
  F-hills-20261115-133436-8bfc259. Refuted by any failure.
- V2, rerun of geodesic_binary T1-T4 (`geodesic_binary/tests/t{1,2,3,4}_*.py`): T1 metric
  identities <= 1e-15 and finite-difference derivatives <= 1e-9; T2 positions within 4e-8 r_g;
  T3 proper period within 2e-4 of the tide-corrected value for r_mid >= 13.4; T4 relative
  orbit within 5e-8 a0. Refuted by any number larger than these.
- V3, rerun of `novelty/scripts/scale_estimate.py`: bounds 4 q^(2/3) = 18.57, 86.18, 400.0;
  r_mb = 4.000000 M; Peters time 6328 GM/c^3 at a_b = 30 r_gb, q = 10. Refuted by any digit
  that differs.
- V4, independent restricted parabolic problem (my own code from SKR prp.tex:229-259 and the
  energy of prp.tex:350-357, SciPy DOP853, 600 phases, start 10 r_t, survival = bound with
  apocentre inside half the Hill radius at f = 0.98 pi): P_dis within 0.01 and the
  phase-averaged |E| within 2 percent of newton3's `coplanar.npz` (run
  F-hills-20261115-130237-cbfaf6b) at prograde D = 0.1, 0.5, 1.0, 1.5, 2.0 and retrograde
  D = 0.1, 0.2, 0.3, 0.38. Refuted by a larger difference at any D (the phase grids differ, so
  0.01 allows about six phase cells at each of two edges).
- V5, independent full Newtonian integration (my own code) of the start state in
  `three_punctures/inputs/hills_q10_m8.athinput` and `hills_q4_m8.athinput`: total momentum
  below 1e-9, barycentre at the origin within 1e-8; centre-of-mass orbit of the binary about
  M has pericentre 8.0 +- 0.1 (9.82 +- 0.1 for q = 4) and eccentricity 1.00 +- 0.01; outcome
  m1 ejected / m2 bound to M with E1 = +1.75 +- 0.05 and E2 = -1.84 +- 0.05 units
  (q = 4: +1.53, -1.63), closest approach of m2 to M 5.6 +- 0.2. Refuted otherwise.
- V6, geodesic baseline of the same two configurations (geodesic_binary `hrna.py`, hole fixed,
  members start at the NR positions relative to M with the Newtonian velocities relative to M
  read as coordinate velocities): the binary is separated in HRNA as in Newton; the captured
  member's Schwarzschild orbit has a pericentre below 6 M and plunges (r < 2.5 M) within two
  radial periods, at most 400 M after the start [JUDGEMENT from the three_punctures caveat
  (ii)]; the ejected member's energy is within 30 percent of the fixed-hole Newtonian value.
  Also a scan of 180 release phases at r_p = 8, a0 = 3, mb = 0.1, prograde, with law = newton
  and hrna (2404 conventions): separated fractions within 0.1 of newton3's full three-body
  0.878 (start 4 r_t; run F-hills-20261115-130342-0471114) for Newton with a fixed hole, and
  HRNA higher than Newton. Refuted if HRNA keeps the captured member bound for more than two
  radial periods, or if its separated fraction is lower than Newton's.

### Outcomes of V1-V6

- V1 (run F-hills-20261115-144857-b5b0bce): 10 of 10 newton3 tests pass. Confirmed.
- V2 (runs F-hills-20261115-144919-b5b0bce T1, -144922- T2, -144927- T3, -144935- T4, all
  -b5b0bce): T1 identities 4.4e-16, derivatives 1.0e-10, Kerr-Schild metric equal to
  python/nrpic to 2.2e-16; flat-space binary eccentric at 5.0e-7 (mb = 1e-6) as the helper
  found; T2 positions within 3.5e-9 to 3.4e-8 r_g; T3 1.09e-4; T4 4.2e-8 and 4.3e-8 a0.
  Confirmed.
- V3 (run F-hills-20261115-144954-b5b0bce): 905 numbers of the novelty scale estimate
  identical to the helper's JSON. Confirmed. By hand: r_t/r_g = (a_b/r_gb) q^(-2/3) from
  r_t = a_b q^(1/3) and r_g = q r_gb; Peters (5/256) a^4/(m1 m2 (m1+m2)) with m1 = m2 = m_b/2
  gives (5/64)(a_b/r_gb)^4 G m_b/c^3 = 6328 GM/c^3 at a_b = 30 r_gb, q = 10.
- V4 (run F-hills-20261115-145246-090f5dc, figure fig_v4_restricted): prograde P_dis within
  0.002 and phase-averaged |E| within 0.2 percent at all five D; retrograde within 0.009 at
  D = 0.1-0.3, but at D = 0.38 P_dis 0.172 against 0.193 and |E| 8 percent off. Prediction
  REFUTED at retrograde D = 0.38 (|E| also beyond 2 percent at D = 0.3: 2.0 percent). My
  classification left 49 of 600 samples "bound but wider than half the Hill radius" at 30 r_t
  and counted them as survivors; newton3 reruns such samples to 300 r_t. Test V4b below.
- V5 (run F-hills-20261115-145251-090f5dc): the input file's state has total momentum 1e-10,
  barycentre at the origin to 2e-11, centre-of-mass conic e = 1.00006 and r_p = 7.9965
  (q = 4: 1.0002, 9.809), binary a = 3.036, e = 0.029. Outcome m1 ejected, m2 bound with
  a = 7.55, e = 0.247, pericentre 5.68, closest approach 5.64; E2 = -1.845 units (helper
  -1.845). But E1 = +1.663 units at t = 1500 against the helper's +1.754: prediction REFUTED
  for E1 (q = 4: 1.640 against 1.53, also refuted). Candidate cause, to be tested in V5b: the
  two-body energy of the ejected member with M alone oscillates because M orbits the
  barycentre of (M, captured member).
- V6 (same run, figures fig_v5v6_q10, fig_v5v6_q4): the geodesic baseline disagrees with the
  Newtonian one on the fate of the members. q = 10 from the NR coordinate state: HRNA sends
  m1 into the hole (r < 2.5 M at t = 97, the first pericentre) and ejects m2 with +1.16 units;
  the fixed-hole Newtonian law ejects m1 (+1.89) and keeps m2 bound (pericentres 5.9 M). The
  2404 construction (CM on the Schwarzschild parabola r_p = 8, release at 4 r_t, the NR
  binary orientation) gives the same: m1 plunges, m2 ejected with +0.69. Phase scan of 180
  release phases: Newton (hole fixed) separates 0.889 (newton3 full three-body 0.878), no
  member below 2.5 M; HRNA separates 1.0 and in 0.944 of the phases a member crosses 2.5 M.
  q = 4 (r_p = 9.82): from the NR state HRNA keeps m1 bound (pericentre 7.3) and ejects m2
  (+0.97), the 2404 construction plunges m1; scan: 0.933 of the phases lose a member below
  2.5 M. My prediction that the captured member plunges was right in direction but the member
  that plunges is the one Newton ejects; "HRNA separates more than Newton" holds. The
  prediction is CONFIRMED for the plunge and the separated fraction, REFUTED for "the
  ejected member's energy within 30 percent of Newton" (0.69-1.16 against 1.89).
  [JUDGEMENT] Reason to expect it: a parabolic member needs L >= 4M to avoid the plunge; the
  CM has L = 4.62 M at r_p = 8 and the binary's internal speed (0.09 c per member) changes a
  member's L by about r_p x 0.09 = 0.7 M, so one member falls below 4 M in most phases.

### Predictions of V4b and V5b (before the runs)

- V4b: rerunning my 600-phase retrograde samples at D = 0.3 and 0.38 to an end radius of
  300 r_t, P_dis is within 0.01 of newton3 (0.372, 0.193) and |E| of the disrupted within
  2 percent. Refuted otherwise.
- V5b: in the q = 10 and q = 4 Newtonian runs from the input files, the two-body energy of
  the ejected member with M oscillates after t = 300 with the radial period of the captured
  member (about 120 M) and an amplitude of 0.05 to 0.2 units, so that the helper's value
  (read on the outbound conic at 30 r_t) and mine (t = 1500) both lie inside its band; its
  energy against the barycentre of M and the captured member, mu' (|v - v_cm|^2/2 -
  (M + m_c + m_e)/r), is constant within 0.01 units after t = 300. Refuted if the two-body
  energy with M is constant to 0.02 units after t = 300.

### Outcomes of V4b and V5b

- V4b (run F-hills-20261115-145544-a314517): with the 22 and 49 wide-bound samples rerun to
  300 r_t, retrograde P_dis 0.373 and 0.193 against newton3's 0.372 and 0.193; |E| of the
  disrupted 0.2797 / 0.2807 and 0.1170 / 0.1174. CONFIRMED: newton3's restricted scan is
  reproduced by independent code at all nine (sense, D) points; the V4 difference was my
  classification. One SciPy step-size warning (a near-collision sample) is on record.
- V5b (run F-hills-20261115-145559-a314517, figure fig_v5b_energy): the two-body energy of
  the ejected member with M oscillates with the captured member's period (about 125 M)
  between 1.47 and 1.85 units (q = 10) and between 0.99 and 1.72 units (q = 4); against the
  barycentre of M and the captured member it is constant to 3e-5 (q = 10) and 2e-4 (q = 4)
  units after t = 300, at +1.613 and +1.312 units. CONFIRMED for q = 10; for q = 4 the
  amplitude (0.37 units) exceeds my predicted 0.2. Consequence (a defect of newton3, not of
  the integration): `threebody._pair_energy` reports each member's energy against M alone;
  at finite M/m with one member captured this is not conserved, so the helper's E1 = +1.75
  (q = 10) and +1.53 (q = 4) depend on the read-out time; the conserved values are +1.613
  and +1.312. newton3's finite-mass-ratio energies (fig_finite_q, P3 at M/m <= 100, the
  three_punctures phase scans) need the barycentric definition; outcome classes (sign of the
  energies) are affected only near E = 0.

### Prediction of V7 (pericentre scan for the first passage), before the run

V6 showed that at the helper's first configuration (q = 10, a_b = 3 M, r_p = 8 M) the
geodesic baseline sends a member below 2.5 M in 94 percent of the phases, where the
Newtonian baseline has none. V7 scans r_p = 7-13 M (q = 10, a_b = 3) and 9.82-16 M (q = 4,
a_b = 5), prograde, 180 phases, start 4 r_t, with newton3's full three-body driver and with
geodesic_binary's hole-fixed newton and hrna laws. Prediction: the HRNA plunge fraction falls
with r_p and is below 0.3 at r_p = 12 M for q = 10; the full Newtonian separated fraction
stays above 0.5 up to r_p = 12 M (D = 1.86); so a window with both exists at q = 10 between
r_p = 10 and 12 M. Refuted if no scanned r_p has HRNA plunge fraction < 0.3 together with
Newtonian separated fraction > 0.5.

### Outcome of V7 (run F-hills-20261115-145915-71abf93, figure fig_v7_rp_scan)

q = 10, a_b = 3 M, prograde, start 4 r_t, 180 phases (r_p = 7, 8, ..., 13 M):
full-Newton separated fraction 0.90, 0.88, 0.83, 0.76, 0.70, 0.59, 0.22 (member inside 4 M:
0.62 at r_p = 7, 0.06 at 8, <= 0.03 beyond); fixed-hole Newton 0.91 ... 0.47, 0.00; HRNA
separated 0.97-1.00 at every r_p, a member below 2.5 M in 0.96, 0.94, 0.89, 0.86, 0.78,
0.69, 0.30, one-ejected-one-bound in 0.03 ... 0.27, 0.66. q = 4 (a_b = 5, r_p = 9.82-16):
full Newton 0.84 to 0.54, HRNA separated 0.94-0.99 with plunges 0.94 to 0.67. Prediction
REFUTED: no scanned r_p has an HRNA plunge fraction below 0.3 with a Newtonian separated
fraction above 0.5; at r_p = 13 M (q = 10) HRNA separates 0.98 of the phases where full
Newton separates 0.22. [JUDGEMENT] HRNA is outside its own consistency condition here
(a_b/r_p = 0.23-0.43 against about 0.1 in 2404's examples, appendix.tex:8 per the helper;
the hole is held fixed although q = 10), so it is a frame, not a truth; but both reasons
for its plunges (members with L < 4 M; stronger relativistic tides) are physical and the
NR passage will tell. Decision for the G1 run: keep the helper's configuration r_p = 8 M,
where both baselines are robust over phase and disagree in kind (Newton: no member inside
4 M in 94 percent of phases; HRNA: a member below 2.5 M in 94 percent).

Correction to the V7 entry above (checked at the source): 2404.16270 defines its consistency
parameter as alpha = a / R_curv with R_curv = (r/r_g)^(3/2) r_g (article.tex:272-274), and
reports alpha up to about 0.1 at pericentre in its own examples (appendix.tex:8). For
a_b = 3 M this is 0.13 at r = 8 M and 0.064 at 13 M, i.e. the same as the paper's own peak
values, not "0.23-0.43" (that was a_b / r_p). HRNA's main limitation for our runs is the
fixed hole at q = 10 (and 4), not alpha.

### Session summary (lead, wave 1)

did: checked the four helper packages from their artefacts (V1-V3 re-runs, V4/V4b independent
restricted problem, V5/V5b independent integration of the G1 inputs, V6/V7 geodesic baseline of
the G1 configuration and an r_p scan); looked at the figures relied on (newton3: skr_curves,
bkrs_and_h1, finite_q, general_pdis_energy, full_vs_restricted, start_distance;
geodesic_binary: s1_sepfrac, strong_rp, c2_r0; three_punctures: newton_choice, mesh_count,
mesh_count_b, junk; novelty: scale_plane, cost; lead: fig_v4_restricted, fig_v5v6_q10,
fig_v5v6_q4, fig_v5b_energy, fig_v7_rp_scan); wrote the G0 package (stage/G0/SCOPING.md,
EVIDENCE.md, OPEN.md), stage/G1/STATUS.md with the named passage P1, 14 outbox files, STATUS,
HANDOFF, RISKS.
found: the helpers' central claims hold where checked; newton3's finite-q member energies are
not conserved (V5b); the geodesic and Newtonian references disagree in kind at q = 10,
r_p = 7-12 M (member captured in 69-96 percent of phases against none; V6, V7).
evidence: runs F-hills-20261115-144857-b5b0bce, -144919-, -144922-, -144927-, -144935-,
-144954-b5b0bce, -145246-090f5dc, -145251-090f5dc, -145544-a314517, -145559-a314517,
-145915-71abf93; helper journals novelty/JOURNAL.md, newton3/JOURNAL.md,
geodesic_binary/JOURNAL.md, three_punctures/JOURNAL.md.
changed my mind about: the first passage is no longer expected to be a clean "eject and capture"
Hills event; it is a test between Newtonian capture and relativistic plunge. The novelty
helper's cost (24 card-hours) is replaced by three_punctures' measured 39.
open: OPEN.md of G0 (stage check, second agent, allotment, mass ratio, release of
core/multi-puncture, newton3 energy fix, unverified locators).
failed predictions this session: V4 (retrograde D = 0.38, my classification), V5 (E1 values,
newton3's energy definition), V6 (ejected-member energy within 30 percent), V7 (no plunge-free
window), V5b amplitude at q = 4.

## 2026-11-19T14:55Z  session F-hills lead (wave 2b)  commits f9422309..(this session)

Main merged (634a7882); decisions 0016 and 0017 read. The wave-2 lead was cut off on 2026-11-15
before writing anything (no REVIEW file, no uncommitted lead files; the only untracked file,
`eih/scripts/scan_figs.py`, belongs to the wave-3a helper eih, which works in this worktree at
the same time and commits its own files). Helper reports read: wave 2
(`scratch/orch/wave2_reports/F-hills.md`: newton3_fix, note, nr_first, second_check) and wave 2b
(nr_finish). Card queue at 14:49Z: our job 4640 (S2g) pending behind 12 jobs of other owners.

### Predictions of the lead's checks (written before any of them ran)

V8 (nr_finish, from the raw AthenaK files with a script of my own, `stage/review_wave2/
review_check.py`, not using `nrread.py`):
a. S3 and S2 logs: fatal "1632 ... exceeds max_nmb_per_rank = 1600"; last logged cycle and the
   tracker's last row give t = 21.97 m (S3, cycle 703) and 14.22 m (S2, cycle 455).
b. Horizon summaries: a row equal to its predecessor in columns 3-12 is a failed search; S3 has
   5 such rows (t = 1.0-3.0), S2 2 (t = 1.0-1.5); the first row with hrms < 1e-3 is t = 3.5,
   mass 1.00789 (S3) and t = 2.5, 1.00618 (S2); window medians (hrms < 1e-3) give the drift from
   t = 4-6 to 12-14 as +5.1e-4 (S3) and +8.5e-4 (S2), each within 0.3e-4.
c. Tracker speed ratio f = [x(14) - x(10)] / 4 / (P/M_ADM) with P/M_ADM = 0.25/1.039063: within
   0.01 of 0.468 (S3) and 0.757 (S2); |y|, |z| below 1e-14 throughout.
d. P1 smoke: 1716 MeshBlocks at the start and 1744 at cycle 400 in the log; zone-cycles per
   second / 16^3 = 2057 +- 1 MeshBlock-cycles per second; peak card memory 70847 MiB; the three
   trackers' first rows equal the input positions within 1e-8; horizon at t = 0: m1 0.12778,
   heavy 0.99607, m2 NaN; failed searches (NaN or repeated rows) 1, 2, 17 of 25.
   Refuted (for the helper's numbers) if any value differs beyond the stated tolerance.
V9 (GR reading of the start states; my own implementation of the test-particle invariants of a
Schwarzschild hole in isotropic coordinates, not `second_check/nr_invariants.py`):
a. q = 10 (`three_punctures/inputs/hills_q10_m8.athinput`), hole frame, M_h = M: reproduces the
   second check's centre-of-mass E = 0.99925, L = 4.19 M and turning point r_S = 5.77 M within
   0.01 M (refuted otherwise).
b. q = 4 (P1, `nr_first/inputs/p1_q4.athinput`): hole frame, M_h = M: E about 1.004 (unbound),
   L about 4.95 M, not captured, turning point r_S between 8.5 and 9.8 M (the Newtonian 9.81 M
   shrinks less than at q = 10 because L is further above the capture value 4 M); with the hole
   at rest or with M_h = M + m_b the centre of mass is bound (E < 1) with L/M_h about 3.96, at the
   capture boundary [JUDGEMENT; refuted if the hole-frame reading captures the centre of mass].
   Consequence planned: if (b) holds, P1 stays as prepared (both baselines start from the same
   state, so the comparison does not need a GR parabola); if the hole-frame reading captures the
   centre of mass, P1 is not submitted and the momenta are rebuilt first.
V10 (newton3_fix): the 15 unit tests pass at this commit; `results/passages.json` at q = 4 has
m1 ejected with +1.3119 units and m2 captured with a = 7.746, e = 0.2503 (README table).
V11 (note, second_check): the note helper's two differences hold: V4/V4b summaries show retrograde
D = 0.1 and 0.2 only in V4, with |dP| 0.0023 and 0.0063; the q = 4 m/16 trees at puncture radius
1.8 are 2514 / 2864 / 2568 in run F-hills-20261115-131933-907e5fe.

### Outcomes of V8-V11

V8, run F-20261119-145434-82c05f2 (`review_nr.json`, `fig_review_nr.png` of the run, read): all
met [VERIFIED].
a. Both logs end with "1632 ... exceeds max_nmb_per_rank = 1600"; trackers end at iteration 703,
   t = 21.969, x = 2.2034 (S3) and 455, t = 14.219, x = 2.2168 (S2).
b. Failed searches 5 (S3: t = 1.0-3.0) and 2 (S2: 1.0-1.5); first search with hrms < 1e-3:
   t = 3.5, 1.007886 (S3) and t = 2.5, 1.006176 (S2); t = 0: 0.999087 (hrms 4.6e-3, mean radius
   0.477 m) in both; drift of the window medians t = 4-6 to 12-14: +5.15e-4 (S3), +8.55e-4 (S2);
   spin at most 1.1e-4 m^2. The t = 0.5 search (0.98594, hrms 1.9e-2) is "found" by AthenaK's
   test and is a poor surface, as the helper says.
c. f over t = 10-14: 0.468 (S3), 0.758 (S2); |y|, |z| at most 2.5e-15.
d. P1 smoke: 1716 at the start, 1744 at cycle 400; 8.427e6 zone-cycles/s = 2057.4 MeshBlock-cycles/s;
   peak 70847 MiB; first tracker rows within 4.1e-9 of the input positions; t = 0 masses m1
   0.127780, heavy 0.996068, m2 NaN; failed searches 1, 2, 17 of 25; good searches (hrms < 1e-3)
   16, 16, 0 in t <= 1.56 M. Cost at 2057.4: 16.9 / 18.4 / 20.1 card-hours for 1744 / 1905 / 2080
   MeshBlocks, the helper's numbers.
V9, run F-20261119-145449-245e984 (`review_gr.json`, `fig_review_gr.png`, read): (a) met: q = 10 hole
frame E = 0.999253, L = 4.1944, turning point r_S = 5.775 M (second check: 0.99925, 4.19, 5.77).
(b) met: P1 (q = 4) hole frame E = 1.00420, L = 4.952 M, not captured, turning point r_S = 9.25 M
(Newtonian conic r_p = 9.809 M, e = 1.00023); hole at rest: E = 0.9917, L = 3.962, not captured,
turning point 4.66 M just outside the barrier top at 4.04 M; M_h = M + m_b: captured. So at q = 4
the GR reading moves the centre-of-mass turning point by 6 percent in the natural (hole-frame)
reading, against 28 percent at q = 10; the two other readings put it at the capture boundary.
Consequence as planned: P1 keeps its input (both baselines start from the same state, E6).
V10, run F-20261119-145509-fb91531: 15 of 15 newton3 tests pass at 82c05f2e: met. passages.json:
q = 4 m1 ejected +1.31191 units, m2 captured a = 7.7458, e = 0.25027, first pericentre t = 122.1;
q = 10 +1.61272, a = 7.547, e = 0.2474: met. These equal the wave-1 lead's own barycentric values
(V5b: 1.31187, 1.61267) from a different integrator, so the corrected definition is confirmed by
two codes; its derivation in the README was read, not re-derived.
V11: met. `stage/G0/checks/v4_summary.json`: retrograde D = 0.1 and 0.2 only in V4, |dP| 0.0023
and 0.0063, |dE|/E 0.004 and 0.012 (with 8 and 14 ambiguous samples not followed on); V4b covers
retrograde D = 0.3 and 0.38 only. So "all nine agree within 0.002 and 0.4 percent" (wave-1 lead,
EVIDENCE.md V4b row, G1 T1, STATUS) is WRONG for two points; corrected in the G1 package.
`mesh_count_b.json` of F-hills-20261115-131933-907e5fe: q = 4 m/16 at puncture radius 1.8 gives
2514 / 2864 / 2568.5 MeshBlocks and 44.8 card-hours (SCOPING section 9 printed the radius-1.2 row,
2416 / 2654 / 2348, 41): corrected in SCOPING.md section 9.
Small fix: `nr_first/results/e3_single_analysis.json` and `figures/fig_e3_single_gauge.png` were
made before the horizon reader was fixed; rerun F-20261119-145619-8246322 replaces them (found/
missed 39/5 and 27/2; figure read: failed searches no longer drawn as masses).

### P1: decision (lead) and prediction, written before submission

Did the single-puncture runs and the smoke pass their criteria (`nr_first/JOURNAL.md` E3, E7)?
- Smoke (E7): every run-health criterion met (tree 1716 -> 1744, rate 2057, memory 69.2 GiB of 80,
  trackers at the input positions, no non-finite value, H at t = 0 equal to the processor value);
  one prediction failed: the first-search horizon masses (m2 not found at t = 0, the heavy hole's
  first searches fail 17 of 25 times in 1.56 M). That is a finder limitation in the first
  0.5 M (members) to about 4 M (heavy hole), not a health failure: masses are read after it.
- S3, S2 (E3): what the passage depends on was met: tracker symmetric to 2.5e-15, settling with
  the members' damping of P1 (eta m = 0.25) measured (f = 0.76 by t = 4 m, flat), constraint norm
  flat (5e-5), no non-finite value, horizon drift with eta m = 0.25 1.7 times that of eta m = 2
  (inside the predicted factor two). Failed: the first-search mass (0.9991 instead of
  1.006-1.010), S2 reaching f = 0.8 (0.774), the cost (tree twice the prediction); and the runs
  stopped at t = 22 m and 14 m of 90 m, so the junk energy of a member is not measured. The stop
  is the single-puncture input's slot limit (1632 > 1600), explained block by block by E11 and
  confirmed by V8a; it does not carry over to P1, whose tree was measured on its own input (smoke,
  50 regrids) and along the Newtonian track (wave 1: at most 2080; with core's 11 percent AMR
  growth 2309) under its limit of 2700. The junk of the three-hole data is measured by P1 itself.
Verdict [JUDGEMENT]: the criteria that bear on running P1 are met; the failed predictions and
the missing junk measurement are recorded and do not block it. P1 is submitted.
Gauge [JUDGEMENT from S2/S3]: constant shift_eta = 2 (eta M = 2, eta m = 0.25), release core-v0.3
card executable behind the tracker wrapper: the members' trackers settle in 4 m with eta m =
0.25 but are still accelerating at 22 m with eta m = 2, and coordinate trajectories are what the
passage is read from; the price is a 1.7 times faster horizon-mass drift and a 25 percent smaller
coordinate horizon (7 cells). Core's mass-scaled profile is untested with three holes and its
single-hole test S2g (job 4640) is queued; it is not chosen.
Start state (V9): Newtonian conic r_p = 9.81 M; GR test-mass reading in the hole frame: turning
point r_S = 9.25 M; at the capture boundary in the other two readings.

Prediction for P1 (refuted where stated):
1. Health: three trackers to t = 280 M; tree between 1716 and 2400 MeshBlocks, never above the
   2700 slots (refuted if a segment stops on the slot limit); 1900-2200 MeshBlock-cycles/s; 17-20
   card-hours, 21-25 segments; no non-finite value; history Volume constant.
2. Outcome: the binary is separated by t = 200 M (member separation above 2 a_b = 10 M and growing;
   refuted if it is still bound at t = 200), one member leaves and one stays bound to the heavy
   hole. Which one is open: Newton ejects m1 with +1.312 units (4.96e-3 M per unit) and binds m2
   (a = 7.75, e = 0.25, pericentre 5.81 M at t = 122); HRNA ejects m2 with +0.970 and binds m1
   (pericentre 7.26 M at t = 121). No common horizon of a member with the heavy hole by t = 280
   (both baselines stay outside 5.7 M; refuted by a merger).
3. Horizons: member masses from t = 0.5 M at 0.1295 (smoke); if the single-puncture rate of
   0.6-1.1e-4 per m persists, they grow by 10-18 percent by t = 200 M [JUDGEMENT; refuted if the
   growth at t = 100 M is below 2 or above 25 percent]. Heavy-hole masses from about t = 4 M.
4. Radiation: the junk of the data passes the 40-90 M spheres by t = 150 M; its energy is between
   1e-6 and 1e-4 M [JUDGEMENT from core's single-hole scaling]; the passage burst is not resolved
   at the 2-4 M cells of the wave zone for member-scale modes.
The next session analyses P1 with `nr_first/scripts/p1_analysis.py` (E9) and these predictions.

### P1 submitted

Run F-20261119-150017-b45ec5f, Slurm job 4650 (first segment pending at 15:00Z; Slurm's estimate
of the start 2026-11-20 02:12 UTC), chain capped at 26 segments, release core-v0.3 card
executable behind `nr_first/scripts/athena_keep_trackers.sh`, input sha256 in the manifest.
Announced in STATUS.md before submission (commit b45ec5f1) and to orch
(`outbox/20261119T151430Z__to-orch__p1-submitted.md`).

### Session summary (lead, wave 2b)

did: inspected the worktree (the wave-2 lead left nothing); merged main; checked every helper of
waves 2 and 2b from their artefacts (V8 own parser of the raw AthenaK files, V9 own GR invariants,
V10 newton3 tests, V11 summaries; 22 figures read); replaced the stale E3 copies; corrected four
wave-1 statements (V4b nine points, the q = 4 m/16 tree, HRNA percentages as predictions, the
8.6 percent); judged the single-puncture runs and the smoke against their criteria and submitted
P1 with constant shift_eta = 2; brought G0 and G1 to the harness (collect, verify, report);
posted 7 outbox messages and acknowledged 7; rewrote STATUS, HANDOFF, RISKS.
found: every number of the helpers' reports that I recomputed agrees (V8-V10); two claims of the
wave-1 lead were wrong (V11); P1's start state turns at 9.25 M in the GR hole-frame reading,
6 percent inside its Newtonian pericentre, while the q = 10 input's turns at 5.77 M (28 percent);
G0 verify fails only on runs in flight and on three wave-2 run directories with moved-in,
unchecksummed outputs.
evidence: runs F-20261119-145434-82c05f2, F-20261119-145449-245e984, F-20261119-145509-fb91531,
F-20261119-145619-8246322, F-20261119-150017-b45ec5f; stage/G0/VERIFY_RESULTS.md (7a24d7e),
stage/G1/VERIFY_RESULTS.md (b95903f, --no-checksums); stage/REVIEW-wave2.md.
changed my mind about: the start state of P1 does not need rebuilding from a GR parabola at
q = 4 (it does at q = 10); the single-puncture runs' early stop is a configuration of their input
and not a warning for P1.
open: S2g's outcome (E10); P1's outcome and the junk energy; Kerr for F-pre-2; G1 schematics and
note sections; a verifier for G0/G1; orch's ruling on the three run directories.
failed predictions this session: none of V8-V11 failed; the P1 prediction is open.
card-hours used this session: 0 (P1 and S2g pending; 0.30 used by the package in total).

## 2026-11-21T06:35Z  session lead F-hills (wave 3, batch 2a)  commits 9ce19873..  runs (below)

Start: main merged (9ce19873, release core-v0.4 on main); pause flag absent. State found:
`verify_g0` finished (batch 1, VERIFIER.md committed and pushed); `eih` (wave 3a) finished and
not yet reviewed; the five other packages of round 1 were cut at 14:35 PST on 2026-11-20:
`note` (paused, committed), `junk_gauge` (committed to the J4 prediction), `p1` (journal entry 4
and README, figures, results uncommitted), `kerr` (everything uncommitted, predictions only),
`g2mesh` (one script uncommitted). P1's chain runs by itself: segment 14 (Slurm 4769) from
t = 231.9 M. p1's uncommitted journal entry 4 reports that the binary MERGED at t = 48.8 M,
before the passage.

### Predictions of the lead's checks (written before any of them ran)

L1 (P1 merger, own parser of the raw tracker and horizon files, not p1lib/nrread): the
coordinate separation of trackers 0 and 1 falls below 0.1 M first at t = 48.8 +- 0.3 M; finder
0 or 1 reports a horizon of mass 0.26-0.28 with hrms < 1e-3 from t = 48.8-49.2 M; before
t = 30 M the separation decreases monotonically. Refuted if the separation stays above 2 M to
t = 60 M or no finder reports a mass above 0.2 before t = 60 M.
L2 (verifier's WRONG items, own arithmetic and own reading): (a) the G2 items of SCOPING 9 sum
to 131 card-hours; (b) 70847 MiB at 2700 slots gives 26.2 MiB per slot and about 3100 slots on
81920 MiB; (c) in s1.npz the largest alpha = a/R_curv at any time at beta = 10 (HRNA) is
0.20 +- 0.01 while the ledger's 0.0056 is the bound-pair maximum; (d) 4 q^(2/3)/2.085 = 14.1
(q = 20) and 18.5 (q = 30); (e) SCOPING sections 3, 6 and 9 name q = 10 for the first passage.
L3 (eih): (a) the registered rerun of `tests/test_eih.py` passes 9 of 9 with the recorded numbers
to the printed digits; (b) my own 1PN two-body integration (relative EIH equation in harmonic
coordinates, Blanchet's form, written here) of a binary started with the Newtonian circular
speed at a = 30 m_b, nu = 1/4, gives a radial eccentricity 0.09-0.13 (eih T5: 0.12); refuted
outside; (c) my own test-mass check of T4 (1PN test-mass equation from its Lagrangian, E_1PN = 0,
J = L of the Schwarzschild parabola; exact Schwarzschild by quadrature; both from and to
r0 = 1e4 M) gives the error of the relativistic excess -0.27 +- 0.03 at areal r_p = 10 M and
-0.09 +- 0.02 at 20 M.

### Outcomes of L1-L3 (all figures read)

L1 [VERIFIED, run F-20261121-063449-4dcca98, `fig_review3_p1.png`]: tracker separation 4.952 M
at t = 0, below 2 / 1 / 0.5 / 0.1 M first at t = 39.16 / 44.07 / 46.34 / 48.79 M, 1e-6 M at
t = 60; finder 0 reports a horizon of 0.2686 at t = 48.81 M, finder 1 0.2693 at 49.06 M (median
0.2684 both), last separate members 0.1370 (t = 46.50) and 0.1390 (46.81); the heavy hole's
finder good from t = 2.375 (1.00002) to 236.06 (1.00736). MET, except the clause "monotonically
before t = 30 M": the separation rises by at most 3.0e-4 M in one sample (refuted as worded, a
wiggle 6e-5 of the separation). Beyond p1's t = 112 M: the remnant (mean of trackers 0 and 1) is
closest to tracker 2 at t = 154.6 M, 6.99 M coordinate distance, and at 16.9 M at t = 236.1 M,
receding. So p1's merger result stands from my own parser.
L2 [VERIFIED, run F-20261121-063504-00f0743, `fig_review3_g0.png`]: (a) 131 (134.8 with the
m/16 row of 44.8); (b) 26.24 MiB per slot, 3122 slots, and core-v0.4's interface now states
"about 3100 slots with three finders" (`coord/INTERFACES/multi_puncture.md:235-247`); (c) 0.1993
(prograde) and 0.0734 (retrograde) at any time, 0.0056 and 0.0038 while bound; (d) 14.14 and
18.52; (e) SCOPING lines 50, 114, 185 (and 6, 9 headings). All MET: the verifier's D3, D5, D6,
D7 and D4 hold.
L3 [VERIFIED]: (a) run F-20261121-063520-abab33e: 9 of 9, all 346 recorded values identical;
(b) e_r = 0.1217 at a = 30 m_b and 0.2080 at 20 m_b (eih 0.1217, 0.2080): MET; (c) first attempt
FAILED by method (run F-20261121-063527-b4453db): I imposed E_1PN = 0 at the pericentre, which
leaves a hyperbola at large r (excess error -1.5, the orbit deflects less than Newton); the
second attempt (run F-20261121-063646-d826df4) imposes E_1PN = 0 at r0 = 1e4 M and gives -0.3931,
-0.2682, -0.1963, -0.0881, -0.0351 at areal r_p = 8, 10, 12, 20, 40 M, equal to eih's T4 to
1e-9; my exact Schwarzschild angles equal eih's to 1e-12. MET. The failed first attempt is
itself a measure of the 1PN ambiguity near pericentre: where the parabola is defined matters at
order one inside 12 M.
Also: rerun of the verifier's ledger recomputation (run F-20261121-063712-25981e0): 56 of 57 rows
identical; row 57 ("about 3000 slots", `multi_puncture.md:229-230`) no longer agrees because
release core-v0.4 rewrote that paragraph (now lines 235-247, "about 3100"): a stale locator
of the note's ledger, not an error of the verifier.

### What the session did with the results (2026-11-21, lead)

- G0: every WRONG, PARTLY or NOT DONE item of `stage/G0/VERIFIER.md` checked at the source and
  answered in `stage/REVIEW-wave3.md`; `SCOPING.md` amended in place (D1 GR turning points, D2 V7
  construction, D3 G2 sum 131 -> plan of about 100, D4 q = 4, D5 slot limit vs card, D6 plunge
  bound, D7 alpha at pericentre, D8 KHSR plan); note text corrected (D7, D10) and its ledger
  corrections listed for the paused note package; novelty locator and attribution fixed (orch's
  brief-check message); C18 PASS; collect, verify, report. Judged complete for an independent
  review; asked of orch.
- p1's uncommitted intermediate analysis committed (finished work; merger confirmed by L1);
  kerr's and g2mesh's uncommitted files left alone (packages in progress), listed in HANDOFF.
- g2mesh's card run F-20261120-222810-e408386 finished in nrpic-run (status failed: its last case
  aborted, rc 134); its m/16 case at 3000 slots ran at 78785 MiB (read from the log).
- G1 re-judged: not met (T4 not met in substance after the merger; KHSR, Kerr, three-hole junk,
  note compile, verifier open).
- Outbox: orch (G0 review, waivers, errata row 1.5, chain rule for outside kills, P1 merger
  information), core (tracker files reminder, Bowen-York momenta vs 1PN). Six inbox messages
  acknowledged. STATUS, HANDOFF, RISKS (R15 new) rewritten.

### Session summary (lead, batch 2a)

did: reviewed verify_g0 and eih from their artefacts (own parser, own 1PN integrations, reruns of
their registered analyses); checked p1's merger from the raw files; corrected the G0 plan after
the verifier; brought G0 and G1 to the harness; posted 7 messages, acknowledged 6.
found: P1's binary merged at t = 48.8 M (no reference merges); the verifier's D3-D7 hold exactly
at the source; eih's T4 and T5 hold to 1e-9; 3000 MeshBlock slots fit one card.
evidence: runs F-20261121-063449-4dcca98, F-20261121-063504-00f0743, F-20261121-063520-abab33e,
F-20261121-063527-b4453db, F-20261121-063646-d826df4, F-20261121-063712-25981e0.
changed my mind about: P1 as the G1 passage (its binary does not survive to the encounter at m/8);
the 2700-slot limit as a card limit (it was the input's); the G2 compute (did not fit 120 as
listed).
open: cause of the merger (isolated binary at m/8 and m/16); P1 to t = 280 M; J4 and E10; kerr;
KHSR; note compile; G1 verifier.
failed predictions this session: L1 clause "separation decreasing monotonically before t = 30 M"
(a 3e-4 M wiggle); L3c first attempt (failed by my method, E_1PN imposed at pericentre). Carried
from earlier sessions and decided now: P1 item 2 (separation by t = 200 M) REFUTED by the merger.
card-hours used this session: 0 submitted by the lead; P1's chain ran on (segments 8-14, about
5.3 card-hours since the last lead session; 10.72 in total by sacct).

## 2026-11-21T15:55Z  session lead F-hills (wave 3, batch 4a)  commits 5b2ad0df..  runs (below)

Lead of F-hills after batches 2b (junk_gauge) and 3 (binary_conv, kerr). Main merged (release
core-v0.6 on main). Pause flag absent. Queue at 07:45 PST: two jobs of this owner pending
(binary_conv R16n segment 2, Slurm 4807; R12, Slurm 4809), so nothing may be submitted now
(CLAUDE.md, two jobs per owner). G0 is signed (coord/GATES.md, 2026-11-20); G1 is the gate.

### Predictions of my checks (written and committed before any check runs)

My script `stage/review_wave3/review4.py` (own parsers of AthenaK's raw tracker, horizon,
history and waveform files; own 1PN integration; it imports none of the packages' readers).

L4 binary_conv (runs F-20261121-130358-6cf186a R8, F-20261121-130351-04074e1 R16n, P1
F-20261119-150017-b45ec5f):
 a. Separations of the trackers at t = 2.5, 5, 7.5, 10, 15, 20 M equal the package's BC-3 table
    to 2e-4 M (P1, R8, R16n where present); largest |s_R8 - s_P1| on 0-20.94 M is 0.093 +- 0.002
    M, at t > 20 M. Refuted by any larger difference.
 b. My own integration of the ADM 1PN two-body Hamiltonian (momenta of the input read as
    canonical, positions as ADM coordinates; Hamilton's equations by complex-step gradients)
    gives separations within 0.005 M of the package's "EIH canonical" column at the same six
    times; my Newtonian integration (v = p/m) within 2e-4 M of its Newton column. Refuted
    outside (then "R16n follows the 1PN reference" depends on the reference's form).
 c. R16n stays within 0.01 M of my 1PN separation over 0-7.74 M; R8 is more than 0.05 M inside
    it at 7.5 M. Refuted otherwise.
 d. Horizons: R16n has no failed or repeated search with hrms < 1e-3 after t = 0.5 in either
    finder and masses 0.1273-0.1278 over 3-7.7 M; R8's masses rise by 0.8-1.6e-3 per M over
    5-20 M. The R8 history file holds H-norm2 above 1e3 at t = 0.5 and below 20 at t = 1.0.
 e. A rerun of the package's registered analysis (`binary_conv/scripts/analyze.py`, same
    command as F-20261121-154046-c99ccb9) gives the same numbers as
    `results/analysis_intermediate.json` (identical for every shared key: the chains have not
    advanced since). Refuted by any difference.
L5 junk_gauge (P1's waveforms, run F-20261119-150017-b45ec5f): my own fixed-frequency
    integration (omega_0 = 0.2/M, record cut at u = 14 M, 4 M cosine tapers, u = t - R*,
    R* = R + 2 M ln(R/(2 M) - 1), M = 1.25) gives the energy in u in [-35, 6] M at R = 70 and
    90 M within 20 percent of the package's 2.46e-6 and 2.52e-6 M, and an l >= 4 share in
    0.55-0.80. Refuted outside 20 percent (then the T3 number is method-dependent beyond its
    quoted FFI spread).
L6 kerr: (a) the registered T8 test rerun (`kerr/tests/t8_bks_chart.py`) repeats its JSON to
    1e-10 relative (processor, deterministic), in particular the 'cks' odd part 0.0398 against
    the leading-order 0.0412 at r = 50; (b) the registered analysis of the 2402 scan
    (`kerr/scripts/analysis_2402.py` on scan F-20261121-132131-326dfd1) repeats
    `kerr_2402_summary.json`. (c) My own estimate of the slicing pump: pairing the members at
    equal Kerr-Schild time displaces the separation by (2M/r) V (n . dx); for a circular binary
    the orbit-averaged work of the Newtonian pair force on that displacement gives
    |d ln|E_b|/dt| = (2M/r) omega_b |(n x V) . L_hat|, the same coefficient as the package's
    formula (2H, H = M/r) [JUDGEMENT: derivation on paper, written here before reading the
    package's derivation in detail; sign convention not checked]. Refuted by (a) or (b) differing.

L4 first outcome (run F-20261121-155018-620fe7f, `review4_bc.json`; figure read below) and a
new prediction L4f, written before its run:
- L4a MET: the separations equal the BC-3 table at all six times (P1, R8, R16n to 1e-4 M);
  largest |s_R8 - s_P1| = 0.0930 M at 20.94 M; Delta s ratios 0.670, 0.812, 0.865 (7.5, 15, 20).
- L4b FAILED: my ADM 1PN integration gives 4.9494, 4.9419, 4.9290, 4.9105, 4.8551, 4.7723 at
  2.5-20 M against the package's EIH-canonical 4.9503 ... 4.9302 (0.019 M apart at 7.5 M, 0.158
  at 20 M); my Newton equals the package's Newton column to 1e-4 (MET). An unregistered
  diagnostic of mine (scratch/F-hills/tmp/lead4a/diag.py, superseded by L4f) gave my own
  harmonic EIH with v = dH/dp (truncated) 4.9383 at 7.5 and 4.8408 at 20 M: a third value.
- L4c FAILED: R16n lies up to 0.019 M outside my ADM 1PN separation (at 7.5 M); R8 is 0.043 M
  inside it at 7.5 M (predicted more than 0.05).
- L4d: H-norm2 of R8 18292 at t = 0.5 and 10.9 at 1.0: MET. R16n: 58 and 41 searches after
  t = 0.5 have hrms >= 1e-3 (my criterion), FAILED as worded; but their masses lie within 1e-4 of
  the others (0.12736-0.12743, 0.12757-0.12768), so "found in every search" holds in substance.
  R8's absolute mass rise is 1.3e-4 and 1.9e-4 per M (fractional 1.0e-3, 1.4e-3 per M): my
  range 0.8-1.6e-3 per M FAILED because I read the package's fractional drifts as absolute; the
  package's README and BC-3 label fractional drifts "per M" (small defect).
L4f (prediction): the spread is the 1PN truncation ambiguity of a binary whose members move at
  0.11-0.33 c (centre of mass at 0.22 c). (i) My own harmonic EIH started with v from an exact
  inversion of the EIH-Lagrangian momenta (own fixed point) reproduces the package's
  EIH-canonical column within 3e-4 M at all six times; (ii) the four 1PN variants (ADM
  Hamiltonian; EIH with truncated v(p); EIH with exact v(p); each in the frame of the input)
  spread by more than 0.1 M at 20 M and by more than 0.01 M at 7.5 M; (iii) the same variants
  in the centre-of-mass frame (P_total removed from both momenta in proportion to the masses)
  spread less than in the input frame. Refuted if (i) fails (then the package's reference
  differs from mine for a reason not identified) or if (ii) fails.

L4e outcome (run F-20261121-155442-5f15a25): the rerun of binary_conv's registered analysis
equals `results/analysis_intermediate.json` in every key: MET.
L4f outcome (run F-20261121-155353-e4d3354, `review4_pn.json`, figure `fig_review4_pn.png`
read): (i) MET, my harmonic EIH with the exact v(p) equals the package's EIH-canonical column
within 5e-5 M at all six times; (ii) MET, the three 1PN variants in the input frame spread by
0.0187 M at 7.5 M and 0.158 M at 20 M (ADM 4.7723, EIH truncated 4.8408, EIH exact 4.9302);
(iii) MET narrowly (centre-of-mass frame 0.0171 and 0.125 M). So the package's reference is
reproduced exactly, but it is one of several 1PN-equivalent references that differ by more
than the R16n deviations being judged (the members move at 0.11-0.33 c).
L5 outcome (run F-20261121-155457-5f36517, `review4_junk.json`, figure `fig_review4_junk.png`
read): my own FFI energy in u in [-35, 6] M is 2.64, 2.48, 2.26, 2.35 e-6 M at 40, 48, 70, 90 M,
0.92-0.95 of the package's 2.84, 2.62, 2.46, 2.52; l >= 4 share 0.69-0.71: MET. But the figure
shows the cumulative energy rising quickly only over u of about -33 to -29 M and then steadily,
with no plateau, to the end of the window at every radius.
L5b (prediction, before its run): with the same integration, E over u in [-35, -28] M lies in
0.3-0.6e-6 M at all four radii, and the mean rate dE/du over [-20, 6] M is 3-8e-8 M per M, equal
within 30 percent at 70 and 90 M. If so, about two thirds of the window's energy is a steady
outgoing emission and not a burst of the initial data. Refuted outside these ranges.
L5b outcome (run F-20261121-155549-4359678): E over u in [-35, -28] M is 0.57, 0.63, 0.49,
0.40 e-6 M at 40, 48, 70, 90 M (FAILED at 48 M by 0.03e-6, met at the others); the mean rate
over [-20, 6] M is 5.3, 5.0, 5.2, 5.4 e-8 M per M (MET, equal within 8 percent at all radii).
So 75-83 percent of the window's 2.3-2.6e-6 M is a steady outgoing emission at a rate the
same at every sphere, and only 0.4-0.6e-6 M is the burst that arrives with the initial data.
What the steady part is (the binary's own emission while the m/8 members spiral in
numerically, the moving members crossing refinement boundaries, or else) is not identified
[JUDGEMENT: P1's separation falls from 4.95 to 3.36 M by t = 30 M, which raises the quadrupole
luminosity about sevenfold; a steady source that the m/8 artefact feeds is the likeliest].
L6 outcome: (a) T8 rerun (run F-20261121-155605-7d21f63) equals the registered JSON in all 232
values (MET; figure read: the 'cks' a = 0.9 retrograde binary runs away to ln|E_b/E_b0| of
about 8 near r = 20, 'bks' stays with 'sch'; odd part of 'cks' follows the leading order to
r of about 30). (b) Analysis rerun (run F-20261121-155614-7997653) equals
`kerr_2402_summary.json` in all 6772 values (MET; `fig_incld.png` read: L_z > 0 median 1-3
steps below the paper at beta = 0.52-0.68, the other panels within one step). (c) My
derivation gives the same coefficient 2M/r as the package's 2H (JUDGEMENT, on paper).

### P1b: decision of this session (decision 0022 item 4) and the rule for the next one

State (07:45-08:15 PST): the isolated m/16 binary (R16n, run F-20261121-130351-04074e1) has
reached t = 7.74 M of the about 100 M the passage needs (segment 1; segment 2 is Slurm 4807,
pending since 07:05 PST; segment 3 follows by itself). R12 (run F-20261121-153707-1eaa5d4,
Slurm 4809) has not started. Two jobs of this owner are queued, so nothing may be submitted.
Neither "has reached" nor "will reach by its trend" is shown: the m/16 binary does not decay
over 0-7.7 M, but the order of convergence that the extrapolation needs is not established
(review: the 1PN references spread by 0.019 M at 7.5 M, the deviations being judged are of the
same size; order anywhere above about 1.2). DECISION: P1b is NOT submitted in this session.

Pre-registered rule P1b-D for the session that reads R16n segments 2-3 and R12 (written now,
before the data; Delta s(t) = s(0) - s(t) of the tracker separation; R8 values VERIFIED in
run F-20261121-155018-620fe7f: Delta s_8(15) = 0.3054, Delta s_8(20) = 0.5766 M):
- D1 (three resolutions, needs R12 to 15 M and R16n to 15 M): fit Delta s_h(15) = Delta s_c +
  C h^p with h = 1, 2/3, 1/2 (cells in units of m/8). Submit P1b at m/16 if the sequence is
  monotone, p >= 2 and Delta s_c(15) lies in -0.02 to 0.12 M (the 1PN variants give 0.011-0.097
  M at 15 M, run F-20261121-155353-e4d3354). Then the m/16 merger time is at least 53 x 2^2 =
  210 M by the stretch model of BC-3 [JUDGEMENT].
- D2 (R16n alone, if R12 has not landed): submit if Delta s_16(20) <= 0.10 M (R8 reaches that
  decay at about t = 10 M, so the m/16 decay is at least twice slower: merger after about
  106 M or later) AND R16n's member masses stay flat (fractional drift below 1e-4 per M) AND
  its tracker separation has no step larger than 0.01 M.
- Not submitted if D1 gives p < 1.5, a non-monotone sequence, or D2 fails: then the next
  passage needs finer members than m/16 (m/16 at q = 4 already uses 2514 of 3000 slots on one
  card) or a wider binary; the lead decides with the R12 and R16n data.
- What is submitted under D1 or D2: `binary_conv/inputs/p1b_R16n.athinput`, chain command of
  binary_conv JOURNAL BC-4 item 6 with `--gpu-hours 32` (32 segments of 50 min, about 26.7
  card-hours, to 170-205 M), executable `athena_keep_trackers_bc.sh` running the byte copy of
  release core-v0.5's card build that R8 and R16n ran (`bc-ak05-gpu`), with main's
  `scripts/submit_chain.sh` of release core-v0.6 (resubmits after an outside kill), constant
  shift_eta = 2 as P1, R8, R16n. Announced in STATUS.md now (decision 0014): 32 card-hours,
  G1 allotment 50, used about 15.1 (P1 12.58 by sacct over its 16 jobs, S2g 0.52, wave 2 0.30,
  binary_conv 1.67), 3.3 more queued in binary_conv.

### What else this session did

- P1's chain ended DONE at t = 280 M (2026-11-21 01:19 PST); finished in nrpic-run (manifest
  commit eb0b2230; 267 files, 165 GB checksummed). Card-hours by sacct over its 16 jobs: 12.58.
- Stage G1 brought up to date: STATUS.md (T2 Kerr in part, T3 met with reservations, T4 not
  met), OPEN.md, EVIDENCE.md (batch 2b-4a runs), CHECKLIST C6 FAIL (KHSR only), C7 PASS with
  reservations, C8 FAIL, C20 PASS; REVIEW.md points to the batch-4a review.
- RISKS: R15 updated (cause settled at m/8), R17 new (no sharp 1PN reference), R18 new ('cks'
  slicing pump), R4, R6, R7, R8, R16 updated.
- Left alone: g2mesh's uncommitted `scripts/card_analysis.py` (package cut, in progress).

### Session summary (lead, batch 4a)

did: reviewed junk_gauge, binary_conv and kerr from their artefacts with my own parsers and
integrations (seven registered runs); closed P1 in nrpic-run; decided not to submit P1b and
wrote the rule P1b-D for the session that reads the queued chains; brought the G1 package up to
date; posted 6 messages, acknowledged 4.
found: binary_conv's numbers repeat exactly, but its 1PN reference is one of three equivalent
ones that differ by 0.019 M at 7.5 M and 0.158 M at 20 M, so the claimed order (>= 3.3) and the
"m/16 survives 100 M" extrapolation are not established; junk_gauge's window energy repeats
within 8 percent, but three quarters of it is a steady emission, not the junk burst
(0.4-0.6e-6 M); kerr's T8 and 2402 analysis repeat exactly.
evidence: runs F-20261121-155018-620fe7f, -155353-e4d3354, -155442-5f15a25, -155457-5f36517,
-155549-4359678, -155605-7d21f63, -155614-7997653; P1 finish eb0b2230.
changed my mind about: reading "follows EIH within 0.006 M" as accuracy (the 1PN form matters at
that level for members at 0.11-0.33 c); the three-hole junk number (mostly not junk).
open: R16n segments 2-3 and R12 (Slurm 4807, 4809) and rule P1b-D; KHSR; p1 analysis to 280 M;
note; g2mesh; G1 verifier.
failed predictions this session: L4b (my 1PN within 0.005 M of the package's: 0.158 M apart at
20 M), L4c (R16n within 0.01 M of my 1PN: 0.019; R8 > 0.05 M inside: 0.043), L4d in two clauses
(R16n hrms criterion; R8 drift range read from fractional values), L5b at 48 M (early energy
0.63e-6 against <= 0.6e-6). Met: L4a, L4e, L4f, L5, L6a-c, the rest of L4d and L5b.
card-hours used this session: 0 (no submission; two F-hills jobs queued throughout).

## 2026-11-21T20:25Z lead, batch 5 (cards first; decision 0025 items 4-5)

State at start (12:20 PST): both chains ended at their caps, no F-hills job queued (squeue);
R16n (F-20261121-130351-04074e1) reached t = 23.34 M (restart 7), R12 (F-20261121-153707-1eaa5d4)
t = 21.06 M (restart 6); the stray resubmissions (4820, 4822) ended by themselves with
"MAX_SEGMENTS reached".

Prediction before the analysis (L7, written before reading any R12 or R16n row past 7.74 M):
rule P1b-D as pre-registered above applies unchanged. I expect D2 to hold: Delta s_16(20) in
0.00-0.06 M (R8: 0.577), masses flat within 1e-4 per M, no step > 0.01 M; and D1 to give a
monotone sequence R8 > R12 > R16n at 15 M with Delta s_12(15) in 0.04-0.15 M. Refuted if
Delta s_16(20) > 0.10 M or the sequence is not monotone; the order p is the uncertain part
(I give p >= 2 an even chance, because the m/16 loss may already be at the 1PN floor).

L7 outcome (analysis run F-20261121-202021-3c4321e; figures `fig_orbit_conv.png`,
`fig_horizons_H.png` read): Delta s at 15 M = 0.3054 (R8), 0.0881 (R12), 0.0865 (R16n) M;
at 20 M 0.5766, 0.1970, 0.1959 M. R12 and R16n agree within 0.0017 M at every time to 21 M
(the m/12 curve lies under the m/16 curve), R8 does not. Member masses of R16n drift -3.9e-5
and -5.5e-5 per M, of R12 -5.0e-5 and -1.4e-4 per M (window 3-15 M); rms H 6e-4 (R8),
1.4e-4 (R12), 4.5e-5 (R16n). Prediction L7: monotone sequence MET; Delta s_12(15) in
0.04-0.15 MET (0.088); D2 FAILED (Delta s_16(20) = 0.196 M against <= 0.10 predicted
0.00-0.06): the m/16 binary shrinks by 0.2 M in 20 M although it is converged.

Rule P1b-D applied as written: R12 has landed, so D1 is the operative clause. D1: monotone
(0.305 > 0.088 > 0.0865), three-point order p = 12.0 (>= 2), Delta s_c(15) = 0.0864 M (inside
-0.02 to 0.12). D1 HOLDS: P1b at m/16 is submitted. D2 (only "if R12 has not landed") would
fail on its first clause (0.196 > 0.10 M; masses flat MET). Reading of the numbers
[JUDGEMENT]: p = 12 is not an order of convergence but the statement that m/12 and m/16 give
the same orbit within 0.002 M, i.e. both are in the converged regime and m/8 is not. The
rule's rationale ("then the m/16 merger time is at least 210 M") is REFUTED: the decay that
remains at m/12-m/16 does not shrink with resolution, and the stretch fit of R12 and R16n to
P1's shape gives a merger at 97 and 93 M (analysis.json "stretch"; it assumes P1's shape).
Two readings are open: (E) the start state (Bowen-York momenta of Newtonian circular
velocities) is eccentric in GR and the pair started near apocentre: s(t) then has a minimum
and rises again within one orbit (phase rate 0.035-0.039 rad/M, period about 170 M); (I) the
converged pair spirals in (coordinate or real) and merges near 95 M. Only a longer isolated
run separates them, so the isolated m/16 binary must run further. It does not run FIRST: it
runs beside P1b in the second card slot and stays ahead of it in simulated time (it starts at
23.3 M and advances about 7.8 M per segment, P1b about 5.5-6.4 M), so a later session can stop
P1b (`scripts/submit_chain.sh --stop`) as soon as the isolated binary merges before the
passage's pericentre; letting P1b wait would leave a card idle for one to two days.

### Card runs loaded in this session (decision 0025 items 4-5; predictions before submission)

A. P1b, m/16 (`binary_conv/inputs/p1b_R16n.athinput`, tlim 200), chain of 31 segments
   (--gpu-hours 31, about 25.9 card-hours; G1 has 31.6 left after R16n and R12 are closed),
   executable `athena_keep_trackers_bc.sh` -> bc-ak05-gpu (byte copy of release core-v0.5's card
   build, the series of R8/R12/R16n; same input options under v0.6, which changes nothing
   without id_solve). No lapse_leak (constant shift_eta = 2, 1+log lapse), as P1.
   Prediction: (A1) no common horizon of the two members before t = 60 M (P1 at m/8: 48.8 M);
   (A2) the members' separation follows the isolated R16n within 0.05 M to t = 20 M;
   (A3) by t = 200 M (or the chain's end, 170-205 M) the binary is separated: one member bound
   to the heavy hole, the other unbound (Newton: m1 ejected, m2 bound with pericentre 5.81 M at
   t = 122; HRNA: m2 ejected; stage/G1/STATUS.md); which member leaves I do not predict;
   (A4) member horizon masses drift below 1e-4 per M; no common horizon of a member with the
   heavy hole; (A5) the tree stays below 2864 MeshBlocks and the run fits 3000 slots.
   Refuted: a member merger before the pericentre (A1, A3), a separation that departs from
   R16n by more than 0.1 M by 20 M (A2), out of memory (A5).
   Criterion to STOP it early (later session): run B shows a common horizon of the isolated
   pair at a time before P1b has passed pericentre.
B. R16n extension (isolated binary, m/16) from R16n's restart 7 (t = 23.34 M) to tlim 120,
   13 segments (--gpu-hours 13, about 10.9 card-hours), new run directory, wrapper
   `athena_resume_bc.sh` (first segment `-r .../F-20261121-130351-04074e1/rst/hills.00007.rst`),
   same executable. Gate G2 (it is also the m/16 rung of the binary ladder; G1 has no room).
   Prediction (reading E, probability about 0.6): s(t) reaches a minimum between 40 and 100 M
   of 2.5-4.6 M and rises afterwards; no common horizon before 120 M; masses drift below
   1e-4 per M. Refuted (reading I): a common horizon before 120 M, or s(t) falling
   monotonically to below 2.5 M.
C. P1b, m/12 (`binary_conv/inputs/p1b_R12.athinput`, tlim 200), 25 segments (--gpu-hours 25,
   about 20.9 card-hours; model 25.1 segments to 200 M, an upper estimate), gate G2: the second
   resolution of the passage (R12 = R16n alone within 0.002 M). Submitted now and HELD
   (scontrol hold); a sequencer releases it when chain B has ended, so at most two F-hills jobs
   are eligible at any time. Prediction: the same outcome as A (A1-A5); the separations of A and
   C agree within 0.02 M to the pericentre; the ejected member's specific energy at infinity
   agrees within 10 percent. Refuted: a different member ejected, or energies apart by more
   than 25 percent.

### Session summary (lead, batch 5)

did: read R8/R12/R16n (registered analysis F-20261121-202021-3c4321e; figures read); applied
rule P1b-D (D1 holds); closed R16n and R12 in nrpic-run; submitted A (P1b m/16,
F-20261121-203144-b2cf16b), B (R16n extension to 120 M, F-20261121-203156-03efdd3) and C (P1b m/12,
F-20261121-203247-961801d, held) with predictions above; started the sequencer
(`binary_conv/scripts/seq_release.sh`, pid in scratch/F-hills/seq/seq.pid); took the digitized
2402 numbers out of git; updated stage G1 (T4 row, OPEN item 1), RISKS (R15, new R19), review.
found: m/12 = m/16 for the binary alone within 0.002 M to 21 M (converged); the converged pair
still shrinks by 0.196 M in 20 M and departs from EIH by 0.17 M; the stretch fit puts a merger
near 95 M. The extrapolation of batch 3 (m/16 survives 210-500 M) is refuted as reasoning.
evidence: F-20261121-202021-3c4321e; finishes of F-20261121-130351-04074e1, -153707-1eaa5d4.
changed my mind about: the decay at m/16 being a resolution effect (it is not: it no longer
changes between m/12 and m/16).
open: runs A, B, C (days of queue); the stop criterion on B; KHSR; p1 to 280 M; note; g2mesh
(its uncommitted card_analysis.py left alone); G1 verifier.
failed predictions this session: L7's D2 clause (Delta s_16(20) predicted 0.00-0.06 M, got
0.196); binary_conv BC-4 item 2 (R16n within 0.05 M of EIH by 20 M: 0.174) and its survival
extrapolation. Met: L7 monotone sequence and Delta s_12(15) range; BC-1 item 2.
card-hours used this session: 0 run; queued 57.7 (A 25.9 G1, B 10.9 G2, C 20.9 G2).

## 2026-11-24T12:55Z lead, batch 11 (analysis round after the card runs; decisions 0026, 0027, 0030)

State at start (04:51 PST, before any tracker, horizon or history row of A, B, C past what batch 5
saw was read): main merged (25684939); pause flag absent; one unacknowledged message (kb,
refutations 766-767). Chains (`scripts/submit_chain.sh --status`, segment logs, sacct):
- A, P1b m/16 (F-20261121-203144-b2cf16b): chain closed FAILED at "MAX_SEGMENTS=31 reached"
  after 32 jobs; newest restart `rst/hills.00023.rst` (t = 61.80 M, segment 15, 2026-11-23
  18:39); segments 9-12 and 16-31 were preempted before writing a restart (another user's
  partition `priority` jobs, 2026-11-22 19:00 to 2026-11-24 04:40, one every 5-30 min). sacct:
  11.77 card-hours over 32 jobs.
- B, isolated m/16 extension (F-20261121-203156-03efdd3): FAILED at "MAX_SEGMENTS=13 reached";
  newest restart `rst/hills.00034.rst` at t = 107.85 M (tlim 120 not reached); 9.28 card-hours.
- C, P1b m/12 (F-20261121-203247-961801d): released by the sequencer at 2026-11-23 14:58 when B
  ended; running (Slurm 5140, segment 21 of 25), newest restart `rst/hills.00006.rst`, last
  logged time 15.52 M; 4.26 card-hours so far; most segments preempted.
- Sequencer (pid 2550221): ENDED normally ("B ended (FAILED): released job 4837 of C",
  2026-11-23 14:58:02); nothing left for it to hold.
- Cause of the cut [VERIFIED by sacct and the segment logs]: preemption by partition `priority`
  (Slurm PreemptMode CANCEL, GraceTime 0) while the restart interval is dt = 5 M (about 45 min
  of wall time at m/16): AthenaK writes no restart on SIGTERM (no signal handler in
  athenak/src), so every segment shorter than one restart interval is lost.

### Predictions of my checks (written before reading the rows; refuted as stated)

- Q1 (B joined to R16n, isolated m/16, 0 to 107.85 M). Batch 5's predictions stand (reading E,
  p = 0.6: a minimum of s(t) of 2.5-4.6 M between 40 and 100 M, then a rise; no common horizon
  before 120 M; masses drift below 1e-4 per M). My own estimate now: reading I (the pair merges)
  has about even odds, because the converged pair lost 0.196 M in 20 M and the stretch fit put a
  merger at 93-97 M. Refuted for E: s(t) falls below 1 M (members' horizons touching, mean radius
  about 0.11 M each... a merger) or falls monotonically below 2.5 M; refuted for I: s(t) has a
  minimum above 2.5 M and rises by more than 0.1 M after it.
- Q2 (A to 61.8 M). A1 (no common horizon of the members before 60 M) MET; A2 (A's separation
  within 0.05 M of R16n to 20 M) MET, A's tidal perturbation by the heavy hole at about 40 M is
  1e-3 of the binary's binding; A4 (member horizon masses drift below 1e-4 per M; no common
  horizon of a member with M) MET; A5 (below 2864 MeshBlocks) MET. A3 cannot be judged (t < 122 M).
  Further: A's s(t) follows B's within 0.1 M to 61.8 M.
- Q3 (C to its newest time, about 15-20 M). C's separation agrees with A's within 0.02 M, as R12
  did with R16n (0.002 M), and C's member masses drift as R12's (-5e-5 to -1.4e-4 per M).
- Q4 (decision). If Q1 shows a merger of the isolated pair at t_m < 122 M (the Newtonian
  pericentre time of member 2; P1's remnant closest approach 154.6 M), A and C cannot test the
  passage: they are closed as stopped and a wider or lighter binary is designed. If not, A and C
  are continued from their newest restart files with a shorter restart interval.

### Outcomes of Q1-Q3 (registered analysis F-20261124-130009-33bef4d; figures fig_b11_binary.png, fig_b11_health.png read)

- Q1, isolated m/16 to 107.85 M: s(t) falls from 4.952 M to a minimum of 3.120 M at t = 73.9 M and
  rises to 4.585 M at 107.85 M (s = 3.977 at 40, 3.151 at 70, 3.712 at 90, 4.278 at 100); the
  orbital phase rate peaks at 0.090 rad/M at the minimum; one orbit of phase (6.47 rad) by 107.85
  M; no common horizon (both finders find their member at every search, 0 failed of 3452); largest
  step of s between rows 1.3e-4 M; member masses drift -1.0e-5 to -5.5e-5 per M; rms H 4.2e-5 to
  6.0e-5, flat. Reading E (eccentric start near apocentre) HOLDS: batch 5's prediction (minimum of
  2.5-4.6 M between 40 and 100 M, then a rise; masses below 1e-4 per M) MET, "no common horizon
  before 120 M" met to 107.85 M only (the chain was cut). My own Q1 estimate (reading I at even
  odds) is REFUTED: the pair does not spiral in; the batch-5 stretch fit (merger at 93-97 M) is
  refuted by the run; risk R19 is retired in its form "the converged pair merges before the
  pericentre". Rough eccentricity from the turning points (4.95, 3.12 M): e = 0.23 [JUDGEMENT:
  coordinate separation in the moving-puncture gauge; the rise after the minimum is faster than
  the fall before it, so the coordinate orbit is not a Kepler ellipse].
- R12 against the m/16 isolated run over the common window (0-21 M): within 0.0021 M (as batch 5).
- Q2, P1b m/16 (A) to 61.86 M: A1 MET (no common horizon of the members; s = 2.74 M at 61.86 M,
  still falling at about 0.05 M per M). A2 MET at the edge: A departs from the isolated m/16 run by
  0.027 M at 10 M and 0.042 M at 20 M (bound 0.05). A4 MET in its first clause for A (member
  horizon masses -5.1e-5 to +3.0e-6 per M in the windows 3-15, 15-40, 40-62 M; heavy hole -6.1e-6
  to +9.1e-6 per M), and no member near M (closest member at 19.98 M). A5 MET (2374-2584
  MeshBlocks, peak card memory 78787 MiB of 81920). A3 not judged (t < 122 M). My added clause "A
  follows B within 0.1 M to 61.8 M" REFUTED: A - B = -0.07 at 30, -0.10 at 40, -0.27 at 50,
  -0.53 at 60 M (largest -0.58 M): the binary closes faster while its centre of mass approaches M
  (r_cm 28.7 M at 20, 25.1 at 40, 21.2 at 60). Cause not named yet: a check in which it can fail
  follows (N1 below).
- Q3, P1b m/12 (C) to 22.30 M (live tracker of the running segment): C within 0.0023 M of A at
  every time (MET, bound 0.02 M). C's member masses drift -1.2e-4 to -1.7e-4 per M (windows 3-15,
  15-22 M): my Q3 range (-5e-5 to -1.4e-4, R12's) is exceeded by one member in one window
  (REFUTED in part), and A4's bound 1e-4 per M, which C was predicted to share, FAILS for C. rms H
  of C 5.1e-5 to 5.5e-5 (A 1.3e-5 to 2.6e-5; B 4.2e-5 to 6.0e-5: the volume norms differ with the
  domain, so only the trend is compared).
- Horizon finders: a band of failed-looking rows remains after the reader's filter (sawtooth of
  up to 4e-3 in m_AH in fig_b11_health); the drifts above are least-squares slopes through it
  [JUDGEMENT: a finder that alternates between two surfaces; not a mass change].

### Q4 decision and the follow-up runs (written before any of them is submitted)

The isolated pair does not merge before the pericentre (Q1), so A and C CAN test the passage: they
are continued, not stopped. Both chains were cut by preemption (state at start), not by physics.
Remedy: the continuations write restart files every 1.0 M (A2, B2) or 1.5 M (C2) instead of 5 M
(command-line `output4/dt`; restart time of the newest files 61.80, 107.85, 20.0 M), so that a
preempted segment loses at most about 10 minutes. Each continuation is a new registered run that
starts from the newest restart file of the cut run (`binary_conv/scripts/athena_resume_bc.sh`,
same byte copy of release core-v0.5's card build `bc-ak05-gpu`, same deck, cfl_number 0.25,
constant shift_eta = 2, no lapse_leak: decisions 0025 item 3 and 0027 item 2 are met). A
sequencer (`binary_conv/scripts/seq_b11.sh`) keeps at most two jobs eligible (A2 and B2 first,
C2 held until B2 ends) and continues a chain that the segment cap cut while its measured card
time (sacct) stays below the card-hours registered for it.

- A2: P1b m/16 from A's restart 23 (t = 61.80 M) to tlim 200, gate G1, 19.5 card-hours (all of
  G1's 19.8 left after A's 11.77). Predictions: (A2-1) the binary passes a minimum separation of
  2.0-2.7 M at t = 63-75 M (B's minimum 3.12 M at 73.9 M; A is 0.53 M closer at 60 M and still
  closing) and the members do not merge (s > 1 M throughout); (A2-2) the centre of mass of the
  pair passes its closest approach to M at t = 95-115 M and r = 8-11 M (Newton 9.81 M at 104.35 M;
  GR turning point 9.25 M, lead V9); (A2-3) by t = 170 M the binary is separated: one member at more
  than 30 M from M with a positive two-body energy with M, the other bound to M with a pericentre
  of 4-8 M; which member leaves I do not predict (Newton: m1; HRNA: m2; the GR binary is eccentric
  and its phase differs from both baselines); (A2-4) no common horizon of a member with M; (A2-5)
  member horizon masses drift below 1e-4 per M outside the encounter, the heavy hole's mass changes
  by less than 1e-3 to 200 M, below 2864 MeshBlocks and inside the card's memory, rms H below 1e-4.
  Refuted as stated in each item; a merger of the members before 115 M refutes A2-1 and A2-3.
- B2: the isolated m/16 binary from B's restart 34 (t = 107.85 M) to tlim 140, gate G2, 5
  card-hours. Prediction: s(t) reaches a maximum (the next apocentre) of 4.65-4.90 M at t = 115-140
  M, below the first one (4.955 M at 5.1 M) by 0.05-0.30 M [JUDGEMENT: Peters' decay of the
  quasi-Keplerian orbit, a about 4.0 M, e about 0.23, m1 = m2 = 0.127: da/dt about -1.2e-3, so
  about -0.16 M in a semi-major axis per orbit, plus a numerical part of unknown sign]; no common
  horizon; masses drift below 1e-4 per M. Refuted: no maximum before 140 M, an apocentre above
  4.95 M (no decay) or below 4.6 M.
- C2: P1b m/12 from C's restart 6 (t = 20.0 M) to tlim 200, gate G2, 24 card-hours, held until
  B2 ends. Prediction as for A2 (A2-1 to A2-4), and against A: separations within 0.05 M up to
  the centre of mass's closest approach (0.0023 M to 22 M so far), the same member ejected, the
  ejected member's energy at infinity within 10 percent. Its member masses drift up to 2e-4 per M
  (it already exceeds 1e-4). Refuted: a different member ejected, energies apart by more than 25
  percent, separations apart by more than 0.1 M before 100 M.

### N1, a reference for A - B (prediction before the run)

Newtonian three-body problem from the start state of the P1 deck (positions, momenta, bare masses;
`stage/G0/checks/lead_checks.py newton_full`) against the same members without M: the difference
of the separations Delta_N(t) = s_3body - s_2body. Prediction: Delta_N(60) between -0.15 and
-0.8 M, i.e. the departure of A from B is tidal at Newtonian order in size and sign. Refuted:
|Delta_N(60)| < 0.1 M or a positive sign; then the departure of A from B is not the Newtonian tide
(a relativistic tidal or a gauge effect would be the candidates, to be tested, not named).

### N1m, a second candidate for A - B (prediction before the registered run)

A test integration of N1 (scratch, not registered; values not used) showed the Newtonian tide
positive at 10-40 M and negative only after about 55 M, while NR's A - B is negative from the
start (-0.027 M at 10 M). Second candidate, from the analysis F-20261124-130009-33bef4d: the
members' horizon masses in A are larger than in B by a factor mu of about 1.015 (0.1295 against
0.1275 at t = 0) at the same bare masses and momenta, because the members sit in the conformal
factor of M (1 + M/2r of about 1.018 at r = 27 M); a binary with heavier members and the same
momenta is more bound and starts nearer its apocentre. Prediction for the Newtonian two-body
problem from the eccentric start of N1e with member masses times mu (N1em): Delta(60) between
-0.15 and -0.6 M, negative from the start; with the tide added (N1emt) within a factor two of
NR's A - B at 20-60 M. Refuted: |N1em(60)| < 0.1 M or positive; then the initial-data mass offset
is not the leading cause.

### Outcomes of N1 and N1m (run F-20261124-132934-375a163; fig_b11_n1_tide.png read)

mu (A's member horizon masses over B's at t = 0) = 1.01495. Delta at 10/20/30/40/50/60 M:
- NR (A - B): -0.027, -0.042, -0.070, -0.104, -0.270, -0.528 M.
- N1 (tide, deck start, Newton circular binary e = 0.033): +0.017, +0.075, +0.155, +0.192, +0.107,
  -0.175 M. N1e (tide, eccentric start, first pericentre 3.12 M, scale 0.866 of the relative
  velocity, e = 0.227): +0.016, +0.077, +0.164, +0.171, -0.064, -0.322 M.
- N1em (members' masses times mu, no M): -0.019, -0.078, -0.173, -0.261, -0.197, +0.004 M.
- N1emt (both): -0.003, -0.001, -0.009, -0.106, -0.311, -0.283 M.
Prediction N1 (Delta_N(60) between -0.15 and -0.8 M, negative) MET for both starts, but the
Newtonian tide is POSITIVE at 10-40 M where NR's A - B is negative, so the tide at Newtonian
order does not reproduce the history. Prediction N1m: "negative from the start" MET (N1em <0 to
50 M), "N1em(60) between -0.15 and -0.6" REFUTED (+0.004: the eccentric Newtonian orbit has
already turned), "N1emt within a factor two of NR at 20-60 M" REFUTED at 20 and 30 M (-0.001
and -0.009 against -0.042 and -0.070), met at 40-60 M (factor 1.0, 0.87, 0.54). Reading
[JUDGEMENT]: the departure of A from B is of the size of the two Newtonian effects together
(tide plus the members' heavier horizon masses in M's conformal factor) at 40-60 M; the early
part (-0.03 to -0.07 M at 10-30 M) is not explained by either; the Newtonian clock does not match
the NR coordinate clock (the NR pair's minimum is at 73.9 M, the Newtonian eccentric one at 50 M),
so a time-by-time comparison is weak. No cause is named. What the runs do establish: A - B is not
a resolution effect to 22 M (C at m/12 = A at m/16 within 0.0023 M, F-20261124-130009-33bef4d).

### L-K, the lead's rerun of khsr_note's check (prediction before the run)

`khsr_note/scripts/fig_khsr.py` on the registered scan F-20261121-212757-77cdc15 reproduces the
committed `khsr_note/results/khsr_checks.json` in every number (deterministic script, same
input). Refuted: any value different beyond 1e-12 relative.
L-K outcome (run F-20261124-133112-db7d6b8): 1268 values of khsr_checks.json, 0 differences: MET.
The figure `fig_khsr_ecc.png` (read): prograde ejection probability falls from about 0.98 to
0.53-0.55 between r_a/r_t = 500 and 100 at D <= 0.5, the primary/secondary preference falls to
0.08-0.15 at 100, the mean ejection energy falls with r_a/r_t; as ms.tex:756-769 states. K1 and K2
rederived by hand (STATUS T1): E_bar = -(m^2/(m1 m2)) (M/m)^(1/3) / (2 r_a/r_t) = -2.667 for
r_a the semi-major axis; times to pericentre from r0 at r_p = r_t: parabola from 15 r_t 29.98;
ellipse e = 0.9 (a = 10) E = 1.82, r0 = 12.22; hyperbola e = 1.1, H = 1.5635, r0 = 17.40.

### Card runs loaded in this session (predictions above, "Q4 decision and the follow-up runs")

- A, C closed in nrpic-run as stopped (finish F-20261121-203144-b2cf16b: 11.77 card-hours,
  147.6 GB checksummed in 66 min; F-20261121-203247-961801d: 176 files). B (F-20261121-203156-03efdd3)
  is closed after them (background finish; HANDOFF).
- B2 F-20261124-135408-1e6db58 (G2, --gpu-hours 5: 5 segments), Slurm 5171, from B's restart 34,
  tlim 140, output4/dt = 1.0.
- A2 F-20261124-141118-fbc6419 (G1, --gpu-hours 19.5: 19 segments, 18.7 card-hours; announced
  here and in STATUS.md, decision 0014), Slurm 5172, from A's restart 23, tlim 200, output4/dt = 1.0.
- C2 F-20261124-141842-d5263e9 (G2, --gpu-hours 24: 24 segments), Slurm 5173 HELD, from C's
  restart 6, tlim 200, output4/dt = 1.5.
- All three: `binary_conv/scripts/athena_resume_bc.sh` -> bc-ak05-gpu (byte copy of release
  core-v0.5's card build, as A, B, C), cfl_number 0.25, constant shift_eta = 2, no lapse_leak.
- Sequencer `binary_conv/scripts/seq_b11.sh` started 06:18:51 PST, pid 604718 (setsid nohup),
  table scratch/F-hills/seq/b11.table, log scratch/F-hills/seq/seq_b11.log: holds C2 until B2 has
  ended for good, then releases it; continues A2, B2, C2 in place when their segment cap cuts them
  while their sacct card time is below 19.5, 5.0, 24.0 card-hours. A dry pass on A, B, C (old
  chains) and on the new table logged the expected actions (scratch/F-hills/tmp/seqdry).

### Session summary (lead, batch 11)

did: read the three card chains of batch 5 with my own reader (F-20261124-130009-33bef4d) and
judged them against the predictions written before them; tested two candidate explanations of the
passage's departure from the binary alone with Newtonian references (F-20261124-132934-375a163);
reran khsr_note's checks (F-20261124-133112-db7d6b8) and rederived K1, K2 by hand; carried note v2
into note/; closed A and C as stopped (B's finish running); registered A2, B2, C2 from the newest
restart files with short restart intervals and started a sequencer that holds C2 and continues a
cut chain within its card-hours; G1 package collected, verified (fails only on runs in flight),
reported; two requests (core: restart on SIGTERM; orch: allotment, chain cap) and one ack.
found: the isolated m/16 binary is eccentric and does not merge (minimum 3.12 M at 73.9 M; R19
retired); P1b's members are unmerged at 61.8 M (s = 2.74 M) and closer than the binary alone by
0.53 M at 60 M; C (m/12) = A (m/16) within 0.0023 M to 22 M; the chains were cut by another user's
preemptions because AthenaK writes no restart on SIGTERM and the restart interval was 5 M.
evidence: runs above; finishes of F-20261121-203144-b2cf16b, F-20261121-203247-961801d.
changed my mind about: the converged pair spiralling in (it does not: the decay of the first 20 M
was the first quarter of an eccentric orbit); the passage's binary following the isolated one
(it departs by 10-16 percent by 60 M).
open: A2 to the separation (G1), B2, C2; the cause of A - B; the G1 verifier; note v3; g2mesh.
failed predictions this session: Q1's even odds for a merger (no merger); Q2's clause "A within
0.1 M of B to 61.8 M" (-0.53 M); Q3 in part (C's masses drift up to 1.7e-4 per M) and A4 for C;
N1m's "N1em(60) in -0.15 to -0.6" (+0.004) and "N1emt within a factor two at 20-60 M" (fails at 20
and 30 M). Met: batch 5's reading E for B, A1, A2, A4 (A), A5, C's agreement with A, N1, L-K.
card-hours used this session: 0 run; registered 48.5 (A2 19.5 G1, B2 5 G2, C2 24 G2); measured use
of the batch-5 chains A 11.77, B 9.28, C 4.26 (sacct).

### L-P, a passage reader for the next session (`stage/review_wave3/b11_passage.py`)

Written for reading A2 and C2 (member distances to M, energies against M and the barycentre,
binding energy, provisional fate), joined over A + A2 and C + C2, with the full Newtonian
three-body problem of the same deck overlaid. NOT a test of a physics prediction: I ran it once
in scratch (tmp/passage_smoke) to debug it and saw its numbers before writing anything here. What
I saw [JUDGEMENT, not a confirmed prediction]: NR's E_bin is -0.52 units at 10-20 M against
Newton's -0.31 (more bound: the members' 1.5 percent heavier horizon masses and the gauge-slowed
trackers of R6 both act that way); NR's members approach M more slowly in coordinate time than
Newton's (centre of mass 21.2 M from M at 60 M against Newton's 17.0 M), so the centre-of-mass
pericentre of A2 may come later than the 95-115 M of prediction A2-2, which stands as written.
Prediction for the registered run: it repeats the scratch numbers exactly (deterministic, same
inputs). Refuted by any difference.
L-P outcome (run F-20261124-142649-5512ba0): b11_passage.json identical to the scratch run: MET. Figure fig_b11_passage.png read (distances, E_bc, E_bin; NR to 61.8 M, Newton to 200 M).

### Paused (2026-11-24 06:27 PST): where this session stopped

The pause flag /data/haiyangw/nrpic/locks/PAUSE appeared at about 06:26 PST. Started nothing new
after it. Stopped my background `nrpic-run finish F-20261121-203156-03efdd3 --status stopped`
(B, 103 GB, about 40 GB checksummed; nothing written: B's manifest stays "submitted", no
sha256sums.txt). Left running: the card chains A2 (Slurm 5172), B2 (5171), C2 (5173, held) and
the sequencer seq_b11.sh (pid 604718; decision 0026 item 2: a sequencer may submit card jobs
while the flag exists). Not done in this session: B's finish (HANDOFF command), the cosmetic
legend fix of fig_elliptic.py (note v3). Everything else of the batch-11 task is committed and
pushed.

## 2026-11-24 Batch 12 (lead, short): card runs handed to the shared queue (decision 0033)

State found: on 2026-11-24 12:00 PST orch stopped the sequencer seq_b11.sh (pid 604718; `ps -p`
shows it gone) and cancelled our three waiting jobs: B2 5171, A2 5172, C2 5173 (held); sacct shows
all three CANCELLED with Start None, so none had computed and none is to be continued in place.
Done:
- Closed the three registrations as stopped (`nrpic-run finish <id> --status stopped`, 0
  card-hours each): F-20261124-141118-fbc6419 (A2), F-20261124-135408-1e6db58 (B2),
  F-20261124-141842-d5263e9 (C2).
- Added them again to the shared queue with the same nrpic-run arguments (dry run first; `--notes`
  names the run each replaces): q0001 F-A2 priority 2 (G1 C8 waits for it), q0002 F-B2 priority 5,
  q0003 F-C2 priority 5 `--after F-B2` (the hold of the batch-11 plan). The dispatcher submitted
  q0001 at 13:04 PST: A2 is now F-20261124-210400-902c650, Slurm 5207, RUNNING. q0002 and q0003
  wait (the account's five places were filled by B, C, D and our A2).
- No wrapper was written: no chain of ours had computed when it was cut. A chain that its segment
  cap cuts from now on needs a `--cmd` wrapper (HANDOFF).
- Not done (outside this session's aim): B's finish (F-20261121-203156-03efdd3, an hour of
  checksums); updating the run ids in b11_cards.py (the new B2 and C2 ids exist only at dispatch).
Predictions: those of batch 11 ("Q4 decision": A2-1 to A2-5, B2, C2) stand unchanged for the
requeued runs; nothing was run or judged in this session. Card-hours used: 0.

## 2026-11-25T17:05Z lead, batch 21 (processors only; decisions 0033-0041)

State found (09:00 PST): A2 (q0001, F-20261124-210400-902c650) has 13 attempts (9 cut by
preemption, 4 full 50-min segments), the newest restart file hills.00063.rst, the last record
at 96.23 M; its next segment (Slurm 5294) is pending; the cards are held by another partition
until about 06:46 PST on 2026-11-26 (0041 item 6). sacct: 5.64 card-hours used of A2's 19.5.
B2 (q0002) and C2 (q0003) still wait in the queue. B (F-20261121-203156-03efdd3) still open:
its finish started in the background (log scratch/F-hills/tmp/finish_B_b21.log). What I looked at
before writing the predictions below: file listings, the first and last time of every kept
tracker copy of A2 (12 copies in trk_keep/ plus the live file; the wrapper
athena_resume_bc.sh copies the tracker files before each start), the first and last row time of
the horizon summary, history and r = 40 waveform, and the chain's event log. I have NOT
computed separations, distances, masses, overlap differences or failed-search counts.

Facts (no prediction): no deck of this track sets `<fastflow>` diagnostics (grep over
tracks/F-hills/**/*.athinput; the P1b decks have no `<fastflow>` block at all) and no run
directory under scratch/F-hills holds a horizon_status file. Every horizon number of this track
is therefore "made without the diagnostics" (decision 0040 item 3); the recheck below uses the
failure signature of the source (a failed search rewrites the last accepted row exactly), the
route accepted for Track D in decision 0041 item 4.

### Predictions before the registered analyses of this session

S, the state of the passage (script stage/review_wave3/b21_a2_state.py):
- (S1) Tracker coverage: for each of the three trackers, the copies of A2 joined (later segment
  winning from its first time on, nrread.read_tracker_merged) cover 61.80-96.23 M with no gap
  above two steps (2 x 1.953e-3 M); A + A2 joined cover 0-96.23 M. Refuted: any larger gap.
- (S2) Where a later segment recomputes a stretch an earlier copy holds, positions at the same
  cycle agree within 1e-5 M (round-off growth after a restart). Refuted: a difference above
  1e-3 M, which would mean the restart file does not carry the tracker state.
- (S3) Horizon summaries, the history and the waveforms of A2 are appended, not truncated:
  each covers 61.8-96.2 M; after keeping the last row of each time the waveforms at r = 40, 48,
  70, 90 hold every 0.25-M sample from 62 to 96 (137 times). Refuted: a missing sample.
  So nothing of the passage written so far is lost, and nothing needs rebuilding beyond the join.
- (S4) A2-1 (batch 11), judged on the joined data: minimum separation 2.0-2.7 M at t = 63-75 M,
  s > 1 M throughout. Refuted as written there.
- (S5) The centre of mass of the pair has not yet passed its closest approach to M at 96.23 M:
  its distance to M is 9-16 M and still falling. Then A2-2 stays open, not judged. Refuted: a
  minimum before 96 M (then A2-2 is judged now).
- (S6) A2-5 to 96.2 M only: member horizon masses drift below 1e-4 per M (fit 65-95 M, accepted
  searches only), the heavy hole's mass changes by less than 1e-3, rms H below 1e-4.

H, the horizon recheck of decision 0040 item 3 (script stage/review_wave3/b21_horizon_recheck.py),
over the card runs whose horizon numbers enter G1 (P1, R8, R12, R16n, B, A, A2, C):
- (H1) Failed searches (exact repeat of columns 3-12, or a non-finite or zero mass) are below
  1 percent of the searches of every member finder at m/16 and m/12 before 96 M; at m/8 (P1, R8;
  the finder at about 4 cells per radius, R7) I give no number.
- (H2) The drift statements of G1 hold on accepted searches only: m/8 members 1.0-1.7e-3 per M
  (P1 to 45 M, R8), m/16 members below 1e-4 per M (R16n, A, A2), C's members 1.2-1.7e-4 per M;
  and the slope over all rows differs from the slope over accepted rows by less than 10 percent.
- (H3) P1's merger: the first row of finder 0 with a mass above 0.2 is an accepted search at
  48.81 M (0.2686) and finder 1's at 49.06 M (0.2693); the tracker separation falls below 0.1 M
  at 48.79 M (independent of the finder).
- (H4) "No common horizon of a member with M": in P1, A, A2 and C the heavy hole's accepted
  masses stay within 1 percent of their median; no member finder reports a mass above 0.5.

### Outcomes (registered analyses of this session; figures read)

Runs: F-20261125-170453-1175d44 (b21_a2_state.py, fig_b21_a2_state), F-20261125-170540-aa39bea and
F-20261125-170632-5aa9786 (b21_horizon_recheck.py, fig_b21_horizon_recheck; the second adds the
times for H4 and supersedes the first for H4 only), F-20261125-170646-6dd4ae4 (b11_passage.py on
A + A2 to 96.23 M and C, Newton overlaid, fig_b11_passage). All PARTIAL for A2 (data to its last
record, 96.23 M).
- S1 MET: each tracker of A2 (13 files: 12 kept copies + live) joins to 61.80-96.23 M with a
  largest step of 1.953e-3 M (one step); A + A2 joined: 0-96.23 M, 49270 times, no gap.
- S2 MET: wherever a later segment recomputed a stretch, positions at common cycles agree to
  at most 1.1e-12 M (A) and 6.2e-14 M (A2), and exactly at the restart cycle: the restart file
  carries the tracker state, the recomputation repeats to round-off.
- S3 MET: horizon summaries (61.81-96.22 M), history (62-96.23 M) and the four waveforms are
  appended across restarts; after keeping the last row per time the waveforms hold all 137
  samples 62-96 M (160 raw rows: the overlaps).
  => Nothing of the passage written so far is lost. The truncation of the tracker file at each
  restart (present in core-v0.5 as in v0.7) cost nothing here because athena_resume_bc.sh copies
  the tracker files into trk_keep/ before every start, and nrread.read_tracker_merged joins them.
- S4 = A2-1 REFUTED (timing only): the pair's closest approach is s = 2.110 M at t = 76.37 M
  (band 2.0-2.7 M: met; window 63-75 M: missed by 1.4 M); s > 1 M throughout (no merger to 96.23
  M). B, the pair alone, turned at 73.9 M; the passage's tide delays the turn by about 2.5 M.
  I name no cause beyond that comparison.
- S5 MET: the pair's centre of mass is 13.06 M from M at 96.25 M and closing at 0.237 M per M
  (last 5 M); its closest approach is still ahead, A2-2 stays open (not judged). Newton from the
  same deck has m1's closest approach 12.07 M at 95.75 M and the binary unbound (E_bin > 0) by
  about 95 M; NR's binary is still bound at 96 M (E_bin = -0.82 units) and both members are bound
  to M (b11_passage). NR runs late against Newton, as batch 11 saw at 60 M.
- S6 MET to the last record (A2-5 partial): member horizon drift 3.1e-5 and -8.1e-6 per M (65-95
  M), heavy hole's mass range 6.9e-4, rms H at most 3.1e-5; no failed search by the signature.
- H1 MET: no failed search in any member finder at m/16 or m/12 (R12, R16n + B, A + A2, C). At
  m/8: P1 0.09-0.4 percent (at t < 2 M and 47.5-49.1 M, the merger), R8 0.6 percent (t < 0.3 M).
- H2 REFUTED IN PART (the bands I wrote, at the second digit), the statements stand otherwise:
  slopes over accepted searches equal those over all rows in every window (the failed searches
  lie outside the fit windows), so no drift statement of G1 depended on a failed search. P1
  10-40 M: 1.12e-3 and 1.65e-3 per M; R8 10-21 M: 0.92e-3 and 1.43e-3 (0.92 is below the band
  1.0-1.7e-3 of RISKS R4); m/16 all below 3.1e-5 (MET); C 15-22 M: 1.22e-4 and 1.71e-4 (1.71
  above the band 1.2-1.7e-4 by rounding). Wording to use from now on: m/8 0.9-1.7e-3 per M; C
  1.2-1.7e-4 per M (to two digits).
- H3 MET: P1 finder 0 first above 0.2 at 48.8125 M (0.26857, accepted, no failure after it),
  finder 1 at 49.0625 M (0.26930, accepted); tracker separation below 0.1 M at 48.793 M.
- H4 REFUTED as written, for P1 only: P1's heavy hole leaves 1 percent of its median only in the
  first three searches (t = 0, 0.0625, 0.125 M: 0.984, the initial transient); after 1 M its
  largest departure is 0.70 percent; A + A2 5.0e-4, C 1.2e-4. No member finder exceeds 0.27 (the
  merged binary of P1). "No common horizon of a member with M" stands, made without diagnostics.

### Decision on the passage (the task's point 2), with its prediction

Choice: CONTINUE THE CHAIN AS IT IS and read it through the join; do not switch executables and
do not rerun. Reasons: (i) S1-S3: nothing is lost and the join is exact; (ii) core's answer of
2026-11-25 (restart-on-sigterm-answer): restart files must be read by the build that wrote them,
and A2 writes them with core-v0.5's card build; core-restart-finder's executable is tested only
from core-v0.7 restart files, never on a card (q0049 not run), and would put two executables into
one passage; (iii) a rerun would spend again the 17.4 card-hours of A + A2 for the same outputs.
Not done: no submission (cards held to 2026-11-26 morning; q0049 unjudged).
What happens next by itself: the pending job 5294 runs segment 14 with the chain script copied
at its submission (the old one: a preemption counts). Its successor is submitted with the chain
script of the worktree after today's merge (commit 01747be45: attempts cut by a signal do not
count). So 6 counted segments remain under MAX_SEGMENTS = 19.
Prediction (refuted outside the ranges): the chain stops at its cap with its last record at
125-140 M and A2's card time at 10-14 card-hours (5.64 now + 6 x 0.84 + preempted attempts);
the join stays complete (S1-S3 hold at the end). The pair's centre of mass passes its closest
approach to M before the cap (between 100 and 125 M), so A2-2 can be judged then; A2-3 (the
separation by 170 M) cannot: it needs a continuation of about 35-45 M more (5-7 card-hours),
which fits A2's registered 19.5 card-hours if preemptions stay below about 3 card-hours.
At the cap: raise MAX_SEGMENTS in chain/config.sh and restart the chain through a `--cmd` queue
entry (the script's own instruction), within A2's 19.5 card-hours; record it as a continuation in
the manifest. Asked of orch: outbox 20261125T*__to-orch__a2-tail-plan.

### Finding (source reading, no run): the finder's status file cannot be switched on in a chain

I considered adding `fastflow/diagnostics=true` to A2's EXTRA_ARGS (chain/config.sh is sourced by
each job) so that the passage's pericentre gets status files (decision 0040 item 3). Checked in the
source first: z4c/fastflow.cpp line 285 reads `diagnostics` only if it exists (DoesParameterExist),
so it is never written into a restart file; parameter_input.cpp lines 397-403 make a command-line
parameter that the restart's block lacks a fatal error. So the override would stop the chain at its
next start. Not done. Request to core (outbox finder-diagnostics-on-restart): read it with
GetOrAddBoolean (default false) so later restart files carry it, or let a restart take a new
parameter of an existing block. A2, B2, C2 stay "made without the diagnostics".

### Close of batch 21 (09:15 PST)

Stage G1: collect (20 items kept), verify --no-checksums (FAIL only on `runs`: A2 still
submitted; rerun 15/15, compare 42/42, regenerate 30/30), report written. The first verify with
checksums was started and stopped by me (pid 3658857) after it began hashing hundreds of GB; the
checksum caches of A, C, P1, R16n, R8, R12 are being built in the background by `nrpic-run verify`
(log scratch/F-hills/tmp/cache_warm_b21.log; read-only, commits nothing), so the `--full` pass
before the gate review will be short. G0 is signed (coord/GATES.md); nothing to add to stage/G0.
Card-hours used in this session: 0. Nothing submitted (cards held; q0049 unjudged). Inbox: 13
messages acknowledged. Pushed: track/F-hills.

## 2026-11-26T05:45Z lead, batch 25 (A2 ended at its cap; continuation; G1 verifier's requests)

State found (21:40 PST): queue entry q0001 (A2, F-20261124-210400-902c650) is done: chain STATUS
FAILED "MAX_SEGMENTS=19 reached after attempt 21 (2 not counted)", last segment job 5349 stopped at
its wall clock at t = 133.000 M (cycle 68096); newest restart hills.00105.rst. sacct over the 21
jobs 5207-5349: 11.15 card-hours (Elapsed). The batch-21 prediction on the cap (125-140 M, 10-14
card-hours) holds on both counts: 133.0 M, 11.15 card-hours. B2 (q0002) is submitted (job 5357
pending); C2 (q0003) waits after it. Nothing of A2's analysis has been computed yet.

### Prediction R25 before the processor test of a restart with an extra input file (0043 item 5)

Test (script stage/review_wave3/b25_diag_restart.py; executable: the chain's wrapper
binary_conv/scripts/athena_resume_bc.sh with NRPIC_REAL_ATHENA = .work/build_cpu_v05/src/athena,
the processor build of the source of A2's card build core-v0.5; deck problems/tests/
by_horizon_coarse.athinput, nrpic_cf puncture with AMR, tracker and finder every cycle, restart
every cycle): a first run to cycle 2; then, each in its own directory holding a copy of that
restart in rst/ (as A2's directory does, so the wrapper passes its arguments through), with the
chain's argument order `-r rst/<file> -d <dir> -t 00:50:00 <extra> time/nlim=5`:
b `-i add.athinput` (holding `<fastflow>` and `diagnostics = true`), c control; then b2 from b's
last restart with the same `-i` again to nlim = 6.
- (R25-1) b exits 0 and writes hc.horizon_status_0.txt with one record per cycle searched (3 or 4
  records); c exits 0 and writes no status file. Refuted: b refused or no record, or c with one.
- (R25-2) Every other file b and c write (history, horizon summary and shape, verbose finder
  file, tracker file) is byte-identical between b and c. Refuted: any byte difference outside the
  status file and the restart files (whose parameter header differs by the added line).
- (R25-3) b's restart files carry `diagnostics` in their `<fastflow>` block, and b2 (restart from
  one of them with the same `-i` again, as every later chain segment will do) exits 0 and appends
  status records. Refuted: b2 refused (for instance as a duplicate parameter).
If R25-1 to R25-3 hold, A2's continuation carries `-i <file>` in its EXTRA_ARGS; if any fails, the
continuation goes without it and this entry says so. The test is on processors; the card build is
a byte copy of the same release's card build [JUDGEMENT: parameter reading is host code, the same
in both builds].

### Prediction B25 before rerunning the readers on A2 to 133.0 M (b21_a2_state.py, b11_passage.py)

Looked at before writing: the chain's event log, the newest restart's name, the last three rows of
hills.co_0.txt (positions only, no distance computed), the `<fastflow>` block of hills.00105.rst.
- (B25-1) S1-S3 extended to the end: A + A2 joined cover 0-133.0 M with no tracker gap above two
  steps; the r = 40 waveform holds every 0.25-M sample to 133 M. Refuted: any gap or missing sample.
- (B25-2) A2-2 as written in batch 11: the pair's centre of mass passes its closest approach to M
  at t = 95-115 M, r = 8-11 M. From batch 21 (13.06 M at 96.25 M, closing at 0.237 M per M) I expect
  the turn late in the window, 103-115 M. Refuted: outside either range, or no turn by 133 M.
- (B25-3) A2-4 to 133 M: no common horizon of a member with M (heavy hole's accepted masses within
  1 percent of their median; no member finder above 0.5).
- (B25-4) A2-5 to 133 M: member horizon drift below 1e-4 per M outside the encounter (fit on
  accepted searches), heavy hole's mass changes by less than 1e-3, rms H below 1e-4.
- (B25-5) State for A2-3 (judged only at 170 M): by 133 M the pair's two-body energy (b11_passage,
  same definition as batch 21) has turned positive, i.e. the binary is disrupted; Newton from the
  same deck unbinds it by about 95 M and NR ran late by about 10-20 M so far. Refuted: E_bin < 0
  at 133 M.

### Outcomes B25 (registered: F-20261126-054946-a21f229 b21_a2_state.py after its axis fix, which
### supersedes F-20261126-054835-f1e1caa (same numbers, figure cut at 120 M); F-20261126-054957-6cdb7cf
### b11_passage.py; figures fig_b21_a2_state.png and fig_b11_passage.png read)

- B25-1 MET: trackers of A + A2 joined 0-132.998 M, 68096 times, largest gap one step (1.953e-3 M);
  overlaps of recomputed stretches agree to 1.25e-9 M at most (tracker 0 at 104 M; bound 1e-5);
  waveforms at r = 40, 48, 70, 90 hold every 0.25-M sample to 132.75 M (none missing).
- B25-2 = A2-2 REFUTED: the centre of mass of the pair has NOT turned by 133.0 M; it is 5.42 M from
  M and still closing at 0.161 M per M (last 5 M). It entered the band 8-11 M without turning there.
  The batch-21 forecast "the centre of mass turns before the cap, at 100-125 M" is refuted with it.
  The reason is visible in the members: the pair came apart (s = 6.91 M at 133 M and rising,
  fig_b21_a2_state panel 3), m2 is near its own closest approach to M (8.74 M, distance flat at the
  end), and m1 falls almost radially into M (2.49 M from M at 133 M, closing at about 0.6 M per M
  over the last 30 M, fig_b11_passage panel 1). The centre-of-mass distance is no longer a useful
  pericentre once the pair is disrupted.
- B25-3 = A2-4 holds to 133 M: no member finder above 0.13 (finder 0 max 0.12985), heavy hole's
  accepted masses within 0.11 percent of their median 1.00385; no common horizon yet. At risk in
  the next few M: m1 at 2.49 M and closing will probably merge with M (prediction C25 below).
- B25-4 = A2-5 REFUTED IN PART: the heavy hole's horizon mass changes by 1.545e-3 (1.00289 to
  1.00443) by 133 M, above the 1e-3 written for 200 M (the verifier's F1 foresaw this from 120-125 M);
  member drifts over 65-95 M 3.09e-5 and -8.05e-6 (fractions of the mass per M) MET; rms H at most
  6.04e-5 (below 1e-4) MET; MeshBlocks 1968-2584 (below 2864) and card memory peak 78789 MiB MET,
  but 1.2 GB below the card's 80 GB. Made without the diagnostics; which finder branch is the
  better surface is undecided (F1).
- B25-5 MET: the pair's two-body energy is +1.59 units at 133 M (bound throughout to about 125 M,
  -0.45 at 120 M): the binary is disrupted between 120 and 133 M, about 25-35 M later than in Newton
  (E_bin > 0 at 100 M there). Coordinate energies (R6) [JUDGEMENT on their meaning].
- New, not predicted: the fates are the reverse of Newton's so far. Newton from the same deck ejects
  m1 (E_0M = +1.49 units at 200 M, closest approach 12.07 M at 95.75 M) and binds m2 (5.78 M at
  122.1 M). NR at 133 M: m1 deeply bound to M (E_0M = -8.34 units at 2.49 M) and plunging; m2 at
  8.74 M with E_1M = +0.08 units (marginal). [JUDGEMENT: a member that falls in on a nearly radial
  orbit after the disruption is a relativistic outcome (capture below the parabolic plunge bound
  of about 4 M in angular momentum) and the most interesting result of the passage if it holds; it
  is coordinate-gauge data until the horizons confirm it.]
- Cap prediction (batch 21) MET: the chain stopped at its cap at 133.0 M (band 125-140) with 11.15
  card-hours (band 10-14).

### Prediction C25 for the continuation (queue entry below; from hills.00105.rst at 133.0 M)

Continuation: tracks/F-hills/binary_conv/scripts/continue_chain.sh F-20261124-210400-902c650 28
--extra-input tracks/F-hills/binary_conv/inputs/fastflow_diag.athinput (if R25 holds), one
`--cmd` entry of the shared queue at priority 2; cap 28 counted segments (9 more, 7.5 card-hours
without preemption: 18.7 of A2's 19.5; tlim stays 200).
- (C25-1) m1 merges with M before 145 M: the tracker distance m1-M falls below 0.5 M by 140 M and
  M's finder (finder 2) reports a mass of 1.11-1.14 (1.004 + 0.129 minus radiation) by 145 M,
  accepted, with the status file (if present) showing found = 1. Refuted: m1 turns at r > 1 M
  and recedes, or no jump of M's mass by 150 M.
- (C25-2) m2 is not captured: it passes its closest approach to M at 7.5-9 M before 140 M; by the
  chain's end its distance to M grows. Whether it is unbound I do not predict (E_1M = +0.08 now).
- (C25-3) The chain reaches at least 170 M (the separation of criterion (iv)) within the 9
  segments if at most one attempt is cut by preemption; segment rate 5.5-6.5 M per 50 min, faster
  after the merger. Refuted: below 170 M at the cap without preemption.
- (C25-4) Card memory stays below 80 GB through the merger (the overlapping refined regions of m1
  and M reduce the MeshBlocks) [JUDGEMENT; the margin is 1.2 GB, RISKS R23].
- (C25-5) With the extra input file: a horizon_status file per finder from 133 M on; the history,
  tracker and summary outputs continue as before (R25-2 on processors).

### Outcome R25 (registered F-20261126-054626-7301561, 1 core, 20 min; fig_diag_restart.png read)

PASS, all three as predicted. Through A2's wrapper with the core-v0.5 processor build and the
chain's argument order: b (`-r <own rst> -d <dir> -t 00:50:00 -i add.athinput time/nlim=5`) exit 0
with 3 status records (cycles 2-4, all "found"); c (control) exit 0, no status file (R25-1).
History, tracker, horizon summary, shape and verbose files of b and c byte-identical (R25-2). b's
restart files carry `diagnostics = true` in `<fastflow>`; b2 (restart from b's last restart with
the same `-i` again) exit 0 with one more record (R25-3). Not tested here: the card build (byte
copy of the same release's card build; host-side parameter reading [JUDGEMENT]) and
scripts/submit_chain.sh itself, which passes extra arguments verbatim into EXTRA_ARGS and appends
them after `-r <rst> -d <dir> -t <wall>` (lines 149, 198, 297; the wrapper's dry run shows the
line). Decision: A2's continuation carries `-i tracks/F-hills/binary_conv/inputs/fastflow_diag.athinput`.

### Close of batch 25 (22:10 PST)

Queue: A2's continuation is entry q0069 (F-A2c, priority 2, `--cmd` continue_chain.sh ... 28
--extra-input .../fastflow_diag.athinput), waiting (the account was at five jobs). B2 q0002
submitted (Slurm 5357 pending), C2 q0003 waits after it. Outbox: info to orch
(a2-cap-and-continuation). Inbox: 4 messages acknowledged. Stage G1: collect (20 items; my
earlier edit had dropped C19 and C20, which collect re-added empty; restored with their evidence),
verify --no-checksums FAIL only on `runs` (A2 continuing, B2 queued, R25 then still running; rerun
15/15, compare 42/42, regenerate 30/30), report written. G1 NOT met (C8, C18). Card-hours used in
this session: 0 (processors: R25 one core 20 min; four reader runs one core each).

## 2026-11-27T23:25Z lead, batch 34 (A2 ended at 186.0 M; F-B2, F-C2 ended; G1 package)

State found (15:21 PST): q0069 (A2's continuation) done. Chain STATUS FAILED "sbatch failed after:
resubmitted after wall-clock stop": the segment of job 5492 stopped at its wall clock at t =
186.002 M (cycle 95233), wrote hills.00166.rst, and the resubmission was refused by Slurm
("Batch job submission failed: I/O error writing script/environment to file", chain/slurm-5492.out),
a failure of the machine, not of the run; 46 attempts, 19 cut by a signal, 27 counted of the cap 28.
C2 (q0003, F-20261126-131751-89eaff8) stopped the same way at 04:17 PST at t = 106.69 M (27
attempts, 18 uncounted, cap 24). B2 (q0002, F-20261126-052133-10f9a5f) DONE at tlim 140. Looked at
before writing the predictions below: the chain logs, the last three rows of hills.co_0.txt
(positions only, no distance computed), the header and first five rows of
hills.horizon_status_2.txt (133.00-133.13 M: found 1, reason 0, 30 flow iterations, mass 1.00443,
mean expansion -4.6e-3). Nothing else of 133-186 M has been read. All three runs closed with
`nrpic-run finish` (A2 and C2 `--status stopped`, B2 from its STATUS), started in the background.

### Prediction D34 before the horizon reader b34_horizons.py and the rerun of b21/b11 to 186 M

C25-1 to C25-5 (batch 25) stand as written and are judged from these runs. In addition, for the
status files (finder 0 = m1, 1 = m2, 2 = M; puncture_setup's finder, no polishing, card build
core-v0.5):
- (D34-1, F1) From 133 M to m1's merger the heavy hole's searches do not split into two found
  branches: the searches on a lower branch are either not found (reason 3 or 6; the summary then
  repeats an older surface) or found with a |mean expansion| at least twice that of the upper
  branch, so the upper branch is the converged surface. Refuted: two branches both found with
  |mean expansion| within a factor 2 of each other (then F1 is a limit of the finder at this
  tolerance, undecided by the status file).
- (D34-2) m1's merger: finder 0 is found while the tracker distance m1-M is above 1.5 M and is
  not found (any reason) at every search after the tracker distance falls below 0.5 M; finder 2
  stays found through the merger except for at most a few searches, and its found mass rises by
  0.10-0.14 within 10 M of the tracker distance falling below 1 M (C25-1's 1.11-1.14 is the
  absolute value). Refuted: finder 0 found after the tracker distance is below 0.5 M, or no rise
  of finder 2's found mass.
- (D34-3) m2: finder 1 found at every search to 186 M with its mass within 1e-3 of its median
  over 133-186 M (no merger, no common horizon of m2 with M); m2's tracker distance to M has a
  single minimum of 7.5-9 M before 140 M and then grows (C25-2).
- (D34-4) Newton from the same deck (b11_passage) keeps the reverse fates to 200 M (m1 ejected,
  m2 bound), so NR and Newton disagree on both members' fates.

### Outcomes D34, C25, A2-3 to A2-5 (registered: F-20261127-232657-163727d b34_horizons.py, after
### F-20261127-232531-8d16e2c failed (the status rows end with '# <reason in words>', which
### nrread.read_table skips: no row read; parser fixed in b34_horizons.py); F-20261127-232849-14345be
### b21_a2_state.py; F-20261127-232940-3f652bf b11_passage.py; figures fig_b34_horizons.png,
### fig_b34_f1.png, fig_b21_a2_state.png, fig_b11_passage.png read)

What the horizons show (status files, 1697 distinct search times per finder, 133.0-186.0 M) and
what is a coordinate reading (trackers):
- [VERIFIED, horizons] m1 and M have a common horizon from 137.5 M: finder 2 (M) is found at every
  search 133-186 M; its area mass is 1.0044-1.0161 before (median 1.00529 over 133-137.35 M) and
  1.1129-1.1145 after (median 1.11367 over 143.35-186 M), a rise of 0.1084; the first found mass
  above 1.10 is at 137.5 M; mean radius 1.278 -> 1.646; its centre sits on M's tracker (median
  3e-6 M before, 2e-7 M after). 1.0044 + 0.1295 = 1.1339 against 1.1137: the area mass is the
  irreducible mass, and the summary's mass with spin reaches 1.1236 (b21 S6 finder2 max)
  [TO VERIFY: remnant spin and radiated energy not computed].
- [VERIFIED, horizons] m1's own horizon (area mass 0.13, |mean expansion| below 2e-3) is found
  at all 115 searches while the trackers put m1 more than 1.5 M from M, and to about 141 M, i.e.
  some 3.5 M inside the common horizon (fig_b34_horizons panels 2-3). From about 141 M to 147.66 M
  finder 0 reports "found" at 117 searches with area masses 0.8-1.04 and |mean expansion| 1-24:
  these are not horizons; the found flag at puncture_setup's tolerance accepted them (status0
  abs_hmean_found max 23.7). After 147.66 M finder 0 ends at the iteration limit (reason 6, 1227
  searches).
- [VERIFIED, horizons] m2's horizon is found at every search 133-186 M with area mass 0.12954,
  within 6.4e-4 of that median: no merger of m2 and no common horizon of m2 with M to 186 M.
- [coordinate reading] m1-M tracker distance below 1.5 M at 136.6 M, below 1.0 M at 138.35 M,
  below 0.5 M at 140.55 M, 1.3e-9 M at 186 M (the trackers coincide). m2-M: one minimum 8.733 M
  at 134.3 M, then 8.93 (140), 10.18 (150), 11.85 (160), 13.84 (170), 16.09 (180), 17.53 M (186);
  slope 0.236 M per M over the last 10 M. m2's coordinate two-body energy with M: +0.12 units at
  186 M with M's pre-merger horizon mass (b11_passage), and about -0.04 units if M is replaced by
  the remnant's 1.1137 [JUDGEMENT, arithmetic: -0.11 m2 / 17.5 M = -8e-4 M = -0.16 units];
  gauge velocities (RISKS R6). m2's fate: receding on a marginal orbit, bound or unbound UNDECIDED.
- Newton from the same deck (b11_passage, b34): m1 passes M at 12.07 M (95.75 M) and leaves
  (39.4 M at 186 M, E_0M +1.49 units at 200 M); m2 passes at 5.78 M (122.1 M) and stays bound
  (9.43 M at 200 M, E_1M -1.63). NR: m1 captured by M (common horizon), m2 passes at 8.73 M and
  recedes. The fates of m1 differ (captured against ejected); m2's orbit differs (pericentre 8.73
  against 5.78 M, 17.5 against 9.7 M at 186 M), its fate is undecided in NR.

Judgements:
- D34-1 (F1) REFUTED. From 133.0 to 135.2 M there is ONE branch of found heavy-hole masses
  (1.00443 at 133.0 M rising to 1.0055); from 135.2 M, as m1 comes within about 2 M, two branches
  again, both found, with median |mean expansion| 4.64e-3 (upper) and 4.61e-3 (lower): the status
  file does not separate them. Finder 2 stops after a median of 6 flow iterations (4-97); a found
  search means the mass rule held, not a vanishing expansion. F1 decided in part: the restarted
  finder at 133.0 M lands on the upper branch (A's early value 1.0040, so the upper branch moved
  by +4e-4 over 133 M), the lower branch of 86.6-133 M does not reappear before the approach of m1;
  which branch is the converged surface is not established [JUDGEMENT: the lower branch is a
  plateau of a flow stopped early, as in finder_stop.md's two plateaus of Track D]. Test that
  decides it: polished searches (core-v0.8, polish_iterations 100, mass_tol 1e-5, and mass_tol
  1e-9) on two or three of A2's restart files between 87 and 133 M (not run; G2 list).
- D34-2 MET IN PART. Finder 0 found at every search with the tracker distance above 1.5 M (115 of
  115) MET; "not found at every search with the tracker distance below 0.5 M" REFUTED as written
  (117 of 1455 found, all of them spurious surfaces, above); finder 2 found through the merger
  (492 of 492 searches within 10 M of 138.35 M) MET; rise 0.1084 (band 0.10-0.14) MET, at 137.5 M,
  within 10 M of the tracker distance falling below 1 M MET.
- D34-3 MET: finder 1 found at 1697 of 1697 searches, mass within 6.4e-4 of its median; one
  minimum of the m2-M distance, 8.733 M at 134.3 M (band 7.5-9 M, before 140 M), then growing.
- D34-4 MET: Newton keeps m1 ejected and m2 bound to 200 M; NR and Newton disagree on m1's fate
  (captured against ejected) and on m2's orbit; on m2's fate only if NR's m2 is unbound (undecided).
- C25-1 MET except one clause: m1 merges with M before 145 M (common horizon at 137.5 M) MET; M's
  finder found with mass 1.1137 by 145 M MET (band 1.11-1.14); "the tracker distance falls below
  0.5 M by 140 M" REFUTED as written (140.55 M).
- C25-2 MET: m2 not captured, closest approach 8.733 M at 134.3 M, distance growing to 186 M.
- C25-3 MET on the target, REFUTED on the rate: the chain reached 186.0 M (>= 170) with 8 counted
  segments of the 9, although 17 attempts were cut by preemption (not "at most one"); progress per
  50-min segment (chain/events.log wall-clock stops 139.25, 145.05, 150.24, 155.46, 170.25, 175.49,
  180.81, 186.00 M) 6.25 and 5.80 M up to the merger, then 5.19-5.33 M: below the band 5.5-6.5 and
  slower, not faster, after the merger. The chain ended by a Slurm submission failure ("I/O error
  writing script/environment to file", chain/slurm-5492.out), not by its cap.
- C25-4 MET: card memory peak 78789 MiB in every segment through the merger (below 80 GB; the same
  peak in every segment suggests the allocator's pool [JUDGEMENT]); MeshBlocks 1968-2584.
- C25-5 MET: a status file per finder from 133.0 M; trackers, history, summaries and waveforms
  continue to 186.0 M (b21 S1 max gap one step, S2 overlaps <= 1.25e-9 M, S3 waveforms at r = 40
  every 0.25 M to 186.0 M, none missing).
- A2-3 REFUTED: by 170 M the binary is separated (E_bin > 0 from about 125 M) but no member is at
  more than 30 M from M (m2 at 13.84 M at 170 M, energy marginal) and the other member is not bound
  with a pericentre of 4-8 M: m1 is captured by M.
- A2-4 REFUTED: a common horizon of m1 with M from 137.5 M (finder 2's mass 1.0053 -> 1.1137).
- A2-5: member drift below 1e-4 per M (fractions of the mass; 65-95 M fits 3.1e-5 and -8.1e-6;
  m2 within 6.4e-4 of 0.1295 over 133-186 M) MET; rms H at most 6.19e-5 (< 1e-4) MET; MeshBlocks
  below 2864 and card memory MET; the heavy hole's change below 1e-3 to 200 M REFUTED (1.55e-3 by
  133 M before the merger; the merger itself adds 0.108).
- Item C8 (one complete vacuum passage) is MET in my judgement: A + A2 joined 0-186.0 M without a
  gap, beyond the 170 M asked; the outcome is read from horizons (m1 captured by M, m2 receding)
  with the constraint norm below 1e-4 throughout. At one resolution (m/16); C2 (m/12) stopped at
  106.69 M (G2).
- F-B2 (F-20261126-052133-10f9a5f) DONE at tlim 140 (trackers, history to 140.0 M, no non-finite
  value); F-C2 (F-20261126-131751-89eaff8) stopped by the same Slurm I/O failure at 106.69 M (27
  attempts, 18 cut by preemption), no non-finite value. Both closed; not analysed (G2).

### Close of batch 34 (15:40 PST)

Stage G1: collect (20 items kept), CHECKLIST C8 PASS, C18 OPEN (verifier's rerun follows), C19,
C20 updated; OPEN.md, STATUS.md (stage), EVIDENCE.md, REVIEW.md rewritten; verify --no-checksums
FAIL only on `runs` (A2, B2, C2 still being closed by `nrpic-run finish`, whose checksum passes over
about 1.2 TB were started at 15:22 PST; rerun 15/15, compare 42/42, regenerate 30/30), report
written. The lead judges G1 complete for an independent review; not passed by the lead. Outbox:
request to orch (g1-package-complete-passage-186m: review, verifier rerun, retention of A2's 724 GB
of restart files, the Slurm I/O failure), request to core (finder-found-flag-and-branches). Inbox:
2 messages acknowledged (core's v0.8 finder polishing, orch's release core-v0.8). Card-hours used
in this session: 0 (processors only: four reader runs, one core each, one of them failed). Card
time of the runs that ended since batch 25 (sacct): A2's continuation 8.55 (A2 in all 19.70), C2
9.37, B2 3.52.

## 2026-11-28T02:05Z lead, batch 35 (A2 to 200 M; verifier's part-2 corrections; decision 0048 item 2)

State at start (17:56 PST 2026-11-27): main merged (0048, batch-35 spec). The gate review
(stage/G1/GATE_REVIEW.md, b85a9a540, e9d2a844a) recommends PASS WITH RESERVATIONS; decision 0048
item 2 leaves two things before the tag: (a) the passage to t = 200 M (scope criterion (iv); the
chain stopped at 186.002 M when Slurm refused a submission, `chain/slurm-5492.out`), (b) the
corrections of the verifier's part 2. A2 (F-20261124-210400-902c650) is closed `stopped`; chain
STATUS FAILED, 46 attempts, 19 not counted (27 counted of the cap 28); newest restart
`rst/hills.00166.rst` (186.002 M). Shared queue full (5 of 5, all pending, none of F).

### Continuation of A2 to 200 M: tool change

`binary_conv/scripts/continue_chain.sh` refused a closed manifest. New option `--reopen` (only a
manifest closed as `stopped`; its continuation record carries `status_before`), per
harness/RULES.md "Runs continued in place" (a run closed before its last record is open again and
`nrpic-run finish` closes it from the chain's STATUS). Dry run with `--reopen ... 31 --extra-input
binary_conv/inputs/fastflow_diag.athinput`: deck and executable byte-equal to the chain's, the
diagnostics input already in EXTRA_ARGS (not added twice), 27 used of the new cap 31; without
`--reopen` it still refuses (exit 2).

### Predictions D35 for the continuation from 186.002 M to tlim 200 M (before it is queued)

Basis: the batch-34 readers (F-20261127-232657-163727d `b34_horizons.json`: d1 13.84, 16.09,
17.53 M at 170, 180, 186 M, slope 0.236 over the last 10 M) and the last rows of A2's own files at
186.0 M (tracker 1 at (-9.711, 12.650), v = (-0.3387, 0.0155); tracker 2 (M) at (0.824, -1.361),
v = (0.0343, -0.0100); so the relative speed is 0.374 with radial part 0.244 at 17.53 M; summary 2:
Christodoulou mass 1.12291, S = 0.31887, S/M^2 = 0.2529, hrms 3.4e-4, mean expansion -0.040;
status 2 area mass 1.11375; summary 2 over 150-186 M: M_chr 1.12250-1.12298, S/M^2
0.25286-0.25322). All positions and speeds are coordinate quantities in the evolved gauge (R6).

- D35-1 chain: reaches tlim 200 with chain STATUS DONE in 3 counted segments (at most 4 under the
  cap 31); every Slurm job of it COMPLETED or cut by a signal and resubmitted (sacct); card time
  2.4-3.2 card-hours (14 M at 5.19-5.33 M per 50-min segment = 2.6-2.7 segments of up to 59 min).
  Decision 0048 item 2(a) says "about one card-hour": I expect about 2.7. Refuted if the chain
  ends other than DONE, needs a fifth counted segment, or uses more than 3.5 card-hours.
- D35-2 record: A + A2 trackers joined to 200.0 M (last time in [199.95, 200.05]), no step above
  2 x 2^-9 M in 186-200 M, restart overlaps <= 1e-8 M.
- D35-3 m2's distance to M (trackers 1, 2) at 200 M in [20.5, 21.5] M (central 21.0, radial speed
  near 0.245), increasing monotonically over 186-200 M.
- D35-4 m2's speed at 200 M: relative to M in [0.33, 0.37] (0.374 at 186 M, decelerating), its
  radial part in [0.22, 0.27]; m2's own coordinate speed in [0.30, 0.345] (0.339 at 186 M).
- D35-5 merged black hole (finder 2): found at every search 186-200 M; area mass (status col 7) in
  [1.1128, 1.1146]; Christodoulou mass (summary col 3) in [1.1220, 1.1235]; S/M_chr^2 in
  [0.2520, 0.2540]; summary hrms in [1e-4, 1e-3] at every search (that is: NOT converged in the
  sense of the verifier's F5; the surface is quoted with its residual).
- D35-6 m2's horizon (finder 1): found at every search; area mass in [0.1285, 0.1300].
- D35-7 constraint: rms H below 1e-4 at every history record 186-200 M, at most 2.0e-5.
- D35-8 mesh: MeshBlocks <= 2584 and card memory peak <= 80 GB in every new segment.
- D35-9 outcome: unchanged at 200 M (m1 inside the common horizon, no separate horizon of m1
  found by finder 2; m2 receding). Refuted if m2's distance falls or finder 0 finds a surface of
  mass near 0.13 with hrms below 1e-3.

### Corrections run (before it runs): reader and note

- Reader b21_a2_state.py with the verifier's corrections, run F-20261128-020208-d7c6f1c (made
  and read in this session, see outcomes below).
- D35-N (note run_all with the schematics as of core-v0.8): the two schematics change only in
  the four items now green (tracker file kept on a continued run in both; status file and found
  flag in both; resubmission after a preemption in the data flow); every data figure's numbers
  JSON and `tables/ledger.tex` equal to v2's committed files (no input changed). Refuted if any
  numbers JSON or the ledger differs.

### Outcomes of batch 35 (18:10 PST)

- Reader b21_a2_state.py corrected and rerun on the record to 186.0 M, F-20261128-020208-d7c6f1c
  (one core, 15 s; fig_b21_a2_state read): label and title from the chain's state ("ENDED at
  186.000 M, chain FAILED"); S1 max step 2^-9 M, S2 overlaps <= 1.248e-9 M (MET as before); S6
  with hrms <= 1e-2: member drifts 65-95 M 2.21e-5 and -3.4e-7 per M (3.09e-5 and -8.1e-6 with
  the unconverged searches), dropped 245 (finder 0) and 421 (finder 1) accepted searches; m2's
  converged range 0.12939-0.12964; heavy hole on hrms < 1e-6 over 86.6-131 M: 618 searches,
  median 1.004216, range 6.42e-5, hrms <= 3.6e-8; 1.00444 at 133 M, 1.00531 at 135 M, at most
  1.0161 (hrms 1.1e-2) before 137.4 M; MeshBlocks A 2374-2584 (jobs 4866, 4875), A2 1968-2514
  (Total at the start of job 5230; largest end count 2444); card peak 78789 MiB; rms H at most
  6.19e-5 (135.5 M), 1.51e-5 at the end. S7 at 186.0 M: m2 17.5297 M from M, v_rel 0.3739
  (radial 0.2445), m2's speed 0.3390, M's tracker 0.0358; remnant (summary) 1.122912, S/M^2
  0.25288, hrms 3.37e-4, mean expansion -0.0402; m2 0.129639, hrms 1.4e-6. These confirm the
  verifier's part-2 numbers where both exist (v_rel, chi, MeshBlocks 2514, the overlap at 104 M)
  and correct three of my batch-34 statements (1.55e-3 by 133 M; MeshBlocks 1968-2584; m2 within
  6.4e-4 including an unconverged branch).
- D35-N MET: run_all F-20261128-020409-a3edb04; all twelve numbers JSON, ledger.tex and
  parameters.tex byte-equal to v2's; both schematics read (four items green). Note v2.1
  compiled: 24 pages, 0 undefined references, 0 overfull boxes; checker candidates only the run
  ids of the appendix and script docstrings, as in v2. `note/main.pdf` is 1.37 MB, above the
  1-MB guideline of the session (v2's was the same size and already tracked).
- A2's continuation: q0091 waiting (5 of 5 jobs of the account in Slurm at 18:09 PST: two of A
  running, three pending). Nothing of D35-1..9 can be judged in this session.
- Restart files (decision 0048 items 2, 8; nothing deleted): sizes per run in HANDOFF.md.
- Card-hours used in this session: 0 (processors only: two registered runs, one core each).

### Close of batch 35 (18:13 PST, by `date`)

Stage G1: collect (20 kept), C8/C10/C11/C18 updated, verify PASS (0 failed; 3802 of 3817 output
checksums from the cache, no --full), report regenerated with a lead's note: the tool's PASS is not
the gate's; the 200-M clause waits for q0091 (waiting, 5 of 5 account jobs in Slurm). Outbox: two
messages to orch (g1-corrections-applied-200m-queued; g1-full-checksum-pass). Inbox: core's
restart-parameters-and-finder-check acknowledged. Pushed 48a885357. Card-hours this session: 0.

## 2026-11-28 batch 41 (lead, about 45 minutes): the passage read to 200 M; D35-1..9 judged

Start 07:58 PST (`date`); main merged (core-v0.9 on main; nothing of this owner rebuilt); no
pause flag. No helper packages finished since batch 35.

### q0091 closed

- Chain `F-20261124-210400-902c650/chain/STATUS` DONE at 03:59 PST: "finished: time=2.000000e+02
  cycle=102400". Jobs since the continuation (events.log): 5570, 5579, 5588, 5597, 5604, 5613,
  5620, 5628, 5635, 5642, 5651, 5664 PREEMPTED (each followed by "submitted job" of the next in
  events.log), 5676 COMPLETED (2335 s). Sum of ElapsedRaw of the 13 jobs 9669 s = 2.69
  card-hours (sacct). Restart files advanced 166 -> 176 through the signal-cut attempts.
- `nrpic-run finish F-20261124-210400-902c650`: completed (exit 0), 641 output files
  checksummed (131 hashed again, 78.0 GB read; 510 from the cache, 776.5 GB), card-hours of the
  whole run A2 22.39 over 59 jobs (manifest). Nothing of the restart files deleted.
- Full checksum pass started detached at 08:06 PST, before the readings (pid 1346011):
  `harness/bin/nrpic-stage verify F-hills G1 --full`, log
  `/data/haiyangw/nrpic/scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log`; it verifies
  commit f0e18c850 (the finish commit) and rewrites `stage/G1/VERIFY_RESULTS.{json,md}` when it ends
  (hours; about 2 TB).

### Readings (the predictions are D35-1..9 of batch 35, committed in 72543633f before q0091 ran)

Registered, one core each: F-20261128-160721-f0e18c8 (`b21_a2_state.py`: record, health, end
state; 23 s) and F-20261128-160749-2ba694f (`b34_horizons.py`: status files 133-200 M; 23 s).
Figures read: fig_b21_a2_state (label "A2 COMPLETE (200.0 M, chain DONE)"; overlaps all below
1e-9 M; s and m2-M rise monotonically to 21 M; m1-M at 0 from about 145 M), fig_b34_horizons
(finder 2 and finder 1 found to 200 M; finder 0 not found after 147.7 M; |status column 10| of
finder 2 about 0.04 after 165 M (the figure's label "mean expansion" is the file's column name;
the column is the surface integral of H, see core's answer below); finder 1's branch at |mean expansion| 0.035-0.052 over
160.6-179.2 M is the unconverged branch of batch 35, not after 186 M), fig_b34_f1 (unchanged:
F1's window 133-137.4 M).

- D35-1 chain: DONE, every job COMPLETED or cut by a signal and resubmitted, 2.69 card-hours
  (in 2.4-3.2). The refutation clauses (not DONE, a fifth counted segment, above 3.5 card-hours)
  did not occur. FAILED IN ONE CLAUSE: "3 counted segments": one counted segment (job 5676);
  12 attempts were cut by preemption (8 s to 2446 s) and not counted; the chain's counter stood at
  27 of 31 through them. Decision 0048 item 2(a)'s "about one card-hour" was low by a factor 2.7,
  as predicted.
- D35-2 record: MET. A + A2 trackers joined to 199.998 M (in [199.95, 200.05]); largest step
  2^-9 M over the whole record (S1), largest restart overlap 1.248e-9 M (S2, the one at 104 M; no
  new overlap above it); summaries, history (to 200.0 M, step 0.5 M) and the four wave spheres
  (to 199.75 M, none missing on the 0.25-M grid) complete (S3).
- D35-3 m2-M at 200 M: MET. 21.072 M (in [20.5, 21.5]), monotonic over 186-200 M; radial speed
  0.260.
- D35-4 speeds at 200 M: MET. v_rel 0.3539 (in [0.33, 0.37]), radial 0.2602 (in [0.22, 0.27]),
  m2's own 0.3199 (in [0.30, 0.345]); M's tracker 0.0344.
- D35-5 merged black hole (finder 2): MET. Status file: found at 517 of 517 rows after 186 M
  (rows include the repeats of restarts; 447 distinct search times in the summary); area mass
  1.11367-1.11375 (in [1.1128, 1.1146]); summary: Christodoulou mass 1.122827-1.122912 (in
  [1.1220, 1.1235]), S/M_chr^2 0.25277-0.25288 (in [0.2520, 0.2540]), hrms 3.37e-4 to 3.77e-4
  (in [1e-4, 1e-3]). At 199.969 M: M_chr 1.122827, S 0.31877, chi 0.25284, hrms 3.77e-4, mean
  expansion -0.0434 (summary hmean = status column 10: the surface INTEGRAL of H, a length, by
  core's reading of fastflow.cpp, outbox 20261128T021500Z; area-mean H = 0.0434/(16 pi 1.11367^2) =
  7.0e-4, times m 7.8e-4, a lower bound of the rms measure of core-v0.9's trapped_tol). Not
  converged in the sense of F5 (the pre-capture upper branch had hrms
  1e-8): every remnant number is quoted with this residual.
- D35-6 m2's horizon (finder 1): MET. 517 of 517 found; area mass 0.129628-0.129640 (in
  [0.1285, 0.1300]); summary hrms 1.28e-6 to 1.82e-6, chi at most 1.06e-3; at 199.969 M 0.129628.
- D35-7 constraint: MET. rms H at most 1.80e-5 over the 29 history records 186-200 M (bound
  2.0e-5); 1.30e-5 at 200 M; the whole record's maximum stays 6.19e-5 at 135.5 M.
- D35-8 mesh: MET as meant. Segment logs of jobs 5570-5676: MeshBlocks 2206-2318 at start
  ("Total"), 2318 at the end of 5676 (bound 2584); card memory peak 78789 MiB (76.9 GiB) in jobs
  5570, below the card's 80 GiB (81920 MiB). Written as "80 GB" in the prediction: read as 80e9
  bytes it would be exceeded (82.6e9); I meant the card's capacity, as in batch 35's reading.
- D35-9 outcome: MET. At 200 M m1's tracker sits on M's (2.6e-12 M), finder 0 found nothing at
  the 517 searches after 186 M (last found 147.66 M, a surface that is not a horizon: batch 34),
  finder 2's centre within 1.5e-7 M of M's tracker; m2 recedes (monotonic). Newton from the same
  deck: the reverse fates (F-20261127-232940-3f652bf), unchanged.

Not changed by the reading: m2's fate is undecided in coordinates (two-body energy of batch 34);
F1 decided for 86.6-131 M by hrms; one resolution only (C2 at m/12 to 106.69 M is G2).
Card-hours this session: 0 new submissions; q0091's 2.69 card-hours were spent overnight.

### Inbox, outbox and close of batch 41

- Acknowledged five messages. core 20261128T021500Z: status column 10 ("mean_expansion") and the
  summary's hmean are the surface INTEGRAL of H (a length; area-mean H = col10/(16 pi m^2));
  `hmean_tol` (100 when absent) is an abort test, not an acceptance test; a core-v0.5 restart
  file under core-v0.8 is untested (one-cycle comparison suggested): the batch-41 texts (C8,
  this entry, REVIEW-wave3, RISKS R25) now name it so; older texts (batches 34-35, the note)
  still say "mean expansion" and are corrected when note v3 is written. orch queue audit: q0001,
  q0069, q0003 known (A2 continued by q0091; C2 stopped at its cap, G2). kb claims5: claim 451
  superseded by 638; SCOPING l. 210 cites the paper locator, so nothing changes. core v0.9 and
  orch's release note: information; no deck of this owner changes.
- Outbox: one line to orch, `g1-passage-200m` (run ids, state and log of the full pass).
- Stage G1: collect (20 kept), verify with the cache PASS (0 failed; 3925 output files, 8 hashed
  again; 15 of 15 scripts rerun, 42 files compared, 30 figures regenerated), report regenerated
  with the lead's note. The full pass (pid 1346011) was still running at 08:16 PST (9 min).
- Card-hours this session: 0 submitted. Processor: two reader runs (one core, 23 s each), the
  finish (8 min, one core) and the full pass (one core, running).
- Failed prediction this session: D35-1's clause "3 counted segments" (one counted).

## 2026-11-28 batch 42 (lead, about an hour): G1 signed; C2 continued; finder-branch test; G2 plan

Start 10:25 PST (`date`); main merged (decisions 0052, 0053; batch-42 spec); no pause flag; inbox
empty (the five messages of batch 41 acknowledged then). The full checksum pass of G1 (pid
1346011) had ended: `[checksums] PASS 3915 output files: 3915 hashed again (bytes read, 2039.15
GB), 0 taken from the cache`, verify PASS (0 failed checks; log
`scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log`); VERIFY_RESULTS committed
(5f1f2e3db). Gate G1 is SIGNED by the orchestrator, pass with reservations (decision 0053,
coord/GATES.md, tag `stage/F-hills/G1-pass-20261128`); not by this lead.

### State of C2 before its continuation (what was looked at before the prediction)

C2 (F-20261126-131751-89eaff8, P1b at m/12, card build bc-ak05-gpu of core-v0.5) stopped at
t = 106.69 M (cycle 40970, job 5491) by the Slurm submission I/O failure of 2026-11-27 04:17,
NOT by its cap (HANDOFF said "at its cap": wrong; 9 counted segments of 24, 27 attempts, 18 cut by
preemption; chain/events.log). Progress per 50-min segment 80.60 -> 89.18 -> 97.98 -> 106.69 M:
8.6-8.8 M (m/16 over the same stretch: 5.6-6.6 M). Looked at: fig_b11_passage.png of
F-20261127-232940-3f652bf (drawn in batch 34, not judged). It shows the m/12 member NOT on the
m/16 track already before 107 M: at 106.7 M m1-M is about 11.5 M at m/12 against about 9 M at
m/16, and m2-M about 10.5 M at m/12 against about 12 M at m/16 (read off the figure, not
computed); E_bin's dip at 76 M is about -0.8 units at m/12 against -1.05 at m/16. So at m/12 m1
lags by some 2.5 M (about 9 M of time at its approach speed) and m2 is closer to M.

### Prediction C42 for the continuation of C2 (106.69 -> 200 M; queue entry below)

Facts of the m/16 passage it is compared with (A + A2; journal batches 34 and 41): m1 merges with
M, common horizon first found at 137.5 M (finder 2's area mass 1.0053 -> 1.1137); m2's one
minimum distance 8.733 M at 134.3 M, 17.53 M at 186 M, 21.07 M at 200 M, receding; Newton from
the same deck gives the reverse fates.
- (C42-1) Same member merges [JUDGEMENT, probability about 2/3]: m1 forms a common horizon with M
  (finder 2's area mass rises by 0.10-0.14 within 10 M of the m1-M tracker distance falling below
  1 M), first found LATER than at m/16, between 140 and 155 M; m2 does not merge with M to 200 M.
  Refuted if m2 merges with M, if both merge, or if no common horizon is found by 170 M.
- (C42-2) m2's orbit: one minimum of the m2-M distance, deeper than at m/16 (6.0-8.7 M), between
  110 and 140 M, then growing; m2-M at 186 M between 10 and 18 M (m/16: 17.53), monotonic over
  170-200 M. Refuted if the minimum lies outside 6.0-8.7 M, if m2-M decreases over 170-200 M (a
  second approach), or if the 186-M distance lies outside 10-18 M.
- (C42-3) Remnant area mass 1.105-1.125 (m/16 1.1137); m2's area mass within 1e-3 of its value at
  107 M; rms H (history) below 1e-4 throughout. Refuted by any value outside.
- (C42-4) Chain: reaches tlim 200 within the new cap of 23 counted segments (14 more), 11-13
  counted segments at 7.5-9 M each, 10-14 card-hours including the preempted attempts. Refuted by
  a stop short of 200 M at the cap, or by more than 16 card-hours.
- (C42-5) With the extra input file: a horizon_status file per finder from 106.69 M; trackers,
  history, summaries, waveforms continue without a gap (overlaps below 1e-8 M).
What a refutation of C42-1 means: the fates of the passage depend on the mesh at the resolutions
we can afford, and G2's "passage at a second resolution" then reports a resolution-dependent
outcome, not a confirmed one (decision 0053 item 2: the outcome rests on one mesh). Horizon numbers
of this member come from the core-v0.5 finder without polishing (R25): quoted with hrms; the
polished re-search on its restart files waits for the cross-build check of part 2.

C2's continuation is queued as q0113 (label F-C2-to200, priority 2, `continue_chain.sh --reopen
F-20261126-131751-89eaff8 23 --extra-input .../fastflow_diag.athinput`; dry run checked the deck and
the executable byte-identical with the chain's, newest restart hills.00072.rst; the build that wrote
its restart files, core-v0.5 card build bc-ak05-gpu). Not yet dispatched at 10:40 PST.

### Prediction F42 before the finder-branch test on A2's restart files (processors)

Question (F1, decision 0053 item 3): which of the heavy hole's finder branches of 86.6-133 M is the
apparent horizon. The summary of finder 2 holds an upper branch (hrms below 1e-6, median 1.004216 by
the verifier's count) and lower branches (hrms 1e-4 to 6.5e-4). Core has NOT tested a core-v0.5
restart file under a later build (outbox 20261128T021500Z item 3, carried over to core-v0.9 in
20261128T074000Z): its suggested check comes first and is part of this run.
Script `stage/review_wave3/b42_finder_branches.py` (registered run below): reads time and cycle from
the headers of A2's restart files, takes the files nearest 90, 110 and 128 M, and continues each for
ONE cycle on processors (6 threads; outputs other than history, trackers and finder switched off;
member finders 0 and 1 stopped; finder 2 searched at that cycle, `find_every = 1`):
  X5 / X9: threaded processor builds of core-v0.5 and core-v0.9, the deck's finder settings
           unchanged (mass_tol_2 1e-5, no polishing), file at 110 M (the cross-build check);
  P9: core-v0.9, `polish_iterations_2 = 100`, at all three files;
  T9: core-v0.9, `mass_tol_2 = 1e-9`, `flow_iterations_2 = 4000`, at all three files.
- (F42-1) X5 and X9 agree: finder 2's area mass and summary mass to 1e-10 (relative), the same
  flow-iteration count, and the history row after the cycle to 1e-12 relative (threaded reductions
  only). Refuted by a larger difference: then core-v0.9 does not read the core-v0.5 file the same
  way, P9 and T9 are not used, and the test is redone with the core-v0.5 build and the tight rule.
- (F42-2) P9 lands on the UPPER branch at each of the three times: summary mass within 3e-5 of the
  median of the in-run rows with hrms below 1e-6 within 1 M of that time, with hrms below 1e-6.
  Refuted if P9's mass lies nearer a lower-branch row (hrms above 1e-4) than that median, or its
  hrms exceeds 1e-5 [then the decision of F1 by the summary's residual is wrong].
- (F42-3) T9 agrees with P9 within 1e-6 in mass at each time (core's card check: 6.3e-8). Refuted
  by a larger difference.
- (F42-4) No branch prediction for X5/X9 (the unpolished rule stopped early in the run on both
  branches) [JUDGEMENT].
- (F42-5) Cost: each case below 30 min on 6 threads and 150 GB of memory. Refuted by a case that
  takes longer than 45 min or is killed for memory.

### Outcome F42 (run F-20261128-183230-662ac2d, 6 threads, 8 cases of 153-243 s, 10:32-10:59 PST;
### judgement and figure by the registered replot F-20261128-190120-b4f091c; fig_b42_finder_branches.png read)

Restart files (headers read by the script): hills.00055.rst t = 90.0 (cycle 46080), hills.00078.rst
t = 110.0 (56320), hills.00099.rst t = 128.0 (65536). Each case made one search of finder 2 at the
file's own time (the step after it reached nlim before the next search).
- F42-1 MET. X5 (core-v0.5) and X9 (core-v0.9) at 110 M: summary mass 1.003301017312035 in both
  (relative difference 0), area mass equal, 7 flow iterations each, hrms 4.2010156550140e-4
  against ...139e-4 (1.6e-14). Both equal the card run's own search at 110.0 M (1.003300998,
  hrms 4.2010158e-4) to 1.9e-8. core-v0.9 reads the core-v0.5 card restart file the same way.
- F42-2 REFUTED as written. P9 (polish_iterations_2 100) lands ABOVE both in-run branches, not on
  the upper one: 1.004285842 (90 M), 1.004278127 (110 M), 1.004273285 (128 M), i.e. 6.74e-5,
  6.76e-5, 6.46e-5 above the median of the in-run rows with hrms < 1e-6 within 1 M (1.0042184,
  1.0042106, 1.0042087), against the band 3e-5; hrms 1.6e-10, 2.0e-10, 8.4e-10 (below 1e-6, that
  clause met); the lower branches lie 3.5e-4 to 1.3e-3 below.
- F42-3 MET. T9 (mass_tol_2 1e-9) minus P9: -4.9e-9, -4.2e-9, -3.1e-9 (bound 1e-6).
- F42-4 (no prediction): X5/X9 at 110.0 M land on the lower branch, as the card run's search at
  that time did. The in-run searches cycle between branches search by search (two at 110 and
  128 M, three at 90 M: 1.00422 hrms 2.4e-8, 1.00390 hrms 1.6e-4, 1.00372 hrms 2.6e-4).
- F42-5 MET: 153-243 s per case, resident memory about 80 GB.
What it establishes [VERIFIED by two stopping rules agreeing to 5e-9, on the same files, with the
build check of F42-1]: the heavy hole's converged horizon mass is 1.0042858, 1.0042781, 1.0042733
at 90, 110, 128 M (change -1.26e-5 over 38 M, -3.3e-7 per M). F1 as decided in batch 35 ("the
upper branch, hrms 1e-8, is the horizon") is WRONG by 6.5e-5 in mass: no in-run branch is the
converged surface, and a summary hrms of 1e-8 does not certify convergence at that level. The
batch-25 statement "the heavy hole's mass changes by 1.55e-3 by 133 M" mixes branches; the
converged mass changes by 1.3e-5 over 90-128 M. Not established: the cause of the 6.5e-5 offset
of the unpolished upper branch (asked of core: what summary column 9 measures); the remnant's
converged mass after 137.5 M (its in-run hrms 3.8e-4): next, the same polished search on A2's
restart files after the merger (about 3 min per file on processors).
Side effect, on record: each case wrote the run's final outputs, a 5-GB restart file among them
(45.7 GB in the run directory, checksummed by `nrpic-run finish`; nothing deleted). Next time
add `output4/file_type` handling or run in a directory meant to be discarded by decision.

### Close of batch 42

- C2's continuation: q0113 waiting (not dispatched by 11:03 PST); prediction C42 committed before.
- G2 plan: `stage/G2/PLAN.md`; outbox to orch `g2-criteria-not-fitting-as-written` (request).
- Note: only the wording of status column 10 corrected (schematic script docstring, b34 labels);
  v3 waits for the second resolution.
- Card-hours this session: 0 used (q0113 queued: 10-14 expected). Processors: the finder test
  (6 threads, 27 min), the replot (1 core, seconds).
- Failed predictions this session: F42-2 (band of 3e-5; the polished surface lies 6.5e-5 above the
  in-run upper branch).

## 2026-12-01 batch 46 (lead, about 75 minutes): C2 to 200 M read; finder grid; next G2 runs

Start 04:33 PST (`date`); main merged (decisions 0054 to 0057; 0057 item 3: a horizon mass states
the finder's angular grid and is repeated once offline on a finer grid); no pause flag; inbox: one
message (release core-v0.10, info). q0113 (F-C2-to200) is `done`: chain/STATUS DONE, last job 5878
ended at t = 200.000 (cycle 76801); `nrpic-run finish F-20261126-131751-89eaff8` started in the
background (608 GB in the run directory, 138 restart files; nothing deleted, decision 0048 item 8).
Defect on record: the continuation record of q0113 in C2's manifest gives as its reason "ended the
chain at 186.0 M (decision 0048 item 2(a); batch 35)", the text of A2's wrapper; C2 was cut at
106.69 M by the Slurm I/O error (JOURNAL batch 42). The wrapper's reason string is fixed below.

### What was looked at before the registered reader (said so that the judgement is not post hoc)

Before writing the reader, the status files of C2 were sampled with awk (every 60th row): from
about 139 M finders 0 and 1 (m1, m2) both report the SAME surface (centre equal to 1e-9, area mass
0.2425-0.2453), finder 2 (M) stays at 1.0028-1.0044 to 200 M. So at m/12 the binary members
merge WITH EACH OTHER near 138 M and M captures nothing, where at m/16 m1 merged with M at 137.5 M.
C42-1 (written in batch 42, before the run) is refuted by this; the registered reader below gives
the numbers.

### Predictions B46 before the registered reader `stage/review_wave3/b46_two_res.py`

The reader joins trackers, finder status/summaries and the history of A + A2 (m/16), C + C2
(m/12), the pair alone at m/16 (R16n + B + B2, 0-140 M, NOT read before) and at m/12 (R12, 0-21 M),
and the Newtonian three-body orbit from the deck. For the two-resolution difference of every G2
criterion of the passage (decision 0054 item 1(a): reported, no order).
- (B46-1) Pair alone at m/16 (B2, first reading): the two member finders stay separate to 140 M
  (no surface of area mass above 0.2), the orbit-averaged separation falls by less than 0.5 M over
  0-140 M [JUDGEMENT: the GW inspiral time of a_b = 5, m_b = 0.25 is about 3e3 M (Peters)].
  Refuted by a common surface or a larger fall.
- (B46-2) C (m/12): the members' common surface is first found between 136 and 141 M (the awk
  sample saw 0.128 at 136.5 and 0.242 at 139); after it the merged pair is bound to M (its
  two-body energy with M negative; distance to M stays below 12 M to 200 M). Refuted otherwise.
- (B46-3) C42-2 to C42-5 are judged as written; C42-2's clauses about m2 alone lose their object
  after m2 merges with m1 (said now: they are judged on the merged pair's tracker of m2).

### Prediction G46 before the finder-grid test (decision 0057 item 3; processors)

Every horizon number of this track's packages comes from the grid that `puncture_setup` sets,
`<fastflow> ntheta = 16, lmax = 8` (athenak/src/pgen/nrpic/nrpic_puncture_setup.hpp l. 167-168;
the decks name no grid: said now in the decks' comments and in stage/G2/PLAN.md). Test
`stage/review_wave3/b46_finder_grid.py` (registered below): one cycle on processors (core-v0.10
threaded build, 6 threads) from restart files of A2 (110 M: M, m1, m2 before the capture; 200 M:
the remnant of M + m1, and m2) and of C2 (200 M: the merged pair and M), all three finders
polished (polish_iterations 100, mass_tol 1e-5), once on the runs' grid G (16, 8) and once on the
finer grid F (32, 16) of finder_stop.md section 2. Final outputs turned into 2D slices.
Reference: finder_stop.md section 2 (Track D's runs, not recomputed by core): at (16, 8) the mass of
a puncture horizon at r about 2.2 M is 1.80e-4 to 1.85e-4 below its value at (32, 16).
- (G46-1) For each of M, m1, m2 at 110 M: F found; (m_F - m_G)/m_G between +1e-4 and +5e-4
  [JUDGEMENT: round puncture horizons as Track D's]. Refuted by a negative difference or one
  outside the band.
- (G46-2) Remnant of A2 at 200 M (about 62 M after the capture) and C2's merged pair at 200 M
  (62 M after its merger): same band, +1e-4 to +5e-4. Refuted outside it (above 1e-3 would mean
  the G1 remnant mass 1.1137 carries an angular error at the 1e-3 level).
- (G46-3) G at 110 M, finder 2, equals F42's polished P9 (1.004278127, core-v0.9) to 1e-8
  (core-v0.10 writes core-v0.9's bytes without deposit_adaptive). Refuted by a larger difference.
- (G46-4) Cost: each case below 10 min on 6 threads; no file above 100 MB written. Refuted
  otherwise (then the slice overrides did not suppress the final 3D and restart outputs).

### Prediction P46 before the card run F-B12-to140 (pair alone at m/12, 21 -> 140 M; queued below)

Why this run first (and not the gauge leg of PLAN 4.3): C (m/12) and A (m/16) give different fates
(reader b46_two_res, run F-20261201-123839-a7cc457: at m/12 the members merge with each other at
137.75 M; at m/16 m1 merges with M at 137.5 M). The m/8 member was rejected because its pair merged
by resolution (BC-4). Whether the m/12 PAIR ALONE keeps its orbit over the same 140 M decides if C
is an admissible second mesh at all; the pair alone at m/16 (R16n + B + B2) keeps it (first
reading, b46: separation 4.84 M at 15 M, minimum 3.12 M, 4.85 M at 130 M, member masses 0.127). Run:
R12 (F-20261121-153707-1eaa5d4, m/12, 0-21.06 M) continued from its restart 6 (t = 21.0599, cycle
8087) to tlim 140, restart files every 1.5 M, with the build of R12, C, C2, B and B2 (bc-ak05-gpu,
core-v0.5 card build: one build within the comparison, decision 0057 task rule).
- (P46-1) No common surface to 140 M: both member finders stay at area mass 0.126-0.129.
  Refuted by a found surface above 0.2 (then C's merger at 137.75 M is the pair's own numerical
  decay, m/12 is not an admissible mesh for 140 M, and G2's two-mesh item has one member).
- (P46-2) The pair's first pericentre after 21 M: minimum separation 2.9-3.3 M (m/16 alone 3.12)
  between 65 and 90 M; separation at 130 M 4.5-5.0 M (m/16 4.85). Refuted outside either band.
- (P46-3) Cost 8-11 card-hours, at most 12 counted segments. Refuted above 12 card-hours.

### Prediction N46 before the Newtonian phase scan `stage/review_wave3/b46_newton_phase.py` (processors)

Question: is the fate of P1b at D = 1.23 a smooth function of the binary's phase (then two meshes
that disagree on the fate disagree on something robust) or does it change on small phase shifts
(then a fate difference between meshes is what a small phase error gives, and a single-phase
passage cannot verify a fate)? Scan: the deck's binary rotated about its barycentre by delta in
[-180, 180) every 3 deg and in [-15, 15] every 0.5 deg, Newtonian three-body to 200 M, fates by
proxies (header of the script). Also the NR pair phase m/12 minus m/16 from the trackers.
- (N46-1) At least three distinct fates over the full circle, and at least one change of fate
  within +-15 deg of the deck's phase [JUDGEMENT: D = 1.23 lies near the tidal radius, where
  exchange and ionisation probabilities change with phase]. Refuted if the fate is one value over
  +-15 deg.
- (N46-2) The deck's phase (delta = 0) gives 'm1u m2b' (m1 ejected, m2 bound; the G1 reading).
  Refuted otherwise (then the reader or the G1 statement is wrong).
- (N46-3) NR pair phase m/12 - m/16: below 5 deg in magnitude at 20 M, growing to 10-60 deg by
  100 M [JUDGEMENT: the separations differ by 0.5 M at 75-100 M, figure of b46_two_res]. Refuted
  outside either band.

### Outcomes C42 and B46 (reader b46_two_res.py: F-20261201-123839-a7cc457, rerun after a label fix
### F-20261201-124822-9949682; fig_b46_two_res.png read). Chain record: chain/events.log, sacct.

The m/12 passage C + C2 (P1b, 0-200 M):
- Members' common surface: finder 0 first above area mass 0.2 at 137.125 M, both finders at
  137.75 M (last separate search 137.708 M), centres equal to 1e-6 M from 148.08 M; merged pair's
  area mass 0.2445 (median after +5 M; range 0.2425-0.2453; grid ntheta 16, lmax 8, unpolished).
- M captures nothing: finder 2 at most 1.00437, 1.00397 at 200 M (no surface above 1.10).
- Merged pair to M (coordinate tracker distance): minimum 5.864 M at 156.85 M, 6.24 at 140 M,
  8.31 at 186 M, 10.33 at 200 M, growing 0.135 M/M over the last 30 M; two-body energy with M from
  tracker velocities -0.0188 (range -0.0218 to -0.0118): bound, on an orbit about M [coordinate
  energy, JUDGEMENT on its meaning].
- Constraint (volume rms of H on the 0.5-M schedule): 5e-5 at 20 M, 6.3e-5 at 100 M, maximum
  1.445e-4 at 134.5 M, 8.8e-6 at 200 M (m/16: 1.8e-5, 2.6e-5, maximum 6.2e-5 at 135.5 M). One row
  off the schedule, the final output of segment 29 cut by the wall clock at 123.281 M, reads 1.0e-2
  (volume 1.3724e8 against 1.3660e8 in every other row); the 18 other off-schedule rows of C and the
  27 of A are at the level of their neighbours. Not explained [TO VERIFY: which field of that final
  history output; the evolved state shows nothing at 123.5 M].
- Trackers: largest step between rows 0.0026 M (C), 0.0020 M (A); history 0.5 M. No gap.
- Chain: 10 jobs 5811-5878, all COMPLETED, none preempted; 10 counted segments of 8.3-10.4 M;
  8.10 card-hours (sacct ElapsedRaw 29162 s).

Two-resolution differences (m/12 minus m/16; reported, no order claimed, decision 0054 item 1(a)):
fate (m/16: m1 merges with M at 137.5 M, m2 recedes to 21.07 M at 200 M; m/12: m1 and m2 merge
with each other at 137.75 M and the merged pair stays bound to M); heavy hole's early area mass
-2.6e-6; members' early area masses -2.0e-5, -4.9e-5; pair separation (20-M running mean)
+0.44 M at 100 M and -1.31 M at 120 M; m1-M +3.04 M and m2-M -1.68 M at 120 M; volume rms of H
+3.8e-5 at 100 M (a factor 2.5 to 3 above m/16 before the capture).

- C42-1 REFUTED: no common horizon with M by 170 M (none to 200 M); the members merge with each
  other instead. The fates of the passage depend on the mesh at the meshes we can afford.
- C42-2 REFUTED (clauses about m2 read on the merged pair after 137.75 M): minimum 5.86 M at
  156.85 M, outside both the 6.0-8.7 M band and the 110-140 M window; 8.31 M at 186 M, outside
  10-18 M; monotonic growth over 170-200 M (that clause met).
- C42-3 REFUTED: no remnant of M + m1 (finder 2 stays at 1.0040); m2's area mass rose from 0.12692
  (106.7 M) to 0.12886 (136.5 M), 1.9e-3, before it merged; the volume rms of H exceeds 1e-4 from
  about 125 M to 137 M on the schedule (maximum 1.445e-4) and once at 1.0e-2 off it.
- C42-4 MET by its refutation clauses (reached tlim within the cap, 8.10 card-hours below 16);
  its bands missed low: 10 counted segments (predicted 11-13), 8.3-10.4 M each (7.5-9), 8.10
  card-hours (10-14). No preemption in this stretch.
- C42-5 MET: status files from 106.708 M; trackers and history without a gap.
- B46-1 MET with a correction of its measure: a 20-M window is not an orbit average (the pair's
  Kepler period at a_b = 5, m_b = 0.25 is 140 M, arithmetic); the m/16 pair alone keeps its two
  finders separate to 140 M (area masses at most 0.1277) and its separation one period apart is
  4.84 M (15 M) and 4.85 M (130 M); minimum 3.12 M.
- B46-2 MET: common surface at 137.75 M (window 136-141); merged pair bound to M, 5.86-10.33 M.
- B46-3: judged as written above.
What it establishes [VERIFIED from the registered outputs]: at the two affordable meshes the
passage P1b ends in different fates, so the passage at D = 1.23 is not a verified outcome at
present resolution. What it does not establish: which mesh is closer to the continuum fate, and
whether the m/12 pair merges by itself (queued P46, q0129) or through the encounter.

### Outcome N46 (F-20261201-124414-d5e5447; fig_b46_newton_phase.png read)

170 Newtonian integrations to 200 M. Four fates over the full circle: 'm1u m2b' 43 %, 'm1b m2u'
43 %, 'pair<1' 12 % (two bands of about 20 deg, near -40 to -18 deg and 140 to 162 deg),
'm1u m2u' 2 %. At the deck's phase 'm1u m2b'. The fate is constant from about -15 to +138 deg;
the members' closest approach falls from 3.7 M (delta 0) to 2.0 M (delta -15 deg) and below 1 M
from about -18 deg.
- N46-1 REFUTED in its +-15-deg clause (no change of fate within +-15 deg); the full-circle clause
  (at least three fates) met.
- N46-2 MET ('m1u m2b' at delta 0).
- N46-3 REFUTED in its second band: NR pair phase m/12 minus m/16 (trackers, coordinate) +0.28 deg
  at 20 M, +1.35 at 40 M, -4.9 at 60 M, -47 at 80 M, -71 at 100 M, -94 at 120 M (predicted 10-60
  deg by 100 M). The phase splits through the pair's pericentre near 75 M.
Reading [JUDGEMENT, not a cause]: by 80-100 M the two meshes differ in the pair's phase by more
than the width of the Newtonian 'pair<1' band (about 20 deg) and in the sense (m/12 lagging) that
in Newton leads toward the close-approach band; a phase error of this size is enough to change
the fate in the reference problem. A rotation of the initial phase is not the same as a phase
error accumulated during the approach, so this is no proof.

### Finder-grid run, first attempt: F-20261201-124133-a982379 (FAILED, stopped by the lead)

The 110-M cases ran (206 s and 193 s, 6 MB each: the slice overrides worked). The case A2@200:G
took 492 s and searched NOTHING: A2's file hills.00180.rst is at t = 200.0 = the deck's tlim, so
the continued run took no step. The same would hold for every 200-M case; the lead stopped the
script and then the executable by PID (SIGTERM, then SIGKILL on the executable after the
manifest was closed; nrpic-run recorded `failed (exit -15)`). The athena.log of A2_at200_F may have
grown after the checksum. Fix: `time/tlim=1.0e6` in the script's overrides (nlim still stops after
one cycle); `--prior` keeps the two 110-M cases of the failed run. G46-1 and G46-3 are judged on
the 110-M cases of that run (outputs complete, read below); G46-2 on the rerun.
Results at 110 M (A2_at110_G and A2_at110_F, status column 7 and summary column 3):
- M: area mass 1.004277919 (16, 8) -> 1.004448417 (32, 16), +1.705e-4 relative; summary mass
  1.004278127 -> 1.004448623; hrms 2.0e-10 and 7.4e-12.
- m1: 0.129553175 -> 0.129576003, +1.762e-4; hrms 7.6e-5 on (16, 8), 2.1e-9 on (32, 16).
- m2: 0.129504738 -> 0.129529212, +1.890e-4; hrms 8.7e-6 and 3.9e-9.
- G46-1 MET (all three in +1e-4..+5e-4; Track D's 1.80e-4 to 1.85e-4 reproduced for M).
- G46-3 MET on the summary mass (1.004278127108 against F42's 1.004278127; the status column's
  area mass is 2.1e-7 lower, a different column, asked of core).
- G46-4 MET so far: 193-492 s per case (bound 10 min), 6 MB written per case (bound 100 MB).
Rerun of the 200-M cases registered next (same prediction G46-2).

### Prediction PP46 before `stage/review_wave3/b46_pair_phase.py` (processors, one core)

The pair's phase m/12 minus m/16 in the passage is +0.28 deg at 20 M (N46 reader). The pair alone
exists at m/16 to 140 M, at m/12 and m/8 to about 21 M (R12, R8).
- (PP46-1) Pair alone, m/12 minus m/16 at 20 M: |dphi| below 1 deg and |dsep| below 0.01 M
  (the verifier's m/12 = m/16 within 2.1e-3 M to 21 M, F-20261125-175931-32701e4) [JUDGEMENT].
  Refuted by more.
- (PP46-2) Pair alone, m/8 minus m/16 at 20 M: |dphi| at least 3 times the m/12 value (m/8 is
  outside the asymptotic regime; its pair merges by resolution). Refuted otherwise.
- (PP46-3) The passage's m/12 - m/16 phase at 20 M (+0.28 deg) lies within 0.5 deg of the pair
  alone's (the early phase error is the binary's own, not the tide's). Refuted otherwise.

### Outcome PP46 (F-20261201-130203-a828483; fig_b46_pair_phase.png read)

Pair phase and separation minus m/16 (trackers, coordinate):
- pair alone m/12 (R12): +0.006, +0.042, +0.146, +0.339 deg at 5, 10, 15, 20 M; separation -0.0011 M
  at 20 M. PP46-1 MET.
- pair alone m/8 (R8): -0.35, -1.27, -2.19, -2.94 deg; separation -0.38 M at 20 M (opposite sign,
  8.7 times the m/12 value). PP46-2 MET.
- passage m/12 (C + C2): +0.28 deg at 20 M (0.06 deg from the pair alone), +1.35 at 40 M, -4.9 at
  60 M, -47 at 80 M, -71 at 100 M, -94 at 120 M; separation +0.08 M at 40 M, +0.76 M at 75 M (the
  pair's first pericentre, 2.3 M at m/16), +0.48 at 100 M. PP46-3 MET.
Reading [JUDGEMENT]: to 40 M the two meshes agree on the pair's phase to about 1 deg, as the pair
alone does; the difference grows through the pair's first pericentre in the tidal field (60-80 M),
not before. A two-mesh comparison of the passage on quantities before about 60 M is meaningful
(differences of order 1 deg and 0.1 M); after the pair's pericentre it is not. No order is claimed
(m/8 and m/12 differ from m/16 with opposite signs).

### Finder-grid rerun F-20261201-130045-178e763: the case A2@200:G was terminated from outside

The executable of case A2@200:G received SIGTERM about 431 s after its start (05:09 PST), finished
its cycle and exited with status 143 after 676 s without a search result ("Terminating on signal
SIGTERM ... done 249.537 s after the signal"; restart outputs 0, as the overrides intended). The
lead sent no signal. At 05:14 the machine had 87 GB free and 127 GB available of 503 GB; each case
holds about 85 GB resident. Cause not established [TO VERIFY: a memory guard of the machine that
terminates the largest process]. The script went on to A2@200:F.

### Finder grid, end of the session (G46-2 not judged)

- Rerun F-20261201-130045-178e763 FAILED (stopped): A2@200:G ended by an outside SIGTERM (above);
  A2@200:F was still reading A2's 200-M restart file after 12 min (the background checksum pass
  of C2's finish read the same file system at about 83 MB/s); the lead stopped the script (SIGTERM)
  and the executable (SIGKILL) at 05:26 PST so that no run writes after the session's last commit
  (0057 item 4). No 200-M case gave a search. G46-2 (remnant of A2, merged pair of C2) is NOT
  judged; next: the same four cases on a quiet machine, or one-cycle card jobs through the queue
  (the card build reads these files; 85 GB resident on processors).
- Figure and comparison of the 110-M cases: replot F-20261201-132708-494b444
  (fig_b46_finder_grid.png read: +1.76e-4 (m1), +1.89e-4 (m2), +1.70e-4 (M), all inside the
  predicted band of G46-1).

### Close of batch 46 (05:30 PST)

- q0113 closed (C2 to 200 M); the m/12 passage ends in a different fate (C42-1..3 refuted).
- Queued: q0129 F-B12-to140 (prediction P46), waiting.
- Processor runs this session: F-20261201-123839-a7cc457, -124822-9949682 (two-mesh reader),
  -124414-d5e5447 (Newtonian phase map), -130203-a828483 (pair phase), -124133-a982379 (finder
  grid 110 M; failed at 200 M), -130045-178e763 (finder rerun, failed), -132708-494b444 (replot).
- Card-hours used by this session's new runs: 0. C2's continuation (q0113, run before this
  session) used 8.10.
- Failed predictions: C42-1, C42-2, C42-3; N46-1 (+-15-deg clause), N46-3 (second band).
- Background at the end: `nrpic-run finish F-20261126-131751-89eaff8` (checksums of C2, 608 GB);
  see HANDOFF for what it writes.

## 2026-12-01 batch 56 (lead, about 75 minutes): q0129 partial read; PHASE_PLAN; DISK; G2 lacks

Start 21:34 PST (`date`); main merged (decisions 0058 to 0066; 0059 item 3 names this track; 0063
item 5 and 0064 items 6-7: chain limit per owner, disk lists); no pause flag; inbox: seven info
messages (rulings 0057, 0058, core's finder-grid defaults, 0059, release core-v0.11, 0063, 0064).
q0129 (F-B12-to140, run F-20261201-132855-a0e2e04) is STILL RUNNING: chain/STATUS QUEUED, 8
segments done (jobs 5998-6043), last stop at 105.18 M (cycle 40390), job 6050 pending; 70 restart
files of 3.7-4.1 GB in its rst/ (every 1.5 M, as the queue entry asked). P46 cannot be closed in
this session; the parts it can judge on outputs to 105 M are read below with a run that is NOT
closed (said so; the reading is repeated when the chain ends).

### Prediction D56 before the disk reading `stage/review_wave3/b56_disk.py` (processors, 1 core)

The two largest directories of the program are this owner's (orch: 796 and 608 GB): A2
(F-20261124-210400-902c650, m/16, 22-200 M) and C2 (F-20261126-131751-89eaff8, m/12, 20-200 M).
- (D56-1) Restart files are at least 95 per cent of each of the two (A2: 157 files of about 5 GB;
  C2: 138 files of about 4.4 GB); the rest (trackers, finder files, 2D slices, history) is below
  40 GB in each. Refuted if any other output exceeds 5 per cent of either.
- (D56-2) Keeping the first, the last and the named restart files (A2: 00078 at 110 M, 00166,
  00180 at 200 M; C2: 00144 at 200 M) would free at least 1.2 TB over A2 and C2 together.
  Refuted below 1.2 TB.
- (D56-3) All of scratch/F-hills is between 1.6 and 2.4 TB, and q0129's run (still running)
  holds about 0.27 TB already and will hold 0.35-0.40 TB at 140 M (93 files of about 3.9 GB).
  Refuted outside either band.

### Prediction P56 before the partial reading of q0129 (pair alone at m/12, 21 -> 105 M so far)

Reader: a copy of b46_pair_phase.py's pair comparison extended to R12 + B12 (this run), against
the pair alone at m/16 (R16n + B + B2), on what exists (trackers to about 105 M). The passage's
m/12 - m/16 pair phase was -4.9 deg at 60 M, -47 at 80 M, -71 at 100 M (PP46/N46 above).
- (P56-1) Pair alone, m/12 minus m/16: |dphi| below 5 deg at 60 M and below 15 deg at 100 M (the
  pair alone has no tidal pericentre; its m/12 error stays the size of the R12 trend, +0.34 deg at
  20 M growing about linearly to about 2 deg by 100 M [JUDGEMENT]). Refuted by |dphi| at 100 M of
  47 deg or more (then the phase split of the passage is the m/12 pair's own error, and m/12 is
  not admissible for the pair: 0059 item 3(c)).
- (P56-2) = P46-2's first clause: the pair's first pericentre after 21 M has a minimum separation
  of 2.9-3.3 M between 65 and 90 M. Refuted outside the band.
- (P56-3) = P46-1 to 105 M: no common surface (both member finders at area mass 0.126-0.129).

### Outcome P56 (partial: q0129 read to 105.18 M while it runs; F-20261202-053757-ad526bd;
### fig_b56_pair_alone.png read)

Pair alone, m/12 (R12 + B12) minus m/16 (R16n + B + B2), trackers (coordinate):
dphi +0.34 deg at 20 M, +1.40 at 40, -6.06 at 60, -18.0 at 70, -34.8 at 80, -48.0 at 90, -56.0 at
100, -59.5 at 105 M; dsep -0.001 M at 20, +0.12 at 40, +0.58 at 60, +1.04 at 80, +1.08 at 100,
+1.25 at 105 M. The passage (C + C2 minus A + A2) at the same times: -4.9, -19.9, -46.8, -61.2,
-71.4, -77.7 deg (60-105 M). Separation of the m/12 pair alone: first minimum 3.907 M at 53.05 M
(m/16: 3.120 M at 73.9 M), then 5.74 M at 105 M, above its start (4.95 M): the m/12 pair's orbit
does not return to its initial apocentre as m/16's does (4.85 M at 130 M).
Member finders of the m/12 pair alone (2525 searches each to 105.17 M, none failed): area masses
0.12644-0.12767, none above 0.2.
- P56-1 REFUTED: |dphi| = 56 deg at 100 M (bound 15; refutation threshold 47). The pair alone at
  m/12 departs from m/16 by 74-79 per cent of the passage's split at 80-105 M (-34.8/-46.8,
  -56.0/-71.4, -59.5/-77.7), starting at the same time (after 40 M). So most of the phase split of
  the passage is the m/12 pair's own error, not the tide's.
- P56-2 (= P46-2, first clause) REFUTED: the m/12 minimum is 3.91 M at 53 M (band 2.9-3.3 M at
  65-90 M). P46-2's second clause (separation at 130 M) waits for the chain.
- P56-3 (= P46-1 to 105 M) MET so far: no common surface; P46-1 is judged at 140 M.
Reading under decision 0059 item 3(c) [VERIFIED for the numbers, JUDGEMENT for the rule's
application]: the pair alone at m/12 departs from m/16 by most of the phase seen in the passage, so
m/12 is NOT an admissible mesh for the pair beyond about 50 M; no further member is run on it, and
the gauge leg planned on m/12 (PLAN 4.3) is withdrawn in that form. What this does not establish:
that m/16 is admissible. The sequence m/8 (the pair merges by itself), m/12 (shallow pericentre
3.91 M at 53 M, orbit growing), m/16 (3.12 M at 74 M, orbit closing) is not monotonic, so no
convergence order and no error of m/16 can be read from it.

### Prediction P56-4 before the 1PN pair-alone reference `stage/review_wave3/b56_eih_pair.py`

Processors, seconds. The pair alone from the deck's data (bin_m16 = bin_m12 <problem>: bare masses
0.125, positions, Bowen-York momenta), integrated in Newtonian gravity and with EIH (eih/eih.py
accel), two readings of the momenta (v = p/m; EIH canonical momenta inverted) and two masses
(bare 0.125; the horizon mass 0.1278 at t = 0, JOURNAL l. 213), to 140 M; separation and phase of
the relative vector against the NR pair alone at m/16 and m/12.
- (P56-4) Every EIH variant has its first separation minimum within 0.4 M and 12 M of m/16's
  (3.12 M at 73.9 M) and further from m/12's (3.91 M at 53 M) [JUDGEMENT: the m/16 orbit is a
  closed quasi-Keplerian ellipse with e about 0.23 that returns to its apocentre]. Refuted if an EIH
  variant is closer to m/12's minimum, or if the EIH variants spread by more than the m/12 - m/16
  difference (then 1PN cannot judge between the meshes and the coordinate map from Bowen-York data
  to EIH data dominates).

### Outcome P56-4 (F-20261202-054247-1cf066a; fig_b56_eih_pair.png read)

First separation minimum after 5 M, pair alone from the deck's data (coordinate):
NR m/16 3.120 M at 73.9 M; NR m/12 3.907 M at 53.1 M; Newton (bare masses, v = p/m) no minimum
(nearly circular, 4.94-5.27 M); Newton (horizon masses) 4.61 M at 58.8 M; EIH v = p/m (both
masses) no minimum: the pair unbinds (9.2-11.0 M at 140 M); EIH canonical, bare masses 4.38 M at
73.5 M; EIH canonical, horizon masses 3.79 M at 70.0 M.
- P56-4 REFUTED on both clauses: no EIH variant is within 0.4 M of m/16's minimum (the nearest,
  3.79 M, is 0.12 M from m/12's depth and 3.9 M from m/16's time), and the variants spread from
  3.79 M to unbound, far more than the m/12 - m/16 difference.
Reading [JUDGEMENT]: with the pair at 0.22c, the map from Bowen-York data to 1PN data decides the
orbit; 1PN with the deck's numbers cannot say which mesh is closer to the continuum. Only a finer
mesh can (PHASE_PLAN option (d)).

### Outcome D56 (F-20261202-053707-be52f71; fig_b56_disk.png read)

scratch/F-hills: 300 entries, 2,534,430 MiB = 2475 GiB (2.42 TiB, 2.66 TB); restart files 2.25
TiB (93 per cent); intermediate restart files of ended chains 1.90 TiB.
- D56-1 MET: restart files are 99.4 per cent of A2 (790.9 of 795.8 GiB) and 99.3 per cent of C2
  (603.4 of 607.9 GiB); other outputs about 5 GiB each.
- D56-2 MET: thinning A2 and C2 to first, last and named files frees 1355.7 GiB (1.46 TB).
- D56-3 REFUTED in its first clause: the whole is 2.66 TB (2.42 TiB), above the 1.6-2.4 TB band
  (P1 164 GiB, B2 149 GiB, A 137 GiB and B 102 GiB of restart files were not in my estimate). Its
  q0129 clause: 242.6 GiB at 105 M (predicted about 0.27 TB: met); the 140-M size is judged at
  the end (expected now about 0.29 TiB = 0.32 TB, so the 0.35-0.40 TB band will likely fail).
Written into tracks/F-hills/DISK.md; nothing deleted.

### PHASE_PLAN (0059 item 3(e)) written: stage/G2/PHASE_PLAN.md

Options with costs: (a) later start 41-50 card-hours at m/16 + m/24; (b) wider pair above 120;
(c) phase (state) as the control against Newton/EIH continued from each run's measured state at
t_ref, 0 card-hours; (d) the pair alone at m/24 to 80 M, 13-18 card-hours, the precondition of
every fate claim. Order chosen: (c) on processors, then (d) as the first card entry after a
processor smoke test of its deck; no passage before (d)'s outcome. Not entered this session (no
deck yet; the text is for the orchestrator first).

### Close of batch 56 (22:00 PST)

- Established: the pair alone at m/12 departs from m/16 by most of the passage's phase split
  (F-20261202-053757-ad526bd): m/12 not admissible for the pair past about 50 M (0059 item 3(c));
  1PN cannot decide between meshes (F-20261202-054247-1cf066a); disk listed
  (F-20261202-053707-be52f71, DISK.md); PHASE_PLAN.md and PLAN section 7 (what G2 lacks) written.
- Failed predictions: P56-1, P56-2, P56-4; D56-3 (first clause).
- Stage: G2 quick verify (no rerun, no checksums) FAIL only because q0129 is still running
  (VERIFY_RESULTS.md); G0 and G1 signed, not touched.
- Outbox: b56-m12-not-admissible-phase-plan (request), b56-disk-thinning-list (info); seven inbox
  messages acknowledged.
- Card-hours used by this session's new runs: 0 (no entry made). q0129 ran 6.68 card-hours so far
  (jobs 5998-6043, entered in batch 46).
- Running at the end: q0129 chain (job 6050 pending), output scratch/F-hills/F-20261201-132855-a0e2e04/.
  No local run writes into the worktree.

### Prediction P56-5 before PHASE_PLAN option (c), first pass `stage/review_wave3/b56_state_continue.py`

Processors, one core, minutes (started at 21:57 PST, after the session's records were pushed).
For A + A2 (m/16) and C + C2 (m/12): the three trackers' coordinate positions and velocities at
t_ref = 40, 60, 80, 100, 120 M; Newton (lead_checks rhs) and EIH (eih.accel, the tracker velocities
taken as velocities) continued to 200 M, masses bare (0.125, 0.125, 1) or horizon (0.1278, 0.1278,
1.0043); fates by b46_newton_phase's proxies ('pair<1', 'm1->M', 'm2->M', energies). NR fates under
the same proxies: A 'm1->M' (common horizon 137.5 M), C 'pair<1' (members merge 137.75 M).
Caveat said before: tracker velocities are coordinate velocities of the moving-puncture gauge (R6:
biased low at early times); the separations over the first 10 M after t_ref are compared with NR
to show how far the mapping is trusted.
- (P56-5a) At t_ref = 100 and 120 M every continuation of C gives 'pair<1' and every EIH
  continuation of A gives 'm1->M' (the fate is carried by the state 20-40 M before the event).
  Refuted by any other fate there.
- (P56-5b) At t_ref = 40 M the continuations of A and C give the same fate as each other for each
  law and mass (the states agree to 1.4 deg and 0.08 M). Refuted otherwise.
- (P56-5c) Over the first 10 M after t_ref, the continued member-member separation stays within
  0.2 M of NR's for t_ref >= 60 M [JUDGEMENT]. Refuted by more (then the coordinate state is not a
  three-body state at this precision and (c) needs another mapping).

### Outcome P56-5 (F-20261202-055400-1b90d16; first attempt F-20261202-055350-fe02508 FAILED on a
### t_eval outside the span, fixed and rerun; fig_b56_state_continue.png read)

Fates of the continuations (Newton / EIH; bare and horizon masses gave the same fate except one):
- A (m/16, NR 'm1->M'): 40 M 'm1b m2b' / 'm1u m2b'; 60 M 'm1b m2u' / 'm1b m2b'; 80 M 'pair<1' /
  'm1u m2b'; 100 M 'pair<1' / 'm1u m2u'; 120 M 'm1b m2b' / 'm1u m2u'. Never 'm1->M'.
- C (m/12, NR 'pair<1'): 40 M 'm1b m2b' / 'm1u m2b' (EIH horizon: 'm1b m2b'); 60 M 'pair<1' /
  'm1b m2u'; 80 M 'm1u m2b' / 'm1u m2b'; 100 M 'pair<1' / 'm1u m2b'; 120 M 'pair<1' / 'm1u m2b'.
- Largest departure of the continued member separation from NR within 10 M of t_ref: 0.06-0.09 M
  (EIH from 40 M), 0.23-1.42 M from 60 M on; every EIH continuation from 60 M on unbinds the pair.
- P56-5a REFUTED: no continuation of A gives 'm1->M'; EIH continuations of C give 'm1u m2b'
  (Newton from 100 and 120 M does give C's 'pair<1').
- P56-5b MET in three of four variants, REFUTED in one (EIH, horizon masses: A 'm1u m2b', C 'm1b
  m2b').
- P56-5c REFUTED: departures 0.23-1.42 M within 10 M for t_ref >= 60 M (bound 0.2 M).
Reading [JUDGEMENT]: the trackers' coordinate positions and velocities in the moving-puncture gauge
are not a three-body state at the precision a fate needs (R6: tracker speeds are gauge-biased);
EIH reading the coordinate velocities as velocities unbinds the pair. Option (c) of PHASE_PLAN in
this form cannot judge NR fates; it would need a calibrated map from NR to point-mass data (none
exists in this track). PHASE_PLAN section 4 amended (dated): (d), the m/24 pair alone, stays the
first step; (c) is not the next processor step any more.

## Batch 60 lead session (2026-12-02 01:18 PST onward; ruling 0069 item 4)

State at start: q0129 (pair alone at m/12 to 140 M, F-20261201-132855-a0e2e04) at 125.12 M after 10
segments, job 6067 pending; nothing else of this owner queued. Ruling 0069 item 4: the pair alone at
m/24 to 80 M comes first; no gauge leg is decided before it is read; if m/24 does not agree with m/16
to the stated phase bound, the track says the passage cannot be resolved within its allotment.

### Prediction P60-0 before the fit check `stage/review_wave3/b60_m24_fit.py` (processors, one core)

Deck `binary_conv/inputs/bin_m24.athinput` (bin_m12 with 11 levels, members at m/24; finder grid
17/16, find_every 24; tlim 80). Memory on a card is set by max_nmb_per_rank, not by the blocks in
use: every chain of this owner at 2400 slots peaked at 58589 MiB, at 3000 slots at 78787-78789 MiB
(segment logs of R16n, B, B2, R12, B12 and A, C), so one card (81920 MiB) holds at most about 3000
slots. The tree model (tree3, exact at t = 0 in BC-0) is evaluated along the MEASURED tracks.
- (P60-0a) The model on each closed run's own deck along its own track matches the MeshBlock count
  printed at each segment end to within 3 per cent (m/16: R16n + B + B2; m/12: R12). Refuted above.
- (P60-0b) The m/24 tree along the m/16 track stays between 2200 and 2800 MeshBlocks over 0-80 M
  [JUDGEMENT: one more level of about 250-400 blocks per member over m/12's 1546-1882], below 3000
  slots; the sweep over separations 2.5-8 M and orientations stays below 3000. Refuted if any value
  reaches 2900 (then the deck does not fit with margin and the largest mesh that does is reported).
- (P60-0c) Cost to 80 M from the measured chain rates: 13-18 card-hours (PHASE_PLAN section 2).
  Refuted outside 10-22.

### Outcome P60-0 (F-20261202-092257-718e8f9; start tree F-20261202-092437-2f2e1f5)

- `athena -m` (core-v0.5 processor build) on bin_m24: **4248 MeshBlocks at t = 0** (1024 on the
  members' level 10, 180-504 on each of levels 1-9), equal to the tree model (4248).
- Along the measured m/16 track the m/24 tree holds 3977 on average and 4318 at most over 0-80 M;
  the sweep reaches 4612. Memory is set by the slots: 2400 slots 58589 MiB, 3000 slots 78787-78789
  MiB (ten chains; fit 31.8 MiB per slot, card full at about 3110 slots).
- **The m/24 pair alone does NOT fit one card**: it needs about 4250-4600 slots against at most
  about 3000. Cost had it fitted: 29-32 card-hours to 80 M (rates of the m/16 and m/12 chains,
  2181-2324 MeshBlock-cycles/s), not 13-18: PHASE_PLAN section 2 assumed 10-20 per cent more
  blocks for the extra level; the measured start tree has 2.4 times bin_m12's.
- P60-0a REFUTED as written (model against segment-end counts within -7.5 to +7.8 per cent on the
  m/16 chains, bound 3 per cent; at t = 0 exact). P60-0b REFUTED (4248-4612, bound 2900).
  P60-0c REFUTED (29-32 card-hours, bound 10-22).

### Prediction P60-0e before `stage/review_wave3/b60_mesh_variants.py` (processors, one core)

Which meshes of the pair alone fit one card, with the model's 8 per cent margin (worst of start,
m/16 track 0-80 M and sweep, times 1.08, at most 3000)? Variants of bin_m12 changing only the root
cells, the domain, the levels and puncture_radius.
- (P60-0e1) m/20 (root 80^3, 10 levels, +-128, radius 1.8 m) needs 2600-3400 MeshBlocks at worst
  [JUDGEMENT, between bin_m16's 2024 and bin_m24's 4612]; it does not fit with the margin.
- (P60-0e2) The largest member resolution that fits with puncture_radius 1.8 m is between m/16 and
  m/20. Refuted if m/20 fits.
- (P60-0e3) m/24 with puncture_radius 1.2 m fits (finest level holds (1.2/1.8)^3 of the volume).
  Refuted if not. Such a member changes the refined regions and is not a pure resolution step.

First pass of b60_mesh_variants (F-20261202-092533-5bb61aa) read; before the second pass (the same
script with three variants of 32^3 MeshBlocks added, memory per slot taken as (40/24)^3 = 4.63
slots of 16^3, a JUDGEMENT): (P60-0e4) m/24 with 32^3 blocks and radius 1.8 m does not fit either
(the coarser blocks enlarge every refined region); refuted if it fits with the margin.

### Outcome P60-0e (F-20261202-092533-5bb61aa, second pass F-20261202-092828-b92eb14; fig read)

Worst MeshBlocks (start, m/16 track to 80 M, sweep) against 3000 slots with the 8 per cent margin
(2778): bin_m12 1938, bin_m16 2024 fit; bin_m24 4612, m/24 with root 96^3 and 10 levels 5886, m/20
(root 80^3) 4304, m/18 (root 48^3, 11 levels, +-170.7) 3828, m/21.3 (root 64^3, +-96) 4320 do not.
With a smaller finest region: m/24 with puncture_radius 1.2 m 2274 (mean 2037 to 80 M), 0.9 m 2218,
m/20 with 1.2 m 2750 (at the margin). 32^3 blocks give the same blocks in space as 16^3 blocks on
twice the root (m/24 root 96 b32 = bin_m12's tree, 1938 blocks of 4.63 slots each): no help.
- P60-0e1 REFUTED (m/20 needs 4304, above 3400). P60-0e2 MET in substance and stated sharper: with
  puncture_radius 1.8 m the largest member that fits one card is m/16 itself (m/18 already 3828).
  P60-0e3 MET (m/24 r1.2: 2274). P60-0e4 MET (m/24 b32: 8972 slot equivalents).
- So, said first: **the approved entry (the pair alone at m/24 to 80 M, ruling 0069 item 4(a))
  does not fit one card**, by 1.5 times its memory; the largest mesh of the same family (16^3
  blocks, finest region 1.8 m about each member) that fits is m/16, the mesh whose error is the
  question. A finer member fits only with a smaller finest region (1.2 m: m/24, 15-16 card-hours to
  80 M at the measured rates), which is not the same family and so not a clean third mesh.
- The initial data of every member are the same closed form (Bowen-York with the approximate
  correction of Lousto and Zlochower, rescaled by the background; no elliptic solve:
  `athenak/src/pgen/nrpic/nrpic_bowen_york.hpp` lines 20-47 at core-v0.5) [VERIFIED from source]:
  the meshes differ in the data only by point sampling.
- Nothing entered this session: no approved entry fits, and the substitute changes the refined
  regions; the options go to the orchestrator first (outbox b60-m24-does-not-fit), as PHASE_PLAN
  section 4 says for anything that does not fit.

### Prediction P60-1, fixed now: the phase bound that makes m/16 admissible (for whichever finer member runs)

Bound (pair alone, trackers, coordinate quantities as in b56_pair_alone): m/16 is admissible to 80 M
if a finer member (m_fine) and m/16 differ by at most **5 deg in pair phase at every sample to
80 M**, at most 0.15 M in separation, and at most 2 M in the time and 0.15 M in the depth of the
first separation minimum. Why 5 deg: the Newtonian map of the passage changes fate 15 deg from the
deck's phase on the near side (F-20261201-124414-d5e5447); the passage carries 1.25-1.35 times the
pair-alone split (F-20261202-053757-ad526bd); a difference measured between m/16 and a member 1.5
times finer understates m/16's own error by up to 1.8 (second order: 1/(1-(2/3)^2)); 5 x 1.8 x 1.35
= 12 deg < 15 deg. 2 M is 5 deg of an orbit of 120-140 M; 0.15 M is 5 per cent of m/16's 3.12-M
pericentre [JUDGEMENT].
Expectation [JUDGEMENT]: m/16 fails the bound. If m/12, m/16 and m_fine were in the asymptotic
regime at order 2 to 4, m_fine - m/16 would be 0.37-0.72 of m/16 - m/12, i.e. 13-25 deg at 80 M
(from -34.8 deg); only if m/12 lies outside that regime (the non-monotonic m/8, m/12, m/16 suggest
it may) can the difference be below 5 deg. Refuted by |m_fine - m/16| <= 5 deg at 80 M with the
other three clauses held. With m_fine = m/24 at puncture_radius 1.2 m (the only finer member that
fits), a failure does not separate resolution from region size; a pass is read as admissibility
only together with m/16 at 1.2 m against bin_m16 within the same bound.

### Prediction P60-2 before `stage/review_wave3/b60_pair_start.py` (processors, one core; task (3))

Question: is the m/12 - m/16 difference of the pair there from the start or does it grow? Data:
trackers and member finders of the pair alone (R8 m/8 0-21 M; R12 m/12 0-21 M, joined with B12,
q0129, still running: read to its last row and labelled so; R16n + B + B2 m/16 0-140 M) and, as a
closed witness to 60 M, the pair inside the passages (C + C2 m/12, A + A2 m/16). Osculating
Newtonian elements from separation s, ds/dt and dphi/dt (local fits over 4 M), total mass 0.25:
E = (ds/dt^2 + s^2 dphi/dt^2)/2 - M/s, e = sqrt(1 + 2 E L^2 / M^2), a = -M/(2E). The punctures
start at rest in the coordinates (zero shift at t = 0) and the gauge settles over 10-20 M, so
elements before about 15 M are gauge, not orbit; only differences between meshes are read.
- (P60-2a) The horizon masses at t = 0 of m/8, m/12, m/16 agree to 3e-4 (same closed-form data;
  the finder grid of puncture_setup in all three). Refuted above.
- (P60-2b) Between 15 and 30 M the osculating a and e of m/12 and m/16 (pair alone) agree to 2 per
  cent, and their difference at 50 M is at least three times that at 20 M (the split grows from
  truncation on the approach to the first pericentre). Refuted if the difference at 15-30 M is
  already at least half of that at 50 M (then it is set at the start: data sampling, junk, gauge).
- (P60-2c) The same holds for the pair inside the passages (C against A) to 50 M.

First pass of b60_pair_start (F-20261202-093342-f81a9ba) wrote no horizon masses (the reader's time
column is "t", not "time"); fixed, rerun for P60-2a; the element numbers of the first pass stand.

### Outcome P60-2 (F-20261202-093342-f81a9ba elements; F-20261202-093453-5ee7ea6 with horizon masses; fig_b60_pair_start.png read)

m/12 minus m/16, pair alone (B12 read while running, to 123 M); osculating elements with M = 0.25:
| t [M] | ds [M] | dphi [deg] | de | da [M] |
|---:|---:|---:|---:|---:|
| 0 | -0.0003 | -0.002 | +0.0007 | -0.001 |
| 10 | -0.0004 | +0.04 | -0.0077 | +0.020 |
| 20 | -0.0011 | +0.34 | -0.0273 | +0.078 |
| 30 | +0.024 | +0.97 | -0.052 | +0.159 |
| 40 | +0.118 | +1.39 | -0.080 | +0.277 |
| 50 | +0.307 | -0.18 | -0.104 | +0.466 |
| 60 | +0.580 | -6.06 | -0.067 | +0.705 |
m/16 itself: e 0.435 at 5 M, 0.339 at 20 M, 0.138 at 50 M; a 3.45, 3.62, 3.36 M. The passage pair
(C - A) shows the same pattern at about 60-70 per cent (de -0.020 at 20 M, -0.060 at 50 M).
Horizon masses at t = 0: m/12 0.1274177 and 0.1276579, m/16 0.1274231 and 0.1276614 (differences
5e-6 and 3e-6); m/8 0.1257457 (1.7e-3 lower; member 1 not found at t = 0).
- P60-2a MET for m/12 and m/16 (5e-6 against 3e-4), REFUTED for m/8 (1.7e-3).
- P60-2b: first clause REFUTED (at 20-30 M e differs by 8-18 per cent, a by 2.2-4.4 per cent;
  bound 2 per cent); second clause MET (de at 50 M is 3.8 times, da 6.0 times the value at 20 M);
  the refutation clause holds only at its edge (de at 30 M is 0.50 of de at 50 M; da 0.34).
- P60-2c: the same within 60-70 per cent in the passage.
- m/8 departs from m/16 at once and with the other sign (de +0.10 at 5 M, +0.18 at 15 M).
Reading [JUDGEMENT; the cause is not named, no run could have refuted one]: the m/12 - m/16
difference is not in the initial data (closed-form data, horizon masses equal to 5e-6, separations
to 3e-4 M to 20 M, elements to 1e-3 at t = 0); it starts within the first 5-10 M and grows steadily
as a secular drift of the pair's osculating energy (da roughly as t^2: m/12's a grows, m/16's
falls), before any phase difference is visible (1 deg at 30 M). So a finer member run only to about
30 M would already measure the drift (da and de are 0.16 M and 0.05 at 30 M between m/12 and m/16,
far above the agreement at t = 0): a cheaper first test than 80 M. The Newtonian osculating
elements are not conserved even at m/16 (a falls 12 per cent by 60 M; gravitational-wave loss
would be well below 1 per cent [BACKGROUND, Peters]): only differences between meshes are read.

### Prediction P60-3 before the start trees of the two proposed decks (`athena -m`, processors)

Decks `binary_conv/inputs/bin_m24r12.athinput` (max_nmb_per_rank 3000) and `bin_m16r12.athinput`
(2400): puncture_radius 1.2 m, tlim 30, nothing else changed. Prediction: `athena -m` gives 1966
MeshBlocks for bin_m24r12 (the tree model's start value, F-20261202-092828-b92eb14) and between
1200 and 1744 for bin_m16r12 (fewer than bin_m16's 1744). Refuted by any other m/24 count or an
m/16 count outside that range.

### Outcome P60-3 (F-20261202-093606-f5a1485)

`athena -m`: bin_m24r12 1966 MeshBlocks (208 on level 10), bin_m16r12 1674 (160 on level 10).
P60-3 MET (1966 = the model; 1674 inside 1200-1744). Both fit one card. Cost to 30 M at the
measured rates [JUDGEMENT on the mean tree]: bin_m24r12 5.6-6.0 card-hours (768 cycles per M, about
2040 blocks), bin_m16r12 about 3 card-hours (512 cycles per M, about 1650 blocks); together about 9.

### Close of batch 60 (01:42 PST)

- Established: the approved m/24 pair alone does not fit one card (4248 MeshBlocks at t = 0,
  F-20261202-092437-2f2e1f5; 4300-4600 along the track, F-20261202-092257-718e8f9); no member finer
  than m/16 of the deck's family fits (F-20261202-092828-b92eb14); a 1.2-m finest region makes m/24
  fit (1966; F-20261202-093606-f5a1485). The m/12 - m/16 split is not in the initial data and grows
  from 5-10 M as a drift of the pair's osculating energy (F-20261202-093342-f81a9ba,
  F-20261202-093453-5ee7ea6). Phase bound P60-1 fixed before any finer member runs.
- Failed predictions: P60-0a (model within 3 per cent; it is within 8), P60-0b, P60-0c (the batch-56
  cost of 13-18 card-hours; 29-32), P60-0e1, P60-2a for m/8, P60-2b first clause.
- Nothing entered on the cards (the approved entry does not fit; the substitute is the
  orchestrator's to choose: outbox b60-m24-does-not-fit). q0129 at 125.12 M, job 6067 pending.
- Records: PHASE_PLAN section 6, PLAN section 8, CHECKLIST C2, REVIEW-wave3 batch 60, RISKS (R32
  revised, R34 new), STATUS, HANDOFF; `binary_conv/scripts/continue_chain.sh` now passes KEEP_RST
  and KEEP_RST_LIST of the chain's config.sh on (decision 0070 item 3; snippet tested with and
  without retention in config.sh and an inherited KEEP_RST ignored). G2 quick verify: FAIL only for
  q0129 still running. DISK.md unchanged (q0129 grows; re-measure when it ends).
- Three inbox messages acknowledged (0069, core-v0.12, 0070).
- Card-hours used by this session: 0. Processors: one core, eight registered runs of 1-2 minutes.
  No local run writes into the worktree.

## Batch 61 (2026-12-02 02:25-, short lead session): enter what decision 0072 item 5 approves

Start: `git merge main` (decision 0072 new), no pause flag. Decision 0072 item 5 answers outbox
b60-m24-does-not-fit with option (a), first part: the two members with the 1.2-m finest region to
30 M, bin_m16r12 and bin_m24r12 (about 9 card-hours together), priority 2 with retention, judged
against the bound fixed in batch 60; the member to 80 M only if the 30-M drift converges between
the two; if not, the passage ends as an item of this track's gates. Accepted there: the passage at
D = 1.23 is not resolved on the family it was run on, and the passage item of G2 is not met on it.
Queue at start (02:31): q0129 (pair alone m/12 to 140 M) at 125.12 M, job 6067 pending
(Resources), two segments left; it is this owner's one chain.

Order. Neither member fits one job of an hour (bin_m24r12 5.6-6.0 card-hours, bin_m16r12 about 3:
P60-3), so both are chains, and with q0129 in Slurm only one may enter now (two chains of one owner
in Slurm and the queue together). bin_m24r12 goes first: (1) it is the longer, so starting it first
brings the pair's end nearest (bin_m16r12 enters when q0129 ends and, three card-hours long, ends
about when bin_m24r12 does); (2) it is the member never run on a card (1966-2274 MeshBlocks against
3000 slots, 78787 MiB): a failure of fit shows on its first segment and not after the m/16 member;
(3) bin_m16r12 alone answers only the region question, not the decision's.

### Prediction P61-0 before the processor start test of both decks (core-v0.5 threaded build, 6 threads, one cycle)

The card build of the comparison is core-v0.5 (bc-ak05-gpu; R16n, B, B2, R12, B12 ran on it), and
its finder has never run these decks' grid (17, 16): batch 60 tested the trees only (`athena -m`).
One cycle of each deck on `scratch/core/exe/core_nrpic_v05/athena_cpu_omp` (output4 turned into a
history output so that no 5-GB restart file is written; nlim 1): the run ends with status 0, the
MeshBlocks equal P60-3's (1966 and 1674), both member finders write a row at t = 0 with area mass
0.1274-0.1277 (bin_m16's t = 0 masses at (16, 8): 0.1274231 and 0.1276614, F-20261202-093453-
5ee7ea6; the grid moves them by at most 3e-4, finder_stop.md section 2: 1.8e-4 at (16, 8) against
(32, 16)). Refuted by a stop, another block count, a missing finder row or a mass outside the band.

### Predictions P61-1 to P61-4 before the two card members run (bound restated; drift; region; cost)

Reader for all: `stage/review_wave3/b60_pair_start.py` and `b56_pair_alone.py` (trackers; osculating
Newtonian elements from s, ds/dt and dphi/dt by local fits over 4 M, total mass 0.25; coordinate
quantities, read only as differences between members), extended to the two new runs.

- (P61-1) The bound of P60-1, restated for the 1.2-m pair and not changed: m/16 (1.2 m) is
  admissible against m/24 (1.2 m) to 30 M if they differ by at most 5 deg in pair phase and 0.15 M
  in separation at every sample to 30 M. The two clauses on the first separation minimum (2 M in
  time, 0.15 M in depth) cannot be judged at 30 M: the first minimum of the pair alone is at 73.9 M
  at m/16 and 53.1 M at m/12 (F-20261202-053757-ad526bd); they wait for an 80-M member. Expectation
  [JUDGEMENT]: both clauses met at 30 M (|dphi| below 2 deg, |ds| below 0.08 M at every sample), as
  m/12 and m/16 meet them there (0.97 deg, 0.024 M at 30 M; F-20261202-093453-5ee7ea6); so a pass
  at 30 M is necessary and decides nothing alone. Refuted by either clause failing before 30 M.
- (P61-2) The drift at 30 M (the decision's test, the criterion of outbox b60-m24-does-not-fit
  option (a) and PHASE_PLAN section 6 item 6, not changed): the 80-M member is entered only if
  |a(m/24, 1.2 m) - a(m/16, 1.2 m)| at 30 M is below 0.14 of |a(m/12) - a(m/16)| at 30 M of the
  deck's family, i.e. below 0.022 M (0.14 x 0.159 M, F-20261202-093453-5ee7ea6; 0.14 = 5 deg / 34.8
  deg, the m/12 - m/16 phase split at 80 M, F-20261202-053757-ad526bd), and P61-1's clauses hold to
  30 M, and P61-3's region reading allows carrying the result to the deck's family. de is reported
  beside it (the 1.8-m split is -0.052 at 30 M), not as a criterion. Expectation [JUDGEMENT, as
  P60-1]: the test FAILS: da between 0.04 and 0.16 M (0.37-0.72 of 0.159 if the step m/16 -> m/24
  converges at order 2 to 4 as the step m/12 -> m/16 would; up to 1.0 at order 1). Refuted if da is
  below 0.022 M (then the 80-M member, about 10 card-hours, goes to the orchestrator for entry) or
  above 0.16 M (the finer step moves a more than the coarser one: no convergence on this family).
- (P61-3) The region at fixed cells (separates the region from the mesh): m/16 with 1.2 m against
  bin_m16 (R16n + B, 1.8 m; same build, same initial data by the same closed form) over 0-30 M.
  At t = 0 the data at the members are the same point samples on the same finest level (the
  horizons, mean radius 0.062, lie inside both regions): the member horizon masses differ only by
  the finder grid, by at most 3e-4 (17/16 against 16/8), and by at most 1e-5 when the offline (16,
  8) repeat is made on the t = 0 restart file (kept, see below). Over 0-30 M [JUDGEMENT]: |da| at
  30 M between 0.03 and 0.16 M (0.2-1.0 of the mesh split m/12 - m/16: the shell 1.2-1.8 m about
  each member moves from m/16 to m/8 cells), |dphi| below 2 deg and |ds| below 0.08 M at every
  sample; the sign is not predicted (m/8 departs from m/16 with the other sign than m/12 does).
  Refuted below 0.03 M (the region does not matter: the 1.2-m pair then stands for the deck's
  family) or above 0.16 M (the region matters more than a mesh step). Reading fixed now: if |da| is
  at most 0.08 M (half the mesh split) the 1.2-m family stands in for the deck's at m/24; above that,
  m/24(1.2) - m/16(1.2) says nothing about bin_m16's error and a pass of P61-2 is not carried to the
  passage's family (P60-1's last sentence).
- (P61-4) Cost and disk. bin_m24r12: 5.6-6.0 card-hours of AthenaK to 30 M (P60-3), 7 or 8
  segments of 50 min, chain cap 8 card-hours (8 segments); tree 1966-2300 MeshBlocks, never above
  3000. bin_m16r12: 2.6-3.3 card-hours, 4 segments, cap 4. Restart files: 2.43 MB per MeshBlock (R16n
  hills.00000.rst, 4243245190 B at 1744 blocks), so 4.8-5.6 GB (m/24) and 4.1-4.5 GB (m/16) each;
  with `--keep-rst 3 --keep-rst-list 0` each chain ends with at most four restart files and below
  0.03 TB in all (without retention about 15 files, 0.08 TB for m/24). Refuted by a chain above its
  cap before 30 M, a tree above 3000, or a run directory above 0.05 TB.
- Restart files a later reading needs, named now: hills.00000.rst of each member (t = 0; the only
  number known in advance, every wall-clock stop writes one more file): the offline finder repeat at
  puncture_setup's grid (16, 8) for the like-for-like t = 0 masses of P61-3, and at a finer grid for
  decision 0059 item 1; and the newest file (t = 30 M), kept by the newest-three rule: the start of
  the 80-M continuation if P61-2 passes and the finer-grid finder repeat at 30 M. No other file is
  read: the drift, phase and masses come from the trackers and the finder rows.

### P61-0, first attempt (F-20261202-103731-fcc914d): the TEST failed, not the decks

AthenaK refused the override `output4/file_type=hst` at once: "More than one history, event log, or
restart output block found in input file" (outputs.cpp line 309, core-v0.5), exit 1 for both decks,
after the tree (1966 and 1674 MeshBlocks, as P60-3) and the initial data; no cycle, no finder row.
A defect of my test design (one history block per deck is allowed). P61-0 is not judged on it.
Rerun with output4 turned into a binary slice of the lapse (`output4/file_type=bin
output4/variable=z4c_alpha output4/slice_x3=0.001 output4/dt=10`), the prediction unchanged.

### P61-0, second attempt (F-20261202-104008-aba9df7): the TEST failed again, not the decks

A fresh start refuses a parameter the deck does not hold ("Parameter 'variable' in block 'output4'
on command line not found", parameter_input.cpp line 400): output4 cannot be turned into a slice
from the command line. Third attempt: the run writes a copy of each deck into its own directory with
the last block (output4, the restart output) replaced by a lapse slice (`file_type = bin, variable =
z4c_alpha, slice_x3 = 0.001, dt = 10`), everything else byte for byte; prediction unchanged.

### Outcome P61-0 (third attempt F-20261202-104037-ef6bdb5; reading F-20261202-104927-54ca2d3, fig_b61_start_test.png read)

Both decks start and step on the core-v0.5 build with the finder grid 17/16: exit 0, 1966 and 1674
MeshBlocks (= P60-3), 74 s and about 60 s to the first cycle on 6 threads (cpu 187 s and 168 s).
Member area masses at t = 0: bin_m24r12 0.1274282 and 0.1276654, bin_m16r12 0.1274273 and 0.1276655,
against bin_m16 at (16, 8) 0.1274231 and 0.1276614: +4.1e-6 to +5.1e-6. **P61-0 MET.** Noted
[VERIFIED, these runs]: for these small round horizons (mean radius 0.062) the grid 17/16 moves the
t = 0 mass by about 4e-6 against (16, 8), not the 1.8e-4 of finder_stop.md section 2 (a horizon of
radius about 2.2 M); the 3e-4 allowance of P61-3 for the grid is generous by two orders. The m/24 -
m/16 difference at t = 0 on the 1.2-m family is 1e-6 and below (same closed-form data).

### Entered (02:45 PST)

- q0162 `F-m24r12-to30`: bin_m24r12, 0 -> 30 M, chain, priority 2, cap 8 card-hours (8 segments of
  50 min; P61-4: 5.6-6.0 card-hours, 7-8 segments), `--keep-rst 3 --keep-rst-list hills.00000.rst`,
  build bc-ak05-gpu via `binary_conv/scripts/athena_keep_trackers_bc.sh`, `--gate G2`. Disk: at most
  four restart files of 4.8-5.6 GB plus outputs below 1 GB, below 0.03 TB (P61-4). Waiting at entry.
- NOT yet entered: bin_m16r12 (2.6-3.3 card-hours, cap 4, the same options with its own label). It
  goes in when q0129 has ended (chain limit: q0129 and q0162 are this owner's two chains). G2
  budget at entry: 13.61 card-hours left with 11.8 reserved for q0129 (nrpic-run budget); after
  q0162's cap of 8, 5.6 left, enough for bin_m16r12's cap of 4 once q0129 closes at or below its 12.

### Close of batch 61 (02:55 PST)

- Established: both 1.2-m decks start and step on the comparison's build with the finder grid 17/16
  (P61-0 MET; F-20261202-104037-ef6bdb5, read F-20261202-104927-54ca2d3, figure read); the grid
  moves these horizons' t = 0 masses by about 4e-6. bin_m24r12 entered: q0162 `F-m24r12-to30`,
  priority 2, cap 8 card-hours, keep-rst 3 + hills.00000.rst, disk below 0.03 TB, waiting.
- Not entered: bin_m16r12 (cap 4 card-hours, disk below 0.02 TB), held by the chain limit until q0129
  ends; the command is in HANDOFF. Why this order: above, "Order".
- Failed: two start-test attempts by my own test design (F-20261202-103731-fcc914d,
  F-20261202-104008-aba9df7: AthenaK refuses a second history block and an unknown command-line
  parameter on a fresh start). No prediction failed this session; P61-1..P61-4 wait for the runs.
- Records: PHASE_PLAN section 7 and CHECKLIST C2/C7 with decision 0072 item 5 (the passage item is not
  met on the 1.8-m family); DISK.md batch 61 (F-20261202-104553-6ac4f68: 2538 GiB, 1950 thinnable);
  RISKS R32; STATUS; HANDOFF; decks marked approved; inbox: decision 0072 acknowledged.
- Card-hours used by this session: 0 (8 reserved by q0162). Processors: 6 cores for about 6 minutes,
  1 core for two readings. No local run writes into the worktree.

## Batch 64 (2026-12-02 14:11 UTC-, short lead session): q0129 ended; bin_m16r12 entered; G2 lacks

Start: `git merge main` (decisions 0073, 0074 new; neither names this track), no pause flag. Queue at
start: q0129 `done` (chain STATUS DONE at tlim 140, 12 segments, 05:24 PST), q0162 waiting.

### Entered first (14:12 UTC)

- q0166 `F-m16r12-to30`: bin_m16r12, 0 -> 30 M, chain, priority 2 (decision 0072 item 5: "at
  priority 2 with retention"), cap 4 card-hours, `--keep-rst 3 --keep-rst-list hills.00000.rst`,
  the command of HANDOFF unchanged; dry run first (G2 budget 60 allotted, 34.59 used, 11.8 reserved
  before q0129 closes: 13.6 left). Predictions P61-1..P61-4 (batch 61) stand. This owner's two
  chains are now q0162 and q0166, both waiting.

### Prediction P64 before the closing reading of q0129 (pair alone at m/12, R12 + B12, 0-140 M)

Reader: `stage/review_wave3/b64_pair_close.py` (new; joins R12 + B12, R16n + B + B2 through
b11_cards as b56/b60 do; phase and separation differences; osculating elements as b60 (quadratic fits
over +-2 M, M = 0.25); an orbit eccentricity from consecutive separation extremes, e_x = (s_max -
s_min)/(s_max + s_min), which needs no velocity; member finders; cost from the chain logs; run size).
Read only as differences between meshes before 15 M is gauge. Bounds applied as decision 0072 item 5
fixed them (P61-1: 5 deg in pair phase and 0.15 M in separation at every sample; P61-2: da at 30 M,
here the reference value 0.159 M of the mesh step m/12 -> m/16 itself).
- (P46-1, written batch 46) No common surface to 140 M: both member finders stay at area mass
  0.126-0.129. Expectation: MET (no surface above 0.2 to 105 M).
- (P46-2, second clause) Separation at 130 M 4.5-5.0 M. Expectation [JUDGEMENT]: REFUTED, above 5.0
  M (the m/12 orbit grew to 5.74 M at 105 M; with a about 4.2 M its period is about 100 M, so 130 M is
  past apocentre but not yet back at 5 M).
- (P46-3) 8-11 card-hours, at most 12 counted segments. Expectation: 12 segments (chain log); card
  hours 10-11 (12 segments of at most 50 min, the last 21 min).
- (P64-1) The P61-1 bound applied to m/12 against m/16 over 0-140 M first fails in separation
  between 40 and 45 M (|ds| 0.118 M at 40 M, 0.307 at 50 M; F-20261202-093453-5ee7ea6) and in phase
  between 50 and 60 M; |dphi| at 140 M between 50 and 120 deg (-59.5 at 105 M). Refuted if |dphi|
  falls back below 30 deg after 105 M (the split would then be a transient, not a drift).
- (P64-2) Eccentricity over the common time: e_x of m/16 from its first minimum and the neighbouring
  maxima 0.20-0.26 (3.12 M against about 4.9 M); e_x of m/12 0.17-0.30; |e_x(m/12) - e_x(m/16)| below
  0.10 while their semi-major axes (mean of s_max and s_min) differ by more than 0.4 M: the meshes
  disagree mainly in the orbit's size and period (energy), less in its shape [JUDGEMENT, from P60-2:
  da grew as t^2, de stayed below 0.11]. Refuted if |de_x| is 0.10 or more.
- (D56-3, 140-M clause) The run directory 0.35-0.40 TB at 140 M. Expectation: REFUTED, about 0.32 TB
  (242.6 GiB at 105 M plus about 23 files of 3.9 GB).

### Outcome P64 (q0129 closed: F-20261201-132855-a0e2e04; reading F-20261202-141448-22e24f6, fig_b64_pair_close.png read)

First pass F-20261202-141355-94d7541 found one interior separation extremum per mesh (each orbit has
only one pericentre in 15-136 M); the second pass takes the largest separation before the first and
after the last minimum as the end maxima (flagged as lower bounds when they sit at the window's
end). Every other number of the first pass is repeated unchanged by the second.

Pair alone, m/12 (R12 + B12) minus m/16 (R16n + B + B2), coordinate, 0-140 M:
| t [M] | dphi [deg] | ds [M] | de (osc.) | da [M] (osc.) |
|---:|---:|---:|---:|---:|
| 30 | +0.97 | +0.024 | -0.052 | +0.159 |
| 60 | -6.06 | +0.580 | -0.067 | +0.705 |
| 80 | -34.8 | +1.035 | +0.011 | +1.163 |
| 100 | -56.0 | +1.076 | +0.085 | +1.860 |
| 120 | -72.0 | +2.124 | +0.187 | +2.796 |
| 130 | -83.0 | +2.803 | +0.189 | +3.032 |
| 140 | -95.6 | +3.42 | (fits end at 138) | |
Separation: m/16 4.95 M at 0, minimum 3.120 M at 73.9 M, 4.855 M at 130 M, 4.873 M at 140 M (back
at its start: one radial period of about 140 M in coordinate time); m/12 minimum 3.907 M at 53.1 M,
then 5.74, 6.93, 7.66, 8.29 M at 105, 120, 130, 140 M, still rising at the end.
Orbit from separation extrema: m/16 e_x = 0.219 on both halves (s_max 4.865 and 4.873, s_min 3.120;
a_x 3.99 M both), a closed orbit; m/12 e_x = 0.109 before its minimum (s_max 4.864, a_x 4.39 M) and
at least 0.359 after it (s_max at least 8.29, a_x at least 6.10 M). Osculating e means: m/16 0.268,
0.140, 0.228 over 15-50, 50-100, 100-138 M; m/12 0.209, 0.126, 0.396.
Member finders: m/12 3360 searches each, none failed, area masses 0.12604-0.12767, none above 0.2;
m/16 4480 each, 0.12681-0.12768.
Cost of B12 from the chain events: 12 segments, 9.53 card-hours. Run directory 372.9 GB (0.373 TB,
0.339 TiB), 91 restart files.

- P46-1 MET: no common surface to 140 M; both m/12 member finders stay at 0.1260-0.1277.
- P46-2 second clause REFUTED: the m/12 separation at 130 M is 7.66 M (band 4.5-5.0; m/16 4.86).
  (Its first clause was refuted in batch 56: minimum 3.91 M at 53 M.)
- P46-3 MET: 12 counted segments, 9.53 card-hours (band 8-11).
- P64-1 MET: the P61-1 bound applied to m/12 - m/16 fails first in separation at 42.1 M (predicted
  40-45) and in phase at 58.7 M (predicted 50-60); |dphi| at 140 M is 95.6 deg (band 50-120) and
  never returns below 59 deg after 105 M: a drift, not a transient.
- P64-2 REFUTED: e_x of m/16 0.219 is inside 0.20-0.26, but e_x of m/12 is 0.109 before its
  pericentre and at least 0.359 after it (band 0.17-0.30), |de_x| 0.11 and at least 0.14 against the
  bound 0.10. The meshes do not only disagree in the orbit's size and period: the m/12 pair does not
  return to its apocentre at all but widens after a shallow pericentre (a_x from 4.39 to at least
  6.10 M; osculating a 3.1 M above m/16's at 135 M) while m/16 closes its orbit with the same
  eccentricity on both halves.
- D56-3, 140-M clause, MET (0.373 TB in 0.35-0.40); my batch-64 expectation of about 0.32 TB failed
  (the files after 105 M were 4.0-4.2 GB, not 3.9, and there are 91 of them).
Reading [VERIFIED for the numbers; JUDGEMENT for the reading]: over the common 140 M the m/12 pair
alone gains orbital energy steadily after about 20 M (da about 0.08 M at 20 M, 0.16 at 30, 1.2 at 80,
3.0 at 130) and the phase drifts by about 1 deg per M after 60 M. The m/16 pair keeps a closed orbit
of e_x 0.22 whose two halves agree to 0.008 M in s_max. Nothing here measures m/16's own error: a
closed orbit at m/16 is necessary, not sufficient. The 1.2-m members (q0162, q0166) remain the one
test; their 30-M drift is compared against 0.159 M (P61-2 threshold 0.022 M), and m/12's history says
the da of a mesh step is set in the first 30 M and grows roughly as t^2 after.

### Close of batch 64 (14:20 UTC; the checksum pass of q0129 finished before the last commit)

- Established: the pair alone at m/12 to 140 M (q0129, closed) departs from m/16 by 95.6 deg and
  3.4 M and does not close its orbit, while m/16 does (F-20261202-141448-22e24f6, figure read); m/12
  is not a second mesh for the pair over any stretch past about 40 M. Both 1.2-m members of decision
  0072 item 5 are entered (q0162, q0166).
- Failed predictions: P46-2 (second clause), P64-2; my expectation that D56-3's 140-M clause would
  fail (it was met). Failed run: none (the first reader pass F-20261202-141355-94d7541 completed but
  wrote no half-orbit: my defect, fixed and rerun).
- G2 lacks, item by item with card-hours: `stage/G2/PLAN.md` section 9; the 80-M member that a pass
  of P61-2 would call for does not fit the about 4 free card-hours (outbox
  b64-allotment-if-p61-2-passes to orch).
- Records: CHECKLIST C2/C7/C19/C20, REVIEW-wave3 batch 64, DISK.md batch 64, RISKS (R32, R33, R35
  new), STATUS, HANDOFF, binary_conv/README; three inbox messages acknowledged (0073, fetch tool,
  0074; none names this track).
- Card-hours used by this session: 0 (12 held by the caps of q0162 and q0166). Processors: 1 core
  for two readings of about one minute and the checksum pass of q0129 (373 GB, ionice idle).
- q0129 closed at 15:00 UTC (`nrpic-run finish`: 222 output files hashed, 372.90 GB; card-hours
  9.5369 by sacct ElapsedRaw over 12 jobs, the chain-event count 9.53 agrees). G2 budget after the
  close: 44.13 used, 15.87 left before q0162 (cap 8) and q0166 (cap 4) dispatch: 3.87 free after
  both caps. The reading above was made on the ended chain's final outputs before the checksum pass
  completed (the run had ended at 05:24 PST; no file changed after).

## Batch 75 (2026-12-04 11:45 UTC-, lead session; the day of the Delta handoff, decision 0087)

Start: `git merge main` (decisions 0075 to 0087 new; 0087: production moves to NCSA Delta, whose A100
cards hold 40 GB), no pause flag. Both 1.2-m members of decision 0072 item 5 ended: q0162
`F-m24r12-to30` (F-20261202-152136-83588e1, chain STATUS DONE at tlim 30, 17:33 PST 2026-12-03) and
q0166 `F-m16r12-to30` (F-20261202-225041-da61d34, DONE at tlim 30, 14:23 PST). Both closed with
`nrpic-run finish` (ionice idle) before the reading below is relied on.

### Reader, fixed before it runs: `stage/review_wave3/b75_pair12.py`

Joins as b64_pair_close (b11_cards trackers and finders; b60_pair_start osculating elements, quadratic
fits over +-2 M, M = 0.25). Members: M24r (bin_m24r12), M16r (bin_m16r12), B (bin_m16 = R16n + B +
B2, 1.8 m), R12x (bin_m12 = R12 + B12, 1.8 m). Judged as written in batch 61 (no clause changed):
P61-1 on M24r - M16r (5 deg, 0.15 M at every tracker sample to 30 M); P61-2 on |da(M24r - M16r)| at
30 M against 0.022 M (expected FAIL with da in 0.04-0.16 M; refuted below 0.022 or above 0.16); P61-3
on M16r - B over 0-30 M (t = 0 member masses within 3e-4; |da| at 30 M in 0.03-0.16 M; |dphi| < 2 deg
and |ds| < 0.08 M at every sample; |da| <= 0.08 M lets the 1.2-m family stand in); P61-4 from the
chain events, the segment logs and the run directories. Before 15 M the elements are gauge.

### Prediction P75-M (memory on the card, for decision 0087) before the same reader

Memory is set by max_nmb_per_rank, not by the blocks in use (batch 60, ten chains): M24r (3000 slots)
peaks at 78787-78789 MiB, M16r (2400 slots) at 58589 MiB, to 0.1 per cent, from the gpumem csv and
the `gpu_mem_peak_MiB` lines of the segment logs. Over every card chain of this owner with segment
logs, runs with equal slots agree to 1 per cent. Then a Delta A100 at 38 GB (36240 MiB) holds about
1400-1500 slots [JUDGEMENT, 24.4-26.3 MiB per slot], below the trees of every pair and passage deck
of this track (1674 blocks and more): none of them fits one Delta A100 as decked. Refuted if a peak
differs from its slot class by more than 1 per cent, or if blocks in use, not slots, set the peak.

### Outcome P61 and P75-M (both chains closed: F-20261202-152136-83588e1 5.9117 card-hours over 9 jobs, F-20261202-225041-da61d34 2.9761 over 5, sacct; reading F-20261204-114833-4a5537b; fig_b75_pair12.png and fig_b75_memory.png read)

Pair alone, differences over 0-30 M (trackers to 30 M; osculating elements to the last common fit
time, 27.75 M, since a +-2 M fit cannot reach the end of a 30-M record: a defect of my P61-2 wording,
which said "at 30 M"):
| | max abs dphi [deg] | max abs ds [M] | ds at 30 M | da at 27.75 M | de at 27.75 M |
|---|---:|---:|---:|---:|---:|
| m/24 - m/16, both 1.2 m (M24r - M16r) | 0.064 (at 30) | 0.0023 (at 30) | -0.0023 | -0.0097 | +0.0031 |
| m/16: 1.2 m - 1.8 m (M16r - bin_m16) | 0.0019 | 0.0003 | +0.0003 | +0.0004 | -0.0001 |
| m/12 - m/16, both 1.8 m (bin_m12 - bin_m16) | 0.972 (at 30) | 0.024 (at 30) | +0.024 | +0.139 | -0.046 |
da(M24r - M16r) grows steadily: -0.0007, -0.0021, -0.0034, -0.0051, -0.0076 M at 5, 10, 15, 20, 25 M
(at t = 0 the fits differ by -0.005: one-sided fit at the record's start, gauge). Member area masses
at t = 0: M24r 0.1274282, 0.1276654; M16r 0.1274273, 0.1276655; bin_m16 0.1274231, 0.1276614 (at most
5.1e-6 apart); none failed (961 and 960 searches to 30 M); masses stay in 0.12729-0.12769.

- P61-1 MET: |dphi| at most 0.064 deg and |ds| at most 0.0023 M at every sample to 30 M (bound 5 deg,
  0.15 M; my expectation, below 2 deg and 0.08 M, also met). The two first-minimum clauses wait for
  an 80-M member, as written.
- P61-2: the decision's test PASSES: |da(M24r - M16r)| = 0.0097 M at 27.75 M against 0.022 M (and
  against 0.14 x 0.139 = 0.0195 M if the reference split is taken at the same time); 0.070 of the
  m/12 - m/16 split. **My expectation (FAIL, da 0.04-0.16 M) is REFUTED from below.** At 30 M
  itself [JUDGEMENT, the slope of the last 5 M]: about 0.011 M, still half the bound.
- P61-3: |da(M16r - bin_m16)| = 0.0004 M, |dphi| 0.002 deg, |ds| 0.0003 M: **my expectation band
  (0.03-0.16 M) is REFUTED from below**, by the clause written for it: the region does not matter at
  m/16 over 0-30 M (4 per cent of the m/24 - m/16 difference), so by the reading fixed in batch 61
  (|da| at most 0.08 M) the 1.2-m family stands in for the deck's family and P61-2's pass carries to
  the passage's mesh family. t = 0 masses within 5e-6 (allowance 3e-4) held.
- P61-4 MET on its refutation clauses: M24r 5.91 card-hours (band 5.6-6.0), 7 counted segments plus
  two cut by preemption after 1.2 and 7.6 min (band 7-8; cap 8 not reached), tree 1952-2218 MeshBlocks
  (never above 3000; the band's lower edge 1966 missed by 14), restart files 4.75-5.19 GB (band 4.8-5.6:
  one file 1 per cent below), directory 19.6 GB; M16r 2.98 card-hours (band 2.6-3.3), 4 counted
  segments plus one preempted after 1.2 min, tree 1422-1674, restart files 3.46-4.07 GB (band 4.1-4.5
  MISSED: the tree shrinks below its start count as the pair closes), directory 15.2 GB; each chain ends
  with four restart files (hills.00000.rst and the newest three), 34.8 GB in all, below 0.03 TB each.
- P75-M: M16r 58629 MiB at 2400 slots (58589 predicted: MET, +0.07 per cent); **M24r 73125 MiB at
  3000 slots, REFUTED** (78787-78789 predicted, -7.2 per cent), and with it the clause "equal slots
  agree to 1 per cent": they agree within a deck kind, not across kinds. Every pair-alone deck peaks at
  24.4 MiB per slot (2000, 2400, 3000 slots: 48833, 58589-58629, 73125 MiB), every passage deck (three
  punctures) at 26.2-26.3 (2700: 70847; 3000: 78787-78789). Blocks in use do not set it (C2 used
  1420-2414 blocks and peaked at 78789; P1 used at most 1716 blocks of 2700 slots and peaked at 70847).
  Cause of the 8 per cent between kinds not named (no run separated it).
- For Delta (decision 0087) [JUDGEMENT from these rates]: a 40-GB card at 38 GB (36240 MiB) holds about
  1480 slots of a pair-alone deck and 1380 of a passage deck; every pair or passage tree of this track
  (1422-4612 MeshBlocks, with the 8 per cent margin 1540-4980 slots) exceeds that; none fits one Delta
  A100 as decked. One H200 (141 GB, about 5500 slots) holds even the m/24 1.8-m pair (4980 slots, about
  119 GiB); four A100 of one node with MPI hold it at about 1250 slots (30 GiB) per card if the rate
  per slot holds on several ranks (core's two-card run of the m/16 triple, 4502 blocks, peaked at
  57521 MiB per card: coord/INTERFACES/mpi.md section 8).

Reading [VERIFIED for the numbers; JUDGEMENT for the reading]: over 0-30 M m/16 and m/24 agree to
7-10 per cent of the m/12 - m/16 split (da 0.070, ds 0.096, dphi 0.066 of it); if the three meshes were
in one asymptotic regime the apparent order would be 8-10, far above the scheme's, so no order is
claimed: m/12 is outside the regime where m/16 and m/24 are. The finer pair of meshes agrees at 30 M;
whether it agrees through the first separation minimum (73.9 M at m/16) is the question the 80-M member
answers. By decision 0072 item 5 that member is called for; it does not fit the free allotment (6.98
card-hours of 60 left, `nrpic-run budget`): it goes to the orchestrator (outbox), not to the queue.

### Close of batch 75 (11:57 UTC)

- Established: the test of decision 0072 item 5 passes. At the 1.2-m finest region, m/24 and m/16
  agree to 0.0097 M in osculating a at 27.75 M, and to 0.064 deg and 0.0023 M to 30 M. The region does
  not matter at m/16 (0.0004 M). A mesh family exists on which the pair is resolved to 30 M (runs
  F-20261202-152136-83588e1, F-20261202-225041-da61d34; reading F-20261204-114833-4a5537b; figures
  read). Card memory is set by the slots, with a constant per deck kind: 24.4 MiB per slot for pair
  decks, 26.3 for passage decks.
- Failed predictions: my P61-2 expectation (fail), my P61-3 band (from below), P75-M for the m/24 deck
  (and its equal-slots clause across deck kinds), and two P61-4 sub-bands (restart-file sizes). A
  wording defect in P61-2 ("at 30 M") is recorded. No failed run.
- Not entered: the 80-M member (9.6-10.5 card-hours, cap 12). It went to the orchestrator in outbox
  b75-80m-member-allotment, under decision 0075 item 9. The Delta MPI points went to core in outbox
  b75-delta-mpi-needs. Inbox: 14 messages acknowledged (decisions 0075 to 0086, release core-v0.13,
  migration to Delta).
- Records written: G2 PLAN section 10, PHASE_PLAN section 8, CHECKLIST C2 and C7, REVIEW-wave3 batch
  75, DISK.md batch 75, RISKS (R32, R35 revised; R36 new), STATUS (with the Delta memory list),
  HANDOFF. `nrpic-stage verify F-hills G2 --no-rerun`: PASS with 0 failed checks. Its WARN items:
  EVIDENCE/OPEN/VERIFIER not yet written; re-run skipped.
- Card-hours: none entered by this session; 8.89 counted at the close of q0162 and q0166. G2: 53.02
  of 60 used. Processors: one core for one reading of about a minute, plus the checksum passes of
  34.8 GB. No local run writes into the worktree.

## Batch 76 (2026-12-04 13:32 UTC-, lead session): the 80-M member entered; the clump alone; G2 EVIDENCE and OPEN

Start: `git merge main` (decision 0088 new), no pause flag. Inbox: the rulings after batch 75. Decision 0088
item 4: P61-2 passes, the allotment toward G2 rises from 60 to 70 card-hours (`nrpic-run budget`: G2 used
53.02, reserved 0, left 16.98), and the 80-M member is entered now, on THIS machine, as one chain, cap 12
card-hours, `--keep-rst 3` with the restart files the plan names, priority 5, P60-1 written first. C7 stays
FAIL until it is read. No chain of this owner is in Slurm or in the queue at 13:34 UTC.

### Prediction P76-1 (P60-1 as written, for the 80-M member) before the chain is entered

Run: bin_m24r12 (m/24, finest region 1.2 m) continued from `hills.00012.rst` of F-20261202-152136-83588e1
(t = 30.000 M, 5192132429 bytes; its last tracker row is at 29.99999999997817 M) to tlim 80, same deck
(sha256 9e8153c0...), same build bc-ak05-gpu (core-v0.5 card build, sha256 2512c8d5...), wrapper
`binary_conv/scripts/athena_resume_bc.sh` (sha256 4e67e306...), restart output every 5 M as in the deck.
Partner: bin_m16 = R16n + B + B2 (m/16, finest region 1.8 m, 0-140 M, same build). The region does not
matter at m/16 to 30 M (P61-3: |da| 0.0004 M, 4 per cent of the m/24 - m/16 difference;
F-20261204-114833-4a5537b), which is why the 1.2-m m/24 is read against the 1.8-m m/16.

Reader, fixed now: `stage/review_wave3/b75_pair12.py` extended to a new file `b76_pair80.py` (b75 kept
as it is): `bc.CHAIN["M24r"] = ["M24r", "<new run id>"]` (trackers joined, tracker copies of `trk_keep/`
as bc does for B12), sample times TS = 0, 5, ..., 80, tmax 80. Quantities as in b56/b64/b75: coordinate
separation s and pair phase phi from the two member trackers (hills.co_0, co_1), the difference
interpolated onto the m/24 tracker times. The first separation minimum is the b56 rule: the lowest
tracker sample of s after 21 M (bin_m16: 3.120 M at 73.9 M, F-20261202-053757-ad526bd and
F-20261202-141448-22e24f6); a minimum at the last sample of the record is flagged "edge" and is not a
minimum.

The four clauses of P60-1, NOT changed (JOURNAL batch 60, line "Bound"), m/24 (1.2 m) against bin_m16:
- (P76-1a) |dphi| <= 5 deg at every tracker sample from 0 to 80 M;
- (P76-1b) |ds| <= 0.15 M at every tracker sample from 0 to 80 M;
- (P76-1c) the first separation minimum of m/24 lies within 2 M in time of bin_m16's (73.9 M);
- (P76-1d) its depth lies within 0.15 M of bin_m16's (3.120 M).
All four held: m/16 is admissible for the pair to 80 M, and C7 is judged on the existing m/16 passage
(A + A2, 0-200 M) by what the meshes agree on (decision 0059 item 3(b), PLAN section 10). Any one
failed: m/16 is not admissible past the time of the first failure, and the passage at D = 1.23 ends as
an item of this track's gates (decision 0072 item 5); C7 stays FAIL with that reason.

Expectation [JUDGEMENT], with the arithmetic: da(m/24 - m/16) grew about linearly, -0.0007 M at 5 M to
-0.0097 M at 27.75 M (3.5e-4 M per M), so about -0.026 M at 74 M if it keeps that rate. A drift in a
changes the mean motion by -1.5 da/a, so the phase difference grows about as t^2: from the measured
0.064 deg at 30 M, 0.46 deg at 80 M; from the mean-motion estimate with a = 4.0 M and an orbit of about
100 M, 1.5 deg. Band: max |dphi| to 80 M in 0.3-2 deg. Separation: the a-drift (0.03 M) and the phase
offset (e a dphi, about 0.02 M) give max |ds| in 0.01-0.08 M. Minimum time: the period changes by
1.5 da/a, about 1 per cent, plus the phase offset at pericentre (0.03 rad at about 0.1 rad per M):
|dt_min| in 0.1-1 M. Depth: da (1 - e) - a de, with de growing from +0.0031 at 27.75 M: |ds_min| in
0.005-0.06 M. So: P76-1 HOLDS in all four clauses, with room of 2.5x or more on each. Refuted (the
expectation) by any value outside its band; refuted (P60-1, the criterion) by any value beyond its bound.
What would make it fail: the m/24 - m/16 difference not perturbative through the first pericentre, as
m/12 - m/16 was not (m/12's minimum came 21 M early, F-20261202-053757-ad526bd); the closest approach
(3.1 M, 25 member masses) is where truncation is largest.

### Prediction P76-2 (cost, disk, memory) before the same entry

- Card-hours: 0.192 per M on 0-30 M (5.91 card-hours incl. two preempted attempts); the tree grows near
  the minimum (model mean 2037, worst 2274 MeshBlocks; outbox b75-80m-member-allotment): 9.6-10.5
  card-hours for 50 M. `--gpu-hours 12` gives floor(12 / (59/60)) = 12 counted segments of 50 min of
  AthenaK (about 0.835 card-hours each by sacct, 10.0 in all). 12 segments reach 80 M only at a rate of
  at most 0.200 card-hours per M; at the upper end of the band the chain stops at MAX_SEGMENTS at
  77-80 M, and one or two more segments by the continuation wrapper finish it inside the 12-card-hour
  cap (the clauses on the minimum, 73.9 +- 2 M, can be judged either way). Refuted by more than 12
  card-hours to 80 M.
- Tree: 1950-2300 MeshBlocks, never above the 3000 slots; card memory 73125 MiB +- 0.5 per cent (the
  same slots and deck kind as F-20261202-152136-83588e1; P75-M). Refuted by a tree above 3000 or a peak
  outside that band.
- Disk: restart files 4.7-5.3 GB each; with `--keep-rst 3` the new run directory ends with three
  (newest) restart files, below 16 GB, plus tracker, history, finder, slice and waveform outputs below
  1 GB: below 0.02 TB (DISK.md rule: below 0.3 TB). The start file `hills.00012.rst` lives in the parent
  run's directory, which this chain's retention does not touch (it prunes only its own `rst/`).
- Restart files named for `--keep-rst-list`: NONE. The reading of P76-1 uses trackers and finder rows
  only; the files a later step needs are the newest (t = 80 M: start of any continuation, and the
  finder repeat of decision 0057 item 3 at the deck's 17/16 grid), which the newest-three rule keeps.
  The file numbers of this chain are not known in advance (every wall-clock stop writes one: 0-30 M
  wrote 13 files for 7 output times), so no intermediate file can be named by number.

### Entered (13:36 UTC)

- q0177 `F-m24r12-to80`: the 80-M member, priority 5, chain `--gpu-hours 12` (12 segments), `--keep-rst 3`
  with no named file (P76-2), `--parent F-20261202-152136-83588e1`, `--gate G2`, wrapper
  athena_resume_bc.sh on bc-ak05-gpu, `time/tlim=80 nrpic_resume=.../hills.00012.rst`. Waiting at entry
  (4 of 5 jobs of the account in Slurm). Budget after it: G2 used 53.02, reserved 12, free 4.98 of 70.

### Prediction P76-3a before the processor smoke test of the clump-alone deck (`clump_alone/scripts/smoke.sh`)

Deck `clump_alone/inputs/clump_alone_m2.athinput` (st_cluster's static nest, cells M/2 to +-15.9 M,
shift_eta 0.1, tlim 1600; IC by make_ic.py st, y_c 0.819, 10^4 particles, stratified, seed 1),
threaded processor build of core-v0.13 (`scratch/core/exe/core_nrpic_v13/athena_cpu_omp`, 6 threads),
8 cycles. Expect: make_ic writes one table and one particle file with 10000 particles; AthenaK exits 0
after 8 cycles; 300-900 MeshBlocks [JUDGEMENT: 64 root blocks and six nested levels about a 32-M cube];
dt = 0.125 (cfl 0.25 of the finest cell 0.5); central lapse at t = 0 within 0.80-0.82 (alpha_c =
0.809, moving_clusters.md section 6); no particle lost, no non-finite value. Refuted by any of these.

### Outcome P76-3a (smoke test F-20261204-133725-31ae175, closed; reading F-20261204-134113-c816cb0, fig_clump.png read)

make_ic wrote the table and 10000 particles (sum m 1.030106488 = M0; R_areal 9.964, rbar_s 8.936, alpha_c
0.80908). AthenaK (core-v0.13 threaded build, 6 threads) exited 0 after 8 cycles, 400 MeshBlocks (seven
physical levels: 56 per level, 64 at the finest), dt = 0.125, 2 min 56 s wall, 12.6 GB resident on the
processors. Central lapse 0.80939 at t = 0, 0.80943 at 1 M; 10000 particles at the end; every history
value finite. **P76-3a MET** in every clause. Seen in the figure: the enclosed-mass profile reaches 1 at
8.9 M (the isotropic surface rbar_s); at t = 0 r10 = 3.135 M, r50 = 5.886 M, r90 = 8.027 M about a
centre 0.018 M from the origin; the whole-mesh H-norm2 falls from 0.0353 to 0.0088 in the first 1 M (the
deposit settling onto the table's data; not a criterion). Restart files 0.97 GB each. The reader
`clump_alone/scripts/read_clump.py` works on the snapshot format (one snapshot here, snap_dt 10).

### Prediction P76-3 before the card member of the clump alone (C4, C8)

Run: the same deck and IC (`problem/comp0_file`, `particles/particle_file` = the files of
F-20261204-133725-31ae175/ic), release core-v0.13 card build `.work/build_gpu_v13/src/athena`, 0 -> 1600 M
(one P1b passage time for a clump of 0.125 M_BH), chain cap 2 card-hours, keep-rst 3. Reader:
read_clump.py with t_fit0 = 200 M.
- (P76-3b) Integrity: 10000 particles to 1600 M (none excised or escaped); every history value finite;
  central lapse within 0.80-0.82 at every row (TC at rest: 0.809-0.813 over 50 M, moving_clusters.md
  section 6); H-norm2 after 10 M below its t = 0 value (0.035) and growing by at most a factor 3 from 50 M
  to 1600 M. Refuted by any of these.
- (P76-3c) Profile: r50 and r90 within 3 per cent of 5.886 and 8.027 M at every snapshot after 50 M (TC:
  radii within 2.6 per cent over 50 M at rest). Refuted outside.
- (P76-3d) Relaxation (C8; SCOPE l. 135-136: at least ten passage times, 16000 cluster masses):
  t_relax = 0.1 / |slope of r10/r10(0) over 200-1600 M|. Expectation [JUDGEMENT]: for a mesh code the
  two-body estimate with the force softened at eps, t_relax ~ N / (8 ln(R/eps)) t_cross, with N = 1e4,
  R = 9 M, eps about 1 M (cells of 0.5 M, four compensated binomial passes), t_cross about R/sigma = 30 M:
  about 1.7e4 M; band 5e3-1e5 M, i.e. an r10 drift of 0.14-2.8 per cent over 1400 M. Rule fixed now: C8 is
  MET by this member only if the 2-sigma lower bound of t_relax is at least 16000 M; FAILED only if the
  2-sigma upper bound is below 16000 M; otherwise UNDECIDED, and the particle leg (1e5 particles, same
  mesh) follows, which lengthens t_relax by about ten if the drift is particle noise and leaves it if it is
  the mesh. My expectation: UNDECIDED or MET by a factor below 3. Refuted (the expectation) by t_relax
  outside 5e3-1e5 M.
- (P76-3e) Cost and disk: 0.45 ms per MeshBlock-step on the card (pair decks: M16r 2.98 card-hours for 30 M
  at dt 0.00195 and about 1550 blocks), 400 blocks, 12800 steps: 0.5-0.9 card-hours, one or two segments,
  cap 2 (2 segments); card memory 24-27 GB (1024 slots at 24-26 MiB, P75-M rates; refuted outside 20-30 GB
  only as a note, not a criterion); restart files 0.97 GB, three kept; below 0.01 TB in all. Refuted by
  more than 2 card-hours to 1600 M.

### Entered (13:42 UTC)

- q0178 `F-clump-alone-m2`: the clump alone, chain `--gpu-hours 2` (2 segments), `--keep-rst 3`, priority 5,
  `.work/build_gpu_v13/src/athena`, IC files of F-20261204-133725-31ae175 as `--input` and on the command
  line, `--parent F-20261204-133725-31ae175`, `--gate G2`. Waiting at entry. This owner now has two chains
  in Slurm and the queue (q0177, q0178): the limit. Budget: 53.02 used, 13.8 reserved, 3.18 free of 70.

### Close of batch 76 (13:50 UTC)

- Established: the clump-alone deck starts and steps on release core-v0.13 (P76-3a met:
  F-20261204-133725-31ae175, reading F-20261204-134113-c816cb0, figure read); its reader works on the
  snapshot format. Nothing new about the pair or the passage (both runs wait for cards).
- Entered, predictions committed before each entry: q0177 (the 80-M member; P76-1 = P60-1 as written,
  P76-2) and q0178 (the clump alone; P76-3 with the C8 rule fixed before the run).
- Failed predictions: none judged this session (P76-1, P76-2, P76-3 wait for the runs). Failed runs: none.
- Written: stage/G2/EVIDENCE.md and OPEN.md (what is met, what waits, what a fresh verifier is given),
  PLAN section 11, CHECKLIST C2/C4/C5/C7/C8, REVIEW-wave3 batch 76, DISK batch 76, RISKS (R32, R35
  revised; R37 new), STATUS, HANDOFF; outbox b76-80m-and-clump-entered (information to orch); inbox: the
  decision-0088 notice acknowledged. `nrpic-stage verify F-hills G2 --no-rerun`: the one run problem is
  the open chain q0177 (no sha256sums.txt before it is closed).
- Card-hours: none used by this session; 13.8 reserved by the two entries. Processors: 6 cores for 3
  minutes (smoke test), 1 core for seconds (reading). No local run writes into the worktree.

## Batch 78 (2026-12-06 13:53 UTC-, lead session): the 80-M member and the clump alone read

Start: `git merge main` (decisions 0089, 0090 new; 0090 names no Track F item; its band rule concerns
periodic boxes with a Nyquist band, not this track's asymptotically flat decks; its disk rule: no card run
above 10 GB unless a gate waits for it, no processor run above 5 GB). No pause flag. Queue: q0177 and q0178
both `done` (chain STATUS DONE: q0177 reached tlim 80 at cycle 61464 in segment 12 of 12, job 6263; q0178
reached tlim 1600 at cycle 12800 in its first segment, job 6203). Disk: /data 3047 GiB free at 13:54 UTC.
Closing: q0178 closed by `nrpic-run finish` (183 files, 3.27 GB hashed; 0.7272 card-hours by sacct); q0177
closing in the background (about 15 GB to hash).

### Prediction R78-0 before the reader test (b76_pair80.py --check30 on the 30-M data)

`stage/review_wave3/b76_pair80.py` is written from b75_pair12.py with its own difference code (a grid
argument: "hi" = b75's choice of the partner's tracker times, "lo" = the m/24 tracker times P76-1 names),
its own first-minimum rule (b56) and the chain join of q0162 + q0177. Test: `--check30` runs the difference
code on the 30-M data alone (no continuation, TS and tmax of b75, grid "hi") and compares every summary
value, every row at TS and the da/de at the last common fit (27.75 M) with b75_pair12.json of
F-20261204-114833-4a5537b. Expect: every number equal, max |difference| exactly 0 (same arithmetic on the
same files; the trackers of the 30-M run are not changed by the new run, which writes into its own
directory). Refuted by any difference above 1e-12; a difference of 0 < x <= 1e-12 would mean a change of
reading order and is recorded, not a failure.

### Outcome R78-0 (reader test F-20261206-135735-cd775d3)

169 numbers compared with b75_pair12.json of F-20261204-114833-4a5537b: max |difference| 0.0 exactly.
**R78-0 MET.** The difference code of b76_pair80.py reproduces the batch-75 reading on the 30-M data.

### Outcome P76-3 (q0178 F-clump-alone-m2, run F-20261204-135740-5868ebb, closed; readings F-20261206-135821-3a00e1e and F-20261206-140026-c8fccae; fig_clump.png and fig_b78_clump.png read)

Run: one segment, tlim 1600 reached at cycle 12800 (job 6203), 0.7272 card-hours by sacct.
- P76-3b, as written, **FAILED** in one of its four sub-clauses. Held: 10000 particles at every row to
  1600 M, none excised or escaped; every value of both histories finite; H-norm2 0.0353 at t = 0, at most
  0.0116 after 10 M, 1.74e-3 at 50 M, never above that after 50 M, 9.6e-4 at 1600 M. Failed: the central
  lapse leaves 0.80-0.82 in 1264 of 3201 rows, first at 277 M; range 0.7824 (790.5 M) to 0.8281. Its
  half-swing per 100-M window grows 0.003, 0.005, 0.007, 0.010 (0-400 M) to 0.018-0.023 (400-1000 M) and
  falls to 0.009 (1300-1600 M).
- P76-3c **FAILED**: r50 and r90 leave the 3-per-cent band at 320 M and 140 M; at 1600 M r50 is 0.877 and
  r90 1.095 of their t = 0 values (5.886, 8.027 M); max deviations 15.4 and 15.8 per cent (oscillation
  included). Secular slopes over 200-1600 M: r50 -9.98e-5 +- 0.61e-5 per M, r90 +7.02e-5 +- 0.96e-5 per M.
- P76-3d, the C8 rule fixed before the run: r10 slope over 200-1600 M -7.94e-5 +- 2.28e-5 per M (141
  snapshots; reproduced exactly from read_clump.py's numbers), t_relax 1259 M, 2-sigma range 800-2954 M.
  The upper bound is below 16000 M: **C8 FAILED by the rule**, on this member. My expectation (t_relax in
  5e3-1e5 M, UNDECIDED or MET) is **refuted**. Context only (not the rule): from 500 M on the slope gives
  1021 M (2-sigma 597-3528, still FAILED); from 800 M on 1275 M (560 M to unbounded: UNDECIDED, the r10
  swing of +-20 per cent dominates the residuals).
- P76-3e **HELD**: 0.7272 card-hours (band 0.5-0.9; cap 2); 400 MeshBlocks throughout; three restart files of
  0.973 GB kept; 3.27 GB in all (< 0.01 TB). Note, not a criterion: peak card memory 12281 MiB, outside the
  20-30 GB I wrote from the pair decks' 24-26 MiB per slot; the slot rate does not carry to this deck
  (1024 slots, 12.0 MiB per slot).

What the figure shows: r10 swings by +-20 per cent with a period of about 60-70 M from 400 M on, r50 falls
and r90 rises steadily, the central lapse oscillates with the same period, its amplitude saturating after
500 M. This is the core oscillation of this model that docs/TESTLOG.md already records for the original
build [BACKGROUND]: "Stable cluster to 1200 M: the oscillation saturates" (half-swing of the central lapse
0.015-0.022 from 500 M on, the mean 0.006-0.008 below equilibrium; same for every seed, sampler, particle
number 1e3 and 1e4, time step, constraint damping and cell size, cause not determined), and the least
compact model y_c = 0.900 has an oscillation three to four times smaller that grows ten times more slowly
("Least compact cluster model"). I wrote P76-3b and P76-3d without reading that record: a failure of my
prediction, not of the run. No cause is named here: no run of this track could have failed a cause yet.

Consequence (the rule as written): C8 FAILS on the first member. The rule sends to the 1e5-particle member
only when C8 is UNDECIDED, so that member is NOT entered. What the record suggests [JUDGEMENT]: more particles
would not lengthen the drift by ten if it is the N-independent core oscillation; a less compact clump
(y_c 0.900) or the y_c 0.819 clump at 1e5 would separate model from particle noise. Proposed to the
orchestrator (outbox), not entered.

### Outcome P76-1 and P76-2 (q0177 F-m24r12-to80, run F-20261204-133539-46cbefe, closed; reading F-20261206-140219-ac12539; fig_b76_pair80.png and fig_b76_cost.png read)

Chain: 12 counted segments (jobs 6202-6263), tlim 80 reached at cycle 61464 in segment 12 after 36 s of
it; 9.2006 card-hours by sacct (9.1975 from the chain events). Closed: 120 files, 14.50 GB hashed.
Tracker join (q0162 0-30 M + q0177 30-80 M, trk_keep copies included): 61464 samples 0-79.9989 M, largest
gap 1.30e-3 M (one step), none across the join (1559 samples in 29-31 M).

P76-1 as written (m/24 at the 1.2-m region against bin_m16, on the m/24 tracker times):
- (a) max |dphi| 4.144 deg at 79.998 M (<= 5): HOLDS. At 75 M 3.14 deg, at 70 M 2.05 deg; it grows at
  about 0.2 deg per M at the end of the record.
- (b) max |ds| 0.0822 M at 73.49 M (<= 0.15): HOLDS.
- (c) first minimum (b56 rule): m/24 3.0377 M at 73.863 M, bin_m16 3.1199 M at 73.906 M (the quoted
  73.9 M, 3.120 M repeat to 0.006 M and 1e-4 M); dt -0.043 M (<= 2): HOLDS. Neither is an edge.
- (d) depth difference -0.0821 M (<= 0.15): HOLDS.
**P76-1 HOLDS in all four clauses.** On bin_m16's tracker times (b75's grid) the same maxima are 4.143 deg
and 0.0822 M. Elements (fits, last at 77.75 M): da(m/24 - m/16) grows to -0.066 M at 75 M, de peaks at
+0.0098 at 60 M. Context: bin_m12 - bin_m16 crosses the bounds at 42.1 M (separation) and 58.7 M (phase)
again, 34.8 deg and 1.04 M by 80 M.
My expectation [JUDGEMENT] is **refuted in all four bands**, three times on the large side: max |dphi| 4.14
deg (band 0.3-2), max |ds| 0.082 M (0.01-0.08), |ds_min| 0.082 M (0.005-0.06); and |dt_min| 0.043 M below
its band (0.1-1). The room I wrote, "2.5x or more on each", is 1.2x on the phase, 1.8x on separation and
depth. The m/24 orbit is closer than m/16's (da linear in t to about 50 M, then faster); the phase
difference grows as the pair passes its pericentre. The minimum comes at the same time on both meshes
(0.04 M), so the period is not what moves; the depth is.

P76-2 as written: card-hours 9.20 (refuted only above 12): HELD; my band 9.6-10.5 missed on the low side
(0.184 per M against 0.192). Tree 1812-2134 MeshBlocks at the segment starts, never above 3000: HELD (the
band 1950-2300 missed at its lower end by two reports, 1855 and 1812). Peak card memory 73033-73125 MiB per
segment, within 73125 +- 0.5 per cent: HELD. Disk: 14.5 GB in the run directory, three restart files of
4.78-4.89 GB kept (< 0.02 TB): HELD. The chain needed all 12 segments, as P76-2 allowed.
Finders of the joined member: 2561 searches each, none failed, member masses 0.12721-0.12744 and
0.12730-0.12769. Volume rms of H at most 2.51e-5 to 80 M (bin_m16 6.21e-5 over the same time).

### C7 judged on the m/16 family (decision 0072 item 5: P76-1 passed)

A pass means the passage at D = 1.23 stays a gate item and is judged on the m/16 family by what the meshes
agree on (decision 0059 item 3(b): the difference as the error, the time up to which it holds stated).
- What holds [VERIFIED]: m/16 is an admissible mesh for the pair to 80 M, through the pair's own first
  pericentre (3.12 M), with error at most 4.14 deg in phase and 0.082 M in separation (this reading); the
  region does not matter at m/16 to 30 M (P61-3, F-20261204-114833-4a5537b). The two passage meshes (m/12
  C + C2, m/16 A + A2) agree within 1.35 deg and 0.08 M to 40 M (b46, b56 readers).
- What does not hold: in the passage the pair's own pericentre is 2.110 M at 76.37 M (A2, batch 25), deeper
  than the 3.12 M the test covered; the encounter with M comes after 80 M (centre of mass 13.06 M from M at
  96.25 M and still closing at 133 M; m1 enters M at 137.5 M; m2's closest approach 8.733 M at 134.3 M).
  No second admissible mesh covers the encounter or the fate, which therefore stay unverified (0059 item
  3(a)).
- C7 as worded for G2 (0054 item 1: one pericentre on two meshes, difference reported) is NOT MET for the
  pericentre of the passage about M; it is met for the pair's own pericentre in the pair-alone proxy to 80
  M. Status stays FAIL with that statement; whether the 80-M statement is a sufficient capability for G3
  is for the independent gate review (0059 item 3(b)), not for me. What would meet it: a second admissible
  passage mesh (m/24 passage, more than 25 card-hours per 100 M and more than one 80-GB card by the
  measured 26.3 MiB per slot) or a passage whose encounter falls inside the admissible time (PHASE_PLAN
  options: a later or wider start). Neither fits the 7.06 card-hours left.

### Close of batch 78 (14:30 UTC)

- Established: P76-1 = P60-1 holds as written: m/16 is admissible for the pair to 80 M (m/24 at 1.2 m,
  4.14 deg and 0.082 M; F-20261206-140219-ac12539); C7 judged on the m/16 family is stated to 80 M and is
  not met for the passage's encounter with M. The clump alone runs to 1600 M on core-v0.13 (C4 met as a
  run) but fails C8 by its rule (t_relax 1259 M; F-20261206-140026-c8fccae).
- Failed predictions: P76-3b (lapse clause), P76-3c, C8 by P76-3d; expectation bands of P76-1 (all four),
  P76-3d and P76-2 (card-hours, tree). Failed runs: none. Defect of my own: P76-3 written without the
  TESTLOG record of the model (R38).
- Written: b76_pair80.py, b78_clump.py; stage/G2 EVIDENCE, OPEN, CHECKLIST, PLAN section 12; REVIEW-wave3,
  DISK, RISKS, STATUS, HANDOFF; outbox b78-c7-c8-read; three notices acknowledged.
  `nrpic-stage verify F-hills G2 --no-rerun`: PASS (0 failed checks).
- Card-hours: none used by this session (the two closed runs used 9.20 and 0.73 under batch 76's entries);
  G2 62.94 of 70, 7.06 free. Processors: 1 core for minutes. Nothing entered; no local run left writing.
