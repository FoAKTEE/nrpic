# How the phase error before the encounter can be cut (ruling 0059 item 3(e))

F-hills lead, batch 56 (2026-12-01), written before any card entry for fates (0059 item 3(e)).
Ruling 0059 item 3(a) stands: the fate of the passage P1b at D = 1.23 is not a verified result on
either mesh and is not reported as one. Labels: [VERIFIED] with a run id or file, [JUDGEMENT] for
estimates, [BACKGROUND] for textbook arithmetic. Card-hour rates are from the manifests of the runs
named (sacct sums), not from the brief.

## 1. What the error is, as measured (before choosing a cure)

1. The phase split is the pair's own, not the tide's [VERIFIED]. Pair alone at m/12 (R12 +
   q0129, read to 105.18 M while the chain runs; reader F-20261202-053757-ad526bd) minus the pair
   alone at m/16 (R16n + B + B2): +0.34 deg at 20 M, +1.40 at 40, -6.1 at 60, -34.8 at 80, -56.0 at
   100 M. The passage (C + C2 minus A + A2): +0.28, +1.35, -4.9, -46.8, -71.4 deg at the same times.
   The pair alone carries 74-79 per cent of the passage's split at 80-105 M and starts splitting at
   the same time (after 40 M), during the pair's own first pericentre (m/16: 3.12 M at 73.9 M; m/12:
   3.91 M at 53.1 M, after which the m/12 orbit grows to 5.74 M at 105 M, beyond its start).
2. So m/12 is not an admissible mesh for the pair beyond about 50 M (0059 item 3(c)); no further
   member is run on it, and the gauge leg planned on m/12 is withdrawn in that form.
3. Whether m/16 is admissible is unknown [VERIFIED as unknown]: m/8 (the pair merges by itself,
   P1), m/12 (shallow pericentre, orbit growing) and m/16 (deep pericentre, orbit closing to 4.85 M
   at 130 M) are not monotonic in the mesh, so no order and no error of m/16 follows from them.
4. No outside reference decides between the meshes [VERIFIED]: the pair alone from the deck's data
   integrated in Newtonian gravity and at 1PN (EIH; F-20261202-054247-1cf066a, prediction P56-4
   refuted) gives first minima from 3.79 M (EIH, canonical reading, horizon masses) to none at all
   (EIH with v = p/m unbinds the pair: 9-11 M at 140 M); the spread over readings of the Bowen-York
   data exceeds the m/12 - m/16 difference. The pair moves at 0.22c (total momentum 0.0561 over
   mass 0.25, deck `binary_conv/inputs/bin_m16.athinput`), which makes the reading of the momenta
   matter at 1PN.
5. When the error starts [VERIFIED]: to 40 M after the start the two meshes agree on the pair to
   1.4 deg and 0.12 M (alone) and 1.35 deg and 0.08 M (passage). The centre of mass of the pair
   reaches its pericentre about M about 75 M after the start [BACKGROUND: Barker's equation for the
   Newtonian parabola from r = 25.4 M to r_p = 9.8 M with M + 2m = 1.25 gives 75.0 M], and the fate
   was set 60 M after that (m1 joined M at 137.5 M at m/16).

## 2. Costs used below [VERIFIED rates, JUDGEMENT extrapolations]

| member | card-hours per M of evolution | source |
|---|---:|---|
| passage, m/16 | 0.171 | A + A2: 11.77 + 22.39 over 200 M |
| passage, m/12 | 0.109 | C + C2: 4.26 + 17.47 over 200 M |
| pair alone, m/16 | 0.109 | R16n + B + B2: 2.51 + 9.28 + 3.53 over 140 M |
| pair alone, m/12 | 0.080 | R12 1.67 over 21 M; q0129 6.68 over 84.1 M (jobs 5998-6043) |
| pair alone, m/24 | 0.16-0.23 [JUDGEMENT] | AthenaK steps every level with the finest step: m/24 halves m/12's step (cost x2); one more refinement level adds 10-20 per cent of blocks (m/12 pair alone 1546-1882 MeshBlocks, m/16 1618-1772, chain logs) |
| passage, m/24 | 0.24-0.33 [JUDGEMENT] | same scaling from C + C2; MeshBlocks about 2600-2900 against about 3000 slots on one card (m/12 passage 1420-2414): may not fit |

Card-hours left to G2: 25 (task of batch 56), of which q0129 still spends about 2.8 (34.8 M at
0.080), so about 22 for new entries.

## 3. The options

### (a) A later start of the passage

Start the same three bodies closer to M, e.g. the pair's centre of mass at 15 M (1.9 r_t) instead
of 25.4 M: its pericentre comes 33 M after the start instead of 75 M [BACKGROUND, Barker]. The
meshes agree on the pair to about 1.4 deg for 40 M (section 1 item 5), so the state at the
encounter would agree between meshes; but the fate is set about 60 M after the pericentre, so the
run still lasts about 95 M and the pair's own error grows again after 40 M.
- Costs: initial data at 1.9 r_t carry the tide as an error of the superposed data (constraint
  violation and the binary's tidal deformation, not in Bowen-York superposition); the Newtonian and
  EIH references must start from the same state; m/12 cannot be the second mesh (section 1 item 2),
  so the members are m/16 and m/24: 0.171 x 100 + 0.24-0.33 x 100 = 41-50 card-hours, and the m/24
  passage may not fit on one card.
- What it would let G2 claim: two meshes agree on the encounter state at the pericentre; the fate
  only if m/16 and m/24 agree past it. G3: fates for a stated start radius, a protocol choice of
  this track that the Newtonian maps must share.

### (b) A wider pair

a_b from 5 to 7.5 at the same D = 1.23 and q = 4. In Newtonian gravity the number of pair orbits
before the encounter does not change (r_t and r_p scale with a_b, both times with a_b^{3/2})
[BACKGROUND]. What changes: the members are slower (relative speed down by 1.5^{-1/2}) and their
pericentre is 37 instead of 25 member masses apart, so the error per pair orbit at m/16 should fall
[JUDGEMENT, unmeasured]; the encounter is at r_p = 14.7 M instead of 9.8 M, a weaker field at M.
- Costs: runs 1.84 times longer (1.5^{3/2}) on a larger domain: one m/16 passage about 63
  card-hours [JUDGEMENT]; a second mesh doubles it. Out of the allotment.
- What it would let G2 claim: nothing more than (a) unless both meshes agree; G3's science (fates in
  the strong field of M) loses part of its object at r_p = 14.7 M.

### (c) The phase as the control parameter, against the Newtonian (or EIH) map

Measure, in each existing run, the state of the three bodies at a reference epoch t_ref before the
encounter (trackers: positions and coordinate velocities; t_ref = 40, 60, 80 M), continue the
Newtonian and the EIH three-body problem from that measured state to 200 M, classify, and compare
with the fate the run gave. Several t_ref and both readings of the velocities give the reference's
spread. The deck's phase is then not the control; the state the mesh actually reached is.
- Costs: 0 card-hours for the two passages that exist (A + A2, C + C2; processor seconds per
  continuation with `eih/eih.py` and `newton3`). Limits: (i) the reading of NR coordinate data as
  Newtonian or EIH data is ambiguous (section 1 item 4); over a continuation of 120-160 M it may
  again exceed the differences that matter (to be measured: the spread over readings is the test);
  (ii) at m/12 the pair is not only phase-shifted, its orbit differs (shallower, growing), so the
  continuation from C's state is a continuation from a wrong state, which is what the comparison is
  meant to expose.
- What it would let G2 claim: "from the state each mesh reached at t_ref the NR fate agrees (or
  not) with the three-body reference continued from that state", a conditional statement about the
  encounter and not a verified fate of the deck's data; it separates the encounter (strong field,
  what G3 is about) from the pair's orbit before it (a mesh error, measured on the pair alone).
  G3: fates on a scan line reported against the measured encounter state, several initial phases
  per D at one admissible mesh, compared with the reference's fate fractions over phase (the
  Hills literature reports phase-averaged probabilities [BACKGROUND]).

### (d) Not in the ruling's list, and needed by (a) and (c): is m/16 admissible for the pair?

Each of (a)-(c) uses NR fates at m/16, and section 1 item 3 says m/16's own error is unknown. The
pair alone at m/24 (R12's deck with one more refinement level: root 48^3, 11 levels, cells 1/192 =
m/24), same build as R12, R16n, B, B2 and C (bc-ak05-gpu, core-v0.5 card build; one build within
the comparison), from t = 0 to 80 M (through the pair's first pericentre at m/16), restart files
every 5 M (about 16 files of about 5 GB: below 0.1 TB).
- Cost: 13-18 card-hours [JUDGEMENT, section 2]; one chain of 16-22 segments, priority 5 if above
  four card-hours (0064 item 6); fits one card by the block count.
- What it would let G2 claim: a three-mesh sequence of the pair alone (m/12, m/16, m/24) through
  its first pericentre; if m/24 - m/16 is small against m/16 - m/12 (pericentre depth and time,
  phase at 80 M), m/16 is admissible to 80 M with a stated error and the passage item can be judged
  on m/16 with that error up to a stated time (0059 item 3(b)); if not, no affordable mesh holds the
  pair through its pericentre, and the passage at D = 1.23 needs either a frame in which the pair is
  slow (the heavy hole moving instead: a hypothesis about the cause, untested) or more card-hours
  than the allotment, which is then said to the orchestrator.

## 4. What I would run first within the 25 card-hours

1. First, on processors (0 card-hours, the next session): option (c) on A + A2 and C + C2, with
   its prediction in the journal before it runs. It costs nothing and decides whether the fate
   difference between the meshes is carried by the encounter state they reached.
2. First card entry: option (d), the pair alone at m/24 to 80 M, 13-18 card-hours, after a
   processor smoke test of the deck (MeshBlocks and memory at t = 0) and its prediction. It is the
   precondition of every fate claim at any mesh, and it fits the budget; options (a) and (b) do not
   (41-50 and above 120 card-hours for two meshes).
3. Not before the outcome of (d): any new passage. If (d) shows m/16 admissible to 80 M, the next
   request to the orchestrator is option (a) at m/16 and m/24 (41-50 card-hours, a new allotment);
   if not, the request is the frame test (the pair alone at rest at m/12 and m/16 to 60 M, about 11
   card-hours) or the end of the D = 1.23 passage as a G2 item.

The remaining G2 card items (clump alone 2-4, first clump passage 2-9; PLAN items 4.4, 4.5) do not
depend on the pair's phase. With (d) they make 17-31 card-hours against about 22: the clump alone
fits beside (d) in every case, the first clump passage only if (d) costs near its low end; the
order is (c), (d), clump alone, first clump passage, and what does not fit is said to the
orchestrator before it is entered.

## 5. Amendment, same session (2026-12-01 22:05 PST), after option (c)'s first pass

Option (c) was tried on processors at once (prediction P56-5 in the journal first; run
F-20261202-055400-1b90d16, figure read): the three trackers' coordinate positions and velocities
of A + A2 and C + C2 at t_ref = 40-120 M, continued in Newton and EIH to 200 M. No continuation of
A gives its NR fate (m1 joins M); EIH continuations unbind the pair from 60 M on; the continued
member separation leaves NR's by 0.23-1.42 M within 10 M of t_ref (P56-5a and P56-5c refuted).
The tracker state of the moving-puncture gauge is not a three-body state at the precision a fate
needs. So (c) in this form cannot judge NR fates and is withdrawn as the next step; it would need a
calibrated map from NR data to point-mass data, which this track does not have [JUDGEMENT]. The
order of section 4 becomes: (d) first (the m/24 pair alone to 80 M, 13-18 card-hours, after its
deck smoke test and prediction), then the clump items; (a) only after (d) and a new allotment.

## 6. Amendment, batch 60 (2026-12-02 01:40 PST): option (d) does not fit one card

Ruling 0069 item 4 put (d) first. Measured on processors before any entry (JOURNAL batch 60):
1. `binary_conv/inputs/bin_m24.athinput` (bin_m12 with 11 levels) has 4248 MeshBlocks at t = 0
   (`athena -m`, F-20261202-092437-2f2e1f5; 1024 on the members' level, 180-504 on each coarser
   level) and 4300-4600 along the measured m/16 track and in a sweep of separations
   (F-20261202-092257-718e8f9). One card holds about 3000 slots (78787 MiB at 3000 slots, ten chains
   of this owner). Section 2's "10-20 per cent more blocks" was wrong by a factor of about 2: the
   finest region about each member is 1.8 m at every level, so one more level multiplies the blocks
   of the levels near the members, it does not add a thin shell.
2. No member of the same family finer than m/16 fits (m/18 3828, m/20 4304, m/21.3 4320; 32^3 blocks
   give the same tree in space; F-20261202-092828-b92eb14). With a finest region of 1.2 m, m/24 fits
   (1966 at t = 0, about 2270 at worst) and m/16 too (1674; F-20261202-093606-f5a1485).
3. Cost of (d) as approved had it fitted: 29-32 card-hours to 80 M, not 13-18.
4. The split is not in the initial data and grows from 5-10 M as a drift of the pair's osculating
   energy (F-20261202-093342-f81a9ba, F-20261202-093453-5ee7ea6): a member read to 30 M already
   measures the convergence of that drift.
5. Phase bound for any finer member, fixed before it runs (JOURNAL P60-1): 5 deg at every time to
   80 M, 0.15 M in separation, 2 M and 0.15 M in time and depth of the first minimum.
6. Per 0069 item 4(c): the D = 1.23 passage cannot be resolved within the allotment on the family
   it was run on. What can be done, as asked of the orchestrator (outbox b60-m24-does-not-fit):
   (d') two members on the 1.2-m family to 30 M, bin_m16r12 and bin_m24r12, about 9 card-hours,
   then bin_m24r12 to 80 M (about 10 more) only if the 30-M drift converges (m/24r12 - m/16r12 below
   0.14 of m/12 - m/16 in a); or end the passage as a G2 item and go to the clump items. Nothing is
   entered before the answer.

## 7. Ruling, batch 61 (decision 0072 item 5, 2026-12-02 02:45 PST) and what it does to the passage item

1. What the ruling accepts (under decision 0069 item 4(c)): the pair alone at m/24 does not fit one
   card (4248-4612 MeshBlocks against about 3000 slots), and the estimate (d) was approved on was
   wrong by a factor of two. **The passage at D = 1.23 is not resolved on the mesh family it was run
   on (finest region 1.8 m), and the passage item of gate G2 is not met on that family.** This is
   recorded as the state of the item; C2's mesh leg and C7 (CHECKLIST) say the same.
2. What it approves, as the one test of whether a resolvable family exists: option (a) of outbox
   b60-m24-does-not-fit, first part: the two members with the 1.2-m finest region to 30 M,
   `binary_conv/inputs/bin_m16r12.athinput` and `bin_m24r12.athinput`, about 9 card-hours together,
   at priority 2 with retention, judged against the bound fixed before any of them ran (JOURNAL
   P60-1: 5 deg, 0.15 M in separation; restated for the 1.2-m pair as P61-1, batch 61).
3. The member to 80 M only if the drift at 30 M converges between the two. The criterion is the
   one stated to the orchestrator before the ruling (outbox b60, option (a); section 6 item 6 above)
   and is not changed: |a(m/24, 1.2 m) - a(m/16, 1.2 m)| at 30 M below 0.14 of the m/12 - m/16 split
   of the deck's family at 30 M (0.022 M), with P61-1's clauses held to 30 M and the region reading
   of P61-3 (m/16 at 1.2 m against bin_m16 at most 0.08 M in a at 30 M) allowing the result to be
   carried to the passage's family. The 80-M member (about 10 card-hours) then goes to the
   orchestrator for entry.
4. If it does not converge: the passage ends as an item of this track's gates, and the track
   proposes what its allotment can deliver (the clump items of PLAN 4.4-4.5 are the candidates:
   clump alone 2-4 card-hours, first clump passage 2-9; section 4 above).
5. Entered in batch 61: bin_m24r12 first (the longer member and the one never run on a card; it
   sets the pair's end), bin_m16r12 when q0129 (the pair alone at m/12 to 140 M) has ended, because
   at most two chains of this owner may be in Slurm and the queue together. Both with `--keep-rst 3
   --keep-rst-list hills.00000.rst` (the t = 0 file for the like-for-like finder repeat; the newest,
   t = 30 M, is kept by the newest-three rule), finder grid 17/16 (decision 0059 item 1), the build
   of every earlier member of the comparison (bc-ak05-gpu, core-v0.5). Queue ids: HANDOFF.md.

## 8. Batch 75 (2026-12-04): the 1.2-m pair read; the 80-M member called for

The two members of section 7 item 2 ended and are read (F-20261204-114833-4a5537b): m/24 and m/16 at
the 1.2-m finest region agree to 0.0097 M in osculating a at 27.75 M (criterion of section 7 item 3:
0.022 M), 0.064 deg in phase and 0.0023 M in separation to 30 M; the region (1.2 against 1.8 m at m/16)
moves a by 0.0004 M. The criterion of section 6 item 6 and section 7 item 3 is met: the 80-M member goes
to the orchestrator (outbox b75-80m-member-allotment; decision 0075 item 9), deck, cost and disk in
PLAN section 10 item 1. Not entered by the track.
