---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: []
---
Track A lead, batch 68. REQUEST (decision 0061 item 7): a FRESH READER - an agent that produced none of Track A's
periodic runs, readers or journals - checks the spherical-lateness reading BEFORE condition (c) of G2 is judged. Track A
judges nothing of (c) until that check is in. Processors only (no card), 2-4 cores, about 2-3 hours; its runs registered
under a package of its own (as stage/G2/derivation_check/ was).

ORDER: compute (1)-(6) from the raw outputs first, with readers of its own (Track A's scripts may be read, not trusted);
only then open the journals and compare.

ARTEFACTS (all under /data/haiyangw/nrpic/scratch/A-emd-pbh/; scripts on branch track/A-emd-pbh)
- Initial data: P0 A-20261120-223123-f436c39/P0_mu0.3/ (64^3 particles, 1 per root cell); ID2
  A-20261201-172359-61173d5/ID2_mu0.3/ (128^3 particles, psi on 128^3); P2p A-20261201-172832-0d02a5e/P2p_mu0.3/
  (128^3 particles, 8 per root cell, psi on 64^3; tracked tags track.json).
- GR members (nrpic_cosmo, deck periodic_threshold/inputs/peak_leak.athinput, deposit_adaptive, deposit_ppc 2, CIC):
  P0L A-20261122-235305-4ea0aa5 (release v0.6, never continued); P2p A-20261202-125122-f42448f (release core-v0.10,
  continued once at t = 104.47 under the same build, after every snapshot the reading uses). Snapshots peak.part.*.bin,
  history peak.nrpic.hst (column 15 probe proper time, 16 lapse minimum), trajectories peak.traj*.bin.
- Newtonian controls (Fourier Poisson, CIC, no cap): N-P0 A-20261201-125233-f505653/N-P0/, NB
  A-20261201-172403-ac06e1b/NB/, N2 A-20261201-182112-b4bcbab/N2/, NP A-20261202-054520-4963fc5/NP/, NM
  A-20261202-055650-2153618/NM/, N64 A-20261202-110311-b59d53d/N64/, NP64 A-20261202-110312-33d57a0/NP64/.
- Track A's readers (to rerun or replace): periodic_threshold/scripts/{a2_invariant,crossing_check,a2_crossing,
  id_slice,newton_measures,p2p_pair}.py, stage/G2/derivation_check/scripts/p0l_check.py.

TO COMPUTE
(1) Every first shell crossing: GR members in the global min of J = det(dx/dq) over the Lagrangian lattice AND in the
    central cell's J, on the probe's proper time; Newtonian controls in J against the continuum central collapse
    (Track A uses 3.716 t_H: recompute it).
(2) The exact (LTB) crunch from each initial slice (P0, P2p): central element and the innermost tracked shells; and the
    GR continuum central element (Track A: 48.3-49.1).
(3) Each member's lateness against the continuum and against its own slice.
(4) From the code (athenak/src/particles, deposit_adaptive, release core-v0.10) or a short processor run: the level cap
    of the peak in P0L and in P2p as a function of time (the cycle at which each leaves the root level).
(5) c_sph (the code's spherical data-map coefficient, stage/G2/derivation_check/CHECK.md 2.5, read there with the
    central cell's J) restated in the global J on both sides.
(6) Whether "under-resolution of the peak (initial-data sampling plus source scale of the evolution)" can be NAMED as
    the cause of the GR spherical lateness, or not, and what one run would separate the particle count from the
    source scale in GR.

TRACK A'S READING, and what refutes it (journal periodic_threshold/JOURNAL.md, 2026-12-02 12:08-12:13 PST)
R1 P2p first J <= 0 on the probe proper time in (51.39, 54.10] (A-20261202-200859-69ca8b4); P0L in (71.95, 76.00].
   Refuted: an independent reader puts either bracket one snapshot (5 or 10 in t) or more away, or the central-cell J
   differs from the global J by more than one snapshot.
R2 Lateness against the GR continuum: P0L 46.5-57.3 per cent, P2p 4.7-12.0 (A-20261202-201217-df7324a). Refuted: the
   continuum element is not within 1 of 48.3-49.1, or either lateness moves by more than 5 points.
R3 About 16-17 points of P0L's lateness are the 1-ppc sampling of its initial data (slice crunch 56.83 against the
   continuum); P2p's slice (44.8-47.3) is at or below the continuum. Refuted: an independent LTB crunch from the slices
   differs by more than 1 from these.
R4 During the collapse P2p's peak is deposited one level finer than P0L's at the same density (cap formula with 8
   instead of 1 particle per root cell); the cap clause written before P2p assumed the opposite and is withdrawn.
   Refuted: (4) shows P2p's peak on the root level until its crossing (then the source scale played no part and the
   fall is the particle count and the initial data alone).
R5 Newton: the lateness converges when particle spacing and mesh are refined together (64.3 -> 27.6, 29.0 -> 11.2 per
   cent); neither half alone cures it (NP64, NP, NM). Refuted: own brackets of the seven controls differing by one
   snapshot or more, or a control in which one half alone takes the lateness below 15 per cent without overshooting.
R6 For (c): every triaxial member (S1L, S1L-q, S1L-F; RR1-RR3) runs at one particle per root cell, where the spherical
   counterpart is late by 27-34 per cent against its own slice: the 1-ppc triaxial c values carry a resolution lateness
   of the same origin. Refuted: (5) or (6) shows the spherical lateness is not a resolution effect, or that it cannot
   carry over to the triaxial members.

Report: a CHECK file in its package with (1)-(6), each R1-R6 HOLDS / REFUTED / NOT DECIDABLE, figures it looked at,
run ids. Track A then states (c) against it. Card runs that could follow (not entered; ruled after the check): the
spread pair P0S/P0C already waits as q0165; a P2p member with deposit_ppc chosen to keep the cap of P0L (separates the
particle count from the source scale), about 1 card-hour.
