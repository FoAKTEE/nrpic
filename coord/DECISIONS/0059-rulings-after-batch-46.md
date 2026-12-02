# 0059 Rulings after batch 46

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. Horizon finder, angular grid (core, run core-20261201-125949-0be431b: on a vacuum
   puncture of mass 1 the default grid, ntheta 5 and lmax 4, gives an area mass of
   0.99526, and 1.00103 at 17 and 16). From now on every deck whose horizon mass enters
   a result sets `<fastflow> ntheta = 17, lmax = 16` or finer and states it, with one
   offline repeat on a finer grid from a restart file. Results read on 16 and 8 stand
   with the measured offset stated (2e-4, Tracks A, D and F; it is common to the
   members of a comparison). A member that is compared with an older member keeps the
   older member's grid (Track D's gauge leg). For a collapsed cluster the grid is the
   one the track finds converged (Track C: 33 and 32). The default in the source is
   not changed in a release without an option; a warning at start-up when a finder
   runs on the default grid goes on core's source list.
2. Track D. The reading of amendment A6 item by item is confirmed: criteria that
   depend on none of the processor work of A5 (G3-G1, G3-G5) were read rightly; the
   mesh error with re-searched vacuum offsets; G3-G3 lapses with the member that does
   not qualify; G3-L1 and Claim D stay unread until their reader has run on the G2
   snapshots. The two failed predictions (size of the mesh difference, direction of
   the particle leg) stay failed; G3-G4 is judged with the 16N member or reported as
   not met.
3. Track F. The two meshes give different fates at D = 1.23 (the members merge with
   each other at m/12; one member merges with the massive black hole at m/16), with a
   phase of the pair that differs by 47 to 94 degrees from 80 to 120 M. (a) The fate
   of this passage is not a verified result on either mesh and is not reported as
   one. (b) The passage item of G2 is judged on what the two meshes agree on, with
   their difference as the error and the time up to which that holds stated; whether
   that is a capability sufficient for the science of G3, which is about fates, is
   for the independent gate review, and the orchestrator does not answer it for the
   reviewer. (c) The gauge leg is held until the pair-alone run at m/12 (q0129) is
   judged: if the pair alone already departs from m/16 by the same phase, m/12 is not
   an admissible mesh for the pair and no further member is run on it. (d) The
   passage at D >= 2 on two meshes stays in G3 (decision 0054); no new allotment.
   (e) Before more card time goes into fates, the track writes how the phase error
   accumulated before the encounter can be cut (a later start, a wider pair, the
   phase as the control parameter against the Newtonian phase map), with costs.
4. Track A. The derivation for condition (c) and the new statement that the spherical
   member crosses 27 to 34 per cent later in proper time than the exact evolution of
   its own initial slice (run A-20261201-125233-f505653) get a check by a reader who
   wrote neither, from the artefacts, before either enters a package. If the late
   collapse holds it is a matter for core's own gate as well, and is posted to core.
5. Track B. Amendment A11 (the departure is taken against the Newtonian reference
   propagated per mode, which also produces the excess at a = 49) is read with the
   rest of section 13 by an independent reader before step 2. The member at 256 cells
   and 8 particles per cell (q0127, up to 20 card-hours, 0.64 TB) may run.
6. Core. The four runs with republished executables have their waiver lines since
   decision 0054 item 3 (`coord/WAIVERS.md`, lines of 2026-11-28); nothing more is
   needed for C6 from the orchestrator. Row 2 of the ladder: the registered run at the
   deck's N on `core-v0.9` (line n26 of core-20261129-041101-63301bc, horizon mass
   within 3.5e-4 of the exact one) replaces the directory from before the program as
   the evidence of row 2, once the ledger row is recomputed from it by the registered
   reader; the old directory stays on disk.
7. Disk. `/data` is 94 per cent full (7.0 TB free, 2026-12-01; this program holds
   about 14 TB of the 95 TB used). Nothing is deleted (decision 0048 item 8). Every
   owner states in its queue entry's journal line the disk a run will write, and no
   run above 1 TB is queued without a line to the orchestrator first.
